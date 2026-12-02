import bpy
import math
import os
import random
import shutil
import subprocess
import sys
from mathutils import Vector

FONTS = "/Applications/Blender.app/Contents/Resources/5.2/datafiles/fonts"
INTER = os.path.join(FONTS, "Inter.woff2")


def out_path(default="render.png"):
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if args:
            return args[0]
    return default


def arg(name, default=None):
    if "--" not in sys.argv:
        return default
    args = sys.argv[sys.argv.index("--") + 1:]
    for a in args:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def setup(res=(1920, 1080), samples=64, view="AgX", look="AgX - Punchy", exposure=0.0, gamma=1.0, seed=7):
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = int(arg("pct", "100"))
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    ee = sc.eevee
    ee.taa_render_samples = int(arg("samples", samples))
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_fast_gi = True
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = "4"
    ee.volumetric_samples = 64
    ee.volumetric_end = 2000
    try:
        sc.view_settings.view_transform = view
    except Exception:
        pass
    try:
        sc.view_settings.look = look
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = gamma
    print("COLOR", sc.view_settings.view_transform, "|", sc.view_settings.look)
    w = bpy.data.worlds.new("World")
    sc.world = w
    return sc


def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emission=None, strength=0.0, alpha=1.0, sss=0.0, coat=0.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        nt.nodes.clear()
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], o.inputs[0])
    c = tuple(color) + (1.0,) if len(color) == 3 else tuple(color)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
        b.inputs["IOR"].default_value = ior
    if emission is not None:
        e = tuple(emission) + (1.0,) if len(emission) == 3 else tuple(emission)
        b.inputs["Emission Color"].default_value = e
        b.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0 or transmission:
        try:
            m.surface_render_method = "BLENDED" if alpha < 1.0 else "DITHERED"
        except Exception:
            pass
    return m


def noise_mat(name, color_a, color_b, scale=4.0, detail=6.0, rough=0.6, bump=0.3, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = tuple(color_a) + (1,)
    ramp.color_ramp.elements[1].color = tuple(color_b) + (1,)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def _finish(obj, material=None, smooth=False, name=None):
    if name:
        obj.name = name
    if material is not None:
        obj.data.materials.clear()
        obj.data.materials.append(material)
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def cube(loc=(0, 0, 0), size=(1, 1, 1), rot=(0, 0, 0), material=None, bevel=0.0, name=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
    return _finish(o, material, smooth=bevel > 0, name=name)


def sphere(loc=(0, 0, 0), r=1.0, scale=(1, 1, 1), material=None, segments=48, name=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=segments, ring_count=segments // 2)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, material, smooth=True, name=name)


def cylinder(loc=(0, 0, 0), r=1.0, depth=2.0, rot=(0, 0, 0), material=None, verts=48, name=None, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    return _finish(bpy.context.object, material, smooth=smooth, name=name)


def cone(loc=(0, 0, 0), r1=1.0, r2=0.0, depth=2.0, rot=(0, 0, 0), material=None, verts=48, name=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=verts)
    return _finish(bpy.context.object, material, smooth=True, name=name)


def plane(loc=(0, 0, 0), size=10.0, rot=(0, 0, 0), material=None, name=None, subdiv=0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    o = bpy.context.object
    if subdiv:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.subdivide(number_cuts=subdiv)
        bpy.ops.object.mode_set(mode="OBJECT")
    return _finish(o, material, name=name)


def torus(loc=(0, 0, 0), r1=1.0, r2=0.25, rot=(0, 0, 0), material=None, name=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=r1, minor_radius=r2, location=loc, rotation=rot)
    return _finish(bpy.context.object, material, smooth=True, name=name)


def instance(proto, loc, rot=(0, 0, 0), scale=(1, 1, 1), name=None):
    o = bpy.data.objects.new(name or proto.name + "_i", proto.data)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
    return o


def subsurf(obj, levels=2):
    m = obj.modifiers.new("Subsurf", "SUBSURF")
    m.levels = levels
    m.render_levels = levels
    return m


def displace(obj, strength=0.5, scale=1.0, kind="CLOUDS", subdiv=3):
    if subdiv:
        subsurf(obj, subdiv)
    t = bpy.data.textures.new(obj.name + "_tex", kind)
    if hasattr(t, "noise_scale"):
        t.noise_scale = scale
    m = obj.modifiers.new("Displace", "DISPLACE")
    m.texture = t
    m.strength = strength
    return m


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35.0, focus=None, fstop=None, shift=(0.0, 0.0)):
    cam_data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    cam_data.lens = lens
    cam_data.clip_end = 20000
    cam_data.shift_x, cam_data.shift_y = shift
    if focus is not None and fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = focus
        cam_data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam
    return cam


def sun(rot=(math.radians(50), 0, math.radians(30)), energy=4.0, color=(1.0, 0.95, 0.85), angle=2.0):
    d = bpy.data.lights.new("Sun", "SUN")
    d.energy = energy
    d.color = color
    d.angle = math.radians(angle)
    o = bpy.data.objects.new("Sun", d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = rot
    return o


def area(loc, target, size=5.0, energy=500.0, color=(1, 1, 1)):
    d = bpy.data.lights.new("Area", "AREA")
    d.energy = energy
    d.size = size
    d.color = color
    o = bpy.data.objects.new("Area", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o


def point(loc, energy=100.0, color=(1, 0.8, 0.5), radius=0.1):
    d = bpy.data.lights.new("Point", "POINT")
    d.energy = energy
    d.color = color
    d.shadow_soft_size = radius
    o = bpy.data.objects.new("Point", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def world_gradient(top=(0.25, 0.45, 0.85), horizon=(0.85, 0.9, 1.0), bottom=(0.3, 0.3, 0.32), strength=1.0):
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(tc.outputs["Normal"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position = 0.45
    els[0].color = tuple(bottom) + (1,)
    els[1].position = 1.0
    els[1].color = tuple(top) + (1,)
    mid = els.new(0.52)
    mid.color = tuple(horizon) + (1,)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


def world_sky(elevation=15.0, rotation=30.0, strength=0.25, kind="MULTIPLE_SCATTERING", sun_disc=False):
    """Ciel physique. Par defaut sans disque solaire : la lumiere directe vient de sun() (sinon double soleil, image brulee).
    strength ~0.2-0.4 avec un sun() d'energie 3-5."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = kind
    try:
        sky.sun_elevation = math.radians(elevation)
        sky.sun_rotation = math.radians(rotation)
    except Exception:
        pass
    try:
        sky.sun_disc = sun_disc
    except Exception:
        pass
    nt.links.new(sky.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


def fog(density=0.002, color=(0.8, 0.85, 0.95), anisotropy=0.3, center=(0, 0, 0), size=(600, 600, 160)):
    """Brouillard volumetrique LOCAL (un grand cube rempli de volume).
    Ne jamais brancher un volume sur le monde : dans EEVEE il bloque le soleil et le ciel (image noire)."""
    m = bpy.data.materials.new("FogVolume")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = tuple(color) + (1,)
    vol.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = "Fog"
    o.scale = size
    o.data.materials.append(m)
    return o


def apply_mods(obj):
    """Fige les modificateurs dans le maillage (utile avant instance() ou scatter())."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear()
    obj.data = me
    return obj


def hide(obj):
    obj.hide_render = True
    obj.hide_viewport = True
    return obj


def chunk(name, material, size=1.0, seed=0, strength=0.35, noise=0.9, squash=(1.0, 0.8, 0.6)):
    """Bloc irregulier (gravat, roche, beton casse). Maillage fige, pret pour scatter()."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=size, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = squash
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    t = bpy.data.textures.new(name + "_t", "VORONOI")
    t.noise_scale = noise * size
    m = o.modifiers.new("D", "DISPLACE")
    m.texture = t
    m.strength = strength * size
    m.texture_coords = "GLOBAL"
    o.location = (seed * 7.3, seed * 3.1, 0)
    apply_mods(o)
    o.location = (0, 0, 0)
    me = o.data
    for poly in me.polygons:
        poly.use_smooth = False
    me.materials.clear()
    me.materials.append(material)
    return o


def heap_points(n, center=(0, 0, 0), radius=5.0, height=3.0, scale=(0.6, 1.4), seed=1, power=1.0):
    """Points pour un tas conique (gravats, pieces, debris) : renvoie (points, rotations, echelles)."""
    rnd = random.Random(seed)
    pts, rots, scl = [], [], []
    for _ in range(n):
        r = radius * math.sqrt(rnd.random())
        a = rnd.uniform(0, 2 * math.pi)
        hmax = height * (1 - r / radius) ** power
        z = hmax * (0.75 + 0.25 * rnd.random())
        pts.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + z))
        rots.append((rnd.uniform(0, 6.283), rnd.uniform(0, 6.283), rnd.uniform(0, 6.283)))
        s = rnd.uniform(*scale)
        scl.append((s, s, s))
    return pts, rots, scl


def box_points(n, center=(0, 0, 0), extent=(5, 5, 0), scale=(0.6, 1.4), seed=1, flat=False):
    """Points repartis dans une boite (sol jonche, pluie de debris en l'air)."""
    rnd = random.Random(seed)
    pts, rots, scl = [], [], []
    for _ in range(n):
        pts.append(tuple(center[i] + rnd.uniform(-extent[i], extent[i]) for i in range(3)))
        if flat:
            rots.append((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), rnd.uniform(0, 6.283)))
        else:
            rots.append((rnd.uniform(0, 6.283), rnd.uniform(0, 6.283), rnd.uniform(0, 6.283)))
        s = rnd.uniform(*scale)
        scl.append((s, s, s))
    return pts, rots, scl


def scatter(proto, pts, rots=None, scales=None, name="Scatter"):
    """Instancie `proto` sur des milliers de points via Geometry Nodes (rapide, peu de RAM).
    Le prototype est cache au rendu ; ses materiaux sont conserves."""
    me = bpy.data.meshes.new(name + "_pts")
    me.from_pydata([tuple(p) for p in pts], [], [])
    if rots is not None:
        a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for r in rots for c in r])
    if scales is not None:
        a = me.attributes.new("scl", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for s in scales for c in s])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    iop = ng.nodes.new("GeometryNodeInstanceOnPoints")
    oi = ng.nodes.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = proto
    ng.links.new(gi.outputs[0], iop.inputs["Points"])
    ng.links.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    for attr, sock in (("rot", "Rotation"), ("scl", "Scale")):
        if (attr == "rot" and rots is not None) or (attr == "scl" and scales is not None):
            na = ng.nodes.new("GeometryNodeInputNamedAttribute")
            na.data_type = "FLOAT_VECTOR"
            na.inputs["Name"].default_value = attr
            ng.links.new(na.outputs["Attribute"], iop.inputs[sock])
    ng.links.new(iop.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("GN", "NODES")
    mod.node_group = ng
    hide(proto)
    return ob


def title(text, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), size=1.0, material=None, extrude=0.05, bevel=0.01, font=INTER, align="CENTER", spacing=1.0, weight=0.0):
    """Titre 3D. weight > 0 epaissit les lettres (ex. 0.02 * size). Police par defaut : Inter (OFL, fournie avec Blender)."""
    cu = bpy.data.curves.new("Title", "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.space_character = spacing
    cu.offset = weight
    o = bpy.data.objects.new("Title", cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if material is not None:
        cu.materials.append(material)
    return o


def post(bloom=0.6, threshold=1.0, size_quality="HIGH", vignette=0.25, mist=None, dispersion=0.0):
    """Compositing : brume de profondeur (passe Mist) -> bloom -> dispersion -> vignette.
    mist = dict(start=10, depth=200, color=(0.7, 0.75, 0.85), amount=0.7, falloff="QUADRATIC") ; couleurs en lineaire."""
    sc = bpy.context.scene
    g = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    sc.compositing_node_group = g
    if mist:
        bpy.context.view_layer.use_pass_mist = True
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    last = rl.outputs["Image"]
    if mist:
        ms = sc.world.mist_settings
        ms.start = mist.get("start", 10.0)
        ms.depth = mist.get("depth", 200.0)
        ms.falloff = mist.get("falloff", "QUADRATIC")
        mul = g.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        g.links.new(rl.outputs["Mist"], mul.inputs[0])
        mul.inputs[1].default_value = mist.get("amount", 0.7)
        mx = g.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MIX"
        g.links.new(mul.outputs[0], mx.inputs[0])
        g.links.new(last, mx.inputs[6])
        mx.inputs[7].default_value = tuple(mist.get("color", (0.7, 0.75, 0.85))) + (1,)
        last = mx.outputs[2]
    if bloom > 0:
        gl = g.nodes.new("CompositorNodeGlare")
        try:
            gl.inputs["Type"].default_value = "Bloom"
        except Exception:
            try:
                gl.glare_type = "BLOOM"
            except Exception:
                pass
        gl.inputs["Threshold"].default_value = threshold
        gl.inputs["Strength"].default_value = bloom
        g.links.new(last, gl.inputs["Image"])
        last = gl.outputs["Image"]
    if dispersion > 0:
        ld = g.nodes.new("CompositorNodeLensdist")
        ld.inputs["Dispersion"].default_value = dispersion
        g.links.new(last, ld.inputs["Image"])
        last = ld.outputs[0]
    if vignette > 0:
        em = g.nodes.new("CompositorNodeEllipseMask")
        em.inputs["Size"].default_value = (1.35, 1.35)
        bl = g.nodes.new("CompositorNodeBlur")
        try:
            bl.inputs["Size"].default_value = (300, 300)
        except Exception:
            pass
        g.links.new(em.outputs["Mask"], bl.inputs["Image"])
        mix = g.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = vignette
        g.links.new(last, mix.inputs[6])
        g.links.new(bl.outputs[0], mix.inputs[7])
        last = mix.outputs[2]
    g.links.new(last, outn.inputs[0])
    return g


def render(path=None):
    sc = bpy.context.scene
    sc.render.filepath = path or out_path()
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)


def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)


def _flat(name, color, alpha=1.0):
    """Materiau a couleur exacte (emission pure) pour la scene du titre."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = tuple(color) + (1,)
    em.inputs["Strength"].default_value = 1.0
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def title_overlay(src, dst, text, pos=(0.5, 0.85), height=0.12, color=(1.0, 0.82, 0.2), outline=(0.04, 0.03, 0.03),
                  outline_w=0.05, shadow=0.55, font=INTER, weight=0.015, spacing=1.0, rot=0.0,
                  sub=None, sub_pos=None, sub_height=0.035, sub_color=(1.0, 1.0, 1.0), sub_outline=True):
    """Pose un titre net par-dessus un rendu (logo provisoire lisible en vignette).
    pos : centre du titre en fraction de l'image (0,0 = bas gauche). height : hauteur des capitales en fraction de la hauteur.
    Rendu d'une 2e scene orthographique sur fond transparent, puis fusion par ffmpeg."""
    main = bpy.context.scene
    rx, ry = main.render.resolution_x, main.render.resolution_y
    W = 16.0
    H = W * ry / rx
    sc = bpy.data.scenes.new("TitleCard")
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.resolution_percentage = main.render.resolution_percentage
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.eevee.taa_render_samples = 16
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
    except Exception:
        pass
    cd = bpy.data.cameras.new("TitleCam")
    cd.type = "ORTHO"
    cd.ortho_scale = W
    cam = bpy.data.objects.new("TitleCam", cd)
    sc.collection.objects.link(cam)
    cam.location = (0, 0, 10)
    sc.camera = cam
    fnt = bpy.data.fonts.load(font, check_existing=True)

    def text_obj(body, size, x, y, z, mat_, off, sp):
        cu = bpy.data.curves.new("T", "FONT")
        cu.body = body
        cu.font = fnt
        cu.size = size
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.space_character = sp
        cu.offset = off
        cu.materials.append(mat_)
        o = bpy.data.objects.new("T", cu)
        sc.collection.objects.link(o)
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, math.radians(rot))
        return o

    def block(body, p, h, col, sp, w, with_outline):
        size = h * H / 0.72
        x = (p[0] - 0.5) * W
        y = (p[1] - 0.5) * H
        text_obj(body, size, x, y, 0.2, _flat("TMain", col), w * size, sp)
        if with_outline:
            text_obj(body, size, x, y, 0.1, _flat("TLine", outline), (w + outline_w) * size, sp)
            if shadow > 0:
                d = 0.045 * size
                text_obj(body, size, x + d, y - d * 1.4, 0.0, _flat("TShadow", (0, 0, 0), shadow), (w + outline_w) * size, sp)

    block(text, pos, height, color, spacing, weight, True)
    if sub:
        sp_ = sub_pos or (pos[0], pos[1] - height * 0.95)
        block(sub, sp_, sub_height, sub_color, 1.05, 0.0, sub_outline)
    tmp = os.path.splitext(dst)[0] + "_titlelayer.png"
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True, scene=sc.name)
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", src, "-i", tmp, "-filter_complex", "[0][1]overlay=0:0", "-frames:v", "1", dst], check=True)
    os.remove(tmp)
    print("TITLED", dst)


def render_keyart(path, text=None, **title_kw):
    """Rend la scene ; si `text`, ecrit aussi <nom>_clean.png (sans titre) puis <nom>.png (avec titre)."""
    if not text:
        render(path)
        return
    stem, ext = os.path.splitext(path)
    clean = stem + "_clean" + (ext or ".png")
    render(clean)
    title_overlay(clean, path, text, **title_kw)
