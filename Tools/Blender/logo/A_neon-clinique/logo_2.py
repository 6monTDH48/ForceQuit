# logo_2 « TOUCHES » : un morceau de clavier beige arrache du clavier du joueur. Deux rangees decalees comme sur un
# vrai clavier : F O R C E, puis Q U I T et une large touche Entree « RITA » en verre bleu nuit, legende
# lumineuse. Nom teste : FORCE QUIT RITA (la touche Entree valide l'arret de RITA).
# Le bord gauche est casse net, une touche du haut a saute (on voit l'interrupteur et sa tige ambre), Echap et F4
# s'envolent, des etincelles et des puces dorees jaillissent du coin qui vient de frapper une baie.
# Le clavier est la seule matiere chaude du jeu ; le glacier passe entre les touches (retroeclairage du plateau).
# Legendes : DejaVu Sans Mono (licence libre Bitstream Vera / DejaVu), epaissie par dilatation (L.bold_text_mesh : la
# graisse « offset » de Blender trouait le R), projetee dans la cuvette des touches.
# Rendu : Tools/Blender/render.sh logo/A_neon-clinique/logo_2.py sortie.png [pct=50 samples=16]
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
A, F = L.A, L.F

sc = L.setup(res=(2400, 1350), samples=int(A("samples", "64")), exposure=F("exp", "0.0"))
UK = 0.01905   # pas d'une touche
GAPK = 0.0009  # jour entre touches

# ------------------------------------------------------------------ materiaux
m_cap = S.m_simple("A_ToucheBeige", (0.70, 0.58, 0.40), 0.4, sss=0.05, spec=0.5)
m_leg = S.m_simple("A_LegendeEncre", (0.011, 0.012, 0.016), 0.7)
m_rita = S.newmat("A_ToucheRita")
g = S.G(m_rita)
b = g.principled()
b.inputs["Base Color"].default_value = (0.012, 0.07, 0.16, 1)
b.inputs["Roughness"].default_value = 0.22
b.inputs["Coat Weight"].default_value = 0.8
b.inputs["Coat Roughness"].default_value = 0.06
b.inputs["Subsurface Weight"].default_value = 0.2
b.inputs["Emission Color"].default_value = (0.06, 0.42, 1.0, 1)
b.inputs["Emission Strength"].default_value = F("rita_e", "0.55")
m_rleg = S.emis("A_LegendeRita", (0.55, 0.9, 1.0), F("rleg_e", "9"))
m_deck = S.m_paint("A_Plateau", col=(0.028, 0.033, 0.044), rough=0.38, metal=0.3, coat=0.3, coat_r=0.1)
m_break = S.m_simple("A_Cassure", (0.07, 0.075, 0.085), 0.7)
m_glow = S.m_perforated("A_PlaqueRetroeclairee", col=(0.03, 0.036, 0.048), pitch=F("perf_p", "0.00145"), r=F("perf_r", "0.00042"),
                        rough=0.35, metal=0.6, glow=(0.08, 0.5, 1.0), glow_s=F("under_e", "6"), coat=0.3)
m_house = S.m_simple("A_Interrupteur", (0.035, 0.038, 0.045), 0.45)
m_stem = S.emis("A_TigeAmbre", (1.0, 0.36, 0.04), F("stem_e", "2.2"))


# ------------------------------------------------------------------ touche sculptee


def rrect(w, d, r, k=4):
    pts = []
    for (qx, qy, a0) in ((w / 2 - r, -d / 2 + r, -90), (w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k)
            pts.append((qx + r * math.cos(a), qy + r * math.sin(a)))
    return pts


def dish_z(x, y, tw, td, h, dish):
    rho2 = min(1.0, (2 * x / tw) ** 2 * 0.65 + (2 * y / td) ** 2 * 0.35)
    return h - dish * (1.0 - rho2)


def keycap(name, wu, hu=1.0, h=0.0112, mat=None, taper=0.0017, dish=0.0006, k=4, J=6):
    """Touche OEM : anneaux de rectangles arrondis du pied au sommet (flancs en depouille, arete du dessus adoucie),
    puis cuvette spherique en anneaux concentriques. Repere : centre du pied a l'origine, dessus vers +Z."""
    w = wu * UK - GAPK
    d = hu * UK - GAPK
    prof = [(0.0, 0.0, 0.0011), (0.0002, 0.08, 0.0012), (0.82, 0.83, 0.0019), (0.96, 0.955, 0.0022), (1.0, 1.0, 0.0024)]
    bm = bmesh.new()
    rings = []
    for (ti, tz, r) in prof:
        ins = taper * ti + (0.0009 if tz >= 1.0 else (0.00035 if tz > 0.95 else 0.0))
        insy = ins * 1.25
        pts = rrect(w - 2 * ins, d - 2 * insy, r, k)
        rings.append([bm.verts.new((x, y, h * tz)) for (x, y) in pts])
    tw = w - 2 * (taper + 0.0009)
    td = d - 2 * (taper + 0.0009) * 1.25
    top = rings[-1]
    for j in range(1, J):
        sj = 1.0 - j / J
        ring = []
        for v in top:
            x, y = v.co.x * sj, v.co.y * sj
            ring.append(bm.verts.new((x, y, dish_z(x, y, tw, td, h, dish))))
        rings.append(ring)
    n = len(rings[0])
    for ra, rb in zip(rings[:-1], rings[1:]):
        for i in range(n):
            bm.faces.new((ra[i], ra[(i + 1) % n], rb[(i + 1) % n], rb[i]))
    c = bm.verts.new((0, 0, h - dish))
    last = rings[-1]
    for i in range(n):
        bm.faces.new((last[i], last[(i + 1) % n], c))
    bm.faces.new(list(reversed(rings[0])))
    for f in bm.faces:
        f.smooth = True
    o = S.mesh_obj(name, bm, [mat or m_cap])
    o["tw"], o["td"], o["h"], o["dish"] = tw, td, h, dish
    return o


def legend(key, body, size, mat, dx=0.0, dy=0.0, font=None, bold=0.05, spacing=1.0):
    """Legende posee dans la cuvette : texte converti en maillage, chaque sommet projete sur la surface."""
    t = L.bold_text_mesh(body, size, mat, font=font or S.MONO, bold=bold, spacing=spacing, name="Leg_" + body)
    me = t.data
    tw, td, h, dish = key["tw"], key["td"], key["h"], key["dish"]
    bpy.context.view_layer.update()
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    cx_, cy_ = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for v in me.vertices:
        x, y = v.co.x - cx_ + dx, v.co.y - cy_ + dy
        v.co = (x, y, dish_z(x, y, tw, td, key["h"], dish) + 0.00012)
    t.parent = key
    return t


def poly_mesh(name, polys, z, mat, parent=None):
    bm = bmesh.new()
    for pts in polys:
        vs = [bm.verts.new((x, y, z)) for (x, y) in pts]
        bm.faces.new(vs)
    o = S.mesh_obj(name, bm, [mat])
    if parent is not None:
        o.parent = parent
    return o


def enter_arrow(key, cx, cy, s, mat):
    """Fleche de la touche Entree (trait vertical, retour a gauche, pointe), en geometrie : aucune police."""
    aw = s * 0.17
    x1, y1 = cx + s * 0.42, cy + s * 0.45
    y0 = cy - s * 0.2
    head = s * 0.34
    x0 = cx - s * 0.55
    polys = [
        [(x1 - aw, y0 - aw / 2), (x1, y0 - aw / 2), (x1, y1), (x1 - aw, y1)],
        [(x0 + head * 0.9, y0 - aw / 2), (x1, y0 - aw / 2), (x1, y0 + aw / 2), (x0 + head * 0.9, y0 + aw / 2)],
        [(x0, y0), (x0 + head, y0 - head * 0.62), (x0 + head, y0 + head * 0.62)],
    ]
    tw, td, dish = key["tw"], key["td"], key["dish"]
    o = poly_mesh("FlecheEntree", polys, 0.0, mat, parent=key)
    for v in o.data.vertices:
        v.co.z = dish_z(v.co.x, v.co.y, tw, td, key["h"], dish) + 0.00014
    return o


# ------------------------------------------------------------------ le morceau de clavier
KB = S.empty("MorceauClavier")
ROT = F("kb_rot", "8")
KB.rotation_euler = (math.radians(F("kb_tilt", "0")), 0, math.radians(ROT))
Z0 = 0.0035  # pied des touches au-dessus du plateau

row1 = list("FORCE")
row2 = list("QUIT")
keys = []
for i, ch in enumerate(row1):
    k_ = keycap("Touche_" + ch, 1.0)
    k_.location = ((i + 0.5) * UK, 0.5 * UK, Z0)
    keys.append((k_, ch))
for i, ch in enumerate(row2):
    k_ = keycap("Touche_" + ch, 1.0)
    k_.location = (0.25 * UK + (i + 0.5) * UK, -0.5 * UK, Z0)
    keys.append((k_, ch))
for k_, ch in keys:
    k_.parent = KB
    legend(k_, ch, F("leg_size", "0.0128"), m_leg, bold=F("leg_bold", "0.035"))
# touche Entree RITA (2,25 unites)
ent = keycap("Touche_Entree", 2.25, mat=m_rita)
ent.location = (0.25 * UK + 4 * UK + 1.125 * UK, -0.5 * UK, Z0)
ent.parent = KB
legend(ent, "RITA", F("rita_size", "0.0102"), m_rleg, dx=-0.0062, bold=F("rita_bold", "0.035"), spacing=1.0)
enter_arrow(ent, 0.0132, -0.0002, F("arrow_s", "0.0092"), m_rleg)
# interrupteur nu a la place de la touche qui a saute
SX, SY = 5.5 * UK, 0.5 * UK
bm = bmesh.new()
S.bm_box(bm, (0, 0, 0.0025), (0.0145, 0.0145, 0.005), 0, top_scale=(0.93, 0.93))
S.bm_box(bm, (0, 0, 0.0062), (0.0058, 0.0058, 0.0026), 0)
sw = S.mesh_obj("Interrupteur", bm, [m_house])
sw.location = (SX, SY, 0.0)
sw.parent = KB
S.bevel(sw, 0.0004, 2)
bm = bmesh.new()
S.bm_box(bm, (0, 0, 0.0088), (0.0042, 0.00125, 0.004), 0)
S.bm_box(bm, (0, 0, 0.0088), (0.00125, 0.0042, 0.004), 0)
st = S.mesh_obj("TigeCroix", bm, [m_stem])
st.location = (SX, SY, 0.0)
st.parent = KB

# plateau : bord gauche casse en dents de scie, retroeclairage glacier entre les touches
rr = random.Random(int(A("jag_seed", "3")))
xr, yb_, yt_ = 6.5 * UK + 0.0042, -1.0 * UK - 0.0048, 1.0 * UK + 0.0048
left = []
n = 9
for k in range(n + 1):
    y = yt_ - (yt_ - yb_) * k / n
    left.append((-0.0045 + rr.uniform(-0.0034, 0.0022) - (0.0012 if k % 2 else 0.0), y))
outline = [(xr - 0.004, yb_), (xr, yb_ + 0.004), (xr, yt_ - 0.004), (xr - 0.004, yt_)] + left
deck_o = L.to_mesh(L.curve_obj("Plateau", [G.orient(outline)], 0.0065, scale=1.0))
deck_o.location = (0, 0, -0.00325)
deck_o.parent = KB
L.assign_by_normal(deck_o, [m_deck, m_deck, m_deck])
for p in deck_o.data.polygons:
    c = p.center
    if c.x < 0.0005 and abs(p.normal.z) < 0.7:
        p.material_index = 2
deck_o.data.materials[2] = m_break
inner = [(0.0006 + 0.0012, yb_ + 0.0026), (xr - 0.0026, yb_ + 0.0026), (xr - 0.0026, yt_ - 0.0026), (0.0018, yt_ - 0.0026)]
gl = poly_mesh("Retroeclairage", [G.orient(inner)], 0.00025, m_glow, parent=KB)

bpy.context.view_layer.update()
CEN = KB.matrix_world @ Vector((3.25 * UK, 0.0, 0.0))

# ------------------------------------------------------------------ touches qui s'envolent, eclats, etincelles


def flying(label, wu, pos, rot, size=1.0):
    k_ = keycap("Vol_" + label, wu)
    legend(k_, label, min(F("fly_leg", "0.0068"), 0.0118 / (0.62 * len(label))), m_leg, bold=0.035)
    k_.matrix_world = Matrix.Translation(pos) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Scale(size, 4)
    # tige ambre arrachee sous la touche
    return k_


W = lambda x, y, z: KB.matrix_world @ Vector((x * UK, y * UK, z))  # noqa: E731
flying("Échap", 1.0, W(F("e1x", "5.95"), F("e1y", "1.3"), F("e1z", "0.02")), (math.radians(-18), math.radians(16), math.radians(18)))
flying("F4", 1.0, W(F("e2x", "7.3"), F("e2y", "1.55"), F("e2z", "0.028")), (math.radians(22), math.radians(-20), math.radians(-30)), 0.92)

# coin qui vient de frapper : etincelles ambrees, puces dorees, eclats de plastique beige
P = W(6.62, -1.18, 0.006)
axis = (KB.matrix_world.to_3x3() @ Vector((F("sax", "0.8"), F("say", "-0.75"), F("saz", "0.9")))).normalized()
L.sparks(P, axis, Vector((0, 0, 1)), scale=F("sp_scale", "0.055"), n=int(A("nsp", "120")), cone=F("cone", "65"), reach=F("reach", "0.7"),
         seed=5, thick=F("sthick", "3.2"), length=F("slen", "1.8"), hot=F("sp_hot", "18"), warm=F("sp_warm", "9"), ntrails=0, grav=0.25)
chip = S.chip_proto("PuceVol", s=F("chip_s", "0.32"))
pts, rots, scl = S.burst_points(P, axis, Vector((0, 0, 1)), int(A("nchip", "12")), seed=8, cone=90.0, frac=0.8, dmin=0.006,
                                dmax=F("chip_reach", "0.026"), scale=(0.6, 1.2), grav=1.5)
kit.scatter(chip, pts, rots, scl, name="PucesVol")
frag = [S.shard_proto("EclatBeige%d" % k, s=0.55, seed=k + 20, mat=m_cap) for k in range(3)]
for k, fr in enumerate(frag):
    pp = Vector((rr.uniform(-0.002, 0.002), 0, 0))
    Pl = KB.matrix_world @ Vector((-0.006, rr.uniform(-0.8, 0.8) * UK, 0.004))
    pts, rots, scl = S.burst_points(Pl, (KB.matrix_world.to_3x3() @ Vector((-1, 0, 0.6))).normalized(), Vector((0, 0, 1)), 4,
                                    seed=60 + k, cone=110.0, dmin=0.004, dmax=0.03, scale=(0.6, 1.4), grav=2.0)
    kit.scatter(fr, pts, rots, scl, name="EclatsBeige%d" % k)

# ------------------------------------------------------------------ camera et lumieres
cam = S.Cam(CEN + Vector((F("camx", "0.02"), F("camy", "-0.2"), F("camz", "0.42"))), CEN + Vector((0.0, 0.0, F("tz", "0.004"))),
            lens=F("lens", "70"))
key = S.area_rect(CEN + Vector((-0.25, -0.3, 0.45)), CEN, 0.35, 0.35, F("key_e", "5"), (0.86, 0.92, 1.0), name="Cle")
S.area_rect(CEN + Vector((0.05, 0.35, 0.18)), CEN, 0.4, 0.08, F("rim_e", "7"), (0.32, 0.7, 1.0), name="ContreJour")
S.area_rect(CEN + Vector((0.4, -0.05, 0.12)), CEN, 0.2, 0.2, F("side_e", "3"), (0.4, 0.68, 1.0), name="Lateral")
fill = S.area_rect(CEN + Vector((0.0, -0.4, 0.05)), CEN, 0.5, 0.1, F("fill_e", "1.2"), (0.6, 0.72, 0.9), name="Debouche")
amb = kit.point(P + Vector((0.006, -0.008, 0.01)), energy=F("amb_e", "0.35"), color=(1.0, 0.5, 0.12), radius=0.004)
S.limit(amb, 0.15)
for i in range(4):
    lt = kit.point(KB.matrix_world @ Vector(((0.9 + i * 1.5) * UK, 0.0, 0.0015)), energy=F("glow_e", "0.05"), color=(0.25, 0.7, 1.0), radius=0.003)
    lt.data.use_shadow = False
    S.limit(lt, 0.05)

print("SCREEN centre", cam.scr(CEN), "gauche", cam.scr(W(-0.3, 0, 0)), "droite", cam.scr(W(6.6, 0, 0)), "vol", cam.scr(W(7.3, 1.55, 0.028)))
OUT = kit.out_path()
if A("dry", "0") != "1":
    L.render_logo(OUT)
