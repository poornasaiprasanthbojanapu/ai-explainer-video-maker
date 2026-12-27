"""Cartoon animals and living food of our own design, in the look of an animated film. Nothing in it needs a credit line.
c = animal("rabbit", at=(0, 0, 0))   or   food("tomato")   then feel(), say(), wink(), look(), and key() on the handles (see Critter)."""
from star import *


class Critter:
    """Handles to turn with key(), rotation in degrees: .root .head .arm_l .arm_r .fore_l .fore_r .leg_l .leg_r .tail .ear_l .ear_r (l is the left of
    the picture; an animal on four legs has .leg_l .leg_r in front and .hind_l .hind_r behind). The face: feel(), say(), wink(), look()."""


# upper lid, lower lid (degrees, more is wider open), brow height, brow tilt (plus is sad), mouth open, smile
FEEL = {"calm": (50, 44, 0, 0, 0, .35), "happy": (58, 34, .3, 4, .75, 1), "laugh": (4, 12, .4, 6, 1, 1), "scared": (72, 55, .8, 20, .7, -.7), "sad": (24, 38, .1, 26, .12, -1),
        "angry": (20, 26, -.6, -24, .25, -.7), "sly": (12, 24, .1, -8, 0, .9), "shock": (74, 60, 1, 6, 1.1, -.1), "sleep": (-14, 14, 0, 4, 0, .5)}


def front(f, x, z, y0=-1.2, y1=.6):
    """The first point of the shape seen from the front at (x, z)."""
    y = np.linspace(y0, y1, 1400, dtype=np.float32); d = f(np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1)); i = np.argmax(d < 0)
    return float(y[i]) if d[i] < 0 else None


def pivot(objs, at, parent=None):
    g = group(objs, at)
    if parent: bpy.context.view_layer.update(); g.parent = parent; g.matrix_parent_inverse = parent.matrix_world.inverted()
    bpy.context.view_layer.update(); return g


def fur(o, colour, length, comb=(0, .3, -1), n=30000, r=.0007, lift=.55, seed=1, clump=.2, droop=0, locks=0, wave=0):
    """Strands on an object. colour(points), length(points) in metres (0 is bare), comb: direction, or a function of the points."""
    R_ = np.random.default_rng(seed); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    t = np.empty(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); e.to_mesh_clear(); A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; nr = np.cross(B - A, C - A); ar = np.linalg.norm(nr, axis=1); nr /= np.maximum(ar, 1e-12)[:, None]
    nv = np.zeros_like(v); [np.add.at(nv, t[:, i], nr) for i in range(3)]; nv /= np.maximum(np.linalg.norm(nv, axis=1, keepdims=True), 1e-9)
    i = R_.choice(len(t), n, p=ar / ar.sum()); a, b = R_.random((2, n)); q = a + b > 1; a[q], b[q] = 1 - a[q], 1 - b[q]; w = np.stack([1 - a - b, a, b], 1)[..., None]; p = (v[t[i]] * w).sum(1); N = (nv[t[i]] * w).sum(1)
    le = np.asarray(length(p) if callable(length) else np.full(n, length), "f4"); ok = le > .0015; p, N, le = p[ok], N[ok], le[ok]; n = len(p); d = np.asarray(comb(p) if callable(comb) else np.tile(comb, (n, 1)), "f4"); d = d - N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    s = N * lift + d; s /= np.linalg.norm(s, axis=1, keepdims=True); s += R_.normal(0, .16, (n, 3)); le = le * R_.uniform(.6, 1.1, n); u = np.linspace(0, 1, 5)[None, :, None]; P = p[:, None] + (s[:, None] * u + d[:, None] * u * u * .35 - N[:, None] * u * u * lift * .35) * le[:, None, None]
    if clump:
        k = R_.choice(n, locks or max(20, n // 26), replace=False); near = np.concatenate([((p[j:j + 2000, None] - p[k][None]) ** 2).sum(-1).argmin(1) for j in range(0, n, 2000)]); P += (P[k][near] - P) * u ** 1.4 * clump
        if wave: ph = R_.random((len(k), 1, 3)) * 6.28; P += (np.sin(u * 5.5 + ph[near]) - np.sin(ph[near])) * u * wave
    if droop: P[..., 2] -= (u[..., 0] ** 2) * le[:, None] * droop
    c = bpy.data.hair_curves.new("fur"); c.add_curves([5] * n); c.attributes["position"].data.foreach_set("vector", P.astype("f4").ravel()); at = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); at.data.foreach_set("value", np.tile(np.linspace(r, r * .25, 5).astype("f4"), n))
    k = np.ones((n, 4), "f4"); k[:, :3] = colour(p) * R_.uniform(.88, 1.1, (n, 1)); c.attributes.new("col", "FLOAT_COLOR", "CURVE").data.foreach_set("color", k.ravel())
    m = bpy.data.materials.new("fur"); m.use_nodes = True; x, l, b = nodes(m); g = x.new("ShaderNodeAttribute"); g.attribute_name = "col"; l.new(g.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .62; b.inputs["Specular IOR Level"].default_value = .25; b.inputs["Sheen Weight"].default_value = .15
    c.materials.append(m); h = bpy.data.objects.new("fur", c); bpy.context.collection.objects.link(h); h.matrix_world = o.matrix_world; return h


def _eye(c, ec, er, iris, skin, s, wide=.80, slit=False, liner=False):
    """A ball with a painted iris, and two lids that turn round it."""
    n1, n2 = 60, 72; th = np.linspace(0, math.pi, n1 + 1)[1:-1]; ph = np.linspace(0, 2 * math.pi, n2, endpoint=False); a, p = [q.ravel() for q in np.meshgrid(th, ph, indexing="ij")]; a = np.append(a, [0, math.pi]); p = np.append(p, [0, 0])
    v = np.stack([np.sin(a) * np.cos(p), -np.cos(a), np.sin(a) * np.sin(p)], 1); i = np.arange((n1 - 1) * n2).reshape(n1 - 1, n2); N = i.size; f = np.stack([i[:-1], i[1:], np.roll(i[1:], -1, 1), np.roll(i[:-1], -1, 1)], -1).reshape(-1, 4); f = np.concatenate([f, [[N, i[0, j], i[0, (j + 1) % n2], -1] for j in range(n2)], [[N + 1, i[-1, (j + 1) % n2], i[-1, j], -1] for j in range(n2)]])
    st = lambda x, e0, e1: np.clip((x - e0) / (e1 - e0), 0, 1)[:, None]; u = a / wide; pu = np.sqrt((v[:, 0] * (3.2 if slit else 1)) ** 2 + (v[:, 2] * (.8 if slit else 1)) ** 2) / wide
    ir = lin(iris) * (.75 + .9 * np.clip(-np.sin(p), 0, 1) + .25 * np.sin(p * 31 + 2 * np.sin(p * 9)))[:, None]; col = np.array([.004, .003, .003]) * (1 - st(pu, .5, .56)) + ir * st(pu, .5, .56); col = col * (1 - .85 * st(u, .84, .97)); col = col * (1 - st(u, .97, 1.05)) + np.array([.86, .84, .82]) * st(u, .97, 1.05)
    m = painted(.3, .0, 0, 60, 1); nodes(m)[2].inputs["Coat Roughness"].default_value = .02; ca, sa = math.cos(s * .09), math.sin(s * .09); v = np.stack([v[:, 0] * ca + v[:, 1] * sa, v[:, 1] * ca - v[:, 0] * sa, v[:, 2]], 1); ball_ = mesh("eye", np.array(ec) + v * er * .985, f, m); colours(ball_, col); e = pivot([ball_], ec); lids = []
    for up in (1, -1):
        t = np.linspace(0, math.pi, 25); q = np.linspace(0, math.pi, 41); T, Q = np.meshgrid(t, q, indexing="ij"); w = np.stack([np.cos(Q), -np.sin(Q) * np.cos(T), up * np.sin(Q) * np.sin(T)], -1).reshape(-1, 3); k = np.arange(25 * 41).reshape(25, 41)
        g = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); g = g if up > 0 else g[:, ::-1]; o = mesh("lid", np.array(ec) + w * er * (1.035 if up > 0 else 1.03), g, skin, sub=1); so = o.modifiers.new("thick", "SOLIDIFY"); so.thickness, so.offset = er * .11, 1; o.modifiers.move(1, 0); lids.append(pivot([o], ec))
    if liner:                                                      # a dark edge on the lids
        for g in lids: g.children[0].data.materials.append(mat("#2A1710", .5, vary=0)); [setattr(q, "material_index", 1) for q in g.children[0].data.polygons if q.vertices[0] < 41 * 2 or q.vertices[0] >= 41 * 22]
    c.eyes.append(e); c.lids.append((lids[0], lids[1])); return [e, *lids]


def _brow(c, f, x, z, w, r, color, s, furry):
    pts = []
    for k in np.linspace(-1, 1, 7):
        xx, zz = s * (x + k * w), z + w * .28 * (1 - k * k) - .06 * w * k; y = front(f, xx, zz)
        while y is None: zz -= .004; y = front(f, xx * .98, zz)
        pts.append((xx, y - r * .35, zz))
    o = carve(lambda P: path(P, pts, [r * q for q in (.75, 1, 1.05, 1, .85, .65, .4)], .01) , np.min(pts, 0) - 2 * r, np.max(pts, 0) + 2 * r, r * .22, mat(color, .6, vary=.05)); objs = [o]
    if furry: objs.append(fur(o, lambda p: np.tile(lin(color), (len(p), 1)), r * 1.5, (s, 0, .25), 1500, .0006, .5))
    g = pivot(objs, pts[3]); c.brows.append((g, s, w)); return g


def _mouth(o, mz, my, mw, mh, curve, depth, chin):
    """Shape keys: shut closes the mouth, smile lifts or drops its corners."""
    v = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); x, y = v[:, 0], v[:, 1]; line = mz + curve * x * x / mw; d = v[:, 2] - line; h = 2 * mh * np.sqrt(np.clip(1 - (x / mw) ** 2, 0, 1)); wy = np.clip((my + depth * 1.6 - y) / (depth * .6), 0, 1)
    o.shape_key_add(name="Basis"); a = v.copy(); low = np.where(d > 0, 0, np.where(d > -h, -d * .96, h * .96 * np.exp(-(np.minimum(d + h, 0) / chin) ** 2 / 2))); a[:, 2] += low * wy; k = o.shape_key_add(name="shut"); k.data.foreach_set("co", a.astype("f4").ravel()); k.slider_min, k.slider_max = -.3, 1
    b = v.copy(); g = np.exp(-((np.abs(x) - mw * .95) / (mw * .5)) ** 2) * np.exp(-(d / (mw * .55)) ** 2) * wy; b[:, 2] += g * mw * .34; b[:, 0] += np.sign(x) * g * mw * .16; k = o.shape_key_add(name="smile"); k.data.foreach_set("co", b.astype("f4").ravel()); k.slider_min, k.slider_max = -1.2, 1.2
    return o.data.shape_keys.key_blocks


def _inside(mz, my, mw, mh, depth, teeth):
    out = [carve(lambda P: egg(P, (0, my + depth * .55, mz - 2.05 * mh), (mw * .62, depth * .5, mh * .75)), (-mw, my - .02, mz - 4 * mh), (mw, my + 1.5 * depth, mz + .01), mw * .05, mat("#D8505A", .35, vary=.02, sss=.1))]; w = mat("#FBF6EA", .2, vary=.01, sss=.05)
    if teeth == "two": out += [box((mw * .27, mw * .09, mw * .40), (sx * mw * .145, my + depth * .28, mz - mw * .13), w, bevel=mw * .05) for sx in (-1, 1)]
    if teeth == "row": out += [box((mw * .23, mw * .10, mw * .25), (mw * .245 * i, my + depth * (.24 + .05 * i * i), mz - mw * .05), w, bevel=mw * .05) for i in (-2, -1, 0, 1, 2)]
    if teeth == "fangs": out += [cyl(mw * .09, mw * .30, (sx * mw * .5, my + depth * .42, mz - mw * .15), w, r2=mw * .015, sides=16) for sx in (-1, 1)]; [setattr(o, "rotation_euler", (math.pi, 0, 0)) for o in out[1:]]
    return out


def _tongue(c, o, z):
    g = pivot([o], (0, 0, z)); f = g.driver_add("scale", 2).driver; v = f.variables.new(); v.name = "s"; v.targets[0].id_type = "KEY"; v.targets[0].id = c.keys["shut"].id_data; v.targets[0].data_path = 'key_blocks["shut"].value'; f.expression = "max(.02, 1 - s * 1.1)"; return g


def feel(c, frame, mood, fast=5):
    """Change the face to a mood (a name from FEEL or six numbers) so that it is complete at `frame`."""
    up, lo, bz, bt, op, sm = FEEL[mood] if isinstance(mood, str) else mood; c.open.append((frame, op)); c.lid.append((frame, up, lo)); first = not c.brow_at; c.brow_at.append(frame); k = [frame] if first else [frame - fast, frame]
    def put(q, prop, now):
        old = c.now.get((q.as_pointer(), prop), now); [key_(q, prop, f, v) for f, v in zip(k, [now] if first else [old, now])]; c.now[(q.as_pointer(), prop)] = now
    for a, b in c.lids: put(a, "rx", -up); put(b, "rx", lo)
    for g, s, w in c.brows: put(g, "dz", bz * w * .55); put(g, "ry", s * bt)
    put(c.keys["shut"], "value", 1 - op); put(c.keys["smile"], "value", sm)


def key_(q, prop, f, v):
    if prop == "value": q.value = v; q.keyframe_insert("value", frame=f); return
    if prop == "dz": q.delta_location[2] = v; q.keyframe_insert("delta_location", index=2, frame=f); return
    i = 0 if prop == "rx" else 1; q.rotation_euler[i] = math.radians(v); q.keyframe_insert("rotation_euler", index=i, frame=f)


def say(c, a, b):
    """The mouth moves as in speech from frame a to b."""
    op = [o for f, o in sorted(c.open) if f <= a][-1]
    for i, f in enumerate(range(a, b + 1, 3)): key_(c.keys["shut"], "value", f, 1 - (.1, .7, .3, .9, .2, .6, .85, .35)[i % 8])
    key_(c.keys["shut"], "value", b + 3, 1 - op)


def wink(c, *frames):
    """Blink at these frames."""
    for f in frames:
        _, up, lo = [q for q in sorted(c.lid) if q[0] <= f][-1]
        for a, b in c.lids:
            for t, u, w in ((f - 2, up, lo), (f, -13, 14), (f + 1, -13, 14), (f + 4, up, lo)): key_(a, "rx", t, -u); key_(b, "rx", t, w)


def look(c, frames):
    """Turn the eyes: look(c, [(1, 0, 0), (20, 25, -5)]) is degrees to the right of the picture and up."""
    for e in c.eyes: key(e, "rotation_euler", [(f, (-u, 0, r)) for f, r, u in frames])


# skull half sizes, cheeks (x, z, r), snout (length, width, height, z), puffs, eye (x, z, r), nose (half width, colour), mouth (width, height, drop below the nose), ears, teeth
HEADS = {"rabbit": dict(skull=(.185, .175, .185), cheek=(.095, -.085, .105), snout=(.055, .085, .065, -.075), eye=(.084, .025, .068), nose=(.020, "#E58E93"), mouth=(.052, .021, .034), ear="long", teeth="two"),
         "cat": dict(skull=(.205, .17, .165), cheek=(.115, -.075, .10), snout=(.05, .08, .055, -.07), eye=(.090, .018, .071), nose=(.019, "#D9777F"), mouth=(.066, .021, .030), ear="point", teeth="fangs"),
         "lion": dict(skull=(.150, .170, .168), cheek=(.078, -.070, .078), snout=(.115, .080, .066, -.088), eye=(.067, .034, .0385), nose=(.040, "#7A4238"), mouth=(.070, .019, .052), ear="round", teeth="fangs"),
         "bear": dict(skull=(.200, .180, .180), cheek=(.105, -.08, .11), snout=(.095, .085, .075, -.07), eye=(.082, .032, .052), nose=(.038, "#2A1D1A"), mouth=(.066, .021, .045), ear="round", teeth="row"),
         "fox": dict(skull=(.175, .165, .155), cheek=(.095, -.07, .095), snout=(.165, .055, .050, -.07), eye=(.080, .024, .057), nose=(.022, "#231A18"), mouth=(.050, .018, .030), ear="point", teeth="fangs"),
         "rat": dict(skull=(.150, .165, .150), cheek=(.075, -.06, .085), snout=(.185, .058, .052, -.05), eye=(.066, .050, .059), nose=(.027, "#3A2422"), mouth=(.052, .018, .034), ear="dish", teeth="two")}
# coat, light parts, inner ear, iris, brow
COATS = {"rabbit": ("#F1EDE8", "#FFFFFF", "#F2A6A2", "#6B3E1E", "#B9AFA8"), "cat": ("#E08A3C", "#FFF1DC", "#F0A79B", "#5FA83A", "#8A4A1C"), "lion": ("#D99A45", "#F6DDB0", "#C98A5A", "#8A4B16", "#6E3A17"),
         "bear": ("#7A4A2B", "#C99B6C", "#B98362", "#4A2A16", "#3E2414"), "fox": ("#D9682A", "#FFF3E2", "#3A2420", "#7A4A16", "#5A2612"), "rat": ("#6E7F92", "#C9D3DC", "#F0A9A4", "#7A4A20", "#3E4854")}


def animal(kind="rabbit", at=(0, 0, 0), size=1.0, furry=True, legs=None, coat=None, mood="calm", turn=0):
    """kind: rabbit, cat, lion, bear, fox, rat. legs: 2 or 4 (lion and fox stand on four). furry=False is the smooth toy look, quicker to draw.
    coat: colours (coat, light parts, inner ear, iris, brows). About 1 m tall at size 1, facing -Y."""
    H, K = HEADS[kind], coat or COATS[kind]; four = (legs or (4 if kind in ("lion", "fox") else 2)) == 4; c = Critter(); c.eyes, c.lids, c.brows, c.open, c.lid, c.brow_at, c.now = [], [], [], [], [], [], {}; c.kind = kind
    main, pale, pink = lin(K[0]), lin(K[1]), lin(K[2]); hz = np.array([0, -.44, .80] if four else [0, -.01, .80], "f4"); neck = hz + V(0, .06, -.15); sk, ck, sn, ey = H["skull"], H["cheek"], H["snout"], H["eye"]; w, h = sn[1], sn[2]; tip = -sk[1] * .92 - sn[0]; nz = sn[3] + h * .55
    # ---- head, around its own middle
    mz0 = sn[3] - H["mouth"][2] - h * .1
    def solid(P):
        Q = side(P); d = egg(Q, (0, 0, 0), sk); d = mix(d, orb(Q, (ck[0], -sk[1] * .42, ck[1]), ck[2]), .07); d = mix(d, rod(P, (0, -sk[1] * .5, sn[3]), (0, tip + h, sn[3]), h * 1.15, h * .92), .06)
        if kind == "lion":                                    # broad bridge of the nose, brow ridge, strong chin
            d = mix(d, rod(Q, (.020, -.135, .050), (.026, tip + h * .55, nz - .012), .034, .031), .035); d = mix(d, rod(Q, (.030, -.150, .078), (.100, -.118, .070), .021, .016), .03); d = mix(d, egg(P, (0, tip + .085, mz0 - .040), (.046, .055, .034)), .05)
        return mix(d, egg(Q, (w * .42, tip + h * .55, sn[3] - h * .10), (w * .55, h * .75, h * .62)), .018)
    mz = sn[3] - H["mouth"][2] - h * .1; mw, mh = H["mouth"][:2]; chinf = lambda P: mix(solid(P), egg(P, (0, tip + h * (1.55 if kind == "lion" else 1.15), mz - 2.1 * mh), (mw * .78, h * .8, mh * 1.8)), .045); my = front(chinf, 0, mz - mh) ; depth = max(.05, sn[0] * .7 + .02); curve = .28
    es = []; ex, ez, er = ey; fy = front(solid, ex, ez); ec = (ex, fy + er * .52, ez)
    cav = lambda P: egg(P - np.stack([0 * P[..., 0], 0 * P[..., 0], curve * P[..., 0] ** 2 / mw], -1), (0, my + depth * .25, mz - mh), (mw, depth, mh)); head = lambda P: cut(cut(mix(chinf(P), orb(side(P), (ex, ec[1] + er * .12, ez), er * 1.02), .03), orb(side(P), ec, er * .99), .006), cav(P), .006)
    snap = lambda p, e0, e1: np.clip((p - e0) / (e1 - e0), 0, 1)
    def coatc(p):                                              # p around the middle of the head
        a = np.abs(p[:, 0]); lt = snap(-p[:, 1], sk[1] * .55, sk[1] * .85) * snap(-p[:, 2], -.0 if kind in ("lion", "bear", "rabbit") else .01, .045) * snap(-a, -ck[0] * 1.25, -ck[0] * .8); k = main * (1 - lt[:, None]) + pale * lt[:, None]
        if kind == "cat": st = (np.sin(a * 95) > .45) * snap(p[:, 2], .07, .10); st = np.maximum(st, (np.sin(p[:, 2] * 105) > .5) * snap(a, .13, .15) * (p[:, 2] < .03)); k = k * (1 - .5 * st[:, None])
        return k
    def headc(p):
        k = coatc(p); e = cav(p.astype("f4")); t = snap(-e, -.0035, -.0005)[:, None]; return k * (1 - t) + lin("#5A1218") * t
    skin = painted(.72 if furry else .42, .12, .12 if furry else 0, 120); lo, hi = (-.27, tip - .04, -.27), (.27, sk[1] + .04, sk[2] + .03); o = carve(head, lo, hi, .0055, skin, headc); c.keys = _mouth(o, mz, my, mw, mh, curve, depth, max(.03, 2.6 * mh)); parts = [o]
    ins = _inside(mz, my, mw, mh, depth, H["teeth"]); parts += [_tongue(c, ins[0], mz)] + ins[1:]; nw, nc = H["nose"]; ny = front(solid, 0, nz); parts.append(carve(lambda P: mix(egg(side(P), (nw * .42, ny + nw * .1, nz + nw * .12), (nw * .62, nw * .55, nw * .5)), egg(P, (0, ny + nw * .15, nz - nw * .35), (nw * .42, nw * .45, nw * .5)), nw * .5), (-nw * 1.4, ny - nw * 1.2, nz - nw * 1.4), (nw * 1.4, ny + nw * 1.2, nz + nw * 1.2), nw * .06, mat(nc, .34, vary=.03, sss=.05)))
    if kind != "rat":                                          # the line from the nose to the mouth
        q = [(0, front(solid, 0, z_) + .0012, z_) for z_ in np.linspace(nz - nw * .75, mz + .002, 7)]; parts.append(tube(q, .0022, mat("#4A2A22" if kind != "rabbit" else "#C98A8A", .7, vary=0)))
    lidm = mat(K[0], .6 if furry else .42, vary=.03, sss=.1)
    for s in (-1, 1): parts += _eye(c, (s * ex, ec[1], ez), er, K[3], lidm, s, slit=kind == "cat", liner=kind in ("lion", "fox"))
    c.brows_at = ez + er * 1.45
    for s in (-1, 1): parts.append(_brow(c, solid, ex * 1.0, c.brows_at, er * .72, er * .13, K[4], s, furry))
    if furry:
        near = lambda p: np.sqrt((p[:, 0] / (mw * 1.35)) ** 2 + ((p[:, 1] - my) / .09) ** 2 + ((p[:, 2] - mz + mh) / (mh * 3.2)) ** 2); eyes = lambda p: np.sqrt((np.abs(p[:, 0]) - ex) ** 2 + (p[:, 2] - ez) ** 2 + (p[:, 1] - ec[1]) ** 2)
        base = {"rabbit": .026, "cat": .020, "lion": .013, "bear": .026, "fox": .020, "rat": .013}[kind]
        ln = lambda p: base * (.35 + .65 * snap(p[:, 1], tip + .03, -.03)) * snap(near(p), .95, 1.5) * snap(eyes(p), er * 1.12, er * 1.5) * (np.linalg.norm(p - V(0, ny, nz), axis=1) > nw * 1.15); away = lambda p: np.stack([p[:, 0] * 3, np.full(len(p), .8), (p[:, 2] - .0) * 2.0 - .25], 1)
        parts.append(fur(o, coatc, ln, away, 85000, .0006, clump=.18))
        if kind == "fox": parts.append(fur(o, coatc, lambda p: .055 * snap(np.abs(p[:, 0]), .12, .16) * snap(-p[:, 2], .0, .05), lambda p: np.stack([np.sign(p[:, 0]), .3 + 0 * p[:, 0], -.6 + 0 * p[:, 0]], 1), 30000, .0005))
    if kind in ("rabbit", "cat", "lion", "rat"):               # whiskers
        R_ = np.random.default_rng(4); Q = []
        for s in (-1, 1):
            for i in range(5):
                z0 = sn[3] - h * .1 + (i - 2) * .009; y0 = front(solid, s * w * .62, z0) or tip + h; e = V(s * R_.uniform(.13, .17), .035, (i - 2) * .022 - .008); Q.append([V(s * w * .62, y0, z0) + e * t + V(0, 0, -.03) * t * t for t in np.linspace(0, 1, 8)])
        parts.append(strands("whiskers", np.array(Q), np.linspace(.0009, .0002, 8), mat("#FFFFFF" if kind != "rabbit" else "#D8D2CC", .4, vary=0)))
    c.head = pivot(parts, (0, .05, -.15))
    # ---- ears
    kind_e = H["ear"]; ears = []
    for s in (-1, 1):
        if kind_e == "long": b, t_, ew, ed = (s * .075, .02, sk[2] * .80), (s * .135, .05, sk[2] * .8 + .30), .052, .022
        elif kind_e == "point": b, t_, ew, ed = (s * .125, .02, sk[2] * .60), (s * .175, .02, sk[2] * .6 + .145), .062, .026
        elif kind_e == "dish": b, t_, ew, ed = (s * .10, .03, sk[2] * .62), (s * .205, .04, sk[2] * .62 + .115), .082, .018
        else: b, t_, ew, ed = ((s * .135, .03, sk[2] * .58), (s * .175, .04, sk[2] * .58 + .065), .055, .028) if kind != "lion" else ((s * .125, .0, .125), (s * .205, .0, .215), .058, .024)
        b, t_ = V(*b), V(*t_); ax = (t_ - b) / np.linalg.norm(t_ - b); Lx = float(np.linalg.norm(t_ - b)); sx = np.cross(ax, V(0, -1, 0)); sx /= np.linalg.norm(sx); fr = np.cross(sx, ax); fr = fr if fr[1] < 0 else -fr
        def shape(P, k=1.0, off=0.0, b=b, ax=ax, sx=sx, fr=fr, Lx=Lx, ew=ew, ed=ed):
            q = P - b; u, v_, n_ = q @ ax / Lx, q @ sx, q @ fr - off
            wd = (ew * np.sqrt(np.clip(1 - ((u - .42) / .62) ** 2, 1e-4, 1)) if kind_e == "long" else ew * np.clip(1.08 - u, .02, 1.0) if kind_e == "point" else ew * np.sqrt(np.clip(1 - ((u - .5) / .66) ** 2, 1e-4, 1))) * k
            n_ = n_ + v_ * v_ * (3.5 if kind_e != "point" else 5) * 1.0
            return np.maximum(np.maximum((np.sqrt((v_ / wd) ** 2 + (n_ / (ed * k)) ** 2 + 1e-9) - 1) * np.minimum(wd, ed * k) * .8, (u - 1.04) * Lx), (-.25 - u) * Lx)
        inner = lambda P, sh=shape, ed=ed: sh(P, .74, ed * .9); f = lambda P, sh=shape, inn=inner: cut(sh(P), inn(P), .008); m_ = ew * 1.3
        def earc(p, inn=inner): t = snap(-inn(p.astype("f4")), -.004, .001)[:, None]; return main * (1 - t) + pink * t
        e = carve(f, np.minimum(b, t_) - m_, np.maximum(b, t_) + m_, .0045, skin, earc); objs = [e]
        if furry: objs.append(fur(e, earc, lambda p, inn=inner: np.where(inn(p.astype("f4")) < .003, .004, .016 if kind_e != "round" else .02), tuple(ax), 9000, .0005))
        ears.append(pivot(objs, b, c.head))
    c.ear_l, c.ear_r = ears
    bl = .020 if furry else 0; rig = lambda p, f, l, comb, n: [fur(p, f, l, comb, n, .0006)] if furry else []
    mane = []
    if kind == "lion":
        dark = lin("#8A4517"); mid = lin("#B9692A"); mc = lambda p: mid * (1 - snap(p[:, 1], -.02, .16)[:, None]) + dark * snap(p[:, 1], -.02, .16)[:, None]; ring = lambda p: np.sqrt(p[:, 0] ** 2 + (p[:, 2] + .01) ** 2)
        # long hair in layers on a collar round the face: golden and short in front, brown and long behind
        coll = carve(lambda P: mix(egg(P, (0, .045, .0), (sk[0] * 1.16, .13, sk[2] * 1.16)), egg(P, (0, .11, -.16), (.135, .12, .15)), .06), (-.27, -.15, -.36), (.27, .30, .25), .009, mat("#7A3E17", .8, vary=.1)); mane = [coll]
        for cl, a0, a1, le, nn, sd in (("#D08A3C", -.085, -.02, .105, 26000, 1), ("#B06A2C", -.05, .06, .165, 52000, 2), ("#7E431C", .02, .30, .20, 46000, 3)):
            flowm = lambda p: np.stack([p[:, 0] * 4.2, .95 + 0 * p[:, 0], (p[:, 2] - .03) * 3.0 - .55], 1); cc = lin(cl)
            mane.append(fur(coll, lambda p, cc=cc: np.tile(cc, (len(p), 1)) * (.8 + .4 * snap(p[:, 2], -.2, .2))[:, None], lambda p, a0=a0, a1=a1, le=le: le * (p[:, 1] > a0) * (p[:, 1] < a1) * (.8 + .35 * snap(-p[:, 2], .0, .15)), flowm, nn * 2, .00075, .62, sd, .82, .55, 210, .011))
        mane.append(fur(o, lambda p: np.tile(pale, (len(p), 1)), lambda p: .055 * snap(-p[:, 2], -mz0 + .035, -mz0 + .06) * snap(-np.abs(p[:, 0]), -.06, -.03) * (p[:, 1] < -.14), (0, .35, -1), 40000, .0006, .4, 7, .7, .2, 60, .004))
        for q in mane: q.parent = c.head; q.matrix_parent_inverse = c.head.matrix_world.inverted()
    c.head.location = c.head.location + Vector(hz.tolist()); c.head.scale = (1.0 if kind == "lion" else 1.14,) * 3
    # ---- body
    foot_c = main if kind not in ("rat", "fox") else (pink if kind == "rat" else lin("#3A221A")); limbs, bodies = {}, []
    if four:
        body = lambda P: mix(mix(rod(P, (0, -.22, .56), (0, .28, .55), .165, .150), egg(P, (0, -.27, .52), (.150, .16, .19)), .08), rod(P, (0, -.30, .60), (0, -.40, .74), .125, .10), .09); lo, hi = (-.24, -.6, .3), (.24, .5, .9); bc = lambda p: main * (1 - snap(-p[:, 2], -.46, -.40)[:, None]) + pale * snap(-p[:, 2], -.46, -.40)[:, None]
        chest = lambda p: snap(-p[:, 1], .34, .40) * snap(-p[:, 2], -.72, -.6) * (kind == "fox"); bcol = lambda p: bc(p) * (1 - chest(p)[:, None]) + pale * chest(p)[:, None]; b_ = carve(body, lo, hi, .008, skin, bcol); bodies = [b_] + rig(b_, bcol, bl * (.7 if kind == "lion" else 1.2), (0, 1, -.35), 100000); st = .85 if kind == "fox" else 1
        def leg(s, y, hind):
            x = s * .095; f = (lambda P: mix(mix(egg(P, (x, y - .01, .46), (.075, .115, .14)), path(P, [(x, y + .0, .42), (x, y + .055, .22), (x, y + .02, .06)], (.075 * st, .042 * st, .042 * st), .03), .05), egg(P, (x, y - .025, .035), (.055 * st, .075, .04)), .03)) if hind else (lambda P: mix(path(P, [(x, y, .52), (x, y + .012, .27), (x, y, .05)], (.085 * st, .052 * st, .045 * st), .03), egg(P, (x, y - .03, .035), (.057 * st, .075, .04)), .03))
            lc = lambda p: main * snap(p[:, 2], .06, .16)[:, None] + foot_c * (1 - snap(p[:, 2], .06, .16)[:, None]); o = carve(f, (x - .14, y - .16, -.01), (x + .14, y + .18, .66), .007, skin, lc); return pivot([o] + rig(o, lc, .010, (0, .15, -1), 12000), (x, y, .48))
        c.leg_l, c.leg_r, c.hind_l, c.hind_r = leg(-1, -.27, False), leg(1, -.27, False), leg(-1, .30, True), leg(1, .30, True); all_ = [c.leg_l, c.leg_r, c.hind_l, c.hind_r]; tb, tail = (0, .42, .60), [(0, .42, .60), (0, .56, .56), (0, .66, .42), (0, .74, .40)]
    else:
        fat = {"bear": 1.22, "rabbit": 1.0, "cat": .95, "rat": .90}.get(kind, 1); body = lambda P: mix(mix(egg(P, (0, .01, .29), (.160 * fat, .145 * fat, .155)), egg(P, (0, .0, .47), (.118 * fat, .105 * fat, .15)), .09), rod(P, (0, 0, .55), (0, .02, .68), .075), .05)
        def bcol(p): t = snap(-p[:, 1], .02, .07) * snap(-np.abs(p[:, 0]), -.115 * fat, -.085 * fat) * snap(p[:, 2], .16, .22); return main * (1 - t[:, None]) + pale * t[:, None]
        b_ = carve(body, (-.24, -.24, .08), (.24, .24, .72), .007, skin, bcol); bodies = [b_] + rig(b_, bcol, bl * (1.15 if kind in ("rabbit", "bear") else .8), (0, .1, -1), 75000); all_ = []; thin = .8 if kind in ("rat", "cat") else 1.0 if kind == "rabbit" else 1.25
        def limb(pts, rs, ends, at, n, cc, parent=None):
            f = lambda P: (lambda d: [d := mix(d, egg(P, q, r), .022) for q, r in ends][-1] if ends else d)(path(P, pts, rs, .02)); a = np.array(list(pts) + [q for q, _ in ends]); mg = max(max(rs), max([max(r) for _, r in ends] or [0])) + .02; o = carve(f, a.min(0) - mg, a.max(0) + mg, .0055, skin, cc); return pivot([o] + rig(o, cc, .012, (0, 0, -1), n), at, parent)
        for s, nm in ((-1, "l"), (1, "r")):
            hc = lambda p: np.tile(main, (len(p), 1)); fc = (lambda p: main * snap(p[:, 2], .05, .09)[:, None] + foot_c * (1 - snap(p[:, 2], .05, .09)[:, None])); sh, el, wr = (s * .105 * fat, 0, .535), (s * .195 * fat, .01, .425), (s * .205 * fat, -.035, .325); r = .040 * thin
            up = limb([sh, el], (r * 1.15, r), [], sh, 7000, hc); g = .034 * (thin ** .5); hand = [((wr[0], wr[1] - .012, wr[2] - .025), (g, g * .95, g * 1.15))] + [((wr[0] + dx * g, wr[1] - .022 - abs(dx) * -.004, wr[2] - .025 - g * dz), (g * .36, g * .40, g * .55)) for dx, dz in ((-.62, 1.0), (0, 1.22), (.62, 1.0))] + [((wr[0] - s * g * .85, wr[1] - .03, wr[2] - .022), (g * .36, g * .36, g * .5))]
            hcol = hc if kind != "rat" else (lambda p, z=wr[2]: main * snap(p[:, 2], z - .012, z + .004)[:, None] + pink * (1 - snap(p[:, 2], z - .012, z + .004)[:, None])); lo_ = limb([el, wr], (r, r * .9), hand, el, 9000, hcol, up); setattr(c, "arm_" + nm, up); setattr(c, "fore_" + nm, lo_)
            hp = (s * .082 * fat, 0, .22); ft = [((hp[0] + s * .012, -.045, .036), (.050 * thin ** .5, .095 if kind != "rabbit" else .12, .036))]; l_ = limb([hp, (hp[0] + s * .012, -.012, .13), (hp[0] + s * .012, .005, .05)], (.070 * thin, .055 * thin, .042 * thin), ft, hp, 12000, fc); setattr(c, "leg_" + nm, l_); all_ += [up, l_]
        tb = (0, .13, .26); tail = {"rabbit": [(0, .14, .25), (0, .175, .27)], "bear": [(0, .16, .27), (0, .19, .27)], "cat": [(0, .13, .24), (.05, .28, .22), (.17, .33, .36), (.20, .30, .55), (.13, .28, .64)], "rat": [(0, .13, .20), (.08, .28, .10), (.22, .34, .14), (.31, .30, .32), (.27, .28, .50), (.33, .27, .60)]}.get(kind, [(0, .13, .24), (0, .3, .3)])
    tr = {"rabbit": (.05, .045), "bear": (.045, .04), "cat": (.026, .02), "rat": (.017, .004), "lion": (.022, .014), "fox": (.035, .075)}[kind]; rs = np.linspace(*tr, len(tail)); a = np.array(tail); mg = max(tr) + .03
    smoothp = [tuple(sum(np.array(tail[min(max(j + d, 0), len(tail) - 1)]) * w_ for d, w_ in ((0, (1 - u) ** 2 / 2 + .0), (1, .5 + u * (1 - u)), (2, u * u / 2)))) for j in range(-1, len(tail) - 1) for u in np.linspace(0, 1, 5)[:-1]] + [tail[-1]]; rr = np.linspace(*tr, len(smoothp))
    tc = (lambda p: np.tile(pink if kind == "rat" else main if kind != "rabbit" else pale, (len(p), 1))) if kind != "fox" else (lambda p: main * (1 - snap(p[:, 1], .66, .70)[:, None]) + pale * snap(p[:, 1], .66, .70)[:, None])
    t_ = carve(lambda P: path(P, smoothp, rr, .01), a.min(0) - mg, a.max(0) + mg, .005, skin, tc); tl = [t_]
    if furry and kind != "rat": tl += [fur(t_, tc, {"rabbit": .035, "bear": .03, "cat": .018, "lion": .008, "fox": .05}[kind], (0, .8, -.3), 14000, .0006)]
    if kind == "lion": tuft = ball(.03, tail[-1], mat("#7A3E17", .8)); tl += [tuft, fur(tuft, lambda p: np.tile(lin("#7A3E17"), (len(p), 1)), .10, (0, 1, -.4), 7000, .0009, .5, clump=.7)] if furry else [tuft]
    c.tail = pivot(tl, tb); c.root = pivot(bodies + [c.head, c.tail] + all_, (0, 0, 0)); c.root.location = at; c.root.scale = (size,) * 3; c.root.rotation_euler = (0, 0, math.radians(turn)); feel(c, 1, mood); return c


# body outline from the bottom up: (height, half width); face: eyes (x, z, r), mouth (z, width, height); colour, second colour, iris, brow, gloss
FOODS = {"tomato": dict(out=[(0, .05), (.03, .15), (.10, .215), (.19, .235), (.27, .215), (.33, .15), (.345, .06), (.325, .0)], eye=(.072, .235, .056), mouth=(.135, .062, .024), color=("#D8230F", "#E8481A"), top="star", iris="#4F7A2A", brow="#6E1208", rough=.16),
         "carrot": dict(out=[(0, .03), (.06, .065), (.20, .10), (.36, .130), (.50, .145), (.57, .125), (.60, .06), (.59, 0)], eye=(.056, .44, .049), mouth=(.325, .048, .021), color=("#F07A14", "#D85A08"), top="fern", iris="#5E3414", brow="#8A3A08", rough=.42),
         "chilli": dict(out=[(0, .004), (.05, .035), (.16, .068), (.32, .090), (.47, .098), (.55, .085), (.58, .04), (.575, 0)], eye=(.042, .43, .041), mouth=(.325, .040, .019), color=("#CF1410", "#E2301A"), top="stalk", iris="#4A2A12", brow="#4E0A08", rough=.14),
         "beet": dict(out=[(-.02, .005), (.0, .04), (.05, .14), (.13, .195), (.22, .20), (.30, .15), (.335, .06), (.33, 0)], eye=(.068, .205, .050), mouth=(.115, .056, .022), color=("#6E1C3A", "#4E1428"), top="leaves", iris="#6E4A1E", brow="#2E0A18", rough=.5),
         "brinjal": dict(out=[(0, .05), (.04, .15), (.13, .195), (.25, .175), (.37, .125), (.47, .09), (.50, .05), (.49, 0)], eye=(.058, .235, .052), mouth=(.135, .054, .022), color=("#3E1650", "#5A2470"), top="star", iris="#5E8A2A", brow="#1C0828", rough=.12),
         "onion": dict(out=[(0, .04), (.03, .13), (.11, .20), (.20, .195), (.28, .13), (.34, .05), (.42, .022), (.43, 0)], eye=(.066, .20, .051), mouth=(.110, .054, .021), color=("#B5446A", "#D987A0"), top="none", iris="#4A3A1E", brow="#5A1A32", rough=.22)}


def leaf(pts, width, m, wave=0.0, fold=.25, shape=None):
    """A leaf along the points: width is the half width in the middle."""
    P = np.array(pts, float); u = np.linspace(0, 1, 26); s = np.linspace(0, 1, len(P)); C = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1); C = np.stack([np.convolve(np.pad(C[:, i], 2, "edge"), np.ones(5) / 5, "valid") for i in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    out = np.array([C[len(C) // 2][0], C[len(C) // 2][1], 0]); out = out / (np.linalg.norm(out) + 1e-6) if np.linalg.norm(out) > 1e-4 else np.array([0, -1., 0]); S_ = np.cross(T, out + (0, 0, .35)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True); N = np.cross(S_, T); w = width * (np.sin(np.pi * u ** .75) ** .8 if shape is None else shape(u)); k = np.linspace(-1, 1, 7)
    v = C[:, None] + S_[:, None] * (k[None, :, None] * w[:, None, None]) + N[:, None] * ((np.abs(k)[None] * fold * w[:, None] + wave * w[:, None] * np.sin(u[:, None] * 34 + k[None] * 2) * np.abs(k)[None])[..., None]); i = np.arange(26 * 7).reshape(26, 7); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh("leaf", v.reshape(-1, 3), f, m, sub=1); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .0025; return o


def food(kind="tomato", at=(0, 0, 0), size=1.0, mood="calm", turn=0):
    """kind: tomato, carrot, chilli, beet, brinjal, onion. A living vegetable with thin arms and legs, about half a metre tall at size 1; scale it to its real size beside other things."""
    F_ = FOODS[kind]; c = Critter(); c.eyes, c.lids, c.brows, c.open, c.lid, c.brow_at, c.now = [], [], [], [], [], [], {}; c.kind = kind; H0 = .15; pr = np.array(F_["out"], "f4"); hh = pr[:, 0].max(); A_, B_ = lin(F_["color"][0]), lin(F_["color"][1]); snap = lambda p, e0, e1: np.clip((p - e0) / (e1 - e0), 0, 1)
    n = int(np.argmax(pr[:, 0])) + 1; zz, rrr = pr[:n, 0], pr[:n, 1]; zf = np.linspace(zz[0], zz[-1], 200); rf = np.interp(zf, zz, rrr); rf = [rf := np.convolve(np.pad(rf, 13, "edge"), np.ones(27) / 27, "valid") for _ in range(3)][-1]; rf[0] = min(rf[0], .02); rf[-1] = 0
    def solid(P):
        z = P[..., 2] - H0; x, y = P[..., 0], P[..., 1]
        if kind == "chilli": x = x + .55 * np.clip(.22 - z, 0, 1) ** 1.6
        a = np.arctan2(x, -y); r = np.interp(z, zf, rf, left=0, right=0); bump = 0
        if kind == "tomato": bump = .010 * np.cos(a * 6) * np.clip(z / .2, 0, 1) + .0
        if kind == "carrot": bump = -.0035 * np.clip(np.sin(z * 118 + 1.4 * np.sin(a * 2)) - .55, 0, 1) * 2
        if kind == "beet": bump = .004 * np.sin(a * 5 + z * 20)
        if kind == "onion": bump = .003 * np.cos(a * 14)
        return np.maximum((np.sqrt(x * x + y * y + 1e-9) - r - bump) * .72, np.maximum(z - hh - .002, zz[0] - z))
    ex, ez, er = F_["eye"]; ez += H0; mz, mw, mh = F_["mouth"]; mz += H0; ey = front(solid, ex, ez) + er * .42; ec = (ex, ey, ez); my = front(solid, 0, mz - mh); depth = .05; curve = .28
    cav = lambda P: egg(P - np.stack([0 * P[..., 0], 0 * P[..., 0], curve * P[..., 0] ** 2 / mw], -1), (0, my + depth * .25, mz - mh), (mw, depth, mh)); body = lambda P: cut(cut(mix(mix(solid(P), orb(side(P), (ex, ey + er * .15, ez), er * 1.04), .03), egg(P, (0, my + .03, mz - 2.6 * mh), (mw * .9, .042, mh * 1.3)), .03), orb(side(P), ec, er * .99), .005), cav(P), .006)
    def base(p):
        a = np.arctan2(p[:, 0], -p[:, 1]); z = p[:, 2] - H0; n_ = .5 + .5 * np.sin(a * 9 + 3 * np.sin(z * 14)) * np.sin(z * 31 + a * 3); k = A_ * (1 - .45 * n_[:, None]) + B_ * .45 * n_[:, None]
        if kind == "carrot": k = k * (1 - .28 * np.clip(np.sin(z * 118 + 1.4 * np.sin(a * 2)) - .5, 0, 1) * 2)[:, None]
        if kind == "tomato": k = k * (1 - .5 * snap(z, .30, .345)[:, None]) + lin("#8A9A2A") * .5 * snap(z, .30, .345)[:, None]
        if kind == "beet": k = k * (1 - .55 * snap(np.sin(z * 60 + 3 * np.sin(a * 4)), .7, 1) * snap(z, .18, .3))[:, None] + lin("#8A6A48") * (.25 * snap(z, .22, .34))[:, None]
        if kind == "onion": k = k * (.82 + .25 * (np.cos(a * 28) > .2))[:, None]
        return k
    def col(p): t = snap(-cav(p.astype("f4")), -.0035, -.0005)[:, None]; return base(p) * (1 - t) + lin("#4A0C12") * t
    m = painted(F_["rough"], .10, .10 if kind in ("beet", "carrot") else .02, 45, .5 if F_["rough"] < .3 else 0); R0 = pr[:, 1].max() + .03; o = carve(body, (-R0 - (.08 if kind == "chilli" else 0), -R0 - .03, H0 + zz[0] - .01), (R0, R0, H0 + hh + .02), .0055, m, col); c.keys = _mouth(o, mz, my, mw, mh, curve, depth, max(.03, 2.4 * mh)); ins = _inside(mz, my, mw, mh, depth, "row"); parts = [o, _tongue(c, ins[0], mz)] + ins[1:]
    lidm = mat(F_["color"][0], F_["rough"] + .08, vary=.04, sss=.1)
    for s in (-1, 1): parts += _eye(c, (s * ex, ey, ez), er, F_["iris"], lidm, s, wide=.66)
    for s in (-1, 1): parts.append(_brow(c, body, ex, ez + er * 1.42, er * .74, er * .15, F_["brow"], s, False))
    # the top
    g1, g2 = mat("#4E8A24", .45, vary=.2, sss=.1), mat("#6FA83A", .5, vary=.2, sss=.1); zt = H0 + hh; R_ = np.random.default_rng(3); T = []
    if F_["top"] == "star":
        for i in range(6): a = i * 1.047 + .3; q = V(math.sin(a), -math.cos(a), 0); rr = .115 if kind == "tomato" else .085; dr = -.035 if kind == "tomato" else -.075; T.append(leaf([V(0, 0, zt - .006) + q * .008, V(0, 0, zt + .012) + q * rr * .45, V(0, 0, zt + (dr if kind != "tomato" else -.004)) + q * rr, V(0, 0, zt + dr * .4 + .02) + q * rr * 1.3], .020, g1))
        T.append(tube([(0, 0, zt - .02), (.004, 0, zt + .03), (.02, 0, zt + .065)], .010, g1))
    if F_["top"] == "stalk": T += [carve(lambda P: egg(P, (0, 0, zt - .004), (.052, .052, .022)), (-.06, -.06, zt - .03), (.06, .06, zt + .025), .003, g1), tube([(0, 0, zt), (.004, 0, zt + .05), (.03, 0, zt + .10), (.075, 0, zt + .12)], .012, g1)]
    if F_["top"] == "leaves":
        red = mat("#A3164A", .4, vary=.1, sss=.1)
        for i in range(9): a = i * .698 + .2; q = V(math.sin(a), -math.cos(a) * .8, 0); sp = R_.uniform(.10, .2); h_ = R_.uniform(.26, .36); pt = [V(0, 0, zt - .02) + q * .01, V(0, 0, zt + h_ * .35) + q * sp * .3, V(0, 0, zt + h_ * .75) + q * sp * .75, V(0, 0, zt + h_) + q * sp * 1.25]; T += [tube([tuple(x) for x in pt], .0055, red), leaf(pt[1:], .05, g1 if i % 2 else g2, .28, .2)]
    if F_["top"] == "fern":
        for i in range(8):
            a = i * .785; q = V(math.sin(a), -math.cos(a), 0); sp = R_.uniform(.05, .14); h_ = R_.uniform(.2, .30); pt = [V(0, 0, zt - .02), V(0, 0, zt + h_ * .5) + q * sp * .4, V(0, 0, zt + h_) + q * sp]; T.append(tube([tuple(x) for x in pt], .0042, g1))
            for u in np.linspace(.35, 1, 9):
                b = pt[1] + (pt[2] - pt[1]) * (u - .5) * 2 if u > .5 else pt[0] + (pt[1] - pt[0]) * u * 2
                for s in (-1, 1): d = np.cross(q, V(0, 0, 1)) * s * .7 + q * R_.uniform(-.4, .5) + V(0, 0, .55); T.append(leaf([b, b + d * .022, b + d * .045 * (1.25 - u * .5)], .010, g2 if s > 0 else g1, .5))
    c.head = pivot(parts + T, (0, 0, H0))
    # thin arms and legs
    lm = mat(F_["color"][0], min(.5, F_["rough"] + .15), vary=.05, sss=.1); all_ = []; fr = lambda z: float(np.interp(z - H0, zf, rf)); r = .013
    def limb(pts, ends, at, parent=None):
        def f(P):
            d = path(P, pts, [r] * len(pts), .01)
            for q, w in ends: d = mix(d, egg(P, q, w), .010)
            return d
        a = np.array(list(pts) + [q for q, _ in ends]); return pivot([carve(f, a.min(0) - .05, a.max(0) + .05, .0035, lm)], at, parent)
    za = {"tomato": .17, "beet": .14, "onion": .14, "brinjal": .15, "carrot": .27, "chilli": .27}[kind] + H0
    for s, nm in ((-1, "l"), (1, "r")):
        x0 = fr(za) * .95; sh, el, wr = (s * x0, -.01, za), (s * (x0 + .055), -.02, za - .055), (s * (x0 + .075), -.055, za - .12); up = limb([sh, el], [], sh); hand = [((wr[0], wr[1], wr[2] - .012), (.017, .013, .020))] + [((wr[0] + dx * .011, wr[1] - .004, wr[2] - .036 + abs(dx) * .005), (.0062, .0062, .015)) for dx in (-1, 0, 1)] + [((wr[0] - s * .018, wr[1] - .006, wr[2] - .014), (.006, .006, .012))]
        lo_ = limb([el, wr], hand, el, up); xl = s * min(.07, fr(H0 + .05) * .55) if kind != "chilli" else s * .038; bend = -.02 if kind != "chilli" else 0; hp = (xl, 0, H0 + (.035 if kind != "chilli" else .12)); lg = limb([hp, (xl + s * .006, bend, .08), (xl + s * .006, 0, .018)], [((xl + s * .008, -.022, .014), (.021, .040, .015))], hp); setattr(c, "arm_" + nm, up); setattr(c, "fore_" + nm, lo_); setattr(c, "leg_" + nm, lg); all_ += [up, lg]
    for a in (c.arm_l, c.arm_r): a.parent = c.head; a.matrix_parent_inverse = c.head.matrix_world.inverted()
    c.root = pivot([c.head, c.leg_l, c.leg_r], (0, 0, 0)); c.root.location = at; c.root.scale = (size,) * 3; c.root.rotation_euler = (0, 0, math.radians(turn)); feel(c, 1, mood); return c


def stroll(c, a, b, to, step=.30):
    """Walk c from where it stands to `to` between frames a and b, on two legs or four."""
    s = c.root.scale[0]; x0 = tuple(c.root.location); d = math.dist(x0[:2], to[:2]); n = max(2, round(d / (step * s))); t0 = math.degrees(c.root.rotation_euler[2]); face_ = math.degrees(math.atan2(to[0] - x0[0], -(to[1] - x0[1])))
    key(c.root, "rotation_euler", [(max(1, a - 6), (0, 0, t0)), (a + 2, (0, 0, face_))]); key(c.root, "location", [(a, x0), (b, (to[0], to[1], x0[2]))], axis=0, ease="LINEAR"); key(c.root, "location", [(a, x0), (b, (to[0], to[1], x0[2]))], axis=1, ease="LINEAR")
    fr_ = lambda i: a + (b - a) * i / n; key(c.root, "location", [q for i in range(n) for q in ((fr_(i), x0[2]), (fr_(i + .5), x0[2] + .022 * s))] + [(b, x0[2])], axis=2)
    limbs = [("leg_l", 1, 24), ("leg_r", -1, 24)] + ([("hind_l", -1, 24), ("hind_r", 1, 24)] if hasattr(c, "hind_l") else [("arm_l", -1, 26), ("arm_r", 1, 26)])
    for nm, sg_, A in limbs: key(getattr(c, nm), "rotation_euler", [(a, (0, 0, 0))] + [(fr_(i + .5), (A * sg_ * (1 if i % 2 == 0 else -1), 0, 0)) for i in range(n)] + [(b, (0, 0, 0))])
