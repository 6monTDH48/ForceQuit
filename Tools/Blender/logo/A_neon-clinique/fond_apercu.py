# fond_apercu : le fond commun des apercus de logo de la direction A « Neon clinique ». L'avenue du hall B a
# hauteur d'oeil, sans RITA ni texte : baies a perte de vue, voyants glacier, brume qui s'illumine au fond,
# caillebotis brillant ou trainent quelques puces dorees et eclats de verre. Le haut de l'image (passerelle et
# plafond, dans l'ombre) recoit le logo. Legere profondeur de champ : le logo reste net par-dessus.
# Rendu : Tools/Blender/render.sh logo/A_neon-clinique/fond_apercu.py fond.png [pct=50 samples=16]
import os
import sys
import math

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
sys.path.insert(0, os.path.join(KIT, "logo", "A_neon-clinique"))
import logo_a as L  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

S = L.S
A, F = L.A, L.F

sc = S.setup(samples=int(A("samples", "48")), exposure=F("exp", "0.1"))
cam = S.Cam((0.0, F("cy", "-1.0"), F("cz", "1.5")), (0.0, 80.0, F("tz", "4.2")), lens=F("lens", "19"))
cam.dof(F("focus", "14.0"), F("fstop", "2.0"))

H = S.Hall(length=260.0, y0=F("y0", "1.0"), avenue=2.4, side_aisles=2, tiers=2, every=16, gap=2.4, ceiling=46.0, strip_z=5.0,
           led=F("led", "16"), lamp_e=F("lamp", "7"), edge_e=F("edge", "5"), under_s=F("under", "0.1"), far_e=F("far", "0.9"),
           y_back=-4.0, avenue_strips=False, hangers=False, far_h=14.0)
H.lights(cam_y=0.0, n_aisle=7, aisle_e=F("aisle_e", "420"), n_gap=9, gap_e=F("gap_e", "5000"), edge_n=6, edge_e=F("edge_l", "60"))
H.gap_bands(n=14, e=F("band_e", "0.8"))

# butin au sol, pres de la camera : puces dorees, eclats de verre (le joueur est deja passe par la)
chip = S.chip_proto("PuceSol", s=1.6)
pts, rots, scl = S.floor_points(int(A("nchip", "70")), 4, (0.3, 4.5, 0.0), (1.6, 3.0), z=0.004, scale=(0.7, 1.3), power=0.8)
kit.scatter(chip, pts, rots, scl, name="PucesSol")
shard = S.shard_proto("EclatSol", s=3.0, seed=2)
pts, rots, scl = S.floor_points(int(A("nshard", "50")), 9, (-0.2, 5.0, 0.0), (1.8, 3.5), z=0.003, scale=(0.6, 1.5), power=0.7)
kit.scatter(shard, pts, rots, scl, name="EclatsSol")
amb = kit.point((0.4, 4.0, 0.25), energy=F("amb_e", "6"), color=(1.0, 0.55, 0.18), radius=0.2)
S.limit(amb, 3.0)

H.fog(density=F("fog", "0.013"), y_start=F("fog_y0", "3"), glow=F("fog_glow", "0.018"), glow_y=(30.0, 220.0), top=F("fog_top", "0.3"))
S.post(bloom=F("bloom", "0.5"), threshold=F("thr", "0.9"), vignette=F("vig", "0.38"), lift=F("lift", "0.6"), dispersion=F("disp", "0.003"))
print("SCREEN vp", cam.scr((0, 300, 1.6)), "passerelle", cam.scr((0, 20, H.z2)))
OUT = kit.out_path()
if A("dry", "0") != "1":
    S.render(OUT)
