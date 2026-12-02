# FORCE QUIT - direction B « Beige 1998 » - 02 : le coup
# Vue a la premiere personne : le clavier AZERTY beige frappe la porte vitree d'une baie. La vitre s'etoile,
# les touches s'envolent (Echap, Suppr, F4...), etincelles, puces dorees en ceramique, eclats de plastique.
# Critique du 2 dec. : impact moins surexpose (halo, eclair, lumiere, etincelles et bloom baisses), gerbe orientee vers
# le haut et le fond de l'allee pour degager le clavier, profondeur de champ reduite (touches nettes), legendes plus grosses.
import os
import sys
import math
import random
sys.path.insert(0, os.path.join(os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"), "moodboard", "B_beige-1998"))
import style as S
import kit
import bpy
import bmesh
from mathutils import Vector, Matrix

A = S.A
sc = S.setup(samples=int(A("samples", "48")))
S.world_office("#B4AD9B", float(A("amb", "0.16")))
sc.eevee.volumetric_end = 120.0

# ------------------------------------------------------------------ hall (allee normale de 2,6 m)
AISLE = 1.3
Y0 = -5.89
YH = Y0 + 0.45 + 7 * 0.92          # baie frappee (rangee de gauche, face vers +X)
XH = -(AISLE + S.BAIE_D / 2)
S.floor_carpet(-10, 140, 80)
scr_face = S.rita_screen("hd", name="EcranBaieRITA", lines=90, strength=1.4, white_core=0.15)
scr_term = S.rita_screen("terminal", name="EcranBaieTexte", lines=90, strength=1.4, white_core=0.1)
H = S.hall(aisle_half=AISLE, y0=Y0, y1=110.0, rows=2, near=16.0, screens=(scr_face, scr_term), seed=5, roof_z=12.0, strip_z=4.3,
           skip=lambda x, y: abs(x - XH) < 0.01 and abs(y - YH) < 0.05)

# baie frappee : sans vitre (remplacee par la fracture), ecran du dessus qui grimace en pixels
hero = S.baie("BaieFrappee", seed=8, top="crt", screen=S.rita_screen("pixels", name="EcranPixels", lines=90, strength=1.8), seg="Err"[:2] if False else "88", glass_on=False)
hero.location = (XH, YH, 0.0)
hero.rotation_euler = (0, 0, math.pi / 2)

# ecran geant au bout de l'allee
root, info = S.crt("EcranGeant", sw=9.0, screen=S.rita_screen("hd", name="EcranGeantRITA", lines=120, strength=4.0, white_core=0.25),
                   stand=False, depth_k=0.7)
root.location = (1.0, 58.0, 4.6)
root.rotation_euler = (math.radians(6), 0, math.radians(14))
GL = kit.area((1.0, 52.0, 8.0), (0.0, 0.0, 1.0), size=8.0, energy=2500.0, color=S.lin("#8CFF7A"))
GL.data.use_shadow = False
GL.data.volume_factor = 0.5
GL.data.use_custom_distance = True
GL.data.cutoff_distance = 40.0

# ------------------------------------------------------------------ camera
# visee : l'impact tombe en (PSX, PSY) a l'ecran
CAMP = Vector((float(A("cx", "-0.62")), YH - float(A("cback", "0.84")), 1.62))
PZ = float(A("pz", "1.36"))
P0 = Vector((XH + S.BAIE_D / 2 + 0.006, YH - 0.07, PZ))
LENS = float(A("lens", "22"))
d0 = P0 - CAMP
yaw_p = math.atan2(d0.x, d0.y)
tanh_ = 18.0 / LENS
tanv_ = tanh_ * 1080.0 / 1920.0
yaw_c = yaw_p - math.atan((2 * float(A("psx", "0.36")) - 1) * tanh_)
pitch_p = math.atan2(d0.z, math.hypot(d0.x, d0.y))
pitch_c = pitch_p - math.atan((2 * float(A("psy", "0.47")) - 1) * tanv_)
tgt = CAMP + Vector((math.sin(yaw_c) * math.cos(pitch_c), math.cos(yaw_c) * math.cos(pitch_c), math.sin(pitch_c))) * 3.0
cam = S.Cam(tuple(CAMP), tuple(tgt), lens=LENS, roll=float(A("roll", "4")))
C = cam.C

# ------------------------------------------------------------------ l'impact
GX = XH + S.BAIE_D / 2 + 0.006
C0 = Vector((GX, YH, (S.BAIE_Z0 + S.BAIE_Z1) / 2))
U, V, N = Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))
HWG, HHG = 0.35, 0.57
P = Vector((GX, YH - 0.07, PZ))
S.glass_fracture(C0, U, V, N, HWG, HHG, P, seed=7, throw=1.2)
print("SCREEN impact", cam.scr(P))

# ------------------------------------------------------------------ le clavier en main
HOLD = cam.at(float(A("hx", "0.84")), float(A("hy", "0.12")), float(A("hd", "0.6")))
xdir = (HOLD - P).normalized()
zhint = (C - (P + HOLD) / 2).normalized() + Vector((0, 0, float(A("kbt", "0.25"))))
KB = S.keyboard("ClavierJoueur", missing=("Échap", "Suppr", "F4", "Ctrl", "Alt", "A", "Z", "E", "←"), legends=True)
KBM = S.frame_matrix(P + xdir * (S.KB_L / 2 - 0.018), xdir, zhint) @ Matrix.Rotation(math.radians(float(A("kbroll", "-8"))), 4, "X")
KB.matrix_world = KBM
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
KBI = KBW.inverted()
print("SCREEN kb end", cam.scr(KBW @ Vector((S.KB_L / 2, 0, 0))), "kb tip", cam.scr(KBW @ Vector((-S.KB_L / 2, 0, 0))))

EXIT = cam.at(float(A("ex", "1.03")), float(A("ey", "-0.08")), 0.6)
hx = 0.036
wl0 = Vector((S.KB_L / 2 - hx, S.KB_D / 2 + 0.054, -0.026))
D_LOCAL = ((KBI @ EXIT) - wl0).normalized()
GLOVE = S.glove_mat()
hand, WL = S.glove_hand(KB, D_LOCAL, S.KB_L / 2, S.KB_D / 2, mat=GLOVE, hx=hx)
S.work_sleeve(KBW @ WL, EXIT, glove=GLOVE, sleeve_hex=A("sleeve", "#274175"))

# post-it sur la coque, cote main
PI_S = float(A("pis", "0.105"))
pi_ = S.postit("Éteindre RITA.\nIl n'y a pas\nd'interrupteur.", size=PI_S, curl=0.12, tsize=PI_S * 0.122, name="PostItClavier", lines_gap=1.25)
pi_.parent = KB
pi_.matrix_parent_inverse.identity()
kx_cam = KBI.to_3x3() @ cam.X
rz = math.atan2(kx_cam.y, kx_cam.x) + math.radians(float(A("pirot", "-6")))
up_l = Vector((-math.sin(rz), math.cos(rz), 0.0))
pc_l = Vector((float(A("pix", "0.03")), float(A("piy", "-0.005")), 0.0556))
pi_.location = pc_l + up_l * PI_S / 2
pi_.rotation_euler = (math.radians(-90), 0, rz)

# cordon spirale qui fouette, fiche DIN au bout
start = KBW @ Vector((S.KB_L / 2 - 0.12, S.KB_D / 2 + 0.004, 0.02))
c1 = cam.at(0.95, 0.34, 0.5)
c2 = cam.at(0.99, 0.55, 0.62)
c3 = cam.at(0.93, 0.7, 0.72)
cord = S.spiral_cord([tuple(start), tuple(start + (KBW.to_3x3() @ Vector((0, 1, 0))) * 0.04), tuple(c1), tuple(c2), tuple(c3)],
                     coil_r=0.0085, wire_r=0.0024, pitch=0.0068, mat=S.M("cable"), name="CordonClavier", straight_ends=(0.04, 0.03))
dd = (c3 - c2).normalized()
q = dd.to_track_quat("Z", "Y").to_euler()
plug = kit.cylinder(loc=c3 + dd * 0.02, r=0.0075, depth=0.035, rot=(q.x, q.y, q.z), material=S.flat("FicheNoire", "#2A2826", 0.5), verts=20, name="FicheDIN")
tip = kit.cylinder(loc=c3 + dd * 0.045, r=0.0062, depth=0.016, rot=(q.x, q.y, q.z), material=S.M("metal"), verts=20, name="FicheMetal")

# ------------------------------------------------------------------ touches qui s'envolent
FLY = [
    # (legende, largeur, type, x ecran, y ecran, profondeur, echelle)
    ("Échap", 1.0, "r", 0.50, 0.72, 0.34, 2.2),
    ("Suppr", 1.0, "m", 0.68, 0.62, 0.40, 2.1),
    ("F4", 1.0, "m", 0.37, 0.88, 0.42, 2.0),
    ("R", 1.0, "a", 0.60, 0.87, 0.38, 2.1),
    ("Z", 1.0, "a", 0.80, 0.77, 0.48, 2.0),
    ("Ctrl", 1.25, "m", 0.21, 0.82, 0.5, 1.9),
    ("Alt", 1.25, "m", 0.90, 0.55, 0.55, 1.9),
    ("E", 1.0, "a", 0.77, 0.94, 0.6, 1.8),
]
rr = random.Random(20)
for i, (lab, wu, kind, sx, sy, dep, s) in enumerate(FLY):
    pos = cam.at(sx, sy, dep)
    k = S.keycap(lab, wu=wu, kind=kind, name="Vol_" + lab, big=float(A("leg_big", "1.15")) if len(lab) > 1 else 1.0)
    toward = (C - pos).normalized()
    ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
    ztilt = Matrix.Rotation(rr.uniform(0.2, 0.6), 3, ax) @ toward
    xh = Matrix.Rotation(rr.uniform(-0.5, 0.5), 3, toward) @ cam.X
    k.matrix_world = S.frame_matrix(pos, xh, ztilt) @ Matrix.Scale(s, 4)
# lumiere d'appoint : eclaire les touches en l'air
fill = kit.point(cam.at(0.6, 0.8, 0.08), energy=float(A("fill_e", "0.9")), color=S.lin("#FFF4E0"), radius=0.2)
fill.data.use_shadow = False
fill.data.specular_factor = 0.4
kl = kit.area(cam.at(0.62, 0.95, 0.25), KBW @ Vector((0.1, 0, 0.02)), size=0.6, energy=float(A("kb_e", "6")), color=S.lin("#FFF4E0"))

# ------------------------------------------------------------------ etincelles, puces, eclats
axis = (N * float(A("ax_n", "0.8")) + Vector((0, float(A("ax_y", "0.6")), float(A("ax_z", "0.7")))) + (C - P).normalized() * float(A("ax_c", "0.0"))).normalized()
S.sparks(P + N * 0.01, axis, n=int(A("nspk", "125")), cone=55.0, reach=float(A("reach", "0.6")), seed=3, e=float(A("spk_e", "45")))
flash = kit.sphere(loc=P + N * 0.012, r=0.014, material=S.emit("Eclair", "#FFE9B8", float(A("flash_e", "60"))), segments=16, name="Eclair")
S.glow_sprite(P + N * 0.02, float(A("halo_r", "0.14")), "#FFB347", float(A("halo_e", "2.6")), C, xaxis=cam.X, name="HaloImpact")
pl = kit.point(P + N * 0.12, energy=float(A("imp_e", "30")), color=S.lin("#FFB347"), radius=0.03)
pl.data.specular_factor = 0.2
pl.data.use_custom_distance = True
pl.data.cutoff_distance = 1.6

LP = S.loot_protos()


def cone_pts(n, seed, dmin=0.04, dmax=0.9, scale=(0.8, 1.5), spread=1.2):
    r_ = random.Random(seed)
    pts, rots, scl = [], [], []
    for i in range(n):
        d = S.in_cone(axis, math.radians(80 * spread) / 2, r_)
        dist = dmin + (dmax - dmin) * r_.random() ** 1.4
        p = P + d * dist - Vector((0, 0, 0.25 * dist * dist))
        if (p - C).dot(-cam.Z) < 0.15:
            continue
        pts.append(tuple(p))
        rots.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
        s_ = r_.uniform(*scale)
        scl.append((s_, s_, s_))
    return pts, rots, scl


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


# rien ne vole devant le post-it : son texte doit se lire en entier
bpy.context.view_layer.update()
PAP = [o for o in pi_.children if o.type == "MESH" and "Papier" in o.name][0]
PB = [cam.scr(PAP.matrix_world @ Vector(c)) for c in PAP.bound_box]
PBX = (min(p[0] for p in PB) - 0.012, max(p[0] for p in PB) + 0.012)
PBY = (min(p[1] for p in PB) - 0.012, max(p[1] for p in PB) + 0.012)
PBD = max(p[2] for p in PB) + 0.03


def clear_postit(pts, rots, scl):
    keep = []
    for i, p in enumerate(pts):
        x, y, d = cam.scr(p)
        if PBX[0] < x < PBX[1] and PBY[0] < y < PBY[1] and d < PBD:
            continue
        keep.append(i)
    print("POSTIT libere", len(pts) - len(keep), "debris")
    return [pts[i] for i in keep], [rots[i] for i in keep], [scl[i] for i in keep]


kit.scatter(LP["puce"], *clear_postit(*cone_pts(int(A("nchip", "38")), 1, scale=(1.0, 1.6))), name="PucesAir")
kit.scatter(LP["dip"], *clear_postit(*cone_pts(22, 2, scale=(1.0, 1.5))), name="DIPAir")
kit.scatter(LP["broche"], *clear_postit(*cone_pts(90, 3, scale=(1.0, 1.6))), name="BrochesAir")
kit.scatter(LP["paillette"], *clear_postit(*cone_pts(120, 4, scale=(1.0, 2.0))), name="PaillettesAir")
kit.scatter(LP["verre"], *clear_postit(*cone_pts(140, 5, dmin=0.05, dmax=0.7, scale=(0.8, 2.6))), name="VerreAir")
kit.scatter(LP["plastique"], *clear_postit(*cone_pts(26, 6, dmin=0.05, dmax=0.6, scale=(0.8, 1.6), spread=0.9)), name="PlastiqueAir")
FC = (XH + S.BAIE_D / 2 + 0.45, YH - 0.2)
kit.scatter(LP["verre"], *floor_pts(500, 7, FC, (0.4, 1.0), scale=(0.7, 2.4)), name="VerreSol")
kit.scatter(LP["puce"], *floor_pts(40, 8, FC, (0.45, 1.1)), name="PucesSol")
kit.scatter(LP["broche"], *floor_pts(90, 9, FC, (0.45, 1.1)), name="BrochesSol")
kit.scatter(LP["paillette"], *floor_pts(160, 10, FC, (0.45, 1.1)), name="PaillettesSol")
for i, (lab, dx, dy) in enumerate((("R", -0.2, -0.5), ("T", -0.5, 0.3), ("5", -0.1, 0.6), ("Y", -0.6, -0.2))):
    kk = S.keycap(lab, name="Sol_" + lab)
    kk.location = (FC[0] + dx, FC[1] + dy, 0.0)
    kk.rotation_euler = (0, 0, random.Random(i).uniform(0, 6.3))
    kk.scale = (1.0, 1.0, 1.0)
# disquettes en l'air : l'armoire a crache sa reserve
for i, (sx, sy, dep, col) in enumerate(((0.16, 0.55, 0.75, S.FLOPPY_COLS[1]), (0.33, 0.93, 0.9, S.FLOPPY_COLS[2]), (0.08, 0.80, 0.7, S.FLOPPY_COLS[3]))):
    fpos = cam.at(sx, sy, dep)
    fd = S.floppy("DisquetteVol%d" % i, color=col)
    rq = random.Random(30 + i)
    toward = (C - fpos).normalized()
    ax = Vector((rq.uniform(-1, 1), rq.uniform(-1, 1), rq.uniform(-1, 1))).normalized()
    fd.matrix_world = S.frame_matrix(fpos, Matrix.Rotation(rq.uniform(-0.8, 0.8), 3, toward) @ cam.X, Matrix.Rotation(rq.uniform(0.4, 0.9), 3, ax) @ toward) @ Matrix.Scale(1.3, 4)

# ------------------------------------------------------------------ lumiere generale
sun = kit.sun(rot=(math.radians(8), math.radians(-6), 0), energy=float(A("sun", "2.0")), color=S.lin("#FFF4DE"), angle=30)
for k in range(5):
    S.lamp_bar((0, YH - 1.0 + k * 5.0, 4.0), 2.0, float(A("aisle_e", "160")), "neon")
S.haze(float(A("haze", "0.004")), center=(0, 56, 6), size=(40, 104, 12), top=(2.5, 10.0, 0.5))
if A("dof", "1") == "1":
    cam.ob.data.dof.use_dof = True
    cam.ob.data.dof.focus_distance = (P - C).dot(-cam.Z)
    cam.ob.data.dof.aperture_fstop = float(A("fstop", "18.0"))
S.post(bloom=float(A("bloom_k", "0.45")), threshold=float(A("bloom_t", "0.95")), vignette=0.22, mist=dict(start=12.0, depth=90.0, color=S.lin("#DCD3BD"), amount=0.4))
S.finish()
