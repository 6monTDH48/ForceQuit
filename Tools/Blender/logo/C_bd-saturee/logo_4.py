# Piste 4 « NE RÉPOND PAS » : le logo est la fenêtre d'alerte de RITA, en BD.
# Un panneau papier épais, l'onglet « RITA NE RÉPOND PAS », et un énorme bouton rouge FORCE QUIT qu'on écrase
# (éclat jaune, curseur, panneau fêlé dont un coin s'envole). À côté, un minuscule bouton « Attendre ».
# Nom long testé : FORCE QUIT, sous-titre « RITA ne répond pas » (en anglais : RITA Is Not Responding).
# Aucune fenêtre de système existant : formes et couleurs de l'interface de la direction (planche 04).
#   render.sh logo_4.py logo_4.png                 (fond transparent, ~2400 px de large)
#   render.sh logo_4.py logo_4_apercu.png mode=apercu plate=<fond 1920 x 1080>
import os
import sys
import math
import random
KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "C_bd-saturee"))
import bpy  # noqa: E402
import logo_bd as L  # noqa: E402
from mathutils import Vector  # noqa: E402

st = L.st
A = L.A
sc = L.setup(samples=32)
cam = L.front_camera(dist=40.0, lens=70.0)
L.lights(key=(-0.45, -0.55, -0.7), rim=(1.0, 0.3, -0.45), rim_c=A("rimc", "jaune"))

INK = float(A("ink", "0.065"))
PW, PH = float(A("pw", "8.4")), float(A("ph", "4.1"))      # panneau
PD = float(A("pd", "0.4"))                                  # épaisseur du panneau
root = st.empty("Logo")
panel_f = st.toon("p_face", "blanc", rim=0.0, flat=1.0, dots=0.0, cast=False)
panel_s = st.toon("p_flanc", "blanc", rim=0.0, bias=0.0, cast=False)


# ------------------------------------------------------------------ panneau, coin bas-droit cassé
def corner_cut(w, h, r, cut_a, cut_b, teeth=5, amp=0.13, seed=3):
    """Rectangle arrondi dont le coin bas-droit part : renvoie (panneau, coin) en polygones trigo."""
    rnd = random.Random(seed)
    hw, hh = w / 2, h / 2
    Pa = (cut_a, -hh)
    Pb = (hw, cut_b)
    zig = [Pa]
    for i in range(1, teeth):
        t = i / teeth
        x = Pa[0] + (Pb[0] - Pa[0]) * t
        y = Pa[1] + (Pb[1] - Pa[1]) * t
        nx, ny = -(Pb[1] - Pa[1]), (Pb[0] - Pa[0])
        ln = math.hypot(nx, ny)
        s = (amp if i % 2 else -amp) * rnd.uniform(0.6, 1.2)
        zig.append((x + nx / ln * s, y + ny / ln * s))
    zig.append(Pb)

    def arc(cx, cy, a0, a1, n=7):
        return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    main = [Pb] + arc(hw - r, hh - r, 0.0, math.pi / 2) + arc(-hw + r, hh - r, math.pi / 2, math.pi) + \
        arc(-hw + r, -hh + r, math.pi, 1.5 * math.pi) + zig[:-1]
    piece = list(reversed(zig)) + arc(hw - r, -hh + r, 1.5 * math.pi, 2 * math.pi)
    return st.ccw(main), st.ccw(piece)


CUT_A, CUT_B = float(A("cuta", "2.95")), float(A("cutb", "-1.25"))
P_main, P_corner = corner_cut(PW, PH, 0.45, CUT_A, CUT_B)
panel = L.extrude_obj(L.poly_data(P_main), PD, (panel_f, panel_s), name="Panneau", parent=root, center=False)
L.ink_shell(panel, INK)
corner = L.extrude_obj(L.poly_data(P_corner), PD, (panel_f, panel_s), name="Coin", parent=root)
cc = L.INFO[corner.name]["c"]
corner.location = (cc[0] + float(A("cox", "0.6")), cc[1] + float(A("coy", "-0.55")), 0.6)
corner.rotation_euler = (math.radians(20), math.radians(-28), math.radians(float(A("cor", "-26"))))
L.ink_shell(corner, INK)

# ------------------------------------------------------------------ onglet « RITA NE RÉPOND PAS »
tab_f = st.toon("tab_face", A("tabc", "nuit"), rim=0.0, flat=1.0, dots=0.0, cast=False)
tab_s = st.toon("tab_flanc", A("tabc", "nuit"), rim=1.0, cast=False)
TW, TH = float(A("tw", "5.5")), float(A("th", "0.98"))
tab = L.extrude_obj(L.poly_data(st.rrect(TW, TH, 0.26, n=6)), 0.22, (tab_f, tab_s), name="Onglet", parent=root)
TX, TY = -PW / 2 + TW / 2 - 0.3, PH / 2 - 0.02
tab.location = (TX, TY, 0.22)
tab.rotation_euler = (0, 0, math.radians(float(A("tabr", "2.5"))))
L.ink_shell(tab, INK)
icon = st.empty("Icone", (-TW / 2 + 0.52, 0.0, 0.012), tab)
L.inked("ic_disque", st.ellipse(0, 0, 0.32, 0.32, 40), "cyan", w=0.045, parent=icon)
for sx in (-0.115, 0.115):
    st.shape("ic_oeil", st.ellipse(sx, 0.06, 0.07, 0.09, 20), st.flat("f_blanc", "blanc"), z=0.006, parent=icon)
    st.shape("ic_pupille", st.ellipse(sx, 0.06, 0.032, 0.036, 12), st.flat("f_nuit2", "nuit"), z=0.01, parent=icon)
st.shape("ic_bouche", st.ellipse(0, -0.15, 0.06, 0.075, 16), st.flat("f_bouche", "#6E1840"), z=0.006, parent=icon)
sub = L.flat_text(A("sub", "RITA NE RÉPOND PAS"), float(A("subs", "0.5")), st.flat("sub_txt", A("subc", "blanc")), parent=tab,
                  align="LEFT", name="SousTitre")
bpy.context.view_layer.update()
ys = [v.co.y for v in sub.data.vertices]
xs = [v.co.x for v in sub.data.vertices]
sub.location = (-TW / 2 + 0.98, -(min(ys) + max(ys)) / 2, 0.012)
print("ONGLET texte %.2f / place %.2f" % (max(xs) - min(xs), TW - 1.2))

# ------------------------------------------------------------------ gros bouton FORCE QUIT, écrasé
BW, BH = float(A("bw", "7.3")), float(A("bh", "2.15"))
BY = float(A("by", "-0.05"))
btn_f = st.toon("btn_face", "rouge", rim=0.0, flat=1.0, dots=0.0, cast=False)
btn_s = st.toon("btn_flanc", "rouge", rim=0.0, bias=0.0, cast=False)
BD = 0.34
btn = L.extrude_obj(L.poly_data(st.rrect(BW, BH, 0.62, n=8)), BD, (btn_f, btn_s), name="Bouton", parent=root)
btn.location = (float(A("bx", "0.05")), BY, BD + 0.02)
btn.rotation_euler = (0, 0, math.radians(float(A("btr", "-2"))))
L.ink_shell(btn, INK)
# éclat jaune derrière le bouton, posé sur le panneau
bz = st.empty("EclatBouton", (0.2, BY - 0.04, 0.03), root)
L.inked("eclat_btn", L.burst(n=24, r1=1.0, r0=0.83, sx=BW * 0.61, sy=BH * 0.9, jitter=0.18, seed=5, rot=0.15), "jaune", w=INK, parent=bz)

# texte du bouton : lettres en volume, face blanche, flancs bordeaux tramés
TF = L.face_mat("bt_face", A("txtc", "blanc"), "#FFE3EA", split=-0.17)
TS = st.toon("bt_flanc", "#8E1C45", shade="#6E1840", deep="#4A0F2C", rim=0.0, cast=False)
TSZ = float(A("tsz", "1.16"))
wt, LT, wdt = L.word("FORCE QUIT", size=TSZ, depth=0.18 * TSZ, mats=(TF, TS), spacing=float(A("tsp", "1.02")), parent=btn,
                     name="TitreBouton")
bpy.context.view_layer.update()
capb = max(o.dimensions.y for o in LT)
TZ = float(A("tz", "0.12"))
wt.location = (0.0, -capb * 0.5 + float(A("ty", "0.02")), TZ)
for o in LT:
    L.ink_flat(o, INK * 0.85, z=-TZ + 0.004)
print("BOUTON texte %.2f / bouton %.2f" % (wdt, BW))

# ------------------------------------------------------------------ petit bouton « Attendre »
sw_f = st.toon("att_face", "cyan", rim=0.0, flat=1.0, dots=0.0, cast=False)
sw_s = st.toon("att_flanc", "cyan", rim=0.0, cast=False)
SBW, SBH = 1.55, 0.48
sbtn = L.extrude_obj(L.poly_data(st.rrect(SBW, SBH, 0.2, n=6)), 0.14, (sw_f, sw_s), name="Attendre", parent=root)
sbtn.location = (-PW / 2 + SBW / 2 + 0.45, -PH / 2 + SBH / 2 + 0.3, 0.14 + 0.01)
L.ink_shell(sbtn, INK * 0.7)
at = L.flat_text("Attendre", 0.27, st.flat("att_txt", "nuit"), parent=sbtn, name="AttendreTxt")
L.center_text(at)
at.location = (0.0, 0.0, 0.012)

# ------------------------------------------------------------------ fêlures du panneau (encre), depuis le coin cassé
rnd = random.Random(9)
crk = st.empty("Felures", (0, 0, 0.006), root)
for (p0, ang, ln) in (((CUT_A - 0.05, -PH / 2 + 0.06), 150, 1.25), ((PW / 2 - 0.06, CUT_B + 0.1), 112, 1.05),
                      ((CUT_A - 1.6, -PH / 2 + 0.03), 100, 0.5)):
    pts = [p0]
    a = math.radians(ang)
    for k in range(4):
        a += math.radians(rnd.uniform(-28, 28))
        q = pts[-1]
        pts.append((q[0] + ln / 4 * math.cos(a), q[1] + ln / 4 * math.sin(a)))
    st.shape("felure", st.stroke(pts, 0.075, taper=0.9), st.flat("f_encre", "encre"), parent=crk)

# ------------------------------------------------------------------ curseur qui clique
# pointe juste à droite du T, flèche droite et entière sur le rouge : posée sur le coin cassé (blanc sur blanc,
# en partie cachée par lui), elle se lisait comme un éclat
cur = st.empty("Curseur", (float(A("cux", "2.79")), BY - float(A("cuy", "0.11")), BD + 0.95), root)
arrow = [(0.0, 0.0), (0.0, -1.0), (0.24, -0.78), (0.42, -1.18), (0.6, -1.1), (0.41, -0.72), (0.74, -0.72)]
arrow = [(x * float(A("cus", "0.72")), y * float(A("cus", "0.72"))) for x, y in arrow]
cobj = L.extrude_obj(L.poly_data(arrow), 0.14, (st.toon("cur_face", "blanc", rim=0.0, flat=1.0, dots=0.0, cast=False),
                     st.toon("cur_flanc", "blanc", rim=0.0, cast=False)), name="Fleche", parent=cur, center=False)
L.ink_shell(cobj, INK * 0.75)
cur.rotation_euler = (0, 0, math.radians(float(A("curr", "0"))))
for (a, ln) in ((95, 0.34), (55, 0.36), (15, 0.32)):          # traits de clic hors de la flèche et du T
    aa = math.radians(a)
    p0 = (0.18 * math.cos(aa), 0.18 * math.sin(aa))
    p1 = ((0.18 + ln) * math.cos(aa), (0.18 + ln) * math.sin(aa))
    st.shape("clic", st.stroke([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], 0.08, taper=0.5), st.flat("f_encre", "encre"), z=0.0, parent=cur)

root.rotation_euler = (math.radians(float(A("rx", "-7"))), math.radians(float(A("ry", "10"))), math.radians(float(A("rz", "3"))))
bpy.context.view_layer.update()
# étincelles au point d'impact, éclats de panneau
hit = cur.matrix_world @ Vector((-0.2, 0.2, 0.0))
for (dx, dy, s, sd) in ((-0.75, 0.8, 0.2, 1), (0.9, 0.62, 0.15, 2), (2.3, -0.75, 0.13, 3)):
    st.spark(hit + Vector((dx, dy, 0.6)), size=s, n=4, c="jaune", core="blanc", w=s * 0.1, seed=sd, tilt=0)
for k, (dx, dy, s, sd) in enumerate(((3.35, -1.9, 0.17, 31), (2.75, -2.55, 0.12, 32))):
    L.chunk("eclat_panneau%d" % k, L.shard2d(sd, s), 0.14, panel_f, panel_s, INK * 0.7, parent=root,
            loc=(dx, dy, 0.6), rot=(30, -40, sd * 13))

# ombre portée franche du panneau (nuit profond)
L.sticker([panel, tab], [(INK, "#1B1F3B", (float(A("shx", "0.26")), float(A("shy", "-0.28"))))], gap=0.4, name="Ombre")

if L.APERCU:
    L.fit(box=(0.1, 0.13, 0.9, 0.9))
    if A("plate"):
        L.plate(A("plate"))
    else:
        L.backdrop(A("bg1", "bleu"), A("bg2", "#2563E0"), kind="dots", center=(0.62, 0.45), cells=70.0)
else:
    L.fit(margin=0.03)
L.finish()
