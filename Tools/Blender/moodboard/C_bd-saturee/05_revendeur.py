# 05_revendeur : Marco, le revendeur de pièces d'occasion, devant sa camionnette ouverte sur le parking,
# au crépuscule ; derrière la glissière, la vallée de halls de serveurs, les tours de refroidissement et RITA sur son dôme.
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "C_bd-saturee"))
import bpy
import bmesh
import style as st
from mathutils import Vector, Matrix

A = st.A
OUT = st.kit.out_path()
sc = st.setup(samples=int(A("samples", "32")))
cam = st.camera((float(A("cx", "0.3")), float(A("cy", "-4.3")), float(A("cz", "1.15"))), (float(A("tx", "0.3")), 3.0, float(A("tz", "1.8"))), lens=float(A("lens", "27")))
cam.data.clip_end = 6000
st.key_light((float(A("kx", "0.5")), 0.7, -0.5), shadow=True, angle=0.4)
st.rim_light((0.9, 0.3, -0.55), A("rim", "memoire"), width=0.6)
st.fog(start=40.0, end=1400.0, bands=4, amount=float(A("fog", "0.7")), c="#FF8E8E")
rnd = random.Random(8)
PX = float(A("px", "4.5"))

# ------------------------------------------------------------------ le parking
asph = st.pattern_toon("asphalte", "#3A4180", "#2C3266", kind="grille", cell=2.6, bar=0.025, rim=0.0)
st.kit.cube(loc=(0, 2, -0.5), size=(80, 30, 1.0), material=asph)
lines = st.toon("marquage", "jaune", rim=0.0, dots=0.0)
for i in range(-8, 9):
    st.kit.cube(loc=(i * 3.0 + 1.6, -2.0, 0.005), size=(0.12, 4.5, 0.01), material=lines)
haz = st.pattern_toon("glissiere", "jaune", "encre", kind="hachures", cell=0.5, rim=0.0)
GY = float(A("gy", "9.5"))
curb = st.kit.cube(loc=(0, GY, 0.12), size=(80, 0.4, 0.24), material=st.toon("bordure", "blanc", rim=0.0))
st.ink(curb, px=3)
rail = st.kit.cube(loc=(0, GY, 0.72), size=(80, 0.12, 0.3), material=haz)
st.ink(rail, px=3)
for i in range(-20, 21):
    p = st.kit.cube(loc=(i * 2.0, GY, 0.4), size=(0.12, 0.12, 0.8), material=st.toon("poteau", "acier", rim=0.0))
    st.ink(p, px=2.5)

# ------------------------------------------------------------------ la vallée
VZ = float(A("vz", "-12.0"))
val = st.toon("vallee", "#4B3A8C", shade="#3A2A6E", deep="#261A4D", rim=0.0)
st.kit.plane(loc=(0, 1200, VZ), size=4000, material=val)


def hall_mat():
    m = bpy.data.materials.new("BD_hall_mur")
    nb = st.NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    g = nb.n("ShaderNodeGroup")
    g.node_tree = st.toon_group()
    b, s_, d = st.tones("nuit")
    g.inputs["Base"].default_value = tuple(st.lin("#3A4485")) + (1,)
    g.inputs["Shade"].default_value = tuple(st.lin(s_)) + (1,)
    g.inputs["Deep"].default_value = tuple(st.lin(d)) + (1,)
    g.inputs["Rim"].default_value = 0.0
    tc = nb.n("ShaderNodeTexCoord")
    gx, gy, gz = nb.sep(tc.outputs["Generated"])
    band = nb.m("MULTIPLY", nb.m("GREATER_THAN", gz, 0.4), nb.m("LESS_THAN", gz, 0.66))
    win = nb.m("LESS_THAN", nb.m("FRACT", nb.m("MULTIPLY", nb.m("ADD", gx, gy), 30.0)), 0.6)
    lit = nb.m("MULTIPLY", band, win)
    r = nb.wn(nb.vm("FLOOR", nb.vm("MULTIPLY", nb.n("ShaderNodeNewGeometry").outputs["Position"], (0.02, 0.02, 0.02))))
    em = nb.n("ShaderNodeEmission")
    nb.L(nb.mix(nb.m("GREATER_THAN", r, 0.55), tuple(st.lin("cyan")) + (1,), tuple(st.lin("jaune")) + (1,)), em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.3
    mx = nb.n("ShaderNodeMixShader")
    nb.L(lit, mx.inputs[0])
    nb.L(g.outputs[0], mx.inputs[1])
    nb.L(em.outputs[0], mx.inputs[2])
    nb.L(mx.outputs[0], out.inputs["Surface"])
    return m


HM = hall_mat()
roof_m = st.toon("hall_toit", "#B7B0E0", shade="#8079B8", deep="#4E4788", rim=0.0)
bm = bmesh.new()
bmr = bmesh.new()
for row in range(10):
    y = 120 + row * 90 + rnd.uniform(-10, 10)
    for col in range(-9, 10):
        if rnd.random() < 0.1:
            continue
        x = col * 80 + rnd.uniform(-12, 12) + (row % 2) * 35
        Lh, Wh, Hh = rnd.uniform(50, 70), rnd.uniform(18, 26), rnd.uniform(18, 28)
        st.bm_box(bm, (x, y, VZ + Hh / 2), (Lh, Wh, Hh), 0)
        st.bm_box(bmr, (x, y, VZ + Hh + 0.8), (Lh + 1.5, Wh + 1.5, 1.6), 0)
halls = st.mesh_obj("Halls", bm, [HM])
roofs = st.mesh_obj("Toits", bmr, [roof_m])
st.ink(halls, w=0.5)
st.ink(roofs, w=0.5)

# tours de refroidissement et panaches de vapeur en nuages de BD
tower_m = st.toon("tour", "creme", rim=1.0)
band_m = st.toon("tour_bande", "rouge", rim=0.0)
steam_m = st.toon("vapeur", "blanc", shade="#E3D2F2", deep="#B8A2DE", rim=1.0, fog=0.35)
TOWERS = [(-150, 260), (-280, 420), (-430, 560), (-170, 700), (560, 420), (700, 640)]
for i, (x, y) in enumerate(TOWERS):
    hgt = 75 + 18 * (i % 3)
    prof = []
    for k in range(9):
        t = k / 8
        r = 24 * math.sqrt(1 + ((t - 0.72) / 0.42) ** 2) * 0.6
        prof.append((r, VZ + hgt * t))
    tw = st.lathe2("Tour", prof, seg=36, mat=tower_m, cap_bottom=False, cap_top=False)
    tw.location = (x, y, 0)
    st.ink(tw, w=0.8)
    bd = st.lathe2("Bande", [(prof[-1][0] * 1.02, VZ + hgt * 0.88), (prof[-1][0] * 1.025, VZ + hgt)], seg=36, mat=band_m, cap_bottom=False, cap_top=False)
    bd.location = (x, y, 0)
    if i in (0, 2, 4, 5):
        for k in range(6):
            sp = st.kit.sphere(loc=(x + rnd.uniform(-8, 8) + k * 5, y + rnd.uniform(-5, 5), VZ + hgt + 8 + k * 10 + rnd.uniform(0, 4)),
                               r=13 + k * 3.0, material=steam_m, segments=20)
            st.ink(sp, w=0.8)

# le dôme central et RITA, géante dans le ciel au-dessus de la scène
RD = float(A("rd", "900"))
rp = st.from_screen(float(A("rsx", "0.72")), float(A("rsy", "0.73")), RD)
DX, DY = rp.x, rp.y
dome = st.kit.sphere(loc=(DX, DY, VZ), r=110, scale=(1.0, 1.0, 0.62), material=st.toon("dome", "#5B6BC8", shade="#3949A3", deep="#273277", rim=1.0), segments=48)
st.ink(dome, w=1.4)
for k, cc in enumerate(("vision", "memoire", "froid", "energie", "voix")):
    a0 = math.radians(-48 + k * 24)
    h = 34.0
    rr = 110 * math.sqrt(max(0.0, 1 - (h / (110 * 0.62)) ** 2)) + 1.0
    stripe = st.kit.cube(loc=(DX + rr * math.sin(a0), DY - rr * math.cos(a0), VZ + h), size=(18, 3, 10), rot=(0, 0, a0), material=st.flat("dome_" + cc, cc, strength=1.2))
ring = st.kit.cylinder(loc=(DX, DY, VZ), r=112, depth=12, material=st.toon("dome_socle", "nuit", rim=0.0), verts=48)
st.ink(ring, w=1.4)
r = st.rita(A("expr", "ruse"), "hd", ink_w=float(A("rink", "0.022")), hang=0.0, fog=0.0)
r.location = rp
r.scale = (float(A("rs", "118")),) * 3
st.face_cam(r)
for side in (-1, 1):
    beam = st.kit.cylinder(loc=(DX + side * 45, DY + 20, (VZ + rp.z) / 2), r=3.0, depth=rp.z - VZ, material=st.toon("mat_rita", "nuit", rim=0.0), verts=12)

# montagnes en silhouette, soleil couchant
mt = st.empty("Montagnes", (0, 2400, 0))
pts = [(-3000, -200)]
for i in range(40):
    x = -3000 + i * 160
    pts.append((x + 80, 60 + rnd.uniform(40, 200)))
    pts.append((x + 160, 40 + rnd.uniform(0, 60)))
pts.append((3600, -200))
st.inked_shape("crete", pts, st.flat("montagne", "#6B4FB8", fog=0.0), w=8.0, parent=mt)
mt.rotation_euler = (math.radians(90), 0, 0)
sun_ = st.empty("Soleil", (float(A("sunx", "-900")), 2600, 160))
st.shape("soleil", st.ellipse(0, 0, 190, 190, 64), st.flat("soleil", "#FFF0A8"), parent=sun_)
st.shape("soleil_halo", st.ellipse(0, 0, 260, 260, 64), st.flat("soleil_halo", "#FFC94A"), z=-2, parent=sun_)
sun_.rotation_euler = (math.radians(90), 0, 0)

# ------------------------------------------------------------------ la camionnette, son chargement
VX, VY = float(A("vx", "0.0")), float(A("vy", "2.6"))
V, vi = st.marco_van(px=PX)
V.location = (VX, VY, 0)
V.rotation_euler = (0, 0, math.radians(float(A("vr", "0"))))
bpy.context.view_layer.update()
ox0, ox1, oz0, oz1, iy1 = vi["ox0"], vi["ox1"], vi["oz0"], vi["oz1"], vi["iy1"]
# outils pendus au panneau perforé du fond (les paliers à venir)
kb, info = st.keyboard(name="ClavierVan")
kb.parent = V
kb.scale = (1.1, 1.1, 1.1)
kb.rotation_euler = (math.radians(90), math.radians(-4), 0)
kb.location = (ox0 + 0.12, iy1 - 0.08, 1.62)
ex = st.extinguisher(px=3.5, parent=V)
ex.location = (ox0 + 0.95, iy1 - 0.2, 1.05)
ax = st.fire_axe(px=3.5, parent=V)
ax.location = (ox1 - 0.25, iy1 - 0.1, 0.95)
ax.rotation_euler = (0, math.radians(-12), 0)
# étagères basses : cartes graphiques, barrettes, caisse de puces
shelf_m = st.toon("etagere", "bois", rim=0.0)
for k, zz in enumerate((0.92, 1.3)):
    sh = st.kit.cube(loc=(0, 0, 0), size=(0.55, 0.5, 0.04), material=shelf_m)
    sh.parent = V
    sh.location = (ox0 + 0.32, iy1 - 0.3, zz)
    st.ink(sh, px=3)
    for j in range(2):
        g = st.gpu("CGvan", parent=V, shroud=("blanc", "rouge", "encre")[(k + j) % 3])
        g.location = (ox0 + 0.18 + j * 0.27, iy1 - 0.3, zz + 0.1)
        g.rotation_euler = (math.radians(78), 0, math.radians(rnd.uniform(-8, 8)))
        g.scale = (1.0, 1.0, 1.0)
crate = st.kit.cube(loc=(0, 0, 0), size=(0.5, 0.42, 0.3), material=st.toon("caisse", "bois", rim=1.0), bevel=0.02)
crate.parent = V
crate.location = (ox1 - 0.45, -0.55, 0.7)
st.ink(crate, px=3)
for k in range(12):
    c = st.chip("PuceCaisse", s=0.07, parent=V)
    c.location = (ox1 - 0.45 + rnd.uniform(-0.2, 0.2), -0.55 + rnd.uniform(-0.16, 0.16), 0.86 + rnd.uniform(0, 0.06))
    c.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.3))
bpy.context.view_layer.update()
for o in V.children:
    if o.type == "EMPTY" and not any(md.type == "SOLIDIFY" for ch in o.children_recursive for md in getattr(ch, "modifiers", [])):
        st.ink_tree(o, px=3.0)

# tableau blanc du cours de la barrette, qui baisse
wb = st.empty("Tableau", (VX + float(A("wbx", "3.2")), VY - 1.15, 0))
board = st.kit.cube(loc=(0, 0, 1.45), size=(1.25, 0.05, 0.9), material=st.toon("tableau", "blanc", rim=0.0, flat=0.5), bevel=0.02)
board.parent = wb
fr = st.kit.cube(loc=(0, 0.01, 1.45), size=(1.33, 0.04, 0.98), material=st.toon("tableau_cadre", "acier", rim=1.0), bevel=0.02)
fr.parent = wb
legs = []
for side in (-1, 1):
    lg = st.tube("pied", [(side * 0.5, 0.05, 0.0), (side * 0.42, 0.0, 1.0)], 0.025, st.toon("pied_tableau", "acier", rim=1.0), parent=wb, smooth_path=False)
    legs.append(lg)
lg = st.tube("pied", [(0.0, 0.5, 0.0), (0.0, 0.05, 1.4)], 0.025, st.toon("pied_tableau", "acier", rim=1.0), parent=wb, smooth_path=False)
legs.append(lg)
tt = st.text_mesh("COURS DE LA BARRETTE", size=0.085, extrude=0.0, mats=(st.flat("txt_bleu", "bleu"),), parent=wb)
tt.rotation_euler = (math.radians(90), 0, 0)
tt.location = (0, -0.03, 1.78)
chart = [(-0.5, 0.25), (-0.32, 0.18), (-0.18, 0.21), (-0.02, 0.02), (0.12, 0.06), (0.3, -0.16), (0.48, -0.26)]
cl = st.empty("Courbe", (0, -0.032, 1.42), wb)
cl.rotation_euler = (math.radians(90), 0, 0)
st.shape("courbe", st.stroke(chart, 0.03, taper=0.1), st.flat("txt_rouge", "rouge"), parent=cl)
st.shape("fleche", [(0.53, -0.33), (0.41, -0.29), (0.5, -0.19)], st.flat("txt_rouge", "rouge"), parent=cl)
st.shape("axe_v", [(-0.56, -0.34), (-0.545, -0.34), (-0.545, 0.33), (-0.56, 0.33)], st.flat("txt_bleu", "bleu"), z=-0.001, parent=cl)
st.shape("axe_h", [(-0.56, -0.34), (0.56, -0.34), (0.56, -0.325), (-0.56, -0.325)], st.flat("txt_bleu", "bleu"), z=-0.001, parent=cl)
wb.rotation_euler = (0, 0, math.radians(float(A("wbr", "-16"))))
bpy.context.view_layer.update()
for o in [board, fr] + legs:
    st.ink(o, px=PX)

# ------------------------------------------------------------------ Marco
D = st.dealer(px=PX)
D.location = (VX + float(A("dlx", "-2.15")), VY + float(A("dly", "-1.5")), 0)
D.rotation_euler = (0, 0, math.radians(float(A("dlr", "26"))))
D.scale = (float(A("dls", "0.92")),) * 3
bpy.context.view_layer.update()
st.ink_tree(D, px=PX)
b = st.balloon("Psst ! Je rachète tout.", st.from_screen(float(A("bx", "0.225")), float(A("by", "0.8")), 3.0), width=1.3, height=0.34,
               tail=(float(A("btx", "-0.24")), -0.5), size=0.11, w=0.022, tail_w=0.16)
st.face_cam(b, tilt=3)

# étoiles
for i in range(34):
    sx, sy = rnd.uniform(0.02, 0.98), rnd.uniform(0.82, 0.99)
    st.spark(st.from_screen(sx, sy, 3000), size=rnd.uniform(6, 13), n=4, c="blanc", core="blanc", w=0.0, seed=700 + i)

# ciel en bandes franches
st.backdrop("#1B1F3B", kind="bands", bands=[(0.0, "#FFD23F"), (float(A("b1", "0.5")), "#FF9F1C"), (float(A("b2", "0.57")), "#EE4266"), (float(A("b3", "0.65")), "#9B5DE5"), (float(A("b4", "0.76")), "#5B3FA8"), (float(A("b5", "0.88")), "#2E3566")])
st.post(bloom=float(A("bloom", "0.25")), threshold=1.1)
st.render(OUT)
