# FORCE QUIT - logos de la direction B « Beige 1998 » : fond des apercus (1920 x 1080), sans interface ni main.
# L'allee du hall 1 vue du sol : baies d'ordinateurs beiges, bandes de faux plafond a neons, brume, et RITA geante
# sur son ecran cathodique pendu aux fermes, en haut a droite. Profondeur de champ courte et centre calme :
# c'est le decor de capsule sur lequel on pose chaque logo (post.py apercu / capsule).
#   render.sh logo/B_beige-1998/fond_apercu.py <sortie.png> [samples=32]
import os
import sys
import math
sys.path.insert(0, os.path.join(os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"), "moodboard", "B_beige-1998"))
import style as S  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

A = S.A
sc = S.setup(samples=int(A("samples", "32")))
S.world_office("#B4AD9B", float(A("amb", "0.1")))
sc.eevee.volumetric_end = 220.0

AISLE = 2.6
FACE_Y = float(A("face_y", "36"))
HALL_END = 150.0

S.floor_carpet(-12, HALL_END + 40, 220)
scr_face = S.rita_screen("hd", name="EcranBaieRITA", lines=90, strength=1.3, white_core=0.15)
scr_term = S.rita_screen("terminal", name="EcranBaieTexte", lines=90, strength=1.3, white_core=0.1)
H = S.hall(aisle_half=AISLE, y0=-8.0, y1=HALL_END, rows=2, near=18.0, screens=(scr_face, scr_term), seed=11, roof_z=24.0, strip_z=4.7)
sus = bpy.data.objects.get("Suspentes")
if sus is not None:
    bm = bmesh.new()
    bm.from_mesh(sus.data)
    kill = [v for v in bm.verts if 5.0 < v.co.y < FACE_Y + 1.0 and v.co.x > -2.0]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(sus.data)
    bm.free()

# ------------------------------------------------------------------ RITA geante, en haut a droite
SW = float(A("sw", "14.5"))
root, info = S.crt("EcranGeant", sw=SW, screen=S.rita_screen("hd", name="EcranGeantRITA", lines=150, strength=float(A("face_e", "3.4")), white_core=0.28, vig=0.35),
                   stand=False, depth_k=0.75, bulge=SW * 0.045)
root.location = (float(A("gx", "6.5")), FACE_Y, float(A("gz", "6.4")))
root.rotation_euler = (math.radians(8), 0, math.radians(float(A("gyaw", "-24"))))
bpy.context.view_layer.update()
m_cable = S.flat("CableGeant", "#4A4741", 0.5)
for sx in (-0.32, 0.32):
    p0 = root.matrix_world @ Vector((sx * info["bw"], info["bd"] * 1.5, info["bh"] * 0.96))
    S.poly_curve("Porteur", [tuple(p0), (p0.x * 1.1, p0.y + 2.0, 24.0)], 0.09, m_cable)
fz = root.matrix_world @ Vector((0, -6.0, info["z"]))
GL = kit.area(tuple(fz), tuple(root.matrix_world @ Vector((0, 0, info["z"] - 8.0))), size=SW, energy=float(A("face_light", "3200")), color=S.lin("#8CFF7A"))
GL.data.shape = "RECTANGLE"
GL.data.size = SW
GL.data.size_y = SW * 0.75
GL.data.volume_factor = 0.0          # pas de nappe de brume verte (bord visible devant le visage)
GL.data.use_custom_distance = True
GL.data.cutoff_distance = 70.0
for sx in (-1, 1):
    bt = root.matrix_world @ Vector((sx * info["bw"] * 0.25, 0.0, info["bh"] * 0.5))
    L_ = kit.area((bt.x + sx * 1.6, FACE_Y - 13.0, 4.1), tuple(bt), size=2.0, energy=float(A("bezel_e", "5000")), color=S.lin("#FFE6C0"))
    L_.data.use_shadow = False
    L_.data.use_custom_distance = True
    L_.data.cutoff_distance = 45.0
    L_.data.volume_factor = 0.1

# ------------------------------------------------------------------ lumiere, brume
kit.sun(rot=(math.radians(6), math.radians(-5), 0), energy=float(A("sun", "1.8")), color=S.lin("#FFF4DE"), angle=30)
for k in range(7):
    S.lamp_bar((0, -4.0 + k * 6.0, 4.6), 2.0, float(A("aisle_e", "200")), "neon")
S.haze(float(A("haze", "0.004")), center=(0, 8 + HALL_END / 2, 11), size=(110, HALL_END + 30, 22), top=(3.0, 20.0, 0.45), anis=0.35)
lv = bpy.data.materials.get("GrilleNeon")
if lv is not None:
    b_ = lv.node_tree.nodes.get("Principled BSDF")
    b_.inputs["Metallic"].default_value = 0.15
    b_.inputs["Roughness"].default_value = 0.5

# ------------------------------------------------------------------ camera : dans l'allee, a hauteur d'homme, focale courte
cam = S.Cam((float(A("cx", "-0.5")), float(A("cy", "-6.0")), float(A("cz", "1.55"))), (float(A("tx", "0.9")), 30.0, float(A("tz", "5.2"))), lens=float(A("lens", "21")))
cam.ob.data.dof.use_dof = True
cam.ob.data.dof.focus_distance = float(A("focus", "3.0"))
cam.ob.data.dof.aperture_fstop = float(A("fstop", "1.0"))
print("SCREEN visage", cam.scr(root.matrix_world @ Vector((0, 0, info["z"]))))
S.post(bloom=0.5, threshold=0.9, vignette=0.28, mist=dict(start=20.0, depth=150.0, color=S.lin("#DCD3BD"), amount=float(A("mist", "0.55"))))
S.finish()
