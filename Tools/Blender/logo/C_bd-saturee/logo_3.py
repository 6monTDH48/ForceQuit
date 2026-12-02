# Piste 3 « TOUCHES » : FORCE QUIT tapé sur un morceau de clavier arraché, et RITA sur la grosse touche Entrée rouge.
# C'est la traduction BD du logo de la key art choisie : touches crème bombées, légendes Fredoka Bold à l'encre,
# trame dans les ombres, plaque nuit cassée net à gauche. Le Q saute de son logement (tige rouge visible).
# Nom long testé : FORCE QUIT RITA.
#   render.sh logo_3.py logo_3.png                 (fond transparent, ~2400 px de large)
#   render.sh logo_3.py logo_3_apercu.png mode=apercu
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "C_bd-saturee"))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import logo_bd as L  # noqa: E402
from mathutils import Vector  # noqa: E402

st = L.st
A = L.A
sc = L.setup(samples=32)
cam = L.front_camera(dist=40.0, lens=70.0)
L.lights(key=(0.35, -0.45, -0.82), rim=(1.0, 0.35, -0.45), rim_c=A("rimc", "jaune"))

U = 1.0                               # pas d'une touche
H = float(A("kh", "0.46"))            # hauteur d'une touche
INK = float(A("ink", "0.05"))
PITCH = float(A("pitch", "1.08"))
LEG = float(A("leg", "0.74"))         # taille de police des légendes (une lettre)
root = st.empty("Logo")
KEYS = []


def keycap(name, wu, label, col="blanc", legend_c="encre", size=None, arrow=False, parent=None):
    """Touche bombée : base large, dessus plus étroit, arêtes rondes ; légende plate sur le dessus. Origine au centre de la base."""
    kr = st.empty(name, parent=parent)
    w = wu * U * 0.94
    d = U * 0.94
    inset = 0.1 * U
    bm = bmesh.new()
    st.bm_gridbox(bm, (0.0, 0.0, H / 2), (w, d, H), n=(max(3, int(wu * 3)), 3, 2), pillow=(0.025, 0.025, 0.03),
                  taper=((w - 2 * inset) / w, (d - 2 * inset) / d))
    body = st.mesh_obj(name + "_corps", bm, [st.toon("kc_" + col, col, rim=1.0, gloss=0.0)], kr)
    st.bevel(body, 0.09 * U, 3, 30)
    st.smooth(body)
    L.hull(body, INK)
    if label:
        sz = size or LEG * U
        t = L.flat_text(label, sz, st.flat("leg_" + legend_c, legend_c), parent=kr, name=name + "_leg")
        L.center_text(t)
        t.location = (-(0.33 * U if arrow else 0.0), 0.0, H + 0.034)
    if arrow:
        a_m = st.flat("leg_" + legend_c, legend_c)
        x0 = w / 2 - inset - 0.2 * U
        path = [(x0, 0.2 * U), (x0, -0.06 * U), (x0 - 0.26 * U, -0.06 * U)]
        st.shape(name + "_fleche", st.stroke(path, 0.09 * U, taper=0.0), a_m, z=H + 0.034, parent=kr)
        tip = (x0 - 0.42 * U, -0.06 * U)
        st.shape(name + "_pointe", [(tip[0] + 0.18 * U, 0.09 * U), tip, (tip[0] + 0.18 * U, -0.21 * U)], a_m, z=H + 0.034, parent=kr)
    KEYS.append((kr, body, wu))
    return kr, body


def stem(parent, z=0.0):
    m = st.toon("kc_tige", "rouge", rim=1.0, dots=0.0)
    bm = bmesh.new()
    st.bm_box(bm, (0, 0, z - 0.12), (0.36 * U, 0.1 * U, 0.24), 0)
    st.bm_box(bm, (0, 0, z - 0.12), (0.1 * U, 0.36 * U, 0.24), 0)
    o = st.mesh_obj("Tige", bm, [m], parent)
    L.hull(o, INK * 0.8)
    return o


rnd = random.Random(int(A("seed", "5")))
# rangée 1 : F O R C E
X1 = float(A("x1", "-1.45"))
Y1 = 0.55 * PITCH
for i, ch in enumerate("FORCE"):
    kr, body = keycap("T_" + ch, 1.0, ch, parent=root)
    kr.location = (X1 + i * PITCH, Y1, rnd.uniform(-0.02, 0.03))
    kr.rotation_euler = (math.radians(rnd.uniform(-2, 2)), math.radians(rnd.uniform(-2, 2)), math.radians(rnd.uniform(-3, 3)))
# rangée 2 : Q U I T [RITA ↵], décalée d'une demi-touche comme sur un clavier
X2 = X1 + float(A("x2", "0.35")) * PITCH
Y2 = -0.55 * PITCH
qk = None
for i, ch in enumerate("QUIT"):
    kr, body = keycap("T_" + ch, 1.0, ch, parent=root)
    kr.location = (X2 + i * PITCH, Y2, rnd.uniform(-0.02, 0.03))
    kr.rotation_euler = (math.radians(rnd.uniform(-2, 2)), math.radians(rnd.uniform(-2, 2)), math.radians(rnd.uniform(-3, 3)))
    if ch == "Q":
        qk = kr
RW = float(A("rw", "2.35"))
rita_k, rita_b = keycap("T_RITA", RW, "RITA", col="rouge", legend_c="blanc", size=float(A("rleg", "0.5")), arrow=True, parent=root)
rita_k.location = (X2 + 3 * PITCH + PITCH * (RW / 2 + 0.5) + 0.02, Y2, -0.06)
rita_k.rotation_euler = (0.0, 0.0, math.radians(float(A("rr", "-2"))))

# le Q saute : éjecté hors de la plaque, à gauche de son logement vide, penché, tige rouge visible
qk.location += Vector((float(A("qx", "-1.25")), float(A("qy", "-0.62")), float(A("qz", "0.9"))))
qk.rotation_euler = (math.radians(float(A("qrx", "-26"))), math.radians(float(A("qry", "-22"))), math.radians(float(A("qrz", "16"))))
stem(qk)
# logement vide du Q : tige en croix sur la plaque
hole = st.empty("LogementQ", (X2, Y2, 0.0), root)
stem(hole, z=0.24)

# ------------------------------------------------------------------ plaque : morceau de clavier cassé net à gauche
bpy.context.view_layer.update()
xs0 = X1 - PITCH / 2 - 0.22
xs1 = rita_k.location.x + PITCH * RW / 2 + 0.22
ys0 = Y2 - PITCH / 2 - 0.22
ys1 = Y1 + PITCH / 2 + 0.22
r = 0.32
crack = [(xs0 + 0.0, ys1), (xs0 - 0.12, ys1 - 0.35), (xs0 + 0.16, ys1 - 0.62), (xs0 - 0.06, ys1 - 0.98), (xs0 + 0.2, ys1 - 1.3),
         (xs0 - 0.1, ys1 - 1.62), (xs0 + 0.1, ys1 - 1.92), (xs0 - 0.04, ys0 + 0.02)]


def arcp(cx, cy, a0, a1, n=6):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


plate_pts = arcp(xs1 - r, ys0 + r, -math.pi / 2, 0.0) + arcp(xs1 - r, ys1 - r, 0.0, math.pi / 2) + crack
PT = float(A("pt", "0.34"))
plate_face = st.toon("plaque_face", A("platec", "nuit"), rim=0.0, dots=0.0, flat=1.0)
plate_side = st.toon("plaque_flanc", A("platec", "nuit"), rim=1.0, bias=0.1)
plate = L.extrude_obj(L.poly_data(plate_pts), PT, (plate_face, plate_side), name="Plaque", parent=root, center=False)
plate.location = (0.0, 0.0, -0.005)
L.ink_shell(plate, INK)
# éclats de la plaque qui partent à gauche
for k, (dx, dy, s, rz) in enumerate(((-0.45, 0.62, 0.17, 15), (-0.5, -0.95, 0.14, -40), (-0.95, -0.7, 0.1, 70))):
    L.chunk("eclat_plaque%d" % k, L.shard2d(50 + k, s), PT * 0.7, plate_face, plate_side, INK * 0.8, parent=root,
            loc=(xs0 + dx, (ys0 + ys1) / 2 + dy, 0.1), rot=(25, -30, rz))

# éclat d'impact jaune derrière le Q, traits de mouvement
br = st.empty("EclatQ", (qk.location.x + 0.05, qk.location.y - 0.02, 0.36), root)
L.inked("eclat_q", L.burst(n=12, r1=float(A("qb", "1.0")), r0=0.62, sx=1.0, sy=0.92, jitter=0.25, seed=6, rot=0.2), "jaune", w=INK * 1.1, parent=br)
for (dx, dy, ln) in ((0.78, 0.3, 0.42), (0.86, -0.05, 0.36), (0.66, 0.58, 0.3)):
    p0 = (dx, dy)
    p1 = (dx + ln * 0.8, dy + ln * 0.15)
    st.shape("mvt", st.stroke([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], 0.075, taper=0.85), st.flat("f_encre", "encre"), z=0.02, parent=br)

# la touche RITA est frappée : traits d'impact jaunes sur la plaque libre, au-dessus et au coin droit de la touche
# (pas à gauche : la touche E est juste au-dessus de son début)
for (x_, y_, a_, ln) in ((-0.2, 0.0, 98, 0.3), (0.35, 0.0, 86, 0.38), (0.9, 0.0, 72, 0.32), (PITCH * RW / 2 - 0.1, -0.06, 38, 0.26)):
    ang_ = math.radians(a_)
    y0_ = PITCH / 2 + 0.03 + y_
    p0 = (x_, y0_)
    p1 = (x_ + ln * math.cos(ang_), y0_ + ln * math.sin(ang_))
    st.shape("impact_rita", st.stroke([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], 0.075, taper=0.8),
             st.flat("f_jaune", "jaune"), z=H + 0.02, parent=rita_k)

root.rotation_euler = (math.radians(float(A("rx", "-32"))), math.radians(float(A("ry", "15"))), math.radians(float(A("rz", "7"))))
bpy.context.view_layer.update()
for (sx, sy, s, sd) in ((0.95, 0.9, 0.18, 1), (-0.8, 0.66, 0.13, 2), (0.3, 1.2, 0.1, 3)):
    p = qk.matrix_world.translation + Vector((sx * 0.62, sy * 0.62, 0.6))
    st.spark(p, size=s, n=4, c="jaune", core="blanc", w=s * 0.1, seed=sd, tilt=0)

# ombre portée franche de l'ensemble (nuit profond), décalée en bas à droite
L.sticker([plate] + [b for (kr, b, wu) in KEYS if kr is not qk], [(INK, "#1B1F3B", (float(A("shx", "0.2")), float(A("shy", "-0.24"))))],
          gap=0.4, name="Ombre")

if L.APERCU:
    L.fit(box=(0.08, 0.16, 0.92, 0.86))
    L.backdrop(A("bg1", "jaune"), A("bg2", "#FFC21F"), kind="rays", center=(0.3, 0.6), n=30)
else:
    L.fit(margin=0.03)
L.finish()
