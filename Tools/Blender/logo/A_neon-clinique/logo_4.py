# logo_4 « RITA » : le duel en embleme. Le visage holographique de RITA (fil de fer glacier, etat haute definition,
# expression paniquee) sert de medaillon ; FORCE QUIT le barre en lettres pleines ambrees, etroites et penchees
# (l'ambre est la couleur du joueur), cernees d'un trait abysse. Le visage se desagrege en pixels du cote frappe.
# Le titre passe devant la bouche : bouche et micro du casque sont retires (mouth=1 les rend), RITA est baillonnee.
# Sous le titre, la plaque nominative de RITA en lettres machine : nom teste « FORCE QUIT RITA ».
# Cadre 2750 x 1720 (rx, ry) serre sur l'embleme : a pct=100, le recadrage de post.py depasse 2400 px de large.
# Lettrage : dessin original penche a coupes d'elan (glyphs.py, Face FRAPPE) ; « RITA » en DejaVu Sans Mono
# (licence libre Bitstream Vera / DejaVu). Visage : module de style de la direction (S.rita).
# Rendu en deux passes (hologramme additif) : Tools/Blender/render.sh logo/A_neon-clinique/logo_4.py sortie.png
#   -> sortie.png (alpha) + sortie_noir.png (couleur sur noir) ; python3 post.py logo sortie.png logo_4.png noir=sortie_noir.png
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "A_neon-clinique"))
import logo_a as L  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix, Euler  # noqa: E402

S, G = L.S, L.G
A, F, U = L.A, L.F, L.U

sc = L.setup(res=(int(A("rx", "2750")), int(A("ry", "1720"))), samples=int(A("samples", "64")), exposure=F("exp", "0.0"))
cam = S.Cam((F("camx", "0.25"), -7.6, F("camz", "0.05")), (0.0, 0.0, F("tz", "0.33")), lens=F("lens", "76.5"))

# ------------------------------------------------------------------ RITA
FH = F("fh", "1.6")
FACE = Vector((0.0, 0.0, F("fz", "0.36")))
S.rita(FACE, FH, cam, state="hd", expr=A("expr", "panique"), hs=F("hs", "0.55"), pitch=F("fpitch", "2.0"), disint=F("disint", "0.38"),
       light_e=F("face_e", "35"), motes=int(A("motes", "90")), lw=F("lw", "1.5"))
# les pixels qui s'echappent restent pres du visage (le nuage elargissait trop le logo)
pix = bpy.data.objects.get("RitaPixels")
if pix is not None:
    import bmesh as _bm
    bmp = _bm.new()
    bmp.from_mesh(pix.data)
    far = [v for v in bmp.verts if v.co.x > F("pix_max", "1.3") or v.co.z > 1.2]
    _bm.ops.delete(bmp, geom=far, context="VERTS")
    bmp.to_mesh(pix.data)
    bmp.free()
# bouche et micro du casque passeraient par l'ouverture du C : le titre les recouvre, RITA est baillonnee par FORCE QUIT
if A("mouth", "0") != "1":
    for o in [o for o in bpy.data.objects if o.name.startswith(("RitaBouche", "RitaMicro", "RitaPerche"))]:
        bpy.data.objects.remove(o)

# ------------------------------------------------------------------ FORCE QUIT en lettres ambrees
R = L.root("Titre", (0.0, F("ty", "-0.78"), F("tzl", "0.0")))
m_face = S.newmat("A_EmailAmbre")
g = S.G(m_face)
b = g.principled()
gx, gy, gz = g.sep(g.node("ShaderNodeTexCoord").outputs["Generated"])
g.put(b.inputs["Base Color"], g.mixc(gy, (1.0, 0.17, 0.008), (1.0, 0.5, 0.07)))
b.inputs["Roughness"].default_value = 0.3
b.inputs["Coat Weight"].default_value = 1.0
b.inputs["Coat Roughness"].default_value = 0.05
g.put(b.inputs["Emission Color"], g.mixc(gy, (1.0, 0.2, 0.01), (1.0, 0.48, 0.07)))
b.inputs["Emission Strength"].default_value = F("amb_glow", "1.3")
m_side = S.m_simple("A_EmailAmbreFlanc", (0.55, 0.12, 0.012), 0.35, coat=0.6, emission=(1.0, 0.25, 0.02), strength=F("side_glow", "0.15"))
m_back = S.m_simple("A_EmailAmbreDos", (0.3, 0.07, 0.01), 0.5)
m_rim = S.m_simple("A_EmailAmbreArete", (1.0, 0.55, 0.16), 0.18, coat=1.0, emission=(1.0, 0.5, 0.12), strength=F("rim_glow", "2.0"))
DEPTH = F("depth", "2.6")
objs, lay, C0 = L.letters(L.FRAPPE, "FORCE QUIT", DEPTH, [m_face, m_back, m_side, m_rim], bev=F("bev", "0.24"), parent=R)
for o in objs:
    o.location.z = DEPTH / 2 * U
# trait abysse autour des lettres (contre-plaque par dilatation)
m_key = S.m_simple("A_TraitAbysse", (0.012, 0.016, 0.024), 0.45, coat=0.4)
sil = L.silhouette("SilhouetteTitre", lay, C0, 0.8, m_key)
sil.parent = R
sil.location.z = -0.4 * U
L.dilate(sil, F("kd", "1.05"), n=24, name="TraitAbysse", parent=R)
# fin liseret ambre autour du trait (lisible sur le visage comme sur un fond clair)
m_edge = S.emis("A_LiseretAmbre", (1.0, 0.32, 0.03), F("edge_e", "1.6"))
sil2 = L.silhouette("SilhouetteTitre2", lay, C0, 0.4, m_edge)
sil2.parent = R
sil2.location.z = -0.75 * U
L.dilate(sil2, F("kd", "1.05") + F("ked", "0.22"), n=32, name="LiseretAmbre", parent=R)

# ------------------------------------------------------------------ plaque nominative « RITA »
NZ = F("nz", "-0.4")
NR = L.root("Plaque", (0.0, F("ty", "-0.78") + 0.02, NZ))
m_name = S.emis("A_NomRita", (0.2, 0.72, 1.0), F("name_e", "2.6"))
m_line = S.emis("A_FiletRita", (0.12, 0.6, 1.0), F("line_e", "3.5"))
NS = F("name_size", "0.2")
t = L.bold_text_mesh(A("name", "RITA"), NS, m_name, font=S.MONO, bold=F("name_bold", "0.05"), spacing=F("name_sp", "1.45"), name="NomRita", square=True)
t.parent = NR
t.location = (F("name_dx", "0.02"), 0.0, 0.0)
bpy.context.view_layer.update()
half = t.dimensions.x / 2
LW = F("line_w", "0.8")
for s_ in (-1, 1):
    x0 = s_ * (half + 0.09)
    x1 = s_ * (half + 0.09 + LW)
    bar = kit.cube(loc=(0, 0, 0), size=(abs(x1 - x0), 0.012, 0.004), material=m_line, name="Filet")
    bar.parent = NR
    bar.location = ((x0 + x1) / 2, -0.004 * 0, 0.0)
    tick = kit.cube(loc=(0, 0, 0), size=(0.012, 0.075, 0.004), material=m_line, name="Bout")
    tick.parent = NR
    tick.location = (x1, 0.0, 0.0)
# fond sombre de la plaque, pour la lecture sur fond clair
m_nbg = S.m_simple("A_PlaqueFond", (0.012, 0.016, 0.024), 0.5)
pb = kit.cube(loc=(0, 0, 0), size=(2 * (half + 0.12), NS * 1.05, 0.01), material=m_nbg, name="PlaqueFond")
pb.parent = NR
pb.location = (0.0, 0.0, -0.012)
S.bevel(pb, 0.01, 2)

# ------------------------------------------------------------------ choc : etincelles ambrees ou les lettres heurtent le visage
bpy.context.view_layer.update()
qi = next(i for i, (ch, _, _, _) in enumerate(lay) if ch == "Q")
Q = objs[qi]
PW = Q.matrix_world @ Vector((F("px", "-0.06"), F("py", "0.2"), DEPTH / 2 * U))
axis = Vector((F("ax", "0.35"), -0.55, F("az", "0.9"))).normalized()
L.sparks(PW, axis, Vector((0, -1, 0)), scale=1.0, n=int(A("nsp", "70")), cone=F("cone", "65"), reach=F("reach", "0.55"), seed=31,
         thick=F("sthick", "1.4"), length=F("slen", "1.5"), hot=14.0, warm=8.0, ntrails=4, grav=0.15)

# ------------------------------------------------------------------ lumieres
S.area_rect((-1.6, -5.0, 2.6), (0.0, -0.8, 0.0), 3.0, 1.0, F("key_e", "100"), (0.78, 0.88, 1.0), name="Cle")
for s_ in (-1, 1):
    S.area_rect((s_ * 3.0, 0.8, 0.6), (s_ * 0.8, -0.8, 0.0), 1.2, 1.2, F("rim_e", "160"), (0.32, 0.7, 1.0), name="ContreJour")
sw = S.area_rect((F("swx", "0.8"), -5.6, F("swz", "0.6")), (0.0, -0.78, 0.0), 0.06, 7.0, F("sweep_e", "80"), (1.0, 0.92, 0.82), name="Balayage")
sw.rotation_euler.rotate_axis("Z", math.radians(F("sw_rot", "32")))
sw.data.diffuse_factor = 0.0
amb = kit.point(PW + Vector((0.0, -0.15, 0.05)), energy=F("amb_e", "12"), color=(1.0, 0.5, 0.12), radius=0.04)
S.limit(amb, 1.0)

print("SCREEN visage", cam.scr(FACE), "haut", cam.scr(FACE + Vector((0, 0, FH * 0.55))), "titre", cam.scr(Vector((0, -0.78, 0))),
      "gauche", cam.scr(Vector((-1.35, -0.78, 0))), "droite", cam.scr(Vector((1.35, -0.78, 0))), "nom", cam.scr(Vector((0, -0.76, NZ))))
OUT = kit.out_path()
if A("dry", "0") != "1":
    L.render_logo(OUT, two_pass=True)
