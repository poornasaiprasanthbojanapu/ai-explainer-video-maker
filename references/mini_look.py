"""Starter for the mini-world style: copy to a project as shots/common.py, then in a shot: from common import *
A small sunny world on one spot. Units are metres; the hero stands near 0,0,0 and the camera looks down on it."""
from bl_kit import *
import random


def world():
    """Bright, clean light. Call after setup()."""
    s = bpy.context.scene
    sky("#4FB4E8", "#E6F6FF", 1.0, 0)
    sun((42, 0, -38), 3.2, "#FFF1D6", 1.5)
    s.view_settings.exposure = 0.0
    s.view_settings.view_transform = "Khronos PBR Neutral"


def land(points, z=0.0, thick=1.6, top="#6CC02B", side="#8A5A34"):
    """Island or river bank from an outline [(x, y), ...], counter-clockwise: grass on top, earth at the sides."""
    n = len(points)
    v = [(x, y, z) for x, y in points] + [(x, y, z - thick) for x, y in points]
    f = [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("land")
    me.from_pydata(v, [], f)
    me.materials.append(mat(top, 0.9, vary=0.18, scale=1.2))
    me.materials.append(mat(side, 0.95, vary=0.25, bump=0.4))
    for i, p in enumerate(me.polygons):
        p.material_index = 0 if i == 0 else 1
    me.update()
    o = bpy.data.objects.new("land", me)
    bpy.context.collection.objects.link(o)
    return o


def round_outline(rx, ry, wobble=0.08, n=48, seed=1):
    r = random.Random(seed)
    a, b = r.uniform(0, 6), r.uniform(0, 6)
    return [(rx * math.cos(t) * (1 + wobble * math.sin(3 * t + a)), ry * math.sin(t) * (1 + wobble * math.sin(4 * t + b)))
            for t in (2 * math.pi * i / n for i in range(n))]


def tree(x, y, s=1.0, z=0.0, color="#3E9B2E"):
    t = cyl(0.12 * s, 0.9 * s, (x, y, z + 0.45 * s), mat("#7A4E2B", 0.9))
    return group([t] + [ball(r * s, (x + dx * s, y + dy * s, z + h * s), mat(color, 0.85, vary=0.2))
                        for r, dx, dy, h in ((.62, 0, 0, 1.35), (.46, .4, .1, 1.1), (.44, -.36, -.14, 1.15), (.4, .05, .1, 1.85))])


def rock(x, y, s=1.0, z=0.0, color="#8B8F92"):
    o = ball(0.5 * s, (x, y, z + 0.22 * s), mat(color, 0.9, vary=0.25, bump=0.5))
    o.scale = (1.25, 0.95, 0.75)
    o.rotation_euler[2] = x * 7 + y * 3
    return o


def house(x=0, y=0, s=1.0, z=0.0, wall="#F7F2E8", roof="#D9432A"):
    """Two-storey house, about 3 m wide at s=1, front towards the camera (-Y)."""
    out = [box((3 * s, 2.2 * s, 2 * s), (x, y, z + s), mat(wall, 0.8, vary=0.04))]
    w, d, h = 1.75 * s, 1.35 * s, 1.1 * s
    me = bpy.data.meshes.new("roof")
    me.from_pydata([(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (-w * .72, 0, h), (w * .72, 0, h)], [],
                   [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])
    me.materials.append(mat(roof, 0.75, vary=0.1))
    r = bpy.data.objects.new("roof", me)
    r.location = (x, y, z + 2 * s)
    bpy.context.collection.objects.link(r)
    out.append(r)
    glassy, wood = mat("#5DB7E0", 0.15, vary=0), mat("#7A4E2B", 0.7)
    for wx in (-1, 0, 1):
        for wz in (0.55, 1.45):
            if wx or wz > 1:
                out.append(box((0.55 * s, 0.06 * s, 0.5 * s), (x + wx * 0.95 * s, y - 1.11 * s, z + wz * s), glassy))
    out.append(box((0.6 * s, 0.08 * s, 0.95 * s), (x, y - 1.11 * s, z + 0.48 * s), wood))
    return group(out)


def drop_in(o, frame, height=6.0):
    """The part falls into place and settles. Use one per spoken line."""
    x, y, z = o.location
    key(o, "location", [(1, (x, y, z + 60)), (max(2, frame - 1), (x, y, z + 60)), (frame, (x, y, z + height)), (frame + 14, (x, y, z))], ease="BOUNCE")


def look_down(size=9.0, target=(0, 0, 0), push=0.92, turn=6, lens=50):
    """High three-quarter camera with a slow push. size: width in metres that fits the frame. The target sits in the upper half,
    clear of the captions."""
    end = bpy.context.scene.frame_end
    x, y, z = target
    far = size * lens / 20.25 * 1.25          # 9:16 frame: 20.25 mm of sensor across
    aim = (x, y - size * 0.32, z)
    def at(k, deg):
        a, e = math.radians(deg), math.radians(48)
        return (x + far * k * math.cos(e) * math.sin(a), y - far * k * math.cos(e) * math.cos(a), z + far * k * math.sin(e))
    camera([(1, at(1, -turn), aim, lens), (end, at(push, turn), aim, lens)])
