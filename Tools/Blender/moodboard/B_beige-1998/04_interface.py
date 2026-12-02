# FORCE QUIT - direction B « Beige 1998 » - 04 : l'interface en jeu
# Vue de jeu (allee du hall, baie fraichement cassee, clavier en main) + calque d'interface maison pose par-dessus :
# cagnotte en euros (LCD de calculette), jauge de QI de RITA (afficheur phosphore), « −2 QI » qui saute de la baie,
# fenetre de pot-de-vin de RITA « Je vous paie 5 € pour arrêter. » avec deux touches [Accepter] [Frapper],
# objectif sur post-it, barre d'outils en touches numerotees.
import os
import sys
import math
import random
sys.path.insert(0, os.path.join(os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"), "moodboard", "B_beige-1998"))
import style as S
import kit
import bpy
from mathutils import Vector, Matrix

A = S.A
sc = S.setup(samples=int(A("samples", "48")))
S.world_office("#B4AD9B", float(A("amb", "0.16")))
sc.eevee.volumetric_end = 120.0

# ------------------------------------------------------------------ hall
AISLE = 1.3
Y0 = -5.89
XR = AISLE + S.BAIE_D / 2
KH = int(A("kh", "6"))
YH = Y0 + 0.45 + KH * 0.92            # baie cassee : rangee de droite, face vers -X
S.floor_carpet(-10, 140, 80)
scr_face = S.rita_screen("hd", name="EcranBaieRITA", lines=90, strength=1.4, white_core=0.15)
scr_term = S.rita_screen("terminal", name="EcranBaieTexte", lines=90, strength=1.4, white_core=0.1)
H = S.hall(aisle_half=AISLE, y0=Y0, y1=110.0, rows=2, near=16.0, screens=(scr_face, scr_term), seed=9, roof_z=12.0, strip_z=4.3,
           skip=lambda x, y: abs(x - XR) < 0.01 and abs(y - YH) < 0.05)

hero = S.baie("BaieCassee", seed=12, top="crt", screen=S.rita_screen("terminal", name="EcranTermCasse", lines=90, strength=1.7), seg="88", glass_on=False)
hero.location = (XR, YH, 0.0)
hero.rotation_euler = (0, 0, -math.pi / 2)

# ecran geant au bout de l'allee : RITA sourit, elle negocie
root, info = S.crt("EcranGeant", sw=9.0, screen=S.rita_screen("hd", name="EcranGeantRITA", lines=120, strength=4.0, white_core=0.25),
                   stand=False, depth_k=0.7)
root.location = (float(A("gx", "-0.6")), 56.0, 4.9)
root.rotation_euler = (math.radians(6), 0, math.radians(-4))
GL = kit.area((-0.6, 50.0, 8.0), (0.0, 0.0, 1.0), size=8.0, energy=2500.0, color=S.lin("#8CFF7A"))
GL.data.use_shadow = False
GL.data.volume_factor = 0.5
GL.data.use_custom_distance = True
GL.data.cutoff_distance = 40.0

# ------------------------------------------------------------------ camera : on vient de frapper, on regarde la baie
CAMP = Vector((float(A("cx", "-0.35")), YH - float(A("cback", "3.2")), 1.62))
yaw = math.radians(float(A("yaw", "9")))
pitch = math.radians(float(A("pitch", "2")))
tgt = CAMP + Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * 3.0
cam = S.Cam(tuple(CAMP), tuple(tgt), lens=float(A("lens", "18")), roll=float(A("roll", "-1.5")))
C = cam.C

# ------------------------------------------------------------------ la vitre etoilee, encore quelques etincelles
GX = XR - S.BAIE_D / 2 - 0.006
C0 = Vector((GX, YH, (S.BAIE_Z0 + S.BAIE_Z1) / 2))
U, V, N = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0))
P = Vector((GX, YH + 0.04, float(A("pz", "1.22"))))
S.glass_fracture(C0, U, V, N, 0.35, 0.57, P, seed=11, throw=float(A("throw", "0.3")))
PS = cam.scr(P)
print("SCREEN impact", PS)
axis = (N * 0.7 + Vector((0, -0.2, 0.75))).normalized()
S.sparks(P + N * 0.01, axis, n=int(A("nspk", "45")), cone=50.0, reach=float(A("reach", "0.4")), seed=5)
S.glow_sprite(P + N * 0.02, 0.1, "#FFB347", 2.5, C, xaxis=cam.X, name="HaloImpact")
pl = kit.point(P + N * 0.15, energy=float(A("imp_e", "18")), color=S.lin("#FFB347"), radius=0.03)
pl.data.specular_factor = 0.2
pl.data.use_custom_distance = True
pl.data.cutoff_distance = 1.6

# ------------------------------------------------------------------ debris au sol
LP = S.loot_protos()


def floor_pts(n, seed, center, ext, scale=(0.8, 1.4)):
    r_ = random.Random(seed)
    pts, rots, scl = [], [], []
    for i in range(n):
        x = center[0] + r_.uniform(-ext[0], ext[0]) * (r_.random() ** 0.7)
        y = center[1] + r_.uniform(-ext[1], ext[1])
        pts.append((x, y, 0.003))
        rots.append((r_.uniform(-0.15, 0.15), r_.uniform(-0.15, 0.15), r_.uniform(0, 6.3)))
        s_ = r_.uniform(*scale)
        scl.append((s_, s_, s_))
    return pts, rots, scl


FC = (GX - 0.42, YH - 0.25)
kit.scatter(LP["verre"], *floor_pts(420, 7, FC, (0.42, 0.95), scale=(0.7, 2.4)), name="VerreSol")
kit.scatter(LP["puce"], *floor_pts(30, 8, FC, (0.45, 1.0)), name="PucesSol")
kit.scatter(LP["dip"], *floor_pts(14, 18, FC, (0.45, 1.0)), name="DIPSol")
kit.scatter(LP["broche"], *floor_pts(70, 9, FC, (0.45, 1.0)), name="BrochesSol")
kit.scatter(LP["paillette"], *floor_pts(130, 10, FC, (0.45, 1.0)), name="PaillettesSol")
kit.scatter(LP["plastique"], *floor_pts(16, 11, FC, (0.4, 0.8)), name="PlastiqueSol")
for i, (lab, kind, dx, dy) in enumerate((("Échap", "r", -0.15, -0.55), ("F4", "m", -0.55, 0.1), ("Suppr", "m", -0.3, 0.55),
                                         ("A", "a", -0.7, -0.35), ("Z", "a", 0.0, 0.25))):
    kk = S.keycap(lab, kind=kind, name="Sol_" + lab)
    kk.location = (FC[0] + dx, FC[1] + dy, 0.0)
    kk.rotation_euler = (0, 0, random.Random(i + 4).uniform(0, 6.3))
    kk.scale = (1.4, 1.4, 1.4)
fd = S.floppy("DisquetteSol", color=S.FLOPPY_COLS[2])
fd.location = (FC[0] - 0.35, FC[1] + 0.6, 0.004)
fd.rotation_euler = (0, 0, math.radians(30))
fd.scale = (1.3, 1.3, 1.3)

# ------------------------------------------------------------------ le clavier en main, au repos
HOLD = cam.at(float(A("hx", "0.88")), float(A("hy", "0.06")), float(A("hd", "0.55")))
TIP = cam.at(float(A("tx", "0.60")), float(A("ty", "0.20")), float(A("td", "0.95")))
xdir = (HOLD - TIP).normalized()
KC = HOLD - xdir * (S.KB_L / 2 - 0.03)
zhint = (C - KC).normalized() + Vector((0, 0, float(A("kbt", "0.7"))))
KB = S.keyboard("ClavierJoueur", missing=("Échap", "Suppr", "F4", "Ctrl", "Alt", "A", "Z", "E", "←"), legends=True)
KB.matrix_world = S.frame_matrix(KC, xdir, zhint) @ Matrix.Rotation(math.radians(float(A("kbroll", "0"))), 4, "X")
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
KBI = KBW.inverted()
print("SCREEN kb tip", cam.scr(KBW @ Vector((-S.KB_L / 2, 0, 0))), "kb end", cam.scr(KBW @ Vector((S.KB_L / 2, 0, 0))))
EXIT = cam.at(float(A("ex", "1.04")), float(A("ey", "-0.12")), 0.5)
hx = 0.036
wl0 = Vector((S.KB_L / 2 - hx, S.KB_D / 2 + 0.054, -0.026))
D_LOCAL = ((KBI @ EXIT) - wl0).normalized()
GLOVE = S.glove_mat()
hand, WL = S.glove_hand(KB, D_LOCAL, S.KB_L / 2, S.KB_D / 2, mat=GLOVE, hx=hx)
S.work_sleeve(KBW @ WL, EXIT, glove=GLOVE)
start = KBW @ Vector((S.KB_L / 2 - 0.12, S.KB_D / 2 + 0.004, 0.02))
c1 = cam.at(0.97, 0.27, 0.48)
c2 = cam.at(1.08, 0.36, 0.55)
S.spiral_cord([tuple(start), tuple(start + (KBW.to_3x3() @ Vector((0, 1, 0))) * 0.04), tuple(c1), tuple(c2)],
              coil_r=0.0085, wire_r=0.0024, pitch=0.0068, mat=S.M("cable"), name="CordonClavier", straight_ends=(0.04, 0.03))
kl = kit.area(cam.at(0.7, 0.6, 0.2), KBW @ Vector((0.0, 0, 0.02)), size=0.6, energy=float(A("kb_e", "5")), color=S.lin("#FFF4E0"))

# ------------------------------------------------------------------ lumiere generale
sun = kit.sun(rot=(math.radians(8), math.radians(-6), 0), energy=float(A("sun", "2.0")), color=S.lin("#FFF4DE"), angle=30)
for k in range(5):
    S.lamp_bar((0, YH - 3.0 + k * 5.0, 4.0), 2.0, float(A("aisle_e", "160")), "neon")
S.haze(float(A("haze", "0.004")), center=(0, 56, 6), size=(40, 104, 12), top=(2.5, 10.0, 0.5))
S.post(bloom=0.5, threshold=0.9, vignette=0.2, mist=dict(start=12.0, depth=90.0, color=S.lin("#DCD3BD"), amount=0.4))

# ================================================================== calque d'interface
U_ = S.UI()
INK = S.UI_INK

# --- cagnotte (haut gauche) : LCD de calculette
U_.panel(40, 40, 410, 104, r=22)
U_.inset(60, 64, 370, 62, r=10, fill="#A6B68F")
wnum = U_.seg7("1 284,50", 0, 0, 40, dry=True)
U_.seg7("1 284,50", 384 - wnum, 75, 40, on="#1F2A1B", off="#99AA82")
U_.text("€", 404, 114, 34, "#1F2A1B", align="CENTER")
U_.label("CAGNOTTE", 62, 24, cap=15, fill="postit", ink=INK, pad=(12, 7))

# --- jauge de QI de RITA (haut centre)
GXo, GYo, GW, GH = 590, 34, 740, 116
U_.panel(GXo, GYo, GW, GH, r=24)
portrait = S.rita_screen("hd", name="UI_PortraitJauge", lines=34, strength=1.05, white_core=0.3, aspect=100 / 80.0, coat=0.0, corner=0.06, vig=0.3, roll=0.0)
U_.screen(GXo + 26, GYo + 18, 100, 80, portrait, r=9)
U_.text("QI DE RITA", GXo + 158, GYo + 44, 20, INK)
U_.inset(GXo + GW - 186, GYo + 16, 162, 40, r=8, fill="#0F1A0D")
wq = U_.seg7("13 998", 0, 0, 26, dry=True)
U_.seg7("13 998", GXo + GW - 36 - wq, GYo + 23, 26, on="#7CFF6B", off="#1D3319")
BX, BY, BW, BH = GXo + 158, GYo + 66, GW - 182, 30
U_.inset(BX, BY, BW, BH, r=7, fill="#0F1A0D")
nseg = 46
gap = 3.0
sw_ = (BW - 10 - gap * (nseg - 1)) / nseg
on_, hit_ = [], []
for i in range(nseg):
    box = (BX + 5 + i * (sw_ + gap), BY + 5, sw_, BH - 10)
    (hit_ if i == nseg - 1 else on_).append(box)
U_.rects(on_, "#7CFF6B", r=1.5, name="JaugeVert")
U_.rects(hit_, "#FF3B4E", r=1.5, name="JaugePerte")
# paliers de visage (echelle logarithmique) : polygones, pixels, ASCII, smiley
for v in (2500, 400, 40, 3):
    fx = BX + 5 + (BW - 10) * math.log(v) / math.log(14000)
    U_.poly([(fx - 7, BY - 9), (fx + 7, BY - 9), (fx, BY + 1)], INK)
    U_.poly([(fx - 4, BY - 7), (fx + 4, BY - 7), (fx, BY - 1.5)], "postit")

# --- « −2 QI » qui saute de la baie frappee
ix, iy = PS[0] * 1920, (1 - PS[1]) * 1080
nx, ny = ix + float(A("nx", "-40")), iy + float(A("ny", "-150"))
mk = U_.mark()
wn = U_.measure("−2 QI", 40) + 44
U_.rrect(nx - wn / 2 + 8, ny - 34 + 10, wn, 68, 34, INK, 0.35)
U_.rrect(nx - wn / 2 - 5, ny - 34 - 5, wn + 10, 78, 39, INK)
U_.rrect(nx - wn / 2, ny - 34, wn, 68, 34, "red")
U_.rrect(nx - wn / 2 + 16, ny - 28, wn - 32, 14, 7, "#FFFFFF", 0.25)
U_.text("−2 QI", nx, ny + 20, 40, "#FFFFFF", align="CENTER")
U_.rotate(mk, nx, ny, -7.0)
U_.text("−2", nx + 120, ny - 70, 22, "#FFFFFF", align="CENTER", alpha=0.45, outline=3, ocolor=INK)

# --- fenetre de RITA : le pot-de-vin
WX, WY, WW, WH = int(A("wx", "104")), int(A("wy", "330")), 660, 336
U_.window(WX, WY, WW, WH, "RITA", bar="check", status=("EN LIGNE", "#7CFF6B"))
face = S.rita_screen("hd", name="UI_PortraitFenetre", lines=48, strength=1.05, white_core=0.3, aspect=150 / 116.0, coat=0.0, corner=0.06, vig=0.3, roll=0.0)
U_.screen(WX + 34, WY + 90, 150, 116, face, r=10)
U_.text("Je vous paie 5 €", WX + 220, WY + 134, 31, INK)
U_.text("pour arrêter.", WX + 220, WY + 182, 31, INK)
U_.rrect(WX + 222, WY + 200, 160, 4, 2, "red", 0.9)
U_.keycap(WX + 40, WY + 242, 270, 64, "Accepter", cap=25, legend="Entrée")
U_.keycap(WX + 350, WY + 242, 270, 64, "Frapper", top="red", skirt="#8C1626", ink="#FFFFFF", cap=25, legend="Clic")

# --- objectif sur post-it (haut droite)
mk = U_.mark()
PX_, PY_ = 1518, 40
U_.rrect(PX_ + 10, PY_ + 12, 352, 150, 6, INK, 0.3)
U_.rrect(PX_, PY_, 352, 150, 6, "postit")
U_.rrect(PX_, PY_ + 120, 352, 30, 6, "#F2CF4E", corners=(0, 0, 1, 1))
U_.rrect(PX_ + 126, PY_ - 14, 100, 30, 3, "#F4F1EA", 0.75)
U_.text("OBJECTIF", PX_ + 24, PY_ + 42, 15, "red")
U_.text("Éteindre RITA.", PX_ + 24, PY_ + 84, 29, INK)
U_.text("Baies cassées : 12 / 40", PX_ + 24, PY_ + 124, 17, INK, alpha=0.85)
U_.rotate(mk, PX_ + 176, PY_ + 75, 2.5)

# --- barre d'outils : touches numerotees, cadenas sur les outils pas encore achetes
KX0 = int(A("hotx", "960")) - (6 * 88 - 16) // 2
KY0 = 972
for i in range(6):
    x_ = KX0 + i * 88
    if i == 0:
        U_.keycap(x_, KY0, 72, 62, "1", cap=26, glow="#7CFF6B")
    elif i < 3:
        U_.keycap(x_, KY0, 72, 62, str(i + 1), cap=26, shadow=0.25)
    else:
        U_.keycap(x_, KY0, 72, 62, "", top="beige_shade", skirt="#6F675A", cap=26, shadow=0.25)
        cx_, cy_ = x_ + 36, KY0 + 34
        U_.ring(cx_, cy_ - 8, 10, 5.5, 180, 360, INK)
        U_.rrect(cx_ - 13, cy_ - 8, 26, 21, 4, INK)
        U_.circle(cx_, cy_ + 1, 3.2, "beige_shade")
U_.label("CLAVIER", KX0 + 36, KY0 - 40, cap=14, fill="cloth", ink="red", align="CENTER", pad=(10, 6))

S.finish(ui=U_)
