# 04_interface : maquette de l'interface en jeu par-dessus une vue de partie, au milieu d'une allee deja entamee.
# Regle de couleur : ce qui est a RITA est glacier (QI, voix, offre), ce qui est au joueur est ambre (argent, coups, choix).
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/04_interface.py sortie.png [pct=50 samples=16] [ui=0]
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

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "-0.15"))
cam = S.Cam(tuple(V("cam", "0.35,-2.0,1.66")), tuple(V("tgt", "1.0,30.0,1.2")), lens=F("lens", "19"))

# ------------------------------------------------------------------ hall : la rangee de droite est deja entamee
XF = 2.4
ys_all, _ = S.row_positions(-30.0, 170.0, 16, 2.4)
HERO_R = [y for y in ys_all if -1.4 < y < 8.2]
HERO_L = [y for y in ys_all if -1.4 < y < 4.2]
DEAD = [y for y in HERO_R if y < F("dead_y", "4.4")]
NOGLASS = [y for y in HERO_R if y < F("nog_y", "3.9")]
HIT = min(HERO_R, key=lambda y: abs(y - F("yhit", "5.1")))
SK = set(round(y, 4) for y in HERO_R) | set(round(y, 4) for y in HERO_L)
H = S.Hall(length=200.0, y0=-30.0, avenue=XF, side_aisles=1, tiers=2, every=16, gap=2.4, ceiling=46.0, strip_z=5.0,
           led=F("led", "16"), edge_e=F("edge", "5"), under_s=F("under", "0.1"), far_e=F("far", "0.45"), avenue_strips=False,
           hangers=False, far_h=14.0,
           skip=lambda x, y, z: abs(abs(x) - XF) < 1e-6 and z == 0.0 and round(y, 4) in SK and ((x > 0 and y in HERO_R) or (x < 0 and y in HERO_L)))
H.lights(cam_y=-2.0, n_aisle=6, aisle_e=F("aisle_e", "320"), n_gap=8, gap_e=F("gap_e", "2400"), edge_n=5, edge_e=F("edge_l", "60"))
H.gap_bands(n=10, e=0.8, cam_y=-2.0)
S.hero_racks(XF, 1, HERO_R, hit=HIT, dead=DEAD, noglass=NOGLASS)
S.hero_racks(-XF, -1, HERO_L, seed0=30)
print("HERO R", len(HERO_R), "dead", len(DEAD), "hit", HIT)

# vitre etoilee de la baie entamee (pas encore tombee)
N = Vector((-1, 0, 0))
GX = XF - 0.012
dz0, dz1 = 0.04 + 0.12, S.RACK_H - 0.04 - 0.07
DC = Vector((GX, HIT, (dz0 + dz1) / 2))
P = Vector((GX, HIT - 0.05, 1.22))
S.glass_fracture(DC, N, Vector((0, 1, 0)), Vector((0, 0, 1)), 0.26 - 0.002, (dz1 - dz0) / 2 - 0.002, P, seed=8,
                 fly_inner=0.0, fly_mid=0.0, fly_dist=(0.0, 0.0))

# ------------------------------------------------------------------ sol : verre, or et touches au pied des baies mortes
chip = S.chip_proto()
flake = S.flake_proto()
pin = S.pin_proto()
shards = [S.shard_proto("EclatProto%d" % i, s=1.5, seed=i) for i in range(3)]
FC = (XF - 0.45, F("deb_y", "3.6"))
kit.scatter(chip, *S.floor_points(150, 5, FC, (0.45, 2.0), scale=(1.2, 2.0)), name="PucesSol")
kit.scatter(flake, *S.floor_points(320, 6, FC, (0.55, 2.2)), name="PaillettesSol")
kit.scatter(pin, *S.floor_points(200, 7, FC, (0.55, 2.2)), name="BrochesSol")
for i, sh in enumerate(shards):
    kit.scatter(sh, *S.floor_points(200, 8 + i, (XF - 0.32, FC[1]), (0.42, 2.3), scale=(0.7, 2.4)), name="EclatsSol%d" % i)
for i, (lab, x_, y_, a_) in enumerate((("F4", XF - 0.62, 2.0, 0.4), ("Échap", XF - 0.95, 3.0, 2.2), ("A", XF - 0.38, 3.6, 4.0),
                                       ("Alt", XF - 0.72, 4.4, 1.1), ("", XF - 0.5, 5.3, 5.0))):
    fk = S.flying_key(lab, 1.25 if lab == "Alt" else 1.0, (x_, y_, 0.012), cam, size=1.0, seed=60 + i)
    fk.matrix_world = Matrix.Translation((x_, y_, 0.0)) @ Matrix.Rotation(a_, 4, "Z")
# une carte graphique arrachee, a plat, eteinte
g1 = S.gpu("CarteSol", glow=0.0)
g1.matrix_world = Matrix.Translation((XF - 0.7, 2.6, 0.002)) @ Matrix.Rotation(0.5, 4, "Z")
r1 = S.ram_stick("BarretteSol")
r1.matrix_world = Matrix.Translation((XF - 1.0, 3.9, 0.001)) @ Matrix.Rotation(-0.7, 4, "Z")

# ------------------------------------------------------------------ la pensee de RITA : une impulsion qui file dans le cable au pied des baies
TY = F("pulse_y", "12.0")
TX = XF - 0.07
TZ = 0.07
kit.cylinder(loc=(TX, 20.0, TZ), r=0.018, depth=46.0, rot=(math.radians(90), 0, 0), material=S.m_simple("A_GaineSol", (0.012, 0.03, 0.06), 0.4,
             emission=S.E["glacier"], strength=0.15), verts=10, name="CableSol")
m_tr = S.newmat("A_TraineePensee")
g = S.G(m_tr)
ox, oy, oz = g.sep(g.obj())
f = g.m("POWER", g.mr(oz, -3.0, 3.0, 0.0, 1.0), 2.2)
g.additive((0.5, 0.88, 1.0), g.m("MULTIPLY", f, F("pulse_tr", "14")))
m_tr.surface_render_method = "BLENDED"
tr = kit.cylinder(loc=(TX, TY - 3.0, TZ), r=0.035, depth=6.0, rot=(math.radians(90), 0, 0), material=m_tr, verts=12, name="Trainee")
tr.rotation_euler = (math.radians(-90), 0, 0)
kit.sphere(loc=(TX, TY, TZ), r=0.06, material=S.emis("A_Pensee", (0.8, 0.96, 1.0), 80.0), segments=16, name="Pensee")
S.glow_sprite(Vector((TX, TY, TZ + 0.05)), F("pulse_halo", "0.55"), (0.45, 0.85, 1.0), 5.0, cam, "HaloPensee")
S.limit(kit.point((TX - 0.25, TY, TZ + 0.2), energy=F("pulse_e", "60"), color=(0.5, 0.85, 1.0), radius=0.05), 5.0).data.use_shadow = False

# ------------------------------------------------------------------ RITA au-dessus de l'avenue : polygones, inquiete
FACE = Vector(V("face", "-0.6,74.0,16.0"))
FH = F("fh", "22")
S.rita(FACE, FH, cam, state="poly", expr=A("expr", "inquiet"), hs=F("hs", "1.25"), light_e=F("face_e", "500"))

# ------------------------------------------------------------------ le clavier dans la main, deja edente
MISSING = {"Échap", "F4", "A", "Alt#0", "F7", "Z"}
KB = S.keyboard("Clavier", missing=MISSING)
esc = cam.at(F("kx0", "0.7"), F("ky0", "0.22"), F("kd0", "0.8"))
hand_t = cam.at(F("kx1", "0.98"), F("ky1", "0.03"), F("kd1", "0.58"))
xdir = (hand_t - esc).normalized()
mid = esc + xdir * S.KB_L * 0.5
zhint = (cam.C - mid).normalized() + cam.Y * F("kup", "0.35")
KB.matrix_world = S.frame_matrix(esc, xdir, zhint)
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
KBI = KBW.inverted()
print("KB ends", cam.scr(KBW @ Vector((0, 0, 0.02))), cam.scr(KBW @ Vector((S.KB_L, 0, 0.02))))
EXIT = cam.at(F("ex", "1.02"), F("ey", "-0.1"), F("ed", "0.56"))
wl0 = Vector((S.KB_L - 0.036, S.KB_D / 2 + 0.054, -0.026))
HAND, WL = S.glove_hand(KB, ((KBI @ EXIT) - wl0).normalized())
S.sleeve(KBW @ WL, EXIT)
kx = (KBW.to_3x3() @ Vector((1, 0, 0))).normalized()
ky = (KBW.to_3x3() @ Vector((0, 1, 0))).normalized()
S.postit(KB, ["Éteindre RITA.", "Il n'y a pas", "d'interrupteur."], (0.2, -0.01), math.atan2(cam.X.dot(ky), cam.X.dot(kx)) + math.radians(-6),
         sz=0.12, bend=12.0, z=0.0156 + 0.0088 + 0.0006, underline=None)
start = KBW @ Vector((S.KB_L * 0.86, -S.KB_D / 2 - 0.004, 0.009))
S.cord(start, [start - ky * 0.03, cam.at(0.88, 0.0, 0.62), cam.at(0.85, -0.2, 0.66)], res=160)
vl = kit.area(cam.at(0.45, 0.75, 0.12), KBW @ Vector((S.KB_L * 0.5, 0, 0.02)), size=0.5, energy=F("vm_e", "6"), color=(1.0, 0.86, 0.68))
S.limit(vl, 1.5)
vr = kit.area(cam.at(1.0, 0.4, 0.3), KBW @ Vector((S.KB_L * 0.7, 0, 0.02)), size=0.3, energy=F("vr_e", "3"), color=(0.55, 0.8, 1.0))
S.limit(vr, 1.5)

# ------------------------------------------------------------------ brume et post
H.fog(density=F("fog", "0.012"), y_start=F("fog_y0", "34"), glow=F("fog_glow", "0.01"), glow_y=(40.0, 200.0), top=0.25)
S.post(bloom=F("bloom", "0.5"), threshold=F("thr", "0.9"), vignette=F("vig", "0.3"), lift=0.6, dispersion=F("disp", "0.003"))

W, Hh = 1920, 1080


def px(p):
    s = cam.scr(p)
    return s[0] * W, (1.0 - s[1]) * Hh


fc = px(FACE)
ftop = px(FACE + Vector((0, 0, FH * 0.5)))
fbot = px(FACE - Vector((0, 0, FH * 0.5)))
print("SCREEN face", [round(v) for v in fc], "top", [round(v) for v in ftop], "bottom", [round(v) for v in fbot],
      "pulse", [round(v) for v in px((TX, TY, TZ))], "hit", [round(v) for v in px(P)], "debris", [round(v) for v in px((FC[0], FC[1], 0))])

OUT = kit.out_path()
if A("dry", "0") == "1":
    pass
elif A("ui", "1") == "1":
    clean = os.path.splitext(OUT)[0] + "_clean.png"
    S.render(clean)
    ov = S.Overlay("Interface")
    GL = S.rgb("#7FD3FF")
    WH = S.rgb("#EAF6FF")
    DIM = S.rgb("#5F7A93")
    LAB = S.rgb("#9DB4CB")
    AMB = S.rgb("#FFB347")
    INK = S.rgb("#0B0F16")
    M = 64

    def corners(x, y, w, h, L=14, t=2, col=GL, alpha=0.9, glow=True):
        for (cx, cy, sx, sy) in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            ov.line(cx, cy + sy * t / 2, cx + sx * L, cy + sy * t / 2, t, col, alpha, glow)
            ov.line(cx + sx * t / 2, cy, cx + sx * t / 2, cy + sy * L, t, col, alpha, glow)

    # --- argent (haut gauche)
    ov.rect(M - 18, 40, 380, 156, INK, alpha=0.42, r=4)
    corners(M - 18, 40, 380, 156, L=12, alpha=0.7)
    ov.text(M, 74, 16, "SOLDE", LAB, font=S.MONO, spacing=1.35, weight=0.02)
    ov.text(M, 132, 54, "12,40 €", AMB, font=S.MONO, weight=0.025, glow=True)
    ov.text(M, 176, 22, "+0,40 €  puces dorées", LAB, weight=0.01, hi=[(0, 7, AMB)], glow=False)

    # --- QI de RITA (haut centre) : jauge en cinq etats, de SMILEY (vide) a HD (plein)
    gx0, gx1 = 560.0, 1360.0
    ov.rect(gx0, 40, gx1 - gx0, 118, INK, alpha=0.42, r=4)
    corners(gx0, 40, gx1 - gx0, 118, L=12, alpha=0.7)
    ov.text(gx0 + 26, 74, 15, "QI DE RITA", GL, font=S.MONO, spacing=1.35, weight=0.02, glow=True)
    ov.text(gx0 + 26, 132, 50, A("iq", "2 140"), WH, font=S.MONO, weight=0.02, glow=True)
    bx0, bx1, by, bh = gx0 + 236, gx1 - 30, 112.0, 10.0
    states = ["SMILEY", "ASCII", "PIX", "POLY", "HD"]
    seg_gap = 6.0
    seg_w = (bx1 - bx0 - seg_gap * 4) / 5
    cur, frac = 3, F("iq_frac", "0.64")
    for k, nm in enumerate(states):
        x0 = bx0 + k * (seg_w + seg_gap)
        if k < cur:
            ov.rect(x0, by, seg_w, bh, GL, alpha=0.95, glow=True)
        elif k == cur:
            ov.rect(x0, by, seg_w * frac, bh, GL, alpha=0.95, glow=True)
            ov.rect(x0 + seg_w * frac, by, 16, bh, AMB, alpha=1.0, glow=True)
            ov.frame(x0, by, seg_w, bh, 1.2, GL, alpha=0.35)
        else:
            ov.frame(x0, by, seg_w, bh, 1.2, DIM, alpha=0.6)
        ov.text(x0 + seg_w / 2, by - 14, 13, nm, GL if k == cur else DIM, font=S.MONO, align="CENTER", spacing=1.2, weight=0.02,
                glow=(k == cur))
        if k > 0:
            ov.line(x0 - seg_gap / 2, by - 4, x0 - seg_gap / 2, by + bh + 4, 1.5, DIM, alpha=0.8)
    xa = bx0 + cur * (seg_w + seg_gap) + seg_w * frac + 8
    # « -2 QI » : tombe de la trainee ambre de la jauge, sous le panneau
    ov.line(xa, by + bh + 2, xa, 172, 1.5, AMB, alpha=0.8, glow=True)
    ov.poly([(xa - 7, 170), (xa + 7, 170), (xa, 179)], AMB, glow=True)
    ov.text(xa, 222, 40, "−2 QI", AMB, font=S.MONO, weight=0.04, align="CENTER", glow=True)
    ov.rect(xa - 104, 231, 208, 24, INK, alpha=0.72, r=3)
    ov.text(xa, 248, 16, "baie B-12·044 touchée", LAB, align="CENTER", weight=0.01)

    # --- reticule
    cx, cy = W / 2, Hh / 2
    ov.circle(cx, cy, 2.6, WH, glow=True)
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ov.line(cx + dx * 9, cy + dy * 9, cx + dx * 19, cy + dy * 19, 2, WH, alpha=0.8)

    # --- reperage du visage de RITA
    fh_px = abs(fbot[1] - ftop[1])
    bw, bhh = fh_px * F("brk_w", "0.62"), fh_px * F("brk_h", "0.92")
    bxl, byt = fc[0] - bw / 2, fc[1] - bhh / 2 + fh_px * 0.02
    corners(bxl, byt, bw, bhh, L=22, t=2, alpha=0.85)
    ov.rect(bxl - 214, byt + 2, 200, 26, INK, alpha=0.72, r=3)
    ov.line(bxl - 14, byt + 15, bxl - 2, byt + 15, 1.5, GL, alpha=0.85)
    ov.text(bxl - 24, byt + 20, 14, "RITA  ·  INQUIÈTE", GL, font=S.MONO, align="RIGHT", spacing=1.3, weight=0.02, glow=True)

    # --- offre de RITA (pot-de-vin)
    x0, y0, w, h = F("card_x", "196"), F("card_y", "420"), 600.0, 318.0
    ov.rect(x0, y0, w, h, INK, alpha=0.78, r=6)
    ov.frame(x0, y0, w, h, 1.5, GL, alpha=0.45, r=6)
    corners(x0 - 5, y0 - 5, w + 10, h + 10, L=18, t=2.5, alpha=0.95)
    # trait de rappel vers le visage
    ax, ay = bxl, byt + bhh * 0.62
    ov.line(x0 + w - 70, y0 - 5, x0 + w - 70, ay, 1.5, GL, alpha=0.7, glow=True)
    ov.line(x0 + w - 70, ay, ax, ay, 1.5, GL, alpha=0.7, glow=True)
    ov.circle(ax, ay, 4, GL, glow=True)
    # en-tete : petit visage + titre
    ix, iy = x0 + 40, y0 + 40
    ov.ring(ix, iy, 17, 2, GL, glow=True)
    ov.circle(ix - 6, iy - 3, 2.4, GL, glow=True)
    ov.circle(ix + 6, iy - 3, 2.4, GL, glow=True)
    ov.ring(ix, iy + 13, 7, 2, GL, a0=200, a1=340, glow=True)
    ov.text(x0 + 70, y0 + 46, 16, "RITA  ·  OFFRE", GL, font=S.MONO, spacing=1.35, weight=0.02, glow=True)
    ov.text(x0 + w - 28, y0 + 46, 14, "N° 1", DIM, font=S.MONO, align="RIGHT", spacing=1.2)
    ov.line(x0 + 24, y0 + 70, x0 + w - 24, y0 + 70, 1, GL, alpha=0.25)
    # le texte de l'offre
    l1 = "« Je vous paie 5 € "
    ov.text(x0 + 30, y0 + 128, 42, l1, WH, weight=0.012, hi=[(l1.index("5"), l1.index("5") + 3, AMB)])
    ov.text(x0 + 30, y0 + 178, 42, "pour arrêter. »", WH, weight=0.012)
    # boutons
    by0, bh_ = y0 + 206, 54.0
    bw_ = (w - 60 - 16) / 2
    ax0 = x0 + 30
    ov.frame(ax0, by0, bw_, bh_, 2, GL, alpha=0.9, r=4, glow=True)
    ov.frame(ax0 + 14, by0 + 13, 28, 28, 1.5, GL, alpha=0.9, r=3)
    ov.text(ax0 + 28, by0 + 33, 16, "E", GL, font=S.MONO, align="CENTER", weight=0.03)
    ov.text(ax0 + 56, by0 + 36, 25, "Accepter", GL, weight=0.01)
    fx0 = ax0 + bw_ + 16
    ov.rect(fx0, by0, bw_, bh_, AMB, alpha=1.0, r=4, glow=True)
    # souris (clic gauche)
    mx, my = fx0 + 20, by0 + 11
    ov.frame(mx, my, 20, 32, 2, INK, alpha=0.9, r=9)
    ov.rect(mx + 2.5, my + 2.5, 7.5, 12, INK, alpha=0.9, r=2)
    ov.line(mx + 10, my + 2, mx + 10, my + 14, 2, INK, alpha=0.9)
    ov.text(fx0 + 56, by0 + 36, 25, "Frapper", INK, weight=0.035)
    # minuterie
    ov.text(x0 + 30, y0 + 290, 16, "Offre valable", LAB, weight=0.01)
    ov.text(x0 + w - 30, y0 + 290, 16, "7 s", WH, font=S.MONO, align="RIGHT", weight=0.02)
    tb0, tb1 = x0 + 150, x0 + w - 70
    ov.rect(tb0, y0 + 282, tb1 - tb0, 4, DIM, alpha=0.5)
    ov.rect(tb0, y0 + 282, (tb1 - tb0) * 0.7, 4, GL, glow=True)

    # --- bas gauche : lieu et sac
    ov.text(M, 994, 17, "HALL B  ·  ALLÉE 12", GL, font=S.MONO, spacing=1.25, weight=0.02, glow=True)
    ov.text(M, 1030, 17, "SAC  14/20", WH, font=S.MONO, spacing=1.25, weight=0.02)
    for k in range(20):
        ov.rect(M + 150 + k * 9, 1018, 6, 12, AMB if k < 14 else DIM, alpha=1.0 if k < 14 else 0.45, glow=(k < 14))

    # --- bas droite : outil
    tx1 = W - M
    ty0 = F("tool_y", "700")
    ov.rect(tx1 - 330, ty0, 348, 96, INK, alpha=0.5, r=4)
    corners(tx1 - 330, ty0, 348, 96, L=12, alpha=0.7)
    ov.text(tx1, ty0 + 42, 26, "CLAVIER", WH, align="RIGHT", weight=0.012, spacing=1.08)
    ov.text(tx1, ty0 + 76, 15, "PALIER 1  ·  TOUCHES 99/105", LAB, font=S.MONO, align="RIGHT", spacing=1.2, weight=0.02)

    # --- la pensee de RITA : losange de piste
    qx, qy = px((TX, TY, TZ))
    # critique : le repere se perdait sur le sol clair de l'allee ; plaque sombre comme les autres etiquettes, trait plus epais
    ov.rect(qx + 26, qy - 24, 104, 50, INK, alpha=0.78, r=3)
    ov.line(qx + 24, qy, qx + 30, qy, 2, GL, alpha=0.9)
    for (a_, b_) in (((qx, qy - 22), (qx + 22, qy)), ((qx + 22, qy), (qx, qy + 22)), ((qx, qy + 22), (qx - 22, qy)), ((qx - 22, qy), (qx, qy - 22))):
        ov.line(a_[0], a_[1], b_[0], b_[1], 3, GL, alpha=1.0, glow=True)
    ov.text(qx + 38, qy - 4, 16, "PENSÉE", GL, font=S.MONO, spacing=1.25, weight=0.025, glow=True)
    ov.text(qx + 38, qy + 17, 15, "%d m" % round((Vector((TX, TY, TZ)) - cam.C).length), WH, font=S.MONO, spacing=1.2, weight=0.02)

    # --- sous-titre
    sx_, sy_ = F("sub_x", "860"), F("sub_y", "968")
    ov.rect(sx_ - 400, sy_ - 56, 800, 82, INK, alpha=0.55, r=6)
    ov.text(sx_, sy_ - 25, 20, "RITA", GL, font=S.MONO, align="CENTER", weight=0.03, spacing=1.3, glow=True)
    ov.text(sx_, sy_ + 12, 29, "« Je vais considérer que c'était un accident. »", WH, align="CENTER", weight=0.0)
    ov.render(clean, OUT, glow_sigma=5.0, glow_opacity=0.55)
    if A("keep_clean", "0") != "1":
        os.remove(clean)
else:
    S.render(OUT)
