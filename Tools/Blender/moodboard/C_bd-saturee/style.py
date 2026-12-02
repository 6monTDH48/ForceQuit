# FORCE QUIT - direction artistique C « BD saturée »
# Module de style commun aux huit planches (NN_sujet.py dans ce dossier).
# Rendu : EEVEE sans lancer de rayons, vue « Standard » (les hex sortent tels quels),
# aplats par Shader to RGB + seuils, trame de points en espace écran dans les ombres,
# lumière de bord colorée calculée dans le shader, contours encrés par coque inversée.
# Tout se transpose en Unity URP : Shader Graph toon (rampe), coque inversée, trame écran.
import os
import sys
import math
import random
import colorsys

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, Quaternion, Euler  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

A = kit.arg
FREDOKA = os.path.join(KIT, "fonts", "Fredoka-Bold.woff2")
MONO = os.path.join(kit.FONTS, "DejaVuSansMono.woff2")
INTER = kit.INTER

# ------------------------------------------------------------------ palette
PAL = {
    "nuit": "#1B1F3B", "bleu": "#2D7FF9", "jaune": "#FFD23F", "rouge": "#EE4266",
    "cyan": "#3BCEAC", "blanc": "#FFF8EC", "encre": "#111111",
    "vision": "#35D46A", "memoire": "#FF9F1C", "froid": "#8EE8FF", "energie": "#9B5DE5", "voix": "#EE4266",
    "rose": "#FF8FAB", "peau": "#FFC59A",
}
# trios (lumière, ombre, trame) : les ombres glissent vers le bleu-violet, jamais vers le gris
TONES = {
    "jaune": ("#FFD23F", "#F29A2E", "#C2571D"),
    "bleu": ("#2D7FF9", "#2147B8", "#1B1F3B"),
    "rouge": ("#EE4266", "#B02550", "#6E1840"),
    "cyan": ("#3BCEAC", "#1E8E8A", "#145C66"),
    "blanc": ("#FFF8EC", "#C9C2E0", "#8C84B8"),
    "creme": ("#F3E9D2", "#BDB2CF", "#7F76A8"),
    "nuit": ("#2E3566", "#1B1F3B", "#111327"),
    "indigo": ("#3949A3", "#273277", "#1B1F3B"),
    "encre": ("#24263A", "#151622", "#0C0C12"),
    "vision": ("#35D46A", "#1E8F55", "#125C40"),
    "memoire": ("#FF9F1C", "#D2601A", "#8A3414"),
    "froid": ("#8EE8FF", "#4FA6E0", "#2B5FA8"),
    "energie": ("#9B5DE5", "#6233A8", "#3A1D6E"),
    "voix": ("#EE4266", "#B02550", "#6E1840"),
    "peau": ("#FFC59A", "#E08566", "#A8524A"),
    "acier": ("#A9B8D6", "#6874A0", "#3E4570"),
    "or": ("#FFD23F", "#E8892A", "#9A4A16"),
    "cuivre": ("#FF8A4C", "#C44E2B", "#6E2A18"),
    "pcb": ("#2FBF71", "#1A7F55", "#0F4F3A"),
    "rose": ("#FF8FAB", "#D9577E", "#8E2E52"),
    "kaki": ("#C8A85A", "#8C6E3A", "#5A4426"),
    "bois": ("#E8A45C", "#B0683A", "#6E3A22"),
}


def srgb(c):
    if isinstance(c, str) and not c.startswith("#"):
        c = TONES[c][0] if c in TONES else PAL[c]
    if isinstance(c, str):
        h = c.lstrip("#")
        return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(float(x) for x in c[:3])


def lin(c):
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in srgb(c))


def mixs(a, b, t):
    a, b = srgb(a), srgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def auto_tones(c):
    r, g, b = srgb(c)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def shift(hh, to, k):
        d = ((to - hh + 0.5) % 1.0) - 0.5
        return (hh + d * k) % 1.0
    sh = colorsys.hsv_to_rgb(shift(h, 0.7, 0.12), min(1.0, s * 1.08 + 0.08), v * 0.68)
    dp = colorsys.hsv_to_rgb(shift(h, 0.7, 0.22), min(1.0, s * 1.1 + 0.12), v * 0.42)
    return srgb(c), sh, dp


def tones(c, shade=None, deep=None):
    if isinstance(c, str) and c in TONES:
        b, s, d = (srgb(x) for x in TONES[c])
    elif isinstance(c, str) and c in PAL:
        b, s, d = auto_tones(PAL[c])
    else:
        b, s, d = auto_tones(c)
    if shade is not None:
        s = srgb(TONES[shade][0] if isinstance(shade, str) and shade in TONES else shade)
    if deep is not None:
        d = srgb(TONES[deep][0] if isinstance(deep, str) and deep in TONES else deep)
    return b, s, d


def col(c):
    """Couleur unique : clé de TONES/PAL (teinte claire) ou hex."""
    if isinstance(c, str) and c in TONES:
        return srgb(TONES[c][0])
    if isinstance(c, str) and c in PAL:
        return srgb(PAL[c])
    return srgb(c)


# ------------------------------------------------------------------ état de la scène
S = dict(sc=None, cam=None, sun=None)
LOOK = dict(gain=1.0, t1=0.07, t2=0.42, t3=0.9, cells=240.0, dot=0.64, deepdot=0.30, rimw=0.62,
            rimdir=(1.0, 0.3, -0.4), rimcol="cyan", fogs=8.0, foge=60.0, fogn=4.0, fogmax=0.0, fogcol="bleu")


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


class NB:
    """Petit constructeur de nœuds (matériaux et groupes)."""

    def __init__(self, tree, clear=True):
        self.t = tree
        if clear:
            tree.nodes.clear()

    def n(self, kind, **kw):
        node = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(node, k, v)
        return node

    def L(self, a, b):
        self.t.links.new(a, b)

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
            return
        if v is None:
            return
        dv = sock.default_value
        try:
            n = len(dv)
            if isinstance(v, (int, float)):
                v = (v,) * n
            elif len(v) == 3 and n == 4:
                v = tuple(v) + (1.0,)
        except TypeError:
            pass
        sock.default_value = v

    def m(self, op, a, b=None, c=None, clamp=False):
        node = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(node.inputs[0], a)
        if b is not None:
            self.put(node.inputs[1], b)
        if c is not None:
            self.put(node.inputs[2], c)
        return node.outputs[0]

    def vm(self, op, a, b=None):
        node = self.n("ShaderNodeVectorMath", operation=op)
        self.put(node.inputs[0], a)
        if b is not None:
            self.put(node.inputs[1], b)
        return node.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else node.outputs[0]

    def sep(self, v):
        node = self.n("ShaderNodeSeparateXYZ")
        self.put(node.inputs[0], v)
        return node.outputs[0], node.outputs[1], node.outputs[2]

    def comb(self, x, y, z, name=None):
        node = self.n("ShaderNodeCombineXYZ")
        if name:
            node.name = name
        self.put(node.inputs[0], x)
        self.put(node.inputs[1], y)
        self.put(node.inputs[2], z)
        return node.outputs[0]

    def mix(self, f, a, b):
        node = self.n("ShaderNodeMix", data_type="RGBA")
        self.put(node.inputs[0], f)
        self.put(node.inputs[6], a)
        self.put(node.inputs[7], b)
        return node.outputs[2]

    def value(self, name, v):
        node = self.n("ShaderNodeValue")
        node.name = name
        node.outputs[0].default_value = v
        return node.outputs[0]

    def rgb(self, name, c):
        node = self.n("ShaderNodeRGB")
        node.name = name
        node.outputs[0].default_value = tuple(lin(c)) + (1.0,)
        return node.outputs[0]

    def wn(self, v):
        node = self.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        self.put(node.inputs["Vector"], v)
        return node.outputs["Value"]


def _glossy(nb):
    for kind in ("ShaderNodeBsdfGlossy", "ShaderNodeBsdfAnisotropic"):
        try:
            return nb.n(kind)
        except Exception:
            continue
    raise RuntimeError("pas de noeud glossy")


# ------------------------------------------------------------------ groupes de nœuds partagés
def fog_group():
    ng = bpy.data.node_groups.get("BD_Brume")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("BD_Brume", "ShaderNodeTree")
    ng.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    nb = NB(ng)
    go = nb.n("NodeGroupOutput")
    cd = nb.n("ShaderNodeCameraData")
    mr = nb.n("ShaderNodeMapRange", interpolation_type="STEPPED", clamp=True)
    mr.name = "g_fog"
    nb.L(cd.outputs["View Distance"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = LOOK["fogs"]
    mr.inputs["From Max"].default_value = LOOK["foge"]
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 1.0
    mr.inputs["Steps"].default_value = LOOK["fogn"]
    f = nb.m("MULTIPLY", mr.outputs[0], nb.value("g_fogmax", LOOK["fogmax"]))
    nb.L(f, go.inputs["Fac"])
    nb.L(nb.rgb("g_fogcol", col(LOOK["fogcol"])), go.inputs["Color"])
    return ng


def toon_group():
    ng = bpy.data.node_groups.get("BD_Toon")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("BD_Toon", "ShaderNodeTree")
    iface = ng.interface
    for name, kind, dv in (("Base", "NodeSocketColor", (0.8, 0.8, 0.8, 1)), ("Shade", "NodeSocketColor", (0.3, 0.3, 0.5, 1)),
                           ("Deep", "NodeSocketColor", (0.1, 0.1, 0.2, 1)), ("Hi", "NodeSocketColor", (1, 1, 1, 1)),
                           ("HiOn", "NodeSocketFloat", 0.0), ("Dots", "NodeSocketFloat", 1.0), ("Rim", "NodeSocketFloat", 1.0),
                           ("Gloss", "NodeSocketFloat", 0.0), ("Fog", "NodeSocketFloat", 1.0), ("Flat", "NodeSocketFloat", 0.0),
                           ("Bias", "NodeSocketFloat", 0.0)):
        s = iface.new_socket(name, in_out="INPUT", socket_type=kind)
        s.default_value = dv
    iface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    nb = NB(ng)
    gi = nb.n("NodeGroupInput")
    go = nb.n("NodeGroupOutput")
    I = gi.outputs
    # éclairage direct seul (pas de GI) -> luminance
    dif = nb.n("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nb.n("ShaderNodeShaderToRGB")
    nb.L(dif.outputs[0], s2r.inputs[0])
    bw = nb.n("ShaderNodeRGBToBW")
    nb.L(s2r.outputs["Color"], bw.inputs[0])
    Lr = nb.m("ADD", nb.m("MULTIPLY", bw.outputs[0], nb.value("g_gain", LOOK["gain"])), I["Bias"])
    Lv = nb.m("ADD", nb.m("MULTIPLY", Lr, nb.m("SUBTRACT", 1.0, I["Flat"])), I["Flat"])
    t1 = nb.value("g_t1", LOOK["t1"])
    t2 = nb.value("g_t2", LOOK["t2"])
    lit = nb.m("GREATER_THAN", Lv, t1)
    ht = nb.m("DIVIDE", nb.m("SUBTRACT", t2, Lv), nb.m("SUBTRACT", t2, t1), clamp=True)
    # trame : grille à 45 degrés en espace écran
    tc = nb.n("ShaderNodeTexCoord")
    wx, wy, _ = nb.sep(tc.outputs["Window"])
    cells = nb.value("g_cells", LOOK["cells"])
    sx = nb.m("MULTIPLY", wx, cells)
    sy = nb.m("MULTIPLY", nb.m("MULTIPLY", wy, cells), nb.value("g_aspect", 1080.0 / 1920.0))
    u = nb.m("MULTIPLY", nb.m("ADD", sx, sy), 0.70710678)
    v = nb.m("MULTIPLY", nb.m("SUBTRACT", sx, sy), 0.70710678)
    fu = nb.m("SUBTRACT", nb.m("FRACT", u), 0.5)
    fv = nb.m("SUBTRACT", nb.m("FRACT", v), 0.5)
    d = nb.m("SQRT", nb.m("ADD", nb.m("MULTIPLY", fu, fu), nb.m("MULTIPLY", fv, fv)))
    dot_lit = nb.m("MULTIPLY", nb.m("LESS_THAN", d, nb.m("MULTIPLY", ht, nb.value("g_dot", LOOK["dot"]))), I["Dots"])
    c_lit = nb.mix(dot_lit, I["Base"], I["Shade"])
    dot_sh = nb.m("MULTIPLY", nb.m("LESS_THAN", d, nb.value("g_deepdot", LOOK["deepdot"])), I["Dots"])
    c_sh = nb.mix(dot_sh, I["Shade"], I["Deep"])
    c = nb.mix(lit, c_sh, c_lit)
    hi = nb.m("MULTIPLY", nb.m("GREATER_THAN", Lv, nb.value("g_t3", LOOK["t3"])), I["HiOn"])
    c = nb.mix(hi, c, I["Hi"])
    # reflet dur (métal, verre, plastique brillant)
    gl = _glossy(nb)
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    gl.inputs["Roughness"].default_value = 0.18
    s2g = nb.n("ShaderNodeShaderToRGB")
    nb.L(gl.outputs[0], s2g.inputs[0])
    bwg = nb.n("ShaderNodeRGBToBW")
    nb.L(s2g.outputs["Color"], bwg.inputs[0])
    spec = nb.m("MULTIPLY", nb.m("GREATER_THAN", nb.m("MULTIPLY", bwg.outputs[0], nb.value("g_gain2", LOOK["gain"])), nb.value("g_spec", 0.55)), I["Gloss"])
    c = nb.mix(spec, c, nb.rgb("g_white", col("blanc")))
    # lumière de bord : bande franche du côté de la source de bord
    lw = nb.n("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    geo = nb.n("ShaderNodeNewGeometry")
    nd = nb.vm("DOT_PRODUCT", geo.outputs["Normal"], nb.comb(*LOOK["rimdir"], name="g_rimdir"))
    rim = nb.m("MULTIPLY", nb.m("GREATER_THAN", lw.outputs["Facing"], nb.value("g_rimw", LOOK["rimw"])), nb.m("GREATER_THAN", nd, 0.12))
    rim = nb.m("MULTIPLY", rim, I["Rim"])
    c = nb.mix(rim, c, nb.rgb("g_rimcol", col(LOOK["rimcol"])))
    # brume en aplats (paliers de distance)
    fg = nb.n("ShaderNodeGroup")
    fg.node_tree = fog_group()
    c = nb.mix(nb.m("MULTIPLY", fg.outputs["Fac"], I["Fog"]), c, fg.outputs["Color"])
    em = nb.n("ShaderNodeEmission")
    nb.L(c, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    nb.L(em.outputs[0], go.inputs["Shader"])
    return ng


def set_look(**kw):
    """Change les réglages globaux (lumière de bord, brume, trame) pour tous les matériaux."""
    LOOK.update(kw)
    tg = toon_group()
    fg = fog_group()
    for k in ("gain", "t1", "t2", "t3", "cells", "dot", "deepdot", "rimw"):
        nd = tg.nodes.get("g_" + k)
        if nd is not None:
            nd.outputs[0].default_value = LOOK[k]
    tg.nodes["g_gain2"].outputs[0].default_value = LOOK["gain"]
    rd = tg.nodes["g_rimdir"]
    for i in range(3):
        rd.inputs[i].default_value = LOOK["rimdir"][i]
    tg.nodes["g_rimcol"].outputs[0].default_value = tuple(lin(col(LOOK["rimcol"]))) + (1.0,)
    mr = fg.nodes["g_fog"]
    mr.inputs["From Min"].default_value = LOOK["fogs"]
    mr.inputs["From Max"].default_value = LOOK["foge"]
    mr.inputs["Steps"].default_value = LOOK["fogn"]
    fg.nodes["g_fogmax"].outputs[0].default_value = LOOK["fogmax"]
    fg.nodes["g_fogcol"].outputs[0].default_value = tuple(lin(col(LOOK["fogcol"]))) + (1.0,)
    sc = S["sc"]
    if sc is not None:
        tg.nodes["g_aspect"].outputs[0].default_value = sc.render.resolution_y / float(sc.render.resolution_x)


# ------------------------------------------------------------------ matériaux
_MATS = {}


def toon(name, c, shade=None, deep=None, hi=None, dots=1.0, rim=1.0, gloss=0.0, fog=1.0, flat=0.0, bias=0.0, cast=True):
    key = "BD_" + name
    if key in _MATS:
        return _MATS[key]
    b, s, d = tones(c, shade, deep)
    m = bpy.data.materials.new(key)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    g = nb.n("ShaderNodeGroup")
    g.node_tree = toon_group()
    g.name = "toon"
    g.inputs["Base"].default_value = tuple(lin(b)) + (1,)
    g.inputs["Shade"].default_value = tuple(lin(s)) + (1,)
    g.inputs["Deep"].default_value = tuple(lin(d)) + (1,)
    if hi is not None:
        g.inputs["Hi"].default_value = tuple(lin(col(hi))) + (1,)
        g.inputs["HiOn"].default_value = 1.0
    g.inputs["Dots"].default_value = dots
    g.inputs["Rim"].default_value = rim
    g.inputs["Gloss"].default_value = gloss
    g.inputs["Fog"].default_value = fog
    g.inputs["Flat"].default_value = flat
    g.inputs["Bias"].default_value = bias
    if cast:
        nb.L(g.outputs[0], out.inputs["Surface"])
    else:
        _no_cast(m, nb, g.outputs[0], out)
    m.diffuse_color = tuple(b) + (1,)
    _MATS[key] = m
    return m


def _no_cast(m, nb, shader_out, out):
    """Le matériau devient transparent pour les rayons d'ombre : il ne projette pas d'ombre."""
    lp = nb.n("ShaderNodeLightPath")
    tr = nb.n("ShaderNodeBsdfTransparent")
    mx = nb.n("ShaderNodeMixShader")
    nb.L(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nb.L(shader_out, mx.inputs[1])
    nb.L(tr.outputs[0], mx.inputs[2])
    nb.L(mx.outputs[0], out.inputs["Surface"])
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass


def flat(name, c, strength=1.0, fog=0.0, alpha=1.0, cast=False):
    """Aplat pur (interface, lettrage, écrans) : la couleur sort telle quelle. Ne projette pas d'ombre par défaut."""
    key = "BDF_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    em = nb.n("ShaderNodeEmission")
    cc = tuple(lin(col(c))) + (1,)
    if fog > 0:
        fg = nb.n("ShaderNodeGroup")
        fg.node_tree = fog_group()
        nb.L(nb.mix(nb.m("MULTIPLY", fg.outputs["Fac"], fog), cc, fg.outputs["Color"]), em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = cc
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nb.n("ShaderNodeBsdfTransparent")
        mx = nb.n("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        nb.L(tr.outputs[0], mx.inputs[1])
        nb.L(em.outputs[0], mx.inputs[2])
        nb.L(mx.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
    elif not cast:
        _no_cast(m, nb, em.outputs[0], out)
    else:
        nb.L(em.outputs[0], out.inputs["Surface"])
    _MATS[key] = m
    return m


def glow(name, c, strength=2.5):
    return flat("glow_" + name, c, strength=strength)


def ink_mat(c="encre", name="BD_Encre", cull=True, fog=1.0):
    key = name + ("" if cull else "_plat")
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    m.use_backface_culling = cull
    for attr in ("use_backface_culling_shadow", "use_backface_culling_lightprobe_volume"):
        try:
            setattr(m, attr, True)
        except Exception:
            pass
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    em = nb.n("ShaderNodeEmission")
    fg = nb.n("ShaderNodeGroup")
    fg.node_tree = fog_group()
    nb.L(nb.mix(nb.m("MULTIPLY", fg.outputs["Fac"], fog), tuple(lin(col(c))) + (1,), fg.outputs["Color"]), em.inputs["Color"])
    _no_cast(m, nb, em.outputs[0], out)
    _MATS[key] = m
    return m


def glass(name="verre", tint="#BDF4FF", alpha=0.28, streak=True, freq=1.3, edge="blanc"):
    """Verre de BD : teinte légère transparente + deux reflets diagonaux francs."""
    key = "BDG_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    tc = nb.n("ShaderNodeTexCoord")
    ox, oy, oz = nb.sep(tc.outputs["Object"])
    s = nb.m("FRACT", nb.m("MULTIPLY", nb.m("ADD", nb.m("MULTIPLY", ox, 0.8), oz), freq))
    band = nb.m("MAXIMUM", nb.m("MULTIPLY", nb.m("GREATER_THAN", s, 0.10), nb.m("LESS_THAN", s, 0.145)),
                nb.m("MULTIPLY", nb.m("GREATER_THAN", s, 0.19), nb.m("LESS_THAN", s, 0.205)))
    if not streak:
        band = nb.m("MULTIPLY", band, 0.0)
    em = nb.n("ShaderNodeEmission")
    nb.L(nb.mix(band, tuple(lin(col(tint))) + (1,), tuple(lin(col(edge))) + (1,)), em.inputs["Color"])
    tr = nb.n("ShaderNodeBsdfTransparent")
    mx = nb.n("ShaderNodeMixShader")
    nb.L(nb.m("ADD", alpha, nb.m("MULTIPLY", band, 1.0 - alpha)), mx.inputs[0])
    nb.L(tr.outputs[0], mx.inputs[1])
    nb.L(em.outputs[0], mx.inputs[2])
    nb.L(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    try:
        m.use_backface_culling = True
    except Exception:
        pass
    _MATS[key] = m
    return m


def led_mat(name="led", colors=("jaune", "cyan", "rouge", "blanc", "cyan"), off="nuit", on_ratio=0.72, strength=2.2):
    """Voyants : couleur et allumage tirés au hasard par voyant (position monde), comme un tampon d'instances Unity."""
    key = "BDL_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    geo = nb.n("ShaderNodeNewGeometry")
    cell = nb.vm("FLOOR", nb.vm("MULTIPLY", geo.outputs["Position"], (9.0, 9.0, 9.0)))
    r = nb.wn(cell)
    r2 = nb.wn(nb.vm("ADD", cell, (3.1, 7.7, 1.3)))
    ramp = nb.n("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    n = len(colors)
    els[0].position = 0.0
    els[0].color = tuple(lin(col(colors[0]))) + (1,)
    els[1].position = 1.0 / n
    els[1].color = tuple(lin(col(colors[1 % n]))) + (1,)
    for i in range(2, n):
        e = els.new(i / float(n))
        e.color = tuple(lin(col(colors[i]))) + (1,)
    nb.L(r, ramp.inputs[0])
    on = nb.m("LESS_THAN", r2, on_ratio)
    c = nb.mix(on, tuple(lin(col(off))) + (1,), ramp.outputs[0])
    em = nb.n("ShaderNodeEmission")
    nb.L(c, em.inputs["Color"])
    nb.L(nb.m("ADD", 1.0, nb.m("MULTIPLY", on, strength - 1.0)), em.inputs["Strength"])
    nb.L(em.outputs[0], out.inputs["Surface"])
    _MATS[key] = m
    return m


def INK():
    return ink_mat()


def INKF():
    return ink_mat(cull=False)


# ------------------------------------------------------------------ contour encré (coque inversée)
def px_to_m(px, loc):
    cam = S["cam"]
    sc = S["sc"]
    if cam is None:
        return 0.01 * px
    d = (Vector(loc) - cam.matrix_world.translation).length
    return px * d * cam.data.sensor_width / (cam.data.lens * sc.render.resolution_x)


def ink(obj, px=3.0, w=None, c=None, fog=1.0):
    """Coque inversée : Solidify vers l'extérieur, normales retournées, matériau encre en face arrière."""
    if obj is None or obj.type != "MESH":
        return obj
    if c is None and fog == 1.0:
        mat = INK()
    else:
        mat = ink_mat(c or "encre", name="BD_Encre_%s_%d" % (c or "encre", int(fog * 100)), fog=fog)
    me = obj.data
    if len(me.materials) == 0:
        me.materials.append(toon("gris", "acier"))
    base = [m for m in me.materials if m is None or not m.name.startswith("BD_Encre")]
    n = len(base)
    if not any(m is not None and m.name.startswith("BD_Encre") for m in me.materials):
        for _ in range(n):
            me.materials.append(mat)
    if w is None:
        bpy.context.view_layer.update()
        mw = obj.matrix_world
        center = mw @ (sum((Vector(b) for b in obj.bound_box), Vector()) / 8.0)
        sc_ = mw.to_scale()
        w = px_to_m(px, center) / max(1e-6, (abs(sc_.x) + abs(sc_.y) + abs(sc_.z)) / 3.0)
    md = obj.modifiers.new("Encre", "SOLIDIFY")
    md.thickness = -w
    md.offset = -1.0
    md.use_flip_normals = True
    md.use_rim = False
    md.use_even_offset = False
    md.use_quality_normals = True
    md.material_offset = n
    return obj


# ------------------------------------------------------------------ maillages
def mesh_obj(name, bm, mats, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mt in mats:
        me.materials.append(mt)
    o = link(bpy.data.objects.new(name, me))
    if parent is not None:
        o.parent = parent
    return o


def bm_box(bm, c, s, mat=0, top_scale=(1.0, 1.0)):
    cx, cy, cz = c
    hx, hy, hz = s[0] / 2.0, s[1] / 2.0, s[2] / 2.0
    vs = []
    for level in (0, 1):
        z = cz - hz if level == 0 else cz + hz
        kx, ky = (1.0, 1.0) if level == 0 else top_scale
        for (dx, dy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new((cx + dx * hx * kx, cy + dy * hy * ky, z)))
    fs = []
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new([vs[i] for i in idx])
        f.material_index = mat
        fs.append(f)
    return fs


def bm_gridbox(bm, c, s, n=(3, 3, 4), mat=0, pillow=(0.0, 0.0, 0.0), taper=(1.0, 1.0)):
    """Boîte subdivisée soudée, bombée au centre de chaque face (pillow en mètres par axe)."""
    nx, ny, nz = n
    vmap = {}

    def V(i, j, k):
        key = (i, j, k)
        if key not in vmap:
            qx, qy, qz = 2.0 * i / nx - 1, 2.0 * j / ny - 1, 2.0 * k / nz - 1
            t = (qz + 1) * 0.5
            kx = 1.0 + (taper[0] - 1.0) * t
            ky = 1.0 + (taper[1] - 1.0) * t
            x = qx * s[0] / 2 * kx + pillow[0] * qx * (1 - qy * qy) * (1 - qz * qz)
            y = qy * s[1] / 2 * ky + pillow[1] * qy * (1 - qx * qx) * (1 - qz * qz)
            z = qz * s[2] / 2 + pillow[2] * qz * (1 - qx * qx) * (1 - qy * qy)
            vmap[key] = bm.verts.new((c[0] + x, c[1] + y, c[2] + z))
        return vmap[key]
    faces = []

    def quad(a, b, cc, d):
        f = bm.faces.new((a, b, cc, d))
        f.material_index = mat
        faces.append(f)
    for i in (0, nx):
        for j in range(ny):
            for k in range(nz):
                quad(V(i, j, k), V(i, j + 1, k), V(i, j + 1, k + 1), V(i, j, k + 1))
    for j in (0, ny):
        for i in range(nx):
            for k in range(nz):
                quad(V(i, j, k), V(i + 1, j, k), V(i + 1, j, k + 1), V(i, j, k + 1))
    for k in (0, nz):
        for i in range(nx):
            for j in range(ny):
                quad(V(i, j, k), V(i + 1, j, k), V(i + 1, j + 1, k), V(i, j + 1, k))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces


def _mat_faces(res, mat, smooth=False):
    fs = set()
    for v in res["verts"]:
        for f in v.link_faces:
            fs.add(f)
    for f in fs:
        f.material_index = mat
        f.smooth = smooth
    return fs


def bm_cyl(bm, c, r, depth, axis="Z", seg=16, mat=0, r2=None, smooth=True):
    rot = {"Z": Matrix.Identity(4), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(math.pi / 2, 4, "X")}[axis]
    M = Matrix.Translation(Vector(c)) @ rot
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth, matrix=M)
    fs = _mat_faces(res, mat, smooth)
    for f in fs:
        if abs(f.normal.dot(rot.to_3x3() @ Vector((0, 0, 1)))) > 0.9:
            f.smooth = False
    return fs


def bm_sphere(bm, c, r, seg=16, rings=10, mat=0, scale=(1, 1, 1)):
    M = Matrix.Translation(Vector(c)) @ Matrix.Diagonal(tuple(scale) + (1,))
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r, matrix=M)
    return _mat_faces(res, mat, True)


def bevel(ob, width, segs=2, angle=35.0, harden=False):
    md = ob.modifiers.new("Bevel", "BEVEL")
    md.width = width
    md.segments = segs
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angle)
    md.harden_normals = harden
    return md


def smooth(ob, on=True):
    for p in ob.data.polygons:
        p.use_smooth = on
    return ob


def apply_mods(ob):
    return kit.apply_mods(ob)


def tube(name, pts, r, mat, parent=None, res=6, radii=None, caps=True, smooth_path=True):
    """Câble, tuyau, manche : courbe convertie en maillage (pour pouvoir l'encrer)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.use_fill_caps = caps
    if smooth_path and len(pts) > 2:
        sp = cu.splines.new("NURBS")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
            if radii is not None:
                sp.points[i].radius = radii[i]
        sp.use_endpoint_u = True
        sp.order_u = min(4, len(pts))
        sp.resolution_u = 10
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
            if radii is not None:
                sp.points[i].radius = radii[i]
    tmp = link(bpy.data.objects.new(name + "_c", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    smooth(o)
    if parent is not None:
        o.parent = parent
    return o


def text_mesh(body, size=1.0, font=None, extrude=0.1, bevel_d=0.0, align="CENTER", spacing=1.0, offset=0.0,
              mats=None, name="Texte", parent=None, valign="CENTER"):
    """Texte converti en maillage. mats=(face, côté) : la face avant (+Z) et l'arrière prennent mats[0], les flancs mats[1]."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font or FREDOKA, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel_d
    cu.bevel_resolution = 1
    cu.align_x = align
    cu.align_y = valign
    cu.space_character = spacing
    cu.offset = offset
    cu.resolution_u = 4
    tmp = link(bpy.data.objects.new(name + "_c", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    mats = mats or (flat("encre_txt", "encre"),)
    for mt in mats:
        me.materials.append(mt)
    if len(mats) > 1:
        for p in me.polygons:
            p.material_index = 0 if abs(p.normal.z) > 0.7 else 1
    o = link(bpy.data.objects.new(name, me))
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ formes 2D (dessinées dans le plan XY, face +Z)
def ellipse(cx, cy, rx, ry, n=40, a0=0.0, a1=None):
    if a1 is None:
        return [(cx + rx * math.cos(a0 + 2 * math.pi * i / n), cy + ry * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / (n - 1)), cy + ry * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


def star_pts(n=5, r1=1.0, r0=0.45, jitter=0.0, seed=0, rot=0.0, cx=0.0, cy=0.0, sx=1.0, sy=1.0):
    rnd = random.Random(seed)
    pts = []
    for i in range(2 * n):
        a = rot + i * math.pi / n + rnd.uniform(-jitter, jitter) * math.pi / n * 0.6
        r = (r1 if i % 2 == 0 else r0) * (1 + rnd.uniform(-jitter, jitter))
        pts.append((cx + r * math.cos(a) * sx, cy + r * math.sin(a) * sy))
    return pts


def rrect(w, h, r, n=6, cx=0.0, cy=0.0):
    r = min(r, w / 2, h / 2)
    pts = []
    for (qx, qy, a0) in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, math.pi / 2), (-w / 2 + r, -h / 2 + r, math.pi), (w / 2 - r, -h / 2 + r, 1.5 * math.pi)):
        for i in range(n + 1):
            a = a0 + (math.pi / 2) * i / n
            pts.append((cx + qx + r * math.cos(a), cy + qy + r * math.sin(a)))
    return pts


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def ccw(pts):
    return pts if poly_area(pts) > 0 else list(reversed(pts))


def offset_poly(pts, w, miter=2.5):
    """Décale un polygone (sens trigo) de w vers l'extérieur ; limite les pointes."""
    pts = ccw(pts)
    n = len(pts)
    out = []
    for i in range(n):
        p0 = Vector(pts[i - 1])
        p1 = Vector(pts[i])
        p2 = Vector(pts[(i + 1) % n])
        e0 = (p1 - p0)
        e1 = (p2 - p1)
        if e0.length < 1e-9 or e1.length < 1e-9:
            out.append(tuple(p1))
            continue
        n0 = Vector((e0.y, -e0.x)).normalized()
        n1 = Vector((e1.y, -e1.x)).normalized()
        m = (n0 + n1)
        if m.length < 1e-6:
            m = n0
        m.normalize()
        k = w / max(0.2, m.dot(n1))
        k = min(k, w * miter)
        out.append(tuple(p1 + m * k))
    return out


def stroke(pts, w, taper=0.6, w_end=None, cap=True):
    """Trait d'encre le long d'une polyligne, effilé aux deux bouts comme un coup de pinceau."""
    n = len(pts)
    P = [Vector(p) for p in pts]
    left, right = [], []
    for i in range(n):
        if i == 0:
            t = P[1] - P[0]
        elif i == n - 1:
            t = P[-1] - P[-2]
        else:
            t = P[i + 1] - P[i - 1]
        t.normalize()
        nn = Vector((-t.y, t.x))
        u = i / (n - 1)
        k = 1.0 - taper * (abs(2 * u - 1) ** 2.2)
        ww = w * k / 2
        left.append(P[i] + nn * ww)
        right.append(P[i] - nn * ww)
    return [tuple(v) for v in left] + [tuple(v) for v in reversed(right)]


def clip_poly(subject, clip):
    """Sutherland-Hodgman : subject découpé par un polygone convexe (sens trigo)."""
    clip = ccw(clip)
    out = list(subject)
    for i in range(len(clip)):
        a = Vector(clip[i - 1])
        b = Vector(clip[i])
        inp = out
        out = []
        if not inp:
            break

        def inside(p):
            return (b.x - a.x) * (p[1] - a.y) - (b.y - a.y) * (p[0] - a.x) >= 0

        def inter(p, q):
            p, q = Vector(p), Vector(q)
            r = q - p
            s = b - a
            den = r.x * s.y - r.y * s.x
            if abs(den) < 1e-12:
                return tuple(q)
            t = ((a.x - p.x) * s.y - (a.y - p.y) * s.x) / den
            return tuple(p + r * t)
        s_ = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s_):
                    out.append(inter(s_, e))
                out.append(e)
            elif inside(s_):
                out.append(inter(s_, e))
            s_ = e
    return out


def shape(name, pts, mat, z=0.0, parent=None, zfun=None):
    """Aplat 2D (n-gone) dans le plan XY local, face vers +Z."""
    bm = bmesh.new()
    vs = []
    for p in pts:
        zz = z + (zfun(p[0], p[1]) if zfun else 0.0)
        vs.append(bm.verts.new((p[0], p[1], zz)))
    if len(vs) >= 3:
        try:
            f = bm.faces.new(vs)
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
                f.normal_update()
        except ValueError:
            pass
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    return mesh_obj(name, bm, [mat], parent)


def inked_shape(name, pts, mat, w=0.04, z=0.0, parent=None, ink_c="encre", dz=0.002, zfun=None):
    """Aplat + contour encré (polygone décalé posé juste derrière)."""
    a = shape(name, pts, mat, z=z, parent=parent, zfun=zfun)
    b = None
    if w > 0:
        b = shape(name + "_encre", offset_poly(pts, w), flat("encre_" + str(ink_c), ink_c), z=z - dz, parent=parent, zfun=zfun)
    return a, b


# ------------------------------------------------------------------ caméra et repères écran
def camera(loc, target, lens=35.0, roll=0.0, shift=(0.0, 0.0)):
    cam = kit.camera(loc, target, lens=lens, shift=shift)
    cam.data.clip_start = 0.02
    cam.data.sensor_fit = "HORIZONTAL"
    if roll:
        q = cam.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(roll))
        cam.rotation_euler = q.to_euler()
    bpy.context.view_layer.update()
    S["cam"] = cam
    return cam


def cam_axes():
    cam = S["cam"]
    M = cam.matrix_world
    R = M.to_3x3()
    return M.translation.copy(), (R @ Vector((1, 0, 0))).normalized(), (R @ Vector((0, 1, 0))).normalized(), (R @ Vector((0, 0, 1))).normalized()


def from_screen(sx, sy, depth):
    cam = S["cam"]
    sc = S["sc"]
    C, X, Y, Z = cam_axes()
    tanh = cam.data.sensor_width / 2.0 / cam.data.lens
    asp = sc.render.resolution_y / float(sc.render.resolution_x)
    x = ((2 * sx - 1) + 2 * cam.data.shift_x) * tanh
    y = ((2 * sy - 1) * asp + 2 * cam.data.shift_y) * tanh
    return C + depth * (-Z + X * x + Y * y)


def to_screen(p):
    v = world_to_camera_view(S["sc"], S["cam"], Vector(p))
    return (v.x, v.y, v.z)


def face_cam(obj, tilt=0.0, toward=None):
    """Oriente +Z local vers la caméra (ou `toward`), +Y local vers le haut de l'image, puis incline de `tilt` degrés."""
    bpy.context.view_layer.update()
    C, X, Y, Z = cam_axes()
    p = obj.matrix_world.translation if obj.parent is None else obj.matrix_world.translation
    zt = ((Vector(toward) if toward is not None else C) - p).normalized()
    yt = (Y - zt * Y.dot(zt)).normalized()
    xt = yt.cross(zt)
    R = Matrix((xt, yt, zt)).transposed()
    if tilt:
        R = R @ Matrix.Rotation(math.radians(tilt), 3, "Z")
    loc = obj.location.copy()
    sc_ = obj.scale.copy()
    obj.rotation_euler = R.to_euler()
    obj.location = loc
    obj.scale = sc_
    return obj


def frame_matrix(origin, xaxis, zhint):
    X = Vector(xaxis).normalized()
    Z = Vector(zhint)
    Z = (Z - X * Z.dot(X)).normalized()
    Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    return Matrix.Translation(Vector(origin)) @ M


# ------------------------------------------------------------------ scène, lumières, fond, post
def setup(samples=32, res=(1920, 1080), seed=7):
    sc = kit.setup(res=res, samples=samples, view="Standard", look="None", seed=seed)
    ee = sc.eevee
    for attr, v in (("use_raytracing", False), ("use_fast_gi", False), ("use_volumetric_shadows", False), ("use_shadows", True)):
        try:
            setattr(ee, attr, v)
        except Exception:
            pass
    try:
        ee.shadow_pool_size = A("shadow_pool", "1024")
    except Exception:
        pass
    try:
        ee.clamp_surface_indirect = 0.0
    except Exception:
        pass
    sc.render.filter_size = float(A("filter", "1.0"))
    try:
        sc.display_settings.display_device = "sRGB"
    except Exception:
        pass
    w = sc.world
    if w.node_tree is None:
        w.use_nodes = True
    nb = NB(w.node_tree)
    bg = nb.n("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0, 0, 0, 1)
    bg.inputs["Strength"].default_value = 0.0
    o = nb.n("ShaderNodeOutputWorld")
    nb.L(bg.outputs[0], o.inputs["Surface"])
    S["sc"] = sc
    _MATS.clear()
    toon_group()
    set_look()
    return sc


def key_light(direction=(-0.45, 0.55, -0.7), energy=None, angle=0.6, shadow=True):
    """Lumière principale (soleil) ; `direction` = sens de propagation (de la lampe vers la scène)."""
    d = Vector(direction).normalized()
    li = bpy.data.lights.new("Cle", "SUN")
    li.energy = energy if energy is not None else float(A("key", "3.14159"))
    li.angle = math.radians(angle)
    li.use_shadow = shadow
    li.color = (1, 1, 1)
    o = link(bpy.data.objects.new("Cle", li))
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    S["sun"] = o
    return o


def rim_light(cam_dir=(1.0, 0.35, -0.5), c="cyan", width=0.62):
    """Lumière de bord colorée : direction donnée dans le repère caméra (x droite, y haut, -z vers la scène)."""
    C, X, Y, Z = cam_axes()
    v = Vector(cam_dir)
    wd = (X * v.x + Y * v.y + Z * v.z).normalized()
    set_look(rimdir=tuple(wd), rimcol=c, rimw=width)
    return wd


def fog(start=8.0, end=60.0, bands=4, amount=0.6, c="bleu"):
    set_look(fogs=start, foge=end, fogn=float(bands), fogmax=amount, fogcol=c)


def backdrop(c1="bleu", c2=None, kind="flat", depth=None, center=(0.5, 0.5), n=20, cells=60.0, bands=None, name="Fond"):
    """Fond plein cadre (plan face caméra) : aplat, rayons, trame en dégradé ou bandes horizontales."""
    cam = S["cam"]
    sc = S["sc"]
    depth = depth or cam.data.clip_end * 0.8
    C, X, Y, Z = cam_axes()
    tanh = cam.data.sensor_width / 2.0 / cam.data.lens
    asp = sc.render.resolution_y / float(sc.render.resolution_x)
    W = 2 * depth * tanh * 1.3
    H = W * asp * 1.3
    m = bpy.data.materials.new("BD_" + name)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    tc = nb.n("ShaderNodeTexCoord")
    wx, wy, _ = nb.sep(tc.outputs["Window"])
    a = tuple(lin(col(c1))) + (1,)
    b = tuple(lin(col(c2 or c1))) + (1,)
    if kind == "rays":
        dx = nb.m("SUBTRACT", wx, center[0])
        dy = nb.m("MULTIPLY", nb.m("SUBTRACT", wy, center[1]), asp)
        ang = nb.m("ARCTAN2", dy, dx)
        f = nb.m("LESS_THAN", nb.m("FRACT", nb.m("MULTIPLY", ang, n / (2 * math.pi))), 0.5)
        cc = nb.mix(f, a, b)
    elif kind == "dots":
        dx = nb.m("SUBTRACT", wx, center[0])
        dy = nb.m("MULTIPLY", nb.m("SUBTRACT", wy, center[1]), asp)
        r = nb.m("SQRT", nb.m("ADD", nb.m("MULTIPLY", dx, dx), nb.m("MULTIPLY", dy, dy)))
        sx = nb.m("MULTIPLY", wx, cells)
        sy = nb.m("MULTIPLY", nb.m("MULTIPLY", wy, cells), asp)
        u = nb.m("MULTIPLY", nb.m("ADD", sx, sy), 0.7071)
        v = nb.m("MULTIPLY", nb.m("SUBTRACT", sx, sy), 0.7071)
        fu = nb.m("SUBTRACT", nb.m("FRACT", u), 0.5)
        fv = nb.m("SUBTRACT", nb.m("FRACT", v), 0.5)
        d = nb.m("SQRT", nb.m("ADD", nb.m("MULTIPLY", fu, fu), nb.m("MULTIPLY", fv, fv)))
        rad = nb.m("MULTIPLY", nb.m("SUBTRACT", r, 0.12), 0.75, clamp=True)
        cc = nb.mix(nb.m("LESS_THAN", d, rad), a, b)
    elif kind == "bands" and bands:
        ramp = nb.n("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        els = ramp.color_ramp.elements
        els[0].position = 0.0
        els[0].color = tuple(lin(col(bands[0][1]))) + (1,)
        els[1].position = bands[1][0]
        els[1].color = tuple(lin(col(bands[1][1]))) + (1,)
        for pos, cc_ in bands[2:]:
            e = els.new(pos)
            e.color = tuple(lin(col(cc_))) + (1,)
        nb.L(wy, ramp.inputs[0])
        cc = ramp.outputs[0]
    else:
        cc = a
    em = nb.n("ShaderNodeEmission")
    nb.put(em.inputs["Color"], cc)
    nb.L(em.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    o = bpy.context.object
    o.name = name
    o.scale = (W, H, 1)
    o.matrix_world = frame_matrix(C - Z * depth, X, Z) @ Matrix.Diagonal((W, H, 1, 1))
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


def _filter_node(g, kind):
    n = g.nodes.new("CompositorNodeFilter")
    try:
        n.filter_type = kind
    except Exception:
        try:
            n.inputs["Type"].default_value = kind.title()
        except Exception as e:
            print("FILTER", e)
    return n


def post(bloom=0.3, threshold=1.05, lines=0.0, line_thr=0.35, vignette=0.0, size=None):
    """Composition : traits intérieurs (Sobel sur les normales, optionnel), halo léger des voyants."""
    sc = S["sc"]
    g = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    sc.compositing_node_group = g
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    last = rl.outputs["Image"]
    if lines > 0:
        bpy.context.view_layer.use_pass_normal = True
        flt = _filter_node(g, "SOBEL")
        g.links.new(rl.outputs["Normal"], flt.inputs["Image"])
        sepc = None
        for kind in ("CompositorNodeSeparateColor", "ShaderNodeSeparateColor", "CompositorNodeSepRGBA"):
            try:
                sepc = g.nodes.new(kind)
                break
            except Exception:
                continue
        g.links.new(flt.outputs[0], sepc.inputs[0])
        s1 = g.nodes.new("ShaderNodeMath")
        s1.operation = "MAXIMUM"
        g.links.new(sepc.outputs[0], s1.inputs[0])
        g.links.new(sepc.outputs[1], s1.inputs[1])
        s2 = g.nodes.new("ShaderNodeMath")
        s2.operation = "MAXIMUM"
        g.links.new(s1.outputs[0], s2.inputs[0])
        g.links.new(sepc.outputs[2], s2.inputs[1])
        th = g.nodes.new("ShaderNodeMath")
        th.operation = "GREATER_THAN"
        g.links.new(s2.outputs[0], th.inputs[0])
        th.inputs[1].default_value = line_thr
        k = g.nodes.new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        g.links.new(th.outputs[0], k.inputs[0])
        k.inputs[1].default_value = lines
        mx = g.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        g.links.new(k.outputs[0], mx.inputs[0])
        g.links.new(last, mx.inputs[6])
        mx.inputs[7].default_value = tuple(lin(col("encre"))) + (1,)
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
        if size is not None:
            try:
                gl.inputs["Size"].default_value = size
            except Exception:
                pass
        g.links.new(last, gl.inputs["Image"])
        last = gl.outputs["Image"]
    if vignette > 0:
        em = g.nodes.new("CompositorNodeEllipseMask")
        em.inputs["Size"].default_value = (1.4, 1.4)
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
    kit.render(path)


def no_shadow(*objs):
    for o in objs:
        if o is not None:
            o.visible_shadow = False
            for ch in o.children_recursive:
                ch.visible_shadow = False


# ================================================================== BAIE DE SERVEURS
SCHEMES = {
    "hall": dict(body="nuit", trim="bleu", blade="indigo", handle="jaune", led=("jaune", "cyan", "rouge", "blanc", "cyan"), glass="#BDF4FF"),
    "vision": dict(body="nuit", trim="vision", blade=("#1F6B4E", "#16503C", "#0E3328"), handle="jaune", led=("vision", "blanc", "vision", "jaune"), glass="#C9FFD9"),
    "memoire": dict(body="nuit", trim="memoire", blade=("#6B3A6E", "#4C2752", "#2E173A"), handle="jaune", led=("memoire", "jaune", "memoire"), glass="#FFE3B8"),
    "froid": dict(body="nuit", trim="froid", blade="indigo", handle="blanc", led=("froid", "blanc", "froid"), glass="#E2FAFF"),
    "energie": dict(body="nuit", trim="energie", blade=("#3B2470", "#2A1A55", "#1B1036"), handle="jaune", led=("energie", "jaune", "blanc"), glass="#E5D2FF"),
    "voix": dict(body="nuit", trim="voix", blade=("#5A1F3E", "#42162E", "#2A0E1E"), handle="jaune", led=("rouge", "jaune", "rouge"), glass="#FFD3DC"),
}


def _tone_mat(prefix, spec, **kw):
    if isinstance(spec, tuple):
        return toon(prefix, spec[0], shade=spec[1], deep=spec[2], **kw)
    return toon(prefix, spec, **kw)


def rack_mats(scheme="hall"):
    sch = SCHEMES[scheme]
    return dict(
        body=_tone_mat(scheme + "_corps", sch["body"], rim=0.0),
        trim=_tone_mat(scheme + "_cadre", sch["trim"], rim=0.0),
        blade=_tone_mat(scheme + "_lame", sch["blade"], rim=0.0),
        handle=_tone_mat(scheme + "_poignee", sch["handle"], gloss=1.0, rim=0.0),
        dark=toon("fente", "encre", dots=0.0, rim=0.0),
        label=toon("etiquette", "blanc", rim=0.0, dots=0.0, flat=0.6),
        led=led_mat(scheme, sch["led"]),
        glass=glass(scheme, tint=sch["glass"]),
    )


def rack_geo(scheme="hall", W=1.0, D=1.15, H=2.3, blades=8, name="Baie", glass_on=True, open_door=0.0, empty_slots=(), handle=True):
    """Baie trapue et bombée : corps, chapeau, cadre de porte, lames à voyants, poignée, vitre.
    Origine au sol, face avant vers -Y. Renvoie (corps, vitre, détails) ; seuls le corps et ses lames sont encrés."""
    M = rack_mats(scheme)
    order = ["body", "trim", "blade", "handle", "dark", "label", "led"]
    mi = {k: i for i, k in enumerate(order)}
    bm = bmesh.new()
    bd = bmesh.new()
    z0 = 0.12
    cap_h = 0.15
    Hb = H - z0 - cap_h
    bm_box(bm, (0, 0.03, z0 / 2), (W - 0.08, D - 0.1, z0), mi["dark"])
    bm_gridbox(bm, (0, 0.0, z0 + Hb / 2), (W, D, Hb), n=(3, 4, 6), mat=mi["body"], pillow=(0.045, 0.0, 0.0))
    bm_gridbox(bm, (0, 0.0, H - cap_h / 2), (W + 0.1, D + 0.08, cap_h), n=(3, 3, 1), mat=mi["trim"], pillow=(0.0, 0.0, 0.025))
    fw, fb, ft = 0.11, 0.22, 0.13
    fy = -D / 2 - 0.05
    zt = H - cap_h
    bm_box(bm, (-W / 2 + fw / 2, fy, z0 + Hb / 2), (fw, 0.13, Hb), mi["trim"])
    bm_box(bm, (W / 2 - fw / 2, fy, z0 + Hb / 2), (fw, 0.13, Hb), mi["trim"])
    bm_box(bm, (0, fy, zt - ft / 2), (W, 0.13, ft), mi["trim"])
    bm_box(bm, (0, fy, z0 + fb / 2), (W, 0.13, fb), mi["trim"])
    ow = W - 2 * fw
    oz0, oz1 = z0 + fb, zt - ft
    oh = oz1 - oz0
    bm_box(bd, (0, -D / 2 + 0.005, (oz0 + oz1) / 2), (ow + 0.01, 0.02, oh + 0.01), mi["dark"])
    bh = oh / blades
    for i in range(blades):
        zb = oz0 + bh * (i + 0.5)
        if i in empty_slots:
            continue
        bm_box(bm, (0, -D / 2 - 0.03, zb), (ow - 0.035, 0.06, bh - 0.022), mi["blade"])
        yf = -D / 2 - 0.06
        for k in range(4):
            bm_cyl(bd, (-ow / 2 + 0.07 + k * 0.058, yf - 0.006, zb + 0.004), 0.019, 0.016, axis="Y", seg=12, mat=mi["led"])
        bm_box(bd, (0.13, yf - 0.002, zb - bh * 0.1), (ow * 0.42, 0.006, bh * 0.16), mi["dark"])
        bm_box(bd, (0.13, yf - 0.002, zb + bh * 0.17), (ow * 0.42, 0.006, bh * 0.07), mi["dark"])
        bm_box(bd, (-ow / 2 + 0.13, yf - 0.002, zb - bh * 0.26), (0.13, 0.005, bh * 0.16), mi["label"])
    hx = W / 2 - fw / 2
    if handle:
        bm_cyl(bm, (hx, fy - 0.135, z0 + Hb * 0.55), 0.026, Hb * 0.36, axis="Z", seg=12, mat=mi["handle"])
        for zz in (z0 + Hb * 0.55 - Hb * 0.16, z0 + Hb * 0.55 + Hb * 0.16):
            bm_box(bm, (hx, fy - 0.1, zz), (0.04, 0.08, 0.04), mi["handle"])
    mats = [M[k] for k in order]
    body = mesh_obj(name, bm, mats)
    bevel(body, 0.02, 2, 40)
    smooth(body)
    det = mesh_obj(name + "_details", bd, mats)
    gl = None
    if glass_on:
        bm = bmesh.new()
        bm_gridbox(bm, (0, -D / 2 - 0.105, (oz0 + oz1) / 2), (ow + 0.03, 0.012, oh + 0.03), n=(4, 1, 6), mat=0, pillow=(0.0, 0.03, 0.0))
        gl = mesh_obj(name + "_vitre", bm, [M["glass"]])
        smooth(gl)
        gl.visible_shadow = False
    for o in (gl, det):
        if o is not None:
            o.parent = body
    return body, gl


def rack_collection(scheme="hall", name=None, ink_w=0.018, **kw):
    """Prototype de baie dans une collection cachée, à instancier en masse (instances de collection)."""
    name = name or ("Baie_" + scheme)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    body, gl = rack_geo(scheme, name=name, **kw)
    for o in [body] + list(body.children):
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    apply_mods(body)
    ink(body, w=ink_w)
    lc = bpy.context.view_layer.layer_collection.children[coll.name]
    lc.exclude = True
    return coll, body, gl


def instance_coll(coll, loc, rot_z=0.0, scale=1.0, name="Inst"):
    o = bpy.data.objects.new(name, None)
    o.instance_type = "COLLECTION"
    o.instance_collection = coll
    o.location = loc
    o.rotation_euler = (0, 0, rot_z)
    o.scale = (scale, scale, scale)
    link(o)
    return o


# ================================================================== CLAVIER (AZERTY de bureau, proportions BD)
U = 0.03
KB_ROWS = [
    [(1.5, "ÉCHAP"), (0.5, None), (1, "F1"), (1, "F2"), (1, "F3"), (1, "F4"), (0.5, None), (1, "F5"), (1, "F6"), (1, "F7"), (1, "F8"), (0.5, None), (1, "F9"), (1, "F10"), (1, "F11"), (1, "F12"), (0.5, None), (1.5, "SUPPR")],
    [(1, "²"), (1, "1"), (1, "2"), (1, "3"), (1, "4"), (1, "5"), (1, "6"), (1, "7"), (1, "8"), (1, "9"), (1, "0"), (1, ")"), (1, "="), (2.5, "RETOUR")],
    [(1.5, "TAB"), (1, "A"), (1, "Z"), (1, "E"), (1, "R"), (1, "T"), (1, "Y"), (1, "U"), (1, "I"), (1, "O"), (1, "P"), (1, "^"), (1, "$"), (2.0, "ENTRÉE")],
    [(1.75, "MAJ"), (1, "Q"), (1, "S"), (1, "D"), (1, "F"), (1, "G"), (1, "H"), (1, "J"), (1, "K"), (1, "L"), (1, "M"), (1, "%"), (1, "*"), (1.75, "")],
    [(1.25, "MAJ"), (1, "<"), (1, "W"), (1, "X"), (1, "C"), (1, "V"), (1, "B"), (1, "N"), (1, "?"), (1, "."), (1, "/"), (1, "!"), (2.75, "MAJ")],
    [(1.5, "CTRL"), (1.25, "FN"), (1.25, "ALT"), (6.5, ""), (1.25, "ALT GR"), (1.25, "MENU"), (2.5, "CTRL")],
]
KB_COLORS = {"ÉCHAP": "rouge", "ENTRÉE": "jaune", "SUPPR": "rouge"}


def keycap_bm(bm, x, y, wu, hu=1.0, z0=0.0, mat=0, hgt=0.62):
    w = wu * U - 0.004
    d = hu * U - 0.004
    bm_box(bm, (x, y, z0 + hgt * U / 2), (w, d, hgt * U), mat, top_scale=((w - 0.3 * U) / w, (d - 0.3 * U) / d))


def legend_size(lab):
    n = len(lab)
    return 0.5 * U if n == 1 else (0.36 * U if n <= 2 else (0.25 * U if n <= 4 else 0.2 * U))


def keyboard(name="Clavier", missing=(), case="creme", caps="blanc", mods="creme", px=None, ink_w=None, parent=None):
    """Clavier de bureau AZERTY, gros et trapu. Origine au coin avant gauche du boîtier ; touches vers +Z."""
    root = empty(name, parent=parent)
    Lx = 15.5 * U
    Dy = 6.4 * U
    mats_case = [toon("kb_boitier", case, rim=1.0)]
    bm = bmesh.new()
    bm_gridbox(bm, (Lx / 2, Dy / 2, 0.45 * U), (Lx + 0.7 * U, Dy + 0.7 * U, 0.9 * U), n=(6, 3, 1), mat=0, pillow=(0, 0, 0.12 * U), taper=(1.0, 0.96))
    bm_box(bm, (Lx / 2, Dy / 2, 0.92 * U), (Lx + 0.05 * U, Dy + 0.05 * U, 0.06 * U), 0)
    case_o = mesh_obj(name + "_boitier", bm, mats_case, root)
    bevel(case_o, 0.18 * U, 3, 40)
    smooth(case_o)
    cmat = {}
    order = ["blanc", "creme", "rouge", "jaune", "stem"]
    mats = [toon("kb_touche", caps, rim=1.0), toon("kb_mod", mods, rim=1.0), toon("kb_rouge", "rouge", rim=1.0), toon("kb_jaune", "jaune", rim=1.0), toon("kb_tige", "rouge", dots=0.0)]
    for i, k in enumerate(order):
        cmat[k] = i
    bm = bmesh.new()
    bms = bmesh.new()
    legends = []
    seen = {}
    for r, row in enumerate(KB_ROWS):
        y = Dy - 0.6 * U - r * U - (0.25 * U if r > 0 else 0.0)
        x = 0.35 * U
        for wu, lab in row:
            if lab is None:
                x += wu * U
                continue
            tag = lab
            n = seen.get(lab, 0)
            seen[lab] = n + 1
            if n:
                tag = "%s#%d" % (lab, n)
            cx = x + wu * U / 2
            if tag in missing or lab in missing:
                bm_box(bms, (cx, y, 0.95 * U + 0.1 * U), (0.42 * U, 0.42 * U, 0.2 * U), cmat["stem"])
                bm_box(bms, (cx, y, 0.95 * U + 0.3 * U), (0.32 * U, 0.08 * U, 0.2 * U), cmat["stem"])
                bm_box(bms, (cx, y, 0.95 * U + 0.3 * U), (0.08 * U, 0.32 * U, 0.2 * U), cmat["stem"])
            else:
                kind = KB_COLORS.get(lab)
                if kind is None:
                    kind = "blanc" if len(lab) == 1 or lab.startswith("F") and len(lab) <= 3 else "creme"
                keycap_bm(bm, cx, y, wu, 1.0, z0=0.95 * U, mat=cmat[kind])
                if lab:
                    legends.append((lab, cx, y, kind))
            x += wu * U
    caps_o = mesh_obj(name + "_touches", bm, mats, root)
    bevel(caps_o, 0.07 * U, 2, 40)
    smooth(caps_o)
    stems = mesh_obj(name + "_tiges", bms, mats, root)
    leg_objs = []
    for lab, cx, y, kind in legends:
        lc = "blanc" if kind == "rouge" else "encre"
        t = text_mesh(lab, size=legend_size(lab), extrude=0.0, mats=(flat("leg_" + lc, lc),), name="Leg", parent=root)
        t.location = (cx, y, 0.95 * U + 0.62 * U + 0.0015)
        leg_objs.append(t)
    for o in (case_o, caps_o, stems):
        if px is not None or ink_w is not None:
            ink(o, px=px or 3.0, w=ink_w)
    return root, dict(case=case_o, caps=caps_o, stems=stems, legends=leg_objs, L=Lx, D=Dy)


def flying_key(lab, wu=1.0, color=None, name=None, px=None, ink_w=None, parent=None):
    """Touche arrachée, légende lisible. Origine au centre ; dessus vers +Z."""
    kind = color or KB_COLORS.get(lab) or ("blanc" if len(lab) <= 2 else "creme")
    root = empty(name or ("Touche_" + lab), parent=parent)
    bm = bmesh.new()
    keycap_bm(bm, 0, 0, wu, 1.0, z0=-0.31 * U, mat=0)
    bm_box(bm, (0, 0, -0.31 * U - 0.1 * U), (0.3 * U, 0.3 * U, 0.2 * U), 1)
    cap = mesh_obj("Cap_" + lab, bm, [toon("kb_" + kind if kind != "blanc" else "kb_touche", kind, rim=1.0), toon("kb_tige", "rouge", dots=0.0)], root)
    bevel(cap, 0.07 * U, 2, 40)
    smooth(cap)
    lc = "blanc" if kind == "rouge" else "encre"
    t = text_mesh(lab, size=legend_size(lab) * 1.05, extrude=0.0, mats=(flat("leg_" + lc, lc),), name="Leg_" + lab, parent=root)
    t.location = (0, 0, 0.31 * U + 0.0015)
    if px is not None or ink_w is not None:
        ink(cap, px=px or 4.0, w=ink_w)
    return root


# ================================================================== EFFETS : étincelles, éclats, onomatopées
def spark(loc, size=0.1, seed=0, n=None, c="jaune", core="blanc", w=None, parent=None, tilt=None):
    rnd = random.Random(seed)
    n = n or rnd.choice((4, 4, 5))
    root = empty("Etincelle", loc, parent)
    rot = rnd.uniform(0, math.pi)
    outer = star_pts(n, size, size * rnd.uniform(0.16, 0.24), jitter=0.22, seed=seed, rot=rot)
    inked_shape("etinc", outer, flat("sp_" + c, c, strength=1.0), w=w if w is not None else size * 0.08, parent=root, dz=0.0005 * size * 10)
    inner = star_pts(n, size * 0.5, size * 0.09, jitter=0.15, seed=seed + 1, rot=rot)
    shape("etinc_coeur", inner, flat("sp_" + core, core, strength=1.0), z=0.002 * size * 10, parent=root)
    face_cam(root, tilt=tilt if tilt is not None else rnd.uniform(-20, 20))
    no_shadow(root)
    return root


def streak(p0, p1, w=0.02, c="jaune", ink_w=None, name="Trainee"):
    """Traînée effilée (billboard), du point p0 (large) au point p1 (pointe)."""
    C, X, Y, Z = cam_axes()
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    view = (C - (p0 + p1) / 2).normalized()
    side = d.cross(view).normalized()
    pts3 = [p0 + side * w / 2, p1, p0 - side * w / 2, p0 - d.normalized() * w * 0.4]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts3]
    bm.faces.new(vs)
    o = mesh_obj(name, bm, [flat("st_" + c, c)])
    o.visible_shadow = False
    if ink_w:
        pts_o = [p0 + side * (w / 2 + ink_w), p1 + d.normalized() * ink_w * 1.5, p0 - side * (w / 2 + ink_w), p0 - d.normalized() * (w * 0.4 + ink_w)]
        bm = bmesh.new()
        vs = [bm.verts.new(p - view * 0.002) for p in pts_o]
        bm.faces.new(vs)
        o2 = mesh_obj(name + "_encre", bm, [flat("encre_encre", "encre")])
        o2.visible_shadow = False
    return o


def _shear_letter(obj, ext, dx, dy):
    """Cisaille l'extrusion d'une lettre : la face avant (z = +ext) reste en place, l'arrière glisse de (dx, dy).
    Vue de face, le volume apparaît comme un bloc coloré en bas à droite, comme un lettrage de BD dessiné."""
    if ext <= 0:
        return
    for v in obj.data.vertices:
        t = (ext - v.co.z) / (2.0 * ext)
        v.co.x += dx * t
        v.co.y += dy * t
    obj.data.update()


def onoma(text, loc, size=0.5, face="jaune", side="rouge", bubble="blanc", bubble2="rouge", seed=1, tilt=-6.0,
          grow=0.35, spikes=13, depth=0.22, px=5.0, bub_scale=(1.0, 1.0), font=None, parent=None, ink_w=None,
          shear=(0.1, -0.13), face_ink=0.05, block=None, space=0.16):
    """Onomatopée en volume : face jaune cernée d'encre, volume cisaillé visible de face (bloc de la couleur `side`,
    ton d'ombre), contour d'encre autour de la silhouette entière, bulle d'explosion derrière.
    `shear` et `face_ink` sont en fractions de `size` ; le contour extérieur fait au moins `px` pixels et 4,5 % de `size`.
    Les contours sont des aplats (lettres grossies) : pas de coque inversée, dont les parois avant mangeaient les
    lettres fines une fois le volume cisaillé."""
    rnd = random.Random(seed)
    root = empty("Onoma_" + text, loc, parent)
    fm = toon("ono_face_" + str(face), face, rim=0.0, flat=1.0, dots=0.0, cast=False)
    bc = block if block is not None else tones(side)[1]
    sm = flat("ono_bloc_" + str(side) + ("" if block is None else "_b"), bc)
    im = flat("encre_encre", "encre")
    letters = []
    rims = []
    x = 0.0
    chars = list(text)
    nvis = max(1, len([c for c in chars if c != " "]))
    k = 0
    ext = depth * size
    # contour extérieur : au moins `px` pixels, au moins 4,5 % de la taille ; il entoure la face ET le volume
    outer = ink_w if ink_w is not None else max(px_to_m(px, Vector(loc)), 0.045 * size)
    sx, sy = shear[0] * size, shear[1] * size
    for ch in chars:
        if ch == " ":
            x += size * space
            continue
        s = size * (1.0 + grow * (k / max(1, nvis - 1) - 0.5))
        t = text_mesh(ch, size=s, extrude=ext, mats=(fm, sm), name="L_" + ch, font=font, parent=root, align="LEFT", valign="BOTTOM")
        dims = Vector(t.dimensions)
        a = math.radians(rnd.uniform(-5, 5))
        zl = k * 0.08 * ext          # chaque lettre un peu devant la précédente : les chevauchements se règlent dans l'ordre
        t.location = (x, rnd.uniform(-0.05, 0.05) * size - s * 0.36, zl)
        t.rotation_euler = (0, 0, a)
        # le cisaillement est exprimé dans le repère de la bulle (écran) : on le ramène dans celui de la lettre
        ldx, ldy = sx * math.cos(-a) - sy * math.sin(-a), sx * math.sin(-a) + sy * math.cos(-a)
        _shear_letter(t, ext, ldx, ldy)
        if face_ink > 0:
            fi = text_mesh(ch, size=s, extrude=0.0, offset=face_ink * size, mats=(im,), name="Lc_" + ch, font=font, parent=root,
                           align="LEFT", valign="BOTTOM")
            fi.location = (t.location.x, t.location.y, zl + ext * 0.985)
            fi.rotation_euler = (0, 0, a)
            rims.append(fi)
        # contour extérieur à plat, posé derrière le volume : copies grossies de la lettre le long du cisaillement
        for j in range(5):
            tj = j / 4.0
            oc = text_mesh(ch, size=s, extrude=0.0, offset=face_ink * size + outer, mats=(im,), name="Lo_" + ch, font=font,
                           parent=root, align="LEFT", valign="BOTTOM")
            oc.location = (t.location.x + sx * tj, t.location.y + sy * tj, zl - ext * (1.02 + 0.01 * j))
            oc.rotation_euler = (0, 0, a)
            rims.append(oc)
        x += dims.x + size * (0.05 + 2.0 * face_ink)
        letters.append(t)
        k += 1
    for t in letters + rims:
        t.location.x -= x / 2
    bpy.context.view_layer.update()
    R = size * 0.5 + x * 0.55
    zb = -ext * 1.6 - 0.02 * ext
    if bubble:
        pts = star_pts(spikes, R * bub_scale[0], R * 0.6 * bub_scale[0], jitter=0.3, seed=seed + 5, rot=rnd.uniform(0, 1), sy=0.62 * bub_scale[1] / bub_scale[0])
        inked_shape("bulle", pts, flat("bul_" + bubble, bubble), w=size * 0.07, z=zb, parent=root)
    if bubble2:
        pts = star_pts(spikes + 3, R * 1.25 * bub_scale[0], R * 0.8 * bub_scale[0], jitter=0.3, seed=seed + 9, rot=rnd.uniform(0, 1), sy=0.66 * bub_scale[1] / bub_scale[0])
        inked_shape("bulle2", pts, flat("bul_" + bubble2, bubble2), w=size * 0.07, z=-ext * 2.2, parent=root)
    face_cam(root, tilt=tilt)
    bpy.context.view_layer.update()
    no_shadow(root)
    return root


def shard_pts(seed, r=1.0):
    rnd = random.Random(seed)
    n = rnd.choice((3, 3, 4, 4, 5))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.4, 0.4)
        rr = r * rnd.uniform(0.45, 1.0) * (1.6 if i == 0 else 1.0)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts


def glass_shard(loc, size=0.05, seed=0, parent=None, thick=0.004):
    """Éclat de verre de BD : triangle bleuté, liseré blanc, contour encré."""
    rnd = random.Random(seed)
    root = empty("Eclat", loc, parent)
    pts = shard_pts(seed, size)
    bm = bmesh.new()
    top = [bm.verts.new((p[0], p[1], thick / 2)) for p in pts]
    bot = [bm.verts.new((p[0], p[1], -thick / 2)) for p in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    for i in range(len(pts)):
        bm.faces.new((top[i], top[i - 1], bot[i - 1], bot[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = mesh_obj("eclat", bm, [toon("eclat_verre", "#D9FBFF", shade="#7FD0F0", deep="#3E8FC8", gloss=1.0, rim=1.0)], root)
    hl = [(pts[0][0] * 0.55, pts[0][1] * 0.55), (pts[1][0] * 0.35, pts[1][1] * 0.35), (0, 0)]
    shape("eclat_reflet", hl, flat("blanc", "blanc"), z=thick / 2 + 0.0008, parent=root)
    root.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
    return root, o


# ================================================================== RITA : écran rond, visage de dessin animé, micro-casque
EXPR = {
    "sourire": dict(eye=1.0, pupil=1.0, gaze=(0.12, 0.08), brow=(0.06, 6), mouth="smile", lid=0.0, extra=()),
    "accueil": dict(eye=1.02, pupil=1.0, gaze=(0.0, 0.1), brow=(0.12, 4), mouth="grin", lid=0.0, extra=()),
    "supplie": dict(eye=1.1, pupil=1.35, gaze=(0.0, 0.3), brow=(0.16, 24), mouth="wavy", lid=0.0, extra=("larmes",)),
    "panique": dict(eye=1.16, pupil=0.55, gaze=(0.0, 0.0), brow=(0.24, 14), mouth="o", lid=0.0, extra=("sueur",)),
    "ruse": dict(eye=0.95, pupil=0.95, gaze=(0.5, -0.15), brow=(0.05, -14), mouth="smirk", lid=0.42, extra=()),
    "bete": dict(eye=1.0, pupil=0.8, gaze=(9, 9), brow=(0.14, 10), mouth="tongue", lid=0.15, extra=()),
    "aie": dict(eye=0.0, pupil=0.0, gaze=(0, 0), brow=(0.18, 18), mouth="o", lid=0.0, extra=("sueur",), squint=True),
}
# visages ASCII dessinés à la main : (ligne, couleurs par caractère 0 cyan, 1 blanc, 2 rose, 3 jaune)
ASCII_FACES = {
    # QI 80 : l'écran devient un terminal. Lignes de code en sourdine (4), visage en caractères vifs, invite clignotante.
    "bete": [("0110 1001", "444444444"),
             ("##########", "0000000000"),
             ("(@)    (@)", "1110000111"),
             ("  \\____/  ", "0022222200"),
             ("    UU    ", "0000220000"),
             ("1001 > _ 0", "4444333040")],
    "sourire": [("########", "00000000"),
                ("(o)  (o)", "11100111"),
                (" \\____/ ", "02222220")],
}
FACE_COL = {"ecran": "cyan", "trait": "nuit", "oeil": "blanc", "pupille": "nuit", "bouche": "#6E1840", "dents": "blanc",
            "langue": "#FF7A9A", "joue": "#FF8FAB", "larme": "#D8F6FF", "cheveux": "nuit", "reflet": "blanc"}


def drop_pts(cx, cy, r, n=12):
    """Goutte : demi-cercle en bas, pointe en haut."""
    pts = _arc_pts(cx, cy, r, r, math.pi, 2 * math.pi, n)
    tip = (cx, cy + 2.3 * r)
    for t in (0.35, 0.7):
        pts.append((cx + r * (1 - t) ** 1.3, cy + 2.3 * r * t))
    pts.append(tip)
    for t in (0.7, 0.35):
        pts.append((cx - r * (1 - t) ** 1.3, cy + 2.3 * r * t))
    return ccw(pts)


def _arc_pts(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / (n - 1)), cy + ry * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


def face_shapes(expr="sourire", seg=40, hair=True):
    """Visage en aplats, coordonnées de l'écran (rayon 1). Liste ordonnée (nom, points, couleur, contour)."""
    P = EXPR[expr]
    out = []
    lw = 0.045
    if hair:
        top = _arc_pts(0, 0, 0.985, 0.985, math.radians(10), math.radians(170), max(8, seg))
        bang = []
        nsc = 4
        xs = [-0.97 + 1.94 * i / nsc for i in range(nsc + 1)]
        for i in range(nsc):
            xa, xb = xs[i], xs[i + 1]
            for j in range(1, 7):
                t = j / 7.0
                x = xa + (xb - xa) * t
                y = 0.5 - 0.11 * math.sin(math.pi * t) + 0.06 * (abs(x) ** 2)
                bang.append((x, y))
        hp = top + list(reversed(bang))
        out.append(("cheveux", hp, "cheveux", 0.0))
    ey = 0.06
    for side in (-1, 1):
        ex = side * 0.37
        rx, ry = 0.2, 0.25 * max(0.05, P["eye"])
        if P.get("squint"):
            pts = [(ex - 0.2, ey + 0.08 * side * 0), (ex + 0.02 * side, ey), (ex - 0.2 * 0 + 0.2, ey + 0.0)]
            arm1 = [(ex - side * 0.18, ey + 0.12), (ex + side * 0.12, ey), (ex - side * 0.18, ey - 0.12)]
            out.append(("plisse", stroke(arm1, 0.07, taper=0.3), "trait", 0.0))
        else:
            eye = ellipse(ex, ey, rx, ry, seg)
            out.append(("oeil", eye, "oeil", lw))
            gx, gy = P["gaze"]
            if gx == 9:
                gx, gy = (-0.5 * side, 0.1)
            pr = 0.115 * P["pupil"]
            px_, py_ = ex + gx * rx * 0.45, ey + gy * ry * 0.45
            pup = clip_poly(ellipse(px_, py_, pr, pr * 1.12, max(6, seg // 2)), ellipse(ex, ey, rx * 0.985, ry * 0.985, seg))
            if len(pup) >= 3:
                out.append(("pupille", pup, "pupille", 0.0))
                out.append(("brille", ellipse(px_ + pr * 0.4, py_ + pr * 0.45, pr * 0.36, pr * 0.36, max(6, seg // 3)), "reflet", 0.0))
                out.append(("brille2", ellipse(px_ - pr * 0.38, py_ - pr * 0.4, pr * 0.15, pr * 0.15, max(5, seg // 4)), "reflet", 0.0))
            if P["lid"] > 0:
                lid_y = ey + ry - 2 * ry * P["lid"]
                lid = clip_poly(ellipse(ex, ey, rx * 1.01, ry * 1.01, seg), [(ex - 1, lid_y), (ex + 1, lid_y), (ex + 1, ey + 1), (ex - 1, ey + 1)])
                if len(lid) >= 3:
                    out.append(("paupiere", lid, "ecran", 0.0))
                    out.append(("paupiere_trait", stroke([(ex - rx * 1.05, lid_y), (ex + rx * 1.05, lid_y)], 0.05, taper=0.2), "trait", 0.0))
            lash = [(ex + side * rx * 0.82, ey + ry * 0.62), (ex + side * (rx + 0.08), ey + ry * 0.95)]
            out.append(("cil", stroke(lash, 0.04, taper=0.5), "trait", 0.0))
        b_raise, b_ang = P["brow"]
        a = math.radians(b_ang) * side * -1
        bx, by = ex, ey + 0.25 * max(0.6, P["eye"]) + 0.12 + b_raise
        L = 0.17
        bp = [(bx + L * math.cos(a) * t - 0.0, by + L * math.sin(a) * t + 0.035 * (1 - t * t)) for t in [-1 + 2 * i / 8 for i in range(9)]]
        out.append(("sourcil", stroke(bp, 0.075, taper=0.55), "trait", 0.0))
    m = P["mouth"]
    my = -0.36
    if m in ("smile", "grin", "tongue"):
        wdt = 0.3 if m == "smile" else 0.36
        dep = 0.26 if m == "smile" else 0.3
        top_y = my + 0.08
        mouth = [(-wdt, top_y)] + _arc_pts(0, top_y, wdt, dep, math.pi, 2 * math.pi, max(10, seg)) + [(wdt, top_y)]
        mouth = mouth[1:-1]
        if m == "tongue":
            mouth = [(x * 0.95 + 0.06 * (y - top_y), y + 0.05 * x) for (x, y) in mouth]
        out.append(("bouche", mouth, "bouche", lw))
        teeth = clip_poly(mouth, [(-1, top_y - 0.075), (1, top_y - 0.075), (1, top_y + 0.3), (-1, top_y + 0.3)])
        if len(teeth) >= 3:
            out.append(("dents", teeth, "dents", 0.0))
        tg = clip_poly(ellipse(0.02, top_y - dep * 0.88, wdt * 0.55, dep * 0.42, max(8, seg // 2)), mouth)
        if len(tg) >= 3 and m != "tongue":
            out.append(("langue", tg, "langue", 0.0))
        if m == "tongue":
            out.append(("langue_out", ellipse(0.1, top_y - dep - 0.05, 0.12, 0.13, max(8, seg // 2)), "langue", lw))
    elif m == "o":
        mo = ellipse(0, my - 0.04, 0.12, 0.16, max(8, seg // 2))
        out.append(("bouche", mo, "bouche", lw))
        out.append(("langue", clip_poly(ellipse(0, my - 0.17, 0.09, 0.07, max(6, seg // 3)), mo), "langue", 0.0))
    elif m == "wavy":
        wp = [(-0.24 + 0.48 * i / 16, my + 0.03 * math.sin(i * math.pi / 2.7)) for i in range(17)]
        out.append(("bouche", stroke(wp, 0.06, taper=0.35), "trait", 0.0))
    elif m == "smirk":
        sp = [(-0.24 + 0.5 * i / 10, my - 0.02 - 0.09 * math.sin(math.pi * i / 10) * 0.6 + 0.12 * (i / 10) ** 2.2) for i in range(11)]
        out.append(("bouche", stroke(sp, 0.065, taper=0.45), "trait", 0.0))
    elif m == "frown":
        fp = _arc_pts(0, my - 0.2, 0.22, 0.12, math.radians(30), math.radians(150), 10)
        out.append(("bouche", stroke(fp, 0.06, taper=0.4), "trait", 0.0))
    for side in (-1, 1):
        out.append(("joue", ellipse(side * 0.6, -0.2, 0.12, 0.065, max(8, seg // 2)), "joue", 0.0))
        for k in range(3):
            x0 = side * 0.6 - 0.06 + k * 0.05
            out.append(("hachure", stroke([(x0, -0.24), (x0 + 0.035, -0.16)], 0.022, taper=0.3), "trait", 0.0))
    if "larmes" in P["extra"]:
        for side in (-1, 1):
            ex = side * 0.37
            out.append(("larme", drop_pts(ex + side * 0.12, -0.34, 0.075), "larme", 0.03))
            out.append(("larme_coule", stroke([(ex + side * 0.04, -0.17), (ex + side * 0.08, -0.22), (ex + side * 0.11, -0.27)], 0.06, taper=0.2), "larme", 0.0))
    if "sueur" in P["extra"]:
        out.append(("sueur", drop_pts(0.7, 0.34, 0.08), "larme", 0.03))
    return out


def _pip(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i - 1]
        x1, y1 = poly[i]
        if (y0 > y) != (y1 > y):
            t = (y - y0) / (y1 - y0)
            if x < x0 + (x1 - x0) * t:
                inside = not inside
    return inside


def face_sample(shapes, x, y, bg="ecran"):
    """Couleur du visage au point (x, y), en tenant compte des contours (pour pixels et ASCII)."""
    c = bg
    for name, pts, ck, lw in shapes:
        if lw > 0 and _pip((x, y), offset_poly(pts, lw)):
            c = "trait"
        if _pip((x, y), pts):
            c = ck
    return c


def _dome(x, y, h=0.07):
    return 0.03 + h * max(0.0, 1 - (x * x + y * y))


def rita(expr="sourire", state="hd", name="RITA", hair=True, headset=True, px=None, ink_w=None, screen="cyan", seed=3, hang=0.0, parent=None, fog=1.0):
    """RITA : grand moniteur rond (écran bombé, cerclage crème) coiffé d'un micro-casque. Rayon d'écran 1, face vers +Z."""
    root = empty(name, parent=parent)
    sfx = "" if fog == 1.0 else "_f%d" % int(fog * 100)
    cream = toon("rita_coque" + sfx, "creme", hi="blanc", rim=1.0, fog=fog)
    red = toon("rita_casque" + sfx, "rouge", rim=1.0, gloss=0.6, fog=fog)
    dark = toon("rita_noir" + sfx, "encre", rim=1.0, dots=0.0, fog=fog)
    hull = []
    shell = kit.sphere(loc=(0, 0, -0.78), r=1.2, scale=(1, 1, 0.62), material=cream, segments=48)
    shell.parent = root
    hull.append(shell)
    bez = kit.torus(loc=(0, 0, 0.0), r1=1.1, r2=0.16, material=cream)
    bez.scale = (1, 1, 1.5)
    bez.parent = root
    hull.append(bez)
    lip = shape("levre", ellipse(0, 0, 1.0, 1.0, 64) , flat("rita_levre", "nuit"), z=0.0, parent=root)
    scr_col = {"hd": screen, "poly": screen, "pixel": "nuit", "ascii": "nuit", "smiley": "nuit"}[state]
    zf = (lambda x, y: _dome(x, y)) if state in ("hd", "smiley") else (lambda x, y: _dome(x, y, 0.035))
    bm = bmesh.new()
    rings, segs = 8, 64
    center = bm.verts.new((0, 0, zf(0, 0)))
    prev = None
    ring_vs = []
    for r in range(1, rings + 1):
        rr = 0.975 * r / rings
        ring = [bm.verts.new((rr * math.cos(2 * math.pi * i / segs), rr * math.sin(2 * math.pi * i / segs), zf(rr * math.cos(2 * math.pi * i / segs), rr * math.sin(2 * math.pi * i / segs)))) for i in range(segs)]
        ring_vs.append(ring)
    for i in range(segs):
        bm.faces.new((center, ring_vs[0][i], ring_vs[0][(i + 1) % segs]))
    for r in range(rings - 1):
        a, b = ring_vs[r], ring_vs[r + 1]
        for i in range(segs):
            bm.faces.new((a[i], b[i], b[(i + 1) % segs], a[(i + 1) % segs]))
    scr = mesh_obj("ecran", bm, [flat("rita_ecran_" + str(scr_col), scr_col)], root)
    smooth(scr)
    layer = [0.004]

    def put(nm, pts, ck, lw, extra_z=0.0):
        layer[0] += 0.0035
        z = layer[0] + extra_z
        cc = FACE_COL.get(ck, ck) if ck != "ecran" else scr_col
        mat = flat("rita_" + str(cc), cc)
        if lw > 0:
            shape(nm + "_c", offset_poly(pts, lw), flat("rita_" + FACE_COL["trait"], FACE_COL["trait"]), z=z, parent=root, zfun=zf)
            layer[0] += 0.0035
            z = layer[0] + extra_z
        shape(nm, pts, mat, z=z, parent=root, zfun=zf)

    if state in ("hd", "poly"):
        seg = 40 if state == "hd" else 6
        shapes = face_shapes(expr, seg=seg, hair=hair)
        if state == "poly":
            rnd = random.Random(seed)
            tri_bm = bmesh.new()
            N = 7
            pts = {}
            for i in range(-N, N + 1):
                for j in range(-N, N + 1):
                    x = i / N + rnd.uniform(-0.05, 0.05)
                    y = j / N + rnd.uniform(-0.05, 0.05)
                    pts[(i, j)] = (x, y)
            facets = {"a": [], "b": [], "c": []}
            for i in range(-N, N):
                for j in range(-N, N):
                    for tri in ((pts[(i, j)], pts[(i + 1, j)], pts[(i + 1, j + 1)]), (pts[(i, j)], pts[(i + 1, j + 1)], pts[(i, j + 1)])):
                        cxy = (sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3)
                        if cxy[0] ** 2 + cxy[1] ** 2 < 0.93:
                            facets[rnd.choice("aabc")].append(tri)
            for kk, tone_c in (("a", screen), ("b", "#7DEBD2"), ("c", "#21A08A")):
                if not facets[kk]:
                    continue
                bmf = bmesh.new()
                for tri in facets[kk]:
                    vs = [bmf.verts.new((p[0], p[1], zf(p[0], p[1]) + 0.002)) for p in tri]
                    try:
                        bmf.faces.new(vs)
                    except ValueError:
                        pass
                mesh_obj("facettes_" + kk, bmf, [flat("rita_fac_" + kk, tone_c)], root)
        for nm, pts, ck, lw in shapes:
            put(nm, pts, ck, lw)
    elif state == "pixel":
        shapes = face_shapes(expr, seg=40, hair=hair)
        rnd = random.Random(seed)
        G = 21
        cell = 2.0 / G
        groups = {}
        for i in range(G):
            for j in range(G):
                x = -1 + cell * (i + 0.5)
                y = -1 + cell * (j + 0.5)
                if x * x + y * y > 0.9:
                    continue
                ck = face_sample(shapes, x, y)
                cc = scr_col if ck == "ecran" else (FACE_COL.get(ck, ck) if ck != "ecran" else screen)
                if ck == "ecran":
                    cc = screen
                groups.setdefault(cc, []).append((x, y))
        for cc, cells in groups.items():
            bmp = bmesh.new()
            for (x, y) in cells:
                pop = 0.0
                if rnd.random() < 0.08:
                    pop = rnd.uniform(0.04, 0.16)
                h = 0.03 + pop
                bm_box(bmp, (x, y, zf(x, y) + h / 2), (cell * 0.9, cell * 0.9, h), 0)
            o = mesh_obj("pixels", bmp, [flat("rita_px_" + str(cc), cc)], root)
    elif state == "ascii":
        art = ASCII_FACES.get(expr, ASCII_FACES["sourire"])
        lines = [a for a, _ in art]
        cmaps = [m for _, m in art]
        cu = bpy.data.curves.new("ascii", "FONT")
        cu.body = "\n".join(lines)
        cu.font = bpy.data.fonts.load(MONO, check_existing=True)
        cu.size = 0.3 if len(lines) <= 4 else 0.255
        cu.space_line = 0.92
        cu.offset = 0.012
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.materials.append(flat("ascii_cyan", "cyan"))
        cu.materials.append(flat("ascii_blanc", "blanc"))
        cu.materials.append(flat("ascii_rose", "#FF7A9A"))
        cu.materials.append(flat("ascii_jaune", "jaune"))
        cu.materials.append(flat("ascii_sourdine", "#2C7F86"))
        k = 0
        for r, (line, cm) in enumerate(zip(lines, cmaps)):
            for ci, ch in enumerate(line):
                cu.body_format[k].material_index = int(cm[ci]) if ci < len(cm) and cm[ci].isdigit() else 0
                k += 1
            k += 1
        to = link(bpy.data.objects.new("ascii", cu))
        to.parent = root
        to.location = (0, 0.02, 0.09)
        if len(lines) <= 4:
            prompt = text_mesh("> _", size=0.12, extrude=0.0, mats=(flat("ascii_jaune", "jaune"),), font=MONO, parent=root)
            prompt.location = (0.0, -0.8, 0.07)
    elif state == "smiley":
        # le seul néon autorisé : tubes émissifs (> 1) pour que le halo du post-traitement les prenne
        neon_h = flat("rita_neon_halo", "#FF9F1C", strength=1.6)
        neon_c = flat("rita_neon_coeur", "#FFF06B", strength=2.4)

        def put_neon(nm, pts, mat):
            layer[0] += 0.0035
            shape(nm, pts, mat, z=layer[0], parent=root, zfun=zf)
        for nm, pts in (("oeil_g", ellipse(-0.3, 0.2, 0.08, 0.105, 16)), ("oeil_d", ellipse(0.3, 0.2, 0.08, 0.105, 16))):
            put_neon(nm + "_halo", offset_poly(pts, 0.06), neon_h)
            put_neon(nm, pts, neon_c)
        arc = _arc_pts(0, 0.14, 0.44, 0.5, math.radians(215), math.radians(325), 16)
        put_neon("bouche_halo", stroke(arc, 0.2, taper=0.2), neon_h)
        put_neon("bouche", stroke(arc, 0.09, taper=0.2), neon_c)
    # reflet de vitre
    if state in ("hd", "poly", "smiley"):
        layer[0] += 0.01
        sh = _arc_pts(0, 0, 0.86, 0.86, math.radians(112), math.radians(158), 12)
        sh2 = _arc_pts(0, 0, 0.74, 0.74, math.radians(158), math.radians(112), 12)
        shape("reflet_vitre", sh + sh2, flat("rita_reflet", "blanc"), z=layer[0] + 0.01, parent=root, zfun=zf)
        shape("reflet_point", ellipse(-0.36, 0.84, 0.05, 0.05, 12), flat("rita_reflet", "blanc"), z=layer[0] + 0.01, parent=root, zfun=zf)
    if headset:
        band = kit.torus(loc=(0, 0, -0.42), r1=1.42, r2=0.085, material=dark)
        band.parent = root
        bpy.context.view_layer.objects.active = band
        bm = bmesh.new()
        bm.from_mesh(band.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.05], context="VERTS")
        bm.to_mesh(band.data)
        bm.free()
        hull.append(band)
        for side in (-1, 1):
            cup = kit.cylinder(loc=(side * 1.36, -0.02, -0.42), r=0.36, depth=0.26, rot=(0, math.pi / 2, 0), material=red, verts=32)
            cup.parent = root
            hull.append(cup)
            pad = kit.cylinder(loc=(side * 1.2, -0.02, -0.42), r=0.3, depth=0.12, rot=(0, math.pi / 2, 0), material=dark, verts=32)
            pad.parent = root
        mic = tube("micro", [(-1.42, -0.15, -0.3), (-1.34, -0.55, -0.05), (-1.05, -0.86, 0.22), (-0.62, -0.95, 0.34)], 0.038, dark, parent=root)
        hull.append(mic)
        foam = kit.sphere(loc=(-0.56, -0.97, 0.36), r=0.12, scale=(1.25, 1, 1), material=red, segments=24)
        foam.parent = root
        hull.append(foam)
    if hang > 0:
        for side in (-1, 1):
            c = tube("cable", [(side * 0.55, 0.95, -0.55), (side * 0.62, 0.95 + hang * 0.5, -0.6), (side * 0.7, 0.95 + hang, -0.65)], 0.06, dark, parent=root, smooth_path=False)
            hull.append(c)
    bpy.context.view_layer.update()
    for o in hull:
        if px is not None or ink_w is not None:
            ink(o, px=px or 5.0, w=ink_w, fog=fog)
    return root


# ================================================================== DÉCOR : sol, hall de baies
def pattern_toon(name, c, line, kind="grille", cell=0.3, bar=0.045, rim=0.0, dots=1.0, axis="XY", stripe=None):
    """Toon dont la couleur suit un motif monde (caillebotis, rayures de sécurité, tôle)."""
    key = "BDP_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    g = nb.n("ShaderNodeGroup")
    g.node_tree = toon_group()
    geo = nb.n("ShaderNodeNewGeometry")
    x, y, z = nb.sep(geo.outputs["Position"])
    if kind == "grille":
        a, b = (x, y) if axis == "XY" else ((x, z) if axis == "XZ" else (y, z))
        fa = nb.m("FRACT", nb.m("DIVIDE", a, cell))
        fb = nb.m("FRACT", nb.m("DIVIDE", b, cell))
        lm = nb.m("MAXIMUM", nb.m("LESS_THAN", fa, bar / cell), nb.m("LESS_THAN", fb, bar / cell))
    elif kind == "hachures":
        s_ = nb.m("ADD", x, nb.m("ADD", y, z))
        lm = nb.m("LESS_THAN", nb.m("FRACT", nb.m("DIVIDE", s_, cell)), 0.5)
    elif kind == "trous":
        a, b = (x, y) if axis == "XY" else ((x, z) if axis == "XZ" else (y, z))
        fa = nb.m("SUBTRACT", nb.m("FRACT", nb.m("DIVIDE", a, cell)), 0.5)
        fb = nb.m("SUBTRACT", nb.m("FRACT", nb.m("DIVIDE", b, cell)), 0.5)
        lm = nb.m("LESS_THAN", nb.m("ADD", nb.m("MULTIPLY", fa, fa), nb.m("MULTIPLY", fb, fb)), bar * bar)
    else:
        a = {"X": x, "Y": y, "Z": z}[axis[0]]
        lm = nb.m("LESS_THAN", nb.m("FRACT", nb.m("DIVIDE", a, cell)), bar)
    b0, s0, d0 = tones(c)
    b1, s1, d1 = tones(line)
    nb.L(nb.mix(lm, tuple(lin(b0)) + (1,), tuple(lin(b1)) + (1,)), g.inputs["Base"])
    nb.L(nb.mix(lm, tuple(lin(s0)) + (1,), tuple(lin(s1)) + (1,)), g.inputs["Shade"])
    nb.L(nb.mix(lm, tuple(lin(d0)) + (1,), tuple(lin(d1)) + (1,)), g.inputs["Deep"])
    g.inputs["Rim"].default_value = rim
    g.inputs["Dots"].default_value = dots
    nb.L(g.outputs[0], out.inputs["Surface"])
    _MATS[key] = m
    return m


def grating():
    return pattern_toon("caillebotis", ("#33407A"), "#1E2550", kind="grille", cell=0.25, bar=0.05)


def floor(size=200.0, loc=(0, 0, 0), mat=None):
    p = kit.plane(loc=loc, size=size, material=mat or grating())
    p.name = "Sol"
    return p


def hall(scheme="hall", aisle=3.2, n=22, y0=-1.0, H=2.3, ceiling=4.4, ink_w=0.02, lights=True, trays=True,
         skip=(), lamp_c="blanc", tray_c="jaune", cables=True, seed=2, side_list=(-1, 1), back_rows=0, lamp_z=None, lamp_every=2.4,
         lamp_x=0.5, lamp_ymax=None, rods=True):
    """Allée de baies (instances de collection), plafond, réglettes, chemins de câbles."""
    rnd = random.Random(seed)
    coll, body, gl = rack_collection(scheme, ink_w=ink_w, H=H)
    D = 1.15
    front = D / 2 + 0.05 + 0.065
    insts = []
    step = 1.02
    for side in side_list:
        for i in range(n):
            if (side, i) in skip:
                continue
            y = y0 + i * step + 0.5
            x = side * (aisle / 2 + front)
            o = instance_coll(coll, (x, y, 0), rot_z=(math.pi / 2 if side < 0 else -math.pi / 2), name="Baie_%d_%d" % (side, i))
            insts.append(o)
            for k in range(back_rows):
                o2 = instance_coll(coll, (x + side * (D + 0.25 + k * (2 * D + 0.6)), y, 0), rot_z=(math.pi / 2 if side < 0 else -math.pi / 2))
                insts.append(o2)
    L = n * step
    yc = y0 + L / 2
    ceil = kit.plane(loc=(0, yc, ceiling), size=1.0, material=toon("plafond", "nuit", rim=0.0, dots=0.0, cast=False))
    ceil.scale = (aisle + 8, L + 40, 1)
    ceil.rotation_euler = (math.pi, 0, 0)
    out = dict(coll=coll, body=body, insts=insts, L=L, yc=yc)
    if lights:
        lm = flat("reglette_" + lamp_c, lamp_c, strength=1.4)
        lh = toon("reglette_boitier", "acier", rim=0.0)
        bm = bmesh.new()
        bm2 = bmesh.new()
        lz = lamp_z if lamp_z is not None else ceiling - 0.32
        ymax = lamp_ymax if lamp_ymax is not None else y0 + L + 6 * lamp_every
        for i in range(int(L / lamp_every) + 6):
            y = y0 + 1.2 + i * lamp_every
            if y > ymax:
                break
            for xx in (-lamp_x, lamp_x):
                bm_box(bm, (xx * aisle * 0.5, y, lz), (0.18, 1.6, 0.03), 0)
                bm_box(bm2, (xx * aisle * 0.5, y, lz + 0.03), (0.26, 1.7, 0.06), 0)
                if rods:
                    bm_box(bm2, (xx * aisle * 0.5, y, (lz + ceiling) / 2), (0.025, 0.025, ceiling - lz), 0)
        lamps = mesh_obj("Reglettes", bm, [lm])
        lamps.visible_shadow = False
        housing = mesh_obj("Reglettes_boitier", bm2, [lh])
        ink(housing, w=ink_w * 0.6)
        out["lamps"] = lamps
    if trays:
        tm = toon("chemin_" + tray_c, tray_c, rim=1.0)
        bm = bmesh.new()
        for side in side_list:
            xc = side * (aisle / 2 + front - 0.5)
            zt = H + 0.55
            for dx in (-0.22, 0.22):
                bm_box(bm, (xc + dx, yc, zt), (0.04, L + 30, 0.09), 0)
            for i in range(int((L + 30) / 0.45)):
                bm_box(bm, (xc, y0 - 15 + i * 0.45, zt - 0.03), (0.44, 0.04, 0.025), 0)
            for i in range(int(L / 6.0) + 3):
                bm_box(bm, (xc, y0 + i * 6.0, (zt + ceiling) / 2), (0.03, 0.03, ceiling - zt), 0)
        tr = mesh_obj("Chemins", bm, [tm])
        ink(tr, w=ink_w * 0.7)
        out["trays"] = tr
        if cables:
            cm = [toon("cable_rouge", "rouge", rim=1.0), toon("cable_bleu", "bleu", rim=1.0), toon("cable_jaune", "jaune", rim=1.0)]
            for side in side_list:
                xc = side * (aisle / 2 + front - 0.5)
                zt = H + 0.62
                for k in range(3):
                    pts = [(xc - 0.12 + 0.12 * k, y0 - 10 + j * 2.0, zt + 0.05 + 0.03 * math.sin(j + k)) for j in range(int((L + 20) / 2.0))]
                    c = tube("faisceau", pts, 0.045, cm[k], smooth_path=False)
                    ink(c, w=ink_w * 0.5)
                for j in range(int(L / 4) + 1):
                    if rnd.random() < 0.55:
                        y = y0 + 1 + j * 4 + rnd.uniform(-1, 1)
                        drop = rnd.uniform(0.25, 0.7)
                        pts = [(xc + side * 0.1, y - 0.6, zt), (xc + side * 0.25 - side * 0.05, y, zt - drop), (xc + side * 0.1, y + 0.6, zt)]
                        c = tube("boucle", pts, 0.03, cm[rnd.randrange(3)])
                        ink(c, w=ink_w * 0.5)
    return out


# ================================================================== BULLES, CARTOUCHES, POST-IT
def balloon_pts(w, h, tail=(0.3, -1.0), tail_w=0.18, tail_at=-0.25, n=40):
    """Bulle de dialogue ovale avec une queue qui pointe vers `tail` (coordonnées locales)."""
    pts = ellipse(0, 0, w / 2, h / 2, n)
    a0 = math.atan2(tail_at, 1.0)
    best = None
    tx, ty = tail
    ang = math.atan2(ty, tx)
    out = []
    for p in pts:
        a = math.atan2(p[1] / (h / 2), p[0] / (w / 2))
        da = (a - ang + math.pi) % (2 * math.pi) - math.pi
        if abs(da) < tail_w:
            if best is None:
                best = len(out)
                out.append((tx, ty))
            continue
        out.append(p)
    return out


def balloon(text, loc, width=2.4, height=1.0, tail=(0.6, -1.0), size=0.22, fill="blanc", txt_c="encre",
            w=0.045, font=None, parent=None, line_h=1.15, extrude=0.0, align="CENTER", tail_w=0.2):
    root = empty("Bulle", loc, parent)
    pts = balloon_pts(width, height, tail=tail, tail_w=tail_w)
    inked_shape("bulle", pts, flat("bul_" + fill, fill), w=w, parent=root)
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(font or FREDOKA, check_existing=True)
    cu.size = size
    cu.space_line = line_h
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.materials.append(flat("txt_" + txt_c, txt_c))
    t = link(bpy.data.objects.new("bulle_txt", cu))
    t.parent = root
    t.location = (0, 0, 0.01)
    no_shadow(root)
    return root


def caption(text, loc, size=0.2, pad=(0.18, 0.12), fill="jaune", txt_c="encre", w=0.04, font=None, parent=None,
            shadow=(0.06, -0.06), tilt=0.0, extrude=0.0):
    """Cartouche rectangulaire de BD (récitatif), ombre portée franche décalée."""
    root = empty("Cartouche", loc, parent)
    t = text_mesh(text, size=size, extrude=extrude, mats=(flat("txt_" + txt_c, txt_c),), font=font, parent=root)
    t.location = (0, 0, 0.012)
    bpy.context.view_layer.update()
    dw, dh = t.dimensions.x, size * 0.95
    rw, rh = dw + 2 * pad[0], dh + 2 * pad[1]
    box = [(-rw / 2, -rh / 2), (rw / 2, -rh / 2), (rw / 2, rh / 2), (-rw / 2, rh / 2)]
    inked_shape("cart", box, flat("cart_" + fill, fill), w=w, parent=root)
    if shadow:
        sh = [(p[0] + shadow[0], p[1] + shadow[1]) for p in offset_poly(box, w)]
        shape("cart_ombre", sh, flat("encre_encre", "encre"), z=-0.006, parent=root)
    root.rotation_euler = (0, 0, math.radians(tilt))
    no_shadow(root)
    return root, (rw, rh)


def postit(lines, loc, size=0.3, c="jaune", txt_c="encre", parent=None, tilt=-4.0, font=None, curl=0.04, txt_size=0.15):
    """Post-it carré, légèrement gondolé, texte manuscrit en capitales arrondies."""
    root = empty("PostIt", loc, parent)
    bm = bmesh.new()
    N = 6
    vs = {}
    for i in range(N + 1):
        for j in range(N + 1):
            x = -size / 2 + size * i / N
            y = -size / 2 + size * j / N
            z = curl * size * max(0.0, (-(y / size) + 0.1)) ** 2 * 3 + 0.004
            vs[(i, j)] = bm.verts.new((x, y, z))
    for i in range(N):
        for j in range(N):
            bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
    p = mesh_obj("postit", bm, [toon("postit_" + c, c, rim=0.0, flat=0.35)], root)
    smooth(p)
    ink(p, w=size * 0.018)
    t = text_mesh(lines, size=size * txt_size, extrude=0.0, mats=(flat("txt_" + txt_c, txt_c),), font=font, parent=root)
    t.data.materials[0] = flat("txt_" + txt_c, txt_c)
    t.location = (0, size * 0.02, 0.012 + curl * size * 0.4)
    root.rotation_euler = (0, 0, math.radians(tilt))
    return root


# ================================================================== MAIN GANTÉE ET MANCHE (vue subjective)
def glove(name="Gant", grip=0.025, c="jaune", sleeve="rouge", sleeve_len=0.5, px=None, ink_w=None, parent=None):
    """Gant de travail épais qui serre un objet plat (épaisseur `grip`).
    Repère : paume au centre, doigts vers +Y qui s'enroulent sous l'objet (-Z), poignet vers -Y."""
    root = empty(name, parent=parent)
    gm = toon("gant_" + c, c, rim=1.0, gloss=0.4)
    cm = toon("gant_poignet", "#F2B530", shade="#C97A22", deep="#8A4A16", rim=1.0)
    hull = []
    bm = bmesh.new()
    bm_gridbox(bm, (0, 0, 0.028), (0.105, 0.11, 0.05), n=(2, 2, 1), mat=0, pillow=(0.01, 0.01, 0.012))
    palm = mesh_obj(name + "_paume", bm, [gm], root)
    bevel(palm, 0.018, 3, 30)
    smooth(palm)
    hull.append(palm)
    for i in range(4):
        x = -0.039 + i * 0.026
        L0 = 0.045 + (0.008 if i in (1, 2) else 0.0)
        pts = [(x, 0.04, 0.03), (x, 0.055 + L0 * 0.6, 0.032), (x, 0.06 + L0, 0.0), (x, 0.05 + L0 * 0.8, -grip - 0.02)]
        f = tube(name + "_doigt", pts, 0.0145, gm, parent=root, res=4)
        hull.append(f)
        tip = kit.sphere(loc=pts[-1], r=0.0145, material=gm, segments=12)
        tip.parent = root
        hull.append(tip)
    th = tube(name + "_pouce", [(0.05, -0.02, 0.03), (0.075, 0.015, 0.045), (0.07, 0.05, 0.05), (0.055, 0.075, 0.048)], 0.016, gm, parent=root, res=4)
    hull.append(th)
    tt = kit.sphere(loc=(0.055, 0.075, 0.048), r=0.016, material=gm, segments=12)
    tt.parent = root
    hull.append(tt)
    cuff = kit.cylinder(loc=(0, -0.085, 0.022), r=0.058, depth=0.07, rot=(math.pi / 2, 0, 0), material=cm, verts=24)
    cuff.scale = (1.0, 0.8, 1.0)
    cuff.parent = root
    hull.append(cuff)
    if sleeve:
        sm = toon("manche_" + sleeve, sleeve, rim=1.0)
        sl = kit.cylinder(loc=(0, -0.12 - sleeve_len / 2, 0.02), r=0.07, depth=sleeve_len, rot=(math.pi / 2, 0, 0), material=sm, verts=24)
        sl.scale = (1.05, 0.85, 1.0)
        sl.parent = root
        hull.append(sl)
        band = kit.cylinder(loc=(0, -0.2, 0.02), r=0.0715, depth=0.04, rot=(math.pi / 2, 0, 0), material=toon("bande_refl", "blanc", rim=0.0, flat=0.5), verts=24)
        band.scale = (1.05, 0.85, 1.0)
        band.parent = root
    bpy.context.view_layer.update()
    for o in hull:
        if px is not None or ink_w is not None:
            ink(o, px=px or 4.0, w=ink_w)
    return root


# ================================================================== VITRE ÉTOILÉE
def cracked_glass(w, h, p=(0.0, 0.0), name="VitreCassee", rays=11, rings=(0.12, 0.3, 0.62, 1.4), seed=5, hole=1,
                  line=0.012, parent=None, bulge=0.05, tint="#BDF4FF", alpha=0.32, lost=0.12):
    """Vitre étoilée dans le plan XY local (face +Z) : cellules radiales autour du point d'impact p,
    traits d'encre entre les cellules (plus épais au centre), trou au cœur, quelques cellules parties."""
    rnd = random.Random(seed)
    root = empty(name, parent=parent)
    rect = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    angs = sorted([2 * math.pi * i / rays + rnd.uniform(-0.18, 0.18) for i in range(rays)])
    R = [[r * rnd.uniform(0.8, 1.2) for _ in range(rays)] for r in rings]
    gm = glass(name + "_g", tint=tint, alpha=alpha, streak=False)
    hm = flat("blanc", "blanc")
    km = flat("encre_encre", "encre")
    cells = []
    for ri in range(len(rings)):
        for ai in range(rays):
            a0, a1 = angs[ai], angs[(ai + 1) % rays] + (2 * math.pi if ai == rays - 1 else 0)
            r0a = 0.0 if ri == 0 else R[ri - 1][ai]
            r0b = 0.0 if ri == 0 else R[ri - 1][(ai + 1) % rays]
            r1a, r1b = R[ri][ai], R[ri][(ai + 1) % rays]
            pts = []
            if ri == 0:
                pts = [(p[0], p[1])]
            else:
                pts = [(p[0] + r0a * math.cos(a0), p[1] + r0a * math.sin(a0))]
                pts.append((p[0] + (r0a + r0b) / 2 * math.cos((a0 + a1) / 2) * 0.97, p[1] + (r0a + r0b) / 2 * math.sin((a0 + a1) / 2) * 0.97))
                pts.append((p[0] + r0b * math.cos(a1), p[1] + r0b * math.sin(a1)))
            pts.append((p[0] + r1b * math.cos(a1), p[1] + r1b * math.sin(a1)))
            pts.append((p[0] + (r1a + r1b) / 2 * 1.04 * math.cos((a0 + a1) / 2), p[1] + (r1a + r1b) / 2 * 1.04 * math.sin((a0 + a1) / 2)))
            pts.append((p[0] + r1a * math.cos(a0), p[1] + r1a * math.sin(a0)))
            pts = list(reversed(pts)) if poly_area(pts) < 0 else pts
            cp = clip_poly(pts, rect)
            if len(cp) >= 3 and abs(poly_area(cp)) > 1e-5:
                cells.append((ri, ai, cp))
    zf = lambda x, y: bulge * max(0.0, 1.0 - math.hypot(x - p[0], y - p[1]) / (rings[-1] * 0.9)) ** 2
    for ri, ai, cp in cells:
        if ri < hole:
            continue
        if ri == hole and rnd.random() < lost * 2.5:
            continue
        if rnd.random() < lost * 0.5:
            continue
        lw = line * (2.2 if ri <= hole + 1 else 1.0)
        cx = sum(q[0] for q in cp) / len(cp)
        cy = sum(q[1] for q in cp) / len(cp)
        inset = [(cx + (q[0] - cx) * 0.985, cy + (q[1] - cy) * 0.985) for q in cp]
        tz = rnd.uniform(-0.004, 0.012) * (2.0 if ri <= hole + 1 else 0.6)
        shape("cell_k", offset_poly(inset, lw / 2), km, z=tz - 0.002, parent=root, zfun=zf)
        shape("cell", inset, gm, z=tz, parent=root, zfun=zf)
        if rnd.random() < 0.35:
            q0, q1 = inset[0], inset[1 % len(inset)]
            hl = [(cx + (q0[0] - cx) * 0.6, cy + (q0[1] - cy) * 0.6), (cx + (q1[0] - cx) * 0.6, cy + (q1[1] - cy) * 0.6), (cx, cy)]
            shape("cell_h", hl, hm, z=tz + 0.001, parent=root, zfun=zf)
    return root, cells


# ================================================================== BUTIN
def chip(name="Puce", s=0.03, parent=None, px=None, ink_w=None, die="encre"):
    """Puce dorée : plaquette or brillante, pattes, cœur noir."""
    root = empty(name, parent=parent)
    om = toon("or_puce", "or", gloss=1.0, rim=1.0, hi="#FFF3B0", bias=0.28)
    bm = bmesh.new()
    bm_box(bm, (0, 0, s * 0.08), (s, s, s * 0.16), 0)
    for side in (-1, 1):
        for k in range(4):
            off = -s * 0.36 + k * s * 0.24
            bm_box(bm, (side * s * 0.6, off, s * 0.05), (s * 0.22, s * 0.08, s * 0.05), 0)
            bm_box(bm, (off, side * s * 0.6, s * 0.05), (s * 0.08, s * 0.22, s * 0.05), 0)
    body = mesh_obj(name + "_or", bm, [om], root)
    bm = bmesh.new()
    bm_box(bm, (0, 0, s * 0.2), (s * 0.55, s * 0.55, s * 0.1), 0)
    d = mesh_obj(name + "_coeur", bm, [toon("puce_coeur", die, rim=0.0, dots=0.0)], root)
    if px is not None or ink_w is not None:
        ink(body, px=px or 3, w=ink_w)
    return root


def ram_stick(name="Barrette", L=0.135, parent=None, px=None, ink_w=None, sink="rouge"):
    """Barrette de mémoire : circuit vert, radiateur coloré, contacts dorés."""
    root = empty(name, parent=parent)
    H = 0.034
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (L, H, 0.0035), 0)
    for i in range(14):
        x = -L / 2 + 0.008 + i * (L - 0.016) / 13
        bm_box(bm, (x, -H / 2 + 0.003, 0.0), (0.0055, 0.006, 0.0042), 1)
    bm_box(bm, (-L * 0.08, -H / 2 + 0.002, 0), (0.004, 0.006, 0.006), 2)
    pcb = mesh_obj(name + "_pcb", bm, [toon("pcb", "pcb", rim=1.0), toon("or_brillant", "or", gloss=1.0, rim=1.0, hi="#FFF3B0"), toon("fente", "encre", dots=0.0, rim=0.0)], root)
    bm = bmesh.new()
    bm_gridbox(bm, (0, H * 0.12, 0), (L * 0.96, H * 0.72, 0.009), n=(4, 1, 1), mat=0, pillow=(0, 0, 0.0015))
    sk = mesh_obj(name + "_radiateur", bm, [toon("radiateur_" + sink, sink, rim=1.0, gloss=0.5)], root)
    bevel(sk, 0.0015, 1, 40)
    lab = shape("etiq", [(-L * 0.22, -H * 0.05), (L * 0.18, -H * 0.05), (L * 0.18, H * 0.3), (-L * 0.22, H * 0.3)], toon("etiquette_b", "blanc", rim=0.0, dots=0.0, flat=0.5), z=0.0047, parent=root)
    if px is not None or ink_w is not None:
        ink(pcb, px=px or 3, w=ink_w)
        ink(sk, px=px or 3, w=ink_w)
    return root


def gpu(name="CarteGraphique", L=0.27, parent=None, px=None, ink_w=None, shroud="blanc", accent="vision"):
    """Carte graphique trapue : coque, deux ventilateurs, contacts dorés, équerre en tôle."""
    root = empty(name, parent=parent)
    H, T = 0.115, 0.045
    hull = []
    bm = bmesh.new()
    bm_gridbox(bm, (0, 0, T / 2), (L, H, T), n=(4, 2, 1), mat=0, pillow=(0, 0, 0.004))
    sh = mesh_obj(name + "_coque", bm, [toon("gpu_" + shroud, shroud, rim=1.0, hi="#FFFFFF")], root)
    bevel(sh, 0.008, 2, 40)
    hull.append(sh)
    bm = bmesh.new()
    bm_box(bm, (0, -H / 2 + 0.006, T + 0.0015), (L * 0.98, 0.012, 0.003), 0)
    acc = mesh_obj(name + "_liseré", bm, [toon("gpu_acc_" + accent, accent, rim=0.0, dots=0.0)], root)
    bm = bmesh.new()
    bm_box(bm, (0, 0, -0.002), (L * 0.96, H * 0.95, 0.004), 0)
    for i in range(10):
        bm_box(bm, (-L * 0.25 + i * 0.008, -H / 2 - 0.004, -0.002), (0.005, 0.009, 0.004), 1)
    pcb = mesh_obj(name + "_pcb", bm, [toon("pcb", "pcb", rim=1.0), toon("or_brillant", "or", gloss=1.0, rim=1.0, hi="#FFF3B0")], root)
    hull.append(pcb)
    bm = bmesh.new()
    bm_box(bm, (L / 2 + 0.004, 0, T / 2), (0.006, H * 1.15, T + 0.01), 0)
    br = mesh_obj(name + "_equerre", bm, [toon("acier_b", "acier", rim=1.0, gloss=0.6)], root)
    hull.append(br)
    fan_d = toon("ventilo", "encre", rim=0.0, dots=0.0)
    fan_b = toon("pale", "acier", rim=0.0)
    for fx in (-L * 0.22, L * 0.2):
        ring = kit.torus(loc=(fx, 0.004, T + 0.002), r1=0.042, r2=0.006, material=fan_d)
        ring.parent = root
        disc = shape("ventilo_fond", ellipse(fx, 0.004, 0.042, 0.042, 32), fan_d, z=T + 0.001, parent=root)
        for k in range(7):
            a = 2 * math.pi * k / 7
            blade = [(fx + 0.012 * math.cos(a), 0.004 + 0.012 * math.sin(a)),
                     (fx + 0.04 * math.cos(a + 0.25), 0.004 + 0.04 * math.sin(a + 0.25)),
                     (fx + 0.038 * math.cos(a + 0.75), 0.004 + 0.038 * math.sin(a + 0.75)),
                     (fx + 0.012 * math.cos(a + 0.5), 0.004 + 0.012 * math.sin(a + 0.5))]
            shape("pale", blade, fan_b, z=T + 0.004, parent=root)
        hub = shape("moyeu", ellipse(fx, 0.004, 0.013, 0.013, 16), toon("moyeu", accent, rim=0.0, dots=0.0), z=T + 0.006, parent=root)
    if px is not None or ink_w is not None:
        for o in hull:
            ink(o, px=px or 3, w=ink_w)
    return root


def copper(name="Cuivre", turns=3.5, r=0.025, length=0.12, wire=0.0035, seed=0, parent=None, px=None, ink_w=None):
    """Fil de cuivre en tire-bouchon, bouts dénudés."""
    rnd = random.Random(seed)
    root = empty(name, parent=parent)
    pts = []
    N = int(turns * 10)
    for i in range(N + 1):
        t = i / N
        a = 2 * math.pi * turns * t
        rr = r * (1 + 0.25 * math.sin(t * 7 + seed))
        pts.append((rr * math.cos(a), length * t - length / 2 + rnd.uniform(-0.002, 0.002), rr * math.sin(a)))
    o = tube(name + "_fil", pts, wire, toon("cuivre", "cuivre", gloss=1.0, rim=1.0, hi="#FFD2B0"), parent=root, res=3, smooth_path=True)
    if px is not None or ink_w is not None:
        ink(o, px=px or 2.5, w=ink_w)
    return root


def pin(name="Broche", s=0.012, parent=None):
    root = empty(name, parent=parent)
    o = kit.cylinder(loc=(0, 0, 0), r=s * 0.12, depth=s, material=toon("or_brillant", "or", gloss=1.0, rim=1.0, hi="#FFF3B0"), verts=8)
    o.parent = root
    return root


def place(obj, loc, rot=None, scale=1.0, seed=None, face=False, tilt=0.0):
    obj.location = loc
    if rot is not None:
        obj.rotation_euler = rot
    elif seed is not None:
        rnd = random.Random(seed)
        obj.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
    if face:
        face_cam(obj, tilt=tilt)
    obj.scale = (scale, scale, scale)
    return obj


def ink_tree(root, px=3.0, w=None, skip_flat=True):
    """Encre tous les maillages 3D d'une hiérarchie (pas les aplats 2D)."""
    bpy.context.view_layer.update()
    for o in [root] + list(root.children_recursive):
        if o.type != "MESH":
            continue
        if any(md.type == "SOLIDIFY" for md in o.modifiers):
            continue
        dims = o.dimensions
        if skip_flat and min(dims) < 1e-4:
            continue
        ink(o, px=px, w=w)


def edge_grip(kb_root, info, x_h=None, sleeve_dir=(0.35, -1.0, -0.55), sleeve_len=0.75, c="jaune", sleeve="rouge", px=4.0, ink_w=None):
    """Main gantée qui empoigne le bord avant du clavier (pouce dessus, doigts dessous), manche vers l'utilisateur.
    Tout est exprimé dans le repère du clavier (X long, Y profondeur, Z vers les touches)."""
    L = info["L"]
    x_h = L - 0.07 if x_h is None else x_h
    top = 0.95 * U + 0.62 * U
    gm = toon("gant_" + c, c, rim=1.0, gloss=0.35)
    cm = toon("gant_poignet", "#F2B530", shade="#C97A22", deep="#8A4A16", rim=1.0)
    sm = toon("manche_" + sleeve, sleeve, rim=1.0)
    root = empty("Main", parent=kb_root)
    hull = []
    bm = bmesh.new()
    bm_gridbox(bm, (x_h, -0.045, top * 0.45), (0.1, 0.07, 0.1), n=(2, 2, 2), mat=0, pillow=(0.012, 0.012, 0.012))
    palm = mesh_obj("paume", bm, [gm], root)
    bevel(palm, 0.022, 3, 30)
    smooth(palm)
    hull.append(palm)
    th = tube("pouce", [(x_h - 0.04, -0.045, top + 0.03), (x_h - 0.05, -0.012, top + 0.028), (x_h - 0.045, 0.02, top + 0.02)], 0.019, gm, parent=root, res=4)
    hull.append(th)
    tt = kit.sphere(loc=(x_h - 0.045, 0.02, top + 0.02), r=0.019, material=gm, segments=12)
    tt.parent = root
    hull.append(tt)
    for i in range(4):
        x = x_h - 0.036 + i * 0.024
        pts = [(x, -0.05, -0.0), (x, -0.01, -0.022), (x, 0.03, -0.02), (x, 0.055, -0.008)]
        f = tube("doigt", pts, 0.0145, gm, parent=root, res=4)
        hull.append(f)
        tip = kit.sphere(loc=pts[-1], r=0.0145, material=gm, segments=12)
        tip.parent = root
        hull.append(tip)
        kn = kit.sphere(loc=(x, -0.062, top * 0.75), r=0.015, material=gm, segments=12)
        kn.parent = root
        hull.append(kn)
    d = Vector(sleeve_dir).normalized()
    w0 = Vector((x_h, -0.06, top * 0.45)) + d * 0.04
    cuff = tube("poignet", [tuple(w0), tuple(w0 + d * 0.07)], 0.052, cm, parent=root, res=6, smooth_path=False)
    hull.append(cuff)
    if sleeve:
        sl = tube("manche", [tuple(w0 + d * 0.06), tuple(w0 + d * (0.06 + sleeve_len))], 0.068, sm, parent=root, res=6, smooth_path=False)
        hull.append(sl)
        band = tube("bande", [tuple(w0 + d * 0.16), tuple(w0 + d * 0.2)], 0.0695, toon("bande_refl", "blanc", rim=0.0, flat=0.5), parent=root, res=6, smooth_path=False)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px, w=ink_w)
    return root


def hand_grip(kb_root, info, x_h=None, elbow=(1.04, -0.12, 0.34), yaw=0.0, pitch=-8.0, glove="jaune", sleeve="nuit",
              band="blanc", px=4.0, name="Main"):
    """Main droite gantée, paume vers le bas : quatre doigts posés sur les touches par-dessus le bord avant,
    pouce plaqué contre la face avant du boîtier, revers à bourrelet, puis la manche (bleu nuit, bande claire)
    qui file vers le coin de l'image (`elbow` = point écran sx, sy et profondeur du coude, en coordonnées caméra).
    Repère de la main : X en travers (pouce vers -X), Y vers le bout des doigts, Z vers le dos de la main."""
    L = info["L"]
    x_h = L - 0.075 if x_h is None else x_h
    top = 0.95 * U + 0.62 * U
    gm = toon("gant2_" + glove, glove, rim=1.0, gloss=0.35)
    hand = empty(name, parent=kb_root)
    hand.location = (x_h, -0.004, top + 0.024)
    hand.rotation_euler = (math.radians(pitch), 0.0, math.radians(yaw))
    hull = []
    # dos de la main : boîte bombée, un peu plus large aux jointures
    bm = bmesh.new()
    bm_gridbox(bm, (0.0, -0.046, -0.002), (0.094, 0.088, 0.04), n=(2, 2, 2), mat=0, pillow=(0.006, 0.008, 0.012), taper=(1.08, 1.0))
    palm = mesh_obj(name + "_dos", bm, [gm], hand)
    bevel(palm, 0.015, 3, 30)
    smooth(palm)
    hull.append(palm)
    # quatre doigts, de l'index (côté pouce) à l'auriculaire, qui s'écartent un peu et retombent sur les touches
    for i, (Lf, rf) in enumerate(((0.058, 0.0128), (0.064, 0.0132), (0.06, 0.0128), (0.048, 0.0118))):
        x0 = -0.0345 + i * 0.023
        sp = (i - 1.5) * 0.0035
        pts = [(x0, -0.012, 0.004), (x0 + sp * 2, 0.012, 0.008), (x0 + sp * 3.5, Lf * 0.72, -0.006), (x0 + sp * 4.5, Lf, -0.026)]
        f = tube(name + "_doigt%d" % i, pts, rf, gm, parent=hand, res=4)
        hull.append(f)
        tip = kit.sphere(loc=pts[-1], r=rf, material=gm, segments=12)
        tip.parent = hand
        hull.append(tip)
    # pouce : part du flanc de la paume et se plaque sous le bord avant du boîtier
    tpts = [(-0.04, -0.066, -0.012), (-0.056, -0.042, -0.028), (-0.054, -0.022, -0.048), (-0.046, -0.012, -0.06)]
    th = tube(name + "_pouce", tpts, 0.0145, gm, parent=hand, res=4)
    hull.append(th)
    tt = kit.sphere(loc=tpts[-1], r=0.0145, material=gm, segments=12)
    tt.parent = hand
    hull.append(tt)
    # poignet et revers évasé
    wr = tube(name + "_poignet", [(0.0, -0.08, -0.006), (0.0, -0.1, -0.008)], 0.037, gm, parent=hand, res=6, smooth_path=False)
    hull.append(wr)
    cuff = tube(name + "_revers", [(0.0, -0.098, -0.008), (0.0, -0.126, -0.011)], 0.047, gm, parent=hand, res=6, smooth_path=False)
    hull.append(cuff)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    # manche, en coordonnées monde : du revers vers le coude, hors champ
    if sleeve:
        Mw = hand.matrix_world
        s_w = (Mw.to_scale().x + Mw.to_scale().y + Mw.to_scale().z) / 3.0
        p0 = Mw @ Vector((0.0, -0.118, -0.01))
        pe = from_screen(elbow[0], elbow[1], elbow[2])
        dv = pe - p0
        p_mid = p0 + dv * 0.5
        p_far = pe + dv.normalized() * 0.25
        sm = toon("manche_" + sleeve, sleeve, rim=1.0)
        r0 = 0.041 * s_w
        sl = tube(name + "_manche", [tuple(p0), tuple(p_mid), tuple(pe), tuple(p_far)], r0, sm, res=8, radii=[1.0, 1.12, 1.3, 1.35])
        ink(sl, px=px + 1)
        if band:
            b0 = p0 + dv * 0.2
            b1 = p0 + dv * 0.3
            bd = tube(name + "_bande", [tuple(b0), tuple(b1)], r0 * 1.1 * 1.045, toon("bande_" + band, band, rim=0.0, flat=0.5), res=8, smooth_path=False)
            ink(bd, px=px * 0.75)
        hand["manche"] = sl.name
    return hand


def qi_popup(text, loc, size=0.1, c="rouge", side="blanc", tilt=8.0, px=4.0, parent=None):
    """« −2 QI » qui gicle de l'impact : chiffres épais, flancs clairs, encrés."""
    root = empty("PopQI", loc, parent)
    t = text_mesh(text, size=size, extrude=size * 0.18, mats=(toon("pop_" + c, c, rim=0.0, flat=1.0, dots=0.0, cast=False), toon("pop_flanc_" + side, side, rim=0.0, flat=1.0, cast=False)), parent=root, offset=size * 0.02)
    face_cam(root, tilt=tilt)
    bpy.context.view_layer.update()
    ink(t, px=px)
    no_shadow(root)
    return root


def speed_lines(center=(0.5, 0.5), n=48, r0=0.36, r1=0.95, depth=0.25, width=(0.004, 0.012), seed=3, c="encre", avoid=()):
    """Traits de vitesse rayonnants (effet d'impact plein écran) : triangles fins posés devant la caméra."""
    rnd = random.Random(seed)
    sc = S["sc"]
    asp = sc.render.resolution_y / float(sc.render.resolution_x)
    bm = bmesh.new()
    C, X, Y, Z = cam_axes()
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.05, 0.05)
        ra = r0 + rnd.uniform(0.0, 0.12)
        rb = r1
        sx0, sy0 = center[0] + ra * math.cos(a), center[1] + ra * math.sin(a) / asp * asp
        skip = False
        for (ax, ay, ar) in avoid:
            if math.hypot((sx0 - ax), (sy0 - ay) * asp / 0.5625) < ar:
                skip = True
        if skip:
            continue
        sx1, sy1 = center[0] + rb * math.cos(a), center[1] + rb * math.sin(a)
        p0 = from_screen(sx0, sy0, depth)
        p1 = from_screen(sx1, sy1, depth)
        side = (p1 - p0).cross(-Z).normalized()
        wv = rnd.uniform(*width) * depth
        vs = [bm.verts.new(p0), bm.verts.new(p1 + side * wv), bm.verts.new(p1 - side * wv)]
        bm.faces.new(vs)
    o = mesh_obj("TraitsVitesse", bm, [flat("vit_" + c, c)])
    o.visible_shadow = False
    return o


def aim_camera(loc, P, sx=0.5, sy=0.5, lens=24.0, roll=0.0, iters=12):
    """Caméra en `loc` orientée pour que le point P tombe en (sx, sy) à l'écran (roulis compris)."""
    P = Vector(P)
    T = P.copy()
    cam = camera(tuple(loc), tuple(T), lens=lens, roll=roll)
    for _ in range(iters):
        x, y, z = to_screen(P)
        C, X, Y, Z = cam_axes()
        d = (P - C).length
        tanh = cam.data.sensor_width / 2.0 / cam.data.lens
        T = T + X * (x - sx) * 2 * tanh * d + Y * (y - sy) * 2 * tanh * d * 0.5625
        kit.look_at(cam, T)
        if roll:
            q = cam.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(roll))
            cam.rotation_euler = q.to_euler()
        bpy.context.view_layer.update()
    return cam


# ================================================================== INTERFACE (calque collé à la caméra, unités en pixels 1920 x 1080)
def dots_mat(name, c1, c2, cells=150.0, radius=0.32):
    """Aplat tramé (points en espace écran) pour les fonds de panneaux d'interface."""
    key = "BDT_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    nb = NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    tc = nb.n("ShaderNodeTexCoord")
    wx, wy, _ = nb.sep(tc.outputs["Window"])
    sx = nb.m("MULTIPLY", wx, cells)
    sy = nb.m("MULTIPLY", nb.m("MULTIPLY", wy, cells), 0.5625)
    u = nb.m("MULTIPLY", nb.m("ADD", sx, sy), 0.7071)
    v = nb.m("MULTIPLY", nb.m("SUBTRACT", sx, sy), 0.7071)
    fu = nb.m("SUBTRACT", nb.m("FRACT", u), 0.5)
    fv = nb.m("SUBTRACT", nb.m("FRACT", v), 0.5)
    d = nb.m("SQRT", nb.m("ADD", nb.m("MULTIPLY", fu, fu), nb.m("MULTIPLY", fv, fv)))
    c = nb.mix(nb.m("LESS_THAN", d, radius), tuple(lin(col(c1))) + (1,), tuple(lin(col(c2))) + (1,))
    em = nb.n("ShaderNodeEmission")
    nb.L(c, em.inputs["Color"])
    _no_cast(m, nb, em.outputs[0], out)
    _MATS[key] = m
    return m


class UI:
    """Calque d'interface collé à la caméra. Chaque couche est un peu plus proche de la caméra,
    et ses coordonnées sont mises à l'échelle de sa profondeur : la mise en page en pixels reste exacte."""

    def __init__(self, depth=0.06):
        cam = S["cam"]
        self.W, self.H = 1920.0, 1080.0
        self.depth = depth
        self.root = empty("Interface")
        self.root.parent = cam
        self.root.location = (0, 0, 0)
        self.k = depth * cam.data.sensor_width / cam.data.lens / self.W
        self.n = 0
        self.f = 1.0
        self.d = depth

    def layer(self):
        self.n += 1
        self.d = self.depth * (1.0 - 0.0007 * self.n)
        self.f = self.d / self.depth
        return -self.d

    def p(self, x, y):
        return ((x - self.W / 2) * self.k * self.f, (self.H / 2 - y) * self.k * self.f)

    def pts(self, lst):
        return [self.p(x, y) for (x, y) in lst]

    def poly(self, pts_px, fill, ink=5.0, shadow=None, name="ui", mat=None):
        if shadow:
            z = self.layer()
            P = self.pts(pts_px)
            base = offset_poly(P, ink * self.k * self.f) if ink else P
            sh = [(q[0] + shadow[0] * self.k * self.f, q[1] - shadow[1] * self.k * self.f) for q in base]
            shape(name + "_ombre", sh, flat("ui_ombre", "nuit"), z=z, parent=self.root)
        if ink:
            z = self.layer()
            P = self.pts(pts_px)
            shape(name + "_encre", offset_poly(P, ink * self.k * self.f), flat("encre_encre", "encre"), z=z, parent=self.root)
        z = self.layer()
        P = self.pts(pts_px)
        m = mat or flat("ui_" + str(fill), fill)
        return shape(name, P, m, z=z, parent=self.root)

    def raw(self, name, pts_px, mat, grow=0.0):
        """Aplat posé sur sa propre couche (grow = décalage du contour en pixels)."""
        z = self.layer()
        P = self.pts(pts_px)
        if grow:
            P = offset_poly(P, grow * self.k * self.f)
        return shape(name, P, mat, z=z, parent=self.root)

    def rect(self, x, y, w, h, fill, r=14.0, ink=5.0, shadow=(9, 9), name="ui", mat=None):
        cx, cy = x + w / 2, y + h / 2
        pts = [(cx + px_, cy - py_) for (px_, py_) in rrect(w, h, r, n=5)]
        return self.poly(pts, fill, ink=ink, shadow=shadow, name=name, mat=mat)

    def circle(self, cx, cy, r, fill, ink=4.0, shadow=None, name="rond", n=40):
        pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        return self.poly(pts, fill, ink=ink, shadow=shadow, name=name)

    def text(self, x, y, body, size, c="encre", align="LEFT", font=None, outline=0.0, outline_c="encre", offset=0.0, rot=0.0, valign="CENTER"):
        """size = hauteur de capitale en pixels environ ; (x, y) = point d'ancrage."""
        objs = []
        for k_, (cc, off) in enumerate(((outline_c, offset + outline), (c, offset))):
            if k_ == 0 and outline <= 0:
                continue
            z = self.layer()
            cu = bpy.data.curves.new("uit", "FONT")
            cu.body = body
            cu.font = bpy.data.fonts.load(font or FREDOKA, check_existing=True)
            cu.size = size / 0.7 * self.k * self.f
            cu.align_x = align
            cu.align_y = valign
            cu.offset = off * self.k * self.f
            cu.materials.append(flat("uitxt_" + str(cc), cc))
            o = link(bpy.data.objects.new("uit", cu))
            o.parent = self.root
            px_, py_ = self.p(x, y)
            o.location = (px_, py_, z)
            o.rotation_euler = (0, 0, math.radians(rot))
            objs.append(o)
        return objs


# ================================================================== LE REVENDEUR ET SA CAMIONNETTE
def lathe(name, prof, a0=0.0, a1=2 * math.pi, seg=32, mat=None, parent=None, closed=True, cap_top=False):
    """Révolution autour de Z d'un profil [(r, z)...], éventuellement ouverte (a0..a1)."""
    bm = bmesh.new()
    rings = []
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    n = seg if full else seg + 1
    for (r, z) in prof:
        ring = []
        for i in range(n):
            a = a0 + (a1 - a0) * i / seg
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        A_, B_ = rings[k], rings[k + 1]
        for i in range(seg):
            j = (i + 1) % n if full else i + 1
            bm.faces.new((A_[i], A_[j], B_[j], B_[i]))
    if cap_top and full:
        bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = mesh_obj(name, bm, [mat] if mat else [], parent)
    smooth(o)
    return o


def dealer(name="Revendeur", px=4.0, parent=None):
    """Le revendeur : petit, trapu, long imperméable ouvert doublé de barrettes de mémoire,
    casquette, lunettes noires, grosse moustache, carte graphique brandie. Pieds au sol (z=0), face vers -Y."""
    root = empty(name, parent=parent)
    coat = toon("imper", "kaki", rim=1.0)
    lining = toon("doublure", "rouge", rim=0.0)
    skin = toon("peau", "peau", rim=1.0)
    pants = toon("pantalon", "indigo", rim=1.0)
    shirt = pattern_toon("chemise", "cyan", "#1E8E8A", kind="raies", cell=0.09, bar=0.35, axis="Z", rim=1.0)
    capm = toon("casquette", "rouge", rim=1.0, gloss=0.3)
    dark = toon("noir_mat", "encre", rim=1.0, dots=0.0)
    hair = toon("moustache", "bois", rim=1.0)
    hull = []
    for side in (-1, 1):
        sh = kit.sphere(loc=(side * 0.13, -0.06, 0.075), r=0.115, scale=(1.0, 1.65, 0.72), material=dark, segments=24)
        sh.parent = root
        hull.append(sh)
        lg = kit.cylinder(loc=(side * 0.12, 0.0, 0.36), r=0.1, depth=0.55, material=pants, verts=20)
        lg.parent = root
        hull.append(lg)
    belly = kit.sphere(loc=(0, 0.0, 0.98), r=0.33, scale=(1.0, 0.85, 1.05), material=shirt, segments=32)
    belly.parent = root
    hull.append(belly)
    belt = kit.cylinder(loc=(0, 0.0, 0.7), r=0.27, depth=0.07, material=dark, verts=32)
    belt.scale = (1.0, 0.85, 1.0)
    belt.parent = root
    # imperméable : dos en coque de révolution + deux pans grands ouverts, doublure rouge garnie de barrettes
    prof = [(0.46, 0.42), (0.43, 0.7), (0.4, 1.0), (0.36, 1.25), (0.3, 1.42), (0.16, 1.5)]
    open_a = math.radians(62)
    c_out = lathe("imper", prof, a0=-math.pi / 2 + open_a, a1=-math.pi / 2 - open_a + 2 * math.pi, seg=24, mat=coat, parent=root, closed=False)
    c_out.data.materials.append(lining)
    sd = c_out.modifiers.new("Epaisseur", "SOLIDIFY")
    sd.thickness = 0.03
    sd.offset = -1.0
    sd.material_offset = 1
    sd.use_even_offset = True
    hull.append(c_out)
    for side in (-1, 1):
        bm = bmesh.new()
        bm_gridbox(bm, (side * 0.17, 0, 0.93), (0.34, 0.03, 1.0), n=(3, 1, 5), mat=0, taper=(0.55, 1.0), pillow=(0.0, 0.03, 0.0))
        for v in bm.verts:
            t = (v.co.z - 0.43) / 1.0
            v.co.y += 0.06 * math.sin(math.pi * min(1.0, abs(v.co.x) / 0.34))
            v.co.x += side * 0.05 * (1 - t) ** 2
        for f in bm.faces:
            f.material_index = 1 if f.normal.y < -0.3 else 0
        flap = mesh_obj("pan", bm, [coat, lining], root)
        smooth(flap)
        hx_ = side * 0.3
        flap.location = (hx_, -0.22, 0.0)
        flap.rotation_euler = (0, 0, side * math.radians(-18))
        hull.append(flap)
        for k in range(3):
            rs = ram_stick("RAM", L=0.15, sink=("jaune", "bleu", "vision")[(k + (side > 0)) % 3], parent=flap)
            rs.location = (side * (0.15 + 0.02 * k), -0.035, 1.12 - k * 0.22)
            rs.rotation_euler = (math.radians(90), 0, math.radians(side * 4 + (k - 1) * 6))
            rs.scale = (1.05, 1.05, 1.05)
    for side in (-1, 1):
        lap = [(side * 0.08, -0.31, 1.45), (side * 0.22, -0.3, 1.32), (side * 0.36, -0.24, 1.18)]
        lp = tube("revers", lap, 0.04, coat, parent=root, smooth_path=True)
        hull.append(lp)
    # tête
    head = kit.sphere(loc=(0, -0.02, 1.73), r=0.255, scale=(1.0, 0.95, 1.02), material=skin, segments=32)
    head.parent = root
    hull.append(head)
    nose = kit.sphere(loc=(0, -0.285, 1.68), r=0.105, scale=(1.0, 0.9, 0.85), material=toon("nez", "#FF9C84", shade="#E0675A", deep="#A8424A", rim=1.0), segments=24)
    nose.parent = root
    hull.append(nose)
    for side in (-1, 1):
        ear = kit.sphere(loc=(side * 0.25, -0.0, 1.7), r=0.065, scale=(0.6, 1.0, 1.2), material=skin, segments=16)
        ear.parent = root
        hull.append(ear)
        mo = kit.sphere(loc=(side * 0.09, -0.275, 1.6), r=0.09, scale=(1.4, 0.7, 0.55), material=hair, segments=20)
        mo.rotation_euler = (0, side * 0.35, 0)
        mo.parent = root
        hull.append(mo)
        gl = kit.cylinder(loc=(side * 0.1, -0.245, 1.77), r=0.078, depth=0.03, rot=(math.pi / 2, 0, 0), material=dark, verts=24)
        gl.parent = root
        hull.append(gl)
    br = kit.cube(loc=(0, -0.26, 1.78), size=(0.07, 0.02, 0.022), material=dark)
    br.parent = root
    grin = shape("sourire", stroke(_arc_pts(0, 1.6, 0.1, 0.05, math.radians(200), math.radians(340), 10), 0.024, taper=0.5), flat("dents", "blanc"), parent=root)
    grin.rotation_euler = (math.radians(90), 0, 0)
    grin.location = (0, -0.25, 0.0)
    cap = kit.sphere(loc=(0, -0.0, 1.85), r=0.262, scale=(1.0, 1.0, 0.6), material=capm, segments=28)
    cap.parent = root
    hull.append(cap)
    brim = kit.cylinder(loc=(0, -0.25, 1.88), r=0.18, depth=0.028, material=capm, verts=24)
    brim.scale = (1.0, 1.1, 1.0)
    brim.rotation_euler = (math.radians(-8), 0, 0)
    brim.parent = root
    hull.append(brim)
    # bras : droit levé (carte graphique), gauche qui écarte le pan du manteau
    armR = tube("bras_d", [(0.3, 0.0, 1.38), (0.5, -0.05, 1.55), (0.56, -0.1, 1.85)], 0.075, coat, parent=root)
    hull.append(armR)
    hR = kit.sphere(loc=(0.56, -0.12, 1.94), r=0.075, material=skin, segments=16)
    hR.parent = root
    hull.append(hR)
    armL = tube("bras_g", [(-0.3, 0.0, 1.38), (-0.55, -0.12, 1.3), (-0.72, -0.4, 1.36)], 0.075, coat, parent=root)
    hull.append(armL)
    hL = kit.sphere(loc=(-0.74, -0.45, 1.36), r=0.075, material=skin, segments=16)
    hL.parent = root
    hull.append(hL)
    g = gpu("CarteBrandie", parent=root)
    g.location = (0.6, -0.16, 2.05)
    g.rotation_euler = (math.radians(70), math.radians(-12), math.radians(8))
    g.scale = (1.5, 1.5, 1.5)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    ink_tree(g, px=px * 0.8)
    for o in root.children_recursive:
        if o.name.startswith("RAM"):
            pass
    return root


def van(name="Camionnette", px=4.0, parent=None, sign="J'ACHÈTE TOUT !", sub="PIÈCES D'OCCASION"):
    """Camionnette trapue, portes arrière ouvertes sur des étagères de butin. Longueur sur X (avant vers -X), roues au sol."""
    root = empty(name, parent=parent)
    body_m = toon("van_carrosserie", "rouge", rim=1.0, hi="#FF8FA8")
    roof_m = toon("van_toit", "blanc", rim=1.0)
    glass_m = toon("van_vitre", "#9FD8FF", shade="#5D9BD8", deep="#3E6FB0", rim=0.0, gloss=1.0)
    dark = toon("noir_mat", "encre", rim=1.0, dots=0.0)
    hub = toon("jante", "acier", rim=1.0, gloss=0.8)
    inside = toon("van_interieur", "#FFE7A8", shade="#E8B860", deep="#B07A3A", rim=0.0, bias=0.35)
    hull = []
    Lv, Wv, Hv = 4.2, 2.0, 2.15
    xb = 0.35 + (Lv - 0.7) / 2
    bm = bmesh.new()
    bm_gridbox(bm, (0.35, 0, 0.45 + (Hv - 0.45) / 2), (Lv - 0.7, Wv, Hv - 0.45), n=(4, 2, 3), mat=0, pillow=(0.0, 0.06, 0.05))
    rear = [f for f in bm.faces if f.normal.x > 0.9 and f.calc_center_median().x > xb - 0.01]
    bmesh.ops.delete(bm, geom=rear, context="FACES")
    bm_gridbox(bm, (-Lv / 2 + 0.45, 0, 0.45 + 0.42), (0.9, Wv * 0.98, 0.84), n=(2, 2, 1), mat=0, pillow=(0.04, 0.04, 0.03))
    body = mesh_obj(name + "_caisse", bm, [body_m], root)
    bevel(body, 0.12, 3, 35)
    smooth(body)
    hull.append(body)
    bm = bmesh.new()
    bm_box(bm, (xb - 1.6, 0, 0.45 + (Hv - 0.45) / 2), (0.04, Wv - 0.16, Hv - 0.55), 0)
    bm_box(bm, (xb - 0.8, -(Wv / 2 - 0.1), 0.45 + (Hv - 0.45) / 2), (1.6, 0.04, Hv - 0.55), 0)
    bm_box(bm, (xb - 0.8, (Wv / 2 - 0.1), 0.45 + (Hv - 0.45) / 2), (1.6, 0.04, Hv - 0.55), 0)
    bm_box(bm, (xb - 0.8, 0, Hv - 0.12), (1.6, Wv - 0.16, 0.04), 0)
    bm_box(bm, (xb - 0.8, 0, 0.5), (1.6, Wv - 0.16, 0.04), 0)
    mesh_obj(name + "_interieur", bm, [inside], root)
    # pare-brise et vitres latérales
    ws = kit.cube(loc=(-Lv / 2 + 0.92, 0, 1.55), size=(0.06, Wv * 0.86, 0.62), rot=(0, math.radians(-18), 0), material=glass_m)
    ws.parent = root
    for side in (-1, 1):
        sw = kit.cube(loc=(-Lv / 2 + 1.25, side * (Wv / 2 + 0.035), 1.55), size=(0.55, 0.04, 0.5), material=glass_m)
        sw.parent = root
        hull.append(sw)
    # bande blanche et enseigne peinte sur le flanc (-Y)
    stripe = kit.cube(loc=(0.4, -(Wv / 2 + 0.045), 0.95), size=(Lv - 0.9, 0.03, 0.16), material=roof_m)
    stripe.parent = root
    t = text_mesh(sign, size=0.36, extrude=0.02, mats=(toon("enseigne", "jaune", rim=0.0, flat=0.85), toon("enseigne_flanc", "encre", rim=0.0)), parent=root)
    t.rotation_euler = (math.radians(90), 0, 0)
    t.location = (0.55, -(Wv / 2 + 0.07), 1.5)
    hull.append(t)
    t2 = text_mesh(sub, size=0.17, extrude=0.01, mats=(toon("enseigne2", "blanc", rim=0.0, flat=0.85), toon("enseigne_flanc", "encre", rim=0.0)), parent=root)
    t2.rotation_euler = (math.radians(90), 0, 0)
    t2.location = (0.55, -(Wv / 2 + 0.065), 1.15)
    # roues
    for x in (-Lv / 2 + 0.75, Lv / 2 - 0.75):
        for side in (-1, 1):
            w = kit.cylinder(loc=(x, side * (Wv / 2 - 0.08), 0.38), r=0.38, depth=0.3, rot=(math.pi / 2, 0, 0), material=dark, verts=32)
            w.parent = root
            hull.append(w)
            hb = kit.cylinder(loc=(x, side * (Wv / 2 + 0.02), 0.38), r=0.19, depth=0.12, rot=(math.pi / 2, 0, 0), material=hub, verts=24)
            hb.parent = root
            hull.append(hb)
    # phares et feux
    for side in (-1, 1):
        hl = kit.cylinder(loc=(-Lv / 2 - 0.02, side * 0.65, 0.95), r=0.13, depth=0.08, rot=(0, math.pi / 2, 0), material=flat("phare", "#FFF3B0", strength=1.6), verts=20)
        hl.parent = root
        hull.append(hl)
    # arrière : intérieur éclairé, étagères, portes ouvertes
    xr = xb
    for k in range(3):
        sh = kit.cube(loc=(0, 0, 0), size=(1.2, Wv - 0.3, 0.05), material=toon("etagere", "bois", rim=0.0))
        sh.parent = root
        sh.location = (xr - 0.75, 0, 0.85 + k * 0.42)
        hull.append(sh)
    for side in (-1, 1):
        d = kit.cube(loc=(0, 0, 0), size=(0.05, Wv / 2 - 0.05, Hv - 0.6), material=body_m, bevel=0.03)
        d.parent = root
        hinge = Vector((xr, side * (Wv / 2), 0.45 + (Hv - 0.45) / 2))
        ang = side * math.radians(168)
        d.location = hinge + Vector((math.sin(abs(ang)) * (Wv / 4) * 1.0 * 0 + (Wv / 4) * math.cos(math.radians(90 - 105)) * 0, 0, 0))
        d.rotation_euler = (0, 0, -ang)
        off = Matrix.Rotation(-ang, 3, "Z") @ Vector((0, -side * (Wv / 4 - 0.02), 0))
        d.location = hinge + off
        hull.append(d)
        wd = kit.cube(loc=(0, 0, 0), size=(0.02, Wv / 2 - 0.35, 0.5), material=glass_m)
        wd.parent = root
        wd.rotation_euler = d.rotation_euler
        wd.location = d.location + Vector((0, 0, 0.35)) + Matrix.Rotation(-ang, 3, "Z") @ Vector((0.035, 0, 0))
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root, dict(L=Lv, W=Wv, H=Hv, xr=xr)


# ================================================================== AIDES DE MODÉLISATION
def lathe2(name, prof, seg=32, mat=None, parent=None, cap_bottom=True, cap_top=True):
    """Révolution fermée autour de Z d'un profil [(r, z)...] (rayons > 0), couvercles plats."""
    bm = bmesh.new()
    rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for k in range(len(rings) - 1):
        A_, B_ = rings[k], rings[k + 1]
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((A_[i], A_[j], B_[j], B_[i]))
    caps = []
    if cap_bottom:
        caps.append(bm.faces.new(list(reversed(rings[0]))))
    if cap_top:
        caps.append(bm.faces.new(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = f not in caps
    return mesh_obj(name, bm, [mat] if mat else [], parent)


def prism(name, pts, depth, mat, parent=None, side_mat=None, z=0.0):
    """Polygone 2D (plan XY) extrudé sur Z et centré : profils de lames, de têtes d'outils, d'éclairs."""
    bm = bmesh.new()
    pts = ccw(pts)
    top = [bm.verts.new((p[0], p[1], z + depth / 2)) for p in pts]
    bot = [bm.verts.new((p[0], p[1], z - depth / 2)) for p in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
        if side_mat is not None:
            f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, [mat] + ([side_mat] if side_mat is not None else []), parent)


def parent_all(objs, root):
    for o in objs:
        if o is not None:
            o.parent = root
    return objs


def badge(text, loc=(0, 0, 0), r=0.12, fill="jaune", txt_c="encre", w=0.02, parent=None, size=None, tilt=0.0, font=None):
    """Pastille ronde encrée avec un chiffre ou un mot court, face +Z."""
    root = empty("Pastille", loc, parent)
    inked_shape("pastille", ellipse(0, 0, r, r, 40), flat("pas_" + str(fill), fill), w=w, parent=root)
    t = text_mesh(text, size=size or r * 1.2, extrude=0.0, mats=(flat("txt_" + str(txt_c), txt_c),), parent=root, font=font)
    t.location = (0, -r * 0.03, 0.004)
    root.rotation_euler = (0, 0, math.radians(tilt))
    no_shadow(root)
    return root


def peg_hook(x, z, y_wall, length=0.09, parent=None, px=3.0):
    """Crochet de panneau perforé : sort du mur vers -Y puis remonte."""
    m = toon("crochet", "acier", rim=1.0, gloss=0.8)
    o = tube("crochet", [(x, y_wall, z), (x, y_wall - length * 0.85, z - 0.004), (x, y_wall - length, z + 0.03)], 0.0075, m, parent=parent, res=3, smooth_path=False)
    ink(o, px=px)
    return o


# ================================================================== OUTILS DES SIX PALIERS
# Repère commun : origine au pied de l'objet, hauteur sur +Z, face avant vers -Y.
def extinguisher(name="Extincteur", px=4.0, parent=None, h=0.62, r=0.115):
    """Extincteur CO2 trapu : bouteille rouge laquée, étiquette, tête noire, levier, flexible et lance en cornet."""
    root = empty(name, parent=parent)
    red = toon("ext_rouge", "rouge", gloss=0.9, hi="#FF9AB0", rim=1.0)
    blk = toon("ext_noir", "encre", rim=1.0, dots=0.0, gloss=0.6)
    steel = toon("ext_acier", "acier", rim=1.0, gloss=1.0, hi="blanc")
    lab = toon("ext_etiquette", "blanc", rim=0.0, flat=0.45)
    yel = toon("ext_jaune", "jaune", rim=1.0)
    hull = []
    prof = [(r * 0.9, 0.0), (r, 0.03), (r, h * 0.72), (r * 0.96, h * 0.79), (r * 0.82, h * 0.85), (r * 0.58, h * 0.895), (r * 0.32, h * 0.915)]
    hull.append(lathe2(name + "_corps", prof, seg=40, mat=red, parent=root))
    base = kit.cylinder(loc=(0, 0, 0.022), r=r * 1.035, depth=0.044, material=blk, verts=40)
    band = kit.cylinder(loc=(0, 0, h * 0.43), r=r * 1.01, depth=h * 0.24, material=lab, verts=40)
    stripe = kit.cylinder(loc=(0, 0, h * 0.43 + h * 0.095), r=r * 1.016, depth=h * 0.025, material=red, verts=40)
    parent_all((base, band, stripe), root)
    hull.append(base)
    t = text_mesh("CO2", size=h * 0.1, extrude=0.0, mats=(flat("ext_txt", "encre"),), parent=root)
    t.location = (0, -r * 1.02, h * 0.405)
    t.rotation_euler = (math.radians(90), 0, 0)
    neck = kit.cylinder(loc=(0, 0, h * 0.935), r=r * 0.3, depth=0.05, material=steel, verts=24)
    valve = kit.cube(loc=(0, 0, h * 0.99), size=(0.08, 0.065, 0.075), material=blk, bevel=0.012)
    lever = kit.cube(loc=(0.065, 0, h * 1.05), size=(0.19, 0.04, 0.024), rot=(0, math.radians(-16), 0), material=steel, bevel=0.008)
    grip = kit.cube(loc=(0.07, 0, h * 0.985), size=(0.18, 0.04, 0.022), rot=(0, math.radians(5), 0), material=steel, bevel=0.008)
    ring = kit.torus(loc=(-0.02, -0.045, h * 1.005), r1=0.022, r2=0.0055, rot=(math.radians(90), 0, 0), material=yel)
    gauge = kit.cylinder(loc=(0.0, -0.036, h * 0.965), r=0.02, depth=0.014, rot=(math.radians(90), 0, 0), material=lab, verts=20)
    parent_all((neck, valve, lever, grip, ring, gauge), root)
    hull += [neck, valve, lever, grip]
    hose = tube(name + "_flexible", [(-0.035, 0.0, h * 0.985), (-0.09, 0.0, h * 0.975), (-r - 0.035, 0.0, h * 0.86), (-r - 0.045, 0.0, h * 0.6), (-r - 0.035, 0.0, h * 0.42)], 0.015, blk, parent=root, res=4)
    horn = kit.cone(loc=(-r - 0.035, 0.0, h * 0.32), r1=0.045, r2=0.017, depth=h * 0.2, material=blk, verts=24)
    horn.parent = root
    hull += [hose, horn]
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root


def fire_axe(name="Hache", px=4.0, parent=None, L=0.92):
    """Hache d'incendie : manche jaune en fibre, poignée noire, tête rouge à lame d'acier et pic."""
    root = empty(name, parent=parent)
    red = toon("hache_rouge", "rouge", gloss=0.7, hi="#FF9AB0", rim=1.0)
    steel = toon("lame_acier", "acier", gloss=1.0, hi="blanc", rim=1.0)
    hdl = toon("manche_jaune", "jaune", rim=1.0, gloss=0.4)
    grip = toon("poignee_noire", "encre", rim=1.0, dots=0.0)
    hull = []
    hull.append(tube(name + "_manche", [(0, 0, 0.03), (0.012, 0, L * 0.35), (-0.004, 0, L * 0.7), (0, 0, L * 0.9)], 0.022, hdl, parent=root, res=4))
    hull.append(tube(name + "_grip", [(0, 0, 0.0), (0.006, 0, L * 0.25)], 0.027, grip, parent=root, res=4, smooth_path=False))
    knob = kit.sphere(loc=(0, 0, 0.0), r=0.034, scale=(1, 1, 0.65), material=grip, segments=16)
    knob.parent = root
    hull.append(knob)
    z0 = L * 0.9
    head = [(0.035, z0 + 0.06), (0.11, z0 + 0.045), (0.25, z0 + 0.012), (0.11, z0 - 0.012), (0.035, z0 - 0.026), (0.035, z0 - 0.06),
            (-0.035, z0 - 0.06), (-0.09, z0 - 0.075), (-0.16, z0 - 0.11), (-0.205, z0 - 0.125), (-0.22, z0 - 0.07), (-0.226, z0),
            (-0.22, z0 + 0.07), (-0.203, z0 + 0.115), (-0.15, z0 + 0.1), (-0.08, z0 + 0.075), (-0.035, z0 + 0.06)]
    hd = prism(name + "_tete", head, 0.042, red, parent=root)
    hd.rotation_euler = (math.radians(90), 0, 0)
    edge = [(-0.175, z0 - 0.11), (-0.205, z0 - 0.125), (-0.22, z0 - 0.07), (-0.226, z0), (-0.22, z0 + 0.07), (-0.203, z0 + 0.115),
            (-0.172, z0 + 0.104), (-0.188, z0 + 0.05), (-0.192, z0), (-0.188, z0 - 0.05)]
    ed = prism(name + "_fil", edge, 0.046, steel, parent=root)
    ed.rotation_euler = (math.radians(90), 0, 0)
    tip = prism(name + "_pic", [(0.16, z0 + 0.03), (0.25, z0 + 0.012), (0.16, z0 - 0.005)], 0.046, steel, parent=root)
    tip.rotation_euler = (math.radians(90), 0, 0)
    hull += [hd, ed, tip]
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root


def sledgehammer(name="Masse", px=4.0, parent=None, L=0.95):
    """Masse : long manche en bois, poignée noire, tête d'acier énorme cerclée de rouge."""
    root = empty(name, parent=parent)
    wood = toon("manche_bois", "bois", rim=1.0)
    grip = toon("poignee_noire", "encre", rim=1.0, dots=0.0)
    iron = toon("masse_fer", "#5E6AA0", shade="#3B4370", deep="#232849", rim=1.0, gloss=0.8, hi="#C9D2F0")
    band_m = toon("masse_bande", "rouge", rim=1.0)
    face_m = toon("masse_face", "acier", rim=1.0, gloss=1.0, hi="blanc")
    hull = []
    hull.append(tube(name + "_manche", [(0, 0, 0.03), (0, 0, L * 0.93)], 0.024, wood, parent=root, res=4, smooth_path=False))
    hull.append(tube(name + "_grip", [(0, 0, 0.0), (0, 0, L * 0.27)], 0.029, grip, parent=root, res=4, smooth_path=False))
    knob = kit.sphere(loc=(0, 0, 0.0), r=0.036, scale=(1, 1, 0.65), material=grip, segments=16)
    knob.parent = root
    hull.append(knob)
    zc = L * 0.95
    bm = bmesh.new()
    bm_gridbox(bm, (0, 0, zc), (0.37, 0.17, 0.17), n=(4, 2, 2), mat=0, pillow=(0.0, 0.014, 0.014))
    head = mesh_obj(name + "_tete", bm, [iron], root)
    bevel(head, 0.02, 3, 30)
    smooth(head)
    hull.append(head)
    band = kit.cube(loc=(0, 0, zc), size=(0.075, 0.184, 0.184), material=band_m, bevel=0.012)
    band.parent = root
    hull.append(band)
    for sx in (-1, 1):
        f = kit.cylinder(loc=(sx * 0.188, 0, zc), r=0.066, depth=0.014, rot=(0, math.pi / 2, 0), material=face_m, verts=28)
        f.parent = root
        hull.append(f)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root


def turned_robot(name="Robot", px=4.0, parent=None, eye="memoire", note="AMI"):
    """Robot de maintenance de RITA, passé dans le camp du joueur : chenilles, corps crème bombé,
    tête ronde à grand œil (orange une fois retourné), pinces, antenne, post-it sur le ventre."""
    root = empty(name, parent=parent)
    shell = toon("robot_coque", "creme", hi="blanc", rim=1.0, gloss=0.4)
    dark = toon("robot_noir", "encre", rim=1.0, dots=0.0)
    steel = toon("robot_acier", "acier", rim=1.0, gloss=0.8)
    red = toon("robot_rouge", "rouge", rim=1.0, gloss=0.5)
    hull = []
    for side in (-1, 1):
        bm = bmesh.new()
        bm_gridbox(bm, (side * 0.17, 0, 0.075), (0.1, 0.38, 0.15), n=(1, 3, 1), mat=0)
        tr = mesh_obj("chenille", bm, [dark], root)
        bevel(tr, 0.06, 4, 30)
        smooth(tr)
        hull.append(tr)
        for yy in (-0.13, 0.0, 0.13):
            w = kit.cylinder(loc=(side * 0.224, yy, 0.075), r=0.042, depth=0.016, rot=(0, math.pi / 2, 0), material=steel, verts=20)
            w.parent = root
    bm = bmesh.new()
    bm_gridbox(bm, (0, 0, 0.3), (0.36, 0.3, 0.26), n=(3, 3, 3), mat=0, pillow=(0.02, 0.025, 0.02))
    body = mesh_obj("corps", bm, [shell], root)
    bevel(body, 0.045, 3, 30)
    smooth(body)
    hull.append(body)
    stripe = kit.cube(loc=(0, 0, 0.2), size=(0.372, 0.312, 0.035), material=pattern_toon("robot_danger", "jaune", "encre", kind="hachures", cell=0.05, rim=0.0), bevel=0.01)
    stripe.parent = root
    hull.append(stripe)
    head = kit.sphere(loc=(0, 0, 0.5), r=0.165, scale=(1.0, 0.88, 0.72), material=shell, segments=32)
    head.parent = root
    hull.append(head)
    neck = kit.cylinder(loc=(0, 0, 0.44), r=0.06, depth=0.05, material=steel, verts=16)
    neck.parent = root
    bez = kit.cylinder(loc=(0, -0.128, 0.5), r=0.092, depth=0.05, rot=(math.radians(90), 0, 0), material=dark, verts=32)
    bez.parent = root
    hull.append(bez)
    ey = empty("Oeil", (0, -0.1545, 0.5), root)
    ey.rotation_euler = (math.radians(90), 0, 0)
    shape("oeil", ellipse(0, 0, 0.07, 0.07, 32), flat("robot_oeil_" + str(eye), eye, strength=1.25), z=0.0, parent=ey)
    shape("pupille", ellipse(0.0, 0.0, 0.03, 0.036, 20), flat("robot_pupille", "encre"), z=0.001, parent=ey)
    shape("brille", ellipse(0.022, 0.026, 0.016, 0.016, 12), flat("blanc", "blanc"), z=0.002, parent=ey)
    ant = tube("antenne", [(0.04, 0.0, 0.6), (0.06, 0.01, 0.7), (0.05, 0.02, 0.77)], 0.008, dark, parent=root)
    ball = kit.sphere(loc=(0.05, 0.02, 0.785), r=0.028, material=red, segments=16)
    ball.parent = root
    hull += [ant, ball]
    for side in (-1, 1):
        arm = tube("bras", [(side * 0.17, -0.02, 0.34), (side * 0.27, -0.06, 0.29), (side * 0.29, -0.15, 0.34)], 0.024, steel, parent=root)
        hull.append(arm)
        for k in (-1, 1):
            c = kit.cube(loc=(side * 0.29 + k * 0.022, -0.2, 0.355), size=(0.02, 0.07, 0.035), rot=(0, 0, math.radians(k * 14 * side)), material=red, bevel=0.006)
            c.parent = root
            hull.append(c)
    if note:
        pi_ = postit(note, (0, 0, 0), size=0.15, parent=root, tilt=-8, curl=0.03, txt_size=0.36)
        pi_.location = (0.02, -0.172, 0.3)
        pi_.rotation_euler = (math.radians(90), math.radians(-8), 0)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root


def emp_grenade(name="GrenadeIEM", px=4.0, parent=None):
    """Grenade IEM : coque bleu nuit, deux anneaux lumineux, éclair jaune, cuillère et goupille."""
    root = empty(name, parent=parent)
    shell = toon("iem_coque", "nuit", rim=1.0, gloss=0.7, hi="#8EA0FF")
    glow = flat("iem_lueur", "#5FE3FF", strength=1.5)
    steel = toon("iem_acier", "acier", rim=1.0, gloss=1.0, hi="blanc")
    yel = toon("iem_levier", "jaune", rim=1.0)
    hull = []
    prof = [(0.058, 0.0), (0.074, 0.014), (0.083, 0.04), (0.083, 0.13), (0.075, 0.156), (0.06, 0.172), (0.036, 0.18)]
    hull.append(lathe2(name + "_coque", prof, seg=36, mat=shell, parent=root))
    for zz in (0.062, 0.112):
        g = kit.cylinder(loc=(0, 0, zz), r=0.0855, depth=0.017, material=glow, verts=36)
        g.parent = root
    cap = kit.cylinder(loc=(0, 0, 0.192), r=0.032, depth=0.03, material=steel, verts=20)
    cap.parent = root
    hull.append(cap)
    lever = tube("cuillere", [(0.01, 0.0, 0.205), (0.05, 0.0, 0.203), (0.08, 0.0, 0.175), (0.092, 0.0, 0.12)], 0.009, yel, parent=root, res=3)
    hull.append(lever)
    ring = kit.torus(loc=(-0.042, 0.0, 0.205), r1=0.024, r2=0.005, rot=(math.radians(90), 0, 0), material=steel)
    ring.parent = root
    bolt = [(-0.012, 0.036), (0.016, 0.036), (0.002, 0.008), (0.02, 0.008), (-0.016, -0.04), (-0.004, -0.006), (-0.022, -0.006)]
    b = prism("eclair", [(x * 1.25, y * 1.25) for x, y in bolt], 0.008, toon("iem_eclair", "jaune", rim=0.0, flat=0.6), parent=root)
    b.location = (0, -0.084, 0.087)
    b.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    ink(b, px=px * 0.6)
    return root


# ================================================================== BRILLANCES ET LAMES ÉJECTÉES
def glint(loc, size=0.03, c="blanc", core="jaune", tilt=0.0, parent=None, w=None):
    """Éclat de brillance de BD : étoile à quatre rayons fins, petite croix en diagonale, cœur jaune."""
    root = empty("Brillance", loc, parent)
    ww = w if w is not None else size * 0.05
    inked_shape("glint", star_pts(4, size, size * 0.11, rot=math.radians(90)), flat("gl_" + str(c), c), w=ww, parent=root, dz=size * 0.01)
    inked_shape("glint2", star_pts(4, size * 0.48, size * 0.08, rot=math.radians(45)), flat("gl_" + str(c), c), w=ww, z=-size * 0.03, parent=root, dz=size * 0.01)
    shape("glint_coeur", ellipse(0, 0, size * 0.09, size * 0.09, 12), flat("gl_" + str(core), core), z=size * 0.01, parent=root)
    face_cam(root, tilt=tilt)
    no_shadow(root)
    return root


def loose_blade(name="LameEjectee", px=4.0, parent=None, scheme="hall", chips=6, seed=3, open_top=True):
    """Lame de serveur sortie de ses rails : boîtier, façade à voyants, carte mère verte à puces dorées sur le dessus.
    Origine au centre du boîtier ; façade vers -Y."""
    rnd = random.Random(seed)
    root = empty(name, parent=parent)
    M = rack_mats(scheme)
    W, Dp, Hh = 0.745, 0.82, 0.19
    body = kit.cube(loc=(0, 0, 0), size=(W, Dp, Hh), material=M["blade"], bevel=0.008)
    body.parent = root
    face = kit.cube(loc=(0, -Dp / 2 - 0.015, 0), size=(W + 0.02, 0.03, Hh + 0.01), material=M["trim"], bevel=0.006)
    face.parent = root
    hull = [body, face]
    for k in range(4):
        l = kit.cylinder(loc=(-W / 2 + 0.08 + k * 0.06, -Dp / 2 - 0.033, 0.03), r=0.019, depth=0.012, rot=(math.radians(90), 0, 0), material=M["led"], verts=12)
        l.parent = root
    slot = kit.cube(loc=(0.14, -Dp / 2 - 0.031, -0.02), size=(W * 0.4, 0.006, 0.04), material=M["dark"])
    slot.parent = root
    if open_top:
        pcb = kit.cube(loc=(0, 0.02, Hh / 2 + 0.004), size=(W - 0.06, Dp - 0.1, 0.008), material=toon("pcb", "pcb", rim=1.0))
        pcb.parent = root
        for i in range(chips):
            c = chip("PuceLame%d" % i, s=0.05)
            c.parent = root
            c.location = (rnd.uniform(-W / 2 + 0.08, W / 2 - 0.08), rnd.uniform(-Dp / 2 + 0.1, Dp / 2 - 0.1), Hh / 2 + 0.008)
            c.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3))
        for i in range(2):
            r = ram_stick("RAMLame%d" % i, sink=("rouge", "jaune")[i])
            r.parent = root
            r.location = (-0.15 + i * 0.12, 0.15, Hh / 2 + 0.03)
            r.rotation_euler = (math.radians(90), 0, math.radians(90))
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    for o in root.children:
        if o.type == "EMPTY":
            ink_tree(o, px=px * 0.8)
    return root


def copper_coil(name="CouronneCuivre", R=0.06, loops=4.0, wire=0.0045, seed=0, parent=None, px=None, ink_w=None):
    """Couronne de fil de cuivre posée à plat (axe Z), spires un peu lâches, deux bouts qui dépassent."""
    rnd = random.Random(seed)
    root = empty(name, parent=parent)
    pts = []
    N = int(loops * 20)
    for i in range(N + 1):
        t = i / N
        a = 2 * math.pi * loops * t + seed
        rr = R * (1 + 0.1 * math.sin(a * 0.5 + seed) + rnd.uniform(-0.04, 0.04))
        pts.append((rr * math.cos(a), rr * math.sin(a), wire * 1.5 + wire * 1.3 * math.sin(a * 0.3 + seed) + 0.006 * t))
    a0 = seed
    a1 = 2 * math.pi * loops + seed
    pts = [(pts[0][0] - 0.04 * math.sin(a0), pts[0][1] + 0.04 * math.cos(a0) * -1, pts[0][2])] + pts
    pts.append((pts[-1][0] + 0.05 * -math.sin(a1), pts[-1][1] + 0.05 * math.cos(a1), pts[-1][2] + 0.01))
    o = tube(name + "_fil", pts, wire, toon("cuivre", "cuivre", gloss=1.0, rim=1.0, hi="#FFD2B0"), parent=root, res=3, smooth_path=True)
    if px is not None or ink_w is not None:
        ink(o, px=px or 2.5, w=ink_w)
    return root


# ================================================================== LA CAMIONNETTE DE MARCO (version du GDD)
def marco_van(name="CamionnetteMarco", px=4.0, parent=None, seed=5):
    """Camionnette blanche fatiguée, vue de flanc : caisse haute bombée, cabine au pare-brise incliné,
    porte latérale coulissée vers l'arrière, intérieur éclairé (panneau perforé à outils, étagères de butin),
    lettrage peint à la main. Longueur sur X (avant vers -X), flanc ouvert vers -Y, roues au sol.
    Renvoie (racine, infos) ; infos donne l'ouverture de la porte en coordonnées locales."""
    rnd = random.Random(seed)
    root = empty(name, parent=parent)
    white = toon("van_blanc", "blanc", hi="#FFFFFF", rim=1.0)
    rust = toon("van_rouille", "bois", rim=0.0)
    dark = toon("noir_mat", "encre", rim=1.0, dots=0.0)
    hubm = toon("jante", "acier", rim=1.0, gloss=0.8)
    glass_m = toon("van_vitre", "#7FC4FF", shade="#4D84D0", deep="#2F4F9A", rim=0.0, gloss=1.0)
    warm = toon("van_interieur", "#FFE7A8", shade="#E8B860", deep="#B07A3A", rim=0.0, bias=0.4)
    hull = []
    # --- caisse : boîte bombée subdivisée, porte latérale découpée dans le flanc -Y
    x0b, x1b = -1.0, 2.45
    z0, z1 = 0.48, 2.3
    nx, nz = 9, 4
    bm = bmesh.new()
    faces = bm_gridbox(bm, ((x0b + x1b) / 2, 0, (z0 + z1) / 2), (x1b - x0b, 2.0, z1 - z0), n=(nx, 2, nz), mat=0, pillow=(0.0, 0.05, 0.05))
    cw = (x1b - x0b) / nx
    ch = (z1 - z0) / nz
    ox0, ox1 = x0b + 1 * cw, x0b + 5 * cw
    oz0, oz1 = z0, z0 + 3 * ch
    kill = []
    for f in faces:
        c = f.calc_center_median()
        if f.normal.y < -0.5 and ox0 < c.x < ox1 and oz0 < c.z < oz1:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    box = mesh_obj(name + "_caisse", bm, [white], root)
    bevel(box, 0.1, 3, 35)
    smooth(box)
    hull.append(box)
    # --- intérieur éclairé (boîte ouverte côté -Y, faces tournées vers l'intérieur)
    bm = bmesh.new()
    ix0, ix1, iy1 = x0b + 0.08, x1b - 0.08, 0.9
    for (c, s) in (((0.5 * (ix0 + ix1), iy1, 1.4), (ix1 - ix0, 0.04, 1.8)), ((0.5 * (ix0 + ix1), 0.0, 0.52), (ix1 - ix0, 1.8, 0.04)),
                   ((0.5 * (ix0 + ix1), 0.0, 2.22), (ix1 - ix0, 1.8, 0.04)), ((ix0, 0.0, 1.4), (0.04, 1.8, 1.8)), ((ix1, 0.0, 1.4), (0.04, 1.8, 1.8))):
        bm_box(bm, c, s, 0)
    mesh_obj(name + "_interieur", bm, [warm], root)
    peg = pattern_toon("van_panneau", "bleu", "#173C9E", kind="trous", cell=0.07, bar=0.17, axis="XZ", rim=0.0)
    pb = kit.cube(loc=((ox0 + ox1) / 2, iy1 - 0.04, 1.3), size=(ox1 - ox0 + 0.6, 0.03, 1.3), material=peg)
    pb.parent = root
    lamp = kit.cube(loc=((ox0 + ox1) / 2, -0.1, 2.17), size=(1.3, 0.12, 0.04), material=flat("van_lampe", "#FFF3B0", strength=1.5))
    lamp.parent = root
    # --- cabine : pare-brise incliné
    bm = bmesh.new()
    cfaces = bm_gridbox(bm, (-1.55, 0, 1.2), (1.2, 1.96, 1.44), n=(3, 2, 3), mat=0, pillow=(0.03, 0.05, 0.04))
    for v in bm.verts:
        if v.co.z > 1.25:
            k = (v.co.z - 1.25) / 0.67
            if v.co.x < -1.3:
                v.co.x += 0.55 * k * (( -1.3 - v.co.x) / 0.85 + 0.35)
    cab = mesh_obj(name + "_cabine", bm, [white], root)
    bevel(cab, 0.12, 3, 35)
    smooth(cab)
    hull.append(cab)
    ws = kit.cube(loc=(-1.86, 0, 1.6), size=(0.05, 1.7, 0.6), rot=(0, math.radians(-38), 0), material=glass_m, bevel=0.03)
    ws.parent = root
    hull.append(ws)
    sw = kit.cube(loc=(-1.45, -1.0, 1.55), size=(0.62, 0.04, 0.48), material=glass_m, bevel=0.03)
    sw.parent = root
    hull.append(sw)
    # contrat RITA scotché au pare-brise
    con = kit.cube(loc=(-1.73, -0.45, 1.5), size=(0.012, 0.22, 0.28), rot=(0, math.radians(-38), 0), material=toon("contrat", "blanc", rim=0.0, flat=0.6))
    con.parent = root
    # --- pare-chocs, phares, poignées, rétroviseur, roues
    for (x, w_) in ((-2.17, 0.16), (2.5, 0.14)):
        b = kit.cube(loc=(x, 0, 0.55), size=(w_, 2.02, 0.22), material=dark, bevel=0.05)
        b.parent = root
        hull.append(b)
    for side in (-1, 1):
        hl = kit.cylinder(loc=(-2.17, side * 0.66, 0.92), r=0.13, depth=0.08, rot=(0, math.pi / 2, 0), material=flat("phare", "#FFF3B0", strength=1.5), verts=24)
        hl.parent = root
        hull.append(hl)
    mirror = kit.cube(loc=(-1.75, -1.12, 1.45), size=(0.1, 0.16, 0.22), material=dark, bevel=0.03)
    mirror.parent = root
    hull.append(mirror)
    for x in (-1.45, 1.75):
        for side in (-1, 1):
            w = kit.cylinder(loc=(x, side * 0.9, 0.38), r=0.38, depth=0.32, rot=(math.pi / 2, 0, 0), material=dark, verts=32)
            w.parent = root
            hull.append(w)
            hb = kit.cylinder(loc=(x, side * 1.06, 0.38), r=0.2, depth=0.06, rot=(math.pi / 2, 0, 0), material=hubm, verts=24)
            hb.parent = root
            hull.append(hb)
        arch = kit.cylinder(loc=(x, -1.0, 0.42), r=0.47, depth=0.05, rot=(math.pi / 2, 0, 0), material=dark, verts=32)
        arch.parent = root
    # rouille et cabossages : quelques taches brunes sur le bas de caisse
    for i in range(5):
        rx = rnd.uniform(-1.9, 2.1)
        if ox0 - 0.1 < rx < ox1 + 0.1:
            continue
        sp = shape("rouille", [(rnd.uniform(0.6, 1.0) * 0.12 * math.cos(a), rnd.uniform(0.6, 1.0) * 0.07 * math.sin(a)) for a in [2 * math.pi * k / 9 for k in range(9)]],
                   rust, parent=root)
        sp.location = (rx, -1.052, rnd.uniform(0.6, 0.75))
        sp.rotation_euler = (math.radians(90), 0, 0)
    # --- porte coulissante repoussée vers l'arrière, à l'extérieur du flanc
    door = kit.cube(loc=(ox1 + (ox0 - ox1) * 0.0 + 0.0, 0, 0), size=(ox1 - ox0, 0.06, oz1 - oz0 - 0.08), material=white, bevel=0.03)
    door.parent = root
    door.location = (x1b - (ox1 - ox0) / 2 - 0.02, -1.11, (oz0 + oz1) / 2 + 0.04)
    hull.append(door)
    rail = kit.cube(loc=((x0b + x1b) / 2 + 0.4, -1.06, oz1 + 0.06), size=(x1b - x0b - 0.6, 0.05, 0.05), material=dark)
    rail.parent = root
    # --- galerie de toit et bric-à-brac
    for yy in (-0.8, 0.8):
        r_ = kit.cube(loc=(0.72, yy, z1 + 0.16), size=(3.2, 0.05, 0.05), material=dark)
        r_.parent = root
        hull.append(r_)
        for xx in (-0.8, 0.6, 2.0):
            p_ = kit.cube(loc=(xx, yy, z1 + 0.08), size=(0.05, 0.05, 0.16), material=dark)
            p_.parent = root
    crt = kit.cube(loc=(0.1, 0.1, z1 + 0.45), size=(0.55, 0.5, 0.48), rot=(0, 0, math.radians(12)), material=toon("crt", "#E8DCC0", shade="#B8A890", deep="#7F7468", rim=1.0), bevel=0.05)
    crt.parent = root
    hull.append(crt)
    scr = kit.cube(loc=(0.1 - 0.06, -0.15, z1 + 0.47), size=(0.38, 0.02, 0.3), rot=(0, 0, math.radians(12)), material=toon("crt_ecran", "#2F5B5E", shade="#1E3E44", deep="#122A30", rim=0.0, gloss=1.0))
    scr.parent = root
    box2 = kit.cube(loc=(1.0, -0.15, z1 + 0.36), size=(0.6, 0.5, 0.36), rot=(0, 0, math.radians(-8)), material=toon("carton", "bois", rim=1.0), bevel=0.02)
    box2.parent = root
    hull.append(box2)
    coil = kit.torus(loc=(1.75, 0.2, z1 + 0.3), r1=0.32, r2=0.07, material=toon("cable_rouge", "rouge", rim=1.0))
    coil.parent = root
    hull.append(coil)
    # --- lettrage peint à la main
    red_paint = toon("peinture_rouge", "rouge", rim=0.0, flat=0.85, dots=0.0)
    blue_paint = toon("peinture_bleue", "bleu", rim=0.0, flat=0.85, dots=0.0)
    texts = [("MARCO OCCASIONS", 0.31, red_paint, ((x0b + x1b) / 2 - 0.05, oz1 + 0.23), -1.5, -1.06),
             ("ACHAT TOUT\nMATÉRIEL", 0.16, blue_paint, (door.location.x, door.location.z + 0.3), 2.0, -1.15),
             ("PAIEMENT\nCOMPTANT !", 0.14, red_paint, (door.location.x + 0.05, door.location.z - 0.24), -2.5, -1.15)]
    for (tx, sz, m_, (xx, zz), rr, yface) in texts:
        t = text_mesh(tx, size=sz, extrude=0.0, mats=(m_,), parent=root)
        t.rotation_euler = (math.radians(90), math.radians(rr), 0)
        t.location = (xx, yface, zz)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root, dict(ox0=ox0, ox1=ox1, oz0=oz0, oz1=oz1, iy1=iy1, z1=z1)


# ================================================================== QUARTIERS DU CERVEAU DE RITA
def ribbon(name, pts, w, mat, parent=None, twist=0.0, up=(0, 0, 1), thick=0.004):
    """Ruban plat (bande magnétique arrachée) le long d'une polyligne 3D, avec torsion et une petite épaisseur."""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]
    n = len(P)
    L_, R_ = [], []
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        side = t.cross(Vector(up))
        if side.length < 1e-4:
            side = t.cross(Vector((1, 0, 0)))
        side.normalize()
        side = Matrix.Rotation(twist * i / max(1, n - 1), 3, t) @ side
        L_.append(bm.verts.new(P[i] + side * w / 2))
        R_.append(bm.verts.new(P[i] - side * w / 2))
    for i in range(n - 1):
        bm.faces.new((L_[i], L_[i + 1], R_[i + 1], R_[i]))
    o = mesh_obj(name, bm, [mat], parent)
    smooth(o)
    sd = o.modifiers.new("Epaisseur", "SOLIDIFY")
    sd.thickness = thick
    sd.offset = 0.0
    return o


def tape_wall(name="Bandotheque", w=3.0, h=4.6, cw=0.14, chh=0.085, parent=None, seed=0, missing=0.07, px=2.0):
    """Mur de cartouches de bandes : casiers serrés, étiquettes ambre et blanches, tablettes d'acier. Face vers -Y."""
    rnd = random.Random(seed)
    mats = [toon("cartouche", "#3A4485", shade="#262D66", deep="#151936", rim=1.0),
            toon("etiq_ambre", "memoire", rim=0.0, flat=0.35), toon("etiq_blanche", "blanc", rim=0.0, flat=0.35),
            toon("tablette_acier", "acier", rim=1.0, gloss=0.6)]
    bm = bmesh.new()
    nx, nz = int(w / cw), int(h / chh)
    for i in range(nx):
        for k in range(nz):
            x = -w / 2 + cw * (i + 0.5)
            z = chh * (k + 0.5)
            if k % 8 == 0:
                bm_box(bm, (x, 0.02, z - chh * 0.5), (cw, 0.2, 0.02), 3)
            if rnd.random() < missing:
                continue
            dy = rnd.uniform(-0.01, 0.03)
            bm_box(bm, (x, dy, z), (cw * 0.84, 0.14, chh * 0.76), 0)
            bm_box(bm, (x - cw * 0.12, dy - 0.072, z), (cw * 0.46, 0.004, chh * 0.46), 1 if rnd.random() < 0.62 else 2)
    for x in (-w / 2, w / 2):
        bm_box(bm, (x, 0.02, h / 2), (0.05, 0.22, h), 3)
    o = mesh_obj(name, bm, mats, parent)
    ink(o, px=px)
    return o


def robot_arm(name="BrasRobot", parent=None, px=3.5, hold=True):
    """Bras robot de bandothèque : chariot sur rail, épaule, bras et avant-bras jaunes, pince qui tient une cartouche.
    Origine au chariot ; le bras part vers -Y et vers le bas."""
    root = empty(name, parent=parent)
    yel = toon("bras_jaune", "jaune", rim=1.0, gloss=0.4)
    dark = toon("bras_noir", "encre", rim=1.0, dots=0.0)
    steel = toon("bras_acier", "acier", rim=1.0, gloss=0.8)
    hull = []
    car = kit.cube(loc=(0, 0, 0), size=(0.42, 0.3, 0.3), material=yel, bevel=0.04)
    car.parent = root
    hull.append(car)
    sh = kit.sphere(loc=(0, -0.2, -0.1), r=0.13, material=dark, segments=20)
    sh.parent = root
    hull.append(sh)
    a1 = tube("bras", [(0, -0.2, -0.1), (0.05, -0.45, -0.45), (0.08, -0.62, -0.78)], 0.075, yel, parent=root, res=4)
    hull.append(a1)
    el = kit.sphere(loc=(0.08, -0.62, -0.78), r=0.1, material=dark, segments=20)
    el.parent = root
    hull.append(el)
    a2 = tube("avant_bras", [(0.08, -0.62, -0.78), (0.0, -0.85, -0.9), (-0.12, -1.05, -0.95)], 0.06, yel, parent=root, res=4)
    hull.append(a2)
    wr = kit.cylinder(loc=(-0.14, -1.08, -0.95), r=0.07, depth=0.08, rot=(math.radians(90), 0, math.radians(25)), material=steel, verts=16)
    wr.parent = root
    hull.append(wr)
    for k in (-1, 1):
        f = kit.cube(loc=(-0.16 + k * 0.07, -1.18, -0.95), size=(0.03, 0.14, 0.08), rot=(0, 0, math.radians(25)), material=steel, bevel=0.008)
        f.parent = root
        hull.append(f)
    if hold:
        c = kit.cube(loc=(-0.17, -1.22, -0.95), size=(0.13, 0.16, 0.075), rot=(0, 0, math.radians(25)), material=toon("cartouche", "#3A4485", shade="#262D66", deep="#151936", rim=1.0), bevel=0.006)
        c.parent = root
        hull.append(c)
        lab = kit.cube(loc=(-0.2, -1.3, -0.95), size=(0.06, 0.004, 0.04), rot=(0, 0, math.radians(25)), material=toon("etiq_ambre", "memoire", rim=0.0, flat=0.35))
        lab.parent = root
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root


def frost_pipe(name, pts, r, parent=None, px=3.5, seed=0, icicles=6, frost=True):
    """Gros tuyau de refroidissement givré : tube bleu glacier, croûte de givre blanche dessus, stalactites dessous."""
    rnd = random.Random(seed)
    pm = toon("tuyau_froid", "froid", hi="blanc", rim=1.0, gloss=0.7)
    fm = toon("givre", "blanc", shade="#CFEFFF", deep="#8FC9F0", rim=1.0, dots=0.6)
    out = []
    p = tube(name, pts, r, pm, parent=parent, res=8, smooth_path=len(pts) > 2)
    out.append(p)
    if frost:
        fp = [(x, y, z + r * 0.42) for (x, y, z) in pts]
        f = tube(name + "_givre", fp, r * 0.7, fm, parent=parent, res=6, smooth_path=len(pts) > 2)
        out.append(f)
    P = [Vector(q) for q in pts]
    for i in range(icicles):
        seg_ = rnd.randrange(len(P) - 1)
        t = rnd.uniform(0.1, 0.9)
        q = P[seg_].lerp(P[seg_ + 1], t)
        d = P[seg_ + 1] - P[seg_]
        if abs(d.normalized().z) > 0.7:
            continue
        L_ = rnd.uniform(0.12, 0.35) * r * 3
        c = kit.cone(loc=(q.x, q.y, q.z - r * 0.85 - L_ / 2), r1=0.0, r2=rnd.uniform(0.035, 0.06) * r * 4, depth=L_, material=fm, verts=8)
        if parent is not None:
            c.parent = parent
        out.append(c)
    bpy.context.view_layer.update()
    for o in out:
        ink(o, px=px)
    return out


def valve_wheel(loc, r=0.25, parent=None, px=3.5, rot=(math.radians(90), 0, 0)):
    root = empty("Vanne", loc, parent)
    m = toon("vanne_rouge", "rouge", rim=1.0, gloss=0.5)
    t = kit.torus(loc=(0, 0, 0), r1=r, r2=r * 0.12, material=m)
    t.parent = root
    hub = kit.cylinder(loc=(0, 0, 0), r=r * 0.22, depth=r * 0.3, material=m, verts=16)
    hub.parent = root
    hull = [t, hub]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        sp = tube("rayon", [(0, 0, 0), (r * math.cos(a), r * math.sin(a), 0)], r * 0.07, m, parent=root, smooth_path=False)
        hull.append(sp)
    root.rotation_euler = rot
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root


def transformer(name="Transfo", parent=None, px=4.0, seed=0):
    """Transformateur à arcs : cuve violette bombée, ailettes de refroidissement, trois isolateurs en disques
    empilés, boules de contact, panneau de danger. Origine au sol, face vers -Y. Renvoie (racine, points de contact)."""
    root = empty(name, parent=parent)
    body_m = toon("transfo", "energie", hi="#C9A6FF", rim=1.0, gloss=0.4)
    fin_m = toon("ailette", "#4E2A8E", shade="#3A1D6E", deep="#24124A", rim=1.0)
    ins_m = toon("isolateur", "creme", hi="blanc", rim=1.0, gloss=0.8)
    ball_m = toon("contact", "acier", rim=1.0, gloss=1.0, hi="blanc")
    hull = []
    bm = bmesh.new()
    bm_gridbox(bm, (0, 0, 0.9), (1.3, 0.95, 1.6), n=(3, 3, 4), mat=0, pillow=(0.04, 0.04, 0.03))
    body = mesh_obj(name + "_cuve", bm, [body_m], root)
    bevel(body, 0.05, 3, 30)
    smooth(body)
    hull.append(body)
    lid = kit.cube(loc=(0, 0, 1.74), size=(1.4, 1.05, 0.1), material=fin_m, bevel=0.03)
    lid.parent = root
    hull.append(lid)
    for side in (-1, 1):
        for k in range(6):
            f = kit.cube(loc=(side * 0.76, -0.38 + k * 0.152, 0.9), size=(0.22, 0.04, 1.3), material=fin_m, bevel=0.01)
            f.parent = root
            hull.append(f)
    tops = []
    for k, x in enumerate((-0.42, 0.0, 0.42)):
        z = 1.79
        for j in range(5):
            d = kit.cylinder(loc=(x, 0, z + 0.06), r=0.15 if j % 2 == 0 else 0.1, depth=0.1, material=ins_m, verts=20)
            d.parent = root
            hull.append(d)
            z += 0.11
        b = kit.sphere(loc=(x, 0, z + 0.08), r=0.09, material=ball_m, segments=16)
        b.parent = root
        hull.append(b)
        tops.append(Vector((x, 0, z + 0.08)))
    sign = empty("Danger", (0.0, -0.5, 1.0), root)
    sign.rotation_euler = (math.radians(90), 0, 0)
    inked_shape("tri", [(-0.22, -0.17), (0.22, -0.17), (0.0, 0.22)], flat("danger_jaune", "jaune"), w=0.025, parent=sign)
    bolt = [(-0.02, 0.13), (0.05, 0.13), (0.0, 0.01), (0.05, 0.01), (-0.04, -0.13), (-0.01, -0.03), (-0.06, -0.03)]
    shape("eclair", bolt, flat("encre_encre", "encre"), z=0.003, parent=sign)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root, tops


def arc_bolt(p0, p1, w=0.05, seed=0, jag=9, amp=0.12, c="blanc", glow="jaune", glow_w=2.6, parent=None):
    """Arc électrique de BD entre deux points : zigzag blanc encré sur un halo jaune, face à la caméra."""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    C, X, Y, Z = cam_axes()
    d = p1 - p0
    L_ = d.length
    M = frame_matrix(p0, d, (C - (p0 + p1) / 2))
    root = empty("Arc", (0, 0, 0), parent)
    root.matrix_world = M
    pts = [(0.0, 0.0)]
    for i in range(1, jag):
        pts.append((L_ * i / jag, rnd.uniform(-amp, amp) * (1.0 - abs(2.0 * i / jag - 1.0) * 0.4)))
    pts.append((L_, 0.0))
    shape("arc_halo", stroke(pts, w * glow_w, taper=0.2), flat("arc_" + str(glow), glow, strength=1.4), z=-0.002, parent=root)
    inked_shape("arc", stroke(pts, w, taper=0.3), flat("arc_" + str(c), c, strength=1.6), w=w * 0.25, parent=root, dz=0.001)
    no_shadow(root)
    return root


def switchboard(name="Standard", w=2.6, h=3.4, cols=9, rows=11, parent=None, seed=0, px=3.5, cords=9):
    """Standard téléphonique à fiches : grand panneau rouge sombre, jacks à bague de laiton, voyants,
    tablette d'opératrice, cordons en boucles. Face vers -Y, origine au sol au centre."""
    rnd = random.Random(seed)
    root = empty(name, parent=parent)
    wood = toon("standard_bois", "#B02550", shade="#7A1840", deep="#4A0E2A", rim=1.0)
    trim = toon("standard_cadre", "#6E1840", shade="#4A0E2A", deep="#2A0618", rim=1.0)
    brass = toon("laiton", "or", gloss=1.0, rim=1.0, hi="#FFF3B0")
    hole = toon("trou", "encre", rim=0.0, dots=0.0)
    hull = []
    panel = kit.cube(loc=(0, 0, h / 2 + 0.6), size=(w, 0.24, h), material=wood, bevel=0.03)
    panel.parent = root
    hull.append(panel)
    for x in (-w / 2, w / 2):
        p = kit.cube(loc=(x, -0.02, h / 2 + 0.6), size=(0.12, 0.3, h + 0.1), material=trim, bevel=0.02)
        p.parent = root
        hull.append(p)
    top = kit.cube(loc=(0, -0.02, h + 0.65), size=(w + 0.2, 0.32, 0.12), material=trim, bevel=0.02)
    top.parent = root
    hull.append(top)
    desk = kit.cube(loc=(0, -0.42, 0.62), size=(w + 0.1, 0.65, 0.08), material=trim, bevel=0.02)
    desk.parent = root
    hull.append(desk)
    front = kit.cube(loc=(0, -0.72, 0.3), size=(w + 0.1, 0.06, 0.6), material=wood, bevel=0.02)
    front.parent = root
    hull.append(front)
    bmj = bmesh.new()
    bml = bmesh.new()
    jacks = []
    x0 = -w / 2 + 0.22
    dx = (w - 0.44) / (cols - 1)
    z0, z1 = 0.95, h + 0.4
    dz = (z1 - z0) / (rows - 1)
    for i in range(cols):
        for k in range(rows):
            x, z = x0 + i * dx, z0 + k * dz
            bm_cyl(bmj, (x, -0.125, z), 0.045, 0.02, axis="Y", seg=14, mat=0)
            bm_cyl(bmj, (x, -0.135, z), 0.026, 0.01, axis="Y", seg=12, mat=1)
            bm_cyl(bml, (x, -0.128, z + dz * 0.42), 0.022, 0.02, axis="Y", seg=10, mat=0)
            jacks.append(Vector((x, -0.14, z)))
    jo = mesh_obj(name + "_jacks", bmj, [brass, hole], root)
    lo = mesh_obj(name + "_voyants", bml, [led_mat("voix_led", ("rouge", "jaune", "rouge", "blanc"), off="#4A0E2A", on_ratio=0.55, strength=2.0)], root)
    hull.append(jo)
    cm = [toon("cordon_jaune", "jaune", rim=1.0), toon("cordon_noir", "encre", rim=1.0, dots=0.0), toon("cordon_blanc", "blanc", rim=1.0), toon("cordon_rouge", "rouge", rim=1.0)]
    for c_ in range(cords):
        a = jacks[rnd.randrange(len(jacks))]
        b = Vector((rnd.uniform(-w / 2 + 0.3, w / 2 - 0.3), -0.55, 0.68))
        mid = (a + b) / 2 + Vector((rnd.uniform(-0.2, 0.2), -0.35 - rnd.uniform(0, 0.25), -rnd.uniform(0.2, 0.6)))
        cd = tube("cordon", [tuple(a), tuple(a + Vector((0, -0.12, -0.02))), tuple(mid), tuple(b + Vector((0, 0, 0.12))), tuple(b)], 0.018, cm[c_ % 4], parent=root, res=4)
        hull.append(cd)
        for pp, dr in ((a, Vector((0, -1, 0))), (b, Vector((0, 0, 1)))):
            plug = kit.cylinder(loc=tuple(pp + dr * 0.04), r=0.03, depth=0.09, material=brass, verts=12)
            plug.rotation_euler = (math.radians(90), 0, 0) if dr.y else (0, 0, 0)
            plug.parent = root
            hull.append(plug)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root, jacks


def handset(name="Combine", parent=None, px=4.0, c="rouge", cord_to=None):
    """Combiné de téléphone ancien : poignée cintrée, deux pavillons, cordon en tire-bouchon."""
    root = empty(name, parent=parent)
    m = toon("combine_" + str(c), c, rim=1.0, gloss=0.8, hi="#FF9AB0")
    hull = []
    hd = tube("poignee", [(-0.16, 0, 0.03), (-0.08, 0, 0.06), (0.08, 0, 0.06), (0.16, 0, 0.03)], 0.034, m, parent=root, res=4)
    hull.append(hd)
    for sx in (-1, 1):
        cup = kit.cylinder(loc=(sx * 0.18, 0, -0.01), r=0.065, depth=0.07, material=m, verts=20)
        cup.parent = root
        hull.append(cup)
    if cord_to is not None:
        p0 = Vector((-0.18, 0, -0.05))
        p1 = Vector(cord_to)
        pts = []
        N = 60
        for i in range(N + 1):
            t = i / N
            q = p0.lerp(p1, t) + Vector((0, 0, -0.25 * math.sin(math.pi * t)))
            a = t * 2 * math.pi * 14
            pts.append(tuple(q + Vector((0.025 * math.cos(a), 0.025 * math.sin(a), 0.0))))
        cord = tube("cordon_spirale", pts, 0.008, m, parent=root, res=3)
        hull.append(cord)
    bpy.context.view_layer.update()
    for o in hull:
        ink(o, px=px)
    return root
