# 02_coup : vue subjective, le clavier frappe la porte vitrée d'une baie. Vitre étoilée, touches qui s'envolent,
# étincelles en étoiles, puces dorées, « CRAC ! », « −2 QI », RITA qui encaisse au fond.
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
XF = 1.6
YH = 0.75
P = Vector((XF + 0.01, YH + float(A("pdy", "0.06")), float(A("pz", "1.5"))))
CAMP = Vector((float(A("cx", "0.62")), float(A("cy", "-0.25")), 1.62))
cam = st.aim_camera(CAMP, P, float(A("psx", "0.62")), float(A("psy", "0.5")), lens=float(A("lens", "18")), roll=float(A("roll", "-6")))
st.key_light((0.5, 0.55, -0.62), shadow=True)
st.rim_light((1.0, 0.2, -0.45), "jaune", width=0.6)
st.fog(start=5.0, end=30.0, bands=4, amount=0.62, c="#5E8EFF")
rnd = random.Random(11)

# ------------------------------------------------------------------ le hall : l'allée file vers la gauche, RITA au fond
st.floor(size=300, loc=(0, 60, 0))
IDX = 4
Hh = st.hall("hall", aisle=2 * XF, n=40, y0=YH - 0.5 - IDX * 1.02, H=2.3, ceiling=9.0, lamp_z=4.6, lamp_every=4.0, ink_w=0.018,
             back_rows=1, lamp_x=0.0, rods=False, skip=((1, IDX),) + tuple((1, k) for k in range(IDX) if A("near", "1") == "1"))
hero, _ = st.rack_geo("hall", name="BaieHeros", glass_on=False, empty_slots=(5,), handle=False)
hero.location = (XF + 0.69, YH, 0)
hero.rotation_euler = (0, 0, -math.pi / 2)
bpy.context.view_layer.update()
st.ink(hero, px=6)

r = st.rita("aie", "hd", ink_w=0.06, hang=4.0, fog=0.0)
r.location = st.from_screen(float(A("rsx", "0.22")), float(A("rsy", "0.7")), float(A("rd", "14.0")))
r.scale = (1.6, 1.6, 1.6)
st.face_cam(r)
bpy.context.view_layer.update()
rs = st.to_screen(r.location)
b = st.balloon("Je vais considérer\nque c'était un accident.", st.from_screen(rs[0] + float(A("bdx", "0.0")), rs[1] + float(A("bdy", "0.175")), 1.3),
               width=0.44, height=0.125, tail=(0.03, -0.085), size=0.03, w=0.006, tail_w=0.2)
st.face_cam(b)

# ------------------------------------------------------------------ la vitre étoilée
D = 1.15
W = 1.0
fw, fb, ft, z0, cap_h, H = 0.11, 0.22, 0.13, 0.12, 0.15, 2.3
ow = W - 2 * fw
oz0, oz1 = z0 + fb, H - cap_h - ft
zc = (oz0 + oz1) / 2
gl, cells = st.cracked_glass(ow + 0.03, oz1 - oz0 + 0.03, p=(YH - P.y, P.z - zc), rays=12,
                             rings=(0.06, 0.16, 0.34, 0.62, 1.4), seed=7, hole=1, line=0.024, bulge=-0.06, lost=0.14,
                             tint="#D4F7FF", alpha=0.62)
gl.location = (XF + 0.69 - D / 2 - 0.105, YH, zc)
gl.rotation_euler = (math.radians(90), 0, math.radians(-90))

# ------------------------------------------------------------------ le clavier, la main
kb, info = st.keyboard(missing=("ÉCHAP", "F1", "F4", "Q", "A", "TAB", "²"))
L, Dk = info["L"], info["D"]
C, X, Y, Z = st.cam_axes()
tip = P + Vector((-0.06, 0, 0))
hand = st.from_screen(float(A("hx", "0.86")), float(A("hy", "0.24")), float(A("hd", "0.86")))
xdir = (hand - tip).normalized()
KBS = (hand - tip).length / (L * 0.98)
mid = (tip + hand) / 2
zh = (C - mid).normalized() + Y * float(A("kup", "0.35"))
M = st.frame_matrix(tip, xdir, zh)
R = M.to_3x3()
kb.matrix_world = Matrix.Translation(tip - (R @ Vector((0, Dk * 0.5, 0))) * KBS) @ R.to_4x4() @ Matrix.Scale(KBS, 4)
bpy.context.view_layer.update()
print("KBS", round(KBS, 2))
for o in (info["case"], info["caps"], info["stems"]):
    st.ink(o, px=5)
st.hand_grip(kb, info, x_h=info["L"] - float(A("gxo", "0.075")), elbow=(float(A("ex", "1.12")), float(A("ey", "-0.12")), float(A("ed", "0.6"))),
             yaw=float(A("hyaw", "0")), pitch=float(A("hpitch", "-8")), px=5)

# éclair d'impact (derrière le bout du clavier, devant la vitre)
fl = st.empty("Eclair", P + (C - P).normalized() * 0.07)
st.inked_shape("eclair_out", st.star_pts(10, 0.11, 0.045, jitter=0.35, seed=2), st.flat("blanc", "blanc"), w=0.008, parent=fl)
st.shape("eclair_in", st.star_pts(10, 0.07, 0.03, jitter=0.3, seed=4), st.flat("jaune", "#FFF3B0"), z=0.002, parent=fl)
st.face_cam(fl, tilt=10)
st.no_shadow(fl)

# ------------------------------------------------------------------ effets
for i in range(16):
    a = rnd.uniform(0, 2 * math.pi)
    rr = rnd.uniform(0.04, 0.2)
    sp = st.to_screen(P)
    d = rnd.uniform(1.25, 1.85)
    loc = st.from_screen(sp[0] + rr * math.cos(a), sp[1] + rr * math.sin(a) * 1.5, d)
    st.spark(loc, size=rnd.uniform(0.03, 0.065), seed=40 + i, w=0.0035)
for i in range(16):
    a = rnd.uniform(0, 2 * math.pi)
    d0 = P + Vector((-0.04, 0, 0))
    dirv = Vector((-rnd.uniform(0.2, 0.9), math.cos(a), math.sin(a))).normalized()
    st.streak(d0 + dirv * 0.06, d0 + dirv * rnd.uniform(0.22, 0.45), w=rnd.uniform(0.008, 0.016), c=rnd.choice(("jaune", "jaune", "blanc")), ink_w=0.003)

KEYS = [("ÉCHAP", 1.5, 0.47, 0.8, 0.6, 2.0, -18), ("Q", 1.0, 0.36, 0.58, 0.75, 1.9, 12), ("F4", 1.0, 0.42, 0.3, 0.8, 1.9, -25),
        ("A", 1.0, 0.82, 0.6, 0.85, 1.8, 20), ("TAB", 1.5, 0.6, 0.2, 0.75, 1.8, 15), ("F1", 1.0, 0.68, 0.76, 1.0, 1.7, 30)]
for i, (lab, wu, sx, sy, d, s, tl) in enumerate(KEYS):
    k = st.flying_key(lab, wu)
    k.location = st.from_screen(sx, sy, d)
    k.scale = (s * 1.25, s * 1.25, s * 1.25)
    st.face_cam(k, tilt=tl)
    k.rotation_euler.rotate_axis("X", math.radians(rnd.uniform(-35, -15)))
    k.rotation_euler.rotate_axis("Y", math.radians(rnd.uniform(-20, 20)))
    bpy.context.view_layer.update()
    st.ink(k.children[0], px=5)

for i in range(20):
    sp = st.to_screen(P)
    a = rnd.uniform(0.3, 2 * math.pi + 0.3)
    rr = rnd.uniform(0.07, 0.36)
    d = rnd.uniform(0.7, 1.5)
    ch = st.chip("Puce%d" % i, s=rnd.uniform(0.032, 0.046))
    st.place(ch, st.from_screen(sp[0] + rr * math.cos(a), sp[1] + rr * math.sin(a) * 1.3, d), seed=100 + i)
    st.ink_tree(ch, px=3)
for i in range(14):
    sp = st.to_screen(P)
    a = rnd.uniform(0, 2 * math.pi)
    rr = rnd.uniform(0.05, 0.3)
    d = rnd.uniform(0.7, 1.6)
    root, o = st.glass_shard(st.from_screen(sp[0] + rr * math.cos(a), sp[1] + rr * math.sin(a) * 1.3, d), size=rnd.uniform(0.025, 0.06), seed=200 + i)
    st.ink(o, px=3)
for i in range(10):
    sp = st.to_screen(P)
    a = rnd.uniform(0, 2 * math.pi)
    rr = rnd.uniform(0.05, 0.25)
    pn = st.pin(s=0.03)
    st.place(pn, st.from_screen(sp[0] + rr * math.cos(a), sp[1] + rr * math.sin(a), rnd.uniform(0.9, 1.6)), seed=300 + i)

# lettrage
OD = float(A("od", "0.55"))
st.onoma("CRAC !", st.from_screen(float(A("ox", "0.745")), float(A("oy", "0.8")), OD), size=float(A("os", "0.095")) * OD / 0.9, seed=4, tilt=8,
         grow=0.4, bub_scale=(float(A("obx", "1.18")), float(A("oby", "1.02"))), px=6)
st.qi_popup("−2 QI", st.from_screen(float(A("qx", "0.55")), float(A("qy", "0.66")), 0.95), size=0.14, tilt=-10, px=5)
if A("lines", "1") == "1":
    sp = st.to_screen(P)
    st.speed_lines(center=(sp[0], sp[1]), n=56, r0=0.42, r1=1.1, depth=0.2, width=(0.002, 0.008), seed=5,
                   avoid=((0.21, 0.87, 0.2), (0.2, 0.68, 0.15)))

st.backdrop("#5E8EFF")
st.post(bloom=float(A("bloom", "0.2")), threshold=1.1)
st.render(OUT)
