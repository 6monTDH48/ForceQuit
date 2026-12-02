# 07_outils : les six paliers d'outils dans les niches retroeclairees d'un mur d'acier perfore, comme une vitrine.
# Le contre-jour glacier detache chaque silhouette ; l'etiquette ambre donne le prix (l'ambre est la couleur du joueur).
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/07_outils.py sortie.png [pct=50 samples=16] [ui=0]
import os
import sys
import math

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.0"), vend=60.0)
cam = S.Cam((0.0, F("cy", "-4.3"), F("cz", "1.15")), (0.0, 0.0, F("tz", "1.08")), lens=F("lens", "34"))

W = [0.64, 0.5, 0.58, 0.52, 0.72, 0.5]
P = 0.075
X0 = -(sum(W) + P * (len(W) + 1)) / 2
ZS, ZT, YB, YF = 0.5, 1.8, 0.32, -0.06
NAMES = [("01", "CLAVIER", "OFFERT"), ("02", "EXTINCTEUR", "45 €"), ("03", "HACHE", "180 €"), ("04", "MASSE", "900 €"),
         ("05", "ROBOT RETOURNÉ", "4 500 €"), ("06", "GRENADE IEM", "12 000 €")]

m_pil = S.m_paint("A_Pilastre", col=(0.03, 0.035, 0.045), rough=0.36, metal=0.7, coat=0.3, wear=0.3)
m_wall = S.m_perforated("A_MurPerfore", col=(0.035, 0.04, 0.05), pitch=0.014, r=0.0045, metal=0.6, glow=S.E["glacier"], glow_s=0.0)
m_shelf = S.m_paint("A_Tablette", col=(0.32, 0.34, 0.37), rough=0.24, metal=1.0, coat=0.2)
m_strip = S.emis("A_Liseret", S.E["glacier"], F("strip_e", "9"))
m_cab = S.m_paint("A_Meuble", col=(0.018, 0.021, 0.027), rough=0.32, metal=0.6, coat=0.5, coat_r=0.04)
m_plate = S.m_simple("A_Plaque", (0.004, 0.005, 0.007), 0.12, coat=1.0, coat_r=0.02)
m_num = S.emis("A_PlaqueNum", (0.4, 0.85, 1.0), 7.0)
m_name = S.emis("A_PlaqueNom", (0.78, 0.9, 1.0), 4.0)
m_price = S.emis("A_PlaquePrix", S.E["ambre"], 9.0)
m_hook = S.m_chrome()


def back_panel(name, cx, w):
    """Fond de niche : plaque laiteuse retroeclairee, plus claire au centre (en Unity : un quad emissif a degrade)."""
    m = S.newmat(name + "M")
    g = S.G(m)
    ox, oy, oz = g.sep(g.obj())
    rx = g.m("ABSOLUTE", g.m("DIVIDE", ox, w * 0.5))
    rz = g.m("ABSOLUTE", g.m("DIVIDE", g.m("SUBTRACT", oz, 0.12), (ZT - ZS) * 0.5))
    f = g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.m("POWER", rx, 3.0), clamp=True), g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("POWER", rz, 2.0), 0.7), clamp=True))
    out = g.out()
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], (0.5, 0.82, 1.0))
    g.put(e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", f, F("panel_e", "2.6")), 0.15))
    g.link(e.outputs[0], out.inputs["Surface"])
    pl = kit.plane(loc=(cx, YB, (ZS + ZT) / 2), size=1.0, rot=(math.radians(90), 0, 0), material=m, name=name)
    pl.scale = (w, ZT - ZS, 1.0)
    return pl


# ------------------------------------------------------------------ mur, niches, meuble, etiquettes
centers = []
x = X0 + P
for i, w in enumerate(W):
    centers.append(x + w / 2)
    x += w + P
xs_p = [X0 + P / 2]
acc = X0 + P
for w in W:
    acc += w
    xs_p.append(acc + P / 2)
    acc += P
TOTW = sum(W) + P * (len(W) + 1)
for xp in xs_p:
    kit.cube(loc=(xp, (YB + YF) / 2, 1.3), size=(P, YB - YF, 2.6), material=m_pil, bevel=0.006, name="Pilastre")
kit.cube(loc=(0, YB + 0.03, 1.3), size=(TOTW + 3.0, 0.04, 2.6), material=m_wall, name="MurFond")
for s_ in (-1, 1):
    kit.cube(loc=(s_ * (TOTW / 2 + 0.75), YF + 0.02, 1.3), size=(1.5, 0.04, 2.6), material=m_wall, name="MurLateral")
kit.cube(loc=(0, (YB + YF) / 2, ZT + 0.06), size=(TOTW, YB - YF, 0.12), material=m_pil, bevel=0.006, name="Linteau")
kit.cube(loc=(0, (YB + YF) / 2, ZT + 0.45), size=(TOTW, YB - YF, 0.66), material=m_cab, name="Fronton")
kit.cube(loc=(0, (YB + YF) / 2 - 0.01, ZS / 2 - 0.01), size=(TOTW, YB - YF + 0.02, ZS - 0.02), material=m_cab, bevel=0.006, name="Meuble")
kit.cube(loc=(0, YF - 0.012, ZT - 0.003), size=(TOTW, 0.01, 0.012), material=m_strip, name="LiseretHaut")
kit.cube(loc=(0, YF - 0.035, 0.015), size=(TOTW + 0.04, 0.012, 0.012), material=S.emis("A_LiseretSol", S.E["glacier"], 3.0), name="LiseretSol")
for i, (cx, w) in enumerate(zip(centers, W)):
    back_panel("Fond%d" % i, cx, w)
    kit.cube(loc=(cx, (YB + YF) / 2, ZS - 0.02), size=(w, YB - YF, 0.04), material=m_shelf, bevel=0.004, name="Tablette")
    kit.cube(loc=(cx, YF - 0.002, ZS - 0.004), size=(w, 0.006, 0.006), material=m_strip, name="LiseretTablette")
    kit.cube(loc=(cx, (YB + YF) / 2, ZT - 0.012), size=(w - 0.04, 0.12, 0.014), material=S.emis("A_Plafonnier", (0.75, 0.9, 1.0), 12.0), name="Plafonnier")
    L_ = S.area_rect((cx, 0.05, ZT - 0.04), (cx, 0.0, ZS), w * 0.8, 0.2, F("top_e", "14"), (0.78, 0.9, 1.0), name="Douche")
    L_.data.spread = math.radians(110)
    S.limit(L_, 2.2)
    # plaque : numero glacier, nom, prix ambre
    num, nm, price = NAMES[i]
    pz = 0.29
    kit.cube(loc=(cx, YF - 0.032, pz), size=(w - 0.04, 0.012, 0.3), material=m_plate, bevel=0.004, name="Plaque")
    for body, size, mat, dz, font in ((num, 0.085, m_num, 0.075, S.MONO), (nm, 0.05 if len(nm) < 12 else 0.044, m_name, -0.012, S.INTER),
                                       (price, 0.058, m_price, -0.095, S.MONO)):
        t = S.text_obj(body, size, mat, font=font, offset=size * (0.02 if font == S.MONO else 0.01), name="Etiquette")
        t.location = (cx, YF - 0.0392, pz + dz)
        t.rotation_euler = (math.radians(90), 0, 0)
        t.data.align_y = "CENTER"

# enseigne au neon sur le fronton
sign = S.text_obj(A("sign", "OUTILLAGE"), 0.15, S.emis("A_Enseigne", (0.45, 0.85, 1.0), F("sign_e", "12")), font=S.MONO, offset=0.003, spacing=1.25, name="Enseigne")
sign.location = (0, YF - 0.012, ZT + 0.3)
sign.rotation_euler = (math.radians(90), 0, 0)
kit.cube(loc=(0, YF - 0.004, ZT + 0.3), size=(1.5, 0.008, 0.26), material=S.m_simple("A_EnseigneFond", (0.004, 0.005, 0.007), 0.2, coat=1.0), name="EnseigneFond")
S.limit(S.area_rect((0, YF - 0.4, ZT + 0.3), (0, YF, ZT + 0.3), 1.3, 0.2, F("sign_l", "6"), (0.45, 0.85, 1.0), name="EnseigneLueur"), 1.5)

# ------------------------------------------------------------------ les outils
c = centers
# 1. clavier, debout et incline sur son chevalet
KB = S.keyboard("Clavier")
KBM = (Matrix.Translation((c[0], 0.2, F("kb_z", "1.08"))) @ Matrix.Rotation(math.radians(F("kb_rot", "-34")), 4, "Y")
       @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((-S.KB_L / 2, 0, -0.012)))
KB.matrix_world = KBM
for u in (0.2, 0.8):
    pg = KBM @ Vector((S.KB_L * u, -S.KB_D / 2 - 0.006, 0.01))
    kit.cylinder(loc=(pg.x, (YB + pg.y) / 2, pg.z), r=0.006, depth=YB - pg.y, rot=(math.radians(90), 0, 0), material=S.m_chrome(), verts=10, name="Crochet")
st = KBM @ Vector((S.KB_L * 0.86, S.KB_D / 2 + 0.004, 0.009))
S.cord(st, [st + Vector((0.03, -0.02, 0.02)), Vector((c[0] + 0.2, 0.14, 1.12)), Vector((c[0] + 0.22, 0.12, 0.85)), Vector((c[0] + 0.12, 0.1, 0.66)),
            Vector((c[0] - 0.02, 0.08, ZS + 0.06))], res=160)
# 2. extincteur
ext = S.extinguisher()
ext.location = (c[1] + 0.03, 0.12, ZS)
ext.rotation_euler = (0, 0, math.radians(F("ext_rz", "-12")))
# 3. hache, accrochee tete en haut
ax = S.fire_axe()
ax.location = (c[2] - 0.02, 0.17, ZS + 0.18)
ax.rotation_euler = (0, math.radians(F("axe_ry", "-7")), 0)
# 4. masse
sl = S.sledgehammer()
sl.location = (c[3], 0.17, ZS + 0.18)
sl.rotation_euler = (0, math.radians(F("sl_ry", "6")), 0)
for (cx, z) in ((c[2], ZS + 0.3), (c[2], ZS + 0.92), (c[3], ZS + 0.3), (c[3], ZS + 0.9)):
    for s_ in (-1, 1):
        kit.cylinder(loc=(cx + s_ * 0.035, YB - 0.05, z), r=0.006, depth=0.1, rot=(math.radians(90), 0, 0), material=m_hook, verts=10, name="Crochet")
# 5. robot retourne
rb = S.robot(note="À nous !")
rb.location = (c[4] + 0.02, 0.08, ZS)
rb.rotation_euler = (0, 0, math.radians(F("rb_rz", "-14")))
rb.scale = (1.25, 1.25, 1.25)
# 6. grenade IEM sur son socle
m_ped = S.m_paint("A_Socle", col=(0.05, 0.056, 0.066), rough=0.25, metal=0.9, coat=0.4)
S.lathe("Socle", [(0, ZS), (0.085, ZS), (0.085, ZS + 0.26), (0.072, ZS + 0.275), (0.072, ZS + 0.3), (0, ZS + 0.3)], 48, [m_ped])
kit.torus(loc=(c[5], 0.1, ZS + 0.268), r1=0.08, r2=0.004, material=S.emis("A_SocleAnneau", S.E["glacier"], 10.0), name="SocleAnneau")
bpy.data.objects["Socle"].location = (c[5], 0.1, 0)
gr = S.emp_grenade(glow=F("emp_glow", "14"))
gr.location = (c[5], 0.1, ZS + 0.3)
gr.rotation_euler = (0, math.radians(8), math.radians(20))
gr.scale = (2.1, 2.1, 2.1)
S.limit(kit.point((c[5], -0.05, ZS + 0.42), energy=F("emp_e", "3"), color=(0.4, 0.8, 1.0), radius=0.04), 1.0)

# ------------------------------------------------------------------ sol, lumieres, brume
m_fl = S.newmat("A_SolVitrine")
g = S.G(m_fl)
b = g.principled()
wx, wy, wz = g.sep(g.pos())
seam = g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", wx, 0.8)), 0.5)), 0.004)
b.inputs["Base Color"].default_value = (0.01, 0.012, 0.016, 1)
b.inputs["Roughness"].default_value = 0.24
b.inputs["Coat Weight"].default_value = 0.8
b.inputs["Coat Roughness"].default_value = 0.03
g.put(b.inputs["Emission Color"], S.E["glacier"])
g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", seam, 0.08))
kit.plane(loc=(0, -3.0, 0), size=14.0, material=m_fl, name="Sol")
key = S.area_rect((-1.2, -3.2, 1.7), (0, 0.1, 1.0), 3.0, 1.2, F("key_e", "150"), (0.86, 0.92, 1.0), name="Face")
key.data.specular_factor = 0.6
fill = S.area_rect((2.4, -2.4, 0.9), (0, 0.1, 0.9), 1.5, 1.5, F("fill_e", "40"), (1.0, 0.82, 0.62), name="Chaud")
fill.data.specular_factor = 0.0  # pas de reflet du softbox chaud sur les plaques laquees
S.hall_fog(F("fog", "0.012"), (-7, -8, -0.2), (7, 0.36, 4.0), glow=0.0, top=0.6, top_z=(0.3, 2.6), name="BrumeVitrine")
S.post(bloom=F("bloom", "0.55"), threshold=F("thr", "0.9"), vignette=F("vig", "0.32"), lift=0.5, dispersion=0.002)
for i, cx in enumerate(centers):
    print("SCREEN niche", i, cam.scr((cx, 0.1, ZS)), cam.scr((cx, 0.1, ZT)))

OUT = kit.out_path()
if A("dry", "0") == "1":
    pass
elif A("ui", "1") == "1":
    clean = os.path.splitext(OUT)[0] + "_clean.png"
    S.render(clean)
    ov = S.Overlay("Legende")
    GL = S.rgb("#7FD3FF")
    DIM = S.rgb("#5F7A93")
    ov.text(70, 92, 24, "LES SIX PALIERS D'OUTILS", DIM, font=S.MONO, align="LEFT", weight=0.03, spacing=1.1)
    ov.line(70, 110, 380, 110, 2, GL, alpha=0.7)
    ov.render(clean, OUT, glow_sigma=6.0, glow_opacity=0.5)
    if A("keep_clean", "0") != "1":
        os.remove(clean)
else:
    S.render(OUT)
