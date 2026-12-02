# STOMPWAY - key art. Blender 5.2, EEVEE, kit maison.
# Usage : render.sh stompway.py sortie.png [pct=.. samples=.. comp=A|B|C title=0|1]
import sys, math, random, time
sys.path.insert(0, "/Users/simonpaterlo/Downloads/Jeu Claude/PreProd/keyart/tools")
import kit
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler, noise

T0 = time.time()
COMP = kit.arg("comp", "A")
WITH_TITLE = kit.arg("title", "1") == "1"


def farg(name, default):
    v = kit.arg(name)
    return float(v) if v is not None else default


def varg(name, default):
    v = kit.arg(name)
    return tuple(float(t) for t in v.split(",")) if v else default


sc = kit.setup(res=(1920, 1080), samples=64, look=kit.arg("look", "AgX - Punchy"), exposure=farg("exp", 0.0), seed=11)


# ------------------------------------------------------------------ utilitaires
def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def log(*a):
    print("[stompway %.1fs]" % (time.time() - T0), *a)


# ------------------------------------------------------------------ materiaux
def add_aov(nt, name, value=1.0):
    ao = nt.nodes.new("ShaderNodeOutputAOV")
    try:
        ao.aov_name = name
    except Exception:
        ao.name = name
    ao.inputs["Value"].default_value = value


def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, coat=0.0, emission=None, strength=0.0,
               inst=None, aov=None, coat_rough=0.04, spec=None):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    if inst:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_type = "INSTANCER"
        at.attribute_name = inst
        nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if spec is not None:
        b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = coat_rough
    if emission is not None:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = strength
    if aov:
        add_aov(nt, aov)
    return m


def noise_color_mat(name, c0, c1, scale=0.3, detail=3.0, rough=0.9, bump=0.08, bump_scale=30.0, p0=0.3, p1=0.7):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = detail
    r1 = nt.nodes.new("ShaderNodeValToRGB")
    e = r1.color_ramp.elements
    e[0].position, e[0].color = p0, (*c0, 1)
    e[1].position, e[1].color = p1, (*c1, 1)
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], r1.inputs["Fac"])
    nt.links.new(r1.outputs["Color"], b.inputs["Base Color"])
    if bump > 0:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = bump_scale
        n2.inputs["Detail"].default_value = 2.0
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def field_mat():
    """Patchwork de champs d'ete (cellules de Voronoi), variations de teinte."""
    m = bpy.data.materials.new("Fields")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 0.0055
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    cols = [(0.0, "#d9b75f"), (0.18, "#e6cd8a"), (0.34, "#a9ab5e"), (0.50, "#8ea24c"),
            (0.64, "#c5a46f"), (0.78, "#dcc072"), (0.9, "#9caf58")]
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = cols[0][0], (*lin(cols[0][1]), 1)
    els[1].position, els[1].color = cols[-1][0], (*lin(cols[-1][1]), 1)
    for p, c in cols[1:-1]:
        e = els.new(p)
        e.color = (*lin(c), 1)
    nt.links.new(sep.outputs[0], ramp.inputs["Fac"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.05
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    # rangs : texture d'ondes tournee selon une valeur aleatoire par parcelle
    ang = nt.nodes.new("ShaderNodeMath")
    ang.operation = "MULTIPLY"
    ang.inputs[1].default_value = 3.1416
    nt.links.new(sep.outputs[1], ang.inputs[0])
    vrot = nt.nodes.new("ShaderNodeVectorRotate")
    vrot.rotation_type = "Z_AXIS"
    nt.links.new(tc.outputs["Object"], vrot.inputs["Vector"])
    nt.links.new(ang.outputs[0], vrot.inputs["Angle"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = farg("rows", 0.05)
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(vrot.outputs[0], wave.inputs["Vector"])
    wr = nt.nodes.new("ShaderNodeValToRGB")
    wr.color_ramp.elements[0].color = (0.86, 0.86, 0.84, 1)
    wr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(wave.outputs["Fac"], wr.inputs["Fac"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].color = (0.82, 0.82, 0.8, 1)
    vr.color_ramp.elements[1].color = (1.08, 1.06, 1.0, 1)
    nt.links.new(nz.outputs["Fac"], vr.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mx.inputs[6])
    nt.links.new(vr.outputs["Color"], mx.inputs[7])
    mx2 = nt.nodes.new("ShaderNodeMix")
    mx2.data_type = "RGBA"
    mx2.blend_type = "MULTIPLY"
    mx2.inputs[0].default_value = 1.0
    nt.links.new(mx.outputs[2], mx2.inputs[6])
    nt.links.new(wr.outputs["Color"], mx2.inputs[7])
    nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def blob_mat(strength=0.6):
    m = bpy.data.materials.new("Blob")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 0.7
    nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.use_clamp = True
    mul.inputs[1].default_value = strength
    nt.links.new(pw.outputs[0], mul.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (0.01, 0.012, 0.02, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(df.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


# ------------------------------------------------------------------ maillages (bmesh)
def tbox(bm, x0, x1, y0, y1, z0, z1, mi, top=None):
    """Boite de (x0,y0,z0) a (x1,y1,z1) ; top=(x0,x1,y0,y1) de la face superieure (biseaux de forme)."""
    if top is None:
        top = (x0, x1, y0, y1)
    tx0, tx1, ty0, ty1 = top
    b = [bm.verts.new(v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]
    t = [bm.verts.new(v) for v in ((tx0, ty0, z1), (tx1, ty0, z1), (tx1, ty1, z1), (tx0, ty1, z1))]
    for f in ((b[3], b[2], b[1], b[0]), (t[0], t[1], t[2], t[3]), (b[0], b[1], t[1], t[0]),
              (b[1], b[2], t[2], t[1]), (b[2], b[3], t[3], t[2]), (b[3], b[0], t[0], t[3])):
        bm.faces.new(f).material_index = mi
    return b + t


def sbox(bm, xa, xb, y0, y1, z0, z1, mi, top=None):
    """Paire symetrique en x (xa < xb, cote positif)."""
    v1 = tbox(bm, xa, xb, y0, y1, z0, z1, mi, top)
    tm = None if top is None else (-top[1], -top[0], top[2], top[3])
    return v1 + tbox(bm, -xb, -xa, y0, y1, z0, z1, mi, tm)


def _set_mi(res, mi):
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def rbox(bm, center, size, rot=(0, 0, 0), mi=0):
    M = Matrix.Translation(center) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    _set_mi(bmesh.ops.create_cube(bm, size=1.0, matrix=M), mi)


def cyl(bm, center, r, depth, mi, seg=14, axis="X", r2=None, M0=None):
    if axis == "X":
        R = Matrix.Rotation(math.pi / 2, 4, "Y")
    elif axis == "Y":
        R = Matrix.Rotation(math.pi / 2, 4, "X")
    else:
        R = Matrix.Identity(4)
    M = Matrix.Translation(center) @ R
    if M0 is not None:
        M = M0 @ M
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                                radius2=(r if r2 is None else r2), depth=depth, matrix=M)
    _set_mi(res, mi)


def ball(bm, center, r, mi, seg=12, scale=(1, 1, 1)):
    M = Matrix.Translation(center) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    _set_mi(bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r, matrix=M), mi)


def capsule(bm, p0, p1, r0, r1, mi, seg=12, caps=True):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    _set_mi(bmesh.ops.create_cone(bm, cap_ends=False, segments=seg, radius1=r0, radius2=r1, depth=d.length, matrix=M), mi)
    if caps:
        ball(bm, p0, r0, mi, seg)
        ball(bm, p1, r1, mi, seg)


def new_obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    link(ob)
    return ob


def set_smooth(ob, smooth=True):
    for p in ob.data.polygons:
        p.use_smooth = smooth


def bevel_freeze(ob, width=0.03, segments=3, angle=30, harden=True):
    set_smooth(ob, True)
    md = ob.modifiers.new("Bevel", "BEVEL")
    md.width = width
    md.segments = segments
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angle)
    try:
        md.harden_normals = harden
    except Exception:
        pass
    kit.apply_mods(ob)
    if not harden:
        set_smooth(ob, False)
    return ob


def densify(ob, levels=3):
    md = ob.modifiers.new("Sub", "SUBSURF")
    md.subdivision_type = "SIMPLE"
    md.levels = levels
    md.render_levels = levels
    kit.apply_mods(ob)


# ------------------------------------------------------------------ trace de l'autoroute
R_CURVE = farg("R", 4500.0)
S_STRAIGHT = 150.0


def frame_at(s):
    if s <= S_STRAIGHT:
        return 0.0, s, 0.0
    t = (s - S_STRAIGHT) / R_CURVE
    return R_CURVE * (1 - math.cos(t)), S_STRAIGHT + R_CURVE * math.sin(t), t


def rp(s, u, z=0.0):
    """Point a l'abscisse s (le long du terre-plein central) et au decalage lateral u (droite > 0)."""
    x, y, th = frame_at(s)
    return Vector((x + u * math.cos(th), y - u * math.sin(th), z))


def heading(s):
    return frame_at(s)[2]


def s_samples(s0, s1, fine=2.0, coarse=20.0, s_fine=260.0):
    out, s = [], s0
    while s < s1:
        out.append(s)
        s += fine if s < s_fine else coarse
    out.append(s1)
    return out


def ribbon(name, s0, s1, cross, mat, fine=2.0, coarse=20.0, s_fine=260.0, shadow=True):
    ss = s_samples(s0, s1, fine, coarse, s_fine)
    n = len(cross)
    verts, faces = [], []
    for s in ss:
        x, y, th = frame_at(s)
        c, sn = math.cos(th), math.sin(th)
        for (u, z) in cross:
            verts.append((x + u * c, y - u * sn, z))
    for i in range(len(ss) - 1):
        for j in range(n - 1):
            a = i * n + j
            faces.append((a, a + 1, a + 1 + n, a + n))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if not shadow:
        ob.visible_shadow = False
    return ob


# ------------------------------------------------------------------ nuees (Geometry Nodes) avec couleur par copie
def scatter_col(proto, pts, rots, cols=None, scales=None, name="Scatter"):
    me = bpy.data.meshes.new(name + "_pts")
    me.from_pydata([tuple(p) for p in pts], [], [])
    a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for r in rots for c in r])
    if scales is not None:
        a = me.attributes.new("scl", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for s in scales for c in s])
    if cols is not None:
        a = me.attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", [c for col in cols for c in (col[0], col[1], col[2], 1.0)])
    ob = bpy.data.objects.new(name, me)
    link(ob)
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
    na = ng.nodes.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT_VECTOR"
    na.inputs["Name"].default_value = "rot"
    ng.links.new(na.outputs["Attribute"], iop.inputs["Rotation"])
    if scales is not None:
        nb = ng.nodes.new("GeometryNodeInputNamedAttribute")
        nb.data_type = "FLOAT_VECTOR"
        nb.inputs["Name"].default_value = "scl"
        ng.links.new(nb.outputs["Attribute"], iop.inputs["Scale"])
    ng.links.new(iop.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("GN", "NODES")
    mod.node_group = ng
    kit.hide(proto)
    return ob


# ------------------------------------------------------------------ palette
PALETTE = [
    ("#f6f4ee", 0.18),   # blanc
    ("#5fe0a6", 0.14),   # menthe
    ("#ff7a5e", 0.13),   # corail
    ("#ffdc3d", 0.13),   # citron
    ("#5cbcf5", 0.15),   # bleu ciel
    ("#b293f7", 0.12),   # lilas
    ("#ffa66b", 0.07),   # peche
    ("#2fc4b0", 0.08),   # turquoise
]
PAL_LIN = [(lin(h), w) for h, w in PALETTE]


COOL = [(lin(h), w) for h, w in PALETTE if h in ("#5fe0a6", "#5cbcf5", "#b293f7", "#2fc4b0")]


def pick_color(rng, cool=False):
    pal = COOL if cool else PAL_LIN
    r, acc = rng.random() * sum(w for _, w in pal), 0.0
    for c, w in pal:
        acc += w
        if r <= acc:
            k = rng.uniform(0.93, 1.04)
            return tuple(min(1.0, x * k) for x in c)
    return PAL_LIN[0][0]


# ------------------------------------------------------------------ materiaux de base
M_PAINT = principled("CarPaint", inst="col", rough=0.32, coat=0.8)
M_GLASS = principled("Glass", lin("#1b2430"), rough=0.05, spec=0.8)
M_BLACK = principled("BlackPlastic", lin("#2b2c2f"), rough=0.62)
M_CHROME = principled("Chrome", lin("#d9dde1"), rough=0.16, metal=1.0)
M_TAIL = principled("TailLight", lin("#b3262c"), rough=0.15)
M_HEAD = principled("HeadLight", lin("#eef3f6"), rough=0.08)
M_TARP = principled("Tarp", inst="col", rough=0.85)
M_WHITE = principled("WhitePaint", lin("#f2f1ec"), rough=0.35, coat=0.5)
CAR_MATS = [M_PAINT, M_GLASS, M_BLACK, M_CHROME, M_TAIL, M_HEAD, M_TARP, M_WHITE]
P, G, K, C, TL, HL, T, WH = range(8)

CAR = {
    "citadine": dict(L=3.85, W=1.72, cl=0.24, belt=0.88, H=1.47, cab=(-1.74, 0.62), roof=(-1.58, -0.12), ci=0.07, ri=0.17, wr=0.30, wb=2.45, bp=-0.52),
    "berline": dict(L=4.55, W=1.80, cl=0.25, belt=0.90, H=1.45, cab=(-1.08, 0.88), roof=(-0.66, 0.06), ci=0.07, ri=0.18, wr=0.32, wb=2.70, bp=-0.16),
    "break": dict(L=4.70, W=1.82, cl=0.26, belt=0.90, H=1.51, cab=(-2.20, 0.86), roof=(-2.08, 0.0), ci=0.07, ri=0.16, wr=0.32, wb=2.75, bp=-0.42, rails=True),
    "monospace": dict(L=4.75, W=1.88, cl=0.28, belt=1.00, H=1.84, cab=(-2.28, 1.25), roof=(-2.20, 0.32), ci=0.06, ri=0.13, wr=0.33, wb=2.85, bp=-0.30),
}


def build_car(bm, sp, lod="hi", roofbox=False, wheels=True, paint=P):
    L, W, cl, belt, H = sp["L"], sp["W"], sp["cl"], sp["belt"], sp["H"]
    c0, c1 = sp["cab"]
    r0, r1 = sp["roof"]
    ci, ri, wr, wb = sp["ci"], sp["ri"], sp["wr"], sp["wb"]
    hw, hl = W / 2, L / 2
    if lod == "lo":
        tbox(bm, -hw, hw, -hl, hl, cl, belt, paint, top=(-hw + 0.03, hw - 0.03, -hl + 0.12, hl - 0.2))
        tbox(bm, -hw + ci, hw - ci, c0, c1, belt, H - 0.08, G, top=(-hw + ri, hw - ri, r0, r1))
        tbox(bm, -hw + ri - 0.02, hw - ri + 0.02, r0 - 0.04, r1 + 0.03, H - 0.09, H, paint)
        tbox(bm, -hw + 0.06, hw - 0.06, -hl + 0.3, hl - 0.3, 0.0, cl + 0.02, K)
        if roofbox:
            tbox(bm, -0.42, 0.42, r0 + 0.15, r1 - 0.25, H, H + 0.38, K)
        return
    arch = 2 * wr + 0.05
    yf, yr = wb / 2, -wb / 2
    # caisse : bandeau haut (capot, flancs, coffre) + bas de caisse decoupe autour des roues
    tbox(bm, -hw, hw, -hl + 0.02, hl - 0.02, arch - 0.03, belt, paint, top=(-hw + 0.03, hw - 0.03, -hl + 0.12, hl - 0.20))
    tbox(bm, -hw + 0.012, hw - 0.012, yr + wr + 0.08, yf - wr - 0.08, cl, arch, paint)
    tbox(bm, -hw + 0.012, hw - 0.012, yf + wr + 0.08, hl - 0.08, cl + 0.05, arch, paint)
    tbox(bm, -hw + 0.012, hw - 0.012, -hl + 0.08, yr - wr - 0.08, cl + 0.05, arch, paint)
    # pare-chocs, fente de calandre neutre (aucune marque)
    tbox(bm, -hw + 0.03, hw - 0.03, hl - 0.18, hl + 0.03, cl - 0.04, cl + 0.27, K)
    tbox(bm, -hw + 0.03, hw - 0.03, -hl - 0.03, -hl + 0.18, cl - 0.04, cl + 0.27, K)
    tbox(bm, -0.40, 0.40, hl - 0.14, hl - 0.03, cl + 0.29, arch - 0.06, K)
    for s in (-1, 1):
        xa, xb = sorted((s * (hw - 0.30), s * (hw - 0.05)))
        tbox(bm, xa, xb, hl - 0.16, hl - 0.03, arch - 0.06, arch + 0.07, HL)
        tbox(bm, xa, xb, -hl + 0.04, -hl + 0.14, belt - 0.20, belt - 0.05, TL)
    # habitacle vitre + toit + montants
    tbox(bm, -hw + ci, hw - ci, c0, c1, belt - 0.01, H - 0.075, G, top=(-hw + ri, hw - ri, r0, r1))
    tbox(bm, -hw + ri - 0.025, hw - ri + 0.025, r0 - 0.05, r1 + 0.04, H - 0.09, H, paint,
         top=(-hw + ri + 0.01, hw - ri - 0.01, r0 - 0.02, r1 + 0.01))
    zb, zt = belt - 0.01, H - 0.08
    bp = sp["bp"]
    for s in (-1, 1):
        def pil(yb0, yb1, yt0, yt1):
            xb0, xb1 = hw - ci - 0.02, hw - ci + 0.012
            xt0, xt1 = hw - ri - 0.02, hw - ri + 0.012
            if s > 0:
                tbox(bm, xb0, xb1, yb0, yb1, zb, zt, paint, top=(xt0, xt1, yt0, yt1))
            else:
                tbox(bm, -xb1, -xb0, yb0, yb1, zb, zt, paint, top=(-xt1, -xt0, yt0, yt1))
        pil(c1 - 0.17, c1 + 0.005, r1 - 0.07, r1 + 0.035)
        pil(bp - 0.06, bp + 0.06, bp - 0.05, bp + 0.05)
        pil(c0 - 0.005, c0 + 0.24, r0 - 0.035, r0 + 0.15)
        xa, xb = sorted((s * (hw - 0.02), s * (hw + 0.13)))
        tbox(bm, xa, xb, c1 - 0.26, c1 - 0.12, belt + 0.02, belt + 0.13, paint)
    if wheels:
        for x in (-(hw - 0.10), hw - 0.10):
            for y in (yf, yr):
                cyl(bm, (x, y, wr), wr, 0.20, K, seg=14, axis="X")
                cyl(bm, (x, y, wr), wr * 0.58, 0.206, C, seg=12, axis="X")
    if sp.get("rails"):
        for s in (-1, 1):
            xa, xb = sorted((s * (hw - ri - 0.07), s * (hw - ri - 0.03)))
            tbox(bm, xa, xb, r0 + 0.08, r1 - 0.06, H - 0.01, H + 0.05, K)
    if roofbox:
        tbox(bm, -0.44, 0.44, r0 + 0.12, r1 - 0.22, H + 0.03, H + 0.40, K, top=(-0.40, 0.40, r0 + 0.2, r1 - 0.4))


def build_truck(bm, lod="hi"):
    tw = 1.27
    tbox(bm, -tw, tw, -8.2, 4.0, 1.20, 3.98, T, top=(-tw + 0.06, tw - 0.06, -8.16, 3.96))
    if lod == "lo":
        tbox(bm, -1.24, 1.24, 4.4, 6.8, 0.55, 3.45, WH)
        tbox(bm, -1.15, 1.15, -8.1, 6.7, 0.0, 1.2, K)
        return
    tbox(bm, -1.22, 1.22, -8.2, 4.0, 0.98, 1.22, K)
    y = -7.65
    while y < 3.6:
        sbox(bm, tw - 0.004, tw + 0.012, y - 0.025, y + 0.025, 1.22, 3.96, K)
        y += 1.3
    tbox(bm, -tw - 0.01, tw + 0.01, -8.22, -8.18, 1.15, 4.0, K)
    tbox(bm, -tw + 0.06, -0.025, -8.26, -8.21, 1.25, 3.9, T)
    tbox(bm, 0.025, tw - 0.06, -8.26, -8.21, 1.25, 3.9, T)
    for yy in (-7.05, -5.85, -4.65):
        for s in (-1, 1):
            cyl(bm, (s * 0.98, yy, 0.50), 0.50, 0.56, K, seg=14, axis="X")
            cyl(bm, (s * 0.98, yy, 0.50), 0.30, 0.565, C, seg=12, axis="X")
    sbox(bm, 1.18, 1.22, -3.9, 3.6, 0.45, 0.95, C)
    tbox(bm, -1.24, 1.24, 4.45, 6.78, 0.62, 3.40, WH, top=(-1.19, 1.19, 4.5, 6.62))
    tbox(bm, -1.16, 1.16, 4.5, 5.9, 3.40, 3.92, WH, top=(-1.06, 1.06, 4.5, 5.35))
    tbox(bm, -1.13, 1.13, 6.66, 6.79, 2.05, 3.18, G, top=(-1.10, 1.10, 6.55, 6.66))
    sbox(bm, 1.235, 1.25, 5.55, 6.45, 2.1, 3.05, G)
    sbox(bm, 1.24, 1.42, 6.3, 6.42, 2.05, 2.85, K)
    tbox(bm, -1.25, 1.25, 6.68, 6.92, 0.32, 0.92, K)
    tbox(bm, -0.80, 0.80, 6.76, 6.84, 0.98, 1.95, K)
    sbox(bm, 0.86, 1.16, 6.86, 6.94, 0.52, 0.74, HL)
    tbox(bm, -1.1, 1.1, 3.9, 6.5, 0.45, 0.65, K)
    for yy in (6.0, 4.35):
        for s in (-1, 1):
            cyl(bm, (s * 1.04, yy, 0.52), 0.52, 0.42, K, seg=14, axis="X")
            cyl(bm, (s * 1.04, yy, 0.52), 0.30, 0.425, C, seg=12, axis="X")
    for s in (-1, 1):
        cyl(bm, (s * 1.0, 5.15, 0.78), 0.26, 0.48, C, seg=12, axis="Y")


def build_bus(bm, lod="hi"):
    bw, hl = 1.27, 6.1
    if lod == "lo":
        tbox(bm, -bw, bw, -hl, hl, 0.3, 1.62, P)
        tbox(bm, -bw + 0.03, bw - 0.03, -hl + 0.05, hl - 0.05, 1.62, 3.02, G)
        tbox(bm, -bw, bw, -hl, hl, 3.02, 3.50, WH, top=(-bw + 0.18, bw - 0.18, -hl + 0.25, hl - 0.4))
        return
    tbox(bm, -bw, bw, -hl, hl, 0.32, 1.62, P, top=(-bw, bw, -hl, hl - 0.05))
    tbox(bm, -bw + 0.035, bw - 0.035, -hl + 0.04, hl - 0.03, 1.62, 3.02, G, top=(-bw + 0.04, bw - 0.04, -hl + 0.06, hl - 0.25))
    tbox(bm, -bw, bw, -hl, hl - 0.25, 3.02, 3.50, WH, top=(-bw + 0.16, bw - 0.16, -hl + 0.2, hl - 0.55))
    y = -hl + 0.55
    while y < hl - 1.0:
        sbox(bm, bw - 0.04, bw + 0.004, y - 0.06, y + 0.06, 1.62, 3.02, WH)
        y += 1.45
    sbox(bm, bw - 0.002, bw + 0.006, -hl + 0.1, hl - 0.1, 1.25, 1.42, WH)
    tbox(bm, -0.7, 0.7, -2.5, 0.2, 3.5, 3.75, WH, top=(-0.62, 0.62, -2.4, 0.1))
    tbox(bm, -bw + 0.05, bw - 0.05, hl - 0.02, hl + 0.12, 0.25, 0.70, K)
    tbox(bm, -bw + 0.05, bw - 0.05, -hl - 0.10, -hl + 0.02, 0.25, 0.70, K)
    sbox(bm, 0.75, 1.15, hl - 0.02, hl + 0.05, 0.85, 1.0, HL)
    sbox(bm, 0.75, 1.15, -hl - 0.05, -hl + 0.02, 1.0, 1.25, TL)
    for yy in (4.0, -3.4, -4.7):
        for s in (-1, 1):
            cyl(bm, (s * (bw - 0.14), yy, 0.52), 0.52, 0.30, K, seg=14, axis="X")
            cyl(bm, (s * (bw - 0.14), yy, 0.52), 0.30, 0.305, C, seg=12, axis="X")


def make_proto(model, lod):
    bm = bmesh.new()
    if model == "truck":
        build_truck(bm, lod)
    elif model == "bus":
        build_bus(bm, lod)
    else:
        build_car(bm, CAR[model.replace("_rb", "")], lod, roofbox=model.endswith("_rb"))
    ob = new_obj("P_%s_%s" % (model, lod), bm, CAR_MATS)
    if lod == "hi":
        bevel_freeze(ob, width=(0.05 if model in ("truck", "bus") else 0.028), segments=3, angle=30, harden=True)
    else:
        set_smooth(ob, False)
    ys = [v.co.y for v in ob.data.vertices]
    return ob, min(ys), max(ys)


# ------------------------------------------------------------------ scene : ciel, soleil
def sky_world(stops, strength=1.0):
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        e = els.new(p)
        e.color = (*c, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


HAZE = lin(kit.arg("haze", "#ece6da"))
sky_world([
    (0.0, HAZE),
    (0.03, lin("#d0e0ee")),
    (0.08, lin("#8dbbe9")),
    (0.17, lin("#4685d8")),
    (0.34, lin("#2457bd")),
    (1.0, lin("#163890")),
], strength=farg("skyk", 0.85))

SUN_EL = farg("sunel", 31.0)
SUN_AZ = farg("sunaz", 58.0)   # direction de propagation, en degres depuis +Y (axe de la route), sens horaire
d_az = math.radians(SUN_AZ)
d_el = math.radians(SUN_EL)
sun_dir = Vector((math.sin(d_az) * math.cos(d_el), math.cos(d_az) * math.cos(d_el), -math.sin(d_el)))
sun = kit.sun(energy=farg("sun", 6.4), color=varg("suncol", (1.0, 0.8, 0.58)), angle=0.8)
sun.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()

# ------------------------------------------------------------------ sol, route, marquages
log("sol et route")
M_ASPH = noise_color_mat("Asphalt", lin("#aca699"), lin("#c8c2b5"), scale=0.22, detail=4.0, rough=0.88, bump=0.0)
M_LINE = principled("LinePaint", lin("#f1efe8"), rough=0.55)
M_CONC = noise_color_mat("Concrete", lin("#c9c4b8"), lin("#dcd8cc"), scale=1.2, detail=2.0, rough=0.8, bump=0.0)
M_GRASS = noise_color_mat("Verge", lin("#c2b464"), lin("#9da352"), scale=0.08, detail=4.0, rough=0.95, bump=0.0)
M_STEEL = principled("Galva", lin("#b9bec2"), rough=0.35, metal=0.85)

S_END = farg("send", 3600.0)
ground = kit.plane(loc=(0, 3000, -1.3), size=40000, material=field_mat(), name="Ground")
ribbon("Asphalt", -80, S_END, [(-19.2, 0.0), (19.2, 0.0)], M_ASPH, fine=4.0, coarse=40.0)
for u in (-16.6, -2.3, 2.3, 16.6):
    ribbon("EdgeLine", -80, S_END * 0.6, [(u - 0.1, 0.012), (u + 0.1, 0.012)], M_LINE, fine=4.0, coarse=40.0, shadow=False)
ribbon("Barrier", -80, S_END, [(-0.32, 0.0), (-0.26, 0.08), (-0.12, 0.28), (-0.09, 0.82), (0.09, 0.82), (0.12, 0.28), (0.26, 0.08), (0.32, 0.0)],
       M_CONC, fine=4.0, coarse=40.0)
for u in (-19.4, 19.4):
    ribbon("Rail", -80, S_END * 0.5, [(u, 0.48), (u, 0.80)], M_STEEL, fine=4.0, coarse=40.0)
ribbon("VergeL", -80, S_END, [(-70.0, -1.25), (-27.0, -1.05), (-19.2, 0.0)], M_GRASS, fine=4.0, coarse=40.0)
ribbon("VergeR", -80, S_END, [(19.2, 0.0), (27.0, -1.05), (70.0, -1.25)], M_GRASS, fine=4.0, coarse=40.0)

# tirets entre voies
bm = bmesh.new()
tbox(bm, -0.075, 0.075, -1.5, 1.5, 0.0, 0.012, 0)
dash = new_obj("Dash", bm, [M_LINE])
pts, rots = [], []
for u in (-13.0, -9.5, -6.0, 6.0, 9.5, 13.0):
    s = -70.0
    while s < 1100.0:
        pts.append(rp(s, u, 0.0))
        rots.append((0, 0, -heading(s)))
        s += 12.0
scatter_col(dash, pts, rots, name="Dashes").visible_shadow = False

# poteaux d'eclairage sur le terre-plein
bm = bmesh.new()
cyl(bm, (0, 0, 6.0), 0.11, 12.0, 0, seg=10, axis="Z", r2=0.08)
tbox(bm, -2.4, 2.4, -0.06, 0.06, 11.7, 11.85, 0)
sbox(bm, 2.0, 2.6, -0.16, 0.16, 11.55, 11.72, 0)
post_lamp = new_obj("LampPost", bm, [M_STEEL])
pts, rots = [], []
s = farg("post0", 182.0)
while s < S_END - 200:
    pts.append(rp(s, 0.0, 0.8))
    rots.append((0, 0, -heading(s)))
    s += 52.0
scatter_col(post_lamp, pts, rots, name="LampPosts")

# ------------------------------------------------------------------ arbres et collines
log("arbres")
M_TRUNK = principled("Trunk", lin("#6b5440"), rough=0.9)
M_LEAF = principled("Leaf", inst="col", rough=0.85)
GREENS = [lin(h) for h in ("#6f9140", "#86a346", "#5b8236", "#9aa94c", "#7a9a3e", "#a7ac58")]


def tree_proto(kind, seed):
    rng = random.Random(seed)
    bm = bmesh.new()
    if kind == "round":
        cyl(bm, (0, 0, 1.2), 0.22, 2.4, 0, seg=6, axis="Z")
        M = Matrix.Translation((0, 0, 4.2)) @ Matrix.Diagonal((3.0, 3.0, 2.6, 1.0))
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=M)
    elif kind == "poplar":
        cyl(bm, (0, 0, 1.0), 0.18, 2.0, 0, seg=6, axis="Z")
        M = Matrix.Translation((0, 0, 7.0)) @ Matrix.Diagonal((1.4, 1.4, 6.2, 1.0))
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=M)
    else:
        cyl(bm, (0, 0, 0.8), 0.2, 1.6, 0, seg=6, axis="Z")
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=2.4, radius2=0.0, depth=7.0,
                                    matrix=Matrix.Translation((0, 0, 4.8)))
    for v in res["verts"]:
        v.co += Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
    _set_mi(res, 1)
    ob = new_obj("Tree_" + kind, bm, [M_TRUNK, M_LEAF])
    set_smooth(ob, False)
    return ob


tree_kinds = {"round": tree_proto("round", 1), "poplar": tree_proto("poplar", 2), "cone": tree_proto("cone", 3)}
rng = random.Random(77)
tree_pts = {k: ([], [], [], []) for k in tree_kinds}


def add_tree(kind, s, u, scale):
    p = rp(s, u, -1.2)
    L = tree_pts[kind]
    L[0].append(p)
    L[1].append((0, 0, rng.uniform(0, 6.28)))
    L[2].append(rng.choice(GREENS))
    L[3].append((scale, scale, scale * rng.uniform(0.85, 1.15)))


for side in (-1, 1):
    # haies et alignements le long des talus
    s = -60.0
    while s < S_END:
        if rng.random() < 0.55:
            kind = "poplar" if rng.random() < 0.35 else ("round" if rng.random() < 0.8 else "cone")
            add_tree(kind, s, side * rng.uniform(30, 46), rng.uniform(0.8, 1.3))
        s += rng.uniform(6, 14) * (1 + s / 1500.0)
    # bosquets dans les champs
    for _ in range(140):
        s0 = rng.uniform(-50, S_END)
        u0 = side * rng.uniform(60, 600)
        for _ in range(rng.randint(3, 12)):
            add_tree("round" if rng.random() < 0.75 else "poplar", s0 + rng.uniform(-25, 25), u0 + rng.uniform(-25, 25), rng.uniform(0.8, 1.5))
for k, (p_, r_, c_, s_) in tree_pts.items():
    scatter_col(tree_kinds[k], p_, r_, cols=c_, scales=s_, name="Trees_" + k)

M_HILL = principled("Hills", lin("#7f9a86"), rough=0.95)
for (s, u, rx, ry, h) in ((5200, -2600, 2600, 1400, 420), (6400, -400, 3000, 1500, 520), (5600, 2600, 2400, 1300, 380),
                          (7600, 1600, 3400, 1700, 650), (4600, -4800, 2200, 1200, 300), (4300, 5200, 2600, 1300, 340)):
    p = rp(min(s, S_END), 0.0, 0.0) + Vector((u, max(0.0, s - S_END), 0.0))
    kit.sphere(loc=(p.x, p.y, -h * 0.25), r=1.0, scale=(rx, ry, h), material=M_HILL, segments=32, name="Hill")

M_CLOUD = principled("Cloud", lin("#ffffff"), rough=1.0, aov="lmask")
M_CLOUD_B = principled("CloudBase", lin("#d9dfe8"), rough=1.0, aov="lmask")


def cloud(center, size, seed, n=9):
    rngc = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a = rngc.uniform(-1, 1)
        p = Vector((a * size * 1.1, rngc.uniform(-0.3, 0.3) * size, (1 - abs(a)) * size * rngc.uniform(0.25, 0.6)))
        r = size * rngc.uniform(0.32, 0.55) * (1.15 - 0.45 * abs(a))
        M = Matrix.Translation(p) @ Matrix.Diagonal((r, r, r * 0.8, 1.0))
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=M)
        for v in res["verts"]:
            v.co += Vector((rngc.uniform(-0.05, 0.05), rngc.uniform(-0.05, 0.05), rngc.uniform(-0.05, 0.05))) * r
            if v.co.z < -0.05 * size:
                v.co.z = -0.05 * size
    ob = new_obj("Cloud", bm, [M_CLOUD])
    set_smooth(ob, False)
    ob.location = center
    ob.visible_shadow = False
    return ob


if kit.arg("clouds", "1") == "1":
    cam0 = Vector((9.2, farg("sh", 32.0) - 11.5, 0.0))
    for (az_, dist_, el_, sz_, sd) in ((21.0, 9500, 4.6, 760, 1), (31.0, 9000, 4.0, 620, 3), (8.0, 10500, 4.2, 520, 4),
                                       (40.0, 8500, 3.6, 520, 6)):
        a = math.radians(az_)
        c = cam0 + Vector((math.sin(a) * dist_, math.cos(a) * dist_, dist_ * math.tan(math.radians(el_))))
        cloud(c, sz_, sd)

# ------------------------------------------------------------------ voitures du bouchon
log("prototypes de voitures")
MODELS = ["citadine", "berline", "break", "monospace", "break_rb", "monospace_rb", "truck", "bus"]
PROTO = {}
EXT = {}
for mname in MODELS:
    for lod in ("hi", "lo"):
        ob, y0, y1 = make_proto(mname, lod)
        PROTO[(mname, lod)] = ob
        if lod == "hi":
            EXT[mname] = (y0, y1)

LANES = [(4.25, 1), (7.75, 1), (11.25, 1), (14.75, 1), (-4.25, -1), (-7.75, -1), (-11.25, -1), (-14.75, -1)]
TABLE_OUT = [("truck", 0.36), ("bus", 0.05), ("citadine", 0.14), ("berline", 0.14), ("break", 0.11), ("monospace", 0.11), ("break_rb", 0.05), ("monospace_rb", 0.04)]
TABLE_IN = [("truck", 0.05), ("bus", 0.015), ("citadine", 0.26), ("berline", 0.23), ("break", 0.17), ("monospace", 0.16), ("break_rb", 0.06), ("monospace_rb", 0.055)]


def pick_model(u, rng):
    table = TABLE_OUT if abs(u) > 14 else TABLE_IN
    r, acc = rng.random() * sum(w for _, w in table), 0.0
    for m, w in table:
        acc += w
        if r <= acc:
            return m
    return table[-1][0]


# --- emplacements du heros (voie 2 de notre chaussee)
U_H = 7.75
S_H = farg("sh", 32.0)
PAN_S = S_H + farg("pans", 0.6)
PAN_U = farg("panu", 4.25)
SKIP = [(U_H, S_H - 8.6, S_H + 8.4), (PAN_U, PAN_S - 2.4, PAN_S + 2.4)]
NEAR = farg("near", 230.0)
L_END = farg("ls", 2600.0) - 40.0
rng = random.Random(2024)
groups = {}
n_cars = 0
for (u, d) in LANES:
    s_front = -40.0 + rng.uniform(0, 4)
    while s_front < L_END:
        m = pick_model(u, rng)
        if d > 0 and u > 10 and s_front < S_H + farg("notruck", 40.0) and m in ("truck", "bus"):
            m = "break" if rng.random() < 0.5 else "berline"
        y0, y1 = EXT[m]
        gap = rng.uniform(0.55, 1.6)
        so = s_front + gap - y0 if d > 0 else s_front + gap + y1
        lo_s, hi_s = (so + y0, so + y1) if d > 0 else (so - y1, so - y0)
        s_front = hi_s
        if any(u == zu and hi_s > za and lo_s < zb for (zu, za, zb) in SKIP):
            continue
        lod = "hi" if so < NEAR else "lo"
        uu = u + rng.uniform(-0.22, 0.22)
        yaw = -heading(so) + rng.uniform(-0.03, 0.03) + (0.0 if d > 0 else math.pi)
        g = groups.setdefault((m, lod), ([], [], []))
        g[0].append(rp(so, uu, 0.0))
        g[1].append((0.0, 0.0, yaw))
        g[2].append(pick_color(rng, cool=(so < S_H + farg("coolz", 24.0))))
        n_cars += 1
for (m, lod), (p_, r_, c_) in groups.items():
    scatter_col(PROTO[(m, lod)], p_, r_, cols=c_, name="Jam_%s_%s" % (m, lod))
log("voitures", n_cars)


# ------------------------------------------------------------------ voitures speciales (heros)
def fixed_car(name, model, paint_hex, glass=None, densify_lv=0, harden=True, wheels=True, tail=None):
    paint = principled(name + "_Paint", lin(paint_hex), rough=0.3, coat=0.8)
    mats = [paint, glass or M_GLASS, M_BLACK, M_CHROME, tail or M_TAIL, M_HEAD, M_TARP, M_WHITE]
    bm = bmesh.new()
    build_car(bm, CAR[model], "hi", wheels=wheels)
    ob = new_obj(name, bm, mats)
    bevel_freeze(ob, width=0.028, segments=(2 if densify_lv else 3), angle=30, harden=harden)
    if densify_lv:
        densify(ob, densify_lv)
    return ob


def place(ob, s, u, z=0.0, yaw=0.0, roll=0.0, pitch=0.0):
    ob.location = rp(s, u, z)
    ob.rotation_euler = (pitch, roll, -heading(s) + yaw)
    return ob


def crush_roof(ob, sp, depth=0.62, sx=0.62, sy=0.70, yc=None, squash=0.12, bulge=0.09, crumple=0.045, seed=1.0, folds=0.05):
    belt, H = sp["belt"], sp["H"]
    r0, r1 = sp["roof"]
    if yc is None:
        yc = (r0 + r1) / 2
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    for v in ob.data.vertices:
        x, y, z = v.co
        r = math.sqrt((x / sx) ** 2 + ((y - yc) / sy) ** 2)
        g = math.exp(-r ** 1.6)
        th = math.atan2(y - yc, x)
        w = smooth01((z - (belt - 0.12)) / (H - belt + 0.12))
        nz = noise.noise_vector(Vector((x, y, z)) * 6.5 + off)
        fold = folds * math.sin(7.0 * th + 1.3) * g * (1.0 - g) * 4.0
        dz = (-depth * g - squash + fold) * w
        b = bulge * math.exp(-((y - yc) / 1.2) ** 2) * math.exp(-((z - belt) / 0.28) ** 2)
        amp = crumple * (g * w + 0.25 * w)
        v.co = Vector((x + math.copysign(b, x) + nz.x * amp, y + nz.y * amp, z + dz + nz.z * amp))
    set_smooth(ob, False)
    ob.data.update()


def flatten(ob, sp, k=0.30, crumple=0.05, seed=2.0):
    cl = sp["cl"]
    off = Vector((seed * 5.1, seed * 9.7, seed * 1.3))
    for v in ob.data.vertices:
        x, y, z = v.co
        nz = noise.noise_vector(Vector((x, y, z)) * 4.0 + off)
        z2 = z * 0.55 if z < cl else cl * 0.55 + (z - cl) * k
        x2 = x * (1.0 + 0.11 * smooth01(z / 1.0))
        amp = crumple * smooth01(z / 0.6)
        v.co = Vector((x2 + nz.x * amp, y + nz.y * amp * 0.6, z2 + nz.z * amp))
    set_smooth(ob, False)
    ob.data.update()


def loose_wheels(name, sp, s, u, yaw, camber, z_drop=0.0, tilt_out=1.0):
    bm = bmesh.new()
    hw, wr, wb = sp["W"] / 2, sp["wr"], sp["wb"]
    for sx_ in (-1, 1):
        for y in (wb / 2, -wb / 2):
            M0 = Matrix.Translation((sx_ * (hw - 0.10), y, wr - z_drop)) @ Matrix.Rotation(-sx_ * camber * tilt_out, 4, "Y")
            cyl(bm, (0, 0, 0), wr, 0.20, 0, seg=16, axis="X", M0=M0)
            cyl(bm, (0, 0, 0), wr * 0.58, 0.206, 1, seg=12, axis="X", M0=M0)
    ob = new_obj(name, bm, [M_BLACK, M_CHROME])
    bevel_freeze(ob, width=0.02, segments=2, angle=30, harden=True)
    return place(ob, s, u, 0.0, yaw)


log("voiture ecrasee")
M_BROKEN = principled("BrokenGlass", lin("#121820"), rough=0.35)
HERO_MODEL = kit.arg("heromodel", "break")
HERO_COL = kit.arg("herocol", "#ff6a4d")
sp_h = CAR[HERO_MODEL]
M_TAIL_ON = principled("TailOn", lin("#ff3b2a"), rough=0.2, emission=(1.0, 0.06, 0.03), strength=farg("tailk", 9.0))
hero = fixed_car("Hero", HERO_MODEL, HERO_COL, glass=M_BROKEN, densify_lv=3, harden=False, wheels=False, tail=M_TAIL_ON)
crush_roof(hero, sp_h, depth=farg("crater", 0.9), sx=farg("csx", 0.72), sy=farg("csy", 0.82), folds=0.07)
place(hero, S_H, U_H, -0.09, yaw=0.025, roll=0.025, pitch=-0.012)
loose_wheels("HeroWheels", sp_h, S_H, U_H, 0.025, math.radians(11), z_drop=0.0)
# feux de detresse (alarme)
M_BLINK = principled("Blinker", lin("#ffb347"), rough=0.2, emission=lin("#ffa21f"), strength=farg("blink", 28.0))
bm = bmesh.new()
hw_, hl_ = sp_h["W"] / 2, sp_h["L"] / 2
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        tbox(bm, sx_ * (hw_ - 0.02) - 0.09, sx_ * (hw_ - 0.02) + 0.09, sy_ * (hl_ - 0.05) - 0.07, sy_ * (hl_ - 0.05) + 0.07, 0.52, 0.66, 0)
blink = new_obj("Blinkers", bm, [M_BLINK])
place(blink, S_H, U_H, -0.09, yaw=0.025)

# voiture aplatie au premier plan (passage precedent)
pan = fixed_car("Pancake", "citadine", kit.arg("pancol", "#79c9f4"), glass=M_BROKEN, densify_lv=2, harden=False, wheels=False)
flatten(pan, CAR["citadine"])
place(pan, PAN_S, PAN_U, 0.0, yaw=-0.08)
loose_wheels("PanWheels", CAR["citadine"], PAN_S, PAN_U, -0.08, math.radians(62), z_drop=0.14)

# voiture suivante (cible du rebond), avec l'ombre ronde du joueur
NEXT_MODEL = "monospace"
NEXT_S = S_H + 5.65
nxt = fixed_car("Next", NEXT_MODEL, kit.arg("nextcol", "#4fa9e0"))
place(nxt, NEXT_S, U_H - 0.1, 0.0, yaw=0.015)

# ------------------------------------------------------------------ debris figes en l'air
log("debris")
M_SHARD = principled("Shard", lin("#bfe9ff"), rough=0.04, spec=1.0, coat=1.0, emission=lin("#bfeaff"), strength=farg("shardglow", 0.3))
shard_protos = []
for i, tri in enumerate((((-0.5, -0.4), (0.55, -0.2), (0.0, 0.6)), ((-0.45, -0.5), (0.5, -0.35), (0.15, 0.55)), ((-0.6, 0.0), (0.4, -0.45), (0.3, 0.5)))):
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, -0.03)) for x, y in tri]
    vt = [bm.verts.new((x, y, 0.03)) for x, y in tri]
    bm.faces.new(vt)
    bm.faces.new(list(reversed(vb)))
    for a in range(3):
        b_ = (a + 1) % 3
        bm.faces.new((vb[a], vb[b_], vt[b_], vt[a]))
    shard_protos.append(new_obj("Shard%d" % i, bm, [M_SHARD]))

rng = random.Random(9)
yaw_h = -heading(S_H) + 0.025
cy_, sy_ = math.cos(yaw_h), math.sin(yaw_h)


def hero_local(x, y, z):
    """Coordonnees locales de la voiture ecrasee -> monde (section droite)."""
    base = rp(S_H, U_H, 0.0)
    return Vector((base.x + x * cy_ - y * sy_, base.y + x * sy_ + y * cy_, z))


shard_sets = [([], [], []) for _ in shard_protos]
belt_h, H_h = sp_h["belt"], sp_h["H"]
c0h, c1h = sp_h["cab"]
N_BURST = int(farg("shards", 1100))
N_GROUND = float(farg("gshards", 0.22))
for i in range(N_BURST):
    side = rng.random()
    if side < 0.62:   # vitres laterales
        sgn = 1 if rng.random() < 0.5 else -1
        o = Vector((sgn * (sp_h["W"] / 2 - 0.05), rng.uniform(c0h + 0.1, c1h - 0.1), rng.uniform(belt_h, H_h - 0.25)))
        d = Vector((sgn * rng.uniform(0.6, 1.0), rng.uniform(-0.5, 0.5), rng.uniform(0.15, 1.1)))
    elif side < 0.82:  # lunette arriere
        o = Vector((rng.uniform(-0.6, 0.6), c0h + 0.05, rng.uniform(belt_h, H_h - 0.2)))
        d = Vector((rng.uniform(-0.6, 0.6), -rng.uniform(0.5, 1.0), rng.uniform(0.2, 1.0)))
    else:              # pare-brise
        o = Vector((rng.uniform(-0.6, 0.6), c1h - 0.1, rng.uniform(belt_h, H_h - 0.2)))
        d = Vector((rng.uniform(-0.6, 0.6), rng.uniform(0.4, 0.9), rng.uniform(0.3, 1.0)))
    d.normalize()
    dist = (rng.random() ** 2.2) * farg("burst", 2.9) + 0.04
    p = o + d * dist
    p.z = max(0.03, p.z)
    k = rng.randrange(len(shard_protos))
    S_ = shard_sets[k]
    S_[0].append(hero_local(*p))
    S_[1].append((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
    sz = rng.uniform(0.025, 0.085) * (1.2 if dist > 1.2 else 1.0)
    S_[2].append((sz, sz, sz))
# colonne d'eclats qui monte du cratere vers les baskets du joueur
P_FEET = Vector(varg("ppos", (S_H - 0.6, U_H - 0.25, 4.9)))
r0h, r1h = sp_h["roof"]
crater_c = hero_local(0.0, (r0h + r1h) / 2, sp_h["H"] - 0.6)
feet_c = rp(P_FEET[0], P_FEET[1], P_FEET[2] - 1.2)
for i in range(int(farg("column", 150))):
    t = rng.random() ** 0.8
    c = crater_c.lerp(feet_c, t)
    spread = 0.25 + 0.9 * (1.0 - t) * t * 2.0
    p = c + Vector((rng.uniform(-1, 1) * spread, rng.uniform(-1, 1) * spread * 0.8, rng.uniform(-0.2, 0.2)))
    k = rng.randrange(len(shard_protos))
    S_ = shard_sets[k]
    S_[0].append(p)
    S_[1].append((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
    sz = rng.uniform(0.025, 0.07)
    S_[2].append((sz, sz, sz))
# eclats au sol autour des deux carcasses
for (s0, u0, n) in ((S_H, U_H, int(380 * N_GROUND)), (PAN_S, PAN_U, int(260 * N_GROUND))):
    for i in range(n):
        a = rng.uniform(0, 6.283)
        r = 0.9 + (rng.random() ** 0.7) * 2.4
        p = rp(s0 + math.sin(a) * r * 1.3, u0 + math.cos(a) * r, 0.015)
        k = rng.randrange(len(shard_protos))
        S_ = shard_sets[k]
        S_[0].append(p)
        S_[1].append((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28)))
        sz = rng.uniform(0.02, 0.05)
        S_[2].append((sz, sz, sz * 0.5))
for k, (p_, r_, s_) in enumerate(shard_sets):
    o = scatter_col(shard_protos[k], p_, r_, scales=s_, name="Shards%d" % k)

# poussiere d'impact au pied de la voiture
M_DUST = principled("Dust", lin(kit.arg("dustcol", "#efe5d3")), rough=1.0)
bm = bmesh.new()
rngd = random.Random(31)
N_DUST = int(farg("dust", 0))
for i in range(N_DUST):
    a = (i + rngd.uniform(-0.3, 0.3)) / N_DUST * 6.283
    ex, ey = 1.35 + rngd.uniform(0.0, 0.9), 2.65 + rngd.uniform(0.0, 0.9)
    p = Vector((math.cos(a) * ex, math.sin(a) * ey, rngd.uniform(0.05, 0.35)))
    r = rngd.uniform(0.22, 0.5)
    M = Matrix.Translation(p) @ Matrix.Diagonal((r * 1.25, r * 1.25, r * 0.85, 1.0))
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=M)
    for v in res["verts"]:
        v.co += Vector((rngd.uniform(-0.04, 0.04), rngd.uniform(-0.04, 0.04), rngd.uniform(-0.04, 0.04)))
if N_DUST == 0:
    tbox(bm, 0, 0.001, 0, 0.001, -5, -4.999, 0)
dust = new_obj("Dust", bm, [M_DUST])
set_smooth(dust, False)
dust.location = hero_local(0, 0, 0)
dust.rotation_euler = (0, 0, yaw_h)
dust.visible_shadow = False

# enjoliveurs
M_HUB = principled("Hubcap", lin("#e4e8ec"), rough=0.12, metal=1.0)


def hubcap(name, p_local, rot):
    bm = bmesh.new()
    cyl(bm, (0, 0, 0), 0.22, 0.035, 0, seg=28, axis="Z")
    cyl(bm, (0, 0, 0.03), 0.075, 0.04, 0, seg=18, axis="Z")
    cyl(bm, (0, 0, 0.012), 0.165, 0.02, 1, seg=28, axis="Z", r2=0.15)
    for k in range(6):
        a = k * math.pi / 3
        rbox(bm, (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.024), (0.11, 0.035, 0.015), rot=(0, 0, a), mi=0)
    ob = new_obj(name, bm, [M_HUB, M_BLACK])
    bevel_freeze(ob, width=0.006, segments=2, angle=30, harden=True)
    ob.location = hero_local(*p_local)
    ob.rotation_euler = rot
    return ob


hubcap("Hub1", (1.75, 1.55, 0.95), (math.radians(70), math.radians(15), math.radians(30)))
hubcap("Hub2", (-2.05, -1.1, 1.45), (math.radians(-55), math.radians(30), math.radians(-20)))
hubcap("Hub3", (2.45, -1.75, 0.42), (math.radians(80), math.radians(-10), math.radians(70)))

# valise jaillie du coffre, avec chemises
M_CASE = principled("Suitcase", lin(kit.arg("casecol", "#ffc21a")), rough=0.3, coat=0.6)
M_STRAP = principled("Strap", lin("#3a2a1c"), rough=0.7)


def suitcase(p_local, rot, open_deg=38):
    bm = bmesh.new()
    tbox(bm, -0.36, 0.36, -0.13, 0.0, -0.25, 0.25, 0)
    lid = tbox(bm, -0.36, 0.36, 0.0, 0.12, -0.25, 0.25, 0)
    lid += sbox(bm, 0.16, 0.20, 0.118, 0.13, -0.25, 0.25, 1)
    bmesh.ops.rotate(bm, cent=(0, 0, -0.25), matrix=Matrix.Rotation(math.radians(open_deg), 3, "X"), verts=lid)
    sbox(bm, 0.16, 0.20, -0.14, -0.128, -0.25, 0.25, 1)
    tbox(bm, -0.10, 0.10, -0.03, 0.03, 0.25, 0.29, 1)
    for x in (-0.33, 0.33):
        cyl(bm, (x, -0.10, -0.27), 0.03, 0.03, 1, seg=10, axis="X")
    ob = new_obj("Suitcase", bm, [M_CASE, M_STRAP])
    bevel_freeze(ob, width=0.03, segments=3, angle=30, harden=True)
    ob.location = hero_local(*p_local)
    ob.rotation_euler = rot
    k = farg("casescale", 1.3)
    ob.scale = (k, k, k)
    return ob


if kit.arg("nocase") != "1":
    suitcase(varg("casepos", (2.05, -1.3, 3.0)), tuple(math.radians(a) for a in varg("caserot", (-28.0, 22.0, -14.0))))

SHIRT = [(-0.13, -0.33), (0.13, -0.33), (0.13, 0.12), (0.26, 0.05), (0.32, 0.17), (0.16, 0.32), (0.06, 0.32), (0.0, 0.26),
         (-0.06, 0.32), (-0.16, 0.32), (-0.32, 0.17), (-0.26, 0.05), (-0.13, 0.12)]


def shirt(col, p_local, rot, bend=0.25, scale=1.0):
    m = principled("Shirt", lin(col), rough=0.8)
    bm = bmesh.new()
    vs = [bm.verts.new((x * scale, y * scale, 0.0)) for x, y in SHIRT]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=False)
    for v in bm.verts:
        v.co.z = bend * (v.co.x ** 2) * 3.0 + 0.04 * math.sin(v.co.y * 9.0)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.012)
    ob = new_obj("Shirt", bm, [m])
    set_smooth(ob, True)
    ob.location = hero_local(*p_local)
    ob.rotation_euler = rot
    return ob


shirt("#ffffff", (2.7, -2.4, 3.3), (math.radians(60), math.radians(20), math.radians(-30)))
shirt("#ff9ec4", (2.6, -0.2, 3.65), (math.radians(-30), math.radians(40), math.radians(70)), bend=-0.3)
shirt("#5cbcf5", (-1.75, -1.9, 2.75), (math.radians(20), math.radians(-50), math.radians(10)), bend=0.35)

# retroviseur arrache et petits morceaux
bm = bmesh.new()
tbox(bm, -0.09, 0.09, -0.05, 0.05, -0.07, 0.07, 0)
tbox(bm, -0.08, 0.08, -0.052, -0.045, -0.06, 0.06, 1)
mirror_ob = new_obj("Mirror", bm, [hero.data.materials[0], M_CHROME])
bevel_freeze(mirror_ob, width=0.015, segments=2)
mirror_ob.location = hero_local(-1.55, 0.9, 2.1)
mirror_ob.rotation_euler = (0.6, 0.9, 0.3)

# ------------------------------------------------------------------ le joueur (silhouette stylisee, de dos)
log("joueur")
M_SHIRT = principled("PShirt", lin(kit.arg("shirtcol", "#23315c")), rough=0.75)
M_SHORTS = principled("PShorts", lin("#1b1d24"), rough=0.8)
M_SKIN = principled("PSkin", lin("#c98b5e"), rough=0.6)
M_SHOE = principled("PShoe", lin(kit.arg("shoecol", "#f01a12")), rough=0.4, coat=0.3, emission=lin("#ff1a0d"), strength=farg("shoeglow", 0.5))
M_SOLE = principled("PSole", lin("#f7f5f0"), rough=0.5)
M_ACC = principled("PAccent", lin("#ffffff"), rough=0.4)
M_CAP = principled("PCap", lin(kit.arg("capcol", "#ffd23f")), rough=0.6)
M_SOCK = principled("PSock", lin("#f4f4f2"), rough=0.8)
SH_, SO_, SK_, SU_, SL_, SA_, CP_, SX_ = range(8)


def sneaker(bm, ankle, toe_dir, s=1.35):
    vs = []
    vs += tbox(bm, -0.064, 0.064, -0.012, 0.29, 0.0, 0.046, SL_, top=(-0.066, 0.066, -0.01, 0.285))
    vs += tbox(bm, -0.057, 0.057, 0.0, 0.25, 0.046, 0.118, SU_, top=(-0.05, 0.05, 0.0, 0.15))
    vs += tbox(bm, -0.059, 0.059, 0.18, 0.278, 0.046, 0.082, SA_, top=(-0.05, 0.05, 0.18, 0.248))
    vs += tbox(bm, -0.052, 0.052, -0.004, 0.11, 0.118, 0.165, SU_)
    vs += tbox(bm, -0.03, 0.03, 0.10, 0.19, 0.10, 0.132, SL_, top=(-0.028, 0.028, 0.085, 0.15))
    vs += tbox(bm, -0.034, 0.034, -0.018, 0.006, 0.05, 0.175, SU_)
    yv = Vector(toe_dir).normalized()
    zup = Vector((0, 0, 1))
    xv = yv.cross(zup).normalized()
    zv = xv.cross(yv).normalized()
    R = Matrix((xv, yv, zv)).transposed().to_4x4()
    origin = Vector(ankle) - zv * 0.10 * s - yv * 0.05 * s
    M = Matrix.Translation(origin) @ R @ Matrix.Diagonal((s, s, s, 1.0))
    bmesh.ops.transform(bm, matrix=M, verts=vs)


def build_player(pose):
    bm = bmesh.new()
    if pose == "jump":
        J = dict(hipL=(-0.10, 0.0, -0.05), hipR=(0.10, 0.0, -0.05),
                 kneeL=(-0.14, 0.30, -0.26), kneeR=(0.15, 0.22, -0.36),
                 ankL=(-0.15, 0.10, -0.62), ankR=(0.16, -0.02, -0.71),
                 neck=(0, 0.10, 0.58), head=(0, 0.13, 0.73),
                 shL=(-0.19, 0.06, 0.50), shR=(0.19, 0.06, 0.50),
                 elL=(-0.43, 0.05, 0.62), elR=(0.43, 0.10, 0.66),
                 haL=(-0.55, 0.04, 0.86), haR=(0.55, 0.15, 0.88))
        toes = {"L": (0.0, 1.0, float(farg("toel", -0.08))), "R": (0.05, 1.0, float(farg("toer", -0.16)))}
        lean = 0.10
    else:  # reception accroupie dans le cratere
        J = dict(hipL=(-0.11, 0.0, -0.05), hipR=(0.11, 0.0, -0.05),
                 kneeL=(-0.20, 0.36, -0.22), kneeR=(0.21, 0.33, -0.25),
                 ankL=(-0.22, 0.12, -0.58), ankR=(0.24, 0.08, -0.60),
                 neck=(0, 0.20, 0.55), head=(0, 0.25, 0.69),
                 shL=(-0.19, 0.15, 0.48), shR=(0.19, 0.15, 0.48),
                 elL=(-0.47, 0.18, 0.42), elR=(0.47, 0.22, 0.46),
                 haL=(-0.70, 0.26, 0.50), haR=(0.70, 0.30, 0.56))
        toes = {"L": (-0.15, 1.0, -0.05), "R": (0.15, 1.0, -0.05)}
        lean = 0.20
    # bassin / short / torse
    tbox(bm, -0.18, 0.18, -0.12, 0.12, -0.20, 0.03, SO_, top=(-0.175, 0.175, -0.115, 0.125))
    tbox(bm, -0.165, 0.165, -0.11, 0.11, -0.04, 0.53, SH_, top=(-0.205, 0.205, -0.115 + lean, 0.105 + lean))
    for sd in ("L", "R"):
        hip, knee, ank = Vector(J["hip" + sd]), Vector(J["knee" + sd]), Vector(J["ank" + sd])
        mid = hip.lerp(knee, 0.55)
        capsule(bm, hip, mid, 0.095, 0.088, SO_)
        capsule(bm, mid, knee, 0.068, 0.066, SK_)
        sock = knee.lerp(ank, 0.72)
        capsule(bm, knee, sock, 0.064, 0.054, SK_)
        capsule(bm, sock, ank, 0.056, 0.052, SX_)
        sneaker(bm, ank, toes[sd], s=farg("shoescale", 1.75))
        sh, el, ha = Vector(J["sh" + sd]), Vector(J["el" + sd]), Vector(J["ha" + sd])
        capsule(bm, sh, sh.lerp(el, 0.45), 0.075, 0.068, SH_)
        capsule(bm, sh.lerp(el, 0.45), el, 0.054, 0.05, SK_)
        capsule(bm, el, ha, 0.05, 0.045, SK_)
        ball(bm, ha, 0.058, SK_)
    neck, head = Vector(J["neck"]), Vector(J["head"])
    capsule(bm, Vector((0, lean * 0.7, 0.5)), neck, 0.055, 0.05, SK_)
    ball(bm, head, 0.118, SK_, seg=16, scale=(0.95, 1.0, 1.08))
    # casquette a l'envers (visiere vers la camera)
    ball(bm, head + Vector((0, 0, 0.035)), 0.125, CP_, seg=16, scale=(0.98, 1.02, 0.78))
    rbox(bm, head + Vector((0, -0.15, 0.05)), (0.17, 0.12, 0.02), rot=(math.radians(-12), 0, 0), mi=CP_)
    ob = new_obj("Player", bm, [M_SHIRT, M_SHORTS, M_SKIN, M_SHOE, M_SOLE, M_ACC, M_CAP, M_SOCK])
    bevel_freeze(ob, width=0.012, segments=2, angle=40, harden=True)
    return ob


POSE = "land" if COMP == "B" else kit.arg("pose", "jump")
player = build_player(POSE)

PSCALE = farg("pscale", 1.3)
player.scale = (PSCALE, PSCALE, PSCALE)
if POSE == "jump":
    P_S, P_U, P_Z = varg("ppos", (S_H - 0.6, U_H - 0.25, 4.9))
    player.location = rp(P_S, P_U, P_Z)
    player.rotation_euler = (math.radians(-6), math.radians(4), -heading(P_S) + math.radians(-8))
    player.visible_shadow = kit.arg("pshadow", "1") == "1"
    roof_next = CAR[NEXT_MODEL]["H"]
    bm = bmesh.new()
    if kit.arg("blob", "0") != "1":
        roof_next = -50.0
    bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1.0)
    blob = new_obj("Blob", bm, [blob_mat(farg("blobk", 0.75))])
    blob.location = rp(P_S, P_U, roof_next + 0.012)
    blob.scale = (0.55, 0.62, 1.0)
    blob.visible_shadow = False
else:
    r0, r1 = sp_h["roof"]
    P_S, P_U, P_Z = S_H + (r0 + r1) / 2, U_H, sp_h["H"] - farg("crater", 0.50) - 0.10 + 0.74 * PSCALE
    player.location = rp(P_S, P_U, P_Z)
    player.rotation_euler = (0, 0, -heading(P_S) + math.radians(-6))

# ------------------------------------------------------------------ portique en potence : TRAFFIC JAM / 100 KM + SINCE 1925
log("portique")
S_G = farg("sg", S_H + 90.0)
GU0, GU1 = farg("gu0", 8.8), farg("gu1", 20.4)
PZ0, PZ1 = 6.85, 12.05           # panneau bleu
YZ0, YZ1 = 5.45, 6.70            # panonceau jaune
AZ = PZ1 - 0.45                  # bas du bras en treillis
M_SIGN = principled("SignBlue", lin("#1d55b4"), rough=0.5)
M_SIGNW = principled("SignWhite", lin("#f5f6f2"), rough=0.45, emission=lin("#ffffff"), strength=farg("signglow", 0.35))
M_SIGNY = principled("SignYellow", lin("#ffc914"), rough=0.45, emission=lin("#ffc914"), strength=0.15)
M_SIGNK = principled("SignInk", lin("#15171c"), rough=0.5)
bm = bmesh.new()
# mat sur l'accotement droit + bras en treillis au-dessus des voies 3 et 4
tbox(bm, 21.0, 21.7, -0.35, 0.35, -1.2, AZ + 1.5, 0)
tbox(bm, 20.75, 21.95, -0.6, 0.6, -1.2, 0.4, 0)
for (y0, y1) in ((0.18, 0.34), (0.66, 0.82)):
    tbox(bm, GU0 - 0.5, 21.0, y0, y1, AZ + 1.1, AZ + 1.3, 0)
    tbox(bm, GU0 - 0.5, 21.0, y0, y1, AZ, AZ + 0.2, 0)
x = GU0 - 0.4
while x < 20.6:
    for (y0, y1) in ((0.2, 0.32), (0.68, 0.8)):
        tbox(bm, x, x + 0.08, y0, y1, AZ + 0.15, AZ + 1.15, 0, top=(x + 0.95, x + 1.03, y0, y1))
    tbox(bm, x, x + 0.07, 0.2, 0.8, AZ + 0.15, AZ + 0.23, 0)
    x += 1.1
for u in (GU0 + 1.6, GU1 - 1.6):
    tbox(bm, u - 0.07, u + 0.07, 0.0, 0.3, YZ0 + 0.3, AZ + 0.2, 0)
gantry = new_obj("Gantry", bm, [M_STEEL])
bevel_freeze(gantry, width=0.02, segments=1, angle=30, harden=True)
place(gantry, S_G, 0.0, 0.0)
bm = bmesh.new()
tbox(bm, GU0 - 0.16, GU1 + 0.16, -0.12, -0.02, PZ0 - 0.16, PZ1 + 0.16, 1)
tbox(bm, GU0, GU1, -0.18, -0.12, PZ0, PZ1, 0)
mid = (GU0 + GU1) / 2
tbox(bm, mid - 4.1, mid + 4.1, -0.12, -0.02, YZ0, YZ1, 2)
tbox(bm, mid - 4.02, mid + 4.02, -0.14, -0.12, YZ0 + 0.06, YZ1 - 0.06, 3)
tbox(bm, mid - 3.95, mid + 3.95, -0.15, -0.13, YZ0 + 0.1, YZ1 - 0.1, 2)
panels = new_obj("Panels", bm, [M_SIGN, M_SIGNW, M_SIGNY, M_SIGNK])
bevel_freeze(panels, width=0.04, segments=2, angle=30, harden=True)
place(panels, S_G, 0.0, 0.0)


def sign_text(body, u, z, cap, s, mat, max_w=None, weight=0.03, spacing=1.0):
    cu = bpy.data.curves.new("SignTxt", "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(kit.INTER, check_existing=True)
    size = cap / 0.727
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.offset = weight * size
    cu.extrude = 0.006
    cu.space_character = spacing
    cu.materials.append(mat)
    ob = bpy.data.objects.new("SignTxt", cu)
    link(ob)
    ob.location = rp(s, u, z)
    ob.rotation_euler = (math.radians(90), 0, -heading(s))
    if max_w:
        bpy.context.view_layer.update()
        w = ob.dimensions.x
        if w > max_w:
            k = max_w / w
            ob.scale = (k, k, 1.0)
    return ob


TW = GU1 - GU0 - 1.0
sign_text("TRAFFIC JAM", mid, PZ1 - 1.35, farg("cap1", 1.3), S_G - 0.2, M_SIGNW, max_w=TW)
sign_text("100 KM", mid, PZ0 + 1.45, farg("cap2", 1.85), S_G - 0.2, M_SIGNW, max_w=TW, weight=0.045)
sign_text("SINCE 1925", mid, (YZ0 + YZ1) / 2, 0.78, S_G - 0.17, M_SIGNK, max_w=7.4, weight=0.035, spacing=1.06)

# ------------------------------------------------------------------ le feu tricolore geant
log("feu geant")
L_S = farg("ls", 2600.0)
L_SCALE = farg("lscale", 4.6)
L_RED = farg("lred", 20.0)
M_TLH = principled("TL_Housing", lin("#20262a"), rough=0.45, aov="lmask")
M_TLB = principled("TL_Border", lin("#f0c43a"), rough=0.5, aov="lmask")
M_TLR = principled("TL_Red", lin("#ff3b24"), rough=0.2, emission=(1.0, 0.045, 0.02), strength=L_RED, aov="lmask")
M_TLA = principled("TL_Amber", lin("#3d2604"), rough=0.12, aov="lmask")
M_TLG = principled("TL_Green", lin("#06301f"), rough=0.12, aov="lmask")
M_TLP = principled("TL_Pole", lin("#4c5459"), rough=0.5, metal=0.5, aov="lmask")
bm = bmesh.new()
HP = farg("lpole", 42.0)          # hauteur du mat (unites "feu de 120 m")
HW, HH, HD = 11.0, 33.0, 7.0
cyl(bm, (0, 0, HP / 2), 2.3, HP, 5, seg=24, axis="Z", r2=1.9)
cyl(bm, (0, 0, 1.5), 4.5, 3.0, 5, seg=24, axis="Z")
tbox(bm, -HW, HW, -HD, HD, HP, HP + 2 * HH, 0)
tbox(bm, -HW - 2.6, HW + 2.6, HD - 0.2, HD + 0.8, HP - 2.6, HP + 2 * HH + 2.6, 1)
tbox(bm, -HW - 2.0, HW + 2.0, HD - 0.6, HD + 0.9, HP - 2.0, HP + 2 * HH + 2.0, 0)
LAMP_R = 8.6
for k, mi in enumerate((4, 3, 2)):
    zc = HP + HH * 2 * (k + 0.5) / 3
    cyl(bm, (0, -HD - 0.4, zc), LAMP_R, 0.8, mi, seg=36, axis="Y")
    # visiere
    tbox(bm, -LAMP_R - 0.8, LAMP_R + 0.8, -HD - 7.5, -HD, zc + LAMP_R + 0.4, zc + LAMP_R + 1.4, 0,
         top=(-LAMP_R - 0.8, LAMP_R + 0.8, -HD - 6.0, -HD))
    sbox(bm, LAMP_R + 0.2, LAMP_R + 0.9, -HD - 5.5, -HD, zc - 1.5, zc + LAMP_R + 1.4, 0, top=(LAMP_R + 0.2, LAMP_R + 0.9, -HD - 7.5, -HD))
tl = new_obj("GiantLight", bm, [M_TLH, M_TLB, M_TLR, M_TLA, M_TLG, M_TLP])
bevel_freeze(tl, width=0.6, segments=2, angle=30, harden=True)
tl.scale = (L_SCALE, L_SCALE, L_SCALE)
L_POS = rp(L_S, farg("lu", 0.0), -2.0)
tl.location = L_POS

# ------------------------------------------------------------------ cameras
PRESETS = {
    # cam (u, s-rel, z), cible (u, s-rel, z), focale, shift
    "A": dict(cam=(9.2, -11.5, 5.8), tgt=(12.3, 48.5, -3.17), lens=26.0, shift=(0.0, 0.0)),
    "B": dict(cam=(9.4, -5.6, 3.4), tgt=(7.4, 40.0, 1.6), lens=26.0, shift=(0.0, 0.0)),
    "C": dict(cam=(13.5, -26.0, 16.5), tgt=(7.0, 38.0, 0.0), lens=30.0, shift=(0.0, 0.0)),
}
# vues de controle : joueur de dos, de profil, voiture ecrasee de pres
PRESETS["PB"] = dict(cam=(7.4 + 0.6, -6.6, 6.2), tgt=(7.4, -0.6, 5.4), lens=50.0, shift=(0.0, 0.0))
PRESETS["PS"] = dict(cam=(7.4 + 6.0, -0.1, 5.4), tgt=(7.4, -0.6, 5.4), lens=50.0, shift=(0.0, 0.0))
PRESETS["PH"] = dict(cam=(7.75 + 2.6, -7.5, 5.2), tgt=(7.75, 0.0, 1.0), lens=40.0, shift=(0.0, 0.0))
pr = PRESETS[COMP]
cu_, cs_, cz_ = varg("cam", pr["cam"])
tu_, ts_, tz_ = varg("tgt", pr["tgt"])
cam_loc = rp(S_H + cs_, cu_, cz_)
cam_tgt = rp(S_H + ts_, tu_, tz_)
cam = kit.camera(cam_loc, cam_tgt, lens=farg("lens", pr["lens"]), shift=varg("shift", pr["shift"]))
cam.data.clip_start = 0.5
cam.data.clip_end = 60000
# le feu fait face a la camera
dxy = Vector((cam_loc.x - L_POS.x, cam_loc.y - L_POS.y))
tl.rotation_euler = (0, 0, math.atan2(dxy.x, -dxy.y))


# ------------------------------------------------------------------ compositing : brume de chaleur, bloom, vignette
def post_haze(haze_col, amt=0.85, dist=1400.0, start=30.0, light_haze=0.45, bloom=0.5, threshold=1.6, bloom_size=None, vignette=0.22):
    vl = bpy.context.view_layer
    vl.use_pass_mist = True
    a = vl.aovs.add()
    a.name = "lmask"
    a.type = "VALUE"
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = 0.0, 50000.0, "LINEAR"
    g = bpy.data.node_groups.new("CompHaze", "CompositorNodeTree")
    sc.compositing_node_group = g
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")

    def M(op, a_, b_=None, clamp=False):
        n = g.nodes.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a_, b_)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                g.links.new(v, n.inputs[i])
        return n.outputs[0]

    mist = rl.outputs["Mist"]
    d = M("MULTIPLY", mist, 50000.0)
    d2 = M("MAXIMUM", M("SUBTRACT", d, start), 0.0)
    e = M("EXPONENT", M("DIVIDE", d2, -dist))
    f = M("MULTIPLY", M("SUBTRACT", 1.0, e), amt)
    f = M("MULTIPLY", f, M("LESS_THAN", mist, 0.999))
    lm = rl.outputs["lmask"]
    f = M("MULTIPLY", f, M("SUBTRACT", 1.0, M("MULTIPLY", lm, 1.0 - light_haze)), clamp=True)
    mx = g.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MIX"
    g.links.new(f, mx.inputs[0])
    g.links.new(rl.outputs["Image"], mx.inputs[6])
    mx.inputs[7].default_value = (*haze_col, 1.0)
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
        if bloom_size is not None:
            try:
                gl.inputs["Size"].default_value = bloom_size
            except Exception as ex:
                print("bloom size:", ex)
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


post_haze(HAZE, amt=farg("hazeamt", 0.88), dist=farg("hazed", 1800.0), start=farg("hazes", 50.0),
          light_haze=farg("lhaze", 0.2), bloom=farg("bloom", 0.7), threshold=farg("bth", 2.6),
          bloom_size=farg("bsize", 0.72), vignette=farg("vig", 0.32))

log("rendu")
TITLE_POS = varg("tpos", (0.245, 0.905))
kw = dict(sub="A 100-kilometer traffic jam. One pair of sneakers. Jump.", pos=TITLE_POS, height=farg("th", 0.108),
          color=varg("tcol", (1.0, 0.80, 0.13)), outline=(0.05, 0.04, 0.06), outline_w=0.06, shadow=0.5,
          weight=0.02, spacing=1.0, rot=farg("trot", 3.0), sub_height=farg("sh2", 0.022),
          sub_pos=varg("spos", (TITLE_POS[0], TITLE_POS[1] - 0.084)))
kit.render_keyart(kit.out_path(), "STOMPWAY" if WITH_TITLE else None, **kw)
log("fini")
