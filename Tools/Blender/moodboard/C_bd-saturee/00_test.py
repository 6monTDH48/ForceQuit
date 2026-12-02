# Planche test : calage du rendu BD avec les vrais éléments (baie, RITA, clavier, effets)
import os
import sys
import math
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import style as st
from mathutils import Vector

OUT = st.kit.out_path()
sc = st.setup(samples=int(st.A("samples", "16")))
cam = st.camera((0.9, -4.6, 1.75), (-0.2, 0.0, 1.55), lens=26)
st.key_light((0.5, 0.75, -0.55))
st.rim_light((1.0, 0.25, -0.5), "cyan", width=0.6)

floor = st.kit.plane(size=40, material=st.toon("sol", "nuit", rim=0.0))
for i, x in enumerate((-1.25, 0.0)):
    b, g = st.rack_geo("hall", name="Baie%d" % i)
    b.location = (x, 1.0, 0)
    if g:
        g.location = (x, 1.0, 0)
    st.ink(b, px=5)
b, g = st.rack_geo("vision", name="BaieV")
b.location = (1.6, 0.2, 0)
b.rotation_euler = (0, 0, math.radians(-70))
g.location, g.rotation_euler = b.location, b.rotation_euler
st.ink(b, px=5)

r = st.rita("supplie", "hd", px=5, hang=4)
r.location = (-1.6, 5.5, 4.0)
r.scale = (1.1, 1.1, 1.1)
st.face_cam(r)
for o in r.children:
    pass

kb, info = st.keyboard(missing=("Q", "ÉCHAP"))
kb.location = (0.6, -3.1, 1.2)
kb.rotation_euler = (math.radians(60), math.radians(-15), math.radians(-30))
bpy.context.view_layer.update()
for o in (info["case"], info["caps"], info["stems"]):
    st.ink(o, px=4)

for i, (lab, wu, sx, sy, d) in enumerate((("ÉCHAP", 1.5, 0.62, 0.62, 2.0), ("Q", 1.0, 0.78, 0.74, 1.6), ("CTRL", 1.5, 0.48, 0.3, 1.8))):
    k = st.flying_key(lab, wu)
    k.location = st.from_screen(sx, sy, d)
    k.scale = (1.6, 1.6, 1.6)
    st.face_cam(k, tilt=20 * (i - 1))
    k.rotation_euler.x += 0.5
    st.ink(k.children[0], px=4)

for i in range(7):
    st.spark(st.from_screen(0.3 + 0.07 * i, 0.5 + 0.05 * math.sin(i * 2.1), 2.6), size=0.06 + 0.02 * (i % 3), seed=i)
st.onoma("CRAC !", st.from_screen(0.3, 0.72, 3.2), size=0.42, seed=4)
for i in range(4):
    sh = st.glass_shard(st.from_screen(0.2 + 0.08 * i, 0.4 + 0.05 * i, 2.4), size=0.06, seed=i)
    st.ink(sh[1], px=3)

st.backdrop("jaune", "#FFC21F", kind="rays", center=(0.4, 0.6), n=26)
st.post(bloom=0.0, lines=float(st.A("lines", "0")))
st.render(OUT)
