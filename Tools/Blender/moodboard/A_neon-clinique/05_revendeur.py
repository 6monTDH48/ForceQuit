# 05_revendeur : le revendeur de pieces d'occasion sur le parking, la nuit, a cote de sa camionnette ouverte pleine de
# pieces. Derriere la glissiere, la vallee des halls et des tours de refroidissement ; RITA flotte au-dessus du dome.
# Regle de couleur : le monde est glacier, l'argent est ambre (doudoune, soute, prix a la craie).
# Rendu : Tools/Blender/render.sh moodboard/A_neon-clinique/05_revendeur.py sortie.png [pct=50 samples=16]
import os
import sys
import math

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
F = lambda k, d: float(A(k, d))  # noqa: E731
V = lambda k, d: [float(v) for v in A(k, d).split(",")]  # noqa: E731

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.2"), vend=F("vend", "60"),
             world=tuple(V("world", "0.0016,0.0028,0.0068")))
w = sc.world.node_tree
ramp = [n for n in w.nodes if n.type == "VALTORGB"][0]
els = ramp.color_ramp.elements
els[0].color = (0.0006, 0.0008, 0.0012, 1)
els[-1].color = tuple(V("sky_top", "0.0009,0.0016,0.0045")) + (1,)
mid = [e for e in els if 0.47 < e.position < 0.6][0]
mid.position = 0.5
mid.color = tuple(V("sky_hz", "0.016,0.03,0.055")) + (1,)
e2 = els.new(0.56)
e2.color = tuple(V("sky_mid", "0.004,0.008,0.02")) + (1,)

# critique : plan rapproche en contre-plongee legere ; le revendeur occupe le tiers droit (avant : silhouette de 45 %
# du cadre, visage de 60 px), RITA et la vallee le tiers gauche
cam = S.Cam(tuple(V("cam", "-0.25,-1.55,1.05")), tuple(V("tgt", "0.55,2.98,1.45")), lens=F("lens", "30"), clip_end=30000.0)

# ------------------------------------------------------------------ parking : un plateau qui s'arrete net sur la vallee
E0 = Vector(V("edge0", "-4.4,-5.0,0"))
U = Vector((F("edge_ux", "0.2"), 1.0, 0.0)).normalized()
N = Vector((U.y, -U.x, 0.0))
EY = math.atan2(U.y, U.x)
m_asph = S.m_asphalt(wet=F("wet", "0.18"))
pa, pb = E0 - U * 40, E0 + U * 420
S.mesh_data("Parking", [pa, pb, pb + N * 300, pa + N * 300], [(0, 3, 2, 1)], [m_asph])
zv = -160.0
S.mesh_data("Talus", [pa - N * 1.0 + Vector((0, 0, -0.3)), pa - N * 300 + Vector((0, 0, zv)), pb - N * 300 + Vector((0, 0, zv)),
                      pb - N * 1.0 + Vector((0, 0, -0.3))], [(0, 3, 2, 1)], [S.m_asphalt("A_Talus", wet=0.0, scale=0.2)])
cb = kit.cube(loc=(0, 0, 0), size=(460, 0.3, 0.16), material=S.m_paint("A_Bordure", col=(0.12, 0.125, 0.13), rough=0.8, metal=0.0, coat=0.0,
              wear=0.2), name="Bordure")
cb.location = (E0 + U * 190) + N * 0.15 + Vector((0, 0, 0.06))
cb.rotation_euler = (0, 0, EY)
gr = S.guardrail("Glissiere", 0.0, 70.0, 0.0)
gr.location = E0 - U * 12 + N * 0.45
gr.rotation_euler = (0, 0, EY)
m_line = S.m_road_paint()
VY = F("van_yaw", "20")
VF = Vector((-math.sin(math.radians(VY)), math.cos(math.radians(VY)), 0))
VS = Vector((VF.y, -VF.x, 0))
VP = Vector(V("van", "2.75,3.2,0"))
for k in (-2, -1, 0, 1, 2):
    c = VP + VF * 2.6 + VS * (1.3 + 2.6 * k) - VS * 1.3
    ln = kit.cube(loc=(c.x, c.y, 0.003), size=(0.11, 5.4, 0.006), material=m_line, name="Marquage")
    ln.rotation_euler = (0, 0, math.radians(VY))

# ------------------------------------------------------------------ camionnette, revendeur, chevalet, peson
van, vinfo = S.van(inner_e=F("van_e", "1.3"))
van.location = VP
van.rotation_euler = (0, 0, math.radians(VY))
bpy.context.view_layer.update()
VM = van.matrix_world.copy()
pes = S.peson()
pes.location = VM @ Vector((-0.55, 0.12, 2.3))
pes.rotation_euler = (0, 0, math.radians(VY + 15))
kit.cylinder(loc=VM @ Vector((-0.55, 0.12, 2.42)), r=0.003, depth=0.12, material=S.m_chrome(), verts=6, name="PesonFil")

DL = Vector(V("dealer", "0.6,1.2,0"))
dl, dinfo = S.dealer()
# critique : la tete faisait 1/7 de la hauteur dans un corps de bibendum, le visage se perdait. On la grossit
# autour du cou (proportions de personnage comique, lisible a la taille d'une miniature).
HK = F("head_k", "1.4")
if HK != 1.0:
    piv = Vector(V("neck", "0,-0.02,1.46"))
    Mk = Matrix.Translation(piv) @ Matrix.Scale(HK, 4) @ Matrix.Translation(-piv)
    heads = ("RevendeurTete", "RevendeurNez", "RevendeurMoustache", "RevendeurBonnet", "RevendeurBranche", "RevendeurPont")
    for ch in list(dl.children):
        if ch.name.startswith(heads) or (ch.type != "META" and ch.location.z > 1.5 and "Carte" not in ch.name):
            ch.matrix_basis = Mk @ ch.matrix_basis
    dinfo["lamp"] = piv + (dinfo["lamp"] - piv) * HK
dl.location = DL
dl.rotation_euler = (0, 0, math.radians(F("dealer_yaw", "-22")))
bpy.context.view_layer.update()
DM = dl.matrix_world.copy()
lamp = DM @ dinfo["lamp"]
gp = DM @ dinfo["gpu"]
hs = S.spot(lamp, gp, F("head_e", "6"), (1.0, 0.86, 0.66), size_deg=26, blend=0.5, radius=0.01, name="Frontale")
S.limit(hs, 4.0)
S.glow_sprite(lamp + (cam.C - lamp).normalized() * 0.02, 0.07, (1.0, 0.85, 0.6), 4.0, cam, "HaloFrontale")

# un bac de ferraille et une pile de cartes poses au cul du camion
BAC = Vector(V("bac", "0.12,-0.8,0"))
bx = S.crate("BacFerraille", VM @ BAC, (0.5, 0.36, 0.24), col=(0.03, 0.07, 0.13))
bx.rotation_euler = (0, 0, math.radians(VY - 8))
S.copper_coil("CuivreBac", VM @ (BAC + Vector((0, 0, 0.2))), seed=4, n_wires=6, radius=0.09, length=0.34)
for k in range(5):
    cp = S.gpu("CarteSol%d" % k, glow=3.0)
    cp.matrix_world = Matrix.Translation(VM @ Vector((1.25, -0.55, 0.0 + k * 0.032))) @ Matrix.Rotation(math.radians(VY + 80 + k * 7), 4, "Z")
ch = S.sandwich_board()
ch.location = tuple(V("board", "-1.55,3.4,0"))
ch.rotation_euler = (0, 0, math.radians(F("board_yaw", "18")))

# ------------------------------------------------------------------ lumieres : lampadaire froid, soute chaude, lune
lp, lsp = S.lamp_post("Lampadaire", tuple(V("lamp_post", "-0.6,10.5,0")), tuple(N), h=7.6, arm=2.0, e=F("lamp_e", "7000"), cone=74)
out = S.area_rect(VM @ Vector((0, -0.25, 1.5)), VM @ Vector((0, -4.0, 0.6)), 1.7, 1.7, F("door_e", "130"), (1.0, 0.6, 0.3), name="SouteVersDehors")
# critique : la soute versait une nappe brune sur tout le parking et dans la brume ; flaque chaude resserree
out.data.spread = math.radians(F("door_spread", "75"))
S.limit(out, 9.0)
fill = S.area_rect(tuple(V("fill", "-1.8,-1.6,2.3")), DL + Vector((0, 0, 1.3)), 1.6, 1.6, F("fill_e", "70"), (0.55, 0.72, 1.0), name="Remplissage")
fill.data.specular_factor = 0.4
S.limit(fill, 14.0)
# contre-jour froid sur les epaules et le bonnet : detache la silhouette du fourgon sombre
rim = S.area_rect(tuple(V("rim", "-0.9,3.4,2.6")), DL + Vector((0, 0, 1.45)), 1.0, 1.0, F("rim_e", "90"), (0.45, 0.75, 1.0), name="ContreJourRevendeur")
rim.data.specular_factor = 0.8
S.limit(rim, 6.0)
moon = kit.sun(rot=(math.radians(F("moon_el", "62")), 0, math.radians(F("moon_az", "168"))), energy=F("moon_e", "0.08"), color=(0.55, 0.7, 1.0), angle=1.0)

# rebond chaud de la carte sur le visage du revendeur
bo = S.area_rect(gp + (DM.to_3x3() @ Vector((0.05, -0.05, 0.0))), DM @ Vector((0, -0.12, 1.62)), 0.12, 0.12, F("bounce_e", "1.5"), (1.0, 0.8, 0.55), name="Rebond")
S.limit(bo, 1.0)

# ------------------------------------------------------------------ le hall B, a droite : le parking est le sien
m_fac = S.m_perforated("A_Bardage", col=(0.035, 0.04, 0.05), pitch=0.05, r=0.012, metal=0.5)
hb = kit.cube(loc=(110, 104, 10.5), size=(124, 22, 21), material=m_fac, name="HallB")
m_strip = S.emis("A_BandeauHall", S.E["glacier"], F("hall_strip", "14"))
for z in (7.0, 14.0, 20.6):
    kit.cube(loc=(110, 92.9, z), size=(124, 0.2, 0.25), material=m_strip, name="BandeauHall")
kit.cube(loc=(48.1, 104, 20.6), size=(0.2, 22, 0.25), material=m_strip, name="BandeauHallCote")
for k in range(4):
    kit.cube(loc=(56 + k * 9, 92.95, 2.6), size=(6.0, 0.1, 5.2), material=S.emis("A_Quai", S.E["glacier"], F("quai_e", "0.45") * (2.2 if k == 1 else 1.0)), name="Quai")
tb = S.text_obj("HALL B", 6.0, S.emis("A_HallB", (0.55, 0.9, 1.0), F("hallb_e", "10")), font=S.MONO, offset=0.12, name="EnseigneHallB")
tb.location = (78, 92.8, 13.9)
tb.rotation_euler = (math.radians(90), 0, 0)
for k in range(6):
    kit.cube(loc=(55 + k * 18, 100, 22.2), size=(8, 6, 2.4), material=S.m_dark("A_GroupeFroid"), name="GroupeFroid")

# ------------------------------------------------------------------ la vallee
TOW = [(-200, 1150, 0.9), (-640, 2000, 1.0), (-630, 2700, 1.08), (25, 2200, 0.95), (315, 2900, 1.1), (-1400, 3800, 1.15)]
FACE = Vector(V("face", "-420,3200,720"))
S.valley(cam, y0=F("v_y0", "380"), towers=TOW, dome=(FACE.x, FACE.y, 210.0), city=(4200.0, 6200.0, 1100.0),
         face=(tuple(FACE), F("fh", "380"), A("expr", "poli")), slope=False)
# faisceau du dome vers le visage
m_b = S.newmat("A_FaisceauDome")
g = S.G(m_b)
lw = g.node("ShaderNodeLayerWeight")
lw.inputs["Blend"].default_value = 0.35
ox, oy, oz = g.sep(g.obj())
k = g.m("MULTIPLY", g.m("POWER", lw.outputs["Facing"], 3.0), g.mr(oz, -1.0, 1.0, 1.0, 0.25))
g.additive((0.35, 0.75, 1.0), g.m("MULTIPLY", k, F("beam", "0.5")))
m_b.surface_render_method = "BLENDED"
m_b.use_backface_culling = True
zb0, zb1 = -160 + 210 * 0.7 + 60, FACE.z - F("fh", "380") * 0.42
bm_ = kit.cone(loc=(FACE.x, FACE.y, (zb0 + zb1) / 2), r1=6.0, r2=90.0, depth=zb1 - zb0, material=m_b, verts=48, name="FaisceauDome")
bm_.scale = (1.0, 1.0, 1.0)

# ------------------------------------------------------------------ brume locale (cones de lumiere), post
S.hall_fog(F("fog", "0.006"), (-9, -9, -0.2), (16, 16, 10.0), glow=0.0, top=0.4, top_z=(1.0, 9.0), color=(0.75, 0.85, 1.0), aniso=0.55,
           name="BrumeParking")
S.post(bloom=F("bloom", "0.6"), threshold=F("thr", "0.85"), vignette=F("vig", "0.34"), lift=0.55, dispersion=0.002,
       mist=dict(start=F("mist_start", "300"), depth=F("mist_depth", "9000"), color=tuple(V("mist_col", "0.018,0.03,0.05")),
                 amount=F("mist_amt", "0.85"), falloff="LINEAR"))
for nm, p in (("van", VP), ("dealer_head", DM @ Vector((0, 0, 1.7))), ("dealer_feet", DL), ("board", Vector(V("board", "-1.55,3.4,0")) + Vector((0, 0, 0.9))),
              ("face", FACE), ("edge_near", E0), ("edge_far", E0 + U * 60), ("tower", (-200, 1150, -10)), ("lamp", (-0.6, 10.5, 7.6)), ("hallB", (48, 93, 10)), ("sign", (78, 92.8, 13.9))):
    print("SCREEN", nm, cam.scr(p))
if A("dry", "0") != "1":
    S.render()
