"""People, faces and cut-open bodies built in Blender, for body-cutaway, people-3d and character-story. Copy to a project as
shots/figures.py, then in a shot: from figures import *   Everyone faces the camera at -Y; a person is about 1.7 m tall."""
from bl_kit import *


class Rig:
    """Holds the parts of a figure, so that a shot can move them: rig.head, rig.arm_r, rig.root ..."""


def _soft(color, rough=0.55, sss=0.12):
    return mat(color, rough, vary=0.0, sss=sss)


def _squash(o, x, y, z):
    o.scale = (x, y, z)
    return o


def face(at=(0, 0, 0), size=1.0, mood="calm", iris="#5A3A22", brow="#2A1A14", lids=None):
    """Eyes, brows and mouth on any object. at: the point between the eyes, on the surface. size: width of the face in metres.
    Returns a rig: .root (parent it with stick()), .eyes, .brows, .mouths. Change it over time with feel() and blink()."""
    f, (x, y, z), s = Rig(), at, size
    white, dark = mat("#FFFFFF", 0.12, vary=0), mat("#0E0A0A", 0.1, vary=0)
    f.eyes, f.brows, f.mouths, f.size = [], [], {}, s
    for k in (-1, 1):
        cx = x + k * 0.2 * s
        e = [_squash(ball(0.135 * s, (cx, y, z), white), 1, 0.55, 1.12),
             _squash(ball(0.074 * s, (cx - k * 0.012 * s, y - 0.052 * s, z), mat(iris, 0.15, vary=0)), 1, 0.45, 1),
             _squash(ball(0.042 * s, (cx - k * 0.012 * s, y - 0.078 * s, z), dark), 1, 0.35, 1),
             ball(0.015 * s, (cx + 0.02 * s, y - 0.095 * s, z + 0.03 * s), glow("#FFFFFF", 2))]
        f.eyes.append(group(e, (cx, y, z)))
        b = tube([(cx - 0.11 * s, y - 0.06 * s, z + 0.2 * s), (cx, y - 0.085 * s, z + 0.235 * s), (cx + 0.11 * s, y - 0.06 * s, z + 0.2 * s)],
                 0.021 * s, mat(brow, 0.8, vary=0))
        f.brows.append(group([b], (cx, y, z + 0.21 * s)))
    my, mz, red = y - 0.05 * s, z - 0.33 * s, mat("#7A1F2A", 0.4, vary=0)
    curve = lambda w, d: tube([(x - w * s, my, mz + d * s), (x, my - 0.03 * s, mz - d * s), (x + w * s, my, mz + d * s)], 0.018 * s, red)
    f.mouths = {"calm": curve(0.1, 0.012), "happy": curve(0.15, 0.045), "sad": curve(0.12, -0.035),
                "surprised": _squash(ball(0.075 * s, (x, my, mz), dark), 0.85, 0.35, 1.25)}
    f.mouths = {k: group([o], (x, my, mz)) for k, o in f.mouths.items()}
    f.root = group(f.eyes + f.brows + list(f.mouths.values()), at)
    f.brow0 = [tuple(b.location) for b in f.brows]
    feel(f, 1, mood)
    return f


def feel(f, frame, mood):
    """calm, happy, sad or surprised from this frame on. f is a face, or a person."""
    f = getattr(f, "face", f)
    lift, tilt = {"calm": (0, 0), "happy": (0.02, 0), "sad": (0.01, 16), "surprised": (0.085, 0)}[mood]
    for name, o in f.mouths.items():
        v = (1, 1, 1) if name == mood else (0.001,) * 3
        o.scale = v
        o.keyframe_insert("scale", frame=frame)
        for c in _curves_of(o):
            for k in c.keyframe_points:
                k.interpolation = "CONSTANT"
    for i, b in enumerate(f.brows):
        x, y, z = f.brow0[i]
        side = -1 if i == 0 else 1
        if frame > 4:                         # hold the old look until just before
            b.keyframe_insert("location", frame=frame - 4)
            b.keyframe_insert("rotation_euler", frame=frame - 4)
        b.location, b.rotation_euler = (x, y, z + lift * f.size), (0, math.radians(tilt * side), 0)
        b.keyframe_insert("location", frame=frame)
        b.keyframe_insert("rotation_euler", frame=frame)


def _curves_of(o):
    a = o.animation_data.action
    return [c for la in a.layers for st in la.strips for bag in st.channelbags for c in bag.fcurves]


def blink(f, *frames):
    """blink(person, 20, 66): eyes close and open around each frame."""
    for e in getattr(f, "face", f).eyes:
        key(e, "scale", [k for n in frames for k in ((max(1, n - 3), (1, 1, 1)), (n, (1, 1, 0.06)), (n + 3, (1, 1, 1)))])


def stick(child, parent):
    """Attach a face, prop or group to something that moves. Its place in the world stays."""
    child = getattr(child, "root", child)
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    return child


def person(at=(0, 0, 0), skin="#C98B62", hair="#241814", shirt="#E8472B", trousers="#2E3A55", long_hair=False, mood="calm"):
    """Stylised adult with a big head. Move p.root (whole body), p.head, p.arm_l/p.arm_r (shoulder), p.fore_l/p.fore_r (elbow) with
    key(..., "rotation_euler", ...): x swings an arm forward (negative) and y lifts it sideways. _r is on the right of the picture."""
    p, (x, y, z) = Rig(), at
    sk, hr, sh, tr = _soft(skin), mat(hair, 0.55, vary=0.08, scale=20), _soft(shirt, 0.8, 0), _soft(trousers, 0.85, 0)
    shoe = _soft("#F1EFEA", 0.6, 0)
    H = (x, y, z + 1.42)
    skull = _squash(ball(0.25, H, sk), 1, 0.95, 1.08)
    cap = _squash(ball(0.268, (H[0], H[1] + 0.045, H[2] + 0.055), hr), 1.02, 0.98, 1.0)
    fringe = [_squash(ball(0.1, (H[0] + dx, H[1] - 0.165, H[2] + 0.235 - abs(dx) * 0.25), hr), 1.2, 0.6, 0.62) for dx in (-0.12, 0.0, 0.12)]
    ears = [ball(0.045, (H[0] + k * 0.245, H[1], H[2] - 0.02), sk) for k in (-1, 1)]
    nose = _squash(ball(0.027, (H[0], H[1] - 0.245, H[2] - 0.055), sk), 0.9, 1, 1)
    more = [_squash(ball(0.2, (H[0], H[1] + 0.12, H[2] - 0.17), hr), 1.25, 0.6, 1.35)] if long_hair else []
    p.face = face((H[0], H[1] - 0.222, H[2] + 0.005), 0.44, mood, brow=hair)
    p.head = group([skull, cap, nose, p.face.root] + fringe + ears + more, (x, y, z + 1.2))
    neck = cyl(0.065, 0.16, (x, y, z + 1.17), sk, bevel=0)
    body = [_squash(ball(0.2, (x, y, z + 0.98), sh), 1.05, 0.72, 0.85), cyl(0.185, 0.36, (x, y, z + 0.82), sh, bevel=0.02, r2=0.2),
            _squash(ball(0.19, (x, y, z + 0.66), tr), 1.02, 0.78, 0.6)]
    for o in body[1:2]:
        o.scale = (1, 0.72, 1)
    legs = []
    for k in (-1, 1):
        lx = x + k * 0.095
        legs += [cyl(0.075, 0.56, (lx, y, z + 0.36), tr, bevel=0.01, r2=0.088), _squash(ball(0.09, (lx, y - 0.045, z + 0.05), shoe), 0.95, 1.6, 0.62)]
    arms = []
    for k, side in ((-1, "l"), (1, "r")):
        sx, sz, ez = x + k * 0.225, z + 1.04, z + 0.79
        fore = group([tube([(sx, y, ez), (sx, y, ez - 0.2)], 0.043, sk), ball(0.044, (sx, y, ez), sk), _squash(ball(0.058, (sx, y - 0.005, ez - 0.25), sk), 0.8, 0.95, 1.2),
                      tube([(sx - k * 0.045, y - 0.02, ez - 0.22), (sx - k * 0.06, y - 0.045, ez - 0.27)], 0.017, sk)], (sx, y, ez))
        arm = group([ball(0.072, (sx, y, sz), sh), tube([(sx, y, sz), (sx, y, ez + 0.05)], 0.062, sh), tube([(sx, y, ez + 0.07), (sx, y, ez)], 0.044, sk), fore], (sx, y, sz))
        arm.rotation_euler = (0, math.radians(-7 * k), 0)
        setattr(p, "arm_" + side, arm)
        setattr(p, "fore_" + side, fore)
        arms.append(arm)
    p.root = group([p.head, neck] + body + legs + arms, at)
    return p


# ---------- cut-open bodies ----------
def tissue(color="#D9626A", wet=0.22):
    """Glossy living tissue. Muscle #C8484F, lining #E88A8C, cut face #F0A9A0, fat #F2C14E, cartilage #E9E2D0, bone #F1E8D2."""
    return mat(color, wet, vary=0.07, bump=0.12, scale=7, sss=0.18)


def slab(points, depth=0.5, m=None, y=0.0, holes=(), round_=0.05):
    """A flat cut layer seen from the front: outline [(x, z), ...], with holes for the passages. y is the front face; layers
    further back get a larger y. Edges are rounded, so it looks soft."""
    c = bpy.data.curves.new("slab", "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.extrude, c.bevel_depth, c.bevel_resolution = max(0.001, depth / 2 - round_), round_, 4
    for ring in (points, *holes):
        sp = c.splines.new("BEZIER")
        sp.bezier_points.add(len(ring) - 1)
        for b, (px, pz) in zip(sp.bezier_points, ring):
            b.co = (px, pz, 0)
            b.handle_left_type = b.handle_right_type = "AUTO"
        sp.use_cyclic_u = True
    o = bpy.data.objects.new("slab", c)
    o.rotation_euler, o.location = (math.pi / 2, 0, 0), (0, y + depth / 2, 0)
    bpy.context.collection.objects.link(o)
    if m:
        c.materials.append(m)
    return o


def travel(o, stops):
    """The thing we follow. stops: [(frame, (x, y, z)), ...]; it eases through all of them."""
    key(o, "location", stops)


def body_light(bg="#0B3A3A", size=4.0):
    """Plain dark teal (or black) stage with a soft key from the left and a cool rim."""
    sky(bg, bg, 0.55, 0)
    k = size * size
    lamp((-size, -1.6 * size, 1.2 * size), power=70 * k, size=size, color="#FFF0E2")
    lamp((1.3 * size, -0.4 * size, 0.9 * size), power=45 * k, size=0.6 * size, color="#8FD8FF")
