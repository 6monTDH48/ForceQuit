# FORCE QUIT - direction B « Beige 1998 » - 05 : le revendeur
# Au crepuscule, sur le parking du belvedere : la camionnette du revendeur, portes ouvertes sur un bric-a-brac
# d'ordinateurs beiges ; lui, petit et rond, ouvre son impermeable sur une doublure rouge pleine de barrettes.
# Derriere, la vallee des halls de RITA (fenetres vert phosphore), les tours de refroidissement et la ville eteinte.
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
SUN_DIR = Vector((float(A("sunx", "0.1")), 1.0, float(A("sunz", "0.03")))).normalized()
S.world_dusk(strength=float(A("sky", "1.0")), sun_dir=tuple(SUN_DIR), sun_k=float(A("sun_k", "0.9")), sun_pow=10.0, light_k=float(A("sky_light", "1.0")))
sc.eevee.volumetric_end = 80.0

Z0 = float(A("z0", "-22.0"))
# ------------------------------------------------------------------ sol : parking, talus, glissiere
park = kit.plane(loc=(0, -3, 0), size=1.0, material=S.asphalt(hexc=A("asph", "#34363D")), name="Parking")
park.scale = (60, 16, 1)
m_line = S.paint_line()
bm = bmesh.new()
for k in range(-4, 6):
    x = -4.3 + k * 2.6
    S.bm_box(bm, (x, -2.0, 0.003), (0.12, 5.6, 0.004), 0)
S.bm_box(bm, (2.0, -4.85, 0.003), (26.0, 0.12, 0.004), 0)
S.mesh_obj("Marquage", bm, [m_line], recalc=False)
# talus en pente vers la vallee
bm = bmesh.new()
vs = [bm.verts.new(v) for v in ((-60, 5.0, 0.0), (60, 5.0, 0.0), (60, 6.5, 0.0), (-60, 6.5, 0.0))]
bm.faces.new(vs)
vs2 = [bm.verts.new(v) for v in ((-60, 6.5, 0.0), (60, 6.5, 0.0), (900, 90.0, Z0 + 0.5), (-900, 90.0, Z0 + 0.5))]
bm.faces.new(vs2)
S.mesh_obj("Talus", bm, [S.plastic("Herbe", "#3F4A35", rough=0.95, yellow=0.0, grime=0.0, scratch=0.0, grain=3.0)])
# bordure et glissiere
bm = bmesh.new()
S.bm_box(bm, (0, 4.75, 0.07), (120, 0.25, 0.14), 0)
kerb = S.mesh_obj("Bordure", bm, [S.plastic("BetonBordure", "#A9A397", rough=0.9, yellow=0.0, grime=0.6, scratch=0.0)])
m_gal = S.flat("AcierGalva", "#9EA2A3", 0.38, metal=0.85)
bm = bmesh.new()
S.bm_box(bm, (0, 4.95, 0.62), (120, 0.06, 0.32), 0)
for k in range(-30, 30):
    S.bm_box(bm, (k * 2.0, 5.04, 0.38), (0.1, 0.12, 0.76), 0)
rail = S.mesh_obj("Glissiere", bm, [m_gal])
S.rounded(rail, 0.01, 2, 40)

# ------------------------------------------------------------------ la vallee
towers = S.valley(z0=Z0, seed=6, towers=[(float(x), float(y)) for x, y in ((-170, 1300), (40, 1750), (190, 1250), (-330, 2150), (330, 2350))],
                  halls_x=(-3200, 3400), halls_y=(330, 5200))
m_steam = S.steam_mat("Vapeur", "#F3E6DE", alpha=1.0, glow="#FFB9A0", glow_k=float(A("steam_e", "1.3")), z_lo=Z0 + 120.0, z_hi=Z0 + 420.0, low="#9A98B0")
for i, t in enumerate(towers):
    top = t.location + Vector((0, 0, 132.0))
    S.steam_puffs(tuple(top), n=int(A("puffs", "13")), seed=10 + i, r0=float(A("puff_r", "13.0")), grow=1.1, rise=(0, 0, float(A("puff_rise", "19.0"))), drift=(16.0, -3.0, 0.0), mat=m_steam, name="Vapeur%d" % i)
# RITA sur un ecran cathodique geant, sur pylone, au milieu des halls
SWG = float(A("bill_w", "90"))
rg, ri = S.crt("EcranVallee", sw=SWG, screen=S.rita_screen("hd", name="EcranValleeRITA", lines=80, strength=float(A("bill_e", "6.0")), white_core=0.3), stand=False, depth_k=0.6)
BX, BY = float(A("bx", "-128")), float(A("by", "700"))
BZ = float(A("bz", "104"))
rg.location = (BX, BY, Z0 + BZ)
rg.rotation_euler = (math.radians(4), 0, math.radians(float(A("byaw", "-18"))))
bm = bmesh.new()
S.bm_box(bm, (BX, BY + 20, Z0 + BZ / 2), (7.0, 7.0, BZ), 0)
for k in range(3):
    S.bm_box(bm, (BX, BY + 20, Z0 + BZ * (0.25 + 0.25 * k)), (16.0, 3.0, 1.5), 0)
S.mesh_obj("Pylone", bm, [S.flat("PyloneM", "#3B3A3E", 0.7)])
gb = kit.area((BX, BY - 60.0, Z0 + BZ + 40.0), (BX, BY - 400.0, Z0), size=80.0, energy=float(A("bill_light", "4.0e6")), color=S.lin("#8CFF7A"))
gb.data.use_shadow = False
gb.data.use_custom_distance = True
gb.data.cutoff_distance = 700.0

# ------------------------------------------------------------------ la camionnette
VX, VY, VYAW = float(A("vx", "-1.55")), float(A("vy", "0.2")), math.radians(float(A("vyaw", "-9")))
van, VI = S.van("Camionnette", open_deg=float(A("open", "112")))
van.location = (VX, VY, 0.0)
van.rotation_euler = (0, 0, VYAW)
bpy.context.view_layer.update()
VW = van.matrix_world.copy()


def vpt(x, y, z):
    return VW @ Vector((x, y, z))


W, Y0, Y1, Z0v, Z1v = VI["W"], VI["Y0"], VI["Y1"], VI["Z0"], VI["Z1"]
# chargement de la soute : etageres, tours, ecrans, cagettes de claviers, cables
shelf_m = S.plastic("Etagere", "#8C8170", rough=0.7, yellow=0.1, grime=0.6, scratch=0.5)
twA = S.tower("TourA", seg="66")
twB = S.tower("TourB", seg="33", body="beige_old")
crtA, ci = S.crt_proto("EcranA", sw=0.3, screen=S.rita_screen("terminal", name="EcranSoute", lines=80, strength=1.2))
crtB, _ = S.crt_proto("EcranB", sw=0.26, body="beige_old")
kbp = S.kb_proto("ClavierP")
rr = random.Random(5)
sets = {k: ([], [], []) for k in ("twA", "twB", "crtA", "crtB", "kb")}


def put(kind, x, y, z, rz, s=1.0):
    p = vpt(x, y, z)
    sets[kind][0].append(tuple(p))
    sets[kind][1].append((0.0, 0.0, VYAW + rz))
    sets[kind][2].append((s, s, s))


bm = bmesh.new()
for sx in (-1, 1):
    for zz in (Z0v + 0.62, Z0v + 1.22):
        S.bm_box(bm, (sx * (W / 2 - 0.27), (Y0 + Y1) / 2 + 0.1, zz), (0.46, Y1 - Y0 - 0.3, 0.03), 0)
    for k in range(4):
        S.bm_box(bm, (sx * (W / 2 - 0.05), Y0 + 0.3 + k * 0.95, (Z0v + Z1v) / 2), (0.03, 0.04, Z1v - Z0v - 0.1), 0)
sh_o = S.mesh_obj("Etageres", bm, [shelf_m])
sh_o.matrix_world = VW
for sx in (-1, 1):
    xx = sx * (W / 2 - 0.28)
    xc = sx * (W / 2 - 0.5)
    for zi, zz in enumerate((Z0v + 0.635, Z0v + 1.235)):
        yy = Y0 + 0.35
        while yy < Y1 - 0.3:
            r = rr.random()
            if r < 0.35:
                put("twA" if rr.random() < 0.6 else "twB", xx, yy + 0.1, zz, (-math.pi / 2 if sx > 0 else math.pi / 2) + rr.uniform(-0.06, 0.06))
                yy += 0.26
            elif r < 0.7:
                put("crtA" if rr.random() < 0.4 else "crtB", xc, yy + 0.18, zz, (-math.pi / 2 if sx > 0 else math.pi / 2) + rr.uniform(-0.12, 0.12), 0.9)
                yy += 0.44
            else:
                put("twB", xx, yy + 0.24, zz, math.pi / 2 * sx, 1.0)
                yy += 0.5
# au sol de la soute, pres des portes : piles d'ecrans et cagettes
for (x, y, z, rz, kind, s) in ((-0.45, Y0 + 0.55, Z0v, 0.1, "crtA", 1.0), (-0.45, Y0 + 0.6, Z0v + 0.36, -0.15, "crtB", 1.0), (0.42, Y0 + 0.75, Z0v, -0.2, "twA", 1.0),
                               (0.4, Y0 + 0.65, Z0v + 0.44, 0.15, "twB", 1.0), (0.05, Y0 + 1.5, Z0v, 0.0, "crtB", 1.1)):
    put(kind, x, y, z, rz, s)
for k, p_ in (("twA", twA), ("twB", twB), ("crtA", crtA), ("crtB", crtB), ("kb", kbp)):
    if sets[k][0]:
        kit.scatter(p_, *sets[k], name="Soute_" + k)
    else:
        S.hide(p_)
cg = S.crate("CagetteClaviers", color="#2F5FB3")
cg.matrix_world = Matrix.Translation(vpt(0.02, Y0 + 0.5, Z0v + 0.004)) @ Matrix.Rotation(VYAW + 0.12, 4, "Z")
for k in range(4):
    kk = S.kb_proto("ClavierCagette%d" % k)
    kk.matrix_world = Matrix.Translation(vpt(-0.02 + k * 0.03, Y0 + 0.5 - 0.09 + k * 0.06, Z0v + 0.06 + k * 0.05)) @ Matrix.Rotation(VYAW + 0.12, 4, "Z") @ Matrix.Rotation(math.radians(70 + k * 6), 4, "X")
# ampoule nue au plafond de la soute
bulb_p = vpt(0.0, Y0 + 0.9, Z1v - 0.32)
S.poly_curve("FilAmpoule", [tuple(bulb_p + Vector((0, 0, 0.05))), tuple(vpt(0.0, Y0 + 0.9, Z1v - 0.05))], 0.004, S.M("cable_dark"))
kit.sphere(loc=tuple(bulb_p), r=0.045, material=S.emit("Ampoule", "#FFD9A0", 40.0), segments=16, name="Ampoule")
bl = kit.point(tuple(bulb_p - Vector((0, 0, 0.06))), energy=float(A("bulb_e", "120")), color=S.lin("#FFC98A"), radius=0.05)
bl.data.use_soft_falloff = False
# fil de lumieres a l'arriere : la soute deborde de lumiere chaude sur le bitume
spill = kit.area(tuple(vpt(0.2, Y0 + 0.3, Z0v + 1.1)), (float(A("dx", "1.68")), float(A("dy", "-3.25")), 1.3), size=1.2, energy=float(A("spill_e", "260")), color=S.lin("#FFC08A"))
spill.data.use_shadow = True
# galerie de toit chargee
for (x, y, kind) in ((-0.42, Y0 + 0.55, "crt"), (0.38, Y0 + 0.8, "crt"), (0.0, Y0 + 1.9, "tw")):
    if kind == "crt":
        o, _ = S.crt_proto("EcranToit", sw=0.34, body="beige_old")
        o.matrix_world = Matrix.Translation(vpt(x, y, Z1v + 0.125)) @ Matrix.Rotation(VYAW + rr.uniform(-0.3, 0.3) + math.pi, 4, "Z")
    else:
        o = S.tower("TourToit", seg="14")
        o.matrix_world = Matrix.Translation(vpt(x, y, Z1v + 0.125 + 0.1)) @ Matrix.Rotation(VYAW + 0.2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
m_strap = S.flat("Sangle", "#E8B51E", 0.6)
for y in (Y0 + 0.65, Y0 + 1.9):
    S.poly_curve("Sangle", [tuple(vpt(-0.85, y, Z1v + 0.13)), tuple(vpt(-0.6, y, Z1v + 0.5)), tuple(vpt(0.6, y, Z1v + 0.5)), tuple(vpt(0.85, y, Z1v + 0.13))], 0.012, m_strap)
# tarif scotche dans la porte gauche
dl = VI["doors"][0]
tarif = S.sign_board("Tarif", 0.62, 0.66, ["RACHAT", "Cuivre : 3 € le kg", "Barrette : 2 €", "Carte 3D : 15 €", "Puce : 0,40 €"],
                     [0.085, 0.052, 0.052, 0.052, 0.052], parent=dl, loc=(0.47, 0.06, 1.12), rot=(0, 0, math.pi), gap=1.45,
                     colors=["red", "ink", "ink", "ink", "ink"])

# ------------------------------------------------------------------ pile de materiel rachete (premier plan gauche)
PX, PY = float(A("px", "-0.45")), float(A("py", "-4.75"))
bm = bmesh.new()
S.bm_box(bm, (0, 0, 0.07), (1.2, 0.8, 0.14), 0)
for k in range(5):
    S.bm_box(bm, (-0.5 + k * 0.25, 0, 0.155), (0.1, 0.8, 0.03), 0)
pal = S.mesh_obj("Palette", bm, [S.kraft("BoisPalette", "#A88358")])
pal.location = (PX, PY, 0.0)
pal.rotation_euler = (0, 0, math.radians(12))
pile_items = [("crt", -0.3, -0.05, 0.17, 0.62), ("crt", 0.3, 0.02, 0.17, 0.48), ("crt", 0.0, 0.06, 0.6, 0.55), ("tw", -0.45, 0.28, 0.17, 0.5)]
for i, (kind, x, y, z, rz) in enumerate(pile_items):
    P_ = Matrix.Translation((PX, PY, 0.0)) @ Matrix.Rotation(math.radians(12), 4, "Z")
    if kind == "crt":
        o, _ = S.crt_proto("EcranPile%d" % i, sw=0.3, body="beige_old" if i % 2 else "beige")
        o.matrix_world = P_ @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z")
    else:
        o = S.tower("TourPile%d" % i, seg="0%d" % i)
        o.matrix_world = P_ @ Matrix.Translation((x, y, z + (0.1 if rz > 1 else 0.0))) @ Matrix.Rotation(rz, 4, "Z") @ (Matrix.Rotation(math.pi / 2, 4, "Y") if rz > 1 else Matrix.Identity(4))
kk = S.kb_proto("ClavierPile")
kk.matrix_world = Matrix.Translation((PX + 0.35, PY - 0.55, 0.0)) @ Matrix.Rotation(math.radians(-25), 4, "Z")
S.sign_board("Etiquette", 0.3, 0.12, ["VENDU"], 0.06, loc=(PX + 0.25, PY - 0.42, 0.3), rot=(0, 0, math.radians(35)), board="label", colors=["red"])

# ------------------------------------------------------------------ le revendeur
DX, DY, DYAW = float(A("dx", "1.68")), float(A("dy", "-3.25")), math.radians(float(A("dyaw", "12")))
dealer, DI = S.dealer("Revendeur", open_deg=float(A("flap", "105")))
bpy.context.view_layer.update()
DM = Matrix.Translation((DX, DY, 0.0)) @ Matrix.Rotation(DYAW, 4, "Z")
for o in [dealer] + DI["items"]:
    if o.parent is None:
        o.matrix_world = DM @ o.matrix_world
bpy.context.view_layer.update()

# ------------------------------------------------------------------ l'etal : table pliante, balance, caisse, pizza
TX, TY = float(A("tx", "2.95")), float(A("ty", "-2.6"))
tab = S.empty("Table", (TX, TY, 0.0), rot=(0, 0, math.radians(-20)))
bm = bmesh.new()
S.bm_box(bm, (0, 0, 0.71), (1.0, 0.6, 0.03), 0)
for sx in (-1, 1):
    for sy in (-1, 1):
        S.bm_box(bm, (sx * 0.44, sy * 0.24, 0.35), (0.03, 0.03, 0.7), 1)
to = S.mesh_obj("TablePliante", bm, [S.plastic("PlateauTable", "#E9E4D6", rough=0.5, yellow=0.4, grime=0.5, scratch=0.5), S.M("steel")])
S.rounded(to, 0.008, 2, 40)
to.parent = tab
# balance de marche (rachat au kilo)
bm = bmesh.new()
S.bm_box(bm, (-0.25, 0.02, 0.83), (0.26, 0.22, 0.22), 0)
S.bm_cyl(bm, (-0.25, -0.095, 0.86), 0.085, 0.01, axis="y", verts=32, mat=1)
S.bm_box(bm, (-0.25, 0.02, 0.95), (0.3, 0.28, 0.02), 2)
S.bm_box(bm, (-0.2, -0.104, 0.88), (0.006, 0.002, 0.07), 3)
sc_ = S.mesh_obj("Balance", bm, [S.M("red"), S.flat("Cadran", "#F4F1EA", 0.4), S.M("metal"), S.M("ink")])
S.rounded(sc_, 0.01, 2, 40)
sc_.parent = tab
cw = S.copper_wire("CuivreBalance", seed=8, n=9, length=0.22)
cw.parent = tab
cw.location = (-0.25, 0.02, 0.975)
# caisse a monnaie ouverte
bm = bmesh.new()
S.bm_box(bm, (0.12, 0.05, 0.765), (0.3, 0.2, 0.08), 0)
S.bm_box(bm, (0.12, 0.05, 0.804), (0.27, 0.17, 0.004), 1)
cb = S.mesh_obj("CaisseMonnaie", bm, [S.flat("CaisseGris", "#6F7478", 0.35, metal=0.6), S.flat("Billets", "#B7C9A3", 0.8)])
cb.parent = tab
lid = S.empty("CaisseCouv", (0.12, 0.15, 0.805), parent=tab, rot=(math.radians(-105), 0, 0))
bm = bmesh.new()
S.bm_box(bm, (0, -0.1, 0.0), (0.3, 0.2, 0.012), 0)
S.mesh_obj("CaisseCouvercle", bm, [S.flat("CaisseGris2", "#6F7478", 0.35, metal=0.6)]).parent = lid
# boite a pizza entamee
pz = S.pizza_box("Pizza", s=0.33, open_deg=105, slices=5)
pz.parent = tab
pz.location = (0.32, -0.05, 0.725)
pz.rotation_euler = (0, 0, math.radians(200))
# pancarte au feutre contre le pied de table
S.sign_board("Pancarte", 0.62, 0.42, ["J'ACHÈTE", "TOUT !"], 0.12, loc=(TX - 0.35, TY - 0.55, 0.22), rot=(math.radians(-10), 0, math.radians(-12)), gap=1.15)

# ------------------------------------------------------------------ lampadaire au sodium
LX, LY = float(A("lx", "6.4")), float(A("ly", "-4.6"))
m_pole = S.flat("Poteau", "#5B5D5F", 0.5, metal=0.6)
kit.cylinder(loc=(LX, LY, 3.5), r=0.07, depth=7.0, material=m_pole, verts=16, name="Poteau")
S.poly_curve("Crosse", [(LX, LY, 6.9), (LX - 0.4, LY - 0.1, 7.25), (LX - 1.3, LY - 0.3, 7.3)], 0.05, m_pole)
bm = bmesh.new()
S.bm_box(bm, (LX - 1.45, LY - 0.33, 7.25), (0.7, 0.32, 0.14), 0)
S.bm_box(bm, (LX - 1.45, LY - 0.33, 7.17), (0.6, 0.26, 0.02), 1)
S.mesh_obj("TeteLampadaire", bm, [m_pole, S.emit("Sodium", "#FFB35A", 30.0)])
sp = kit.area((LX - 1.45, LY - 0.33, 7.1), (LX - 1.6, LY - 1.5, 0.0), size=0.6, energy=float(A("lamp_e", "2600")), color=S.lin("#FFB062"))
sp.data.shape = "DISK"

# ------------------------------------------------------------------ lumiere du soir
q = SUN_DIR.to_track_quat("Z", "Y")
sun = kit.sun(rot=tuple(q.to_euler()), energy=float(A("sun", "3.0")), color=S.lin("#FF9C5E"), angle=3)
fill = kit.area((6.0, -14.0, 6.0), (1.0, -2.0, 1.0), size=8.0, energy=float(A("fill_e", "220")), color=S.lin("#7C86C8"))
fill.data.use_shadow = False
rim = kit.area((3.0, 1.5, 3.2), (1.45, -3.25, 1.5), size=1.5, energy=float(A("rim_e", "420")), color=S.lin("#FF9FA0"))
rim.data.use_shadow = False
# cle sur le revendeur et sa doublure (baladeuse accrochee a la porte, hors champ)
key = kit.area((DX - 1.6, DY - 2.2, 2.3), (DX - 0.35, DY, 1.05), size=0.8, energy=float(A("key_e", "150")), color=S.lin("#FFD6A8"))
key.data.use_shadow = True
# ciel qui tombe : debouchage froid et doux par le haut
cool = kit.area((0.0, -4.0, 9.0), (0.5, -3.0, 0.0), size=14.0, energy=float(A("cool_e", "700")), color=S.lin("#6E74B8"))
cool.data.use_shadow = False

cam = S.Cam((float(A("cx", "3.0")), float(A("cy", "-8.4")), float(A("cz", "1.25"))), (float(A("ax", "-0.2")), 0.0, float(A("az", "1.85"))),
            lens=float(A("lens", "30")))
print("SCREEN dealer head", cam.scr((DX, DY, 1.8)), "van rear", cam.scr(vpt(0, Y0, 1.4)), "bill", cam.scr(rg.matrix_world @ Vector((0, 0, ri["z"]))))
for t in towers:
    print("SCREEN tower", t.name, cam.scr(t.location + Vector((0, 0, 130))))
S.post_sky(bloom=0.5, threshold=0.95, vignette=0.22, mist=dict(start=60.0, depth=4500.0, color=S.lin("#B98A8C"), amount=float(A("mist", "0.6")), falloff="LINEAR"))
S.finish()
