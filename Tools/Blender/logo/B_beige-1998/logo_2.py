# FORCE QUIT - direction B « Beige 1998 » - piste de logo 2 « ÉCRANS »
# Une pile branlante de moniteurs cathodiques beiges, une lettre par ecran en phosphore vert (l'ecriture de RITA) :
# FORCE sur la rangee du haut, QUIT dessous, en pyramide renversee. Le clavier du joueur est plante dans l'ecran
# du E : la dalle s'etoile, des eclats verts et des touches s'envolent, le moniteur bascule.
# Lettrage : DejaVu Sans Mono (licence libre Bitstream Vera / DejaVu) epaissie, pre-rendue puis affichee par le
# shader d'ecran cathodique de la direction (balayage, verre bombe, vignettage).
#   render.sh logo/B_beige-1998/logo_2.py <sortie.png> [pct=50 samples=16]
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "B_beige-1998"))
import logo_b as L  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

S, kit, A = L.S, L.kit, L.A
sc = L.setup(width=int(A("w", "2800")), samples=int(A("samples", "64")), amb=float(A("amb", "0.22")))
rr = random.Random(int(A("seed", "3")))

SW = 0.30
PITCH = SW * 1.30 + 0.014
TOPZ = SW * 0.16 + SW / (4.0 / 3.0) * 1.40      # haut de la lunette d'un moniteur sur pied
STR = float(A("phos", "2.4"))


def screen_mat(ch):
    img = L.screen_text_image(ch, ch, res=(480, 360), font=S.MONO, height=float(A("lh", "0.70")), weight=0.0, stroke=0.0, version="v6", grow=int(A("grow", "9")))
    return S.crt_mat("Ecran_" + ch, img, lines=110, strength=STR, white_core=float(A("core", "0.22")), vig=0.5, scan_depth=0.45, black=0.012)


MON = {}


def monitor(ch, x, z, yaw=0.0, roll=0.0, pitch=0.0, body="beige", sw=SW, dy=0.0, depth_k=1.0):
    root, info = S.crt("Moniteur_" + ch, sw=sw, screen=screen_mat(ch), body=body, depth_k=depth_k)
    root.location = (x, dy, z)
    root.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    MON[ch] = (root, info)
    return root, info


# rangee du bas : QUIT
for i, ch in enumerate("QUIT"):
    x = (i - 1.5) * PITCH + rr.uniform(-0.006, 0.006)
    monitor(ch, x, 0.0, yaw=rr.uniform(-5, 5), roll=rr.uniform(-1.0, 1.0), body=("beige_old" if ch in "UT" else "beige"),
            dy=rr.uniform(-0.02, 0.03), depth_k=rr.uniform(0.92, 1.05))
# rangee du haut : FORCE, posee sur la rangee du bas
for j, ch in enumerate("FORCE"):
    x = (j - 2) * PITCH + rr.uniform(-0.006, 0.006)
    yaw = rr.uniform(-8, 8)
    roll = rr.uniform(-2.5, 2.5)
    z = TOPZ - 0.004
    if ch == "F":
        roll, yaw, x = 3.5, 9.0, x - 0.01
    if ch == "E":
        continue
    monitor(ch, x, z, yaw=yaw, roll=roll, body=("beige_old" if ch in "OC" else "beige"), dy=rr.uniform(-0.03, 0.03),
            depth_k=rr.uniform(0.92, 1.05))
# le E : frappe, il bascule vers la droite
EX = 2 * PITCH + float(A("ex", "0.05"))
root, info = monitor("E", EX, TOPZ + float(A("ez", "0.03")), yaw=float(A("eyaw", "7")), roll=float(A("eroll", "-11")),
                     pitch=float(A("epitch", "-4")), body="beige", dy=-0.04)
bpy.context.view_layer.update()
EM = root.matrix_world.copy()
R3 = EM.to_3x3()
C0 = EM @ Vector((0.0, info["front"] - 0.003, info["z"]))
U = (R3 @ Vector((1, 0, 0))).normalized()
V = (R3 @ Vector((0, 0, 1))).normalized()
N = (R3 @ Vector((0, -1, 0))).normalized()
IMP_UV = (float(A("iu", "0.93")), float(A("iv", "-0.40")))     # point d'impact sur la dalle (fractions de la demi-taille)
P = C0 + U * IMP_UV[0] * info["w"] / 2 + V * IMP_UV[1] * info["h"] / 2
S.glass_fracture(C0, U, V, N, info["w"] / 2 * 0.98, info["h"] / 2 * 0.98, P, nsec=11, seed=int(A("gseed", "9")), throw=float(A("throw", "0.5")),
                 rings=(0.012, 0.03, 0.055, 0.09, 0.14, 0.2, 0.3, 0.45, 1.0))

# ------------------------------------------------------------------ camera
TARGET = Vector((0.04, 0.0, TOPZ * 0.95))
CAMP = Vector((float(A("cx", "-0.9")), float(A("cy", "-6.5")), float(A("cz", "0.15"))))
cam = S.Cam(tuple(CAMP), tuple(TARGET), lens=60.0)
cam.ob.data.clip_start = 1.0
C = cam.C

# ------------------------------------------------------------------ le clavier plante dans l'ecran du E
d = (U * float(A("kdu", "0.95")) + N * float(A("kdn", "0.12")) + V * float(A("kdv", "0.38"))).normalized()
zh = (C - P).normalized() + V * 0.4
PEN = 0.035
KB = S.keyboard("ClavierPlante", missing=("Échap", "F4", "Suppr", "Entrée", "Alt", "E", "R"), legends=True)
KB.matrix_world = S.frame_matrix(P + d * (S.KB_L / 2 - PEN), d, zh) @ Matrix.Rotation(math.radians(float(A("kbroll", "0"))), 4, "X")
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
# cordon spirale qui pend du clavier
c0 = KBW @ Vector((S.KB_L / 2 - 0.10, S.KB_D / 2 + 0.004, 0.02))
cord_pts = [tuple(c0), tuple(c0 + Vector((0.05, 0.02, -0.02))), tuple(c0 + Vector((0.10, -0.02, -0.16))),
            tuple(c0 + Vector((0.07, -0.05, -0.32))), tuple(c0 + Vector((0.13, -0.02, -0.46)))]
S.spiral_cord(cord_pts, coil_r=0.0085, wire_r=0.0024, pitch=0.0068, mat=S.M("cable"), name="CordonClavier", straight_ends=(0.03, 0.03))
endp = Vector(cord_pts[-1])
plug = kit.cylinder(loc=endp + Vector((0.004, 0, -0.02)), r=0.0075, depth=0.035, rot=(0.15, 0.2, 0), material=S.flat("FicheNoire", "#2A2826", 0.5), verts=20, name="FicheDIN")

# touches qui s'envolent, eclats de dalle, etincelles
FLY = [("Échap", "r", 1.0, (0.30, 0.05, 0.36), 3.6, 1), ("F4", "m", 1.0, (0.52, -0.05, 0.12), 3.4, 2),
       ("Suppr", "m", 1.0, (0.40, -0.12, -0.20), 3.4, 3), ("E", "a", 1.0, (0.12, -0.15, 0.40), 3.3, 4)]
for lab, kind, wu, off, s_, sd in FLY:
    L.keycap_fly(lab, P + U * off[0] + N * off[1] + V * off[2] + N * 0.12, C, scale=s_, kind=kind, wu=wu, seed=sd)
axis = (N * 0.9 + U * 0.5 + V * 0.35).normalized()
for k in range(int(A("nshard", "14"))):
    rq = random.Random(40 + k)
    sh = S.phosphor_shard("EclatDalle%d" % k, seed=k + 3, size=rq.uniform(0.012, 0.03), glow=rq.uniform(0.6, 1.6))
    dd = S.in_cone(axis, math.radians(80) / 2, rq)
    dist = 0.06 + 0.42 * rq.random() ** 1.2
    sh.location = P + dd * dist - Vector((0, 0, 0.2 * dist * dist))
    sh.rotation_euler = (rq.uniform(0, 6.3), rq.uniform(0, 6.3), rq.uniform(0, 6.3))
S.sparks(P + N * 0.01, axis, n=int(A("nspk", "110")), cone=70.0, reach=float(A("reach", "0.38")), seed=5, gravity=0.3, e=float(A("spk_e", "28")))
kit.sphere(loc=P + N * 0.01, r=0.008, material=S.emit("Eclair", "#FFE9B8", 40.0), segments=16, name="Eclair")
pl = kit.point(P + N * 0.15, energy=float(A("imp_e", "6")), color=S.lin("#FFB347"), radius=0.03)
pl.data.use_custom_distance = True
pl.data.cutoff_distance = 0.8

# ------------------------------------------------------------------ lumiere et rendu
L.studio(center=(0, 0, TOPZ), span=2.4, key=float(A("key", "1.0")), fill=float(A("fill", "1.0")), rim=float(A("rim", "1.2")), top=float(A("top", "1.0")))
g = L.area((0.0, -1.2, TOPZ), (0.0, 0.0, TOPZ), 2.0, float(A("green_e", "3")), "#8CFF7A", shadow=False, spec=0.2, name="LueurVerte")
L.frame(cam.ob, width=int(A("w", "2800")), margin=0.03)
L.finish(glow=float(A("glow", "0.45")), glow_r=0.005)
