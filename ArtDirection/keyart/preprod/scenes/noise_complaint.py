# NOISE COMPLAINT -- key art v2 (Blender 5.2, EEVEE), tout procedural.
# Rendu : keyart/tools/render.sh keyart/scenes/noise_complaint.py out.png [pct=50 samples=16] [caps=1]
# v1 conservee dans scenes/noise_complaint_v1.py.
# v2, d'apres la critique : pied de grue en treillis vu au ras du sol, petard minuscule au point fort bas-droit ;
# un seul instant (la grue d'en face bascule deja, la meche du petard brule) ; palissade vue de dos qui fuit,
# jury cote rue accoude ; panneau municipal 109 dB en baisse ; soleil rasant a contre-jour, ciel sombre en haut.
import sys
import math
import random
import os
import shutil
import subprocess
sys.path.insert(0, "/Users/simonpaterlo/Downloads/Jeu Claude/PreProd/keyart/tools")
import kit
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

rad = math.radians
A = kit.arg
DEBUG = A("dbg", "1") == "1"
sc = kit.setup(res=(1920, 1080), samples=64, look=A("look", "AgX - Punchy"), exposure=float(A("exp", "-0.2")))
SCN = bpy.context.scene
RND = random.Random(7)


def link(o):
    SCN.collection.objects.link(o)
    return o


def srgb(h):
    h = h.lstrip("#")
    res = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        res.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(res)


def kcol(c, k):
    return tuple(min(1.0, x * k) for x in c)


def c4(c):
    return tuple(c) + (1.0,) if len(c) == 3 else tuple(c)


def empty(name, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    return o


def adopt(root, objs):
    for o in objs:
        o.parent = root
    return root


# ---------------------------------------------------------------- mesh builder (avec UV "distance aux aretes")
class MB:
    """Accumule boites, poutres, tubes dans un seul maillage multi-materiaux.
    Chaque face de boite porte deux cartes UV : EdgeUV (position en metres dans la face) et EdgeSize (taille de la face),
    ce qui permet au shader de connaitre la distance a l'arete la plus proche (usure par les aretes, sans Bevel/Pointiness)."""

    def __init__(self):
        self.v, self.f, self.m, self.uv, self.us = [], [], [], [], []

    def _face(self, idx, mi, uvs=None, size=None):
        self.f.append(tuple(idx))
        self.m.append(mi)
        if uvs is None:
            uvs = [(0.5, 0.5)] * len(idx)
            size = (1.0, 1.0)
        self.uv.append(uvs)
        self.us.append(size)

    def add(self, verts, faces, mi):
        o = len(self.v)
        self.v.extend(Vector(p) for p in verts)
        for fc in faces:
            self._face([i + o for i in fc], mi)

    def box(self, c, s, mi=0, rot=None):
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        if rot is None:
            R = Matrix.Identity(3)
        elif isinstance(rot, Euler):
            R = rot.to_matrix()
        else:
            R = rot
        c = Vector(c)
        cs = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
              (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        vs = [c + R @ Vector(p) for p in cs]
        fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        axes = [(0, 1), (0, 1), (0, 2), (1, 2), (0, 2), (1, 2)]
        hh = (hx, hy, hz)
        mis = [mi] * 6 if isinstance(mi, int) else list(mi)
        o = len(self.v)
        self.v.extend(vs)
        for fc, k, (a, b) in zip(fs, mis, axes):
            uvs = [(cs[i][a] + hh[a], cs[i][b] + hh[b]) for i in fc]
            self._face([i + o for i in fc], k, uvs, (2 * hh[a], 2 * hh[b]))

    def beam(self, a, b, w, h, mi=0, up=(0, 0, 1)):
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        if L < 1e-6:
            return
        x = d / L
        u = Vector(up)
        if abs(x.dot(u)) > 0.98:
            u = Vector((1, 0, 0)) if abs(x.x) < 0.9 else Vector((0, 1, 0))
        y = u.cross(x).normalized()
        z = x.cross(y)
        R = Matrix((x, y, z)).transposed()
        self.box((a + b) / 2, (L, w, h), mi, rot=R)

    def strut(self, a, b, r, mi=0, sides=4, rot0=math.pi / 4):
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        if L < 1e-6:
            return
        z = d / L
        ref = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
        x = ref.cross(z).normalized()
        y = z.cross(x)
        angs = [rot0 + 2 * math.pi * k / sides for k in range(sides)]
        ring = [x * (math.cos(t) * r) + y * (math.sin(t) * r) for t in angs]
        o = len(self.v)
        self.v.extend([a + p for p in ring] + [b + p for p in ring])
        sq = sides == 4 and abs(rot0 - math.pi / 4) < 1e-6
        side = 2 * r * math.sin(math.pi / sides)
        for k in range(sides):
            k2 = (k + 1) % sides
            fc = [o + k, o + k2, o + sides + k2, o + sides + k]
            if sq:
                self._face(fc, mi, [(0, 0), (side, 0), (side, L), (0, L)], (side, L))
            else:
                self._face(fc, mi)
        c0 = [o + k for k in reversed(range(sides))]
        c1 = [o + sides + k for k in range(sides)]
        if sq:
            uvc = {k: (r * math.cos(angs[k]) + side / 2, r * math.sin(angs[k]) + side / 2) for k in range(sides)}
            self._face(c0, mi, [uvc[k] for k in reversed(range(sides))], (side, side))
            self._face(c1, mi, [uvc[k] for k in range(sides)], (side, side))
        else:
            self._face(c0, mi)
            self._face(c1, mi)

    def cyl(self, c, axis, r, depth, mi=0, sides=16):
        c, ax = Vector(c), Vector(axis).normalized()
        self.strut(c - ax * depth / 2, c + ax * depth / 2, r, mi, sides, 0.0)

    def lathe(self, base, axis, prof, sides=20, mis=None):
        base, ax = Vector(base), Vector(axis).normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        x = ref.cross(ax).normalized()
        y = ax.cross(x)
        o = len(self.v)
        for t, r in prof:
            for k in range(sides):
                a = 2 * math.pi * k / sides
                self.v.append(base + ax * t + x * (math.cos(a) * r) + y * (math.sin(a) * r))
        for i in range(len(prof) - 1):
            mi = 0 if mis is None else mis[i % len(mis)]
            for k in range(sides):
                k2 = (k + 1) % sides
                self._face([o + i * sides + k, o + i * sides + k2, o + (i + 1) * sides + k2, o + (i + 1) * sides + k], mi)
        mi0 = 0 if mis is None else mis[0]
        self._face([o + k for k in reversed(range(sides))], mi0)
        n = len(prof) - 1
        self._face([o + n * sides + k for k in range(sides)], mi0)

    def build(self, name, mats, bevel=0.0, segs=2, smooth=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        for mt in mats:
            me.materials.append(mt)
        me.polygons.foreach_set("material_index", self.m)
        uvl = me.uv_layers.new(name="EdgeUV")
        usl = me.uv_layers.new(name="EdgeSize")
        fu, fs = [], []
        for fuv, sz in zip(self.uv, self.us):
            for p in fuv:
                fu += (p[0], p[1])
                fs += (sz[0], sz[1])
        uvl.data.foreach_set("uv", fu)
        usl.data.foreach_set("uv", fs)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = link(bpy.data.objects.new(name, me))
        if bevel > 0:
            md = ob.modifiers.new("Bevel", "BEVEL")
            md.width = bevel
            md.segments = segs
            md.limit_method = "ANGLE"
            md.use_clamp_overlap = True
            try:
                md.harden_normals = True
                me.shade_smooth()
            except Exception:
                pass
        elif smooth:
            me.shade_smooth()
        return ob


# ---------------------------------------------------------------- node helpers
def _mix(nt, fac, a, b, blend="MIX", clamp=True):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend
    mx.clamp_factor = clamp
    if isinstance(fac, (int, float)):
        mx.inputs[0].default_value = fac
    else:
        nt.links.new(fac, mx.inputs[0])
    for idx, v in ((6, a), (7, b)):
        if isinstance(v, (tuple, list)):
            mx.inputs[idx].default_value = c4(v)
        else:
            nt.links.new(v, mx.inputs[idx])
    return mx.outputs[2]


def _noise(nt, vec, scale, detail=6.0, rough=0.55, dist=0.0):
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rough
    if dist:
        nz.inputs["Distortion"].default_value = dist
    if vec is not None:
        nt.links.new(vec, nz.inputs["Vector"])
    return nz.outputs["Fac"]


def _ramp(nt, fac, stops, interp="LINEAR"):
    r = nt.nodes.new("ShaderNodeValToRGB")
    cr = r.color_ramp
    cr.interpolation = interp
    stops = sorted(stops, key=lambda s: s[0])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = c4(stops[0][1])
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = c4(stops[-1][1])
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos)
        e.color = c4(col)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _maprange(nt, v, fmin, fmax, tmin=0.0, tmax=1.0):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.inputs["From Min"].default_value = fmin
    n.inputs["From Max"].default_value = fmax
    n.inputs["To Min"].default_value = tmin
    n.inputs["To Max"].default_value = tmax
    nt.links.new(v, n.inputs["Value"])
    return n.outputs["Result"]


def _world_z(nt):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    return sep.outputs["Z"]


def _sep(nt, vec):
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, s.inputs[0])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _mapping(nt, vec, scale=(1, 1, 1), loc=(0, 0, 0)):
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Location"].default_value = loc
    nt.links.new(vec, mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _new_mat(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def surf(name, base, rough=0.5, metal=0.0, var=0.12, vscale=1.0, tint=None, bump=0.0, bscale=12.0, bdist=0.02,
         dirt=None, dirt_z=(0.0, 1.0), dirt_amt=0.85, streaks=0.0, coat=0.0, sss=0.0, spec=None,
         emit=None, estr=0.0, coord="Object", rvar=0.1, sheen=0.0, alpha=1.0):
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs[coord]
    n1 = _noise(nt, vec, vscale, 5.0, 0.55)
    lo = kcol(base, 1 - var)
    hi = tint if tint is not None else kcol(base, 1 + var)
    col = _ramp(nt, n1, [(0.3, lo), (0.7, hi)])
    if streaks > 0:
        n3 = _noise(nt, _mapping(nt, vec, (7.0, 7.0, 0.3)), vscale * 2.5, 3.0, 0.5)
        sf = _maprange(nt, n3, 0.5, 0.75)
        col = _mix(nt, _math(nt, "MULTIPLY", sf, streaks), col, kcol(base, 0.62))
    if dirt is not None:
        z = _world_z(nt)
        zf = _maprange(nt, z, dirt_z[1], dirt_z[0])
        n2 = _noise(nt, vec, vscale * 4.0, 4.0, 0.6)
        f = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", zf, n2), dirt_amt * 2.0, clamp=True)
        col = _mix(nt, f, col, dirt)
    nt.links.new(col, b.inputs["Base Color"])
    rr = _maprange(nt, n1, 0.0, 1.0, max(0.0, rough - rvar), min(1.0, rough + rvar))
    nt.links.new(rr, b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if spec is not None:
        b.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit is not None:
        b.inputs["Emission Color"].default_value = c4(emit)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    if bump > 0:
        nb = _noise(nt, vec, bscale, 8.0, 0.6)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = bdist
        nt.links.new(nb, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def edge_dist(nt):
    uvE = nt.nodes.new("ShaderNodeUVMap")
    uvE.uv_map = "EdgeUV"
    uvS = nt.nodes.new("ShaderNodeUVMap")
    uvS.uv_map = "EdgeSize"
    u, v, _ = _sep(nt, uvE.outputs["UV"])
    fw, fh, _ = _sep(nt, uvS.outputs["UV"])
    du = _math(nt, "MINIMUM", u, _math(nt, "SUBTRACT", fw, u))
    dv = _math(nt, "MINIMUM", v, _math(nt, "SUBTRACT", fh, v))
    return _math(nt, "MINIMUM", du, dv)


def edge_paint(name, base, hi, steel, rust, dust, ew=0.016, chip_scale=34.0, chip_amt=0.5, dust_h=1.1, dust_amt=0.7,
               rough=0.48, vscale=0.7, coat=0.08, thr=0.8):
    """Peinture d'engin usee pilotee par les aretes : eclats et acier nu sur les angles, halo de rouille autour,
    tres peu d'usure au milieu des faces, poussiere sur le premier metre."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    d = edge_dist(nt)
    edge = _maprange(nt, d, 0.0, ew, 1.0, 0.0)
    nchip = _noise(nt, vec, chip_scale, 6.0, 0.62)
    nbig = _noise(nt, vec, 2.2, 3.0, 0.5)
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", edge, chip_amt), nchip)
    f = _math(nt, "ADD", f, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", nbig, 0.5), 0.3))
    chip = _maprange(nt, f, thr, thr + 0.03, 0.0, 1.0)
    halo = _maprange(nt, f, thr - 0.13, thr, 0.0, 1.0)
    n1 = _noise(nt, vec, vscale, 5.0, 0.55)
    col = _ramp(nt, n1, [(0.3, base), (0.72, hi)])
    col = _mix(nt, _math(nt, "MULTIPLY", halo, 0.6), col, rust)
    col = _mix(nt, chip, col, steel)
    z = _world_z(nt)
    dz = _maprange(nt, z, dust_h, 0.0, 0.0, 1.0)
    nd = _noise(nt, vec, 6.0, 4.0, 0.6)
    dustf = _math(nt, "MULTIPLY", dz, _maprange(nt, nd, 0.35, 0.65, 0.4, 1.0), clamp=True)
    dustf = _math(nt, "MULTIPLY", dustf, dust_amt)
    col = _mix(nt, dustf, col, dust)
    nt.links.new(col, b.inputs["Base Color"])
    rr = _math(nt, "ADD", _math(nt, "MULTIPLY", chip, 0.32 - rough), rough)
    rr = _math(nt, "ADD", _math(nt, "MULTIPLY", dustf, 0.92 - rough), rr, clamp=True)
    nt.links.new(rr, b.inputs["Roughness"])
    nt.links.new(_math(nt, "MULTIPLY", chip, 0.45), b.inputs["Metallic"])
    b.inputs["Coat Weight"].default_value = coat
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.0012
    nt.links.new(_math(nt, "SUBTRACT", 1.0, chip), bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def emit_mat(name, color, strength):
    m, nt, out = _new_mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c4(color)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _soft_alpha(nt, soft, nz=None, wob=0.35):
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    f = lw.outputs["Facing"]
    if nz is not None:
        f = _math(nt, "ADD", f, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", nz, 0.5), wob))
    return _maprange(nt, f, soft, 0.97, 1.0, 0.0)


def dust_mat(name, base, glow, glow_z=(0.0, 18.0), glow_str=6.0, shade=0.75, soft=0.0, trans=0.2):
    """Poussiere en boules : diffus + translucide, lueur chaude par en dessous, bords doux."""
    m, nt, out = _new_mat(name)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = _noise(nt, geo.outputs["Position"], 0.12, 6.0, 0.6)
    col = _ramp(nt, nz, [(0.3, kcol(base, shade)), (0.7, kcol(base, 1.12))])
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    nt.links.new(col, dif.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(col, tr.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = trans
    nt.links.new(dif.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c4(glow)
    z = _world_z(nt)
    zf = _maprange(nt, z, glow_z[1], glow_z[0], 0.0, glow_str)
    nt.links.new(zf, em.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mx.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    if soft > 0:
        trn = nt.nodes.new("ShaderNodeBsdfTransparent")
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(_soft_alpha(nt, soft, nz), ms.inputs[0])
        nt.links.new(trn.outputs[0], ms.inputs[1])
        nt.links.new(add.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs["Surface"])
        if hasattr(m, "use_transparent_shadow"):
            m.use_transparent_shadow = False
    else:
        nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def trail_mat(name, base, glow, glow_str=0.8, soft=0.45, opacity=0.8, trans=0.5):
    """Trainee de poussiere continue : bords doux (facing) x attenuation le long de la trainee (attribut 'fade')."""
    m, nt, out = _new_mat(name)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = _noise(nt, geo.outputs["Position"], 0.35, 6.0, 0.6)
    col = _ramp(nt, nz, [(0.3, kcol(base, 0.85)), (0.7, kcol(base, 1.1))])
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    nt.links.new(col, dif.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(col, tr.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = trans
    nt.links.new(dif.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c4(glow)
    em.inputs["Strength"].default_value = glow_str
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mx.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "GEOMETRY"
    at.attribute_name = "fade"
    a = _math(nt, "MULTIPLY", _soft_alpha(nt, soft, nz, 0.5), at.outputs["Fac"])
    a = _math(nt, "MULTIPLY", a, opacity, clamp=True)
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a, ms.inputs[0])
    nt.links.new(trn.outputs[0], ms.inputs[1])
    nt.links.new(add.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    if hasattr(m, "use_transparent_shadow"):
        m.use_transparent_shadow = False
    return m


def trail_tube(name, pts, radii, fades, mat, sides=12):
    """Tube lisse le long d'une trajectoire, rayon et opacite variables (attribut de couleur 'fade')."""
    verts, faces, fv = [], [], []
    n = len(pts)
    for k in range(n):
        p = Vector(pts[k])
        t = (Vector(pts[min(k + 1, n - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        for s_ in range(sides):
            a = 2 * math.pi * s_ / sides
            verts.append(tuple(p + (u * math.cos(a) + v * math.sin(a)) * radii[k]))
            fv.append(fades[k])
    for k in range(n - 1):
        for s_ in range(sides):
            a0, a1 = k * sides + s_, k * sides + (s_ + 1) % sides
            b0, b1 = (k + 1) * sides + s_, (k + 1) * sides + (s_ + 1) % sides
            faces.append((a0, a1, b1, b0))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    at = me.color_attributes.new("fade", "FLOAT_COLOR", "POINT")
    for i, f in enumerate(fv):
        at.data[i].color = (f, f, f, 1.0)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


def ground_mat(name, a, b, c, big=0.03, mid=0.25, fine=6.0, rough=0.9, bump=0.35):
    m, nt, out = _new_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    p = geo.outputs["Position"]
    n1 = _noise(nt, p, big, 4.0, 0.5)
    n2 = _noise(nt, p, mid, 6.0, 0.6)
    col = _ramp(nt, n1, [(0.35, a), (0.65, b)])
    col = _mix(nt, _maprange(nt, n2, 0.45, 0.7, 0.0, 0.6), col, c)
    nt.links.new(col, bs.inputs["Base Color"])
    nt.links.new(_maprange(nt, n2, 0, 1, rough - 0.1, min(1.0, rough + 0.08)), bs.inputs["Roughness"])
    nf = _noise(nt, p, fine, 8.0, 0.65)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(nf, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def decal_setup(m):
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    if hasattr(m, "use_transparent_shadow"):
        m.use_transparent_shadow = True


def drip_mat(name, col_a, col_b, amax=0.85, head=0.25):
    """Coulure de rouille sous un ecrou : plaquette transparente, trainees verticales qui s'effacent vers le bas."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv = tc.outputs["UV"]
    U, V, _ = _sep(nt, uv)
    ns = _noise(nt, _mapping(nt, uv, (14.0, 0.9, 1.0)), 1.0, 3.0, 0.5)
    streak = _maprange(nt, ns, 0.42, 0.66, 0.0, 1.0)
    vfall = _math(nt, "POWER", V, 1.7)
    du = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", U, 0.5))
    ufade = _maprange(nt, du, 0.12, 0.5, 1.0, 0.0)
    a = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", streak, vfall), ufade)
    hd = _math(nt, "MULTIPLY", _maprange(nt, V, 1.0 - head, 1.0, 0.0, 1.0), ufade)
    a = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", a, hd), amax, clamp=True)
    col = _ramp(nt, ns, [(0.35, col_a), (0.75, col_b)])
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(a, b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.85
    decal_setup(m)
    return m


def glow_mat(name, color, strength=4.0, power=2.2):
    """Point faible qui rougeoie : emission en degrade radial, additive (le metal reste visible dessous)."""
    m, nt, out = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = "SUBTRACT"
    nt.links.new(tc.outputs["UV"], vm.inputs[0])
    vm.inputs[1].default_value = (0.5, 0.5, 0.0)
    vl = nt.nodes.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    nt.links.new(vm.outputs[0], vl.inputs[0])
    r = _math(nt, "MULTIPLY", vl.outputs["Value"], 2.0)
    g = _math(nt, "POWER", _maprange(nt, r, 0.0, 1.0, 1.0, 0.0), power)
    nz = _noise(nt, tc.outputs["Object"], 40.0, 3.0, 0.5)
    g = _math(nt, "MULTIPLY", g, _maprange(nt, nz, 0.3, 0.7, 0.75, 1.15))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c4(color)
    nt.links.new(_math(nt, "MULTIPLY", g, strength), em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    decal_setup(m)
    return m


def band_mat(name, cream, ink, L):
    """Bande creme imprimee du petard : deux filets rouges et une rangee d'etoiles en pointilles."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    x, y, z = _sep(nt, tc.outputs["Object"])
    az = _math(nt, "ABSOLUTE", z)
    lines = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", az, L * 0.36)), 0.0009, 0.0016, 1.0, 0.0)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 150.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    dots = _maprange(nt, vor.outputs["Distance"], 0.16, 0.24, 1.0, 0.0)
    dots = _math(nt, "MULTIPLY", dots, _maprange(nt, az, L * 0.2, L * 0.25, 1.0, 0.0))
    ink_f = _math(nt, "MAXIMUM", lines, dots, clamp=True)
    nz = _noise(nt, tc.outputs["Object"], 300.0, 4.0, 0.6)
    col = _ramp(nt, nz, [(0.3, kcol(cream, 0.93)), (0.7, cream)])
    col = _mix(nt, _math(nt, "MULTIPLY", ink_f, 0.9), col, ink)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    return m


def tape_mat(name):
    """Toile americaine : gris argent, trame croisee en relief, legerement metallique."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"
    w1.bands_direction = "X"
    w1.inputs["Scale"].default_value = 260.0
    nt.links.new(vec, w1.inputs["Vector"])
    w2 = nt.nodes.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"
    w2.bands_direction = "Z"
    w2.inputs["Scale"].default_value = 260.0
    nt.links.new(vec, w2.inputs["Vector"])
    weave = _math(nt, "MULTIPLY", w1.outputs["Fac"], w2.outputs["Fac"])
    nz = _noise(nt, vec, 60.0, 4.0, 0.6)
    col = _ramp(nt, nz, [(0.3, srgb("A9ACAA")), (0.7, srgb("CDD0CD"))])
    col = _mix(nt, _math(nt, "MULTIPLY", _maprange(nt, nz, 0.62, 0.75, 0.0, 1.0), 0.5), col, srgb("6A665E"))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.12
    b.inputs["Roughness"].default_value = 0.5
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.0004
    nt.links.new(weave, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def ply_back_mat(name, green, z_top):
    """Dos de palissade en contreplaque grise par le temps ; coulures de peinture verte qui debordent du haut."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    grain = _noise(nt, _mapping(nt, vec, (2.0, 2.0, 0.08)), 6.0, 6.0, 0.6, dist=1.5)
    n1 = _noise(nt, vec, 0.7, 4.0, 0.5)
    col = _ramp(nt, grain, [(0.3, srgb("6E6150")), (0.5, srgb("8C7C66")), (0.7, srgb("A39277"))])
    col = _mix(nt, _maprange(nt, n1, 0.4, 0.7, 0.0, 0.45), col, srgb("5A5246"))
    z = _world_z(nt)
    stain = _math(nt, "MULTIPLY", _maprange(nt, z, 0.7, 0.0, 0.0, 1.0), _maprange(nt, n1, 0.3, 0.7, 0.4, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", stain, 0.7), col, srgb("3E372E"))
    ndr = _noise(nt, _mapping(nt, vec, (9.0, 9.0, 0.25)), 2.0, 3.0, 0.5)
    reach = _maprange(nt, z, z_top - 0.35, z_top, 0.0, 1.0)
    drip = _maprange(nt, _math(nt, "ADD", ndr, _math(nt, "MULTIPLY", reach, 0.25)), 0.86, 0.88, 0.0, 1.0)
    top = _maprange(nt, z, z_top - 0.07, z_top - 0.03, 0.0, 1.0)
    gf = _math(nt, "MAXIMUM", drip, top)
    col = _mix(nt, gf, col, green)
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_maprange(nt, gf, 0, 1, 0.86, 0.6), b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(grain, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def panel_mat(name):
    """Panneau de chantier delave : illustration floue (pelouse, ciel, petite fontaine), peinture ecaillee."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    U, V, _ = _sep(nt, tc.outputs["UV"])
    col = _ramp(nt, V, [(0.0, srgb("6F8262")), (0.2, srgb("808F6E")), (0.24, srgb("A8A08A")),
                        (0.55, srgb("8C9CA0")), (1.0, srgb("7A8E9C"))])
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = "SUBTRACT"
    nt.links.new(tc.outputs["UV"], vm.inputs[0])
    vm.inputs[1].default_value = (0.78, 0.3, 0.0)
    vs = nt.nodes.new("ShaderNodeVectorMath")
    vs.operation = "MULTIPLY"
    nt.links.new(vm.outputs[0], vs.inputs[0])
    vs.inputs[1].default_value = (1.0, 1.4, 0.0)
    vl = nt.nodes.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    nt.links.new(vs.outputs[0], vl.inputs[0])
    col = _mix(nt, _maprange(nt, vl.outputs["Value"], 0.04, 0.14, 1.0, 0.0), col, srgb("C8C8C0"))
    nz = _noise(nt, tc.outputs["Object"], 2.0, 6.0, 0.6)
    col = _mix(nt, _maprange(nt, nz, 0.3, 0.7, 0.35, 0.65), col, srgb("B0A994"))
    ns = _noise(nt, _mapping(nt, tc.outputs["Object"], (14.0, 14.0, 0.6)), 1.5, 4.0, 0.5)
    col = _mix(nt, _maprange(nt, ns, 0.55, 0.75, 0.0, 0.5), col, srgb("7A6F5C"))
    peel_n = _noise(nt, tc.outputs["Object"], 5.0, 6.0, 0.65)
    grad = _maprange(nt, _math(nt, "ADD", U, _math(nt, "SUBTRACT", 1.0, V)), 0.9, 1.9, 0.0, 0.35)
    peel = _maprange(nt, _math(nt, "ADD", peel_n, grad), 0.72, 0.74, 0.0, 1.0)
    col = _mix(nt, peel, col, srgb("6C6A64"))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_maprange(nt, peel, 0, 1, 0.7, 0.5), b.inputs["Roughness"])
    return m


def faded_text_mat(name, color, bg, amount=0.45, scale=3.0):
    m, nt, out = _new_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = _noise(nt, tc.outputs["Object"], scale, 6.0, 0.6)
    col = _mix(nt, _maprange(nt, nz, 0.3, 0.75, 0.0, amount), color, bg)
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.65
    nz2 = _noise(nt, tc.outputs["Object"], scale * 6.0, 5.0, 0.6)
    nt.links.new(_maprange(nt, nz2, 0.62, 0.66, 1.0, 0.0), bs.inputs["Alpha"])
    decal_setup(m)
    return m


def poster_mat(name, bg, ink, tear=1.3, seed=0.0):
    """Vieille affiche dechiree, sans texte : aplats delaves, bande, bord dechire avec frange de papier."""
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    U, V, _ = _sep(nt, tc.outputs["UV"])
    uvs = _mapping(nt, tc.outputs["UV"], (1.0, 1.0, 1.0), (seed, seed * 0.7, seed * 0.3))
    n1 = _noise(nt, uvs, 7.0, 6.0, 0.6)
    n2 = _noise(nt, uvs, 2.4, 5.0, 0.6)
    shape = _maprange(nt, _noise(nt, uvs, 1.2, 2.0, 0.4), 0.56, 0.60, 0.0, 0.85)
    col = _mix(nt, shape, bg, ink)
    band = _math(nt, "MULTIPLY", _maprange(nt, V, 0.66, 0.68, 0.0, 1.0), _maprange(nt, V, 0.80, 0.82, 1.0, 0.0))
    col = _mix(nt, _math(nt, "MULTIPLY", band, 0.85), col, ink)
    col = _mix(nt, _maprange(nt, n1, 0.45, 0.8, 0.0, 0.3), col, srgb("C9C2AE"))
    t = _math(nt, "ADD", _math(nt, "ADD", U, _math(nt, "MULTIPLY", V, 0.8)),
              _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", n2, 0.5), 0.55))
    keep = _maprange(nt, t, tear - 0.01, tear, 1.0, 0.0)
    fringe = _maprange(nt, t, tear - 0.07, tear - 0.015, 0.0, 1.0)
    col = _mix(nt, fringe, col, srgb("E6E0CF"))
    d = _math(nt, "MINIMUM", _math(nt, "MINIMUM", U, _math(nt, "SUBTRACT", 1.0, U)),
              _math(nt, "MINIMUM", V, _math(nt, "SUBTRACT", 1.0, V)))
    edge = _maprange(nt, _math(nt, "ADD", d, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", n1, 0.5), 0.06)), 0.004, 0.012, 0.0, 1.0)
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "MULTIPLY", keep, edge), b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.85
    decal_setup(m)
    return m


def sky_world(sun_dir, stops, strength=1.0, glow=(1.0, 0.85, 0.6), glow_amt=3.0, glow_pow=10.0,
              halo_amt=0.5, halo_pow=2.0, clouds=0.0, amb=None):
    w = SCN.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gx, gy, gz = _sep(nt, tc.outputs["Generated"])
    col = _ramp(nt, gz, stops)
    dp = nt.nodes.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dp.inputs[0])
    dp.inputs[1].default_value = tuple(sun_dir)
    d = _math(nt, "MAXIMUM", dp.outputs["Value"], 0.0)
    if clouds > 0:
        # bancs de nuages etires, eclaires par dessous pres du soleil
        cv = _mapping(nt, tc.outputs["Generated"], (1.0, 1.0, 9.0))
        cn = _noise(nt, cv, 2.2, 6.0, 0.62, dist=0.3)
        band = _math(nt, "MULTIPLY", _maprange(nt, gz, 0.02, 0.07, 0.0, 1.0), _maprange(nt, gz, 0.16, 0.36, 1.0, 0.0))
        cm = _math(nt, "MULTIPLY", _maprange(nt, cn, 0.52, 0.68, 0.0, 1.0), band)
        cm = _math(nt, "MULTIPLY", cm, clouds)
        lit = _math(nt, "POWER", d, 3.0)
        ccol = _mix(nt, lit, srgb("3A2E3A"), srgb("F0915A"))
        col = _mix(nt, cm, col, ccol)
    g1 = _math(nt, "MULTIPLY", _math(nt, "POWER", d, glow_pow), glow_amt)
    g2 = _math(nt, "MULTIPLY", _math(nt, "POWER", d, halo_pow), halo_amt)
    col = _mix(nt, _math(nt, "ADD", g1, g2), col, glow, blend="ADD", clamp=False)
    if amb is not None:
        # eclairage : ciel froid et plus fort (debouche les ombres) ; camera : le degrade sombre
        lp = nt.nodes.new("ShaderNodeLightPath")
        lc = _ramp(nt, gz, [(0.0, amb[1]), (0.25, amb[0]), (1.0, amb[0])])
        # cote oppose au soleil : ciel froid et plus sombre (les faces tournees vers la camera restent dans l'ombre)
        sdot = _maprange(nt, dp.outputs["Value"], -0.6, 0.5, 0.0, 1.0)
        lc = _mix(nt, sdot, amb[2], lc)
        lc = _mix(nt, _math(nt, "MULTIPLY", g2, 1.0), lc, glow, blend="ADD", clamp=False)
        col = _mix(nt, lp.outputs["Is Camera Ray"], lc, col)
    nt.links.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


# ---------------------------------------------------------------- palette & materials
M = {}


def make_materials():
    M["crane_y"] = surf("CraneYellow", srgb("E8A41C"), rough=0.45, var=0.10, vscale=0.25)
    M["crane_o"] = surf("CraneOrange", srgb("E0661F"), rough=0.45, var=0.10, vscale=0.25)
    M["crane_far"] = surf("CraneFar", srgb("6A5038"), rough=0.6, var=0.1, vscale=0.25)
    M["concrete"] = surf("Concrete", srgb("A39A8D"), rough=0.88, var=0.16, vscale=0.35, bump=0.25, bscale=3.0, bdist=0.03,
                         dirt=srgb("6E6456"), dirt_z=(0.0, 3.0), dirt_amt=0.5)
    M["footing"] = surf("Footing", srgb("9A9184"), rough=0.9, var=0.18, vscale=1.4, bump=0.35, bscale=9.0, bdist=0.01,
                        dirt=srgb("6A5D4C"), dirt_z=(0.0, 0.6), dirt_amt=0.55)
    M["steel"] = surf("Steel", srgb("3C3E41"), rough=0.45, metal=0.65, var=0.15, vscale=2.0)
    M["galva"] = surf("Galva", srgb("8E9193"), rough=0.38, metal=0.8, var=0.14, vscale=12.0)
    M["glass"] = surf("Glass", srgb("1E2A33"), rough=0.06, var=0.0, spec=0.8, coat=0.5)
    M["white"] = surf("CabWhite", srgb("E7E2D6"), rough=0.45, var=0.06, vscale=1.0)
    M["hook"] = surf("HookRed", srgb("C2332B"), rough=0.4)
    M["mach_y"] = surf("MachineYellow", srgb("F0A800"), rough=0.4, var=0.07, vscale=0.6, coat=0.2,
                       dirt=srgb("9A7E5A"), dirt_z=(0.3, 1.8), dirt_amt=0.65)
    M["mach_o"] = surf("MachineOrange", srgb("E8661C"), rough=0.42, var=0.07, vscale=0.6, coat=0.2,
                       dirt=srgb("9A7E5A"), dirt_z=(0.3, 1.8), dirt_amt=0.6)
    M["mach_d"] = surf("MachineDark", srgb("2E2D2B"), rough=0.6, var=0.1, vscale=1.0)
    M["tire"] = surf("Tire", srgb("1B1A19"), rough=0.85, var=0.08, vscale=2.0)
    M["chrome"] = surf("Chrome", srgb("C8C8C4"), rough=0.18, metal=1.0, var=0.05)
    M["rebar"] = surf("Rebar", srgb("5A3A28"), rough=0.7, metal=0.5, var=0.2)
    M["wood"] = surf("Planks", srgb("A07E52"), rough=0.78, var=0.2, vscale=1.5, bump=0.2, bscale=30, bdist=0.003)
    M["timber"] = surf("Timber", srgb("8A6A46"), rough=0.8, var=0.22, vscale=2.0, bump=0.25, bscale=25, bdist=0.004,
                       dirt=srgb("4A3D2E"), dirt_z=(0.0, 0.5), dirt_amt=0.6)
    M["net"] = surf("SafetyNet", srgb("F0641E"), rough=0.8, var=0.1, alpha=0.7)
    M["fir"] = surf("FirGreen", srgb("1E4A3B"), rough=0.6, var=0.14, vscale=0.6, tint=srgb("2C5E4B"),
                    dirt=srgb("3E3A2E"), dirt_z=(0.0, 0.6), dirt_amt=0.6, streaks=0.4)
    M["ply_back"] = ply_back_mat("PlyBack", srgb("23503F"), 2.06)
    M["fir_back"] = surf("FirBack", srgb("21493A"), rough=0.7, var=0.16, vscale=0.9, tint=srgb("2F5E4A"),
                         dirt=srgb("4A4232"), dirt_z=(0.0, 0.7), dirt_amt=0.7, streaks=0.5, bump=0.12, bscale=14, bdist=0.004)
    M["sign_blue"] = surf("SignBlue", srgb("1F4FB8"), rough=0.45, var=0.08, vscale=8.0)
    M["sign_white"] = surf("SignWhite", srgb("EDEDE6"), rough=0.5, var=0.05, vscale=8.0)
    M["led_on"] = emit_mat("LedOn", srgb("FF2410"), float(A("led", "16")))
    M["led_green"] = emit_mat("LedGreen", srgb("3CFF4A"), float(A("ledg", "10")))
    M["led_off"] = surf("LedOff", srgb("2A0C08"), rough=0.35, var=0.0)
    M["sign_box"] = surf("SignBox", srgb("3A4440"), rough=0.5, metal=0.3, var=0.08)
    M["sign_face"] = surf("SignFace", srgb("0E0F10"), rough=0.4, var=0.03)
    M["ink"] = surf("Ink", srgb("141414"), rough=0.55, var=0.0)
    M["card"] = surf("Card", srgb("F4F1E8"), rough=0.6, var=0.03, vscale=5)
    M["stick"] = surf("Stick", srgb("A57C4E"), rough=0.7, var=0.1, vscale=8)
    M["toilet"] = surf("ToiletCobalt", srgb("1F4FB8"), rough=0.45, var=0.06, vscale=1.0,
                       dirt=srgb("4A4A48"), dirt_z=(0.0, 0.6), dirt_amt=0.4)
    M["tarp"] = surf("TarpCobalt", srgb("2152C4"), rough=0.55, var=0.12, vscale=3.0, bump=0.3, bscale=6.0, bdist=0.01, sheen=0.2)
    M["cone"] = surf("Cone", srgb("F25A12"), rough=0.5, var=0.06)
    M["dirt"] = ground_mat("SiteDirt", srgb("8C7154"), srgb("A88A66"), srgb("6A5440"), big=0.02, mid=0.18, fine=5, rough=0.95, bump=0.45)
    M["asphalt"] = ground_mat("Asphalt", srgb("3C3935"), srgb("4A4640"), srgb("2C2A27"), big=0.08, mid=1.5, fine=40, rough=0.85, bump=0.25)
    M["sand"] = surf("Sand", srgb("C9A574"), rough=0.95, var=0.15, vscale=0.3, bump=0.4, bscale=2.0, bdist=0.08)
    M["gravel"] = surf("Gravel", srgb("8F877C"), rough=0.95, var=0.2, vscale=0.4, bump=0.5, bscale=6.0, bdist=0.05)
    M["hut"] = surf("Hut", srgb("DAD5C8"), rough=0.6, var=0.08, vscale=0.5, dirt=srgb("8C7E68"), dirt_z=(0, 1.2))
    M["house_a"] = surf("HouseA", srgb("C9A28C"), rough=0.8, var=0.1, vscale=0.3)
    M["house_b"] = surf("HouseB", srgb("A8B4A0"), rough=0.8, var=0.1, vscale=0.3)
    M["window"] = surf("Window", srgb("2A2C30"), rough=0.2, var=0.05, spec=0.6)
    M["window_lit"] = emit_mat("WindowLit", srgb("FFB766"), 4.0)
    # heros : acier jaune use par les aretes
    M["hero"] = edge_paint("HeroPaint", srgb(A("hero1", "EDB417")), srgb(A("hero2", "FFCF3A")), srgb("A9A49A"), srgb("8A4A22"), srgb("B8A68A"),
                           chip_amt=float(A("chip", "0.42")), thr=float(A("chipthr", "0.8")))
    M["fall"] = surf("FallYellow", srgb("D9930F"), rough=0.5, var=0.12, vscale=0.3)
    # petard : carton rouge mat, bande creme imprimee
    M["fc_red"] = surf("FirecrackerRed", srgb("B3141C"), rough=0.74, var=0.07, vscale=60.0, sheen=0.25,
                       bump=0.12, bscale=500, bdist=0.0003)
    M["fc_plug"] = surf("FirecrackerPlug", srgb("A89C86"), rough=0.95, var=0.2, vscale=200.0)
    M["fuse"] = surf("Fuse", srgb("6B6A3E"), rough=0.85, var=0.25, vscale=600.0, bump=0.4, bscale=900, bdist=0.0003)
    M["ash"] = surf("Ash", srgb("2E2A27"), rough=0.95, var=0.3, vscale=600.0)
    M["tape"] = tape_mat("DuctTape")
    M["ember"] = emit_mat("Ember", (1.0, 0.45, 0.1), 60.0)
    M["spark_core"] = emit_mat("SparkCore", (1.0, 0.93, 0.8), float(A("core", "220")))
    M["spark"] = emit_mat("Spark", (1.0, 0.6, 0.2), float(A("sparkstr", "55")))
    M["spark_hot"] = emit_mat("SparkHot", (1.0, 0.88, 0.62), float(A("sparkhot", "120")))
    M["glow"] = glow_mat("WeakSpot", (1.0, 0.18, 0.03), float(A("glow", "7.0")))
    M["drip"] = drip_mat("RustDrip", srgb("5E2E14"), srgb("8A4A1E"))
    M["drip_long"] = drip_mat("RustLong", srgb("6A3418"), srgb("8C5226"), amax=0.55, head=0.05)
    M["panel"] = panel_mat("Panel1996")
    M["panel_txt"] = faded_text_mat("PanelText", srgb("27324A"), srgb("CFC7B2"), 0.45, 3.0)
    M["panel_back"] = surf("PanelBack", srgb("8A8C88"), rough=0.5, metal=0.6, var=0.15, vscale=3.0)
    M["dust"] = dust_mat("Dust", srgb(A("dcol", "F2CC8A")), (1.0, 0.58, 0.22), (0.0, 22.0), float(A("dglow", "3.4")),
                         shade=0.85, soft=float(A("soft", "0.36")), trans=0.55)
    M["dust_low"] = dust_mat("DustLow", srgb("EFCF98"), (1.0, 0.52, 0.18), (0.0, 10.0), 1.8, shade=0.82, soft=0.36, trans=0.5)
    M["trail"] = dust_mat("Trail", srgb("C9B394"), (1.0, 0.45, 0.12), (0.0, 20.0), 0.8, shade=0.75, soft=0.5, trans=0.5)
    M["trail2"] = trail_mat("Trail2", srgb(A("tcol2", "D9BE96")), (1.0, 0.5, 0.18), float(A("tglow", "0.5")),
                            soft=float(A("tsoft", "0.35")), opacity=float(A("topa", "1.0")))
    if A("tblend", "1") == "1":
        decal_setup(M["trail2"])
        M["trail2"].use_backface_culling = True
        if hasattr(M["trail2"], "use_transparent_shadow"):
            M["trail2"].use_transparent_shadow = False


# ---------------------------------------------------------------- generic helpers
def limb(a, b, r, mat, r2=None, caps=True, verts=20):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.to_track_quat("Z", "Y")
    objs = []
    if r2 is None:
        o = kit.cylinder(loc=(a + b) / 2, r=r, depth=d.length, material=mat, verts=verts)
    else:
        o = kit.cone(loc=(a + b) / 2, r1=r, r2=r2, depth=d.length, material=mat, verts=verts)
    o.rotation_euler = q.to_euler()
    objs.append(o)
    if caps:
        objs.append(kit.sphere(loc=a, r=r, material=mat, segments=verts))
        objs.append(kit.sphere(loc=b, r=r2 if r2 is not None else r, material=mat, segments=verts))
    return objs


def text_obj(name, body, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), offset=0.0, extrude=0.0, align="CENTER", spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(kit.INTER, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.offset = offset
    cu.extrude = extrude
    cu.space_character = spacing
    cu.materials.append(mat)
    ob = link(bpy.data.objects.new(name, cu))
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def curve_tube(name, pts, r, mat, res=12):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def puff_proto(name, mat, seed, sub=3, strength=0.42, noise=0.55):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1.0, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    t = bpy.data.textures.new(name + "_t", "CLOUDS")
    t.noise_scale = noise
    md = o.modifiers.new("D", "DISPLACE")
    md.texture = t
    md.strength = strength
    md.texture_coords = "GLOBAL"
    o.location = (seed * 13.7, seed * 5.3, seed * 2.9)
    kit.apply_mods(o)
    o.location = (0, 0, 0)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.clear()
    o.data.materials.append(mat)
    return o


def scatter_multi(protos, pts, rots, scls, name):
    groups = [([], [], []) for _ in protos]
    for i, p in enumerate(pts):
        g = groups[i % len(protos)]
        g[0].append(p)
        g[1].append(rots[i])
        g[2].append(scls[i])
    out = []
    for k, (pr, g) in enumerate(zip(protos, groups)):
        if g[0]:
            out.append(kit.scatter(pr, g[0], g[1], g[2], name=f"{name}{k}"))
    return out


def rand_unit(rnd, up_bias=0.0):
    while True:
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if 0.05 < v.length <= 1.0:
            v.normalize()
            v.z += up_bias
            return v.normalized()


def decal(name, mat, center, normal, up, w, h, off=0.0008):
    """Plaquette orientee : normale `normal`, axe V vers `up` (UV 0..1, V=1 en haut)."""
    n = Vector(normal).normalized()
    u = Vector(up)
    u = (u - n * u.dot(n)).normalized()
    x = u.cross(n)
    me = bpy.data.meshes.new(name)
    c = Vector(center) + n * off
    vs = [c - x * w / 2 - u * h / 2, c + x * w / 2 - u * h / 2, c + x * w / 2 + u * h / 2, c - x * w / 2 + u * h / 2]
    me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


# ---------------------------------------------------------------- tower crane (generic)
def crane_mesh(name, paint, mast_h=60.0, jib=55.0, cjib=17.0, w=2.0, seg=2.5, hook_drop=18.0, base=True, hook_frac=0.5,
               thick=1.0, mast=True):
    mb = MB()
    P, CO, ST, GL, WH, HK = range(6)
    h = w / 2.0
    cr, br = 0.12 * thick, 0.045 * thick
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
    z0 = 1.2 if base else 0.0
    if base:
        mb.box((0, 0, 0.6), (5.0, 5.0, 1.2), CO)
    if mast:
        n = max(1, int(round((mast_h - z0) / seg)))
        sg = (mast_h - z0) / n
        for (x, y) in corners:
            mb.strut((x, y, z0), (x, y, mast_h), cr, P)
        for i in range(n + 1):
            z = z0 + i * sg
            for k in range(4):
                a, b = corners[k], corners[(k + 1) % 4]
                mb.strut((a[0], a[1], z), (b[0], b[1], z), br, P)
                if i < n:
                    if (i + k) % 2 == 0:
                        mb.strut((a[0], a[1], z), (b[0], b[1], z + sg), br, P)
                    else:
                        mb.strut((b[0], b[1], z), (a[0], a[1], z + sg), br, P)
    top = mast_h
    mb.cyl((0, 0, top + 0.15), (0, 0, 1), 1.55, 0.3, ST, 24)
    mb.box((0, 0, top + 0.85), (2.8, 2.8, 1.1), P)
    jz = top + 1.4
    mb.box((1.9, -1.85, jz + 0.2), (1.8, 1.3, 2.1), WH)
    mb.box((2.82, -1.85, jz + 0.45), (0.06, 1.1, 1.2), GL)
    mb.box((1.9, -2.52, jz + 0.45), (1.5, 0.06, 1.1), GL)
    apex = jz + 9.0
    hc = 1.1
    tcs = [(-hc, -hc), (hc, -hc), (hc, hc), (-hc, hc)]
    for (x, y) in tcs:
        mb.strut((x, y, jz), (x * 0.25, y * 0.25, apex), cr * 0.8, P)
    for lv in range(1, 4):
        t = lv / 4.0
        z = jz + t * 9.0
        s = 1 - 0.75 * t
        for k in range(4):
            a, b = tcs[k], tcs[(k + 1) % 4]
            mb.strut((a[0] * s, a[1] * s, z), (b[0] * s, b[1] * s, z), br, P)
    mb.box((0, 0, apex + 0.3), (0.9, 0.9, 0.6), P)
    x0 = 1.4
    nj = max(2, int(jib / 2.5))

    def sec(t):
        return (0.8 - 0.35 * t, 1.8 - 0.8 * t)
    pts = []
    for i in range(nj + 1):
        t = i / nj
        x = x0 + t * jib
        hw, hh = sec(t)
        pts.append((Vector((x, -hw, jz)), Vector((x, hw, jz)), Vector((x, 0, jz + hh))))
    for i in range(nj):
        a, b = pts[i], pts[i + 1]
        mb.strut(a[0], b[0], cr * 0.75, P)
        mb.strut(a[1], b[1], cr * 0.75, P)
        mb.strut(a[2], b[2], cr * 0.65, P)
        mb.strut(a[0], a[1], br, P)
        if i % 2 == 0:
            mb.strut(a[0], b[2], br, P)
            mb.strut(a[1], b[2], br, P)
        else:
            mb.strut(a[2], b[0], br, P)
            mb.strut(a[2], b[1], br, P)
    mb.strut(pts[-1][0], pts[-1][1], br, P)
    mb.strut(pts[-1][0], pts[-1][2], br, P)
    mb.strut(pts[-1][1], pts[-1][2], br, P)
    xc0 = -1.4
    nc = max(2, int(cjib / 2.0))
    for sy in (-0.9, 0.9):
        mb.strut((xc0, sy, jz), (xc0 - cjib, sy, jz), cr * 0.8, P)
        mb.strut((xc0, sy, jz + 1.0), (xc0 - cjib, sy, jz + 1.0), br * 0.7, P)
    for i in range(nc + 1):
        x = xc0 - i * cjib / nc
        mb.strut((x, -0.9, jz), (x, 0.9, jz), br * 1.2, P)
        for sy in (-0.9, 0.9):
            mb.strut((x, sy, jz), (x, sy, jz + 1.0), br * 0.7, P)
    mb.box((xc0 - cjib / 2, 0, jz + 0.06), (cjib, 1.6, 0.08), ST)
    for i in range(4):
        mb.box((xc0 - cjib + 0.9 + i * 1.12, 0, jz - 0.9), (1.02, 2.3, 2.8), CO)
    mb.box((xc0 - cjib + 7.0, 0, jz + 0.7), (2.2, 1.4, 1.2), ST)
    t1, t2 = 0.45, 0.8
    for sy in (-0.25, 0.25):
        mb.strut((0, sy, apex), (x0 + t1 * jib, 0, jz + sec(t1)[1]), 0.04 * max(1.0, thick * 0.7), ST)
        mb.strut((0, sy, apex), (x0 + t2 * jib, 0, jz + sec(t2)[1]), 0.04 * max(1.0, thick * 0.7), ST)
        mb.strut((0, sy, apex), (xc0 - cjib + 0.6, sy * 3.6, jz + 1.0), 0.04 * max(1.0, thick * 0.7), ST)
    tx = x0 + hook_frac * jib
    mb.box((tx, 0, jz - 0.35), (1.3, 1.7, 0.5), ST)
    hz = jz - hook_drop
    for sy in (-0.22, 0.22):
        mb.strut((tx, sy, jz - 0.6), (tx, sy, hz + 0.5), 0.022 * max(1.0, thick * 0.6), ST)
    mb.box((tx, 0, hz), (0.7, 1.0, 1.0), HK)
    mb.box((tx, 0, hz - 0.75), (0.16, 0.45, 0.5), ST)
    return mb.build(name, [paint, M["concrete"], M["steel"], M["glass"], M["white"], M["hook"]])


def lattice_beam(mb, a, b, hw, hh, cr, br, mi, up=(0, 0, 1), seg=2.5):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    x = d / L
    u = Vector(up)
    y = u.cross(x).normalized()
    z = x.cross(y)
    n = max(2, int(L / seg))
    pts = []
    for i in range(n + 1):
        p = a + x * (L * i / n)
        pts.append((p - y * hw, p + y * hw, p + z * hh))
    for i in range(n):
        Pa, Pb = pts[i], pts[i + 1]
        mb.strut(Pa[0], Pb[0], cr, mi)
        mb.strut(Pa[1], Pb[1], cr, mi)
        mb.strut(Pa[2], Pb[2], cr * 0.85, mi)
        mb.strut(Pa[0], Pa[1], br, mi)
        if i % 2 == 0:
            mb.strut(Pa[0], Pb[2], br, mi)
            mb.strut(Pa[1], Pb[2], br, mi)
        else:
            mb.strut(Pa[2], Pb[0], br, mi)
            mb.strut(Pa[2], Pb[1], br, mi)
    mb.strut(pts[-1][0], pts[-1][1], br, mi)
    mb.strut(pts[-1][0], pts[-1][2], br, mi)
    mb.strut(pts[-1][1], pts[-1][2], br, mi)


# ---------------------------------------------------------------- hero mast (lattice foot)
def hero_section(name, w=2.0, SH=3.0, CH=0.2, LC=0.085, ladder=True):
    """Un troncon de mat : 4 membrures, manchons boulonnes, treillis en zigzag avec goussets, echelle interieure.
    Origine au pied, centre du mat en (0,0). Repete par un modificateur Array."""
    mb = MB()
    P, GV = 0, 1
    h = w / 2
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
    for (x, y) in corners:
        mb.box((x, y, SH / 2), (CH, CH, SH - 0.003), P)
        mb.box((x, y, 0.11), (CH + 0.05, CH + 0.05, 0.22), P)
        for (nx, ny) in ((math.copysign(1, x), 0.0), (0.0, math.copysign(1, y))):
            n = Vector((nx, ny, 0))
            t = Vector((-ny, nx, 0))
            for s in (-0.06, 0.06):
                for zz in (0.065, 0.16):
                    c = Vector((x, y, zz)) + n * ((CH + 0.05) / 2) + t * s
                    mb.cyl(c + n * 0.004, n, 0.028, 0.008, GV, 16)
                    mb.cyl(c + n * 0.016, n, 0.021, 0.018, GV, 6)
                    mb.cyl(c + n * 0.03, n, 0.009, 0.012, GV, 8)
    zl = [0.34, 1.67, SH]
    for k in range(4):
        a = Vector(corners[k] + (0.0,))
        b = Vector(corners[(k + 1) % 4] + (0.0,))
        tdir = (b - a).normalized()
        nout = Vector((tdir.y, -tdir.x, 0))
        if nout.dot((a + b) / 2) < 0:
            nout = -nout
        for z in zl[:2]:
            mb.beam(a + Vector((0, 0, z)), b + Vector((0, 0, z)), LC, LC, P)
        if k % 2 == 0:
            p0, p1, p2 = a + Vector((0, 0, zl[0])), b + Vector((0, 0, zl[1])), a + Vector((0, 0, zl[2]))
        else:
            p0, p1, p2 = b + Vector((0, 0, zl[0])), a + Vector((0, 0, zl[1])), b + Vector((0, 0, zl[2]))
        mb.beam(p0, p1, LC, LC, P)
        mb.beam(p1, p2, LC, LC, P)
        # goussets aux noeuds (dans le plan de la face) + 2 boulons
        for (pc, other) in ((a, b), (b, a)):
            for z in zl[:2]:
                dd = (other - pc).normalized()
                gc = pc + dd * (CH / 2 + 0.1) + Vector((0, 0, z + 0.02))
                R = Matrix((dd, Vector((0, 0, 1)).cross(dd), Vector((0, 0, 1)))).transposed()
                mb.box(gc, (0.2, 0.014, 0.24), P, rot=R)
                for bz in (-0.06, 0.07):
                    bc = gc + Vector((0, 0, bz)) + nout * 0.012
                    mb.cyl(bc, nout, 0.017, 0.014, GV, 6)
    if ladder:
        yl = h - 0.3
        for xr in (-0.56, -0.14):
            mb.box((xr, yl, SH / 2), (0.06, 0.014, SH - 0.003), GV)
        for i in range(10):
            mb.cyl((-0.35, yl, 0.15 + i * 0.3), (1, 0, 0), 0.014, 0.42, GV, 8)
        for z in (0.4, 2.0):
            mb.beam((-0.35, yl, z), (-0.35, h, z), 0.05, 0.012, GV)
    return mb.build(name, [M["hero"], M["galva"]], bevel=0.006, segs=2)


def hero_base(name, w, CH, Zb):
    """Platines au pied des 4 membrures, ecrous d'ancrage."""
    mb = MB()
    ST, GV = 0, 1
    h = w / 2
    for (x, y) in [(-h, -h), (h, -h), (h, h), (-h, h)]:
        mb.box((x, y, Zb - 0.025), (0.52, 0.52, 0.05), ST)
        for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = Vector((x + sx * 0.19, y + sy * 0.19, Zb))
            mb.cyl(c + Vector((0, 0, 0.005)), (0, 0, 1), 0.05, 0.01, GV, 16)
            mb.cyl(c + Vector((0, 0, 0.03)), (0, 0, 1), 0.036, 0.04, GV, 6)
            mb.cyl(c + Vector((0, 0, 0.07)), (0, 0, 1), 0.017, 0.05, GV, 10)
    return mb.build(name, [M["hero"], M["galva"]], bevel=0.005, segs=2)


# ---------------------------------------------------------------- firecracker
def tape_strip(name, mat, r, cy, zb, width, half, tilt_deg, xt_fac=1.45, t=0.0005, seed=0, rows=4):
    """Bande de scotch qui epouse le tube : a plat sur l'acier, tangente au tube, enroulee par-devant."""
    rnd = random.Random(seed)
    C = Vector((0.0, cy))
    R = r + t

    def tangent(xt):
        P = Vector((xt, -t))
        CP = P - C
        dcp = CP.length
        al = math.acos(min(1.0, R / dcp))
        u = CP / dcp
        ca, sa = math.cos(al), math.sin(al)
        ur = Vector((u.x * ca + u.y * sa, -u.x * sa + u.y * ca))
        return C + ur * R
    xt = r * xt_fac
    TR = tangent(xt)
    aR = math.atan2(TR.y - C.y, TR.x - C.x)
    aL = -math.pi - aR
    prof = []
    nflat = 7
    for k in range(nflat):
        x = -half + (half - xt) * k / (nflat - 1)
        prof.append((x, -t))
    narc = 18
    for k in range(narc + 1):
        a = aL + (aR - aL) * k / narc
        prof.append((C.x + R * math.cos(a), C.y + R * math.sin(a)))
    for k in range(nflat):
        x = xt + (half - xt) * k / (nflat - 1)
        prof.append((x, -t))
    tt = math.tan(rad(tilt_deg))
    verts, faces = [], []
    ends = []
    for j in range(rows + 1):
        fz = -0.5 + j / rows
        for i, (x, y) in enumerate(prof):
            z = zb + fz * width + tt * x
            if i == 0 or i == len(prof) - 1:
                z += rnd.uniform(-0.002, 0.002)
            xx = x
            if i == 0:
                xx = x + rnd.uniform(0.0, 0.004)
            elif i == len(prof) - 1:
                xx = x - rnd.uniform(0.0, 0.004)
            yy = y - (0.0004 * math.sin(j * 1.7 + i * 0.9) if 0 < i < len(prof) - 1 else 0.0)
            verts.append((xx, yy, z))
    npf = len(prof)
    for j in range(rows):
        for i in range(npf - 1):
            a = j * npf + i
            faces.append((a, a + 1, a + npf + 1, a + npf))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    sd = ob.modifiers.new("Sub", "SUBSURF")
    sd.levels = 1
    sd.render_levels = 2
    so = ob.modifiers.new("Solid", "SOLIDIFY")
    so.thickness = 0.0004
    so.offset = -1.0
    me.shade_smooth()
    return ob


def firecracker2(name, L=0.15, r=0.0165, tilt=7.0, seed=3, nsparks=260):
    """Petard en carton scotche sur la face (plan y=0 local, normale -y). Origine : sur la face, a mi-hauteur.
    Renvoie (racine, pointe de meche en coordonnees de la racine)."""
    rnd = random.Random(seed)
    root = empty(name)
    tube = empty(name + "_tube")
    tube.parent = root
    tube.rotation_euler = (0, rad(tilt), 0)
    objs = []
    cy = -(r + 0.0011)
    objs.append(kit.cylinder(loc=(0, cy, 0), r=r, depth=L, material=M["fc_red"], verts=48))
    M["fc_band"] = band_mat("FirecrackerBand", srgb("EFE2BE"), srgb("B3141C"), L * 0.34)
    band = kit.cylinder(loc=(0, cy, 0.01), r=r * 1.008, depth=L * 0.34, material=M["fc_band"], verts=48)
    objs.append(band)
    objs.append(kit.cylinder(loc=(0, cy, -L / 2 - 0.0012), r=r * 0.95, depth=0.0025, material=M["fc_plug"], verts=48))
    cap = kit.cone(loc=(0, cy, L / 2 + 0.004), r1=r * 0.995, r2=r * 0.3, depth=0.008, material=M["fc_red"], verts=48)
    objs.append(cap)
    top = Vector((0, cy, L / 2 + 0.0075))
    fpts = [top, top + Vector((0.0, -0.003, 0.012)), top + Vector((0.005, -0.011, 0.024)),
            top + Vector((0.015, -0.017, 0.033)), top + Vector((0.026, -0.02, 0.037))]
    objs.append(curve_tube(name + "_fuse", fpts, float(A("fusew", "0.0015")), M["fuse"]))
    tipd = (fpts[-1] - fpts[-2]).normalized()
    ash0 = fpts[-1]
    ash1 = ash0 + tipd * 0.005
    objs += limb(ash0, ash1, 0.0016, M["ash"], caps=False, verts=12)
    tip = ash1 + tipd * 0.0015
    objs.append(kit.sphere(loc=tuple(tip), r=0.0024, material=M["ember"], segments=16))
    objs.append(kit.sphere(loc=tuple(tip), r=float(A("corer", "0.0042")), material=M["spark_core"], segments=16))
    for zb, wb, tl, half, sd in ((-L * 0.26, 0.034, 9.0, 0.062, 1), (L * 0.3, 0.032, -6.0, 0.058, 2)):
        objs.append(tape_strip(name + "_tape", M["tape"], r, cy, zb, wb, half, tl, seed=sd))
    adopt(tube, objs)
    Rt = Matrix.Rotation(rad(tilt), 3, "Y")
    tip_r = Rt @ tip
    tipd_r = Rt @ tipd
    # gerbe d'etincelles (repere de la racine : la face est le plan y=0, on reste devant)
    bpy.ops.mesh.primitive_cylinder_add(radius=float(A("sparkr", "0.0007")), depth=1.0, vertices=6, location=(0, 0, 0))
    pr = bpy.context.object
    pr.data.materials.append(M["spark"])
    bpy.ops.mesh.primitive_cylinder_add(radius=float(A("sparkr", "0.0007")) * 1.3, depth=1.0, vertices=6, location=(0, 0, 0))
    pr2 = bpy.context.object
    pr2.data.materials.append(M["spark_hot"])
    pts, rots, scl, pts2, rots2, scl2 = [], [], [], [], [], []
    SPR = float(A("spread", "0.8"))
    for i in range(nsparks):
        d = rand_unit(rnd, 0.25)
        d = (d + tipd_r * 0.55 + Vector((0, -0.25, 0.1))).normalized()
        dist = 0.004 + (rnd.random() ** 1.7) * 0.1 * SPR
        ln = 0.006 + rnd.random() * 0.028 * (0.4 + dist * 10)
        cen = tip_r + d * (dist + ln / 2)
        endp = tip_r + d * (dist + ln)
        if endp.y > -0.003:
            continue
        q = d.to_track_quat("Z", "Y").to_euler()
        if dist < 0.025 and rnd.random() < 0.65:
            pts2.append(tuple(cen)); rots2.append(tuple(q)); scl2.append((1.0, 1.0, ln))
        else:
            pts.append(tuple(cen)); rots.append(tuple(q)); scl.append((1.0, 1.0, ln))
    sp1 = kit.scatter(pr, pts, rots, scl, name=name + "_sparks")
    sp2 = kit.scatter(pr2, pts2, rots2, scl2, name=name + "_sparks2")
    lamp = kit.point(tuple(tip_r + Vector((0, -0.012, 0.004))), energy=float(A("fclamp", "15")), color=(1.0, 0.62, 0.3),
                     radius=0.01)
    adopt(root, [sp1, sp2, lamp])
    return root, tip_r


# ---------------------------------------------------------------- retirees
STYLES = [
    dict(name="Gus", h=1.04, w=0.92, belly=0.9, cardigan="9C7E55", skin="D19A78", hat="flatcap",
         hatcol="5C4A39", hair="ECE8E0", glasses=True, mustache=True, shirt="E9E4D8", num="9"),
    dict(name="Lulu", h=0.94, w=1.12, belly=1.25, cardigan="8A3440", skin="E0AE8E", hat="curls",
         hatcol="DCD7DE", hair="DCD7DE", glasses=True, mustache=False, shirt="F0E9DC", num="10"),
    dict(name="Marcel", h=1.0, w=1.04, belly=1.12, cardigan="3F6A52", skin="C48A69", hat="beret",
         hatcol="2B3242", hair="ECE8E0", glasses=False, mustache=True, shirt="DCE3E6", num="10"),
]


def retiree2(st, card_side=1, other="rest", card_tilt=0.0, mouth=False, lean=12.0, zc=0.3):
    """Retraite accoude a une palissade (bassin a z=0 local, regard vers -y). La palissade est hors du retraite :
    l'avant-bras 'rest' se pose a la hauteur zc (dessus de la lisse). Renvoie (racine, centre de la pancarte)."""
    root = empty("Retiree_" + st["name"])
    body = empty("RetBody_" + st["name"])
    body.parent = root
    body.rotation_euler = (rad(lean), 0, 0)
    Rl = Matrix.Rotation(rad(lean), 3, "X")
    Rinv = Rl.inverted()
    objs = []
    S, Wd, bel = st["h"], st["w"], st["belly"]
    sm = {k: surf(st["name"] + k, srgb(st[k]), rough=0.78, var=0.1, vscale=8.0, bump=0.15, bscale=120.0, bdist=0.002)
          for k in ("cardigan", "hatcol", "shirt")}
    skin = surf(st["name"] + "skin", srgb(st["skin"]), rough=0.55, var=0.05, vscale=6.0, sss=0.15)
    hair = surf(st["name"] + "hair", srgb(st["hair"]), rough=0.8, var=0.08, vscale=20.0)
    dark = surf(st["name"] + "dark", srgb("1E1C1B"), rough=0.3, var=0.0)
    mouthm = surf(st["name"] + "mouth", srgb("4A1A16"), rough=0.6, var=0.0)
    tz = 0.33 * S
    tor = (0.0, 0.0, tz, 0.235 * Wd, 0.17 * Wd, 0.34 * S)
    bly = (0.0, -0.035 * bel, tz - 0.12 * S, 0.215 * Wd, 0.155 * Wd * bel, 0.23 * S)
    for e in (tor, bly):
        objs.append(kit.sphere(loc=e[:3], r=1, scale=e[3:], material=sm["cardigan"], segments=32))

    def front_y(z):
        best = 0.0
        for (x0, y0, z0, a, b, c) in (tor, bly):
            q = 1 - ((z - z0) / c) ** 2
            if q > 0:
                best = min(best, y0 - b * math.sqrt(q))
        return best
    objs.append(kit.sphere(loc=(0, front_y(tz + 0.2 * S) + 0.012, tz + 0.2 * S), r=1, scale=(0.065, 0.02, 0.1 * S),
                           material=sm["shirt"], segments=16))
    sh_z = tz + 0.27 * S
    neck0 = tz + 0.3 * S
    objs += limb((0, 0, neck0), (0, 0, neck0 + 0.07), 0.05, skin, caps=False)
    objs.append(kit.torus(loc=(0, 0, neck0 + 0.005), r1=0.06, r2=0.022, material=sm["shirt"]))
    hz = neck0 + 0.17
    hr = 0.118
    objs.append(kit.sphere(loc=(0, 0, hz), r=1, scale=(hr, hr * 0.95, hr * 1.06), material=skin, segments=32))
    objs.append(kit.sphere(loc=(0, -hr * 0.95, hz - 0.005), r=1, scale=(0.024, 0.026, 0.03), material=skin, segments=16))
    for sx in (-1, 1):
        objs.append(kit.sphere(loc=(sx * hr, 0.0, hz), r=1, scale=(0.018, 0.026, 0.036), material=skin, segments=12))
        objs.append(kit.sphere(loc=(sx * 0.042, -hr * 0.9, hz + 0.024), r=0.011, material=dark, segments=10))
    if st["glasses"]:
        for sx in (-1, 1):
            objs.append(kit.torus(loc=(sx * 0.043, -hr * 0.93, hz + 0.024), r1=0.03, r2=0.0055, rot=(rad(90), 0, 0), material=dark))
        objs += limb((-0.014, -hr * 0.96, hz + 0.026), (0.014, -hr * 0.96, hz + 0.026), 0.004, dark, caps=False)
    if mouth:
        objs.append(kit.sphere(loc=(0, -hr * 0.86, hz - 0.05), r=1, scale=(0.036, 0.03, 0.03), material=mouthm, segments=16))
    if st["mustache"]:
        objs.append(kit.sphere(loc=(0, -hr * 0.95, hz - 0.03 + (0.0 if not mouth else 0.006)), r=1,
                               scale=(0.05, 0.02, 0.016), material=hair, segments=16))
    for k in range(5):
        a = rad(200 + k * 35)
        objs.append(kit.sphere(loc=(math.cos(a) * hr * 0.88, math.sin(a) * hr * 0.6 + 0.03, hz - 0.03), r=0.04, material=hair, segments=14))
    hat = st["hat"]
    if hat == "flatcap":
        o = kit.sphere(loc=(0, -0.01, hz + hr * 0.78), r=1, scale=(hr * 1.06, hr * 1.18, 0.045), material=sm["hatcol"], segments=24)
        o.rotation_euler = (rad(-8), 0, 0)
        objs.append(o)
        o = kit.cylinder(loc=(0, -hr * 0.95, hz + hr * 0.62), r=0.085, depth=0.014, material=sm["hatcol"], verts=24)
        o.scale = (1.0, 0.65, 1.0)
        o.rotation_euler = (rad(-14), 0, 0)
        objs.append(o)
    elif hat == "beret":
        o = kit.sphere(loc=(0.015, 0.0, hz + hr * 0.82), r=1, scale=(hr * 1.2, hr * 1.2, 0.042), material=sm["hatcol"], segments=24)
        o.rotation_euler = (0, rad(10), 0)
        objs.append(o)
        objs.append(kit.sphere(loc=(0.02, 0.0, hz + hr * 0.82 + 0.045), r=0.012, material=sm["hatcol"], segments=10))
    elif hat == "curls":
        rnd = random.Random(9)
        for k in range(26):
            v = rand_unit(rnd, 0.9)
            if v.y < -0.35:
                continue
            p = Vector((0, 0, hz + 0.01)) + Vector((v.x * hr, v.y * hr * 0.98, v.z * hr * 1.04)) * 1.03
            objs.append(kit.sphere(loc=tuple(p), r=0.042, material=hair, segments=12))
    # bras de la pancarte
    s = card_side
    sh = Vector((s * 0.215 * Wd, 0.0, sh_z))
    el = Vector((s * 0.36 * Wd, -0.06, sh_z + 0.17 * S))
    hd = Vector((s * 0.31 * Wd, -0.1, sh_z + 0.4 * S))
    objs += limb(sh, el, 0.058, sm["cardigan"])
    objs += limb(el, hd, 0.05, sm["cardigan"], r2=0.045)
    objs.append(kit.sphere(loc=hd + Vector((0, 0, 0.02)), r=0.047, material=skin, segments=16))
    Rc = Matrix.Rotation(rad(card_tilt), 3, "Y")
    st_top = hd + Rc @ Vector((0, -0.005, 0.12))
    objs += limb(hd - Rc @ Vector((0, 0, 0.04)), st_top, 0.011, M["stick"], caps=False)
    cc = st_top + Rc @ Vector((0, -0.01, 0.19))
    card = kit.cube(loc=tuple(cc), size=(0.52, 0.02, 0.42), material=M["card"], bevel=0.008)
    card.rotation_euler = (0, rad(card_tilt), 0)
    objs.append(card)
    num = text_obj(st["name"] + "_num", st["num"], 0.38, M["ink"], loc=tuple(cc + Rc @ Vector((0, -0.0115, -0.008))),
                   rot=(rad(90), rad(card_tilt), 0), offset=0.012)
    objs.append(num)
    # autre bras
    sh2 = Vector((-s * 0.215 * Wd, 0.0, sh_z))
    if other == "rest":
        el2 = Rinv @ Vector((-s * 0.27 * Wd, -0.16, zc + 0.03))
        hd2 = Rinv @ Vector((-s * 0.1, -0.42, zc + 0.05))
    elif other == "ear":
        el2 = Vector((-s * 0.42 * Wd, -0.02, sh_z + 0.06))
        hd2 = Vector((-s * (hr + 0.035), -0.01, hz + 0.0))
    else:  # mouth
        el2 = Vector((-s * 0.3 * Wd, -0.2, sh_z - 0.1))
        hd2 = Vector((-s * 0.065, -hr - 0.03, hz - 0.045))
    objs += limb(sh2, el2, 0.058, sm["cardigan"])
    objs += limb(el2, hd2, 0.05, sm["cardigan"], r2=0.045)
    objs.append(kit.sphere(loc=hd2, r=0.047, material=skin, segments=16))
    adopt(body, objs)
    return root, Rl @ cc


# ---------------------------------------------------------------- LED sign
FONT5x7 = {
    "1": ["..#..", ".##..", "#.#..", "..#..", "..#..", "..#..", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "d": ["....#", "....#", ".##.#", "#..##", "#...#", "#...#", ".####"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "v": ["..###..", "..###..", "..###..", "#######", ".#####.", "..###..", "...#..."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def led_sign2(name, text="109 dB v", pitch=0.063, pole_h=5.0, green="v"):
    """Panneau municipal a LED (face vers -y local), sans etiquette. La fleche vers le bas est verte."""
    root = empty(name)
    gw = [len(FONT5x7.get(ch, FONT5x7[" "])[0]) for ch in text]
    starts = []
    acc = 0
    for w_ in gw:
        starts.append(acc)
        acc += w_ + 1
    cols = acc - 1 + 4
    rows = 7 + 4
    W, H = cols * pitch, rows * pitch
    zc = pole_h + H / 2 + 0.1
    mb = MB()
    mb.box((0, 0, zc), (W + 0.2, 0.3, H + 0.2), 0)
    mb.box((0, -0.152, zc), (W, 0.02, H), 1)
    mb.box((0, 0.12, pole_h / 2 + 0.1), (0.16, 0.16, pole_h + 0.2), 0)
    mb.box((0, 0.12, pole_h + 0.02), (W * 0.4, 0.2, 0.12), 0)
    cab = mb.build(name + "_cab", [M["sign_box"], M["sign_face"]], bevel=0.015)
    on, off, gr = [], [], []
    for ci in range(cols):
        for ri in range(rows):
            x = -W / 2 + (ci + 0.5) * pitch
            z = zc - H / 2 + (ri + 0.5) * pitch
            lit = False
            isg = False
            cc = ci - 2
            rr = rows - 3 - ri
            if 0 <= cc and 0 <= rr < 7:
                for k, (st0, w_) in enumerate(zip(starts, gw)):
                    if st0 <= cc < st0 + w_:
                        g = FONT5x7.get(text[k], FONT5x7[" "])
                        lit = g[rr][cc - st0] == "#"
                        isg = text[k] in green
            if lit:
                (gr if isg else on).append((x, -0.165, z))
            else:
                off.append((x, -0.165, z))
    protos = []
    for nm, rr_, mt in (("on", 0.4, M["led_on"]), ("g", 0.4, M["led_green"]), ("off", 0.3, M["led_off"])):
        bpy.ops.mesh.primitive_cylinder_add(radius=pitch * rr_, depth=0.02, vertices=12, location=(0, 0, 0), rotation=(rad(90), 0, 0))
        p = bpy.context.object
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        p.data.materials.append(mt)
        protos.append(p)
    objs = [cab, kit.scatter(protos[0], on, name=name + "_on"), kit.scatter(protos[2], off, name=name + "_off")]
    if gr:
        objs.append(kit.scatter(protos[1], gr, name=name + "_green"))
    adopt(root, objs)
    return root, (0.0, -0.3, zc), W, H


# ---------------------------------------------------------------- hoardings
def hoarding_back(name, p0, dv, length, cam_xy, h=2.0, pw=1.25, th=0.025, seed=1, gaps=(), green_frac=0.4):
    """Palissade vue de dos (cote chantier, vers la camera) : contreplaque, lisses, poteaux, jambes de force lestees.
    Renvoie (objet, direction, normale vers la camera, hauteur du dessus de la lisse)."""
    rnd = random.Random(seed)
    p0 = Vector((p0[0], p0[1], 0.0))
    dv = Vector((dv[0], dv[1], 0.0)).normalized()
    ns = Vector((dv.y, -dv.x, 0.0))
    if ns.dot(Vector((cam_xy[0], cam_xy[1], 0.0)) - p0) < 0:
        ns = -ns
    yaw = math.atan2(dv.y, dv.x)
    Rz = Matrix.Rotation(yaw, 3, "Z")
    ly = Rz @ Vector((0, 1, 0))
    back_is_ym = ly.dot(ns) < 0
    mb = MB()
    PLY, GRN, EDGE, TIM, CON, GRN2 = range(6)
    n = int(math.ceil(length / pw))
    z0 = 0.04
    def in_gap(u0, u1):
        return any(u1 > g0 and u0 < g1 for (g0, g1) in gaps)
    for i in range(n):
        u = (i + 0.5) * pw
        if in_gap(i * pw, (i + 1) * pw):
            continue
        c = p0 + dv * u + Vector((0, 0, z0 + h / 2 + rnd.uniform(-0.015, 0.015)))
        R = Matrix.Rotation(yaw + rad(rnd.uniform(-0.35, 0.35)), 3, "Z") @ Matrix.Rotation(rad(rnd.uniform(-0.5, 0.5)), 3, "X")
        bk = GRN2 if rnd.random() < green_frac else PLY
        fy_m, fy_p = (bk, GRN) if back_is_ym else (GRN, bk)
        mb.box(c, (pw - 0.012, th, h), [EDGE, EDGE, fy_m, EDGE, fy_p, EDGE], rot=R)
    zt = z0 + h
    # lisse haute (le dessus ou s'accoudent les retraites) + lisses et poteaux cote chantier
    segs = []
    cur = 0.0
    for (g0, g1) in sorted(gaps):
        segs.append((cur, math.floor(g0 / pw) * pw))
        cur = math.ceil(g1 / pw) * pw
    segs.append((cur, n * pw))
    for (s0, s1) in segs:
        if s1 - s0 < 0.1:
            continue
        mb.beam(p0 + dv * s0 + Vector((0, 0, zt + 0.025)), p0 + dv * s1 + Vector((0, 0, zt + 0.025)), 0.13, 0.05, GRN)
        for z in (0.42, 1.62):
            off = ns * (th / 2 + 0.03)
            mb.beam(p0 + dv * s0 + off + Vector((0, 0, z)), p0 + dv * s1 + off + Vector((0, 0, z)), 0.06, 0.12, TIM)
        for e in (s0, s1):
            b = p0 + dv * e + ns * 0.02
            mb.box(b + Vector((0, 0, (zt + 0.25) / 2)), (0.16, 0.16, zt + 0.25), GRN, rot=Rz)
    for i in range(0, n + 1, 2):
        if in_gap(i * pw - 0.01, i * pw + 0.01):
            continue
        b = p0 + dv * (i * pw) + ns * (th / 2 + 0.06 + 0.05)
        mb.box(b + Vector((0, 0, (zt + 0.05) / 2)), (0.1, 0.1, zt + 0.05), TIM, rot=Rz)
        if i % 4 == 0:
            ft = b + ns * 1.35
            mb.beam(b + Vector((0, 0, 1.45)), ft + Vector((0, 0, 0.18)), 0.08, 0.08, TIM)
            mb.box(ft + Vector((0, 0, 0.14)), (0.55, 0.4, 0.28), CON, rot=Matrix.Rotation(yaw + rad(rnd.uniform(-8, 8)), 3, "Z"))
    ob = mb.build(name, [M["ply_back"], M["fir"], M["timber"], M["timber"], M["concrete"], M["fir_back"]], bevel=0.004)
    return ob, dv, ns, zt + 0.05


# ---------------------------------------------------------------- site props (fond)
def unfinished_building(name, loc, yaw, nx=4, ny=3, floors=6, bay=6.0, fh=3.4, scaffold=True, net=True, seed=1):
    rnd = random.Random(seed)
    mb = MB()
    CO, RB, SC, PL, NT = range(5)
    W, D = nx * bay, ny * bay
    for f in range(floors):
        z = f * fh
        if f > 0:
            mb.box((W / 2, D / 2, z - 0.15), (W + 0.6, D + 0.6, 0.3), CO)
        for i in range(nx + 1):
            for j in range(ny + 1):
                mb.box((i * bay, j * bay, z + fh / 2 - 0.15), (0.45, 0.45, fh - 0.3), CO)
    zt = floors * fh
    mb.box((W / 2, D / 2, zt - 0.15), (W + 0.6, D + 0.6, 0.3), CO)
    for i in range(nx + 1):
        for j in range(ny + 1):
            hcol = rnd.uniform(0.4, 2.2)
            mb.box((i * bay, j * bay, zt + hcol / 2), (0.45, 0.45, hcol), CO)
    for f in range(min(2, floors)):
        mb.box((W / 2, -0.05, f * fh + fh / 2), (W, 0.25, fh - 0.3), CO)
    if scaffold:
        ys = -1.3
        nb = int(W / 2.5)
        for i in range(nb + 1):
            x = i * 2.5
            for yy in (ys, ys - 1.0):
                mb.strut((x, yy, 0), (x, yy, zt + 1.2), 0.05, SC)
        nl = int((zt + 1.0) / 2.0)
        for l in range(nl + 1):
            z = l * 2.0
            for yy in (ys, ys - 1.0):
                mb.strut((0, yy, z), (W, yy, z), 0.045, SC)
            if l > 0:
                mb.box((W / 2, ys - 0.5, z + 0.03), (W, 0.95, 0.05), PL)
        if net:
            k = rnd.randint(0, max(0, nb - 4))
            mb.box(((k + 2) * 2.5, ys - 1.06, zt * 0.55), (5.0 + rnd.uniform(0, 5), 0.02, zt * 0.7), NT)
    ob = mb.build(name, [M["concrete"], M["rebar"], M["galva"], M["wood"], M["net"]])
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def machine_excavator(name, loc, yaw, paint, slew=0.5, lift=0.0):
    mb = MB()
    P, D, G, T, MT = range(5)
    for sy in (-1.2, 1.2):
        mb.box((0, sy, 0.48), (3.6, 0.65, 0.76), T)
        mb.cyl((-1.8, sy, 0.48), (0, 1, 0), 0.38, 0.65, T, 18)
        mb.cyl((1.8, sy, 0.48), (0, 1, 0), 0.38, 0.65, T, 18)
    mb.box((0, 0, 0.82), (2.6, 1.8, 0.5), D)
    mb.cyl((0, 0, 1.15), (0, 0, 1), 0.9, 0.2, D, 24)
    Rz = Matrix.Rotation(slew, 3, "Z")

    def B(c, s, mi):
        mb.box(Rz @ Vector(c), s, mi, rot=Rz)

    def BM(a, b, w, h, mi):
        mb.beam(Rz @ Vector(a), Rz @ Vector(b), w, h, mi)
    B((-0.3, 0, 1.78), (3.2, 2.4, 1.1), P)
    B((-1.85, 0, 1.75), (0.55, 2.4, 1.0), D)
    B((0.85, 0.62, 2.95), (1.15, 0.95, 1.5), P)
    B((1.43, 0.62, 3.0), (0.03, 0.8, 1.15), G)
    a = (1.0, -0.15, 2.1)
    e = (4.2, -0.15, 5.4 + lift)
    t = (6.1, -0.15, 1.7 + lift * 0.6)
    BM(a, e, 0.55, 0.8, P)
    BM(e, t, 0.42, 0.55, P)
    B((t[0] + 0.25, t[1], t[2] - 0.45), (0.95, 1.0, 0.85), D)
    ob = mb.build(name, [paint, M["mach_d"], M["glass"], M["tire"], M["chrome"]], bevel=0.035, segs=2)
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def site_toilet(name, mat):
    mb = MB()
    mb.box((0, 0, 1.15), (1.15, 1.15, 2.3), 0)
    mb.box((0, 0, 2.36), (1.3, 1.3, 0.12), 1)
    mb.box((0, -0.59, 1.05), (0.85, 0.03, 1.9), 0)
    mb.box((0.3, -0.62, 1.1), (0.06, 0.04, 0.2), 1)
    return mb.build(name, [mat, M["white"]], bevel=0.04)


# ================================================================ LAYOUT
make_materials()

# ------- camera : au ras du sol, 16 mm, inclinee de +20 deg
CAM_Z = float(A("cz", "0.5"))
PITCH = float(A("pitch", "20"))
LENS = float(A("lens", "16"))
cam = kit.camera((0.0, 0.0, CAM_Z), (0.0, 10.0, CAM_Z), lens=LENS)
cam.rotation_euler = (rad(90.0 + PITCH), 0.0, 0.0)
cam.data.sensor_width = 36.0
cam.data.sensor_fit = "HORIZONTAL"
bpy.context.view_layer.update()
CAM = Vector((0.0, 0.0, CAM_Z))
FPX = LENS / 36.0 * 1920.0


def ray(px, py):
    d = Vector(((px - 960.0) / FPX, (540.0 - py) / FPX, -1.0))
    return (cam.matrix_world.to_3x3() @ d).normalized()


def proj(p):
    v = world_to_camera_view(SCN, cam, Vector(p))
    return "(%d, %d, d=%.1f)" % (round(v.x * 1920), round((1 - v.y) * 1080), v.z)


def azim(px):
    return math.atan((px - 960.0) * math.cos(rad(PITCH)) / FPX)


def gpos(px, dist, z=0.0):
    a = azim(px)
    return Vector((math.sin(a) * dist, math.cos(a) * dist, z))


def yaw_face(p, target=None):
    """Lacet qui tourne le -y local d'un objet en p vers la camera (ou vers target)."""
    t = CAM if target is None else Vector(target)
    d = Vector((t.x - p[0], t.y - p[1]))
    return math.atan2(d.x, -d.y)


# ------- sol
site = kit.plane(loc=(0, 0, 0), size=1.0, material=M["dirt"], name="SiteGround")
site.scale = (4000, 4000, 1)

# ------- le petard et le pied de grue heros
FC_PX = (float(A("fcx", "1300")), float(A("fcy", "780")))
FC_D = float(A("fcd", "1.45"))
FC_L, FC_R = float(A("fcl", "0.15")), 0.0165
F = CAM + ray(*FC_PX) * FC_D
FACE_ANG = rad(float(A("face", "10")))
u_cam = Vector((CAM.x - F.x, CAM.y - F.y, 0.0)).normalized()
nf = Matrix.Rotation(FACE_ANG, 3, "Z") @ u_cam
PSI = math.atan2(nf.y, nf.x) + math.pi / 2
CH = 0.2
MW = float(A("mw", "1.8"))
Rm = Matrix.Rotation(PSI, 3, "Z")
Cc = F - nf * (FC_R + 0.0011 + CH / 2)
Cc.z = 0.0
MAST_C = Cc + Rm @ Vector((MW / 2, MW / 2, 0.0))
Zb = F.z - float(A("fcz0", "0.31"))
SH = 3.0
NSEC = int(A("nsec", "15"))
sec = hero_section("HeroMast", w=MW, SH=SH, CH=CH)
arr = sec.modifiers.new("Array", "ARRAY")
arr.count = NSEC
arr.use_relative_offset = False
arr.use_constant_offset = True
arr.constant_offset_displace = (0.0, 0.0, SH)
sec.location = (MAST_C.x, MAST_C.y, Zb)
sec.rotation_euler = (0, 0, PSI)
hb = hero_base("HeroBase", MW, CH, Zb)
hb.location = (MAST_C.x, MAST_C.y, 0.0)
hb.rotation_euler = (0, 0, PSI)
foot = kit.cube(loc=(MAST_C.x, MAST_C.y, (Zb - 0.05 - 0.6) / 2), size=(4.4, 4.4, Zb - 0.05 + 0.6), rot=(0, 0, PSI),
                material=M["footing"], bevel=0.04, name="HeroFooting")
TOP_Z = Zb + NSEC * SH
JIB_YAW = rad(float(A("jibyaw", "65")))
htop = crane_mesh("HeroTop", M["crane_y"], mast_h=0.0, jib=float(A("jib", "70")), cjib=18.0, w=MW, base=False,
                  hook_frac=0.78, hook_drop=float(A("hookdrop", "22")), thick=float(A("topthick", "1.7")), mast=False)
htop.location = (MAST_C.x, MAST_C.y, TOP_Z)
htop.rotation_euler = (0, 0, JIB_YAW)
if A("herotop", "0") != "1":
    kit.hide(htop)

# petard scotche sur la face avant de la membrure proche
fc_root, fc_tip = firecracker2("Firecracker", L=FC_L, r=FC_R, tilt=float(A("fctilt", "7")))
fc_root.location = (F.x + nf.x * -(FC_R + 0.0011), F.y + nf.y * -(FC_R + 0.0011), F.z)
fc_root.rotation_euler = (0, 0, math.atan2(nf.x, -nf.y))
bpy.context.view_layer.update()
fc_world = fc_root.matrix_world @ fc_tip
face_pt = Vector(fc_root.location)
# point faible qui rougeoie, derriere le petard
up = Vector((0, 0, 1))
decal("WeakSpot", M["glow"], face_pt + Vector((0, 0, 0.005)), nf, up, float(A("glw", "0.3")), float(A("glh", "0.4")), off=0.0006)
kit.point(tuple(face_pt + nf * 0.05 + Vector((0, 0, -0.03))), energy=float(A("glamp", "0.35")), color=(1.0, 0.25, 0.06), radius=0.03)
# coulures de rouille sous les ecrous et le long de la membrure (faces visibles de la membrure proche)
tx = Vector((-nf.y, nf.x, 0.0))
side_n = -tx
rnd_d = random.Random(5)
for (n_, t_) in ((nf, tx), (side_n, nf)):
    base_c = Cc + n_ * (CH / 2)
    for s in (-0.06, 0.06):
        for zz in (0.065, 0.16):
            p = Cc + n_ * ((CH + 0.05) / 2) + t_ * s + Vector((0, 0, Zb + zz - 0.06))
            decal("Drip", M["drip"], p, n_, up, 0.03, 0.11 + rnd_d.uniform(0, 0.06), off=0.0015)
    for k in range(3):
        s = rnd_d.uniform(-0.07, 0.07)
        zt_ = Zb + rnd_d.uniform(1.0, 2.6)
        hgt = rnd_d.uniform(0.5, 1.2)
        decal("RustLong", M["drip_long"], base_c + t_ * s + Vector((0, 0, zt_ - hgt / 2)), n_, up, 0.025, hgt, off=0.0012)

# paquet de petards entame, pose sur la semelle (echelle)
if A("pack", "0") == "1":
    pk = Cc + tx * -0.45 - nf * 0.05
    box_m = surf("PackRed", srgb("C21E1E"), rough=0.7, var=0.05, vscale=40.0)
    pack = kit.cube(loc=(pk.x, pk.y, Zb - 0.05 + 0.017), size=(0.11, 0.07, 0.034), rot=(0, 0, PSI + 0.5), material=box_m, bevel=0.002)
    lid = kit.cube(loc=(pk.x + 0.02, pk.y - 0.05, Zb - 0.05 + 0.04), size=(0.11, 0.005, 0.06), rot=(rad(-35), 0, PSI + 0.5),
                   material=M["fc_band"], bevel=0.001)
    for k in range(2):
        q = pk + Vector((0.07 + k * 0.035, -0.06 - k * 0.02, 0))
        o = kit.cylinder(loc=(q.x, q.y, Zb - 0.05 + 0.011), r=0.011, depth=0.1, rot=(rad(90), 0, PSI + 0.3 + k * 0.4),
                         material=M["fc_red"], verts=24)

# ------- palissade (vue de dos) qui fuit du bas-gauche vers le centre ; rue et jury derriere
HD_A = rad(float(A("hda", "55")))
HD_P0 = gpos(float(A("hdpx", "40")), float(A("hdd", "6.0")))
HD_DV = Vector((math.sin(HD_A), math.cos(HD_A), 0.0))
GAP = (float(A("gap0", "4.2")), float(A("gap1", "16.0")))
hoard, hdv, hns, HTOP = hoarding_back("HoardNear", HD_P0, HD_DV, float(A("hdlen", "60")), (CAM.x, CAM.y), h=2.0, gaps=[GAP])
street = kit.plane(loc=(0, 0, 0.012), size=1.0, material=M["asphalt"], name="Street")
st_c = HD_P0 + hdv * 30.0 - hns * 6.5
street.location = (st_c.x, st_c.y, 0.012)
street.scale = (120.0, 11.0, 1.0)
street.rotation_euler = (0, 0, math.atan2(hdv.y, hdv.x))

# retraites accoudes cote rue, de plus en plus loin
RET_T = [float(v) for v in A("rett", "0.5,1.9,3.3").split(",")]
RET_OTHER = ["ear", "mouth", "rest"]
RET_TILT = [8.0, -7.0, 6.0]
RET_SIDE = [1, 1, -1]
cards = []
for i, (st, t) in enumerate(zip(STYLES, RET_T)):
    p = HD_P0 + hdv * t - hns * 0.34
    zc_local = 0.3
    root, cc = retiree2(st, card_side=RET_SIDE[i], other=RET_OTHER[i], card_tilt=RET_TILT[i], mouth=(i == 1),
                        zc=zc_local)
    root.location = (p.x, p.y, HTOP - zc_local - 0.03)
    root.rotation_euler = (0, 0, yaw_face(p) + rad([10, 4, -6][i]))
    cards.append((root, cc))

# projecteur de chantier doux sur le jury (cote camera, a droite) pour garder les visages lisibles a contre-jour
JURY_SPOT = float(A("jspot", "700"))
if JURY_SPOT > 0:
    jt = HD_P0 + hdv * (sum(RET_T) / len(RET_T)) - hns * 0.4 + Vector((0, 0, HTOP + 0.45))
    jl = CAM + Vector((float(A("jsx", "1.2")), float(A("jsy", "-0.8")), float(A("jsz", "2.6"))))
    ld = bpy.data.lights.new("JurySpot", "SPOT")
    ld.energy = JURY_SPOT
    ld.color = (1.0, float(A("jsg", "0.82")), float(A("jsb", "0.66")))
    ld.spot_size = rad(float(A("jsang", "46")))
    ld.spot_blend = 0.7
    ld.shadow_soft_size = 0.4
    ld.specular_factor = 0.4
    jo = link(bpy.data.objects.new("JurySpot", ld))
    jo.location = jl
    jo.rotation_euler = (jt - jl).to_track_quat("-Z", "Y").to_euler()

def ear_sign(name, center, normal, d=0.42):
    root = empty(name, tuple(center))
    n = Vector(normal).normalized()
    root.rotation_euler = (0, 0, math.atan2(n.x, -n.y))
    objs = []
    objs.append(kit.cylinder(loc=(0, 0.0, 0), r=d / 2, depth=0.012, rot=(rad(90), 0, 0), material=M["sign_blue"], verts=48))
    objs.append(kit.torus(loc=(0, -0.008, 0), r1=d / 2 - 0.012, r2=0.006, rot=(rad(90), 0, 0), material=M["sign_white"]))
    objs.append(kit.cylinder(loc=(0, -0.008, -0.02), r=d * 0.16, depth=0.004, rot=(rad(90), 0, 0), material=M["sign_white"], verts=32))
    for sx in (-1, 1):
        cup = kit.cylinder(loc=(sx * d * 0.2, -0.009, -0.03), r=d * 0.085, depth=0.004, rot=(rad(90), 0, 0), material=M["sign_white"], verts=24)
        cup.scale = (1.0, 1.45, 1.0)
        objs.append(cup)
    band = kit.torus(loc=(0, -0.009, -0.01), r1=d * 0.2, r2=d * 0.022, rot=(rad(90), 0, 0), material=M["sign_white"])
    band.scale = (1.0, 1.15, 1.0)
    objs.append(band)
    cutter = kit.cube(loc=(0, -0.009, -0.075), size=(d * 0.5, 0.03, d * 0.22), material=M["sign_blue"])
    objs.append(cutter)
    adopt(root, objs)
    return root


for k, t_ in enumerate([float(v) for v in A("eart", "2.6").split(",")]):
    ep = HD_P0 + hdv * t_ + hns * 0.02 + Vector((0, 0, 1.25))
    ear_sign(f"EarSign{k}", ep, hns)

# vieilles affiches dechirees (sans texte) collees sur les panneaux sombres pres de la camera
if A("posters", "1") == "1":
    POSTERS = [  # (u le long de la palissade, z, largeur, hauteur, fond, encre, dechirure, graine)
        (0.72, 1.08, 0.62, 0.86, "2C509C", "E2C98A", 1.25, 0.0),
        (1.50, 1.06, 0.70, 0.92, "A33C2A", "E8D2A0", 1.45, 3.1),
        (1.98, 0.86, 0.48, 0.66, "D2B252", "26365A", 1.15, 7.7),
    ]
    for k, (u_, z_, w_, h_, bg_, ink_, tear_, sd_) in enumerate(POSTERS):
        pm = poster_mat(f"Poster{k}", srgb(bg_), srgb(ink_), tear_, sd_)
        pc = HD_P0 + hdv * u_ + hns * (0.0125 + 0.007 + 0.002 * k) + Vector((0, 0, z_))
        decal(f"Poster{k}", pm, pc, hns, (0, 0, 1), w_, h_, off=0.0)
        if DEBUG:
            print("FRAME poster", k, proj(pc))

# panneau municipal (109 dB en baisse) dans la rue, derriere le jury
SG = HD_P0 + hdv * float(A("sgt", "-1.3")) - hns * float(A("sgo", "6.5"))
sign_root, sign_face, sW, sH = led_sign2("NoiseSign", pitch=float(A("pitch_led", "0.06")), pole_h=float(A("sgh", "5.5")))
sign_root.location = (SG.x, SG.y, 0)
sign_root.rotation_euler = (0, 0, yaw_face(SG))

# panneau de chantier delave, appuye contre la palissade
if A("panel", "1") == "1":
    PT = float(A("pnt", "0.9"))
    pp = HD_P0 + hdv * PT + hns * 0.32
    proot = empty("Panel", (pp.x, pp.y, 0.0))
    pw_, ph_ = 1.5, 1.0
    yawp = math.atan2(hdv.y, hdv.x) + rad(float(A("pnyaw", "8")))
    proot.rotation_euler = (0, 0, yawp)
    lean_m = Matrix.Rotation(rad(-11), 3, "X")
    pobjs = []
    board = kit.cube(loc=(0, 0.0, ph_ / 2 + 0.02), size=(pw_, 0.025, ph_), material=M["panel_back"], bevel=0.006)
    pobjs.append(board)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -0.0135, ph_ / 2 + 0.02), rotation=(rad(90), 0, 0))
    face = bpy.context.object
    face.scale = (pw_ - 0.04, ph_ - 0.04, 1)
    face.data.materials.append(M["panel"])
    pobjs.append(face)
    pobjs.append(text_obj("PanelT1", "COMPLETION:", 0.1, M["panel_txt"], loc=(0, -0.016, ph_ * 0.78), rot=(rad(90), 0, 0),
                          offset=0.004, spacing=1.1))
    pobjs.append(text_obj("PanelT2", "SPRING 1996", 0.17, M["panel_txt"], loc=(0, -0.016, ph_ * 0.58), rot=(rad(90), 0, 0),
                          offset=0.007, spacing=1.08))
    holder = empty("PanelLean")
    holder.parent = proot
    holder.rotation_euler = (rad(-11), 0, rad(2.5))
    adopt(holder, pobjs)

# ------- la grue d'en face, deja touchee : elle bascule, fleche pliee, poussiere doree
FALL_PX = float(A("fpx", "1100"))
FALL_D = float(A("fd", "80"))
Q = gpos(FALL_PX, FALL_D)
fall_root = empty("FallRoot", (Q.x, Q.y, 0.0))
TILT = rad(float(A("tilt", "-28")))
TDIR = rad(float(A("tdir", "0")))
fall_root.rotation_euler = (0.0, TILT, TDIR)
fc_mast = float(A("fmast", "46"))
fallc = crane_mesh("FallCrane", M["fall"], mast_h=fc_mast, jib=float(A("fjib", "24")), cjib=14.0, w=2.0, base=False,
                   hook_frac=0.6, hook_drop=6.0, thick=float(A("fthick", "2.2")))
fallc.parent = fall_root
fallc.rotation_euler = (0, 0, rad(float(A("fyaw", "180"))))
mbk = MB()
jz_f = fc_mast + 1.4
bend = rad(float(A("bend", "62")))
a_b = Vector((1.4 + float(A("fjib", "24")), 0.0, jz_f))
dir_b = Vector((math.cos(bend), 0.25, -math.sin(bend))).normalized()
lattice_beam(mbk, a_b, a_b + dir_b * float(A("fjib2", "22")), 0.6, 1.4, 0.12 * 2.2 * 0.75, 0.045 * 2.2, 0,
             up=(0, 0, 1))
broken = mbk.build("FallJibBroken", [M["fall"]])
broken.parent = fallc
kit.cube(loc=(Q.x, Q.y, 0.4), size=(5.5, 5.5, 1.2), rot=(rad(6), rad(-9), rad(20)), material=M["concrete"], name="CrackedFoot")


def dust_cloud(E, s=1.0, seed=3):
    rnd = random.Random(seed)
    E = Vector(E)
    dust_p = [puff_proto(f"DustP{i}", M["dust"], i + 11, 3, 0.45) for i in range(3)]
    low_p = [puff_proto(f"DustL{i}", M["dust_low"], i + 21, 3, 0.4) for i in range(2)]
    objs = []
    # bourrelet au sol
    pts, rots, scl = [], [], []
    for i in range(int(A("nring", "90"))):
        a = rnd.uniform(0, 6.283)
        rr = rnd.uniform(4, 24) * s
        pts.append((E.x + math.cos(a) * rr, E.y + math.sin(a) * rr * 0.8, E.z + rnd.uniform(0.5, 4.0) * s))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(3.0, 6.0) * s
        scl.append((sz * 1.25, sz * 1.25, sz * 0.7))
    objs += scatter_multi(low_p, pts, rots, scl, "DustRing")
    # nuage qui monte, decale vers la chute
    pts, rots, scl = [], [], []
    for i in range(int(A("ncloud", "70"))):
        z = rnd.uniform(2, 24) * s
        rr = (12 - 0.25 * z / s) * s * rnd.random() ** 0.6
        a = rnd.uniform(0, 6.283)
        pts.append((E.x + math.cos(a) * rr + 0.35 * z, E.y + math.sin(a) * rr * 0.8, E.z + z))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(3.0, 6.0) * s * (1.0 - 0.3 * z / (24 * s))
        scl.append((sz, sz, sz))
    objs += scatter_multi(dust_p, pts, rots, scl, "DustCloud")
    # debris en arcs avec trainees
    # (en mode tube, aucun prototype de bouffee : sinon il resterait visible a l'origine, autour de la camera)
    trail_p = [] if A("trailmode", "tube") == "tube" else [puff_proto(f"TrailP{i}", M["trail"], i + 31, 2, 0.3) for i in range(2)]
    conc = [kit.chunk(f"DebC{i}", M["concrete"], size=0.6, seed=i + 40) for i in range(2)]
    plate = kit.cube(size=(1.4, 0.9, 0.08), material=M["fall"])
    protos = conc + [plate]
    pts, rots, scl = [], [], []
    tp, tr_, ts = [], [], []
    fc0 = E + Vector((0, 0, 6.0 * s))
    for i in range(int(A("ntrail", "11"))):
        a = rnd.uniform(-1.0, 1.0)
        u = (Vector((1, 0, 0)) * a + Vector((0, -1, 0)) * rnd.uniform(-0.6, 0.4) + Vector((0, 0, rnd.uniform(0.5, 1.3)))).normalized()
        dist = rnd.uniform(18, 42) * s
        drop = rnd.uniform(0.25, 0.45) * dist

        def Pt(tau):
            return fc0 + u * (dist * tau) - Vector((0, 0, drop * tau * tau))
        head = Pt(1.0)
        if head.z < E.z + 6 * s:
            continue
        if A("trailmode", "tube") == "tube":
            NTT = int(A("ntt", "28"))
            TL = float(A("tlen", "0.55"))
            tpts, trad, tfad = [], [], []
            for k in range(NTT):
                f = k / (NTT - 1)
                q = Pt(1.0 - TL * f) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.12 * f * s
                tpts.append(q)
                trad.append((0.22 + float(A("trad", "1.8")) * f ** 0.8) * s)
                tfad.append(max(0.0, 1.0 - f) ** 1.4 * min(1.0, 0.35 + f / 0.08))
            objs.append(trail_tube(f"Trail{i}", tpts, trad, tfad, M["trail2"]))
            if DEBUG:
                print("TRAILDBG", i, [round(c, 1) for c in tpts[0]], [round(c, 1) for c in tpts[-1]], round(trad[-1], 2),
                      [round(c, 1) for c in objs[-1].dimensions])
            pts.append(tuple(head))
            rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
            sz = rnd.uniform(0.8, 1.6) * s
            scl.append((sz, sz, sz))
            continue
        NTP = int(A("ntp", "30"))
        for k in range(NTP):
            tau = 1.0 - 0.6 * (k / (NTP - 1)) ** 1.5
            j = 2.5 * (1.0 - tau) * s
            q = Pt(tau) + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25))) * j
            tp.append(tuple(q))
            tr_.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
            sz = (0.45 + 2.2 * (1.0 - tau)) * s
            ts.append((sz, sz, sz))
        pts.append(tuple(head))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(0.8, 1.6) * s
        scl.append((sz, sz, sz))
    objs += scatter_multi(trail_p, tp, tr_, ts, "Trails")
    objs += scatter_multi(protos, pts, rots, scl, "Debris")
    # petits debris dans l'arc
    pts, rots, scl = [], [], []
    for i in range(140):
        v = rand_unit(rnd, 0.8)
        dist = rnd.uniform(8, 38) * s
        p = fc0 + v * dist
        if p.z < E.z + 2:
            p.z = E.z + 2 + rnd.uniform(0, 5)
        pts.append(tuple(p))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(0.25, 0.8) * s
        scl.append((sz, sz, sz))
    objs += scatter_multi(protos, pts, rots, scl, "Bits")
    lamp = kit.point(tuple(E + Vector((2.0 * s, 0, 7.0 * s))), energy=float(A("dlamp", "4.2e5")), color=(1.0, 0.5, 0.18),
                     radius=7 * s)
    if A("dustshadow", "0") != "1":
        for o in objs:
            try:
                o.visible_shadow = False
            except Exception:
                pass
    objs.append(lamp)
    return objs


if A("dust", "1") == "1":
    dust_cloud(Q, s=float(A("ds", "1.0")))
# toilettes de chantier bleu cobalt qui decollent
toil = site_toilet("FlyingToilet", M["toilet"])
tpos = Q + Vector((float(A("toix", "-16")), -6.0, float(A("toiz", "30"))))
toil.location = tpos
toil.rotation_euler = (rad(35), rad(-25), rad(20))
toil.scale = (1.3, 1.3, 1.3)

# ------- bache bleu cobalt sur une pile, au plan moyen cote chantier
if A("tarp", "1") == "1":
    tp_ = gpos(float(A("tarpx", "800")), float(A("tarpd", "8.0")))
    tarp = kit.cube(loc=(tp_.x, tp_.y, 0.36), size=(1.8, 1.1, 0.72), rot=(0, 0, rad(25)), material=M["tarp"], bevel=0.16)
    kit.displace(tarp, strength=0.12, scale=0.6, subdiv=2)
    kit.cube(loc=(tp_.x, tp_.y, 0.06), size=(1.9, 1.2, 0.12), rot=(0, 0, rad(25)), material=M["wood"], bevel=0.01)

# ------- le reste du chantier en fond (silhouettes a contre-jour)
for i, (px, d, hgt, yr, mt, th) in enumerate([
        (120, 380, 60, 30, "crane_y", 3.0), (420, 620, 68, 160, "crane_o", 3.6), (600, 300, 55, -40, "crane_y", 2.6),
        (1000, 470, 66, -20, "crane_y", 3.2), (1180, 330, 58, 80, "crane_o", 2.8), (1480, 560, 72, 110, "crane_y", 3.6),
        (1720, 420, 60, 45, "crane_o", 3.0), (1880, 760, 74, 200, "crane_y", 4.0), (760, 860, 70, 70, "crane_y", 4.0),
        (1060, 190, 54, 140, "crane_y", 2.0), (1330, 230, 60, 60, "crane_o", 2.2), (280, 240, 52, 10, "crane_o", 2.0),
        (1640, 170, 50, 200, "crane_y", 1.9)]):
    cm = crane_mesh(f"Crane{i}", M[mt] if d < 250 else M["crane_far"], mast_h=hgt, jib=50.0, cjib=16.0, thick=th)
    p = gpos(px, d)
    cm.location = (p.x, p.y, 0)
    cm.rotation_euler = (0, 0, rad(yr))
for i, (px, d, yr, nx, ny, fl, net) in enumerate([
        (1150, 150, 12, 5, 3, 8, True), (1500, 210, -15, 4, 3, 10, True), (560, 190, 25, 4, 3, 6, False),
        (330, 330, 5, 5, 3, 11, True), (1800, 140, 30, 3, 3, 5, True)]):
    p = gpos(px, d)
    unfinished_building(f"Build{i}", (p.x, p.y, 0), rad(yr), nx=nx, ny=ny, floors=fl, seed=i + 2, net=net)
for i, (px, d, yr) in enumerate([(980, 70, 140), (1240, 95, 30), (650, 80, -30)]):
    p = gpos(px, d)
    machine_excavator(f"Exc{i}", (p.x, p.y, 0), rad(yr), M["mach_y"], slew=0.6, lift=0.5)

# gravillons et gravats au pied du mat (echelle)
conc = M["concrete"]
grav = [kit.chunk(f"Grav{i}", M["gravel"], size=0.02, seed=60 + i) for i in range(3)]
pts, rots, scl = kit.box_points(int(A("ngrav", "900")), center=(F.x - 0.6, F.y - 0.2, 0.01), extent=(2.0, 1.4, 0.0),
                                scale=(0.5, 1.8), seed=8)
scatter_multi(grav, pts, rots, scl, "Gravel")
rub = [kit.chunk(f"Rub{i}", conc, size=0.12, seed=70 + i) for i in range(3)]
pts, rots, scl = kit.box_points(160, center=(F.x - 3.0, F.y + 4.0, 0.02), extent=(4.0, 4.0, 0.0), scale=(0.4, 1.6), seed=9)
scatter_multi(rub, pts, rots, scl, "Rubble")

# ------- lumiere : soleil rasant derriere a gauche (5 deg, ~2800 K), ciel sombre et froid en haut
SUN_AZ = rad(float(A("sunaz", "-6")))
SUN_EL = rad(float(A("sunel", "5")))
sd = Vector((math.sin(SUN_AZ), math.cos(SUN_AZ), 0.0))
sun_dir = Vector((sd.x * math.cos(SUN_EL), sd.y * math.cos(SUN_EL), math.sin(SUN_EL)))
az_c = math.degrees(math.atan2(sd.x, sd.y))
msun = kit.sun(rot=(rad(90) - SUN_EL, 0, rad(180 - az_c)), energy=float(A("sun", "5.0")), color=(1.0, float(A("sung", "0.64")), float(A("sunb", "0.36"))), angle=1.0)
msun.data.specular_factor = float(A("sunspec", "0.7"))
sky_world(sun_dir, [(0.0, srgb(A("hz", "E8853A"))), (0.06, srgb("D46C40")), (0.14, srgb("A0585A")), (0.26, srgb("5C4A68")),
                    (0.42, srgb("34385A")), (0.75, srgb(A("zen", "1B2238")))],
          strength=float(A("sky", "1.0")), glow=(1.0, 0.62, 0.28), glow_amt=float(A("glowamt", "5.0")), glow_pow=float(A("glowpow", "60")),
          halo_amt=float(A("halo", "0.35")), halo_pow=float(A("halopow", "12")), clouds=float(A("clouds", "0.0")),
          amb=(kcol(srgb(A("ambtop", "5A6E9A")), float(A("amb", "1.5"))), kcol(srgb(A("ambhz", "C08060")), float(A("amb", "1.5"))),
               kcol(srgb(A("ambanti", "7A6474")), float(A("ambk", "1.9")))))
FILL = float(A("fill", "0.12"))
if FILL > 0:
    fd = Vector((-sd.x, -sd.y, 0))
    faz = math.degrees(math.atan2(fd.x, fd.y))
    fsun = kit.sun(rot=(rad(90 - 30), 0, rad(180 - faz)), energy=FILL, color=(0.6, 0.7, 1.0), angle=5.0)
    fsun.data.specular_factor = 0.0

# ------- camera : profondeur de champ sur le petard
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (fc_world - CAM).length
cam.data.dof.aperture_fstop = float(A("fstop", "2.8"))


# ------- post : brume de profondeur 40->400 m (passe Mist), bloom, vignette
def post2(bloom=0.5, threshold=3.0, vignette=0.28, mist=None):
    vl = bpy.context.view_layer
    g = bpy.data.node_groups.new("Comp2", "CompositorNodeTree")
    SCN.compositing_node_group = g
    vl.use_pass_mist = True
    vl.use_pass_z = True
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    last = rl.outputs["Image"]
    if mist:
        ms = SCN.world.mist_settings
        ms.start = mist["start"]
        ms.depth = mist["depth"]
        ms.falloff = mist.get("falloff", "LINEAR")
        dname = "Depth" if "Depth" in rl.outputs else "Z"
        lt = g.nodes.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        g.links.new(rl.outputs[dname], lt.inputs[0])
        lt.inputs[1].default_value = mist.get("far", 6000.0)
        m1 = g.nodes.new("ShaderNodeMath")
        m1.operation = "MULTIPLY"
        g.links.new(rl.outputs["Mist"], m1.inputs[0])
        g.links.new(lt.outputs[0], m1.inputs[1])
        m2 = g.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        g.links.new(m1.outputs[0], m2.inputs[0])
        m2.inputs[1].default_value = mist["amount"]
        bh = g.nodes.new("CompositorNodeBlur")
        bsz = max(1, round(float(A("mistblur", "4")) * SCN.render.resolution_percentage / 100.0))
        try:
            bh.inputs["Size"].default_value = (bsz, bsz)
        except Exception as ex:
            print("MISTBLUR size skipped:", ex)
        g.links.new(m2.outputs[0], bh.inputs["Image"])
        mxm = g.nodes.new("ShaderNodeMath")
        mxm.operation = "MAXIMUM"
        g.links.new(m2.outputs[0], mxm.inputs[0])
        g.links.new(bh.outputs[0], mxm.inputs[1])
        mx = g.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        g.links.new(mxm.outputs[0], mx.inputs[0])
        g.links.new(last, mx.inputs[6])
        mx.inputs[7].default_value = c4(mist["color"])
        last = mx.outputs[2]
    SAT, CON = float(A("sat", "1.05")), float(A("con", "8.0"))
    try:
        hs = g.nodes.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = SAT
        g.links.new(last, hs.inputs["Image"])
        last = hs.outputs["Image"]
    except Exception as ex:
        print("GRADE hue/sat skipped:", ex)
    try:
        bc = g.nodes.new("CompositorNodeBrightContrast")
        bc.inputs["Contrast"].default_value = CON
        g.links.new(last, bc.inputs["Image"])
        last = bc.outputs["Image"]
    except Exception as ex:
        print("GRADE contrast skipped:", ex)
    if bloom > 0:
        gl = g.nodes.new("CompositorNodeGlare")
        try:
            gl.inputs["Type"].default_value = "Bloom"
        except Exception:
            pass
        gl.inputs["Threshold"].default_value = threshold
        gl.inputs["Strength"].default_value = bloom
        g.links.new(last, gl.inputs["Image"])
        last = gl.outputs["Image"]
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


post2(bloom=float(A("bloom", "0.6")), threshold=float(A("thr", "1.2")), vignette=float(A("vig", "0.32")),
      mist=dict(start=40.0, depth=360.0, amount=float(A("mist", "0.55")), color=srgb(A("mistcol", "C9774A"))))

# ------- reperes de cadrage (pixels de l'image 1920x1080, origine en haut a gauche)
if DEBUG:
    bpy.context.view_layer.update()
    print("FRAME firecracker", proj(F), "tip", proj(fc_world), "F.z=%.2f Zb=%.2f" % (F.z, Zb))
    for k, (x, y) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        c = MAST_C + Rm @ Vector((x * MW / 2, y * MW / 2, 0))
        print("FRAME chord", k, proj(c + Vector((0, 0, Zb))), proj(c + Vector((0, 0, Zb + 3.0))))
    print("FRAME jib tip", proj(htop.matrix_world @ Vector((1.4 + float(A("jib", "70")), 0, 1.4))),
          "jib mid", proj(htop.matrix_world @ Vector((30, 0, 1.4))), "hook", proj(htop.matrix_world @ Vector((1.4 + 0.78 * float(A("jib", "70")), 0, 1.4 - float(A("hookdrop", "22"))))))
    print("FRAME gap", proj(HD_P0 + hdv * GAP[0] + Vector((0, 0, HTOP))), proj(HD_P0 + hdv * GAP[1] + Vector((0, 0, HTOP))))
    print("FRAME fall base", proj(Q), "fall top", proj(fall_root.matrix_world @ Vector((0, 0, fc_mast))))
    print("FRAME hoarding near top", proj(HD_P0 + Vector((0, 0, HTOP))), "t=10", proj(HD_P0 + hdv * 10 + Vector((0, 0, HTOP))))
    for (r, cc) in cards:
        print("FRAME card", r.name, proj(r.matrix_world @ cc))
    print("FRAME sign", proj(sign_root.matrix_world @ Vector(sign_face)), "W=%.2f" % sW)
    print("FRAME toilet", proj(tpos))

TCOL = srgb(A("tcol", "FF8A1C"))
TITLE_KW = dict(pos=(float(A("ttx", "0.3")), float(A("tty", "0.86"))), height=float(A("tth", "0.105")),
                color=TCOL, outline=(0.03, 0.02, 0.02), outline_w=0.06, weight=0.03)
kit.render_keyart(kit.out_path(), "NOISE COMPLAINT", sub="Thirty years of roadworks. One firecracker. Make it stop.",
                  sub_height=0.033, **TITLE_KW)


# ------- capsules boutique : recadrages du rendu propre (pas de second rendu 3D), titre seul
def make_capsules(path):
    stem, ext = os.path.splitext(path)
    clean = stem + "_clean" + (ext or ".png")
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    k = SCN.render.resolution_percentage / 100.0
    # (suffixe, taille, recadrage x, y, l, h en pixels 1920x1080, texte, centre du titre, hauteur des capitales)
    CAPS = [
        ("capsule_920x430", (920, 430), (0, 110, 1920, 897), [("NOISE COMPLAINT", (0.30, 0.86))], 0.12),
        ("capsule_462x174", (462, 174), (900, 560, 800, 301), [("NOISE COMPLAINT", (0.5, 0.77))], 0.2),
        ("capsule_600x900", (600, 900), (760, 0, 720, 1080), [("NOISE", (0.5, 0.91)), ("COMPLAINT", (0.5, 0.795))], 0.095),
    ]
    for tag, (W, H), (x, y, w, h), lines, th in CAPS:
        cclean = f"{stem}_{tag}_clean.png"
        cout = f"{stem}_{tag}.png"
        vf = f"crop={round(w * k)}:{round(h * k)}:{round(x * k)}:{round(y * k)},scale={W}:{H}:flags=lanczos"
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", clean, "-vf", vf, "-frames:v", "1", cclean], check=True)
        SCN.render.resolution_x, SCN.render.resolution_y = W, H
        SCN.render.resolution_percentage = 100
        src = cclean
        tmps = []
        # title_overlay suppose une image paysage (ortho_scale = largeur) ; en portrait la camera orthographique
        # couvre 16 unites en HAUTEUR : on compense positions et taille d'un facteur largeur/hauteur.
        r = W / H if H > W else 1.0
        for j, (text, pos) in enumerate(lines):
            dst = cout if j == len(lines) - 1 else f"{stem}_{tag}_tmp{j}.png"
            pos_c = (0.5 + (pos[0] - 0.5) * r, 0.5 + (pos[1] - 0.5) * r)
            kit.title_overlay(src, dst, text, pos=pos_c, height=th * r, color=TCOL, outline=(0.03, 0.02, 0.02),
                              outline_w=0.06, weight=0.03)
            if dst != cout:
                tmps.append(dst)
            src = dst
        for t_ in tmps:
            os.remove(t_)
        if A("capsclean", "0") != "1":
            os.remove(cclean)
        print("CAPSULE", cout)


if A("caps", "1") == "1":
    make_capsules(kit.out_path())
