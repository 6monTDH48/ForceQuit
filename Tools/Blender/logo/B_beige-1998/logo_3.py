# FORCE QUIT - direction B « Beige 1998 » - piste de logo 3 « LISTING »
# Une imprimante matricielle beige crache une banniere sur du papier listing a bandes vertes : FORCE QUIT en gros
# caracteres matriciels, et dessous, a l'encre rouge du ruban bicolore, la consigne du post-it :
# « IL N'Y A PAS D'INTERRUPTEUR. » Nom long teste : FORCE QUIT, sous-titre court en francais
# (en anglais : « There is no off switch »). Le papier jaillit, se vrille pour se presenter et finit dechire ;
# des bandes perforees arrachees volettent. Les imprimantes qui impriment toutes seules sont un indice du mystere.
# Lettrage : glyphes matriciels dessines pour le logo (listing.py), aucune police.
#   render.sh logo/B_beige-1998/logo_3.py <sortie.png> [pct=50 samples=16]
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "B_beige-1998"))
import logo_b as L  # noqa: E402
import listing as LS  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

S, kit, A = L.S, L.kit, L.A
sc = L.setup(width=int(A("w", "2800")), samples=int(A("samples", "64")), amb=float(A("amb", "0.24")))

TITLE = "FORCE QUIT"
SUB = A("sub", "IL N'Y A PAS D'INTERRUPTEUR.")
WP = float(A("wp", "0.56"))                 # largeur du papier (m)
ROWS = 7 + 3 + 4 + 20                       # rangees de points utilisees en travers
D = 0.80 * WP / ROWS                        # pas des points (m)
U0 = 0.10 * WP                              # premiere rangee (m depuis le bord bas)


# ------------------------------------------------------------------ l'imprimante matricielle 1998
def printer98(name="Imprimante"):
    """Imprimante matricielle 9 aiguilles : coque beige au nez abaisse, carter du rouleau, fente de sortie et barre de
    coupe, capot fume incline, tableau de commande (trois touches, trois voyants), molette du rouleau, ouies.
    Face vers -Y, sol en z = 0, fente de sortie en (0, 0.07, 0.161)."""
    root = S.empty(name)
    bm = bmesh.new()
    vs = S.bm_box(bm, (0, 0, 0.06), (0.58, 0.38, 0.12), 0)
    for v in vs:
        if v.co.z > 0.1 and v.co.y < 0:
            v.co.z -= 0.02
    S.bm_box(bm, (0, 0.085, 0.14), (0.52, 0.21, 0.04), 0)                   # carter du rouleau
    body = S.mesh_obj(name + "Coque", bm, [S.M("beige")])
    S.rounded(body, 0.012, 3, 40)
    body.parent = root
    bm = bmesh.new()
    S.bm_box(bm, (0, 0.075, 0.1605), (0.45, 0.032, 0.004), 0)               # fente de sortie
    S.bm_box(bm, (0, 0.052, 0.163), (0.47, 0.008, 0.008), 1)                # barre de coupe
    for k in range(5):                                                       # ouies du flanc gauche
        S.bm_box(bm, (-0.2905, -0.08 + k * 0.03, 0.062), (0.004, 0.011, 0.05), 0)
    S.bm_box(bm, (0.17, -0.1915, 0.055), (0.17, 0.004, 0.05), 3)            # tableau de commande
    for k in range(3):
        S.bm_box(bm, (0.115 + k * 0.045, -0.1955, 0.062), (0.032, 0.006, 0.016), 4)
    det = S.mesh_obj(name + "Details", bm, [S.M("slot"), S.M("metal"), S.M("slot"), S.M("beige_shade"), S.M("beige_light")])
    S.rounded(det, 0.0015, 2, 40)
    det.parent = root
    # capot fume : plaque inclinee du nez jusqu'au carter
    bm = bmesh.new()
    yf, zf, yb, zb, hw, th = -0.172, 0.1025, -0.021, 0.150, 0.20, 0.005
    q = [bm.verts.new((sx * hw, y, z + dz)) for (y, z) in ((yf, zf), (yb, zb)) for dz in (0.0, th) for sx in (-1, 1)]
    for idx in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([q[i] for i in idx])
    cov = S.mesh_obj(name + "Capot", bm, [S.glass(name + "Fume", tint="#2E2A26", alpha=0.82, rough=0.12)])
    cov.parent = root
    bm = bmesh.new()
    for k, col in enumerate((0, 0, 1)):
        S.bm_box(bm, (0.115 + k * 0.045, -0.194, 0.040), (0.012, 0.006, 0.006), col)
    leds = S.mesh_obj(name + "Voyants", bm, [S.emit(name + "VoyantVert", "#62FF4E", 12.0), S.emit(name + "VoyantAmbre", "#FFA21A", 12.0)])
    leds.parent = root
    bm = bmesh.new()                                                         # molette du rouleau, flanc gauche
    S.bm_cyl(bm, (-0.305, 0.09, 0.115), 0.036, 0.03, axis="x", verts=32, mat=0)
    for k in range(18):
        a = 2 * math.pi * k / 18
        S.bm_box(bm, (-0.305, 0.09 + 0.037 * math.cos(a), 0.115 + 0.037 * math.sin(a)), (0.026, 0.006, 0.006), 0)
    knob = S.mesh_obj(name + "Molette", bm, [S.flat(name + "MoletteM", "#3B3833", 0.5)])
    knob.parent = root
    return root


PSC = float(A("psc", "1.65"))
YAW = float(A("pyaw", "32"))
pr = printer98()
pr.location = (float(A("px", "-1.50")), 0.25, float(A("pz", "-0.52")))
pr.rotation_euler = (math.radians(float(A("ppitch", "-3"))), math.radians(float(A("proll", "-6"))), math.radians(YAW))
pr.scale = (PSC, PSC, PSC)
bpy.context.view_layer.update()
PM = pr.matrix_world.copy()
SL = PM @ Vector((0.0, 0.075, 0.161))
X = (PM.to_3x3() @ Vector((1, 0, 0))).normalized()
F = (PM.to_3x3() @ Vector((0, -1, 0))).normalized()
Z = Vector((0, 0, 1))

# ------------------------------------------------------------------ le ruban de papier
HB = SL.z + float(A("bh", "0.50"))           # hauteur du centre du bandeau
x0 = SL.x + float(A("bx0", "0.50"))
FL = pr.location.z - 0.03                     # sol (dessous de l'imprimante, qui tressaute)
xe = x0 + 2.60                                # fin du plat de la banniere
ctrl = [SL - Z * 0.04,
        SL + Z * 0.10,
        SL + Z * 0.28 - F * 0.04,
        SL + Z * 0.48 + F * 0.10 + X * 0.10,
        Vector((x0, -0.10, HB + 0.02)),
        Vector((x0 + 0.65, -0.02, HB + 0.07)),
        Vector((x0 + 1.30, 0.03, HB + 0.02)),
        Vector((x0 + 1.95, -0.02, HB + 0.08)),
        Vector((xe, -0.04, HB + 0.03)),
        # le bout s'enroule vers nous, se vrille, retombe et s'empile en accordeon
        Vector((xe + 0.30, -0.22, HB - 0.05)),
        Vector((xe + 0.36, -0.50, HB - 0.32)),
        Vector((xe + 0.30, -0.56, FL + 0.30)),
        Vector((xe + 0.27, -0.60, FL + 0.06)),
        Vector((xe + 0.30, -0.22, FL + 0.045)),
        Vector((xe + 0.26, -0.62, FL + 0.03)),
        Vector((xe + 0.29, -0.26, FL + 0.015))]
vert = Vector((0, -0.12, 1.0))
H_ = Vector((1, 0, 0))
wdirs = [X, X, X, (X * 0.6 + Z + F * 0.3).normalized(), vert, Vector((0, -0.06, 1)), Vector((0, -0.14, 1)),
         Vector((0, -0.05, 1)), Vector((0, -0.12, 1)), Vector((0.15, -0.1, 1)), Vector((0.8, 0.0, 0.6)), Vector((1, 0, 0.1)),
         H_, H_, H_, H_]
rib, LEN, pts, cum = LS.ribbon_mesh("Banniere", ctrl, wdirs, WP)
s_a = min(range(len(pts)), key=lambda k: (pts[k] - ctrl[4]).length)
s_b = min(range(len(pts)), key=lambda k: (pts[k] - ctrl[8]).length)
mask, NX, NY, t0, ntx = LS.mask_image("MasqueBanniere", TITLE, SUB, sub_shift=int(A("subx", "0")))
mid = (cum[s_a] + cum[s_b]) / 2.0 + float(A("tdx", "0.0"))
V0 = mid - (t0 + ntx / 2.0) * D
print("TEXTE", "longueur titre %.2f m, plat %.2f m" % (ntx * D, cum[s_b] - cum[s_a]), "NX", NX, "NY", NY)
mat = LS.paper_material(S, "PapierListing", mask, NX, NY, D, WP, V0, U0, LEN - 0.02, dot_r=float(A("dotr", "0.68")))
rib.data.materials.append(mat)

# bandes perforees arrachees qui volettent pres de l'imprimante
m_strip = LS.paper_material(S, "BandePerforee", mask, NX, NY, D, WP, -100.0, U0, 99.0)
for k, (c, rot, ln) in enumerate((((-1.95, -0.35, 0.02), 0.3, 0.30),)):
    c = Vector(c)
    n_ = 22
    spts = [c + Vector((0.05 * math.cos(t * 9.0 + rot), 0.04 * math.sin(t * 9.0 + rot), (t - 0.5) * ln)) for t in [i / n_ for i in range(n_ + 1)]]
    sw = [Vector((math.cos(t * 4 + rot), math.sin(t * 4 + rot), 0.3)) for t in [i / n_ for i in range(n_ + 1)]]
    so, _, _, _ = LS.ribbon_mesh("BandePerforee%d" % k, spts, sw, WP * 0.065 * 2, step=0.005)
    so.data.materials.append(m_strip)

# ------------------------------------------------------------------ camera
TARGET = Vector((0.1, 0.0, HB - 0.25))
CAMP = Vector((float(A("cx", "-0.6")), float(A("cy", "-9.0")), float(A("cz", "1.1"))))
cam = S.Cam(tuple(CAMP), tuple(TARGET), lens=60.0)
cam.ob.data.clip_start = 1.0

# ------------------------------------------------------------------ lumiere et rendu
L.studio(center=(0.1, 0, HB - 0.3), span=3.8, key=float(A("key", "0.9")), fill=float(A("fill", "1.0")), rim=float(A("rim", "1.0")), top=float(A("top", "1.0")))
L.frame(cam.ob, width=int(A("w", "2800")), margin=0.03)
L.finish(glow=float(A("glow", "0.3")), glow_r=0.006)
