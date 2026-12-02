# FORCE QUIT - direction B « Beige 1998 » - 07 : les six paliers d'outils
# La vitrine du revendeur : six piles de PC de bureau beiges, de 1 a 6 boitiers (un palier = une marche), et sur
# chacune son outil : clavier sur chevalet, extincteur CO2, hache plantee dans le boitier, masse posee sur sa tete
# (le plastique a cede), robot reparateur retourne couvert de post-its, grenades IEM en pyramide dans une boite a
# pizza. Reglettes blanches a lettres rouges et touche du raccourci. Au mur : panneau perfore, frise a carreaux,
# enseigne « PRIX CASSÉS » dont le S est tombe, et RITA qui regarde depuis son petit ecran.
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
sc = S.setup(samples=int(A("samples", "64")))
S.world_office("#B4AD9B", float(A("amb", "0.08")))

XS = [-1.5 + 0.6 * i for i in range(6)]
WALL_Y = 0.5

# ------------------------------------------------------------------ decor : sol, mur perfore, frise, enseigne
fl = kit.plane(loc=(0, -1.5, 0), size=12.0, material=S.M("carpet"), name="Moquette")
bm = bmesh.new()
S.bm_box(bm, (0, WALL_Y + 0.02, 1.6), (8.0, 0.04, 3.2), 0)
S.mesh_obj("MurPerfore", bm, [S.pegboard(hexc=A("wall", "#5E6E7D"))])
bm = bmesh.new()
S.bm_box(bm, (0, WALL_Y - 0.01, 0.06), (8.0, 0.03, 0.12), 0)
S.bm_box(bm, (0, WALL_Y - 0.008, 1.585), (8.0, 0.02, 0.1), 1)
S.bm_box(bm, (0, WALL_Y - 0.012, 1.525), (8.0, 0.024, 0.02), 2)
S.bm_box(bm, (0, WALL_Y - 0.012, 1.645), (8.0, 0.024, 0.02), 2)
S.mesh_obj("Frise", bm, [S.M("beige_shade"), S.gingham("DamierMur", 0.05, "damier", axes="xz"), S.M("beige_light")])

# enseigne : panneau creme, lettres rouges en relief, le S de CASSÉS tombe de travers
SG = Vector((float(A("sign_x", "-0.4")), WALL_Y - 0.06, float(A("sign_z", "1.9"))))
red3d = S.plastic("LettreRouge", "red", rough=0.35, yellow=0.0, grime=0.2, scratch=0.2, coat=0.5)
tA = S.text_obj("PRIX CASSÉS", 0.23, red3d, font=S.FREDOKA, align="LEFT", alignv="CENTER", extrude=0.014, name="EnseigneMesure",
                loc=(0, 0, 0), rot=(math.pi / 2, 0, 0))
t1 = S.text_obj("PRIX CASSÉ", 0.23, red3d, font=S.FREDOKA, align="LEFT", alignv="CENTER", extrude=0.014, name="Enseigne",
                loc=(0, 0, 0), rot=(math.pi / 2, 0, 0))
bpy.context.view_layer.update()
wA, w1 = tA.dimensions.x, t1.dimensions.x
bpy.data.objects.remove(tA)
tw = wA
X0 = SG.x - wA / 2
t1.location = (X0, SG.y - 0.03, SG.z)
# le S de CASSÉS s'est decroche : il pend de travers, retenu par une seule vis
SX_ = X0 + w1 + (wA - w1) * 0.55
t2 = S.text_obj("S", 0.23, red3d, font=S.FREDOKA, align="CENTER", alignv="CENTER", extrude=0.014, name="EnseigneS",
                loc=(SX_ + float(A("s_dx", "0.01")), SG.y - 0.034, SG.z - float(A("s_dz", "0.035"))), rot=(math.pi / 2, math.radians(float(A("s_rot", "-24"))), 0))
kit.sphere(loc=(SX_ - 0.02, SG.y - 0.05, SG.z + 0.06), r=0.008, material=S.M("metal"), segments=12, name="Vis")
bw = tw + 0.5
bm = bmesh.new()
S.bm_box(bm, (SG.x, SG.y, SG.z), (bw, 0.03, 0.36), 0)
S.bm_box(bm, (SG.x, SG.y - 0.017, SG.z - 0.155), (bw - 0.04, 0.004, 0.035), 1)
brd = S.mesh_obj("EnseignePanneau", bm, [S.flat("CaissonLumineux", "#F4EBD8", 0.5, emission="#FFF0D2", strength=float(A("sign_glow", "1.6"))),
                                           S.gingham("DamierEnseigne", 0.0175, "damier", axes="xz")])
S.rounded(brd, 0.02, 3, 40)
for sx in (-1, 1):
    S.poly_curve("Chainette", [(SG.x + sx * (bw / 2 - 0.12), SG.y, SG.z + 0.18), (SG.x + sx * (bw / 2 - 0.2), SG.y + 0.02, 3.2)], 0.004, S.M("metal"))

# RITA surveille la boutique depuis un petit ecran sur console murale
rita, ri = S.crt("EcranRITA", sw=0.26, screen=S.rita_screen("hd", name="EcranRITAVitrine", lines=120, strength=2.2), body="beige")
RX, RZ = float(A("rita_x", "-1.72")), float(A("rita_z", "1.12"))
rita.location = (RX, WALL_Y - 0.3, RZ + 0.0125)
rita.rotation_euler = (math.radians(4), 0, math.radians(float(A("rita_yaw", "16"))))
bm = bmesh.new()
S.bm_box(bm, (RX, WALL_Y - 0.18, RZ), (0.36, 0.36, 0.025), 0)
S.bm_box(bm, (RX, WALL_Y - 0.02, RZ - 0.06), (0.05, 0.04, 0.14), 0)
S.mesh_obj("ConsoleMurale", bm, [S.M("beige_shade")])

# a gauche : claviers et cordons de rechange accroches au panneau
for i, (x, z) in enumerate(((-2.2, 1.0), (1.95, 1.62))):
    pts = [(x + 0.11 * math.cos(2 * math.pi * k / 24), WALL_Y - 0.05, z - 0.13 - 0.11 * math.sin(2 * math.pi * k / 24)) for k in range(25)]
    S.spiral_cord(pts, coil_r=0.013, wire_r=0.0036, pitch=0.011, mat=S.M("cable") if i == 0 else S.M("cable_dark"), name="CordonRechange%d" % i)

# ------------------------------------------------------------------ les six piles (palier = nombre de boitiers)
TOPS = []
for i, x in enumerate(XS):
    pile, zt = S.case_stack("Pile%d" % (i + 1), n=i + 1, seed=11 + i)
    pile.location = (x, 0.0, 0.0)
    TOPS.append(zt)
LABELS = ["CLAVIER", "EXTINCTEUR", "HACHE", "MASSE", "ROBOT", "IEM"]
for i, x in enumerate(XS):
    S.shelf_tag("Reglette%d" % (i + 1), LABELS[i], i + 1, w=0.5, loc=(x, -0.232, TOPS[i] - float(A("tag_dz", "0.04"))),
                tilt=float(A("tag_tilt", "-12")), size=float(A("tag_size", "0.064")) * (0.86 if i == 1 else 1.0))


def cracks(c, n, seed, L=(0.05, 0.14), name="Fissures"):
    """Fissures sombres en etoile sur le dessus d'un boitier, plus quelques eclats de plastique beige."""
    rr = random.Random(seed)
    bm = bmesh.new()
    for k in range(n):
        a = 2 * math.pi * k / n + rr.uniform(-0.3, 0.3)
        p = Vector(c)
        seg = rr.randint(2, 4)
        for s in range(seg):
            ln = rr.uniform(*L) / seg
            a += rr.uniform(-0.5, 0.5)
            q = p + Vector((math.cos(a), math.sin(a), 0)) * ln
            mid = (p + q) / 2
            vs = S.bm_box(bm, (mid.x, mid.y, c[2] + 0.0006), (ln, 0.0032 * (1 - s / (seg + 1)), 0.0012), 0)
            bmesh.ops.rotate(bm, verts=vs, cent=mid, matrix=Matrix.Rotation(a, 3, "Z"))
            p = q
    for k in range(10):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(0.05, 0.2)
        sz = rr.uniform(0.008, 0.02)
        vs = S.bm_box(bm, (c[0] + d * math.cos(a), c[1] + d * math.sin(a), c[2] + 0.002), (sz, sz * rr.uniform(0.5, 1), 0.003), 1)
        bmesh.ops.rotate(bm, verts=vs, cent=(c[0] + d * math.cos(a), c[1] + d * math.sin(a), c[2]), matrix=Matrix.Rotation(rr.uniform(0, 3), 3, "Z"))
    return S.mesh_obj(name, bm, [S.flat("Fissure", "#1B1A18", 0.8), S.M("beige_light")])


# ------------------------------------------------------------------ 1 : clavier de bureau sur chevalet
x0, z1 = XS[0], TOPS[0]
th = math.radians(float(A("kb_tilt", "68")))
LIFT = float(A("kb_lift", "0.03"))
kb = S.keyboard("ClavierVitrine", legends=True, missing=("A", "Z", "Échap", "Q"))
kb.location = (x0, -0.07 + S.KB_D / 2 * math.cos(th), z1 + LIFT + S.KB_D / 2 * math.sin(th))
kb.rotation_euler = (th, 0, 0)
bm = bmesh.new()
S.bm_box(bm, (x0, -0.065, z1 + LIFT / 2), (0.47, 0.045, LIFT), 0)
vs = S.bm_box(bm, (x0, 0.03, z1 + 0.1), (0.36, 0.012, 0.24), 0)
bmesh.ops.rotate(bm, verts=vs, cent=(x0, 0.03, z1), matrix=Matrix.Rotation(-math.radians(18), 3, "X"))
chev = S.mesh_obj("Chevalet", bm, [S.flat("ChevaletNoir", "#34322F", 0.45, metal=0.3)])
S.rounded(chev, 0.004, 2, 40)
for lab, kind, p, rz in (("A", "a", (x0 - 0.16, -0.14, z1), 20), ("Échap", "r", (x0 + 0.15, -0.16, z1), -30)):
    k = S.keycap(lab, kind=kind, name="ToucheTombee" + lab, big=1.2)
    k.location = p
    k.rotation_euler = (0, 0, math.radians(rz))
    k.scale = (1.6, 1.6, 1.6)
bpy.context.view_layer.update()
cs = kb.matrix_world @ Vector((-0.19, S.KB_D / 2 - 0.01, 0.03))
S.spiral_cord([tuple(cs), (x0 - 0.3, -0.0, z1 + 0.16), (x0 - 0.3, -0.16, z1 - 0.02), (x0 - 0.3, -0.24, 0.06), (x0 - 0.2, -0.38, 0.014),
               (x0 + 0.02, -0.46, 0.014), (x0 + 0.2, -0.4, 0.014)], coil_r=0.013, wire_r=0.0036, pitch=0.011, mat=S.M("cable"),
              name="CordonClavier", straight_ends=(0.03, 0.03))
S.postit("OFFERT", size=0.085, loc=tuple(kb.matrix_world @ Vector((0.13, S.KB_D / 2 - 0.012, 0.047))), rot=(th - math.pi / 2, math.radians(-6), 0),
         tsize=0.022, name="PostItOffert", curl=0.1)

# ------------------------------------------------------------------ 2 : extincteur
ext = S.extinguisher("Extincteur")
ext.location = (XS[1] + 0.02, -0.03, TOPS[1])
ext.rotation_euler = (0, 0, math.radians(float(A("ext_rz", "24"))))

# ------------------------------------------------------------------ 3 : hache plantee dans le boitier
x2, z3 = XS[2], TOPS[2]
hdir = Vector((float(A("axe_hx", "0.46")), -0.3, 0.83)).normalized()
bdir = (Vector((0, 0, -1)) - hdir * Vector((0, 0, -1)).dot(hdir)).normalized()
Zl = -hdir
Xl = bdir
Yl = Zl.cross(Xl)
R3 = Matrix((Xl, Yl, Zl)).transposed().to_4x4()
edge_pt = Vector((x2 - 0.05, -0.03, z3 - 0.04))
axe = S.fire_axe("Hache", handle_len=0.8)
axe.matrix_world = Matrix.Translation(edge_pt - bdir * 0.15) @ R3
cracks((x2 - 0.05, -0.03, z3), 9, 3, name="FissuresHache")

# ------------------------------------------------------------------ 4 : masse posee sur sa tete
x3, z4 = XS[3], TOPS[3]
ms = S.sledgehammer("Masse", handle_len=0.8)
ms.location = (x3, -0.03, z4 + 0.045 - 0.012)
ms.rotation_euler = (math.pi, 0, math.radians(float(A("masse_rz", "-18"))))
MK = float(A("masse_k", "1.18"))
ms.scale = (MK, MK, MK)
ms.location = (x3, -0.03, z4 + (0.045 * 1.3 - 0.006) * MK)
cracks((x3, -0.03, z4), 12, 7, L=(0.08, 0.2), name="FissuresMasse")

# ------------------------------------------------------------------ 5 : robot reparateur retourne
rb = S.repair_robot("RobotRetourne", notes=("À MOI",))
rb.location = (XS[4], -0.01, TOPS[4])
rb.rotation_euler = (0, 0, math.radians(float(A("robot_rz", "-12"))))
RK = float(A("robot_k", "1.22"))
rb.scale = (RK, RK, RK)

# ------------------------------------------------------------------ 6 : grenades IEM en pyramide dans une boite a pizza
x5, z6 = XS[5], TOPS[5]
pz = S.pizza_box("BoiteIEM", s=0.44, open_deg=float(A("lid", "104")), with_pizza=False)
pz.location = (x5, -0.01, z6)
GR = float(A("emp_r", "0.08"))
gproto = S.emp_grenade("GrenadeIEM", r=GR, glow=A("emp_col", "#46B8FF"), glow_k=float(A("emp_k", "7")))
S.hide(gproto)
dd = 2 * GR * 1.04
gp = [(-dd / 2, -dd * math.sqrt(3) / 6, GR * 1.14), (dd / 2, -dd * math.sqrt(3) / 6, GR * 1.14), (0.0, dd * math.sqrt(3) / 3, GR * 1.14),
      (0.0, 0.0, GR * 1.14 + dd * 1.14 * math.sqrt(2 / 3))]
rr = random.Random(5)
for i, (gx, gy, gz) in enumerate(gp):
    g = S.copy_obj(gproto, loc=(x5 + gx, -0.03 + gy, z6 + 0.006 + gz), rot=(rr.uniform(-0.12, 0.12), rr.uniform(-0.15, 0.15), math.radians(rr.uniform(-60, 20))), name="Grenade%d" % i)
bl = kit.point((x5, -0.05, z6 + 0.2), energy=float(A("emp_light", "3")), color=S.lin("#46B8FF"), radius=0.06)
bl.data.use_shadow = False

# ------------------------------------------------------------------ camera
cam = S.Cam((float(A("cx", "0.0")), float(A("cy", "-4.0")), float(A("cz", "1.05"))), (0.0, 0.0, float(A("tz", "0.92"))), lens=float(A("lens", "35")))
for i, x in enumerate(XS):
    print("SCREEN pile", i + 1, cam.scr((x, -0.23, TOPS[i])), "top", round(TOPS[i], 3))
print("SCREEN sign", cam.scr(tuple(SG)), "rita", cam.scr((RX, WALL_Y - 0.3, RZ + 0.2)))

# ------------------------------------------------------------------ lumiere
TOOLZ = [0.12, 0.3, 0.3, 0.45, 0.3, 0.16]


def spot(loc, target, energy, size_deg=30.0, blend=0.45, color="#FFE7C4", radius=0.12, name="Spot"):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.color = S.lin(color)
    ld.shadow_soft_size = radius
    ld.volume_factor = 0.0
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    kit.look_at(ob, target)
    ld.volume_factor = float(A("spot_vol", "1.0"))
    return ob


for i, x in enumerate(XS):
    zc = TOPS[i] + TOOLZ[i]
    spot((x + 0.1, -1.5, zc + 2.1), (x, 0.0, zc - 0.08), float(A("spot_e", "1000")), float(A("spot_deg", "21")), radius=0.25, name="Spot%d" % (i + 1))
rim = kit.area((0.0, WALL_Y - 0.14, 2.3), (0.0, -0.5, 0.5), size=1.0, energy=float(A("rim_e", "110")), color=S.lin("#DCE8FF"))
rim.data.shape = "RECTANGLE"
rim.data.size = 4.4
rim.data.size_y = 0.2
rim.data.volume_factor = 0.0
fill = kit.area((0.0, -4.6, 1.6), (0.0, WALL_Y, 0.9), size=4.0, energy=float(A("fill_e", "90")), color=S.lin("#F4F7E8"))
fill.data.volume_factor = 0.0
# rampe lumineuse cachee derriere les piles : le mur s'eclaire par le bas, les outils se detachent en silhouette
wash = kit.area((0.0, WALL_Y - 0.12, 0.04), (0.0, WALL_Y - 0.06, 2.0), size=1.0, energy=float(A("wash_e", "160")), color=S.lin(A("wash_col", "#BFD9FF")))
wash.data.shape = "RECTANGLE"
wash.data.size = 5.5
wash.data.size_y = 0.08
wash.data.volume_factor = 0.0
ritl = kit.point((RX + 0.12, WALL_Y - 0.55, RZ + 0.2), energy=float(A("rita_light", "3")), color=S.lin("#7CFF6B"), radius=0.1)
ritl.data.use_shadow = False
eye = kit.point((XS[4] - 0.03, -0.22, TOPS[4] + 0.5), energy=float(A("eye_light", "1.0")), color=S.lin("#FFB23A"), radius=0.02)
eye.data.use_shadow = False
if float(A("haze", "0.025")) > 0:
    S.haze(float(A("haze", "0.025")), center=(0.0, -0.6, 1.3), size=(7.0, 3.0, 2.8), top=(0.0, 2.6, 0.5), anis=0.45)
S.post(bloom=0.55, threshold=0.9, vignette=0.24)
S.finish()
