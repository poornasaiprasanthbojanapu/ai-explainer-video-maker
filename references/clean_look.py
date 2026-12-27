from bl_kit import *
G = 0.838          # half of the 1.676 m broad gauge, to the inner faces
R = 120.0          # tighter than real, so the bend reads on a phone
TURN = 45.0        # after this the new route runs straight
THROW, BLADE = 0.15, 9.0


def d(y):
    """Sideways offset of the new route."""
    if y <= 0: return 0.0
    return y * y / (2 * R) if y < TURN else TURN ** 2 / (2 * R) + (y - TURN) * TURN / R


def slope(y): return 0.0 if y <= 0 else min(y, TURN) / R


def zero(y): return 0.0


_m = {}
def M(name):
    if name not in _m:
        _m[name] = {"top": lambda: metal("#DCE3EA", 0.22), "rust": lambda: mat("#6B4530", 0.7, 0.3, vary=0.2, scale=12),
                    "blade": lambda: metal("#AEB9C4", 0.3), "sleeper": lambda: mat("#B5B1A6", 0.85, vary=0.1, bump=0.15, scale=9),
                    "ballast": lambda: mat("#77726B", 0.95, vary=0.2, bump=0.6, scale=14),
                    "stone": lambda: mat("#8D877E", 0.9, vary=0.3, scale=5), "wheel": lambda: metal("#8E979F", 0.32),
                    "tread": lambda: metal("#E3E8EC", 0.18), "dark": lambda: mat("#23282E", 0.55, 0.4),
                    "axle": lambda: metal("#6E7880", 0.4)}[name]()
    return _m[name]


def mesh(name, verts, faces, mats, idx=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats: me.materials.append(m)
    if idx: me.polygons.foreach_set("material_index", idx)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def rail(side, off, y0, y1, step=0.5, width=None, mats=None, shift=None):
    """Rail whose inner face is at side*G + off(y). shift(y) adds an 'open' shape key."""
    n = max(2, int((y1 - y0) / step) + 1)
    ys = [y0 + (y1 - y0) * i / (n - 1) for i in range(n)]
    def ring(y, sh=0.0):
        w = width(y) if width else 0.072
        x = side * G + off(y) + sh
        c = min(0.012, w * 0.3)
        web0, web1 = w * 0.36, w * 0.64
        u = 1 if not width else max(0, 1 - (y1 - y) / (.3 * (y1 - y0)))   # a tapered rail grows its full foot before the joint
        f0, f1 = -0.04 * u, w + 0.043 * u
        p = [(0, -0.012), (c, 0), (w - c, 0), (w, -0.012), (w, -0.042), (web1, -0.055), (web1, -0.135),
             (f1, -0.155), (f1, -0.17), (f0, -0.17), (f0, -0.155), (web0, -0.135), (web0, -0.055), (0, -0.042)]
        return [(x + side * a, y, z) for a, z in p]
    k = 14
    verts = [v for y in ys for v in ring(y)]
    faces, idx = [], []
    for i in range(n - 1):
        for j in range(k):
            q = (i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
            faces.append(q if side < 0 else q[::-1])
            idx.append(0 if j in (0, 1, 2) else 1)
    e0, e1 = tuple(range(k)), tuple((n - 1) * k + j for j in range(k))
    faces += [e0[::-1] if side < 0 else e0, e1 if side < 0 else e1[::-1]]
    idx += [0, 0]
    o = mesh("rail", verts, faces, mats or [M("top"), M("rust")], idx)
    if shift:
        o.shape_key_add(name="Basis")
        k2 = o.shape_key_add(name="open")
        for i, v in enumerate(v for y in ys for v in ring(y, shift(y))):
            k2.data[i].co = v
    return o


def rocks(y0, y1, n, x0=-3.2, x1=None, size=(0.025, 0.05)):
    n = int(n * 1.45)
    ico = [(0,0,1),(.89,0,.45),(.28,.85,.45),(-.72,.53,.45),(-.72,-.53,.45),(.28,-.85,.45),(.72,.53,-.45),(-.28,.85,-.45),(-.89,0,-.45),(-.28,-.85,-.45),(.72,-.53,-.45),(0,0,-1)]
    fs = [(0,1,2),(0,2,3),(0,3,4),(0,4,5),(0,5,1),(1,6,2),(2,7,3),(3,8,4),(4,9,5),(5,10,1),(6,7,2),(7,8,3),(8,9,4),(9,10,5),(10,6,1),(11,7,6),(11,8,7),(11,9,8),(11,10,9),(11,6,10)]
    V, F = [], []
    for _ in range(n):
        y = random.uniform(y0, y1); x = random.uniform(x0, (x1 or 3.2) + d(y))
        r = random.uniform(*size); a = random.uniform(0, 6.28); b = len(V)
        z = -0.205 + random.uniform(-.015, .012) - max(0, abs(x - (d(y) if x > 1.6 else 0)) - 2.1) * 0.53
        ca, sa = math.cos(a), math.sin(a)
        for (p, q, t) in ico:
            j = random.uniform(.7, 1.2)
            p, q = p * 1.25 * j, q * j
            V.append((x + r * (p * ca - q * sa), y + r * (p * sa + q * ca), z + r * t * .8 * j))
        F += [tuple(b + i for i in f) for f in fs]
    return mesh("rocks", V, F, [M("stone")])


def bed(y0, y1, both=True):
    """Ballast bank under one or both routes."""
    out = []
    for f in ([zero, d] if both and y1 > 0 else [zero]):
        n = max(60, int((y1 - y0) / 2)); ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
        V = [(f(y) + x, y, z) for y in ys for x, z in ((-3.4, -.9), (-2.1, -.21), (2.1, -.21), (3.4, -.9))]
        F = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n) for j in range(3)]
        out.append(mesh("bed", V, F, [M("ballast")]))
    return out


def sleepers(y0, y1, turnout=True):
    y = math.ceil(y0 / .6) * .6 + .3
    V, F, B = [], [], ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
    def put(cx, cy, w, a=0):
        b = len(V)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for z, t in ((-.38, 1), (-.172, .88)):
                    px, py = sx * w / 2, sy * .125 * t
                    V.append((cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a), z))
        F.extend(tuple(b + i for i in f) for f in B)
    while y < y1:
        o = d(y) if turnout else 0
        if o < 2.9: put(o / 2, y, 2.75 + o)
        else:
            put(0, y, 2.75); put(o, y, 2.75, -math.atan(slope(y)))
        y += .6
    return mesh("sleepers", V, F, [M("sleeper")])


class Switch: pass


def track(y0=-330, y1=330, near=(-6, 14), stones=9000, turnout=True, bed0=None):
    """Whole layout. Returns the two blades and what moves with them."""
    bed(y0 if bed0 is None else bed0, y1, turnout); sleepers(y0 if bed0 is None else bed0, y1, turnout)
    if stones: rocks(near[0], near[1], stones)
    t = Switch()
    cross = math.sqrt(2 * R * 2 * G)
    if not turnout:
        rail(-1, zero, y0, y1); rail(1, zero, y0, y1); return t
    rail(-1, zero, y0, y1)
    rail(1, d, y0, y1)
    w = lambda y: max(.012, min(.072, d(y)))
    open_ = lambda s: (lambda y: -s * THROW * max(0, 1 - y / BLADE) ** 2)
    bm = [M("blade"), M("blade")]
    t.left = rail(-1, d, 0, BLADE, .15, w, bm, open_(-1))
    t.right = rail(1, zero, 0, BLADE, .15, w, bm, open_(1))
    # Crossing: a solid V nose, and wing rails that bend past it leaving only the groove for the flange.
    GAP, end = .06, cross + 1.3
    flare = lambda y: .05 * max(0, (y - end + .45) / .45) ** 2
    rail(-1, lambda y: min(d(y), 2 * G - GAP) - flare(y), BLADE, end, .1)
    rail(1, lambda y: max(0, d(y) - 2 * G + GAP) + flare(y), BLADE, end, .1)
    nose = lambda y: max(.012, min(.072, d(y) - 2 * G))
    rail(-1, d, cross + .06, cross + 1.5, .05, nose); rail(1, zero, cross + .06, cross + 1.5, .05, nose)
    rail(-1, d, cross + 1.5, y1); rail(1, zero, cross + 1.5, y1)
    # Check rails, with their ends bent away from the running rail.
    ck = lambda s, f: rail(s, lambda y: f(y) - s * (.125 + .07 * max(0, (abs(y - cross) - 1.5) / .5) ** 2), cross - 2, cross + 2, .1)
    ck(-1, zero); ck(1, d)
    t.bars = group([box((1.45, .05, .025), (0, y, -.135), M("dark")) for y in (.12, 1.32)])
    return t


def swing(t, frames, only=None):
    """v=0 straight on, v=1 new route. [(frame, v), ...]"""
    for o, f in ((t.left, lambda v: 1 - v), (t.right, lambda v: v)):
        kb = o.data.shape_keys.key_blocks["open"]
        for fr, v in frames:
            kb.value = f(v); kb.keyframe_insert("value", frame=fr)
        act = o.data.shape_keys
        import bl_kit; bl_kit._curves(act, "SINE")
    key(t.bars, "location", [(fr, ((.5 - v) * THROW, 0, 0)) for fr, v in frames])


def paint(o, m):
    o.data.materials.clear()
    for _ in range(2): o.data.materials.append(m)


def shine(m, frames):
    """0 = plain steel, 1 = fully its own colour, above 1 = also glowing."""
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    base, col = m["base"], m["hot"]
    for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    for f, v in frames:
        u = min(1, v)
        b.inputs["Base Color"].default_value = [p + (q - p) * u for p, q in zip(base, col)]
        b.inputs["Metallic"].default_value = 1 - u
        b.inputs["Emission Strength"].default_value = .22 * u + .35 * max(0, v - 1)
        for n in ("Base Color", "Metallic", "Emission Strength"): b.inputs[n].keyframe_insert("default_value", frame=f)


def hot(color, base="#AEB9C4"):
    """Steel that can light up: drive it with shine()."""
    m = metal(base, .35)
    m["base"], m["hot"] = rgb(base), rgb(color)
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = rgb(color)
    return m


def vivid(color):
    """Flat saturated marker colour that does not wash out in sunlight."""
    m = mat(color, .6, vary=0)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb(color), .1
    b.inputs["Specular IOR Level"].default_value = .1
    return m


# ---------- wheels ----------
def lathe(profile, m, n=96):
    """Turn (x, radius) points around the X axis."""
    k, V, F = len(profile), [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        V += [(x, r * math.cos(a), r * math.sin(a)) for x, r in profile]
    for i in range(n):
        for j in range(k):
            F.append((i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j))
    o = mesh("lathe", V, F, [m], smooth=True)
    e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = math.radians(38)
    return o


WR = 0.5
def wheelset(flange=None):
    """Axle with two flanged wheels; origin on the axle centre, WR above the rail."""
    objs, fl = [cyl(.085, 1.9, (0, 0, 0), M("axle"), "X")], flange or M("wheel")
    for s in (-1, 1):
        t = lambda pts: [(s * (G + x), r) for x, r in pts]
        objs.append(lathe(t([(.0, WR), (.1, WR - .006), (.108, WR - .014), (.108, WR - .07), (.06, WR - .085), (.045, .2),
                             (.09, .17), (.09, .1), (-.06, .1), (-.06, .17), (.01, .2), (0, WR - .085)]), M("tread")))
        objs.append(lathe(t([(-.002, WR - .085), (-.002, WR + .004), (-.012, WR + .03), (-.024, WR + .038), (-.036, WR + .032),
                             (-.042, WR + .01), (-.042, WR - .085)]), fl))
        for a in range(0, 360, 60):  # bolts, so the turning shows
            y, z = .135 * math.cos(math.radians(a)), .135 * math.sin(math.radians(a))
            objs += [cyl(.018, .22, (s * (G + .015), y, z), M("dark"), "X", sides=6)]
        for a in range(0, 360, 90):
            y, z = .32 * math.cos(math.radians(a)), .32 * math.sin(math.radians(a))
            objs += [cyl(.055, .075, (s * (G + .03), y, z), M("dark"), "X", sides=24)]
    return group(objs)


def roll(ws, f0, y0, f1, y1, route=d, side=None):
    """Roll a wheelset from y0 to y1 along a route, every frame. side(f) adds sideways shift."""
    for f in range(f0, f1 + 1):
        y = y0 + (y1 - y0) * (f - f0) / (f1 - f0)
        ws.location = (route(y) + (side(f) if side else 0), y, WR)
        ws.rotation_mode = "ZXY" if False else "XYZ"
        ws.rotation_euler = (-(y - y0) / WR, 0, -math.atan(slope(y)) if route is d else 0)
        ws.keyframe_insert("location", frame=f); ws.keyframe_insert("rotation_euler", frame=f)
    import bl_kit; bl_kit._curves(ws, "LINEAR")


# ---------- train ----------
def shell(sect, ys, m):
    k = len(sect(ys[0])); V = [(x, y, z) for y in ys for x, z in sect(y)]
    F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(len(ys) - 1) for j in range(k)]
    F += [tuple(range(k)), tuple((len(ys) - 1) * k + j for j in range(k))[::-1]]
    o = mesh("shell", V, F, [m]); b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = .05, 3; b.limit_method = "ANGLE"
    return o


def bogie(y):
    o = [box((2.3, 3.4, .35), (0, y, .72), M("dark"))]
    for dy in (-1.2, 1.2):
        for s in (-1, 1): o.append(cyl(.5, .13, (s * .9, y + dy, .5), M("wheel"), "X", sides=40))
    for s in (-1, 1): o.append(box((.16, 3.7, .3), (s * 1.12, y, .62), M("dark")))
    return o


def engine():
    red, cream, black = mat("#C8161D", .28, vary=.02), mat("#F3EBDC", .3, vary=.02), mat("#0B1016", .06, vary=0)
    grey, steel = mat("#59636D", .5, .3), M("axle")
    def sect(y):
        t = max(0, (abs(y) - 8.7) / 1.3)            # nose slopes back above the waist
        return [(-1.55, 1.05), (1.55, 1.05), (1.55, 3.3), (1.3, 3.85), (-1.3, 3.85), (-1.55, 3.3)]
    o = [body(red)]
    for s in (-1, 1):
        o.append(box((2.83, .06, .42), (0, 9.985*s, 1.62), cream, .02))
        # windscreens lie on the sloping face
        for sx in (-1, 1):
            a, b = (9.95, 2.35), (9.2, 3.8)
            p = lambda u: ((a[0] + (b[0]-a[0])*u + .035) * s, a[1] + (b[1]-a[1])*u + .02)
            q = [(sx*.07, *p(.2)), (sx*1.12, *p(.2)), (sx*.98, *p(.78)), (sx*.07, *p(.78))]
            o.append(mesh("glass", q, [(0,1,2,3) if sx*s > 0 else (3,2,1,0)], [black]))
        lampm = glow("#FFF3CF", 14)
        o.append(cyl(.2, .1, (0, 9.4*s, 3.62), M("dark"), "Y")); o.append(cyl(.15, .12, (0, 9.42*s, 3.62), lampm, "Y"))
        for sx in (-1, 1):
            o.append(cyl(.12, .06, (sx*1.05, 10.0*s, 2.08), M("dark"), "Y")); o.append(cyl(.09, .08, (sx*1.05, 10.0*s, 2.08), lampm, "Y"))
            o.append(cyl(.1, .5, (sx*.95, 10.2*s, 1.1), steel, "Y")); o.append(cyl(.24, .07, (sx*.95, 10.45*s, 1.1), steel, "Y"))
        o.append(box((.28, .5, .32), (0, 10.2*s, 1.05), M("dark")))
        o.append(box((2.7, .16, .5), (0, 9.95*s, .8), M("dark")))
        plow = mesh("plow", [(-1.35, 9.9*s, .6), (1.35, 9.9*s, .6), (1.35, 9.75*s, .14), (0, 10.25*s, .14), (-1.35, 9.75*s, .14), (0, 10.15*s, .6)],
                    [(0,5,3,4), (5,1,2,3)], [mat("#F2B705", .4)]); o.append(plow)
    for s in (-1, 1):
        o.append(box((.04, 17.7, .42), (s*1.56, 0, 1.62), cream, .01))
        for y in (-5.5, -3.2, -.9, 1.4, 3.7): o.append(box((.05, 1.5, .62), (s*1.56, y, 2.75), grey, .02))
        for y in (-7.9, 7.9): o.append(box((.05, .75, .7), (s*1.56, y, 2.85), black, .02))
    o += [box((1.5, 11, .3), (0, 0, 3.98), grey), box((2.6, 7, .55), (0, 0, .75), M("dark"))]
    for y in (-6, 6):
        o += [box((1.3, .9, .12), (0, y, 4.0), steel), box((1.7, .12, .06), (0, y - .3, 5.05), steel)]
        for sx in (-.5, .5): o += [tube([(sx, y + .4, 4.05), (sx*.8, y - .75, 4.55), (sx, y - .3, 5.02)], .03, steel, False)]
    seam = mat("#6E0C11", .5, vary=0)
    for s in (-1, 1):
        for y in (-7.3, -6.4, -2.05, .25, 2.55, 4.7, 6.4, 7.3): o.append(box((.012, .018, 2.1), (s*1.553, y, 2.25), seam, 0))
        for y in (-5.5, -3.2, -.9, 1.4, 3.7):
            for i in range(7): o.append(box((.03, 1.42, .035), (s*1.585, y, 2.5 + i * .083), M("dark"), 0, (0, s * 25, 0)))
        for y in (-6.4, -7.35, 6.4, 7.35): o.append(tube([(s*1.6, y, 1.35), (s*1.64, y, 1.5), (s*1.64, y, 2.7), (s*1.6, y, 2.85)], .018, M("tread")))
        for y in (-3, -1, 1, 3): o.append(cyl(.16, 1.2, (s*1.15, y, .82), grey, "Y"))
    for e in (-1, 1):
        for sx in (-1, 1):
            o.append(tube([(sx*.62, 9.93*e, 2.5), (sx*.45, 9.6*e, 3.18)], .014, M("dark"), False))
            o.append(tube([(sx*1.25, 10.02*e, 1.25), (sx*1.25, 10.08*e, 1.35), (sx*1.25, 10.08*e, 1.95), (sx*1.25, 10.02*e, 2.0)], .016, M("tread")))
            for k in (.45, .6): o.append(tube([(sx*k, 10.02*e, 1.05), (sx*k, 10.25*e, .85), (sx*k, 10.2*e, .5)], .03, M("dark")))
        o.append(box((2.5, .03, .03), (0, 9.99*e, 2.3), M("tread"), 0)); o.append(box((.62, .05, .16), (0, 10.0*e, 2.08), mat("#F2B705", .4, vary=0), .01))
    for y in (-3, -1, 1, 3):
        for sx in (-.45, .45): o.append(cyl(.07, .3, (sx, y, 4.25), mat("#7A3B22", .3), sides=20))
        o.append(box((1.1, .9, .22), (0, y + 1, 4.2), grey))
    for m in (red, cream):
        q = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Coat Weight"].default_value = .6; q.inputs["Coat Roughness"].default_value = .06
    o += bogie(5.8) + bogie(-5.8)
    return group(o)


def coach():
    body, stripe, win = mat("#B5232A", .35, vary=.02), mat("#D9DEE3", .35, vary=.02), mat("#0E151C", .08, vary=0)
    sect = lambda y: [(-1.6, 1.0), (1.6, 1.0), (1.62, 3.2), (1.25, 3.85), (.5, 4.02), (-.5, 4.02), (-1.25, 3.85), (-1.62, 3.2)]
    o = [shell(sect, [-11, 11], body), box((2.8, 12, .5), (0, 0, .72), M("dark")), box((1.4, 22.9, .5), (0, 0, 1.2), M("dark"))]
    for s in (-1, 1):
        o.append(box((.04, 21.9, 1.0), (s*1.61, 0, 2.55), stripe, .01))
        for i in range(12): o.append(box((.05, 1.05, .62), (s*1.63, -8.8 + i*1.6, 2.6), win, .02))
    return group(o + bogie(7.8) + bogie(-7.8))


def along(y, route):
    return Vector((route(y), y, 0))


def drive(cars, f0, y0, f1, y1, route=d, ease=False):
    """Run cars [(group, bogie distance, gap behind)] with the front of the first at y0..y1."""
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        if ease: u = u * u * (3 - 2 * u)
        front = y0 + (y1 - y0) * u
        for g, half, bog in cars:
            c = front - half
            a, b = along(c + bog, route), along(c - bog, route)
            g.location = (a + b) / 2
            g.rotation_euler = (0, 0, -math.atan2(a.x - b.x, a.y - b.y))
            g.keyframe_insert("location", frame=f); g.keyframe_insert("rotation_euler", frame=f)
            front -= half * 2 + .9
    import bl_kit
    for g, _, _ in cars: bl_kit._curves(g, "LINEAR")


def train(coaches=2):
    return [(engine(), 10.0, 5.8)] + [(coach(), 11.0, 7.8) for _ in range(coaches)]


# ---------- surroundings ----------
_trees = []
def _grow(k):
    """One tree: trunk, branches and a few thousand small leaves."""
    rnd = random.Random(k); V, F, I = [], [], []
    def limb(p, q, r0, r1):
        b = len(V); ax = (Vector(q) - Vector(p)).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u)
        for c0, r in ((Vector(p), r0), (Vector(q), r1)):
            for i in range(7): V.append(tuple(c0 + (u * math.cos(i * .8976) + w * math.sin(i * .8976)) * r))
        for i in range(7): F.append((b + i, b + (i + 1) % 7, b + 7 + (i + 1) % 7, b + 7 + i)); I.append(0)
    limb((0, 0, 0), (.02, .01, .45), .035, .022)
    blobs = []
    for i in range(9):
        a = i * 2.4 + rnd.random(); h = rnd.uniform(.5, .88); q = rnd.uniform(.08, .25) * (1.25 - h)* 1.6
        p = (q * math.cos(a), q * math.sin(a), h); blobs.append((p, rnd.uniform(.11, .19))); limb((.02, .01, .38 + .1 * rnd.random()), p, .014, .004)
    for p, rad in blobs:
        for _ in range(420):
            n = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); o = Vector(p) + n * rad * rnd.uniform(.72, 1.08)
            t = (n + Vector((rnd.gauss(0, .6), rnd.gauss(0, .6), rnd.gauss(0, .6)))).normalized(); u = t.orthogonal().normalized(); w = t.cross(u); z = rnd.uniform(.012, .022); b = len(V)
            V.extend(tuple(o + e) for e in (u * z, w * z * .6, -u * z, -w * z * .6)); F.append((b, b + 1, b + 2, b + 3)); I.append(1 + rnd.randrange(2))
    o = mesh("tree", V, F, [mat("#4A3527", .9), mat(("#3F7D2C", "#4F8A2E", "#35702F")[k % 3], .6, vary=.3, scale=1.5), mat(("#6FA53A", "#7DAA3C", "#5C9A3C")[k % 3], .55, vary=.2, scale=1.5)], I)
    o.location = (0, 0, -500); return o


def tree(x, y, h=6):
    if not _trees: _trees.extend(_grow(k) for k in range(4))
    o = bpy.data.objects.new("t", random.choice(_trees).data); bpy.context.collection.objects.link(o)
    o.location, o.scale, o.rotation_euler = (x, y, -.95), (h, h, h * random.uniform(.9, 1.15)), (0, 0, random.uniform(0, 6.28))


def grass(y0, y1, n=26000):
    V, F = [], []
    for _ in range(n):
        y = random.uniform(y0, y1); s = random.choice((-1, 1)); x = s * (3.15 + random.random() ** 2 * 12) + (d(y) if s > 0 else 0)
        if s < 0 or x - d(y) > 3.1:
            h = random.uniform(.10, .32)
            for _ in range(4):
                a = random.uniform(0, 6.28); px, py = x + random.uniform(-.07, .07), y + random.uniform(-.07, .07); w = .008; b = len(V)
                V += [(px - w * math.sin(a), py + w * math.cos(a), -.92), (px + w * math.sin(a), py - w * math.cos(a), -.92), (px + h * .4 * math.cos(a), py + h * .4 * math.sin(a), -.92 + h)]
                F.append((b, b + 1, b + 2))
    mesh("grass", V, F, [mat("#7F9A3E", .7, vary=.35, scale=.6)])


def hills():
    from mathutils import noise
    V, F, A, N = [], [], 160, 14
    for j in range(N):
        rr = 300 + j * 45
        for i in range(A):
            a = 2 * math.pi * i / A; x, y = rr * math.cos(a), rr * math.sin(a)
            env = max(0, math.sin(math.pi * j / (N - 1))) ** 1.2
            h = env * (18 + 60 * max(0, noise.fractal((x / 190, y / 190, 3), .9, 2.1, 5) + .35))
            V.append((x, y, h - 1.2))
    for j in range(N - 1):
        for i in range(A): F.append((j * A + i, j * A + (i + 1) % A, (j + 1) * A + (i + 1) % A, (j + 1) * A + i))
    mesh("hills", V, F, [mat("#7E9AA0", 1, vary=.12, scale=.02)], smooth=True)


def mast(x, y, side):
    s = mat("#8D979F", .5, .5)
    box((.22, .22, 8), (x, y, 3), s); box((2.6, .09, .09), (x - side * 1.3, y, 6.3), s)
    tube([(x, y, 6.95), (x - side * 2.4, y, 6.35)], .035, s, False)


def world(sunset=(52, 0, -50), trees=True, y0=-90, y1=110, masts=True, green=(-12, 32)):
    """Late afternoon: low warm sun, blue fill, so shapes have a bright and a shaded side."""
    sky("#1560D0", "#FFE6C4", 1.0, .8)
    w = bpy.context.scene.world.node_tree; bg = next(x for x in w.nodes if x.type == "BACKGROUND")
    lp, mr = w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .55, 1.7
    w.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]); w.links.new(mr.outputs[0], bg.inputs[1])
    sun((min(64, sunset[0] + 10), 0, sunset[2]), 7.5, "#FFD6A0", 1.2)
    ground("#66803A", -.9, scale=.15)
    bpy.context.scene.view_settings.exposure = .55
    if masts:
        for y in range(y0 - 192, y1 + 192, 24):
            mast(-4.2, y, -1); 
        tube([(0, y, 6.2) for y in (-330, 330)], .018, M("dark"), False)
    hills()
    if green: grass(*green)
    if trees:
        for _ in range(170):
            y = random.uniform(y0, y1 + 60); s = random.choice((-1, 1))
            x = s * random.uniform(11, 75) + (d(y) if s > 0 else 0)
            tree(x, y, random.uniform(4.5, 8.5))


def rock(r=.05, loc=(0, 0, 0), m=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=loc)
    o = _give(bpy.context.object, m or mat("#A08D74", .85, vary=.25, bump=.5, scale=60))
    t = bpy.data.textures.new("r", "CLOUDS"); t.noise_scale = r * 1.1
    q = o.modifiers.new("d", "DISPLACE"); q.texture, q.strength = t, r * .8
    return o


from bl_kit import _give


OPEN = .075     # blade held this far off by the stone
def pebble():
    """Stone squeezed between rail and blade: touches both, goes through neither, stays below the rail top."""
    o = rock(.03, (0, 0, 0), mat("#E2C08C", .8, vary=.2, bump=.3, scale=60))
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
    o.modifiers.clear(); o.data = me
    room = OPEN * (1 - .1 / BLADE) ** 2 - .012          # rail face to blade face
    size = (room - .001, .085, .062)
    for i in range(3):
        c = [v.co[i] for v in me.vertices]; lo, hi = min(c), max(c)
        for v in me.vertices: v.co[i] = ((v.co[i] - lo) / (hi - lo) - .5) * size[i]
    o.location = (-G + room / 2, .1, -.036)
    return o


def signal(x, y, lit="red", z=-.9):
    dark, pole = mat("#0D1013", .5, vary=0), mat("#C9CED2", .4, .3)
    cyl(.09, 4.2, (x, y, z + 2.1), pole); box((.6, .6, .3), (x, y, z + .15), M("sleeper"))
    box((.62, .09, 1.75), (x, y, z + 4.6), dark, .03)
    for i, (n, c) in enumerate((("red", "#FF0A04"), ("yellow", "#FFB000"), ("green", "#12E05A"))):
        zz = z + 4.05 + i * .53
        cyl(.17, .05, (x, y - .06, zz), glow(c, .55) if n == lit else mat({"red": "#3A0C0A", "yellow": "#3A2C08", "green": "#0A3018"}[n], .15, vary=0), "Y")
        hood = lathe([(0, .2), (.3, .2), (.3, .185), (0, .185)], dark, 48)
        hood.rotation_euler = (0, 0, -math.pi / 2); hood.location = (x, y - .08, zz)
    if lit == "red":
        l = bpy.data.lights.new("r", "POINT"); l.energy, l.color = 60, (1, .05, .03)
        o = bpy.data.objects.new("r", l); o.location = (x, y - .5, z + 4.05); bpy.context.collection.objects.link(o)


def cut(idb, frame):
    """Make the jump between frame and frame+1 a hard cut."""
    for layer in idb.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        if round(k.co[0]) == frame: k.interpolation = "CONSTANT"


_camera = camera
def camera(frames, fstop=2.8, **k):
    """Same as the kit, focused on what it looks at, so the background falls out of focus."""
    cam = _camera(frames, **k)
    cam.data.dof.use_dof, cam.data.dof.focus_object, cam.data.dof.aperture_fstop = True, cam.constraints[0].target, fstop
    return cam


_setup = setup
def setup():
    """Kit setup plus a soft glow around bright parts."""
    s = _setup(64)
    s.eevee.use_fast_gi = True
    try:
        t = bpy.data.node_groups.new("comp", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        a, g, z = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeGlare"), t.nodes.new("NodeGroupOutput")
        g.inputs["Type"].default_value = "Bloom"; g.inputs["Threshold"].default_value = 1.6; g.inputs["Strength"].default_value = .22; g.inputs["Size"].default_value = .45
        t.links.new(a.outputs["Image"], g.inputs["Image"]); t.links.new(g.outputs["Image"], z.inputs[0])
        s.compositing_node_group = t; s.render.use_compositing = True
    except Exception as e: print("NO BLOOM", e)
    return s


# ================= clean stylised look =================
_mat = mat
def mat(color, rough=.5, metal=0., vary=0, bump=0, scale=3., sss=0.):
    return _mat(color, max(rough, .22), metal, 0, 0)
def metal(color="#C9CDD2", rough=.35): return _mat(color, rough, 1.0, 0)

PAL = {"top": ("#E6EDF4", .25, 1), "rust": ("#56687C", .45, 0), "blade": ("#C2CDD8", .3, 1), "sleeper": ("#F0E8D8", .7, 0),
       "ballast": ("#8E8A8C", .9, 0), "stone": ("#B4AFAE", .8, 0), "wheel": ("#8C9BAB", .35, .6), "tread": ("#E9EEF3", .2, 1),
       "dark": ("#2B3542", .5, 0), "axle": ("#64748A", .4, .5)}
def M(name):
    if name not in _m: _m[name] = _mat(*PAL[name], 0)
    return _m[name]


def body(m):
    side = [(-1.55, 1.05), (1.55, 1.05), (1.55, 3.3), (1.3, 3.85), (-1.3, 3.85), (-1.55, 3.3)]
    tip = [(-1.4, 10, 1.05), (1.4, 10, 1.05), (1.4, 9.95, 2.35), (1.12, 9.2, 3.8), (-1.12, 9.2, 3.8), (-1.4, 9.95, 2.35)]
    rings = [[(x, -y, z) for x, y, z in tip], [(x, -8.9, z) for x, z in side], [(x, 8.9, z) for x, z in side], tip]
    V = [v for q in rings for v in q]
    F = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(3) for j in range(6)]
    F += [(0, 5, 2, 1), (5, 4, 3, 2), (18, 19, 20, 23), (23, 20, 21, 22)]
    o = mesh("body", V, F, [m], smooth=True)
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    q = o.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method, q.angle_limit = .1, 5, "ANGLE", math.radians(12)
    o.modifiers.new("n", "WEIGHTED_NORMAL"); return o


def blob(name, balls, mats, sub=3):
    """Several smooth balls (x, y, z, r, material) as one object."""
    import bmesh
    b = bmesh.new()
    for x, y, z, r, i in balls:
        for v in bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r, matrix=Matrix.Translation((x, y, z)))["verts"]:
            for f in v.link_faces: f.material_index, f.smooth = i, True
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def rocks(y0, y1, n, x0=-3.2, x1=None, size=(.028, .046)):
    """Rounded, even pebbles, kept off the sleepers."""
    rnd = random.Random(5); protos = []
    import bmesh
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); P = [v.co.copy() for v in b.verts]; T = [tuple(v.index for v in f.verts) for f in b.faces]; b.free()
    V, F, I = [], [], []
    for _ in range(int(n * 1.05)):
        y = rnd.uniform(y0, y1); o = d(y); x = rnd.uniform(x0, 3.2 + o)
        if abs((y - .3) / .6 - round((y - .3) / .6)) * .6 < .17 and -1.4 < x < 1.4 + (o if o < 2.9 else 0): continue
        r, a = rnd.uniform(*size), rnd.uniform(0, 6.28); ca, sa = math.cos(a), math.sin(a); k = rnd.uniform(1.0, 1.35); q = len(V)
        z = -.2 - max(0, abs(x - (o if x > 1.6 else 0)) - 2.1) * .53
        for c in P: V.append((x + r * (c.x * k * ca - c.y * sa), y + r * (c.x * k * sa + c.y * ca), z + r * .7 * c.z))
        F += [tuple(q + i for i in t) for t in T]; I += [rnd.randrange(3)] * len(T)
    return mesh("rocks", V, F, [M("stone"), mat("#C8C3C0", .8), mat("#9E999B", .8)], I, True)


def _grow(k):
    rnd = random.Random(k + 3); balls = [(0, 0, .62, .23, 1)]
    for i in range(5):
        a = i * 1.257 + rnd.random(); balls.append((.15 * math.cos(a), .15 * math.sin(a), rnd.uniform(.48, .62), rnd.uniform(.13, .17), 1 + i % 2))
    balls.append((.03, 0, .82, .15, 2))
    o = blob("tree", balls, [mat("#9A6B4B", .7), mat(("#4FB062", "#5DBB63", "#45A56B", "#6CC25F")[k % 4], .75), mat(("#6CC574", "#7ACB6E", "#5DB97C", "#86D070")[k % 4], .75)])
    c = cyl(.035, .5, (0, 0, .25), o.data.materials[0], sides=20, r2=.025, bevel=0)
    bpy.ops.object.select_all(action="DESELECT"); c.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    o.location = (0, 0, -500); return o


def grass(*a, **k): pass


def hills():
    """Two rows of smooth rounded hills, paler with distance."""
    rnd = random.Random(11)
    for dist, col, hmin, hmax in ((420, "#9AD6A0", 26, 46), (620, "#A9D9D6", 60, 105)):
        m = mat(col, 1); balls = []
        for i in range(26):
            a = i / 26 * 2 * math.pi + rnd.uniform(-.06, .06); h = rnd.uniform(hmin, hmax)
            o = ball(1, (dist * math.cos(a), dist * math.sin(a), -2), m); o.scale = (dist * .17, dist * .17, h); o.visible_shadow = False


def clouds():
    rnd = random.Random(4); m = mat("#FFFFFF", 1)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#EAF5FF"), .35
    for i in range(16):
        a = i / 16 * 6.283 + rnd.uniform(-.12, .12); D = rnd.uniform(480, 560); h = rnd.uniform(130, 300); w = rnd.uniform(16, 26)
        o = blob("cloud", [(j * w * .75, 0, rnd.uniform(-.1, .25) * w, w * (1 - abs(j) * .22) * rnd.uniform(.8, 1), 0) for j in (-2, -1, 0, 1, 2)], [m])
        o.location, o.rotation_euler = (D * math.cos(a), D * math.sin(a), h), (0, 0, a + math.pi / 2); o.scale = (1, .6, .62)


_track = track
def track(*a, **k):
    st = random.getstate(); t = _track(*a, **k); random.setstate(st); return t


def world(sunset=(52, 0, -50), trees=True, y0=-90, y1=110, masts=True, green=None):
    """Bright, soft daylight over plain colours."""
    sky("#3AA5F5", "#F2FAFF", 1.0, 0)
    w = bpy.context.scene.world.node_tree; bg = next(x for x in w.nodes if x.type == "BACKGROUND"); out = next(x for x in w.nodes if x.type == "OUTPUT_WORLD")
    fill, lp, mx = w.nodes.new("ShaderNodeBackground"), w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMixShader")   # sky for the eye, near-white light for the scene
    fill.inputs[0].default_value, fill.inputs[1].default_value = rgb("#E3EAF8"), .5
    w.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); w.links.new(fill.outputs[0], mx.inputs[1]); w.links.new(bg.outputs[0], mx.inputs[2]); w.links.new(mx.outputs[0], out.inputs[0])
    sun((min(56, sunset[0]), 0, sunset[2]), 3.6, "#FFF0D8", 7)
    bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, -.9)); _give(bpy.context.object, mat("#93D268", .95)); hills(); clouds()
    v = bpy.context.scene.view_settings; v.view_transform = "Khronos PBR Neutral"; v.look = "None"; v.exposure = 0
    random.seed(8)
    if masts:
        for y in range(y0 - 192, y1 + 192, 24): mast(-4.2, y, -1)
        tube([(0, y, 6.2) for y in (-330, 330)], .018, M("dark"), False)
    if trees:
        for _ in range(120):
            y = random.uniform(y0 - 60, y1 + 120); s = random.choice((-1, 1))
            tree(s * random.uniform(11, 75) + (d(y) if s > 0 else 0), y, random.uniform(5, 8.5))


_cam2 = camera
def camera(frames, fstop=5.6, **k): return _cam2(frames, fstop, **k)
