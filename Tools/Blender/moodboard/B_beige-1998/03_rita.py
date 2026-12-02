# FORCE QUIT - direction B « Beige 1998 » - 03 : la degradation de RITA
# Cinq ecrans cathodiques identiques sur une nappe de pizzeria : haute definition, polygones, pixels, ASCII, smiley.
# Plus le QI baisse, plus l'ecran est abime (post-it, scotch, felures).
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
S.world_office("#8E8A80", float(A("amb", "0.07")))

STATES = [("hd", "QI 14 000", "haute définition"), ("poly", "QI 2 500", "polygones"), ("pixels", "QI 400", "pixels"),
          ("ascii", "QI 40", "ASCII"), ("smiley", "QI 3", "smiley")]
SW = 0.31
SPACING = float(A("spacing", "0.475"))
DESK_Z = 0.74

# ------------------------------------------------------------------ decor : bureau, nappe, cloison
desk = kit.cube(loc=(0, 0.05, DESK_Z / 2 - 0.02), size=(2.9, 0.75, DESK_Z - 0.04), material=S.M("beige_shade"), bevel=0.02, name="Bureau")
bm = bmesh.new()
vs = S.bm_box(bm, (0, 0.05, DESK_Z - 0.01), (3.0, 0.82, 0.02), 0)
cloth = S.mesh_obj("Nappe", bm, [S.gingham("NappeBureau", 0.035, "gingham", axes="xy")])
S.rounded(cloth, 0.006, 2, 40)
# pan de nappe qui retombe devant
bm = bmesh.new()
S.bm_box(bm, (0, -0.355, DESK_Z - 0.16), (3.0, 0.012, 0.3), 0)
drape = S.mesh_obj("NappeTombe", bm, [S.gingham("NappeTombeM", 0.035, "gingham", axes="xz")])
# cloison de bureau en tissu gris-bleu
m_fab = S.plastic("TissuCloison", "#5E6C7B", rough=0.95, yellow=0.0, grime=0.3, scratch=0.0, grain=3.0)
bm = bmesh.new()
S.bm_box(bm, (0, 0.62, 0.85), (3.6, 0.07, 1.7), 0)
S.bm_box(bm, (0, 0.62, 1.715), (3.64, 0.09, 0.05), 1)
for sx in (-1, 1):
    S.bm_box(bm, (sx * 1.82, 0.62, 0.85), (0.05, 0.09, 1.74), 1)
wall = S.mesh_obj("Cloison", bm, [m_fab, S.M("beige")])
S.rounded(wall, 0.01, 2, 40)
back = kit.plane(loc=(0, 2.5, 2.0), size=1.0, rot=(math.pi / 2, 0, 0), material=S.plastic("MurFond", "#CFC6AE", yellow=0.3, grime=0.0, scratch=0.0), name="MurFond")
back.scale = (12, 6, 1)
S.floor_carpet(-6, 6, 12)
# papiers punaises sur la cloison
rr = random.Random(4)
for i, (x, z, w, h) in enumerate(((-1.45, 1.32, 0.21, 0.29), (-1.18, 1.42, 0.16, 0.12), (1.22, 1.38, 0.21, 0.29), (1.5, 1.25, 0.16, 0.2), (0.0, 1.5, 0.3, 0.12))):
    bm = bmesh.new()
    S.bm_box(bm, (x, 0.582, z), (w, 0.002, h), 0)
    pap = S.mesh_obj("Papier%d" % i, bm, [S.listing_paper() if i == 4 else S.flat("PapierBlanc", "#EFECE2", 0.85)])
    pap.rotation_euler = (0, rr.uniform(-0.06, 0.06), 0)
    kit.sphere(loc=(x, 0.578, z + h / 2 - 0.02), r=0.006, material=S.M("red"), segments=10, name="Punaise")
S.postit("NE PAS\nÉTEINDRE", size=0.12, loc=(0.98, 0.58, 1.36), rot=(0, 0, 0.0), tsize=0.022)
cal = S.empty("Calendrier", (-0.62, 0.578, 1.52))
bm = bmesh.new()
S.bm_box(bm, (0, 0, -0.14), (0.26, 0.003, 0.3), 0)
S.bm_box(bm, (0, -0.002, -0.025), (0.26, 0.002, 0.07), 1)
for r_ in range(4):
    for c_ in range(7):
        S.bm_box(bm, (-0.105 + c_ * 0.035, -0.002, -0.09 - r_ * 0.045), (0.028, 0.001, 0.036), 2)
cm = S.mesh_obj("CalendrierCorps", bm, [S.flat("PapierCal", "#F1EEE4", 0.85), S.M("red"), S.flat("CaseCal", "#E2DED2", 0.85)])
cm.parent = cal
S.text_obj("JANVIER 1998", 0.026, S.M("label"), font=S.FREDOKA, parent=cal, loc=(0, -0.0045, -0.025), rot=(math.pi / 2, 0, 0))

# ------------------------------------------------------------------ les cinq ecrans
mats = {}
for st, qi, nom in STATES:
    if st == "hd":
        mats[st] = S.rita_screen("hd", name="E_hd", lines=150, strength=1.45, coat=0.6)
    elif st == "poly":
        mats[st] = S.rita_screen("poly", name="E_poly", lines=150, strength=1.6, coat=0.6)
    elif st == "pixels":
        mats[st] = S.rita_screen("pixels", name="E_pix", lines=150, strength=2.2, cells=(28, 21), levels=4, gap=0.09, coat=0.6)
    elif st == "ascii":
        mats[st] = S.rita_screen("ascii", name="E_ascii", lines=150, strength=2.4, coat=0.6)
    else:
        mats[st] = S.rita_screen("smiley", name="E_smiley", lines=150, strength=2.6, cells=(20, 15), levels=1, gap=0.1, coat=0.6)

m_tape = S.flat("Scotch", "#E8D9A8", 0.6)
CRACK = {}
m_crack = S.flat("Felure", "#0B0F0C", 0.2)
for i, (st, qi, nom) in enumerate(STATES):
    x = (i - 2) * SPACING
    yarc = 0.02 - 0.05 * (i - 2) ** 2
    root, info = S.crt("Ecran_" + st, sw=SW, screen=mats[st], body="beige" if i < 3 else "beige_old")
    tilt = (0, 0, math.radians(-7.0 * (i - 2)))
    if i == 4:
        tilt = (math.radians(-3.0), 0, math.radians(-7.0 * (i - 2) + 5.0))
    root.location = (x, yarc, DESK_Z)
    root.rotation_euler = tilt
    bpy.context.view_layer.update()
    W_ = root.matrix_world
    zs = info["z"]
    front = info["front"]
    # etiquette chevalet devant l'ecran
    card = S.empty("Chevalet_" + st, (x, -0.375, DESK_Z - 0.205), rot=(0, 0, 0))
    bm = bmesh.new()
    S.bm_box(bm, (0, 0, 0.065), (0.44, 0.006, 0.13), 0)
    S.bm_box(bm, (0, -0.0035, 0.065), (0.415, 0.002, 0.105), 1)
    co = S.mesh_obj("Carton", bm, [S.gingham("DamierCarton", 0.0125, "damier", axes="xz"), S.M("label")])
    co.parent = card
    S.text_obj(qi, 0.05, S.M("ink"), font=S.FREDOKA, parent=card, loc=(0, -0.006, 0.083), rot=(math.pi / 2, 0, 0))
    S.text_obj(nom, 0.03, S.flat("EncreRouge", "#B81E33", 0.5), font=S.FREDOKA, parent=card, loc=(0, -0.006, 0.034), rot=(math.pi / 2, 0, 0), offset=0.0)
    # usure progressive
    if i == 1:
        S.postit("", size=0.06, loc=tuple(W_ @ Vector((info["bw"] * 0.38, front - 0.001, zs + info["bh"] * 0.36))), rot=(0, 0, 0.0), name="PostItEcran")
    if i >= 2:
        for (dx, dz, ang) in ((-0.42, 0.42, 38), (0.40, -0.40, -30)) if i >= 3 else ((0.42, 0.42, -40),):
            bm = bmesh.new()
            S.bm_box(bm, (0, 0, 0), (0.09, 0.0015, 0.022), 0)
            tp = S.mesh_obj("Scotch", bm, [m_tape])
            tp.matrix_world = W_ @ Matrix.Translation((info["bw"] * dx, -info["bd"] / 2 - 0.0008, zs + info["bh"] * dz * 0.92)) @ Matrix.Rotation(math.radians(ang), 4, "Y")
    if i >= 3:
        r_ = random.Random(i)
        c0 = Vector((info["w"] * (0.18 if i == 3 else -0.22), front + 0.004, zs + info["h"] * (0.2 if i == 3 else -0.1)))
        CRACK[i] = W_ @ Vector((info["bw"] * 0.47, -info["bd"] * 0.3, info["zc"] + info["bh"] * 0.44))
        spl = []
        for k in range(7 if i == 3 else 10):
            a = r_.uniform(0, 2 * math.pi)
            p = c0.copy()
            pts = [(p.x, p.y, p.z, 1.0)]
            for j in range(5):
                a += r_.uniform(-0.35, 0.35)
                p = p + Vector((math.cos(a), 0, math.sin(a))) * r_.uniform(0.012, 0.03)
                if abs(p.x) > info["w"] / 2 - 0.01 or abs(p.z - zs) > info["h"] / 2 - 0.01:
                    break
                pts.append((p.x, p.y, p.z, 1.0 - j * 0.15))
            if len(pts) > 1:
                spl.append([tuple(W_ @ Vector(q[:3])) + (q[3],) for q in pts])
        S.multi_curve("Felures_" + st, spl, 0.0009, m_crack)
    # les plus abimes fument (boules de fumee, comme la vapeur des tours)
    if i >= 4:
        smk = S.steam_mat("FumeeEcran%d" % i, "#C9C4B8", alpha=0.8, glow="#B8FFB0", glow_k=0.08, z_lo=DESK_Z + 0.3, z_hi=DESK_Z + 1.0, low="#8A857A")
        base = W_ @ Vector((0.04, info["bd"] * 0.5 + SW * 0.55, zs + info["bh"] * 0.5))
        S.steam_puffs(base, n=6 if i == 4 else 3, seed=i + 3, r0=0.026 if i == 4 else 0.018, grow=1.17, rise=(0.0, 0.0, 0.06),
                      drift=(0.05, 0.04, 0.0), mat=smk, name="Fumee%d" % i)
    # cable d'alimentation qui retombe derriere
    S.poly_curve("CableEcran", [tuple(W_ @ Vector((0.05, info["bd"] + SW * 0.9, 0.08))), (x + 0.07, 0.45, DESK_Z + 0.01), (x + 0.12, 0.52, DESK_Z - 0.2)], 0.004, S.M("cable_dark"))

# ------------------------------------------------------------------ accessoires : la pizzeria d'origine a gauche, la casse a droite
pz = S.pizza_box("BoitePizzaRITA", s=0.3, open_deg=98.0, slices=6)
pz.location = (-1.36, -0.1, DESK_Z + 0.001)
pz.rotation_euler = (0, 0, math.radians(-28))
mug = S.empty("Tasse", (-0.62, -0.24, DESK_Z))
bm = bmesh.new()
S.bm_cyl(bm, (0, 0, 0.045), 0.036, 0.09, verts=28, mat=0)
S.bm_cyl(bm, (0, 0, 0.06), 0.0365, 0.022, verts=28, mat=1)
S.bm_cyl(bm, (0, 0, 0.088), 0.031, 0.004, verts=28, mat=2)
mo = S.mesh_obj("TasseCorps", bm, [S.flat("TasseBlanche", "cloth", 0.35, coat=0.6), S.gingham("TasseDamier", 0.008, "damier", axes="xz"), S.flat("Cafe", "#2A1A10", 0.15, coat=1.0)])
S.rounded(mo, 0.004, 2, 40)
mo.parent = mug
ha = kit.torus(loc=(0.042, 0, 0.05), r1=0.022, r2=0.006, rot=(math.pi / 2, 0, 0), material=S.M("label"), name="Anse")
ha.parent = mug
for k, (fx, fy, fr, col) in enumerate(((0.28, -0.27, 25, 0), (0.36, -0.22, -12, 2), (-0.25, -0.3, 70, 1))):
    fd = S.floppy("DisquetteNappe%d" % k, color=S.FLOPPY_COLS[col])
    fd.location = (fx, fy, DESK_Z + 0.001 + k * 0.0034)
    fd.rotation_euler = (0, 0, math.radians(fr))
for k, (lab, kind, fx, fy, fr) in enumerate((("Q", "a", 0.78, -0.3, 20), ("I", "a", 0.86, -0.33, -35), ("?", "m", 1.18, -0.31, 60), ("Échap", "r", 0.69, -0.34, 10))):
    kk = S.keycap(lab, kind=kind, name="ToucheTombee%d" % k)
    kk.location = (fx, fy, DESK_Z + 0.001)
    kk.rotation_euler = (0, math.radians(4 if k % 2 else -6), math.radians(fr))
    kk.scale = (1.6, 1.6, 1.6)
# eclats de verre devant l'ecran du smiley
shard = S.glass("EclatsNappe", tint="#CFEFD0", alpha=0.35, rough=0.05)
rr = random.Random(9)
for k in range(14):
    bm = bmesh.new()
    n_ = 3 + rr.randint(0, 2)
    rad = rr.uniform(0.008, 0.022)
    vs_ = [bm.verts.new((rad * math.cos(2 * math.pi * j / n_ + rr.uniform(-0.4, 0.4)) * rr.uniform(0.5, 1.3), rad * math.sin(2 * math.pi * j / n_) * rr.uniform(0.5, 1.3), 0.0)) for j in range(n_)]
    bm.faces.new(vs_)
    o_ = S.mesh_obj("Eclat%d" % k, bm, [shard], recalc=False)
    o_.location = (0.95 + rr.uniform(-0.25, 0.3), rr.uniform(-0.34, -0.2), DESK_Z + 0.002)
    o_.rotation_euler = (rr.uniform(-0.1, 0.1), rr.uniform(-0.1, 0.1), rr.uniform(0, 6.3))
# le smiley crepite encore
P4 = CRACK[4]
S.sparks(tuple(P4), (0.8, -0.5, 0.6), n=int(A("nspk", "40")), cone=60.0, reach=0.22, seed=4, gravity=0.7, name="EtincellesSmiley", e=30.0)
S.glow_sprite(tuple(P4 + Vector((0.005, -0.01, 0))), 0.03, "#FFD27A", 4.0, (0.0, -3.6, 1.5), name="HaloSmiley")

# ------------------------------------------------------------------ lumiere
top = kit.area((0, -0.4, 2.6), (0, 0.1, 0.8), size=3.2, energy=float(A("top_e", "90")), color=S.lin("neon"))
top.data.shape = "RECTANGLE"
top.data.size = 3.4
top.data.size_y = 1.0
key = kit.area((-1.7, -2.0, 1.7), (0, 0.1, 1.0), size=1.2, energy=float(A("key_e", "70")), color=S.lin("#FFE2B8"))
rim = kit.area((1.8, 1.4, 2.0), (0, 0.1, 1.0), size=1.5, energy=float(A("rim_e", "60")), color=S.lin("#DFF5D5"))
# lampe de bureau chaude, a droite
lamp_pos = Vector((1.55, -0.05, DESK_Z + 0.55))
lp_ = kit.point(tuple(lamp_pos), energy=float(A("lamp_e", "45")), color=S.lin("#FFC98A"), radius=0.05)
bm = bmesh.new()
S.bm_cyl(bm, (1.6, 0.05, DESK_Z + 0.015), 0.09, 0.03, verts=28, mat=0)
S.bm_cyl(bm, (1.6, 0.05, DESK_Z + 0.3), 0.012, 0.56, verts=12, mat=0)
S.bm_cyl(bm, (1.56, -0.03, DESK_Z + 0.6), 0.09, 0.12, verts=28, mat=0, r2=0.04)
lampo = S.mesh_obj("LampeBureau", bm, [S.M("red")])
S.rounded(lampo, 0.006, 2, 40)
S.glow_sprite(tuple(lamp_pos + Vector((0, 0, -0.02))), 0.05, "#FFD9A0", 3.0, (0, -2.5, 1.1), name="HaloLampe")
# lueur verte des ecrans sur la nappe
for i in range(5):
    x = (i - 2) * SPACING
    gl_ = kit.area((x, -0.12, DESK_Z + 0.24), (x, -0.5, DESK_Z), size=0.3, energy=float(A("glow_e", "6.0")), color=S.lin("#7CFF6B"))
    gl_.data.use_shadow = False

cam = S.Cam((0.0, float(A("cy", "-3.6")), float(A("cz", "1.5"))), (0.0, 0.1, float(A("tz", "0.99"))), lens=float(A("lens", "48")))
if A("dof", "1") == "1":
    cam.ob.data.dof.use_dof = True
    cam.ob.data.dof.focus_distance = float(A("focus", "3.62"))
    cam.ob.data.dof.aperture_fstop = float(A("fstop", "5.6"))
S.post(bloom=0.45, threshold=0.95, vignette=0.2)
S.finish()
