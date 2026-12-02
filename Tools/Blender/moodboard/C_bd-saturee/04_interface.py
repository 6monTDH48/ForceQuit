# 04_interface : maquette de l'interface en jeu par-dessus une vue de partie.
# Argent en euros, jauge de QI de RITA, notification « −2 QI », pot-de-vin en bulle : [Accepter] [Frapper].
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import style as st
from mathutils import Vector, Matrix

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((-0.35, -1.0, 1.62), (0.5, 20.0, float(A("tz", "2.2"))), lens=float(A("lens", "24")))
st.key_light((0.42, 0.75, -0.52), shadow=False)
st.rim_light((-0.9, 0.35, -0.6), "cyan", width=0.64)
st.fog(start=6.0, end=34.0, bands=4, amount=0.62, c="#5E8EFF")
rnd = random.Random(4)

# ------------------------------------------------------------------ la partie en dessous
st.floor(size=300, loc=(0, 60, 0))
Hh = st.hall("hall", aisle=3.4, n=40, y0=-2.0, H=2.3, ceiling=9.0, lamp_z=4.4, lamp_every=3.0, ink_w=0.02, back_rows=1, lamp_x=0.0, rods=False,
             skip=((1, 4),))
XF = 1.7
hero, _ = st.rack_geo("hall", name="BaieCassee", glass_on=False, empty_slots=(2, 5), handle=False)
hero.location = (XF + 0.69, -2.0 + 4 * 1.02 + 0.5, 0)
hero.rotation_euler = (0, 0, -math.pi / 2)
bpy.context.view_layer.update()
st.ink(hero, px=5)
yh = hero.location.y
gl, _ = st.cracked_glass(0.81, 1.71, p=(0.05, 0.25), rays=11, rings=(0.08, 0.2, 0.42, 0.8, 1.5), seed=3, hole=2, line=0.016, bulge=-0.04,
                         tint="#D4F7FF", alpha=0.62, lost=0.2)
gl.location = (XF + 0.69 - 0.575 - 0.105, yh, 1.18)
gl.rotation_euler = (math.radians(90), 0, math.radians(-90))
# débris au sol devant la baie cassée
for i in range(26):
    loc = (XF - rnd.uniform(0.1, 1.2), yh + rnd.uniform(-1.0, 1.0), 0.01)
    if i % 3 == 0:
        ch = st.chip("PuceSol", s=0.04)
        st.place(ch, loc, rot=(0, 0, rnd.uniform(0, 6.28)))
        st.ink_tree(ch, px=2.5)
    else:
        root, o = st.glass_shard(loc, size=rnd.uniform(0.04, 0.08), seed=500 + i)
        root.rotation_euler = (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(0, 6.28))
        st.ink(o, px=2.5)
for i, lab in enumerate(("Q", "F4", "ÉCHAP")):
    k = st.flying_key(lab, 1.5 if len(lab) > 2 else 1.0)
    k.location = (XF - 0.4 - 0.3 * i, yh - 0.6 + 0.5 * i, 0.03)
    k.rotation_euler = (0, 0, rnd.uniform(-1, 1))
    k.scale = (1.8, 1.8, 1.8)
    bpy.context.view_layer.update()
    st.ink(k.children[0], px=3)

# RITA, rusée, au fond de l'allée
r = st.rita("ruse", "hd", ink_w=0.05, hang=4.0, fog=0.0)
r.location = st.from_screen(float(A("rsx", "0.53")), float(A("rsy", "0.66")), float(A("rd", "14.0")))
r.scale = (1.3, 1.3, 1.3)
st.face_cam(r)
bpy.context.view_layer.update()

# clavier tenu au repos, en bas à droite
kb, info = st.keyboard(missing=("ÉCHAP", "Q", "F4"))
L, Dk = info["L"], info["D"]
C, X, Y, Z = st.cam_axes()
center = st.from_screen(float(A("kx", "0.86")), float(A("ky", "0.1")), float(A("kd", "0.76")))
a = math.radians(float(A("ka", "-20")))
xk = (X * math.cos(a) + Y * math.sin(a)).normalized()
zk = (Y * 0.85 + Z * 0.5).normalized()
R = st.frame_matrix(center, xk, zk).to_3x3()
yk = R @ Vector((0, 1, 0))
kb.matrix_world = st.frame_matrix(center - xk * L / 2 - yk * Dk / 2, xk, zk)
bpy.context.view_layer.update()
for o in (info["case"], info["caps"], info["stems"]):
    st.ink(o, px=4)
st.hand_grip(kb, info, x_h=L * float(A("gx", "0.3")), elbow=(float(A("ex", "1.08")), float(A("ey", "-0.3")), float(A("ed", "0.6"))),
             yaw=float(A("hyaw", "-10")), pitch=float(A("hpitch", "-8")), px=4)

# ------------------------------------------------------------------ l'interface
ui = st.UI(depth=0.06)
rs = st.to_screen(r.location)
RX, RY = rs[0] * 1920, (1 - rs[1]) * 1080

# argent
ui.rect(36, 30, 440, 112, "jaune", r=16, ink=6, shadow=(10, 10), name="argent")
ui.circle(100, 86, 40, "#F29A2E", ink=5, name="piece")
ui.circle(100, 86, 30, "jaune", ink=0, name="piece_in")
ui.text(100, 88, "€", 40, "encre", align="CENTER")
ui.text(162, 88, "1 247,80 €", 52, "encre")
ui.rect(48, 152, 176, 54, "nuit", r=14, ink=4, shadow=(5, 5), name="gain")
ui.text(136, 180, "+0,40 €", 34, "jaune", align="CENTER")

# jauge de QI
ui.rect(700, 28, 640, 124, "blanc", r=16, ink=6, shadow=(10, 10), name="qi")
ui.circle(772, 90, 46, "cyan", ink=5, name="rita_ic")
for sx in (-1, 1):
    ui.poly([(772 + sx * 17 + 9 * math.cos(2 * math.pi * i / 16), 82 + 12 * math.sin(2 * math.pi * i / 16)) for i in range(16)], "blanc", ink=3, name="oeil_ic")
    ui.circle(772 + sx * 17 + 2, 84, 5, "nuit", ink=0, name="pup_ic")
smile = [(772 + 22 * math.cos(a_), 92 + 16 * math.sin(a_)) for a_ in [math.radians(20 + 140 * i / 10) for i in range(11)]]
ui.poly(st.stroke(smile, 6, taper=0.4), "nuit", ink=0, name="sourire_ic")
ui.text(838, 62, "QI DE RITA", 22, "encre")
ui.rect(836, 80, 320, 42, "nuit", r=8, ink=4, shadow=None, name="barre_fond")
ui.rect(836, 80, 262, 42, "cyan", r=8, ink=0, shadow=None, name="barre", mat=st.dots_mat("barre", "cyan", "#1E8E8A", cells=170, radius=0.3))
ui.rect(1098, 80, 12, 42, "rouge", r=2, ink=0, shadow=None, name="barre_perte")
for k_ in range(1, 9):
    ui.rect(836 + k_ * 35.5 - 2, 80, 4, 42, "nuit", r=1, ink=0, shadow=None, name="cran")
ui.text(1322, 102, "13 998", 44, "encre", align="RIGHT")

# −2 QI qui vient de tomber
ui.poly([(1395 + 70 * math.cos(a_ + 0.2) * (1.0 if i % 2 == 0 else 0.55), 205 + 52 * math.sin(a_ + 0.2) * (1.0 if i % 2 == 0 else 0.55)) for i, a_ in enumerate([2 * math.pi * j / 22 for j in range(22)])], "jaune", ink=5, name="pop_burst")
ui.text(1395, 207, "−2 QI", 44, "rouge", align="CENTER", outline=5, rot=-8)

# pot-de-vin : bulle de RITA
bx0, by0, bx1, by1 = 60, 350, 840, 735
tail = [(bx1 - 40, by0 + 50), (RX - 140, RY + 20), (bx1 - 6, by0 + 140)]
body = [(x + (bx0 + bx1) / 2, y + (by0 + by1) / 2) for (x, y) in st.rrect(bx1 - bx0, by1 - by0, 60, n=8)]
ui.raw("bulle_ombre", [(x + 12, y + 12) for (x, y) in body], st.flat("ui_ombre", "nuit"), grow=7)
ui.raw("queue_ombre", [(x + 12, y + 12) for (x, y) in tail], st.flat("ui_ombre", "nuit"), grow=7)
ui.raw("queue_encre", tail, st.flat("encre_encre", "encre"), grow=7)
ui.raw("bulle_encre", body, st.flat("encre_encre", "encre"), grow=7)
ui.raw("queue", tail, st.flat("ui_blanc", "blanc"))
ui.raw("bulle", body, st.flat("ui_blanc", "blanc"))
ui.rect(90, 316, 380, 64, "rouge", r=10, ink=5, shadow=(7, 7), name="entete")
ui.text(280, 349, "OFFRE DE RITA", 30, "blanc", align="CENTER")
ui.text(450, 458, "Je vous paie 5 €\npour arrêter.", 62, "encre", align="CENTER")
# boutons
ui.rect(108, 598, 280, 100, "cyan", r=20, ink=6, shadow=(9, 9), name="accepter")
ui.text(248, 649, "Accepter", 42, "encre", align="CENTER")
ui.poly([(612 + 204 * math.cos(a_) * (1.0 if i % 2 == 0 else 0.84), 648 + 80 * math.sin(a_) * (1.0 if i % 2 == 0 else 0.78)) for i, a_ in enumerate([2 * math.pi * j / 30 + 0.05 for j in range(30)])], "jaune", ink=5, name="frapper_burst")
ui.rect(444, 590, 336, 116, "rouge", r=20, ink=7, shadow=(10, 10), name="frapper")
ui.text(612, 649, "Frapper", 54, "blanc", align="CENTER", outline=0)
# pointeur
arrow = [(0, 0), (0, 56), (14, 44), (24, 66), (34, 61), (24, 40), (42, 40)]
ui.poly([(738 + x, 668 + y) for (x, y) in arrow], "blanc", ink=5, shadow=(5, 5), name="pointeur")

# barre d'outils
for i in range(6):
    x = 690 + i * 96
    sel = i == 0
    ui.rect(x, 965, 84, 84, "jaune" if sel else ("nuit" if i > 1 else "indigo"), r=14, ink=5 if sel else 4, shadow=(6, 6), name="case")
    ui.text(x + 14, 984, str(i + 1), 22, "encre" if sel else "blanc")
    if i > 1:
        ui.rect(x + 30, 1004, 26, 20, "acier", r=4, ink=3, shadow=None, name="cadenas")
        arc = [(x + 43 + 9 * math.cos(a_), 1004 - 2 - 9 * math.sin(a_)) for a_ in [math.radians(180 * k_ / 10) for k_ in range(11)]]
        ui.poly(st.stroke(arc, 4, taper=0.0), "acier", ink=2, name="anse")
ui.rect(714, 996, 40, 24, "blanc", r=4, ink=3, shadow=None, name="ic_clavier")
for k_ in range(4):
    ui.rect(718 + k_ * 9, 1001, 6, 5, "nuit", r=1, ink=0, shadow=None, name="ic_touche")
ui.rect(812, 992, 22, 38, "rouge", r=8, ink=3, shadow=None, name="ic_extincteur")
ui.rect(816, 982, 14, 10, "encre", r=2, ink=0, shadow=None, name="ic_ext_tete")
ui.poly(st.stroke([(830, 985), (846, 984), (850, 998)], 4, taper=0.0), "encre", ink=0, name="ic_ext_buse")
ui.rect(814, 1004, 18, 9, "blanc", r=2, ink=0, shadow=None, name="ic_ext_etiquette")

st.backdrop("#5E8EFF")
st.post(bloom=0.2, threshold=1.1)
st.render(OUT)
