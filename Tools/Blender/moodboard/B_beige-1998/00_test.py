# Planche test de la direction B « Beige 1998 » : calage des matieres, de la lumiere et du rendu.
import os
import sys
import math
sys.path.insert(0, os.path.join(os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"), "moodboard", "B_beige-1998"))
import style as S
import kit
import bpy

A = S.A
sc = S.setup(samples=32)
S.world_office("#B9B2A0", float(A("amb", "0.25")))

# sol, plafond
floor = kit.plane(loc=(0, 6, 0), size=1.0, material=S.M("carpet"), name="Sol")
floor.scale = (30, 40, 1)
ceil = kit.plane(loc=(0, 6, 3.4), size=1.0, rot=(math.pi, 0, 0), material=S.M("ceiling"), name="Plafond")
ceil.scale = (30, 40, 1)
ceil.visible_shadow = False

# deux rangees de baies
protos = [S.baie("BaieA", seed=3, top="crt", screen=S.rita_screen("hd", lines=120, strength=1.6)),
          S.baie("BaieB", seed=4, top="crt", screen=S.rita_screen("terminal", lines=120, strength=1.6), seg="99"),
          S.baie("BaieC", seed=5, top="printer", seg="33")]
sets = [([], []) for _ in protos]
import random
rr = random.Random(2)
for side in (-1, 1):
    for i in range(10):
        k = rr.choice((0, 1, 1, 2))
        sets[k][0].append((side * 1.45, 1.0 + i * 0.94, 0.0))
        sets[k][1].append((0, 0, math.pi / 2 if side < 0 else -math.pi / 2))
for k, pr in enumerate(protos):
    kit.scatter(pr, sets[k][0], sets[k][1], None, name="Baies%d" % k)

# luminaires
tro = S.troffer()
lp = [(x, 0.5 + k * 2.4, 3.38) for x in (-0.6, 0.6) for k in range(8)]
kit.scatter(tro, lp, None, None, name="Plafonniers")

# bureau avec ecran, clavier, post-it, plante
desk = kit.cube(loc=(0.0, -0.2, 0.36), size=(1.2, 0.7, 0.72), material=S.M("beige_shade"), bevel=0.02, name="Bureau")
top = kit.cube(loc=(0.0, -0.2, 0.735), size=(1.3, 0.75, 0.03), material=S.M("nappe"), bevel=0.004, name="Nappe")
root, info = S.crt("EcranRITA", sw=0.34, screen=S.rita_screen("hd", lines=160))
root.location = (0.05, -0.1, 0.75)
root.rotation_euler = (0, 0, math.radians(-12))
kb = S.keyboard("Clavier", cord=[(0.0, 0.11, 0.03), (0.02, 0.2, 0.0), (0.1, 0.3, -0.01), (0.25, 0.32, 0.02)])
kb.location = (-0.02, -0.38, 0.75)
kb.rotation_euler = (0, 0, math.radians(8))
S.postit("Éteindre RITA.\nIl n'y a pas\nd'interrupteur.", size=0.09, loc=(0.2, -0.24, 1.08), rot=(0, 0, math.radians(-12) + 0.0))
pl = S.plant(1.2, seed=5)
pl.location = (-0.95, -0.3, 0)

# lumieres : soleil zenithal doux (traverse le faux plafond) + plafonniers proches
sun = kit.sun(rot=(math.radians(8), math.radians(-6), 0), energy=float(A("sun", "1.4")), color=S.lin("#FFF6E2"), angle=35)
for k in range(4):
    L = kit.area((0, 0.5 + k * 2.4, 3.3), (0, 0.5 + k * 2.4, 0), size=1.0, energy=float(A("lamp", "180")), color=S.lin("#F4F7E8"))
    L.data.shape = "RECTANGLE"
    L.data.size = 0.6
    L.data.size_y = 1.2

S.haze(float(A("haze", "0.006")), center=(0, 8, 1.7), size=(8, 22, 3.4))
cam = S.Cam((-0.75, -2.2, 1.5), (0.55, 3.0, 1.05), lens=float(A("lens", "26")))
S.post(bloom=0.4, threshold=1.0, vignette=0.15)
S.finish()
