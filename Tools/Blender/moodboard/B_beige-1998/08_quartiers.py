# FORCE QUIT - direction B « Beige 1998 » - 08 : les cinq quartiers du cerveau de RITA
# Cinq bandes verticales (384 x 1080) : cinq bureaux de 1998 eclaires au neon, chacun envahi par la couleur de son quartier.
#   VISION « la Galerie »              : mur d'ecrans cathodiques ou RITA ouvre un oeil vert ; baie de cartes 3D qui eclate
#   MÉMOIRE « la Bandothèque »         : etageres de cartouches, bras robot sur rail, ruban de bande arrache, terminaux ambre
#   REFROIDISSEMENT « la Chambre froide » : fontaines a eau geantes branchees sur des tuyaux givres ; un raccord eclate en glace
#   ÉNERGIE « la Centrale »            : boule plasma geante sur socle beige, onduleurs a isolateurs, arcs violets
#   VOIX « le Standard »               : standard a fiches beige, voyants rouges, poignee de fiches arrachees, combine qui pend
# Meme hauteur d'oeil et meme sol dans les cinq bandes pour qu'elles se lisent comme un seul panorama.
# Calque d'interface : etiquette de titre par quartier (couleur du quartier), separateurs en plastique beige.
import os
import sys
import math
import random
import shutil
import subprocess
sys.path.insert(0, os.path.join(os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"), "moodboard", "B_beige-1998"))
import style as S
import kit
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

A = S.A
sc = S.setup(samples=int(A("samples", "64")))
S.world_office("#B4AD9B", float(A("amb", "0.32")))
sc.eevee.volumetric_end = 40.0
BW, BH = 384, 1080
SP = 60.0
CAMS = []
EYE_Z = float(A("eye_z", "1.05"))


def V(O, x, y, z):
    return (O.x + x, O.y + y, O.z + z)


def area(loc, target, size, energy, color, rect=None, vol=1.0, shadow=True):
    L = kit.area(loc, target, size=size, energy=energy, color=S.lin(color))
    if rect:
        L.data.shape = "RECTANGLE"
        L.data.size, L.data.size_y = rect
    L.data.volume_factor = vol
    L.data.use_shadow = shadow
    return L


def point(loc, energy, color, radius=0.05, shadow=False):
    p = kit.point(loc, energy=energy, color=S.lin(color), radius=radius)
    p.data.use_shadow = shadow
    return p


def place(o, loc, rot=(0, 0, 0), s=1.0):
    o.matrix_world = Matrix.Translation(loc) @ (Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
                                                @ Matrix.Rotation(math.radians(rot[0]), 4, "X")) @ Matrix.Scale(s, 4)
    return o


def burst_pts(c, n, seed, axis=(0, -1, 0.3), spread=1.0, reach=(0.1, 0.9), gravity=0.15):
    rr = random.Random(seed)
    ax = Vector(axis).normalized()
    out = []
    for i in range(n):
        d = (ax + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.6, 1))) * spread).normalized()
        t = rr.uniform(*reach)
        p = Vector(c) + d * t - Vector((0, 0, gravity * t * t))
        out.append((p, d))
    return out


_TRO = []


def room(O, name, floor="carpet", ceil_z=3.0, half_w=2.2, y0=-3.0, y1=8.0, wall="#CFC6AE", lamps=(), lamp_e=60.0, lamp_col="neon", back=True):
    """Bureau de 1998 : moquette ou faux plancher, faux plafond a dalles et plafonniers a grille, murs beiges."""
    bm = bmesh.new()
    S.bm_box(bm, V(O, 0, (y0 + y1) / 2, -0.01), (2 * half_w + 0.4, y1 - y0, 0.02), 0)
    S.mesh_obj(name + "Sol", bm, [S.M("carpet") if floor == "carpet" else S.raised_floor(name + "Plancher", r=0.0075)])
    bm = bmesh.new()
    S.bm_box(bm, V(O, 0, (y0 + y1) / 2, ceil_z + 0.01), (2 * half_w + 0.4, y1 - y0, 0.02), 0)
    cl = S.mesh_obj(name + "Plafond", bm, [S.M("ceiling")])
    cl.visible_shadow = False
    mw = S.plastic(name + "Mur", wall, rough=0.8, yellow=0.3, grime=0.3, scratch=0.0, grain=1.5)
    bm = bmesh.new()
    for sx in (-1, 1):
        S.bm_box(bm, V(O, sx * (half_w + 0.05), (y0 + y1) / 2, ceil_z / 2), (0.1, y1 - y0, ceil_z), 0)
    if back:
        S.bm_box(bm, V(O, 0, y1 + 0.05, ceil_z / 2), (2 * half_w + 0.2, 0.1, ceil_z), 0)
    S.bm_box(bm, V(O, 0, (y0 + y1) / 2, 0.06), (2 * half_w + 0.02, y1 - y0, 0.12), 1)
    S.mesh_obj(name + "Murs", bm, [mw, S.M("beige_dark")])
    if not _TRO:
        _TRO.append(S.troffer(L=1.2, Wd=0.6, name="PlafonnierProto"))
    pts = [V(O, x, y, ceil_z - 0.005) for (x, y) in lamps]
    if pts:
        kit.scatter(_TRO[0], pts, None, None, name=name + "Plafonniers")
    for (x, y) in lamps:
        L = area(V(O, x, y, ceil_z - 0.09), V(O, x, y, 0.0), 0.6, lamp_e, lamp_col, rect=(0.55, 1.15), vol=0.3)
    return mw


def label_plate(O, text, loc, w, h, col, ink="ink", tsize=0.07, rot=(0, 0, 0)):
    return S.sign_board(text + "Plaque", w, h, [text], tsize, loc=V(O, *loc), rot=rot, board=col, ink=ink, thick=0.012)


# =================================================================== 1. VISION : la Galerie
def eye_image(name, w=128, h=96, look=(0.0, 0.0), lid=0.0):
    """Oeil de RITA en niveaux de gris (amande, iris cercle, pupille, reflet) pour un ecran a gros pixels."""
    img = bpy.data.images.new(name, w, h, alpha=False)
    ys, xs = np.mgrid[0:h, 0:w]
    u = ((xs + 0.5) / w * 2 - 1) * (w / h)
    v = (ys + 0.5) / h * 2 - 1
    b = 1.18
    a = 0.66 * (1.0 - lid)
    env = a * np.clip(1 - (u / b) ** 2, 0, 1)
    almond = np.abs(v) < env
    lidline = (np.abs(np.abs(v) - env) < 0.07) & (np.abs(u) < b * 0.98)
    ix, iy = look
    r = np.sqrt((u - ix) ** 2 + (v - iy) ** 2)
    lum = np.zeros((h, w))
    lum[almond] = 0.55
    lum[(r < 0.44) & almond] = 0.32
    lum[(r > 0.36) & (r < 0.44) & almond] = 1.0
    lum[(r < 0.19) & almond] = 0.0
    lum[(np.sqrt((u - ix + 0.14) ** 2 + (v - iy - 0.14) ** 2) < 0.08) & almond] = 1.0
    lum[lidline] = 1.0
    for sx in (-1, 1):
        lash = (np.abs(u - sx * 0.55) < 0.05) & (v > env + 0.02) & (v < env + 0.2) & (np.abs(u) < 0.9)
        lum[lash] = 0.9
    rgba = np.stack([lum, lum, lum, np.ones_like(lum)], axis=-1).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def vision(O):
    room(O, "Vision", "carpet", ceil_z=3.7, y1=4.4, lamps=((0.0, -0.6), (0.0, 1.6), (0.0, 3.4)), lamp_e=float(A("v_lamp", "55")))
    # --- le mur d'ecrans : RITA regarde par tous ses yeux
    eyes = [S.crt_mat("OeilV%d" % k, eye_image("OeilImg%d" % k, look=lk, lid=ld), cells=(20, 15), levels=3, gap=0.07, lines=110,
                      strength=float(A("eye_e", "2.6")), hexc="vision", white_core=0.25)
            for k, (lk, ld) in enumerate((((0.0, 0.0), 0.0), ((-0.3, -0.05), 0.08), ((0.28, 0.02), 0.0), ((0.0, -0.1), 0.45)))]
    rr = random.Random(5)
    YW = 4.0
    Z0W = float(A("v_wall_z", "1.45"))
    bm = bmesh.new()
    for r in range(5):
        S.bm_box(bm, V(O, 0, YW + 0.05, Z0W - 0.02 + r * 0.52), (2.6, 0.62, 0.04), 0)
    for c in range(5):
        S.bm_box(bm, V(O, -1.28 + c * 0.64, YW + 0.05, Z0W + 1.04), (0.04, 0.62, 2.08), 0)
    sh_ = S.mesh_obj("EtagereEcrans", bm, [S.M("beige_shade")])
    S.rounded(sh_, 0.01, 2, 40)
    for r in range(4):
        for c in range(4):
            root, info = S.crt("EcranOeil%d_%d" % (r, c), sw=0.4, screen=eyes[rr.choice((0, 0, 1, 2, 3))], body=rr.choice(("beige", "beige", "beige_old")))
            root.location = V(O, -0.96 + c * 0.64 + rr.uniform(-0.03, 0.03), YW + 0.05, Z0W + r * 0.52)
            root.rotation_euler = (0, 0, math.radians(rr.uniform(-6, 6)))
    area(V(O, 0.0, YW - 0.9, 2.4), V(O, 0.0, 0.0, 1.4), 2.0, float(A("v_wall", "45")), "#8CFF7A", vol=0.4, shadow=False)
    # --- la baie de cartes 3D : cadre beige, vitre, cartes debout a ventilateur vert
    g3 = S.gpu98("CarteV")
    bpy.context.view_layer.update()
    card = S.join(S.flatten(g3), "CarteVision")
    bm = bmesh.new()
    S.bm_torus(bm, (0.01, 0.005, 0.0405), 0.0236, 0.0018, 32, 6, 0)
    S.bm_box(bm, (0.0, 0.049, 0.0022), (0.15, 0.002, 0.0016), 0)
    ring = S.mesh_obj("AnneauVert", bm, [S.emit("VertVentilo", "vision", float(A("fan_e", "10")))])
    card = S.join([card, ring], "CarteVision")
    card.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    card.data.transform(Matrix.Scale(3.0, 4))
    S.hide(card)
    led = S.emit("LedVision", "vision", 6.0)

    def gpu_baie(name, loc, yaw, n_cards=5, missing=()):
        root = S.empty(name, loc, rot=(0, 0, math.radians(yaw)))
        W, D, H = 0.72, 0.6, 1.78
        bm = bmesh.new()
        for sx in (-1, 1):
            for sy in (-1, 1):
                S.bm_box(bm, (sx * (W / 2 - 0.035), sy * (D / 2 - 0.035), H / 2), (0.07, 0.07, H), 0)
            S.bm_box(bm, (sx * (W / 2 - 0.01), 0, H / 2), (0.02, D - 0.06, H - 0.1), 0)
        S.bm_box(bm, (0, 0, 0.06), (W, D, 0.12), 0)
        S.bm_box(bm, (0, 0, H - 0.05), (W, D, 0.1), 0)
        S.bm_box(bm, (0, D / 2 - 0.02, H / 2), (W - 0.06, 0.02, H - 0.1), 1)
        S.bm_box(bm, (0, -D / 2 - 0.004, H - 0.05), (W - 0.12, 0.008, 0.06), 2)
        for sx in (-1, 1):
            S.bm_box(bm, (sx * (W / 2 - 0.075), -D / 2 + 0.035, H / 2), (0.012, 0.012, H - 0.3), 3)
        body = S.mesh_obj(name + "Cadre", bm, [S.M("beige"), S.M("inner"), S.M("damier"), led])
        S.rounded(body, 0.014, 2, 40)
        body.parent = root
        for k in range(n_cards):
            if k in missing:
                continue
            c = S.copy_obj(card, name=name + "Carte%d" % k)
            c.parent = root
            c.location = (0.0, -0.02, 0.25 + k * 0.29)
        return root

    gpu_baie("BaieV1", V(O, 0.0, 1.5, 0), 0, missing=(2, 3))
    for k, x in enumerate((-0.82, 0.82)):
        gpu_baie("BaieV%d" % (k + 2), V(O, x, 1.5, 0), 0, missing=((4,) if k else ()))
    # la vitre de la baie centrale vole en eclats, les cartes sortent en tournoyant
    S.glass_fracture(Vector(V(O, 0.0, 1.2, 0.92)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), 0.3, 0.76, Vector(V(O, 0.05, 1.2, 1.05)),
                     seed=3, throw=float(A("v_throw", "1.6")), name="VitreVision")
    for i, (p, r) in enumerate((((0.05, 0.8, 1.22), (-25, 18, 10)), ((-0.2, 0.35, 1.5), (-70, -30, 25)), ((0.22, 0.05, 0.98), (-140, 25, -35)))):
        c = S.copy_obj(card, name="CarteVole%d" % i)
        place(c, Vector(V(O, *p)), r)
    IMP = Vector(V(O, 0.05, 0.9, 1.08))
    for i, (p, d) in enumerate(burst_pts(IMP, 36, 4, axis=(0.0, -1.0, 0.35), spread=0.75, reach=(0.15, 1.5), gravity=0.2)):
        sh = S.phosphor_shard("VerreVert%d" % i, seed=i + 30, size=random.Random(i).uniform(0.02, 0.06), glow=float(A("shard_e", "3.0")))
        sh.matrix_world = Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    S.sparks(tuple(IMP + Vector((0, -0.1, 0.0))), (0.0, -1.0, 0.5), n=70, cone=100, reach=0.7, seed=9, name="EtincellesV", hot="#F2FFE8", warm="#8CFF6B", e=18.0)
    dust = kit.sphere(r=0.004, material=S.emit("PoussiereVerte", "#9CFF8A", 14.0), segments=6, name="PoussiereVProto")
    rr = random.Random(3)
    pts = [tuple(IMP + Vector((rr.uniform(-0.7, 0.7), rr.uniform(-1.4, 0.3), rr.uniform(-1.3, 0.9)))) for _ in range(160)]
    kit.scatter(dust, pts, None, [(s, s, s) for s in [rr.uniform(0.4, 1.6) for _ in pts]], name="PoussiereV")
    for i in range(16):
        sh = S.phosphor_shard("VerreSol%d" % i, seed=i + 80, size=rr.uniform(0.02, 0.05), glow=1.2)
        place(sh, Vector(V(O, rr.uniform(-0.6, 0.6), rr.uniform(-0.9, 0.9), 0.005)), (rr.uniform(-8, 8), rr.uniform(-8, 8), rr.uniform(0, 360)))
    # lumiere : neons blancs + coeur vert dans la baie + lueur du mur d'yeux
    point(V(O, 0.0, 1.45, 1.0), float(A("v_in", "16")), "#7CFF6B", 0.3)
    point(tuple(IMP + Vector((0, -0.35, 0))), float(A("v_imp", "20")), "#8CFF7A", 0.2)
    area(V(O, 0.9, -2.0, 1.7), V(O, 0.0, 1.0, 1.2), 1.0, float(A("v_fill", "35")), "#FFE7C4", vol=0.0)
    S.haze(float(A("v_haze", "0.018")), color="#E4E8DC", center=V(O, 0.0, 1.0, 1.8), size=(4.4, 7.0, 3.6), anis=0.4)
    return S.Cam(V(O, 0.05, float(A("v_cy", "-1.45")), float(A("v_cz", "1.55"))), V(O, 0.0, 1.5, float(A("v_tz", "1.74"))), lens=float(A("v_lens", "26")))


# =================================================================== 2. MÉMOIRE : la Bandothèque
def memoire(O):
    room(O, "Memoire", "carpet", ceil_z=3.2, half_w=1.3, y1=9.5, lamps=((0.0, 0.4), (0.0, 2.8), (0.0, 5.2), (0.0, 7.6)),
         lamp_e=float(A("m_lamp", "40")), lamp_col="#FFF2D6", back=True)
    protos = [S.tape_proto("CartoucheNoire", "#2E2C2A", tag="#FFB000"), S.tape_proto("CartoucheBeige", "#CFC3A2", tag="#D7263D"),
              S.tape_proto("CartoucheGrise", "#5A5650", tag="#2F5FB3")]
    rr = random.Random(7)
    sets = [([], [], []) for _ in protos]
    for side in (-1, 1):
        xf = side * 0.8
        for col in range(42):
            y = -0.6 + col * 0.215
            for row in range(44):
                z = 0.13 + row * 0.052 + (row // 8) * 0.022
                u = rr.random()
                if u < 0.06:
                    continue
                pull = rr.uniform(0.04, 0.12) if u > 0.95 else rr.uniform(0.0, 0.006)
                i = rr.choices((0, 1, 2), (0.45, 0.4, 0.15))[0]
                sets[i][0].append((O.x + xf - side * pull, O.y + y, z))
                sets[i][1].append((0, 0, math.pi / 2 if side < 0 else -math.pi / 2))
                sets[i][2].append((1, 1, 1))
    for i, p_ in enumerate(protos):
        kit.scatter(p_, sets[i][0], sets[i][1], sets[i][2], name="Cartouches%d" % i)
    bm = bmesh.new()
    for side in (-1, 1):
        xf = side * 0.69
        for k in range(10):
            S.bm_box(bm, V(O, xf, -0.7 + k * 1.0, 1.4), (0.045, 0.045, 2.8), 0)
        for r in range(6):
            z = 0.13 + (r * 8) * 0.052 + r * 0.022 - 0.034
            S.bm_box(bm, V(O, xf + side * 0.11, 4.0, z), (0.25, 10.0, 0.014), 0)
            S.bm_box(bm, V(O, xf, 4.0, z + 0.004), (0.028, 10.0, 0.034), 1)
            S.bm_box(bm, V(O, xf - side * 0.008, 4.0, z + 0.004), (0.004, 10.0, 0.022), 2)
    S.mesh_obj("Etageres", bm, [S.M("beige_shade"), S.M("beige"), S.M("damier")])
    # terminaux ambre au bout de l'allee
    amber = S.rita_screen("terminal", name="TermAmbre", lines=110, strength=float(A("m_term", "3.2")), hexc="memoire", white_core=0.2)
    for k, (x, yy, rz) in enumerate(((-0.35, 8.9, 8), (0.35, 8.9, -8))):
        root, info = S.crt("TerminalAmbre%d" % k, sw=0.42, screen=amber)
        root.location = V(O, x, yy, 0.82)
        root.rotation_euler = (0, 0, math.radians(rz))
    bm = bmesh.new()
    S.bm_box(bm, V(O, 0.0, 9.0, 0.4), (1.3, 0.7, 0.8), 0)
    dk = S.mesh_obj("BureauTerminaux", bm, [S.M("beige_shade")])
    S.rounded(dk, 0.02, 2, 40)
    # bras robot sur rail : beige, gyrophare ambre
    RY = float(A("m_arm_y", "1.6"))
    bm = bmesh.new()
    S.bm_box(bm, V(O, 0.0, 4.0, 3.08), (0.16, 11.0, 0.1), 0)
    S.bm_box(bm, V(O, 0.0, RY, 2.94), (0.34, 0.4, 0.18), 1)
    S.bm_cyl(bm, V(O, 0.0, RY - 0.1, 2.83), 0.045, 0.06, axis="z", verts=20, mat=2)
    S.mesh_obj("RailRobot", bm, [S.M("beige_shade"), S.M("beige"), S.emit("GyroAmbre", "#FFB000", 30.0)])
    sh_ = Vector(V(O, 0.05, RY, 2.84))
    el = Vector(V(O, 0.34, RY - 0.16, 2.5))
    wr = Vector(V(O, 0.54, RY - 0.14, 2.2))
    for a, b, r in ((sh_, el, 0.042), (el, wr, 0.036)):
        S.tube(a, b, r, r * 0.85, S.M("beige"), "BrasM")
    for p, r in ((sh_, 0.058), (el, 0.052), (wr, 0.044)):
        kit.sphere(loc=tuple(p), r=r, material=S.M("beige_shade"), segments=20, name="RotuleM")
    held = S.copy_obj(protos[1], name="CartoucheTenue")
    place(held, wr + Vector((0.12, 0.0, -0.07)), (0, -18, -90))
    for sgn in (-1, 1):
        S.tube(wr + Vector((0.02, sgn * 0.03, 0)), wr + Vector((0.14, sgn * 0.065, -0.02)), 0.013, 0.011, S.M("metal"), "DoigtM")
    # cartouches arrachees qui volent, ruban de bande tire a travers l'allee
    for k, (p, r) in enumerate((((-0.2, 0.5, 1.95), (30, 10, 60)), ((0.15, -0.2, 1.55), (-40, 25, 120)), ((-0.22, -0.35, 1.05), (70, -15, 20)))):
        c = S.copy_obj(protos[k % 3], name="CartoucheVole%d" % k)
        place(c, Vector(V(O, *p)), r)
    path = [(-0.62, 1.95, 1.47), (-0.4, 1.4, 1.75), (-0.1, 0.8, 1.95), (0.2, 0.35, 1.8), (0.33, -0.05, 1.45), (0.2, -0.3, 1.05),
            (-0.1, -0.35, 0.9), (-0.3, -0.25, 1.15), (-0.3, -0.4, 1.5), (-0.1, -0.6, 1.75), (0.15, -0.85, 1.7), (0.3, -1.0, 1.4)]
    pts = S.catmull([Vector(V(O, *p)) for p in path], 10)
    tilt = [0.6 * math.sin(i * 0.11) + i * 0.03 for i in range(len(pts))]
    rib = S.ribbon("RubanBande", [tuple(p) for p in pts], width=0.04, mat=S.flat("BandeMagnetique", "#5C3820", 0.2, coat=0.8, spec=0.9), tilt=tilt)
    rib.data.materials[0].use_backface_culling = False
    path2 = [(0.62, 3.2, 1.0), (0.4, 2.6, 1.4), (0.1, 2.1, 1.25), (-0.15, 1.7, 0.85), (-0.05, 1.2, 0.5), (0.25, 0.9, 0.25), (0.4, 0.5, 0.02)]
    pts2 = S.catmull([Vector(V(O, *p)) for p in path2], 10)
    rib2 = S.ribbon("RubanBande2", [tuple(p) for p in pts2], width=0.032, mat=rib.data.materials[0], tilt=[0.8 * math.sin(i * 0.15) for i in range(len(pts2))])
    dust = kit.sphere(r=0.003, material=S.emit("PoussiereAmbre", "#FFC560", 12.0), segments=6, name="PoussiereMProto")
    pts = [V(O, rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 8.0), rr.uniform(0.2, 2.9)) for _ in range(380)]
    kit.scatter(dust, pts, None, [(s, s, s) for s in [rr.uniform(0.5, 1.8) for _ in pts]], name="PoussiereM")
    # lumiere : contre-jour ambre au fond, gyrophare
    area(V(O, 0.0, 8.4, 2.4), V(O, 0.0, 0.0, 1.3), 1.4, float(A("m_back", "420")), "#FFA51A", vol=1.0)
    point(V(O, 0.0, RY - 0.25, 2.75), float(A("m_gyro", "18")), "#FFB000", 0.05)
    area(V(O, 0.4, -1.8, 1.8), V(O, 0.0, 1.0, 1.4), 1.0, float(A("m_fill", "22")), "#FFE7C4", vol=0.0)
    S.haze(float(A("m_haze", "0.035")), color="#F0D8B0", center=V(O, 0.0, 4.0, 1.6), size=(2.6, 11.0, 3.2), anis=0.5)
    return S.Cam(V(O, 0.05, -1.6, float(A("m_cz", "1.4"))), V(O, -0.03, 4.0, float(A("m_tz", "1.62"))), lens=float(A("m_lens", "19")))


# =================================================================== 3. REFROIDISSEMENT : la Chambre froide
def froid(O):
    room(O, "Froid", "raised", ceil_z=3.5, half_w=1.6, y1=3.6, lamps=((0.0, -0.4), (0.0, 1.8)), lamp_e=float(A("f_lamp", "28")),
         lamp_col="#E2F2FF", wall="#B9C6CC")
    fm = S.frost("Givre", pipe="#6F8CA8", ice="#E6F5FF", cover=float(A("f_cover", "0.8")), glint=1.2)
    ice = S.flat("Glace", "#D6F0FF", 0.08, spec=0.7, coat=0.5, emission="#A8E2FF", strength=float(A("f_ice_e", "0.9")))
    # trois fontaines a eau geantes au fond : les reservoirs du refroidissement
    YC = 2.7
    for k, x in enumerate((-0.74, 0.0, 0.74)):
        wc = S.water_cooler("FontaineG%d" % k, bottle="#3FB4FF", strength=float(A("f_bottle", "3.2")))
        wc.location = V(O, x, YC, 0.0)
        wc.scale = (2.05, 2.05, 2.05)
        point(V(O, x, YC, 2.55), float(A("f_bot", "14")), "#8FD8FF", 0.25)
        kit.cylinder(loc=V(O, x, YC, 3.2), r=0.05, depth=0.28, material=fm, verts=20, name="Piquage")
    PZ, PR = 3.25, 0.15
    kit.cylinder(loc=V(O, 0.0, YC, PZ), r=PR, depth=3.2, rot=(0, math.pi / 2, 0), material=fm, verts=40, name="Collecteur")
    # le gros tuyau qui vient vers nous, se coude et descend : son raccord a cede
    PX, DY = -0.32, 0.75
    kit.cylinder(loc=V(O, PX, (YC + DY) / 2, PZ), r=PR, depth=YC - DY, rot=(math.pi / 2, 0, 0), material=fm, verts=40, name="TuyauAvant")
    kit.sphere(loc=V(O, PX, DY, PZ), r=PR * 1.05, material=fm, segments=32, name="Coude")
    kit.sphere(loc=V(O, PX, YC, PZ), r=PR * 1.05, material=fm, segments=32, name="Te")
    kit.cylinder(loc=V(O, PX, DY, (PZ + 1.72) / 2), r=PR, depth=PZ - 1.72, material=fm, verts=40, name="TuyauDescente")
    kit.cylinder(loc=V(O, PX, DY, 1.2 / 2), r=PR, depth=1.2, material=fm, verts=40, name="TuyauBas")
    bm = bmesh.new()
    S.bm_cyl(bm, V(O, PX, 1.7, PZ), PR + 0.05, 0.08, axis="y", verts=40, mat=0)
    S.bm_cyl(bm, V(O, PX, DY, 1.17), PR + 0.05, 0.07, axis="z", verts=40, mat=0)
    S.bm_cyl(bm, V(O, PX, DY, 1.75), PR + 0.05, 0.07, axis="z", verts=40, mat=0)
    fl_ = S.mesh_obj("Raccords", bm, [fm])
    S.smooth_all(fl_)
    S.sign_board("EtiquetteEau", 0.28, 0.08, ["EAU GLACÉE"], 0.036, loc=V(O, PX, DY - PR - 0.012, 2.25), board="label", ink="#2D6FD0", thick=0.006)
    # le raccord eclate : gerbe de glace vers nous
    BURST = Vector(V(O, PX, DY, 1.46))
    ice_m = S.glass("EclatGlace", tint="#E6F7FF", alpha=0.55, rough=0.08)
    rr = random.Random(5)
    for i, (p, d) in enumerate(burst_pts(BURST, int(A("f_n", "90")), 21, axis=(0.45, -1.0, 0.3), spread=0.7, reach=(0.1, 1.5), gravity=0.3)):
        ch = kit.chunk("Glacon%d" % i, rr.choice((ice, ice, ice_m, fm)), size=rr.uniform(0.01, 0.045), seed=i, strength=0.4)
        ch.location = p
        ch.rotation_euler = (rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3))
    S.sparkle(tuple(BURST + Vector((0.16, -0.22, 0.02))), 0.12, Vector(V(O, 0.25, -1.6, 1.5)), (1, 0, 0), color="#EAF8FF", strength=50.0, name="EclatFroid")
    S.sparks(tuple(BURST + Vector((0.05, -0.12, 0))), (0.4, -1.0, 0.3), n=60, cone=70, reach=0.9, seed=31, gravity=0.15, name="JetGlace", hot="#FFFFFF", warm="#BFE9FF", e=8.0)
    stm = S.steam_mat("BrumeFroide", "#E8F6FF", alpha=0.7, glow="#BFE6FF", glow_k=0.6, z_lo=0.0, z_hi=3.0, low="#9CC4E0")
    S.steam_puffs(BURST + Vector((0.08, -0.1, 0.0)), n=5, seed=4, r0=0.032, grow=1.18, rise=(0.0, 0.0, 0.02), drift=(0.2, -0.3, 0.02), mat=stm, name="BrumeRaccord")
    for i in range(30):
        y = rr.uniform(DY + 0.25, YC - 0.2)
        L = rr.uniform(0.05, 0.28)
        kit.cone(loc=V(O, PX + rr.uniform(-0.06, 0.06), y, PZ - PR - L / 2 + 0.01), r1=0.0, r2=rr.uniform(0.012, 0.026), depth=L, material=ice, verts=8, name="Stalactite")
    for i in range(24):
        x = rr.uniform(-1.4, 1.4)
        L = rr.uniform(0.04, 0.18)
        kit.cone(loc=V(O, x, YC, PZ - PR - L / 2 + 0.01), r1=0.0, r2=rr.uniform(0.01, 0.022), depth=L, material=ice, verts=8, name="StalactiteC")
    flake = kit.cube(size=(0.02, 0.012, 0.002), material=ice, name="GivreProto")
    pts = []
    for i in range(700):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(0.15, 1.5) ** 1.2
        pts.append(V(O, PX + d * math.cos(a), DY - 0.3 + d * math.sin(a) * 1.3, 0.003))
    kit.scatter(flake, pts, [(0, 0, rr.uniform(0, 6.3)) for _ in pts], [(s_, s_, 1) for s_ in [rr.uniform(0.6, 2.4) for _ in pts]], name="Givre")
    for i in range(14):
        ch = kit.chunk("GlaconSol%d" % i, ice, size=rr.uniform(0.02, 0.06), seed=200 + i, strength=0.4)
        ch.location = V(O, rr.uniform(-0.7, 0.6), rr.uniform(-0.9, 0.6), 0.02)
    # lumiere : bleu glace
    area(V(O, 0.5, 0.0, 3.3), V(O, -0.3, 1.0, 1.2), 1.5, float(A("f_key", "80")), "#9AD9FF")
    area(V(O, 0.0, YC - 0.8, 1.5), V(O, 0.0, -1.0, 1.4), 2.0, float(A("f_back", "90")), "#5CC4FF", shadow=False)
    point(BURST + Vector((0.25, -0.3, 0.05)), float(A("f_burst", "18")), "#CFEFFF", 0.1)
    area(V(O, 0.6, -1.6, 1.6), V(O, -0.2, 0.6, 1.4), 1.0, float(A("f_fill", "18")), "#F2F0EA", vol=0.0)
    S.haze(float(A("f_haze", "0.04")), color="#C8E8FC", center=V(O, 0.0, 1.0, 1.7), size=(3.2, 6.0, 3.5), top=(0.0, 1.4, 0.35), anis=0.3)
    return S.Cam(V(O, 0.22, float(A("f_cy", "-1.55")), float(A("f_cz", "1.5"))), V(O, -0.08, 1.5, float(A("f_tz", "1.72"))), lens=float(A("f_lens", "24")))


# =================================================================== 4. ÉNERGIE : la Centrale
def energie(O):
    room(O, "Energie", "raised", ceil_z=3.6, half_w=1.8, y1=5.0, lamps=((0.0, 0.0), (0.0, 2.4), (0.0, 4.8)), lamp_e=float(A("e_lamp", "22")),
         lamp_col="#F2EEFF", wall="#C4BCAC")
    porcel = S.flat("Porcelaine", "#EEE7D8", 0.18, coat=0.9, spec=0.7)
    copper = S.flat("CuivreBarre", "#C8743A", 0.28, metal=1.0)
    # --- la boule plasma geante : socle beige a events, globe de verre, filaments violets
    BC = Vector(V(O, 0.0, 2.4, 1.55))
    R = float(A("e_ball", "0.62"))
    bm = bmesh.new()
    S.bm_cyl(bm, V(O, 0.0, 2.4, 0.08), 0.62, 0.16, verts=48, mat=0)
    S.bm_cyl(bm, V(O, 0.0, 2.4, 0.42), 0.36, 0.54, verts=48, mat=0, r2=0.5)
    S.bm_cyl(bm, V(O, 0.0, 2.4, 0.74), 0.3, 0.12, verts=48, mat=1)
    for k in range(10):
        a = 2 * math.pi * k / 10
        vs = S.bm_box(bm, (0, 0, 0), (0.03, 0.02, 0.3), 2)
        R3 = Matrix.Rotation(a, 3, "Z")
        for v in vs:
            v.co = Vector(V(O, 0.0, 2.4, 0.42)) + R3 @ (v.co + Vector((0.0, -0.44, 0.0)))
    S.bm_box(bm, V(O, 0.0, 2.4 - 0.6, 0.12), (0.3, 0.02, 0.07), 3)
    base = S.mesh_obj("SocleBoule", bm, [S.M("beige"), S.M("beige_shade"), S.M("slot"), S.M("damier")])
    S.rounded(base, 0.02, 2, 40)
    globe_m = S.new_mat("GlobePlasma")
    g = S.G(globe_m)
    out = g.out()
    b = g.bsdf(out)
    g.put(b.inputs["Base Color"], S.lin("#3A2458"))
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Coat Weight"].default_value = 1.0
    g.put(b.inputs["Emission Color"], S.lin("#9A5CFF"))
    lw = g.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rim = g.m("POWER", lw.outputs["Facing"], 2.5)
    g.put(b.inputs["Emission Strength"], g.m("ADD", g.m("MULTIPLY", rim, float(A("e_rim", "4.0"))), float(A("e_glow", "0.25"))))
    g.put(b.inputs["Alpha"], g.m("ADD", g.m("MULTIPLY", rim, 0.55), float(A("e_glass", "0.12"))))
    globe_m.surface_render_method = "BLENDED"
    globe = kit.sphere(loc=tuple(BC), r=R, material=globe_m, segments=64, name="Globe")
    core = kit.sphere(loc=tuple(BC), r=0.09, material=S.emit("CoeurPlasma", "#F3E6FF", 40.0), segments=32, name="CoeurBoule")
    kit.sphere(loc=tuple(BC), r=0.16, material=S.emit("HaloPlasma", "#B07CFF", 6.0, blended=True), segments=32, name="HaloBoule")
    rr = random.Random(4)
    for k in range(int(A("e_fil", "9"))):
        d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.6, 1))).normalized()
        S.bolt(BC + d * 0.08, BC + d * (R - 0.02), seed=20 + k, jag=0.22, depth=5, branches=1, name="Filament%d" % k, k_core=30, k_glow=10, r_core=0.003, r_glow=0.012)
    # --- onduleurs / transformateurs beiges a isolateurs, de part et d'autre
    horns = []

    def transfo(name, c, scorched=False):
        bm = bmesh.new()
        S.bm_box(bm, (c[0], c[1], c[2] + 0.62), (0.9, 0.8, 1.24), 0)
        for k in range(15):
            S.bm_box(bm, (c[0] - 0.35 + k * 0.05, c[1] - 0.42, c[2] + 0.62), (0.014, 0.06, 0.95), 1)
        S.bm_box(bm, (c[0], c[1] - 0.455, c[2] + 1.1), (0.5, 0.008, 0.1), 2)
        ob = S.mesh_obj(name, bm, [S.M("beige_old") if not scorched else S.plastic(name + "Brule", "#8C8270", yellow=0.9, grime=1.0),
                                   S.M("beige_shade"), S.M("damier")])
        S.rounded(ob, 0.01, 2, 40)
        S.text_obj("DANGER", 0.06, S.M("red"), font=S.FREDOKA, align="CENTER", alignv="CENTER", name=name + "Danger",
                   loc=(c[0], c[1] - 0.4605, c[2] + 0.95), rot=(math.pi / 2, 0, 0))
        bm = bmesh.new()
        tops = []
        for x in (-0.28, 0.0, 0.28):
            zt = S.insulator(bm, (c[0] + x, c[1], c[2] + 1.24), n=5, cap_mat=1)
            tops.append(Vector((c[0] + x, c[1], zt)))
        S.mesh_obj(name + "Isolateurs", bm, [porcel, S.M("metal")])
        for t in tops:
            for sx in (-1, 1):
                pts = [(t.x + sx * 0.02, t.y, t.z), (t.x + sx * 0.05, t.y, t.z + 0.12), (t.x + sx * 0.12, t.y, t.z + 0.26), (t.x + sx * 0.2, t.y, t.z + 0.36)]
                S.poly_curve(name + "Corne", pts, 0.008, copper)
            horns.append(t)
        return tops

    tA = transfo("TransfoA", V(O, -0.78, 3.7, 0), scorched=True)
    tB = transfo("TransfoB", V(O, 0.8, 4.0, 0))
    # les arcs : du transfo grille vers la boule, de la boule vers le transfo de droite, echelle de Jacob
    S.bolt(tA[2] + Vector((0.15, 0, 0.3)), BC + Vector((-R * 0.8, -0.1, -0.1)), seed=7, jag=0.2, depth=7, branches=4, name="ArcGauche")
    S.bolt(BC + Vector((R * 0.85, -0.1, 0.05)), tB[0] + Vector((-0.12, 0, 0.32)), seed=11, jag=0.2, depth=7, branches=4, name="ArcDroite")
    S.bolt(tA[1] + Vector((-0.12, 0, 0.27)), tA[1] + Vector((0.12, 0, 0.27)), seed=3, jag=0.3, depth=5, branches=2, name="ArcEchelle", k_core=40, k_glow=10)
    S.bolt(BC + Vector((0.1, -0.2, R * 0.9)), Vector(V(O, 0.25, 2.2, 3.55)), seed=12, jag=0.25, depth=6, branches=3, name="ArcPlafond", k_core=40, k_glow=8)
    S.sparks(tuple(tA[2] + Vector((0.15, 0, 0.3))), (0.3, -1.0, 0.4), n=50, cone=90, reach=0.5, seed=5, name="EtincellesE", hot="#FBF2FF", warm="#C49BFF", e=20.0)
    smoke = S.steam_mat("FumeeNoire", "#6E6A74", alpha=0.85, glow="#B07CFF", glow_k=0.06, z_lo=1.0, z_hi=3.4, low="#45424A")
    S.steam_puffs(Vector(V(O, -0.85, 3.6, 1.45)), n=7, seed=2, r0=0.07, grow=1.2, rise=(0.0, 0.0, 0.14), drift=(0.1, 0.0, 0.0), mat=smoke, name="Fumee")
    bm = bmesh.new()
    for x in (-0.7, 0.7):
        S.bm_box(bm, V(O, x, 3.0, 3.38), (0.04, 7.0, 0.012), 0)
    S.mesh_obj("BarresCuivre", bm, [S.flat("CuivreTerne", "#8A5A36", 0.45, metal=0.8)])
    # lumiere
    point(tuple(BC), float(A("e_ball_e", "160")), "#B07CFF", 0.3, shadow=True)
    point(tuple((tA[2] + BC) / 2 + Vector((0, 0, 0.3))), float(A("e_arc", "60")), "#C9A2FF", 0.15)
    area(V(O, 0.5, -1.8, 2.4), V(O, -0.2, 1.5, 1.0), 1.5, float(A("e_fill", "30")), "#D6D0EE", vol=0.0)
    S.haze(float(A("e_haze", "0.03")), color="#DCD0F0", center=V(O, 0.0, 3.0, 1.8), size=(4.0, 9.0, 3.6), anis=0.3)
    return S.Cam(V(O, 0.06, float(A("e_cy", "-0.45")), float(A("e_cz", "1.45"))), V(O, 0.0, 2.4, float(A("e_tz", "1.62"))), lens=float(A("e_lens", "22")))


# =================================================================== 5. VOIX : le Standard
def voix(O):
    room(O, "Voix", "carpet", ceil_z=3.4, half_w=2.2, y1=2.0, lamps=((0.0, -0.6), (0.0, 1.0)), lamp_e=float(A("r_lamp", "40")), lamp_col="#FFF0E4")
    PY = 1.3
    bm = bmesh.new()
    S.bm_box(bm, V(O, -0.2, PY + 0.03, 2.05), (4.4, 0.06, 2.3), 0)
    S.mesh_obj("MurDePrises", bm, [S.jack_panel("PanneauStandard", p_on=float(A("v_on", "0.5")), k=float(A("lamp_k", "14")))])
    bm = bmesh.new()
    for k in range(6):
        S.bm_box(bm, V(O, -2.4 + k * 0.88, PY - 0.02, 2.05), (0.07, 0.07, 2.32), 0)
    S.bm_box(bm, V(O, -0.2, PY - 0.02, 3.24), (4.4, 0.1, 0.12), 2)
    S.bm_box(bm, V(O, -0.2, PY - 0.25, 0.8), (4.4, 0.55, 0.06), 0)
    vs = S.bm_box(bm, V(O, -0.2, PY - 0.2, 0.92), (4.4, 0.45, 0.025), 1)
    bmesh.ops.rotate(bm, verts=vs, cent=V(O, -0.2, PY, 0.92), matrix=Matrix.Rotation(math.radians(12), 3, "X"))
    S.bm_box(bm, V(O, -0.2, PY - 0.5, 0.4), (4.4, 0.04, 0.8), 0)
    ob = S.mesh_obj("Pupitre", bm, [S.M("beige_shade"), S.M("beige"), S.M("damier")])
    S.rounded(ob, 0.01, 2, 40)
    S.sign_board("PlaqueStandard", 0.9, 0.16, ["STANDARD"], 0.085, loc=V(O, -0.2, PY - 0.085, 3.24), board="label", ink="red", thick=0.01)
    pl = S.plug_proto("Fiche")
    S.hide(pl)
    rr = random.Random(13)
    cm = [S.flat("CordonNoir", "#1E1D1C", 0.5), S.flat("CordonRouge", "#B02434", 0.45), S.flat("CordonBeige", "#BDB39A", 0.5)]
    plug_pts, plug_rot = [], []
    for i in range(40):
        x0 = rr.uniform(-1.4, 0.8)
        d0 = Vector(V(O, x0, PY - 0.35, 0.95))
        x1 = x0 + rr.uniform(-0.5, 0.5)
        z1 = rr.uniform(1.05, 2.6)
        d1 = Vector(V(O, x1, PY - 0.15, z1))
        sag = rr.uniform(0.15, 0.45)
        pts = []
        for k in range(14):
            t = k / 13
            p = d0.lerp(d1, t)
            p.z -= sag * 4 * t * (1 - t)
            p.y -= 0.12 * math.sin(math.pi * t)
            pts.append((p.x, p.y, p.z))
        S.poly_curve("Cordon%d" % i, pts, 0.0045, cm[rr.choices((0, 1, 2), (0.5, 0.3, 0.2))[0]])
        plug_pts.append(tuple(d1))
        plug_rot.append((-math.pi / 2, 0, 0))
    kit.scatter(pl, plug_pts, plug_rot, None, name="FichesBranchees")
    # la poignee de fiches arrachee : elles volent vers nous, cordons tendus, etincelles aux prises
    HAND = Vector(V(O, 0.2, -0.25, 1.45))
    src = Vector(V(O, -0.35, PY - 0.05, 1.7))
    for i in range(12):
        a = 2 * math.pi * i / 12
        tip = HAND + Vector((0.18 * math.cos(a) * rr.uniform(0.6, 1.2), rr.uniform(-0.15, 0.25), 0.18 * math.sin(a) * rr.uniform(0.6, 1.2)))
        st = src + Vector((rr.uniform(-0.25, 0.25), 0, rr.uniform(-0.2, 0.2)))
        dirv = (tip - st).normalized()
        p_ = S.copy_obj(pl, name="FicheVolante%d" % i)
        p_.matrix_world = Matrix.Translation(tip) @ (-dirv).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1.8, 4)
        d0 = Vector(V(O, st.x - O.x + rr.uniform(-0.2, 0.2), PY - 0.35, 0.95))
        pts = [tuple(d0), tuple(d0.lerp(tip, 0.35) + Vector((0, -0.05, -0.25))), tuple(d0.lerp(tip, 0.75) + Vector((0, 0, -0.08))), tuple(tip)]
        S.poly_curve("CordonVolant%d" % i, [tuple(p) for p in S.catmull([Vector(p) for p in pts], 8)], 0.0065, cm[i % 3 if i % 4 else 1])
    for k in range(3):
        S.sparks(tuple(src + Vector((rr.uniform(-0.2, 0.2), -0.02, rr.uniform(-0.15, 0.15)))), (0.2, -1.0, 0.1), n=60, cone=70, reach=0.5, seed=20 + k,
                 name="EtincellesStd%d" % k, hot="#FFF0D0", warm="#FF6A3A", e=30.0)
    # combine beige qui pend au bout de son cordon spirale, repondeur de la pizzeria pose sur le pupitre
    hs = Vector(V(O, 0.5, PY - 0.58, 0.5))
    bm = bmesh.new()
    S.bm_sphere(bm, (0, 0, 0.09), 0.042, 0, scale=(1.0, 0.8, 0.55))
    S.bm_sphere(bm, (0, 0, -0.09), 0.042, 0, scale=(1.0, 0.8, 0.55))
    S.bm_box(bm, (0, 0, 0), (0.036, 0.03, 0.2), 0)
    hd = S.mesh_obj("Combine", bm, [S.plastic("CombineBeige", "beige", rough=0.4)])
    S.smooth_all(hd)
    hd.location = hs
    hd.rotation_euler = (math.radians(15), math.radians(-25), 0)
    S.spiral_cord([tuple(Vector(V(O, 0.45, PY - 0.5, 0.86))), tuple(hs + Vector((0.02, 0, 0.26))), tuple(hs + Vector((0.0, 0, 0.12)))],
                  coil_r=0.013, wire_r=0.0034, pitch=0.011, mat=S.M("cable"), name="CordonCombine")
    bm = bmesh.new()
    S.bm_box(bm, V(O, -0.95, PY - 0.42, 1.0), (0.42, 0.3, 0.1), 0)
    S.bm_box(bm, V(O, -1.03, PY - 0.42, 1.052), (0.18, 0.12, 0.006), 1)
    S.bm_box(bm, V(O, -0.82, PY - 0.57, 1.02), (0.1, 0.006, 0.05), 2)
    rep = S.mesh_obj("Repondeur", bm, [S.M("beige"), S.flat("Cassette", "#2A2826", 0.3, coat=0.6), S.flat("AffRep", "#160807", 0.3)])
    S.rounded(rep, 0.008, 2, 40)
    bm = bmesh.new()
    S.bm_seven_seg(bm, "1", V(O, -0.82, PY - 0.575, 1.02), 0.036, 0, 1, depth=0.004)
    S.mesh_obj("RepondeurLED", bm, [S.emit("LEDRep", "#FF2A1A", 20.0), S.flat("LEDRepOff", "#3A1210", 0.3)])
    ch = S.chair("ChaiseVide")
    ch.location = V(O, 0.65, 0.3, 0)
    ch.rotation_euler = (0, 0, math.radians(205))
    # lumiere
    area(V(O, 0.3, 0.1, 0.5), V(O, -0.2, PY, 1.9), 1.2, float(A("r_panel", "45")), "#FF5A5A")
    area(V(O, 0.9, -1.6, 2.2), V(O, -0.2, 0.6, 1.2), 1.2, float(A("r_fill", "30")), "#FFE2C4", vol=0.0)
    point(tuple(src + Vector((0.1, -0.25, 0))), float(A("r_spark", "14")), "#FF8A4A", 0.1)
    S.haze(float(A("r_haze", "0.025")), color="#F0DCD6", center=V(O, 0.0, 0.2, 1.7), size=(4.4, 4.0, 3.4), anis=0.3)
    return S.Cam(V(O, 0.35, float(A("r_cy", "-0.95")), float(A("r_cz", "1.5"))), V(O, -0.2, 1.3, float(A("r_tz", "1.85"))), lens=float(A("r_lens", "22")))


BUILD = [vision, memoire, froid, energie, voix]
ONLY = [int(x) for x in A("only", "0,1,2,3,4").split(",")]
for i, f in enumerate(BUILD):
    if i in ONLY:
        CAMS.append((i, f(Vector((i * SP, 0.0, 0.0)))))
S.post(bloom=0.55, threshold=0.9, vignette=0.22)

# =================================================================== rendu des bandes, assemblage, calque de titres
sc.render.resolution_x, sc.render.resolution_y = BW, BH
out = kit.out_path()
stem = os.path.splitext(out)[0]
ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
NAMES = [("VISION", "la Galerie", "vision"), ("MÉMOIRE", "la Bandothèque", "memoire"), ("REFROIDISSEMENT", "la Chambre froide", "froid"),
         ("ÉNERGIE", "la Centrale", "energie"), ("VOIX", "le Standard", "voix")]
print("BUILD", round(__import__("time").time() - S.T0, 1), "s")
if A("dry", "0") != "1":
    parts = []
    for i, cam in CAMS:
        sc.camera = cam.ob
        bp = stem + "_b%d.png" % i
        kit.render(bp)
        parts.append(bp)
    if len(parts) == 5:
        game = stem + "_jeu.png"
        cmd = [ff, "-y", "-loglevel", "error"]
        for p in parts:
            cmd += ["-i", p]
        cmd += ["-filter_complex", "hstack=inputs=5", "-frames:v", "1", "-pix_fmt", "rgb24", game]
        subprocess.run(cmd, check=True)
        U_ = S.UI(res=(1920, 1080))
        INK = S.UI_INK
        for k in range(1, 5):
            U_.rrect(BW * k - 7, -10, 14, 1100, 0, INK)
            U_.rrect(BW * k - 4, -10, 8, 1100, 0, "beige")
            U_.rrect(BW * k - 4, -10, 2, 1100, 0, "#F2ECDD", 0.8)
        for i, (nm, sub, col) in enumerate(NAMES):
            cx = BW * i + BW / 2
            cap = 24 if len(nm) < 12 else 21
            w = U_.measure(nm, cap) + 44
            U_.rrect(cx - w / 2 + 6, 34 + 8, w, cap + 26, 14, INK, 0.35)
            U_.rrect(cx - w / 2 - 4, 30, w + 8, cap + 34, 18, INK)
            U_.rrect(cx - w / 2, 34, w, cap + 26, 14, col)
            U_.rrect(cx - w / 2 + 10, 38, w - 20, 6, 3, "#FFFFFF", 0.35)
            U_.text(nm, cx, 34 + 13 + cap, cap, INK, align="CENTER")
            ws = U_.measure(sub, 19) + 30
            U_.rrect(cx - ws / 2 - 3, 94 - 3, ws + 6, 36, 17, INK)
            U_.rrect(cx - ws / 2, 94, ws, 30, 15, "cloth")
            U_.text(sub, cx, 94 + 22, 19, INK, align="CENTER")
        U_.render_over(game, out)
        if A("keep_layers", "0") != "1":
            for p in parts + [game]:
                os.remove(p)
print("DONE", round(__import__("time").time() - S.T0, 1), "s")
