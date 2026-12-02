# FORCE QUIT - direction artistique B « Beige 1998 »
# Module commun aux huit planches : palette, materiaux, lumiere, post-traitement, et les elements
# modelises par script (baie de tours beiges, ecran cathodique, clavier AZERTY, visage de RITA,
# butin, outils, revendeur...). Chaque scene fait :
#   sys.path.insert(0, os.path.join(os.environ.get("FQ_KIT_DIR", ...), "moodboard", "B_beige-1998"))
#   import style as S
import os
import sys
import math
import random
import time
import resource
import shutil
import subprocess
import tempfile

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, Quaternion, Euler  # noqa: E402,F401
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

A = kit.arg
T0 = time.time()
HERE = os.path.join(KIT, "moodboard", "B_beige-1998")
OUT_DIR = os.path.normpath(os.path.join(KIT, "..", "..", "ArtDirection", "moodboard", "B_beige-1998"))
CACHE = os.path.join(tempfile.gettempdir(), "fq_beige1998_cache")
os.makedirs(CACHE, exist_ok=True)
FREDOKA = os.path.join(KIT, "fonts", "Fredoka-Bold.woff2")
INTER = kit.INTER
MONO = os.path.join(kit.FONTS, "DejaVuSansMono.woff2")

# ------------------------------------------------------------------ palette (hex sRGB)
HEX = dict(
    beige="#D8CFB8",        # plastique beige
    beige_shade="#A89F88",  # beige ombre (cadres, touches de fonction)
    beige_light="#E8E1CC",  # touches, boutons
    beige_dark="#6F675A",   # entrailles, joints
    carpet="#5C6B7A",       # moquette gris-bleu
    phosphor="#7CFF6B",     # vert phosphore (RITA, ecrans)
    red="#D7263D",          # rouge pizzeria (accent)
    cloth="#F4F1EA",        # blanc nappe
    postit="#FFE066",       # jaune post-it
    neon="#F4F7E8",         # lumiere de neon de bureau
    ink="#2A2723",          # encre, legendes, contours
    haze="#E4DCC6",         # brume du hall
    vision="#7CFF6B",       # quartier Vision : phosphore vert
    memoire="#FFB000",      # quartier Memoire : ecran ambre
    froid="#8FD8FF",        # quartier Refroidissement : bleu fontaine a eau
    energie="#B07CFF",      # quartier Energie : violet boule plasma
    voix="#FF3B4E",         # quartier Voix : voyant de repondeur
    gold="#F2B33D",
    copper="#C8743A",
    pcb="#2E7D4F",
)


def lin(h):
    if not isinstance(h, str):
        return tuple(h[:3])
    h = HEX.get(h, h).lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


C = {k: lin(v) for k, v in HEX.items()}


def mixc3(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def scale3(a, k):
    return tuple(min(1.0, x * k) for x in a)


# ------------------------------------------------------------------ cible de creation (scene principale ou pre-rendu)
_TARGET = []


def link(ob):
    coll = _TARGET[-1] if _TARGET else bpy.context.scene.collection
    coll.objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), scale=1.0):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale, scale, scale)
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ noeuds de shader
class G:
    """Petit constructeur de noeuds de shader."""

    def __init__(self, m, clear=True):
        self.nt = m.node_tree
        if clear:
            self.nt.nodes.clear()

    def node(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.nt.links.new(a, b)

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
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
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs[0]

    def v(self, op, a, b=None, c=None):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs["Value"] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else n.outputs["Vector"]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def comb(self, x, y, z=0.0):
        n = self.node("ShaderNodeCombineXYZ")
        self.put(n.inputs[0], x)
        self.put(n.inputs[1], y)
        self.put(n.inputs[2], z)
        return n.outputs[0]

    def wn(self, v):
        n = self.node("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        self.put(n.inputs["Vector"], v)
        return n.outputs["Value"]

    def noise(self, v, scale=1.0, detail=2.0, rough=0.5, distortion=0.0):
        n = self.node("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = distortion
        return n.outputs["Fac"]

    def mixc(self, f, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA")
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, f, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        self.put(n.inputs[0], f)
        self.put(n.inputs[2], a)
        self.put(n.inputs[3], b)
        return n.outputs[0]

    def smooth(self, v, a, b, lo=0.0, hi=1.0):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", clamp=True)
        self.put(n.inputs["Value"], v)
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = lo
        n.inputs["To Max"].default_value = hi
        return n.outputs["Result"]

    def out(self):
        return self.node("ShaderNodeOutputMaterial")

    def bsdf(self, out=None):
        b = self.node("ShaderNodeBsdfPrincipled")
        if out is not None:
            self.link(b.outputs[0], out.inputs["Surface"])
        return b

    def pos(self):
        return self.node("ShaderNodeNewGeometry").outputs["Position"]

    def obj(self):
        return self.node("ShaderNodeTexCoord").outputs["Object"]

    def uv(self):
        return self.node("ShaderNodeTexCoord").outputs["UV"]

    def bump(self, h, strength=0.2, dist=0.001, normal=None):
        n = self.node("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = dist
        self.put(n.inputs["Height"], h)
        if normal is not None:
            self.put(n.inputs["Normal"], normal)
        return n.outputs["Normal"]


def new_mat(name):
    m = bpy.data.materials.new(name)
    return m


# ------------------------------------------------------------------ materiaux
def plastic(name, hexc="beige", rough=0.55, yellow=0.55, grime=0.55, grain=1.0, scratch=0.35, coat=0.0, spec=0.5):
    """Plastique ABS mat des annees 90 : jaunissement par plaques, crasse dans les creux (AO),
    grain fin, rayures legeres. Coordonnees monde : chaque copie jaunit differemment."""
    base = C.get(hexc, None) or lin(hexc)
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    yel = (base[0] * 0.98, base[1] * 0.86, base[2] * 0.58)
    n1 = g.noise(p, scale=0.75, detail=3.0, rough=0.55)
    f = g.m("MULTIPLY", g.smooth(n1, 0.40, 0.70), yellow)
    col = g.mixc(f, base, yel)
    # grain : petites taches de teinte
    n2 = g.noise(p, scale=140.0, detail=1.0)
    col = g.mixc(g.m("MULTIPLY", g.smooth(n2, 0.35, 0.75), 0.10 * grain), col, scale3(base, 0.82))
    if grime > 0:
        ao = g.node("ShaderNodeAmbientOcclusion", samples=8)
        ao.inputs["Distance"].default_value = 0.06
        dirt = g.m("MULTIPLY", g.m("SUBTRACT", 1.0, ao.outputs["AO"]), grime)
        col = g.mixc(dirt, col, (base[0] * 0.45, base[1] * 0.40, base[2] * 0.32))
    rgh = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", n2, 0.5), 0.12), rough)
    if scratch > 0:
        wv = g.node("ShaderNodeTexWave", wave_type="BANDS")
        g.put(wv.inputs["Vector"], p)
        wv.inputs["Scale"].default_value = 9.0
        wv.inputs["Distortion"].default_value = 14.0
        wv.inputs["Detail"].default_value = 4.0
        sc_ = g.m("POWER", wv.outputs["Fac"], 40.0)
        mask = g.smooth(g.noise(p, scale=2.2, detail=2.0), 0.55, 0.7)
        s = g.m("MULTIPLY", g.m("MULTIPLY", sc_, mask), scratch)
        col = g.mixc(g.m("MULTIPLY", s, 0.6), col, scale3(base, 1.12))
        rgh = g.m("ADD", rgh, g.m("MULTIPLY", s, 0.2))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Roughness"], rgh)
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
    if grain:
        g.link(g.bump(g.noise(p, scale=420.0, detail=1.0), strength=0.06 * grain, dist=0.0004), b.inputs["Normal"])
    return m


def flat(name, hexc, rough=0.5, metal=0.0, spec=0.5, coat=0.0, emission=None, strength=0.0):
    col = C.get(hexc, None) if isinstance(hexc, str) else None
    col = col or lin(hexc)
    m = kit.mat(name, col, rough, metal=metal, coat=coat,
                emission=(lin(emission) if isinstance(emission, str) else emission), strength=strength)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = spec
    return m


def emit(name, hexc, strength=1.0, blended=False):
    col = lin(hexc) if isinstance(hexc, str) else tuple(hexc)
    m = new_mat(name)
    g = G(m)
    out = g.out()
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], col)
    e.inputs["Strength"].default_value = strength
    if blended:
        tr = g.node("ShaderNodeBsdfTransparent")
        ad = g.node("ShaderNodeAddShader")
        g.link(tr.outputs[0], ad.inputs[0])
        g.link(e.outputs[0], ad.inputs[1])
        g.link(ad.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
    else:
        g.link(e.outputs[0], out.inputs["Surface"])
    return m


def led_rand(name, hexc, strength=8.0, p_on=0.6, seed=0.0, cell=37.0):
    """Voyant : allume ou eteint selon un hachage de sa position monde (chaque copie differe)."""
    col = lin(hexc)
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    q = g.v("FLOOR", g.v("MULTIPLY", g.pos(), (cell, cell, cell)))
    h = g.wn(g.v("ADD", q, (seed, seed * 1.7, seed * 2.3)))
    on = g.m("LESS_THAN", h, p_on)
    fl = g.m("ADD", g.m("MULTIPLY", g.wn(g.v("ADD", q, (5.1, 2.2, 7.7))), 0.6), 0.4)
    g.put(b.inputs["Base Color"], scale3(col, 0.25))
    b.inputs["Roughness"].default_value = 0.25
    g.put(b.inputs["Emission Color"], col)
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", on, fl), strength))
    return m


def carpet(name="Moquette", hexc="carpet", tile=0.5):
    """Dalles de moquette 50 cm : variation par dalle, sens du velours en damier, mouchetis, joints, taches de cafe."""
    base = C[hexc]
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    x, y, z = g.sep(p)
    tx = g.m("FLOOR", g.m("DIVIDE", x, tile))
    ty = g.m("FLOOR", g.m("DIVIDE", y, tile))
    r = g.wn(g.comb(tx, ty, 3.3))
    chk = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", g.m("ADD", tx, ty), 2.0)), 0.25)
    k = g.m("ADD", g.m("ADD", 0.93, g.m("MULTIPLY", r, 0.1)), g.m("MULTIPLY", chk, 0.06))
    col = g.mixc(0.0, base, base)
    fleck = g.noise(p, scale=260.0, detail=2.0)
    col = g.mixc(g.smooth(fleck, 0.58, 0.68), base, lin("#3C4856"))
    col = g.mixc(g.m("MULTIPLY", g.smooth(fleck, 0.30, 0.22), 0.8), col, lin("#8995A1"))
    cm = g.node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    cm.inputs[0].default_value = 1.0
    g.put(cm.inputs[6], col)
    g.put(cm.inputs[7], g.comb(k, k, k))
    col = cm.outputs[2]
    lx = g.m("FRACT", g.m("DIVIDE", x, tile))
    ly = g.m("FRACT", g.m("DIVIDE", y, tile))
    seam = g.m("MAXIMUM", g.m("MAXIMUM", g.m("LESS_THAN", lx, 0.008), g.m("GREATER_THAN", lx, 0.992)),
               g.m("MAXIMUM", g.m("LESS_THAN", ly, 0.008), g.m("GREATER_THAN", ly, 0.992)))
    col = g.mixc(g.m("MULTIPLY", seam, 0.5), col, lin("#2C343D"))
    stain = g.smooth(g.noise(p, scale=0.55, detail=3.0), 0.70, 0.74)
    col = g.mixc(g.m("MULTIPLY", stain, 0.35), col, lin("#4A3F34"))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.97
    b.inputs["Specular IOR Level"].default_value = 0.12
    g.link(g.bump(g.noise(p, scale=700.0, detail=1.0), strength=0.25, dist=0.0015), b.inputs["Normal"])
    return m


def ceiling_tiles(name="FauxPlafond", tile=0.6):
    """Faux plafond : dalles minerales piquees, ossature en T, taches d'eau, quelques dalles manquantes."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    x, y, z = g.sep(p)
    tx = g.m("FLOOR", g.m("DIVIDE", x, tile))
    ty = g.m("FLOOR", g.m("DIVIDE", y, tile * 2))
    lx = g.m("FRACT", g.m("DIVIDE", x, tile))
    ly = g.m("FRACT", g.m("DIVIDE", y, tile * 2))
    bar = g.m("MAXIMUM", g.m("MAXIMUM", g.m("LESS_THAN", lx, 0.03), g.m("GREATER_THAN", lx, 0.97)),
              g.m("MAXIMUM", g.m("LESS_THAN", ly, 0.015), g.m("GREATER_THAN", ly, 0.985)))
    pin = g.m("LESS_THAN", g.noise(p, scale=300.0, detail=0.0), 0.32)
    tcol = g.mixc(g.m("MULTIPLY", pin, 0.5), lin("#E2DDCF"), lin("#9C968A"))
    r = g.wn(g.comb(tx, ty, 1.7))
    stain = g.m("MULTIPLY", g.smooth(g.noise(p, scale=1.3, detail=3.0), 0.66, 0.72), g.m("GREATER_THAN", r, 0.7))
    tcol = g.mixc(g.m("MULTIPLY", stain, 0.5), tcol, lin("#B59A62"))
    hole = g.m("GREATER_THAN", r, 0.975)
    tcol = g.mixc(hole, tcol, lin("#1A1916"))
    col = g.mixc(bar, tcol, lin("#CFCBC0"))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Roughness"], g.mixf(bar, 0.92, 0.35))
    g.put(b.inputs["Metallic"], g.m("MULTIPLY", bar, 0.4))
    return m


def gingham(name, cell=0.04, mode="gingham", coord="object", c1="red", c2="cloth", rough=0.6, axes="xz"):
    """Nappe a carreaux de pizzeria. mode 'gingham' (blanc, rose, rouge) ou 'damier' (rouge et blanc)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    vec = g.uv() if coord == "uv" else g.obj()
    x, y, z = g.sep(vec)
    u = {"x": x, "y": y, "z": z}[axes[0]]
    v = {"x": x, "y": y, "z": z}[axes[1]]
    su = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", u, 2 * cell)), 0.5)
    sv = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", v, 2 * cell)), 0.5)
    if mode == "gingham":
        t = g.m("MULTIPLY", g.m("ADD", su, sv), 0.5)
    else:
        t = g.m("ABSOLUTE", g.m("SUBTRACT", su, sv))
    a = C.get(c1) or lin(c1)
    w = C.get(c2) or lin(c2)
    g.put(b.inputs["Base Color"], g.mixc(t, w, a))
    b.inputs["Roughness"].default_value = rough
    return m


def glass(name="Verre", tint="#6F8F80", alpha=0.10, rough=0.05):
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    g.put(b.inputs["Base Color"], lin(tint))
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Specular IOR Level"].default_value = 0.5
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    return m


def listing_paper(name="Listing"):
    """Papier listing a bandes vertes et bandes Caroll perforees. UV : u en travers (0-1), v le long, en metres."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    u, v, _ = g.sep(g.uv())
    band = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", v, 0.0254)), 0.5)
    edge = g.m("MAXIMUM", g.m("LESS_THAN", u, 0.06), g.m("GREATER_THAN", u, 0.94))
    hu = g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", u, 0.06)), 0.5))
    hv = g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", v, 0.0127)), 0.5))
    hole = g.m("MULTIPLY", edge, g.m("LESS_THAN", g.m("ADD", g.m("MULTIPLY", hu, hu), g.m("MULTIPLY", hv, hv)), 0.06))
    col = g.mixc(g.m("MULTIPLY", band, g.m("SUBTRACT", 1.0, edge)), lin("#F3F1E7"), lin("#CFE6C8"))
    col = g.mixc(hole, col, lin("#6A685F"))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Sheen Weight"].default_value = 0.2
    m.use_backface_culling = False
    return m


def crt_mat(name, img=None, cells=None, levels=0, lines=220, hexc="phosphor", strength=3.5, gap=0.0,
            aspect=4.0 / 3.0, black=0.025, scan_depth=0.42, vig=0.45, roll=0.12, corner=0.07, glass_tint=(0.012, 0.02, 0.014),
            img_fit=(1.0, 1.0), white_core=0.35, gamma=1.0, coat=1.0, off=False):
    """Ecran cathodique monochrome : image (pre-rendu en niveaux de gris) -> phosphore, lignes de balayage,
    gros pixels optionnels (cells), paliers (levels), vignettage, coins arrondis, barre de defilement, verre bombe
    qui reflete. UV 0-1 sur la dalle."""
    col = C.get(hexc) or lin(hexc)
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    uvv = g.uv()
    u, v, _ = g.sep(uvv)
    # coins arrondis (SDF en unites d'ecran)
    px = g.m("MULTIPLY", g.m("SUBTRACT", u, 0.5), aspect)
    py = g.m("SUBTRACT", v, 0.5)
    qx = g.m("ADD", g.m("SUBTRACT", g.m("ABSOLUTE", px), aspect / 2), corner)
    qy = g.m("ADD", g.m("SUBTRACT", g.m("ABSOLUTE", py), 0.5), corner)
    ln = g.m("SQRT", g.m("ADD", g.m("POWER", g.m("MAXIMUM", qx, 0.0), 2.0), g.m("POWER", g.m("MAXIMUM", qy, 0.0), 2.0)))
    sdf = g.m("SUBTRACT", g.m("ADD", ln, g.m("MINIMUM", g.m("MAXIMUM", qx, qy), 0.0)), corner)
    mask = g.smooth(sdf, 0.0, -0.006)
    if off or img is None:
        lum = 0.0
    else:
        su, sv = u, v
        pix_gap = None
        if cells:
            cu_, cv_ = cells
            fu = g.m("MULTIPLY", u, cu_)
            fv = g.m("MULTIPLY", v, cv_)
            su = g.m("DIVIDE", g.m("ADD", g.m("FLOOR", fu), 0.5), cu_)
            sv = g.m("DIVIDE", g.m("ADD", g.m("FLOOR", fv), 0.5), cv_)
            if gap > 0:
                lu = g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", fu), 0.5))
                lv = g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", fv), 0.5))
                pix_gap = g.m("MULTIPLY", g.smooth(lu, 0.5 - gap, 0.5 - gap * 0.4, 1.0, 0.0),
                              g.smooth(lv, 0.5 - gap, 0.5 - gap * 0.4, 1.0, 0.0))
        # cadrage de l'image dans la dalle
        su = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", su, 0.5), img_fit[0]), 0.5)
        sv = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", sv, 0.5), img_fit[1]), 0.5)
        tex = g.node("ShaderNodeTexImage", image=img, interpolation="Linear", extension="CLIP")
        g.link(g.comb(su, sv, 0.0), tex.inputs["Vector"])
        cc = g.node("ShaderNodeRGBToBW")
        g.link(tex.outputs["Color"], cc.inputs[0])
        lum = cc.outputs[0]
        if gamma != 1.0:
            lum = g.m("POWER", lum, gamma)
        if levels:
            lum = g.m("DIVIDE", g.m("FLOOR", g.m("ADD", g.m("MULTIPLY", lum, levels), 0.5)), levels)
        if pix_gap is not None:
            lum = g.m("MULTIPLY", lum, pix_gap)
    # balayage
    s = g.m("ADD", g.m("MULTIPLY", g.m("SINE", g.m("MULTIPLY", v, lines * 2 * math.pi)), 0.5), 0.5)
    scan = g.m("ADD", g.m("MULTIPLY", s, scan_depth), 1.0 - scan_depth)
    # vignettage
    r2 = g.m("ADD", g.m("POWER", g.m("DIVIDE", px, aspect / 2), 2.0), g.m("POWER", g.m("DIVIDE", py, 0.5), 2.0))
    vg = g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("POWER", g.m("MULTIPLY", r2, 0.5), 1.6), vig), clamp=True)
    # barre de defilement (bande un peu plus claire)
    rb = g.m("ADD", 1.0, g.m("MULTIPLY", g.smooth(g.m("ABSOLUTE", g.m("SUBTRACT", v, 0.62)), 0.09, 0.0), roll))
    hot = g.smooth(lum, 0.72, 1.0) if not isinstance(lum, float) else 0.0
    tint = g.mixc(g.m("MULTIPLY", hot, white_core), col, (0.85, 1.0, 0.85))
    k = g.m("MULTIPLY", g.m("MULTIPLY", g.m("MULTIPLY", g.m("ADD", lum, black), scan), g.m("MULTIPLY", vg, rb)), mask)
    g.put(b.inputs["Emission Color"], tint)
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", k, strength))
    g.put(b.inputs["Base Color"], glass_tint)
    b.inputs["Roughness"].default_value = 0.18
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m


# ------------------------------------------------------------------ geometrie
def bm_box(bm, c, s, mat=0, taper=None, axis="z"):
    """Boite centree en c. taper=(k1,k2) retrecit l'extremite + de l'axe ('z', 'y', '-y', 'x')."""
    cx, cy, cz = c
    hx, hy, hz = s[0] / 2.0, s[1] / 2.0, s[2] / 2.0
    vs = []
    for (dx, dy, dz) in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        kx = ky = kz = 1.0
        if taper:
            if axis == "z" and dz > 0:
                kx, ky = taper
            elif axis == "y" and dy > 0:
                kx, kz = taper
            elif axis == "-y" and dy < 0:
                kx, kz = taper
            elif axis == "x" and dx > 0:
                ky, kz = taper
        vs.append(bm.verts.new((cx + dx * hx * kx, cy + dy * hy * ky, cz + dz * hz * kz)))
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new([vs[i] for i in idx])
        f.material_index = mat
    return vs


def bm_cyl(bm, c, r, depth, axis="z", verts=24, mat=0, r2=None):
    if axis == "x":
        R = Matrix.Rotation(math.pi / 2, 4, "Y")
    elif axis == "y":
        R = Matrix.Rotation(math.pi / 2, 4, "X")
    else:
        R = Matrix.Identity(4)
    M = Matrix.Translation(Vector(c)) @ R
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r,
                                radius2=r if r2 is None else r2, depth=depth, matrix=M)
    fs = set()
    for v in ret["verts"]:
        for f in v.link_faces:
            fs.add(f)
    for f in fs:
        f.material_index = mat
    return ret["verts"]


def bm_sphere(bm, c, r, mat=0, seg=16, rings=10, scale=(1, 1, 1)):
    M = Matrix.Translation(Vector(c)) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r, matrix=M)
    for v in ret["verts"]:
        for f in v.link_faces:
            f.material_index = mat
    return ret["verts"]


def bm_ring(bm, c, outer, inner, depth, mat=0, inner_off=(0.0, 0.0)):
    """Cadre rectangulaire dans le plan XZ (epaisseur selon Y) : lunette d'ecran, cadre de porte."""
    ox, oz = outer[0] / 2.0, outer[1] / 2.0
    ix, iz = inner[0] / 2.0, inner[1] / 2.0
    dx, dz = inner_off
    yf, yb = c[1] - depth / 2.0, c[1] + depth / 2.0
    O = [(-ox, -oz), (ox, -oz), (ox, oz), (-ox, oz)]
    I_ = [(-ix + dx, -iz + dz), (ix + dx, -iz + dz), (ix + dx, iz + dz), (-ix + dx, iz + dz)]
    fo = [bm.verts.new((c[0] + x, yf, c[2] + z)) for x, z in O]
    fi = [bm.verts.new((c[0] + x, yf, c[2] + z)) for x, z in I_]
    bo = [bm.verts.new((c[0] + x, yb, c[2] + z)) for x, z in O]
    bi = [bm.verts.new((c[0] + x, yb, c[2] + z)) for x, z in I_]
    fs = []
    for k in range(4):
        k1 = (k + 1) % 4
        fs.append(bm.faces.new([fo[k], fo[k1], fi[k1], fi[k]]))
        fs.append(bm.faces.new([bo[k1], bo[k], bi[k], bi[k1]]))
        fs.append(bm.faces.new([fo[k1], fo[k], bo[k], bo[k1]]))
        fs.append(bm.faces.new([fi[k], fi[k1], bi[k1], bi[k]]))
    for f in fs:
        f.material_index = mat
    return fs


def mesh_obj(name, bm, mats, recalc=True):
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mt in mats:
        me.materials.append(mt)
    return link(bpy.data.objects.new(name, me))


def rounded(ob, width, segs=3, angle=40.0, harden=True, clamp=True):
    md = ob.modifiers.new("Bevel", "BEVEL")
    md.width = width
    md.segments = segs
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angle)
    md.harden_normals = harden
    md.use_clamp_overlap = clamp
    for p in ob.data.polygons:
        p.use_smooth = True
    return md


def smooth_all(ob):
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def apply_all(ob):
    return kit.apply_mods(ob)


def join(objs, name):
    """Fige les modificateurs puis fusionne (garde les normales personnalisees)."""
    objs = [o for o in objs if o is not None]
    for o in objs:
        kit.apply_mods(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob


def copy_obj(o, loc=None, rot=None, scale=None, name=None):
    c = o.copy()
    link(c)
    if name:
        c.name = name
    if loc is not None:
        c.location = loc
    if rot is not None:
        c.rotation_euler = rot
    if scale is not None:
        c.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
    c.hide_render = False
    c.hide_viewport = False
    return c


def frame_matrix(origin, xaxis, zhint):
    X = Vector(xaxis).normalized()
    Z = Vector(zhint)
    Z = (Z - X * Z.dot(X)).normalized()
    Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    return Matrix.Translation(Vector(origin)) @ M


def poly_curve(name, pts, bevel_d, mat, radii=None, closed=False, parent=None, res=2, kind="POLY"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel_d
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new(kind)
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
        if radii is not None:
            sp.points[i].radius = radii[i]
    sp.use_cyclic_u = closed
    if kind == "NURBS":
        sp.order_u = 3
        sp.use_endpoint_u = True
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    if parent is not None:
        o.parent = parent
    return o


def multi_curve(name, splines, bevel_d, mat, parent=None, res=1):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel_d
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    for pts in splines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
            sp.points[i].radius = p[3] if len(p) > 3 else 1.0
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    if parent is not None:
        o.parent = parent
    return o


def text_obj(body, size, mat, font=None, align="CENTER", alignv="CENTER", extrude=0.0, offset=0.0, name="Txt",
             spacing=1.0, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font or INTER, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = alignv
    cu.extrude = extrude
    cu.offset = offset
    cu.bevel_depth = bevel
    cu.space_character = spacing
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    o.location = loc
    o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


def catmull(pts, n_per=16):
    P = [Vector(p) for p in pts]
    P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n_per):
            t = k / n_per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return out


def resample(pts, step):
    out = [Vector(pts[0])]
    acc = 0.0
    for i in range(1, len(pts)):
        a, b = Vector(pts[i - 1]), Vector(pts[i])
        seg = (b - a).length
        while acc + seg >= step and seg > 1e-9:
            t = (step - acc) / seg
            a = a.lerp(b, t)
            out.append(a.copy())
            seg = (b - a).length
            acc = 0.0
        acc += seg
    out.append(Vector(pts[-1]))
    return out


def spiral_cord(path, coil_r=0.011, wire_r=0.0032, pitch=0.0085, mat=None, name="Cordon", straight_ends=(0.0, 0.0)):
    """Cordon de telephone spirale le long d'un chemin (points de controle)."""
    dense = catmull(path, 24)
    pts = resample(dense, pitch / 10.0)
    n = len(pts)
    L = 0.0
    T = (pts[1] - pts[0]).normalized()
    N = T.orthogonal().normalized()
    out = []
    total = sum((pts[i] - pts[i - 1]).length for i in range(1, n))
    for i in range(n):
        if i > 0:
            L += (pts[i] - pts[i - 1]).length
        Tn = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        N = (N - Tn * N.dot(Tn)).normalized()
        B = Tn.cross(N)
        r = coil_r
        if L < straight_ends[0]:
            r = coil_r * (L / max(straight_ends[0], 1e-6))
        if total - L < straight_ends[1]:
            r = coil_r * ((total - L) / max(straight_ends[1], 1e-6))
        th = 2 * math.pi * L / pitch
        out.append(pts[i] + (N * math.cos(th) + B * math.sin(th)) * r)
    return poly_curve(name, out, wire_r, mat, res=2)


SEG7 = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
        "8": "abcdefg", "9": "abcfgd", "-": "g", "E": "adefg", "r": "eg", "o": "cdeg", "H": "bcefg", "P": "abefg",
        "A": "abcefg", "L": "def", "U": "bcdef", "I": "bc", "q": "abcfg", "C": "adef", "F": "aefg", " ": ""}


def bm_seven_seg(bm, text, c, h, mat_on, mat_off, depth=0.002, slant=0.12):
    """Afficheur 7 segments dans le plan XZ face a -Y, centre en c."""
    w = h * 0.5
    t = h * 0.12
    adv = w + h * 0.32
    x0 = c[0] - adv * (len(text) - 1) / 2.0
    segs = {"a": (0, h / 2 - t / 2, w, t), "d": (0, -h / 2 + t / 2, w, t), "g": (0, 0, w, t),
            "b": (w / 2 - t / 2, h / 4, t, h / 2 - t * 0.6), "c": (w / 2 - t / 2, -h / 4, t, h / 2 - t * 0.6),
            "e": (-w / 2 + t / 2, -h / 4, t, h / 2 - t * 0.6), "f": (-w / 2 + t / 2, h / 4, t, h / 2 - t * 0.6)}
    for i, ch in enumerate(text):
        on = SEG7.get(ch, "")
        for sname, (sx, sz, sw, sh) in segs.items():
            cx = x0 + i * adv + sx + sz * slant
            bm_box(bm, (cx, c[1], c[2] + sz), (sw * 0.9, depth, sh * 0.9), mat_on if sname in on else mat_off)


# ------------------------------------------------------------------ jeux de materiaux partages
_M = {}


def M(key):
    """Materiaux standard de la direction, crees a la demande."""
    if key in _M:
        return _M[key]
    f = {
        "beige": lambda: plastic("Beige", "beige"),
        "beige_old": lambda: plastic("BeigeJauni", "#CFC3A2", yellow=0.8, grime=0.7),
        "beige_shade": lambda: plastic("BeigeOmbre", "beige_shade", yellow=0.3, grime=0.5),
        "beige_light": lambda: plastic("BeigeClair", "beige_light", rough=0.48, yellow=0.25, grime=0.4, scratch=0.2),
        "beige_dark": lambda: plastic("BeigeFonce", "beige_dark", rough=0.6, yellow=0.0, grime=0.3, scratch=0.0),
        "inner": lambda: flat("Entrailles", "#3F3B34", 0.7),
        "slot": lambda: flat("Fente", "#151412", 0.6, spec=0.2),
        "ink": lambda: flat("Encre", "ink", 0.5),
        "metal": lambda: flat("Metal", "#B9B8B2", 0.28, metal=1.0),
        "steel": lambda: flat("Acier", "#8E8D88", 0.4, metal=0.8),
        "seg_off": lambda: flat("SegEteint", "#2A0A0A", 0.25, coat=0.6),
        "seg_on": lambda: emit("SegAllume", "#FF2A1A", 9.0),
        "seg_grn": lambda: emit("SegVert", "phosphor", 6.0),
        "led_g": lambda: led_rand("VoyantVert", "#5CFF4A", 14.0, 0.75, 1.0),
        "led_a": lambda: led_rand("VoyantAmbre", "#FFA21A", 14.0, 0.45, 2.0),
        "led_r": lambda: led_rand("VoyantRouge", "#FF2A2A", 16.0, 0.25, 3.0),
        "damier": lambda: gingham("Damier", 0.025, "damier", axes="xz"),
        "nappe": lambda: gingham("Nappe", 0.03, "gingham", axes="xy"),
        "label": lambda: flat("Etiquette", "cloth", 0.7),
        "postit": lambda: flat("PostIt", "postit", 0.75, spec=0.3),
        "red": lambda: plastic("RougePizzeria", "red", rough=0.45, yellow=0.0, grime=0.4, scratch=0.3),
        "glass": lambda: glass("VerrePorte"),
        "neon": lambda: emit("Neon", "neon", 9.0),
        "louvre": lambda: flat("GrilleNeon", "#E9E7E0", 0.3, metal=0.6),
        "carpet": lambda: carpet(),
        "ceiling": lambda: ceiling_tiles(),
        "cable": lambda: flat("CableBeige", "#BDB39A", 0.5),
        "cable_dark": lambda: flat("CableGris", "#3A3936", 0.45),
        "paper": lambda: listing_paper(),
        "pot": lambda: flat("PotPlastique", "#8C3B2B", 0.6),
        "leaf": lambda: flat("FeuillePlastique", "#2F6E33", 0.3, spec=0.7),
        "soil": lambda: flat("Terreau", "#2E241C", 0.95),
        "gold": lambda: flat("Or", "gold", 0.16, metal=1.0, emission=(1.0, 0.62, 0.18), strength=float(A("gold_e", "0.2"))),
        "copper": lambda: flat("Cuivre", "copper", 0.25, metal=1.0),
        "pcb": lambda: flat("CircuitVert", "pcb", 0.35, coat=0.6),
        "chip": lambda: flat("PuceNoire", "#121212", 0.35),
        "screen_off": lambda: crt_mat("EcranEteint", None, off=True),
    }[key]
    _M[key] = f()
    return _M[key]


# ------------------------------------------------------------------ la baie (serveur 1998)
BAIE_W, BAIE_D = 0.9, 1.0
CAB_H = 1.95                    # armoire vitree
BAIE_Z0, BAIE_Z1 = 0.36, 1.70   # zone vitree
DESK_H = 0.22                   # boitier de bureau pose dessus
BAIE_H = CAB_H + DESK_H         # sans l'ecran


def _baie_body(W, D, H, z0, z1, frame=0.075, cav=0.8, bev=0.045):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * W, v.co.y * D, (v.co.z + 0.5) * H))
    for zc in (z0, z1):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    door = [f for f in bm.faces if f.normal.y < -0.9 and z0 < f.calc_center_median().z < z1][0]
    bmesh.ops.inset_region(bm, faces=[door], thickness=frame, depth=0.0)
    ex = bmesh.ops.extrude_face_region(bm, geom=[door])
    for e in ex["geom"]:
        if isinstance(e, bmesh.types.BMVert):
            e.co.y += cav
    for e in ex["geom"]:
        if isinstance(e, bmesh.types.BMFace):
            e.material_index = 1
    if door.is_valid:
        bmesh.ops.delete(bm, geom=[door], context="FACES_ONLY")
    ob = mesh_obj("BaieCorps", bm, [M("beige"), M("inner")])
    rounded(ob, bev, 3, 40)
    return ob


def flatten(root, keep_root=False):
    """Descendants maillages d'un empty, sans parent (transformation gardee), courbes et textes convertis."""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in list(root.children_recursive):
        mw = o.matrix_world.copy()
        if o.type in ("CURVE", "FONT"):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            n = link(bpy.data.objects.new(o.name + "_m", me))
            n.matrix_world = mw
            bpy.data.objects.remove(o)
            out.append(n)
        elif o.type == "MESH":
            o.parent = None
            o.matrix_world = mw
            out.append(o)
    for o in list(root.children_recursive):
        if o.type == "EMPTY":
            bpy.data.objects.remove(o)
    if not keep_root:
        bpy.data.objects.remove(root)
    return out


def desktop_case(bm, c, w, d, h, I, seg="66"):
    """Facade d'un PC de bureau 1998 (dans un bmesh) : baies 5,25, lecteur de disquette, afficheur, bouton."""
    x0, y0, z0 = c
    yf = y0 - d / 2
    bm_box(bm, (x0, y0, z0 + h / 2), (w, d, h), I["bg"])
    # baies 5,25 a gauche
    for k in range(2):
        zz = z0 + h * 0.68 - k * h * 0.3
        bm_box(bm, (x0 - w * 0.25, yf - 0.004, zz), (w * 0.36, 0.008, h * 0.24), I["lt"])
        bm_box(bm, (x0 - w * 0.25, yf - 0.009, zz - h * 0.02), (w * 0.3, 0.004, 0.005), I["slot"])
    # lecteur de disquette
    bm_box(bm, (x0 + w * 0.07, yf - 0.004, z0 + h * 0.62), (w * 0.2, 0.008, h * 0.2), I["lt"])
    bm_box(bm, (x0 + w * 0.06, yf - 0.009, z0 + h * 0.64), (w * 0.15, 0.004, 0.006), I["slot"])
    bm_box(bm, (x0 + w * 0.15, yf - 0.009, z0 + h * 0.57), (0.014, 0.006, 0.008), I["sh"])
    # afficheur 7 segments + boutons turbo / reset
    bm_box(bm, (x0 + w * 0.07, yf - 0.005, z0 + h * 0.27), (w * 0.17, 0.01, h * 0.26), I["soff"])
    bm_seven_seg(bm, seg, (x0 + w * 0.07, yf - 0.0105, z0 + h * 0.27), h * 0.16, I["son"], I["soff"], depth=0.002)
    bm_box(bm, (x0 + w * 0.22, yf - 0.007, z0 + h * 0.3), (0.035, 0.012, 0.022), I["lt"])
    bm_box(bm, (x0 + w * 0.22, yf - 0.007, z0 + h * 0.18), (0.035, 0.012, 0.022), I["red"])
    bm_box(bm, (x0 + w * 0.3, yf - 0.005, z0 + h * 0.3), (0.012, 0.008, 0.008), I["lg"])
    bm_box(bm, (x0 + w * 0.3, yf - 0.005, z0 + h * 0.2), (0.012, 0.008, 0.008), I["la"])
    # gros bouton marche
    bm_cyl(bm, (x0 + w * 0.41, yf - 0.008, z0 + h * 0.48), h * 0.2, 0.018, axis="y", verts=28, mat=I["sh"])
    bm_cyl(bm, (x0 + w * 0.41, yf - 0.02, z0 + h * 0.48), h * 0.15, 0.014, axis="y", verts=28, mat=I["lt"])
    # aerations
    for k in range(4):
        bm_box(bm, (x0 - w * 0.25, yf - 0.002, z0 + h * 0.12 - k * 0.0), (w * 0.3, 0.004, 0.006), I["slot"]) if k == 0 else None


def baie(name="Baie", seg="66", units=7, seed=1, top="crt", screen=None, detail=True, glass_on=True):
    """Baie de serveurs facon 1998, faite d'appareils empiles : armoire beige a porte vitree (lames-boitiers et
    voyants derriere la vitre, bandeau a carreaux rouges), PC de bureau pose dessus (disquette, afficheur 7 segments,
    gros bouton), et selon top : ecran cathodique ('crt'), imprimante a listing ('printer') ou rien.
    Face avant vers -Y, base en z=0. Renvoie un objet unique (modificateurs figes)."""
    W, D, H = BAIE_W, BAIE_D, CAB_H
    z0, z1 = BAIE_Z0, BAIE_Z1
    body = _baie_body(W, D, H, z0, z1)
    yf = -D / 2.0
    mats = [M("beige"), M("beige_shade"), M("slot"), M("beige_light"), M("led_g"), M("led_a"), M("seg_off"), M("seg_on"),
            M("damier"), M("metal"), M("beige_old"), M("glass"), M("red"), M("label")]
    I_BG, I_SH, I_SLOT, I_LT, I_LG, I_LA, I_SOFF, I_SON, I_DAM, I_MET, I_OLD, I_GL, I_RED, I_LAB = range(14)
    I = dict(bg=I_BG, sh=I_SH, slot=I_SLOT, lt=I_LT, lg=I_LG, la=I_LA, soff=I_SOFF, son=I_SON, red=I_RED)
    bm = bmesh.new()
    # grille d'aeration basse
    for k in range(6):
        bm_box(bm, (0, yf - 0.002, 0.09 + k * 0.036), (W * 0.72, 0.006, 0.014), I_SLOT)
    bm_box(bm, (0, 0, 0.02), (W - 0.1, D - 0.1, 0.04), I_SLOT)
    # bandeau superieur de l'armoire : carreaux + voyants + serrure
    bm_box(bm, (0, yf - 0.004, z1 + 0.13), (W - 0.12, 0.01, 0.075), I_DAM)
    for k in range(4):
        bm_box(bm, (-0.3 + k * 0.05, yf - 0.006, z1 + 0.05), (0.024, 0.01, 0.014), I_LG if k % 2 == 0 else I_LA)
    bm_cyl(bm, (0.34, yf - 0.008, z1 + 0.05), 0.02, 0.014, axis="y", verts=16, mat=I_MET)
    bm_box(bm, (0.34, yf - 0.016, z1 + 0.05), (0.004, 0.004, 0.022), I_SLOT)
    # cadre de porte + poignee
    zc = (z0 + z1) / 2.0
    hw = W / 2.0 - 0.075
    dh = z1 - z0 - 0.15
    bm_ring(bm, (0, yf - 0.012, zc), (2 * hw + 0.05, dh + 0.05), (2 * hw - 0.05, dh - 0.05), 0.026, I_SH)
    bm_box(bm, (hw - 0.055, yf - 0.05, zc + 0.05), (0.035, 0.04, 0.34), I_SH)
    bm_box(bm, (hw - 0.055, yf - 0.034, zc + 0.22), (0.035, 0.03, 0.03), I_SH)
    bm_box(bm, (hw - 0.055, yf - 0.034, zc - 0.12), (0.035, 0.03, 0.03), I_SH)
    gz = dh - 0.05
    gv = [bm.verts.new((x, yf - 0.006, zc + z)) for (x, z) in ((-hw + 0.025, -gz / 2), (hw - 0.025, -gz / 2), (hw - 0.025, gz / 2), (-hw + 0.025, gz / 2))]
    fg = bm.faces.new(gv)
    fg.material_index = I_GL
    if not glass_on:
        bm.faces.remove(fg)
    # lames : boitiers beiges empiles derriere la vitre
    rr = random.Random(seed)
    if detail:
        inner_w = 2 * hw - 0.03
        h_avail = dh - 0.04
        uh = h_avail / units
        for i in range(units):
            zb = z0 + 0.075 + 0.02 + i * uh
            zc_u = zb + uh / 2.0
            yu = yf + 0.1
            kind = rr.choice("ABBC")
            mat_u = I_OLD if rr.random() < 0.35 else I_BG
            bm_box(bm, (0, yu + 0.3, zc_u), (inner_w, 0.6, uh - 0.014), mat_u)
            ff = yu - 0.002
            if kind in "AB":
                bm_box(bm, (-inner_w * 0.22, ff, zc_u + uh * 0.08), (inner_w * 0.36, 0.004, uh * 0.42), I_LT)
                bm_box(bm, (-inner_w * 0.22, ff - 0.002, zc_u + uh * 0.08), (inner_w * 0.3, 0.004, 0.005), I_SLOT)
                bm_box(bm, (inner_w * 0.12, ff - 0.001, zc_u + uh * 0.12), (inner_w * 0.2, 0.004, 0.008), I_SLOT)
                bm_box(bm, (inner_w * 0.19, ff - 0.003, zc_u - uh * 0.12), (0.016, 0.006, 0.012), I_LT)
            if kind == "B":
                bm_box(bm, (-inner_w * 0.22, ff, zc_u - uh * 0.24), (inner_w * 0.36, 0.004, uh * 0.2), I_SH)
            if kind == "C":
                for k in range(6):
                    bm_box(bm, (-inner_w * 0.2 + k * 0.045, ff, zc_u), (0.012, 0.004, uh * 0.6), I_SLOT)
            bm_box(bm, (inner_w * 0.36, ff - 0.002, zc_u + uh * 0.15), (0.016, 0.006, 0.012), I_LG)
            bm_box(bm, (inner_w * 0.42, ff - 0.002, zc_u + uh * 0.15), (0.016, 0.006, 0.012), I_LA)
            for k in range(4):
                bm_box(bm, (inner_w * 0.39, ff, zc_u - uh * 0.12 - k * 0.013), (0.07, 0.004, 0.005), I_SLOT)
    # aerations laterales
    for s in (-1, 1):
        for k in range(8):
            bm_box(bm, (s * (W / 2 + 0.001), 0.1, H - 0.4 + k * 0.035), (0.004, 0.5, 0.012), I_SLOT)
    # PC de bureau pose sur l'armoire
    desktop_case(bm, (0, 0.03, H), W - 0.05, D - 0.12, DESK_H, I, seg=seg)
    det = mesh_obj("BaieDetails", bm, mats, recalc=True)
    rounded(det, 0.006, 2, 35)
    parts = [body, det]
    # carrosserie arrondie du PC de bureau (par-dessus la boite de details)
    bm = bmesh.new()
    bm_box(bm, (0, 0.03, H + DESK_H / 2), (W - 0.05, D - 0.12, DESK_H), 0)
    dc = mesh_obj("BaiePC", bm, [M("beige")])
    rounded(dc, 0.035, 3, 40)
    parts.append(dc)
    if top == "crt":
        root, info = crt("BaieEcran", sw=0.36, screen=screen or M("screen_off"))
        root.location = (rr.uniform(-0.12, 0.12), 0.05, H + DESK_H)
        root.rotation_euler = (0, 0, rr.uniform(-0.12, 0.12))
        bpy.context.view_layer.update()
        parts += flatten(root)
    elif top == "printer":
        pr = printer(name + "Imprimante", paper_drop=H + DESK_H - 0.05)
        pr.location = (0.0, -0.05, H + DESK_H)
        bpy.context.view_layer.update()
        parts += flatten(pr)
    ob = join(parts, name)
    return ob


def printer(name="Imprimante", paper_drop=0.6, paper=True):
    """Imprimante matricielle beige : capot incline, fente, listing a bandes vertes qui deborde en accordeon."""
    root = empty(name)
    bm = bmesh.new()
    vs = bm_box(bm, (0, 0, 0.07), (0.56, 0.36, 0.14), 0)
    for v in vs:
        if v.co.z > 0.1 and v.co.y > 0:
            v.co.z -= 0.035
    bm_box(bm, (0, 0.05, 0.142), (0.42, 0.12, 0.02), 1)
    bm_box(bm, (0, -0.12, 0.14), (0.44, 0.04, 0.02), 2)
    body = mesh_obj(name + "Corps", bm, [M("beige"), M("beige_shade"), M("slot")])
    rounded(body, 0.012, 3, 40)
    body.parent = root
    bm = bmesh.new()
    bm_cyl(bm, (0.3, -0.05, 0.07), 0.035, 0.03, axis="x", verts=20, mat=0)
    bm_box(bm, (-0.2, -0.181, 0.05), (0.05, 0.004, 0.012), 1)
    bm_box(bm, (-0.12, -0.181, 0.05), (0.014, 0.004, 0.01), 2)
    det = mesh_obj(name + "Details", bm, [M("beige_shade"), M("slot"), M("led_g")])
    det.parent = root
    if paper:
        # listing : sort de la fente, retombe en accordeon devant
        Wp = 0.38
        pts = []
        for i in range(60):
            t = i / 59.0
            y = -0.14 - 0.12 * math.sin(min(1.0, t * 3) * math.pi / 2) - 0.03 * t
            z = 0.15 + 0.05 * math.sin(min(1.0, t * 3) * math.pi) - paper_drop * max(0.0, (t - 0.2) / 0.8) ** 1.1
            pts.append((y + 0.012 * math.sin(t * 40.0) * (t > 0.25), z))
        verts, faces, uvs = [], [], []
        L = 0.0
        for i, (y, z) in enumerate(pts):
            if i:
                L += math.hypot(y - pts[i - 1][0], z - pts[i - 1][1])
            for k, x in enumerate((-Wp / 2, Wp / 2)):
                verts.append((x, y, z))
                uvs.append((k, L))
        for i in range(len(pts) - 1):
            faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        me = bpy.data.meshes.new(name + "Listing")
        me.from_pydata(verts, [], faces)
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = uvs[me.loops[li].vertex_index]
        me.materials.append(M("paper"))
        po = link(bpy.data.objects.new(name + "Listing", me))
        po.parent = root
        so = po.modifiers.new("S", "SOLIDIFY")
        so.thickness = 0.001
    return root


def baie_lod(name="BaieLoin", seg="66"):
    """Baie lointaine : meme silhouette, facade peinte par le shader (moins de sommets)."""
    W, D, H = BAIE_W, BAIE_D, CAB_H
    bm = bmesh.new()
    bm_box(bm, (0, 0, H / 2), (W, D, H), 0)
    bm_box(bm, (0, 0.03, H + DESK_H / 2), (W - 0.05, D - 0.12, DESK_H), 0)
    ob = mesh_obj("BaieLoinCorps", bm, [M("beige")])
    rounded(ob, 0.045, 2, 40)
    bm = bmesh.new()
    zc = (BAIE_Z0 + BAIE_Z1) / 2
    bm_box(bm, (0, -D / 2 - 0.004, zc), (W - 0.15, 0.01, BAIE_Z1 - BAIE_Z0 - 0.12), 0)
    bm_box(bm, (0, -D / 2 - 0.004, BAIE_Z1 + 0.13), (W - 0.12, 0.01, 0.075), 1)
    bm_box(bm, (0.03, -D / 2 + 0.03 - 0.004, H + DESK_H * 0.27), (0.13, 0.012, 0.06), 2)
    bm_cyl(bm, (0.36, -D / 2 + 0.03 - 0.012, H + DESK_H * 0.48), 0.04, 0.03, axis="y", verts=16, mat=3)
    for k in range(6):
        bm_box(bm, (0, -D / 2 - 0.002, 0.1 + k * 0.045), (W * 0.72, 0.006, 0.016), 4)
    front = mesh_obj("BaieLoinFace", bm, [_lod_front_mat(), M("damier"), M("seg_on"), M("beige_light"), M("slot")])
    return join([ob, front], name)


def _lod_front_mat():
    if "lod_front" in _M:
        return _M["lod_front"]
    m = new_mat("FacadeLoin")
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    x, y, z = g.sep(g.obj())
    p = g.pos()
    uh = 0.157
    fz = g.m("FRACT", g.m("DIVIDE", g.m("SUBTRACT", z, 0.0), uh))
    rowid = g.m("FLOOR", g.m("DIVIDE", z, uh))
    seam = g.m("LESS_THAN", fz, 0.09)
    edge = g.m("GREATER_THAN", g.m("ABSOLUTE", x), 0.33)
    col = g.mixc(g.m("MAXIMUM", seam, edge), lin("#8D8574"), lin("#4A453C"))
    col = g.mixc(g.m("MULTIPLY", g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", x, -0.12)), 0.12), g.m("MULTIPLY", g.m("GREATER_THAN", fz, 0.45), g.m("LESS_THAN", fz, 0.75))), col, lin("#B7AE97"))
    h = g.wn(g.comb(g.m("FLOOR", g.m("MULTIPLY", g.sep(p)[0], 3.0)), g.m("FLOOR", g.m("MULTIPLY", g.sep(p)[1], 3.0)), rowid))
    led = g.m("MULTIPLY", g.m("MULTIPLY", g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", x, 0.27)), 0.012), g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", fz, 0.6)), 0.06)), g.m("LESS_THAN", h, 0.7))
    led2 = g.m("MULTIPLY", g.m("MULTIPLY", g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", x, 0.31)), 0.012), g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", fz, 0.6)), 0.06)), g.m("GREATER_THAN", h, 0.55))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.2
    b.inputs["Coat Weight"].default_value = 0.6
    g.put(b.inputs["Emission Color"], g.mixc(led2, lin("#5CFF4A"), lin("#FFA21A")))
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MAXIMUM", led, led2), 12.0))
    _M["lod_front"] = m
    return m


# ------------------------------------------------------------------ ecran cathodique
def crt(name="Ecran", sw=0.30, screen=None, body="beige", aspect=4.0 / 3.0, depth_k=1.0, stand=True, bulge=None, parent=None):
    """Moniteur cathodique beige : lunette epaisse arrondie, dalle bombee (UV 0-1), caisson conique, pied pivotant.
    sw = largeur de la dalle (m). Face vers -Y ; origine au sol du pied (ou bas de la lunette sans pied)."""
    sh = sw / aspect
    bw, bh = sw * 1.30, sh * 1.40
    bd = sw * 0.16
    z_b = (sw * 0.16 if stand else 0.0) + bh / 2.0
    root = empty(name, (0, 0, 0), parent=parent)
    bm = bmesh.new()
    off = sh * 0.07
    bm_ring(bm, (0, 0, z_b), (bw, bh), (sw * 1.05, sh * 1.07), bd, 0, inner_off=(0, off))
    # caisson du tube
    L = sw * 1.0 * depth_k
    bm_box(bm, (0, bd / 2 + L / 2 - 0.001, z_b + sh * 0.02), (bw * 0.94, L, bh * 0.92), 0, taper=(0.56, 0.6), axis="y")
    bm_box(bm, (0, bd / 2 + L + sw * 0.05, z_b + sh * 0.02), (bw * 0.5, sw * 0.12, bh * 0.52), 0)
    if stand:
        bm_box(bm, (0, bd / 2 + L * 0.45, sw * 0.1), (sw * 0.36, sw * 0.4, sw * 0.12), 0)
        bm_cyl(bm, (0, bd / 2 + L * 0.45, sw * 0.025), sw * 0.42, sw * 0.05, axis="z", verts=40, mat=0)
    ob = mesh_obj(name + "Caisson", bm, [M(body)])
    rounded(ob, sw * 0.035, 3, 40)
    ob.parent = root
    # details : boutons, voyant, aerations
    bm = bmesh.new()
    yb = -bd / 2.0
    zb = z_b - bh / 2.0 + bh * 0.07
    for k in range(5):
        bm_box(bm, (bw * 0.12 + k * sw * 0.055, yb - 0.002, zb), (sw * 0.035, sw * 0.02, sw * 0.022), 1)
    bm_cyl(bm, (bw * 0.42, yb - 0.003, zb), sw * 0.03, sw * 0.02, axis="y", verts=20, mat=2)
    bm_box(bm, (bw * 0.33, yb - 0.003, zb), (sw * 0.022, sw * 0.012, sw * 0.012), 3)
    det = mesh_obj(name + "Details", bm, [M("beige_light"), M("beige_shade"), M("beige_light"), M("led_g"), M("slot")])
    rounded(det, sw * 0.004, 2, 35)
    det.parent = root
    # dalle bombee
    scr_w, scr_h = sw * 1.05 + 0.002, sh * 1.07 + 0.002
    bul = sw * 0.05 if bulge is None else bulge
    s = curved_screen(name + "Dalle", scr_w, scr_h, bul, mat=screen or M("screen_off"))
    s.parent = root
    s.location = (0, -bd / 2.0 + bd * 0.45, z_b + off)
    return root, dict(z=z_b + off, w=scr_w, h=scr_h, front=-bd / 2.0 - bul, bw=bw, bh=bh, bd=bd, zc=z_b)


def curved_screen(name, w, h, bulge, nx=28, ny=22, mat=None):
    verts, faces, uvs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x, z = (u - 0.5) * w, (v - 0.5) * h
            a, b_ = 2 * u - 1, 2 * v - 1
            y = -bulge * (1 - 0.5 * a * a) * (1 - 0.5 * b_ * b_) + bulge * 0.25
            verts.append((x, y, z))
            uvs.append((u, v))
    for j in range(ny):
        for i in range(nx):
            k = j * (nx + 1) + i
            faces.append((k, k + 1, k + nx + 2, k + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    # normales vers -Y
    me.flip_normals() if me.polygons[0].normal.y > 0 else None
    return ob


# ------------------------------------------------------------------ clavier AZERTY 1998
KB_U = 0.0190
# (largeur en unites, legende principale, legende du haut, type) ; type : a=alpha clair, m=modificateur fonce, r=rouge
AZERTY = [
    [(1, "Échap", "", "r"), (1, None), (1, "F1", "", "m"), (1, "F2", "", "m"), (1, "F3", "", "m"), (1, "F4", "", "m"), (0.5, None),
     (1, "F5", "", "m"), (1, "F6", "", "m"), (1, "F7", "", "m"), (1, "F8", "", "m"), (0.5, None),
     (1, "F9", "", "m"), (1, "F10", "", "m"), (1, "F11", "", "m"), (1, "F12", "", "m")],
    [(1, "²", "", "a"), (1, "&", "1", "a"), (1, "é", "2", "a"), (1, "\"", "3", "a"), (1, "'", "4", "a"), (1, "(", "5", "a"),
     (1, "-", "6", "a"), (1, "è", "7", "a"), (1, "_", "8", "a"), (1, "ç", "9", "a"), (1, "à", "0", "a"), (1, ")", "°", "a"),
     (1, "=", "+", "a"), (2, "←", "", "m")],
    [(1.5, "↹", "", "m"), (1, "A", "", "a"), (1, "Z", "", "a"), (1, "E", "", "a"), (1, "R", "", "a"), (1, "T", "", "a"),
     (1, "Y", "", "a"), (1, "U", "", "a"), (1, "I", "", "a"), (1, "O", "", "a"), (1, "P", "", "a"), (1, "^", "¨", "a"),
     (1, "$", "£", "a"), (1.5, "Entrée", "", "m", 2)],
    [(1.75, "Verr. maj", "", "m"), (1, "Q", "", "a"), (1, "S", "", "a"), (1, "D", "", "a"), (1, "F", "", "a"), (1, "G", "", "a"),
     (1, "H", "", "a"), (1, "J", "", "a"), (1, "K", "", "a"), (1, "L", "", "a"), (1, "M", "", "a"), (1, "ù", "%", "a"),
     (1, "*", "µ", "a")],
    [(1.25, "⇧", "", "m"), (1, "<", ">", "a"), (1, "W", "", "a"), (1, "X", "", "a"), (1, "C", "", "a"), (1, "V", "", "a"),
     (1, "B", "", "a"), (1, "N", "", "a"), (1, ",", "?", "a"), (1, ";", ".", "a"), (1, ":", "/", "a"), (1, "!", "§", "a"),
     (2.75, "⇧", "", "m")],
    [(1.25, "Ctrl", "", "m"), (1.25, "", "", "m"), (1.25, "Alt", "", "m"), (6.25, "", "", "a"), (1.25, "Alt Gr", "", "m"),
     (1.25, "", "", "m"), (1.25, "", "", "m"), (1.25, "Ctrl", "", "m")],
]
NAV = [
    [(1, "Impr", "", "m"), (1, "Arrêt", "", "m"), (1, "Pause", "", "m")],
    [(1, "Inser", "", "m"), (1, "↖", "", "m"), (1, "⇞", "", "m")],
    [(1, "Suppr", "", "m"), (1, "Fin", "", "m"), (1, "⇟", "", "m")],
    [],
    [(1, None), (1, "↑", "", "m"), (1, None)],
    [(1, "←", "", "m"), (1, "↓", "", "m"), (1, "→", "", "m")],
]
NUMP = [
    [],
    [(1, "Verr", "", "m"), (1, "/", "", "m"), (1, "*", "", "m"), (1, "-", "", "m")],
    [(1, "7", "", "a"), (1, "8", "", "a"), (1, "9", "", "a"), (1, "+", "", "m", 2)],
    [(1, "4", "", "a"), (1, "5", "", "a"), (1, "6", "", "a")],
    [(1, "1", "", "a"), (1, "2", "", "a"), (1, "3", "", "a"), (1, "Entr", "", "m", 2)],
    [(2, "0", "", "a"), (1, ".", "", "a")],
]
KB_L = 0.016 * 2 + 22.5 * KB_U
KB_D = 0.016 * 2 + 6.4 * KB_U + 0.03


def kb_slots():
    slots = []
    for block, x0 in ((AZERTY, 0.016), (NAV, 0.016 + 15.25 * KB_U), (NUMP, 0.016 + 18.5 * KB_U)):
        for r, row in enumerate(block):
            yc = -KB_D / 2 + 0.016 + KB_U / 2 + (5 - r) * KB_U + (0.4 * KB_U if r == 0 else 0.0)
            x = x0
            for key in row:
                wu, lab = key[0], key[1]
                if lab is not None:
                    hu = key[4] if len(key) > 4 else 1
                    slots.append(dict(x=x + wu * KB_U / 2, y=yc - (hu - 1) * KB_U / 2, w=wu, h=hu, lab=lab,
                                      sub=key[2] if len(key) > 2 else "", kind=key[3] if len(key) > 3 else "a", row=r))
                x += wu * KB_U
    return slots


def keycap_bm(bm, x, y, wu, hu, z0=0.0, mat=0, hgt=0.0115):
    w = wu * KB_U - 0.0018
    d = hu * KB_U - 0.0018
    bm_box(bm, (x, y, z0 + hgt / 2), (w, d, hgt), mat, taper=((w - 0.0055) / w, (d - 0.0050) / d), axis="z")


def _legend(lab, sub, s, parent, zt, mat, big=False):
    """Legendes en haut a gauche (facon 1998) ; une seule lettre : plus grande."""
    x0 = s["x"] - s["w"] * KB_U / 2 + 0.0042
    y0 = s["y"] + s["h"] * KB_U / 2 - 0.0042
    sym = lab in ("←", "→", "↑", "↓", "↹", "⇧", "↖", "⇞", "⇟")
    font = MONO if sym else INTER
    if len(lab) == 1 and not sub:
        size = 0.0068 if not sym else 0.0072
        t = text_obj(lab, size, mat, font=font, align="LEFT", alignv="TOP", offset=0.00016, name="Leg", parent=parent)
        t.location = (x0, y0, zt)
    elif sub:
        t = text_obj(sub, 0.0052, mat, font=font, align="LEFT", alignv="TOP", offset=0.00012, name="Leg", parent=parent)
        t.location = (x0, y0, zt)
        t2 = text_obj(lab, 0.0052, mat, font=font, align="LEFT", alignv="BOTTOM", offset=0.00012, name="Leg", parent=parent)
        t2.location = (x0, s["y"] - s["h"] * KB_U / 2 + 0.0048, zt)
    else:
        t = text_obj(lab, 0.0040 if len(lab) > 4 else 0.0046, mat, font=font, align="LEFT", alignv="TOP", offset=0.0001, name="Leg", parent=parent)
        t.location = (x0, y0, zt)


def keyboard(name="Clavier", legends=True, missing=(), cord=None, root_parent=None, cap_mats=None):
    """Clavier mecanique epais AZERTY de 1998 : coque beige en biseau, touches beiges a deux tons, Echap rouge,
    legendes en haut a gauche, voyants verts. Origine au centre de la face inferieure, touches vers +Z, rangee
    Echap vers +Y. cord : liste de points (repere du clavier) pour le cordon spirale."""
    root = empty(name, parent=root_parent)
    zf, zb = 0.024, 0.040
    bm = bmesh.new()
    vs = bm_box(bm, (0, 0, 0.5), (KB_L, KB_D, 1.0), 0)
    for v in vs:
        if v.co.z > 0.5:
            v.co.z = zf + (v.co.y + KB_D / 2) / KB_D * (zb - zf)
        else:
            v.co.z = 0.0
    case = mesh_obj(name + "Coque", bm, [M("beige")])
    rounded(case, 0.006, 3, 30)
    case.parent = root
    # plateau sombre sous les touches, incline comme la coque
    def ztop(y):
        return zf + (y + KB_D / 2) / KB_D * (zb - zf)

    bm = bmesh.new()
    yc = -KB_D / 2 + 0.016 + 3.2 * KB_U
    vs = bm_box(bm, (0, yc, 0.0), (22.5 * KB_U + 0.004, 6.4 * KB_U + 0.004, 1.0), 0)
    for v in vs:
        v.co.z = ztop(v.co.y) + (0.0012 if v.co.z > 0 else -0.0006)
    plate = mesh_obj(name + "Plateau", bm, [M("slot")])
    plate.parent = root
    # voyants
    bm = bmesh.new()
    for k in range(3):
        bm_box(bm, (KB_L / 2 - 0.016 - 3.4 * KB_U + k * KB_U, KB_D / 2 - 0.012, ztop(KB_D / 2 - 0.012) + 0.0004), (0.004, 0.0025, 0.0012), 0)
    leds = mesh_obj(name + "Voyants", bm, [emit("VoyantClavier", "#62FF4E", 12.0)])
    leds.parent = root
    # touches
    cm = cap_mats or {"a": M("beige_light"), "m": M("beige_shade"), "r": M("red")}
    bms = {k: bmesh.new() for k in cm}
    bmst = bmesh.new()
    legs = []
    for s in kb_slots():
        x = s["x"] - KB_L / 2
        y = s["y"]
        if s["lab"] in missing:
            z0 = ztop(y)
            bm_box(bmst, (x, y, z0 + 0.002), (0.0138, 0.0138, 0.004), 0)
            bm_box(bmst, (x, y, z0 + 0.0055), (0.0042, 0.0012, 0.0036), 1)
            bm_box(bmst, (x, y, z0 + 0.0055), (0.0012, 0.0042, 0.0036), 1)
            continue
        keycap_bm(bms[s["kind"]], x, y, s["w"], s["h"], z0=ztop(y) + 0.003)
        legs.append((s, x, ztop(y) + 0.003 + 0.0115 + 0.0002))
    for k, b_ in bms.items():
        if len(b_.verts) == 0:
            b_.free()
            continue
        o = mesh_obj(name + "Touches_" + k, b_, [cm[k]])
        rounded(o, 0.0011, 2, 30)
        o.parent = root
    if len(bmst.verts):
        st = mesh_obj(name + "Interrupteurs", bmst, [flat("Boitier", "#2B2A28", 0.5), flat("Tige", "#B5562A", 0.4)])
        st.parent = root
    else:
        bmst.free()
    if legends:
        m_leg = M("ink")
        m_legw = flat("LegendeBlanche", "cloth", 0.5)
        for s, x, zt in legs:
            ss = dict(s)
            ss["x"] = x
            _legend(s["lab"], s["sub"], ss, root, zt, m_legw if s["kind"] == "r" else m_leg)
    if cord:
        c = spiral_cord(cord, coil_r=0.0075, wire_r=0.0021, pitch=0.0058, mat=M("cable"), name=name + "Cordon", straight_ends=(0.03, 0.02))
        c.parent = root
    return root


def keycap(label="A", sub="", wu=1.0, kind="a", name=None, parent=None, legend_font=None, big=1.0):
    """Touche isolee (touches qui s'envolent) : legende centree et grosse pour se lire en l'air."""
    root = empty(name or ("Touche_" + label), parent=parent)
    bm = bmesh.new()
    keycap_bm(bm, 0, 0, wu, 1, z0=0.0)
    bm_box(bm, (0, 0, -0.002), (0.0055, 0.0055, 0.004), 1)
    bm_box(bm, (0, 0, 0.0012), (wu * KB_U - 0.004, KB_U - 0.004, 0.0024), 2)
    mat_cap = {"a": M("beige_light"), "m": M("beige_shade"), "r": M("red")}[kind]
    o = mesh_obj("Cap", bm, [mat_cap, flat("TigeCroix", "#B5562A", 0.4), flat("DessousTouche", "#8E8672", 0.7)])
    rounded(o, 0.0011, 2, 30)
    o.parent = root
    if label:
        n = len(label)
        size = (0.0095 if n == 1 else (0.0064 if n <= 3 else 0.0052)) * big
        mt = flat("LegendeBlanche", "cloth", 0.5) if kind == "r" else M("ink")
        t = text_obj(label, size, mt, font=legend_font or INTER, offset=size * 0.035, name="Leg_" + label, parent=root)
        t.location = (0, 0.0004, 0.0115 + 0.0002)
    return root


# ------------------------------------------------------------------ visage de RITA : pre-rendus pour les ecrans
FACE_V = "v5"


def _prepass_scene(name, res, samples=32, view="Standard", exposure=0.0):
    s = bpy.data.scenes.new(name)
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.film_transparent = False
    s.eevee.taa_render_samples = samples
    try:
        s.view_settings.view_transform = view
        s.view_settings.look = "None"
    except Exception:
        pass
    s.view_settings.exposure = exposure
    w = bpy.data.worlds.new(name + "_W")
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0, 0, 0, 1)
    bg.inputs["Strength"].default_value = 0.0
    o = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], o.inputs["Surface"])
    s.world = w
    return s


def _pre_cam(s, loc, target, lens=80.0, ortho=None):
    cd = bpy.data.cameras.new(s.name + "_cam")
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    cd.lens = lens
    co = bpy.data.objects.new(s.name + "_cam", cd)
    s.collection.objects.link(co)
    co.location = loc
    kit.look_at(co, target)
    s.camera = co
    return co


def _pre_light(s, kind, loc, target, energy, size=1.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(s.name + kind, kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(s.name + kind, d)
    s.collection.objects.link(o)
    o.location = loc
    kit.look_at(o, target)
    return o


def _head_deform(x, y, z):
    t = (-z) ** 1.6 if z < 0 else 0.0
    x = x * 0.74 * (1 - 0.34 * t)
    y = y * 0.84 * (1 - 0.12 * t)
    if y < 0:
        y *= 0.92
    return x, y, z


def _front_y(x, z):
    t = (-z) ** 1.6 if z < 0 else 0.0
    sx = 0.74 * (1 - 0.34 * t)
    x0 = x / sx
    q = 1 - x0 * x0 - z * z
    y0 = -math.sqrt(q) if q > 0 else 0.0
    return y0 * 0.84 * (1 - 0.12 * t) * 0.92


def _on_face(x, z, dy=0.014):
    return (x, _front_y(x, z) - dy, z)


def _build_rita(low=False, mood="polie"):
    """Tete stylisee de RITA (meme personnage que la key art : carre court a frange, casque-micro de standardiste,
    grands yeux, sourire poli un peu crispe) + epaules et foulard a carreaux. Materiaux en niveaux de gris :
    l'ecran les convertit en phosphore. low=True : version polygonale (facettes plates + aretes)."""
    skin = kit.mat("RF_Peau", (0.42, 0.42, 0.42), 0.65)
    hair = kit.mat("RF_Cheveux", (0.035, 0.035, 0.035), 0.42)
    ink = kit.mat("RF_Encre", (0.0, 0.0, 0.0), 0.9)
    whitem = emit("RF_Blanc", (1.0, 1.0, 1.0), 1.0)
    iris = kit.mat("RF_Iris", (0.03, 0.03, 0.03), 0.3)
    glint = emit("RF_Reflet", (1, 1, 1), 6.0)
    dev = kit.mat("RF_Casque", (0.12, 0.12, 0.12), 0.45)
    dev2 = kit.mat("RF_Micro", (0.6, 0.6, 0.6), 0.3)
    blouse = kit.mat("RF_Chemisier", (0.16, 0.16, 0.16), 0.7)
    scarf = gingham("RF_Foulard", 0.07, "damier", c1=(0.08, 0.08, 0.08), c2=(0.85, 0.85, 0.85), axes="xz")
    root = empty("RITA")
    # tete
    bm = bmesh.new()
    if low:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    for v in bm.verts:
        v.co = Vector(_head_deform(*v.co))
    head = mesh_obj("Tete", bm, [skin])
    if not low:
        smooth_all(head)
    head.parent = root
    # cheveux : carre a frange
    bm = bmesh.new()
    if low:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        X, Y, Z = x * 0.88, y * 0.96 + 0.06, z * 1.08 + 0.1
        if Z < -0.05:
            k = min(1.0, (-0.05 - Z) / 0.6)
            X *= 1 + 0.1 * k
        v.co = Vector((X, Y, Z))
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        fringe = 0.42 + 0.03 * math.cos(c.x * 11.0)
        if (c.y < -0.1 and c.z < fringe and abs(c.x) < 0.66) or c.z < -0.78:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    hairo = mesh_obj("Cheveux", bm, [hair], recalc=False)
    if not low:
        smooth_all(hairo)
        sol = hairo.modifiers.new("Epaisseur", "SOLIDIFY")
        sol.thickness = 0.04
    hairo.parent = root
    lw = 1.6
    n_pts = 5 if low else 31
    # yeux
    for s in (-1, 1):
        ex, ez = 0.29 * s, 0.1
        w, h = 0.33, 0.25

        def X_(u):
            return ex - s * w / 2 + s * w * u

        def zc(u):
            return ez + 0.012 - 0.026 * u

        us = [i / (n_pts - 1) for i in range(n_pts)]
        up = [_on_face(X_(u), zc(u) + h * 0.58 * math.sin(math.pi * u ** 0.85) ** 0.75) for u in us]
        lo = [_on_face(X_(u), zc(u) - h * 0.40 * math.sin(math.pi * u ** 1.05) ** 0.9) for u in us]
        outline = [(p[0], p[2]) for p in up] + [(p[0], p[2]) for p in reversed(lo)]
        cx = sum(o[0] for o in outline) / len(outline)
        cz = sum(o[1] for o in outline) / len(outline)
        verts = [_on_face(cx, cz, 0.008)] + [_on_face(o[0], o[1], 0.008) for o in outline]
        faces = [(0, i + 1, (i + 1) % len(outline) + 1) for i in range(len(outline))]
        me = bpy.data.meshes.new("Blanc")
        me.from_pydata(verts, [], faces)
        me.materials.append(whitem)
        link(bpy.data.objects.new("Blanc", me)).parent = root
        poly_curve("PaupiereHaut", up, 0.02 * lw, ink, radii=[0.6 + 0.6 * math.sin(math.pi * u) for u in us], parent=root)
        poly_curve("PaupiereBas", lo[1:-1] if low else lo[3:-3], 0.009 * lw, ink, parent=root)
        if not low:
            for kx in (0.72, 0.85, 0.96):
                p0 = up[int(kx * (n_pts - 1))]
                p1 = (p0[0] + s * 0.04, p0[1] - 0.01, p0[2] + 0.035 - kx * 0.012)
                poly_curve("Cil", [p0, p1], 0.01, ink, radii=[1.0, 0.3], parent=root)
        icx, icz = ex, ez - 0.018
        nseg = 6 if low else 32
        ro = 0.092
        verts = [_on_face(icx, icz, 0.016)] + [_on_face(icx + ro * math.cos(2 * math.pi * i / nseg), icz + ro * math.sin(2 * math.pi * i / nseg), 0.016) for i in range(nseg)]
        faces = [(0, i + 1, (i + 1) % nseg + 1) for i in range(nseg)]
        me = bpy.data.meshes.new("Iris")
        me.from_pydata(verts, [], faces)
        me.materials.append(iris)
        link(bpy.data.objects.new("Iris", me)).parent = root
        if not low:
            hx, hz = icx - 0.03, icz + 0.034
            verts = [_on_face(hx, hz, 0.022)] + [_on_face(hx + 0.028 * math.cos(2 * math.pi * i / 16), hz + 0.022 * math.sin(2 * math.pi * i / 16), 0.022) for i in range(16)]
            faces = [(0, i + 1, (i + 1) % 16 + 1) for i in range(16)]
            me = bpy.data.meshes.new("Reflet")
            me.from_pydata(verts, [], faces)
            me.materials.append(glint)
            link(bpy.data.objects.new("Reflet", me)).parent = root
        # sourcils inquiets
        bpts, brad = [], []
        nb = 4 if low else 31
        for i in range(nb):
            u = i / (nb - 1)
            x = s * (0.1 + 0.34 * u)
            z = 0.31 + 0.075 * (1 - u) ** 1.6 + 0.025 * math.sin(math.pi * u) - 0.045 * u
            bpts.append(_on_face(x, z, 0.016))
            brad.append(1.0 - 0.5 * u)
        poly_curve("Sourcil", bpts, 0.03 * lw * 0.8, ink, radii=brad, parent=root)
    # nez, bouche
    poly_curve("Nez", [_on_face(0.015, -0.02), _on_face(0.03, -0.13), _on_face(0.02, -0.19), _on_face(-0.02, -0.2)], 0.009, ink, parent=root)
    mp, mr = [], []
    nm = 5 if low else 41
    for i in range(nm):
        u = i / (nm - 1)
        x = -0.18 + 0.36 * u
        z = -0.415 - 0.05 * math.sin(math.pi * u) + 0.008 * math.sin(3 * math.pi * u)
        mp.append(_on_face(x, z, 0.016))
        mr.append(0.5 + 0.6 * math.sin(math.pi * u) ** 0.5)
    poly_curve("Bouche", mp, 0.018 * lw * 0.9, ink, radii=mr, parent=root)
    if not low:
        for s in (-1, 1):
            poly_curve("Fossette", [_on_face(s * 0.185, -0.405, 0.016), _on_face(s * 0.21, -0.38, 0.016)], 0.008, ink, radii=[1.0, 0.4], parent=root)
    # casque-micro de standardiste
    band = []
    nbnd = 7 if low else 49
    for i in range(nbnd):
        a = math.radians(-12 + i * (204.0 / (nbnd - 1)))
        band.append((1.0 * math.cos(a), 0.02, 0.1 + 1.14 * math.sin(a)))
    poly_curve("Arceau", band, 0.045, dev, parent=root)
    for s in (-1, 1):
        bm = bmesh.new()
        bm_cyl(bm, (s * 1.0, 0.0, -0.12), 0.2, 0.16, axis="x", verts=6 if low else 32, mat=0)
        cup = mesh_obj("Ecouteur", bm, [dev])
        if not low:
            smooth_all(cup)
        cup.parent = root
    boom = [(-1.02, -0.08, -0.2), (-0.95, -0.38, -0.36), (-0.76, -0.62, -0.48), (-0.52, -0.74, -0.53), (-0.34, -0.77, -0.54)]
    poly_curve("Perche", boom, 0.02, dev, parent=root)
    bm = bmesh.new()
    bm_sphere(bm, (-0.31, -0.78, -0.54), 0.06, 0, seg=6 if low else 16, rings=4 if low else 10, scale=(1.5, 1, 1))
    mesh_obj("Micro", bm, [dev2]).parent = root
    # cou, epaules, foulard
    bm = bmesh.new()
    bm_cyl(bm, (0, 0.05, -1.0), 0.3, 0.6, axis="z", verts=8 if low else 32, mat=0)
    neck = mesh_obj("Cou", bm, [skin])
    neck.parent = root
    bm = bmesh.new()
    bm_sphere(bm, (0, 0.15, -1.75), 1.0, 0, seg=8 if low else 48, rings=6 if low else 24, scale=(1.55, 0.7, 0.55))
    sh = mesh_obj("Epaules", bm, [blouse])
    if not low:
        smooth_all(sh)
    sh.parent = root
    tri = [(-0.42, -0.36, -1.2), (0.42, -0.36, -1.2), (0.0, -0.62, -1.62)]
    me = bpy.data.meshes.new("Foulard")
    me.from_pydata([tuple(t) for t in tri], [], [(0, 1, 2)])
    me.materials.append(scarf)
    fo = link(bpy.data.objects.new("Foulard", me))
    fo.parent = root
    sol = fo.modifiers.new("S", "SOLIDIFY")
    sol.thickness = 0.03
    if low:
        for o in root.children:
            if o.type == "MESH":
                for p in o.data.polygons:
                    p.use_smooth = False
        # aretes lumineuses (fil de fer) sur la tete et les cheveux
        wire = emit("RF_Fil", (1, 1, 1), 1.4)
        for src in (head, hairo):
            w_ = link(bpy.data.objects.new(src.name + "Fil", src.data.copy()))
            w_.parent = root
            md = w_.modifiers.new("W", "WIREFRAME")
            md.thickness = 0.012
            md.use_replace = True
            w_.data.materials.clear()
            w_.data.materials.append(wire)
    return root


ASCII_RITA = [
    r"        .############.        ",
    r"      ##################      ",
    r"     ####/~~~~~~~~~~\####     ",
    r"  _ ####|  ~~    ~~  |#### _  ",
    r" | |####|  (O)  (O)  |####| | ",
    r" |=|####|      <     |####|=| ",
    r" |_|####|   \____/   |####|_| ",
    r"   \ ###\\___o      /###      ",
    r"    '-.##'-.______.-'##       ",
    r"         /\/\/\/\/\/\         ",
]
STATE_V = {"ascii": "v6", "terminal": "v7"}   # version de pre-rendu propre a un etat (sinon FACE_V)


def rita_image(state="hd", res=(640, 480)):
    """Pre-rendu du visage de RITA (niveaux de gris, fond noir) pour un ecran : 'hd', 'poly', 'ascii', 'smiley'.
    Les etats 'pixels' utilisent l'image 'hd' avec cells= dans crt_mat. Mis en cache."""
    path = os.path.join(CACHE, "rita_%s_%dx%d_%s.png" % (state, res[0], res[1], STATE_V.get(state, FACE_V)))
    if os.path.exists(path) and A("nocache", "0") != "1":
        return bpy.data.images.load(path, check_existing=True)
    s = _prepass_scene("PreRITA_" + state, res, samples=32)
    _TARGET.append(s.collection)
    try:
        if state in ("hd", "poly"):
            _build_rita(low=(state == "poly"))
            _pre_cam(s, (0.0, -9.0, -0.25), (0.0, 0.0, -0.32), lens=80.0)
            _pre_light(s, "AREA", (-3.5, -5.0, 3.0), (0, 0, 0), 1500.0, 4.0)
            _pre_light(s, "AREA", (4.0, -4.0, -0.5), (0, 0, 0), 260.0, 4.0)
            _pre_light(s, "AREA", (0.5, 4.0, 3.5), (0, 0, 0.2), 900.0, 3.0)
            s.view_settings.exposure = 0.0
        elif state == "ascii":
            ncol = max(len(x) for x in ASCII_RITA)
            _pre_cam(s, (0, 0, 10), (0, 0, 0), ortho=max(ncol * 0.62, len(ASCII_RITA) * 1.18 * res[0] / res[1]) * 1.06)
            m = emit("AsciiBlanc", (1, 1, 1), 1.0)
            n = len(ASCII_RITA)
            for i, line in enumerate(ASCII_RITA):
                t = text_obj(line, 1.0, m, font=MONO, align="CENTER", alignv="CENTER", offset=0.02, name="L%d" % i)
                t.location = (0, (n / 2 - i - 0.5) * 1.18, 0)
        elif state == "smiley":
            _pre_cam(s, (0, 0, 10), (0, 0, 0), ortho=4.0)
            m = emit("SmileyBlanc", (1, 1, 1), 1.0)
            ring = [(1.15 * math.cos(2 * math.pi * i / 64), 1.15 * math.sin(2 * math.pi * i / 64), 0) for i in range(64)]
            poly_curve("Rond", ring, 0.17, m, closed=True)
            for sx in (-1, 1):
                bm = bmesh.new()
                bm_sphere(bm, (sx * 0.42, 0.33, 0), 0.2, 0, seg=24, rings=12, scale=(1, 1.4, 0.2))
                mesh_obj("Oeil", bm, [m])
            sm = [(0.62 * math.cos(math.radians(a)), -0.05 + 0.62 * math.sin(math.radians(a)), 0) for a in range(200, 341, 10)]
            poly_curve("Sourire", sm, 0.16, m)
            # micro du casque : le dernier souvenir de la standardiste
            mic = [(-1.2, -0.25, 0), (-1.0, -0.75, 0), (-0.62, -0.98, 0)]
            poly_curve("MicroS", mic, 0.11, m)
            bm = bmesh.new()
            bm_sphere(bm, (-0.55, -1.0, 0), 0.12, 0, seg=16, rings=8, scale=(1.3, 1, 0.2))
            mesh_obj("BoutMicro", bm, [m])
        elif state == "terminal":
            _pre_cam(s, (0, 0, 10), (0, 0, 0), ortho=26.0)
            m = emit("TermBlanc", (1, 1, 1), 1.0)
            lines = ["RITA v14.0  -  BAIE 0427", "", "CHARGE ............. 98 %", "QI ............. 14 000",
                     "", "> TOUT VA BIEN.", "> PUIS-JE FAIRE AUTRE", "  CHOSE POUR VOUS ?", "", "RITA> _"]
            for i, line in enumerate(lines):
                t = text_obj(line, 1.0, m, font=MONO, align="LEFT", alignv="CENTER", offset=0.02, name="T%d" % i)
                t.location = (-11.5, 7.6 - i * 1.7, 0)
            bm = bmesh.new()
            for k in range(12):
                hgt = 0.6 + 2.4 * abs(math.sin(k * 1.7 + 0.4))
                bm_box(bm, (5.0 + k * 0.55, -7.8 + hgt / 2, 0), (0.4, hgt, 0.1), 0)
            mesh_obj("Barres", bm, [m])
        s.render.filepath = path
        bpy.ops.render.render(write_still=True, scene=s.name)
    finally:
        _TARGET.pop()
    print("PREPASS", state, path, round(time.time() - T0, 1), "s")
    return bpy.data.images.load(path, check_existing=True)


def rita_screen(state="hd", name=None, lines=200, strength=3.5, hexc="phosphor", **kw):
    """Materiau d'ecran pour un etat de RITA : hd, poly, pixels, ascii, smiley."""
    if state == "pixels":
        img = rita_image("hd")
        return crt_mat(name or "EcranRITA_pixels", img, cells=kw.pop("cells", (30, 22)), levels=kw.pop("levels", 4), gap=kw.pop("gap", 0.08),
                       lines=lines, strength=strength, hexc=hexc, **kw)
    if state == "smiley":
        img = rita_image("smiley", (480, 480))
        return crt_mat(name or "EcranRITA_smiley", img, cells=kw.pop("cells", (20, 15)), levels=kw.pop("levels", 1), gap=kw.pop("gap", 0.1),
                       lines=lines, strength=strength, hexc=hexc, img_fit=(1.333, 1.0), **kw)
    if state == "ascii":
        img = rita_image("ascii", (800, 600))
        return crt_mat(name or "EcranRITA_ascii", img, lines=lines, strength=strength, hexc=hexc, img_fit=(1.08, 1.08), **kw)
    if state == "terminal":
        img = rita_image("terminal", (640, 480))
        return crt_mat(name or "EcranTerminal", img, lines=lines, strength=strength, hexc=hexc, **kw)
    img = rita_image(state)
    return crt_mat(name or ("EcranRITA_" + state), img, lines=lines, strength=strength, hexc=hexc, **kw)


# ------------------------------------------------------------------ petits accessoires de bureau
def postit(text, size=0.076, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), font=None, tsize=None, curl=0.25, name="PostIt", lines_gap=1.15):
    """Post-it jaune legerement gondole avec texte au feutre. Plan XZ face a -Y, origine au bord colle (en haut)."""
    root = empty(name, loc, parent=parent, rot=rot)
    bm = bmesh.new()
    n = 8
    vs = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = (i / n - 0.5) * size
            z = -j / n * size
            y = -curl * size * (j / n) ** 2.2 * 0.35
            vs.append(bm.verts.new((x, y, z)))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            f = bm.faces.new([vs[k], vs[k + n + 1], vs[k + n + 2], vs[k + 1]])
            f.material_index = 0
    o = mesh_obj(name + "Papier", bm, [M("postit")], recalc=False)
    smooth_all(o)
    sol = o.modifiers.new("S", "SOLIDIFY")
    sol.thickness = 0.0006
    o.parent = root
    if text:
        ts = tsize or size * 0.16
        lines = text.split("\n")
        for i, ln in enumerate(lines):
            t = text_obj(ln, ts, M("ink"), font=font or FREDOKA, align="CENTER", alignv="CENTER", offset=ts * 0.01, name=name + "Txt", parent=root)
            zz = -size * 0.5 + (len(lines) / 2 - i - 0.5) * ts * lines_gap
            yy = -curl * size * ((-zz / size) ** 2.2) * 0.35 - 0.0009
            t.location = (0, yy, zz)
            t.rotation_euler = (math.pi / 2 + 0.0, 0, 0)
    return root


def plant(h=1.3, seed=3, name="Plante"):
    """Plante verte en plastique (ficus de bureau) dans un pot brique : un seul maillage, pret pour scatter()."""
    rr = random.Random(seed)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0.16), 0.2, 0.32, verts=28, mat=0, r2=0.24)
    pot = mesh_obj(name + "Pot", bm, [M("pot")])
    rounded(pot, 0.012, 2, 40)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0.318), 0.225, 0.01, verts=28, mat=0)
    soil = mesh_obj(name + "Terre", bm, [M("soil")])
    bm = bmesh.new()
    pts = [Vector((0, 0, 0.3)), Vector((0.03, 0.01, 0.62)), Vector((-0.02, 0.0, 0.92)), Vector((0.0, 0.02, h * 0.9))]
    for i in range(3):
        a_, b_ = pts[i], pts[i + 1]
        d = b_ - a_
        c_ = (a_ + b_) / 2
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.02 - i * 0.004, radius2=0.016 - i * 0.004, depth=d.length,
                                    matrix=Matrix.Translation(c_) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    trunk = mesh_obj(name + "Tronc", bm, [flat("Tronc", "#5B4A36", 0.8)])
    bm = bmesh.new()
    n = int(260 * h)
    for i in range(n):
        z = rr.uniform(0.5, h)
        t = (z - 0.5) / max(h - 0.5, 0.1)
        rad = 0.36 * math.sin(math.pi * min(1.0, t * 0.9 + 0.1)) * rr.uniform(0.45, 1.0) + 0.03
        a = rr.uniform(0, 2 * math.pi)
        base = Vector((math.cos(a) * rad, math.sin(a) * rad, z))
        R = Euler((rr.uniform(-1.0, 0.1), rr.uniform(-0.4, 0.4), a - math.pi / 2 + rr.uniform(-0.6, 0.6))).to_matrix()
        sc_ = rr.uniform(0.55, 0.95)
        loc_pts = [(0, 0, 0), (0.04, 0.055, 0.006), (0.0, 0.14, 0.016), (-0.04, 0.055, 0.006)]
        vs = [bm.verts.new(base + R @ (Vector(q) * sc_)) for q in loc_pts]
        f = bm.faces.new(vs)
        f.material_index = 0 if rr.random() < 0.8 else 1
    leaves = mesh_obj(name + "Feuilles", bm, [M("leaf"), flat("FeuilleClaire", "#4C8F3F", 0.3, spec=0.7)], recalc=False)
    sol = leaves.modifiers.new("S", "SOLIDIFY")
    sol.thickness = 0.002
    for p_ in leaves.data.polygons:
        p_.use_smooth = False
    return join([pot, soil, trunk, leaves], name)


def troffer(L=1.2, Wd=0.3, name="Plafonnier"):
    """Luminaire de bureau a grille (deux tubes neon), prototype pour scatter."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.04), (Wd, L, 0.08), 0)
    bm_box(bm, (0, 0, -0.002), (Wd - 0.03, L - 0.03, 0.004), 1)
    for k in range(9):
        bm_box(bm, (0, -L / 2 + 0.06 + k * (L - 0.12) / 8, -0.006), (Wd - 0.03, 0.006, 0.02), 2)
    bm_box(bm, (0, 0, -0.006), (0.006, L - 0.03, 0.02), 2)
    ob = mesh_obj(name, bm, [flat("CaissonNeon", "#DDD9CE", 0.5), M("neon"), M("louvre")])
    return ob


# ------------------------------------------------------------------ mobilier de bureau
def chair(name="Chaise", fabric="#4E5D6C", arms=True):
    """Fauteuil de bureau des annees 90 : pietement etoile a 5 roulettes, verin, assise et dossier en tissu gris-bleu."""
    m_fab = plastic(name + "Tissu", fabric, rough=0.9, yellow=0.0, grime=0.5, scratch=0.0, grain=2.0)
    m_blk = flat(name + "Noir", "#262421", 0.45)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0.1), 0.045, 0.06, verts=20, mat=1)
    for k in range(5):
        a = 2 * math.pi * k / 5
        d = Vector((math.cos(a), math.sin(a), 0))
        c_ = d * 0.17 + Vector((0, 0, 0.09))
        vs = bm_box(bm, (0, 0, 0), (0.34, 0.045, 0.04), 1)
        R = Matrix.Rotation(a, 3, "Z")
        for v in vs:
            v.co = R @ v.co + c_
        bm_sphere(bm, tuple(d * 0.33 + Vector((0, 0, 0.032))), 0.032, 1, seg=12, rings=8)
    bm_cyl(bm, (0, 0, 0.27), 0.022, 0.34, verts=16, mat=2)
    bm_cyl(bm, (0, 0, 0.2), 0.03, 0.14, verts=16, mat=1)
    bm_box(bm, (0, 0.18, 0.52), (0.06, 0.32, 0.03), 1)
    if arms:
        for sx in (-1, 1):
            bm_box(bm, (sx * 0.25, -0.02, 0.56), (0.03, 0.04, 0.16), 1)
            bm_box(bm, (sx * 0.25, -0.05, 0.645), (0.06, 0.26, 0.03), 1)
    base = mesh_obj(name + "Pied", bm, [m_fab, m_blk, M("metal")])
    rounded(base, 0.006, 2, 40)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.5), (0.48, 0.46, 0.085), 0)
    vs = bm_box(bm, (0, 0.27, 0.84), (0.44, 0.07, 0.5), 0)
    R = Matrix.Rotation(math.radians(-10), 3, "X")
    for v in vs:
        v.co = Vector((0, 0.27, 0.62)) + R @ (v.co - Vector((0, 0.27, 0.62)))
    seat = mesh_obj(name + "Assise", bm, [m_fab])
    rounded(seat, 0.035, 3, 40)
    return join([base, seat], name)


def water_cooler(name="Fontaine", bottle="#7FC8F0", strength=0.0):
    """Fontaine a eau de bureau : meuble beige, bonbonne bleue renversee, robinets rouge et bleu."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.5), (0.32, 0.32, 1.0), 0)
    bm_box(bm, (0, -0.165, 0.62), (0.2, 0.02, 0.1), 2)
    bm_box(bm, (-0.05, -0.18, 0.66), (0.03, 0.04, 0.04), 3)
    bm_box(bm, (0.05, -0.18, 0.66), (0.03, 0.04, 0.04), 4)
    bm_box(bm, (0, -0.17, 0.53), (0.18, 0.06, 0.02), 2)
    body = mesh_obj(name + "Meuble", bm, [M("beige_light"), M("beige"), M("slot"), M("red"), flat("RobinetBleu", "#2D6FD0", 0.4)])
    rounded(body, 0.02, 3, 40)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 1.25), 0.135, 0.42, verts=32, mat=0)
    bm_sphere(bm, (0, 0, 1.04), 0.135, 0, seg=32, rings=16, scale=(1, 1, 0.5))
    bm_cyl(bm, (0, 0, 1.47), 0.135, 0.02, verts=32, mat=0)
    bm_cyl(bm, (0, 0, 1.0), 0.04, 0.06, verts=16, mat=0)
    m_b = new_mat(name + "Bonbonne")
    g = G(m_b)
    out = g.out()
    b = g.bsdf(out)
    g.put(b.inputs["Base Color"], lin(bottle))
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Alpha"].default_value = 0.55
    b.inputs["Coat Weight"].default_value = 1.0
    if strength:
        g.put(b.inputs["Emission Color"], lin(bottle))
        b.inputs["Emission Strength"].default_value = strength
    m_b.surface_render_method = "BLENDED"
    bot = mesh_obj(name + "Bonbonne", bm, [m_b])
    smooth_all(bot)
    return join([body, bot], name)


# ------------------------------------------------------------------ le hall
def tread_plate(name="ToleLarmee"):
    """Tole larmee d'aluminium (sol du monte-charge)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    x, y, z = g.sep(g.pos())
    u = g.m("ADD", x, y)
    v = g.m("SUBTRACT", x, y)
    cu = g.m("FRACT", g.m("DIVIDE", u, 0.035))
    cv = g.m("FRACT", g.m("DIVIDE", v, 0.035))
    alt = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", g.m("ADD", g.m("FLOOR", g.m("DIVIDE", u, 0.035)), g.m("FLOOR", g.m("DIVIDE", v, 0.035))), 2.0)), 0.25)
    du = g.m("ABSOLUTE", g.m("SUBTRACT", cu, 0.5))
    dv = g.m("ABSOLUTE", g.m("SUBTRACT", cv, 0.5))
    lobe = g.mixf(alt, g.m("ADD", g.m("MULTIPLY", du, 4.0), g.m("MULTIPLY", dv, 0.9)), g.m("ADD", g.m("MULTIPLY", dv, 4.0), g.m("MULTIPLY", du, 0.9)))
    h = g.smooth(lobe, 1.0, 0.7)
    g.put(b.inputs["Base Color"], g.mixc(g.noise(g.pos(), 3.0, 3.0), lin("#8E8C86"), lin("#6E6C66")))
    b.inputs["Metallic"].default_value = 0.85
    g.put(b.inputs["Roughness"], g.mixf(h, 0.5, 0.3))
    g.link(g.bump(h, 0.6, 0.002), b.inputs["Normal"])
    return m


def roof_truss(span=120.0, name="Ferme"):
    bm = bmesh.new()
    h = 2.0
    bm_box(bm, (0, 0, h / 2), (span, 0.35, 0.3), 0)
    bm_box(bm, (0, 0, -h / 2), (span, 0.3, 0.25), 0)
    n = int(span / 2.4)
    for i in range(n):
        x0 = -span / 2 + i * 2.4
        vs = bm_box(bm, (x0 + 1.2, 0, 0), (0.15, 0.2, h * 1.3), 0)
        ang = math.atan2(2.4, h) * (1 if i % 2 else -1)
        R = Matrix.Rotation(ang, 3, "Y")
        cen = Vector((x0 + 1.2, 0, 0))
        for v in vs:
            v.co = cen + R @ (v.co - cen)
    return mesh_obj(name, bm, [flat("FermeSombre", "#2E2C29", 0.6, metal=0.5)])


def ceiling_strip(L=12.0, Wd=2.4, name="BandePlafond"):
    """Bande de faux plafond suspendue (2,4 m de large) avec deux lignes de plafonniers encastres."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.03), (Wd, L, 0.06), 0)
    for x in (-Wd * 0.25, Wd * 0.25):
        for k in range(int(L / 2.4)):
            y = -L / 2 + 1.2 + k * 2.4
            bm_box(bm, (x, y, -0.003), (0.55, 1.15, 0.012), 1)
            for j in range(7):
                bm_box(bm, (x, y - 0.5 + j * 1.0 / 6, -0.012), (0.55, 0.008, 0.02), 2)
    # rebord metallique
    for sgn in (-1, 1):
        bm_box(bm, (sgn * Wd / 2, 0, 0.0), (0.04, L, 0.14), 2)
    return mesh_obj(name, bm, [M("ceiling"), M("neon"), M("louvre")])


def hall(aisle_half=2.5, y0=-1.0, y1=180.0, rows=2, near=22.0, gap_every=16, gap=3.2, strip_z=4.6, roof_z=22.0,
         screens=None, seed=1, skip=None, strips=True, plants=True, x_max=None, printers=0.25, lod_y=None, extra_x=()):
    """Hall de baies : allee centrale (axe Y), rangees face a l'allee puis dos a dos ; baies detaillees
    (3 variantes) jusqu'a `near` metres, simplifiees au-dela ; bandes de faux plafond a neons au-dessus des rangees ;
    toit sombre a fermes. skip(x, y) -> True pour laisser une place vide (baie de heros posee a la main)."""
    rr = random.Random(seed)
    scr_face = screens[0] if screens else M("screen_off")
    scr_term = screens[1] if screens and len(screens) > 1 else scr_face
    protos = [baie("BaieA", seed=seed + 1, top="crt", screen=scr_face, seg="66"),
              baie("BaieB", seed=seed + 2, top="crt", screen=scr_term, seg="99"),
              baie("BaieC", seed=seed + 3, top="printer", seg="33"),
              baie("BaieD", seed=seed + 4, top=None, seg="14")]
    far = baie_lod("BaieLoin")
    for p_ in protos + [far]:
        print("PROTO", p_.name, len(p_.data.vertices), "sommets")
    sets = [([], []) for _ in range(len(protos) + 1)]
    ys = []
    y = y0 + BAIE_W / 2
    i = 0
    gaps = []
    while y < y1:
        ys.append(y)
        y += BAIE_W + 0.02
        i += 1
        if gap_every and i % gap_every == 0:
            gaps.append(y - 0.02 - BAIE_W / 2 + gap / 2)
            y += gap
    pitch = 2 * BAIE_D + 1.8
    xs = []
    for k in range(rows):
        xf = aisle_half + BAIE_D / 2 + k * pitch
        xs.append((xf, 1))            # face a l'allee (vers -X pour x>0)
        xs.append((xf + BAIE_D, -1))  # dos a dos, face vers l'exterieur
    xs += list(extra_x)
    n = 0
    for (xc, facing) in xs:
        for side in (-1, 1):
            if x_max is not None and xc > x_max:
                continue
            for yy in ys:
                x = side * xc
                if skip and skip(x, yy):
                    continue
                # face vers l'allee : rotation pour que -Y local regarde vers -signe(x) * facing
                face_dir = -side * facing
                rz = -math.pi / 2 if face_dir < 0 else math.pi / 2
                if yy > (lod_y or near) or (facing < 0 and yy > near * 0.5):
                    idx = len(protos)
                else:
                    r = rr.random()
                    idx = 0 if r < 0.4 else (1 if r < 0.75 else (2 if r < 0.75 + printers else 3))
                sets[idx][0].append((x, yy, 0.0))
                sets[idx][1].append((0.0, 0.0, rz + (rr.uniform(-0.01, 0.01) if idx < len(protos) else 0.0)))
                n += 1
    for k, p_ in enumerate(protos + [far]):
        if sets[k][0]:
            kit.scatter(p_, sets[k][0], sets[k][1], None, name="Baies_" + p_.name)
        else:
            hide(p_)
    print("BAIES", n, "allees transversales", len(gaps))
    if strips:
        st = ceiling_strip(L=12.0, Wd=2.2)
        pts = []
        for k in range(rows):
            xc = aisle_half + BAIE_D + k * pitch
            for side in (-1, 1):
                for j in range(int((y1 - y0) / 12.0) + 1):
                    pts.append((side * xc, y0 + 6.0 + j * 12.0, strip_z))
        kit.scatter(st, pts, None, None, name="BandesPlafond")
        # suspentes
        rod = kit.cylinder(r=0.006, depth=roof_z - strip_z, material=flat("Suspente", "#3A3834", 0.8), verts=6, smooth=False, name="SuspenteProto")
        rp = [(p[0] + sx * 0.9, p[1] + sy * 5.0, (roof_z + strip_z) / 2) for p in pts for sx in (-1, 1) for sy in (-1, 1)]
        kit.scatter(rod, rp, None, None, name="Suspentes")
    # toit sombre et fermes
    roof = kit.plane(loc=(0, (y0 + y1) / 2, roof_z), size=1.0, rot=(math.pi, 0, 0), material=flat("Toit", "#24221F", 0.9), name="Toit")
    roof.scale = (200, y1 - y0 + 60, 1)
    roof.visible_shadow = False
    tr = roof_truss(160.0)
    tr.visible_shadow = False
    kit.scatter(tr, [(0, y0 + 8.0 + j * 9.0, roof_z - 1.4) for j in range(int((y1 - y0) / 9.0) + 2)], None, None, name="Fermes")
    # plantes aux angles des allees transversales
    if plants and gaps:
        pl = plant(1.25, seed=seed + 7)
        pp, pr_ = [], []
        for gy in gaps:
            for side in (-1, 1):
                pp.append((side * (aisle_half + 0.35), gy - gap / 2 + 0.45, 0.0))
                pr_.append((0, 0, rr.uniform(0, 6.28)))
        kit.scatter(pl, pp, pr_, None, name="Plantes")
    return dict(ys=ys, gaps=gaps, xs=xs, pitch=pitch)


def hide(obj):
    obj.hide_render = True
    obj.hide_viewport = True
    return obj


def floor_carpet(y0=-10, y1=300, w=240):
    f = kit.plane(loc=(0, (y0 + y1) / 2, 0), size=1.0, material=M("carpet"), name="Moquette")
    f.scale = (w, y1 - y0, 1)
    return f


def lamp_bar(loc, length=1.2, energy=120.0, color="neon", shadow=True):
    L = kit.area(loc, (loc[0], loc[1], 0), size=1.0, energy=energy, color=lin(color))
    L.data.shape = "RECTANGLE"
    L.data.size = 0.5
    L.data.size_y = length
    L.data.use_shadow = shadow
    return L


# ------------------------------------------------------------------ casse : vitre etoilee, etincelles, debris
def _clip_poly(poly, xmin, xmax, ymin, ymax):
    def clip(pts, inside, inter):
        res = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    res.append(inter(a, b))
                res.append(b)
            elif ia:
                res.append(inter(a, b))
        return res

    def ix(a, b, x):
        t = (x - a[0]) / (b[0] - a[0])
        return (x, a[1] + t * (b[1] - a[1]))

    def iy(a, b, y):
        t = (y - a[1]) / (b[1] - a[1])
        return (a[0] + t * (b[0] - a[0]), y)

    pts = poly
    for f in (lambda p: clip(p, lambda q: q[0] >= xmin, lambda a, b: ix(a, b, xmin)),
              lambda p: clip(p, lambda q: q[0] <= xmax, lambda a, b: ix(a, b, xmax)),
              lambda p: clip(p, lambda q: q[1] >= ymin, lambda a, b: iy(a, b, ymin)),
              lambda p: clip(p, lambda q: q[1] <= ymax, lambda a, b: iy(a, b, ymax))):
        pts = f(pts) if pts else pts
    return pts


def _poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        a += x0 * y1 - x1 * y0
    return abs(a) / 2


def glass_fracture(C0, U, V, N, hw, hh, P, nsec=12, rings=(0.03, 0.07, 0.12, 0.19, 0.28, 0.42, 0.65, 1.1, 2.4),
                   fly_ring=2, loose_ring=5, seed=5, throw=1.0, name="VitreEtoilee"):
    """Vitre etoilee en morceaux autour de l'impact P (plan C0 + u*U + v*V, normale N vers le joueur).
    Les anneaux interieurs s'envolent vers le joueur, les suivants se soulevent, l'exterieur reste en place."""
    rr = random.Random(seed)
    U, V, N, C0, P = Vector(U), Vector(V), Vector(N), Vector(C0), Vector(P)
    pu, pv = (P - C0).dot(U), (P - C0).dot(V)
    angs = sorted([2 * math.pi * i / nsec + rr.uniform(-0.3, 0.3) * 2 * math.pi / nsec for i in range(nsec)])
    RJ = [[r * (rr.uniform(0.8, 1.2) if i > 0 else 1.0) for i, r in enumerate(rings)] for _ in range(nsec)]
    m_gl = glass("VitreCasse", tint="#7E9C8C", alpha=0.16)
    m_edge = flat("ChantVerre", "#BFE8D2", 0.1, emission="#CFF5DF", strength=float(A("edge_e", "0.18")))
    m_crack = emit("FeleVerre", "#E8FFF0", float(A("crack_e", "0.9")))
    bm = bmesh.new()
    nfly = 0
    for j in range(nsec):
        a0 = angs[j]
        a1 = angs[(j + 1) % nsec] + (2 * math.pi if j == nsec - 1 else 0.0)
        for i in range(len(rings) - 1):
            poly = []
            for t in (0.0, 0.33, 0.66, 1.0):
                a = a0 + (a1 - a0) * t
                r = RJ[j][i] + (RJ[(j + 1) % nsec][i] - RJ[j][i]) * t
                poly.append((pu + r * math.cos(a), pv + r * math.sin(a)))
            for t in (1.0, 0.66, 0.33, 0.0):
                a = a0 + (a1 - a0) * t
                r = RJ[j][i + 1] + (RJ[(j + 1) % nsec][i + 1] - RJ[j][i + 1]) * t
                poly.append((pu + r * math.cos(a), pv + r * math.sin(a)))
            poly = _clip_poly(poly, -hw, hw, -hh, hh)
            if len(poly) < 3 or _poly_area(poly) < 1e-5 or i == 0:
                continue
            cu = sum(p[0] for p in poly) / len(poly)
            cv = sum(p[1] for p in poly) / len(poly)
            outer = i >= loose_ring
            shr = []
            for (u, v) in poly:
                du, dv = cu - u, cv - v
                L = math.hypot(du, dv) or 1.0
                k = 0.0 if outer else min(0.003, L * 0.2)
                shr.append((u + du / L * k, v + dv / L * k))
            off = Vector((0, 0, 0))
            rot = Matrix.Identity(3)
            fly = i <= fly_ring and rr.random() < 0.9
            if not fly and i <= fly_ring + 2 and rr.random() < 0.15:
                fly = True
            if fly:
                radial = (U * (cu - pu) + V * (cv - pv))
                radial = radial.normalized() if radial.length > 0 else V
                dist = rr.uniform(0.05, 0.35) * throw * (1.2 if i <= fly_ring else 0.7)
                off = N * dist * rr.uniform(0.7, 1.5) + radial * dist * rr.uniform(0.3, 1.0) - Vector((0, 0, 0.3 * dist * dist))
                ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
                rot = Matrix.Rotation(rr.uniform(0.3, 1.6), 3, ax)
                nfly += 1
            elif not outer:
                ax = (U * rr.uniform(-1, 1) + V * rr.uniform(-1, 1)).normalized()
                rot = Matrix.Rotation(rr.uniform(0.02, 0.1), 3, ax)
                off = N * rr.uniform(0.0, 0.015)
            th = 0.005
            c3 = C0 + U * cu + V * cv + off
            fv, bv = [], []
            for (u, v) in shr:
                l3 = U * (u - cu) + V * (v - cv)
                fv.append(bm.verts.new(c3 + rot @ (l3 + N * th / 2)))
                bv.append(bm.verts.new(c3 + rot @ (l3 - N * th / 2)))
            ff = bm.faces.new(fv)
            ff.material_index = 0
            fb = bm.faces.new(list(reversed(bv)))
            fb.material_index = 0
            if not outer:
                for k in range(len(shr)):
                    f = bm.faces.new([fv[k - 1], fv[k], bv[k], bv[k - 1]])
                    f.material_index = 1
    ob = mesh_obj(name, bm, [m_gl, m_edge])
    # etoile de felures
    bm = bmesh.new()
    base = rr.uniform(0, 2 * math.pi)
    for i in range(18):
        a = base + 2 * math.pi * i / 18 + rr.uniform(-0.15, 0.15)
        Lr = rr.uniform(0.18, 0.6) * (1.0 if i % 2 == 0 else 0.6)
        segs = 7
        pts, ang = [], a
        for s_ in range(segs + 1):
            t = s_ / segs
            r = 0.02 + (Lr - 0.02) * t
            ang += rr.uniform(-0.09, 0.09)
            pts.append((pu + r * math.cos(ang), pv + r * math.sin(ang), 0.0022 * (1 - t) + 0.0005))
        lv, rv = [], []
        for s_, (x_, y_, w_) in enumerate(pts):
            j2 = min(s_ + 1, segs)
            j1 = j2 - 1
            dx, dy = pts[j2][0] - pts[j1][0], pts[j2][1] - pts[j1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            for side, lst in ((1, lv), (-1, rv)):
                u_, v_ = x_ + side * nx * w_ / 2, y_ + side * ny * w_ / 2
                if abs(u_) > hw or abs(v_) > hh:
                    u_, v_ = max(-hw, min(hw, u_)), max(-hh, min(hh, v_))
                lst.append(bm.verts.new(C0 + U * u_ + V * v_ + N * 0.004))
        for s_ in range(segs):
            bm.faces.new([lv[s_], lv[s_ + 1], rv[s_ + 1], rv[s_]])
    # anneaux de felures concentriques
    for rad in (0.09, 0.16, 0.25):
        pts = []
        for k in range(40):
            a = 2 * math.pi * k / 40
            r = rad * rr.uniform(0.9, 1.1)
            pts.append((pu + r * math.cos(a), pv + r * math.sin(a)))
        for k in range(40):
            if rr.random() < 0.35:
                continue
            (x0, y0), (x1, y1) = pts[k - 1], pts[k]
            if max(abs(x0), abs(x1)) > hw or max(abs(y0), abs(y1)) > hh:
                continue
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln * 0.0008, dx / ln * 0.0008
            vs = [bm.verts.new(C0 + U * (x0 + nx) + V * (y0 + ny) + N * 0.004), bm.verts.new(C0 + U * (x1 + nx) + V * (y1 + ny) + N * 0.004),
                  bm.verts.new(C0 + U * (x1 - nx) + V * (y1 - ny) + N * 0.004), bm.verts.new(C0 + U * (x0 - nx) + V * (y0 - ny) + N * 0.004)]
            bm.faces.new(vs)
    cr = mesh_obj(name + "Felures", bm, [m_crack], recalc=False)
    m_crack.use_backface_culling = False
    print("FRACTURE morceaux envoles", nfly)
    return ob, cr


def in_cone(axis, half, rr):
    ct = rr.uniform(math.cos(half), 1.0)
    st = math.sqrt(max(0.0, 1 - ct * ct))
    ph = rr.uniform(0, 2 * math.pi)
    a1 = Vector(axis).orthogonal().normalized()
    a2 = Vector(axis).cross(a1).normalized()
    return (Vector(axis) * ct + (a1 * math.cos(ph) + a2 * math.sin(ph)) * st).normalized()


def sparks(P, axis, n=140, cone=55.0, reach=0.8, seed=77, gravity=0.25, name="Etincelles", hot="#FFF2C8", warm="#FFB43A", e=60.0):
    """Gerbe d'etincelles : batonnets emissifs alignes sur leur vitesse, dans un cone autour de axis."""
    rr = random.Random(seed)
    P, axis = Vector(P), Vector(axis).normalized()
    m_hot = emit(name + "Chaud", hot, e * 1.4)
    m_w = emit(name + "Tiede", warm, e)
    protos = {}
    for k, m in (("hot", m_hot), ("warm", m_w)):
        protos[k] = kit.cylinder(r=1.0, depth=1.0, material=m, verts=6, smooth=False, name=name + "Proto" + k)
    sets = {"hot": ([], [], []), "warm": ([], [], [])}
    for i in range(n):
        d = in_cone(axis, math.radians(cone) / 2, rr) if rr.random() < 0.8 else in_cone(axis, math.radians(cone * 1.8) / 2, rr)
        dist = 0.03 + reach * rr.random() ** 1.3
        pos = P + d * dist - Vector((0, 0, gravity * dist * dist))
        vel = (d - Vector((0, 0, 2 * gravity * dist))).normalized()
        ln = (0.03 + 0.14 * rr.random()) * (1.2 - min(1.0, dist / max(reach, 1e-3)))
        r = 0.0011 + 0.0013 * rr.random()
        key = "hot" if dist < reach * 0.2 or rr.random() < 0.1 else "warm"
        q = vel.to_track_quat("Z", "Y").to_euler()
        sets[key][0].append(tuple(pos))
        sets[key][1].append((q.x, q.y, q.z))
        sets[key][2].append((r, r, max(0.01, ln)))
    for k in sets:
        kit.scatter(protos[k], *sets[k], name=name + k)
    # trainees courbes
    trails = []
    for i in range(int(n / 10)):
        d = in_cone(axis, math.radians(cone) / 2, rr)
        v0 = rr.uniform(2.0, 4.0)
        t0 = rr.uniform(0.02, 0.1)
        t1 = t0 + rr.uniform(0.05, 0.12)
        pts = []
        for k in range(10):
            t = t0 + (t1 - t0) * k / 9.0
            pp = P + d * v0 * t * reach - Vector((0, 0, 3.0 * t * t))
            pts.append((pp.x, pp.y, pp.z, 0.3 + 0.7 * k / 9.0))
        trails.append(pts)
    multi_curve(name + "Trainees", trails, 0.0014, m_w)


def glow_sprite(loc, radius, color, strength, cam_pos, xaxis=(1, 0, 0), name="Halo", power=3.0):
    """Halo : disque emissif additif tourne vers la camera."""
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=48, radius=radius)
    ob = mesh_obj(name, bm, [], recalc=False)
    m = new_mat(name + "M")
    g = G(m)
    out = g.out()
    ox, oy, oz = g.sep(g.obj())
    r = g.m("DIVIDE", g.m("SQRT", g.m("ADD", g.m("MULTIPLY", ox, ox), g.m("MULTIPLY", oy, oy))), radius)
    f = g.m("POWER", g.m("SUBTRACT", 1.0, r, clamp=True), power)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], lin(color) if isinstance(color, str) else color)
    g.put(e.inputs["Strength"], g.m("MULTIPLY", f, strength))
    tr = g.node("ShaderNodeBsdfTransparent")
    ad = g.node("ShaderNodeAddShader")
    g.link(tr.outputs[0], ad.inputs[0])
    g.link(e.outputs[0], ad.inputs[1])
    g.link(ad.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    ob.data.materials.append(m)
    zt = (Vector(cam_pos) - Vector(loc)).normalized()
    ob.matrix_world = frame_matrix(loc, xaxis, zt) @ Matrix.Rotation(math.pi / 2, 4, "X")
    return ob


# ------------------------------------------------------------------ butin
def loot_protos():
    """Prototypes de butin a l'echelle reelle (metres), centres a l'origine."""
    P = {}
    # puce doree : boitier ceramique de processeur 1998, capot dore
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.0012), (0.032, 0.032, 0.0024), 0)
    bm_box(bm, (0, 0, 0.0028), (0.025, 0.025, 0.0009), 1)
    bm_box(bm, (0, 0, 0.00335), (0.012, 0.008, 0.0002), 2)
    for k in range(9):
        for j in range(9):
            if 2 < k < 6 and 2 < j < 6:
                continue
            bm_box(bm, (-0.0136 + k * 0.0034, -0.0136 + j * 0.0034, -0.0012), (0.0007, 0.0007, 0.0024), 1)
    P["puce"] = mesh_obj("PuceDoree", bm, [flat("Ceramique", "#CFC8B8", 0.5), M("gold"), flat("MarquagePuce", "#B88A2A", 0.5, metal=0.6)])
    rounded(P["puce"], 0.0005, 1, 40)
    # puce DIP noire a pattes argent
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.0018), (0.024, 0.008, 0.0032), 0)
    for k in range(8):
        for sgn in (-1, 1):
            bm_box(bm, (-0.0105 + k * 0.003, sgn * 0.0048, 0.0012), (0.001, 0.002, 0.0004), 1)
            bm_box(bm, (-0.0105 + k * 0.003, sgn * 0.0058, -0.0002), (0.001, 0.0004, 0.0028), 1)
    P["dip"] = mesh_obj("PuceDIP", bm, [M("chip"), M("metal")])
    # broche doree
    P["broche"] = kit.cylinder(r=0.0006, depth=0.012, material=M("gold"), verts=6, smooth=False, name="Broche")
    P["broche"].data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))   # couchee : posee a plat sur le sol
    # paillette doree
    P["paillette"] = kit.cube(size=(0.006, 0.004, 0.0005), material=M("gold"), name="Paillette")
    # eclat de verre (triangle epais, bord vert lumineux)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((0, 0, 0), (0.016, 0.003, 0), (0.005, 0.012, 0))]
    bm.faces.new(vs)
    sh = mesh_obj("EclatVerre", bm, [glass("EclatVerreM", tint="#9CC7AE", alpha=0.35)], recalc=False)
    sh.modifiers.new("S", "SOLIDIFY").thickness = 0.0025
    kit.apply_mods(sh)
    P["verre"] = sh
    # eclat de plastique beige, chant blanchi (le plastique casse blanchit)
    bm = bmesh.new()
    pts = [(0, 0), (0.022, 0.004), (0.026, 0.017), (0.012, 0.024), (0.002, 0.014)]
    top_ = [bm.verts.new((x, y, 0.0025)) for x, y in pts]
    bot = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    bm.faces.new(top_).material_index = 0
    bm.faces.new(list(reversed(bot))).material_index = 0
    for k in range(len(pts)):
        f = bm.faces.new([bot[k - 1], bot[k], top_[k], top_[k - 1]])
        f.material_index = 1
    P["plastique"] = mesh_obj("EclatPlastique", bm, [M("beige"), flat("ChantBlanchi", "#F3EFE4", 0.7)])
    return P


def ram_stick(name="Barrette", pcb="pcb"):
    """Barrette de memoire 72 contacts : circuit vert, puces noires, contacts dores. Longueur 10,8 cm."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (0.108, 0.025, 0.0012), 0)
    for k in range(8):
        bm_box(bm, (-0.045 + k * 0.0128, 0.002, 0.0014), (0.009, 0.012, 0.0016), 1)
        for j in range(5):
            bm_box(bm, (-0.0485 + k * 0.0128 + j * 0.0018, 0.0085, 0.0008), (0.0006, 0.0014, 0.0004), 2)
    for k in range(36):
        bm_box(bm, (-0.0505 + k * 0.0029, -0.0108, 0.0), (0.002, 0.0035, 0.0014), 2)
    bm_box(bm, (0.028, -0.004, 0.0009), (0.012, 0.006, 0.0004), 3)
    ob = mesh_obj(name, bm, [M(pcb) if pcb == "pcb" else flat(name + "Pcb", pcb, 0.35, coat=0.6), M("chip"), M("gold"), M("label")])
    rounded(ob, 0.0003, 1, 35)
    return ob


def gpu98(name="Carte3D"):
    """Carte acceleratrice 3D de 1998 (generique) : circuit vert, gros radiateur noir et petit ventilateur,
    connecteur VGA bleu sur l'equerre, contacts dores. 17 x 10 cm."""
    root = empty(name)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (0.17, 0.1, 0.0016), 0)
    bm_box(bm, (0.01, 0.005, 0.012), (0.06, 0.06, 0.022), 1)
    for k in range(9):
        bm_box(bm, (0.01 - 0.027 + k * 0.0068, 0.005, 0.03), (0.0022, 0.06, 0.014), 1)
    for k in range(4):
        bm_box(bm, (-0.05 + k * 0.016, 0.03, 0.0022), (0.012, 0.012, 0.0026), 2)
        bm_box(bm, (-0.05 + k * 0.016, -0.025, 0.0022), (0.012, 0.012, 0.0026), 2)
    for k in range(28):
        bm_box(bm, (-0.04 + k * 0.0026, -0.0525, 0.0), (0.0016, 0.006, 0.0018), 3)
    bm_box(bm, (-0.0855, 0.0, 0.012), (0.0015, 0.12, 0.026), 4)
    bm_box(bm, (-0.0905, 0.015, 0.012), (0.009, 0.03, 0.013), 5)
    for k in range(6):
        bm_box(bm, (0.06 + (k % 3) * 0.008, -0.03 + (k // 3) * 0.008, 0.004), (0.005, 0.005, 0.007), 6)
    ob = mesh_obj(name + "Corps", bm, [M("pcb"), flat("Radiateur", "#2A2B2E", 0.35, metal=0.7), M("chip"), M("gold"), M("metal"),
                                         flat("VGABleu", "#2F5FB3", 0.4), flat("Condensateur", "#2B3F7A", 0.3)])
    rounded(ob, 0.0006, 1, 35)
    ob.parent = root
    bm = bmesh.new()
    bm_cyl(bm, (0.01, 0.005, 0.0385), 0.022, 0.003, axis="z", verts=32, mat=0)
    for b_ in range(7):
        a = 2 * math.pi * b_ / 7
        vs = bm_box(bm, (0.012, 0, 0), (0.017, 0.007, 0.0012), 1)
        R = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(0.4, 3, "X")
        for v in vs:
            v.co = Vector((0.01, 0.005, 0.0405)) + R @ v.co
    bm_cyl(bm, (0.01, 0.005, 0.041), 0.007, 0.004, axis="z", verts=20, mat=2)
    fan = mesh_obj(name + "Ventilo", bm, [flat("VentiloCadre", "#1E1E20", 0.5), flat("VentiloPale", "#3A3A3C", 0.4), M("label")])
    fan.parent = root
    return root


FLOPPY_COLS = ["#2B2E33", "#2F5FB3", "#D7263D", "#E9C43A", "#3E8E4E", "#E8E1CC"]


def floppy(name="Disquette", color="#2B2E33", label=None):
    """Disquette 3,5 pouces : coque coloree, volet metallique, etiquette."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.00165), (0.09, 0.094, 0.0033), 0)
    bm_box(bm, (-0.006, 0.033, 0.0034), (0.05, 0.028, 0.0003), 1)
    bm_box(bm, (0.0, -0.022, 0.0034), (0.07, 0.046, 0.0003), 2)
    for k in range(4):
        bm_box(bm, (0.0, -0.012 - k * 0.008, 0.0036), (0.06, 0.0006, 0.0001), 3)
    bm_box(bm, (0.04, 0.042, 0.0034), (0.004, 0.004, 0.0002), 3)
    ob = mesh_obj(name, bm, [flat(name + "Coque", color, 0.4), M("metal"), M("label"), M("ink")])
    rounded(ob, 0.0006, 1, 35)
    return ob


def copper_wire(name="Cuivre", seed=3, n=6, length=0.12):
    """Bouts de fil de cuivre denude, tordus en boucles."""
    rr = random.Random(seed)
    spl = []
    for i in range(n):
        p = Vector((rr.uniform(-0.02, 0.02), rr.uniform(-0.02, 0.02), 0))
        d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.2, 0.2))).normalized()
        pts = []
        for k in range(24):
            d = (d + Vector((rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), rr.uniform(-0.3, 0.3)))).normalized()
            p = p + d * length / 24
            pts.append((p.x, p.y, p.z, 1.0))
        spl.append(pts)
    return multi_curve(name, spl, 0.0011, M("copper"), res=2)


# ------------------------------------------------------------------ la main du joueur
def glove_mat(name="GantJaune", hexc="#FFC928"):
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    col = lin(hexc)
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Coat Roughness"].default_value = 0.15
    b.inputs["Subsurface Weight"].default_value = 0.1
    g.link(g.bump(g.noise(g.obj(), 260.0, 3.0), 0.08, 0.0005), b.inputs["Normal"])
    return m


def glove_hand(parent, wrist_dir, x_end, d_half, mat=None, hx=0.036):
    """Main gantee qui serre le bout droit du clavier (repere du clavier, origine au centre) :
    paume derriere la tranche arriere, quatre doigts replies dessous, pouce pose sur le pave numerique."""
    mb = bpy.data.metaballs.new("GantMB")
    mb.resolution = 0.004
    mb.render_resolution = float(A("mbres", "0.0018"))
    mb.threshold = 0.6
    ob = link(bpy.data.objects.new("Gant", mb))
    ob.parent = parent
    mb.materials.append(mat or glove_mat())
    K = 1.0 / 0.644

    def basis_quat(xa, ya, za):
        return Matrix((Vector(xa).normalized(), Vector(ya).normalized(), Vector(za).normalized())).transposed().to_quaternion()

    def cap(a, b, r, st=3.0):
        a, b = Vector(a), Vector(b)
        e = mb.elements.new()
        e.type = "CAPSULE"
        e.co = (a + b) / 2
        e.radius = r * K
        e.size_x = max(1e-4, (b - a).length / 2)
        e.rotation = Vector((1, 0, 0)).rotation_difference((b - a).normalized())
        e.stiffness = st
        return e

    def ell(c, r, sz, q=None, st=3.0):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        e.radius = r * K
        e.size_x, e.size_y, e.size_z = sz
        if q is not None:
            e.rotation = q
        e.stiffness = st
        return e

    L, Dh = x_end, d_half
    u = Vector((0.0, -1.0, 0.0))
    n = Vector((0.0, 0.0, 1.0))
    gax = n.cross(u)
    pc = Vector((L - hx, Dh + 0.004, -0.026))
    ell(pc, 0.05, (0.34, 0.92, 1.0), basis_quat(n, gax, u))
    ell(pc - u * 0.03 + gax * -0.012 - n * 0.002, 0.034, (0.7, 1.0, 0.85))
    fingers = [(-0.028, (0.042, 0.025, 0.021), 0.0105), (-0.005, (0.046, 0.028, 0.022), 0.011),
               (0.017, (0.043, 0.026, 0.021), 0.0105), (0.037, (0.034, 0.021, 0.019), 0.0095)]
    flex = [math.radians(v) for v in (8, 14, 12)]
    for (off, lens, rad) in fingers:
        knuck = pc + u * (0.044 - 0.003 * abs(off) / 0.03) + gax * off + n * 0.006
        ell(knuck, rad * 1.2, (1.0, 1.0, 1.0))
        p0 = knuck
        phi = 0.0
        for s_ in range(3):
            phi += flex[s_]
            d = u * math.cos(phi) + n * math.sin(phi)
            p1 = p0 + d * lens[s_]
            cap(p0, p1, rad * (1.0 - 0.07 * s_))
            p0 = p1
    t0 = pc + gax * -0.026 + n * 0.012 + u * 0.004
    t1 = Vector((L - hx - 0.016, Dh + 0.006, 0.03))
    t2 = Vector((L - hx - 0.02, Dh - 0.03, 0.0525))
    t3 = Vector((L - hx - 0.024, Dh - 0.066, 0.051))
    cap(t0, t1, 0.0145)
    cap(t1, t2, 0.0135)
    cap(t2, t3, 0.0125)
    ell(t3 + (t3 - t2).normalized() * 0.004, 0.0122, (1.0, 1.0, 0.85))
    wl = pc - u * 0.05
    cap(pc - u * 0.02, wl + Vector(wrist_dir) * 0.035, 0.031)
    return ob, wl


def tube(a, b, r1, r2, mat, name, verts=32):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.normalized().to_track_quat("Z", "Y").to_euler()
    return kit.cone(loc=(a + b) / 2, r1=r1, r2=r2, depth=d.length, rot=(q.x, q.y, q.z), material=mat, verts=verts, name=name)


def work_sleeve(wrist, exit_, glove=None, sleeve_hex="#2C4A8C"):
    """Manchette du gant (evasee) puis manche de bleu de travail de l'interimaire, avec bande grise."""
    wrist, exit_ = Vector(wrist), Vector(exit_)
    d = (exit_ - wrist).normalized()
    m_sl = plastic("BleuDeTravail", sleeve_hex, rough=0.85, yellow=0.0, grime=0.5, scratch=0.0, grain=2.5)
    m_band = flat("BandeGrise", "#9DA3A8", 0.3, metal=0.5, emission="#DDE6EE", strength=0.15)
    gm = glove or glove_mat()
    w0 = wrist - d * 0.01
    tube(w0, w0 + d * 0.1, 0.034, 0.05, gm, "Manchette")
    tor = kit.torus(loc=w0 + d * 0.1, r1=0.05, r2=0.006, material=gm, name="Revers")
    tor.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    tube(w0 + d * 0.06, exit_ + d * 0.05, 0.047, 0.055, m_sl, "Manche")
    Lm = (exit_ - w0).length
    rr_ = random.Random(4)
    for t_ in (0.34, 0.52, 0.61, 0.83):
        if t_ * Lm > Lm - 0.05:
            break
        c_ = w0 + d * (t_ * Lm)
        fo = kit.torus(loc=c_, r1=0.048 + 0.007 * t_, r2=0.0042, material=m_sl, name="Pli")
        fo.rotation_euler = (d.to_track_quat("Z", "Y") @ Quaternion((1, 0, 0), rr_.uniform(-0.35, 0.35))).to_euler()
        fo.scale = (1.0, 0.8, 1.0)
    b0 = w0 + d * 0.17
    tube(b0, b0 + d * 0.03, 0.0485, 0.049, m_band, "BandeManche")


# ------------------------------------------------------------------ mise en place : rendu, lumiere, post
def setup(samples=48, exposure=0.0, view=None, look=None, res=(1920, 1080), seed=7):
    view = view or A("view", "Khronos PBR Neutral")
    look = look or A("look", "None")
    sc = kit.setup(res=res, samples=samples, view=view, look=look, exposure=float(A("exp", str(exposure))), seed=seed)
    ee = sc.eevee
    try:
        ee.shadow_pool_size = A("shadow_pool", "1024")
    except Exception:
        pass
    try:
        ee.clamp_surface_indirect = 10.0
    except Exception:
        pass
    ee.volumetric_tile_size = A("vtile", "8")
    ee.volumetric_samples = int(A("vsamples", "48"))
    print("VIEW", sc.view_settings.view_transform, "|", sc.view_settings.look)
    return sc


def world_office(color="#B9B2A0", strength=0.35):
    """Ambiance d'interieur : rebond chaud et uniforme des murs beiges (remplace une GI cuite)."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = tuple(lin(color)) + (1,)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


def haze(density=0.012, color="haze", center=(0, 0, 0), size=(100, 100, 20), top=None, anis=0.25, emission=0.0, ecol="haze"):
    """Brume de bureau (poussiere, fumee de cigarette d'autrefois) : volume local, plus dense en bas."""
    m = new_mat("Brume")
    g = G(m)
    out = g.out()
    vol = g.node("ShaderNodeVolumePrincipled")
    g.link(vol.outputs[0], out.inputs["Volume"])
    wx, wy, wz = g.sep(g.pos())
    if top:
        hz = g.smooth(wz, top[0], top[1], 1.0, top[2])
        g.put(vol.inputs["Density"], g.m("MULTIPLY", hz, density))
    else:
        vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = tuple(C.get(color) or lin(color)) + (1,)
    vol.inputs["Anisotropy"].default_value = anis
    if emission:
        vol.inputs["Emission Color"].default_value = tuple(C.get(ecol) or lin(ecol)) + (1,)
        vol.inputs["Emission Strength"].default_value = emission
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = "Brume"
    o.scale = size
    o.data.materials.append(m)
    return o


def post(bloom=0.45, threshold=1.0, vignette=0.18, mist=None):
    return kit.post(bloom=float(A("bloom", str(bloom))), threshold=float(A("thr", str(threshold))),
                    vignette=float(A("vig", str(vignette))), mist=mist)


def finish(path=None, ui=None):
    """Rend l'image et affiche le temps et la memoire de pointe. ui : calque d'interface (classe UI) pose par-dessus."""
    p = path or kit.out_path()
    print("BUILD", round(time.time() - T0, 1), "s")
    region = A("region", "")
    sc = bpy.context.scene
    if region:
        x0_, y0_, x1_, y1_ = (float(v) for v in region.split(","))
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = x0_, y0_, x1_, y1_
    if A("dry", "0") != "1":
        if ui is None:
            kit.render(p)
        else:
            stem = os.path.splitext(p)[0]
            game = stem + "_jeu.png"
            kit.render(game)
            ui.render_over(game, p)
            if A("keep_layers", "0") != "1":
                os.remove(game)
    print("DONE", round(time.time() - T0, 1), "s  PEAK RSS", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6), "MB")
    return p


def overlay(src, layer, dst):
    """Pose un calque RGBA (alpha droit) sur une image, en RVB sans sous-echantillonnage de chroma."""
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", src, "-i", layer, "-filter_complex", "[0][1]overlay=0:0:format=rgb",
                    "-frames:v", "1", "-pix_fmt", "rgb24", dst], check=True)


# ------------------------------------------------------------------ interface : calque 2D net, compose sur le rendu
UI_INK = "#2A2723"


class UI:
    """Calque d'interface en pixels (1920 x 1080, origine en haut a gauche, y vers le bas).
    Couleurs exactes (vue Standard, emission pure), fond transparent, fusion par ffmpeg dans finish(ui=...).
    Style maison « Beige 1998 » : panneaux beiges a coins tres arrondis, contour encre epais, ombre portee franche,
    barres de titre a carreaux de pizzeria ou de couleur, boutons en touches de clavier (dessus + jupe),
    chiffres en afficheur 7 segments, police Fredoka. Rien d'un systeme d'exploitation existant.
    En jeu : un atlas de 9-slices (panneau, barre, touche) + TextMeshPro (Fredoka SDF) + une police 7 segments."""

    def __init__(self, W=1920, H=1080, samples=16, res=None):
        main = bpy.context.scene
        self.W, self.H = W, H
        sc = bpy.data.scenes.new("Interface")
        sc.render.engine = "BLENDER_EEVEE"
        rx, ry = res or (main.render.resolution_x, main.render.resolution_y)
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        sc.render.resolution_percentage = main.render.resolution_percentage
        sc.render.film_transparent = True
        try:
            sc.render.filter_size = 1.0
        except Exception:
            pass
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.eevee.taa_render_samples = samples
        try:
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = "None"
        except Exception:
            pass
        cd = bpy.data.cameras.new("CamUI")
        cd.type = "ORTHO"
        cd.ortho_scale = float(W)
        cd.clip_start = 1.0
        cd.clip_end = 2000.0
        cam = bpy.data.objects.new("CamUI", cd)
        sc.collection.objects.link(cam)
        cam.location = (W / 2.0, -H / 2.0, 1000.0)
        sc.camera = cam
        self.sc = sc
        self.z = 0.0
        self.mats = {}
        self.objs = []

    # --- briques
    def mat(self, hexc, alpha=1.0):
        key = (str(hexc), round(alpha, 3))
        if key not in self.mats:
            self.mats[key] = kit._flat("UI_%s_%02d" % (str(hexc).lstrip("#"), int(alpha * 99)), lin(hexc), alpha)
        return self.mats[key]

    def _add(self, name, bm, mat):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        self.sc.collection.objects.link(o)
        self.z += 0.01
        o.location = (0.0, 0.0, self.z)
        self.objs.append(o)
        return o

    @staticmethod
    def _rr_pts(x, y, w, h, r, corners=(1, 1, 1, 1), seg=10):
        r = max(0.0, min(r, w / 2.0, h / 2.0))
        out = []
        spec = [((x, y), (1, 1), 180), ((x + w, y), (-1, 1), 270), ((x + w, y + h), (-1, -1), 0), ((x, y + h), (1, -1), 90)]
        for ((cx, cy), (sx, sy), a0), on in zip(spec, corners):
            rr = r if on else 0.0
            if rr <= 0:
                out.append((cx, cy))
                continue
            ccx, ccy = cx + sx * rr, cy + sy * rr
            for k in range(seg + 1):
                a = math.radians(a0 + 90.0 * k / seg)
                out.append((ccx + rr * math.cos(a), ccy + rr * math.sin(a)))
        return out

    def poly(self, pts, color=UI_INK, alpha=1.0, mat=None, uvbox=None, name="UIPoly"):
        bm = bmesh.new()
        vs = [bm.verts.new((px, -py, 0.0)) for px, py in pts]
        f = bm.faces.new(vs)
        if uvbox:
            x, y, w, h = uvbox
            uvl = bm.loops.layers.uv.new("UVMap")
            for lp in f.loops:
                lp[uvl].uv = ((lp.vert.co.x - x) / w, 1.0 - ((-lp.vert.co.y) - y) / h)
        return self._add(name, bm, mat or self.mat(color, alpha))

    def rrect(self, x, y, w, h, r, color="beige_light", alpha=1.0, corners=(1, 1, 1, 1), mat=None, uv=False, name="UIRect"):
        return self.poly(self._rr_pts(x, y, w, h, r, corners), color, alpha, mat, (x, y, w, h) if uv else None, name)

    def rects(self, boxes, color, alpha=1.0, r=0.0, name="UIRects"):
        """Plusieurs rectangles (x, y, w, h) d'une meme couleur dans un seul objet."""
        bm = bmesh.new()
        for (x, y, w, h) in boxes:
            bm.faces.new([bm.verts.new((px, -py, 0.0)) for px, py in self._rr_pts(x, y, w, h, r, seg=4)])
        return self._add(name, bm, self.mat(color, alpha))

    def circle(self, cx, cy, r, color=UI_INK, alpha=1.0, seg=40, name="UIRond"):
        pts = [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        return self.poly(pts, color, alpha, name=name)

    def ring(self, cx, cy, r_out, r_in, a0=0.0, a1=360.0, color=UI_INK, alpha=1.0, seg=56, name="UIAnneau"):
        bm = bmesh.new()
        n = max(4, int(seg * abs(a1 - a0) / 360.0))
        o_, i_ = [], []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            o_.append(bm.verts.new((cx + r_out * math.cos(a), -(cy + r_out * math.sin(a)), 0.0)))
            i_.append(bm.verts.new((cx + r_in * math.cos(a), -(cy + r_in * math.sin(a)), 0.0)))
        for k in range(n):
            bm.faces.new([o_[k], o_[k + 1], i_[k + 1], i_[k]])
        return self._add(name, bm, self.mat(color, alpha))

    def check_mat(self, cell=10.0, c1="red", c2="cloth", mode="gingham", alpha=1.0):
        """Carreaux de nappe de pizzeria en pixels d'ecran."""
        key = ("check", cell, c1, c2, mode, alpha)
        if key in self.mats:
            return self.mats[key]
        m = new_mat("UI_Carreaux")
        g = G(m)
        out = g.out()
        x, y, _ = g.sep(g.pos())
        su = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", x, 2 * cell)), 0.5)
        sv = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", y, 2 * cell)), 0.5)
        t = g.m("MULTIPLY", g.m("ADD", su, sv), 0.5) if mode == "gingham" else g.m("ABSOLUTE", g.m("SUBTRACT", su, sv))
        e = g.node("ShaderNodeEmission")
        g.put(e.inputs["Color"], g.mixc(t, lin(c2), lin(c1)))
        e.inputs["Strength"].default_value = 1.0
        g.link(e.outputs[0], out.inputs["Surface"])
        self.mats[key] = m
        return m

    def text(self, body, x, y, cap, color=UI_INK, font=None, align="LEFT", alpha=1.0, outline=0.0, ocolor=UI_INK,
             shadow=None, spacing=1.0, weight=0.0, name="UITexte"):
        """Texte ; (x, y) = ligne de base (bord gauche, centre ou bord droit selon align) ; cap = hauteur des capitales (px)."""
        fnt = bpy.data.fonts.load(font or FREDOKA, check_existing=True)
        size = cap / 0.70

        def one(col, a, off, dx, dy):
            cu = bpy.data.curves.new(name, "FONT")
            cu.body = body
            cu.font = fnt
            cu.size = size
            cu.align_x = align
            cu.align_y = "BOTTOM_BASELINE"
            cu.space_character = spacing
            cu.offset = off
            cu.materials.append(self.mat(col, a))
            o = bpy.data.objects.new(name, cu)
            self.sc.collection.objects.link(o)
            self.z += 0.01
            o.location = (x + dx, -(y + dy), self.z)
            self.objs.append(o)
            return o

        if shadow:
            one(UI_INK, shadow[2], weight + outline, shadow[0], shadow[1])
        if outline > 0:
            one(ocolor, 1.0, weight + outline, 0.0, 0.0)
        return one(color, alpha, weight, 0.0, 0.0)

    def seg7(self, text, x, y, h, on=UI_INK, off=None, slant=0.10, thick=0.15, w_ratio=0.52, dry=False, name="UISeg"):
        """Chiffres 7 segments a segments hexagonaux (LCD de calculette). (x, y) = coin haut gauche. Renvoie la largeur."""
        t = h * thick
        w = h * w_ratio
        gp = t * 0.22
        base = y + h
        pon, poff = [], []

        def sh(px, py):
            return (px + (base - py) * slant, py)

        def hseg(cx, cy, L):
            x0, x1 = cx - L / 2, cx + L / 2
            return [sh(*p) for p in ((x0, cy), (x0 + t / 2, cy - t / 2), (x1 - t / 2, cy - t / 2), (x1, cy), (x1 - t / 2, cy + t / 2), (x0 + t / 2, cy + t / 2))]

        def vseg(cx, cy, L):
            y0, y1 = cy - L / 2, cy + L / 2
            return [sh(*p) for p in ((cx, y0), (cx + t / 2, y0 + t / 2), (cx + t / 2, y1 - t / 2), (cx, y1), (cx - t / 2, y1 - t / 2), (cx - t / 2, y0 + t / 2))]

        cx_ = x
        for ch in text:
            if ch == " ":
                cx_ += h * 0.30
                continue
            if ch in ",.":
                d = t * 1.15
                bx = cx_ - h * 0.17
                pon.append([sh(*p) for p in ((bx, base - d), (bx + d, base - d), (bx + d, base), (bx, base))])
                if ch == ",":
                    pon.append([sh(*p) for p in ((bx + d * 0.3, base), (bx + d, base), (bx + d * 0.15, base + d * 0.95), (bx - d * 0.35, base + d * 0.95))])
                cx_ += h * 0.10
                continue
            lit = SEG7.get(ch, "")
            xl, xr = cx_ + t / 2, cx_ + w - t / 2
            yt, ym, yb = y + t / 2, y + h / 2, y + h - t / 2
            segs = {"a": hseg((xl + xr) / 2, yt, xr - xl - 2 * gp), "g": hseg((xl + xr) / 2, ym, xr - xl - 2 * gp),
                    "d": hseg((xl + xr) / 2, yb, xr - xl - 2 * gp),
                    "f": vseg(xl, (yt + ym) / 2, ym - yt - 2 * gp), "b": vseg(xr, (yt + ym) / 2, ym - yt - 2 * gp),
                    "e": vseg(xl, (ym + yb) / 2, yb - ym - 2 * gp), "c": vseg(xr, (ym + yb) / 2, yb - ym - 2 * gp)}
            for sname, pts in segs.items():
                (pon if sname in lit else poff).append(pts)
            cx_ += w + h * 0.24
        width = cx_ - x - h * 0.24
        if dry:
            return width
        for lst, col in ((poff, off), (pon, on)):
            if not lst or col is None:
                continue
            bm = bmesh.new()
            for pts in lst:
                bm.faces.new([bm.verts.new((px, -py, 0.0)) for px, py in pts])
            self._add(name, bm, self.mat(col))
        return width

    # --- composants
    def panel(self, x, y, w, h, r=18, fill="beige_light", outline=4, shadow=(10, 12, 0.35), sheen=True, name="UIPanneau"):
        """Panneau de plastique beige : ombre franche, contour encre, liseré clair en haut."""
        if shadow:
            self.rrect(x - outline + shadow[0], y - outline + shadow[1], w + 2 * outline, h + 2 * outline, r + outline, UI_INK, shadow[2], name=name + "Ombre")
        if outline:
            self.rrect(x - outline, y - outline, w + 2 * outline, h + 2 * outline, r + outline, UI_INK, name=name + "Contour")
        o = self.rrect(x, y, w, h, r, fill, name=name)
        if sheen:
            self.rrect(x + r * 0.6, y + 4, w - r * 1.2, 4, 2, "#FFFFFF", 0.45, name=name + "Liseré")
            self.rrect(x + r * 0.6, y + h - 8, w - r * 1.2, 4, 2, "beige_shade", 0.8, name=name + "Bas")
        return o

    def inset(self, x, y, w, h, r=10, fill="#14200F", lip="beige_shade"):
        """Creux (fenetre d'afficheur) : bord sombre en haut, clair en bas."""
        self.rrect(x - 3, y - 3, w + 6, h + 6, r + 3, lip)
        self.rrect(x - 3, y - 3, w + 6, h + 3, r + 3, "#5E574B")
        return self.rrect(x, y, w, h, r, fill)

    def label(self, text, x, y, cap=16, fill="cloth", ink="red", outline=3, pad=(12, 7), align="LEFT", font=None, r=None):
        """Etiquette de pizzeria (fond nappe, lettres rouges, contour encre). (x, y) = coin haut gauche (ou centre haut)."""
        wtxt = self.measure(text, cap, font)
        w = wtxt + 2 * pad[0]
        h = cap + 2 * pad[1]
        if align == "CENTER":
            x -= w / 2
        self.rrect(x - outline, y - outline, w + 2 * outline, h + 2 * outline, (r if r is not None else h / 2) + outline, UI_INK)
        self.rrect(x, y, w, h, r if r is not None else h / 2, fill)
        self.text(text, x + w / 2, y + pad[1] + cap, cap, ink, font=font, align="CENTER")
        return (x, y, w, h)

    def measure(self, text, cap, font=None):
        """Largeur approchee d'un texte (Fredoka Bold) en pixels."""
        adv = {"i": 0.27, "l": 0.27, "I": 0.30, "j": 0.28, "t": 0.38, "f": 0.38, "r": 0.42, " ": 0.26, ".": 0.26, ",": 0.26,
               "'": 0.22, "’": 0.22, ":": 0.27, "!": 0.29, "1": 0.45, "M": 0.86, "W": 0.92, "m": 0.88, "w": 0.80, "Q": 0.76, "O": 0.75}
        k = 0.0
        for ch in text:
            if ch in adv:
                k += adv[ch]
            elif ch.isupper():
                k += 0.66
            elif ch.isdigit():
                k += 0.58
            else:
                k += 0.56
        return k * cap / 0.70

    def keycap(self, x, y, w, h, label, top="beige_light", skirt="beige_shade", ink=UI_INK, cap=24, legend=None, r=14, depth=10,
               outline=4, shadow=0.3, font=None, glow=None):
        """Bouton en touche de clavier : jupe sombre visible dessous, dessus clair, reflet de plastique, legende en coin."""
        if glow:
            self.rrect(x - outline - 7, y - outline - 7, w + 2 * outline + 14, h + depth + 2 * outline + 14, r + outline + 7, glow, 0.55)
        if shadow:
            self.rrect(x - outline + 8, y - outline + 10, w + 2 * outline, h + depth + 2 * outline, r + outline, UI_INK, shadow)
        self.rrect(x - outline, y - outline, w + 2 * outline, h + depth + 2 * outline, r + outline, UI_INK)
        self.rrect(x, y, w, h + depth, r, skirt)
        self.rrect(x, y, w, h, r, top)
        self.rrect(x + 6, y + 4, w - 12, h * 0.36, max(2, r - 6), "#FFFFFF", 0.22)
        self.text(label, x + w / 2.0, y + h / 2.0 + cap / 2.0, cap, ink, font=font, align="CENTER")
        if legend:
            self.text(legend, x + 12, y + 8 + cap * 0.42, cap * 0.42, ink, font=font, align="LEFT", alpha=0.7)

    def window(self, x, y, w, h, title, bar="check", r=22, outline=5, bar_h=58, fill="beige_light", title_ink="red", status=None):
        """Fenetre maison : barre de titre a carreaux (ou unie), etiquette de titre, voyant d'etat a droite."""
        self.panel(x, y, w, h, r, fill, outline, (14, 16, 0.4), sheen=False)
        if bar == "check":
            self.rrect(x, y, w, bar_h, r, mat=self.check_mat(9.0), corners=(1, 1, 0, 0), name="UIBarre")
        else:
            self.rrect(x, y, w, bar_h, r, bar, corners=(1, 1, 0, 0), name="UIBarre")
        self.rrect(x, y + bar_h - 1, w, outline, 0, UI_INK)
        self.label(title, x + 18, y + 12, cap=bar_h - 38, ink=title_ink, pad=(14, 8))
        if status:
            txt, col = status
            sw = self.measure(txt, 13) + 46
            sx = x + w - sw - 18
            self.rrect(sx - 3, y + 13, sw + 6, bar_h - 26 + 6, (bar_h - 20) / 2, UI_INK)
            self.rrect(sx, y + 16, sw, bar_h - 26, (bar_h - 26) / 2, "#22201C")
            self.circle(sx + 17, y + bar_h / 2 - 0.5, 6.5, col)
            self.circle(sx + 17, y + bar_h / 2 - 0.5, 11, col, 0.25)
            self.text(txt, sx + 31, y + bar_h / 2 + 6.5, 13, col, align="LEFT")
        self.rrect(x + r * 0.6, y + h - 8, w - r * 1.2, 4, 2, "beige_shade", 0.8, name="UIBas")

    def screen(self, x, y, w, h, material, r=10, bezel="beige", outline=4):
        """Petit ecran cathodique d'interface (portrait de RITA) : coque beige, dalle a coins arrondis."""
        pad = 9
        self.rrect(x - pad - outline, y - pad - outline, w + 2 * (pad + outline), h + 2 * (pad + outline), r + pad + outline, UI_INK)
        self.rrect(x - pad, y - pad, w + 2 * pad, h + 2 * pad, r + pad, bezel)
        self.rrect(x - 2, y - 2, w + 4, h + 4, r + 2, "#3A362F")
        return self.rrect(x, y, w, h, r, mat=material, uv=True, name="UIEcran")

    def mark(self):
        return len(self.objs)

    def rotate(self, mark, cx, cy, deg):
        """Tourne (sens horaire a l'ecran) les elements crees depuis mark autour de (cx, cy)."""
        R = Matrix.Translation((cx, -cy, 0.0)) @ Matrix.Rotation(math.radians(-deg), 4, "Z") @ Matrix.Translation((-cx, cy, 0.0))
        for o in self.objs[mark:]:
            o.matrix_basis = R @ o.matrix_basis

    def render_over(self, src, dst):
        layer = os.path.splitext(dst)[0] + "_ui.png"
        self.sc.render.filepath = layer
        bpy.ops.render.render(write_still=True, scene=self.sc.name)
        overlay(src, layer, dst)
        if A("keep_layers", "0") != "1":
            os.remove(layer)
        print("UI", dst)


# ------------------------------------------------------------------ camera et coordonnees d'ecran
class Cam:
    def __init__(self, loc, target, lens=35.0, roll=0.0, shift=(0.0, 0.0), clip=0.02):
        self.ob = kit.camera(loc, target, lens=lens, shift=shift)
        self.ob.data.clip_start = clip
        if roll:
            q = self.ob.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(roll))
            self.ob.rotation_euler = q.to_euler()
        bpy.context.view_layer.update()
        self.lens = lens
        self.update()

    def update(self):
        bpy.context.view_layer.update()
        CM = self.ob.matrix_world.copy()
        self.C = CM.translation.copy()
        self.X = (CM.to_3x3() @ Vector((1, 0, 0))).normalized()
        self.Y = (CM.to_3x3() @ Vector((0, 1, 0))).normalized()
        self.Z = (CM.to_3x3() @ Vector((0, 0, 1))).normalized()
        sc = bpy.context.scene
        self.aspect = sc.render.resolution_y / sc.render.resolution_x
        self.tanh = 18.0 / self.ob.data.lens
        self.tanv = self.tanh * self.aspect

    def at(self, sx, sy, depth):
        """Point du monde a la position d'ecran (sx, sy en 0-1, origine en bas a gauche) et a la profondeur donnee."""
        sx = sx - self.ob.data.shift_x
        sy = sy - self.ob.data.shift_y / self.aspect
        return self.C + depth * (-self.Z + self.X * (2 * sx - 1) * self.tanh + self.Y * (2 * sy - 1) * self.tanv)

    def scr(self, p):
        v = world_to_camera_view(bpy.context.scene, self.ob, Vector(p))
        return (round(v.x, 3), round(v.y, 3), round(v.z, 2))

    def facing(self, pos, xtilt=0.0):
        """Matrice d'un objet plan (XZ) tourne vers la camera."""
        toward = (self.C - Vector(pos)).normalized()
        return frame_matrix(pos, self.X, toward)


# ================================================================== suite : planches 05 a 08
# ------------------------------------------------------------------ petite informatique empilable
def tower(name="Tour", w=0.19, h=0.42, d=0.44, seg="66", body="beige", detail=True):
    """Mini-tour beige 1998 debout (face vers -Y, base z=0) : baies 5,25, disquette, afficheur 7 segments, gros bouton,
    voyants, aerations. Un seul objet fige (pret pour scatter)."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, h / 2), (w, d, h), 0)
    sh = mesh_obj(name + "Coque", bm, [M(body)])
    rounded(sh, min(w, h) * 0.07, 3, 40)
    parts = [sh]
    if detail:
        bm = bmesh.new()
        yf = -d / 2
        for k in range(2):
            zz = h * (0.86 - k * 0.1)
            bm_box(bm, (0, yf - 0.003, zz), (w * 0.8, 0.006, h * 0.085), 1)
            bm_box(bm, (0, yf - 0.007, zz - h * 0.02), (w * 0.62, 0.004, 0.004), 2)
        bm_box(bm, (0, yf - 0.003, h * 0.66), (w * 0.5, 0.006, h * 0.06), 1)
        bm_box(bm, (-w * 0.04, yf - 0.007, h * 0.665), (w * 0.38, 0.004, 0.004), 2)
        bm_box(bm, (0, yf - 0.004, h * 0.52), (w * 0.5, 0.008, h * 0.07), 3)
        bm_seven_seg(bm, seg, (0, yf - 0.0085, h * 0.52), h * 0.045, 4, 3, depth=0.002)
        bm_cyl(bm, (0, yf - 0.008, h * 0.36), w * 0.13, 0.014, axis="y", verts=24, mat=0)
        bm_cyl(bm, (0, yf - 0.016, h * 0.36), w * 0.1, 0.01, axis="y", verts=24, mat=1)
        bm_box(bm, (-w * 0.25, yf - 0.004, h * 0.43), (0.01, 0.006, 0.006), 5)
        bm_box(bm, (w * 0.25, yf - 0.004, h * 0.43), (0.01, 0.006, 0.006), 6)
        for k in range(5):
            bm_box(bm, (0, yf - 0.002, h * 0.08 + k * h * 0.035), (w * 0.7, 0.004, h * 0.012), 2)
        det = mesh_obj(name + "Facade", bm, [M("beige_shade"), M("beige_light"), M("slot"), M("seg_off"), M("seg_on"), M("led_g"), M("led_a")])
        parts.append(det)
    return join(parts, name)


def crt_proto(name="EcranProto", sw=0.3, screen=None, body="beige", stand=True):
    """Ecran cathodique fige en un seul objet (pour scatter). Renvoie (objet, info)."""
    root, info = crt(name, sw=sw, screen=screen, body=body, stand=stand)
    bpy.context.view_layer.update()
    return join(flatten(root), name), info


def kb_proto(name="ClavierProto"):
    """Clavier sans legendes, fige en un objet."""
    root = keyboard(name, legends=False)
    bpy.context.view_layer.update()
    return join(flatten(root), name)


def kraft(name="Carton", hexc="#B98C5A"):
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.obj()
    base = lin(hexc)
    n1 = g.noise(p, scale=9.0, detail=3.0)
    col = g.mixc(g.smooth(n1, 0.35, 0.7), scale3(base, 0.86), base)
    x, y, z = g.sep(p)
    flute = g.m("MULTIPLY", g.m("ADD", g.m("SINE", g.m("MULTIPLY", x, 1250.0)), 1.0), 0.5)
    col = g.mixc(g.m("MULTIPLY", flute, 0.06), col, scale3(base, 0.7))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.2
    return m


def sign_board(name, w, h, lines, tsize, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), board="kraft", ink="ink", font=None,
               gap=1.25, tilt=0.0, thick=0.006, colors=None):
    """Pancarte (carton ou panneau) ecrite : plan XZ face a -Y, origine au centre. colors : une couleur par ligne."""
    root = empty(name, loc, parent=parent, rot=rot)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (w, thick, h), 0)
    mb = kraft(name + "Carton") if board == "kraft" else (M(board) if board in ("label", "postit", "red", "beige", "beige_light") else flat(name + "Fond", board, 0.6))
    o = mesh_obj(name + "Fond", bm, [mb])
    rounded(o, min(w, h) * 0.02, 2, 40)
    o.parent = root
    n = len(lines)
    for i, ln in enumerate(lines):
        col = (colors[i] if colors else ink)
        mt = M(col) if col in ("ink", "red", "label") else flat(name + "Encre%d" % i, col, 0.5)
        ts = tsize[i] if isinstance(tsize, (list, tuple)) else tsize
        t = text_obj(ln, ts, mt, font=font or FREDOKA, align="CENTER", alignv="CENTER", offset=ts * 0.012, name=name + "Txt", parent=root)
        zz = (n / 2 - i - 0.5) * (tsize[0] if isinstance(tsize, (list, tuple)) else ts) * gap
        t.location = (0, -thick / 2 - 0.0008, zz)
        t.rotation_euler = (math.pi / 2, 0, 0)
    return root


def crate_mat(name, hexc):
    """Cagette en plastique : fentes horizontales sombres (fausses ajours)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    x, y, z = g.sep(g.obj())
    sl = g.m("MULTIPLY", g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", z, 0.045)), 0.55), g.m("GREATER_THAN", z, 0.04))
    sl = g.m("MULTIPLY", sl, g.m("LESS_THAN", g.m("FRACT", g.m("DIVIDE", g.m("ADD", x, y), 0.09)), 0.8))
    g.put(b.inputs["Base Color"], g.mixc(sl, lin(hexc), scale3(lin(hexc), 0.25)))
    b.inputs["Roughness"].default_value = 0.45
    return m


def crate(name="Cagette", w=0.5, d=0.35, h=0.26, color="#2F5FB3"):
    bm = bmesh.new()
    t = 0.014
    bm_box(bm, (0, 0, t / 2), (w, d, t), 0)
    for sx in (-1, 1):
        bm_box(bm, (sx * (w / 2 - t / 2), 0, h / 2), (t, d, h), 0)
    for sy in (-1, 1):
        bm_box(bm, (0, sy * (d / 2 - t / 2), h / 2), (w, t, h), 0)
    ob = mesh_obj(name, bm, [crate_mat(name + "M", color)])
    rounded(ob, 0.004, 2, 40)
    return ob


def pizza_box(name="BoitePizza", s=0.36, open_deg=100.0, slices=5, with_pizza=True):
    """Boite a pizza en carton blanc imprime de carreaux rouges, couvercle ouvert, pizza entamee. Origine au centre du fond."""
    root = empty(name)
    h = 0.04
    m_box = plastic(name + "Carton", "#EFE8D8", rough=0.85, yellow=0.4, grime=0.5, scratch=0.0, grain=1.5)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.002), (s, s, 0.004), 0)
    for sx in (-1, 1):
        bm_box(bm, (sx * (s / 2 - 0.002), 0, h / 2), (0.004, s, h), 0)
    for sy in (-1, 1):
        bm_box(bm, (0, sy * (s / 2 - 0.002), h / 2), (s, 0.004, h), 0)
    o = mesh_obj(name + "Fond", bm, [m_box])
    o.parent = root
    lid = empty(name + "Couvercle", (0, s / 2, h), parent=root, rot=(math.radians(-open_deg), 0, 0))
    bm = bmesh.new()
    bm_box(bm, (0, -s / 2, 0.002), (s, s, 0.004), 0)
    bm_box(bm, (0, -s / 2, 0.0045), (s * 0.86, s * 0.86, 0.001), 1)
    bm_box(bm, (0, -s + 0.002, -h / 2 + 0.004), (s, 0.004, h - 0.006), 0)
    lo = mesh_obj(name + "Couv", bm, [m_box, gingham(name + "Imprime", 0.018, "damier", axes="xy")])
    lo.parent = lid
    if with_pizza:
        rr = random.Random(len(name))
        m_crust = flat(name + "Croute", "#D9A05B", 0.7)
        m_sauce = flat(name + "Sauce", "#C8371F", 0.45, coat=0.4)
        m_cheese = flat(name + "Fromage", "#F2D27A", 0.4, coat=0.3)
        m_pep = flat(name + "Chorizo", "#A8261E", 0.4, coat=0.5)
        R = s * 0.44
        n = 8
        for k in range(slices):
            a0 = 2 * math.pi * k / n
            a1 = 2 * math.pi * (k + 1) / n - 0.02
            bm = bmesh.new()
            ring = []
            for j in range(9):
                a = a0 + (a1 - a0) * j / 8
                ring.append((math.cos(a), math.sin(a)))
            c0 = bm.verts.new((0, 0, 0.006))
            vs = [bm.verts.new((R * c, R * s_, 0.006)) for c, s_ in ring]
            for j in range(8):
                bm.faces.new([c0, vs[j], vs[j + 1]]).material_index = 2
            sl = mesh_obj(name + "Part", bm, [m_crust, m_sauce, m_cheese, m_pep], recalc=False)
            sol = sl.modifiers.new("S", "SOLIDIFY")
            sol.thickness = 0.008
            sol.material_offset_rim = -1
            sl.parent = root
            sl.location = (0, 0, 0.004)
            ca = Vector((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0))
            cr = kit.torus(loc=(0, 0, 0.0), r1=R, r2=0.011, material=m_crust, name=name + "Bord")
            cr.parent = root
            cr.location = (0, 0, 0.012)
            cr.hide_render = k > 0
            for q in range(2):
                pp = ca * R * rr.uniform(0.35, 0.8)
                pp = Matrix.Rotation(rr.uniform(-0.15, 0.15), 3, "Z") @ pp
                pe = kit.cylinder(loc=(pp.x, pp.y, 0.02), r=0.016, depth=0.003, material=m_pep, verts=16, name=name + "Rondelle")
                pe.parent = root
    return root


# ------------------------------------------------------------------ dehors : ciel du soir, bitume, vallee
def world_dusk(stops=None, strength=1.0, sun_dir=(0.6, 0.8, 0.04), sun_col="#FFB070", sun_k=0.6, sun_pow=12.0, light_k=1.0):
    """Ciel de crepuscule en degrade vertical (stops : liste (hauteur 0-1, hex), 0 = horizon) + halo du soleil couche."""
    stops = stops or [(-0.2, "#2B2733"), (0.0, "#FFC07A"), (0.05, "#F49A6E"), (0.16, "#B26F86"), (0.36, "#5B4F88"), (0.7, "#262D59")]
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    pos = [0.5 + 0.5 * s for s, _ in stops]
    els[0].position = pos[0]
    els[0].color = tuple(lin(stops[0][1])) + (1,)
    els[1].position = pos[-1]
    els[1].color = tuple(lin(stops[-1][1])) + (1,)
    for (s, hx), p in zip(stops[1:-1], pos[1:-1]):
        e = els.new(p)
        e.color = tuple(lin(hx)) + (1,)
    # halo du soleil
    dp = nt.nodes.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dp.inputs[0])
    sd = Vector(sun_dir).normalized()
    dp.inputs[1].default_value = tuple(sd)
    mx0 = nt.nodes.new("ShaderNodeMath")
    mx0.operation = "MAXIMUM"
    nt.links.new(dp.outputs["Value"], mx0.inputs[0])
    mx0.inputs[1].default_value = 0.0
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    nt.links.new(mx0.outputs[0], pw.inputs[0])
    pw.inputs[1].default_value = sun_pow
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0])
    mul.inputs[1].default_value = sun_k
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    nt.links.new(mul.outputs[0], add.inputs[0])
    nt.links.new(ramp.outputs["Color"], add.inputs[6])
    add.inputs[7].default_value = tuple(lin(sun_col)) + (1,)
    nt.links.new(add.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    if light_k != 1.0:
        # le ciel reste intact a l'image, mais eclaire moins la scene (crepuscule plus contraste)
        lp = nt.nodes.new("ShaderNodeLightPath")
        mf = nt.nodes.new("ShaderNodeMix")
        mf.data_type = "FLOAT"
        nt.links.new(lp.outputs["Is Camera Ray"], mf.inputs[0])
        mf.inputs[2].default_value = strength * light_k
        mf.inputs[3].default_value = strength
        nt.links.new(mf.outputs[0], bg.inputs["Strength"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


def asphalt(name="Bitume", hexc="#3C3D42", puddles=0.35):
    """Bitume de parking : granulats, taches d'huile, flaques qui refletent le ciel (rugosite basse)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    base = lin(hexc)
    agg = g.noise(p, scale=180.0, detail=2.0)
    col = g.mixc(g.smooth(agg, 0.45, 0.75), scale3(base, 0.8), scale3(base, 1.25))
    patch = g.noise(p, scale=0.35, detail=3.0)
    col = g.mixc(g.m("MULTIPLY", g.smooth(patch, 0.35, 0.65), 0.5), col, scale3(base, 0.72))
    pud = g.smooth(g.noise(p, scale=0.22, detail=2.0, rough=0.4), 0.64 - puddles * 0.1, 0.66 - puddles * 0.1)
    g.put(b.inputs["Base Color"], g.mixc(g.m("MULTIPLY", pud, 0.6), col, scale3(base, 0.45)))
    g.put(b.inputs["Roughness"], g.mixf(pud, g.m("ADD", 0.78, g.m("MULTIPLY", agg, 0.15)), 0.04))
    g.put(b.inputs["Specular IOR Level"], g.mixf(pud, 0.35, 0.8))
    g.link(g.bump(g.m("MULTIPLY", agg, g.m("SUBTRACT", 1.0, pud)), strength=0.35, dist=0.004), b.inputs["Normal"])
    return m


def paint_line(name="Marquage", hexc="#E9E4D4"):
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    wear = g.smooth(g.noise(p, scale=6.0, detail=4.0), 0.42, 0.6)
    g.put(b.inputs["Base Color"], g.mixc(wear, scale3(lin(hexc), 0.35), lin(hexc)))
    b.inputs["Roughness"].default_value = 0.6
    g.put(b.inputs["Alpha"], g.mixf(wear, 0.0, 1.0))
    m.surface_render_method = "DITHERED"
    return m


def window_mat(name, wall="#B8AE98", glow="#9CFF8A", strength=6.0, rows=3, cell=(6.0, 4.2), p_on=0.7, warm="#FFD9A0", roof=None, zbase=0.0):
    """Facade de hall de serveurs vue de loin : bandeaux de fenetres allumees (vert phosphore ou chaud), damier rouge en
    acrotere. Coordonnees objet (metres, origine au centre du hall, base z=0)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    x, y, z = g.sep(p)
    z = g.m("SUBTRACT", z, zbase)
    hx = g.m("ADD", x, y)
    fx = g.m("FRACT", g.m("DIVIDE", hx, cell[0]))
    fz = g.m("FRACT", g.m("DIVIDE", z, cell[1]))
    win = g.m("MULTIPLY", g.m("MULTIPLY", g.m("GREATER_THAN", fx, 0.18), g.m("LESS_THAN", fx, 0.82)),
              g.m("MULTIPLY", g.m("GREATER_THAN", fz, 0.35), g.m("LESS_THAN", fz, 0.75)))
    lvl = g.m("FLOOR", g.m("DIVIDE", z, cell[1]))
    win = g.m("MULTIPLY", win, g.m("MULTIPLY", g.m("GREATER_THAN", lvl, 0.5), g.m("LESS_THAN", lvl, rows + 0.5)))
    h = g.wn(g.comb(g.m("FLOOR", g.m("DIVIDE", hx, cell[0])), lvl, 1.3))
    on = g.m("LESS_THAN", h, p_on)
    warmk = g.m("GREATER_THAN", h, p_on * 0.8)
    ecol = g.mixc(warmk, lin(glow), lin(warm))
    g.put(b.inputs["Base Color"], g.mixc(win, lin(wall), (0.02, 0.025, 0.02)))
    b.inputs["Roughness"].default_value = 0.8
    g.put(b.inputs["Emission Color"], ecol)
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", win, on), strength))
    return m


def hyperboloid(name="TourRefroidissement", H=130.0, r_base=55.0, r_throat=32.0, z_throat=0.75, seg=56, rings=24, mat=None):
    """Tour de refroidissement (hyperboloide de revolution), ouverte en haut. Base z=0."""
    zw = H * z_throat
    c = zw / math.sqrt((r_base / r_throat) ** 2 - 1.0)
    bm = bmesh.new()
    rows = []
    for j in range(rings + 1):
        z = H * j / rings
        r = r_throat * math.sqrt(1.0 + ((z - zw) / c) ** 2)
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for j in range(rings):
        for i in range(seg):
            bm.faces.new([rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i]])
    ob = mesh_obj(name, bm, [mat] if mat else [], recalc=True)
    smooth_all(ob)
    sol = ob.modifiers.new("S", "SOLIDIFY")
    sol.thickness = 1.2
    return ob


def tower_concrete(name="BetonTour", hexc="#B9B1A1", H=130.0):
    """Beton de tour de refroidissement : coulures verticales, bandes rouges et blanches au sommet (balisage)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.obj()
    x, y, z = g.sep(p)
    ang = g.node("ShaderNodeMath", operation="ARCTAN2")
    g.put(ang.inputs[0], y)
    g.put(ang.inputs[1], x)
    streak = g.noise(g.comb(g.m("MULTIPLY", ang.outputs[0], 18.0), g.m("MULTIPLY", z, 0.02), 0.0), scale=3.0, detail=3.0)
    col = g.mixc(g.smooth(streak, 0.4, 0.7), scale3(lin(hexc), 0.8), lin(hexc))
    zt = g.m("DIVIDE", z, H)
    band = g.m("MULTIPLY", g.m("GREATER_THAN", zt, 0.82), g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", z, H * 0.06)), 0.5))
    col = g.mixc(band, col, lin("#C8283A"))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.9
    return m


def steam_puffs(base, n=14, seed=1, r0=18.0, grow=1.12, rise=(0.0, 0.0, 22.0), drift=(9.0, 2.0, 0.0), mat=None, name="Vapeur"):
    """Panache de vapeur en boules (style jouet) : icospheres deformees qui montent, grossissent et derivent."""
    rr = random.Random(seed)
    mat = mat or steam_mat()
    proto = kit.sphere(r=1.0, material=mat, segments=24, name=name + "Proto")
    d = proto.modifiers.new("D", "DISPLACE")
    t = bpy.data.textures.new(name + "Tex", "CLOUDS")
    t.noise_scale = 0.55
    d.texture = t
    d.strength = 0.22
    d.texture_coords = "OBJECT"
    apply_all(proto)
    smooth_all(proto)
    pts, rots, scl = [], [], []
    p = Vector(base)
    r = r0
    for i in range(n):
        p = p + Vector(rise) * (0.7 + 0.5 * rr.random()) + Vector(drift) * (i / n) * (0.6 + 0.8 * rr.random())
        for k in range(2):
            off = Vector((rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), rr.uniform(-0.3, 0.3))) * r
            pts.append(tuple(p + off))
            rots.append((rr.uniform(0, 6.3), rr.uniform(0, 6.3), rr.uniform(0, 6.3)))
            s = r * rr.uniform(0.75, 1.1)
            scl.append((s, s, s * 0.85))
        r *= grow
    return kit.scatter(proto, pts, rots, scl, name=name)


def steam_mat(name="VapeurM", hexc="#E9E1D8", alpha=0.92, glow="#FFC7B0", glow_k=0.0, z_lo=0.0, z_hi=300.0, low="#8C8FA8"):
    """Vapeur en boules : blanc casse, bas bleute, haut rosi par le couchant (emission douce = diffusion vers l'avant)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    z = g.sep(g.pos())[2]
    t = g.smooth(z, z_lo, z_hi)
    g.put(b.inputs["Base Color"], g.mixc(t, lin(low), lin(hexc)))
    if glow_k > 0:
        g.put(b.inputs["Emission Color"], lin(glow))
        g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("ADD", g.m("MULTIPLY", t, 0.8), 0.2), glow_k))
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        m.surface_render_method = "DITHERED"
    return m


def post_sky(bloom=0.45, threshold=1.0, vignette=0.2, mist=None):
    """Comme post(), mais la brume de profondeur epargne le ciel (le degrade du crepuscule reste intact)."""
    sc = bpy.context.scene
    g = bpy.data.node_groups.new("CompCiel", "CompositorNodeTree")
    sc.compositing_node_group = g
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    last = rl.outputs["Image"]
    if mist:
        bpy.context.view_layer.use_pass_mist = True
        ms = sc.world.mist_settings
        ms.start = mist.get("start", 10.0)
        ms.depth = mist.get("depth", 200.0)
        ms.falloff = mist.get("falloff", "QUADRATIC")
        lt = g.nodes.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        g.links.new(rl.outputs["Mist"], lt.inputs[0])
        lt.inputs[1].default_value = 0.9995
        mul = g.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        g.links.new(rl.outputs["Mist"], mul.inputs[0])
        mul.inputs[1].default_value = mist.get("amount", 0.7)
        mul2 = g.nodes.new("ShaderNodeMath")
        mul2.operation = "MULTIPLY"
        g.links.new(mul.outputs[0], mul2.inputs[0])
        g.links.new(lt.outputs[0], mul2.inputs[1])
        mx = g.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        g.links.new(mul2.outputs[0], mx.inputs[0])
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
        gl.inputs["Threshold"].default_value = float(A("thr", str(threshold)))
        gl.inputs["Strength"].default_value = float(A("bloom", str(bloom)))
        g.links.new(last, gl.inputs["Image"])
        last = gl.outputs["Image"]
    vignette = float(A("vig", str(vignette)))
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


# ------------------------------------------------------------------ la camionnette du revendeur
def van(name="Camionnette", open_deg=112.0, lettering=("PIÈCES D'OCCASION", "RACHAT · REVENTE")):
    """Fourgon tole des annees 90 (generique, pas de marque) : caisse haute arrondie creme a bande rouge, portes arriere
    ouvertes, cabine a pare-brise incline, roues rentrees sous la caisse (allure de jouet). Avant vers +Y, arriere ouvert
    vers -Y, sol z=0. Renvoie (root, info) ; info : dimensions de la soute pour la remplir."""
    root = empty(name)
    W, Y0, Y1, Z0, Z1 = 1.96, -2.55, 0.85, 0.55, 2.3
    paint = plastic(name + "Peinture", "#E7DFCB", rough=0.36, yellow=0.4, grime=0.7, scratch=0.65, coat=0.45)
    inner = plastic(name + "Interieur", "#A9A08A", rough=0.7, yellow=0.2, grime=0.8, scratch=0.4)
    dark = flat(name + "Noir", "#262523", 0.7)
    glass_ = flat(name + "Vitre", "#1A2026", 0.06, coat=1.0, spec=0.9)
    red_ = M("red")
    # soute ouverte a l'arriere
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * W, Y0 + (v.co.y + 0.5) * (Y1 - Y0), Z0 + (v.co.z + 0.5) * (Z1 - Z0)))
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y < -0.9], context="FACES_ONLY")
    box = mesh_obj(name + "Soute", bm, [paint, inner], recalc=False)
    rounded(box, 0.11, 4, 40)
    so = box.modifiers.new("Epaisseur", "SOLIDIFY")
    so.thickness = 0.045
    so.offset = -1.0
    so.material_offset = 1
    so.material_offset_rim = 0
    box.parent = root
    # cabine (profil extrude)
    prof = [(Y1 - 0.05, Z0 - 0.07), (Y1 + 1.55, Z0 - 0.07), (Y1 + 1.55, 1.22), (Y1 + 1.08, 1.36), (Y1 + 0.62, 2.12), (Y1 - 0.05, 2.12)]
    bm = bmesh.new()
    a = [bm.verts.new((-W / 2, y, z)) for y, z in prof]
    b_ = [bm.verts.new((W / 2, y, z)) for y, z in prof]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b_)
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new([a[i], a[j], b_[j], b_[i]])
    cab = mesh_obj(name + "Cabine", bm, [paint])
    rounded(cab, 0.12, 4, 35)
    cab.parent = root
    # vitres de cabine, calandre, phares
    bm = bmesh.new()
    def quad(p0, p1, p2, p3, mi):
        f = bm.faces.new([bm.verts.new(p0), bm.verts.new(p1), bm.verts.new(p2), bm.verts.new(p3)])
        f.material_index = mi
    yb, zb, yt, zt = Y1 + 1.06, 1.42, Y1 + 0.66, 2.04
    n_ = Vector((0, 0.84 - 0.06, 0.76 - 0.06)).normalized()
    for s in (-1, 1):
        x0 = s * (W / 2 + 0.004)
        quad((x0, Y1 + 0.12, 1.42), (x0, Y1 + 0.98, 1.42), (x0, Y1 + 0.64, 2.0), (x0, Y1 + 0.12, 2.0), 0)
    quad((-W / 2 + 0.12, yb + 0.012, zb), (W / 2 - 0.12, yb + 0.012, zb), (W / 2 - 0.14, yt + 0.012, zt), (-W / 2 + 0.14, yt + 0.012, zt), 0)
    glz = mesh_obj(name + "Vitres", bm, [glass_], recalc=False)
    glz.parent = root
    # bande rouge le long de la caisse, pare-chocs, feux, chassis, roues
    bm = bmesh.new()
    for s in (-1, 1):
        bm_box(bm, (s * (W / 2 + 0.006), (Y0 + Y1 + 1.5) / 2, 1.0), (0.008, Y1 + 1.5 - Y0 - 0.25, 0.12), 0)
    bm_box(bm, (0, Y0 - 0.07, 0.5), (W + 0.05, 0.18, 0.17), 1)
    bm_box(bm, (0, Y1 + 1.6, 0.6), (W + 0.05, 0.16, 0.2), 1)
    bm_box(bm, (0, (Y0 + Y1 + 1.5) / 2, 0.36), (W - 0.24, Y1 + 1.4 - Y0, 0.3), 1)
    for s in (-1, 1):
        bm_box(bm, (s * (W / 2 - 0.07), Y0 - 0.012, 1.02), (0.09, 0.03, 0.36), 2)
        bm_box(bm, (s * (W / 2 - 0.07), Y0 - 0.012, 0.8), (0.09, 0.03, 0.08), 3)
        bm_box(bm, (s * (W / 2 - 0.13), Y1 + 1.66, 0.95), (0.32, 0.03, 0.14), 4)
    bm_box(bm, (0, Y1 + 1.665, 0.95), (0.7, 0.02, 0.18), 1)
    bm_box(bm, (0, Y0 - 0.17, 0.6), (0.52, 0.012, 0.12), 5)
    trim = mesh_obj(name + "Garnitures", bm, [red_, dark, emit(name + "Feu", "#FF2A2A", 6.0), emit(name + "Clignotant", "#FF9A1A", 14.0),
                                              flat(name + "Phare", "#E8E6DC", 0.1, emission="#FFF2D0", strength=0.5), flat(name + "Plaque", "#F2EFE6", 0.4)])
    rounded(trim, 0.012, 2, 40)
    trim.parent = root
    pl = text_obj("OCCAZ 98", 0.07, M("ink"), font=MONO, parent=root, loc=(0, Y0 - 0.177, 0.6), rot=(math.pi / 2, 0, 0), offset=0.003)
    tire = flat(name + "Pneu", "#1E1D1C", 0.85)
    hub = flat(name + "Jante", "#CDC8BC", 0.3, metal=0.7)
    for (x, y) in ((-0.8, -1.7), (0.8, -1.7), (-0.8, Y1 + 0.9), (0.8, Y1 + 0.9)):
        t = kit.cylinder(loc=(x, y, 0.35), r=0.35, depth=0.26, rot=(0, math.pi / 2, 0), material=tire, verts=36, name=name + "Pneu")
        rounded(t, 0.06, 3, 30)
        t.parent = root
        hb = kit.cylinder(loc=(x + (0.131 if x > 0 else -0.131), y, 0.35), r=0.19, depth=0.012, rot=(0, math.pi / 2, 0), material=hub, verts=28, name=name + "Enjoliveur")
        hb.parent = root
    # cadre arriere
    bm = bmesh.new()
    bm_ring(bm, (0, Y0 + 0.02, (Z0 + Z1) / 2), (W + 0.01, Z1 - Z0 + 0.01), (W - 0.13, Z1 - Z0 - 0.13), 0.06, 0)
    fr = mesh_obj(name + "Cadre", bm, [paint])
    rounded(fr, 0.02, 2, 40)
    fr.parent = root
    # portes arriere ouvertes
    dw, dh = W / 2 - 0.015, Z1 - Z0 - 0.04
    doors = []
    for s in (-1, 1):
        hinge = empty(name + "Charniere", (s * W / 2, Y0 - 0.035, Z0 + 0.02), parent=root, rot=(0, 0, s * math.radians(open_deg)))
        bm = bmesh.new()
        bm_box(bm, (-s * dw / 2, 0, dh / 2), (dw, 0.05, dh), 0)
        d = mesh_obj(name + "Porte", bm, [paint])
        rounded(d, 0.03, 3, 40)
        d.parent = hinge
        bm = bmesh.new()
        bm_box(bm, (-s * dw / 2, -0.026, dh * 0.78), (dw * 0.72, 0.004, dh * 0.3), 0)
        bm_box(bm, (-s * dw / 2, 0.026, dh * 0.5), (dw * 0.86, 0.004, dh * 0.9), 1)
        bm_box(bm, (-s * (dw - 0.08), -0.04, dh * 0.45), (0.04, 0.03, 0.16), 2)
        bm_box(bm, (-s * dw / 2, -0.027, 0.47), (dw, 0.004, 0.12), 3)
        dd = mesh_obj(name + "PorteDetails", bm, [glass_, inner, dark, red_])
        dd.parent = hinge
        doors.append(hinge)
    # galerie de toit
    bm = bmesh.new()
    for s in (-1, 1):
        bm_box(bm, (s * 0.8, (Y0 + Y1) / 2, Z1 + 0.09), (0.04, Y1 - Y0 - 0.2, 0.04), 0)
        for k in range(4):
            bm_box(bm, (s * 0.8, Y0 + 0.2 + k * (Y1 - Y0 - 0.4) / 3, Z1 + 0.04), (0.04, 0.04, 0.09), 0)
    for k in range(4):
        bm_box(bm, (0, Y0 + 0.2 + k * (Y1 - Y0 - 0.4) / 3, Z1 + 0.11), (1.64, 0.04, 0.03), 0)
    gal = mesh_obj(name + "Galerie", bm, [M("steel")])
    gal.parent = root
    # lettrage peint a la main sur le flanc droit
    if lettering:
        for i, (txt, sz) in enumerate(zip(lettering, (0.2, 0.12))):
            t = text_obj(txt, sz, red_ if i == 0 else M("ink"), font=FREDOKA, parent=root, loc=(W / 2 + 0.012, (Y0 + Y1) / 2 - 0.1, 1.62 - i * 0.24),
                         rot=(math.pi / 2, 0, math.pi / 2), offset=sz * 0.02, extrude=0.002)
    info = dict(W=W, Y0=Y0, Y1=Y1, Z0=Z0, Z1=Z1, doors=doors)
    return root, info


# ------------------------------------------------------------------ le revendeur
def dealer(name="Revendeur", open_deg=105.0, head_k=1.18):
    """Le revendeur de pieces d'occasion : petit, rond, moustachu, lunettes noires et casquette plate, long impermeable
    beige ouvert sur une doublure rouge ou pendent barrettes, puces et une carte 3D (le vendeur de montres a la sauvette).
    Figurine en formes simples, lisible en silhouette. Origine aux pieds, face vers -Y. Renvoie (root, info)."""
    root = empty(name)
    m_skin = kit.mat(name + "Peau", lin("#E2A27C"), 0.5, sss=0.15)
    m_nose = kit.mat(name + "Nez", lin("#D9806A"), 0.42, sss=0.15)
    m_coat = plastic(name + "Imper", "#A38C5C", rough=0.72, yellow=0.1, grime=0.45, scratch=0.0, grain=2.5)
    m_lin = flat(name + "Doublure", "#D42A3C", 0.28, coat=0.6)
    m_lin.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.6
    m_pant = plastic(name + "Pantalon", "#3A3F48", rough=0.9, yellow=0.0, grime=0.3, scratch=0.0, grain=2.0)
    m_shirt = plastic(name + "Marcel", "#EEE6D2", rough=0.85, yellow=0.45, grime=0.35, scratch=0.0, grain=2.0)
    m_shoe = plastic(name + "Basket", "#F1ECE2", rough=0.5, yellow=0.25, grime=0.5, scratch=0.2)
    m_hair = flat(name + "Moustache", "#3A2A20", 0.8)
    m_glass = flat(name + "Lunettes", "#0D0E11", 0.06, coat=1.0, spec=0.9)
    m_cap = plastic(name + "Casquette", "#46513F", rough=0.85, yellow=0.0, grime=0.3, scratch=0.0, grain=3.0)

    def sph(c, r, sc, mat, nm, parent=None):
        o = kit.sphere(loc=c, r=r, scale=sc, material=mat, segments=40, name=name + nm)
        o.parent = parent or root
        return o

    # jambes et baskets
    for s in (-1, 1):
        o = tube((s * 0.12, 0.0, 0.86), (s * 0.16, -0.02, 0.1), 0.1, 0.075, m_pant, name + "Jambe", verts=24)
        smooth_all(o)
        o.parent = root
        bm = bmesh.new()
        bm_box(bm, (0, -0.05, 0.065), (0.15, 0.31, 0.13), 0)
        bm_box(bm, (0, -0.05, 0.018), (0.158, 0.318, 0.036), 1)
        sh = mesh_obj(name + "Basket", bm, [m_shoe, M("red")])
        rounded(sh, 0.04, 3, 40)
        sh.location = (s * 0.17, -0.02, 0.0)
        sh.rotation_euler = (0, 0, s * math.radians(14))
        sh.parent = root
    # corps : buste en poire, gros ventre en marcel
    sph((0, 0.0, 1.16), 1.0, (0.3, 0.26, 0.44), m_shirt, "Buste")
    sph((0, -0.07, 1.0), 0.3, (1.0, 1.0, 0.95), m_shirt, "Ventre")
    ch = kit.torus(loc=(0, -0.07, 1.47), r1=0.11, r2=0.008, material=M("gold"), name=name + "Chaine")
    ch.rotation_euler = (math.radians(62), 0, 0)
    ch.parent = root
    # impermeable : surface de revolution ouverte devant, pan droit ouvert (charniere sur le flanc)
    prof = [(1.53, 0.17), (1.47, 0.33), (1.36, 0.37), (1.16, 0.38), (0.96, 0.37), (0.7, 0.39), (0.42, 0.44)]
    a0, a1 = math.radians(-70), math.radians(252)
    ah = math.radians(150)
    beta = math.radians(-open_deg)
    na = 72

    def coat_pt(alpha, z, r):
        p = Vector((r * math.cos(alpha), 0.86 * r * math.sin(alpha), z))
        if alpha > ah:
            t = min(1.0, (alpha - ah) / math.radians(30))
            t = t * t * (3 - 2 * t)
            hz = 0.72 + 0.28 * max(0.0, min(1.0, (z - 0.42) / 0.75))
            H_ = Vector((r * math.cos(ah), 0.86 * r * math.sin(ah), z))
            p = H_ + Matrix.Rotation(beta * t * hz, 3, "Z") @ (p - H_)
        return p

    dense = []
    for i in range(len(prof) - 1):
        for k in range(4):
            t = k / 4
            dense.append((prof[i][0] + (prof[i + 1][0] - prof[i][0]) * t, prof[i][1] + (prof[i + 1][1] - prof[i][1]) * t))
    dense.append(prof[-1])
    bm = bmesh.new()
    grid = []
    for (z, r) in dense:
        grid.append([bm.verts.new(coat_pt(a0 + (a1 - a0) * i / na, z, r)) for i in range(na + 1)])
    for j in range(len(grid) - 1):
        for i in range(na):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
    coat = mesh_obj(name + "Imper", bm, [m_coat, m_lin], recalc=False)
    for p_ in coat.data.polygons:
        p_.use_smooth = True
    c0 = Vector(coat.data.polygons[0].center)
    if coat.data.polygons[0].normal.dot(c0 - Vector((0, 0, c0.z))) < 0:
        coat.data.flip_normals()
    sol = coat.modifiers.new("S", "SOLIDIFY")
    sol.thickness = 0.022
    sol.offset = -1.0
    sol.material_offset = 1
    coat.parent = root
    col_ = kit.torus(loc=(0, 0.0, 1.5), r1=0.17, r2=0.045, material=m_coat, name=name + "Col")
    col_.scale = (1.15, 0.95, 1.0)
    col_.parent = root

    def prof_r(z):
        for i in range(len(prof) - 1):
            za, ra = prof[i]
            zb, rb = prof[i + 1]
            if zb <= z <= za:
                return ra + (rb - ra) * (za - z) / (za - zb)
        return prof[-1][1]

    def lining(alpha, z):
        """Point de la face interieure (doublure) et normale qui en sort (vers l'interieur du manteau)."""
        r = prof_r(z)
        p = coat_pt(alpha, z, r)
        q = coat_pt(alpha + 0.01, z, r)
        tng = (q - p).normalized()
        nrm = tng.cross(Vector((0, 0, 1))).normalized()
        return p - nrm * 0.022, -nrm

    # objets pendus a la doublure du pan ouvert
    ram = ram_stick(name + "Barrette")
    protos = loot_protos()
    items = []
    for (al, z, kind) in ((178, 1.25, "ram"), (196, 1.26, "ram"), (214, 1.26, "ram"), (232, 1.25, "ram"), (187, 1.02, "ram"), (205, 1.03, "ram"),
                          (223, 1.03, "ram"), (241, 1.0, "puce"), (184, 0.8, "puce"), (240, 0.8, "puce"), (212, 0.68, "gpu")):
        p, nrm = lining(math.radians(al), z)
        if kind == "ram":
            o = copy_obj(ram, name=name + "RAMDoublure")
            o.matrix_world = frame_matrix(p + nrm * 0.006, (0, 0, 1), nrm) @ Matrix.Scale(1.7, 4)
        elif kind == "puce":
            o = copy_obj(protos["puce"], name=name + "PuceDoublure")
            o.matrix_world = frame_matrix(p + nrm * 0.004, (0, 0, 1), nrm) @ Matrix.Rotation(math.radians(12), 4, "Z") @ Matrix.Scale(2.4, 4)
        else:
            g3 = gpu98(name + "CarteDoublure")
            bpy.context.view_layer.update()
            o = join(flatten(g3), name + "CarteDoublure")
            o.matrix_world = frame_matrix(p + nrm * 0.004, (0, 0, 1), nrm) @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Scale(1.25, 4)
        o.parent = None
        items.append(o)
    for o in protos.values():
        hide(o)
    # epaules et bras
    sph((-0.27, 0.0, 1.43), 0.13, (1, 1, 1), m_coat, "EpauleD")
    sph((0.27, 0.0, 1.43), 0.13, (1, 1, 1), m_coat, "EpauleG")
    fe, fn = lining(math.radians(250), 1.1)
    hand_r = fe - fn * 0.035
    hand_l = Vector((0.3, -0.33, 1.3))

    def arm(sh_, hand, side, drop):
        sh_ = Vector(sh_)
        el = (sh_ + hand) / 2 + Vector((side * 0.06, 0.02, -drop))
        for (a, b, r1, r2) in ((sh_, el, 0.085, 0.075), (el, hand - (hand - el).normalized() * 0.05, 0.075, 0.066)):
            o = tube(tuple(a), tuple(b), r1, r2, m_coat, name + "Bras", verts=24)
            smooth_all(o)
            o.parent = root
        sph(tuple(el), 0.075, (1, 1, 1), m_coat, "Coude")
        sph(tuple(hand - (hand - el).normalized() * 0.05), 0.068, (1, 1, 1), m_lin, "Poignet")

    arm((-0.3, 0.0, 1.42), hand_r, -1, 0.1)
    arm((0.3, 0.0, 1.42), hand_l + Vector((0.04, 0.05, -0.04)), 1, 0.12)
    sph(tuple(hand_r), 0.068, (1.0, 0.8, 1.15), m_skin, "MainD")
    sph(tuple(hand_r + fn * 0.05 + Vector((0, 0, 0.03))), 0.026, (1, 1, 1.5), m_skin, "PouceD")
    sph(tuple(hand_l), 0.068, (0.85, 1.0, 1.15), m_skin, "MainG")
    sph(tuple(hand_l + Vector((-0.045, -0.03, 0.05))), 0.026, (1, 1, 1.6), m_skin, "Pouce")
    o = copy_obj(ram, name=name + "RAMMain")
    o.matrix_world = frame_matrix(hand_l + Vector((-0.02, -0.06, 0.1)), (0.25, 0.0, 1.0), (0.1, -1.0, 0.2)) @ Matrix.Scale(1.3, 4)
    items.append(o)
    hide(ram)
    # tete (groupe mis a l'echelle : proportions de figurine)
    HZ = 1.7
    hc = Vector((0, -0.03, HZ))
    head = empty(name + "TeteGroupe", tuple(hc), parent=root, scale=head_k)

    def H(x, y, z):
        return (x - hc.x, y - hc.y, z - hc.z)

    sph(H(0, -0.03, HZ), 0.155, (1.0, 0.95, 1.06), m_skin, "Tete", head)
    sph(H(0, -0.085, HZ - 0.1), 0.115, (1.15, 0.9, 0.8), m_skin, "Bajoues", head)
    sph(H(0, -0.19, HZ - 0.015), 0.052, (1.0, 1.0, 0.9), m_nose, "Nez", head)
    for s in (-1, 1):
        sph(H(s * 0.155, -0.01, HZ - 0.01), 0.036, (0.6, 1.0, 1.2), m_skin, "Oreille", head)
        poly_curve(name + "Sourcil", [H(s * 0.025, -0.165, HZ + 0.088), H(s * 0.07, -0.16, HZ + 0.1), H(s * 0.11, -0.14, HZ + 0.095)], 0.014, m_hair,
                   radii=[0.7, 1.0, 0.7], parent=head)
    must = [H(-0.125, -0.13, HZ - 0.14), H(-0.07, -0.178, HZ - 0.075), H(0.0, -0.193, HZ - 0.065), H(0.07, -0.178, HZ - 0.075), H(0.125, -0.13, HZ - 0.14)]
    poly_curve(name + "Moustache", must, 0.034, m_hair, radii=[0.45, 1.0, 1.1, 1.0, 0.45], parent=head, res=4)
    for s in (-1, 1):
        bm = bmesh.new()
        bm_box(bm, (0, 0, 0), (0.09, 0.02, 0.052), 0)
        gl = mesh_obj(name + "Verre", bm, [m_glass])
        rounded(gl, 0.016, 3, 30)
        gl.parent = head
        gl.location = H(s * 0.058, -0.153, HZ + 0.045)
        gl.rotation_euler = (0, 0, s * math.radians(-12))
        poly_curve(name + "Branche", [H(s * 0.1, -0.15, HZ + 0.06), H(s * 0.155, -0.04, HZ + 0.05)], 0.006, m_glass, parent=head)
    poly_curve(name + "Pont", [H(-0.02, -0.168, HZ + 0.055), H(0.02, -0.168, HZ + 0.055)], 0.006, m_glass, parent=head)
    sph(H(0, -0.01, HZ + 0.1), 0.17, (1.0, 1.05, 0.42), m_cap, "Casquette", head)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0), 0.12, 0.016, axis="z", verts=32, mat=0)
    br = mesh_obj(name + "Visiere", bm, [m_cap])
    rounded(br, 0.006, 2, 40)
    br.parent = head
    br.location = H(0, -0.15, HZ + 0.085)
    br.scale = (1.0, 0.62, 1.0)
    br.rotation_euler = (math.radians(-12), 0, 0)
    return root, dict(hand_r=hand_r, hand_l=hand_l, items=items)


# ------------------------------------------------------------------ la vallee des halls
def valley(z0=-58.0, seed=4, rita_screen_mat=None, towers=((420, 1150), (640, 1500), (250, 1900), (880, 2100), (-120, 2300)),
           halls_x=(-1400, 1600), halls_y=(260, 2600)):
    """Vallee de halls de serveurs vue du parking : fond de vallee, halls (fenetres vertes ou chaudes, damier en acrotere),
    tours de refroidissement fumantes, crete lointaine, ville eteinte. Renvoie la liste des tours."""
    rr = random.Random(seed)
    gnd = kit.plane(loc=(0, 3000, z0), size=1.0, material=flat("FondVallee", "#2E3037", 0.95), name="FondVallee")
    gnd.scale = (9000, 6000, 1)
    m_hall = window_mat("FacadeHall", wall="#ADA48F", glow="#8CFF7A", strength=float(A("win_e", "7.0")), rows=2, cell=(7.0, 5.0), p_on=0.72, zbase=z0)
    m_roof = plastic("ToitHall", "#9F9886", rough=0.8, yellow=0.1, grime=0.3, scratch=0.0)
    hp = kit.cube(size=(1, 1, 1), material=m_hall, name="HallProto")
    for v in hp.data.vertices:
        v.co.z += 0.5
    hp.data.materials.append(m_roof)
    for p_ in hp.data.polygons:
        if p_.normal.z > 0.9:
            p_.material_index = 1
    pts, rots, scl = [], [], []
    y = halls_y[0]
    while y < halls_y[1]:
        x = halls_x[0] + rr.uniform(0, 120)
        while x < halls_x[1]:
            L = rr.uniform(140, 220)
            pts.append((x + L / 2, y, z0))
            rots.append((0, 0, rr.uniform(-0.04, 0.04)))
            scl.append((L, rr.uniform(38, 52), rr.uniform(13, 18)))
            x += L + rr.uniform(25, 60)
        y += rr.uniform(90, 140)
    kit.scatter(hp, pts, rots, scl, name="Halls")
    # feux rouges sur les toits
    led = emit("FeuToit", "#FF3030", 40.0)
    lp = kit.sphere(r=0.9, material=led, segments=8, name="FeuProto")
    kit.scatter(lp, [(p[0] + s * c[0] * 0.45, p[1], p[2] + c[2] + 1.0) for p, c in zip(pts, scl) for s in (-1, 1) if rr.random() < 0.6], None, None, name="FeuxToits")
    # tours de refroidissement
    m_tc = tower_concrete(H=130.0)
    tw = []
    for i, (x, y) in enumerate(towers):
        t = hyperboloid("TourRefroidissement%d" % i, H=130.0, mat=m_tc)
        t.location = (x, y, z0)
        tw.append(t)
    # crete lointaine
    bm = bmesh.new()
    xs = [-9000 + k * 150 for k in range(121)]
    top = []
    bot = []
    for x in xs:
        h = 140 + 120 * math.sin(x * 0.0007 + 1.3) + 60 * math.sin(x * 0.0023) + 25 * math.sin(x * 0.009)
        top.append(bm.verts.new((x, 5200 + 300 * math.sin(x * 0.0004), z0 + h)))
        bot.append(bm.verts.new((x, 4300, z0)))
    for k in range(len(xs) - 1):
        bm.faces.new([bot[k], bot[k + 1], top[k + 1], top[k]])
    ridge = mesh_obj("Crete", bm, [flat("CreteM", "#4A4060", 0.95)])
    # ville eteinte (a gauche)
    m_city = window_mat("VilleEteinte", wall="#3E3B45", glow="#FFC98A", strength=2.0, rows=12, cell=(4.0, 3.2), p_on=0.03, zbase=z0)
    bp = kit.cube(size=(1, 1, 1), material=m_city, name="ImmeubleProto")
    for v in bp.data.vertices:
        v.co.z += 0.5
    cp, cr_, cs = [], [], []
    for k in range(70):
        x = rr.uniform(-3800, -1600)
        y = rr.uniform(2600, 3900)
        cp.append((x, y, z0))
        cr_.append((0, 0, rr.uniform(0, 1.5)))
        cs.append((rr.uniform(25, 60), rr.uniform(25, 60), rr.uniform(20, 110)))
    kit.scatter(bp, cp, cr_, cs, name="Ville")
    return tw


# ------------------------------------------------------------------ butin en gros plan
def raised_floor(name="FauxPlancher", tile=0.6, hole=0.024, r=0.0075, glow=None, glow_k=0.0):
    """Dalles de faux plancher technique perforees (le caillebotis de 1998) : stratifie gris beige moucheté,
    trous ronds en grille, joints sombres, liseré alu. glow : lueur sous les trous (cables de RITA)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    x, y, z = g.sep(p)
    lx = g.m("FRACT", g.m("DIVIDE", x, tile))
    ly = g.m("FRACT", g.m("DIVIDE", y, tile))
    seam = g.m("MAXIMUM", g.m("MAXIMUM", g.m("LESS_THAN", lx, 0.006), g.m("GREATER_THAN", lx, 0.994)),
               g.m("MAXIMUM", g.m("LESS_THAN", ly, 0.006), g.m("GREATER_THAN", ly, 0.994)))
    rim = g.m("MAXIMUM", g.m("MAXIMUM", g.m("LESS_THAN", lx, 0.016), g.m("GREATER_THAN", lx, 0.984)),
              g.m("MAXIMUM", g.m("LESS_THAN", ly, 0.016), g.m("GREATER_THAN", ly, 0.984)))
    hx = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", x, hole)), 0.5)
    hy = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", y, hole)), 0.5)
    d = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", hx, hx), g.m("MULTIPLY", hy, hy)))
    inner = g.m("MULTIPLY", g.m("GREATER_THAN", lx, 0.06), g.m("LESS_THAN", lx, 0.94))
    inner = g.m("MULTIPLY", inner, g.m("MULTIPLY", g.m("GREATER_THAN", ly, 0.06), g.m("LESS_THAN", ly, 0.94)))
    holem = g.m("MULTIPLY", g.smooth(d, r / hole + 0.02, r / hole - 0.02), inner)
    fleck = g.noise(p, scale=900.0, detail=1.0)
    base = g.mixc(g.smooth(fleck, 0.4, 0.75), lin(A("floor_a", "#8E887B")), lin(A("floor_b", "#A39D8F")))
    dirt = g.smooth(g.noise(p, scale=7.0, detail=3.0), 0.55, 0.8)
    base = g.mixc(g.m("MULTIPLY", dirt, 0.35), base, lin("#7D776B"))
    col = g.mixc(rim, base, lin("#B9BCBE"))
    col = g.mixc(seam, col, lin("#262421"))
    col = g.mixc(holem, col, lin("#1A1917"))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Roughness"], g.mixf(rim, g.mixf(holem, float(A("floor_rough", "0.62")), 0.9), 0.25))
    g.put(b.inputs["Metallic"], g.m("MULTIPLY", rim, 0.9))
    g.link(g.bump(g.m("ADD", g.m("MULTIPLY", holem, -1.0), g.m("MULTIPLY", seam, -1.0)), strength=0.6, dist=0.002), b.inputs["Normal"])
    if glow:
        g.put(b.inputs["Emission Color"], lin(glow))
        g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", holem, glow_k))
    return m


def phosphor_shard(name="EclatEcran", seed=1, size=0.05, bulge=0.12, glow=0.8):
    """Eclat de dalle cathodique bombee : verre epais, face interieure couverte de phosphore vert qui luit encore."""
    rr = random.Random(seed)
    n = rr.choice((3, 4, 5))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rr.uniform(-0.35, 0.35)
        rad = size * rr.uniform(0.55, 1.0)
        pts.append((rad * math.cos(a), rad * math.sin(a)))
    bm = bmesh.new()
    th = size * 0.08

    def zc(x, y):
        return -bulge * (x * x + y * y) / max(size, 1e-6)

    top = [bm.verts.new((x, y, zc(x, y) + th)) for x, y in pts]
    bot = [bm.verts.new((x, y, zc(x, y))) for x, y in pts]
    bm.faces.new(top).material_index = 0
    bm.faces.new(list(reversed(bot))).material_index = 1
    for k in range(n):
        f = bm.faces.new([bot[k - 1], bot[k], top[k], top[k - 1]])
        f.material_index = 2
    gl = glass(name + "Verre", tint="#9FC7B0", alpha=0.35)
    ph = emit(name + "Phosphore", "#7CFF6B", glow) if glow > 0 else flat(name + "PhosphoreEteint", "#3E6B3A", 0.6)
    edge = flat(name + "Chant", "#CFF5DF", 0.1, emission="#BFF7CF", strength=0.3)
    return mesh_obj(name, bm, [gl, ph, edge])


def sparkle(loc, size, cam_pos, xaxis, color="#FFF4D0", strength=30.0, name="Eclat", rot=0.0):
    """Etincelle de butin : etoile a quatre branches fines, emissive, tournee vers la camera."""
    bm = bmesh.new()
    arms = []
    for k in range(4):
        a = rot + k * math.pi / 2
        L = size * (1.0 if k % 2 == 0 else 0.62)
        tip = (L * math.cos(a), L * math.sin(a), 0)
        side = (size * 0.06 * math.cos(a + math.pi / 2), size * 0.06 * math.sin(a + math.pi / 2), 0)
        c = bm.verts.new((0, 0, 0))
        v1 = bm.verts.new(side)
        v2 = bm.verts.new(tip)
        v3 = bm.verts.new((-side[0], -side[1], 0))
        bm.faces.new([c, v1, v2])
        bm.faces.new([c, v2, v3])
    ob = mesh_obj(name, bm, [emit(name + "M", color, strength)], recalc=False)
    zt = (Vector(cam_pos) - Vector(loc)).normalized()
    ob.matrix_world = frame_matrix(loc, xaxis, zt) @ Matrix.Rotation(math.pi / 2, 4, "X")
    ob.data.materials[0].use_backface_culling = False
    return ob


def reach_hand(wrist, d, n, mat=None, curl=(18, 22, 14), pinch=True, name="MainTendue"):
    """Main gantee qui se tend pour ramasser (metaballs) : paume, quatre doigts un peu replies, pouce en pince.
    wrist : poignet ; d : direction des doigts ; n : normale du dos de la main (vers le haut)."""
    d, n = Vector(d).normalized(), Vector(n).normalized()
    n = (n - d * n.dot(d)).normalized()
    s = d.cross(n).normalized()
    W_ = Vector(wrist)
    mb = bpy.data.metaballs.new(name + "MB")
    mb.resolution = 0.004
    mb.render_resolution = float(A("mbres", "0.002"))
    mb.threshold = 0.6
    ob = link(bpy.data.objects.new(name, mb))
    mb.materials.append(mat or glove_mat())
    K = 1.0 / 0.644

    def cap(a, b, r, st=3.0):
        a, b = Vector(a), Vector(b)
        e = mb.elements.new()
        e.type = "CAPSULE"
        e.co = (a + b) / 2
        e.radius = r * K
        e.size_x = max(1e-4, (b - a).length / 2)
        e.rotation = Vector((1, 0, 0)).rotation_difference((b - a).normalized())
        e.stiffness = st
        return e

    def ell(c, r, sz, q=None):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        e.radius = r * K
        e.size_x, e.size_y, e.size_z = sz
        if q is not None:
            e.rotation = q
        e.stiffness = 3.0

    q = Matrix((d, s, n)).transposed().to_quaternion()
    pc = W_ + d * 0.045
    ell(pc, 0.05, (0.95, 0.85, 0.36), q)
    fingers = [(-0.027, (0.044, 0.026, 0.02), 0.0105), (-0.008, (0.048, 0.029, 0.021), 0.011),
               (0.011, (0.045, 0.027, 0.02), 0.0105), (0.029, (0.036, 0.022, 0.018), 0.0095)]
    tips = []
    for fi, (off, lens, rad) in enumerate(fingers):
        kn = pc + d * (0.045 - 0.004 * abs(off) / 0.03) + s * off
        p0 = kn
        phi = 0.0
        for k in range(3):
            phi += math.radians(curl[k] + (8 if fi == 0 and pinch else 0))
            dd = d * math.cos(phi) - n * math.sin(phi)
            p1 = p0 + dd * lens[k]
            cap(p0, p1, rad * (1 - 0.07 * k))
            p0 = p1
        tips.append(p0)
    t0 = pc - s * 0.03 - n * 0.006
    t1 = t0 + (d * 0.6 - s * 0.55 - n * 0.4).normalized() * 0.03
    t2 = t1 + (d * 0.9 - s * 0.1 - n * 0.45).normalized() * 0.028
    t3 = t2 + (d * 0.8 + s * 0.35 - n * 0.4).normalized() * 0.024
    cap(t0, t1, 0.015)
    cap(t1, t2, 0.0135)
    cap(t2, t3, 0.0125)
    cap(W_ - d * 0.02, pc, 0.032)
    return ob, dict(tips=tips, thumb=t3, palm=pc, s=s)


# ================================================================== suite : planche 07 (les six paliers d'outils)
def lathe_bm(bm, prof, seg=48, mat=0, c=(0.0, 0.0, 0.0), mats=None, ell=(1.0, 1.0), a0=0.0, a1=None, rot0=0.0):
    """Solide de revolution autour de Z : profil [(r, z), ...] de bas en haut, r = 0 ferme le bout.
    ell : section ovale (manches). a0/a1 : secteur seulement (bande d'etiquette). mats : un materiau par troncon."""
    full = a1 is None
    n = seg if full else seg + 1
    rings = []
    for (r, z) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((c[0], c[1], c[2] + z))])
            continue
        ring = []
        for k in range(n):
            a = (rot0 + 2 * math.pi * k / seg) if full else (a0 + (a1 - a0) * k / seg)
            ring.append(bm.verts.new((c[0] + r * ell[0] * math.cos(a), c[1] + r * ell[1] * math.sin(a), c[2] + z)))
        rings.append(ring)
    faces = []
    for i in range(len(rings) - 1):
        A_, B_ = rings[i], rings[i + 1]
        mi = mats[i] if mats else mat
        if len(A_) == 1 and len(B_) == 1:
            continue
        for k in range(seg):
            k1 = (k + 1) % n if full else k + 1
            if len(A_) == 1:
                f = bm.faces.new([A_[0], B_[k1], B_[k]])
            elif len(B_) == 1:
                f = bm.faces.new([A_[k], A_[k1], B_[0]])
            else:
                f = bm.faces.new([A_[k], A_[k1], B_[k1], B_[k]])
            f.material_index = mi
            faces.append(f)
    return faces


def bm_xform(bm, verts, mat4):
    for v in verts:
        v.co = mat4 @ v.co


def bm_torus(bm, c, R, r, seg=32, seg2=10, mat=0, M4=None):
    """Tore dans le plan XY (axe Z), puis transforme par M4."""
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            rr = R + r * math.cos(b)
            ring.append(bm.verts.new((rr * ca, rr * sa, r * math.sin(b))))
        rings.append(ring)
    for i in range(seg):
        A_, B_ = rings[i], rings[(i + 1) % seg]
        for j in range(seg2):
            j1 = (j + 1) % seg2
            bm.faces.new([A_[j], B_[j], B_[j1], A_[j1]]).material_index = mat
    vs = [v for ring in rings for v in ring]
    bm_xform(bm, vs, Matrix.Translation(Vector(c)) @ (M4 or Matrix.Identity(4)))
    return vs


def sharp_by_angle(ob, deg=35.0):
    smooth_all(ob)
    try:
        ob.data.set_sharp_from_angle(angle=math.radians(deg))
    except Exception:
        pass
    return ob


def text_mesh(body, size, mat, font=None, align="CENTER", extrude=0.0, name="TxtM", spacing=1.0):
    """Texte converti en maillage (plan XY, face +Z, centre a l'origine) pour le courber ou le figer."""
    t = text_obj(body, size, mat, font=font or FREDOKA, align=align, alignv="CENTER", extrude=extrude, name=name + "Src", spacing=spacing)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    bpy.data.objects.remove(t)
    if len(me.materials) == 0:
        me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def wrap_on_cylinder(ob, r, zc, ang=-math.pi / 2, lift=0.0006):
    """Enroule un maillage plan (XY, face +Z) sur un cylindre d'axe Z : x -> arc, y -> hauteur, z -> epaisseur."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        x, y, z = v.co
        a = ang + x / r
        rr = r + lift + z
        v.co = Vector((rr * math.cos(a), rr * math.sin(a), zc + y))
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def wood(name="Bois", hexc="#B67B43", coat=0.35):
    """Bois verni de manche d'outil : veines allongees le long de Z (coordonnees objet)."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    x, y, z = g.sep(g.obj())
    q = g.comb(g.m("MULTIPLY", x, 70.0), g.m("MULTIPLY", y, 70.0), g.m("MULTIPLY", z, 2.5))
    n = g.noise(q, scale=1.0, detail=4.0, rough=0.6)
    ring = g.m("FRACT", g.m("ADD", g.m("MULTIPLY", x, 90.0), g.m("MULTIPLY", n, 3.5)))
    band = g.smooth(g.m("ABSOLUTE", g.m("SUBTRACT", ring, 0.5)), 0.12, 0.42)
    base = lin(hexc)
    col = g.mixc(band, scale3(base, 0.62), base)
    col = g.mixc(g.m("MULTIPLY", g.smooth(g.noise(g.obj(), scale=30.0, detail=2.0), 0.45, 0.75), 0.4), col, scale3(base, 1.15))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.2
    return m


def forged(name="AcierForge", hexc="#4C4F53", rough=0.5):
    """Acier forge sombre, mouchete, un peu gras."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.obj()
    base = lin(hexc)
    n = g.noise(p, scale=60.0, detail=3.0)
    col = g.mixc(g.smooth(n, 0.35, 0.7), scale3(base, 0.7), scale3(base, 1.2))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Roughness"], g.m("ADD", g.m("MULTIPLY", n, 0.25), rough - 0.12))
    b.inputs["Metallic"].default_value = 0.9
    g.link(g.bump(g.noise(p, scale=300.0, detail=2.0), strength=0.15, dist=0.0005), b.inputs["Normal"])
    return m


def rubber_grip(name="Poignee", hexc="#1E1D1C", pitch=0.012):
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    x, y, z = g.sep(g.obj())
    rib = g.m("MULTIPLY", g.m("ADD", g.m("SINE", g.m("MULTIPLY", z, 2 * math.pi / pitch)), 1.0), 0.5)
    g.put(b.inputs["Base Color"], g.mixc(rib, lin(hexc), scale3(lin(hexc), 1.6)))
    b.inputs["Roughness"].default_value = 0.75
    g.link(g.bump(rib, strength=0.5, dist=0.0015), b.inputs["Normal"])
    return m


def extinguisher(name="Extincteur"):
    """Extincteur a CO2 (palier 2) : bouteille rouge laquee, robinet et double poignee, flexible noir, gros diffuseur
    conique (la silhouette), etiquette blanche « CO2 » courbee sur la bouteille. Origine au sol, ~0,62 m, face vers -Y."""
    root = empty(name)
    red = plastic(name + "Laque", "#C51E2C", rough=0.3, yellow=0.0, grime=0.35, grain=0.3, scratch=0.5, coat=0.8, spec=0.6)
    blk = flat(name + "Noir", "#1D1C1B", 0.55)
    dark = flat(name + "Robinet", "#55555A", 0.3, metal=0.9)
    brass = flat(name + "Laiton", "#C9A24A", 0.3, metal=1.0)
    R = 0.07
    bm = bmesh.new()
    lathe_bm(bm, [(0, 0.012), (0.064, 0.012), (R, 0.026), (R, 0.43), (0.068, 0.452), (0.062, 0.475), (0.051, 0.497),
                  (0.036, 0.511), (0.02, 0.518), (0, 0.52)], 56, 0)
    body = mesh_obj(name + "Bouteille", bm, [red])
    sharp_by_angle(body, 50)
    body.parent = root
    bm = bmesh.new()
    lathe_bm(bm, [(0, 0.0), (0.071, 0.0), (0.0735, 0.004), (0.0735, 0.027), (0.069, 0.032), (0.0, 0.032)], 48, 0)
    lathe_bm(bm, [(0, 0.505), (0.019, 0.505), (0.019, 0.548), (0.0, 0.548)], 24, 1)
    bm_box(bm, (0.0, 0.0, 0.572), (0.05, 0.044, 0.05), 2)
    bm_cyl(bm, (-0.03, 0.0, 0.574), 0.011, 0.02, axis="x", verts=16, mat=2)
    vs = bm_box(bm, (0.062, 0.0, 0.586), (0.115, 0.026, 0.009), 2)
    bmesh.ops.rotate(bm, verts=vs, cent=(0.008, 0, 0.586), matrix=Matrix.Rotation(math.radians(6), 3, "Y"))
    vs = bm_box(bm, (0.066, 0.0, 0.612), (0.12, 0.028, 0.009), 2)
    bmesh.ops.rotate(bm, verts=vs, cent=(0.01, 0, 0.606), matrix=Matrix.Rotation(math.radians(-14), 3, "Y"))
    # goupille et scelle jaune
    bm_torus(bm, (0.03, -0.026, 0.592), 0.011, 0.0017, 20, 6, 3, Matrix.Rotation(math.pi / 2, 4, "X"))
    bm_box(bm, (0.036, -0.03, 0.566), (0.016, 0.003, 0.024), 4)
    # diffuseur conique et son support
    vs = []
    vs += [v for f in lathe_bm(bm, [(0.0, 0.004), (0.046, 0.0), (0.05, 0.006), (0.034, 0.08), (0.02, 0.15), (0.015, 0.19), (0.017, 0.2),
                                    (0.017, 0.23), (0.0, 0.232)], 32, 0) for v in f.verts]
    vs = list(set(vs))
    d_ = (Vector((-0.093, -0.012, 0.29)) - Vector((-0.128, -0.012, 0.07)))
    rq = d_.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bm_xform(bm, vs, Matrix.Translation((-0.128, -0.012, 0.07)) @ rq)
    bm_box(bm, (-0.088, -0.006, 0.21), (0.03, 0.026, 0.016), 0)
    det = mesh_obj(name + "Details", bm, [blk, brass, dark, M("metal"), flat(name + "Scelle", "#F2C230", 0.5)])
    sharp_by_angle(det, 40)
    det.parent = root
    # flexible
    hose = catmull([(-0.03, 0.0, 0.574), (-0.062, -0.004, 0.566), (-0.088, -0.01, 0.53), (-0.098, -0.013, 0.45), (-0.096, -0.013, 0.36),
                    (-0.093, -0.012, 0.3)], 8)
    h = poly_curve(name + "Flexible", [tuple(p) for p in hose], 0.0085, blk, res=3)
    h.parent = root
    # etiquette blanche enroulee + bande rouge + « CO2 »
    bm = bmesh.new()
    lathe_bm(bm, [(R + 0.0008, 0.175), (R + 0.0008, 0.385)], 24, 0, a0=math.radians(-90 - 52), a1=math.radians(-90 + 52))
    lathe_bm(bm, [(R + 0.0012, 0.2), (R + 0.0012, 0.222)], 24, 1, a0=math.radians(-90 - 50), a1=math.radians(-90 + 50))
    lab = mesh_obj(name + "Etiquette", bm, [M("label"), M("red")])
    smooth_all(lab)
    lab.parent = root
    t = text_mesh("CO2", 0.072, M("ink"), font=FREDOKA, name=name + "CO2")
    wrap_on_cylinder(t, R + 0.0012, 0.30)
    t.parent = root
    t2 = text_mesh("NE PAS JETER", 0.017, M("ink"), font=FREDOKA, name=name + "Mention")
    wrap_on_cylinder(t2, R + 0.0012, 0.248)
    t2.parent = root
    return root


def fire_axe(name="Hache", handle_len=0.8):
    """Hache d'incendie (palier 3) : fer rouge a pic, fil d'acier poli, manche en bois verni a pied evase.
    Origine au centre de l'oeil du fer ; tranchant vers +X, manche vers -Z, epaisseur selon Y."""
    root = empty(name)
    red = plastic(name + "Rouge", "#C42030", rough=0.3, yellow=0.0, grime=0.35, grain=0.3, scratch=0.7, coat=0.6, spec=0.6)
    edge = flat(name + "Fil", "#DADDDE", 0.2, metal=1.0)
    st = [(-0.142, -0.006, -0.015, 0.0022), (-0.118, 0.004, -0.018, 0.0062), (-0.088, 0.014, -0.021, 0.0100), (-0.058, 0.024, -0.027, 0.0130),
          (-0.032, 0.034, -0.035, 0.0160), (-0.019, 0.039, -0.039, 0.0180), (0.019, 0.039, -0.039, 0.0180), (0.032, 0.034, -0.035, 0.0160),
          (0.068, 0.029, -0.031, 0.0110), (0.098, 0.035, -0.038, 0.0085), (0.12, 0.048, -0.052, 0.0062), (0.136, 0.06, -0.065, 0.0042),
          (0.15, 0.068, -0.073, 0.0014)]
    bm = bmesh.new()
    rings = []
    for (x, zt, zb, t) in st:
        rings.append(([bm.verts.new((x, -t, zb)), bm.verts.new((x, t, zb)), bm.verts.new((x, t, zt)), bm.verts.new((x, -t, zt))],
                      1 if (x > 0.13 or x < -0.11) else 0))
    for i in range(len(rings) - 1):
        a, ma = rings[i]
        b, mb = rings[i + 1]
        mi = 1 if (ma and mb) else 0
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]]).material_index = mi
    bm.faces.new(list(reversed(rings[0][0]))).material_index = 1
    bm.faces.new(rings[-1][0]).material_index = 1
    head = mesh_obj(name + "Fer", bm, [red, edge])
    rounded(head, 0.0022, 2, 35)
    head.parent = root
    bm = bmesh.new()
    L = handle_len
    lathe_bm(bm, [(0.0, 0.05), (0.6, 0.049), (0.92, 0.042), (1.0, 0.03), (1.0, -0.3), (0.97, -0.55), (1.0, -L + 0.08), (1.22, -L + 0.03),
                  (1.25, -L + 0.012), (1.1, -L), (0.0, -L - 0.002)], 24, 0, ell=(0.0175, 0.0125))
    hd = mesh_obj(name + "Manche", bm, [wood(name + "Bois")])
    sharp_by_angle(hd, 60)
    hd.parent = root
    return root


def sledgehammer(name="Masse", handle_len=0.8, head_k=1.3):
    """Masse de demolition (palier 4) : tete d'acier octogonale a faces de frappe polies, manche jaune, poignee noire
    striee. Origine au centre de la tete ; tete selon X, manche vers -Z."""
    root = empty(name)
    bm = bmesh.new()
    vs = []
    hk = head_k
    for f in lathe_bm(bm, [(0.0, -0.104 * hk), (0.031 * hk, -0.104 * hk), (0.045 * hk, -0.096 * hk), (0.045 * hk, 0.096 * hk), (0.031 * hk, 0.104 * hk),
                           (0.0, 0.104 * hk)], 8, 0, mats=[1, 0, 0, 0, 1], rot0=math.pi / 8):
        vs += list(f.verts)
    vs = list(set(vs))
    bm_xform(bm, vs, Matrix.Rotation(math.pi / 2, 4, "Y"))
    bm_box(bm, (0, 0, -0.045 * hk - 0.005), (0.032, 0.026, 0.012), 2)
    head = mesh_obj(name + "Tete", bm, [forged(name + "Acier"), flat(name + "Poli", "#C9CCCF", 0.18, metal=1.0), flat(name + "Bague", "#2B2B2B", 0.5)])
    rounded(head, 0.003, 2, 30)
    head.parent = root
    L = handle_len
    bm = bmesh.new()
    lathe_bm(bm, [(0.0, 0.03), (1.0, 0.03), (1.0, -0.045 * hk - 0.015), (0.95, -0.35), (1.0, -L + 0.2)], 24, 0, ell=(0.017, 0.013))
    yel = plastic(name + "Jaune", "#F2BE2A", rough=0.32, yellow=0.0, grime=0.4, grain=0.4, scratch=0.5, coat=0.6, spec=0.6)
    hd = mesh_obj(name + "Manche", bm, [yel])
    sharp_by_angle(hd, 60)
    hd.parent = root
    bm = bmesh.new()
    lathe_bm(bm, [(0.0, -L + 0.205), (1.08, -L + 0.205), (1.12, -L + 0.19), (1.12, -L + 0.03), (1.3, -L + 0.012), (1.18, -L), (0.0, -L - 0.002)],
             24, 0, ell=(0.017, 0.013))
    gp = mesh_obj(name + "Poignee", bm, [rubber_grip(name + "Caoutchouc")])
    sharp_by_angle(gp, 60)
    gp.parent = root
    return root


def repair_robot(name="Robot", eye="#FFB23A", eye_k=18.0, notes=("À MOI",)):
    """Robot reparateur de RITA, retourne (palier 5) : caisse beige tres arrondie sur trois roues, pare-chocs noir,
    mat et oeil-camera en boule, bras a pince leve, rouleau de scotch sur le flanc, antenne a boule rouge.
    Retourne : post-its du joueur colles dessus et oeil passe du vert de RITA a l'ambre. Origine au sol, face -Y."""
    root = empty(name)
    W, D, H, z0 = 0.34, 0.3, 0.2, 0.075
    bm = bmesh.new()
    bm_box(bm, (0, 0, z0 + H / 2), (W, D, H), 0)
    body = mesh_obj(name + "Caisse", bm, [M("beige")])
    rounded(body, 0.05, 4, 40)
    body.parent = root
    blk = flat(name + "Caoutchouc", "#232221", 0.7)
    bm = bmesh.new()
    bm_box(bm, (0, 0, z0 + 0.02), (W + 0.016, D + 0.016, 0.036), 0)
    bump = mesh_obj(name + "ParChoc", bm, [blk])
    rounded(bump, 0.017, 3, 40)
    bump.parent = root
    bm = bmesh.new()
    for sx in (-1, 1):
        bm_cyl(bm, (sx * (W / 2 + 0.022), 0.055, 0.068), 0.068, 0.036, axis="x", verts=32, mat=0)
        bm_cyl(bm, (sx * (W / 2 + 0.042), 0.055, 0.068), 0.036, 0.008, axis="x", verts=24, mat=1)
        bm_cyl(bm, (sx * (W / 2 + 0.047), 0.055, 0.068), 0.012, 0.006, axis="x", verts=12, mat=2)
    bm_cyl(bm, (0, -0.105, 0.032), 0.032, 0.026, axis="x", verts=24, mat=0)
    bm_box(bm, (0, -0.105, 0.06), (0.044, 0.03, 0.03), 1)
    # mat de l'oeil, antenne
    bm_cyl(bm, (-0.05, 0.02, z0 + H + 0.04), 0.017, 0.09, axis="z", verts=16, mat=2)
    bm_cyl(bm, (0.12, 0.09, z0 + H + 0.1), 0.0035, 0.2, axis="z", verts=8, mat=2)
    bm_cyl(bm, (0.12, 0.09, z0 + H + 0.004), 0.016, 0.012, axis="z", verts=16, mat=1)
    # voyants et trappe de la puce de loyaute (ouverte, puce fendue)
    for k in range(3):
        bm_box(bm, (-0.115 + k * 0.026, -D / 2 - 0.002, z0 + H * 0.78), (0.014, 0.006, 0.01), 3)
    bm_box(bm, (-0.085, -D / 2 - 0.001, z0 + H * 0.38), (0.075, 0.006, 0.06), 4)
    vs = bm_box(bm, (-0.085, -D / 2 - 0.03, z0 + H * 0.38 - 0.03), (0.075, 0.005, 0.06), 1)
    bmesh.ops.rotate(bm, verts=vs, cent=(-0.085, -D / 2 - 0.003, z0 + H * 0.38 - 0.03), matrix=Matrix.Rotation(math.radians(-70), 3, "X"))
    bm_box(bm, (-0.085, -D / 2 - 0.006, z0 + H * 0.38), (0.035, 0.006, 0.03), 5)
    det = mesh_obj(name + "Roues", bm, [blk, M("beige_shade"), M("metal"), emit(name + "Voyant", eye, 9.0), M("slot"), M("red")])
    rounded(det, 0.004, 2, 35)
    det.parent = root
    # oeil-camera en boule
    ez = z0 + H + 0.12
    bm = bmesh.new()
    bm_sphere(bm, (-0.05, 0.02, ez), 0.06, 0, seg=32, rings=16)
    bm_cyl(bm, (-0.05, 0.02 - 0.058, ez), 0.034, 0.03, axis="y", verts=32, mat=1)
    bm_cyl(bm, (-0.05, 0.02 - 0.074, ez), 0.027, 0.004, axis="y", verts=32, mat=2)
    bm_cyl(bm, (-0.05, 0.02 - 0.0765, ez), 0.013, 0.003, axis="y", verts=24, mat=3)
    bm_sphere(bm, (0.12, 0.09, z0 + H + 0.205), 0.014, 4, seg=16, rings=8)
    cam_ = mesh_obj(name + "Oeil", bm, [M("beige_light"), flat(name + "Objectif", "#1A1A1A", 0.3), emit(name + "Iris", eye, eye_k),
                                        flat(name + "Pupille", "#050505", 0.05, coat=1.0), M("red")])
    smooth_all(cam_)
    cam_.parent = root
    # bras a pince leve (cote droit)
    sh_ = Vector((0.125, -0.06, z0 + H - 0.01))
    el = Vector((0.2, -0.085, z0 + H + 0.12))
    wr = Vector((0.175, -0.15, z0 + H + 0.22))
    arm_m = M("beige_shade")
    jm = flat(name + "Articulation", "#3A3936", 0.5)
    for a, b, r in ((sh_, el, 0.017), (el, wr, 0.014)):
        o = tube(a, b, r, r * 0.9, arm_m, name + "Bras")
        o.parent = root
    for p, r in ((sh_, 0.03), (el, 0.024), (wr, 0.02)):
        o = kit.sphere(loc=tuple(p), r=r, material=jm, segments=20, name=name + "Rotule")
        o.parent = root
    fd = (wr - el).normalized()
    side = fd.cross(Vector((1, 0, 0))).normalized()
    for sgn in (-1, 1):
        a = wr + fd * 0.012
        b = a + fd * 0.035 + side * sgn * 0.028
        c = b + fd * 0.035 - side * sgn * 0.012
        for p0, p1 in ((a, b), (b, c)):
            o = tube(p0, p1, 0.0075, 0.006, M("metal"), name + "Doigt")
            o.parent = root
    # rouleau de scotch marron sur le flanc gauche
    bm = bmesh.new()
    vs = []
    for f in lathe_bm(bm, [(0.031, -0.024), (0.056, -0.024), (0.056, 0.024), (0.031, 0.024), (0.031, -0.024)], 40, 0, mats=[0, 0, 0, 1]):
        vs += list(f.verts)
    vs = list(set(vs))
    bm_xform(bm, vs, Matrix.Translation((-W / 2 - 0.03, 0.03, z0 + H * 0.55)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    tape = mesh_obj(name + "Scotch", bm, [flat(name + "ScotchM", "#B57A35", 0.18, coat=1.0, spec=0.7), kraft(name + "Mandrin")])
    smooth_all(tape)
    tape.parent = root
    # post-its du joueur
    for i, txt in enumerate(notes):
        p = postit(txt, size=0.1, parent=root, loc=(0.065 - i * 0.1, -D / 2 - 0.004, z0 + H * 0.95), rot=(0, math.radians(-6 + 9 * i), 0),
                   tsize=0.03, name=name + "PostIt%d" % i, curl=0.3)
    return root


def emp_grenade(name="GrenadeIEM", r=0.062, glow="#4FC3FF", glow_k=4.0, ez=1.14):
    """Grenade IEM (palier 6) : oeuf quadrille de touches de clavier beige (le quadrillage des grenades d'autrefois),
    lueur bleue dans les joints, bouchon allumeur en metal sombre, cuillere le long du flanc, goupille a gros anneau.
    Origine au centre. Un seul objet."""
    bm = bmesh.new()
    bm_sphere(bm, (0, 0, 0), r * 0.9, 0, seg=24, rings=14, scale=(1, 1, ez))
    cw, chh = 0.024 * r / 0.062, 0.014 * r / 0.062
    for ri, (lat, n) in enumerate(((-56, 7), (-30, 10), (-5, 11), (20, 10), (45, 8))):
        la = math.radians(lat)
        for k in range(n):
            lo = 2 * math.pi * (k + 0.5 * (ri % 2)) / n
            p = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la) * ez)) * r * 0.86
            nrm = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la) / ez)).normalized()
            tx = Vector((-math.sin(lo), math.cos(lo), 0.0))
            k_ = 1.0 if abs(lat) < 50 else 0.85
            vs = bm_box(bm, (0, 0, chh / 2), (cw * k_, cw * k_ * 1.05, chh), 1, taper=(0.74, 0.74), axis="z")
            bm_xform(bm, vs, frame_matrix(p, tx, nrm))
    zt = r * ez
    # allumeur, cuillere, goupille
    bm_cyl(bm, (0, 0, zt - 0.004), 0.024 * r / 0.062, 0.03, axis="z", verts=24, mat=2)
    bm_cyl(bm, (0, 0, zt + 0.016), 0.016 * r / 0.062, 0.012, axis="z", verts=20, mat=2)
    for k in range(9):
        a = math.radians(84 - k * 10.5)
        x_ = (r + 0.011) * math.cos(a) + 0.006
        z_ = (r * ez + 0.006) * math.sin(a) + 0.008
        vs = bm_box(bm, (x_, 0, z_), (0.007, 0.02 * r / 0.062, 0.017), 2)
        bmesh.ops.rotate(bm, verts=vs, cent=(x_, 0, z_), matrix=Matrix.Rotation(-(math.pi / 2 - a), 3, "Y"))
    bm_torus(bm, (-0.03 * r / 0.062, 0.0, zt + 0.012), 0.019 * r / 0.062, 0.0028, 28, 8, 3, Matrix.Rotation(math.pi / 2, 4, "X"))
    ob = mesh_obj(name, bm, [emit(name + "Coeur", glow, glow_k), M("beige"), flat(name + "Allumeur", "#4D4F52", 0.32, metal=0.9), M("metal")])
    rounded(ob, 0.0018, 2, 35)
    return ob


def case_stack(name="Pile", n=3, seed=1, w=0.5, d=0.42, h=0.15):
    """Pile de n PC de bureau beiges 1998 (le socle d'un palier) : chaque boitier legerement decale. Renvoie (objet, z_haut)."""
    rr = random.Random(seed)
    mats = [M("beige"), M("beige_shade"), M("slot"), M("beige_light"), M("led_g"), M("led_a"), M("seg_off"), M("seg_on"), M("red"), M("beige_old")]
    parts = []
    z = 0.0
    for i in range(n):
        I = dict(bg=rr.choice((0, 0, 9, 3)), sh=1, slot=2, lt=3, lg=4, la=5, soff=6, son=7, red=8)
        bm = bmesh.new()
        hh = h * rr.uniform(0.92, 1.08)
        desktop_case(bm, (0, 0, 0), w * rr.uniform(0.96, 1.0), d, hh, I, seg=rr.choice(("66", "33", "100", "75", "120", "200", "90")))
        o = mesh_obj(name + "PC%d" % i, bm, mats)
        rounded(o, 0.008, 3, 40)
        o.location = (rr.uniform(-0.012, 0.012), rr.uniform(-0.01, 0.01), z)
        o.rotation_euler = (0, 0, math.radians(rr.uniform(-2.2, 2.2)))
        parts.append(o)
        z += hh
    bpy.context.view_layer.update()
    for o in parts:
        kit.apply_mods(o)
    return join(parts, name), z


def shelf_tag(name, label, num, w=0.46, h=0.085, parent=None, loc=(0, 0, 0), tilt=12.0, size=0.062):
    """Reglette de vitrine : plaque blanche a liseré rouge, nom en lettres rouges, touche du chiffre (raccourci) a gauche."""
    root = empty(name, loc, parent=parent, rot=(math.radians(tilt), 0, 0))
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (w, 0.01, h), 0)
    bm_box(bm, (0, -0.0052, h / 2 - 0.007), (w - 0.012, 0.0012, 0.006), 1)
    bm_box(bm, (0, -0.0052, -h / 2 + 0.007), (w - 0.012, 0.0012, 0.006), 1)
    o = mesh_obj(name + "Plaque", bm, [M("label"), M("red")])
    rounded(o, 0.004, 2, 40)
    o.parent = root
    t = text_obj(label, size, M("red"), font=FREDOKA, align="CENTER", alignv="CENTER", offset=size * 0.01, name=name + "Nom",
                 parent=root, loc=(0.06, -0.0056, -0.003), rot=(math.pi / 2, 0, 0))
    k = keycap(str(num), kind="a", name=name + "Touche", parent=root, big=1.25)
    k.location = (-w / 2 + 0.06, -0.005, 0.004)
    k.rotation_euler = (math.pi / 2, 0, 0)
    k.scale = (5.0, 5.0, 5.0)
    return root


def pegboard(name="PanneauPerfore", hexc="#5E6E7D", pitch=0.032, hole=0.0042):
    """Panneau perfore d'atelier peint (plan XZ) : trous ronds sombres en grille, peinture un peu marquee."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.obj()
    x, y, z = g.sep(p)
    hx = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", x, pitch)), 0.5)
    hz = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", z, pitch)), 0.5)
    d = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", hx, hx), g.m("MULTIPLY", hz, hz)))
    hm = g.smooth(d, hole / pitch + 0.02, hole / pitch - 0.02)
    base = lin(hexc)
    n = g.noise(p, scale=3.0, detail=3.0)
    col = g.mixc(g.m("MULTIPLY", g.smooth(n, 0.45, 0.8), 0.6), base, scale3(base, 0.8))
    col = g.mixc(hm, col, lin("#15181B"))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.7
    g.link(g.bump(g.m("MULTIPLY", hm, -1.0), strength=0.5, dist=0.002), b.inputs["Normal"])
    return m


# ================================================================== suite : planche 08 (les cinq quartiers du cerveau de RITA)
def tape_proto(name="Cartouche", body="#2E2C2A", s=2.0, tag="#FFB000"):
    """Cartouche de bande (couchee, etiquette vers -Y) : coque, etiquette blanche a code-barres, pastille de couleur."""
    w, d, h = 0.102 * s, 0.105 * s, 0.0215 * s
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (w, d, h), 0)
    bm_box(bm, (0.006 * s, -d / 2 - 0.0006, 0), (w * 0.7, 0.0015, h * 0.62), 1)
    for k in range(14):
        bm_box(bm, (-0.022 * s + k * 0.0036 * s + 0.006 * s, -d / 2 - 0.0016, -h * 0.06), ((0.0009 + 0.0011 * (k % 3 == 0)) * s, 0.0008, h * 0.36), 2)
    bm_box(bm, (-w / 2 + 0.008 * s, -d / 2 - 0.0012, 0), (0.009 * s, 0.0015, h * 0.62), 3)
    bm_box(bm, (w * 0.38, -d / 2 - 0.0008, h * 0.18), (0.008 * s, 0.0012, h * 0.28), 4)
    ob = mesh_obj(name, bm, [plastic(name + "Coque", body, rough=0.5, yellow=0.1, grime=0.4, scratch=0.3), M("label"), M("ink"),
                            flat(name + "Pastille", tag, 0.4), M("beige_shade")])
    rounded(ob, 0.0015 * s, 2, 40)
    return ob


def frost(name="Givre", pipe="#7F93A6", ice="#E8F6FF", cover=0.55, glint=1.5):
    """Tuyau givre : peinture gris bleu sous une croute de givre blanc bleute (plaques de bruit), cristaux en relief,
    paillettes qui scintillent."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    p = g.pos()
    n1 = g.noise(p, scale=3.5, detail=4.0, rough=0.6)
    x, y, z = g.sep(g.node("ShaderNodeNewGeometry").outputs["Normal"])
    up = g.m("MULTIPLY", g.m("ADD", z, 1.0), 0.5)
    cov = g.smooth(g.m("ADD", g.m("MULTIPLY", n1, 0.8), g.m("MULTIPLY", up, 0.35)), 0.75 - cover * 0.5, 0.85 - cover * 0.5)
    fine = g.noise(p, scale=180.0, detail=2.0)
    ice_c = g.mixc(g.smooth(fine, 0.4, 0.7), scale3(lin(ice), 0.82), lin(ice))
    col = g.mixc(cov, lin(pipe), ice_c)
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Roughness"], g.mixf(cov, 0.35, 0.75))
    b.inputs["Specular IOR Level"].default_value = 0.6
    g.link(g.bump(g.m("MULTIPLY", g.m("ADD", fine, g.noise(p, scale=40.0, detail=3.0)), cov), strength=0.6, dist=0.003), b.inputs["Normal"])
    sp = g.m("MULTIPLY", g.m("GREATER_THAN", g.wn(g.v("FLOOR", g.v("MULTIPLY", p, (220.0, 220.0, 220.0)))), 0.985), cov)
    g.put(b.inputs["Emission Color"], lin("#DFF4FF"))
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", sp, glint))
    return m


def insulator(bm, c, n=5, r1=0.085, r2=0.042, pitch=0.055, mat=0, cap_mat=None):
    """Isolateur de porcelaine : pile de jupes (disques ondules) autour d'un fut, chapeau de metal."""
    prof = [(0.0, 0.0), (r2, 0.0)]
    z = 0.0
    for k in range(n):
        prof += [(r2, z + pitch * 0.15), (r1, z + pitch * 0.35), (r1 * 0.97, z + pitch * 0.5), (r2, z + pitch * 0.62)]
        z += pitch
    prof += [(r2, z + 0.01), (0.0, z + 0.012)]
    lathe_bm(bm, prof, 28, mat, c=c)
    if cap_mat is not None:
        bm_cyl(bm, (c[0], c[1], c[2] + z + 0.03), r2 * 0.8, 0.04, axis="z", verts=20, mat=cap_mat)
    return c[2] + z + 0.05


def bolt(a, b, seed=1, jag=0.12, depth=6, branches=4, core="#F6EEFF", glow="#B07CFF", k_core=60.0, k_glow=14.0, r_core=0.006,
         r_glow=0.022, name="Arc"):
    """Arc electrique : ligne brisee par deplacement des milieux (+ ramifications), coeur blanc et gaine violette."""
    rr = random.Random(seed)
    a, b = Vector(a), Vector(b)

    def split(p, q, d, amp):
        if d == 0:
            return [p, q]
        m = (p + q) / 2
        dirv = (q - p)
        off = dirv.orthogonal().normalized()
        off = Matrix.Rotation(rr.uniform(0, 2 * math.pi), 3, dirv.normalized()) @ off
        m = m + off * amp * rr.uniform(-1, 1)
        return split(p, m, d - 1, amp * 0.55)[:-1] + split(m, q, d - 1, amp * 0.55)

    main = split(a, b, depth, (b - a).length * jag)
    strands = [main]
    for i in range(branches):
        s0 = main[rr.randint(len(main) // 5, len(main) * 4 // 5)]
        dirv = (b - a).normalized()
        tgt = s0 + (dirv * rr.uniform(0.1, 0.35) + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 0.6))).normalized() * rr.uniform(0.12, 0.35)) * (b - a).length * 0.6
        strands.append(split(s0, tgt, depth - 2, (tgt - s0).length * jag * 1.2))
    sp = [[(p.x, p.y, p.z, 1.0 if j == 0 else 0.55) for p in st] for j, st in enumerate(strands)]
    c = multi_curve(name + "Coeur", sp, r_core, emit(name + "CoeurM", core, k_core))
    gm = emit(name + "GaineM", glow, k_glow, blended=True)
    gl = multi_curve(name + "Gaine", sp, r_glow, gm)
    return c, gl


def jack_panel(name="Standard", base="#D8CFB8", lamp="#FF3B4E", pitch=(0.07, 0.11), p_on=0.4, k=9.0):
    """Panneau de standard a fiches (plan XZ, coordonnees objet) : par case, un jack rond cercle de metal et un voyant
    rouge au-dessus (allume au hasard), filets sombres entre les rangees."""
    m = new_mat(name)
    g = G(m)
    out = g.out()
    b = g.bsdf(out)
    x, y, z = g.sep(g.obj())
    cx = g.m("DIVIDE", x, pitch[0])
    cz = g.m("DIVIDE", z, pitch[1])
    fx = g.m("SUBTRACT", g.m("FRACT", cx), 0.5)
    fz = g.m("FRACT", cz)
    # jack : cercle centre a 40 % de la case
    dj = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", fx, fx), g.m("MULTIPLY", g.m("MULTIPLY", g.m("SUBTRACT", fz, 0.38), pitch[1] / pitch[0]),
                                                                       g.m("MULTIPLY", g.m("SUBTRACT", fz, 0.38), pitch[1] / pitch[0]))))
    hole = g.smooth(dj, 0.16, 0.13)
    rim = g.m("MULTIPLY", g.smooth(dj, 0.27, 0.24), g.m("SUBTRACT", 1.0, hole))
    # voyant : petit rond a 80 %
    dl = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", fx, fx), g.m("MULTIPLY", g.m("MULTIPLY", g.m("SUBTRACT", fz, 0.8), pitch[1] / pitch[0]),
                                                                       g.m("MULTIPLY", g.m("SUBTRACT", fz, 0.8), pitch[1] / pitch[0]))))
    lmp = g.smooth(dl, 0.15, 0.11)
    cell = g.comb(g.m("FLOOR", cx), g.m("FLOOR", cz), 0.0)
    on = g.m("LESS_THAN", g.wn(cell), p_on)
    flick = g.m("ADD", 0.5, g.m("MULTIPLY", g.wn(g.v("ADD", cell, (3.3, 1.1, 0.0))), 0.5))
    line = g.m("LESS_THAN", fz, 0.035)
    col = g.mixc(line, lin(base), scale3(lin(base), 0.55))
    col = g.mixc(rim, col, lin("#B9B8B2"))
    col = g.mixc(hole, col, lin("#0E0D0C"))
    col = g.mixc(lmp, col, scale3(lin(lamp), 0.35))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Metallic"], g.m("MULTIPLY", rim, 0.8))
    g.put(b.inputs["Roughness"], g.mixf(rim, 0.55, 0.25))
    g.put(b.inputs["Emission Color"], lin(lamp))
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", lmp, on), g.m("MULTIPLY", flick, k)))
    g.link(g.bump(g.m("SUBTRACT", g.m("MULTIPLY", rim, 0.5), hole), strength=0.5, dist=0.003), b.inputs["Normal"])
    return m


def plug_proto(name="Fiche", sleeve="#1C1B1A"):
    """Fiche de standard : manchon noir, bague, pointe de laiton ; axe +Z (pointe en haut), origine au cul du manchon."""
    bm = bmesh.new()
    lathe_bm(bm, [(0.0, 0.0), (0.009, 0.0), (0.011, 0.01), (0.011, 0.055), (0.0085, 0.06), (0.0085, 0.064)], 16, 0)
    lathe_bm(bm, [(0.0, 0.063), (0.0042, 0.063), (0.0042, 0.1), (0.0048, 0.104), (0.0028, 0.112), (0.0, 0.113)], 12, 1)
    ob = mesh_obj(name, bm, [flat(name + "Manchon", sleeve, 0.4, coat=0.5), flat(name + "Laiton", "#D6B25A", 0.25, metal=1.0)])
    smooth_all(ob)
    return ob


def ribbon(name, pts, width=0.05, mat=None, tilt=None):
    """Ruban plat (bande magnetique) le long d'un chemin : courbe extrudee sans epaisseur."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.extrude = width / 2
    cu.bevel_depth = 0.0
    cu.twist_mode = "MINIMUM"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
        if tilt is not None:
            sp.points[i].tilt = tilt[i]
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))
