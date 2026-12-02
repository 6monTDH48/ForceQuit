# 07_outils : les six paliers d'outils pendus au panneau perforé de Marco, comme dans une boutique.
# Clavier, extincteur, hache, masse, robot retourné, grenades IEM : six silhouettes qui ne se confondent pas.
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import style as st
from mathutils import Vector

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((float(A("cx", "0.0")), float(A("cy", "-4.45")), float(A("cz", "1.66"))), (0.0, 0.0, float(A("tz", "1.56"))), lens=float(A("lens", "38")))
st.key_light((float(A("kx", "0.42")), 0.62, -0.62), shadow=True, angle=0.5)
st.rim_light((1.0, 0.3, -0.5), A("rim", "jaune"), width=0.62)
PX = float(A("px", "4.5"))

# ------------------------------------------------------------------ le panneau perforé et son cadre
board_m = st.pattern_toon("panneau_perfore", "bleu", "#173C9E", kind="trous", cell=0.075, bar=0.17, axis="XZ", rim=0.0)
board = st.kit.cube(loc=(0, 0.03, 1.55), size=(6.0, 0.04, 3.4), material=board_m)
frame_m = st.toon("cadre_bois", "bois", rim=0.0)
for x in (-2.55, 2.55):
    st.ink(st.kit.cube(loc=(x, -0.0, 1.55), size=(0.12, 0.08, 3.4), material=frame_m, bevel=0.01), px=PX)
counter = st.kit.cube(loc=(0, -0.45, 0.25), size=(6.0, 1.0, 0.5), material=st.toon("comptoir", "rouge", rim=0.0), bevel=0.02)
st.ink(counter, px=PX)
top = st.kit.cube(loc=(0, -0.45, 0.52), size=(6.1, 1.05, 0.05), material=st.toon("comptoir_dessus", "#B0683A", shade="#7E4528", deep="#4E2A1C", rim=0.0), bevel=0.01)
st.ink(top, px=PX)

SL = [float(v) for v in A("slots", "-1.62,-0.97,-0.32,0.32,0.97,1.62").split(",")]
ZC = float(A("zc", "1.56"))

# 1. clavier, à plat sur deux crochets
kb, info = st.keyboard(name="Clavier", missing=())
KS = 1.32
kb.scale = (KS, KS, KS)
kb.rotation_euler = (math.radians(90), math.radians(-5), 0)
kb.location = (SL[0] - info["L"] * KS / 2, -0.035, ZC - info["D"] * KS / 2 + 0.06)
bpy.context.view_layer.update()
for o in (info["case"], info["caps"], info["stems"]):
    st.ink(o, px=PX)
for dx in (-0.2, 0.2):
    st.peg_hook(SL[0] + dx, ZC - info["D"] * KS / 2 + 0.03, 0.01, px=PX * 0.7)

# 2. extincteur, sur sa console
ext = st.extinguisher(px=PX)
ext.location = (SL[1], -0.16, ZC - 0.36)
ext.rotation_euler = (0, 0, math.radians(-12))
shelf_m = st.toon("console", "acier", rim=1.0, gloss=0.6)
st.ink(st.kit.cube(loc=(SL[1], -0.1, ZC - 0.385), size=(0.36, 0.26, 0.04), material=shelf_m, bevel=0.008), px=PX)
st.ink(st.kit.cube(loc=(SL[1], -0.008, ZC - 0.5), size=(0.05, 0.04, 0.26), material=shelf_m, bevel=0.008), px=PX)
st.ink(st.kit.torus(loc=(SL[1], -0.16, ZC - 0.0), r1=0.124, r2=0.012, material=st.toon("sangle", "encre", rim=1.0, dots=0.0)), px=PX * 0.7)

# 3. hache, en biais
ax = st.fire_axe(px=PX)
AXA = math.radians(float(A("axa", "-15")))
ax0 = (SL[2] + 0.11, ZC - 0.5)
ax.location = (ax0[0], -0.08, ax0[1])
ax.rotation_euler = (0, AXA, 0)
for zh in (ZC + 0.12, ZC - 0.28):
    st.peg_hook(ax0[0] + (zh - ax0[1]) * math.tan(AXA) - 0.035, zh - 0.03, 0.01, px=PX * 0.7)

# 4. masse, en biais dans l'autre sens
sh = st.sledgehammer(px=PX)
SHA = math.radians(float(A("sha", "12")))
sh0 = (SL[3] - 0.1, ZC - 0.52)
sh.location = (sh0[0], -0.09, sh0[1])
sh.rotation_euler = (0, SHA, 0)
for zh in (ZC + 0.1, ZC - 0.28):
    st.peg_hook(sh0[0] + (zh - sh0[1]) * math.tan(SHA) + 0.04, zh - 0.03, 0.01, px=PX * 0.7)

# 5. robot retourné, assis sur une tablette
plank_m = st.toon("tablette", "bois", rim=0.0)
st.ink(st.kit.cube(loc=(SL[4], -0.2, ZC - 0.42), size=(0.56, 0.42, 0.05), material=plank_m, bevel=0.01), px=PX)
for dx in (-0.2, 0.2):
    st.ink(st.kit.cube(loc=(SL[4] + dx, -0.06, ZC - 0.5), size=(0.04, 0.14, 0.12), material=shelf_m, bevel=0.006), px=PX * 0.8)
rb = st.turned_robot(px=PX)
rb.location = (SL[4], -0.22, ZC - 0.395)
rb.rotation_euler = (0, 0, math.radians(float(A("rbr", "-14"))))
rb.scale = (1.02, 1.02, 1.02)

# 6. grenades IEM, deux en stock sur leur tablette
st.ink(st.kit.cube(loc=(SL[5], -0.2, ZC - 0.42), size=(0.56, 0.42, 0.05), material=plank_m, bevel=0.01), px=PX)
for dx in (-0.2, 0.2):
    st.ink(st.kit.cube(loc=(SL[5] + dx, -0.06, ZC - 0.5), size=(0.04, 0.14, 0.12), material=shelf_m, bevel=0.006), px=PX * 0.8)
for k, (dx, dy, s, rz) in enumerate(((-0.1, -0.12, 1.8, 18), (0.1, -0.27, 1.95, -24))):
    g = st.emp_grenade(name="IEM%d" % k, px=PX)
    g.location = (SL[5] + dx, dy, ZC - 0.395)
    g.scale = (s, s, s)
    g.rotation_euler = (0, 0, math.radians(rz))

# ------------------------------------------------------------------ étiquettes : numéro et nom
NAMES = ["CLAVIER", "EXTINCTEUR", "HACHE", "MASSE", "ROBOT", "GRENADE IEM"]
ZL = float(A("zl", "0.9"))
for i, (x, nm) in enumerate(zip(SL, NAMES)):
    cp, (rw, rh) = st.caption(nm, (0, 0, 0), size=0.066, fill="blanc", w=0.013, shadow=(0.018, -0.018), pad=(0.06, 0.045))
    cp.location = (x + 0.03, -0.06, ZL)
    cp.rotation_euler = (math.radians(90), math.radians([-2, 1.5, -1, 2, -1.5, 1][i]), 0)
    bd = st.badge(str(i + 1), (0, 0, 0), r=0.064, fill="jaune", w=0.013)
    bd.location = (x + 0.03 - rw / 2 - 0.01, -0.075, ZL + 0.06)
    bd.rotation_euler = (math.radians(90), math.radians(-8), 0)

# ------------------------------------------------------------------ enseigne
sign = st.empty("Enseigne", (0, -0.05, float(A("signz", "2.4"))))
t = st.text_mesh("MARCO OCCASIONS", size=0.27, extrude=0.05, mats=(st.toon("ens_face", "blanc", rim=0.0, flat=1.0, dots=0.0, cast=False), st.toon("ens_flanc", "rouge", rim=0.0, bias=0.15, cast=False)), parent=sign, offset=0.008)
t.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.update()
st.ink(t, px=PX * 1.2)
board2 = st.kit.cube(loc=(0, 0.04, 0.0), size=(t.dimensions.x + 0.5, 0.05, 0.46), material=st.toon("ens_fond", "rouge", rim=0.0), bevel=0.02)
board2.parent = sign
bpy.context.view_layer.update()
st.ink(board2, px=PX * 1.2)
sub, _ = st.caption("6 PALIERS D'OUTILS", (0, 0, 0), size=0.075, fill="jaune", w=0.012, shadow=(0.018, -0.018), pad=(0.07, 0.045))
sub.location = (float(A("subx", "1.42")), -0.09, float(A("signz", "2.4")) - 0.27)
sub.rotation_euler = (math.radians(90), math.radians(4), 0)
sign.rotation_euler = (0, math.radians(-1.5), 0)

# reflets d'outils neufs et pastille promo
for (gx, gy, gs, seed) in ((0.344, 0.652, 0.07, 1), (0.646, 0.676, 0.06, 2), (0.292, 0.64, 0.05, 3), (0.94, 0.5, 0.05, 4), (0.86, 0.47, 0.04, 5), (0.137, 0.585, 0.045, 6)):
    st.spark(st.from_screen(gx, gy, 4.2), size=gs, n=4, c="blanc", core="jaune", w=gs * 0.12, seed=seed, tilt=0)
promo = st.empty("Promo", st.from_screen(float(A("prx", "0.205")), float(A("pry", "0.665")), 4.25))
st.inked_shape("promo_etoile", st.star_pts(14, 0.2, 0.15, jitter=0.12, seed=3), st.flat("promo_jaune", "jaune"), w=0.016, parent=promo)
tp = st.text_mesh("PROMO !", size=0.072, extrude=0.0, mats=(st.flat("txt_rouge", "rouge"),), parent=promo)
tp.location = (0, -0.005, 0.004)
st.face_cam(promo, tilt=14)
st.no_shadow(promo)

st.backdrop("bleu")
st.post(bloom=0.0)
st.render(OUT)
