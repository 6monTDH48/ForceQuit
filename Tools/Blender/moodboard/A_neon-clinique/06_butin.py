# 06_butin : le butin en plan rapproche sur le caillebotis, au pied d'une baie eventree : verre, cuivre, puces dorees,
# barrettes, carte graphique encore allumee, touches perdues. Lumiere froide d'allee, lueur glacier sous le caillebotis,
# braise ambre ; etiquettes de ramassage en calque (l'ambre est la couleur de l'argent).
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/06_butin.py sortie.png [pct=50 samples=16] [ui=0]
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731
V = lambda k, d: [float(v) for v in A(k, d).split(",")]  # noqa: E731

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.1"), vend=30.0)
cam = S.Cam(tuple(V("cam", "0.0,-0.55,0.2")), tuple(V("tgt", "0.03,0.25,0.08")), lens=F("lens", "36"), clip_start=0.01)

# ------------------------------------------------------------------ caillebotis en vraie geometrie, lueur dessous
m_bar = S.m_paint("A_Barreaux", col=tuple(c * 0.9 for c in S.C["sol"]), rough=0.3, metal=0.55, coat=0.5, coat_r=0.06, wear=0.55, wear_scale=40.0)
bm = bmesh.new()
X0, X1, Y0, Y1 = -1.4, 1.4, -1.2, 1.6
x = X0
while x <= X1:
    S.bm_box(bm, (x, (Y0 + Y1) / 2, -0.015), (0.003, Y1 - Y0, 0.03), 0)
    x += 0.024
y = Y0
while y <= Y1:
    S.bm_box(bm, (0, y, -0.004), (X1 - X0, 0.004, 0.008), 0)
    y += 0.06
gr = S.mesh_obj("Caillebotis", bm, [m_bar])
S.bevel(gr, 0.0008, 1, 35)
far = kit.plane(loc=(0, 6, 0), size=1.0, material=S.m_grating(under=S.E["glacier"], under_s=0.1), name="SolLoin")
far.scale = (14, 9, 1)
m_ug = S.newmat("A_LueurDessous")
g = S.G(m_ug)
n = g.noise(g.pos(), 1.6, 3.0, 0.5)
out = g.out()
e = g.node("ShaderNodeEmission")
g.put(e.inputs["Color"], (0.3, 0.7, 1.0))
g.put(e.inputs["Strength"], g.m("MULTIPLY", g.mr(n, 0.3, 0.75, 0.15, 1.0), F("under_e", "0.9")))
g.link(e.outputs[0], out.inputs["Surface"])
kit.plane(loc=(0, 0.2, -0.22), size=4.0, material=m_ug, name="Plenum")
for xx in (-0.6, 0.0, 0.6):
    kit.cylinder(loc=(xx, 0.2, -0.12), r=0.03, depth=3.0, rot=(math.radians(90), 0, 0), material=S.m_simple("A_GaineSous", (0.01, 0.02, 0.04), 0.4),
                 verts=12, name="Gaine")

# ------------------------------------------------------------------ baies eventrees au fond (flou), etincelles qui tombent
for i, xx in enumerate((-1.2, -0.6, 0.0, 0.6, 1.2)):
    root, info = S.rack_hero("BaieFond%d" % i, seed=40 + i, glass=(i != 3), dead=(i == 3))
    root.location = (xx, F("rack_y", "1.25"), 0.0)
# la baie morte crache encore : gerbe ambre qui retombe sur le caillebotis, au fond a droite
S.sparks(Vector((0.6, 1.2, 0.3)), Vector((-0.25, -1.0, -0.15)), Vector((0, -1, 0)), n=int(A("n_spark", "45")), cone=55, reach=0.6, seed=5, frac=0.8, ntrails=6,
         thick=1.0, length=0.7, name="EtincellesFond")
S.limit(kit.point((0.6, 1.1, 0.3), energy=F("spark_e", "6"), color=(1.0, 0.5, 0.15), radius=0.05), 2.0)
# balisage glacier au pied des baies (bande de voyants dans le caillebotis)
m_bal = S.emis("A_Balisage", S.E["glacier"], F("bal_e", "14"))
bmb = bmesh.new()
for k in range(48):
    S.bm_box(bmb, (-1.41 + k * 0.06, 1.13, 0.001), (0.022, 0.008, 0.002), 0)
S.mesh_obj("Balisage", bmb, [m_bal])

# ------------------------------------------------------------------ le tas
rr = random.Random(3)
g1 = S.gpu("CarteHeros", glow=F("gpu_glow", "6"))
g1.matrix_world = Matrix.Translation((0.04, 0.16, F("gpu_z", "0.03"))) @ Matrix.Rotation(math.radians(F("gpu_rz", "-16")), 4, "Z") @ Matrix.Rotation(math.radians(F("gpu_rx", "38")), 4, "X")
g2 = S.gpu("CarteCassee", glow=0.0)
g2.matrix_world = Matrix.Translation((-0.42, 0.42, 0.004)) @ Matrix.Rotation(math.radians(62), 4, "Z") @ Matrix.Rotation(math.radians(180), 4, "X") \
    @ Matrix.Translation((0, 0, -0.035))
for k, (x_, y_, a_, tz) in enumerate(((-0.2, -0.05, 38, 0.0), (0.27, -0.1, -72, 0.0), (0.06, 0.24, -12, 0.0), (0.36, 0.3, 50, 0.0))):
    r_ = S.ram_stick("Barrette%d" % k)
    r_.matrix_world = Matrix.Translation((x_, y_, 0.001 + tz)) @ Matrix.Rotation(math.radians(a_), 4, "Z") @ Matrix.Rotation(math.radians(rr.uniform(-6, 6)), 4, "X")
for k, (c, sd) in enumerate((((-0.32, 0.12, 0.0), 2), ((0.3, 0.18, 0.0), 5), ((0.08, -0.28, 0.0), 9))):
    S.copper_coil("Cuivre%d" % k, c, seed=sd, n_wires=4, radius=0.035, length=0.22)
for k, (lab, x_, y_, a_) in enumerate((("Échap", 0.31, -0.24, 0.5), ("F4", -0.36, -0.2, -0.4), ("Q", -0.1, -0.33, 1.2))):
    fk = S.flying_key(lab, 1.0, (x_, y_, 0.0), cam, seed=70 + k)
    fk.matrix_world = Matrix.Translation((x_, y_, 0.0)) @ Matrix.Rotation(a_, 4, "Z") @ Matrix.Scale(1.0, 4)
chip = S.chip_proto()
chip_or = S.chip_proto("PuceOrProto", lid=True)
flake = S.flake_proto()
pin = S.pin_proto()
shards = [S.shard_proto("EclatProto%d" % i, s=1.6, seed=i) for i in range(3)]
kit.scatter(chip, *S.floor_points(int(A("n_chip", "55")), 11, (0.0, 0.05), (0.55, 0.45), z=0.0012, scale=(1.5, 2.4), power=0.8), name="Puces")
# critique : les puces se lisaient en carres gris ; la moitie porte un capot dore (la « puce doree » du HUD)
kit.scatter(chip_or, *S.floor_points(int(A("n_chip_or", "60")), 31, (0.0, 0.05), (0.55, 0.45), z=0.0012, scale=(1.5, 2.4), power=0.8), name="PucesOr")
# et quelques-unes chevauchent le bord bas de la carte : elle repose dans le tas au lieu de flotter au-dessus
for k in range(7):
    u = -0.1 + k * 0.034
    pc_ = g1.matrix_world @ Vector((u, -0.062 + rr.uniform(-0.006, 0.004), 0.0))
    kit.instance(chip_or if k % 2 else chip, (pc_.x, pc_.y - 0.004, 0.003 + rr.uniform(0.0, 0.002)), rot=(rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), rr.uniform(0, 6.3)),
                 scale=(2.2, 2.2, 2.2), name="PuceBord%d" % k)
kit.scatter(flake, *S.floor_points(260, 12, (0.0, 0.05), (0.6, 0.5), z=0.0006, scale=(1.0, 1.8), power=0.7), name="Paillettes")
kit.scatter(pin, *S.floor_points(200, 13, (0.0, 0.05), (0.6, 0.5), z=0.0008, scale=(0.9, 1.4), power=0.7), name="Broches")
for i, sh in enumerate(shards):
    pts, rots, scl = S.floor_points(70, 20 + i, (0.0, 0.1), (0.7, 0.55), z=0.002, scale=(0.8, 2.6), power=0.8)
    rots = [(rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), r[2]) for r in rots]
    kit.scatter(sh, pts, rots, scl, name="Eclats%d" % i)
# quelques puces debout dans les fentes du caillebotis
pts = [(rr.uniform(-0.5, 0.5), rr.uniform(-0.2, 0.4), -0.002) for _ in range(18)]
kit.scatter(chip, pts, [(rr.uniform(1.0, 1.4), 0, rr.uniform(0, 6.3)) for _ in pts], [(2.0, 2.0, 2.0)] * len(pts), name="PucesFentes")
# trois puces heros, bien lisibles, la ou pointe l'etiquette
for k, (x_, y_, a_) in enumerate(((-0.17, 0.06, 0.3), (-0.145, 0.085, 1.1), (-0.2, 0.09, 2.2))):
    hc = kit.instance(chip_or if k != 1 else chip, (x_, y_, 0.0015), rot=(0, 0, a_), scale=(2.6, 2.6, 2.6), name="PuceHeros%d" % k)
    hc.hide_render = False
    hc.hide_viewport = False
# eclats de verre plus grands autour de la carte, pour les reflets
big = [S.shard_proto("GrosEclatProto%d" % i, s=3.2, seed=30 + i) for i in range(2)]
for i, sh in enumerate(big):
    pts, rots, scl = S.floor_points(14, 40 + i, (0.02, 0.12), (0.4, 0.3), z=0.003, scale=(0.8, 1.4), power=0.9)
    rots = [(rr.uniform(-0.25, 0.25), rr.uniform(-0.25, 0.25), r[2]) for r in rots]
    kit.scatter(sh, pts, rots, scl, name="GrosEclats%d" % i)
# braise : une puce encore rouge
kit.sphere(loc=(0.15, 0.0, 0.006), r=0.006, material=S.emis("A_Braise", (1.0, 0.35, 0.05), 40.0), segments=12, name="Braise")
S.limit(kit.point((0.15, 0.0, 0.05), energy=F("ember_e", "0.6"), color=(1.0, 0.45, 0.12), radius=0.01), 0.6)

# ------------------------------------------------------------------ lumieres
key = S.area_rect((-0.7, -0.35, 1.5), (0.0, -0.05, 0.0), 1.4, 0.25, F("key_e", "30"), (0.75, 0.88, 1.0), name="Allee")
key.data.spread = math.radians(F("spread", "70"))  # boite a nid d'abeille : la lumiere reste sur le butin, les baies restent sombres
rim = S.area_rect((0.2, 1.0, 0.55), (0.0, 0.0, 0.0), 1.0, 0.4, F("rim_e", "22"), (0.5, 0.82, 1.0), name="ContreJour")
warm = S.area_rect((0.9, -0.2, 0.35), (0.05, 0.08, 0.02), 0.3, 0.3, F("warm_e", "4"), (1.0, 0.62, 0.3), name="Chaud")
S.limit(warm, 2.0)
S.hall_fog(F("fog", "0.05"), (-2, -1.0, -0.3), (2, 3.5, 2.5), glow=0.0, top=0.6, top_z=(0.1, 2.0), name="BrumeFond")
cam.dof(F("focus", str(round(cam.depth((0.06, 0.1, 0.03)), 3))), F("fstop", "4"))
S.post(bloom=F("bloom", "0.5"), threshold=F("thr", "0.9"), vignette=F("vig", "0.35"), lift=0.5, dispersion=0.003, streaks=F("streaks", "0.18"),
       streak_thr=F("sthr", "5"))

ITEMS = {"gpu": (0.04, 0.16, 0.07), "ram": (0.36, 0.3, 0.004), "chip": (-0.17, 0.06, 0.004), "cuivre": (-0.32, 0.12, 0.01)}
for k_, p_ in ITEMS.items():
    print("SCREEN", k_, cam.scr(p_))

OUT = kit.out_path()
if A("dry", "0") == "1":
    pass
elif A("ui", "1") == "1":
    clean = os.path.splitext(OUT)[0] + "_clean.png"
    S.render(clean)
    ov = S.Overlay("Etiquettes")
    AMB = S.rgb("#FFB347")
    INK = S.rgb("#0B0F16")
    WH = S.rgb("#EAF6FF")
    W, H = 1920, 1080

    def tag(p, text, sub, dx, dy):
        sx, sy, _ = cam.scr(p)
        x, y = sx * W, (1 - sy) * H
        x2, y2 = x + dx, y + dy
        ov.ring(x, y, 9, 2, AMB, glow=True)
        ov.line(x + (6 if dx > 0 else -6), y + (dy / abs(dy) * 6 if dy else 0), x2, y2, 2, AMB, alpha=0.9, glow=True)
        al = "LEFT" if dx > 0 else "RIGHT"
        tx = x2 + (8 if dx > 0 else -8)
        wbox = 26 * 0.62 * len(text) + 24
        bx = tx - 10 if dx > 0 else tx - wbox + 10
        ov.rect(bx, y2 - 34, wbox, 62, INK, alpha=0.6, r=4)
        ov.text(tx, y2 - 6, 30, text, AMB, font=S.MONO, align=al, weight=0.03, glow=True)
        ov.text(tx, y2 + 17, 18, sub, WH, align=al, weight=0.01, alpha=0.9)

    tag(ITEMS["gpu"], "+120 €", "carte graphique", F("t1x", "150"), F("t1y", "-150"))
    tag(ITEMS["ram"], "+6 €", "barrette", F("t2x", "-170"), F("t2y", "110"))
    tag(ITEMS["chip"], "+0,40 €", "puce", F("t3x", "-120"), F("t3y", "-130"))
    ov.render(clean, OUT, glow_sigma=5.0, glow_opacity=0.6)
    if A("keep_clean", "0") != "1":
        os.remove(clean)
else:
    S.render(OUT)
