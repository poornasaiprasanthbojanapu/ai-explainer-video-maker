"""Building blocks for one 9:16 shot, run inside Blender 5.x by render_shots.py.

Units are metres, Z is up, the camera usually looks along +Y. Colours are "#RRGGBB".
Everything returns the object, so tweak it with plain bpy afterwards.
"""
import math, os, random
import bpy
from mathutils import Matrix, Vector

random.seed(7)


# ---------- scene ----------
def setup(samples=48):
    """Empty the file and set size, frame rate, look. Returns the scene."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    s, r = bpy.context.scene, bpy.context.scene.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y = int(os.environ.get("THUMB_W", 1080)), int(os.environ.get("THUMB_H", 1920))
    r.resolution_percentage = int(os.environ.get("KIT_PERCENT", 100))
    r.fps = int(os.environ.get("KIT_FPS", 30))
    s.frame_start, s.frame_end = 1, int(os.environ.get("KIT_FRAMES", 90))
    s.eevee.taa_render_samples = int(os.environ.get("KIT_SAMPLES", samples))
    s.eevee.use_raytracing = True
    s.eevee.use_shadows = True
    r.use_motion_blur = os.environ.get("KIT_BLUR", "1") == "1"
    r.motion_blur_shutter = 0.35
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = os.environ.get("KIT_LOOK", "AgX - Punchy")
    s.view_settings.exposure = 0.45
    return s


def finish():
    """Render the frames render_shots.py asked for. Call last."""
    s = bpy.context.scene
    im = s.render.image_settings
    im.file_format, im.color_mode, im.compression = "PNG", "RGB", 15
    s.render.use_overwrite = False
    out = os.environ["KIT_OUT"]
    stills = os.environ.get("KIT_STILLS")
    if stills:
        for f in dict.fromkeys((min(5, s.frame_end), (1 + s.frame_end) // 2, s.frame_end)):
            s.frame_set(f)
            s.render.filepath = f"{out}/f{f:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        s.render.filepath = f"{out}/f####.png"
        bpy.ops.render.render(animation=True)


# ---------- materials ----------
def rgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], a)


def mat(color, rough=0.5, metal=0.0, vary=0.12, bump=0.0, scale=3.0, sss=0.0):
    """Painted, plastic, stone or metal surface. vary mottles the colour, bump roughens it."""
    m = bpy.data.materials.new("mat")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Subsurface Weight"].default_value = sss
    if vary or bump:
        pos = n.new("ShaderNodeNewGeometry")
        tex = n.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 6
        l.new(pos.outputs["Position"], tex.inputs["Vector"])
        if vary:
            hsv = n.new("ShaderNodeHueSaturation")
            hsv.inputs["Color"].default_value = rgb(color)
            rng = n.new("ShaderNodeMapRange")
            rng.inputs["To Min"].default_value = 1 - vary * 2
            rng.inputs["To Max"].default_value = 1 + vary * 2
            l.new(tex.outputs[0], rng.inputs["Value"])
            l.new(rng.outputs[0], hsv.inputs["Value"])
            l.new(hsv.outputs[0], b.inputs["Base Color"])
        if bump:
            bn = n.new("ShaderNodeBump")
            bn.inputs["Strength"].default_value = bump
            l.new(tex.outputs[0], bn.inputs["Height"])
            l.new(bn.outputs[0], b.inputs["Normal"])
    return m


def metal(color="#C9CDD2", rough=0.35):
    return mat(color, rough, 1.0, vary=0.04)


def glow(color, strength=6.0):
    """Self-lit: current, heat, highlighted parts, signals."""
    m = mat(color, vary=0)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = rgb(color)
    b.inputs["Emission Strength"].default_value = strength
    return m


def glass(color="#BFE6FF", alpha=0.22, rough=0.05):
    """See-through casing. Cheap and stable in animation; animate alpha with fade()."""
    m = mat(color, rough, vary=0)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Alpha"].default_value = alpha
    m.surface_render_method = "BLENDED"
    m.use_transparency_overlap = False
    return m


def _give(o, m, bevel=0.0, smooth=False):
    if m:
        o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    if smooth or bevel:
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("normals", "WEIGHTED_NORMAL")
    return o


# ---------- shapes ----------
def box(size, loc=(0, 0, 0), m=None, bevel=None, rot=(0, 0, 0)):
    """size=(x,y,z), loc is the centre. Edges are bevelled unless bevel=0."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _give(o, m, min(size) * 0.06 if bevel is None else bevel)


def cyl(r, h, loc=(0, 0, 0), m=None, axis="Z", bevel=None, sides=64, r2=None):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2,
                                    depth=h, location=loc, rotation=rot)
    return _give(bpy.context.object, m, min(r, h) * 0.05 if bevel is None else bevel)


def ball(r, loc=(0, 0, 0), m=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    return _give(bpy.context.object, m, smooth=True)


def blob(balls, m, fine=0.035):
    """Lumps that melt into one soft mass: snow, foam, dough. balls: [(x, y, z, radius), ...] about 0.1-1 in size."""
    d = bpy.data.metaballs.new("blob")
    d.resolution, d.render_resolution, d.threshold = fine * 1.7, fine, 0.35
    for x, y, z, r in balls:
        e = d.elements.new()
        e.co, e.radius = (x, y, z), r
    t = bpy.data.objects.new(f"blob{len(bpy.data.objects)}", d)
    bpy.context.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.materials.clear()
    me.materials.append(m)
    o = bpy.data.objects.new("blob", me)
    bpy.context.collection.objects.link(o)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def tube(points, r=0.05, m=None, smooth=True):
    """Cable, pipe or beam through a list of points."""
    c = bpy.data.curves.new("tube", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 4, True
    sp = c.splines.new("BEZIER" if smooth and len(points) > 2 else "POLY")
    pts = sp.bezier_points if sp.type == "BEZIER" else sp.points
    pts.add(len(points) - 1)
    for p, co in zip(pts, points):
        p.co = co if sp.type == "BEZIER" else (*co, 1)
        if sp.type == "BEZIER":
            p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new("tube", c)
    bpy.context.collection.objects.link(o)
    if m:
        c.materials.append(m)
    return o


def arrow(a, b, r=0.15, m=None):
    """Thick 3D arrow from a to b, for force and direction."""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.to_track_quat("Z", "Y")
    m = m or glow("#FF8A00", 0.8)
    head = min(d.length * 0.4, r * 4)
    shaft = cyl(r, d.length - head, m=m)
    tip = cyl(r * 2.2, head, m=m, r2=0.001)
    for o, at in ((shaft, (d.length - head) / 2), (tip, d.length - head / 2)):
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = q
        o.location = a + d.normalized() * at
    return group([shaft, tip], at=a)


def rope(a, b, r=0.05, m=None):
    """Straight cable that stays attached as its ends move. An end is a point, or (object, offset)."""
    ends = []
    for e in (a, b):
        em = bpy.data.objects.new("end", None)
        bpy.context.collection.objects.link(em)
        if isinstance(e[0], bpy.types.Object):
            em.parent, em.location = e[0], e[1]
        else:
            em.location = e
        ends.append(em)
    o = cyl(r, 1, m=m or mat("#20262C", 0.5, vary=0), bevel=0, sides=12)
    o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, 0.5)))
    o.constraints.new("COPY_LOCATION").target = ends[0]
    c = o.constraints.new("STRETCH_TO")
    c.target, c.rest_length, c.volume = ends[1], 1.0, "NO_VOLUME"
    return o


def group(objs, at=(0, 0, 0)):
    """Parent objects to an empty, so they move together. Their world positions stay put."""
    e = bpy.data.objects.new("group", None)
    e.location = at
    bpy.context.collection.objects.link(e)
    bpy.context.view_layer.update()
    for o in objs:
        o.parent = e
        o.matrix_parent_inverse = e.matrix_world.inverted()
    return e


def truss(length, height, depth, m, bays=8, r=0.12, loc=(0, 0, 0)):
    """Steel lattice along X, resting on loc: bridge span. Rotate the group for a tower."""
    objs, step = [], length / bays
    for y in (-depth / 2, depth / 2):
        for z in (0, height):
            objs.append(box((length, r * 2, r * 2), (0, y, z), m))
        for i in range(bays + 1):
            x = -length / 2 + i * step
            objs.append(box((r * 1.6, r * 1.6, height), (x, y, height / 2), m))
            if i < bays:
                up = i % 2 == 0
                objs.append(tube([(x, y, 0 if up else height), (x + step, y, height if up else 0)], r * 0.8, m))
    for i in range(bays + 1):
        x = -length / 2 + i * step
        for z in (0, height):
            objs.append(box((r * 1.4, depth, r * 1.4), (x, 0, z), m))
    g = group(objs)
    g.location = loc
    return g


# ---------- places ----------
def sky(top="#1769D2", horizon="#BFE3FF", strength=1.15, clouds=0.55):
    """Gradient sky with soft clouds (0 = none). Dark studio: sky("#070B1A", "#1B2B52", 0.5, 0)."""
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = next(x for x in n if x.type == "BACKGROUND")
    co, sep, ramp = (n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB"))
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = rgb(horizon), rgb(top)
    ramp.color_ramp.elements[1].position = 0.45
    l.new(co.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], ramp.inputs[0])
    out = ramp.outputs[0]
    if clouds:
        stretch, tex, cut, mix = (n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"),
                                  n.new("ShaderNodeMapRange"), n.new("ShaderNodeMixRGB"))
        stretch.inputs["Scale"].default_value = (1, 1, 2.6)
        tex.inputs["Scale"].default_value, tex.inputs["Detail"].default_value = 3.2, 9
        cut.inputs["From Min"].default_value, cut.inputs["From Max"].default_value = 0.5, 0.68
        cut.inputs["To Max"].default_value = clouds
        mix.inputs[2].default_value = (1, 1, 1, 1)
        l.new(co.outputs["Generated"], stretch.inputs["Vector"])
        l.new(stretch.outputs[0], tex.inputs["Vector"])
        l.new(tex.outputs[0], cut.inputs["Value"])
        l.new(cut.outputs[0], mix.inputs[0])
        l.new(out, mix.inputs[1])
        out = mix.outputs[0]
    l.new(out, bg.inputs[0])
    bg.inputs[1].default_value = strength


def sun(angle=(50, 0, -55), strength=5.0, color="#FFE9C8", soft=2.0):
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.color, d.angle = strength, rgb(color)[:3], math.radians(soft)
    o = bpy.data.objects.new("sun", d)
    o.rotation_euler = [math.radians(a) for a in angle]
    bpy.context.collection.objects.link(o)
    return o


def lamp(loc, target=(0, 0, 0), power=800, size=3, color="#FFFFFF"):
    """Soft area light aimed at target. Studio set: warm key at one side, cool rim behind."""
    d = bpy.data.lights.new("lamp", "AREA")
    d.energy, d.size, d.color = power, size, rgb(color)[:3]
    o = bpy.data.objects.new("lamp", d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    return o


def studio(size=1.0, key="#FFE2BD", rim="#6FB4FF", power=1.0):
    """Dark navy studio with key, rim and fill for an object about `size` metres across at 0,0,0."""
    sky("#050914", "#16264D", 0.5, 0)
    k = size * size * power
    lamp((-3 * size, -3 * size, 3.5 * size), power=260 * k, size=2 * size, color=key)
    lamp((3 * size, 2.5 * size, 2.5 * size), power=420 * k, size=1.5 * size, color=rim)
    lamp((2.5 * size, -4 * size, 0.5 * size), power=50 * k, size=3 * size)


def ground(color="#6E8B4E", z=0, size=2000, bump=0.5, scale=0.4):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    return _give(bpy.context.object, mat(color, 0.95, vary=0.25, bump=bump, scale=scale))


def water(z=0, size=2000, color="#0B5C7A", waves=0.25, scale=0.35):
    """Moving sea surface."""
    m = mat(color, 0.12, vary=0)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    pos, tex, bn = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
    tex.noise_dimensions = "4D"
    tex.inputs["Scale"].default_value, tex.inputs["Detail"].default_value = scale, 5
    bn.inputs["Strength"].default_value = waves
    l.new(pos.outputs["Position"], tex.inputs["Vector"])
    l.new(tex.outputs[0], bn.inputs["Height"])
    l.new(bn.outputs[0], b.inputs["Normal"])
    end = bpy.context.scene.frame_end
    for f, v in ((1, 0.0), (end, end / 60)):
        tex.inputs["W"].default_value = v
        tex.inputs["W"].keyframe_insert("default_value", frame=f)
    _curves(m.node_tree, "LINEAR")
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    return _give(bpy.context.object, m)


# ---------- motion ----------
def _curves(idb, interp, only=None):
    act = idb.animation_data.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if only is None or fc.data_path == only:
                        for k in fc.keyframe_points:
                            k.interpolation = interp
                            if interp not in ("LINEAR", "CONSTANT", "BEZIER"):
                                k.easing = "EASE_IN_OUT"


def key(o, prop, frames, axis=-1, ease="SINE"):
    """key(obj, "location", [(1,(0,0,0)), (60,(0,0,5))], axis=2). ease: SINE CUBIC BACK BOUNCE LINEAR.
    Rotation values are in degrees."""
    for f, v in frames:
        if prop == "rotation_euler":
            v = [math.radians(a) for a in v] if hasattr(v, "__len__") else math.radians(v)
        cur = getattr(o, prop)
        if axis >= 0:
            cur[axis] = v[axis] if hasattr(v, "__len__") else v
        else:
            setattr(o, prop, v)
        o.keyframe_insert(prop, index=axis, frame=f)
    _curves(o, ease, prop)
    return o


def fade(m, frames):
    """Animate a glass() material's alpha: fade(casing, [(1, 1.0), (30, 0.15)])."""
    i = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"]
    for f, v in frames:
        i.default_value = v
        i.keyframe_insert("default_value", frame=f)


def flow(points, m, count=14, r=0.12, speed=1.0):
    """Beads travelling along a path: current, water, blood, food."""
    pts = [Vector(p) for p in points]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    total, end = sum(seg), bpy.context.scene.frame_end

    def at(u):
        d = (u % 1.0) * total
        for a, b, s in zip(pts, pts[1:], seg):
            if d <= s:
                return a.lerp(b, d / s if s else 0)
            d -= s
        return pts[-1]
    out = []
    for i in range(count):
        o = ball(r, m=m)
        prev = None
        for f in range(1, end + 1):
            u = (i / count + speed * f / 90) % 1.0
            o.location = at(u)
            o.keyframe_insert("location", frame=f)
            size = 0.0 if prev is not None and u < prev else 1.0  # hide the jump back to the start
            o.scale = (size,) * 3
            o.keyframe_insert("scale", frame=f)
            prev = u
        _curves(o, "LINEAR")
        out.append(o)
    return out


def camera(frames, focus=None, fstop=4.0, ease="SINE"):
    """camera([(frame, location, look_at, lens_mm), ...]). focus=object blurs the background."""
    s = bpy.context.scene
    d = bpy.data.cameras.new("cam")
    d.clip_start, d.clip_end = 0.05, 5000
    cam, aim = bpy.data.objects.new("cam", d), bpy.data.objects.new("aim", None)
    for o in (cam, aim):
        s.collection.objects.link(o)
    t = cam.constraints.new("TRACK_TO")
    t.target, t.track_axis, t.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    key(cam, "location", [(f, loc) for f, loc, _, _ in frames], ease=ease)
    key(aim, "location", [(f, at) for f, _, at, _ in frames], ease=ease)
    key(d, "lens", [(f, mm) for f, _, _, mm in frames], ease=ease)
    if focus:
        d.dof.use_dof, d.dof.focus_object, d.dof.aperture_fstop = True, focus, fstop
    s.camera = cam
    return cam


# ---------- cartoon look ----------
def toon(color, shade=0.62, edge=0.35):
    """Flat two-tone cartoon paint. Use it with outline() and set the view with toon_view()."""
    m = bpy.data.materials.new("toon")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    dif, conv, ramp = (t.nodes.new(x) for x in ("ShaderNodeBsdfDiffuse", "ShaderNodeShaderToRGB", "ShaderNodeValToRGB"))
    em, out = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    c = rgb(color)
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (c[0] * shade, c[1] * shade, c[2] * shade, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = edge, c
    t.links.new(dif.outputs[0], conv.inputs[0])
    t.links.new(conv.outputs[0], ramp.inputs[0])
    t.links.new(ramp.outputs[0], em.inputs["Color"])
    t.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def outline(objs, width=0.02, color="#17140F"):
    """Dark ink line around each object: a slightly larger shell that shows only its back faces."""
    m = bpy.data.materials.get("ink")
    if not m:
        m = bpy.data.materials.new("ink")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        em, out = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
        em.inputs["Color"].default_value = rgb(color)
        t.links.new(em.outputs[0], out.inputs["Surface"])
        m.use_backface_culling = True
        m.use_backface_culling_shadow = True
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        if o.type != "MESH":
            continue
        o.data.materials.append(m)
        q = o.modifiers.new("ink", "SOLIDIFY")
        q.thickness, q.offset, q.use_flip_normals, q.use_rim = width, 1, True, False
        q.material_offset = len(o.data.materials) - 1


def toon_view(bg="#A9D8E2"):
    """True flat colours, a plain backdrop and one hard key light."""
    s = bpy.context.scene
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    s.view_settings.exposure = 0
    w = s.world or bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    n = next((x for x in w.node_tree.nodes if x.type == "BACKGROUND"), None) or w.node_tree.nodes.new("ShaderNodeBackground")
    n.inputs["Color"].default_value = rgb(bg)
    t, path, mix = w.node_tree, w.node_tree.nodes.new("ShaderNodeLightPath"), w.node_tree.nodes.new("ShaderNodeMapRange")
    mix.inputs["To Min"].default_value, mix.inputs["To Max"].default_value = 0.12, 1.0  # dim as a light, full as a backdrop
    t.links.new(path.outputs["Is Camera Ray"], mix.inputs["Value"])
    t.links.new(mix.outputs["Result"], n.inputs["Strength"])
    l = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    l.data.energy, l.data.angle, l.rotation_euler = 3.0, 0.01, (math.radians(42), math.radians(8), math.radians(35))
    bpy.context.collection.objects.link(l)
