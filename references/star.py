"""A film-quality 3D character: head and body from the CC0 Human Base Meshes, with real strands of hair, brows and lashes."""
from sculpt import *
from mathutils.bvhtree import BVHTree
D = np.load(next(p for d in sys.path if d for p in (Path(d) / "heads.npz", Path(d).parent / "assets/models/heads.npz") if p.exists()))
gs = lambda d2, s: np.exp(-d2 / (2 * s * s))
# jaw drop, smile, lids (more is wider open, -2.6 is shut), brows up, inner ends of the brows up
EXPR = {"calm": (0, .75, .05, .05, 0), "happy": (.45, 1, -.05, .35, 0), "shock": (1.15, -.25, .75, 1, .35), "worried": (.1, -.7, .1, .35, 1), "angry": (.1, -.6, -.35, -.9, -.5), "think": (0, -.1, -.1, .6, -.3)}


def mesh(name, v, f, m, smooth=True, sub=0):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [[i for i in q if i >= 0] for q in f.tolist()]); me.update(); me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if sub: s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = sub
    return o


def colours(o, c, rough=None):
    a = o.data.color_attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1)) if rough is None else rough[:, None]], 1).astype("f4").ravel())


def nodes(m): return m.node_tree.nodes, m.node_tree.links, next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")


def skin_mat():
    m = mat("#FFFFFF", .46, vary=0); n, l, b = nodes(m)
    a = n.new("ShaderNodeAttribute"); a.attribute_name = "col"; g = n.new("ShaderNodeNewGeometry")
    big = n.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 55; big.inputs["Detail"].default_value = 5; l.new(g.outputs["Position"], big.inputs["Vector"])
    hs = n.new("ShaderNodeHueSaturation"); r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .86, 1.14; l.new(big.outputs[0], r.inputs["Value"]); l.new(r.outputs[0], hs.inputs["Value"]); l.new(a.outputs["Color"], hs.inputs["Color"]); l.new(hs.outputs[0], b.inputs["Base Color"])
    l.new(a.outputs["Alpha"], b.inputs["Roughness"])
    vo = n.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 900; l.new(g.outputs["Position"], vo.inputs["Vector"]); fine = n.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 420; fine.inputs["Detail"].default_value = 3; l.new(g.outputs["Position"], fine.inputs["Vector"])
    b1 = n.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = .10; b1.inputs["Distance"].default_value = .0008; l.new(vo.outputs["Distance"], b1.inputs["Height"]); b2 = n.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .12; b2.inputs["Distance"].default_value = .0008; l.new(fine.outputs[0], b2.inputs["Height"]); l.new(b1.outputs[0], b2.inputs["Normal"]); l.new(b2.outputs[0], b.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = .22; b.inputs["Subsurface Radius"].default_value = (1, .42, .26); b.inputs["Subsurface Scale"].default_value = .012; b.inputs["Specular IOR Level"].default_value = .42; b.inputs["Coat Weight"].default_value = .06; b.inputs["Coat Roughness"].default_value = .25
    return m


def hair_mat(color, rough=.32):
    m = bpy.data.materials.new("hair"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial")
    if bpy.context.scene.render.engine == "CYCLES":
        b = n.new("ShaderNodeBsdfHairPrincipled"); b.inputs["Color"].default_value = rgb(color); b.inputs["Roughness"].default_value = rough; b.inputs["Radial Roughness"].default_value = .4; b.inputs["Random Roughness"].default_value = .2
        i = n.new("ShaderNodeHairInfo"); h = n.new("ShaderNodeHueSaturation"); r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .6, 1.6; h.inputs["Color"].default_value = rgb(color); l.new(i.outputs["Random"], r.inputs["Value"]); l.new(r.outputs[0], h.inputs["Value"]); l.new(h.outputs[0], b.inputs["Color"])
    else:
        b = n.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = rgb(color); b.inputs["Roughness"].default_value = .42
    l.new(b.outputs[0], o.inputs[0]); return m


def strands(name, P, r, m):
    """P (strands, points, 3), r radius along the strand."""
    c = bpy.data.hair_curves.new(name); n, k = P.shape[:2]; c.add_curves([k] * n); c.attributes["position"].data.foreach_set("vector", P.astype("f4").ravel())
    a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", np.tile(np.asarray(r, "f4"), n)); c.materials.append(m)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); return o


def star(skin="#EFAF8E", hair="#1B100B", iris="#6A3513", mood="shock", body="male", eye=1.3, shirt="#C8231B", look=(0, 0), seed=3, jumper=True, long=None, lip="#BE5A50", shape=(.10, 0, .004), lids=.05, part="all"):
    """body: male or female. mood: a name from EXPR or its numbers. long: hair to the shoulders (women by default).
    shape: wider jaw (minus is narrower), fuller cheeks, longer chin in metres (minus is shorter). lids: how thick the eyelids are.
    part: all, or only face (skin, brows, lashes, eyes, mouth) or hair. Made for Cycles in stills; works in EEVEE for video."""
    girl = body == "female"; long = girl if long is None else long
    X = dict(zip(('jaw', 'smile', 'lid', 'brow', 'inner'), EXPR[mood] if isinstance(mood, str) else mood)); eevee = bpy.context.scene.render.engine != 'CYCLES'; jumper = jumper and part == 'all'; R_ = np.random.default_rng(seed); out = []
    V, F, S = D["male_v"].astype(float), D["male_f"], D["male_s"]; M0 = V.copy(); ci = ((M0 - (.0465, -.107, 1.5425)) ** 2).sum(1).argmin()
    if girl: V = V * .22 + (D["female_v"].astype(float) + (0, -.0043, 1.63 - 1.4633)) * .78              # same net of points, eyes brought to the same height
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); cnt = np.bincount(E.ravel(), minlength=len(V))
    def avg(q): t = np.zeros_like(q); np.add.at(t, E[:, 0], q[E[:, 1]]); np.add.at(t, E[:, 1], q[E[:, 0]]); return t / (cnt[:, None] if q.ndim > 1 else cnt)
    on = lambda *k: np.isin(np.arange(len(V)), F[np.isin(S, k)]); sg = np.where(V[:, 0] >= 0, 1., -1.); ax = np.abs(V[:, 0])
    ec = np.array([.0458 if girl else .0407, -.0828, 1.63]); er = .0382; mc = V[ci] * (np.sign(V[ci, 0]), 1, 1); mz = mc[2] - .0023; cw = mc[0]; lips = [on(47), on(48)]; O = V.copy(); sh = np.clip(1 - (ax / (cw - .003)) ** 2, 0, 1) ** .8; hz = O[:, 2] - (mz - .0007 + .003 * (ax / cw) ** 2); lipc = np.clip(1.25 - np.where(hz > 0, hz / (.0105 * sh + 1e-4), -hz / (.0150 * sh + 1e-4)), 0, .35) / .35 * (O[:, 1] < -.1) * (sh > 0) * on(44, 46)
    # kinder, more rounded features
    soft = gs((ax - .035) ** 2 / 1.6 + (V[:, 2] - (ec[2] + .042)) ** 2 + (V[:, 1] + .12) ** 2 * .3, .02) * (V[:, 1] < -.05) * ~on(28, 27)
    for _ in range(25): V += soft[:, None] * .7 * (avg(V) - V)
    w = np.where(ax > .098, 1, 0) * (on(29)); c = np.array([.1, .005, 1.612]); q = np.stack([ax, V[:, 1], V[:, 2]], 1); q = np.where(w[:, None] > 0, c + (q - c) * ((.30, .7, .7) if long else (.72, .8, .8)), q)
    nose = np.maximum(gs(((q - (0, -.160, 1.584)) ** 2 * (.8, .5, .8)).sum(1), .02), 0); c = np.array([0, -.142, 1.588]); q = np.where(nose[:, None] > .001, q + (c - q) * ((.55, .34, .30) if girl else (.46, .30, .27)) * nose[:, None], q)
    nk = gs((q[:, 2] - 1.465) ** 2, .035) * on(6); nk = np.maximum(nk, avg(nk)); q[:, 0] *= 1 - .22 * nk; q[:, 1] = q[:, 1] + (-.005 - q[:, 1]) * .16 * nk; dn = np.clip((1.47 - q[:, 2]) / .08, 0, 1); dn = dn * dn * (3 - 2 * dn); q = q + (np.array([0, 0, 1.47]) - q) * .17 * dn[:, None]
    jawl = gs((q[:, 2] - 1.50) ** 2, .035) * (q[:, 1] < .02) * (q[:, 2] > 1.44); q[:, 0] *= 1 - .07 * jawl
    # the outline of the face: jaw, cheeks, chin
    fr = on(44, 46) * (q[:, 1] < .03); side = np.clip((q[:, 0] - .02) / .045, 0, 1); q[:, 0] *= 1 + shape[0] * gs((q[:, 2] - 1.522) ** 2, .026) * side * fr
    g = gs(((q - (.078, -.075, 1.562)) ** 2 * (1, .6, 1)).sum(1), .030) * fr; q += g[:, None] * np.array([.013, -.006, -.002]) * shape[1]
    g = np.clip((mz - .014 - q[:, 2]) / .03, 0, 1) * gs((q[:, 1] + .12) ** 2 + (q[:, 0] * .8) ** 2, .05) * fr; q[:, 2] -= shape[2] * g
    # no bags under the eyes, no heavy fold above them
    bags = np.maximum(gs((q[:, 0] - .045) ** 2 * .35 + (q[:, 2] - 1.588) ** 2 + (q[:, 1] + .11) ** 2 * .3, .013), .8 * gs((q[:, 0] - .045) ** 2 * .3 + (q[:, 2] - 1.672) ** 2, .009) * (q[:, 1] < -.05)) * ~on(28, 45, 47)
    for _ in range(30): m_ = q.copy(); m_[:, 0] *= sg; m_ = avg(m_); m_[:, 0] *= sg; q += bags[:, None] * .7 * (m_ - q)
    # the jaw
    j = np.where(on(48), 1., 0.); pin0 = on(47, 45, 27, 28, 29, 37) | (q[:, 2] > mc[2] + .02) | (q[:, 2] < 1.452); chin = on(46) & (q[:, 2] < mz - .012) & (q[:, 1] < -.07); j[chin] = 1; bag = on(49); up = bag & (q[:, 2] > mz); 
    for _ in range(60): t = avg(j); j = np.where(on(48) & ~on(47), 1, np.where(pin0 & ~on(48), 0, np.where(chin, np.maximum(t, .9), t)))
    a = math.radians(15) * X["jaw"] * j; y, z = q[:, 1] - .0, q[:, 2] - 1.565; q[:, 1], q[:, 2] = y * np.cos(a) - z * np.sin(a), 1.565 + y * np.sin(a) + z * np.cos(a)
    q[:, 0] *= 1 - .16 * np.clip(X["jaw"] - .5, 0, 1) * gs((q[:, 2] - mz + .02) ** 2 + (q[:, 1] + .14) ** 2, .035)
    # mouth corners and cheeks
    g = gs(((q - (mc[0], mc[1], mz)) ** 2).sum(1), .019); q += g[:, None] * np.array([.011, .007, .016]) * X["smile"]; g = gs(((q - (.068, -.115, 1.575)) ** 2).sum(1), .024); q += g[:, None] * np.array([.003, -.008, .008]) * max(0, X["smile"])
    # brows, lids and larger eyes
    lift = lambda x: X["brow"] * .013 + X["inner"] * .012 * np.clip(1 - x / .06, 0, 1); g = gs((q[:, 2] - ec[2] - .052) ** 2, .02) * (q[:, 1] < -.03); q[:, 2] += g * lift(q[:, 0])
    d = q - ec; r = np.linalg.norm(d, axis=1); near = np.clip(1 - np.abs(r - er) / .012, 0, 1); el = np.arctan2(d[:, 2], -d[:, 1]); t = near * np.clip(el / .35, -1, 1); a = -np.where(t > 0, .30 * X["lid"], .12 * X["lid"]) * np.abs(t) * np.sign(t)
    y, z = d[:, 1].copy(), d[:, 2].copy(); d[:, 1], d[:, 2] = y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a); shift = np.array([.0025, .005, 0]); rim = lids * np.clip(1 - np.abs(r - er * 1.03) / .008, 0, 1) * on(28) * ~on(27) * (d[:, 1] < 0); fall = 1 / (1 + (np.maximum(r - er * 1.05, 0) / .022) ** 2.2); q = ec + d * (1 + (eye - 1) * fall + rim)[:, None] + shift * fall[:, None]; ec = ec + shift; er *= eye
    V = q * np.stack([sg, np.ones(len(sg)), np.ones(len(sg))], 1); V[ax < 1e-5, 0] = 0
    # colours: warm cheeks, nose and ears, darker lids, natural lips
    k = lin(skin); C = np.tile(k, (len(V), 1)); red = np.clip(.55 * gs(((q - (.073, -.105, 1.588)) ** 2).sum(1), .019) + .6 * gs(((q - (0, -.17, 1.58)) ** 2).sum(1), .016) + .55 * on(29) + .2 * (q[:, 2] < 1.5) * (q[:, 2] > 1.46), 0, 1)
    C = C * (1 - red[:, None]) + k * (1.08, .66, .60) * red[:, None]; L_ = np.maximum(np.where((lips[0] | lips[1]) & (O[:, 1] < mc[1]), 1., 0.), lipc) * np.clip((cw - .004 - ax) / .012, 0, 1); C = C * (1 - .75 * L_[:, None]) + lin(lip) * .85 * L_[:, None]; lid = .12 * on(28) * (O[:, 2] > 1.626); C *= 1 - lid[:, None]; inside = (on(49) | (on(47, 48) & ~on(44, 46) & (O[:, 1] > mc[1] - .010))) * 1.; inside = np.minimum(inside, avg(inside)); C = C * (1 - inside[:, None]) + np.array([.075, .009, .009]) * inside[:, None]
    rough = .5 - .1 * gs(((q - (0, -.16, 1.60)) ** 2).sum(1), .03) - .17 * L_ - .1 * inside
    keep = np.isin(S, [6, 27, 28, 29, 37, 44, 45, 46, 47, 48, 49]); o = mesh("head", V, F[keep], skin_mat(), sub=2); colours(o, C, rough); out.append(o)
    # a knitted jumper over the same body, with a ribbed collar
    top_ = np.isin(S, [259, 260, 263, 262, 258]); nv = np.zeros_like(V); A = V[F]; fn = np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1]); [np.add.at(nv, F[:, i], fn) for i in range(4)]; nv /= np.maximum(np.linalg.norm(nv, axis=1, keepdims=True), 1e-9)
    U = V + nv * .010; own = on(259, 260, 263, 262, 258)
    for _ in range(14): U = np.where((own & ~on(6))[:, None], U + .5 * (avg(U) - U), U)
    U += nv * .006 * own[:, None]; knit = mat(shirt, .9, vary=.03, sss=.02); n_, l_, b_ = nodes(knit); b_.inputs["Sheen Weight"].default_value = .35; b_.inputs["Sheen Roughness"].default_value = .4; tc = n_.new("ShaderNodeNewGeometry"); wv = n_.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 75; wv.inputs["Distortion"].default_value = 1.2; wv.inputs["Detail"].default_value = 1; wv.inputs["Detail Scale"].default_value = 40; l_.new(tc.outputs["Position"], wv.inputs["Vector"]); bp = n_.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .0015; l_.new(wv.outputs[0], bp.inputs["Height"]); l_.new(bp.outputs[0], b_.inputs["Normal"])
    jumper and out.append(mesh("jumper", U, F[top_], knit, sub=2)); nk_ = on(6) & on(259, 260); ring = U[nk_]; ang = np.arctan2(ring[:, 0], -(ring[:, 1] - ring[:, 1].mean())); ring = ring[np.argsort(ang)]; aa = np.linspace(0, 2 * math.pi, 240, endpoint=False); sa = np.sort(ang)
    ctr = np.stack([np.interp(aa, sa, ring[:, i], period=2 * math.pi) for i in range(3)], 1); ker = np.ones(17) / 17; ctr = np.stack([np.convolve(np.concatenate([ctr[-8:, i], ctr[:, i], ctr[:8, i]]), ker, "valid") for i in range(3)], 1); rad = ctr - ctr.mean(0); rad[:, 2] = 0; rad /= np.linalg.norm(rad, axis=1, keepdims=True); bb_ = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    rr = .0085 + .0011 * np.cos(aa * 60); cv = (ctr[:, None] + rad[:, None] * (np.cos(bb_)[None, :, None] * rr[:, None, None] * .8) + np.array([0, 0, 1]) * (np.sin(bb_)[None, :, None] * rr[:, None, None] * 1.35 + .004)).reshape(-1, 3); ii = np.arange(240 * 16).reshape(240, 16); cf = np.stack([ii, np.roll(ii, -1, 0), np.roll(np.roll(ii, -1, 0), -1, 1), np.roll(ii, -1, 1)], -1).reshape(-1, 4); jumper and out.append(mesh("collar", cv, cf, knit))
    # eyes
    for s in (-1, 1):
        n1, n2 = 96, 128; th = np.linspace(0, math.pi, n1 + 1)[1:-1]; ph = np.linspace(0, 2 * math.pi, n2, endpoint=False); TH, PH = np.meshgrid(th, ph, indexing="ij"); a = TH.ravel(); p = PH.ravel(); ir = .56
        v = np.stack([np.sin(a) * np.cos(p), -np.cos(a), np.sin(a) * np.sin(p)], 1); v = np.concatenate([v, [[0, -1, 0], [0, 1, 0]]]); a = np.concatenate([a, [0, math.pi]]); p = np.concatenate([p, [0, 0]])
        dish = np.clip(1 - a / ir, 0, 1); inn = v * (1 - .10 * np.clip(dish * 4, 0, 1))[:, None]
        idx = np.arange((n1 - 1) * n2).reshape(n1 - 1, n2); f = np.stack([idx[:-1], idx[1:], np.roll(idx[1:], -1, 1), np.roll(idx[:-1], -1, 1)], -1).reshape(-1, 4); N = (n1 - 1) * n2; cap = np.array([[N, idx[0, i], idx[0, (i + 1) % n2], -1] for i in range(n2)] + [[N + 1, idx[-1, (i + 1) % n2], idx[-1, i], -1] for i in range(n2)]); f = np.concatenate([f, cap])
        u = a / ir; fib = .5 + .5 * np.sin(p * 37 + 3 * np.sin(p * 11)) * np.sin(p * 23 + 1); c_i = lin(iris) * .5 * (1.0 + 1.5 * np.clip(u - .35, 0, .5) + .8 * fib * (u > .4))[:, None] * (.75 + .9 * np.clip(-np.sin(p), 0, 1))[:, None]
        w = np.array([.84, .80, .77]) * (1 - .35 * np.clip((a - 1.0) / .6, 0, 1))[:, None] ** np.array([.4, 1, 1]); st = lambda x, e0, e1: np.clip((x - e0) / (e1 - e0), 0, 1)[:, None]
        c = np.array([.004, .003, .003]) * (1 - st(u, .40, .46)) + c_i * st(u, .40, .46); c = c * (1 - .93 * st(u, .82, .98)); c = c * (1 - st(u, .97, 1.08)) + w * st(u, .97, 1.08)
        m = painted(.35, .0, 0, 60, 0); nn, ll, bb = nodes(m); bb.inputs["Subsurface Weight"].default_value = .05; bb.inputs["Subsurface Scale"].default_value = .004
        g = mat("#FFFFFF", .015, vary=0); _, _, gb = nodes(g); gb.inputs["Transmission Weight"].default_value = 1; gb.inputs["IOR"].default_value = 1.376; g.use_raytrace_refraction = True
        rot = Matrix.Rotation(look[0] * 1.0 - s * .035, 3, "Z") @ Matrix.Rotation(-look[1], 3, "X"); rot = np.array(rot); C0 = ec * (s, 1, 1)
        if eevee: bb.inputs["Coat Weight"].default_value = 1; bb.inputs["Coat Roughness"].default_value = .02
        o = mesh("eye", C0 + (inn * er * .985) @ rot.T, f, m); colours(o, c); out.append(o)
        if eevee: continue
        bul = 1 + .05 * np.clip(1 - (a / (ir * 1.12)) ** 2, 0, 1); o = mesh("cornea", C0 + (v * bul[:, None] * er * 1.0) @ rot.T, f, g); o.visible_shadow = False; out.append(o)
    # teeth and tongue
    tv, tf, ts = D["jaw_v"].astype(float), D["jaw_f"], D["jaw_s"]; low = np.isin(np.arange(len(tv)), tf[np.isin(ts, [*range(337, 353), 355, 356])]); tv = tv * (1.0, .96, .96) * (cw / .0465, 1, 1) + (0, -.080 + mc[1] + .107, mz - .0318); up_ = ~low; tv[up_, 2] -= .0035; tv[up_, 1] -= .004; tv[:, 1] += -.0
    a = math.radians(15) * X["jaw"] * low; y, z = tv[:, 1], tv[:, 2] - 1.565; tv[:, 1], tv[:, 2] = y * np.cos(a) - z * np.sin(a), 1.565 + y * np.sin(a) + z * np.cos(a)
    for sets, col, ro in ((list(range(323, 351)), "#F4EEE2", .22), ([351, 352], "#B4444A", .38), ([353, 354, 355, 356], "#9E3B40", .35)): m = mat(col, ro, vary=.02, sss=.15); nodes(m)[2].inputs["Subsurface Scale"].default_value = .004; out.append(mesh("mouth", tv, tf[np.isin(ts, sets)], m, sub=1))

    # hair: guides that are combed over the head, then many strands between them
    tri = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); head = np.isin(np.concatenate([S, S]), [44, 29, 6]); tri = tri[head]; bvh = BVHTree.FromPolygons(V.tolist(), tri.tolist())
    line = lambda y: np.interp(y, [-.12, -.085, -.062, -.05, -.03, -.018, .025, .04, .08], [1.733, 1.728, 1.712, 1.655, 1.632, 1.672, 1.668, 1.60, 1.575])
    A_, B_, C_ = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]; nr = np.cross(B_ - A_, C_ - A_); area = np.linalg.norm(nr, axis=1); nr /= np.maximum(area, 1e-12)[:, None]; sc = np.isin(np.concatenate([S, S])[head], [44]); pr = area * sc * ((A_ + B_ + C_)[:, 2] / 3 > 1.56); pr /= pr.sum()
    def roots(n):
        i = R_.choice(len(tri), n * 2, p=pr); u, v = R_.random((2, n * 2)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; p = A_[i] + (B_ - A_)[i] * u[:, None] + (C_ - A_)[i] * v[:, None]; ok = p[:, 2] > line(p[:, 1]) + .004 * np.sin(p[:, 0] * 260) + R_.normal(0, .0035, len(p)); return p[ok][:n], nr[i][ok][:n]
    K = 36 if long else 14; G, GN = roots(2600); top = np.clip((G[:, 2] - 1.700) / .035, 0, 1) * np.clip((.112 - np.abs(G[:, 0])) / .03, 0, 1); front = np.clip((-.02 - G[:, 1]) / .07, 0, 1)
    ln = G[:, 2] - 1.345 + .06 * top if long else .017 + top * (.058 + .012 * front); side_dir = np.stack([G[:, 0] * .5, np.full(len(G), .55), np.full(len(G), -1.0)], 1); up_dir = np.stack([.85 + 1.0 * G[:, 0], .30 - 1.05 * front, .30 + .25 * front], 1); flow = side_dir * (1 - top)[:, None] + up_dir * top[:, None]; flow /= np.linalg.norm(flow, axis=1, keepdims=True)
    wav = .16 * np.sin(G[:, 0] * 95 + 2 * np.sin(G[:, 1] * 40)) * top; flow[:, 0] += wav; Pg = np.zeros((len(G), K, 3)); Pg[:, 0] = G; dr = GN * (.35 + .75 * top * front + .15 * top)[:, None] + flow; dr /= np.linalg.norm(dr, axis=1, keepdims=True); height = .0025 + top * (.020 + .006 * front)
    if part == "hair": [bpy.data.objects.remove(o) for o in out]; out = []
    if part == "face": K = 0
    if long and K:                                                    # a side parting; the hair lies over the head, then falls
        px = -.028; sd = np.where(G[:, 0] >= px, 1., -1.); body_t = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])[np.isin(np.concatenate([S, S]), [44, 6, 259, 260, 263, 46])]; bvh = BVHTree.FromPolygons((V + (0, 0, 0)).tolist(), body_t.tolist()); height = np.interp(G[:, 2], [1.60, 1.78], [.012, .030]) + R_.random(len(G)) * .010; dr = GN * .5 + np.stack([sd * .8, .35 * np.ones(len(G)), .1 * np.ones(len(G))], 1); dr /= np.linalg.norm(dr, axis=1, keepdims=True); ph_ = R_.random(len(G)) * .8 + G[:, 0] * 25
    for t in range(1, K) if long else ():
        f = t / (K - 1); p0 = Pg[:, t - 1]; over = np.clip((p0[:, 2] - 1.655) / .06, 0, 1) * np.clip((.122 - np.abs(p0[:, 0])) / .075, 0, 1) * np.clip((.10 - p0[:, 1]) / .04, 0, 1); face_ = np.clip((-.055 - p0[:, 1]) / .03, 0, 1) * np.clip((1.73 - p0[:, 2]) / .03, 0, 1)
        want = np.stack([sd * (.95 * over + .05 + .02 * np.sin(f * 5 + ph_)), .55 * over + 1.3 * face_ + .02 * np.cos(f * 5 + ph_), -.25 * over - 1.15 * (1 - over)], 1)
        dr = dr * .62 + want * .38; dr /= np.linalg.norm(dr, axis=1, keepdims=True); p = p0 + dr * (ln / (K - 1))[:, None]
        for i in range(len(p)):
            q0, n0, _, _ = bvh.find_nearest(p[i]); h = (Vector(p[i]) - q0).dot(n0); mn = height[i] * min(1, f * 6)
            if h < mn: p[i] = np.array(q0 + n0 * mn)
        Pg[:, t] = p
    for t in range(1, K) if not long else ():
        f = t / (K - 1); ex = 1 - np.clip((Pg[:, t - 1, 0] - .035) / .055, 0, 1) * top; want = flow * np.stack([ex, ex, ex], 1) + np.stack([(.55 + .5 * f) * top * ex - .1 * (1 - ex), -.35 * top * front * ex + .45 * (1 - ex), -(.2 + 1.0 * top * f) - 1.2 * (1 - ex)], 1); dr = dr * .80 + want * .20; dr /= np.linalg.norm(dr, axis=1, keepdims=True); p = Pg[:, t - 1] + dr * (ln / (K - 1))[:, None]
        for i in range(len(p)):
            q0, n0, _, _ = bvh.find_nearest(p[i]); h = (Vector(p[i]) - q0).dot(n0); mn = height[i] * min(1, f * 2.2)
            if h < mn: p[i] = np.array(q0 + n0 * mn)
        Pg[:, t] = p
    if part != "hair" and part != "all": return finish_face(out, V, F, S, ec, er, eye, girl, lift, hair_mat(hair), R_)
    H, _ = roots(110000 if long else 52000); near3 = np.zeros((len(H), 3), int); dist = np.zeros((len(H), 3))
    for a0 in range(0, len(H), 4000): d = ((H[a0:a0 + 4000, None] - G[None]) ** 2).sum(-1); ix = np.argpartition(d, 3, 1)[:, :3]; near3[a0:a0 + 4000] = ix; dist[a0:a0 + 4000] = np.take_along_axis(d, ix, 1)
    w = 1 / (dist + 1e-7); w /= w.sum(1, keepdims=True); rel = (Pg - Pg[:, :1]); P = H[:, None] + (rel[near3] * w[..., None, None]).sum(1); nl = 700 if long else 210; hold = .55 if long else .25 + .65 * np.clip((H[:, 2] - 1.690) / .035, 0, 1)[:, None, None]; one = np.concatenate([((H[a0:a0 + 4000, None] - G[None, :nl]) ** 2).sum(-1).argmin(1) for a0 in range(0, len(H), 4000)]); tt = np.linspace(0, 1, K)[None, :, None]
    P += (Pg[one] - P) * (hold * tt ** .7) * R_.random((len(H), 1, 1)) ** .18; fz = R_.normal(0, 1, (len(H), 1, 3)) * (.0016 if long else .0013) + (.0003 if long else .0012) * np.sin(tt * 9 + R_.random((len(H), 1, 3)) * 6); P += fz * tt ** 1.5; P = H[:, None] + (P - H[:, None]) * R_.uniform(.94 if long else .80, 1.03, (len(H), 1, 1))
    if long: P = P[~((np.abs(P[..., 0]) < .062) & (P[..., 1] < .01) & (P[..., 2] < 1.56)).any(1)]      # none across the throat
    hm = hair_mat(hair, .22 if long else .30); out.append(strands("hair", P, np.linspace(.00017, .00006, K), hm))
    return out if part == "hair" else finish_face(out, V, F, S, ec, er, eye, girl, lift, hm, R_)


def finish_face(out, V, F, S, ec, er, eye, girl, lift, hm, R_):
    """Brows and lashes."""
    face = BVHTree.FromPolygons(V.tolist(), np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])[np.isin(np.concatenate([S, S]), [44, 27, 28, 37])].tolist())
    n = 900; u = R_.random(n); bx = .020 + .066 * u; bz = ec[2] + .056 + .011 * np.sin(np.clip(u * 1.25, 0, 1.25) * math.pi * .62) - .010 * np.clip(u - .62, 0, 1) / .38 + lift(bx); th_ = (.0040 if girl else .0062) * np.clip(u / .12, .55, 1) * (1 - .72 * np.clip((u - .45) / .55, 0, 1)); bz += R_.uniform(-1, 1, n) * th_; Q = []
    for s in (-1, 1):
        for i in range(n):
            q0, n0, _, _ = face.ray_cast(Vector((s * bx[i], -.4, bz[i])), Vector((0, 1, 0)))
            if q0 is None: continue
            dv = Vector((s * (.35 + .8 * u[i]), 0, .9 - 1.35 * u[i] + R_.normal(0, .12))).normalized(); dv = (dv - n0 * dv.dot(n0)).normalized(); le = .0115 * R_.uniform(.7, 1.1) * (1 - .3 * u[i]); Q.append([np.array(q0 + dv * le * t + n0 * (.0004 + .0022 * math.sin(t * 2.4))) for t in np.linspace(0, 1, 6)])
    out.append(strands("brows", np.array(Q), np.linspace(.00022, .00006, 6), hm)); Q = []
    allf = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])[np.isin(np.concatenate([S, S]), [44, 27, 28, 37])]; lidb = BVHTree.FromPolygons(V.tolist(), allf.tolist())
    for s in (-1, 1):
        rimp = []
        for x in np.linspace(-.93, .93, 90) * er:
            for z in np.arange(-.002, .045 * eye, .0006):
                e2 = er * er - x * x - z * z
                if e2 <= 0: break
                h = lidb.ray_cast(Vector((s * ec[0] + x, -.4, ec[2] + z)), Vector((0, 1, 0)))[0]
                if h is not None and h.y < ec[1] - math.sqrt(e2) - .0002:
                    if z > 0: rimp.append(tuple(h))
                    break
        if len(rimp) < 12: continue
        rimp = np.array(rimp); ker = np.ones(9) / 9; pad = np.concatenate([np.repeat(rimp[:1], 4, 0), rimp, np.repeat(rimp[-1:], 4, 0)]); rimp = np.stack([np.convolve(pad[:, i], ker, "valid") for i in range(3)], 1)
        n = 420 if girl else 220; f = R_.random(n); u = f * (len(rimp) - 1); base = np.stack([np.interp(u, np.arange(len(rimp)), rimp[:, i]) for i in range(3)], 1); wing = np.clip(f if s > 0 else 1 - f, 0, 1); lock = np.round(wing * 15) / 15
        for b, w_, lk in zip(base, wing, lock):
            le = (.0108 if girl else .0050) * (.45 + .75 * w_) * R_.uniform(.8, 1.05); dv = np.array([s * (-.25 + 1.05 * w_ + 1.6 * (lk - w_)), -.80, .10]); Q.append([b + (0, -.0004, -.0003) + dv * le * t + np.array([0, .15, .75]) * le * t * t for t in np.linspace(0, 1, 6)])
    if Q: out.append(strands("lashes", np.array(Q), np.linspace(.00050, .00006, 6), hair_mat("#0A0605", .4)))
    return out


def grow(parts, k):
    """Group the parts and enlarge them k times, with the fineness of skin, hair and cloth kept right."""
    for m in {m for o in parts for m in o.data.materials}:
        for n in m.node_tree.nodes:
            if n.type in ("TEX_NOISE", "TEX_VORONOI", "TEX_WAVE"): n.inputs["Scale"].default_value /= k
            if n.type == "BUMP": n.inputs["Distance"].default_value *= k
            if n.type == "BSDF_PRINCIPLED": n.inputs["Subsurface Scale"].default_value *= k
    g = group(parts); g.scale = (k,) * 3; return g


class Star:
    """The head for film_person(head=Star(...)): takes the same values as star()."""
    moods = EXPR
    def __init__(self, **look): self.look = look
    def frame(self, now, blink, talk):
        now = np.array(now, float); now[0] += .55 * talk; now[2] += (-2.6 - now[2]) * blink; return now
    def build(self, mood, part): return star(mood=mood, part=part, jumper=False, **self.look)


BOY = dict(body="male", skin="#EFAF8E", shape=(.10, 0, .004))
GIRL = dict(body="female", skin="#F6BFA3", hair="#2A150D", iris="#5A3418", eye=1.36, lip="#C8434F", shape=(-.02, 1, -.006))


def boy(**k): return film_person(head=Star(**BOY), body="male", skin=BOY["skin"], **{"shirt": "#C8231B", "trousers": "#2B3A5C", **k})
def girl(**k): return film_person(head=Star(**GIRL), body="female", skin=GIRL["skin"], **{"shirt": "#E9A51C", "trousers": "#2F4C7A", **k})
