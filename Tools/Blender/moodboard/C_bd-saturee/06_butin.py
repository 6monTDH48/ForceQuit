# 06_butin : le butin en plan rapproché sur le caillebotis, au pied d'une baie éventrée.
# Éclats de verre, fils de cuivre, puces dorées, barrettes de mémoire, cartes graphiques : ça brille, ça se ramasse.
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import style as st
from mathutils import Vector

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((float(A("cx", "0.18")), float(A("cy", "-1.3")), float(A("cz", "0.82"))), (0.0, float(A("ty", "0.3")), float(A("tz", "0.12"))),
                lens=float(A("lens", "30")), roll=float(A("roll", "-3")))
st.key_light((0.35, 0.55, -0.76), shadow=True, angle=0.5)
st.rim_light((1.0, 0.45, -0.4), A("rim", "jaune"), width=0.6)
st.fog(start=2.2, end=9.0, bands=3, amount=0.55, c="#3B4FA8")
rnd = random.Random(int(A("seed", "21")))
PX = float(A("px", "3.5"))

# ------------------------------------------------------------------ sol, baies, lames éjectées
floor_m = st.pattern_toon("caillebotis_pres", "#34428A", "#1B2152", kind="grille", cell=0.11, bar=0.024)
st.kit.plane(loc=(0, 3, 0), size=14, material=floor_m)
RY = float(A("rky", "1.45"))
for k, dx in enumerate((-1.04, 0.0, 1.04)):
    rk, gl = st.rack_geo("hall", name="Baie%d" % k, glass_on=(k != 1), empty_slots=((1,) if k == 1 else ()), handle=(k != 1))
    rk.location = (float(A("rkx", "0.1")) + dx, RY, 0)
    bpy.context.view_layer.update()
    st.ink(rk, px=PX + 1)
# une lame sortie qui pend de la baie, et une autre tombée à plat, ouverte
b2 = st.loose_blade("LameTombee", px=PX, seed=8, chips=8)
b2.location = (float(A("blx", "-0.92")), float(A("bly", "0.7")), 0.1)
b2.rotation_euler = (math.radians(4), math.radians(-6), math.radians(float(A("blr", "24"))))

# ------------------------------------------------------------------ le butin
def lay(obj, x, y, z=0.0, rz=None, tilt=0.12, s=1.0):
    obj.location = (x, y, z)
    obj.rotation_euler = (rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), rz if rz is not None else rnd.uniform(0, 6.283))
    obj.scale = (s, s, s)
    return obj


hero = st.gpu("CarteHeros", shroud="blanc", accent="vision")
lay(hero, 0.02, 0.06, 0.004, rz=math.radians(16), tilt=0.0, s=1.75)
g2 = st.gpu("Carte2", shroud="rouge", accent="jaune")
lay(g2, 0.62, 0.36, 0.06, rz=math.radians(-30), tilt=0.0, s=1.6)
g2.rotation_euler = (math.radians(-12), math.radians(10), math.radians(-30))
bpy.context.view_layer.update()
st.ink_tree(hero, px=PX)
st.ink_tree(g2, px=PX)

for k, (x, y, rz, sink) in enumerate(((0.4, -0.12, 0.5, "rouge"), (0.38, 0.12, -0.3, "jaune"), (-0.4, -0.16, 2.2, "bleu"),
                                      (-0.18, 0.3, 1.2, "vision"), (-0.08, -0.34, -0.25, "rouge"))):
    r = st.ram_stick("Barrette%d" % k, sink=sink)
    lay(r, x, y, 0.004, rz=rz, tilt=0.08, s=1.6)
    bpy.context.view_layer.update()
    st.ink_tree(r, px=PX)

# puces : un petit tas doré, une traînée qui descend de la lame pendue, et des puces semées partout
pts, rots, scl = st.kit.heap_points(18, center=(0.2, -0.04, 0.0), radius=0.14, height=0.05, seed=3)
chips = []
for i, p in enumerate(pts):
    c = st.chip("PuceTas%d" % i, s=0.046)
    c.location = p
    c.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.28))
    chips.append(c)
for i in range(9):
    t = i / 8.0
    c = st.chip("PuceChute%d" % i, s=0.044)
    c.location = (0.12 + rnd.uniform(-0.12, 0.12), RY - 1.25 - 0.45 * t + rnd.uniform(-0.04, 0.04), 0.33 - 0.3 * t + rnd.uniform(0.0, 0.08))
    c.rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 6.28))
    chips.append(c)
for i in range(20):
    a = rnd.uniform(0, 2 * math.pi)
    rr = rnd.uniform(0.15, 0.62)
    c = st.chip("Puce%d" % i, s=rnd.uniform(0.038, 0.05))
    lay(c, 0.05 + rr * math.cos(a) * 1.2, min(0.45, 0.0 + rr * math.sin(a) * 0.7), 0.002, tilt=0.15)
    chips.append(c)
bpy.context.view_layer.update()
for c in chips:
    st.ink_tree(c, px=PX * 0.8)

# cuivre, broches, éclats de verre, touches
for i, (x, y, rz) in enumerate(((-0.3, 0.12, 0.4), (0.56, -0.28, -0.9), (0.04, 0.38, 1.4), (-0.52, -0.34, 2.0))):
    cu = st.copper_coil("Cuivre%d" % i, R=0.07, loops=4.5, wire=0.0055, seed=i * 1.7)
    lay(cu, x, y, 0.0, rz=rz, tilt=0.06, s=1.3)
    bpy.context.view_layer.update()
    st.ink_tree(cu, px=PX * 0.7)
cu = st.copper("CuivreVrille", turns=5.0, r=0.024, length=0.2, wire=0.0045, seed=9)
lay(cu, 0.2, -0.44, 0.03, rz=0.3, tilt=0.08, s=1.3)
bpy.context.view_layer.update()
st.ink_tree(cu, px=PX * 0.7)
for i in range(18):
    pn = st.pin(s=0.03)
    lay(pn, rnd.uniform(-0.5, 0.6), rnd.uniform(-0.4, 0.4), 0.004, tilt=0.0)
    pn.rotation_euler = (math.radians(90), 0, rnd.uniform(0, 6.28))
for i in range(24):
    x, y = rnd.uniform(-0.75, 0.8), rnd.uniform(-0.45, 0.62)
    root, o = st.glass_shard((x, y, 0.004), size=rnd.uniform(0.025, 0.06), seed=600 + i)
    root.rotation_euler = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(0, 6.28))
    st.ink(o, px=PX * 0.8)
for i, (lab, x, y, rz) in enumerate((("Q", -0.24, -0.3, 0.4), ("ÉCHAP", 0.62, 0.02, -0.5), ("F4", -0.5, 0.06, 1.1))):
    k = st.flying_key(lab, 1.5 if len(lab) > 2 else 1.0)
    lay(k, x, y, 0.014, rz=rz, tilt=0.05, s=2.3)
    bpy.context.view_layer.update()
    st.ink(k.children[0], px=PX)

# ------------------------------------------------------------------ brillances, gains, lettrage
GL = [(0.47, 0.42, 0.03), (0.56, 0.37, 0.022), (0.36, 0.55, 0.026), (0.62, 0.52, 0.02), (0.73, 0.3, 0.024), (0.27, 0.3, 0.02),
      (0.52, 0.66, 0.028), (0.85, 0.47, 0.022), (0.15, 0.48, 0.022), (0.41, 0.2, 0.02)]
for i, (gx, gy, gs) in enumerate(GL):
    st.glint(st.from_screen(gx, gy, 1.0), size=gs, tilt=rnd.uniform(-10, 10))
for (txt, sx, sy, sz, tl) in (("+12 €", 0.73, 0.64, 0.07, -6), ("+0,40 €", float(A("gx40", "0.43")), float(A("gy40", "0.585")), 0.05, 5), ("+3 €", 0.135, 0.36, 0.06, 6)):
    st.qi_popup(txt, st.from_screen(sx, sy, 1.15), size=sz, c="jaune", side="memoire", tilt=tl, px=4.5)
# le butin aspiré vers le joueur (aimant) : puces en vol vers le bas droit, traits de vitesse
C, X, Y, Z = st.cam_axes()
for i, (sx, sy, d) in enumerate(((0.79, 0.2, 0.7), (0.875, 0.31, 0.78), (0.7, 0.13, 0.66))):
    p = st.from_screen(sx, sy, d)
    c = st.chip("PuceVol%d" % i, s=0.038)
    st.place(c, p, seed=40 + i)
    bpy.context.view_layer.update()
    st.ink_tree(c, px=PX * 0.9)
    back = st.from_screen(sx - 0.1, sy + 0.08, d + 0.25)
    for k in (-1, 0, 1):
        off = X * 0.012 * k + Y * 0.008 * k
        st.streak(p + off * 1.0 + (back - p).normalized() * 0.025, p + off + (back - p) * (0.55 + 0.15 * abs(k)), w=0.005, c="#FFF3B0", ink_w=0.0012)
st.onoma("CLING !", st.from_screen(float(A("ox", "0.82")), float(A("oy", "0.84")), 1.1), size=float(A("os", "0.05")), seed=6, tilt=8, grow=0.3,
         face="jaune", side="rouge", bubble="blanc", bubble2=None, px=4.5, spikes=11)

st.backdrop("#3B4FA8")
st.post(bloom=0.0)
st.render(OUT)
