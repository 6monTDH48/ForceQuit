# 02_coup : vue a la premiere personne, le clavier frappe la porte vitree d'une baie. La vitre s'etoile, les touches
# s'envolent (legendes lisibles), gerbe d'etincelles ambrees, puces dorees ; au fond, RITA grimace et se pixelise.
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/02_coup.py sortie.png [pct=50 samples=16]
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731
V = lambda k, d: [float(v) for v in A(k, d).split(",")]  # noqa: E731

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.1"))
cam = S.Cam(tuple(V("cam", "1.747,0.648,1.6")), tuple(V("tgt", "2.674,3.501,1.3")), lens=F("lens", "20"), roll=F("roll", "-4"))

# ------------------------------------------------------------------ hall et baies proches
XF = 2.4
YH = F("yhit", "1.5")
ys_all, _ = S.row_positions(-30.0, 170.0, 16, 2.4)
YI = min(ys_all, key=lambda y: abs(y - YH))
HERO = [y for y in ys_all if -1.6 < y < 5.5]
H = S.Hall(length=200.0, y0=-30.0, avenue=XF, side_aisles=1, tiers=2, every=16, gap=2.4, ceiling=46.0, strip_z=5.0,
           led=F("led", "16"), edge_e=F("edge", "5"), under_s=F("under", "0.07"), far_e=F("far", "0.35"), avenue_strips=False, hangers=False,
           far_h=14.0, skip=lambda x, y, z: abs(x - XF) < 1e-6 and z == 0.0 and y in HERO)
H.lights(cam_y=-3.0, n_aisle=6, aisle_e=F("aisle_e", "260"), n_gap=8, gap_e=F("gap_e", "1300"), edge_n=5, edge_e=F("edge_l", "60"))
H.gap_bands(n=10, e=0.8, cam_y=-3.0)
S.hero_racks(XF, 1, HERO, hit=YI)
print("HIT rack y", YI, "heroes", len(HERO))

# ------------------------------------------------------------------ l'impact
N = Vector((-1, 0, 0))
UD = Vector((0, 1, 0))
VD = Vector((0, 0, 1))
GX = XF - 0.012
dz0, dz1 = 0.04 + 0.12, S.RACK_H - 0.04 - 0.07
DC = Vector((GX, YI, (dz0 + dz1) / 2))
P = Vector((GX, YI + F("pu", "0.03"), F("pz", "1.38")))
S.glass_fracture(DC, N, UD, VD, 0.26 - 0.002, (dz1 - dz0) / 2 - 0.002, P, seed=5, fly_dist=(0.05, 0.4))
print("SCREEN P", cam.scr(P), "depth", round(cam.depth(P), 2))

# clavier : l'extremite Echap plantee dans la vitre, la main en bas a droite
MISSING = {"Échap", "F4", "F2", "A", "Z", "Tab", "Ctrl#0", "Alt#0", "Suppr", "1", "E", "²"}
KB = S.keyboard("Clavier", missing=MISSING)
hand_t = cam.at(F("hx", "0.86"), F("hy", "0.12"), F("hd", "0.6"))
xdir = (hand_t - P).normalized()
mid = P + xdir * S.KB_L * 0.5
zhint = (cam.C - mid).normalized() + cam.Y * F("kup", "0.25")
KB.matrix_world = S.frame_matrix(P - xdir * 0.03, xdir, zhint)
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
KBI = KBW.inverted()
print("KB end", cam.scr(KBW @ Vector((S.KB_L, 0, 0.02))))
EXIT = cam.at(F("ex", "1.05"), F("ey", "-0.12"), F("ed", "0.55"))
wl0 = Vector((S.KB_L - 0.036, S.KB_D / 2 + 0.054, -0.026))
HAND, WL = S.glove_hand(KB, ((KBI @ EXIT) - wl0).normalized())
S.sleeve(KBW @ WL, EXIT)
kx = (KBW.to_3x3() @ Vector((1, 0, 0))).normalized()
ky = (KBW.to_3x3() @ Vector((0, 1, 0))).normalized()
S.postit(KB, ["Éteindre RITA.", "Il n'y a pas", "d'interrupteur."], (0.3, -0.01), math.atan2(cam.X.dot(ky), cam.X.dot(kx)) + math.radians(-8),
         sz=0.1, bend=14.0, z=0.0156 + 0.0088 + 0.0006, underline=None)
start = KBW @ Vector((S.KB_L * 0.7, S.KB_D / 2 + 0.004, 0.009))
S.cord(start, [start + ky * 0.03, cam.at(0.9, 0.36, 0.72), cam.at(0.97, 0.2, 0.62), cam.at(1.08, 0.1, 0.55)], res=200)
vl = kit.area(cam.at(0.4, 0.85, 0.15), KBW @ Vector((S.KB_L * 0.6, 0, 0.02)), size=0.5, energy=F("vm_e", "5"), color=(1.0, 0.88, 0.72))
S.limit(vl, 1.6)

# touches qui s'envolent : les raccourcis pour quitter
FLY = [
    ("Échap", 1.0, 0.5, 0.67, 0.6, 2.4),
    ("Alt", 1.25, 0.37, 0.44, 0.55, 2.3),
    ("F4", 1.0, 0.57, 0.86, 0.66, 2.3),
    ("Ctrl", 1.25, 0.41, 0.8, 0.6, 2.3),
    ("Suppr", 1.0, 0.76, 0.86, 0.7, 2.1),
    ("A", 1.0, 0.24, 0.26, 0.45, 2.6),
    ("Z", 1.0, 0.52, 0.28, 0.62, 2.2),
]
for i, (lab, wu, sx, sy, dep, s) in enumerate(FLY):
    S.flying_key(lab, wu, cam.at(sx, sy, dep), cam, size=s, seed=20 + i)
fill = kit.point(cam.at(0.45, 0.7, 0.1), energy=F("fill_e", "2.5"), color=(0.85, 0.92, 1.0), radius=0.15)
fill.data.use_shadow = False
fill.data.specular_factor = 0.3

# etincelles : vers la camera et vers l'allee
AX = ((cam.C - P).normalized() * 0.7 - cam.X * 0.65 + cam.Y * 0.25).normalized()
S.sparks(P, AX, N, n=int(A("nspk", "130")), cone=F("cone", "62"), reach=F("reach", "0.6"), seed=77, frac=0.72, ntrails=9, thick=0.85,
         length=F("slen", "0.5"))
flash = kit.sphere(loc=P + N * 0.012, r=0.018, material=S.emis("A_Eclair", (1.0, 0.85, 0.6), 90.0), segments=16, name="Eclair")
S.limit(kit.point(P + N * 0.12, energy=F("imp_e", "60"), color=(1.0, 0.55, 0.18), radius=0.03), 1.4).data.specular_factor = 0.0
l2 = kit.point(P + N * 0.5 + Vector((0, -0.2, -0.2)), energy=F("imp2_e", "25"), color=(1.0, 0.5, 0.15), radius=0.1)
l2.data.specular_factor = 0.0
l2.data.use_shadow = False
S.limit(l2, 1.4)
S.glow_sprite(P + N * 0.02, F("glow_r", "0.14"), (1.0, 0.55, 0.2), 5.0, cam, "HaloImpact")

# puces, broches, paillettes d'or et eclats de verre
chip = S.chip_proto()
flake = S.flake_proto()
pin = S.pin_proto()
shards = [S.shard_proto("EclatProto%d" % i, s=1.4, seed=i) for i in range(3)]


def over_rita(p):
    v = cam.scr(p)
    return 0.1 < v[0] < 0.31 and v[1] > 0.55


AXd = ((cam.C - P).normalized() * 0.8 - cam.X * 0.4 + cam.Y * 0.35).normalized()
kit.scatter(chip, *S.burst_points(P, AXd, N, 70, 1, cone=70, dmax=0.75, scale=(1.4, 2.4), avoid=over_rita), name="PucesAir")
kit.scatter(flake, *S.burst_points(P, AXd, N, 140, 2, cone=80, dmax=1.0, avoid=over_rita), name="PaillettesAir")
kit.scatter(pin, *S.burst_points(P, AXd, N, 110, 3, cone=80, dmax=0.9, avoid=over_rita), name="BrochesAir")
for i, sh in enumerate(shards):
    kit.scatter(sh, *S.burst_points(P, AXd, N, 40, 4 + i, cone=75, dmin=0.06, dmax=0.8, scale=(0.8, 2.4), avoid=over_rita), name="EclatsAir%d" % i)
FC = (XF - 0.45, YI - 0.2)
kit.scatter(chip, *S.floor_points(120, 5, FC, (0.45, 0.9)), name="PucesSol")
kit.scatter(flake, *S.floor_points(200, 6, FC, (0.5, 1.0)), name="PaillettesSol")
kit.scatter(pin, *S.floor_points(140, 7, FC, (0.5, 1.0)), name="BrochesSol")
for i, sh in enumerate(shards):
    kit.scatter(sh, *S.floor_points(160, 8 + i, (XF - 0.3, YI), (0.35, 0.9), scale=(0.6, 2.2)), name="EclatsSol%d" % i)
for i, (lab, x_, y_) in enumerate((("R", XF - 0.5, YI - 0.6), ("5", XF - 0.8, YI - 0.2), ("", XF - 0.35, YI + 0.5), ("M", XF - 0.95, YI - 0.9))):
    fk = S.flying_key(lab, 1.0, (x_, y_, 0.012), cam, size=1.0, seed=60 + i)
    fk.matrix_world = Matrix.Translation((x_, y_, 0.0)) @ Matrix.Rotation(random.Random(i).uniform(0, 6.3), 4, "Z")

# « -2 QI » qui jaillit de l'impact
S.popup(cam, F("qx", "0.665"), F("qy", "0.7"), F("qd", "0.72"), text="−2 QI", px=F("qpx", "70"), rot=F("qrot", "9"), strength=6.0)

# RITA au bout de l'avenue : elle grimace et se pixelise
FACE = Vector(V("face", "-10.0,62.0,16.6"))
S.rita(FACE, F("fh", "12"), cam, state="hd", expr=A("expr", "aie"), hs=F("hs", "2.0"), disint=F("disint", "0.4"), light_e=F("face_e", "80"),
       motes=120)
print("SCREEN face", cam.scr(FACE))

# brume repoussee au-dela de 16 m et plus bleue : avant, elle commencait a 3 m de la camera et noyait de lait la
# moitie gauche (allee, passerelle) et le visage de RITA (interdit « brume qui avale le premier plan »)
H.fog(density=F("fog", "0.005"), y_start=F("fog_y0", "46"), glow=F("fog_glow", "0.001"), glow_y=(60.0, 200.0), top=F("fog_top", "0.1"),
      color=tuple(V("fog_col", "0.5,0.76,1.0")))
if A("dof", "1") == "1":
    cam.dof(cam.depth(P), F("fstop", "11"))
S.post(bloom=F("bloom", "0.6"), threshold=F("thr", "0.9"), vignette=F("vig", "0.3"), lift=0.6, dispersion=F("disp", "0.004"),
       streaks=F("streaks", "0.12"), streak_thr=F("sthr", "8"))
if A("dry", "0") != "1":
    S.render()
