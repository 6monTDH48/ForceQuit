import os
import sys, math
sys.path.insert(0, os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"))
import kit
sc = kit.setup(res=(1280, 720), samples=32)
kit.world_sky(elevation=12, rotation=40, strength=float(kit.arg("sky", "0.25")))
FOG = float(kit.arg("fog", "0.002"))
if FOG > 0:
    kit.fog(FOG, (0.9, 0.85, 0.8), center=(0, 20, 10), size=(120, 120, 40))
ground = kit.plane(size=400, material=kit.noise_mat("Ground", (0.25, 0.22, 0.2), (0.4, 0.36, 0.3), scale=0.05))
rock = kit.sphere(loc=(0, 40, 8), r=12, material=kit.noise_mat("Rock", (0.4, 0.38, 0.36), (0.6, 0.57, 0.52), scale=0.3, bump=0.6))
kit.displace(rock, strength=4, scale=6, subdiv=3)
box = kit.cube(loc=(6, 4, 1), size=(2, 2, 2), material=kit.mat("Box", (0.9, 0.3, 0.1), 0.4), bevel=0.15)
glow = kit.sphere(loc=(-4, 3, 1.5), r=0.6, material=kit.mat("Glow", (1, 0.8, 0.3), emission=(1, 0.7, 0.2), strength=30))
conc = kit.mat("Concrete", (0.5, 0.48, 0.45), 0.85)
protos = [kit.chunk(f"Rubble{i}", conc, size=0.5, seed=i) for i in range(3)]
for i, pr in enumerate(protos):
    pts, rots, scl = kit.heap_points(900, center=(-2, 14, 0), radius=7, height=4, scale=(0.4, 1.3), seed=10 + i)
    kit.scatter(pr, pts, rots, scl, name=f"Heap{i}")
gold = kit.mat("Gold", (1.0, 0.7, 0.25), 0.25, metal=1.0)
coin = kit.cylinder(r=0.3, depth=0.06, material=gold, verts=32)
pts, rots, scl = kit.box_points(1500, center=(8, 10, 0.05), extent=(4, 5, 0), scale=(0.8, 1.2), seed=3, flat=True)
kit.scatter(coin, pts, rots, scl, name="Coins")
kit.sun(rot=(math.radians(70), 0, math.radians(-40)), energy=4)
# titre 3D remplace par le titre en surimpression
kit.camera((14, -16, 6), (0, 20, 9), lens=28)
kit.post(bloom=0.8, threshold=0.9, vignette=0.3, mist=dict(start=15, depth=120, color=(0.85, 0.8, 0.75), amount=float(kit.arg("mist", "0.3"))), dispersion=0.01)
kit.render_keyart(kit.out_path(), "TEST KIT", sub="sous-titre de controle")
