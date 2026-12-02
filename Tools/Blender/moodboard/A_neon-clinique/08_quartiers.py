# 08_quartiers : les cinq quartiers du cerveau de RITA, en cinq bandes verticales de 384 x 1080.
# Chaque quartier est construit a l'origine, rendu avec sa propre camera, puis efface avant le suivant (memoire
# basse) ; les cinq bandes sont collees par ffmpeg, puis le calque 2D pose les noms dans la couleur du quartier.
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/08_quartiers.py sortie.png [pct=50 samples=16] [only=0..4]
import os
import sys
import math
import random
import subprocess

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731
V = lambda k, d: tuple(float(v) for v in A(k, d).split(","))  # noqa: E731
PW, PH = 384, 1080
sc = S.setup(samples=int(A("samples", "48")), exposure=0.0, res=(PW, PH), vend=45.0)
S.post(bloom=F("bloom", "0.6"), threshold=0.9, vignette=0.15, lift=0.5, dispersion=0.002)
rad = math.radians


def slab_floor(name, mat, sx, sy, loc):
    p = kit.plane(loc=loc, size=1.0, material=mat, name=name)
    p.scale = (sx, sy, 1.0)
    return p


def ceiling(name, z, sx, sy, cy, strips=(), strip_e=7.0, col=None):
    c = kit.plane(loc=(0, cy, z), size=1.0, material=S.m_dark("A_Plafond"), name=name)
    c.scale = (sx, sy, 1.0)
    if strips:
        bm = bmesh.new()
        for (x, y, L) in strips:
            S.bm_box(bm, (x, y, z - 0.03), (0.1, L, 0.03), 0)
        S.mesh_obj(name + "Reglettes", bm, [S.emis("A_Reglette%d" % int(strip_e * 10), col or S.E["neon"], strip_e)])
    return c


def m_concrete(name, col=(0.05, 0.055, 0.065), rough=0.3, frost=0.0, wet=0.0):
    """Beton lisse du sol technique ; frost > 0 : plaques de givre ; wet : flaques brillantes."""
    m = S.cached(name)
    if m is not None:
        return m
    m = S.newmat(name)
    g = S.G(m)
    b = g.principled()
    P = g.pos()
    n = g.noise(P, 1.2, 6.0, 0.6)
    n2 = g.noise(P, 9.0, 4.0, 0.55)
    base = g.mixc(g.mr(n2, 0.3, 0.7), col, tuple(c * 1.6 for c in col))
    rr = g.mixf(n, rough + 0.25, rough)
    if frost > 0:
        fm = g.mr(g.m("ADD", n, g.m("MULTIPLY", n2, 0.25)), 0.62 - frost * 0.2, 0.68 - frost * 0.2)
        base = g.mixc(fm, base, (0.55, 0.68, 0.8))
        rr = g.mixf(fm, rr, 0.45)
    if wet > 0:
        wm = g.mr(n, 0.55, 0.6, 0.0, wet)
        rr = g.mixf(wm, rr, 0.04)
    g.put(b.inputs["Base Color"], base)
    g.put(b.inputs["Roughness"], rr)
    b.inputs["Coat Weight"].default_value = 0.2
    return m


# ------------------------------------------------------------------ 1. VISION : allee de baies de cartes graphiques


def build_vision():
    slab_floor("SolVision", S.m_grating("A_CaillebotisVision", under=S.E["vision"], under_s=0.12), 3.2, 46, (0, 21, 0))
    proto = S.gpu_rack_proto("BaieVisionProto", glow=F("v_glow", "7"))
    dead = S.gpu_rack_proto("BaieVisionAbimee", glow=F("v_glow", "7"), dead_rows=(0, 2, 3, 5, 6))
    gaps = []
    for side in (-1, 1):
        x = side * 0.7
        rz = rad(90) if side < 0 else rad(-90)
        pts, rots, ptd, rtd = [], [], [], []
        y = 1.2
        for k in range(64):
            if k and k % 9 == 0:
                gaps.append(y + 0.3)
                y += 1.5
            if (side, k) in ((1, 4), (-1, 13), (1, 22)):
                ptd.append((x, y, 0.0))
                rtd.append((0, 0, rz))
            else:
                pts.append((x, y, 0.0))
                rots.append((0, 0, rz))
            y += 0.6
        kit.scatter(proto, pts, rots, None, name="RangVision%d" % side)
        kit.scatter(dead, ptd, rtd, None, name="RangVisionAbime%d" % side)
    # allees transversales : un fond glacier qui eclaire la brume a contre-jour
    m_far = S.emis("A_FondGlacier", S.E["glacier"], F("v_far", "1.6"))
    for y in sorted(set(round(g_, 2) for g_ in gaps)):
        for side in (-1, 1):
            p = kit.plane(loc=(side * 7.0, y, 1.6), size=1.0, rot=(rad(90), 0, rad(90)), material=m_far, name="FondTransversal")
            p.scale = (1.2, 3.2, 1)
    p = kit.plane(loc=(0, 46.0, 1.7), size=1.0, rot=(rad(90), 0, 0), material=m_far, name="FondAllee")
    p.scale = (3.0, 3.4, 1)
    ceiling("PlafondVision", 3.4, 4.0, 46, 21, strips=[(0, 1.6 + k * 2.4, 1.4) for k in range(18)], strip_e=7.0)
    tray = S.tray_proto("ChemineeVision", L=3.0, w=0.5)
    kit.scatter(tray, [(sx * 1.25, 1.5 + k * 3.0, 2.95) for sx in (-1, 1) for k in range(14)], None, None, name="CheminsVision")
    for k in range(7):
        y = 2.5 + k * 4.8
        S.limit(S.area_rect((0, y, 3.3), (0, y, 0), 0.25, 1.6, F("v_top", "70"), S.E["neon"], name="PlafonnierVision"), 9.0)
        for side in (-1, 1):
            S.limit(S.area_rect((side * 0.62, y + 1.2, 1.3), (-side * 2.0, y + 1.2, 1.0), 1.2, 1.2, F("v_fill", "18"), S.E["vision"], shadow=False, name="LueurVision"), 4.0)
    S.hall_fog(F("v_fog", "0.03"), (-1.6, -1.0, 0.0), (1.6, 46.0, 3.4), glow=0.004, glow_y=(8.0, 40.0), glow_z=(0.0, 3.4), top=0.5, top_z=(0.5, 3.4),
               name="BrumeVision")
    cam = S.Cam(V("v_cam", "0.14,-0.6,1.5"), V("v_tgt", "-0.03,14.0,1.78"), lens=F("v_lens", "68"), clip_start=0.05, clip_end=200)
    if A("v_card", "1") == "1":
        # critique : les facades a anneaux verts se lisaient comme des « 0 » ; une carte graphique ejectee vers la
        # camera, le meme modele que le butin, dit « cartes graphiques » au premier regard et met de l'action dans la bande
        cp_ = cam.at(F("vc_x", "0.5"), F("vc_y", "0.33"), F("vc_d", "1.15"))
        fwd = (cp_ - cam.C).normalized()
        ra = rad(F("vc_roll", "-24"))
        xa = cam.X * math.cos(ra) + cam.Y * math.sin(ra)
        zh = -fwd + cam.X * F("vc_yaw", "0.45") + cam.Y * 0.25
        card = S.gpu("CarteEjectee", glow=F("vc_glow", "9"))
        card.matrix_world = S.frame_matrix(cp_, xa, zh)
        m_vg = S.emis("A_VerreVision", S.E["vision"], F("vc_glass", "2.5"))
        ax = (-fwd + cam.Y * 0.3).normalized()
        for i in range(2):
            sh = S.shard_proto("EclatVision%d" % i, s=1.2, seed=50 + i, mat=m_vg)
            kit.scatter(sh, *S.burst_points(cp_, ax, cam.X, 14, 60 + i, cone=80, dmin=0.03, dmax=0.35, scale=(0.6, 1.6)), name="EclatsVision%d" % i)
        S.limit(kit.point(cp_ - fwd * 0.15, energy=F("vc_e", "4"), color=S.E["vision"], radius=0.05), 1.5)
    return cam, F("v_exp", "0.1")


# ------------------------------------------------------------------ 2. MEMOIRE : mur de bandes, robots preneurs


def build_memoire():
    S.tape_wall("MurBandes", -4.2, 4.8, 6.5, lit=F("m_lit", "0.1"))
    slab_floor("SolMemoire", S.m_grating("A_CaillebotisMemoire", under=S.E["memoire"], under_s=0.04), 12, 9, (0, -4.0, 0))
    ceiling("PlafondMemoire", 7.0, 12, 9, -4.0, strips=[(x, -2.5, 6.0) for x in (-2.4, 0.0, 2.4)], strip_e=5.0)
    rob1, car1 = S.tape_robot("RobotA", 0.25, -0.55, 6.2, (1.0515, 0.0, 3.811))
    rob2, car2 = S.tape_robot("RobotB", 1.9, -0.55, 6.2, (2.2935, 0.0, 4.981), rail=None, elbow=(0.3, -0.15, 0.05))
    for c in (car1, car2):
        S.limit(kit.point(c + Vector((0.15, -0.12, -0.25)), energy=3.0, color=S.E["memoire"], radius=0.03), 1.5)
    S.spot(car1 + Vector((0.1, -0.2, -0.2)), (1.05, 0.0, 3.8), F("m_work", "45"), S.E["ambre_chaud"], size_deg=38, blend=0.6, radius=0.04, name="LampeRobotA")
    S.spot(car2 + Vector((0.0, -0.2, -0.2)), (2.29, 0.0, 4.95), 25, S.E["ambre_chaud"], size_deg=38, blend=0.6, radius=0.04, name="LampeRobotB")
    S.area_rect((0.6, -0.55, 6.85), (0.6, -0.05, 0.0), 7.0, 0.25, F("m_top", "380"), S.E["neon"], name="RasantHaut")
    S.area_rect((0.6, -0.9, 0.08), (0.6, 0.0, 3.5), 7.0, 0.25, F("m_low", "90"), S.E["memoire"], name="RasantBas")
    S.hall_fog(F("m_fog", "0.03"), (-5, -5, 0.0), (5, -0.05, 7.0), glow=0.002, glow_y=(-5.0, -0.5), glow_z=(0.0, 7.0), top=0.6, top_z=(1.0, 7.0),
               name="BrumeMemoire")
    cam = S.Cam(V("m_cam", "-1.3,-2.9,1.3"), V("m_tgt", "0.8,0.0,3.6"), lens=F("m_lens", "62"), clip_start=0.05, clip_end=60)
    return cam, F("m_exp", "0.1")


# ------------------------------------------------------------------ 3. REFROIDISSEMENT : tuyaux givres


def build_froid():
    slab_floor("SolFroid", m_concrete("A_BetonGivre", col=(0.035, 0.045, 0.06), rough=0.25, frost=1.0), 12, 14, (0, 4, 0))
    wall = kit.plane(loc=(0, 7.5, 3), size=1.0, rot=(rad(90), 0, 0), material=S.m_paint("A_MurFroid", col=(0.04, 0.05, 0.06), rough=0.5, wear=0.2), name="MurFroid")
    wall.scale = (12, 6, 1)
    glow = kit.plane(loc=(0.3, 7.45, 2.4), size=1.0, rot=(rad(90), 0, 0), material=S.emis("A_ContreJourFroid", S.E["froid"], F("f_back", "1.8")), name="BaieLumineuse")
    glow.scale = (2.6, 3.6, 1)
    S.frost_pipe("TuyauHaut", [(-3.5, 1.3, 2.55), (3.5, 1.3, 2.55)], 0.3, icicle_n=int(A("f_ice", "46")), seed=3, maxlen=0.7)
    S.frost_pipe("TuyauGauche", [(-0.42, 2.4, 0.0), (-0.42, 2.4, 3.9), (-0.42, 4.5, 3.9)], 0.22, seed=5)
    S.frost_pipe("TuyauDroit", [(0.55, 3.6, 0.0), (0.55, 3.6, 3.1), (2.5, 3.6, 3.1)], 0.18, icicle_n=10, seed=8, maxlen=0.35)
    S.frost_pipe("Collecteur", [(0.62, 0.6, 0.62), (0.62, 6.5, 0.62)], 0.17, icicle_n=12, seed=11, maxlen=0.25)
    S.frost_pipe("TuyauFond", [(-2.0, 5.2, 0.0), (-2.0, 5.2, 4.8)], 0.26, seed=13)
    S.frost_pipe("TuyauFond2", [(1.6, 5.6, 0.0), (1.6, 5.6, 4.8)], 0.2, seed=17)
    S.handwheel("VanneA", (0.62, 1.4, 1.12), r=0.15, stem=0.32)
    S.handwheel("VanneB", (0.62, 3.0, 1.1), r=0.13, stem=0.3)
    S.vapour("VapeurSol", (0.0, 2.2, 0.15), r=0.6, n=8, seed=2, glow=F("f_vap", "0.8"), spread=(1.4, 1.2, 0.1), rise=0.2)
    S.vapour("VapeurTuyau", (-0.1, 1.35, 2.3), r=0.35, n=6, seed=5, glow=F("f_vap", "0.5"), spread=(0.8, 0.2, 0.2), rise=0.5)
    S.vapour("VapeurFond", (0.4, 4.6, 0.6), r=0.8, n=6, seed=9, glow=F("f_vap", "0.5"), spread=(1.2, 0.6, 0.4), rise=0.8)
    S.area_rect((0.3, 6.6, 2.4), (0.0, 0.0, 1.6), 3.0, 3.6, F("f_backl", "300"), (0.3, 0.75, 1.0), name="ContreJourFroid")
    S.area_rect((0.0, 0.8, 4.6), (0.0, 1.6, 0.0), 2.0, 0.4, F("f_top", "110"), S.E["froid"], name="PlafonnierFroid")
    # critique : en contre-jour pur, les tuyaux restaient des silhouettes gris beton. Un projecteur froid de face,
    # vise au-dessus du sol et sans effet sur la brume, allume le givre blanc ; le sol et le fond restent sombres
    key = S.spot(V("f_key_p", "-1.7,-0.9,3.0"), V("f_key_t", "-0.1,2.0,1.9"), F("f_key", "900"), tuple(V("f_key_c", "0.74,0.9,1.0")),
                 size_deg=F("f_key_deg", "55"), blend=0.55, radius=0.15, name="RasanteGivre")
    key.data.volume_factor = F("f_key_vol", "0.0")
    S.limit(S.spot((-0.9, 0.2, 0.05), (-0.42, 2.4, 2.0), F("f_up", "150"), S.E["froid"], size_deg=30, blend=0.7, name="ContrePlongeeA"), 6.0)
    S.limit(S.spot((1.1, 1.2, 0.05), (0.55, 3.6, 2.0), 100, S.E["froid"], size_deg=30, blend=0.7, name="ContrePlongeeB"), 6.0)
    ceiling("PlafondFroid", 5.0, 12, 14, 4, strips=[(0.0, 2.0 + k * 2.6, 2.0) for k in range(3)], strip_e=5.0)
    S.hall_fog(F("f_fog", "0.03"), (-4, -1.0, 0.0), (4, 7.4, 5.0), glow=0.003, glow_y=(2.0, 7.0), glow_z=(0.0, 5.0), top=0.4, top_z=(0.3, 4.0),
               color=(0.55, 0.85, 1.0), name="BrumeFroid")
    cam = S.Cam(V("f_cam", "0.05,-1.6,1.35"), V("f_tgt", "0.0,3.0,1.95"), lens=F("f_lens", "64"), clip_start=0.05, clip_end=60)
    return cam, F("f_exp", "0.0")


# ------------------------------------------------------------------ 4. ENERGIE : transformateurs, arcs


def build_energie():
    slab_floor("SolEnergie", m_concrete("A_BetonEnergie", col=(0.03, 0.03, 0.04), rough=0.22, wet=0.8), 14, 16, (0, 4, 0))
    t1, tops = S.transformer("Transfo1", (0.0, 2.2, 0.0))
    t2, tops2 = S.transformer("Transfo2", (0.8, 7.0, 0.0), rot=rad(10))
    m_al = S.m_simple("A_Aluminium", (0.7, 0.72, 0.75), 0.22, metal=1.0)
    m_gird = S.m_dark("A_Charpente")
    bus_z = 4.55
    for k, tp in enumerate(tops):
        kit.cylinder(loc=(tp.x, 4.0, bus_z), r=0.05, depth=12.0, rot=(rad(90), 0, 0), material=m_al, verts=16, name="Barre%d" % k)
        for yy in (0.2, 3.4, 6.6, 9.8):
            S.bushing("Isolateur%d" % k, (tp.x, yy, 5.55), h=0.9, r=0.075).rotation_euler = (math.pi, 0, 0)
    for yy in (0.2, 3.4, 6.6, 9.8):
        S.beam("Poutre", (-3.5, yy, 5.62), (3.5, yy, 5.62), 0.2, 0.3, m_gird)
    S.beam("Panne", (-1.6, -1.0, 5.85), (-1.6, 11.0, 5.85), 0.15, 0.2, m_gird)
    S.beam("Panne", (1.6, -1.0, 5.85), (1.6, 11.0, 5.85), 0.15, 0.2, m_gird)
    kit.plane(loc=(0, 4, 6.2), size=1.0, material=S.m_dark("A_Plafond"), name="PlafondEnergie").scale = (14, 16, 1)
    arcs = [(tops[0], Vector((tops[0].x + 0.05, tops[0].y + 0.1, bus_z - 0.05)), 1, 1.0),
            (tops[2], Vector((tops[2].x - 0.04, tops[2].y - 0.05, bus_z - 0.05)), 4, 1.0),
            (tops[1] + Vector((0.08, 0, 0.0)), tops[2] + Vector((-0.08, 0, 0.0)), 7, 0.8),
            (tops2[1], Vector((tops2[1].x, tops2[1].y, bus_z - 0.05)), 9, 0.9)]
    for i, (a, b, sd, wd) in enumerate(arcs):
        pts = S.arc_bolt("Arc%d" % i, a, b, seed=sd, jag=0.14, branches=3, width=wd, core_e=F("e_core", "90"), halo_e=F("e_halo", "5"))
        mid = pts[len(pts) // 2]
        S.limit(kit.point(mid, energy=F("e_arc", "260") * wd, color=S.E["energie"], radius=0.15), 9.0)
    S.sparks(tops[0] + Vector((0, 0, 0.05)), Vector((0.2, -0.4, -1.0)), Vector((0, -1, 0)), n=40, cone=70, reach=0.8, seed=12, frac=0.6, ntrails=6,
             thick=0.9, length=0.7, name="EtincellesArc")
    S.area_rect((0.0, 0.4, 6.0), (0.0, 2.0, 0.0), 3.0, 0.3, F("e_top", "120"), S.E["neon"], name="PlafonnierEnergie")
    S.area_rect((0.0, -1.5, 0.3), (0.0, 2.2, 3.0), 3.0, 0.3, F("e_low", "120"), S.E["energie"], name="RemplissageViolet")
    S.area_rect((0.0, 4.2, 1.2), (0.0, 2.2, 1.6), 3.4, 1.0, F("e_rim", "160"), S.E["energie"], name="ContreJourCuve")
    S.hall_fog(F("e_fog", "0.04"), (-5, -2.0, 0.0), (5, 11.0, 6.2), glow=0.002, glow_y=(4.0, 11.0), glow_z=(0.0, 6.0), top=0.6, top_z=(0.5, 6.0),
               name="BrumeEnergie")
    cam = S.Cam(V("e_cam", "-0.45,-1.5,0.9"), V("e_tgt", "0.1,2.2,3.15"), lens=F("e_lens", "62"), clip_start=0.05, clip_end=60)
    return cam, F("e_exp", "0.25")


# ------------------------------------------------------------------ 5. VOIX : standard telephonique a fiches


def build_voix():
    board, plugs = S.switchboard("Standard", n_sec=9)
    slab_floor("SolVoix", m_concrete("A_LinoVoix", col=(0.03, 0.025, 0.025), rough=0.18, wet=0.3), 14, 8, (3, -3, 0))
    ceiling("PlafondVoix", 3.3, 14, 8, -3, strips=[(x, -1.2, 1.4) for x in (0.6, 3.0, 5.4, 7.8)], strip_e=3.0)
    back = kit.plane(loc=(4, 0.3, 3.0), size=1.0, rot=(rad(90), 0, 0), material=S.m_dark("A_MurVoix"), name="MurVoix")
    back.scale = (14, 6.0, 1)
    rr = random.Random(4)
    cols = [(0.16, 0.008, 0.012), (0.012, 0.011, 0.01), (0.03, 0.016, 0.01), (0.55, 0.45, 0.3)]
    near = [p for p in plugs if p.x < 4.2]
    for k in range(int(A("x_cords", "34"))):
        a = rr.choice(near)
        i = int(min(196, max(0, a.x / 0.045 + rr.uniform(-14, 14))))
        j = rr.randint(8, 19)
        b = S.jack_pos(i, j)
        S.patch_cord("Cordon%d" % k, a, b, sag=rr.uniform(0.04, 0.16), col=rr.choice(cols), out=rr.uniform(0.08, 0.2))
    for k in range(5):
        i, j = rr.randint(20, 90), rr.randint(10, 18)
        b = S.jack_pos(i, j)
        S.patch_cord("CordonPendant%d" % k, b + Vector((0, -0.1, -0.02)) + Vector((rr.uniform(-0.1, 0.1), -0.25, -(b.z - 0.95))), b, sag=0.05,
                     col=cols[k % 3], out=0.04)
    S.office_chair("Chaise", (0.95, -0.62, 0.0), rz=rad(F("x_chair", "-25")))
    S.headset("Casque", (1.03, -0.095, 1.62), rz=0.0)
    S.area_rect((2.2, -1.3, 1.5), (2.2, 0.0, 1.5), 4.5, 1.6, F("x_red", "30"), S.E["voix"], shadow=False, name="LueurRouge")
    S.area_rect((1.8, -1.3, 2.95), (1.8, -0.3, 0.8), 2.5, 0.3, F("x_top", "45"), S.E["neon"], name="PlafonnierVoix")
    S.hall_fog(F("x_fog", "0.035"), (-2, -4, 0.0), (10, 0.0, 3.3), glow=0.002, glow_y=(-1.0, 0.0), glow_z=(0.0, 3.3), top=0.6, top_z=(0.5, 3.3),
               name="BrumeVoix")
    cam = S.Cam(V("x_cam", "-0.5,-1.75,1.38"), V("x_tgt", "1.75,0.1,1.42"), lens=F("x_lens", "58"), clip_start=0.05, clip_end=60)
    return cam, F("x_exp", "0.25")


BUILDERS = [build_vision, build_memoire, build_froid, build_energie, build_voix]
SUBS = ["cartes graphiques", "bandothèque", "tuyaux givrés", "transformateurs", "standard téléphonique"]

OUT = kit.out_path()
base = os.path.splitext(OUT)[0]
only = A("only", "")
panels = []
for i, build in enumerate(BUILDERS):
    p = "%s_bande%d.png" % (base, i)
    panels.append(p)
    if only and int(only) != i:
        continue
    before = set(bpy.data.objects)
    cam, exp = build()
    sc.view_settings.exposure = exp
    sc.camera = cam.ob
    S.render(p)
    for o in list(bpy.data.objects):
        if o not in before:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

if only:
    print("BANDE SEULE", panels[int(only)])
else:
    clean = base + "_clean.png"
    args = [S.FFMPEG, "-y", "-loglevel", "error"]
    for p in panels:
        args += ["-i", p]
    args += ["-filter_complex", "hstack=inputs=5", "-frames:v", "1", clean]
    subprocess.run(args, check=True)
    for p in panels:
        os.remove(p)
    if A("ui", "1") == "1":
        ov = S.Overlay("Quartiers")
        INK = S.rgb("#0B0F16")
        WH = S.rgb("#EAF6FF")
        for i, (key, NAME) in enumerate(S.DISTRICTS):
            x0 = i * PW
            col = S.rgb(S.HEX[key])
            for k in range(6):
                ov.rect(x0, 846 + k * 9, PW, 9, INK, alpha=0.1 * (k + 1))
            ov.rect(x0, 900, PW, 180, INK, alpha=0.72)
            ov.rect(x0 + 26, 922, 46, 4, col, glow=True)
            ov.text(x0 + PW - 26, 931, 20, "%02d" % (i + 1), col, font=S.MONO, align="RIGHT", alpha=0.9)
            ov.text(x0 + 26, 990, F("name_px", "33"), NAME, col, weight=0.018, spacing=1.04, glow=True)
            ov.text(x0 + 26, 1030, 21, SUBS[i], WH, weight=0.01, alpha=0.88)
        for i in range(1, 5):
            ov.rect(i * PW - 2, 0, 4, PH, INK)
        ov.rect(0, 0, 1920, 66, INK, alpha=0.62)
        ov.text(960, 44, 24, "LES CINQ QUARTIERS DU CERVEAU DE RITA", S.rgb("#BFEFFF"), font=S.MONO, align="CENTER", weight=0.03, spacing=1.05, glow=True)
        ov.render(clean, OUT, glow_sigma=5.0, glow_opacity=0.55)
        if A("keep_clean", "0") != "1":
            os.remove(clean)
    else:
        os.replace(clean, OUT)
