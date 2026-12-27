"""Three places for the characters of animals.py: kitchen(), forest(), hills(). Each sets sky, light and ground at z = 0; the characters stand near (0, 0)."""
from animals import *


def _many(o, places):
    """Copies of one object that share its mesh: places are (x, y, z, turn, size)."""
    for x, y, z, a, s in places:
        q = o.copy(); bpy.context.collection.objects.link(q); q.location, q.rotation_euler, q.scale = (x, y, z), (0, 0, a), (s,) * 3
    bpy.data.objects.remove(o)


def _wood(color, scale=1.0, rough=.45):
    m = mat(color, rough, vary=.1); n, l, b = nodes(m); g = n.new("ShaderNodeNewGeometry"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2 * scale, 14 * scale, 14 * scale); w = n.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 3; w.inputs["Detail"].default_value = 6; r = n.new("ShaderNodeValToRGB")
    c = np.array(rgb(color)); r.color_ramp.elements[0].color = (*(c[:3] * .45), 1); r.color_ramp.elements[1].color = (*np.minimum(c[:3] * 1.35, 1), 1); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7
    l.new(g.outputs["Position"], mp.inputs[0]); l.new(mp.outputs[0], w.inputs["Vector"]); l.new(w.outputs[0], r.inputs[0]); [l.remove(k) for k in list(b.inputs["Base Color"].links)]; l.new(r.outputs[0], b.inputs["Base Color"]); return m


def kitchen(warm=1.0):
    """A sunny worktop: for food at size 1 (half a metre stands for a real 15 cm). Blur the back with camera(focus=...)."""
    sky("#BFD9EE", "#FFF3DF", .45, 0); top = _wood("#A8713F"); R_ = random.Random(2)
    for i in range(9): box((9, .42, .1), (0, -1.6 + i * .425, -.05), top, bevel=.012)
    y = 2.35; tile = mat("#EDE8DC", .25, vary=.08)
    for i in range(-8, 9):
        for j in range(9):
            if -1.9 < i * .5 + (j % 2) * .25 < 1.5 and j > 2: continue
            box((.485, .06, .235), (i * .5 + (j % 2) * .25, y, .12 + j * .25), tile, bevel=.012)
    fr = mat("#F6F1E6", .4, vary=.03); out = glow("#DDEBC8", 1.15 * warm); box((3.6, .02, 3.2), (-.2, y + .35, 2.35), out)
    for x in (-2.0, -.8, .4, 1.6): box((.09, .12, 3.2), (x, y, 2.35), fr, bevel=.01)
    for z in (.78, 1.85): box((3.7, .16, .1), (-.2, y - .02, z), fr, bevel=.01)
    pot, green = mat("#B9603A", .7), [mat(c, .5, vary=.2, sss=.1) for c in ("#4E8A24", "#79A83A")]
    for x, s in ((-1.05, 1.0), (1.0, 1.25)):
        cyl(.17 * s, .32 * s, (x, 1.9, .16 * s), pot, r2=.22 * s, bevel=.01); g = random.Random(int(x * 10))
        for i in range(34): a, h, q = g.uniform(0, 6.28), g.uniform(.2, .62) * s, g.uniform(.05, .3) * s; leaf([(x, 1.9, .3 * s), (x + math.sin(a) * q * .5, 1.9 - math.cos(a) * q * .5, .3 * s + h * .7), (x + math.sin(a) * q, 1.9 - math.cos(a) * q, .3 * s + h)], .035 * s, green[i % 2])
    for x, h, c in ((-.35, .55, "#C98A3A"), (.02, .42, "#8A3A22"), (-1.6, .6, "#D8C08A")): cyl(.15, h, (x, 2.0, h / 2), glass("#E8F4F4", .25)); cyl(.135, h * .62, (x, 2.0, h * .31), mat(c, .8, vary=.4)); cyl(.155, .07, (x, 2.0, h + .03), mat("#8A5A34", .6), bevel=.01)
    box((1.15, .75, .06), (1.35, .75, .03), _wood("#C99458", 1.6), bevel=.03); lamp((-2.6, 1.0, 3.0), (0, 0, .3), 230 * warm, .8, "#FFE3B0"); lamp((-1.4, -2.8, 2.2), (0, 0, .35), 95, 1.4, "#FFF0DC"); lamp((2.4, -2.0, 1.3), (0, 0, .35), 26, 1.8, "#E4EEFF")


def _crown(r, seed, cols, n=2600, size=.075):
    """A ball of leaves as one mesh."""
    g = np.random.default_rng(seed); c = g.normal(0, 1, (11, 3)); c = c / np.linalg.norm(c, axis=1, keepdims=True) * r * .62 * (1, 1, .62); k = g.integers(0, 11, n); d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); p = c[k] + d * r * .5 * g.uniform(.86, 1.05, (n, 1)); a = np.cross(d, g.normal(0, 1, (n, 3))); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); s = size * g.uniform(.7, 1.3, (n, 1)); t = a * .8 + d * .5
    v = np.stack([p - t * s, p + b * s * .5, p + t * s, p - b * s * .5], 1).reshape(-1, 3); f = np.arange(n * 4).reshape(n, 4); m = painted(.55, .0); o = mesh("crown", v, f, m, smooth=False); q = lin(cols[0]) + (lin(cols[1]) - lin(cols[0])) * np.clip(g.uniform(-.2, .7, (n, 1)) + p[:, 2:] / r * .5, 0, 1); colours(o, np.repeat(q, 4, 0)); inner = blob([(*x, r * .47) for x in c], mat(cols[0], .9)); inner.parent = o; return o


def forest(path_=True):
    """A deep green wood with a clearing, for animals about 1 m tall."""
    R_ = random.Random(5); g = np.random.default_rng(5); sky("#9FD3C0", "#F4F6C8", .55, 0); gr = ground("#4C7426", bump=.3); track = lambda y: .35 * math.sin(y * .5)
    if path_: o = mesh("path", np.array([(track(y) + s * (.62 + .08 * math.sin(y * 5 + s)), y, .006) for y in np.linspace(-4, 14, 60) for s in (-1, 1)]), np.array([(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(59)]), mat("#A67C4E", .95, vary=.3, bump=.4, scale=5))
    n = 42000; p = np.stack([g.uniform(-4.2, 4.2, n), g.uniform(-2.6, 7, n), np.zeros(n)], 1); p = p[(np.abs(p[:, 0] - .35 * np.sin(p[:, 1] * .5)) > .62 + g.uniform(-.12, .1, n)) | (not path_)]; n = len(p); h = g.uniform(.05, .13, n); b = np.stack([g.normal(0, .035, n), g.normal(0, .035, n), h], 1); u = np.linspace(0, 1, 5)[None, :, None]; P = p[:, None] + b[:, None] * u + b[:, None] * (1, 1, 0) * u * u
    for i, c in enumerate(("#5F9A2A", "#7DB53A", "#457A22")): strands("grass", P[i::3], np.linspace(.0042, .0006, 5), mat(c, .6, vary=.1, sss=.05))
    bark = mat("#6B4A30", .9, vary=.35, bump=.8, scale=7); crowns = [_crown(1.5, i, c) for i, c in enumerate((("#24541C", "#6FA834"), ("#1F4E2A", "#5C9A3A"), ("#2E6A2A", "#8ABF4A")))]; spots = [[], [], []]
    for x, y, s in [(-2.5, 2.2, 1.0), (2.7, 2.9, 1.1), (-3.6, 4.8, 1.15), (3.9, 5.2, 1.2), (-1.7, 7.5, 1.1), (1.9, 8.2, 1.2), (-5, 8, 1.3), (5.4, 9, 1.3), (-3, 11, 1.4), (.2, 12.5, 1.4), (3.4, 12, 1.4), (-6.5, 12.5, 1.5), (6.8, 13, 1.5)]:
        H = R_.uniform(2.5, 3.2) * s; tube([(x, y, -.1), (x + R_.uniform(-.1, .1), y, H * .5), (x + R_.uniform(-.2, .2), y, H)], .19 * s, bark)
        for a in range(5): q = a * 1.256 + R_.random(); rope((x + math.cos(q) * .42 * s, y + math.sin(q) * .42 * s, -.05), (x, y, .5 * s), .07 * s, bark)
        for dx, dz, k in ((0, .7, 1.0), (-1.0, .1, .75), (1.0, .2, .78)): spots[R_.randrange(3)].append((x + dx * s, y + R_.uniform(-.3, .3), H + dz * s, R_.uniform(0, 6), k * s))
    for c, w in zip(crowns, spots):
        for q in w:
            k = c.copy(); bpy.context.collection.objects.link(k); k.location, k.rotation_euler, k.scale = q[:3], (0, 0, q[3]), (q[4],) * 3
            i_ = c.children[0].copy(); bpy.context.collection.objects.link(i_); i_.parent = k
        for ch in list(c.children): bpy.data.objects.remove(ch)
        bpy.data.objects.remove(c)
    far = _crown(1.5, 21, ("#2F6A3A", "#8FBF5A"), 2200, .12); [bpy.data.objects.remove(c) for c in list(far.children)]; _many(far, [(x, y, z, R_.uniform(0, 6), R_.uniform(1.2, 1.9)) for x, y, z in [(i * 1.7 - 9, 15 + (i % 3), .8 + (i % 2) * 2.6) for i in range(12)] + [(i * 1.9 - 9, 17, 5.2) for i in range(11)]])
    bush = _crown(.55, 9, ("#2A5F1E", "#7FB83C"), 1100, .06); w = [(x, y, .22, R_.uniform(0, 6), R_.uniform(.7, 1.3)) for x, y in ((-1.7, 1.6), (1.8, 1.9), (-2.4, .9), (2.6, 1.2), (-2.0, 3.4), (2.2, 4.0), (-3.2, 2.6), (3.3, 3.2))]; [bpy.data.objects.remove(c) for c in list(bush.children)]; _many(bush, w)
    for i in range(70):                                       # flowers beside the path
        y = R_.uniform(-1.2, 3.6); x = track(y) + R_.choice((-1, 1)) * R_.uniform(.75, 2.2); z = R_.uniform(.10, .22); s = R_.uniform(.022, .036); rope((x, y, 0), (x, y, z), .004, bark if i % 9 == 0 else mat("#5F9A2A", .6)) ; c = mat(("#FFFFFF", "#F39A2B", "#F0C22E", "#8E6BD0", "#E8668A")[i % 5], .6, vary=.05, sss=.1); a = np.linspace(0, 2 * math.pi, 41)[:-1]; rr = s * (.55 + .45 * np.abs(np.cos(a * 2.5)))
        mesh("flower", np.concatenate([[[x, y - .004, z]], np.stack([x + rr * np.cos(a), y - .012 - rr * .1, z + rr * np.sin(a)][:1] + [np.full(40, y - .012) + 0, z + rr * np.sin(a)], 1)]), np.array([(0, i_ + 1, (i_ + 1) % 40 + 1, -1) for i_ in range(40)]), c); ball(s * .26, (x, y - .016, z), mat("#F2B51E", .7))
    rk = mat("#8C8F86", .9, vary=.3, bump=.6, scale=6); [blob([(x + R_.uniform(-.08, .08), y + R_.uniform(-.08, .08), .04, R_.uniform(.08, .16)) for _ in range(4)], rk) for x, y in ((-1.15, .8), (1.3, 1.0), (1.0, 2.8), (-1.25, 2.5))]
    lamp((-2.4, -3.2, 3.6), (0, 0, .6), 210, 1.4, "#FFF0D2"); lamp((2.2, 2.4, 3.6), (0, 0, .6), 260, .8, "#FFF2B8"); lamp((-2.2, 2.0, 2.8), (0, 0, .6), 120, .9, "#FFF6CC"); lamp((3, -2.6, 1.4), (0, 0, .5), 40, 2, "#DDF0FF"); sun((38, 0, 150), 2.2, "#FFF0C0", 4)


def hills():
    """Bright green hills with round trees and a turquoise sky, for smooth toy-like animals."""
    sky("#12B4DC", "#A5EDF6", .75, 0); R_ = random.Random(3); G = mat("#6CC41E", .85, vary=.12, bump=.25, scale=9); ground("#66BE1C", bump=.25, scale=9)
    for x, y, r, h in ((-6, 15, 7, 2.6), (6, 17, 8, 3.0), (0, 24, 12, 3.4), (-14, 20, 9, 3.6), (14, 22, 9, 3.4)): o = ball(1, (x, y, -.25), G); o.scale = (r, r * .7, h)
    trunk = mat("#8A5A34", .8, vary=.25, bump=.4, scale=6)
    for i, (x, y, s) in enumerate([(-2.3, 3.6, 1.0), (2.6, 4.6, 1.15), (-4.8, 8, 1.3), (5.2, 9, 1.4), (.9, 11, 1.0), (-1.6, 13, 1.1)]):
        m = mat(("#3FA02A", "#7C4FC0", "#58B02A", "#2F9238", "#E0A21E", "#46A62C")[i], .6, vary=.12, sss=.08); tube([(x, y, -.1), (x + .1 * s, y, 1.0 * s), (x, y, 2.0 * s)], .17 * s, trunk); [ball(r * s, (x + dx * s, y + dy * s, (2.1 + dz) * s), m) for dx, dy, dz, r in ((0, 0, .45, .72), (-.62, 0, .1, .55), (.62, 0, .15, .56), (-.3, -.35, .2, .52), (.35, -.3, .6, .5), (0, .2, .95, .5), (-.55, .1, .65, .45))]
    cl = mat("#FFFFFF", .9, vary=0, sss=.1); nodes(cl)[2].inputs["Emission Color"].default_value = (1, 1, 1, 1); nodes(cl)[2].inputs["Emission Strength"].default_value = .35
    for x, z, s in ((-7, 12.5, 1.0), (5, 14.5, 1.2), (0, 18, .9), (12, 11.5, 1.0), (-14, 17, 1.2)): blob([(x + dx * s, 34, z + dz * s, r * s) for dx, dz, r in ((0, 0, 1.0), (1.2, -.15, .75), (-1.2, -.2, .7), (2.1, -.35, .45), (.5, .5, .75))], cl, .12)
    for i in range(16): x, y = R_.choice((-1, 1)) * R_.uniform(1.1, 3.6), R_.uniform(.4, 4); [leaf([(x, y, 0), (x + dx * .4, y, .13), (x + dx, y, .20)], .012, G) for dx in (-.09, -.03, .04, .10)]
    st = mat("#A9A49A", .85, vary=.25, bump=.5, scale=6); [blob([(x + R_.uniform(-.15, .15), y, .1, R_.uniform(.16, .3)) for _ in range(4)], st) for x, y in ((-1.6, 2.4), (2.1, 2.9))]
    sun((48, 0, -40), 3.4, "#FFF3D8", 3); lamp((-1.8, -3, 2.4), (0, 0, .6), 70, 1.6, "#FFFFFF"); lamp((2, 2, 2.6), (0, 0, .6), 90, 1, "#CFF6FF")
