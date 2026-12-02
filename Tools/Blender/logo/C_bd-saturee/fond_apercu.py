# Fond commun des aperçus de logo : une case de BD de la direction C, l'allée de baies en perspective centrale,
# chemins de câbles jaunes, réglettes, brume en paliers ; touches et puces qui volent sur les bords.
# Le centre reste calme pour le logo. Rendu une fois (image de travail, hors ArtDirection), puis plaqué en fond
# d'écran par logo_bd.plate() :
#   render.sh fond_apercu.py <tmp>/fond_hall.png samples=24
#   render.sh logo_4.py logo_4_apercu.png mode=apercu plate=<tmp>/fond_hall.png
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy  # noqa: E402
import style as st  # noqa: E402
from mathutils import Vector  # noqa: E402

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((0.0, -2.0, float(A("cz", "1.55"))), (0.0, 30.0, float(A("tz", "2.6"))), lens=float(A("lens", "17")))
st.key_light((0.42, 0.75, -0.52), shadow=False)
st.rim_light((-0.9, 0.35, -0.6), "cyan", width=0.64)
st.fog(start=7.0, end=40.0, bands=4, amount=float(A("fog", "0.72")), c="#5E8EFF")

st.floor(size=400, loc=(0, 100, 0))
H = st.hall("hall", aisle=3.4, n=40, y0=-1.5, H=2.3, ceiling=8.0, lamp_z=4.0, lamp_every=3.0, ink_w=0.022, back_rows=1,
            lamp_x=1.2, lamp_ymax=60.0, rods=False)
lane = st.toon("ligne_sol", "jaune", rim=0.0, dots=0.0)
for x in (-1.45, 1.45):
    st.kit.cube(loc=(x, 18, 0.004), size=(0.09, 40, 0.008), material=lane)

# touches, puces et éclats qui volent près des bords du cadre (le centre reste libre)
rnd = random.Random(int(A("seed", "3")))
C, X, Y, Z = st.cam_axes()
items = [("ÉCHAP", 1.5, "rouge", 0.07, 0.83, 1.1), ("Q", 1.0, None, 0.93, 0.8, 1.0), ("F4", 1.0, None, 0.9, 0.16, 0.95),
         ("ALT", 1.25, None, 0.11, 0.2, 1.05), ("ENTRÉE", 2.0, "jaune", 0.8, 0.07, 1.25)]
for lab, wu, col, sx, sy, dd in items:
    k = st.flying_key(lab, wu=wu, color=col, px=3.5)
    k.location = st.from_screen(sx, sy, dd)
    k.scale = (1.6, 1.6, 1.6)
    st.face_cam(k, tilt=rnd.uniform(-35, 35))
    k.rotation_euler.x += rnd.uniform(-0.45, 0.45)
    k.rotation_euler.y += rnd.uniform(-0.45, 0.45)
for i in range(int(A("chips", "9"))):
    side = i % 2
    sx = rnd.uniform(0.02, 0.2) if side == 0 else rnd.uniform(0.8, 0.98)
    sy = rnd.uniform(0.1, 0.9)
    c = st.chip(name="Puce%d" % i, s=0.035, px=3.5)
    c.location = st.from_screen(sx, sy, rnd.uniform(0.9, 1.6))
    c.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
for i in range(6):
    sx = rnd.choice((rnd.uniform(0.03, 0.22), rnd.uniform(0.78, 0.97)))
    g, go = st.glass_shard(st.from_screen(sx, rnd.uniform(0.1, 0.9), rnd.uniform(1.0, 1.8)), size=0.05, seed=40 + i, thick=0.006)
    st.ink(go, px=3)
for (sx, sy, s) in ((0.2, 0.7, 0.045), (0.85, 0.62, 0.04), (0.16, 0.36, 0.035), (0.88, 0.33, 0.035)):
    st.spark(st.from_screen(sx, sy, 1.2), size=s, n=4, c="jaune", core="blanc", w=s * 0.1, seed=int(sx * 100), tilt=0)

st.backdrop("#5E8EFF")
st.post(bloom=float(A("bloom", "0.2")), threshold=1.1)
st.render(OUT)
