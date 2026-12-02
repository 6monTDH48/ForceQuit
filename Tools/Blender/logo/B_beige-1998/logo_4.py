# FORCE QUIT - direction B « Beige 1998 » - piste de logo 4 « ACCUEIL »
# RITA tient l'accueil. Un comptoir de reception beige porte FORCE QUIT en grandes lettres rouges en relief
# (enseigne d'entreprise, liseré a damier rouge). Dessus, l'ecran cathodique de RITA, coiffe d'un vrai casque de
# standardiste. Un clavier lance frappe le coin de la dalle : le verre s'etoile, RITA panique (yeux ronds, pupilles
# en tete d'epingle, grimace, goutte de sueur), touches, eclats et etincelles volent. Devant elle, sa plaque de
# bureau : RITA. Nom long teste : FORCE QUIT + RITA, sans phrase.
# Lettrage : Inter Display Black (OFL), instance figee du fichier variable Inter livre avec Blender (fonts_ttf.py).
#   render.sh logo/B_beige-1998/logo_4.py <sortie.png> [pct=50 samples=16]
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "B_beige-1998"))
import logo_b as L  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

S, kit, A = L.S, L.kit, L.A
sc = L.setup(width=int(A("w", "2800")), samples=int(A("samples", "64")), amb=float(A("amb", "0.24")))
INTER_B = L.ttf("InterDisplay-Black.ttf")


# ------------------------------------------------------------------ visage de RITA en panique (pre-rendu, cache)
def rita_panique(res=(640, 480), version="p1"):
    """Meme tete que la key art (S._build_rita), casque retire (l'ecran porte le vrai) et expression refaite :
    yeux ecarquilles, pupilles minuscules tournees vers le coup (en haut a droite), sourcils hauts, grimace dents
    serrees, gouttes de sueur. Niveaux de gris sur fond noir : le shader d'ecran les convertit en phosphore."""
    path = os.path.join(L.CACHE, "rita_panique_%dx%d_%s.png" % (res[0], res[1], version))
    if os.path.exists(path) and A("nocache", "0") != "1":
        return bpy.data.images.load(path, check_existing=True)
    s = S._prepass_scene("PreRITAPanique", res, samples=32)
    S._TARGET.append(s.collection)
    try:
        root = S._build_rita(low=False)
        drop = {"Arceau", "Ecouteur", "Perche", "Micro", "Bouche", "Fossette", "Sourcil", "Iris", "Reflet", "Blanc",
                "PaupiereHaut", "PaupiereBas", "Cil"}
        for o in list(root.children):
            if o.name.split(".")[0] in drop:
                bpy.data.objects.remove(o, do_unlink=True)
        ink = kit.mat("RP_Encre", (0.0, 0.0, 0.0), 0.9)
        white = S.emit("RP_Blanc", (1.0, 1.0, 1.0), 1.0)
        teeth = S.emit("RP_Dents", (0.9, 0.9, 0.9), 1.0)
        mouth_in = kit.mat("RP_Gorge", (0.02, 0.02, 0.02), 0.9)

        def fill(name, outline, dy, mat):
            cx = sum(p[0] for p in outline) / len(outline)
            cz = sum(p[1] for p in outline) / len(outline)
            verts = [S._on_face(cx, cz, dy)] + [S._on_face(x, z, dy) for x, z in outline]
            n = len(outline)
            faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
            me = bpy.data.meshes.new(name)
            me.from_pydata(verts, [], faces)
            me.materials.append(mat)
            o = S.link(bpy.data.objects.new(name, me))
            o.parent = root
            return o

        def line(name, pts_xz, dy, bev, radii=None, closed=False):
            S.poly_curve(name, [S._on_face(x, z, dy) for x, z in pts_xz], bev, ink, radii=radii, closed=closed, parent=root)

        look = (float(A("lookx", "0.055")), float(A("lookz", "0.05")))
        for s_ in (-1, 1):
            ex, ez = 0.285 * s_, 0.115
            rx, ru, rl = 0.165, 0.165, 0.15
            N = 48
            ol = []
            for i in range(N):
                t = 2 * math.pi * i / N
                ol.append((ex + rx * math.cos(t), ez + (ru if math.sin(t) > 0 else rl) * math.sin(t)))
            fill("BlancP", ol, 0.008, white)
            up = [(ex + rx * 1.04 * math.cos(math.radians(a)), ez + ru * 1.04 * math.sin(math.radians(a))) for a in range(-8, 189, 6)]
            line("PaupiereP", up, 0.016, 0.024, radii=[0.45 + 0.75 * math.sin(math.pi * k / (len(up) - 1)) for k in range(len(up))])
            lo = [(ex + rx * 1.03 * math.cos(math.radians(a)), ez + rl * 1.03 * math.sin(math.radians(a))) for a in range(205, 336, 6)]
            line("PaupiereBasP", lo, 0.016, 0.011)
            px, pz = ex + look[0], ez + look[1]
            fill("PupilleP", [(px + 0.042 * math.cos(2 * math.pi * i / 24), pz + 0.046 * math.sin(2 * math.pi * i / 24)) for i in range(24)], 0.016, ink)
            # sourcils hauts et inquiets : bout interieur releve
            br = []
            for i in range(25):
                u = i / 24.0
                br.append((s_ * (0.09 + 0.36 * u), 0.385 - 0.075 * u + 0.03 * math.sin(math.pi * u)))
            line("SourcilP", br, 0.018, 0.026, radii=[1.0 - 0.45 * k / 24.0 for k in range(25)])
        # grimace dents serrees : bouche en squircle, dents blanches, joints noirs
        mc, mw, mh = -0.45, 0.19, 0.075
        ol = []
        for i in range(64):
            t = 2 * math.pi * i / 64
            c, s2 = math.cos(t), math.sin(t)
            ol.append((mw * math.copysign(abs(c) ** 0.45, c), mc + mh * math.copysign(abs(s2) ** 0.45, s2) + 0.01 * math.sin(5 * t)))
        fill("BoucheFond", ol, 0.010, mouth_in)
        ti = []
        for i in range(64):
            t = 2 * math.pi * i / 64
            c, s2 = math.cos(t), math.sin(t)
            ti.append((mw * 0.9 * math.copysign(abs(c) ** 0.45, c), mc + mh * 0.78 * math.copysign(abs(s2) ** 0.45, s2) + 0.01 * math.sin(5 * t)))
        fill("Dents", ti, 0.013, teeth)
        line("BoucheContour", ol, 0.018, 0.014, closed=True)
        line("JointDents", [(-mw * 0.92, mc + 0.002), (mw * 0.92, mc - 0.002)], 0.019, 0.007)
        for x in (-0.11, -0.04, 0.035, 0.105):
            line("Dent", [(x, mc - mh * 0.75), (x + 0.004, mc + mh * 0.75)], 0.019, 0.006)
        # gouttes de sueur (cote oppose au coup)
        for k, (gx, gz, gs) in enumerate(((-0.50, 0.30, 0.055), (-0.57, 0.10, 0.038))):
            dr = []
            for i in range(40):
                t = 2 * math.pi * i / 40
                dr.append((gx + gs * 0.62 * math.sin(t) * abs(math.sin(t / 2)) ** 0.9, gz + gs * math.cos(t)))
            fill("Goutte%d" % k, dr, 0.02, white)
            line("GoutteContour%d" % k, dr, 0.024, 0.006, closed=True)
        S._pre_cam(s, (0.0, -9.0, -0.25), (0.0, 0.0, -0.32), lens=80.0)
        S._pre_light(s, "AREA", (-3.5, -5.0, 3.0), (0, 0, 0), 1500.0, 4.0)
        S._pre_light(s, "AREA", (4.0, -4.0, -0.5), (0, 0, 0), 260.0, 4.0)
        S._pre_light(s, "AREA", (0.5, 4.0, 3.5), (0, 0, 0.2), 900.0, 3.0)
        s.render.filepath = path
        bpy.ops.render.render(write_still=True, scene=s.name)
    finally:
        S._TARGET.pop()
    print("PREPASS rita_panique", path)
    return bpy.data.images.load(path, check_existing=True)


# ------------------------------------------------------------------ le comptoir d'accueil
CW, CH, CDP = float(A("cw", "1.74")), 0.40, 0.36      # largeur, hauteur, profondeur
FY = -0.20                                            # plan de la facade
M_FAC = S.plastic("Facade", "#E3D9BF", rough=0.5, yellow=0.3, grime=0.35, scratch=0.15)
M_TOP = S.plastic("Plateau", "beige", rough=0.45, yellow=0.4, grime=0.4, scratch=0.3)
M_PLINTHE = S.flat("Plinthe", "#3A3530", 0.5)
bm = bmesh.new()
L.rrect_bm(bm, (0.0, FY + CDP / 2, CH / 2), CW, CH, 0.035, CDP, seg=6, mat=0)
cnt = S.mesh_obj("Comptoir", bm, [M_FAC])
S.rounded(cnt, 0.006, 2, 40)
bm = bmesh.new()
L.rrect_bm(bm, (0.0, FY + (CDP + 0.03) / 2 - 0.03, CH + 0.0175), CW + 0.07, 0.035, 0.012, CDP + 0.03, seg=4, mat=0)
top = S.mesh_obj("PlateauComptoir", bm, [M_TOP])
S.rounded(top, 0.004, 2, 40)
bm = bmesh.new()
S.bm_box(bm, (0.0, FY + 0.012, 0.022), (CW - 0.05, 0.03, 0.044), 0)
S.mesh_obj("PlintheComptoir", bm, [M_PLINTHE])
# liseré a damier rouge sous le plateau
bm = bmesh.new()
S.bm_box(bm, (0.0, FY - 0.003, CH - 0.025), (CW - 0.02, 0.008, 0.05), 0)          # deux rangees de cases de 2,5 cm
dam = S.mesh_obj("LisereDamier", bm, [S.gingham("DamierComptoir", 0.025, "damier", axes="xz")])

# ------------------------------------------------------------------ FORCE QUIT en lettres rouges en relief
CAP = float(A("cap", "0.165"))
DEPTH, BEV = 0.022, 0.0045
M_RED = S.plastic("LettreRouge", "red", rough=0.32, yellow=0.0, grime=0.25, scratch=0.15, coat=0.6)
M_RED_SIDE = S.plastic("LettreRougeFlanc", "#8E1A26", rough=0.45, yellow=0.0, grime=0.3, scratch=0.0)
w1 = L.word("FORCE", cap=CAP, depth=DEPTH, bevel=BEV, bres=2, font=INTER_B, spacing=float(A("sp", "1.04")), name="Force")
w2 = L.word("QUIT", cap=CAP, depth=DEPTH, bevel=BEV, bres=2, font=INTER_B, spacing=float(A("sp", "1.04")), name="Quit")


def wwidth(wd):
    return wd[-1][2] + max(v.co.x for v in wd[-1][1].data.vertices) - (wd[0][2] + min(v.co.x for v in wd[0][1].data.vertices))


GAP = CAP * float(A("gap", "0.42"))
TW = wwidth(w1) + GAP + wwidth(w2)
X0 = -TW / 2.0 - (w1[0][2] + min(v.co.x for v in w1[0][1].data.vertices))
X2 = X0 + wwidth(w1) + GAP
ZB = float(A("zb", "0.112"))
print("TITRE largeur %.3f m (comptoir %.2f)" % (TW, CW))
for wd, xb in ((w1, X0), (w2, X2)):
    for ch, ob, xc in wd:
        L.face_side(ob, (M_RED, M_RED_SIDE), nz=0.72)
        L.stand(ob, (xb + xc, FY - DEPTH / 2 - BEV - 0.001, ZB), (0.0, 0.0, 0.0))

# ------------------------------------------------------------------ RITA : l'ecran sur le comptoir, casque de standardiste
SW = 0.30
face = rita_panique()
m_scr = S.crt_mat("EcranRITAPanique", face, lines=int(A("lines", "150")), strength=float(A("phos", "2.6")),
                  white_core=float(A("core", "0.2")), vig=0.45, scan_depth=0.4, black=0.012)
MX = float(A("mx", "0.0"))
mon, info = S.crt("RITA", sw=SW, screen=m_scr, body="beige")
mon.location = (MX, FY + 0.15, CH + 0.035 + float(A("mlift", "0.02")))
mon.rotation_euler = (math.radians(float(A("mpitch", "3"))), math.radians(float(A("mroll", "-9"))), math.radians(float(A("myaw", "-16"))))
# casque : arceau, coussinet, ecouteurs, perche et micro (repere du moniteur)
zb_ = info["zc"]
M_DEV = S.flat("CasqueGris", "#2C2A27", 0.42)
M_FOAM = S.flat("Mousse", "#151413", 0.9)
M_STEEL = S.flat("ArceauAcier", "#6E6C67", 0.3, metal=0.8)
YB = 0.075
band = []
for i in range(41):
    a = math.radians(-8 + 196.0 * i / 40)
    band.append((0.205 * math.cos(a), YB, zb_ - 0.01 + 0.158 * math.sin(a)))
S.poly_curve("Arceau", band, 0.0075, M_STEEL, parent=mon)
pad = [p for k, p in enumerate(band) if 13 <= k <= 27]
S.poly_curve("Coussinet", [(x, y, z + 0.006) for x, y, z in pad], 0.014, M_FOAM, parent=mon)
for sx in (-1, 1):
    bm = bmesh.new()
    S.bm_cyl(bm, (sx * 0.196, YB, zb_ - 0.012), 0.052, 0.026, axis="x", verts=40, mat=0)
    S.bm_cyl(bm, (sx * 0.180, YB, zb_ - 0.012), 0.050, 0.010, axis="x", verts=40, mat=1)
    S.bm_cyl(bm, (sx * 0.211, YB, zb_ - 0.012), 0.024, 0.006, axis="x", verts=24, mat=2)
    cup = S.mesh_obj("Ecouteur%d" % sx, bm, [M_DEV, M_FOAM, M_STEEL])
    S.rounded(cup, 0.004, 2, 40)
    cup.parent = mon
boom = [(0.21, YB - 0.005, zb_ - 0.03), (0.218, 0.03, zb_ - 0.06), (0.212, -0.03, zb_ - 0.095), (0.185, -0.068, zb_ - 0.112),
        (0.14, -0.082, zb_ - 0.118)]
S.poly_curve("Perche", boom, 0.0038, M_DEV, parent=mon)
bm = bmesh.new()
S.bm_sphere(bm, (0.128, -0.084, zb_ - 0.119), 0.013, 0, seg=20, rings=12, scale=(1.5, 1.0, 1.0))
S.mesh_obj("Micro", bm, [M_FOAM]).parent = mon
bpy.context.view_layer.update()
MW = mon.matrix_world.copy()
R3 = MW.to_3x3()
U = (R3 @ Vector((1, 0, 0))).normalized()
V = (R3 @ Vector((0, 0, 1))).normalized()
N = (R3 @ Vector((0, -1, 0))).normalized()
C0 = MW @ Vector((0.0, info["front"] - 0.003, info["z"]))
IMP = (float(A("iu", "0.93")), float(A("iv", "0.90")))
P = C0 + U * IMP[0] * info["w"] / 2 + V * IMP[1] * info["h"] / 2
S.glass_fracture(C0, U, V, N, info["w"] / 2 * 0.98, info["h"] / 2 * 0.98, P, nsec=9, seed=int(A("gseed", "4")), throw=float(A("throw", "0.4")),
                 rings=(0.008, 0.02, 0.035, 0.055, 0.08, 0.115, 0.16))

# ------------------------------------------------------------------ plaque de bureau RITA, sonnette d'accueil
PX = MX - 0.05
bm = bmesh.new()
pl_l, pl_d, pl_h = 0.37, 0.065, 0.10
v = [bm.verts.new(p) for p in ((-pl_l / 2, -pl_d / 2, 0), (pl_l / 2, -pl_d / 2, 0), (pl_l / 2, pl_d / 2, 0), (-pl_l / 2, pl_d / 2, 0),
                               (-pl_l / 2, 0.004, pl_h), (pl_l / 2, 0.004, pl_h), (pl_l / 2, pl_d / 2, pl_h * 0.92), (-pl_l / 2, pl_d / 2, pl_h * 0.92))]
for idx in ((0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
    bm.faces.new([v[i] for i in idx])
plq = S.mesh_obj("PlaqueBureau", bm, [S.flat("PlaqueNoire", "#24211E", 0.62, spec=0.3)])
S.rounded(plq, 0.003, 2, 40)
plq.location = (PX, FY + 0.04, CH + 0.035)
plq.rotation_euler = (0.0, 0.0, math.radians(float(A("pyaw", "-6"))))
tilt = math.atan2(pl_d / 2 + 0.004 - 0.0, pl_h)
t = S.text_obj("RITA", 0.064 * L.cap_size(INTER_B), S.flat("LettresCreme", "#F1E8CF", 0.35), font=INTER_B, align="CENTER", alignv="CENTER",
               extrude=0.0012, name="PlaqueTexte", parent=plq, spacing=1.12)
t.location = (0.0, -pl_d / 2 + (pl_d / 2 + 0.004) * 0.5 - 0.0016, pl_h * 0.5)
t.rotation_euler = (math.pi / 2 - tilt, 0.0, 0.0)
# sonnette
BX, BY = float(A("bx", "-0.66")), FY + 0.12
bm = bmesh.new()
S.bm_cyl(bm, (0, 0, 0.007), 0.05, 0.014, axis="z", verts=40, mat=0)
S.bm_sphere(bm, (0, 0, 0.014), 0.043, 1, seg=40, rings=20, scale=(1.0, 1.0, 0.78))
S.bm_cyl(bm, (0, 0, 0.055), 0.005, 0.016, axis="z", verts=16, mat=1)
S.bm_sphere(bm, (0, 0, 0.065), 0.009, 1, seg=16, rings=8, scale=(1.0, 1.0, 0.6))
bell = S.mesh_obj("Sonnette", bm, [S.flat("SonnetteSocle", "#2A2826", 0.4), S.flat("SonnetteChrome", "#D9D7D0", 0.14, metal=1.0)])
bell.location = (BX, BY, CH + 0.035)
for p in bell.data.polygons:
    p.use_smooth = True

# ------------------------------------------------------------------ camera
TARGET = Vector((0.0, 0.0, float(A("tz", "0.47"))))
CAMP = Vector((float(A("cx", "-0.35")), float(A("cy", "-4.6")), float(A("cz", "0.85"))))
cam = S.Cam(tuple(CAMP), tuple(TARGET), lens=60.0)
cam.ob.data.clip_start = 1.0
C = cam.C

# ------------------------------------------------------------------ le clavier lance, la gerbe
d = (U * float(A("kdu", "0.86")) + V * float(A("kdv", "0.36")) + N * float(A("kdn", "0.30"))).normalized()
zh = (C - P).normalized() + U * 0.3
PEN = 0.012
KB = S.keyboard("ClavierLance", missing=("Échap", "F4", "Suppr", "Entrée", "Alt", "E", "R"), legends=True)
KB.matrix_world = S.frame_matrix(P + d * (S.KB_L / 2 - PEN), d, zh) @ Matrix.Rotation(math.radians(float(A("kbroll", "-8"))), 4, "X")
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
c0 = KBW @ Vector((S.KB_L / 2 - 0.08, S.KB_D / 2 + 0.004, 0.015))
cord = [tuple(c0), tuple(c0 + Vector((0.05, 0.03, -0.02))), tuple(c0 + Vector((0.12, 0.0, -0.12))),
        tuple(c0 + Vector((0.10, -0.04, -0.24))), tuple(c0 + Vector((0.15, -0.03, -0.33)))]
S.spiral_cord(cord, coil_r=0.0085, wire_r=0.0024, pitch=0.0068, mat=S.M("cable"), name="CordonClavier", straight_ends=(0.03, 0.03))
kit.cylinder(loc=Vector(cord[-1]) + Vector((0.004, 0, -0.02)), r=0.0075, depth=0.035, rot=(0.15, 0.2, 0),
             material=S.flat("FicheNoire", "#2A2826", 0.5), verts=20, name="FicheDIN")

axis = (N * 0.8 - U * 0.3 + V * 0.5).normalized()
FLY = [("Échap", "r", 1.0, (-0.40, 0.12, 0.20), 2.6, 1), ("F4", "m", 1.0, (-0.12, 0.15, 0.34), 2.5, 2),
       ("Suppr", "m", 1.0, (-0.56, 0.10, 0.02), 2.4, 3), ("Alt", "m", 1.25, (0.22, 0.18, 0.30), 2.4, 4)]
for lab, kind, wu, off, s_, sd in FLY:
    L.keycap_fly(lab, P + U * off[0] + N * off[1] + V * off[2], C, scale=s_, kind=kind, wu=wu, seed=sd)
for k in range(int(A("nshard", "12"))):
    rq = random.Random(60 + k)
    sh = S.phosphor_shard("EclatDalle%d" % k, seed=k + 7, size=rq.uniform(0.010, 0.026), glow=rq.uniform(0.6, 1.5))
    dd = S.in_cone(axis, math.radians(90) / 2, rq)
    dist = 0.05 + 0.32 * rq.random() ** 1.2
    sh.location = P + dd * dist - Vector((0, 0, 0.2 * dist * dist))
    sh.rotation_euler = (rq.uniform(0, 6.3), rq.uniform(0, 6.3), rq.uniform(0, 6.3))
LP = S.loot_protos()
for k_ in list(LP.keys()):
    if k_ != "plastique":
        kit.hide(LP[k_])
r_ = random.Random(21)
pts_, rots_, scl_ = [], [], []
for i in range(14):
    dd = S.in_cone((axis + U * 0.3).normalized(), math.radians(100) / 2, r_)
    dist = 0.05 + 0.4 * r_.random() ** 1.3
    pts_.append(tuple(P + dd * dist - Vector((0, 0, 0.15 * dist * dist))))
    rots_.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
    s2 = r_.uniform(0.9, 1.7)
    scl_.append((s2, s2, s2))
kit.scatter(LP["plastique"], pts_, rots_, scl_, name="EclatsLunette")
S.sparks(P + N * 0.01, axis, n=int(A("nspk", "70")), cone=75.0, reach=float(A("reach", "0.32")), seed=6, gravity=0.3, e=float(A("spk_e", "20")))
kit.sphere(loc=P + N * 0.01, r=0.006, material=S.emit("Eclair", "#FFE9B8", 25.0), segments=16, name="Eclair")
pl = kit.point(P + N * 0.15, energy=float(A("imp_e", "5")), color=S.lin("#FFB347"), radius=0.03)
pl.data.use_custom_distance = True
pl.data.cutoff_distance = 0.8

# ------------------------------------------------------------------ lumiere et rendu
L.studio(center=(0.0, 0, 0.45), span=1.9, key=float(A("key", "0.9")), fill=float(A("fill", "1.0")), rim=float(A("rim", "1.1")), top=float(A("top", "1.0")))
L.area((MX - 0.3, -0.9, 0.55), (MX, 0.0, 0.55), 1.2, float(A("green_e", "1.5")), "#8CFF7A", shadow=False, spec=0.2, name="LueurVerte")
L.frame(cam.ob, width=int(A("w", "2800")), margin=0.03)
L.finish(glow=float(A("glow", "0.4")), glow_r=0.005)
