# 08_quartiers : les cinq quartiers du cerveau de RITA en cinq vignettes de BD (gouttières inclinées).
# Vision (cartes graphiques, vert), Mémoire (bandothèque à bras robots, ambre), Refroidissement (tuyaux givrés, bleu glacé),
# Énergie (transformateurs à arcs, violet), Voix (standard téléphonique à fiches, rouge).
# Chaque vignette est une petite scène rendue avec sa caméra ; le script assemble la planche (numpy) dans le même passage.
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import numpy as np
import style as st
from mathutils import Vector, Matrix

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
S_ = int(A("pct", "100")) / 100.0
sc.render.resolution_percentage = 100
PW, PH = 1920, 1080
MG, GU, SLANT = 22.0, 18.0, float(A("slant", "0.07"))
ONLY = A("only", "")

# ------------------------------------------------------------------ géométrie de la planche (pixels, origine en haut à gauche)
xs = [MG + k * (PW - 2 * MG) / 5.0 for k in range(6)]


def edge_x(k, y, side):
    if k == 0:
        return MG
    if k == 5:
        return PW - MG
    return xs[k] + side * GU / 2.0 + (PH / 2.0 - y) * SLANT


PANELS = []
for i in range(5):
    poly = [(edge_x(i, MG, 1), MG), (edge_x(i + 1, MG, -1), MG), (edge_x(i + 1, PH - MG, -1), PH - MG), (edge_x(i, PH - MG, 1), PH - MG)]
    bx0 = int(math.floor(min(p[0] for p in poly) * S_))
    bx1 = int(math.ceil(max(p[0] for p in poly) * S_))
    by0 = int(math.floor(MG * S_))
    by1 = int(math.ceil((PH - MG) * S_))
    PANELS.append(dict(poly=[(x * S_, y * S_) for x, y in poly], bx0=bx0, bx1=bx1, by0=by0, by1=by1))


def panel_res(i):
    p = PANELS[i]
    sc.render.resolution_x = p["bx1"] - p["bx0"]
    sc.render.resolution_y = p["by1"] - p["by0"]
    st.set_look(cells=240.0 * (p["bx1"] - p["bx0"]) / (PW * S_))


rnd = random.Random(5)
st.key_light((0.4, 0.6, -0.7), shadow=True, angle=0.5)
SETS = []


def begin(i):
    panel_res(i)
    return set(bpy.data.objects)


def finish(i, before, cam, rim, fogargs, bg):
    st.S["cam"] = cam
    bd = st.backdrop(bg, name="Fond%d" % i)
    new = [o for o in bpy.data.objects if o not in before]
    off = st.empty("Vignette%d" % i, (i * 700.0, 0, 0))
    master = bpy.context.scene.collection.objects
    for o in new:
        if o.parent is None and o.name in master and o is not off:
            o.parent = off
    SETS.append(dict(cam=cam, rim=rim, fog=fogargs, bd=bd))


def caption_top(name, fill, txt_c="blanc", depth=1.6, tilt=-2.0):
    k = 18.0 / 50.0
    width_m = 2 * depth * k
    size = min(0.13 * depth / 1.6 * 1.15, width_m * 0.8 / (0.66 * len(name)))
    cp, _ = st.caption(name, (0, 0, 0), size=size, fill=fill, txt_c=txt_c, w=size * 0.12, shadow=(size * 0.12, -size * 0.12), pad=(size * 0.5, size * 0.32))
    cp.location = st.from_screen(0.5, 0.925, depth)
    st.face_cam(cp, tilt=tilt)
    return cp


def green_shard(loc, size, seed):
    root, o = st.glass_shard(loc, size=size, seed=seed)
    o.data.materials[0] = st.toon("eclat_vert", "#C8FFD9", shade="#35D46A", deep="#1E8F55", gloss=1.0, rim=1.0)
    st.ink(o, px=3)
    return root


# ================================================================== 1. VISION
b = begin(0)
cam = st.camera((0.45, -2.6, 1.35), (-0.05, 8.0, 1.85), lens=48)
st.floor(size=60, loc=(0, 10, 0), mat=st.pattern_toon("sol_vision", "#1F4E44", "#123630", kind="grille", cell=0.3, bar=0.05))
Hv = st.hall("vision", aisle=2.5, n=16, y0=-0.6, H=2.3, ceiling=3.7, lamp_z=3.35, lamp_every=2.2, ink_w=0.02, lamp_x=0.0, rods=False, tray_c="vision", lamp_c="#D9FFE6")
g = st.gpu("CarteVolante", shroud="encre", accent="vision")
g.location = st.from_screen(0.58, 0.42, 1.25)
g.rotation_euler = (math.radians(62), math.radians(-24), math.radians(-28))
g.scale = (1.3, 1.3, 1.3)
bpy.context.view_layer.update()
st.ink_tree(g, px=4)
for j in range(14):
    sx, sy = 0.55 + rnd.uniform(-0.38, 0.38), 0.44 + rnd.uniform(-0.25, 0.22)
    green_shard(st.from_screen(sx, sy, rnd.uniform(1.0, 1.9)), rnd.uniform(0.03, 0.06), 300 + j)
for j in range(8):
    st.spark(st.from_screen(0.5 + rnd.uniform(-0.35, 0.35), 0.45 + rnd.uniform(-0.2, 0.2), 1.6), size=rnd.uniform(0.03, 0.05), seed=50 + j, c="jaune", w=0.003)
for j in range(6):
    c = st.chip("PuceV%d" % j, s=0.04)
    st.place(c, st.from_screen(0.5 + rnd.uniform(-0.35, 0.35), 0.4 + rnd.uniform(-0.25, 0.2), rnd.uniform(1.0, 1.6)), seed=80 + j)
    bpy.context.view_layer.update()
    st.ink_tree(c, px=3)
st.onoma("CLAC !", st.from_screen(0.45, 0.7, 1.5), size=0.14, seed=3, tilt=-8, grow=0.35, face="jaune", side="rouge", bubble="blanc", bubble2="vision", px=4)
caption_top("VISION", "vision", txt_c="encre")
finish(0, b, cam, ("vision", (1.0, 0.3, -0.5)), dict(start=4.0, end=26.0, bands=4, amount=0.7, c="#2E9A6A"), "#2E9A6A")

# ================================================================== 2. MÉMOIRE
b = begin(1)
cam = st.camera((0.2, -2.4, 1.25), (0.0, 8.0, 2.45), lens=50)
st.floor(size=60, loc=(0, 10, 0), mat=st.pattern_toon("sol_memoire", "#4A2C5E", "#2E1A3E", kind="grille", cell=0.3, bar=0.05))
for side in (-1, 1):
    wall = st.tape_wall("Bandes%d" % side, w=10.0, h=4.6, seed=3 + side, px=1.6)
    wall.location = (side * 1.25, 4.5, 0)
    wall.rotation_euler = (0, 0, math.radians(-90 * side))
rail_m = st.toon("rail", "acier", rim=1.0, gloss=0.6)
rail = st.kit.cube(loc=(0.25, 4.0, 3.5), size=(0.16, 16.0, 0.12), material=rail_m)
st.ink(rail, px=3)
arm = st.robot_arm(px=4)
arm.location = (0.25, 1.15, 3.35)
arm.rotation_euler = (0, 0, math.radians(-12))
ribbon_m = st.toon("bande_magnetique", "#9A5A22", shade="#6E3A18", deep="#3E200E", gloss=0.9, hi="#FFC98A", rim=1.0)
for k in range(2):
    p0 = Vector((0.0 + k * 0.12, 0.2 + k * 0.1, 2.42 - k * 0.05))
    pts = []
    for t in range(26):
        u = t / 25.0
        pts.append(tuple(p0 + Vector((0.42 * math.sin(u * 5.5 + k * 2.2) * (0.25 + u) - 0.2 * u, -1.2 * u, -1.6 * u + 0.22 * math.sin(u * 4 + k * 2)))))
    rb = st.ribbon("Bande%d" % k, pts, 0.05, ribbon_m, twist=rnd.uniform(2.5, 4.5))
    st.ink(rb, px=2.5)
cart = st.kit.cube(loc=(0.0, 0.2, 2.47), size=(0.2, 0.16, 0.12), rot=(0.4, 0.2, 0.6), material=st.toon("cartouche", "#3A4485", shade="#262D66", deep="#151936", rim=1.0), bevel=0.01)
st.ink(cart, px=3)
st.onoma("ZIP !", st.from_screen(0.5, 0.33, 1.5), size=0.13, seed=8, tilt=6, grow=0.25, face="jaune", side="rouge", bubble="blanc", bubble2="memoire", px=4)
caption_top("MÉMOIRE", "memoire", txt_c="encre", tilt=2.0)
finish(1, b, cam, ("memoire", (-1.0, 0.3, -0.5)), dict(start=4.0, end=24.0, bands=4, amount=0.72, c="#C9681E"), "#C9681E")

# ================================================================== 3. REFROIDISSEMENT
b = begin(2)
cam = st.camera((0.3, -2.5, 1.5), (-0.1, 8.0, 2.2), lens=50)
st.floor(size=60, loc=(0, 10, 0), mat=st.pattern_toon("sol_froid", "#2F5FB0", "#1E3E80", kind="grille", cell=0.3, bar=0.05))
st.frost_pipe("Tuyau0", [(-0.75, 1.2, 0.0), (-0.75, 1.2, 4.6)], 0.32, seed=1, icicles=0)
st.frost_pipe("Tuyau1", [(-1.6, 2.0, 2.7), (-0.3, 2.0, 2.7), (0.9, 2.6, 2.7), (1.6, 3.0, 2.7)], 0.24, seed=2, icicles=8)
st.frost_pipe("Tuyau2", [(-1.6, 4.5, 1.2), (1.8, 4.5, 1.2)], 0.3, seed=3, icicles=7)
st.frost_pipe("Tuyau3", [(0.95, 1.6, 0.0), (0.95, 1.6, 2.2), (0.95, 2.4, 2.7)], 0.2, seed=4, icicles=0)
st.frost_pipe("Tuyau4", [(-1.4, 7.5, 3.6), (1.6, 7.5, 3.6)], 0.35, seed=5, icicles=9)
st.frost_pipe("Tuyau5", [(1.2, 9.0, 0.0), (1.2, 9.0, 4.8)], 0.4, seed=6, icicles=0)
st.frost_pipe("Tuyau6", [(-1.3, 10.0, 0.0), (-1.3, 10.0, 4.8)], 0.4, seed=7, icicles=0)
st.valve_wheel((-0.75, 0.84, 1.55), r=0.24, px=4)
fl = st.toon("bride", "acier", rim=1.0, gloss=0.8)
for z in (0.9, 2.2, 3.5):
    fg = st.kit.cylinder(loc=(-0.75, 1.2, z), r=0.38, depth=0.1, material=fl, verts=24)
    st.ink(fg, px=3)
cloud_m = st.toon("nuage_froid", "blanc", shade="#CFEFFF", deep="#8FC9F0", rim=1.0, fog=0.4)
for k in range(9):
    sp = st.kit.sphere(loc=(0.55 + rnd.uniform(-0.25, 0.4), 2.2 - k * 0.12, 2.75 + rnd.uniform(-0.35, 0.35)), r=0.16 + k * 0.035, material=cloud_m, segments=16)
    st.ink(sp, px=3)
ice_m = st.toon("glace", "#E8FBFF", shade="#9EDCF5", deep="#5FA8D8", gloss=1.0, rim=1.0)
for j in range(14):
    root, o = st.glass_shard(st.from_screen(0.6 + rnd.uniform(-0.32, 0.32), 0.52 + rnd.uniform(-0.18, 0.2), rnd.uniform(1.0, 1.8)), size=rnd.uniform(0.03, 0.07), seed=700 + j)
    o.data.materials[0] = ice_m
    st.ink(o, px=3)
st.onoma("PSCHH !", st.from_screen(0.52, 0.7, 1.5), size=0.115, seed=5, tilt=7, grow=0.3, face="blanc", side="bleu", bubble="#8EE8FF", bubble2="bleu", px=4)
caption_top("REFROIDISSEMENT", "froid", txt_c="encre", tilt=-1.5)
finish(2, b, cam, ("blanc", (1.0, 0.3, -0.5)), dict(start=3.5, end=20.0, bands=4, amount=0.72, c="#4F8FE0"), "#3D7AD6")

# ================================================================== 4. ÉNERGIE
b = begin(3)
cam = st.camera((0.35, -1.9, 1.3), (-0.1, 8.0, 2.35), lens=48)
st.floor(size=60, loc=(0, 10, 0), mat=st.pattern_toon("sol_energie", "#3A2470", "#24164A", kind="grille", cell=0.3, bar=0.05))
tops = []
for k, (x, y, rz) in enumerate(((-0.55, 1.6, 8), (0.9, 3.4, -12), (-0.7, 5.6, 6), (0.8, 7.8, -6))):
    tr, tp = st.transformer("Transfo%d" % k, px=4)
    tr.location = (x, y, 0)
    tr.rotation_euler = (0, 0, math.radians(rz))
    bpy.context.view_layer.update()
    tops.append([tr.matrix_world @ t for t in tp])
st.arc_bolt(tops[0][2], tops[1][0], w=0.08, seed=1, amp=0.22, jag=11)
st.arc_bolt(tops[0][0], tops[0][1], w=0.06, seed=2, amp=0.12)
st.arc_bolt(tops[0][1], tops[0][2], w=0.06, seed=6, amp=0.12)
st.arc_bolt(tops[1][2], tops[2][1], w=0.07, seed=3, amp=0.3, jag=11)
st.arc_bolt(tops[2][0], tops[3][1], w=0.06, seed=4, amp=0.3)
st.arc_bolt(tops[1][0], tops[1][1], w=0.05, seed=7, amp=0.1)
st.arc_bolt(tops[0][1], st.from_screen(0.1, 0.99, 2.0), w=0.08, seed=5, amp=0.2, jag=10)
for j in range(10):
    p = tops[0][rnd.randrange(3)] + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.1), rnd.uniform(-0.1, 0.4)))
    st.spark(p, size=rnd.uniform(0.04, 0.08), seed=90 + j, c="jaune", core="blanc", w=0.004)
cab_m = [st.toon("cable_violet", "#6233A8", rim=1.0), st.toon("cable_jaune", "jaune", rim=1.0)]
for k in range(3):
    c = st.tube("CableSol", [(-1.5, 0.6 + k * 0.25, 0.05), (-0.4, 0.9 + k * 0.3, 0.05), (0.4, 2.2 + k * 0.2, 0.05), (1.4, 2.8 + k * 0.3, 0.05)], 0.05, cab_m[k % 2])
    st.ink(c, px=3)
st.onoma("BZZT !", st.from_screen(0.55, 0.3, 1.5), size=0.17, seed=9, tilt=-6, grow=0.0, face="jaune", side="energie", bubble="blanc", bubble2="energie", px=3, bub_scale=(0.92, 1.0))
caption_top("ÉNERGIE", "energie", txt_c="blanc", tilt=2.0)
finish(3, b, cam, ("jaune", (1.0, 0.35, -0.5)), dict(start=4.0, end=24.0, bands=4, amount=0.72, c="#5B3FA8"), "#4A2E8C")

# ================================================================== 5. VOIX
b = begin(4)
cam = st.camera((0.55, -2.4, 1.45), (-0.3, 8.0, 2.4), lens=50)
st.floor(size=60, loc=(0, 10, 0), mat=st.pattern_toon("sol_voix", "#5A1F3E", "#3A1028", kind="grille", cell=0.3, bar=0.05))
for k, (x, y, rz) in enumerate(((-0.65, 2.2, 28), (1.1, 4.8, -22), (-1.0, 6.8, 22))):
    swb, jacks = st.switchboard("Standard%d" % k, seed=k + 1, px=3.5, cords=10 if k == 0 else 6)
    swb.location = (x, y, 0)
    swb.rotation_euler = (0, 0, math.radians(rz))
hs = st.handset(px=4, cord_to=(-0.35, 0.25, 1.6))
hs.location = st.from_screen(0.62, 0.5, 1.35)
hs.rotation_euler = (math.radians(20), math.radians(-25), math.radians(15))
bpy.context.view_layer.update()
C, X, Y, Z = st.cam_axes()
hp = hs.matrix_world.translation
for k in range(3):
    a0 = math.radians(-35 + k * 35)
    p0 = hp + (X * math.cos(a0) + Y * math.sin(a0)) * 0.24
    p1 = hp + (X * math.cos(a0) + Y * math.sin(a0)) * 0.36
    st.streak(p0, p1, w=0.016, c="encre")
    p0 = hp - (X * math.cos(a0) + Y * math.sin(a0)) * 0.24
    p1 = hp - (X * math.cos(a0) + Y * math.sin(a0)) * 0.36
    st.streak(p0, p1, w=0.016, c="encre")
st.onoma("DRING !", st.from_screen(0.5, 0.72, 1.5), size=0.15, seed=4, tilt=-5, grow=0.1, face="jaune", side="rouge", bubble="blanc", bubble2="voix", px=3, bub_scale=(0.92, 1.0))
caption_top("VOIX", "voix", txt_c="blanc", tilt=-2.0)
finish(4, b, cam, ("jaune", (-1.0, 0.3, -0.5)), dict(start=4.0, end=24.0, bands=4, amount=0.7, c="#8E2E52"), "#7A1840")

st.post(bloom=0.0)

# ------------------------------------------------------------------ rendus des vignettes
# vignettes intermédiaires : dossier temporaire effacé après l'assemblage (keep=1 pour les garder à côté de la planche)
import tempfile
import shutil
KEEP = A("keep", "")
tmpdir = (os.path.splitext(OUT)[0] + "_vignettes") if KEEP else tempfile.mkdtemp(prefix="fq_q08_")
os.makedirs(tmpdir, exist_ok=True)
paths = []
for i, S in enumerate(SETS):
    if ONLY and str(i) not in ONLY.split(","):
        continue
    panel_res(i)
    sc.camera = S["cam"]
    st.S["cam"] = S["cam"]
    bpy.context.view_layer.update()
    for j, S2 in enumerate(SETS):
        S2["bd"].hide_render = (j != i)
    c, d = S["rim"]
    st.rim_light(d, c, width=0.62)
    f = S["fog"]
    st.fog(start=f["start"], end=f["end"], bands=f["bands"], amount=f["amount"], c=f["c"])
    pth = os.path.join(tmpdir, "v%d.png" % i)
    sc.render.filepath = pth
    bpy.ops.render.render(write_still=True)
    paths.append((i, pth))

# ------------------------------------------------------------------ assemblage de la planche
Wp, Hp = int(round(PW * S_)), int(round(PH * S_))
page = np.zeros((Hp, Wp, 4), dtype=np.float32)
page[..., :3] = st.col("blanc")
page[..., 3] = 1.0
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
yy += 0.5
xx += 0.5
BORDER = 7.0 * S_


def signed_dist(poly):
    area = 0.0
    for k in range(4):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % 4]
        area += x0 * y1 - x1 * y0
    sgn = 1.0 if area > 0 else -1.0
    dmin = np.full((Hp, Wp), 1e9, dtype=np.float32)
    for k in range(4):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % 4]
        L_ = math.hypot(x1 - x0, y1 - y0)
        d = sgn * ((x1 - x0) * (yy - y0) - (y1 - y0) * (xx - x0)) / L_
        dmin = np.minimum(dmin, d)
    return dmin


ink = np.array(list(st.col("encre")) + [1.0], dtype=np.float32)
for i, pth in paths:
    P = PANELS[i]
    dist = signed_dist(P["poly"])
    page[dist > -BORDER] = ink
    img = bpy.data.images.load(pth)
    w_, h_ = img.size
    arr = np.array(img.pixels[:], dtype=np.float32).reshape(h_, w_, 4)[::-1]
    inner = dist > 0.0
    sub = page[P["by0"]:P["by0"] + h_, P["bx0"]:P["bx0"] + w_]
    m = inner[P["by0"]:P["by0"] + h_, P["bx0"]:P["bx0"] + w_]
    sub[m] = arr[:sub.shape[0], :sub.shape[1]][m]
    page[P["by0"]:P["by0"] + h_, P["bx0"]:P["bx0"] + w_] = sub
    bpy.data.images.remove(img)
out = bpy.data.images.new("Planche", Wp, Hp, alpha=False)
out.pixels.foreach_set(page[::-1].ravel())
out.filepath_raw = OUT
out.file_format = "PNG"
out.save()
print("PLANCHE", OUT, Wp, Hp)
if not KEEP:
    shutil.rmtree(tmpdir, ignore_errors=True)
