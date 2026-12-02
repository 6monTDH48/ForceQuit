# Piste 1 « CRAC ! » : le titre est l'onomatopée du premier coup de clavier.
# Lettres Fredoka Bold en volume, penchées et de plus en plus grosses, face jaune et ambre avec un reflet blanc,
# flancs rouges tramés, contour d'encre ; posées sur un éclat d'impact blanc, puis un éclat rouge et une ombre nuit,
# avec des traits d'impact. Le I de QUIT casse en deux ; ÉCHAP, ALT et F4 s'envolent.
#   render.sh logo_1.py logo_1.png                 (fond transparent, ~2400 px de large)
#   render.sh logo_1.py logo_1_apercu.png mode=apercu
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "C_bd-saturee"))
import bpy  # noqa: E402
import logo_bd as L  # noqa: E402
from mathutils import Vector  # noqa: E402

st = L.st
A = L.A
sc = L.setup(samples=32)
cam = L.front_camera(dist=40.0, lens=70.0)
L.lights(key=(-0.45, -0.55, -0.7), rim=(1.0, 0.3, -0.45), rim_c="jaune")

INK = float(A("ink", "0.052"))
DEPTH = float(A("depth", "0.3"))
SHEAR = float(A("shear", "0.2"))
FACE = L.face_mat("t1_face", "jaune", "#FFA21F", split=float(A("split", "-0.13")), glint=(0.42, 0.17, 0.045))
SIDE = L.side_mat("t1_flanc", "rouge", rim=0.0, bias=0.0)
root = st.empty("Logo")


def line(text, size, base, x, rots, grow, dys, name, kern=None):
    w, letters, width = L.word(text, size=size, depth=DEPTH * size, mats=(FACE, SIDE), shear=SHEAR,
                               spacing=float(A("sp", "0.97")), parent=root, name=name, kern=kern)
    w.location = (x, base, 0.0)
    n = len(letters)
    for i, o in enumerate(letters):
        k = grow[0] + (grow[1] - grow[0]) * (i / max(1, n - 1))
        o.scale = (k, k, k)
        o.rotation_euler = (0.0, 0.0, math.radians(rots[i]))
        o.location.y += dys[i] * size
        o.location.x *= 1.0 + (k - 1.0) * 0.55
        o.location.z = 0.04 * i
    return w, letters, width


S2 = float(A("s2", "1.36"))
w1, L1, wd1 = line("FORCE", 1.0, 0.5, float(A("x1", "-0.42")), [-6, 3, -3, 4, -2], (0.9, 1.04), [0.0, 0.035, -0.01, 0.03, 0.0], "FORCE")
w2, L2, wd2 = line("QUIT", S2, -0.6, float(A("x2", "0.34")), [-4, 4, 0, 6], (0.97, 1.05), [0.0, 0.02, 0.0, -0.02], "QUIT")

# ------------------------------------------------------------------ le I casse en deux (cassure en dents de scie)
iL = [o for o in L2 if o.name.startswith("L_I")][0]
bpy.context.view_layer.update()
gd = L.INFO[iL.name]["gd"]
xs = [p[0] for p in gd["verts"]]
ys = [p[1] for p in gd["verts"]]
IW, IH = (max(xs) - min(xs)) - SHEAR * (max(ys) - min(ys)), max(ys) - min(ys)    # largeur du fût sans l'italique
R = IW * 0.3


def arc(cx, cy, a0, a1, n=6):
    return [(cx + R * math.cos(a0 + (a1 - a0) * i / n), cy + R * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


cut = float(A("cut", "0.06")) * IH
rnd = random.Random(4)
teeth = 5
zig = []
for i in range(teeth + 1):
    t = i / teeth
    amp = 0.05 * IH * (1 if i % 2 else -1) * (0.7 + 0.3 * rnd.random())
    zig.append((-IW / 2 + IW * t, cut + (0.0 if i in (0, teeth) else amp)))
hw, hh = IW / 2, IH / 2
top = [zig[-1]] + arc(hw - R, hh - R, 0.0, math.pi / 2) + arc(-hw + R, hh - R, math.pi / 2, math.pi) + zig[:-1]
bot = list(reversed(zig)) + arc(-hw + R, -hh + R, math.pi, 1.5 * math.pi) + arc(hw - R, -hh + R, 1.5 * math.pi, 2 * math.pi)


def sheared(pts):
    return [(x + SHEAR * y, y) for x, y in pts]


pieces = []
L2 = [o for o in L2 if o != iL]
for nm, P in (("I_haut", top), ("I_bas", bot)):
    o = L.extrude_obj(L.poly_data(sheared(P)), DEPTH * S2, (FACE, SIDE), name=nm, parent=w2, center=False)
    o.location = iL.location.copy()
    o.rotation_euler = iL.rotation_euler.copy()
    o.scale = iL.scale.copy()
    L.ink_shell(o, INK / iL.scale.x)
    pieces.append(o)
pieces[0].location += Vector((float(A("itx", "0.07")), float(A("ity", "0.09")), 0.12))
pieces[0].rotation_euler.z += math.radians(float(A("itr", "-10")))
pieces[1].rotation_euler.z += math.radians(2)
bpy.data.objects.remove(iL)
for o in L1 + L2:
    L.ink_shell(o, INK / o.scale.x)
L2 = L2 + pieces
letters = L1 + L2

# éclats de lettre qui partent de la cassure
bpy.context.view_layer.update()
base = pieces[0].location.copy()
for k, (dx, dy, s, rz, rx) in enumerate(((0.33, 0.1, 0.085, 20, 25), (0.5, -0.05, 0.06, -35, -30), (0.27, -0.13, 0.05, 60, 40))):
    L.chunk("eclat_lettre%d" % k, L.shard2d(30 + k, s * S2, n=3), DEPTH * S2 * 0.6, FACE, SIDE, INK * 0.75, parent=w2,
            loc=(base.x + dx * S2, base.y + dy * S2, 0.25), rot=(rx, -rx * 0.7, rz))

# ------------------------------------------------------------------ éclat d'impact : blanc, rouge, ombre nuit
bpy.context.view_layer.update()
pts = []
for o in letters:
    for c in o.bound_box:
        p = root.matrix_world.inverted() @ (o.matrix_world @ Vector(c))
        pts.append(p)
cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
hw_ = (max(p.x for p in pts) - min(p.x for p in pts)) / 2
hh_ = (max(p.y for p in pts) - min(p.y for p in pts)) / 2
bz = st.empty("Eclats", (cx + float(A("bx", "0.04")), cy + float(A("by", "-0.03")), -0.6), root)
RX = hw_ * float(A("brx", "1.1"))
RY = hh_ * float(A("bry", "1.3"))
b1 = L.burst(n=int(A("bn", "16")), r1=1.0, r0=float(A("br0", "0.8")), sx=RX, sy=RY, jitter=0.13, seed=int(A("bseed", "3")), rot=0.12)
L.inked("eclat_blanc", b1, "blanc", w=INK * 1.15, z=0.0, parent=bz)
b2 = L.burst(n=int(A("bn2", "21")), r1=1.0, r0=0.79, sx=RX * 1.15, sy=RY * 1.2, jitter=0.25, seed=int(A("bseed2", "8")), rot=0.33)
b2 = [(p[0] + 0.05, p[1] - 0.05) for p in b2]
L.inked("eclat_rouge", b2, "rouge", w=INK * 1.15, z=-0.1, parent=bz)
sh = [(p[0] + 0.2, p[1] - 0.2) for p in st.offset_poly(b2, INK * 1.15)]
st.shape("eclat_ombre", sh, st.flat("f_nuit", "nuit"), z=-0.2, parent=bz)
# traits d'impact (encre) autour
rnd = random.Random(11)
for k in range(18):
    a = 2 * math.pi * k / 18 + rnd.uniform(-0.1, 0.1)
    if rnd.random() < 0.3:
        continue
    r0 = 1.16 + rnd.uniform(0.0, 0.06)
    r1 = r0 + rnd.uniform(0.12, 0.22)
    p0 = (RX * 1.15 * r0 * math.cos(a), RY * 1.2 * r0 * math.sin(a))
    p1 = (RX * 1.15 * r1 * math.cos(a), RY * 1.2 * r1 * math.sin(a))
    st.shape("trait_impact", st.stroke([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], INK * 1.5, taper=0.9),
             st.flat("f_encre", "encre"), z=-0.05, parent=bz)

# ------------------------------------------------------------------ touches qui s'envolent (ÉCHAP, ALT, F4)
KS = float(A("ks", "25.0"))
for lab, wu, col, (kx, ky), rot in (("ÉCHAP", 1.5, "rouge", (-1.0, 0.86), (26, -16, 18)),
                                    ("ALT", 1.25, None, (0.97, 0.9), (-22, 24, -12)),
                                    ("F4", 1.0, None, (1.03, -0.7), (30, -14, 20))):
    k = st.flying_key(lab, wu=wu, color=col, ink_w=INK * 0.85 / KS, parent=root)
    k.scale = (KS, KS, KS)
    k.location = (cx + kx * RX * 1.07, cy + ky * RY * 1.05, 0.4)
    k.rotation_euler = tuple(math.radians(v) for v in rot)

root.rotation_euler = (math.radians(float(A("rx", "-10"))), math.radians(float(A("ry", "-14"))), math.radians(float(A("rz", "4"))))
bpy.context.view_layer.update()
for (sx, sy, s, seed) in ((-0.6, 1.04, 0.2, 1), (0.62, 1.07, 0.15, 2), (-1.1, -0.22, 0.16, 3), (0.22, -1.13, 0.17, 4), (1.2, 0.1, 0.13, 5)):
    st.spark(root.matrix_world @ Vector((cx + sx * RX, cy + sy * RY, 0.7)), size=s, n=4, c="jaune", core="blanc", w=s * 0.11, seed=seed, tilt=0)
for (sx, sy, s, seed) in ((-1.04, 0.5, 0.11, 21), (0.86, -1.02, 0.1, 22), (-0.4, -1.1, 0.085, 23)):
    g, go = st.glass_shard(root.matrix_world @ Vector((cx + sx * RX, cy + sy * RY, 0.4)), size=s, seed=seed, thick=0.03)
    L.hull(go, INK * 0.6)

if L.APERCU:
    L.fit(box=(0.08, 0.1, 0.92, 0.92))
    L.backdrop(A("bg1", "bleu"), A("bg2", "#2563E0"), kind="rays", center=(0.5, 0.52), n=28)
    sl = st.speed_lines(center=(0.5, 0.5), n=70, r0=0.43, r1=0.96, depth=90.0, width=(0.002, 0.006), seed=5, c="nuit")
    L.skip(sl)
else:
    L.fit(margin=0.03)
L.finish()
