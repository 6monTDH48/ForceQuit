# 01_hall : plan d'ouverture. Les portes du monte-charge s'ouvrent sur un canyon de baies à trois étages ;
# au bout, sous le dôme central, le visage géant de RITA. Le monte-charge ne fait plus que cadrer les bords.
# Repères d'échelle : baies de 2,3 m, passerelles et garde-corps de 1,05 m, cent mètres d'allée avant le dôme.
import os
import sys
import math
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import bmesh
import style as st
from mathutils import Vector, Matrix

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((float(A("cx", "0.0")), float(A("cy", "-1.57")), float(A("cz", "1.62"))), (0.0, 20.0, float(A("tz", "6.2"))),
                lens=float(A("lens", "17")))
st.key_light((0.42, 0.75, -0.52), shadow=False)
st.rim_light((-0.9, 0.35, -0.6), "cyan", width=0.64)
st.fog(start=float(A("fs", "7.0")), end=float(A("fe", "52.0")), bands=4, amount=float(A("fog", "0.7")), c="#5E8EFF")

# ------------------------------------------------------------------ le hall : un canyon de baies sur trois étages
AISLE = float(A("aisle", "7.2"))
N = int(A("n", "46"))
TIERS = int(A("tiers", "3"))
TZ = float(A("tz_step", "3.0"))
st.floor(size=400, loc=(0, 100, 0))
H = st.hall("hall", aisle=AISLE, n=N, y0=0.4, H=2.3, ceiling=float(A("ceil", "60.0")), lamp_z=TIERS * TZ + 0.9, lamp_every=3.0,
            ink_w=0.022, back_rows=1, lamp_x=float(A("lampx", "0.6")), lamp_ymax=float(A("lymax", "16")), rods=False, trays=False)
for k in range(1, TIERS):
    for o in list(H["insts"]):
        if abs(o.location.z) > 1e-3:
            continue
        st.instance_coll(H["coll"], (o.location.x, o.location.y, o.location.z + k * TZ), rot_z=o.rotation_euler.z, name="BaieEtage")
lane = st.toon("ligne_sol", "jaune", rim=0.0, dots=0.0)
for x in (-(AISLE / 2 - 0.25), AISLE / 2 - 0.25):
    st.kit.cube(loc=(x, 22, 0.004), size=(0.09, 44, 0.008), material=lane)

# passerelles et garde-corps à chaque étage (la hauteur d'homme qui donne l'échelle)
FRONT = AISLE / 2 + 0.115
y0, y1 = 0.4, 0.4 + N * 1.02
walk = st.pattern_toon("passerelle", "#3A4485", "#1B1F3B", kind="grille", cell=0.16, bar=0.035, rim=0.0)
rail_y = st.toon("garde_corps", "jaune", rim=1.0)
post_m = st.toon("poteau", "nuit", rim=1.0)
for k in range(1, TIERS):
    z = k * TZ
    for side in (-1, 1):
        xin = side * (FRONT - 0.78)
        slab = st.kit.cube(loc=(side * (FRONT - 0.39), (y0 + y1) / 2, z - 0.06), size=(0.78, y1 - y0, 0.12), material=walk)
        st.ink(slab, px=3)
        bm = bmesh.new()
        st.bm_box(bm, (xin, (y0 + y1) / 2, z + 1.05), (0.06, y1 - y0, 0.06), 0)
        st.bm_box(bm, (xin, (y0 + y1) / 2, z + 0.55), (0.035, y1 - y0, 0.035), 0)
        rails = st.mesh_obj("GardeCorps", bm, [rail_y])
        st.ink(rails, w=0.012)
        bm = bmesh.new()
        yy = y0
        while yy < y1:
            st.bm_box(bm, (xin, yy, z + 0.53), (0.045, 0.045, 1.06), 0)
            yy += 1.7
        posts = st.mesh_obj("Poteaux", bm, [post_m])
        st.ink(posts, w=0.01)
# échelles de service entre les étages, côté gauche (deux suffisent à dire « on monte à pied »)
lad_m = st.toon("echelle", "acier", rim=1.0)
for yy in (6.2, 15.4):
    bm = bmesh.new()
    xl = -(FRONT - 0.12)
    for dy in (-0.22, 0.22):
        st.bm_box(bm, (xl, yy + dy, TZ / 2 + 0.5), (0.05, 0.05, TZ + 1.0), 0)
    for r in range(int((TZ + 0.8) / 0.3)):
        st.bm_box(bm, (xl, yy, 0.3 + r * 0.3), (0.04, 0.44, 0.035), 0)
    lad = st.mesh_obj("Echelle", bm, [lad_m])
    st.ink(lad, w=0.01)

# le dôme : RITA géante, au bout de l'allée, au-dessus de tout
RS = float(A("rs", "19.0"))
r = st.rita("accueil", "hd", ink_w=0.07, hang=5.0, fog=float(A("rfog", "0.0")))
r.location = (float(A("rx", "0.0")), float(A("ry", "92.0")), float(A("rz", "29.0")))
r.scale = (RS, RS, RS)
st.face_cam(r)
bpy.context.view_layer.update()

# panneau suspendu : le QI de RITA
qb = st.empty("PanneauQI", (float(A("qx", "0.0")), float(A("qy", "10.0")), float(A("qz", "2.25"))))
board = st.kit.cube(loc=(0, 0, 0), size=(2.3, 0.18, 0.62), material=st.toon("panneau", "encre", rim=0.0, dots=0.0), bevel=0.04)
board.parent = qb
frame_c = st.kit.cube(loc=(0, 0.02, 0), size=(2.42, 0.14, 0.74), material=st.toon("panneau_cadre", "jaune", rim=0.0), bevel=0.04)
frame_c.parent = qb
tq = st.text_mesh("QI 14 000", size=0.38, extrude=0.0, font=st.MONO, mats=(st.flat("led_cyan", "cyan", strength=1.6),), parent=qb)
tq.location = (0, -0.095, -0.0)
tq.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.update()
# suspendu par deux câbles tendus vers le dessous des passerelles (rien ne traverse le visage de RITA)
qpos = qb.matrix_world.translation
for side in (-1, 1):
    p0 = qpos + Vector((side * 1.12, 0.0, 0.3))
    p1 = Vector((side * (FRONT - 0.7), qpos.y + 0.6, TZ - 0.14))
    cab = st.tube("cable_qi", [tuple(p0), tuple(p1)], 0.03, st.toon("tige", "encre", rim=0.0), smooth_path=False)

st.ink(board, px=4)
st.ink(frame_c, px=4)

# bulle : la première réplique, queue tournée vers RITA
BD = 1.4
b = st.balloon("Bonjour, je suis RITA !\nComment puis-je vous aider ?", st.from_screen(float(A("bx", "0.25")), float(A("by", "0.83")), BD),
               width=float(A("bw", "0.56")), height=float(A("bh", "0.19")), tail=(float(A("btx", "0.36")), float(A("bty", "-0.07"))),
               size=float(A("bs", "0.05")), w=0.008, tail_w=0.17)
st.face_cam(b)

# ------------------------------------------------------------------ le monte-charge : cadre et portes en bord d'image
haz = st.pattern_toon("danger", "jaune", "encre", kind="hachures", cell=0.12, rim=0.0)
steel_door = st.toon("porte", "#5A66A8", shade="#3A4485", deep="#262D66", rim=1.0)
dark = st.toon("cabine_ombre", "nuit", rim=0.0)
y_d = -0.35
ow, oh = 2.6, float(A("oh", "2.5"))
parts = []
# cadre sombre (il sert de vignette et pousse le regard vers RITA), hachures réduites à un liseré
frame_m = st.toon("cadre_monte_charge", "#3A4485", shade="#262D66", deep="#1B1F3B", rim=1.0)
FW = float(A("fw", "0.3"))
FD = float(A("fd", "0.14"))
for side in (-1, 1):
    parts.append(st.kit.cube(loc=(side * (ow / 2 + FW / 2), y_d, oh / 2 + 0.15), size=(FW, FD, oh + 0.3), material=frame_m, bevel=0.03))
    parts.append(st.kit.cube(loc=(side * (ow / 2 + 0.035), y_d - FD / 2 - 0.02, oh / 2), size=(0.07, 0.04, oh), material=haz, bevel=0.005))
parts.append(st.kit.cube(loc=(0, y_d, oh + 0.3), size=(ow + 2 * FW, FD, 0.4), material=frame_m, bevel=0.03))
parts.append(st.kit.cube(loc=(0, y_d + FD / 2 - 0.03, oh + 0.07), size=(ow, 0.06, 0.06), material=haz, bevel=0.005))
openk = float(A("open", "0.9"))
for side in (-1, 1):
    x_edge = side * (ow / 2) * openk
    pw = 1.5
    d = st.kit.cube(loc=(x_edge + side * pw / 2, y_d - 0.33, oh / 2), size=(pw, 0.08, oh), material=steel_door, bevel=0.02)
    parts.append(d)
    e = st.kit.cube(loc=(x_edge + side * 0.09, y_d - 0.36, oh / 2), size=(0.18, 0.12, oh), material=haz, bevel=0.01)
    parts.append(e)
for x in (-1.2, 1.2):
    st.kit.cube(loc=(x, y_d - 0.3, 0.006), size=(1.3, 0.09, 0.012), material=st.toon("rail_porte", "encre", rim=0.0, dots=0.0))
st.kit.cube(loc=(0, y_d - 0.3, 0.006), size=(2.2, 0.09, 0.012), material=st.toon("rail_porte", "encre", rim=0.0, dots=0.0))
parts.append(st.kit.cube(loc=(0, -2.4, oh + 0.72), size=(3.6, 4.2, 0.12), material=dark))
cabfloor = st.kit.cube(loc=(0, -2.3, -0.02), size=(3.6, 4.2, 0.04), material=st.pattern_toon("tole_sol", "#4A5590", "#2A3166", kind="grille", cell=0.12, bar=0.03, rim=0.0))
parts.append(cabfloor)
disp = st.kit.cube(loc=(0, y_d - 0.3, oh + 0.36), size=(0.7, 0.06, 0.32), material=st.toon("afficheur", "encre", rim=0.0, dots=0.0), bevel=0.02)
parts.append(disp)
t = st.text_mesh("0", size=0.24, extrude=0.0, font=st.MONO, mats=(st.flat("led_rouge", "rouge", strength=1.6),))
t.location = (-0.12, y_d - 0.335, oh + 0.36)
t.rotation_euler = (math.radians(90), 0, 0)
t2 = st.text_mesh("▲", size=0.16, extrude=0.0, font=st.MONO, mats=(st.flat("led_rouge", "rouge", strength=1.6),))
t2.location = (0.14, y_d - 0.335, oh + 0.36)
t2.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.update()
for o in parts:
    st.ink(o, px=float(A("ink_px", "5")))

# ------------------------------------------------------------------ le clavier porté devant soi, post-it collé dessus
kb, info = st.keyboard(missing=())
L, D = info["L"], info["D"]
C, X, Y, Z = st.cam_axes()
center = st.from_screen(float(A("kx", "0.68")), float(A("ky", "0.19")), float(A("kd", "0.8")))
a = math.radians(float(A("ka", "-14")))
xk = (X * math.cos(a) + Y * math.sin(a)).normalized()
zk = (Y * float(A("kup", "0.75")) + Z * 0.65).normalized()
M = st.frame_matrix(center, xk, zk)
R = M.to_3x3()
yk = R @ Vector((0, 1, 0))
origin = center - xk * L / 2 - yk * D / 2
kb.matrix_world = st.frame_matrix(origin, xk, zk)
bpy.context.view_layer.update()
for o in (info["case"], info["caps"], info["stems"]):
    st.ink(o, px=4)
pi = st.postit("ÉTEINDRE RITA.\nIL N'Y A PAS\nD'INTERRUPTEUR.", (0, 0, 0), size=0.18, parent=kb, tilt=float(A("pt", "8")), curl=0.05, txt_size=0.1)
pi.location = (L * float(A("pxk", "0.3")), D * 0.52, 0.95 * st.U + 0.62 * st.U + 0.004)
st.hand_grip(kb, info, x_h=L * float(A("gx", "0.74")), elbow=(float(A("ex", "1.1")), float(A("ey", "-0.25")), float(A("ed", "0.55"))),
             yaw=float(A("hyaw", "-6")), pitch=float(A("hpitch", "-8")), px=4)
st.backdrop("#5E8EFF")
st.post(bloom=float(A("bloom", "0.25")), threshold=1.1)
st.render(OUT)
