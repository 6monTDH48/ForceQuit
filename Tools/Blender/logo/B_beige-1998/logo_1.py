# FORCE QUIT - direction B « Beige 1998 » - piste de logo 1 « PLASTIQUE »
# FORCE QUIT moule dans le plastique beige des PC de 1998 : lettres epaisses aux gros arrondis, face claire et
# flancs plus sombres, deux beiges (neuf et jauni). Le Q vient de prendre un coup de clavier : il est fele,
# sorti de la ligne, des eclats blanchis s'envolent avec des touches, des etincelles et des puces dorees, et
# RITA perd deux points de QI. Details de boitier moules dans les lettres : ouies dans le F, trois baies de
# lecteurs dans le E, bouton d'alimentation et voyants dans le I (un post-it « NE PAS ÉTEINDRE » dessus),
# afficheur de frequence rouge « 66 » dans la barre du T.
# Lettrage : Fredoka Bold (SIL Open Font License), extrude par script.
#   render.sh logo/B_beige-1998/logo_1.py <sortie.png> [pct=50 samples=16]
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

# ------------------------------------------------------------------ materiaux
M_FACE = S.plastic("FaceNeuve", A("face", "#D6CCB1"), rough=0.42, yellow=0.35, grime=0.35, scratch=0.3)
M_FACE_OLD = S.plastic("FaceJaunie", "#CDBE98", rough=0.45, yellow=0.7, grime=0.45, scratch=0.3)
M_SIDE = S.plastic("Flanc", A("side", "#8F8570"), rough=0.5, yellow=0.25, grime=0.55, scratch=0.2)
M_SIDE_OLD = S.plastic("FlancJauni", "#8C7F60", rough=0.5, yellow=0.5, grime=0.6, scratch=0.2)
M_CUT = S.flat("Cassure", "#F4F0E6", 0.8)
M_SLOT = S.M("slot")
M_LIP = S.plastic("Levre", "#B9AF96", rough=0.5, yellow=0.2, grime=0.6, scratch=0.0)
M_PANEL = S.plastic("Facade", "#CFC5AB", rough=0.45, yellow=0.3, grime=0.5, scratch=0.25)

CAP = 1.0
DEPTH = float(A("depth", "0.40"))
BEV = float(A("bev", "0.065"))
SPACING = float(A("sp", "1.10"))
GAP = float(A("gap", "0.30"))
STAGGER = float(A("stagger", "0.55"))

line1 = L.word("FORCE", cap=CAP, depth=DEPTH, bevel=BEV, spacing=SPACING, name="Force")
line2 = L.word("QUIT", cap=CAP, depth=DEPTH, bevel=BEV, spacing=SPACING, name="Quit")
w1 = line1[-1][2] + max(v.co.x for v in line1[-1][1].data.vertices)
w2 = line2[-1][2] + max(v.co.x for v in line2[-1][1].data.vertices)
X1 = -w1 / 2.0
X2 = X1 + STAGGER
Z1 = GAP / 2.0
Z2 = -CAP - GAP / 2.0
print("LARGEURS", round(w1, 3), round(w2, 3))

old = {"R", "U"}
# petit rebond des lettres : l'onde de choc part du Q (decalage vertical, roulis en degres)
jit = {"F": (0.0, 1.2), "O": (0.01, -1.0), "R": (0.015, 1.0), "C": (0.0, -1.2), "E": (0.02, 1.6),
       "Q": (0.0, 0.0), "U": (0.035, -3.5), "I": (0.02, 2.5), "T": (0.0, -1.2)}
LET = {}
for (ch, ob, xc), X0, Z0 in [(t, X1, Z1) for t in line1] + [(t, X2, Z2) for t in line2]:
    mats = (M_FACE_OLD, M_SIDE_OLD) if ch in old else (M_FACE, M_SIDE)
    L.face_side(ob, mats, nz=0.72)
    dz, roll = jit.get(ch, (0, 0))
    L.stand(ob, (X0 + xc, 0.0, Z0 + dz), (0.0, 0.0, roll))
    LET[ch] = ob


# ------------------------------------------------------------------ details de boitier moules dans les lettres
def bbox_local(ob):
    xs = [v.co.x for v in ob.data.vertices]
    ys = [v.co.y for v in ob.data.vertices]
    return min(xs), max(xs), min(ys), max(ys)


def rr_obj(parent_e, name, c, w, h, r, depth, mat, bev=0.0):
    bm = bmesh.new()
    L.rrect_bm(bm, c, w, h, r, depth, mat=0)
    o = S.mesh_obj(name, bm, [mat])
    if bev:
        S.rounded(o, bev, 2, 40)
    o.parent = parent_e
    return o


def slot(parent, x, y, w, h, name="Fente", lip=True):
    """Fente moulee : creux sombre aux coins arrondis, levre plus claire dessous."""
    e = L.detail_root(parent, x, y, name)
    rr_obj(e, name + "Creux", (0, -0.002, 0), w, h, h * 0.45, 0.006, M_SLOT)
    if lip:
        rr_obj(e, name + "Levre", (0, 0.0015, -h * 0.22), w + h * 0.6, h * 1.5, h * 0.7, 0.006, M_LIP, bev=h * 0.15)
    return e


def bay(parent, x, y, w, h, kind, name):
    """Facade de baie de lecteur : panneau en retrait cerne d'un joint sombre, fente, bouton, voyant."""
    e = L.detail_root(parent, x, y, name)
    rr_obj(e, name + "Joint", (0, 0.001, 0), w + 0.016, h + 0.016, 0.02, 0.006, M_SLOT)
    rr_obj(e, name + "Panneau", (0, -0.002, 0), w, h, 0.014, 0.006, M_PANEL, bev=0.003)
    if kind == "cd":
        rr_obj(e, name + "Tiroir", (-0.03, -0.0055, h * 0.12), w * 0.72, 0.016, 0.006, 0.004, M_SLOT)
        rr_obj(e, name + "Bouton", (w / 2 - 0.06, -0.006, -h * 0.22), 0.06, 0.026, 0.01, 0.006, M_LIP, bev=0.003)
        rr_obj(e, name + "Voyant", (w / 2 - 0.13, -0.006, -h * 0.22), 0.024, 0.012, 0.004, 0.004, S.emit("VoyantAmbreM", "#FFA21A", 12.0))
    elif kind == "fd":
        rr_obj(e, name + "Fente", (-0.04, -0.0055, h * 0.08), w * 0.52, 0.02, 0.008, 0.004, M_SLOT)
        rr_obj(e, name + "Ejection", (w / 2 - 0.07, -0.006, -h * 0.2), 0.05, 0.022, 0.008, 0.006, M_LIP, bev=0.003)
        rr_obj(e, name + "Voyant", (-w / 2 + 0.06, -0.006, -h * 0.25), 0.024, 0.012, 0.004, 0.004, S.emit("VoyantVertM2", "#62FF4E", 12.0))
    return e


# F : ouies d'aeration sur la hampe
F = LET["F"]
x0, x1, y0, y1 = bbox_local(F)
for k in range(4):
    slot(F, x0 + 0.135, 0.13 + k * 0.085, 0.13, 0.03, name="OuieF%d" % k)

# E : trois baies de lecteurs, une par bras
E = LET["E"]
x0, x1, y0, y1 = bbox_local(E)
for k, (yy, kind, shorter) in enumerate(((0.865, "cd", 0.0), (0.5, "fd", 0.07), (0.135, "cd", 0.0))):
    xa = x0 + 0.30
    xb = x1 - 0.08 - shorter
    bay(E, (xa + xb) / 2, yy * CAP, xb - xa, 0.13, kind, name="BaieE%d" % k)

# I : bouton d'alimentation, voyants, et un post-it scotche dessus
I_ = LET["I"]
e = L.detail_root(I_, 0.0, 0.50, "Alim")
bm = bmesh.new()
S.bm_cyl(bm, (0, 0.002, 0), 0.092, 0.010, axis="y", verts=48, mat=0)
S.bm_cyl(bm, (0, -0.007, 0), 0.074, 0.018, axis="y", verts=48, mat=1)
o = S.mesh_obj("BoutonAlim", bm, [M_SLOT, S.plastic("BoutonAlimM", "#E7E0CB", rough=0.38, yellow=0.2, grime=0.3, scratch=0.1)])
S.rounded(o, 0.006, 2, 40)
o.parent = e
ring = [(0.038 * math.cos(math.radians(a)), -0.0172, 0.038 * math.sin(math.radians(a))) for a in range(-50, 231, 10)]
S.poly_curve("PictoAlim", ring, 0.0075, S.M("ink"), parent=e)
S.poly_curve("PictoAlimBarre", [(0, -0.0172, 0.010), (0, -0.0172, 0.052)], 0.0075, S.M("ink"), parent=e)
for k, (zz, col) in enumerate(((0.29, "#62FF4E"), (0.21, "#FFA21A"))):
    e2 = L.detail_root(I_, 0.0, zz, "VoyantI%d" % k)
    rr_obj(e2, "VoyantI%dJoint" % k, (0, 0.0, 0), 0.07, 0.034, 0.012, 0.006, M_SLOT)
    rr_obj(e2, "VoyantI%dLampe" % k, (0, -0.004, 0), 0.054, 0.02, 0.008, 0.006, S.emit("VoyantI%dM" % k, col, 13.0))
pi_ = S.postit("NE PAS\nÉTEINDRE", size=float(A("pis", "0.30")), curl=0.35, tsize=0.052, name="PostItI", lines_gap=1.2)
pi_.parent = I_
pi_.matrix_parent_inverse.identity()
pi_.location = (0.03, 0.93, L.front_z(I_) + 0.012)
pi_.rotation_euler = (-math.pi / 2 + 0.08, 0, math.radians(-6))

# T : afficheur de frequence rouge dans la barre, comme sur les baies
T = LET["T"]
x0, x1, y0, y1 = bbox_local(T)
e = L.detail_root(T, 0.0, 0.86, "AfficheurT")
bm = bmesh.new()
L.rrect_bm(bm, (0, 0.0, 0), 0.36, 0.17, 0.03, 0.008, mat=0)
S.bm_seven_seg(bm, "66", (0.0, -0.0055, 0.0), 0.11, 1, 2, depth=0.004, slant=0.1)
o = S.mesh_obj("Afficheur", bm, [S.flat("FondAfficheur", "#1E1714", 0.22, coat=0.9), S.emit("SegT", "#FF2A1A", 14.0), S.flat("SegTEteint", "#3A1210", 0.3)], recalc=False)
o.parent = e

# ------------------------------------------------------------------ le Q : coup de clavier, fele et sorti de la ligne
Q = LET["Q"]
Q.location += Vector((-0.10, -0.15, -0.06))
L.stand(Q, tuple(Q.location), (0.0, 5.0, float(A("qroll", "12"))))
bpy.context.view_layer.update()
x0, x1, y0, y1 = bbox_local(Q)
IMP = (x0 + 0.05, 0.45 * CAP)          # point d'impact, repere de la lettre (bord gauche du Q)
rr = random.Random(int(A("qseed", "4")))
seeds = []
for k in range(int(A("nseed", "13"))):
    if k < 6:
        a = rr.uniform(-1.2, 1.2) + (0.0 if k % 2 else 0.2)
        d = 0.06 + 0.20 * rr.random()
        seeds.append((IMP[0] + d * math.cos(a), IMP[1] + d * math.sin(a)))
    else:
        a = rr.uniform(-1.6, 1.6)
        d = 0.35 + 0.45 * rr.random()
        seeds.append((IMP[0] + d * math.cos(a), IMP[1] + d * math.sin(a)))
QW = Q.matrix_world.copy()
chunks = L.fracture(Q, seeds, M_CUT, shrink=float(A("shrink", "0.982")), name="EclatQ")
R3 = QW.to_3x3()
IMPW = QW @ Vector((IMP[0], IMP[1], 0.0))
for o, c in chunks:
    dv = Vector((c.x - IMP[0], c.y - IMP[1], 0.0))
    dist = dv.length
    if dist < 1e-6:
        dv = Vector((-1, 0, 0))
    away = (dv.normalized() + Vector((0, 0, 0.8))).normalized()
    if dist < float(A("fly_r", "0.2")):
        push = 0.18 + 0.25 * rr.random()
        o.matrix_world = Matrix.Translation(R3 @ (away * push * float(A("blast", "1.0")))) @ o.matrix_world
        ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
        cw = o.matrix_world @ c
        o.matrix_world = Matrix.Translation(cw) @ Matrix.Rotation(rr.uniform(0.4, 1.1), 4, ax) @ Matrix.Translation(-cw) @ o.matrix_world
    else:
        o.matrix_world = Matrix.Translation(R3 @ (away * 0.012)) @ o.matrix_world

# ------------------------------------------------------------------ camera
TARGET = Vector((0.0, 0.0, -0.55))
CAMP = Vector((float(A("cx", "2.6")), float(A("cy", "-17.0")), float(A("cz", "3.6"))))
cam = S.Cam(tuple(CAMP), tuple(TARGET), lens=60.0)
cam.ob.data.clip_start = 2.0
C = cam.C

# ------------------------------------------------------------------ la gerbe : touches, eclats, puces, etincelles
P = IMPW + (C - IMPW).normalized() * 0.05
axis = Vector((-0.85, -0.45, 0.25)).normalized()
FLY = [("Échap", "r", 1.0, (-1.05, -0.5, -0.15), 15.0, 1),
       ("F4", "m", 1.0, (-0.55, -0.7, -0.62), 14.0, 2),
       ("Alt", "m", 1.25, (-1.25, -0.3, -0.85), 14.0, 3)]
for lab, kind, wu, off, s_, sd in FLY:
    L.keycap_fly(lab, P + Vector(off), C, scale=s_, kind=kind, wu=wu, seed=sd)

LP = S.loot_protos()
for k_ in ("dip", "verre"):
    kit.hide(LP[k_])


def burst(n, seed, dmin, dmax, scale, spread=1.0):
    r_ = random.Random(seed)
    pts, rots, scl = [], [], []
    for i in range(n):
        d = S.in_cone(axis, math.radians(100 * spread) / 2, r_)
        dist = dmin + (dmax - dmin) * r_.random() ** 1.3
        p = P + d * dist - Vector((0, 0, 0.15 * dist * dist))
        pts.append(tuple(p))
        rots.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
        s2 = r_.uniform(*scale)
        scl.append((s2, s2, s2))
    return pts, rots, scl


kit.scatter(LP["plastique"], *burst(22, 11, 0.12, 0.95, (3.5, 7.0)), name="EclatsPlastique")
kit.scatter(LP["puce"], *burst(10, 12, 0.2, 1.0, (2.6, 3.6)), name="Puces")
kit.scatter(LP["paillette"], *burst(50, 13, 0.1, 1.1, (3.5, 6.5)), name="Paillettes")
kit.scatter(LP["broche"], *burst(26, 14, 0.1, 0.9, (3.0, 5.0)), name="Broches")

# etincelles : construites a l'echelle reelle autour de l'origine puis agrandies
before = set(bpy.data.objects.keys())
S.sparks((0, 0, 0), axis, n=int(A("nspk", "200")), cone=80.0, reach=0.5, seed=5, gravity=0.2, e=float(A("spk_e", "25")))
new = [bpy.data.objects[k] for k in set(bpy.data.objects.keys()) - before]
sp_root = S.empty("EtincellesRacine")
for o in new:
    if o.parent is None:
        o.parent = sp_root
sp_root.location = P
sp_root.scale = (2.5, 2.5, 2.5)
flash = kit.sphere(loc=P, r=0.045, material=S.emit("Eclair", "#FFE9B8", 40.0), segments=16, name="Eclair")
pl = kit.point(P + Vector((-0.5, -0.4, 0.1)), energy=float(A("imp_e", "45")), color=S.lin("#FFB347"), radius=0.1)
pl.data.use_custom_distance = True
pl.data.cutoff_distance = 2.5

# « -2 QI » qui jaillit du coup
PQ = Vector((X2 + w2 + float(A("pqx", "0.42")), -0.30, Z2 + float(A("pqz", "0.30"))))
pq = L.pill(A("moins", "−") + "2 QI", tuple(PQ), cap=0.19, fill="red", ink="cloth", depth=0.07,
            rot=(math.radians(-4), 0, math.radians(float(A("pqr", "9")))), name="MoinsDeuxQI")

# ------------------------------------------------------------------ lumiere et rendu
L.studio(center=(0, 0, -0.5), span=5.5, key=float(A("key", "1.0")), fill=float(A("fill", "1.0")), rim=float(A("rim", "1.0")), top=float(A("top", "1.0")))
L.frame(cam.ob, width=int(A("w", "2800")), margin=0.03)
L.finish(glow=float(A("glow", "0.8")), glow_r=0.010)
