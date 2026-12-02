# FORCE QUIT - direction B « Beige 1998 » - 06 : le butin
# Plan rapproche au ras du faux plancher perfore (le caillebotis de 1998) : barrettes de memoire, carte 3D, puces
# dorees, fils de cuivre, eclats de dalle cathodique au phosphore encore vert, touches « Q » et « I ».
# Au fond, l'ecran implose fume sa poussiere verte. Calque d'interface : valeurs du butin et invite « Ramasser ».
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
S.world_office("#B4AD9B", float(A("amb", "0.07")))
sc.eevee.volumetric_end = 30.0

# ------------------------------------------------------------------ sol et allee floue derriere
fl = kit.plane(loc=(0, 4, 0), size=1.0, material=S.raised_floor(r=0.0062), name="FauxPlancher")
fl.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.35
fl.scale = (8, 12, 1)
scr_face = S.rita_screen("hd", name="EcranBaieRITA", lines=90, strength=1.3, white_core=0.15)
protos = [S.baie("BaieA", seed=3, top="crt", screen=scr_face, seg="66"), S.baie("BaieB", seed=4, top="printer", seg="33")]
sets = [([], []), ([], [])]
rr = random.Random(3)
for side, x in ((-1, -0.85), (1, 1.05)):
    for k in range(10):
        y = 0.7 + k * 0.92
        i = rr.choice((0, 0, 1))
        sets[i][0].append((x, y, 0.0))
        sets[i][1].append((0, 0, -math.pi / 2 if side < 0 else math.pi / 2))
for i, p_ in enumerate(protos):
    kit.scatter(p_, sets[i][0], sets[i][1], None, name="Baies%d" % i)
# ecran implose, couche sur le flanc, qui fume sa poussiere de phosphore
CX, CY = float(A("crt_x", "0.42")), float(A("crt_y", "1.7"))
dead, di = S.crt_proto("EcranImplose", sw=0.34, screen=S.rita_screen("pixels", name="EcranMort", lines=80, strength=0.9), body="beige_old")
dead.location = (CX, CY, 0.0)
dead.rotation_euler = (0, math.radians(-6), math.radians(200))
CAMP = (float(A("cx", "0.0")), float(A("cy", "-0.62")), float(A("cz", "0.13")))
S.glow_sprite((CX - 0.04, CY - 0.18, 0.16), 0.32, "#7CFF6B", float(A("dust_e", "0.6")), CAMP, name="NuagePhosphore", power=2.5)
gp = kit.point((CX - 0.05, CY - 0.25, 0.15), energy=float(A("crt_light", "5")), color=S.lin("#7CFF6B"), radius=0.1)
gp.data.use_shadow = False

# ------------------------------------------------------------------ le butin
LP = S.loot_protos()
ram = S.ram_stick("Barrette")
ram2 = S.ram_stick("BarretteBleue", pcb="#2F5FB3")
S.hide(ram)
S.hide(ram2)


def place(o, loc, rz=0.0, tilt=(0.0, 0.0), s=1.0):
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(tilt[0]), 4, "X") @ Matrix.Rotation(math.radians(tilt[1]), 4, "Y") @ Matrix.Scale(s, 4)
    return o


g3 = S.gpu98("Carte3D")
bpy.context.view_layer.update()
card = S.join(S.flatten(g3), "Carte3D")
GPU = Vector((float(A("gpx", "0.0")), float(A("gpy", "0.13")), 0.042))
place(card, GPU, 8, (62, 0), 1.0)
place(S.copy_obj(ram), (-0.07, 0.0, 0.004), 18, (6, 0), 1.0)
RAMB = Vector((0.075, 0.035, 0.024))
place(S.copy_obj(ram2), RAMB, -24, (38, 0), 1.0)
fd = S.floppy("Disquette", color=S.FLOPPY_COLS[2])
place(fd, (0.16, 0.12, 0.002), -28, (0, 0))
fd2 = S.floppy("Disquette2", color=S.FLOPPY_COLS[3])
place(fd2, (-0.17, 0.1, 0.004), 35, (5, 0))
CHIPS = [(-0.02, -0.06, 0.004, 10, (0, 0)), (0.06, -0.1, 0.003, -25, (0, 0)), (-0.075, 0.01, 0.0095, 40, (4, 0)), (0.11, -0.02, 0.003, 5, (0, 6)),
         (-0.13, -0.05, 0.003, -12, (0, 0)), (0.02, 0.05, 0.006, 22, (8, 0)), (0.15, 0.04, 0.004, 33, (0, 0))]
for i, (x, y, z, rz, tl) in enumerate(CHIPS):
    place(S.copy_obj(LP["puce"]), (x, y, z), rz, tl, 1.35)
for i in range(10):
    r_ = random.Random(40 + i)
    place(S.copy_obj(LP["dip"]), (r_.uniform(-0.22, 0.24), r_.uniform(-0.08, 0.22), 0.002), r_.uniform(0, 360), (0, 0), 1.1)
for i, (x, y) in enumerate(((-0.12, 0.05), (0.15, -0.065), (-0.2, -0.03))):
    cw = S.copper_wire("Cuivre%d" % i, seed=11 + i, n=7, length=0.15)
    cw.location = (x, y, 0.006)
    cw.scale = (1.0, 1.0, 0.22)
for i, (x, y, rz, s_) in enumerate(((-0.19, 0.06, 20, 0.045), (0.21, 0.09, -40, 0.055), (0.07, 0.11, 70, 0.035), (-0.26, 0.2, 10, 0.06),
                                     (0.27, -0.02, 130, 0.04), (0.1, 0.24, 200, 0.05), (-0.08, 0.2, 90, 0.04))):
    sh = S.phosphor_shard("EclatEcran%d" % i, seed=i + 2, size=s_, glow=float(A("shard_e", "1.8")))
    place(sh, (x, y, 0.005), rz, (random.Random(i).uniform(-8, 8), 0), 1.0)
KEYS = []
for i, (lab, kind, x, y, rz, tilt) in enumerate((("Q", "a", 0.125, -0.08, -14, (52, 0)), ("I", "a", 0.156, -0.076, 6, (48, 0)),
                                                  ("Échap", "r", -0.11, -0.085, 25, (0, 0)), ("Suppr", "m", 0.2, 0.02, -60, (0, 25)))):
    k = S.keycap(lab, kind=kind, name="Touche_" + lab)
    place(k, (x, y, 0.0 if tilt == (0, 0) else (0.011 if lab in ("Q", "I") else 0.006)), rz, tilt, 1.45 if lab in ("Q", "I") else 1.0)
    KEYS.append((lab, (x, y, 0.01)))


# premier plan, hors de la zone nette
place(S.copy_obj(LP["puce"]), (0.2, -0.22, 0.003), 50, (0, 0), 1.35)
kf = S.keycap("Entrée", kind="m", name="ToucheAvant")
place(kf, (0.06, -0.27, 0.0), -20, (0, 0), 1.0)


def floor_pts(n, seed, ext=(0.32, 0.25), center=(0.0, 0.06), scale=(0.8, 1.5), z=0.0015, power=0.8, ymin=-0.09):
    r_ = random.Random(seed)
    pts, rots, scl = [], [], []
    while len(pts) < n:
        x = center[0] + r_.uniform(-1, 1) * ext[0] * (r_.random() ** power)
        y = center[1] + r_.uniform(-1, 1) * ext[1] * (r_.random() ** power)
        if y < ymin:
            continue
        pts.append((x, y, z))
        rots.append((r_.uniform(-0.2, 0.2), r_.uniform(-0.2, 0.2), r_.uniform(0, 6.3)))
        s = r_.uniform(*scale)
        scl.append((s, s, s))
    return pts, rots, scl


kit.scatter(LP["paillette"], *floor_pts(220, 1, scale=(1.0, 2.2)), name="Paillettes")
kit.scatter(LP["broche"], *floor_pts(140, 2, scale=(1.0, 1.8), z=0.0007), name="Broches")
kit.scatter(LP["verre"], *floor_pts(260, 3, ext=(0.45, 0.6), center=(0.0, 0.3), scale=(0.6, 2.2), ymin=-0.05), name="Verre")
kit.scatter(LP["plastique"], *floor_pts(30, 4, ext=(0.4, 0.4), center=(0.0, 0.25), scale=(0.7, 1.6), ymin=0.0), name="Plastique")
dust = kit.sphere(r=0.0009, material=S.emit("PoussierePhosphore", "#8CFF7A", 14.0), segments=6, name="PoussiereProto")
kit.scatter(dust, *floor_pts(400, 5, ext=(0.5, 0.7), center=(0.05, 0.35), scale=(0.6, 1.6), z=0.001, power=0.5, ymin=-0.05), name="Poussiere")
r_ = random.Random(9)
air = [(CX - 0.1 + r_.uniform(-0.4, 0.4), CY - 0.25 + r_.uniform(-0.4, 0.3), r_.uniform(0.02, 0.4)) for _ in range(180)]
kit.scatter(dust, air, None, [(s, s, s) for s in [r_.uniform(0.8, 2.4) for _ in air]], name="PoussiereAir")

cam = S.Cam(CAMP, (float(A("tx", "0.0")), 0.06, float(A("tz", "0.045"))), lens=float(A("lens", "50")))
C = cam.C
for lab, p in KEYS:
    print("SCREEN key", lab, cam.scr(p))

# ------------------------------------------------------------------ eclats de lumiere sur l'or et les contacts
for i, (p, s_) in enumerate((((-0.02, -0.06, 0.009), 0.012), ((0.06, -0.1, 0.008), 0.011), ((-0.075, 0.01, 0.015), 0.011), ((0.02, 0.05, 0.012), 0.009),
                             ((RAMB.x - 0.03, RAMB.y - 0.012, RAMB.z - 0.004), 0.01), ((GPU.x - 0.04, GPU.y - 0.03, 0.012), 0.008), ((0.15, 0.04, 0.008), 0.008))):
    S.sparkle(p, s_ * float(A("spk", "1.0")), C, cam.X, strength=float(A("spk_e", "40")), name="Scintille%d" % i, rot=0.25 * i)

# ------------------------------------------------------------------ lumiere
top = kit.area((0.0, 0.25, 2.4), (0.0, 0.25, 0.0), size=1.6, energy=float(A("top_e", "38")), color=S.lin("#F4F7E8"))
key = kit.area((-0.5, -0.45, 0.36), (0.0, 0.03, 0.0), size=0.25, energy=float(A("key_e", "22")), color=S.lin("#FFD9A0"))
rim = kit.area((0.3, 1.1, 0.75), (0.0, 0.03, 0.0), size=0.35, energy=float(A("rim_e", "16")), color=S.lin("#E8F4FF"))
rim2 = kit.area((-0.45, 0.6, 0.25), (0.0, 0.03, 0.0), size=0.3, energy=float(A("rim2_e", "12")), color=S.lin("#FFE6C0"))
# reflet dans les capots dores : petite source chaude basse derriere le tas (direction miroir de la camera)
glint = kit.area((float(A("gl_x", "0.05")), float(A("gl_y", "0.8")), float(A("gl_z", "0.17"))), (0.0, 0.0, 0.0), size=0.16, energy=float(A("glint_e", "9")), color=S.lin("#FFE2A8"))
for L_ in (top, key, rim, rim2, glint):
    L_.data.volume_factor = 0.0
for k in range(4):
    S.lamp_bar((0.1, 0.8 + k * 2.4, 3.0), 1.2, float(A("aisle_e", "28")), "neon", shadow=False)
S.haze(float(A("haze", "0.03")), center=(0.1, 2.2, 0.6), size=(3.0, 4.0, 1.2), top=(0.0, 1.0, 0.3), anis=0.4)
if A("dof", "1") == "1":
    cam.ob.data.dof.use_dof = True
    cam.ob.data.dof.focus_distance = (Vector((0.0, 0.02, 0.01)) - C).dot(-cam.Z)
    cam.ob.data.dof.aperture_fstop = float(A("fstop", "14"))
S.post(bloom=0.7, threshold=0.85, vignette=0.28)

# ================================================================== calque : valeurs du butin, invite
U_ = S.UI()
INK = S.UI_INK


def pop(p3, text, dx=0, dy=-70, cap=30, tilt=0.0):
    sx, sy, _ = cam.scr(p3)
    x, y = sx * 1920 + dx, (1 - sy) * 1080 + dy
    mk = U_.mark()
    w = U_.measure(text, cap) + 70
    h = cap + 30
    U_.rrect(x - w / 2 + 7, y - h / 2 + 9, w, h, h / 2, INK, 0.3)
    U_.rrect(x - w / 2 - 4, y - h / 2 - 4, w + 8, h + 8, h / 2 + 4, INK)
    U_.rrect(x - w / 2, y - h / 2, w, h, h / 2, "beige_light")
    U_.rrect(x - w / 2 + 14, y - h / 2 + 5, w - 28, 8, 4, "#FFFFFF", 0.4)
    cx_ = x - w / 2 + 26
    U_.circle(cx_, y, 15, INK)
    U_.circle(cx_, y, 12, "postit")
    U_.text("€", cx_, y + 7.5, 15, INK, align="CENTER")
    U_.text(text, cx_ + 22, y + cap / 2, cap, INK, align="LEFT")
    U_.poly([(x - 9, y + h / 2 + 2), (x + 9, y + h / 2 + 2), (x, y + h / 2 + 14)], INK)
    U_.poly([(x - 5, y + h / 2 - 1), (x + 5, y + h / 2 - 1), (x, y + h / 2 + 8)], "beige_light")
    U_.rotate(mk, x, y, tilt)


pop((CHIPS[2][0], CHIPS[2][1], 0.012), "+0,40 €", dy=-62, tilt=-4)
pop((RAMB.x, RAMB.y, RAMB.z + 0.02), "+2 €", dy=-78, tilt=3)
pop((GPU.x, GPU.y + 0.01, 0.09), "+15 €", dy=-56, tilt=-2, cap=34)
# invite de ramassage : touche E
KX, KY = 960 - 150, 952
U_.keycap(KX, KY, 74, 64, "E", cap=30)
U_.label("Ramasser", KX + 96, KY + 8, cap=26, fill="cloth", ink=INK, pad=(18, 12))
S.finish(ui=U_)
