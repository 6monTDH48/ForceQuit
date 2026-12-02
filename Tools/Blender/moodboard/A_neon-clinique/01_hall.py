# 01_hall : le plan d'ouverture. Les portes du monte-charge s'ouvrent sur le hall ; le visage de RITA flotte
# au-dessus de l'avenue, le clavier pend dans la main, un post-it dit la mission.
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/01_hall.py sortie.png [pct=50 samples=16] [ui=0]
import os
import sys
import math

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731
V = lambda k, d: tuple(float(v) for v in A(k, d).split(","))  # noqa: E731

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.15"))
cam = S.Cam((0.0, -1.6, 1.62), (0.0, 80.0, 1.62), lens=F("lens", "15"), shift=(0.0, F("shy", "0.05")))

# ------------------------------------------------------------------ hall
H = S.Hall(length=260.0, y0=F("y0", "1.4"), avenue=2.4, side_aisles=2, tiers=2, every=16, gap=2.4, ceiling=46.0, strip_z=5.0,
           led=F("led", "16"), lamp_e=F("lamp", "7"), edge_e=F("edge", "5"), under_s=F("under", "0.1"), far_e=F("far", "0.8"),
           y_back=0.0, avenue_strips=False, hangers=False, far_h=14.0)
H.lights(cam_y=0.0, n_aisle=7, aisle_e=F("aisle_e", "420"), n_gap=9, gap_e=F("gap_e", "5000"), edge_n=6, edge_e=F("edge_l", "60"))
H.gap_bands(n=14, e=F("band_e", "0.8"))

# passerelle qui enjambe l'avenue, avec le compteur de QI suspendu dessous
BY = F("bridge_y", "17.0")
m_rail = S.m_paint("A_GardeCorps")
xe = H.avenue - H.catwalk
deck = kit.plane(loc=(0, BY, H.z2 + 0.003), size=1.0, material=H.m_floor, name="Pont")
deck.scale = (2 * xe, 1.6, 1)
kit.cube(loc=(0, BY, H.z2 - 0.12), size=(2 * xe, 1.6, 0.24), material=S.m_paint("A_Dalle"), name="PontDalle")
for s_ in (-1, 1):
    kit.cube(loc=(0, BY + s_ * 0.8, H.z2 - 0.27), size=(2 * xe, 0.025, 0.03), material=H.m_edge, name="PontLisere")
    for zr in (0.55, 1.05):
        kit.cylinder(loc=(0, BY + s_ * 0.78, H.z2 + zr), r=0.02, depth=2 * xe, rot=(0, math.pi / 2, 0), material=m_rail, verts=10, name="PontLisse")
    for i in range(5):
        kit.cylinder(loc=(-xe + i * xe / 2, BY + s_ * 0.78, H.z2 + 0.52), r=0.022, depth=1.05, material=m_rail, verts=10, name="PontPoteau")
S.counter((0.0, BY, H.z2 - 0.95), cam, text=A("iq", "QI 14 000"), hot=0, k=F("ck", "1.0"), posts=False)
for s_ in (-1, 1):
    kit.cylinder(loc=(s_ * 1.5, BY, H.z2 - 0.32), r=0.012, depth=0.25, material=S.m_dark(), verts=8, name="Attache")

# visage de RITA, au-dessus de l'avenue
FACE = Vector((0.0, F("fy", "100"), F("fz", "36")))
S.rita(FACE, F("fh", "60"), cam, state="hd", expr=A("expr", "poli"), hs=F("hs", "1.1"), light_e=F("face_e", "8000"), motes=int(A("motes", "140")))

# ------------------------------------------------------------------ monte-charge
m_door = S.m_paint("A_PorteAsc", col=tuple(c * 1.15 for c in S.C["baie"]), rough=0.36, metal=0.6, coat=0.3, wear=0.55, wear_scale=9.0)
m_rub = S.m_simple("A_Caoutchouc", (0.012, 0.012, 0.014), 0.7)
m_cur = S.emis("A_Rideau", S.E["glacier"], F("curtain", "8"))
m_cab = S.m_perforated("A_CabinePerfore", col=(0.05, 0.058, 0.07), pitch=0.016, r=0.005, metal=0.7)
GAP = F("gap", "1.36")
DH = F("dh", "2.55")
for s_ in (-1, 1):
    bm = bmesh.new()
    x0, x1 = s_ * GAP, s_ * (GAP + 1.9)
    cx, w = (x0 + x1) / 2, abs(x1 - x0)
    S.bm_box(bm, (cx, -0.1, DH / 2), (w, 0.05, DH), 0)
    for z in (0.32, 0.86, 1.4, 1.94):
        S.bm_box(bm, (cx, -0.131, z), (w - 0.12, 0.014, 0.07), 0)
    S.bm_box(bm, (x0 - s_ * 0.004, -0.11, DH / 2), (0.03, 0.07, DH - 0.02), 1)
    S.bm_box(bm, (x0 + s_ * 0.035, -0.128, 1.25), (0.01, 0.006, 2.2), 2)
    ob = S.mesh_obj("Porte", bm, [m_door, m_rub, m_cur])
    S.bevel(ob, 0.006, 2, 35)
# linteau de la cabine + indicateur d'etage
bm = bmesh.new()
S.bm_box(bm, (0, -0.1, DH + 0.4), (4.4, 0.08, 0.8), 0)
S.bm_box(bm, (0, -0.146, DH + 0.015), (4.4, 0.012, 0.03), 1)
S.mesh_obj("Linteau", bm, [S.m_paint("A_Linteau", col=(0.03, 0.036, 0.046), rough=0.4, metal=0.6, coat=0.3, wear=0.4), m_rub])
scr_ = kit.cube(loc=(0, -0.146, DH + 0.16), size=(0.66, 0.01, 0.13), material=S.m_simple("A_EcranAsc", (0.002, 0.003, 0.004), 0.1), name="Ecran")
t = S.text_obj(A("floor_txt", "NIVEAU −2  ·  HALL B"), 0.05, S.emis("A_EcranTxt", (0.45, 0.85, 1.0), 6.0), font=S.MONO, name="EcranTxt")
t.location = (0, -0.152, DH + 0.16)
t.rotation_euler = (math.radians(90), 0, 0)
# cabine (murs perfores, plafonnier froid au-dessus de la camera)
kit.cube(loc=(-2.0, -1.6, 1.6), size=(0.05, 3.2, 3.2), material=m_cab, name="CabineG")
kit.cube(loc=(2.0, -1.6, 1.6), size=(0.05, 3.2, 3.2), material=m_cab, name="CabineD")
kit.cube(loc=(0, -1.6, 3.2), size=(4.0, 3.2, 0.05), material=m_cab, name="CabinePlafond")
kit.cube(loc=(0, -3.2, 1.6), size=(4.0, 0.05, 3.2), material=m_cab, name="CabineFond")
kit.cube(loc=(0, -1.6, -0.02), size=(4.0, 3.2, 0.04), material=S.m_grating("A_TolePlancher", px=0.05, py=0.05, coat=0.3), name="CabineSol")
cl = S.area_rect((0, -1.5, 3.12), (0, -0.1, 0.6), 2.6, 0.3, F("cab_e", "140"), (0.75, 0.88, 1.0), name="PlafonnierCabine")
# mur du hall autour de la baie de porte
m_wall = S.m_paint("A_MurHall", col=(0.02, 0.025, 0.033), rough=0.6, metal=0.2)
for s_ in (-1, 1):
    kit.cube(loc=(s_ * 12.0, 0.15, 23.0), size=(20.6, 0.3, 46.0), material=m_wall, name="MurHall")
kit.cube(loc=(0, 0.15, 2.75 + 21.6), size=(3.6, 0.3, 43.2), material=m_wall, name="MurHallHaut")

# sol du palier : caillebotis + ligne de securite
m_line = S.m_simple("A_LigneSol", (0.55, 0.62, 0.66), 0.5, emission=S.E["glacier"], strength=0.35)
kit.cube(loc=(0, 0.9, 0.004), size=(3.4, 0.07, 0.004), material=m_line, name="LigneSol")

# ------------------------------------------------------------------ le clavier dans la main
# (critique : le clavier descend dans le coin pour que le gant orange du joueur entre dans le cadre ; avant, seul
# un bout de pouce depassait du bord droit et se lisait comme un defaut)
if A("kb", "1") == "1":
    KB = S.keyboard("Clavier", legends=True)
    esc = cam.at(F("kx0", "0.6"), F("ky0", "0.31"), F("kd0", "0.66"))
    hand_t = cam.at(F("kx1", "0.93"), F("ky1", "0.04"), F("kd1", "0.4"))
    xdir = (hand_t - esc).normalized()
    mid = esc + xdir * S.KB_L * 0.5
    zhint = (cam.C - mid).normalized() + cam.Y * F("kup", "0.35")
    KBM = S.frame_matrix(esc, xdir, zhint)
    KB.matrix_world = KBM
    bpy.context.view_layer.update()
    KBW = KB.matrix_world.copy()
    KBI = KBW.inverted()
    print("KB ends", cam.scr(KBW @ Vector((0, 0, 0.02))), cam.scr(KBW @ Vector((S.KB_L, 0, 0.02))))
    EXIT = cam.at(F("ex", "1.0"), F("ey", "-0.12"), F("ed", "0.36"))
    wl0 = Vector((S.KB_L - 0.036, S.KB_D / 2 + 0.054, -0.026))
    D_LOCAL = ((KBI @ EXIT) - wl0).normalized()
    HAND, WL = S.glove_hand(KB, D_LOCAL)
    S.sleeve(KBW @ WL, EXIT)
    kx = (KBW.to_3x3() @ Vector((1, 0, 0))).normalized()
    ky = (KBW.to_3x3() @ Vector((0, 1, 0))).normalized()
    upright = math.atan2(cam.X.dot(ky), cam.X.dot(kx))
    S.postit(KB, ["Éteindre RITA.", "Il n'y a pas", "d'interrupteur."], (F("pix", "0.2"), F("piy", "-0.01")),
             upright + math.radians(F("pirot", "-6")), sz=F("pisz", "0.12"), bend=12.0, z=0.0156 + 0.0088 + 0.0006, underline=None)
    start = KBW @ Vector((S.KB_L * 0.86, -S.KB_D / 2 - 0.004, 0.009))
    S.cord(start, [start - (KBW.to_3x3() @ Vector((0, 1, 0))) * 0.03, cam.at(0.86, 0.02, 0.5), cam.at(0.83, -0.2, 0.55)], res=160)
    # lumiere de vue (viewmodel) legerement chaude : en jeu, une lumiere qui n'eclaire que le calque de l'arme
    vl = kit.area(cam.at(0.45, 0.75, 0.12), KBW @ Vector((S.KB_L * 0.5, 0, 0.02)), size=0.5, energy=F("vm_e", "6"),
                  color=(1.0, 0.86, 0.68))
    vl.data.use_shadow = A("vl_shadow", "1") == "1"
    S.limit(vl, 1.5)
    vr = kit.area(cam.at(1.0, 0.4, 0.3), KBW @ Vector((S.KB_L * 0.7, 0, 0.02)), size=0.3, energy=F("vr_e", "3"), color=(0.55, 0.8, 1.0))
    S.limit(vr, 1.5)

# ------------------------------------------------------------------ brume et post
H.fog(density=F("fog", "0.013"), y_start=F("fog_y0", "3"), glow=F("fog_glow", "0.016"), glow_y=(30.0, 220.0), top=F("fog_top", "0.3"),
      color=V("fog_col", "0.55,0.78,1.0"), emit_col=V("fog_emit", "0.42,0.74,1.0"))
S.post(bloom=F("bloom", "0.5"), threshold=F("thr", "0.9"), vignette=F("vig", "0.32"), lift=F("lift", "0.6"),
       dispersion=F("disp", "0.003"))
print("SCREEN face", cam.scr(FACE), "counter", cam.scr((0, BY, H.z2 - 0.95)), "vp", cam.scr((0, 300, 1.62)))

OUT = kit.out_path()
if A("ui", "1") == "1" and A("dry", "0") != "1":
    clean = os.path.splitext(OUT)[0] + "_clean.png"
    S.render(clean)
    ov = S.Overlay("SousTitres")
    W = 1920
    y0 = F("sub_y", "968")
    xc = F("sub_x", "840")
    ov.rect(xc - 450, y0 - 58, 900, 84, S.rgb("#0B0F16"), alpha=0.55, r=6)
    ov.text(xc, y0 - 26, 22, "RITA", S.rgb("#7FD3FF"), font=S.MONO, align="CENTER", weight=0.03, spacing=1.3, glow=True)
    ov.text(xc, y0 + 12, 31, A("sub", "« Bonjour, je suis RITA. Comment puis-je vous aider ? »"), S.rgb("#EAF6FF"), align="CENTER",
            weight=0.012)
    ov.render(clean, OUT, glow_sigma=5.0, glow_opacity=0.6)
    if A("keep_clean", "0") != "1":
        os.remove(clean)
elif A("dry", "0") != "1":
    S.render(OUT)
