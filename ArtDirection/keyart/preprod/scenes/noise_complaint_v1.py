# NOISE COMPLAINT -- key art (Blender 5.2, EEVEE), tout procedural.
# Rendu : keyart/tools/render.sh keyart/scenes/noise_complaint.py out.png [pct=50 samples=16 comp=A|B|C]
import sys
import math
import random
sys.path.insert(0, "/Users/simonpaterlo/Downloads/Jeu Claude/PreProd/keyart/tools")
import kit
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

rad = math.radians
COMP = kit.arg("comp", "C")
DEBUG = kit.arg("dbg", "1") == "1"
sc = kit.setup(res=(1920, 1080), samples=64, look=kit.arg("look", "AgX - Punchy"),
               exposure=float(kit.arg("exp", "0.0")))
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


# ---------------------------------------------------------------- mesh builder
class MB:
    """Accumule boites, poutres, tubes et tours dans un seul maillage multi-materiaux."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, verts, faces, mi):
        o = len(self.v)
        self.v.extend(Vector(p) for p in verts)
        for fc in faces:
            self.f.append(tuple(i + o for i in fc))
            self.m.append(mi)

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
        mis = [mi] * 6 if isinstance(mi, int) else list(mi)
        o = len(self.v)
        self.v.extend(vs)
        for fc, k in zip(fs, mis):
            self.f.append(tuple(i + o for i in fc))
            self.m.append(k)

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
        ring = []
        for k in range(sides):
            ang = rot0 + 2 * math.pi * k / sides
            ring.append(x * (math.cos(ang) * r) + y * (math.sin(ang) * r))
        vs = [a + p for p in ring] + [b + p for p in ring]
        fs = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
        fs.append(tuple(reversed(range(sides))))
        fs.append(tuple(range(sides, 2 * sides)))
        self.add(vs, fs, mi)

    def cyl(self, c, axis, r, depth, mi=0, sides=16):
        c, ax = Vector(c), Vector(axis).normalized()
        self.strut(c - ax * depth / 2, c + ax * depth / 2, r, mi, sides, 0.0)

    def lathe(self, base, axis, prof, sides=20, mis=None):
        """prof : liste (t, r) le long de l'axe ; mis : materiau par troncon."""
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
                self.f.append((o + i * sides + k, o + i * sides + k2, o + (i + 1) * sides + k2, o + (i + 1) * sides + k))
                self.m.append(mi)
        mi0 = 0 if mis is None else mis[0]
        self.f.append(tuple(o + k for k in reversed(range(sides))))
        self.m.append(mi0)
        n = len(prof) - 1
        self.f.append(tuple(o + n * sides + k for k in range(sides)))
        self.m.append(mi0)

    def build(self, name, mats, bevel=0.0, segs=2, smooth=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        for mt in mats:
            me.materials.append(mt)
        me.polygons.foreach_set("material_index", self.m)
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


# ---------------------------------------------------------------- materials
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


def surf(name, base, rough=0.5, metal=0.0, var=0.12, vscale=1.0, tint=None, bump=0.0, bscale=12.0, bdist=0.02,
         dirt=None, dirt_z=(0.0, 1.0), dirt_amt=0.85, streaks=0.0, coat=0.0, sss=0.0, spec=None,
         emit=None, estr=0.0, coord="Object", rvar=0.1, sheen=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs[coord]
    n1 = _noise(nt, vec, vscale, 5.0, 0.55)
    lo = kcol(base, 1 - var)
    hi = tint if tint is not None else kcol(base, 1 + var)
    col = _ramp(nt, n1, [(0.3, lo), (0.7, hi)])
    if streaks > 0:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (7.0, 7.0, 0.3)
        nt.links.new(vec, mp.inputs["Vector"])
        n3 = _noise(nt, mp.outputs["Vector"], vscale * 2.5, 3.0, 0.5)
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


def hero_paint(name, base, hi, rust, steel, dirt):
    """Peinture d'engin usee : nuances, coulures de rouille, eclats jusqu'au metal, crasse en bas."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    n1 = _noise(nt, vec, 2.2, 5.0, 0.55)
    col = _ramp(nt, n1, [(0.3, base), (0.72, hi)])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (38.0, 38.0, 1.1)
    nt.links.new(vec, mp.inputs["Vector"])
    ns = _noise(nt, mp.outputs["Vector"], 1.6, 4.0, 0.5)
    col = _mix(nt, _maprange(nt, ns, 0.66, 0.82, 0.0, 0.55), col, rust)
    nc = _noise(nt, vec, 34.0, 3.0, 0.7)
    chips = _maprange(nt, nc, 0.665, 0.69, 0.0, 1.0)
    col = _mix(nt, chips, col, steel)
    z = _world_z(nt)
    zf = _maprange(nt, z, 1.7, 0.3)
    nd = _noise(nt, vec, 6.0, 4.0, 0.6)
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", zf, nd), 1.6, clamp=True), col, dirt)
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_maprange(nt, chips, 0, 1, 0.42, 0.62), b.inputs["Roughness"])
    nt.links.new(_maprange(nt, chips, 0, 1, 0.0, 0.3), b.inputs["Metallic"])
    b.inputs["Coat Weight"].default_value = 0.12
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(chips, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c4(color)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _soft_alpha(nt, soft, nz=None, wob=0.35):
    """Alpha qui s'efface vers la silhouette d'une boule : les boules se fondent en nuage."""
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    f = lw.outputs["Facing"]
    if nz is not None:
        f = _math(nt, "ADD", f, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", nz, 0.5), wob))
    return _maprange(nt, f, soft, 0.97, 1.0, 0.0)


def _fast_soft(m):
    """Ombres opaques pour les boules a bords doux : sinon EEVEE evalue tout le shader dans chaque ombre."""
    for prop, val in (("use_transparent_shadow", False),):
        if hasattr(m, prop):
            setattr(m, prop, val)
    print("SOFTMAT", m.name, {p: getattr(m, p, None) for p in ("use_transparent_shadow", "surface_render_method", "use_transparency_overlap")})


def fire_mat(name, gain=1.0, soft=0.0):
    """Boule de feu stylisee : coeur blanc-jaune face camera, bords orange-rouge, grain de bruit."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = _noise(nt, geo.outputs["Position"], 0.35, 8.0, 0.62, dist=0.6)
    fac = _math(nt, "ADD", _math(nt, "MULTIPLY", lw.outputs["Facing"], 0.85), _math(nt, "MULTIPLY", nz, 0.55))
    fac = _math(nt, "SUBTRACT", fac, 0.18, clamp=True)
    col = _ramp(nt, fac, [(0.0, (1.0, 0.70, 0.28)), (0.25, (1.0, 0.44, 0.07)), (0.5, (0.95, 0.22, 0.03)),
                          (0.78, (0.55, 0.08, 0.02)), (1.0, (0.16, 0.05, 0.03))])
    st = _maprange(nt, fac, 0.0, 1.0, 40.0 * gain, 1.5 * gain)
    nt.links.new(col, em.inputs["Color"])
    nt.links.new(st, em.inputs["Strength"])
    if soft > 0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(_soft_alpha(nt, soft, nz), ms.inputs[0])
        nt.links.new(tr.outputs[0], ms.inputs[1])
        nt.links.new(em.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs["Surface"])
        _fast_soft(m)
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def dust_mat(name, base, glow, glow_z=(0.0, 18.0), glow_str=6.0, shade=0.75, soft=0.0):
    """Poussiere en boules : diffus + translucide, lueur orange par en dessous (le feu)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = _noise(nt, geo.outputs["Position"], 0.12, 6.0, 0.6)
    col = _ramp(nt, nz, [(0.3, kcol(base, shade)), (0.7, kcol(base, 1.12))])
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    nt.links.new(col, dif.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(col, tr.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.2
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
        _fast_soft(m)
    else:
        nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def ground_mat(name, a, b, c, big=0.03, mid=0.25, fine=6.0, rough=0.9, bump=0.35, tracks=False):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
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


def poster_mat(name):
    """Affiche delavee : image floue d'un 'projet' (pelouse, ciel, fontaine pale), blanchie par le soleil."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    U, V = sep.outputs["X"], sep.outputs["Y"]
    col = _ramp(nt, V, [(0.0, srgb("7F9A6E")), (0.30, srgb("98AE80")), (0.34, srgb("CFC6AE")),
                        (0.62, srgb("A9BDBF")), (1.0, srgb("7EA0B4"))])
    # fontaine floue au centre
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = "SUBTRACT"
    nt.links.new(tc.outputs["UV"], vm.inputs[0])
    vm.inputs[1].default_value = (0.5, 0.40, 0.0)
    vs = nt.nodes.new("ShaderNodeVectorMath")
    vs.operation = "MULTIPLY"
    nt.links.new(vm.outputs[0], vs.inputs[0])
    vs.inputs[1].default_value = (1.0, 1.9, 0.0)
    vl = nt.nodes.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    nt.links.new(vs.outputs[0], vl.inputs[0])
    blob = _maprange(nt, vl.outputs["Value"], 0.05, 0.16, 1.0, 0.0)
    col = _mix(nt, blob, col, srgb("EEF2F0"))
    # blanchiment + taches
    nz = _noise(nt, tc.outputs["Object"], 2.5, 6.0, 0.6)
    col = _mix(nt, _maprange(nt, nz, 0.35, 0.7, 0.15, 0.45), col, srgb("D9D4C4"))
    nz2 = _noise(nt, tc.outputs["Object"], 9.0, 5.0, 0.6)
    col = _mix(nt, _maprange(nt, nz2, 0.5, 0.75, 0.1, 0.55), col, srgb("7E7562"))
    col = _mix(nt, 0.0, col, col)
    # bord blanc
    bx = _math(nt, "ADD", _math(nt, "LESS_THAN", U, 0.025), _math(nt, "GREATER_THAN", U, 0.975))
    by = _math(nt, "ADD", _math(nt, "LESS_THAN", V, 0.04), _math(nt, "GREATER_THAN", V, 0.96))
    col = _mix(nt, _math(nt, "ADD", bx, by, clamp=True), col, srgb("EFEDE6"))
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.62
    bs.inputs["Specular IOR Level"].default_value = 0.3
    return m


def faded_text_mat(name, color, bg, amount=0.45, scale=3.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = _noise(nt, tc.outputs["Object"], scale, 6.0, 0.6)
    col = _mix(nt, _maprange(nt, nz, 0.3, 0.75, 0.0, amount), color, bg)
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.6
    return m


def sky_world(sun_dir, stops, strength=1.0, glow=(1.0, 0.85, 0.6), glow_amt=3.0, glow_pow=10.0,
              halo_amt=0.5, halo_pow=2.0):
    w = SCN.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    col = _ramp(nt, sep.outputs["Z"], stops)
    dp = nt.nodes.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dp.inputs[0])
    dp.inputs[1].default_value = tuple(sun_dir)
    d = _math(nt, "MAXIMUM", dp.outputs["Value"], 0.0)
    g1 = _math(nt, "MULTIPLY", _math(nt, "POWER", d, glow_pow), glow_amt)
    g2 = _math(nt, "MULTIPLY", _math(nt, "POWER", d, halo_pow), halo_amt)
    col = _mix(nt, _math(nt, "ADD", g1, g2), col, glow, blend="ADD", clamp=False)
    nt.links.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


# ---------------------------------------------------------------- palette & materials
M = {}


def make_materials():
    M["crane_y"] = surf("CraneYellow", srgb("F2AE1C"), rough=0.42, var=0.10, vscale=0.25)
    M["crane_o"] = surf("CraneOrange", srgb("EE6A1F"), rough=0.45, var=0.10, vscale=0.25)
    M["concrete"] = surf("Concrete", srgb("A39A8D"), rough=0.88, var=0.16, vscale=0.35, bump=0.25, bscale=3.0, bdist=0.03,
                         dirt=srgb("6E6456"), dirt_z=(0.0, 3.0), dirt_amt=0.5)
    M["conc_dark"] = surf("ConcreteDark", srgb("7D766C"), rough=0.9, var=0.18, vscale=0.4)
    M["steel"] = surf("Steel", srgb("3C3E41"), rough=0.45, metal=0.65, var=0.15, vscale=2.0)
    M["galva"] = surf("Galva", srgb("8E9193"), rough=0.4, metal=0.8, var=0.12, vscale=3.0)
    M["glass"] = surf("Glass", srgb("1E2A33"), rough=0.06, var=0.0, spec=0.8, coat=0.5)
    M["white"] = surf("CabWhite", srgb("E7E2D6"), rough=0.45, var=0.06, vscale=1.0)
    M["hook"] = surf("HookRed", srgb("C2332B"), rough=0.4)
    M["mach_y"] = surf("MachineYellow", srgb("F4B000"), rough=0.38, var=0.07, vscale=0.6, coat=0.2,
                       dirt=srgb("9A7E5A"), dirt_z=(0.3, 1.8), dirt_amt=0.65)
    M["mach_o"] = surf("MachineOrange", srgb("EF6B1C"), rough=0.4, var=0.07, vscale=0.6, coat=0.2,
                       dirt=srgb("9A7E5A"), dirt_z=(0.3, 1.8), dirt_amt=0.6)
    M["mach_d"] = surf("MachineDark", srgb("2E2D2B"), rough=0.6, var=0.1, vscale=1.0)
    M["tire"] = surf("Tire", srgb("1B1A19"), rough=0.85, var=0.08, vscale=2.0)
    M["chrome"] = surf("Chrome", srgb("C8C8C4"), rough=0.18, metal=1.0, var=0.05)
    M["rebar"] = surf("Rebar", srgb("5A3A28"), rough=0.7, metal=0.5, var=0.2)
    M["wood"] = surf("Planks", srgb("B08A5A"), rough=0.75, var=0.18, vscale=1.2)
    M["net"] = surf("SafetyNet", srgb("F0641E"), rough=0.8, var=0.1, alpha=0.7)
    M["teal"] = surf("HoardTeal", srgb("6F968C"), rough=0.62, var=0.16, vscale=0.6, tint=srgb("9DB9AD"),
                     dirt=srgb("4C463A"), dirt_z=(0.0, 0.7), dirt_amt=0.7, streaks=0.55, bump=0.1, bscale=20, bdist=0.004)
    M["teal2"] = surf("HoardTeal2", srgb("5E857C"), rough=0.6, var=0.14, vscale=0.7, tint=srgb("86A79C"),
                      dirt=srgb("4C463A"), dirt_z=(0.0, 0.7), dirt_amt=0.7, streaks=0.45)
    M["ply"] = surf("Plywood", srgb("A88B66"), rough=0.8, var=0.2, vscale=1.5, dirt=srgb("5A4A38"), dirt_z=(0.0, 0.5))
    M["post"] = surf("PostSteel", srgb("4C5653"), rough=0.5, metal=0.5, var=0.25, vscale=4.0, tint=srgb("7A5038"),
                     bump=0.2, bscale=60, bdist=0.002)
    M["fc_red"] = surf("FirecrackerRed", srgb("D3141B"), rough=0.42, var=0.08, vscale=40.0, coat=0.25, sheen=0.2,
                       bump=0.15, bscale=300, bdist=0.0004)
    M["fc_band"] = surf("FirecrackerBand", srgb("F1C232"), rough=0.4, var=0.06, vscale=40.0)
    M["fc_plug"] = surf("FirecrackerPlug", srgb("CDB98D"), rough=0.9, var=0.2, vscale=80.0)
    M["fuse"] = surf("Fuse", srgb("4E5A33"), rough=0.8, var=0.25, vscale=400.0)
    M["ash"] = surf("Ash", srgb("2A2522"), rough=0.95, var=0.3, vscale=400.0)
    M["tape"] = surf("DuctTape", srgb("9A9D9B"), rough=0.5, metal=0.3, var=0.12, vscale=90.0,
                     bump=0.18, bscale=500, bdist=0.0004)
    M["ember"] = emit_mat("Ember", (1.0, 0.42, 0.06), 90.0)
    M["spark"] = emit_mat("Spark", (1.0, 0.62, 0.22), 60.0)
    M["spark_hot"] = emit_mat("SparkHot", (1.0, 0.9, 0.7), 110.0)
    M["ember_x"] = emit_mat("EmberX", (1.0, 0.42, 0.1), float(kit.arg("emberstr", "14")))
    M["led_on"] = emit_mat("LedOn", srgb("FF2410"), 22.0)
    M["led_off"] = surf("LedOff", srgb("2A0C08"), rough=0.35, var=0.0)
    M["sign_box"] = surf("SignBox", srgb("26292B"), rough=0.5, metal=0.3, var=0.08)
    M["sign_face"] = surf("SignFace", srgb("0C0D0E"), rough=0.4, var=0.03)
    M["plate"] = surf("Plate", srgb("EDEBE4"), rough=0.5, var=0.04)
    M["ink"] = surf("Ink", srgb("141414"), rough=0.55, var=0.0)
    M["card"] = surf("Card", srgb("F4F1E8"), rough=0.6, var=0.03, vscale=5)
    M["stick"] = surf("Stick", srgb("A57C4E"), rough=0.7, var=0.1, vscale=8)
    M["poster"] = poster_mat("Poster")
    M["poster_txt"] = faded_text_mat("PosterText", srgb("D0502E"), srgb("E6CDBB"), 0.5, 2.0)
    SOFT = float(kit.arg("soft", "0.38"))
    M["fire"] = fire_mat("Fire", gain=float(kit.arg("fire", "0.16")), soft=float(kit.arg("fsoft", "0.5")))
    M["dust"] = dust_mat("Dust", srgb("CDBFA6"), (1.0, 0.42, 0.1), (4.0, 30.0), float(kit.arg("dglow", "2.5")), soft=SOFT)
    M["trail"] = dust_mat("Trail", srgb("B8A68E"), (1.0, 0.4, 0.1), (0.0, 20.0), 1.5, shade=0.7, soft=SOFT)
    M["dust_far"] = dust_mat("DustFar", srgb("C9AA80"), (1.0, 0.45, 0.12), (0.0, 1.0), 0.0)
    M["smoke"] = dust_mat("Smoke", srgb("4A3F38"), (1.0, 0.35, 0.08), (0.0, 25.0), 3.0, shade=0.6, soft=SOFT)
    M["shock"] = surf("Shock", (1.0, 0.95, 0.85), rough=0.3, var=0.0, emit=(1.0, 0.88, 0.66), estr=3.0, alpha=0.55)
    M["toilet"] = surf("Toilet", srgb("2F8A86"), rough=0.5, var=0.06)
    M["cone"] = surf("Cone", srgb("F25A12"), rough=0.5, var=0.06)
    M["asphalt"] = ground_mat("Asphalt", srgb("3C3935"), srgb("4A4640"), srgb("2C2A27"), big=0.08, mid=1.5, fine=40, rough=0.85, bump=0.25)
    M["sidewalk"] = ground_mat("Sidewalk", srgb("A79F92"), srgb("B8B0A2"), srgb("857D70"), big=0.2, mid=2.0, fine=30, rough=0.85, bump=0.2)
    M["dirt"] = ground_mat("SiteDirt", srgb("A88660"), srgb("C2A274"), srgb("7B6147"), big=0.012, mid=0.12, fine=4, rough=0.95, bump=0.4)
    M["sand"] = surf("Sand", srgb("C9A574"), rough=0.95, var=0.15, vscale=0.3, bump=0.4, bscale=2.0, bdist=0.08)
    M["gravel"] = surf("Gravel", srgb("8F877C"), rough=0.95, var=0.2, vscale=0.4, bump=0.5, bscale=6.0, bdist=0.05)
    M["hut"] = surf("Hut", srgb("DAD5C8"), rough=0.6, var=0.08, vscale=0.5, dirt=srgb("8C7E68"), dirt_z=(0, 1.2))
    M["container"] = surf("Container", srgb("C4552A"), rough=0.6, var=0.12, vscale=0.5)
    M["drum"] = surf("FuelDrum", srgb("D9531E"), rough=0.45, var=0.1)
    M["gas"] = surf("GasBottle", srgb("E3D9C2"), rough=0.4, var=0.05)


# ---------------------------------------------------------------- helpers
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
    """Repartit les points entre plusieurs prototypes (variete des formes)."""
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


# ---------------------------------------------------------------- tower crane
def crane_mesh(name, paint, mast_h=60.0, jib=55.0, cjib=17.0, w=2.0, seg=2.5, hook_drop=18.0, base=True, hook_frac=0.5, thick=1.0):
    mb = MB()
    P, CO, ST, GL, WH, HK = range(6)
    h = w / 2.0
    cr, br = 0.12 * thick, 0.045 * thick
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
    z0 = 1.2 if base else 0.0
    if base:
        mb.box((0, 0, 0.6), (5.0, 5.0, 1.2), CO)
        for (x, y) in corners:
            mb.box((x, y, 1.32), (0.55, 0.55, 0.24), ST)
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
    # fleche (section triangulaire, +x)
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
        mb.strut(a[0], b[1], br * 0.8, P)
    mb.strut(pts[-1][0], pts[-1][1], br, P)
    mb.strut(pts[-1][0], pts[-1][2], br, P)
    mb.strut(pts[-1][1], pts[-1][2], br, P)
    # contre-fleche (-x)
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
    # tirants
    t1, t2 = 0.45, 0.8
    for sy in (-0.25, 0.25):
        mb.strut((0, sy, apex), (x0 + t1 * jib, 0, jz + sec(t1)[1]), 0.04, ST)
        mb.strut((0, sy, apex), (x0 + t2 * jib, 0, jz + sec(t2)[1]), 0.04, ST)
        mb.strut((0, sy, apex), (xc0 - cjib + 0.6, sy * 3.6, jz + 1.0), 0.04, ST)
    # chariot et crochet
    tx = x0 + hook_frac * jib
    mb.box((tx, 0, jz - 0.35), (1.3, 1.7, 0.5), ST)
    hz = jz - hook_drop
    for sy in (-0.22, 0.22):
        mb.strut((tx, sy, jz - 0.6), (tx, sy, hz + 0.5), 0.022, ST)
    mb.box((tx, 0, hz), (0.7, 1.0, 1.0), HK)
    mb.box((tx, 0, hz - 0.75), (0.16, 0.45, 0.5), ST)
    ob = mb.build(name, [paint, M["concrete"], M["steel"], M["glass"], M["white"], M["hook"]])
    return ob


# ---------------------------------------------------------------- site props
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
            for (dx, dy) in ((-0.15, -0.15), (0.15, -0.15), (0.15, 0.15), (-0.15, 0.15)):
                mb.strut((i * bay + dx, j * bay + dy, zt + hcol),
                         (i * bay + dx + rnd.uniform(-0.12, 0.12), j * bay + dy + rnd.uniform(-0.12, 0.12),
                          zt + hcol + rnd.uniform(0.7, 1.5)), 0.025, RB)
    # quelques murs de facade
    for f in range(min(2, floors)):
        mb.box((W / 2, -0.05, f * fh + fh / 2), (W, 0.25, fh - 0.3), CO)
    if scaffold:
        ys = -1.3
        nb = int(W / 2.5)
        for i in range(nb + 1):
            x = i * 2.5
            for yy in (ys, ys - 1.0):
                mb.strut((x, yy, 0), (x, yy, zt + 1.2), 0.035, SC)
        nl = int((zt + 1.0) / 2.0)
        for l in range(nl + 1):
            z = l * 2.0
            for yy in (ys, ys - 1.0):
                mb.strut((0, yy, z), (W, yy, z), 0.03, SC)
            if l > 0:
                mb.box((W / 2, ys - 0.5, z + 0.03), (W, 0.95, 0.05), PL)
            for i in range(0, nb, 2):
                if l < nl:
                    mb.strut((i * 2.5, ys - 1.0, z), ((i + 1) * 2.5, ys - 1.0, z + 2.0), 0.025, SC)
        if net:
            k = rnd.randint(0, max(0, nb - 4))
            mb.box(((k + 2) * 2.5, ys - 1.06, zt * 0.55), (5.0 + rnd.uniform(0, 5), 0.02, zt * 0.7), NT)
    ob = mb.build(name, [M["concrete"], M["rebar"], M["galva"], M["wood"], M["net"]])
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def ramp_to_nowhere(name, center, R0=110.0, a0=-30.0, a1=55.0, z0=5.0, z1=19.0, width=11.0, thick=1.3, n=36):
    mb = MB()
    CO, RB = 0, 1
    c0 = Vector(center)
    secs = []
    for i in range(n + 1):
        t = i / n
        a = rad(a0 + (a1 - a0) * t)
        z = z0 + (z1 - z0) * (t * t * (3 - 2 * t))
        rd = Vector((math.cos(a), math.sin(a), 0))
        c = c0 + rd * R0
        pin = c - rd * width / 2
        pout = c + rd * width / 2
        secs.append((pin, pout, z, rd, c))
    verts, faces = [], []
    for pin, pout, z, rd, c in secs:
        verts += [pin + Vector((0, 0, z)), pout + Vector((0, 0, z)), pout + Vector((0, 0, z - thick)), pin + Vector((0, 0, z - thick))]
    for i in range(n):
        o, p = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((o + k, p + k, p + k2, o + k2))
    faces.append((0, 1, 2, 3))
    faces.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    mb.add(verts, faces, CO)
    for side in (0, 1):
        for i in range(n):
            a = secs[i][side] + Vector((0, 0, secs[i][2]))
            b = secs[i + 1][side] + Vector((0, 0, secs[i + 1][2]))
            mb.beam(a + Vector((0, 0, 0.45)), b + Vector((0, 0, 0.45)), 0.35, 0.9, CO)
    for i in range(2, n, 5):
        pin, pout, z, rd, c = secs[i]
        mb.box((c.x, c.y, (z - thick) / 2), (2.0, 2.0, z - thick), CO)
        mb.box((c.x, c.y, z - thick - 0.4), (2.6, width * 0.8, 0.8), CO, rot=Matrix.Rotation(math.atan2(rd.y, rd.x), 3, "Z"))
    pin, pout, z, rd, c = secs[-1]
    tang = Vector((-rd.y, rd.x, 0))
    rnd = random.Random(4)
    for k in range(26):
        p = pin.lerp(pout, (k + 0.5) / 26) + Vector((0, 0, z - rnd.uniform(0.2, 1.1)))
        mb.strut(p, p + tang * rnd.uniform(0.8, 2.0) + Vector((0, 0, rnd.uniform(-0.6, 0.3))), 0.04, RB)
    return mb.build(name, [M["concrete"], M["rebar"]])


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
    B((0.85, 1.10, 3.0), (0.95, 0.03, 1.05), G)
    B((-0.9, -0.7, 2.5), (1.4, 0.9, 0.4), P)
    B((-1.2, -0.9, 3.0), (0.12, 0.12, 0.7), D)
    a = (1.0, -0.15, 2.1)
    e = (4.2, -0.15, 5.4 + lift)
    t = (6.1, -0.15, 1.7 + lift * 0.6)
    BM(a, e, 0.55, 0.8, P)
    BM(e, t, 0.42, 0.55, P)
    BM((1.4, -0.15, 1.7), (3.1, -0.15, 4.2), 0.2, 0.2, MT)
    BM((4.0, -0.15, 5.9 + lift), (5.4, -0.15, 3.4 + lift * 0.6), 0.18, 0.18, MT)
    B((t[0] + 0.25, t[1], t[2] - 0.45), (0.95, 1.0, 0.85), D)
    ob = mb.build(name, [paint, M["mach_d"], M["glass"], M["tire"], M["chrome"]], bevel=0.035, segs=2)
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def machine_loader(name, loc, yaw, paint):
    mb = MB()
    P, D, G, T, MT = range(5)
    for x in (-1.7, 1.5):
        for sy in (-1.15, 1.15):
            mb.cyl((x, sy, 0.8), (0, 1, 0), 0.8, 0.6, T, 22)
            mb.cyl((x, sy * 1.02, 0.8), (0, 1, 0), 0.42, 0.62, D, 16)
    mb.box((-1.4, 0, 1.55), (2.6, 1.7, 1.1), P)
    mb.box((1.2, 0, 1.4), (2.0, 1.4, 0.8), P)
    mb.box((-0.2, 0, 2.75), (1.3, 1.4, 1.4), P)
    mb.box((0.46, 0, 2.8), (0.03, 1.25, 1.1), G)
    mb.box((-0.2, 0.71, 2.8), (1.1, 0.03, 1.0), G)
    mb.box((-0.2, -0.71, 2.8), (1.1, 0.03, 1.0), G)
    mb.box((-0.2, 0, 3.5), (1.6, 1.6, 0.1), P)
    for sy in (-0.6, 0.6):
        mb.beam((1.2, sy, 1.6), (3.2, sy, 1.3), 0.22, 0.4, P)
    mb.box((3.55, 0, 0.95), (0.9, 2.6, 0.9), D)
    mb.beam((-2.7, 0, 1.4), (-2.9, 0, 2.1), 0.3, 1.5, D)
    ob = mb.build(name, [paint, M["mach_d"], M["glass"], M["tire"], M["chrome"]], bevel=0.035, segs=2)
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def machine_mixer(name, loc, yaw, drum_rot=0.0):
    mb = MB()
    P, D, G, T, W, O = range(6)
    mb.box((0, 0, 1.15), (8.0, 2.1, 0.45), D)
    mb.box((3.2, 0, 2.15), (1.7, 2.4, 2.0), W)
    mb.box((4.06, 0, 2.5), (0.03, 2.1, 0.9), G)
    for x in (3.0, -1.1, -2.5):
        for sy in (-1.05, 1.05):
            mb.cyl((x, sy, 0.55), (0, 1, 0), 0.55, 0.5, T, 18)
    ax = Vector((-math.cos(rad(14)), 0, math.sin(rad(14))))
    prof = [(0.0, 0.5), (0.6, 1.15), (1.6, 1.32), (2.6, 1.3), (3.6, 1.15), (4.6, 0.75), (5.2, 0.45)]
    mb.lathe((2.2, 0, 2.0), ax, prof, 22, [O, W, O, W, O, W])
    mb.box((-3.4, 0, 2.6), (0.8, 1.2, 0.8), D)
    ob = mb.build(name, [M["mach_o"], M["mach_d"], M["glass"], M["tire"], M["white"], M["mach_o"]], bevel=0.035)
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def machine_dumper(name, loc, yaw, paint):
    mb = MB()
    P, D, G, T = range(4)
    mb.box((0, 0, 1.2), (7.5, 2.2, 0.45), D)
    mb.box((2.9, 0, 2.3), (1.7, 2.4, 1.9), P)
    mb.box((3.76, 0, 2.6), (0.03, 2.1, 0.85), G)
    for x in (2.8, -1.2, -2.6):
        for sy in (-1.05, 1.05):
            mb.cyl((x, sy, 0.6), (0, 1, 0), 0.6, 0.55, T, 18)
    mb.box((-1.2, 0, 2.4), (4.8, 2.5, 1.7), P)
    ob = mb.build(name, [paint, M["mach_d"], M["glass"], M["tire"]], bevel=0.04)
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def site_huts(name, loc, yaw, n=3, stack=2):
    mb = MB()
    H, G, S = range(3)
    for s in range(stack):
        for i in range(n - s):
            c = (i * 2.55 + s * 1.2, 0, 1.35 + s * 2.7)
            mb.box(c, (2.45, 6.0, 2.6), H)
            mb.box((c[0], -3.02, c[2] + 0.2), (1.2, 0.04, 0.8), G)
    ob = mb.build(name, [M["hut"], M["glass"], M["steel"]], bevel=0.03)
    ob.location = loc
    ob.rotation_euler = (0, 0, yaw)
    return ob


def heap(name, loc, r, h, mat, seed=1):
    o = kit.cone(loc=(loc[0], loc[1], h / 2 - 0.2), r1=r, r2=r * 0.12, depth=h, material=mat, verts=40)
    o.name = name
    kit.displace(o, strength=h * 0.12, scale=r * 0.5, subdiv=2)
    return o


# ---------------------------------------------------------------- hoarding, poster, sign
def hoarding(name, p0, p1, h=2.0, pw=2.0, seed=1, alt=0.3, calm=None, end_posts=(True, True), braces=True):
    """Palissade le long de p0->p1 ; la face peinte regarde a droite du sens (vue de dessus)."""
    rnd = random.Random(seed)
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    L = (p1 - p0).length
    t = (p1 - p0) / L
    nf = Vector((t.y, -t.x, 0))
    yaw = math.atan2(t.y, t.x)
    mb = MB()
    PA, PB, PLY, POST, CON = range(5)
    n = max(1, int(math.ceil(L / pw)))
    step = L / n
    th = 0.045
    for i in range(n):
        u = (i + 0.5) * step
        ok_calm = calm is None or not (calm[0] <= u <= calm[1])
        jz = rnd.uniform(-0.6, 0.6) if ok_calm else 0.0
        jx = rnd.uniform(-0.5, 0.5) if ok_calm else 0.0
        R = Matrix.Rotation(yaw + rad(jz), 3, "Z") @ Matrix.Rotation(rad(jx), 3, "X")
        c = p0 + t * u + Vector((0, 0, 0.06 + h / 2 + rnd.uniform(-0.02, 0.02)))
        paint = PB if rnd.random() < alt else PA
        mb.box(c, (step - 0.015, th, h), [PLY, PLY, paint, PLY, PLY, PLY], rot=R)
    for i in range(n + 1):
        if (i == 0 and not end_posts[0]) or (i == n and not end_posts[1]):
            continue
        c = p0 + t * (i * step) - nf * 0.07
        mb.box(c + Vector((0, 0, (h + 0.12) / 2)), (0.08, 0.08, h + 0.12), POST, rot=Matrix.Rotation(yaw, 3, "Z"))
        mb.box(c - nf * 0.18 + Vector((0, 0, 0.13)), (0.45, 0.7, 0.26), CON, rot=Matrix.Rotation(yaw, 3, "Z"))
        if braces and i % 2 == 0:
            mb.beam(c + Vector((0, 0, h * 0.8)), c - nf * 1.1 + Vector((0, 0, 0.05)), 0.07, 0.07, POST)
    ob = mb.build(name, [M["teal"], M["teal2"], M["ply"], M["post"], M["concrete"]])
    return ob, t, nf


def poster(name, p0, t, nf, u0, u1, z0, z1, text="COMING SOON", tsize=None):
    """Affiche collee sur la face avant de la palissade, entre u0 et u1 le long du segment."""
    w = u1 - u0
    hh = z1 - z0
    c = Vector((p0[0], p0[1], 0.0)) + t * ((u0 + u1) / 2) + nf * 0.03
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(c.x, c.y, (z0 + z1) / 2))
    o = bpy.context.object
    o.name = name
    o.scale = (w, hh, 1)
    yaw = math.atan2(t.y, t.x)
    face_yaw = math.atan2(nf.y, nf.x) + math.pi / 2
    o.rotation_euler = (rad(90), 0, face_yaw)
    o.data.materials.append(M["poster"])
    objs = [o]
    if text:
        ts = tsize or hh * 0.2
        tx = text_obj(name + "_txt", text, ts, M["poster_txt"],
                      loc=(c.x + nf.x * 0.004, c.y + nf.y * 0.004, z0 + hh * 0.8), rot=(rad(90), 0, face_yaw), offset=ts * 0.035)
        objs.append(tx)
    return objs


FONT5x7 = {
    "1": ["..#..", ".##..", "#.#..", "..#..", "..#..", "..#..", "#####"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "d": ["....#", "....#", ".##.#", "#..##", "#...#", "#...#", ".####"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def led_sign(name, text="112 dB", pitch=0.105, pole_h=4.2, label="NOISE LEVEL"):
    """Panneau municipal a LED rouges, construit autour d'un empty (face avant vers -y local)."""
    root = empty(name)
    cols = len(text) * 6 - 1 + 4
    rows = 7 + 4
    W, H = cols * pitch, rows * pitch
    zc = pole_h + H / 2 + 0.2
    mb = MB()
    mb.box((0, 0, zc), (W + 0.32, 0.4, H + 0.32), 0)
    mb.box((0, -0.205, zc), (W, 0.02, H), 1)
    mb.box((0, -0.05, zc + H / 2 + 0.55), (W * 0.62, 0.12, 0.62), 2)
    for sx in (-1, 1):
        mb.box((sx * W * 0.3, 0.1, pole_h / 2 + 0.1), (0.16, 0.16, pole_h + 0.2), 0)
    mb.box((0, 0.1, 0.12), (W * 0.75, 0.5, 0.24), 3)
    cab = mb.build(name + "_cab", [M["sign_box"], M["sign_face"], M["plate"], M["concrete"]], bevel=0.02)
    on, off = [], []
    for ci in range(cols):
        for ri in range(rows):
            x = -W / 2 + (ci + 0.5) * pitch
            z = zc - H / 2 + (ri + 0.5) * pitch
            lit = False
            cc = ci - 2
            rr = rows - 3 - ri
            if 0 <= cc and 0 <= rr < 7:
                k, col = divmod(cc, 6)
                if k < len(text) and col < 5:
                    g = FONT5x7.get(text[k], FONT5x7[" "])
                    lit = g[rr][col] == "#"
            (on if lit else off).append((x, -0.222, z))
    bpy.ops.mesh.primitive_cylinder_add(radius=pitch * 0.36, depth=0.02, vertices=12, location=(0, 0, 0), rotation=(rad(90), 0, 0))
    p_on = bpy.context.object
    kit.apply_mods(p_on)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    p_on.data.materials.append(M["led_on"])
    bpy.ops.mesh.primitive_cylinder_add(radius=pitch * 0.3, depth=0.02, vertices=10, location=(0, 0, 0), rotation=(rad(90), 0, 0))
    p_off = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    p_off.data.materials.append(M["led_off"])
    s_on = kit.scatter(p_on, on, name=name + "_on")
    s_off = kit.scatter(p_off, off, name=name + "_off")
    lab = text_obj(name + "_lab", label, 0.36, M["ink"], loc=(0, -0.115, zc + H / 2 + 0.55), rot=(rad(90), 0, 0), offset=0.012)
    adopt(root, [cab, s_on, s_off, lab])
    return root, (0.0, -0.3, zc), W, H


# ---------------------------------------------------------------- firecracker
def firecracker(name, L=0.15, r=0.0155, post_w=0.08, sparks=140, seed=3):
    """Petard scotche sur la face avant (-y local) d'un poteau ; le tube est vertical, meche en haut."""
    rnd = random.Random(seed)
    root = empty(name)
    objs = []
    cy = -(r + 0.0006)
    objs.append(kit.cylinder(loc=(0, cy, L / 2), r=r, depth=L, material=M["fc_red"], verts=40))
    objs.append(kit.cylinder(loc=(0, cy, L * 0.8), r=r * 1.012, depth=L * 0.11, material=M["fc_band"], verts=40))
    objs.append(kit.cylinder(loc=(0, cy, L * 0.18), r=r * 1.012, depth=L * 0.05, material=M["fc_band"], verts=40))
    objs.append(kit.cylinder(loc=(0, cy, -0.001), r=r * 0.97, depth=0.002, material=M["fc_plug"], verts=40))
    objs.append(kit.cone(loc=(0, cy, L + 0.0045), r1=r * 0.99, r2=r * 0.32, depth=0.009, material=M["fc_red"], verts=40))
    fuse_pts = [(0, cy, L + 0.008), (0.002, cy - 0.006, L + 0.022), (0.008, cy - 0.019, L + 0.033),
                (0.016, cy - 0.031, L + 0.035), (0.021, cy - 0.04, L + 0.028)]
    objs.append(curve_tube(name + "_fuse", fuse_pts, 0.0018, M["fuse"]))
    tip = Vector(fuse_pts[-1])
    objs.append(kit.sphere(loc=tip - Vector((0.002, 0, -0.001)), r=0.0022, material=M["ash"], segments=16))
    objs.append(kit.sphere(loc=tip, r=0.0026, material=M["ember"], segments=16))
    # ruban adhesif : deux bandes courtes dechirees, collees sur la face et bombees par-dessus le tube
    for zb, wb, tilt, half in ((L * 0.3, 0.028, 7.0, 0.06), (L * 0.66, 0.026, -5.0, 0.055)):
        tt = 0.0007
        xs = []
        n = 28
        for k in range(n + 1):
            xs.append(-half + 2 * half * k / n)
        verts, faces = [], []
        for k, x in enumerate(xs):
            if abs(x) < r + tt:
                yv = cy - math.sqrt(max(0.0, (r + tt) ** 2 - x * x))
            else:
                yv = -tt
            dz = math.tan(rad(tilt)) * x
            jl = rnd.uniform(-0.0012, 0.0012) if k in (0, n) else 0.0
            ju = rnd.uniform(-0.0012, 0.0012) if k in (0, n) else 0.0
            verts.append((x, yv, zb - wb / 2 + dz + jl))
            verts.append((x, yv, zb + wb / 2 + dz + ju))
        for k in range(n):
            faces.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
        # bords dechires : quelques dents aux extremites
        me = bpy.data.meshes.new(name + "_tape")
        me.from_pydata(verts, [], faces)
        me.materials.append(M["tape"])
        tob = link(bpy.data.objects.new(name + "_tape", me))
        sm = tob.modifiers.new("S", "SOLIDIFY")
        sm.thickness = 0.0005
        sm.offset = -1.0
        objs.append(tob)
    # etincelles
    bpy.ops.mesh.primitive_cylinder_add(radius=0.00038, depth=1.0, vertices=6, location=(0, 0, 0))
    pr = bpy.context.object
    pr.data.materials.append(M["spark"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0005, depth=1.0, vertices=6, location=(0, 0, 0))
    pr2 = bpy.context.object
    pr2.data.materials.append(M["spark_hot"])
    pts, rots, scl = [], [], []
    pts2, rots2, scl2 = [], [], []
    for i in range(sparks):
        d = rand_unit(rnd, 0.55)
        dist = 0.003 + (rnd.random() ** 1.6) * 0.07
        ln = 0.004 + rnd.random() * 0.018 * (0.6 + dist * 12)
        cen = tip + d * (dist + ln / 2)
        q = d.to_track_quat("Z", "Y").to_euler()
        if dist < 0.02 and rnd.random() < 0.6:
            pts2.append(tuple(cen)); rots2.append(tuple(q)); scl2.append((1.0, 1.0, ln))
        else:
            pts.append(tuple(cen)); rots.append(tuple(q)); scl.append((1.0, 1.0, ln))
    objs.append(kit.scatter(pr, pts, rots, scl, name=name + "_sparks"))
    if pts2:
        objs.append(kit.scatter(pr2, pts2, rots2, scl2, name=name + "_sparks2"))
    lamp = kit.point(tuple(tip + Vector((0, -0.01, 0.004))), energy=float(kit.arg("fclamp", "1.2")), color=(1.0, 0.55, 0.2), radius=0.004)
    objs.append(lamp)
    adopt(root, objs)
    return root, tip


# ---------------------------------------------------------------- retirees
STYLES = [
    dict(name="Gus", h=1.04, w=0.92, belly=0.9, cardigan="A1855E", trousers="5B5954", skin="D19A78", hat="flatcap",
         hatcol="5C4A39", hair="ECE8E0", glasses=True, mustache=True, shirt="E9E4D8", shoes="3A2A20", num="9", arm=-1),
    dict(name="Lulu", h=0.94, w=1.12, belly=1.25, cardigan="7C3940", trousers="3E3C43", skin="E0AE8E", hat="curls",
         hatcol="DCD7DE", hair="DCD7DE", glasses=True, mustache=False, shirt="F0E9DC", shoes="2D2426", num="10", arm=1),
    dict(name="Marcel", h=1.0, w=1.04, belly=1.12, cardigan="4E6A53", trousers="786853", skin="C48A69", hat="beret",
         hatcol="2B3242", hair="ECE8E0", glasses=False, mustache=True, shirt="DCE3E6", shoes="3A2A20", num="10", arm=1),
]


def retiree(st):
    root = empty("Retiree_" + st["name"])
    objs = []
    S, Wd, bel = st["h"], st["w"], st["belly"]
    sm = {k: surf(st["name"] + k, srgb(st[k]), rough=0.75, var=0.1, vscale=8.0, bump=0.15, bscale=120.0, bdist=0.002)
          for k in ("cardigan", "trousers", "hatcol", "shoes", "shirt")}
    skin = surf(st["name"] + "skin", srgb(st["skin"]), rough=0.55, var=0.05, vscale=6.0, sss=0.15)
    hair = surf(st["name"] + "hair", srgb(st["hair"]), rough=0.8, var=0.08, vscale=20.0)
    dark = surf(st["name"] + "dark", srgb("1E1C1B"), rough=0.3, var=0.0)
    for sx in (-1, 1):
        objs.append(kit.sphere(loc=(sx * 0.1 * Wd, -0.04, 0.05), r=1, scale=(0.07, 0.135, 0.055), material=sm["shoes"], segments=20))
    leg_top = 0.74 * S
    for sx in (-1, 1):
        objs += limb((sx * 0.1 * Wd, 0.0, 0.08), (sx * 0.1 * Wd, 0.0, leg_top), 0.082 * min(Wd, 1.1), sm["trousers"],
                     r2=0.075 * min(Wd, 1.1), caps=False)
    objs.append(kit.sphere(loc=(0, 0, leg_top), r=1, scale=(0.2 * Wd, 0.15 * Wd, 0.13), material=sm["trousers"], segments=24))
    tz = leg_top + 0.33 * S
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
    for i in range(3):
        z = tz + 0.06 * S - i * 0.1 * S
        objs.append(kit.sphere(loc=(0, front_y(z) - 0.004, z), r=0.013, material=dark, segments=10))
    sh_z = tz + 0.27 * S
    neck0 = tz + 0.3 * S
    objs += limb((0, 0, neck0), (0, 0, neck0 + 0.07), 0.05, skin, caps=False)
    objs.append(kit.torus(loc=(0, 0, neck0 + 0.005), r1=0.06, r2=0.022, material=sm["shirt"]))
    hz = neck0 + 0.17
    hr = 0.118
    objs.append(kit.sphere(loc=(0, 0, hz), r=1, scale=(hr, hr * 0.95, hr * 1.06), material=skin, segments=32))
    objs.append(kit.sphere(loc=(0, -hr * 0.95, hz - 0.01), r=1, scale=(0.024, 0.026, 0.03), material=skin, segments=16))
    for sx in (-1, 1):
        objs.append(kit.sphere(loc=(sx * hr, 0.0, hz), r=1, scale=(0.018, 0.026, 0.036), material=skin, segments=12))
    if st["glasses"]:
        for sx in (-1, 1):
            o = kit.torus(loc=(sx * 0.043, -hr * 0.9, hz + 0.022), r1=0.03, r2=0.0055, rot=(rad(90), 0, 0), material=dark)
            objs.append(o)
        objs += limb((-0.014, -hr * 0.93, hz + 0.024), (0.014, -hr * 0.93, hz + 0.024), 0.004, dark, caps=False)
    if st["mustache"]:
        objs.append(kit.sphere(loc=(0, -hr * 0.93, hz - 0.042), r=1, scale=(0.05, 0.02, 0.016), material=hair, segments=16))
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
    # bras
    side = st["arm"]
    sh = Vector((side * 0.215 * Wd, 0.0, sh_z))
    el = Vector((side * 0.36 * Wd, -0.06, sh_z + 0.17 * S))
    hd = Vector((side * 0.33 * Wd, -0.1, sh_z + 0.38 * S))
    objs += limb(sh, el, 0.058, sm["cardigan"])
    objs += limb(el, hd, 0.05, sm["cardigan"], r2=0.045)
    objs.append(kit.sphere(loc=hd + Vector((0, 0, 0.02)), r=0.047, material=skin, segments=16))
    st_top = hd + Vector((0, -0.005, 0.12))
    objs += limb(hd - Vector((0, 0, 0.04)), st_top, 0.011, M["stick"], caps=False)
    cc = st_top + Vector((0, -0.01, 0.19))
    objs.append(kit.cube(loc=tuple(cc), size=(0.50, 0.02, 0.40), material=M["card"], bevel=0.008))
    objs.append(text_obj(st["name"] + "_num", st["num"], 0.38, M["ink"], loc=(cc.x, cc.y - 0.0115, cc.z - 0.008),
                         rot=(rad(90), 0, 0), offset=0.012))
    sh2 = Vector((-side * 0.215 * Wd, 0.0, sh_z))
    el2 = Vector((-side * 0.29 * Wd, -0.02, sh_z - 0.25 * S))
    hd2 = Vector((-side * 0.2 * Wd, 0.05, sh_z - 0.43 * S))
    objs += limb(sh2, el2, 0.058, sm["cardigan"])
    objs += limb(el2, hd2, 0.05, sm["cardigan"], r2=0.045)
    adopt(root, objs)
    return root, cc


# ---------------------------------------------------------------- explosion
def explosion(E, s=1.0, seed=3):
    rnd = random.Random(seed)
    E = Vector(E)
    fire_p = [puff_proto(f"FireP{i}", M["fire"], i + 1, 3, 0.4) for i in range(3)]
    dust_p = [puff_proto(f"DustP{i}", M["dust"], i + 11, 3, 0.45) for i in range(3)]
    smoke_p = [puff_proto(f"SmokeP{i}", M["smoke"], i + 21, 3, 0.45) for i in range(2)]
    objs = []

    def cloud(protos, n, center, rad_xyz, smin, smax, name, flat=1.0):
        pts, rots, scl = [], [], []
        for i in range(n):
            v = rand_unit(rnd)
            k = rnd.random() ** 0.5
            p = Vector(center) + Vector((v.x * rad_xyz[0], v.y * rad_xyz[1], v.z * rad_xyz[2])) * k
            pts.append(tuple(p))
            rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
            sz = rnd.uniform(smin, smax)
            scl.append((sz, sz, sz * flat))
        return scatter_multi(protos, pts, rots, scl, name)

    fc = E + Vector((0, 0, 13.0 * s))
    objs += cloud(fire_p, 34, fc, (10.0 * s, 10.0 * s, 8.0 * s), 3.4 * s, 6.8 * s, "Fireball")
    objs += cloud(smoke_p, 14, fc + Vector((1.5 * s, 1 * s, 9.5 * s)), (7 * s, 6 * s, 5 * s), 3.0 * s, 5.5 * s, "SootTop")
    # tige du champignon (taille de guepe au milieu)
    pts, rots, scl = [], [], []
    for i in range(56):
        z = rnd.uniform(14 * s, 44 * s)
        t = (z / s - 14) / 30.0
        waist = 4.2 - 2.0 * math.sin(math.pi * min(1, max(0, t)))
        rr = waist * s * rnd.random() ** 0.6
        a = rnd.uniform(0, 6.283)
        pts.append((E.x + math.cos(a) * rr + 0.08 * z, E.y + math.sin(a) * rr, E.z + z))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(3.0, 5.0) * s
        scl.append((sz, sz, sz))
    objs += scatter_multi(dust_p, pts, rots, scl, "Stem")
    # chapeau : tore qui s'enroule + dome
    pts, rots, scl = [], [], []
    cx, cz = E.x + 3.5 * s, E.z + 47 * s
    for i in range(130):
        a = rnd.uniform(0, 6.283)
        b = rnd.uniform(0, 6.283)
        R0, r0 = 11.0 * s, 5.0 * s
        rr = R0 + r0 * math.cos(b) * rnd.uniform(0.7, 1.0)
        z = cz + r0 * 0.8 * math.sin(b)
        pts.append((cx + math.cos(a) * rr, E.y + math.sin(a) * rr * 0.9, z))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(2.6, 4.4) * s
        scl.append((sz, sz, sz * 0.85))
    for i in range(16):
        a = rnd.uniform(0, 6.283)
        rr = rnd.uniform(0, 8) * s
        pts.append((cx + math.cos(a) * rr, E.y + math.sin(a) * rr, cz + rnd.uniform(3, 6) * s))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(4.0, 6.0) * s
        scl.append((sz, sz, sz * 0.8))
    objs += scatter_multi(dust_p, pts, rots, scl, "Cap")
    # anneau de poussiere au sol
    pts, rots, scl = [], [], []
    for i in range(80):
        a = rnd.uniform(0, 6.283)
        rr = rnd.uniform(14, 30) * s
        pts.append((E.x + math.cos(a) * rr, E.y + math.sin(a) * rr, E.z + rnd.uniform(0.5, 3.5) * s))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(2.4, 5.0) * s
        scl.append((sz * 1.2, sz * 1.2, sz * 0.65))
    objs += scatter_multi(dust_p, pts, rots, scl, "GroundRing")
    # onde de choc
    ring = kit.torus(loc=tuple(E + Vector((0, 0, 9 * s))), r1=27 * s, r2=0.55 * s, rot=(rad(4), rad(-3), 0), material=M["shock"])
    ring.scale = (1, 1, 0.5)
    objs.append(ring)
    # debris
    conc = [kit.chunk(f"DebC{i}", M["concrete"], size=0.6, seed=i + 40) for i in range(3)]
    plate = kit.cube(size=(1.4, 0.9, 0.08), material=M["crane_y"])
    bolt = kit.cube(size=(0.25, 0.25, 0.4), material=M["steel"], bevel=0.03)
    protos = conc + [plate, bolt]
    pts, rots, scl = [], [], []
    for i in range(170):
        v = rand_unit(rnd, 0.9)
        dist = rnd.uniform(10, 58) * s
        p = fc + v * dist
        if p.z < E.z + 3:
            p.z = E.z + 3 + rnd.uniform(0, 6)
        pts.append(tuple(p))
        rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        sz = rnd.uniform(0.5, 1.6) * s
        scl.append((sz, sz, sz))
    objs += scatter_multi(protos, pts, rots, scl, "Debris")
    # trainees de fumee : arcs balistiques, fines pres du debris, larges et diffuses vers l'origine
    trail_p = [puff_proto(f"TrailP{i}", M["trail"], i + 31, 2, 0.3) for i in range(2)]
    pts, rots, scl = [], [], []
    NT = 18
    for i in range(12):
        a = rnd.uniform(-1.0, 1.0)
        u = (RGT * a + FWD * rnd.uniform(-0.5, 0.5) + Vector((0, 0, rnd.uniform(0.45, 1.25)))).normalized()
        dist = rnd.uniform(26, 50) * s
        drop = rnd.uniform(0.22, 0.42) * dist

        def Pt(tau):
            return fc + u * (dist * tau) - Vector((0, 0, drop * tau * tau))
        head = Pt(1.0)
        if head.z < E.z + 8 * s:
            continue
        for k in range(NT):
            tau = 1.0 - 0.58 * (k / (NT - 1)) ** 1.5
            j = 3.0 * (1.0 - tau) * s
            q = Pt(tau) + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25))) * j
            pts.append(tuple(q))
            rots.append((rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
            sz = (0.3 + 2.0 * (1.0 - tau)) * s
            scl.append((sz, sz, sz))
        objs.append(kit.cube(loc=tuple(head), size=(1.0 * s, 0.8 * s, 0.6 * s), rot=(rnd.random(), rnd.random(), rnd.random()), material=M["steel"]))
    objs += scatter_multi(trail_p, pts, rots, scl, "Trails")
    # etincelles / braises
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=1.0, vertices=6, location=(0, 0, 0))
    sp = bpy.context.object
    sp.data.materials.append(M["ember_x"])
    pts, rots, scl = [], [], []
    for i in range(130):
        v = rand_unit(rnd, 0.5)
        dist = rnd.uniform(9, 34) * s
        p = fc + v * dist
        pts.append(tuple(p))
        rots.append(tuple(v.to_track_quat("Z", "Y").to_euler()))
        scl.append((0.7 * s, 0.7 * s, rnd.uniform(0.6, 2.0) * s))
    objs.append(kit.scatter(sp, pts, rots, scl, name="Embers"))
    # toilettes de chantier qui decollent
    mb = MB()
    mb.box((0, 0, 0), (1.25, 1.25, 2.3), 0)
    mb.box((0, 0, 1.22), (1.35, 1.35, 0.14), 1)
    mb.box((0, -0.64, 0.1), (0.9, 0.03, 1.9), 0)
    toilet = mb.build("FlyingToilet", [M["toilet"], M["white"]], bevel=0.05)
    tp = fc + Vector((-15 * s, -4 * s, 27 * s))
    toilet.location = tp
    toilet.rotation_euler = (rad(35), rad(-25), rad(20))
    toilet.scale = (s, s, s)
    objs.append(toilet)
    lamp = kit.point(tuple(fc), energy=float(kit.arg("xlamp", "0.6e6")) * s * s, color=(1.0, 0.5, 0.18), radius=6 * s)
    objs.append(lamp)
    return objs, fc


# ---------------------------------------------------------------- layout
make_materials()
M["crane_hero"] = surf("CraneHero", srgb("D9860A"), rough=0.5, var=0.12, vscale=0.3)
M["giant"] = hero_paint("GiantYellow", srgb("EDB50E"), srgb("F8CC34"), srgb("9A5522"), srgb("8E8A84"), srgb("5A4632"))

# ---------------------------------------------------------------- composition
# Trois esquisses (scratchpad/keyart/noise_complaint/sketches_ABC.py, comp=A|B|C) :
#  A - cote rue, le long de la palissade : le mur cache tout le chantier, retraites minuscules.
#  B - au ras du sol au pied d'une grue geante, le petard scotche sur sa patte : la plus forte.
#  C - scene frontale : pancartes lisibles mais image statique, le petard se perd au bord du cadre.
# Retenue : B (petard minuscule contre patte de grue geante, lisible en vignette), enrichie de C :
# la palissade de face au plan moyen, les retraites qui depassent avec leurs pancartes.
CAM = dict(loc=(0.0, 8.0, float(kit.arg("cz", "1.7"))),
           target=(-2.4, -30.0, float(kit.arg("tz", "9.8"))),
           lens=float(kit.arg("lens", "28")), fstop=float(kit.arg("fstop", "9")))
HY = float(kit.arg("hy", "1.5"))
cam_loc = Vector(CAM["loc"])
tgt = Vector(CAM["target"])
FWD = Vector((tgt.x - cam_loc.x, tgt.y - cam_loc.y, 0.0)).normalized()
RGT = Vector((FWD.y, -FWD.x, 0.0))
ANG0 = math.atan2(FWD.y, FWD.x)


def fpos(d, l, z=0.0):
    p = cam_loc + FWD * d + RGT * l
    return Vector((p.x, p.y, z))


def yaw_to_cam(p):
    d = cam_loc - Vector((p[0], p[1], cam_loc.z))
    return math.atan2(d.x, -d.y)


# ------- sol
site = kit.plane(loc=(0, 0, 0), size=1.0, material=M["dirt"], name="SiteGround")
site.scale = (3000, 3000, 1)
street = kit.plane(loc=(0, HY - 5.0, 0.01), size=1.0, material=M["asphalt"], name="Street")
street.scale = (700, 9.6, 1)

# ------- palissades : celle des retraites (face a la camera) et celle d'en face, de l'autre cote de la rue
PX0, PX1 = float(kit.arg("px0", "3.5")), float(kit.arg("px1", "0.3"))
near, t_near, nf_near = hoarding("HoardNear", (90.0, HY), (-90.0, HY), h=1.8, seed=3,
                                 calm=(90.0 - PX0 - 0.6, 90.0 - PX1 + 0.6), braces=False)
hoarding("HoardFar", (300.0, HY - 10.0), (-300.0, HY - 10.0), h=2.0, seed=5, alt=0.4)
poster("Poster", (90.0, HY), t_near, nf_near, 90.0 - PX0, 90.0 - PX1, 0.22, 1.62, "COMING SOON", tsize=0.36)

# ------- retraites derriere la palissade, perches sur des caisses
RET_Z = float(kit.arg("retz", "0.85"))
RET_D = float(kit.arg("retd", "7.2"))
RET_L = [float(v) for v in kit.arg("retl", "-3.35,-2.3,-1.1").split(",")]
cards = []
for st, l in zip(STYLES, RET_L):
    p = fpos(RET_D, l)
    p.y = HY - 0.72
    root, cc = retiree(st)
    root.location = (p.x, p.y, RET_Z)
    root.rotation_euler = (0, 0, yaw_to_cam(p) + RND.uniform(-0.12, 0.12))
    kit.cube(loc=(p.x, p.y, RET_Z / 2), size=(0.62, 0.5, RET_Z), rot=(0, 0, RND.uniform(-0.3, 0.3)), material=M["wood"], bevel=0.01)
    cards.append((root, cc))

# ------- panneau municipal de decibels, de l'autre cote de la rue
SG = fpos(float(kit.arg("sgd", "14.0")), float(kit.arg("sgl", "-5.6")))
sign_root, sign_face, sW, sH = led_sign("NoiseSign", pole_h=float(kit.arg("sgh", "4.9")))
sign_root.location = (SG.x, HY - 8.4, 0)
sign_root.rotation_euler = (0, 0, yaw_to_cam(sign_root.location))

# ------- la grue geante au premier plan, le petard scotche sur sa patte
CH_D, CH_A, PHI = float(kit.arg("chd", "1.3")), float(kit.arg("cha", "22")), rad(float(kit.arg("phi", "32")))
ch = cam_loc + Vector((math.cos(ANG0 - rad(CH_A)), math.sin(ANG0 - rad(CH_A)), 0)) * CH_D
ch.z = 0.0
GH = 1.0
gthick = float(kit.arg("gthick", "1.3"))
E1 = FWD * math.cos(PHI) + RGT * math.sin(PHI)
E2 = -FWD * math.sin(PHI) + RGT * math.cos(PHI)
G_YAW = math.atan2(E1.y, E1.x)
gcenter = ch + E1 * GH + E2 * GH
gc = crane_mesh("GiantCrane", M["giant"], mast_h=70.0, jib=60.0, cjib=18.0, base=False, w=2.0 * GH, thick=gthick, seg=2.5)
GZ0 = float(kit.arg("gz0", "-1.0"))
gc.location = (gcenter.x, gcenter.y, GZ0)
gc.rotation_euler = (0, 0, G_YAW)
kit.cube(loc=(gcenter.x, gcenter.y, -0.18), size=(5.6, 5.6, 0.86), rot=(0, 0, G_YAW), material=M["concrete"], bevel=0.05, name="GiantFooting")
hw = 0.12 * gthick * math.cos(math.pi / 4)
for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    pc = gcenter + E1 * (a * GH) + E2 * (b * GH)
    kit.cube(loc=(pc.x, pc.y, 0.28), size=(0.62, 0.62, 0.07), rot=(0, 0, G_YAW), material=M["steel"], bevel=0.008)
# eclisses boulonnees a la jonction des troncons, sur la membrure du premier plan
for zj in (GZ0 + 2.5, GZ0 + 5.0):
    face = ch - E1 * (hw + 0.012)
    kit.cube(loc=(face.x, face.y, zj), size=(0.3, 0.024, 0.42), rot=(0, 0, G_YAW + math.pi / 2), material=M["giant"], bevel=0.004)
    for (u, v) in ((-0.09, -0.13), (0.09, -0.13), (-0.09, 0.13), (0.09, 0.13)):
        bp = face - E1 * 0.016 + E2 * u
        o = kit.cylinder(loc=(bp.x, bp.y, zj + v), r=0.022, depth=0.03, material=M["galva"], verts=6)
        o.rotation_euler = Vector((-E1.x, -E1.y, 0)).to_track_quat("Z", "Y").to_euler()
hb = MB()
hb.box((0, 0, 3.6), (2 * hw + 0.008, 2 * hw + 0.008, 6.7), 0)
hero = hb.build("HeroChord", [M["giant"]], bevel=0.016, segs=3)
hero.location = (ch.x, ch.y, 0.25)
hero.rotation_euler = (0, 0, G_YAW)
hw = hw + 0.004
for zg in (GZ0 + 2.5,):
    for dirv in (E1, E2):
        gp = ch + dirv * (hw + 0.1)
        g = kit.cube(loc=(gp.x, gp.y, zg + 0.05), size=(0.26, 0.016, 0.34), material=M["giant"], bevel=0.004)
        g.rotation_euler = (0, 0, math.atan2(dirv.y, dirv.x))
bplate = kit.cube(loc=(ch.x, ch.y, 0.3), size=(0.5, 0.5, 0.05), material=M["steel"], bevel=0.006)
bplate.rotation_euler = (0, 0, G_YAW)
FC_Z = float(kit.arg("fcz", "1.78"))
fface = ch - E1 * hw
fc_root, fc_tip = firecracker("Firecracker", post_w=2 * hw)
fc_root.location = (fface.x, fface.y, FC_Z)
fc_root.rotation_euler = (0, 0, math.atan2(-E1.x, E1.y))
SPRAY = kit.arg("spray", "1") == "1"
if SPRAY:
    rnd_s = random.Random(12)
    spray_m = surf("SprayWhite", srgb("F2F0EA"), rough=0.8, var=0.06, vscale=40.0)
    over_m = surf("SprayOver", srgb("F2F0EA"), rough=0.85, var=0.0, alpha=0.28)
    for (wid, mt, dy) in ((0.009, spray_m, -0.0009), (0.02, over_m, -0.0006)):
        verts, faces = [], []
        n = 64
        a0 = rad(rnd_s.uniform(60, 100))
        sweep = rad(372)
        R0 = 0.074
        for k in range(n + 1):
            a = a0 + sweep * k / n
            rr = R0 * (1 + 0.05 * math.sin(3 * a + 1.3) + 0.025 * math.sin(7 * a))
            w = wid * (0.75 + 0.5 * math.sin(math.pi * k / n))
            cx, cz = math.cos(a), math.sin(a) * 1.62
            verts.append(((rr - w / 2) * cx, dy, (rr - w / 2) * cz))
            verts.append(((rr + w / 2) * cx, dy, (rr + w / 2) * cz))
        for k in range(n):
            faces.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
        me = bpy.data.meshes.new("Spray")
        me.from_pydata(verts, [], faces)
        me.materials.append(mt)
        so = link(bpy.data.objects.new("Spray", me))
        so.parent = fc_root
        so.location = (0.0, 0.0, 0.072)
bpy.context.view_layer.update()
fc_world = fc_root.matrix_world @ fc_tip

# ------- la grue de 80 m qui bascule, l'explosion a son pied
XS = float(kit.arg("xs", "1.1"))
E = fpos(float(kit.arg("xd", "205")), float(kit.arg("xl", "0")))
tilt_dir = math.atan2(RGT.y, RGT.x) - rad(float(kit.arg("tdir", "15")))
big = crane_mesh("BigCrane", M["crane_hero"], mast_h=70.0, jib=62.0, cjib=19.0, base=False, hook_drop=14.0,
                 thick=float(kit.arg("thick", "3.0")))
tilt_axis = Vector((-math.sin(tilt_dir), math.cos(tilt_dir), 0))
big.matrix_world = (Matrix.Translation(E + Vector((0, 0, 1.0))) @ Matrix.Rotation(rad(float(kit.arg("tilt", "24"))), 4, tilt_axis)
                    @ Matrix.Rotation(tilt_dir + rad(float(kit.arg("jyaw", "-35"))), 4, "Z"))
kit.cube(loc=tuple(E + Vector((0, 0, 0.5))), size=(5.5, 5.5, 1.2), rot=(rad(6), rad(-9), rad(20)), material=M["concrete"], name="CrackedFoot")
xobjs, fire_c = explosion(E, s=XS)

# ------- le reste du chantier, place par rapport a l'axe de la camera
for i, (d, l, yr, hgt, mt) in enumerate([
        (330, -125, 30, 58, "crane_o"), (430, 150, 160, 72, "crane_y"), (540, -30, -20, 64, "crane_y"),
        (660, 95, 80, 70, "crane_o"), (300, -235, 200, 50, "crane_y"), (270, 215, 120, 55, "crane_o"),
        (780, -210, 45, 60, "crane_y"), (900, 40, 110, 66, "crane_o")]):
    cm = crane_mesh(f"Crane{i}", M[mt], mast_h=hgt, jib=50.0, cjib=16.0)
    p = fpos(d, l)
    cm.location = (p.x, p.y, 0)
    cm.rotation_euler = (0, 0, ANG0 + rad(yr))
for i, (d, l, yr, nx, ny, fl, net) in enumerate([
        (120, -70, 12, 5, 3, 7, True), (175, 75, -15, 4, 3, 9, True), (260, -160, 25, 4, 4, 6, False),
        (330, 30, 5, 5, 3, 11, True), (95, 120, 30, 3, 3, 4, True)]):
    p = fpos(d, l)
    unfinished_building(f"Build{i}", (p.x, p.y, 0), ANG0 + math.pi / 2 + rad(yr), nx=nx, ny=ny, floors=fl, seed=i + 2, net=net)
rc = fpos(250, -60)
ramp_to_nowhere("Ramp", (rc.x, rc.y, 0), R0=130.0, a0=math.degrees(ANG0) + 120.0, a1=math.degrees(ANG0) + 175.0, z0=4.0, z1=17.0)
for i, (kind, d, l, yr) in enumerate([("exc", 45, -18, 140), ("load", 62, 30, 30), ("mix", 88, -48, -30), ("dump", 70, 58, 70),
                                       ("exc", 120, 12, -30), ("load", 140, -95, 200), ("dump", 155, 85, 10)]):
    p = fpos(d, l)
    yaw = ANG0 + rad(yr)
    if kind == "exc":
        machine_excavator(f"M{i}", (p.x, p.y, 0), yaw, M["mach_y"], slew=0.6, lift=0.5)
    elif kind == "load":
        machine_loader(f"M{i}", (p.x, p.y, 0), yaw, M["mach_y"])
    elif kind == "mix":
        machine_mixer(f"M{i}", (p.x, p.y, 0), yaw)
    else:
        machine_dumper(f"M{i}", (p.x, p.y, 0), yaw, M["mach_o"])
for i, (d, l, yr, hgt, mt) in enumerate([
        (150, -95, 20, 52, "crane_o"), (235, -42, -60, 60, "crane_y"), (175, 62, 70, 46, "crane_o"),
        (265, 112, 140, 62, "crane_y"), (125, 88, -10, 40, "crane_y"), (355, -150, 100, 58, "crane_o"),
        (430, 22, 30, 68, "crane_y"), (215, -185, 170, 54, "crane_y")]):
    cm = crane_mesh(f"CraneMid{i}", M[mt], mast_h=hgt, jib=46.0, cjib=15.0, thick=1.5)
    p = fpos(d, l)
    cm.location = (p.x, p.y, 0)
    cm.rotation_euler = (0, 0, ANG0 + rad(yr))
p = fpos(105, 50)
site_huts("Huts", (p.x, p.y, 0), ANG0 + rad(15))
for i, (d, l, r, h, mt) in enumerate([(75, -40, 9, 6, "sand"), (130, 40, 12, 8, "gravel"), (95, 95, 10, 7, "sand"),
                                      (190, -110, 16, 11, "sand")]):
    p = fpos(d, l)
    heap(f"Heap{i}", (p.x, p.y, 0), r, h, M[mt], seed=i)
# premier plan cote chantier : gravats, cones, bidons
conc = M["concrete"]
rub = [kit.chunk(f"Rub{i}", conc, size=0.12, seed=60 + i) for i in range(3)]
rc0 = fpos(5.5, -1.0)
pts, rots, scl = kit.box_points(420, center=(rc0.x, rc0.y, 0.02), extent=(6.0, 3.2, 0.0), scale=(0.4, 1.6), seed=8)
scatter_multi(rub, pts, rots, scl, "Rubble")
for (d, l) in ((7.1, -4.6), (7.3, 3.4), (6.6, 5.2)):
    p = fpos(d, l)
    o = kit.cone(loc=(p.x, p.y, 0.36), r1=0.18, r2=0.03, depth=0.7, material=M["cone"], verts=24)
    kit.cube(loc=(p.x, p.y, 0.02), size=(0.42, 0.42, 0.04), material=M["cone"], bevel=0.01)
# (les bidons traversaient la palissade au bas du cadre : retires)

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(0, 0, 0))
mote = bpy.context.object
mote.data.materials.append(emit_mat("Mote", (1.0, 0.78, 0.5), float(kit.arg("motes", "1.4"))))
mp = fpos(5.2, -0.5, 2.2)
pts, rots, scl = kit.box_points(int(kit.arg("nmotes", "0")) or 1, center=tuple(mp), extent=(2.6, 3.2, 1.4), scale=(0.003, 0.008), seed=21)
if int(kit.arg("nmotes", "0")) > 0:
    kit.scatter(mote, pts, rots, scl, name="Motes")
else:
    kit.hide(mote)

# ------- lumiere
SUN_REL, SUN_EL = float(kit.arg("sunrel", "55")), float(kit.arg("sunel", "9"))
sd = Vector((math.cos(ANG0 - rad(SUN_REL)), math.sin(ANG0 - rad(SUN_REL)), 0))
az_c = math.degrees(math.atan2(sd.x, sd.y))
sun_dir = Vector((sd.x * math.cos(rad(SUN_EL)), sd.y * math.cos(rad(SUN_EL)), math.sin(rad(SUN_EL))))
msun = kit.sun(rot=(rad(90 - SUN_EL), 0, rad(180 - az_c)), energy=float(kit.arg("sun", "4.0")), color=(1.0, 0.72, 0.44), angle=1.2)
msun.data.specular_factor = float(kit.arg("sunspec", "0.5"))
sky_world(sun_dir, [(0.0, srgb("FFC062")), (0.05, srgb("F79448")), (0.14, srgb("E07F5E")), (0.28, srgb("8A86A6")),
                    (0.5, srgb("4F74A6")), (0.8, srgb("2F5288"))], strength=float(kit.arg("sky", "0.75")), glow=(1.0, 0.7, 0.36),
          glow_amt=1.5, glow_pow=12.0, halo_amt=0.35, halo_pow=3.0)
FOG = float(kit.arg("fog", "0.0007"))
if FOG > 0:
    # nappe de poussiere doree au ras du chantier, seulement au loin (le ciel du titre reste net)
    fcn = fpos(360, 0)
    fogo = kit.fog(FOG, (1.0, 0.76, 0.48), anisotropy=0.6, center=(fcn.x, fcn.y, 16), size=(1500, 620, 32))
    fogo.rotation_euler = (0, 0, ANG0)

FILL = float(kit.arg("fill", "1.0"))
if FILL > 0:
    fd = Vector((math.cos(ANG0 + rad(140)), math.sin(ANG0 + rad(140)), 0))
    faz = math.degrees(math.atan2(fd.x, fd.y))
    fsun = kit.sun(rot=(rad(90 - 24), 0, rad(180 - faz)), energy=FILL, color=(1.0, 0.86, 0.72), angle=3.0)
    fsun.data.specular_factor = 0.0
KEY = float(kit.arg("key", "350"))
if KEY > 0:
    kp = fpos(-1.5, -7.0, 5.5)
    karea = kit.area(tuple(kp), tuple(fpos(6.0, -1.0, 1.8)), size=5.0, energy=KEY, color=(1.0, 0.86, 0.7))
    karea.data.specular_factor = 0.35

# ------- camera
cam = kit.camera(CAM["loc"], CAM["target"], lens=CAM["lens"])
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (fc_world - cam_loc).length
cam.data.dof.aperture_fstop = CAM["fstop"]


# ------- post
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
        # les passes Mist et Depth ne sont pas anticrenelees : au bord flou des nuages, les pixels classes
        # "ciel" sortaient sans brume (points sombres). Max(facteur, facteur flou) referme ces trous.
        bh = g.nodes.new("CompositorNodeBlur")
        bsz = max(1, round(float(kit.arg("mistblur", "4")) * SCN.render.resolution_percentage / 100.0))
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
        if kit.arg("dbgpass", ""):
            cc = g.nodes.new("CompositorNodeCombineColor")
            g.links.new(rl.outputs["Mist"], cc.inputs[0])
            g.links.new(lt.outputs[0], cc.inputs[1])
            g.links.new(cc.outputs[0], outn.inputs[0])
            print("DBGPASS mist->R, depthmask->G")
            return
    SAT, CON = float(kit.arg("sat", "1.06")), float(kit.arg("con", "6.0"))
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


post2(bloom=float(kit.arg("bloom", "0.55")), threshold=float(kit.arg("thr", "2.5")), vignette=0.3,
      mist=dict(start=20.0, depth=600.0, amount=float(kit.arg("mist", "0.6")), color=srgb("EDB677")))

# ------- reperes de cadrage (x, y en fraction de l'image, 0,0 = bas gauche)
if DEBUG:
    bpy.context.view_layer.update()

    def proj(p):
        v = world_to_camera_view(SCN, SCN.camera, Vector(p))
        return "(%.2f, %.2f, d=%.1f)" % (v.x, v.y, v.z)
    print("FRAME fire", proj(fire_c), "foot", proj(E))
    print("FRAME crane_top", proj(big.matrix_world @ Vector((0, 0, 80))), "jib_tip", proj(big.matrix_world @ Vector((63, 0, 71))),
          "cjib_end", proj(big.matrix_world @ Vector((-20, 0, 71))))
    print("FRAME sign", proj(sign_root.matrix_world @ Vector(sign_face)))
    for (r, cc) in cards:
        print("FRAME card", r.name, proj(r.matrix_world @ cc))
    print("FRAME firecracker", proj(fc_world), "chord_base", proj(ch), "chord_top", proj(ch + Vector((0, 0, 8))))
    print("FRAME poster", proj(Vector(((PX0 + PX1) / 2, HY + 0.03, 1.4))), "hoard_top", proj(Vector((0.0, HY, 1.8))))
    PROBE = kit.arg("probe", "")
    if PROBE:
        # rayon depuis la camera a travers un point de l'image (x, y en fraction, 0,0 = bas gauche)
        dg = bpy.context.evaluated_depsgraph_get()
        camo = SCN.camera
        fr = [camo.matrix_world @ v for v in camo.data.view_frame(scene=SCN)]  # tr, br, bl, tl
        for pr in PROBE.split(";"):
            px, py = (float(t) for t in pr.split(","))
            top = fr[3].lerp(fr[0], px)
            bot = fr[2].lerp(fr[1], px)
            target = bot.lerp(top, py)
            o = camo.matrix_world.translation
            hit, loc, nor, idx, ob, mw = SCN.ray_cast(dg, o, (target - o).normalized())
            mname = None
            if hit and ob is not None and ob.type == "MESH" and ob.data.polygons and idx < len(ob.data.polygons):
                mi = ob.data.polygons[idx].material_index
                mname = ob.material_slots[mi].material.name if mi < len(ob.material_slots) and ob.material_slots[mi].material else None
            print("PROBE", pr, hit, ob.name if ob else None, mname, tuple(round(c, 2) for c in loc), "d=%.2f" % ((loc - o).length if hit else -1))

TCOL = srgb(kit.arg("tcol", "FF8A1C"))
kit.render_keyart(kit.out_path(), "NOISE COMPLAINT", sub="Thirty years of roadworks. One firecracker. Make it stop.",
                  pos=(float(kit.arg("ttx", "0.3")), float(kit.arg("tty", "0.86"))), height=float(kit.arg("tth", "0.105")),
                  color=TCOL, outline=(0.03, 0.02, 0.02), outline_w=0.06, weight=0.03, sub_height=0.033)
