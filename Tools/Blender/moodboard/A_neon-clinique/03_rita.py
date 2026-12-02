# 03_rita : la degradation du visage de RITA selon son QI, cinq etats alignes comme des specimens sur leurs projecteurs :
# haute definition, polygones, pixels, caracteres ASCII, smiley. Legendes en calque d'interface (jauge de QI).
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/03_rita.py sortie.png [pct=50 samples=16] [ui=0]
import os
import sys
import math

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.0"), vend=80.0)
cam = S.Cam((0.0, -14.8, F("cz", "1.3")), (0.0, 0.0, F("tz", "2.55")), lens=F("lens", "36"))

SP = F("sp", "2.66")
FZ = F("fz", "3.2")
FH = F("fh", "2.4")
STATES = [("hd", "poli"), ("poly", "inquiet"), ("pix", "panique"), ("ascii", "bete"), ("smiley", None)]
XS = [(i - 2) * SP for i in range(5)]

# ------------------------------------------------------------------ salle : sol sombre brillant a joints lumineux, fond de baies
m_fl = S.newmat("A_SolLabo")
g = S.G(m_fl)
b = g.principled()
wx, wy, wz = g.sep(g.pos())
gx = g.m("FRACT", g.m("DIVIDE", g.m("ADD", wx, 0.5), 1.0))
gy = g.m("FRACT", g.m("DIVIDE", wy, 1.0))
seam = g.m("MAXIMUM", g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", gx, 0.5)), 0.006), g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", gy, 0.5)), 0.006))
fade = g.mr(wy, -10.0, 2.0, 1.0, 0.25)
b.inputs["Base Color"].default_value = (0.012, 0.015, 0.02, 1)
b.inputs["Roughness"].default_value = 0.16
b.inputs["Coat Weight"].default_value = 0.6
b.inputs["Coat Roughness"].default_value = 0.05
g.put(b.inputs["Emission Color"], S.E["glacier"])
g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", seam, fade), 0.6))
fl = kit.plane(loc=(0, 0, 0), size=60.0, material=m_fl, name="Sol")

# fond : deux rangees de baies dans la brume, tres en retrait
proto = S.rack_proto("BaieFond", led=F("bg_led", "4.0"), ledon=0.7)
pts, rots = [], []
for row_y in (9.0, 13.0):
    for i in range(-26, 27):
        pts.append((i * 0.6, row_y, 0.0))
        rots.append((0, 0, 0))
kit.scatter(proto, pts, rots, None, name="BaiesFond")
kit.cube(loc=(0, 8.2, 0.004), size=(40, 0.05, 0.008), material=S.emis("A_LigneFond", S.E["glacier"], 3.0), name="LigneFond")


# ------------------------------------------------------------------ projecteurs et visages
def projector(x, y, beam_top):
    m_body = S.m_paint("A_Projecteur", col=(0.03, 0.036, 0.046), rough=0.3, metal=0.75, coat=0.4, wear=0.25)
    m_ring = S.emis("A_ProjAnneau", S.E["glacier"], 6.0)
    m_lens = S.emis("A_ProjLentille", (0.75, 0.95, 1.0), 14.0)
    kit.cylinder(loc=(x, y, 0.09), r=0.42, depth=0.18, material=m_body, verts=48, name="ProjSocle")
    kit.cylinder(loc=(x, y, 0.22), r=0.3, depth=0.1, material=m_body, verts=48, name="ProjTete")
    t = kit.torus(loc=(x, y, 0.18), r1=0.405, r2=0.012, material=m_ring, name="ProjAnneau")
    kit.cylinder(loc=(x, y, 0.275), r=0.11, depth=0.01, material=m_lens, verts=32, name="ProjLentille")
    # faisceau : cone additif tres doux du projecteur au menton
    m = S.newmat("A_Faisceau%d" % int(x * 10))
    gg = S.G(m)
    ox, oy, oz = gg.sep(gg.obj())
    h = beam_top - 0.3
    f = gg.mr(oz, -h / 2, h / 2, 1.0, 0.15)
    lw = gg.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    k = gg.m("MULTIPLY", f, gg.m("POWER", lw.outputs["Facing"], 2.5))
    gg.additive((0.3, 0.75, 1.0), gg.m("MULTIPLY", k, F("beam", "0.5")))
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    kit.cone(loc=(x, y, 0.3 + h / 2), r1=0.1, r2=0.62, depth=h, material=m, verts=64, name="Faisceau")
    kit.point((x, y - 0.2, 0.45), energy=6.0, color=(0.4, 0.8, 1.0), radius=0.1).data.use_shadow = False


for i, (x, (st, ex)) in enumerate(zip(XS, STATES)):
    projector(x, 0.0, FZ - FH * 0.46)
    S.rita(Vector((x, 0.0, FZ)), FH, cam, state=st, expr=ex or "poli", hs=F("hs", "1.0"), pitch=0.0,
           disint=(0.35 if st == "poly" else 0.0), light_e=F("face_e", "35"), motes=(90 if st == "hd" else 0), name="RITA_%d" % i,
           lw=1.6)

# lumieres : contre-jours froids derriere la rangee, douche douce au-dessus
for s_ in (-1, 1):
    L_ = S.area_rect((s_ * 6.5, 3.0, 3.5), (s_ * 2.0, -1.0, 1.0), 2.0, 5.0, F("rim_e", "150"), (0.55, 0.8, 1.0), name="ContreJour")
    L_.data.specular_factor = 0.0
L_ = S.area_rect((0, -3.0, 7.0), (0, 0.0, 0.0), 14.0, 2.0, F("top_e", "120"), (0.7, 0.84, 1.0), name="Douche")
L_.data.specular_factor = 0.15
S.hall_fog(F("fog", "0.045"), (-14, -4, -0.5), (14, 18, 9), glow=0.0, top=0.35, top_z=(0.5, 6.0), name="BrumeLabo")
S.post(bloom=F("bloom", "0.7"), threshold=F("thr", "0.85"), vignette=F("vig", "0.35"), lift=0.6, dispersion=0.003)

for x in XS:
    print("SCREEN", round(x, 2), cam.scr((x, 0, FZ)), "bottom", cam.scr((x, 0, 0.0)))

OUT = kit.out_path()
if A("dry", "0") == "1":
    pass
elif A("ui", "1") == "1":
    clean = os.path.splitext(OUT)[0] + "_clean.png"
    S.render(clean)
    ov = S.Overlay("Legendes")
    GL = S.rgb("#7FD3FF")
    WH = S.rgb("#EAF6FF")
    DIM = S.rgb("#5F7A93")
    labels = [("QI 14 000", "HAUTE DÉFINITION"), ("QI 3 000", "POLYGONES"), ("QI 600", "PIXELS"), ("QI 90", "ASCII"), ("QI 3", "SMILEY")]
    yb = F("lab_y", "1000")
    xs_px = [cam.scr((x, 0, 0))[0] * 1920 for x in XS]
    # jauge : une ligne qui va de 14 000 a 0, graduee a chaque etat
    ov.line(xs_px[0] - 80, yb - 64, xs_px[-1] + 80, yb - 64, 2, GL, alpha=0.55, glow=True)
    ov.poly([(xs_px[-1] + 80, yb - 70), (xs_px[-1] + 92, yb - 64), (xs_px[-1] + 80, yb - 58)], GL, alpha=0.8)
    for k, (xp, (q, nm)) in enumerate(zip(xs_px, labels)):
        ov.rect(xp - 5, yb - 69, 10, 10, GL, glow=True)
        ov.text(xp, yb - 18, 34, q, WH, font=S.MONO, align="CENTER", weight=0.02, glow=True)
        ov.text(xp, yb + 20, 17, nm, GL, font=S.MONO, align="CENTER", weight=0.02, spacing=1.15)
    ov.text(70, 92, 24, "RITA  ·  DÉGRADATION DU VISAGE SELON LE QI", DIM, font=S.MONO, align="LEFT", weight=0.03, spacing=1.1)
    ov.line(70, 110, 380, 110, 2, GL, alpha=0.7)
    ov.render(clean, OUT, glow_sigma=6.0, glow_opacity=0.55)
    if A("keep_clean", "0") != "1":
        os.remove(clean)
else:
    S.render(OUT)
