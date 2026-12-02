# logo_3 « AFFICHEUR » : le titre sur un afficheur a 16 segments suspendu dans le hall, de la famille du compteur
# de QI de RITA. Segments glacier, segments eteints visibles sous la vitre fumee, ligne defilante a points ambres
# en dessous : nom teste « FORCE QUIT · DATACENTER SMASHER » (le sous-titre propose dans CONCEPTS.md).
# Le clavier vient de frapper le Q : la vitre est etoilee, les segments du Q surchauffent en ambre, des etincelles
# jaillissent ; un cable a cede, le panneau pend de travers.
# Lettrage : segments dessines (glyphs.py, seg_shapes), aucune police ; sous-titre en DejaVu Sans Mono sous masque de points.
# Rendu : Tools/Blender/render.sh logo/A_neon-clinique/logo_3.py sortie.png [pct=50 samples=16]
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "A_neon-clinique"))
import logo_a as L  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, Euler  # noqa: E402

S, G = L.S, L.G
A, F, U = L.A, L.F, L.U

sc = L.setup(res=(2400, 1250), samples=int(A("samples", "64")), exposure=F("exp", "0.0"))
TITLE = A("title", "FORCE QUIT")
SUB = A("sub", "DATACENTER SMASHER")
CW, CH, PITCH = 6.0, 10.0, 7.5   # cellule, pas
SLANT = math.tan(math.radians(F("slant", "8")))
NC = len(TITLE)
DW = NC * PITCH - (PITCH - CW)            # largeur des caracteres
MX, MT, MB = 3.4, 3.0, 6.6                # marges : cotes, haut, bas (la ligne defilante est en bas)
PW, PH = DW + 2 * MX + CH * SLANT, CH + MT + MB
DEPTH = 6.0

# ------------------------------------------------------------------ materiaux
m_lit = S.emis("A_SegmentAllume", (0.05, 0.5, 1.0), F("seg_e", "2.3"))
m_hot = S.emis("A_SegmentSurchauffe", (1.0, 0.3, 0.03), F("hot_e", "4"))
m_ghost = S.m_simple("A_SegmentEteint", (0.016, 0.02, 0.027), 0.8, emission=(0.1, 0.4, 1.0), strength=F("ghost_e", "0.015"))
m_case = S.m_paint("A_Caisson", col=(0.03, 0.036, 0.047), rough=0.34, metal=0.65, coat=0.35, coat_r=0.08, wear=0.35, wear_scale=9.0)
m_inner = S.m_simple("A_FondAfficheur", (0.014, 0.017, 0.022), 0.85)
m_glass = S.m_glass("A_VitreAfficheur", alpha=F("glass_a", "0.16"), tint=(0.02, 0.03, 0.04), rough=0.03, glow=0.0)
m_bolt = S.m_chrome()
m_cable = S.m_simple("A_Cable", (0.18, 0.19, 0.2), 0.35, metal=1.0)


def m_dots(name, col, strength, pitch):
    """Points de LED : masque de disques en coordonnees objet (ligne defilante)."""
    m = S.newmat(name)
    g = S.G(m)
    out = g.out()
    ox, oy, oz = g.sep(g.obj())
    fx = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", ox, pitch)), 0.5)
    fy = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", oy, pitch)), 0.5)
    r = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", fx, fx), g.m("MULTIPLY", fy, fy)))
    dot = g.m("LESS_THAN", r, 0.4)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], col)
    g.put(e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", dot, strength), strength * 0.04))
    g.link(e.outputs[0], out.inputs["Surface"])
    return m


def prisms(name, polys, depth, mat, scale=U, z=0.0, parent=None):
    """Prismes plats (segments convexes) en un seul maillage, centres en z (unites) : face avant a z + depth/2."""
    bm = bmesh.new()
    for pts in polys:
        top = [bm.verts.new((x * scale, y * scale, (z + depth / 2) * scale)) for (x, y) in pts]
        bot = [bm.verts.new((x * scale, y * scale, (z - depth / 2) * scale)) for (x, y) in pts]
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))
        n = len(pts)
        for i in range(n):
            bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    o = S.mesh_obj(name, bm, [mat])
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ panneau (repere : XY = face, +Z vers la camera)
R = L.root("Afficheur")
x0 = -PW / 2
seg = G.seg_shapes(CW, CH, th=F("th", "1.08"), gap=0.17)
lit, hot, ghost = [], [], []
cells = []
HOT = {"Q": set(A("hot_q", "f e a1 d1").split()), "E": set(A("hot_e2", "a2 g2 d2").split())}
for i, ch in enumerate(TITLE):
    cx = x0 + MX + i * PITCH
    cy = MB - PH / 2
    on = set(G.SEG16.get(ch, "").split())
    cells.append((ch, cx, cy))
    for name, poly in seg.items():
        pts = G.shear([(cx + x, cy + y) for (x, y) in poly], SLANT, cy)
        if name in on:
            (hot if name in HOT.get(ch, ()) else lit).append(pts)
        else:
            ghost.append(pts)
prisms("SegmentsAllumes", lit, 0.35, m_lit, parent=R)
if hot:
    prisms("SegmentsSurchauffe", hot, 0.35, m_hot, parent=R)
prisms("SegmentsEteints", ghost, 0.2, m_ghost, z=-0.08, parent=R)
# caisson, fond, cadre, vitre
bm = bmesh.new()
S.bm_box(bm, (0, 0, -DEPTH / 2 * U - 0.25 * U), (PW * U, PH * U, DEPTH * U), 0)
case = S.mesh_obj("Caisson", bm, [m_case], parent=R)
S.bevel(case, 0.35 * U, 3)
bm = bmesh.new()
S.bm_box(bm, (0, 0, -0.21 * U), ((PW - 1.6) * U, (PH - 1.6) * U, 0.02 * U), 0)
S.mesh_obj("FondAfficheur", bm, [m_inner], parent=R)
fr_out = G.crect(-PW / 2, -PH / 2, PW / 2, PH / 2, 1.2, 1.2, 1.2, 1.2)
fr_in = G.crect(-PW / 2 + 1.1, -PH / 2 + 1.1, PW / 2 - 1.1, PH / 2 - 1.1, 0.5, 0.5, 0.5, 0.5)[::-1]
frame = L.to_mesh(L.curve_obj("Cadre", [fr_out, fr_in], 1.3))
frame.parent = R
frame.location = (0, 0, 0.45 * U)
frame.data.materials.append(m_case)
S.bevel(frame, 0.22 * U, 3)
gl = kit.plane(loc=(0, 0, 0), size=1.0, material=m_glass, name="Vitre")
gl.scale = ((PW - 2.0) * U, (PH - 2.0) * U, 1)
gl.parent = R
gl.location = (0, 0, 0.55 * U)
for sx in (-1, 1):
    for sy in (-1, 1):
        b_ = kit.cylinder(loc=(0, 0, 0), r=0.28 * U, depth=0.4 * U, material=m_bolt, verts=16, name="Vis")
        b_.parent = R
        b_.location = (sx * (PW / 2 - 0.55), sy * (PH / 2 - 0.55), 1.15 * U)
# liseret lumineux sous le cadre (le panneau eclaire le hall)
lis = kit.cube(loc=(0, 0, 0), size=((PW - 3.0) * U, 0.12 * U, 0.12 * U), material=S.emis("A_LiseretAfficheur", (0.08, 0.55, 1.0), 4.0), name="Liseret")
lis.parent = R
lis.location = (0, (-PH / 2 - 0.05) * U, -1.5 * U)

# ligne defilante : sous-titre en points ambres
m_sub = m_dots("A_PointsAmbre", (1.0, 0.34, 0.03), F("sub_e", "6"), F("dot_p", "0.0062"))
sub = L.bold_text_mesh(SUB, F("sub_size", "4.1") * U, m_sub, font=S.MONO, bold=F("sub_bold", "0.05"), spacing=F("sub_sp", "1.12"),
                       name="LigneDefilante", square=True)
sub.parent = R
sub.location = (F("sub_dx", "0.0") * U, (-PH / 2 + MB * 0.47) * U, 0.0)
sub_bg = prisms("LigneFond", [G.crect(-DW / 2 - 0.4, -PH / 2 + 1.5, DW / 2 + 0.4, -PH / 2 + MB - 1.2)], 0.05, m_inner, z=-0.1, parent=R)
# separateur entre le titre et la ligne defilante
sep = prisms("Separateur", [G.crect(-DW / 2, -PH / 2 + MB - 0.95, DW / 2 + CH * SLANT, -PH / 2 + MB - 0.75)], 0.1,
             S.emis("A_Separateur", (0.08, 0.5, 1.0), 1.5), z=0.0, parent=R)

# ------------------------------------------------------------------ l'impact sur le Q : vitre etoilee
# le coup tombe dans la case vide entre les deux mots : FORCE et QUIT restent lisibles, la chaleur gagne E et Q
sch, sx_, sy_ = next(c for c in cells if c[0] == " ")
P = (sx_ + CW * F("pxf", "0.5") + CH * F("pyf", "0.6") * SLANT, sy_ + CH * F("pyf", "0.6"))
glass_poly = [G.crect(-PW / 2 + 1.0, -PH / 2 + 1.0, PW / 2 - 1.0, PH / 2 - 1.0)]
lines = G.cracks([glass_poly], P, rays=int(A("rays", "11")), rings=(0.8, 1.8, 3.0, 4.4), seed=int(A("cseed", "7")), rmax=F("crack_r", "6.5"),
                 step=0.45, wob=0.2, branch=0.5)
L.crack_objects(lines, 0.6 * U, [S.emis("A_FeleChaude", (1.0, 0.4, 0.08), 6.0), S.emis("A_FeleFroide", (0.7, 0.9, 1.0), F("crack_e", "1.6"))],
                near=F("near", "1.2"), width=F("cw", "0.045"), parent=R)
# eclats de vitre arraches autour du point d'impact
m_shard = S.m_glass("A_EclatVitre", alpha=0.45, tint=(0.05, 0.08, 0.1), rough=0.02, glow=0.25)

# ------------------------------------------------------------------ suspension : un cable tendu, l'autre rompu
# tilt > 0 : le cote droit (cable rompu) descend ; yaw : le panneau tourne sur son cable ; pitch : il bascule vers nous
R.matrix_world = (Matrix.Rotation(math.radians(F("yaw", "-8")), 4, "Z") @ Matrix.Rotation(math.radians(F("tilt", "6.5")), 4, "Y")
                  @ Matrix.Rotation(math.radians(90 + F("pitch", "5")), 4, "X"))
bpy.context.view_layer.update()
RM = R.matrix_world
ytop = PH / 2
for sx, broken in ((-1, False), (1, True)):
    a = RM @ Vector((sx * (PW / 2 - 6.0) * U, ytop * U, -2.5 * U))
    br = kit.cube(loc=(0, 0, 0), size=(1.2 * U, 1.6 * U, 1.0 * U), material=m_case, name="Patte")
    br.parent = R
    br.location = (sx * (PW / 2 - 6.0) * U, (ytop + 0.7) * U, -2.5 * U)
    if not broken:
        # cable coupe net : le panneau tombe
        rr = random.Random(5)
        b_ = a + Vector((0.004, 0, F("stub", "0.17")))
        S.poly_curve("Cable", [a + Vector((0, 0, 0.05)), b_], 0.0045, m_cable)
        for j in range(5):
            d = Vector((rr.uniform(-0.6, 0.6), rr.uniform(-0.5, 0.5), rr.uniform(0.4, 1.0))).normalized()
            S.poly_curve("Brin", [b_, b_ + d * rr.uniform(0.015, 0.03)], 0.0012, m_cable)
    else:
        rr = random.Random(3)
        pts = [a + Vector((0, 0, 0.05))]
        for k in range(1, 7):
            pts.append(a + Vector((0.025 * k + 0.004 * k * k, -0.01 * k, 0.05 + 0.055 * k - 0.0065 * k * k)))
        S.poly_curve("CableRompu", pts, 0.0045, m_cable, kind="POLY")
        end = pts[-1]
        for j in range(5):
            d = Vector((rr.uniform(0.2, 1.0), rr.uniform(-0.6, 0.3), rr.uniform(-0.3, 0.6))).normalized()
            S.poly_curve("Brin", [end, end + d * rr.uniform(0.02, 0.04)], 0.0012, m_cable)
        S.emis("A_EtincelleCoeur", (1.0, 0.62, 0.26), 18.0)
        S.emis("A_Etincelle", (1.0, 0.28, 0.02), 9.0)
        S.sparks(end, Vector((0.6, -0.4, -0.2)), Vector((0, -1, 0)), n=26, cone=90.0, reach=0.16, seed=19, thick=0.9, length=0.7,
                 hot=18.0, warm=9.0, ntrails=0, grav=0.6, name="EtincellesCable")

PW_ = RM @ Vector((P[0] * U, P[1] * U, 0.6 * U))
axis = Vector((F("ax", "-0.2"), -0.7, F("az", "0.75"))).normalized()
L.sparks(PW_, axis, Vector((0, -1, 0)), scale=1.0, n=int(A("nsp", "90")), cone=F("cone", "70"), reach=F("reach", "0.75"), seed=23,
         thick=F("sthick", "1.5"), length=F("slen", "1.7"), hot=14.0, warm=8.0, ntrails=6, grav=0.15)
shards = [S.shard_proto("EclatVitreProto%d" % k, s=4.0, seed=30 + k, mat=m_shard) for k in range(3)]
for k, sh in enumerate(shards):
    pts, rots, scl = S.burst_points(PW_, axis, Vector((0, -1, 0)), 6, seed=50 + k, cone=100.0, frac=0.6, dmin=0.05, dmax=0.55,
                                    scale=(0.5, 1.4), grav=0.2)
    kit.scatter(sh, pts, rots, scl, name="EclatsVitre%d" % k)

# ------------------------------------------------------------------ camera, lumieres
C_ = RM @ Vector((0, 0, 0))
cam = S.Cam(C_ + Vector((F("camx", "1.1"), F("camy", "-8.4"), F("camz", "-1.25"))), C_ + Vector((0, 0, F("tz", "0.12"))), lens=F("lens", "70"))
S.area_rect(C_ + Vector((-1.5, -4.5, 2.4)), C_, 3.0, 1.0, F("key_e", "160"), (0.75, 0.86, 1.0), name="Cle")
for s_ in (-1, 1):
    S.area_rect(C_ + Vector((s_ * 3.2, 1.6, 1.2)), C_ + Vector((s_ * 1.0, 0, 0)), 1.2, 1.2, F("rim_e", "300"), (0.32, 0.7, 1.0), name="ContreJour")
sw = S.area_rect(C_ + Vector((F("swx", "-1.0"), -6.0, F("swz", "1.2"))), C_, 0.06, 7.0, F("sweep_e", "70"), (0.8, 0.92, 1.0), name="Balayage")
sw.rotation_euler.rotate_axis("Z", math.radians(F("sw_rot", "-30")))
sw.data.diffuse_factor = 0.0
amb = kit.point(PW_ + Vector((0, -0.2, 0.05)), energy=F("amb_e", "10"), color=(1.0, 0.5, 0.12), radius=0.04)
S.limit(amb, 1.2)
lt = kit.point(C_ + Vector((0, -0.6, 0)), energy=F("glow_e", "25"), color=(0.25, 0.65, 1.0), radius=0.5)
lt.data.use_shadow = False
S.limit(lt, 2.0)

print("SCREEN centre", cam.scr(C_), "impact", cam.scr(PW_), "coin", cam.scr(RM @ Vector((PW / 2 * U, PH / 2 * U, 0))),
      cam.scr(RM @ Vector((-PW / 2 * U, -PH / 2 * U, 0))))
OUT = kit.out_path()
if A("dry", "0") != "1":
    L.render_logo(OUT)
