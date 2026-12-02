# Piste 2 « Q-RITA » : le Q de QUIT est la tête de RITA.
# Écran rond, cerclage crème, micro-casque rouge ; la queue du Q est son câble d'alimentation, dont la prise vient
# d'être arrachée (étincelles). Lettres Fredoka Bold en volume, face blanc papier, flancs bleus tramés, contour d'encre,
# puis liseré blanc, encre et ombre nuit : un logo-autocollant qui contient sa propre icône (la tête seule).
#   render.sh logo_2.py logo_2.png                 (fond transparent, ~2400 px de large)
#   render.sh logo_2.py logo_2_apercu.png mode=apercu plate=<fond 1920 x 1080>
import os
import sys
import math
import bmesh
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "C_bd-saturee"))
import bpy  # noqa: E402
import logo_bd as L  # noqa: E402
from mathutils import Vector  # noqa: E402

st = L.st
A = L.A
sc = L.setup(samples=32)
cam = L.front_camera(dist=40.0, lens=70.0)
L.lights(key=(-0.45, -0.55, -0.7), rim=(1.0, 0.3, -0.45), rim_c=A("rimc", "cyan"))

INK = float(A("ink", "0.046"))
DEPTH = float(A("depth", "0.26"))
FACE = L.face_mat("q_face", A("face", "blanc"), A("face2", "#E4DDF2"), split=float(A("split", "-0.16")))
SIDE = L.side_mat("q_flanc", A("side", "bleu"), rim=0.0, bias=0.0)
SP = float(A("sp", "1.03"))
root = st.empty("Logo")

# ------------------------------------------------------------------ ligne 1 : FORCE
w1, L1, wd1 = L.word("FORCE", size=1.0, depth=DEPTH, mats=(FACE, SIDE), spacing=SP, parent=root, name="FORCE",
                    cuts={"C": float(A("ccut", "0.9"))}, kern=[0, 0, 0, 0, float(A("kern_e", "0.12"))])
Y1 = float(A("y1", "0.52"))
w1.location = (float(A("x1", "0.0")), Y1, 0.0)
for i, (o, r, dy) in enumerate(zip(L1, (-4, 2, -2, 3, -3), (0.0, 0.02, -0.01, 0.02, 0.0))):
    o.rotation_euler.z = math.radians(r)
    o.location.y += dy
    o.location.z = 0.03 * i

# ------------------------------------------------------------------ ligne 2 : [RITA] U I T
S2 = float(A("s2", "1.08"))
w2, L2, wd2 = L.word("UIT", size=S2, depth=DEPTH * S2, mats=(FACE, SIDE), spacing=SP, parent=root, name="UIT")
bpy.context.view_layer.update()
CAP = max(o.dimensions.y for o in L2)             # hauteur des capitales
K = float(A("hk", "1.42")) * CAP / 2.52           # échelle de la tête : cerclage ~1,4 capitale
HEAD_W = 2 * 1.3 * K
GAP = float(A("gap", "0.04"))
Y2 = float(A("y2", "-0.66"))
total = HEAD_W + GAP + wd2
x_left = -total / 2 + float(A("x2", "0.0"))
w2.location = (x_left + HEAD_W + GAP + wd2 / 2, Y2, 0.0)
for i, (o, r, dy) in enumerate(zip(L2, (3, -2, 4), (0.0, 0.015, -0.01))):
    o.rotation_euler.z = math.radians(r)
    o.location.y += dy
for o in L1 + L2:
    L.ink_shell(o, INK)

head = st.rita(A("expr", "panique"), "hd", name="RITA_Q", headset=True, ink_w=INK / K, fog=0.0)
head.parent = root
head.scale = (K, K, K)
head.location = (x_left + HEAD_W / 2, Y2 + CAP / 2 + float(A("hy", "0.02")), float(A("hz", "0.1")))
head.rotation_euler = (0.0, 0.0, math.radians(float(A("hr", "-8"))))

# ------------------------------------------------------------------ queue du Q : câble d'alimentation, prise arrachée
cab_m = st.toon("q_cable", A("cable", "jaune"), rim=1.0, gloss=0.0)
ang = math.radians(float(A("qa", "-50")))
d = Vector((math.cos(ang), math.sin(ang), 0.0))
nrm = Vector((-d.y, d.x, 0.0))
R0, R1 = float(A("qr0", "0.9")), float(A("qr1", "2.0"))
bend = float(A("qbend", "0.16"))
pts = []
for i in range(7):
    t = i / 6
    r = R0 + (R1 - R0) * t
    p = d * r + nrm * (bend * math.sin(math.pi * t))
    pts.append((p.x, p.y, 0.22 + 0.05 * t))
cable = st.tube("CableQ", pts, float(A("qw", "0.15")), cab_m, parent=head, res=6)
L.hull(cable, INK / K)
end = Vector(pts[-1])
tang = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
plug_root = st.empty("Prise", end, head)
plug_root.rotation_euler = (0.0, 0.0, math.atan2(tang.y, tang.x))
plug_m = st.toon("q_prise", A("plug", "rouge"), rim=1.0, gloss=0.6)
bm = bmesh.new()
st.bm_gridbox(bm, (0.21, 0.0, 0.0), (0.44, 0.4, 0.3), n=(3, 3, 2), pillow=(0.03, 0.03, 0.03))
plug = st.mesh_obj("PriseCorps", bm, [plug_m], plug_root)
st.bevel(plug, 0.06, 2, 40)
L.hull(plug, INK / K)
pin_m = st.toon("q_broche", "acier", rim=1.0, gloss=1.0)
for s_ in (-1, 1):
    bm = bmesh.new()
    st.bm_box(bm, (0.52, s_ * 0.095, 0.0), (0.22, 0.055, 0.11), 0)
    pin = st.mesh_obj("Broche", bm, [pin_m], plug_root)
    L.hull(pin, INK * 0.7 / K)

# ------------------------------------------------------------------ panique : traits de tremblement, gouttes
bpy.context.view_layer.update()
ink_m = st.flat("f_encre", "encre")
for (x, y, r, rot) in ((1.2, 1.5, 0.13, -28), (1.62, 1.28, 0.09, -48)):
    g = st.empty("Goutte", (x, y, 0.35), head)
    g.rotation_euler.z = math.radians(rot)
    L.inked("goutte", st.drop_pts(0.0, 0.0, r), "#D8F6FF", w=0.045, parent=g)

# étincelles de la prise arrachée
tip = head.matrix_world @ (end + tang * 0.85)
st.spark(tip + Vector((0.0, 0.0, 0.6)), size=float(A("spk", "0.3")), n=8, c="jaune", core="blanc", w=0.022, seed=4, tilt=10)
for (dx, dy, s, sd) in ((0.36, 0.22, 0.11, 6), (0.12, -0.38, 0.085, 7), (0.45, -0.2, 0.06, 8)):
    st.spark(tip + Vector((dx, dy, 0.6)), size=s, n=4, c="jaune", core="blanc", w=0.014, seed=sd, tilt=0)

root.rotation_euler = (math.radians(float(A("rx", "-8"))), math.radians(float(A("ry", "-10"))), math.radians(float(A("rz", "2"))))
bpy.context.view_layer.update()

# ------------------------------------------------------------------ liserés d'autocollant : blanc, encre, ombre nuit
parts = L1 + L2 + [cable, plug] + [o for o in head.children_recursive if o.type == "MESH" and o.name.split(".")[0] in
                                    ("Sphere", "Torus", "Cylinder", "micro", "cable")]
L.sticker(parts, [(float(A("lis1", "0.1")), "blanc"), (float(A("lis2", "0.17")), "encre")],
          shadow=(float(A("shx", "0.13")), float(A("shy", "-0.14")), "nuit"),
          fill=[o for o in L1 if o.name.startswith("L_C")])     # le liseré blanc remplit l'œil du C

if L.APERCU:
    L.fit(box=(0.16, 0.14, 0.84, 0.9))
    if A("plate"):
        L.plate(A("plate"))
    else:
        # ciel du soir de la planche 05 : bandes nuit, violet, rouge, cyan au-dessus du parking, et quelques étoiles
        L.backdrop("nuit", kind="bands", bands=[(0.0, "#2B2F5A"), (0.2, "#3BCEAC"), (0.25, "#EE4266"), (0.33, "#9B5DE5"),
                                                (0.43, "#2E3566")])
        L.skyline(seed=4, horizon=0.2)
        import random as _r
        rs = _r.Random(8)
        for i in range(26):
            sx = rs.uniform(0.02, 0.98)
            sy = rs.uniform(0.5, 0.98)
            if 0.2 < sx < 0.8 and sy < 0.9:
                continue
            o = st.spark(L.screen_pt(sx, sy, 300.0), size=rs.uniform(0.6, 1.4), n=4, c="blanc", core="blanc", w=0.0, seed=i, tilt=0)
            L.skip(o)
else:
    L.fit(margin=0.03)
L.finish()
