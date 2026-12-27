"""Soft sculpted shapes for film-like 3D people, made from distance fields. Nothing in it needs a credit line.
from sculpt import *   carve(function, low corner, high corner, step, material, colour) returns a smooth object."""
from bl_kit import *
import sys
from pathlib import Path
import numpy as np

V = lambda *a: np.array(a, np.float32)
def L(d): return np.sqrt((d * d).sum(-1))
def orb(P, c, r): return L(P - V(*c)) - r
def egg(P, c, r):
    q = (P - V(*c)) / V(*r); k = L(q); return (k - 1) * min(r) * (0.6 + 0.4 * k / np.maximum(k, 1e-6))
def rod(P, a, b, r1, r2=None):
    a, b = V(*a), V(*b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return L(P - a - t[..., None] * d) - (r1 + ((r1 if r2 is None else r2) - r1) * t)
def path(P, pts, rs, k=.02):
    out = None
    for a, b, r1, r2 in zip(pts, pts[1:], rs, rs[1:]):
        s = rod(P, a, b, r1, r2); out = s if out is None else mix(out, s, k)
    return out
def mix(a, b, k):                    # soft join
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def cut(a, b, k=.01): return -mix(-a, b, k)      # take b out of a, soft edge
def side(P): Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); return Q      # both halves at once


def carve(f, lo, hi, step, m, colour=None):
    """Mesh of f < 0 inside the box, by surface nets."""
    ax = [np.arange(l, h + step, step, np.float32) for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1); D = f(P).astype(np.float32); n = D.shape
    S = D < 0; c = tuple(slice(0, k - 1) for k in n)
    count = sum(S[i:n[0]-1+i, j:n[1]-1+j, k:n[2]-1+k].astype(np.int8) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    act = (count > 0) & (count < 8); idx = np.argwhere(act); ids = np.full(act.shape, -1, np.int64); ids[act] = np.arange(len(idx))
    tot, num = np.zeros((len(idx), 3), np.float32), np.zeros(len(idx), np.float32)
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in corners:
        for d in range(3):
            if a[d]: continue
            b = tuple(1 if e == d else a[e] for e in range(3))
            va, vb = D[tuple((idx + a).T)], D[tuple((idx + b).T)]; x = (va < 0) != (vb < 0)
            t = np.where(x, va / np.where(x, va - vb, 1), 0); p = np.tile(np.array(a, np.float32), (len(idx), 1)); p[:, d] += t
            tot += p * x[:, None]; num += x
    vs = (idx + tot / num[:, None]) * step + V(*lo); faces = []
    for d in range(3):
        u, w = (d + 1) % 3, (d + 2) % 3; sl = [slice(1, k - 1) for k in n]; sl[d] = slice(0, n[d] - 1); s2 = list(sl); s2[d] = slice(1, n[d])
        A, B = S[tuple(sl)], S[tuple(s2)]; e = np.argwhere(A != B); off = np.array([1, 1, 1]); off[d] = 0; e = e + off; inside = A[tuple((e - off).T)]
        def at(du, dw): q = e.copy(); q[:, u] -= du; q[:, w] -= dw; return ids[tuple(q.T)]
        q = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], 1); q[~inside] = q[~inside][:, ::-1]; faces.append(q)
    faces = np.concatenate(faces); me = bpy.data.meshes.new("carve"); me.from_pydata(vs.tolist(), [], faces.tolist()); me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if colour is not None:
        col = np.ones((len(vs), 4), np.float32); col[:, :3] = colour(vs); me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", col.ravel())
    o = bpy.data.objects.new("carve", me); bpy.context.collection.objects.link(o)
    sm = o.modifiers.new("s", "SMOOTH"); sm.factor, sm.iterations = .5, 3
    return o


def lin(h): return np.array(rgb(h)[:3], np.float32)
def painted(rough=.45, sss=.0, bump=0., scale=60, coat=0., radius=(1, .35, .2), size=.03):
    """Takes its colour from carve(colour=...)."""
    m = mat("#FFFFFF", rough, vary=0, bump=bump, scale=scale, sss=sss); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"
    for l in list(b.inputs["Base Color"].links): nt.links.remove(l)
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Subsurface Radius"].default_value, b.inputs["Subsurface Scale"].default_value, b.inputs["Coat Weight"].default_value = radius, size, coat
    return m


EYE, R = (.172, -.262, .05), .142         # one eye; the other is its mirror


# opening of the lids (half width, half height, shift), mouth (half width, half height, place, curve), jaw drop, brow (height, lift inside)
MOODS = {"calm": (.126, .084, 0, .082, .008, -.30, .012, 0, .222, .012), "happy": (.126, .078, .002, .135, .042, -.295, .055, .012, .232, .0),
         "shock": (.128, .108, 0, .082, .078, -.318, 0, .035, .255, .1), "worried": (.124, .092, -.004, .078, .014, -.305, -.024, 0, .215, .13),
         "talk": (.126, .084, 0, .088, .042, -.31, .008, .02, .23, .02), "angry": (.126, .066, -.008, .09, .012, -.305, -.02, 0, .165, -.1)}


def film_head(skin="#CF8F62", hair="#1C1210", iris="#6B3A17", mood="shock", cold=.3, look=(0, 0), part="all", neck=.165):
    """A sculpted head about 1.1 high around 0,0,0, facing -Y. mood: a name from MOODS, or its ten numbers. Returns its parts; group() and scale them.
    part: all, or only "face" (skin, brows, mouth), "eyes" or "back" (hair under a hat)."""
    M = MOODS[mood] if isinstance(mood, str) else mood; parts = []
    ex, ey, ez = EYE
    op, (mw, mh, mz, curve), drop, (bz, bt) = M[:3], M[3:7], M[7], M[8:]; bend = lambda x: curve * (x / mw) ** 2
    def f(P):
        Q = side(P)
        d = egg(P, (0, .06, .2), (.425, .45, .42)); d = mix(d, egg(P, (0, -.035, -.12 - drop / 2), (.372, .345, .345)), .16)
        d = mix(d, egg(P, (0, -.24, -.395 - drop), (.13, .11, .08)), .16); d = mix(d, egg(Q, (.23, -.195, -.15), (.16, .155, .15)), .12)
        d = mix(d, egg(Q, (.13, -.29, .25), (.14, .05, .06)), .22)
        d = cut(d, egg(Q, (ex, ey - .12, ez), (.12, .08, .1)), .14)
        d = mix(d, orb(Q, EYE, R + .018), .06)
        q = Q - V(*EYE); tilt = q[..., 2] - .10 * (q[..., 0]) ; ap = (np.sqrt((q[..., 0] / op[0]) ** 2 + ((tilt - op[2]) / op[1]) ** 2) - 1) * op[1]
        d = cut(d, np.maximum(ap, q[..., 1] + .03), .016); d = np.maximum(d, -(orb(Q, EYE, R - .002)))
        n = mix(rod(P, (0, -.34, .06), (0, -.45, -.085), .024, .044), egg(P, (0, -.466, -.098), (.06, .056, .05)), .05)
        n = mix(n, egg(Q, (.047, -.42, -.113), (.034, .042, .03)), .03); d = mix(d, n, .06)
        d = cut(d, egg(Q, (.025, -.44, -.146), (.014, .022, .014)), .012)
        # lips and mouth
        y0 = -.335; a = np.sqrt((P[..., 0] / (mw + .018)) ** 2 + ((P[..., 2] - mz - bend(P[..., 0])) / (mh + .018)) ** 2); ring = np.sqrt(((a - 1) * (min(mw, mh) + .018)) ** 2 + ((P[..., 1] - y0 - .32 * P[..., 0] ** 2 / .16 * .5) * .8) ** 2) - .021
        d = mix(d, ring, .04); W = P.copy(); W[..., 2] -= bend(P[..., 0]); d = cut(d, egg(W, (0, y0 + .03, mz), (mw, .16, mh)), min(.014, mh))
        # ears
        e = egg(Q, (.425, .07, .0), (.05, .1, .135)); e = cut(e, egg(Q, (.47, .045, .015), (.035, .062, .09)), .03); d = mix(d, e, .04)
        return mix(d, rod(P, (0, .1, -.3), (0, .13, -.85), neck, neck + .015), .12)
    base, red, lip = lin(skin), lin("#C2473A"), lin("#A9503F")
    def c(p):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0]); g = lambda ctr, r: np.exp(-(((q - V(*ctr)) / r) ** 2).sum(1))[:, None]
        k = np.clip(.75 * g((.25, -.32, -.12), .1) + .95 * g((0, -.5, -.11), .075) + .8 * g((.46, .06, 0), .1), 0, 1) * cold
        o = base * (1 - .55 * k) + red * .55 * k; a = np.sqrt((p[:, 0] / (mw + .03)) ** 2 + ((p[:, 2] - mz - bend(p[:, 0])) / (mh + .03)) ** 2)
        l = (np.clip(1.17 - a, 0, .14) / .14)[:, None] * (p[:, 1:2] < -.2); o = o * (1 - .6 * l) + lip * .6 * l
        inn = ((a < .8) & (p[:, 1] > -.325) & (p[:, 1] < 0))[:, None]; o = np.where(inn, lin("#3A0A0C"), o)
        lid = np.clip((orb(q, EYE, R + .03)) / -.02, 0, 1)[:, None]; return o * (1 - .22 * lid) + lin("#7A3A2A") * .22 * lid
    if part in ("all", "face"): parts = [carve(f, (-.56, -.62, -.8), (.56, .56, .66), .0085, painted(.5, .25, .04, 90, .04), c)]
    # eyes: colour by the angle from where they look
    for k in (-1, 1):
        ctr = V(k * ex, ey, ez); g = V(look[0] - k * .03, -1, look[1]); g /= L(g)
        def ec(p, ctr=ctr, g=g):
            d = p - ctr; t = np.arccos(np.clip((d @ g) / L(d), -1, 1)); up = d[:, 2] / R; o = np.tile(lin("#F7F4F0"), (len(p), 1)); dark, mid = lin(iris) * .35, lin(iris)
            a = np.arctan2(d[:, 2], d[:, 0]); ray = .85 + .3 * np.sin(a * 23) * np.sin(a * 9 + 1); s = np.clip((t - .25) / .27, 0, 1)[:, None]
            ir = (mid * (1.9 - 1.1 * s) * (1.15 - .75 * np.clip(up * 3 + .35, 0, 1)[:, None])) * ray[:, None]; o = np.where((t < .56)[:, None], ir, o); o = np.where(((t > .5) & (t < .57))[:, None], dark * .5, o); return np.where((t < .25)[:, None], 0.002, o)
        if part in ("all", "eyes"):
          bpy.ops.mesh.primitive_uv_sphere_add(radius=R, location=ctr.tolist(), segments=512, ring_count=256); o = bpy.context.object; o.data.materials.append(painted(.12, 0, coat=1)); [setattr(p, "use_smooth", True) for p in o.data.polygons]
          vs = np.array([v.co for v in o.data.vertices], np.float32) + ctr; col = np.ones((len(vs), 4), np.float32); col[:, :3] = ec(vs); o.data.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", col.ravel()); parts.append(o)
        if part in ("eyes", "back"): continue
        up = lambda t, r: (ctr + V(k * op[0] * math.cos(t), -math.sqrt(max(0, r * r - (op[0] * math.cos(t)) ** 2 - (op[2] + op[1] * math.sin(t) + .1 * op[0] * math.cos(t)) ** 2)), op[2] + op[1] * math.sin(t) + .1 * op[0] * math.cos(t))).tolist()
        parts.append(tube([up(t, R + .02) for t in np.linspace(.25, 2.85, 14)], .0055, mat("#120A08", .6, vary=0)))
        # brow: a thick tapered tuft
        pts = [(k * .055, -.405, bz + bt * .3), (k * .12, -.418, bz + .035 + bt * .2), (k * .2, -.392, bz + .035), (k * .29, -.315, bz - .015 - bt * .3)]
        hc = lin(hair); lo, hi = np.min(pts, 0) - .06, np.max(pts, 0) + .06
        def bf(P, pts=pts): return path(P, pts, (.013, .022, .019, .005), .02) + .0008 * np.sin(P[..., 0] * 170 + P[..., 2] * 260 * k)
        parts.append(carve(bf, lo, hi, .005, painted(.6), lambda p: np.tile(hc * 1.3, (len(p), 1))))
    if mh > .03 and part in ("all", "face"):
        parts.append(carve(lambda P: np.maximum(np.abs(L((P - V(0, -.13, mz)) * V(1, 1, 0)) - .155) - .012, np.abs(P[..., 2] - bend(P[..., 0]) * .9 - (mz + mh - .008)) - .026) - .006 + .0025 * np.cos(P[..., 0] * 150) ** 8, (-.16, -.32, mz + mh - .06), (.16, -.12, mz + mh + .09), .005, mat("#FBF7EE", .2, vary=0, sss=.1)))
        parts.append(carve(lambda P: egg(P, (0, -.2, mz - mh + .012), (mw * .8, .11, .035)), (-.15, -.34, mz - mh - .06), (.15, -.05, mz - mh + .08), .007, mat("#C8504E", .3, vary=0, sss=.2)))
    if part in ("face", "eyes"): return parts
    # hair round the ears and at the back, under the hat
    def h(P):
        Q = side(P); d = np.maximum(egg(P, (0, .085, .19), (.455, .465, .45)), -(P[..., 1] + .06 - .5 * np.clip(.1 - P[..., 2], 0, 1) * 0)); d = np.maximum(d, -(P[..., 2] + .16 - .3 * (P[..., 1] < .1) * 0))
        d = mix(d, rod(Q, (.4, -.09, .3), (.372, -.115, -.02), .045, .012), .05)
        return d + .009 * np.sin(np.arctan2(P[..., 1], P[..., 0]) * 46 + np.sin(P[..., 2] * 9) * 1.5)
    parts.append(carve(h, (-.55, -.3, -.3), (.55, .62, .7), .0085, painted(.5, coat=.15), lambda p: np.tile(lin(hair) * 1.4, (len(p), 1))))
    return parts


def ribs(P, n, c=(0, .05)): return np.abs(np.cos(np.arctan2(P[..., 1] - c[1], P[..., 0] - c[0]) * n / 2))


def woolly(color, scale=70):
    return mat(color, .85, vary=.08, bump=.45, scale=scale, sss=.05)


def wool_hat(color="#F0641E", cuff="#FFF1D8"):
    """For film_head(): a ribbed dome with a turned-up edge, higher in front."""
    def dome(P):
        d = np.maximum(egg(P, (0, .055, .27), (.485, .505, .47)), -(P[..., 2] + .2 * P[..., 1] - .325)); return d - .012 * ribs(P, 56) - .003 * np.cos(P[..., 2] * 190)
    def edge(P):
        q = (np.sqrt((P[..., 0] / .5) ** 2 + ((P[..., 1] - .055) / .52) ** 2) - 1) * .5; z = P[..., 2] + .2 * P[..., 1] - .372
        a, b = np.abs(q) - .012, np.abs(z) - .062; return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - .024 - .013 * ribs(P, 60) - .003 * np.cos(P[..., 2] * 190)
    return [carve(dome, (-.55, -.55, .15), (.55, .65, .8), .0075, woolly(color)), carve(edge, (-.6, -.6, .1), (.6, .7, .62), .0075, woolly(cuff))]


def scarf(color="#2456C8"):
    """Two thick wound layers round the neck of film_head()."""
    def f(P):
        a = np.arctan2(P[..., 1] - .08, P[..., 0]); out = None
        for z, r, w, tilt, ph in ((-.68, .33, .115, .05, 0), (-.525, .3, .09, -.045, 2)):
            q = np.sqrt((L((P - V(0, .08, 0)) * V(1, 1, 0)) - r) ** 2 + ((P[..., 2] - z - tilt * np.sin(a + ph) - .012 * np.sin(5 * a + ph)) * .85) ** 2) - w - .01 * np.sin(a * 3 + P[..., 2] * 40 + ph); out = q if out is None else mix(out, q, .012)
        return out - .004 * np.cos(a * 70 + P[..., 2] * 60)
    return carve(f, (-.5, -.45, -.95), (.5, .6, -.35), .0085, woolly(color))


def padded(points, radii, color, seams=5, step=.006, dent=.16):
    """A quilted sleeve or body along points, pinched at the seams."""
    pts = [V(*p) for p in points]; m = mat(color, .42, vary=.03, bump=.12, scale=16, sss=.04)
    def f(P):
        best = None; n = len(pts) - 1
        for i in range(n):
            d = pts[i + 1] - pts[i]; t = np.clip(((P - pts[i]) @ d) / (d @ d), 0, 1); u = (i + t) / n
            r = (radii[i] + (radii[i + 1] - radii[i]) * t) * (1 - dent * (1 - np.abs(np.sin(np.pi * seams * u)) ** .5)); q = L(P - pts[i] - t[..., None] * d) - r; best = q if best is None else mix(best, q, .03)
        a = np.arctan2(P[..., 2], P[..., 0]); return best + .0025 * np.sin(P[..., 0] * 70 + 3 * np.sin(P[..., 2] * 50)) * np.sin(P[..., 2] * 60 + P[..., 1] * 40)
    w = max(radii) * 1.15; return carve(f, np.min(pts, 0) - w, np.max(pts, 0) + w, step, m)


def hairdo(color="#1C1210", long=False):
    """Swept-back hair for film_head() without a hat; long falls to the shoulders."""
    c = lin(color) * 1.5
    def f(P):
        d = np.maximum(egg(P, (0, .09, .21), (.462, .47, .455)), .33 - .75 * np.clip(P[..., 1] + .25, 0, .6) - P[..., 2])
        for i in range(9):
            x = -.36 + i * .09; e = abs(x); w = .02 * math.sin(i * 2.4)
            d = mix(d, path(P, [(x, -.31 + e * .45, .42 - e * .32), (x * 1.02 + .03, -.33 + e * .5 + w, .57 - e * .3), (x * .98 + .07, -.12 + e * .2, .71 - e * .42 + w), (x * .8 + .08, .22, .66 - e * .3)], (.03, .072, .075, .05), .03), .022)
        Q = side(P); d = mix(d, rod(Q, (.4, -.1, .3), (.375, -.115, -.03), .042, .014), .05)
        if long:
            back = np.maximum(egg(P, (0, .13, -.08), (.5, .4, .62)), -(P[..., 1] + .06 + .1 * np.cos(P[..., 2] * 5))); d = mix(d, np.maximum(back, -.56 - P[..., 2]), .06)
            return d + .011 * np.sin(np.arctan2(P[..., 0], P[..., 1]) * 30 + 2.5 * np.sin(P[..., 2] * 5)) * np.clip((.35 - P[..., 2]) * 4, 0, 1)
        return d + .006 * np.sin((P[..., 0] - .25 * P[..., 1]) * 105 + 2 * np.sin(P[..., 1] * 9)) * (P[..., 2] > .1)
    return carve(f, (-.62, -.5, -.76), (.62, .68, .84), .0095, painted(.55, coat=.05), lambda p: np.tile(c, (len(p), 1)))


class Film:
    """A film_person(). Handles to move with key(), rotation in degrees: .root, .torso, .head, .arm_l/.arm_r (shoulder), .fore_l/.fore_r (elbow),
    .hand_l/.hand_r, .leg_l/.leg_r (hip), .shin_l/.shin_r (knee), .foot_l/.foot_r. l is the left of the picture."""


HANDS = {*range(272, 287), 359}


def _skin(V, F, W, B, rig, pick, push, m, thick=0, smooth=0, hem=None):
    """One layer over the body: the faces in pick, moved out by push (metres, one per point), bending with the rig."""
    from mathutils import Vector
    n = np.zeros_like(V); A = V[F]; fn = np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1])
    for i in range(4): np.add.at(n, F[:, i], fn)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); idx, inv = np.unique(F[pick], return_inverse=True); f = inv.reshape(-1, 4); v = (V + n * np.reshape(push, (-1, 1)))[idx]
    E = np.unique(np.sort(np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0); cnt = np.bincount(E.ravel(), minlength=len(v))
    for _ in range(smooth):
        q = np.zeros_like(v); np.add.at(q, E[:, 0], v[E[:, 1]]); np.add.at(q, E[:, 1], v[E[:, 0]]); v = v + .5 * (q / cnt[:, None] - v)
    if hem is not None:                                       # a straight lower edge
        a, c = np.unique(np.sort(np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0, return_counts=True); rim = np.unique(a[c == 1]); rim = rim[(np.abs(v[rim, 2] - hem) < .06) & (np.abs(v[rim, 0]) < .17)]; v[rim, 2] = hem
    me = bpy.data.meshes.new("skin"); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.materials.append(m)
    o = bpy.data.objects.new("skin", me); bpy.context.collection.objects.link(o); w = W[idx]
    for j, b in enumerate(B):
        g = o.vertex_groups.new(name=str(b))
        for i in np.nonzero(w[:, j])[0]: g.add([int(i)], float(w[i, j]) / 255, "REPLACE")
    a = o.modifiers.new("rig", "ARMATURE"); a.object = rig
    if thick: s = o.modifiers.new("thick", "SOLIDIFY"); s.thickness = thick; s.offset = -1
    s = o.modifiers.new("sub", "SUBSURF"); s.levels = 0; s.render_levels = 1
    return o


def film_person(at=(0, 0, 0), skin="#CF8F62", hair="#1C1210", iris="#6B3A17", shirt="#E3261C", trousers="#26304A", shoes="#F3F0EA", body="male", long_hair=False,
                hat=False, warm=False, face=((1, "calm"),), blink=(), talk=None, head=None):
    """An adult about 1.7 m tall in the look of an animated film, facing -Y, standing at `at`. Handles: see Film.
    face: [(frame, mood), ...] changes over 5 frames. blink: frames. talk: (first, last) frame of speaking. warm: padded jacket, gloves and scarf.
    key(p.arm_r, "rotation_euler", [(1, (0, 0, 0)), (20, (-70, 0, 0))]): x swings a limb forward (minus) or back, y moves it sideways."""
    p = Film(); end = bpy.context.scene.frame_end; face = sorted(face); table = head.moods if head else MOODS
    # the face of each frame
    def mood_at(f):
        now = np.array(table[face[0][1]], float)
        for a, m in face:
            if f >= a: now = now + (np.array(table[m]) - now) * min(1, round((f - a + 1) / 5 * 3) / 3)
        if head:
            say = (0, .5, 1, .4, .8, .2, .9, .5)[int((f - talk[0]) / 3) % 8] if talk and talk[0] <= f <= talk[1] else 0
            return tuple(np.round(head.frame(now, max([(1, .55, .25)[abs(f - b)] for b in blink if abs(f - b) <= 2] or [0]), say), 2).tolist())
        if talk and talk[0] <= f <= talk[1]:
            o = (0, .5, 1, .4, .8, .2, .9, .5)[int((f - talk[0]) / 3) % 8]; now[3:8] += (np.array(MOODS["talk"])[3:8] - now[3:8]) * o
        for b in blink:
            if abs(f - b) <= 2: now[1] = max(.004, now[1] * (0, .45, .8)[abs(f - b)])
        return tuple(np.round(now, 3).tolist())
    seen = {}
    for f in range(1, end + 1): seen.setdefault(mood_at(f), []).append(f)
    look = dict(skin=skin, hair=hair, iris=iris); parts = [] if head else list(film_head(mood="calm", part="eyes", **look))
    for m, frames in seen.items():
        objs = head.build(m, "face") if head else film_head(mood=m, part="face", neck=.135, **look); parts += objs
        if len(seen) > 1:
            on = set(frames)
            for o in objs:
                for f in sorted({1, *on, *[x + 1 for x in on]}): o.hide_render = f not in on; o.keyframe_insert("hide_render", frame=f)
                _steps(o)
    if head: parts += head.build(face[0][1], "hair")
    else: parts += (wool_hat() + film_head(part="back", **look)) if hat else [hairdo(hair, long_hair)]
    if warm and not head: parts.append(scarf())
    p.head = group(parts, (0, 0, 1.47) if head else (0, 0, 0)); p.head.scale = (.97 if head else .5,) * 3

    # the body: a public domain (CC0) model from Blender Studio's Human Base Meshes, kept in the skill
    D = np.load(next(d for d in (Path(__file__).resolve().parent, *[Path(x) for x in sys.path if x]) for d in (d / "bodies.npz", d.parent / "assets/models/bodies.npz") if d.exists()))
    V, F, T, W, B = (D[f"{body}_{k}"] for k in "vfswb"); F = F.astype(int); J = dict(zip(D[body + "_jn"].tolist(), D[body + "_j"].astype(float))); k = 1.16 / J["top"][2]; V = V.astype(float) * k; J = {a: b * k for a, b in J.items()}
    has = lambda *sets: np.isin(T, list(sets)); pts = lambda q: np.isin(np.arange(len(V)), F[q])
    # a cartoon's hands are a bit larger than life
    h = pts(has(*HANDS)); sgn = np.sign(V[:, :1]); c = J["wrist"] * np.concatenate([sgn, np.ones_like(sgn), np.ones_like(sgn)], 1); V = np.where(h[:, None], c + (V - c) * (1 + .3 * np.clip((c[:, 2:] - V[:, 2:]) / .04, 0, 1)), V)

    from mathutils import Matrix, Vector
    data = bpy.data.armatures.new("rig"); rig = bpy.data.objects.new("rig", data); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    def bone(n, a, b): e = data.edit_bones.new(n); e.head, e.tail = Vector(a), Vector(b)
    side_ = lambda v, s: np.array(v) * (s, 1, 1); at0 = {"root": np.zeros(3), "hips": J["pelvis"], "torso": J["waist"], "neck": J["neck"]}
    bone("hips", J["pelvis"], J["waist"]); bone("torso", J["waist"], J["neck"]); bone("neck", J["neck"], J["top"])
    for n, s in (("l", -1), ("r", 1)):
        for part, a, b in (("arm", "shoulder", "elbow"), ("fore", "elbow", "wrist"), ("hand", "wrist", None), ("leg", "hip", "knee"), ("shin", "knee", "ankle"), ("foot", "ankle", None)):
            b = J[b] if b else J[a] + ((J["wrist"] - J["elbow"]) * .7 if part == "hand" else np.array((0, -.1, -.05))); at0[f"{part}_{n}"] = side_(J[a], s); bone(f"{part}_{n}", side_(J[a], s), side_(b, s))
    bpy.ops.object.mode_set(mode="OBJECT"); rig.hide_render = True
    inner = {}
    def joint(n, up, turn=(0, 0, 0)):                       # a handle, inside it the resting turn, and the bone that follows
        def empty(par, loc=(0, 0, 0)):
            e = bpy.data.objects.new(n, None); bpy.context.collection.objects.link(e); e.parent = par; e.location = Vector(loc); return e
        H = empty(inner[up] if up else None, at0[n] - at0[up] if up else at); N = empty(H); N.rotation_euler = [math.radians(a) for a in turn]; inner[n] = N; setattr(p, n, H)
        if n in data.bones:
            X = empty(N); X.rotation_mode = "QUATERNION"; X.rotation_quaternion = data.bones[n].matrix_local.to_quaternion(); q = rig.pose.bones[n].constraints.new("COPY_TRANSFORMS"); q.target = X
    joint("root", None); joint("hips", "root"); joint("torso", "hips"); joint("neck", "torso")
    out = math.degrees(math.atan2(J["elbow"][0] - J["shoulder"][0], J["shoulder"][2] - J["elbow"][2])); hang = 19 if warm else 16
    for n, s in (("l", -1), ("r", 1)):
        joint("arm_" + n, "torso", (0, s * (out - hang), 0)); joint("fore_" + n, "arm_" + n, (-8, 0, 0)); joint("hand_" + n, "fore_" + n); joint("leg_" + n, "hips"); joint("shin_" + n, "leg_" + n); joint("foot_" + n, "shin_" + n)
    p.head.parent = inner["neck"]; p.head.matrix_parent_inverse = Matrix(); p.head.location = Vector((0, 0, 1.098) if head else (0, -.03, 1.365)) - Vector(at0["neck"])

    cloth = lambda c: mat(c, .85, vary=.02, bump=.12, scale=60, sss=.03); sk = mat(skin, .5, vary=.02, sss=.22); L = lambda *a: _skin(V, F, W, B, rig, *a[:3], *a[3:]); mid = V[F].mean(1); z = V[:, 2]; fore = pts(has(262))
    if warm:
        L(has(258, 259, 260, 262, 263) & (mid[:, 2] > J["hip"][2] + .02), .034 + .014 * np.abs(np.sin(z * 42)) ** .6 - .012 * fore, cloth(shirt), .015, 3, J["hip"][2] + .015); L(has(*HANDS), .009, woolly("#FFB81C", 90))
    else:
        L(has(*HANDS, 262, 263), 0, sk); L(has(258, 259, 260, 263) & (mid[:, 2] > J["hip"][2] + .015) & ~(has(263) & (mid[:, 2] < J["elbow"][2] + .035)), .017 + .012 * pts(has(263)), cloth(shirt), .008, 5, J["hip"][2] + .012)
    L(has(6, 260), 0, sk); low = np.clip((J["hip"][2] - z) / (J["hip"][2] - J["ankle"][2]), 0, 1)
    L(has(256, 257, 258) & (mid[:, 2] < J["waist"][2]), .007 + .022 * low, cloth(trousers), .007, 5)
    sh = mat(shoes, .5, vary=.02); sole = mat("#FFFFFF", .6, vary=0)
    for n, s in (("l", -1), ("r", 1)):
        X, Y = s * (J["ankle"][0] + .004), J["ankle"][1]
        top = lambda P: np.maximum(mix(mix(egg(P, (X, Y - .075, .05), (.057, .115, .05)), egg(P, (X, Y + .025, .065), (.05, .062, .07)), .05), rod(P, (X, Y + .005, .06), (X, Y + .005, .12), .045), .03), .022 - P[..., 2])
        sol = lambda P: np.maximum(mix(egg(P, (X, Y - .075, .02), (.066, .125, .09)), egg(P, (X, Y + .025, .02), (.058, .072, .09)), .05), np.abs(P[..., 2] - .013) - .013) - .003
        for o in (carve(top, (X - .09, Y - .23, 0), (X + .09, Y + .12, .19), .0055, sh), carve(sol, (X - .1, Y - .24, -.02), (X + .1, Y + .13, .05), .005, sole)):
            g = o.vertex_groups.new(name="foot_" + n); g.add(list(range(len(o.data.vertices))), 1, "REPLACE"); o.modifiers.new("rig", "ARMATURE").object = rig
    return p


def walk(p, a, b, to, step=.52):
    """Walk p from where it stands to `to` between frames a and b, ending on both feet, with swinging arms."""
    x0 = tuple(p.root.location); d = math.dist(x0[:2], to[:2]); n = max(1, round(d / step)); key(p.root, "rotation_euler", [(a, (0, 0, math.degrees(math.atan2(to[0] - x0[0], -(to[1] - x0[1])))))])
    key(p.root, "location", [(a, x0), (b, (to[0], to[1], x0[2]))], ease="LINEAR"); A = 22 * min(1.3, d / n / .5); fr = lambda i: a + (b - a) * i / n; hz = p.hips.location.z; hip, up = [], []
    for s, S in (("l", 1), ("r", -1)):
        leg, shin, foot, arm, fore = [(a, (0, 0, 0))], [(a, (0, 0, 0))], [(a, (0, 0, 0))], [(a, (0, 0, 0))], [(a, (0, 0, 0))]
        for i in range(n):
            lead = S * (1 if i % 2 == 0 else -1) > 0; h = fr(i + .5); e = fr(i + 1); last = i == n - 1; q = 0 if last else A * (-1 if lead else 1)
            leg += [(h, (-A * .8 if lead else A * .1, 0, 0)), (e, (q, 0, 0))]; shin += [(h, (48 if lead else 2, 0, 0)), (e, (0 if last or lead else 14, 0, 0))]; foot += [(h, (4 if lead else 0, 0, 0)), (e, (0 if last or lead else 6, 0, 0))]
            arm += [(e, (-q * .9, 0, 0))]; fore += [(e, (0 if last else -18, 0, 0))]
        for nm, k_ in (("leg_", leg), ("shin_", shin), ("foot_", foot), ("arm_", arm), ("fore_", fore)): key(getattr(p, nm + s), "rotation_euler", k_)
    low = (1 - math.cos(math.radians(A))) * hz * .9
    key(p.hips, "location", [(a, hz)] + [q for i in range(n) for q in ((fr(i + .5), hz), (fr(i + 1), hz - (low if i < n - 1 else 0)))], axis=2)


def _steps(o):
    for la in o.animation_data.action.layers:
        for s in la.strips:
            for b in s.channelbags:
                for c in b.fcurves:
                    for q in c.keyframe_points: q.interpolation = "CONSTANT"
