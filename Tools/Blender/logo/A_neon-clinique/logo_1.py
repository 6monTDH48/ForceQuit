# logo_1 « ENSEIGNE » : l'enseigne d'entreprise du datacenter. Lettres en plexi epais eclairees par la tranche,
# bleu glacier, montees sur entretoises devant une contre-plaque d'acier decoupee a leur forme et cernee d'un
# liseret neon. Le clavier vient de frapper le Q : il est arrache de ses entretoises, bascule vers nous, etoile,
# et crache des etincelles ambrees (l'ambre appartient au joueur). Les lettres voisines ont bouge sous le choc.
# Lettrage : dessin original a chanfreins (glyphs.py, Face SIGNAL), aucune police.
# Rendu : Tools/Blender/render.sh logo/A_neon-clinique/logo_1.py sortie.png [pct=50 samples=16]
#         puis python3 post.py logo sortie.png logo_1.png
import os
import sys
import math

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "A_neon-clinique"))
import logo_a as L  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix, Euler  # noqa: E402

S, G = L.S, L.G
A, F, U = L.A, L.F, L.U

sc = L.setup(res=(2400, 1100), samples=int(A("samples", "64")), exposure=F("exp", "0.0"))
cam = S.Cam((F("camx", "-1.5"), -8.5, F("camz", "-0.95")), (0.0, 0.0, F("tz", "0.05")), lens=F("lens", "74"))
R = L.root("Enseigne")

DEPTH = F("depth", "1.5")      # epaisseur du plexi
GAP = F("gap", "0.85")         # jour entre la lettre et la plaque
PD = F("pd", "0.95")           # debord de la contre-plaque autour des lettres
PT = F("pt", "0.9")            # epaisseur de la contre-plaque
RIM = F("rim", "0.26")         # largeur du liseret neon

# ------------------------------------------------------------------ materiaux
m_face = L.m_emit_grad("A_PlexiFace", (0.02, 0.22, 1.0), (0.10, 0.52, 1.0), F("face_lo", "1.35"), F("face_hi", "0.8"), axis=1,
                       base=(0.01, 0.03, 0.06), rough=0.14, coat=F("coat", "0.45"), power=0.7)
m_back = S.emis("A_PlexiDos", (0.2, 0.66, 1.0), 2.0)
m_side = S.emis("A_PlexiTranche", (0.08, 0.5, 1.0), F("side_e", "3.5"))
m_rim = S.emis("A_PlexiArete", (0.55, 0.9, 1.0), F("edge_e", "8"))


def m_plate(name):
    """Acier peint sombre, satine, bruit en coordonnees monde (les copies decalees de la plaque se raccordent)."""
    m = S.newmat(name)
    g = S.G(m)
    b = g.principled()
    p = g.pos()
    px, py, pz = g.sep(p)
    n = g.noise(g.comb(g.m("MULTIPLY", px, 3.0), g.m("MULTIPLY", py, 60.0), g.m("MULTIPLY", pz, 60.0)), 4.0, 6.0, 0.6)
    g.put(b.inputs["Base Color"], g.mixc(g.mr(n, 0.3, 0.7), (0.034, 0.040, 0.054), (0.05, 0.058, 0.074)))
    b.inputs["Metallic"].default_value = 0.45
    g.put(b.inputs["Roughness"], g.mr(n, 0.2, 0.8, 0.22, 0.36))
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


m_pl = m_plate("A_ContrePlaque")
m_neon = S.emis("A_LiseretNeon", (0.12, 0.6, 1.0), F("neon_e", "3.5"))
m_chrome = S.m_chrome()

# ------------------------------------------------------------------ lettres, contre-plaque, liseret
objs, lay, C0 = L.letters(L.SIGNAL, "FORCE QUIT", DEPTH, [m_face, m_back, m_side, m_rim], bev=F("bev", "0.32"), parent=R)
zl = (GAP + DEPTH / 2) * U
for o in objs:
    o.location.z = zl

sil = L.silhouette("Silhouette", lay, C0, PT, m_pl)
sil.parent = R
sil.location.z = -PT / 2 * U
L.dilate(sil, PD, n=24, name="ContrePlaque", parent=R)
sil2 = L.silhouette("SilhouetteNeon", lay, C0, PT * 0.5, m_neon)
sil2.parent = R
sil2.location.z = -PT * 0.8 * U
L.dilate(sil2, PD + RIM, n=32, name="LiseretNeon", parent=R)

# lueur de halo derriere chaque lettre (la plaque s'eclaire autour d'elle)
for o in objs:
    gx, gy = o["glyph_center"]
    lt = kit.point((0, 0, 0), energy=F("halo_e", "2.2"), color=(0.3, 0.72, 1.0), radius=0.06)
    lt.parent = R
    lt.location = (gx * U, gy * U, GAP * 0.35 * U)
    lt.data.use_shadow = False

# ------------------------------------------------------------------ le Q arrache
qi = next(i for i, (ch, _, _, _) in enumerate(lay) if ch == "Q")
Q = objs[qi]
qch, qparts, qx, qW = lay[qi]
gcx, gcy = Q["glyph_center"][0] + C0[0], Q["glyph_center"][1] + C0[1]
P = (qx + F("px", "1.25"), F("py", "8.85"))
Pl = ((P[0] - gcx) * U, (P[1] - gcy) * U)
m_qface = L.m_emit_grad("A_PlexiFaceQ", (0.02, 0.22, 1.0), (0.10, 0.52, 1.0), F("face_lo", "0.95"), F("face_hi", "0.55"), axis=1,
                        base=(0.01, 0.03, 0.06), rough=0.14, coat=F("coat", "0.45"), power=0.7,
                        impact=(Pl[0], Pl[1], F("hot_r", "2.6") * U, (1.0, 0.42, 0.08), F("hot_e", "2.5")))
Q.data.materials[0] = m_qface
lines = G.cracks(qparts, P, rays=int(A("rays", "10")), seed=int(A("cseed", "5")), rmax=16.0, step=0.4, wob=0.2)
lines = [[(x - gcx, y - gcy, d) for (x, y, d) in pl] for pl in lines]
L.crack_objects(lines, (DEPTH / 2 + 0.02) * U, [S.emis("A_FissureChaude", (1.0, 0.42, 0.08), F("crack_hot", "14")),
                                                  S.emis("A_FissureFroide", (0.75, 0.93, 1.0), F("crack_e", "6"))],
                near=F("near", "2.2"), width=F("cw", "0.09"), parent=Q)
Q.location = Q.location + Vector((F("qdx", "0.6") * U, F("qdy", "0.8") * U, F("qdz", "2.2") * U))
Q.rotation_euler = Euler((math.radians(F("qrx", "-9")), math.radians(F("qry", "-22")), math.radians(F("qrz", "-18"))), "XYZ")
# entretoises restees sur la plaque a la place du Q
for dx in (-1.6, 1.6):
    s_ = L.standoff((0, 0, 0), 0.012, GAP * U * 1.1, m_chrome, parent=R, name="EntretoiseNue")
    s_.location = ((gcx - C0[0] + dx) * U, (gcy - C0[1] + 1.4) * U, GAP * U * 0.55)

# les voisines ont bouge sous le choc
if A("ripple", "1") == "1":
    for i, (rz, dz) in {qi - 2: (1.2, 0.1), qi - 1: (2.6, 0.35), qi + 1: (-3.2, 0.4), qi + 2: (1.6, 0.15)}.items():
        if 0 <= i < len(objs):
            objs[i].rotation_euler = (0, 0, math.radians(rz))
            objs[i].location.z += dz * U

bpy.context.view_layer.update()
PW = Q.matrix_world @ Vector((Pl[0], Pl[1], (DEPTH / 2) * U))
print("IMPACT", tuple(round(c, 3) for c in PW), cam.scr(PW))

# ------------------------------------------------------------------ etincelles et eclats
axis = Vector((F("ax", "-0.45"), -0.6, F("az", "0.85"))).normalized()
S.emis("A_EtincelleCoeur", (1.0, 0.62, 0.26), F("sp_hot", "18"))
S.emis("A_Etincelle", (1.0, 0.33, 0.03), F("sp_warm", "9"))
S.sparks(PW, axis, Vector((0, -1, 0)), n=int(A("nsp", "120")), cone=F("cone", "70"), reach=F("reach", "0.72"), seed=11,
         thick=F("sthick", "1.7"), length=F("slen", "2.2"), hot=F("sp_hot", "26"), warm=F("sp_warm", "12"), ntrails=14, grav=0.12)
m_shard = S.newmat("A_EclatPlexi")
gs = S.G(m_shard)
bs = gs.principled()
bs.inputs["Base Color"].default_value = (0.05, 0.1, 0.14, 1)
bs.inputs["Roughness"].default_value = 0.05
bs.inputs["Coat Weight"].default_value = 1.0
bs.inputs["Emission Color"].default_value = (0.35, 0.8, 1.0, 1)
bs.inputs["Emission Strength"].default_value = 2.0
shards = [S.shard_proto("EclatProto%d" % k, s=4.2, seed=k, mat=m_shard) for k in range(4)]
for k, sh in enumerate(shards):
    pts, rots, scl = S.burst_points(PW, axis, Vector((0, -1, 0)), int(A("nshard", "7")), seed=40 + k, cone=95.0, frac=0.7,
                                    dmin=0.06, dmax=F("sh_reach", "0.75"), scale=(0.5, 1.5), grav=0.1)
    kit.scatter(sh, pts, rots, scl, name="Eclats%d" % k)

# ------------------------------------------------------------------ lumieres
key = S.area_rect((-1.2, -5.5, 2.6), (0.0, 0.0, 0.0), 3.5, 1.2, F("key_e", "120"), (0.75, 0.86, 1.0), name="Cle")
for s_ in (-1, 1):
    S.area_rect((s_ * 3.4, 1.2, 1.4), (s_ * 0.8, 0.0, 0.0), 1.2, 1.2, F("rim_e", "260"), (0.32, 0.7, 1.0), name="ContreJour")
S.area_rect((0.3, -4.5, -2.2), (0.0, 0.0, 0.0), 3.0, 1.0, F("fill_e", "50"), (0.4, 0.62, 0.95), name="Debouche")
# balayage : longue reglette fine placee dans la direction miroir de la camera, vue seulement en reflet sur le vernis
sw = S.area_rect((F("swx", "0.9"), -5.9, F("swz", "0.62")), (0.0, 0.0, 0.0), 0.06, 7.0, F("sweep_e", "90"), (0.8, 0.92, 1.0), name="Balayage")
sw.rotation_euler.rotate_axis("Z", math.radians(F("sw_rot", "35")))
sw.data.diffuse_factor = 0.0
sw.data.volume_factor = 0.0
amb = kit.point(PW + Vector((-0.05, -0.18, 0.06)), energy=F("amb_e", "22"), color=(1.0, 0.5, 0.12), radius=0.04)
S.limit(amb, 1.2)

print("SCREEN left", cam.scr(Vector((-1.6, 0, 0))), "right", cam.scr(Vector((1.6, 0, 0))))
OUT = kit.out_path()
if A("dry", "0") != "1":
    L.render_logo(OUT)
