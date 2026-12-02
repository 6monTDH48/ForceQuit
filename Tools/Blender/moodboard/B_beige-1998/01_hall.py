# FORCE QUIT - direction B « Beige 1998 » - 01 : le plan d'ouverture
# Critique du 2 dec. : camera avancee au seuil (20 mm), vantaux a demi ouverts en bord de cadre (plus de grands murs
# de cabine vides), compteur de QI moins emissif (rouge franc au lieu de rose), toit et fermes eclaircis.
# Les portes du monte-charge s'ouvrent sur l'allee centrale : des baies faites d'ordinateurs beiges empiles,
# des bandes de faux plafond a neons, et RITA sur un ecran cathodique geant pendu aux fermes du toit.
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
S.world_office("#B4AD9B", float(A("amb", "0.1")))
sc.eevee.volumetric_end = 260.0

AISLE = 2.6
FACE_Y = float(A("face_y", "31"))
HALL_END = 200.0

# ------------------------------------------------------------------ hall
S.floor_carpet(-6, HALL_END + 40, 220)
scr_face = S.rita_screen("hd", name="EcranBaieRITA", lines=90, strength=1.3, white_core=0.15)
scr_term = S.rita_screen("terminal", name="EcranBaieTexte", lines=90, strength=1.3, white_core=0.1)
H = S.hall(aisle_half=AISLE, y0=1.2, y1=HALL_END, rows=3, near=26.0, screens=(scr_face, scr_term), seed=11, roof_z=24.0, strip_z=4.7)

# toit et fermes moins sombres : pas de trou noir au-dessus des bandes de plafond (la fiche interdit l'ombre bouchee)
for mname, key, dflt in (("Toit", "roof_col", "#6B6457"), ("FermeSombre", "truss_col", "#57524A")):
    m_ = bpy.data.materials.get(mname)
    b_ = m_.node_tree.nodes.get("Principled BSDF") if m_ is not None else None
    if b_ is not None:
        b_.inputs["Base Color"].default_value = tuple(S.lin(A(key, dflt))) + (1,)

# suspentes des bandes de plafond : on retire celles qui passeraient devant le visage de RITA
sus = bpy.data.objects.get("Suspentes")
if sus is not None:
    bm = bmesh.new()
    bm.from_mesh(sus.data)
    kill = [v for v in bm.verts if 5.0 < v.co.y < FACE_Y + 1.0 and abs(v.co.x) < 7.0]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(sus.data)
    bm.free()
    print("SUSPENTES retirees", len(kill))

# ------------------------------------------------------------------ RITA : ecran cathodique geant
SW = float(A("sw", "14.5"))
root, info = S.crt("EcranGeant", sw=SW, screen=S.rita_screen("hd", name="EcranGeantRITA", lines=150, strength=float(A("face_e", "3.8")), white_core=0.3, vig=0.35),
                   stand=False, depth_k=0.75, bulge=SW * 0.045)
FACE_Z = float(A("face_z", "5.2"))
root.location = (0.0, FACE_Y, FACE_Z)
root.rotation_euler = (math.radians(float(A("face_tilt", "8"))), 0, math.radians(float(A("face_yaw", "-14"))))
bpy.context.view_layer.update()
top_c = root.matrix_world @ Vector((0, info["bd"] * 2.5, info["bh"] * 0.98))
# cables porteurs et cordon spirale geant jusqu'aux fermes
m_cable = S.flat("CableGeant", "#4A4741", 0.5)
for sx in (-0.32, 0.32):
    p0 = root.matrix_world @ Vector((sx * info["bw"], info["bd"] * 1.5, info["bh"] * 0.96))
    p1 = Vector((p0.x * 1.15, p0.y + 2.0, 24.0))
    S.poly_curve("Porteur", [tuple(p0), tuple(p1)], 0.09, m_cable)
S.spiral_cord([tuple(top_c), tuple(top_c + Vector((1.5, 3.0, 2.0))), (2.5, FACE_Y + 5.0, 18.0), (3.0, FACE_Y + 6.0, 24.5)],
              coil_r=0.55, wire_r=0.11, pitch=0.42, mat=S.M("cable"), name="CordonGeant", straight_ends=(0.6, 0.3))
# lumiere verte du visage : eclaire la brume et le haut des baies
fz = root.matrix_world @ Vector((0, -6.0, info["z"]))
GL = kit.area(tuple(fz), (0.0, 0.0, 0.0), size=SW, energy=float(A("face_light", "3500")), color=S.lin("#8CFF7A"))
GL.data.shape = "RECTANGLE"
GL.data.size = SW
GL.data.size_y = SW * 0.75
GL.data.use_shadow = True
GL.data.volume_factor = float(A("face_vol", "0.22"))
# eclairage de scene sous l'ecran geant : la lunette beige doit se lire
for sx in (-1, 1):
    bl = Vector((sx * 1.6, FACE_Y - 13.0, 4.1))
    bt = root.matrix_world @ Vector((sx * info["bw"] * 0.25, 0.0, info["bh"] * 0.5))
    L_ = kit.area(tuple(bl), tuple(bt), size=2.0, energy=float(A("bezel_e", "5500")), color=S.lin("#FFE6C0"))
    L_.data.use_shadow = False
    L_.data.use_custom_distance = True
    L_.data.cutoff_distance = 45.0
    L_.data.volume_factor = 0.1
GL.data.use_custom_distance = True
GL.data.cutoff_distance = 70.0

# ------------------------------------------------------------------ le monte-charge
M_WALL = S.plastic("PeintureCabine", A("cab_col", "#C4BAA2"), rough=0.45, yellow=0.25, grime=0.8, scratch=0.6)
M_DOOR = S.plastic("PorteCabine", "#D6CCB2", rough=0.4, yellow=0.3, grime=0.7, scratch=0.7)
M_DARK = S.flat("CaoutchoucNoir", "#24221F", 0.7)
M_TREAD = S.tread_plate()
CX, CY0, CY1, CZ = 2.7, -3.8, 0.0, 4.9
DW, DH = 2.0, float(A("dh", "3.95"))    # demi-largeur et hauteur de la baie de porte
bm = bmesh.new()
S.bm_box(bm, (-CX - 0.1, (CY0 + CY1) / 2, CZ / 2), (0.2, CY1 - CY0, CZ), 0)
S.bm_box(bm, (CX + 0.1, (CY0 + CY1) / 2, CZ / 2), (0.2, CY1 - CY0, CZ), 0)
S.bm_box(bm, (0, CY0 - 0.1, CZ / 2), (2 * CX + 0.4, 0.2, CZ), 0)
S.bm_box(bm, (0, (CY0 + CY1) / 2, CZ + 0.1), (2 * CX + 0.4, CY1 - CY0 + 0.4, 0.2), 0)
# facade avant (montants et linteau)
S.bm_box(bm, (-(DW + CX) / 2 - 0.05, 0.08, CZ / 2), (CX - DW + 0.3, 0.26, CZ), 0)
S.bm_box(bm, ((DW + CX) / 2 + 0.05, 0.08, CZ / 2), (CX - DW + 0.3, 0.26, CZ), 0)
S.bm_box(bm, (0, 0.08, (DH + CZ) / 2 + 0.05), (2 * CX + 0.4, 0.26, CZ - DH + 0.1), 0)
cab = S.mesh_obj("Cabine", bm, [M_WALL])
S.rounded(cab, 0.02, 2, 40)
# nervures verticales des parois
bm = bmesh.new()
for sx in (-1, 1):
    for k in range(7):
        S.bm_box(bm, (sx * (CX - 0.012), CY0 + 0.3 + k * 0.52, CZ / 2), (0.024, 0.06, CZ - 0.2), 0)
    S.bm_box(bm, (sx * (CX - 0.05), (CY0 + CY1) / 2, 0.95), (0.1, CY1 - CY0 - 0.2, 0.14), 1)
    S.bm_box(bm, (sx * (CX - 0.05), (CY0 + CY1) / 2, 0.12), (0.1, CY1 - CY0 - 0.2, 0.24), 1)
rib = S.mesh_obj("Nervures", bm, [M_WALL, M_DARK])
S.rounded(rib, 0.01, 2, 40)
# sol en tole larmee + seuil
fl = kit.plane(loc=(0, (CY0 + CY1) / 2, 0.002), size=1.0, material=M_TREAD, name="SolCabine")
fl.scale = (2 * CX, CY1 - CY0, 1)
bm = bmesh.new()
S.bm_box(bm, (0, 0.12, 0.01), (2 * DW + 0.2, 0.3, 0.02), 0)
for k in range(6):
    S.bm_box(bm, (0, 0.0 + k * 0.05, 0.021), (2 * DW + 0.2, 0.012, 0.004), 1)
S.mesh_obj("Seuil", bm, [S.M("metal"), M_DARK])
# vantaux entrouverts, chants a damier rouge et blanc
OPEN = float(A("open", "1.3"))          # vantaux a demi ouverts : ils cadrent les bords, sans murs de cabine
for sx in (-1, 1):
    bm = bmesh.new()
    S.bm_box(bm, (sx * (OPEN + 0.85), 0.33, DH / 2), (1.7, 0.06, DH), 0)
    d = S.mesh_obj("Vantail", bm, [M_DOOR])
    S.rounded(d, 0.012, 2, 40)
    bm = bmesh.new()
    S.bm_box(bm, (sx * (OPEN + 0.08), 0.295, DH / 2), (0.16, 0.012, DH - 0.02), 0)
    S.bm_box(bm, (sx * (OPEN + 0.004), 0.33, DH / 2), (0.012, 0.065, DH - 0.02), 0)
    S.mesh_obj("ChantDamier", bm, [S.gingham("DamierPorte", 0.04, "damier", axes="xz" if True else "yz")])
# indicateur d'etage au-dessus de la porte (cote cabine)
bm = bmesh.new()
S.bm_box(bm, (0, -0.06, DH + 0.27), (0.62, 0.04, 0.24), 0)
S.bm_seven_seg(bm, "-3", (-0.08, -0.085, DH + 0.27), 0.15, 1, 2, depth=0.006)
tri = [bm.verts.new(v) for v in ((0.17, -0.085, DH + 0.34), (0.25, -0.085, DH + 0.34), (0.21, -0.085, DH + 0.39))]
bm.faces.new(tri).material_index = 3
tri = [bm.verts.new(v) for v in ((0.17, -0.085, DH + 0.2), (0.21, -0.085, DH + 0.15), (0.25, -0.085, DH + 0.2))]
bm.faces.new(tri).material_index = 2
S.mesh_obj("Indicateur", bm, [S.flat("IndicFond", "#1C1A18", 0.3, coat=0.8), S.M("seg_on"), S.M("seg_off"), S.emit("Fleche", "#FF3A20", 6.0)], recalc=False)
# boite a boutons sur la facade, cote droit
bm = bmesh.new()
S.bm_box(bm, (-DW - 0.32, -0.07, 1.35), (0.24, 0.05, 0.62), 0)
for r in range(4):
    for c_ in range(2):
        S.bm_cyl(bm, (-DW - 0.38 + c_ * 0.12, -0.1, 1.55 - r * 0.12), 0.032, 0.02, axis="y", verts=20, mat=1)
S.bm_cyl(bm, (-DW - 0.32, -0.1, 1.1), 0.045, 0.024, axis="y", verts=24, mat=2)
for r in range(4):
    for c_ in range(2):
        S.bm_cyl(bm, (-DW - 0.38 + c_ * 0.12, -0.112, 1.55 - r * 0.12), 0.036, 0.004, axis="y", verts=20, mat=3)
bx = S.mesh_obj("BoiteBoutons", bm, [S.M("beige_light"), S.M("beige_shade"), S.M("red"), S.emit("BoutonLumineux", "#FFB347", 2.5)])
S.rounded(bx, 0.006, 2, 40)
# neon de la cabine (un tube grille, un peu vert)
tro = S.troffer(L=1.2, Wd=0.32, name="NeonCabine")
tro.location = (0, -1.9, CZ - 0.09)
cl = S.lamp_bar((0, -1.9, CZ - 0.2), 1.2, float(A("cab_e", "320")), "#EEF4DC")
cl.data.use_shadow = True

# le mot laisse par l'interimaire precedent, et la plaque du hall
S.postit("BONNE\nCHANCE", size=0.11, loc=(-DW - 0.32, -0.1, 0.98), rot=(0, math.radians(5), 0), tsize=0.019, name="PostItBonneChance", curl=0.4)
hp = S.sign_board("PlaqueHall", 0.62, 0.3, ["HALL 1", "ACCÈS RÉSERVÉ"], (0.1, 0.045), loc=(DW + 0.36, -0.065, 2.05), board="label", ink="red", thick=0.012)
bm = bmesh.new()
S.bm_box(bm, (DW + 0.36, -0.05, 2.05), (0.68, 0.02, 0.36), 0)
S.mesh_obj("PlaqueHallCadre", bm, [S.gingham("DamierPlaque", 0.02, "damier", axes="xz")])
# extincteur au pied de la facade (le palier 2 attend deja dans la cabine) et plaque de charge
ext = S.extinguisher("ExtincteurCabine")
ext.location = (-DW - 0.46, -0.17, 0.66)
ext.rotation_euler = (0, 0, math.radians(float(A("ext_rot", "20"))))
bm = bmesh.new()
S.bm_box(bm, (-DW - 0.46, -0.06, 1.02), (0.2, 0.03, 0.06), 0)
S.bm_box(bm, (-DW - 0.46, -0.07, 0.64), (0.18, 0.05, 0.04), 0)
S.mesh_obj("SupportExtincteur", bm, [S.M("steel")])
S.sign_board("PlaqueCharge", 0.52, 0.24, ["MONTE-CHARGE", "2 000 kg max."], (0.05, 0.062), loc=(-DW - 0.34, -0.07, 2.3), board="#BDBBB2", ink="ink", thick=0.01)
# ------------------------------------------------------------------ signaletique : panneau d'allee
def sign(text, loc, w=2.4, h=0.55, rotz=0.0, size=0.22):
    root_ = S.empty("Panneau", loc, rot=(0, 0, rotz))
    bm_ = bmesh.new()
    S.bm_box(bm_, (0, 0, 0), (w, 0.04, h), 0)
    S.bm_box(bm_, (0, -0.022, 0), (w - 0.12, 0.004, h - 0.12), 1)
    o = S.mesh_obj("PanneauCorps", bm_, [S.gingham("DamierPanneau", 0.06, "damier", axes="xz"), S.M("label")])
    S.rounded(o, 0.01, 2, 40)
    o.parent = root_
    t = S.text_obj(text, size, S.M("ink"), font=S.FREDOKA, parent=root_, loc=(0, -0.03, -0.01), rot=(math.pi / 2, 0, 0), offset=0.0)
    for sx in (-1, 1):
        S.poly_curve("Fil", [(loc[0] + sx * w * 0.4, loc[1], loc[2] + h / 2), (loc[0] + sx * w * 0.4, loc[1], 4.72)], 0.006, S.M("steel"))
    return root_


for gy in H["gaps"][:6]:
    for sx in (-1, 1):
        sign("ALLÉE %02d" % (H["gaps"].index(gy) + 1), (sx * (AISLE + 1.6), gy, 3.6), w=1.9, h=0.5, size=0.2)

# ------------------------------------------------------------------ la vie de l'allee : fauteuil vide tourne vers RITA, fontaine
ch = S.chair("FauteuilVide")
ch.location = (0.7, 11.5, 0.0)
ch.rotation_euler = (0, 0, math.radians(195))
wc = S.water_cooler()
wc.location = (-(AISLE - 0.25), H["gaps"][0] - 0.6, 0.0)
wc.rotation_euler = (0, 0, math.radians(-80))
pl = S.plant(1.4, seed=21)
pl.location = (AISLE - 0.35, H["gaps"][0] + 0.9, 0.0)

# ------------------------------------------------------------------ lumiere
sun = kit.sun(rot=(math.radians(6), math.radians(-5), 0), energy=float(A("sun", "2.3")), color=S.lin("#FFF4DE"), angle=30)
for k in range(6):
    y = 3.0 + k * 6.0
    S.lamp_bar((0, y, 4.6), 2.0, float(A("aisle_e", "260")), "neon")
S.haze(float(A("haze", "0.0035")), center=(0, 8 + HALL_END / 2, 11), size=(110, HALL_END + 16, 22), top=(3.0, 20.0, 0.45), anis=0.35)

cam = S.Cam((float(A("cx", "0.0")), float(A("cy", "-1.2")), float(A("cz", "1.62"))), (float(A("ax", "0.0")), 30.0, float(A("tz", "7.0"))), lens=float(A("lens", "20")),
            roll=float(A("roll", "0")))
C = cam.C
print("SCREEN face", cam.scr(root.matrix_world @ Vector((0, 0, info["z"]))), "lintel", cam.scr((0, 0, DH)), "door L", cam.scr((-DW, 0.3, 1.0)), "door R", cam.scr((DW, 0.3, 1.0)))

# ------------------------------------------------------------------ le compteur de QI pendu sous l'ecran (afficheur rouge de pizzeria)
bz = root.matrix_world @ Vector((0, 0, 0))
QW, QH = float(A("qw", "9.6")), float(A("qh", "2.0"))
QZ = bz.z - QH / 2 - float(A("qdrop", "0.35"))
qb = S.empty("CompteurQI", (bz.x, bz.y - 1.2, QZ), rot=(math.radians(float(A("face_tilt", "8"))), 0, math.radians(float(A("face_yaw", "-14")))))
bpy.context.view_layer.update()
bm = bmesh.new()
S.bm_box(bm, (0, 0, 0), (QW, 0.5, QH), 0)
S.bm_box(bm, (QW * 0.14, -0.252, 0), (QW * 0.64, 0.01, QH * 0.72), 1)
S.bm_box(bm, (-QW * 0.355, -0.252, 0), (QW * 0.2, 0.01, QH * 0.72), 1)
S.bm_box(bm, (0, -0.252, QH / 2 - 0.06), (QW - 0.2, 0.012, 0.09), 2)
S.bm_box(bm, (0, -0.252, -QH / 2 + 0.06), (QW - 0.2, 0.012, 0.09), 2)
S.bm_seven_seg(bm, "14 000", (QW * 0.14, -0.262, 0), QH * 0.5, 3, 4, depth=0.012)
qo = S.mesh_obj("CompteurCorps", bm, [S.M("beige"), S.flat("FondLED", "#120605", 0.92, spec=0.05), S.M("damier"), S.emit("LEDQI", "#FF2A1A", float(A("qi_e", "2.2"))), S.flat("LEDEteinte", "#2C0E0C", 0.9, spec=0.05)])
S.rounded(qo, 0.04, 2, 40)
qo.parent = qb
S.text_obj("QI", QH * 0.56, S.emit("QIRouge", "#FF3A26", float(A("qi_e", "2.2"))), font=S.FREDOKA, parent=qb, loc=(-QW * 0.355, -0.262, -QH * 0.03), rot=(math.pi / 2, 0, 0))
bpy.context.view_layer.update()
for sx in (-1, 1):
    p0 = qb.matrix_world @ Vector((sx * QW * 0.4, 0, QH / 2))
    S.poly_curve("SuspenteQI", [tuple(p0), (p0.x, p0.y + 0.4, bz.z + 0.1)], 0.03, m_cable)
print("SCREEN qi", cam.scr(qb.matrix_world.translation))

# ------------------------------------------------------------------ le clavier en main, au repos, avec la consigne
HOLD = cam.at(float(A("hx", "0.93")), float(A("hy", "0.08")), float(A("hd", "0.55")))
TIP = cam.at(float(A("tx", "0.73")), float(A("ty", "0.2")), float(A("td", "0.9")))
xdir = (HOLD - TIP).normalized()
KC = HOLD - xdir * (S.KB_L / 2 - 0.03)
zhint = (C - KC).normalized() + Vector((0, 0, float(A("kbt", "0.55"))))
KB = S.keyboard("ClavierJoueur", legends=True)
KB.matrix_world = S.frame_matrix(KC, xdir, zhint) @ Matrix.Rotation(math.radians(float(A("kbroll", "0"))), 4, "X")
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
KBI = KBW.inverted()
print("SCREEN kb tip", cam.scr(KBW @ Vector((-S.KB_L / 2, 0, 0))), "kb end", cam.scr(KBW @ Vector((S.KB_L / 2, 0, 0))))
EXIT = cam.at(float(A("ex", "1.05")), float(A("ey", "-0.1")), 0.5)
hx = 0.036
wl0 = Vector((S.KB_L / 2 - hx, S.KB_D / 2 + 0.054, -0.026))
D_LOCAL = ((KBI @ EXIT) - wl0).normalized()
GLOVE = S.glove_mat()
hand, WL = S.glove_hand(KB, D_LOCAL, S.KB_L / 2, S.KB_D / 2, mat=GLOVE, hx=hx)
S.work_sleeve(KBW @ WL, EXIT, glove=GLOVE)
PI_S = float(A("pis", "0.128"))
pi_ = S.postit("Éteindre RITA.\nIl n'y a pas\nd'interrupteur.", size=PI_S, curl=0.12, tsize=PI_S * 0.122, name="PostItClavier", lines_gap=1.25)
pi_.parent = KB
pi_.matrix_parent_inverse.identity()
m_ink_mat = S.flat("EncreMate", "ink", 0.95, spec=0.0)
for t_ in pi_.children:
    if t_.type == "FONT":
        t_.data.materials[0] = m_ink_mat
kx_cam = KBI.to_3x3() @ cam.X
rz = math.atan2(kx_cam.y, kx_cam.x) + math.radians(float(A("pirot", "-64")))
up_l = Vector((-math.sin(rz), math.cos(rz), 0.0))
pc_l = Vector((float(A("pix", "0.02")), float(A("piy", "-0.004")), 0.0556))
pi_.location = pc_l + up_l * PI_S / 2
pi_.rotation_euler = (math.radians(-90), 0, rz)
start = KBW @ Vector((S.KB_L / 2 - 0.12, S.KB_D / 2 + 0.004, 0.02))
c1 = cam.at(0.98, 0.3, 0.48)
c2 = cam.at(1.08, 0.4, 0.55)
S.spiral_cord([tuple(start), tuple(start + (KBW.to_3x3() @ Vector((0, 1, 0))) * 0.04), tuple(c1), tuple(c2)],
              coil_r=0.0085, wire_r=0.0024, pitch=0.0068, mat=S.M("cable"), name="CordonClavier", straight_ends=(0.04, 0.03))
kl = kit.area(cam.at(0.6, 0.7, 0.1), KBW @ Vector((0.0, 0, 0.02)), size=0.8, energy=float(A("kb_e", "6")), color=S.lin("#FFF1DA"))
kl.data.use_shadow = False

# bandes de plafond : rebord moins metallique (le vert de RITA ne doit pas les transformer en neons)
lv = bpy.data.materials.get("GrilleNeon")
if lv is not None:
    b_ = lv.node_tree.nodes.get("Principled BSDF")
    b_.inputs["Metallic"].default_value = float(A("louvre_metal", "0.15"))
    b_.inputs["Roughness"].default_value = 0.5

S.post(bloom=0.5, threshold=0.9, vignette=0.22, mist=dict(start=float(A("mist_start", "40")), depth=170.0, color=S.lin("#DCD3BD"), amount=float(A("mist", "0.45"))))

# ================================================================== sous-titre de RITA
U_ = S.UI()
INK = S.UI_INK
line = "Bonjour, je suis RITA. Comment puis-je vous aider ?"
cap = int(A("subcap", "28"))
tw = U_.measure(line, cap)
SX = float(A("subx", "790")) - (tw + 80) / 2
SY = float(A("suby", "952"))
U_.panel(SX, SY, tw + 80, 78, r=26, shadow=(8, 10, 0.35))
U_.label("RITA", SX + 26, SY - 24, cap=17, fill="cloth", ink="red", pad=(12, 7))
U_.circle(SX + tw + 80 - 30, SY - 4, 9, "#7CFF6B")
U_.circle(SX + tw + 80 - 30, SY - 4, 15, "#7CFF6B", 0.3)
U_.text(line, SX + (tw + 80) / 2, SY + 50, cap, INK, align="CENTER")
S.finish(ui=U_)
