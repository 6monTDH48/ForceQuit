# 03_rita : la dégradation du visage de RITA selon son QI, en un escalier qui descend de gauche à droite.
# Haute définition, polygones, pixels, caractères ASCII, simple smiley.
import os
import sys
import math
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import style as st
from mathutils import Vector

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((float(A("cx", "0.0")), float(A("cy", "-24.0")), float(A("cz", "4.4"))), (0.0, 0.0, float(A("tz", "5.15"))), lens=float(A("lens", "41")))
st.key_light((0.45, 0.6, -0.65), shadow=True)
st.rim_light((1.0, 0.3, -0.5), "cyan", width=0.6)

STATES = [("hd", "sourire", "HAUTE DÉFINITION", "QI 14 000"),
          ("poly", "supplie", "POLYGONES", "QI 3 000"),
          ("pixel", "panique", "PIXELS", "QI 900"),
          ("ascii", "bete", "ASCII", "QI 80"),
          ("smiley", "sourire", "SMILEY", "QI 3")]
SP = float(A("sp", "3.55"))
STEP = float(A("step", "0.75"))
H0 = float(A("h0", "0.56"))
X0 = -2 * SP
floor_m = st.toon("scene_sol", "indigo", rim=0.0)
fl = st.kit.cube(loc=(0, 0.6, -2.5), size=(40, 5.0, 5.0), material=floor_m)
st.ink(fl, px=5)
ped_m = st.toon("socle", "bleu", rim=0.0)
ped_top = st.toon("socle_dessus", "#5D9BFF", shade="#2D7FF9", deep="#2147B8", rim=0.0)
plaque_m = st.toon("plaque", "blanc", rim=0.0, flat=0.6)
for i, (state, expr, name, qi) in enumerate(STATES):
    x = X0 + i * SP
    h = H0 + STEP * (4 - i)
    ped = st.kit.cube(loc=(x, 0, h / 2), size=(SP * 0.86, 2.2, h), material=ped_m, bevel=0.06)
    st.ink(ped, px=5)
    top = st.kit.cube(loc=(x, 0, h + 0.06), size=(SP * 0.9, 2.3, 0.12), material=ped_top, bevel=0.04)
    st.ink(top, px=5)
    # plaque du QI sur la face du socle
    pl = st.empty("Plaque", (x, -1.13, max(0.36, h * 0.5)))
    t = st.text_mesh(qi, size=0.42, extrude=0.03, mats=(st.flat("qi_txt", "encre"),), parent=pl)
    t.rotation_euler = (math.radians(90), 0, 0)
    t.location = (0, -0.06, 0)
    bpy.context.view_layer.update()
    wv = t.dimensions.x + 0.36
    box = st.kit.cube(loc=(x, -1.14, max(0.36, h * 0.5)), size=(wv, 0.05, 0.62), material=st.toon("plaque_" + str(i), "jaune" if i == 0 else ("rouge" if i == 4 else "blanc"), rim=0.0, flat=0.7), bevel=0.02)
    st.ink(box, px=4)
    if i == 4:
        t.data.materials[0] = st.flat("qi_txt_b", "blanc")
    # le moniteur
    r = st.rita(expr, state, ink_w=0.03, name="RITA_" + state, fog=0.0)
    S_ = float(A("rs", "1.05"))
    r.scale = (S_, S_, S_)
    r.location = (x, 0.0, h + 0.12 + 1.55 * S_)
    st.face_cam(r, tilt=[0, 3, -4, 7, -13][i])
    # pied du moniteur
    neck = st.kit.cylinder(loc=(x, 0.25, h + 0.12 + 0.3), r=0.18, depth=0.6, material=st.toon("pied", "creme", rim=1.0), verts=24)
    st.ink(neck, px=4)
    foot = st.kit.cylinder(loc=(x, 0.25, h + 0.17), r=0.6, depth=0.1, material=st.toon("pied", "creme", rim=1.0), verts=32)
    st.ink(foot, px=4)
    # nom de l'état, en cartouche au-dessus
    cp, _ = st.caption(name, (0, 0, 0), size=0.4, fill="blanc" if i else "jaune", w=0.035, shadow=(0.06, -0.06))
    cp.location = (x, -0.6, h + 0.12 + 1.55 * S_ * 2 + 0.55)
    st.face_cam(cp, tilt=[2, -3, 4, -2, 5][i])

# flèches de chute entre les écrans
arr_m = st.flat("fleche", "rouge")
for i in range(4):
    x0 = X0 + i * SP + SP * 0.33
    x1 = X0 + (i + 1) * SP - SP * 0.36
    hA = H0 + STEP * (4 - i) + 0.12 + 1.55 * 2 * float(A("rs", "1.05")) + 0.15
    root = st.empty("Fleche", ((x0 + x1) / 2, -1.5, hA - 0.45))
    L = (x1 - x0)
    pts = []
    n = 10
    for k in range(n + 1):
        t = k / n
        pts.append((-L / 2 + L * t, 0.35 * math.sin(math.pi * t) - 0.5 * t * STEP / 1.0))
    body = st.stroke(pts, 0.16, taper=0.0)
    head_base = pts[-1]
    dx = pts[-1][0] - pts[-2][0]
    dy = pts[-1][1] - pts[-2][1]
    a = math.atan2(dy, dx)
    hw = 0.26
    tip = (head_base[0] + 0.34 * math.cos(a), head_base[1] + 0.34 * math.sin(a))
    head = [(head_base[0] + hw * math.cos(a + math.pi / 2), head_base[1] + hw * math.sin(a + math.pi / 2)), tip,
            (head_base[0] + hw * math.cos(a - math.pi / 2), head_base[1] + hw * math.sin(a - math.pi / 2))]
    st.inked_shape("fl_corps", body, arr_m, w=0.045, parent=root)
    st.inked_shape("fl_tete", head, arr_m, w=0.045, parent=root, z=0.004)
    st.face_cam(root)
    st.no_shadow(root)

# titre de planche
tt, _ = st.caption("RITA PERD LA TÊTE", (0, 0, 0), size=0.62, fill="rouge", txt_c="blanc", w=0.05, shadow=(0.09, -0.09))
tt.location = st.from_screen(float(A("ttx", "0.76")), float(A("tty", "0.88")), 14.0)
st.face_cam(tt, tilt=-3)
st.backdrop("jaune", "#FFC21F", kind="rays", center=(0.18, 0.95), n=30)
st.post(bloom=float(A("bloom", "0.6")), threshold=1.2)
st.render(OUT)
