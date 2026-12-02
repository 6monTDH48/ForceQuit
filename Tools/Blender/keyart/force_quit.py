# FORCE QUIT - key art
# Un coup de clavier de bureau dans une baie de serveurs, sous le visage geant de RITA qui supplie.
# Rendu : keyart/tools/render.sh scenes/force_quit.py sortie.png [pct=50 samples=16] [comp=A|B|C]
import os
import sys
import math
import random
import time

sys.path.insert(0, os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender"))
import kit
import bpy
import bmesh
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
A = kit.arg
COMP = A("comp", "A")  # A = composition retenue ; B et C = esquisses ecartees
MONO = kit.FONTS + "/DejaVuSansMono.woff2"

sc = kit.setup(res=(1920, 1080), samples=64, look=A("look", "AgX - Punchy"), exposure=float(A("exp", "0.2")))
ee = sc.eevee
try:
    # en pleine resolution le pool d'ombres par defaut deborde (2450/2048 pages) : des ombres sautent
    ee.shadow_pool_size = A("shadow_pool", "1024")
except Exception as _e:
    print("shadow_pool", _e)
ee.volumetric_end = float(A("vend", "470"))
ee.volumetric_tile_size = A("vtile", "4")
try:
    ee.clamp_surface_indirect = 10.0
except Exception:
    pass
kit.world_gradient(top=(0.002, 0.004, 0.008), horizon=(0.003, 0.006, 0.01), bottom=(0.001, 0.001, 0.002), strength=1.0)


# ------------------------------------------------------------------ outils

def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


class G:
    """Petit constructeur de nœuds de shader."""

    def __init__(self, m):
        self.nt = m.node_tree
        self.nt.nodes.clear()

    def node(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.nt.links.new(a, b)

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
            return
        if v is None:
            return
        dv = sock.default_value
        try:
            n = len(dv)
            if isinstance(v, (int, float)):
                v = (v,) * n
            elif len(v) == 3 and n == 4:
                v = tuple(v) + (1.0,)
        except TypeError:
            pass
        sock.default_value = v

    def m(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs[0]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def comb(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        self.put(n.inputs[0], x)
        self.put(n.inputs[1], y)
        self.put(n.inputs[2], z)
        return n.outputs[0]

    def wn(self, v):
        n = self.node("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        self.put(n.inputs["Vector"], v)
        return n.outputs["Value"]

    def mixc(self, f, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA")
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, f, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        self.put(n.inputs[0], f)
        self.put(n.inputs[2], a)
        self.put(n.inputs[3], b)
        return n.outputs[0]

    def out(self):
        return self.node("ShaderNodeOutputMaterial")

    def pos(self):
        return self.node("ShaderNodeNewGeometry").outputs["Position"]

    def obj(self):
        return self.node("ShaderNodeTexCoord").outputs["Object"]


def bm_box(bm, c, s, mat=0, top_scale=(1.0, 1.0)):
    cx, cy, cz = c
    hx, hy, hz = s[0] / 2.0, s[1] / 2.0, s[2] / 2.0
    vs = []
    for level in (0, 1):
        z = cz - hz if level == 0 else cz + hz
        kx, ky = (1.0, 1.0) if level == 0 else top_scale
        for (dx, dy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new((cx + dx * hx * kx, cy + dy * hy * ky, z)))
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new([vs[i] for i in idx])
        f.material_index = mat
    return vs


def mesh_obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mt in mats:
        me.materials.append(mt)
    return link(bpy.data.objects.new(name, me))


def bevel(ob, width, segs=2, angle=35.0, harden=True):
    md = ob.modifiers.new("Bevel", "BEVEL")
    md.width = width
    md.segments = segs
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angle)
    md.harden_normals = harden
    for p in ob.data.polygons:
        p.use_smooth = True
    return md


def frame_matrix(origin, xaxis, zhint):
    X = Vector(xaxis).normalized()
    Z = Vector(zhint)
    Z = (Z - X * Z.dot(X)).normalized()
    Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    return Matrix.Translation(Vector(origin)) @ M


def poly_curve(name, pts, bevel_d, mat, radii=None, closed=False, parent=None, res=2):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel_d
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
        if radii is not None:
            sp.points[i].radius = radii[i]
    sp.use_cyclic_u = closed
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    if parent is not None:
        o.parent = parent
    return o


def multi_curve(name, splines, bevel_d, mat, parent=None, res=1):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel_d
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    for pts in splines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            r = p[3] if len(p) > 3 else 1.0
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
            sp.points[i].radius = r
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    if parent is not None:
        o.parent = parent
    return o


def text_obj(body, size, mat, font=None, align="CENTER", extrude=0.0, offset=0.0, name="Txt", spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font or kit.INTER, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.offset = offset
    cu.space_character = spacing
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def emis(name, color, strength, blended=False):
    m = bpy.data.materials.new(name)
    g = G(m)
    out = g.out()
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], color)
    e.inputs["Strength"].default_value = strength
    if blended:
        tr = g.node("ShaderNodeBsdfTransparent")
        ad = g.node("ShaderNodeAddShader")
        g.link(tr.outputs[0], ad.inputs[0])
        g.link(e.outputs[0], ad.inputs[1])
        g.link(ad.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
    else:
        g.link(e.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ compositions

PRESETS = {
    # A : perspective centrale, visage au bout de l'allee, impact a droite
    "A": dict(cam=(float(A("cx", "0.5")), float(A("cy", "1.0")), float(A("cz", "1.25"))),
              tgt=(float(A("tx", "2.55")), 40.0, float(A("tz", "8.9"))), lens=float(A("lens", "17")), roll=float(A("roll", "0")),
              yi=float(A("yi", "2.0")), pz=float(A("pz", "1.36")), face=(float(A("fx", "0.45")), float(A("fy", "0.65")), float(A("fd", "95"))),
              face_h=float(A("fh", "55")), pitch=None,
              counter=(float(A("ctx", "0.462")), float(A("cty", "0.478")), float(A("ctd", "13"))), title=(float(A("tlx", "0.26")), float(A("tly", "0.30"))),
              kb_hold=(float(A("khx", "0.88")), float(A("khy", "0.15")), float(A("khd", "1.0")))),
    # B : contre-plongee au ras du sol, le visage domine tout
    "B": dict(cam=(-0.6, 1.2, 0.3), tgt=(1.4, 6.8, 4.6), lens=16.0, roll=5.0,
              yi=3.15, pz=1.45, face=(0.46, 0.73, 45.0), face_h=34.0, pitch=22.0,
              counter=(0.17, 0.62, 10.0), title=(0.3, 0.88), kb_hold=(0.9, -0.1, 0.35)),
    # C : trois-quarts, l'allee fuit a gauche, impact au premier plan a droite
    "C": dict(cam=(0.38, 2.05, 1.2), tgt=(4.2, 11.4, 3.0), lens=20.0, roll=-3.0,
              yi=3.05, pz=1.28, face=(0.47, 0.66, 58.0), face_h=32.0, pitch=10.0,
              counter=(0.22, 0.58, 12.0), title=(0.27, 0.87), kb_hold=(0.95, -0.15, 0.32)),
}
PR = PRESETS[COMP]

# camera d'abord : le reste se place en coordonnees d'ecran
cam = kit.camera(PR["cam"], PR["tgt"], lens=PR["lens"])
cam.data.clip_start = 0.02
if PR["roll"]:
    q = cam.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(PR["roll"]))
    cam.rotation_euler = q.to_euler()
bpy.context.view_layer.update()
CM = cam.matrix_world.copy()
C = CM.translation.copy()
CX = (CM.to_3x3() @ Vector((1, 0, 0))).normalized()
CY = (CM.to_3x3() @ Vector((0, 1, 0))).normalized()
CZ = (CM.to_3x3() @ Vector((0, 0, 1))).normalized()
TANH = 18.0 / PR["lens"]
TANV = TANH * 1080.0 / 1920.0


def from_screen(sx, sy, depth):
    return C + depth * (-CZ + CX * (2 * sx - 1) * TANH + CY * (2 * sy - 1) * TANV)


def scr(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return (round(v.x, 3), round(v.y, 3), round(v.z, 2))


# ------------------------------------------------------------------ materiaux

M_BODY = kit.mat("RackBody", (0.010, 0.011, 0.014), 0.5, metal=0.3)
M_FRAME = kit.mat("RackFrame", (0.018, 0.02, 0.024), 0.3, metal=0.75)
M_HANDLE = kit.mat("RackHandle", (0.55, 0.6, 0.66), 0.2, metal=1.0)
M_LABEL = kit.mat("RackLabel", (0.5, 0.6, 0.7), 0.5, emission=(0.55, 0.8, 1.0), strength=1.2)


def mat_rack_front(led_s=14.0, bar_s=3.0):
    m = bpy.data.materials.new("RackFront")
    g = G(m)
    out = g.out()
    b = g.node("ShaderNodeBsdfPrincipled")
    g.link(b.outputs[0], out.inputs["Surface"])
    ox, oy, oz = g.sep(g.obj())
    wx, wy, wz = g.sep(g.pos())
    U = 0.0889
    uz = g.m("DIVIDE", oz, U)
    row = g.m("FLOOR", uz)
    fz = g.m("FRACT", uz)
    rid = g.m("FLOOR", g.m("DIVIDE", g.m("ADD", wy, 500.0), 0.6))
    side = g.m("ROUND", g.m("DIVIDE", wx, 2.3))
    ly = g.m("DIVIDE", g.m("ADD", oy, 0.3), 0.02)
    col = g.m("FLOOR", ly)
    fy = g.m("FRACT", ly)
    dy = g.m("ABSOLUTE", g.m("SUBTRACT", fy, 0.5))
    dz = g.m("ABSOLUTE", g.m("SUBTRACT", fz, 0.5))
    dot = g.m("MULTIPLY", g.m("LESS_THAN", dy, 0.24), g.m("LESS_THAN", dz, 0.09))
    zone = g.m("MULTIPLY", g.m("LESS_THAN", oy, -0.06), g.m("GREATER_THAN", oy, -0.2))
    r1 = g.wn(g.comb(row, g.m("ADD", col, g.m("MULTIPLY", side, 31.0)), rid))
    on = g.m("GREATER_THAN", r1, float(A("ledon", "0.55")))
    led = g.m("MULTIPLY", g.m("MULTIPLY", dot, zone), on)
    r2 = g.wn(g.comb(g.m("ADD", row, 0.5), g.m("ADD", rid, 0.37), g.m("ADD", side, 3.1)))
    hasbar = g.m("GREATER_THAN", r2, 0.68)
    barz = g.m("LESS_THAN", dz, 0.06)
    bary = g.m("MULTIPLY", g.m("GREATER_THAN", oy, -0.02), g.m("LESS_THAN", oy, 0.19))
    bar = g.m("MULTIPLY", g.m("MULTIPLY", hasbar, barz), bary)
    r3 = g.wn(g.comb(rid, side, 7.7))
    rackb = g.m("ADD", r3, 0.45)
    emi = g.m("ADD", g.m("MULTIPLY", led, led_s), g.m("MULTIPLY", bar, bar_s))
    emi = g.m("MULTIPLY", emi, rackb)
    white = g.m("GREATER_THAN", r1, 0.88)
    g.put(b.inputs["Emission Color"], g.mixc(white, (0.10, 0.42, 1.0), (0.7, 0.88, 1.0)))
    g.put(b.inputs["Emission Strength"], emi)
    groove = g.m("LESS_THAN", fz, 0.07)
    g.put(b.inputs["Base Color"], g.mixc(groove, (0.02, 0.022, 0.026), (0.003, 0.003, 0.004)))
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.03
    return m


def mat_grating():
    m = bpy.data.materials.new("Grating")
    g = G(m)
    out = g.out()
    b = g.node("ShaderNodeBsdfPrincipled")
    g.link(b.outputs[0], out.inputs["Surface"])
    wx, wy, wz = g.sep(g.pos())
    gx = g.m("FRACT", g.m("DIVIDE", wx, 0.035))
    gy = g.m("FRACT", g.m("DIVIDE", wy, 0.09))
    bar = g.m("MAXIMUM", g.m("LESS_THAN", gx, 0.24), g.m("LESS_THAN", gy, 0.1))
    tx = g.m("FRACT", g.m("DIVIDE", wx, 0.6))
    ty = g.m("FRACT", g.m("DIVIDE", wy, 0.6))
    seam = g.m("MAXIMUM", g.m("LESS_THAN", tx, 0.012), g.m("LESS_THAN", ty, 0.012))
    col = g.mixc(bar, (0.003, 0.0035, 0.004), (0.045, 0.05, 0.056))
    col = g.mixc(seam, col, (0.0015, 0.0015, 0.0015))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Metallic"], g.m("MULTIPLY", bar, 0.85))
    g.put(b.inputs["Roughness"], g.mixf(bar, 0.75, 0.28))
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.004
    g.put(bp.inputs["Height"], bar)
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


M_FRONT = mat_rack_front(float(A("led", "22")), float(A("bar", "5")))
M_FLOOR = mat_grating()
M_DARK = kit.mat("DarkMetal", (0.012, 0.013, 0.016), 0.4, metal=0.8)
M_TRAY = kit.mat("Tray", (0.05, 0.055, 0.06), 0.35, metal=0.9)
M_CABLE = kit.mat("Cable", (0.008, 0.009, 0.011), 0.45)
M_CABLE_B = kit.mat("CableBlue", (0.01, 0.06, 0.12), 0.4)
M_PIPE = kit.mat("Pipe", (0.12, 0.15, 0.18), 0.3, metal=0.9)
M_LAMP = emis("Lamp", (0.72, 0.87, 1.0), float(A("lamp", "2.5")))
M_PULSE = emis("Pulse", (0.35, 0.95, 1.0), 40.0)

# ------------------------------------------------------------------ hall : baies

def make_rack():
    bm = bmesh.new()
    D, W, H = 1.1, 0.6, 2.5
    fw = 0.045
    bm_box(bm, (-D / 2 - 0.012, 0, H / 2 + 0.02), (D - 0.03, W - 0.008, H - 0.04), 0)
    bm_box(bm, (-D / 2, 0, 0.025), (D - 0.08, W - 0.07, 0.05), 0)
    bm_box(bm, (-D / 2 - 0.012, 0, H + 0.01), (D - 0.1, W - 0.08, 0.02), 0)
    bm_box(bm, (-0.012, -W / 2 + fw / 2 + 0.004, H / 2 + 0.02), (0.024, fw, H - 0.04), 1)
    bm_box(bm, (-0.012, W / 2 - fw / 2 - 0.004, H / 2 + 0.02), (0.024, fw, H - 0.04), 1)
    bm_box(bm, (-0.012, 0, H - 0.05), (0.024, W - 0.008, 0.06), 1)
    bm_box(bm, (-0.012, 0, 0.11), (0.024, W - 0.008, 0.12), 1)
    zb, zt = 0.17, H - 0.08
    bm_box(bm, (-0.028, 0, (zb + zt) / 2), (0.02, W - 2 * fw - 0.012, zt - zb), 2)
    bm_box(bm, (0.006, W / 2 - 0.026, 1.3), (0.012, 0.014, 0.3), 3)
    bm_box(bm, (0.0015, -0.12, H - 0.05), (0.003, 0.16, 0.026), 4)
    ob = mesh_obj("RackProto", bm, [M_BODY, M_FRAME, M_FRONT, M_HANDLE, M_LABEL])
    bevel(ob, 0.006, 2, 35)
    kit.apply_mods(ob)
    return ob


RACK = make_rack()
DOOR_HALF_W = (0.6 - 2 * 0.045 - 0.012) / 2.0
DOOR_ZB, DOOR_ZT = 0.17, 2.42


def row_ys(y0, y1, every=18, gap=2.4):
    ys, y, i = [], y0, 0
    while y < y1:
        ys.append(y + 0.3)
        y += 0.6
        i += 1
        if every and i % every == 0:
            y += gap
    return ys


HALL_END = float(A("hall", "450"))
YS = row_ys(-6.0, HALL_END)
# allees transversales : une toutes les 18 baies (centre de chaque trou de 2,4 m)
GAPS = [YS[i] + 0.3 + 1.2 for i in range(17, len(YS) - 1, 18)]
# baie frappee : rangee droite (face vers -X), la plus proche de yi
YI = min(YS, key=lambda y: abs(y - PR["yi"]))
pts, rots = [], []
PITCH = 4.65
for k in range(3):
    for side in (-1, 1):
        # rangee qui donne sur l'allee k (face vers l'axe de l'allee)
        xf = side * (1.2 + k * PITCH)
        xb = side * (3.45 + k * PITCH)
        for y in YS:
            if k == 0 and side == 1 and abs(y - YI) < 1e-6:
                continue
            pts.append((xf, y, 0.0))
            rots.append((0.0, 0.0, 0.0 if side < 0 else math.pi))
            pts.append((xb, y, 0.0))
            rots.append((0.0, 0.0, math.pi if side < 0 else 0.0))
kit.scatter(RACK, pts, rots, None, name="Racks")
HIT = kit.instance(RACK, (1.2, YI, 0.0), rot=(0, 0, math.pi), name="HitRack")
print("RACKS", len(pts), "YI", YI)

# sol
floor = kit.plane(loc=(0, HALL_END / 2, 0), size=1.0, material=M_FLOOR, name="Floor")
floor.scale = (90, HALL_END + 30, 1)

# luminaires au-dessus des allees
lamp = kit.cube(size=(0.16, 2.6, 0.06), material=M_LAMP, name="LampProto")
lp = []
LAMP_Y = float(A("lampy", "24"))
for xl in (-PITCH, PITCH, -2 * PITCH, 2 * PITCH, -3 * PITCH, 3 * PITCH):
    for i in range(0, 52):
        y = -4.0 + i * 3.4
        if y > LAMP_Y + abs(xl) * 3.0:
            continue
        lp.append((xl, y, 4.6))
kit.scatter(lamp, lp, None, None, name="Lamps")

# chemins de cables au-dessus de chaque rangee
def make_tray():
    bm = bmesh.new()
    L = 3.0
    bm_box(bm, (0, 0, 0), (0.5, L, 0.012), 0)
    bm_box(bm, (-0.245, 0, 0.05), (0.01, L, 0.1), 0)
    bm_box(bm, (0.245, 0, 0.05), (0.01, L, 0.1), 0)
    for j in range(5):
        bm_box(bm, (0, -L / 2 + 0.3 + j * 0.6, -0.012), (0.52, 0.03, 0.012), 0)
    rr = random.Random(3)
    for j in range(7):
        x = -0.19 + j * 0.063
        r = rr.uniform(0.016, 0.03)
        bm_box(bm, (x, 0, 0.006 + r + rr.uniform(0, 0.02)), (2 * r, L, 2 * r), 1 if j != 3 else 2)
    ob = mesh_obj("TrayProto", bm, [M_TRAY, M_CABLE, M_CABLE_B])
    bevel(ob, 0.004, 1, 35)
    kit.apply_mods(ob)
    return ob


tray = make_tray()
tp = []
for k in range(3):
    for side in (-1, 1):
        for xc in (side * (1.75 + k * PITCH), side * (2.9 + k * PITCH)):
            for i in range(0, int(HALL_END / 3.0) + 2):
                y = -4.5 + i * 3.0
                tp.append((xc, y, 2.92))
kit.scatter(tray, tp, None, None, name="Trays")

# tiges filetees
rod = kit.cylinder(r=0.008, depth=6.0, material=M_TRAY, verts=6, smooth=False, name="RodProto")
rp = []
for side in (-1, 1):
    for xc in (side * 1.75, side * 2.9):
        for i in range(0, 12):
            y = -4.5 + i * 2.0
            rp.append((xc - 0.26, y, 5.95))
            rp.append((xc + 0.26, y, 5.95))
kit.scatter(rod, rp, None, None, name="Rods")

# gaines de refroidissement

# fermes de charpente
def make_truss(span=110.0):
    bm = bmesh.new()
    h = 2.2
    bm_box(bm, (0, 0, h / 2), (span, 0.4, 0.35), 0)
    bm_box(bm, (0, 0, -h / 2), (span, 0.35, 0.3), 0)
    n = int(span / 2.6)
    for i in range(n):
        x0 = -span / 2 + i * 2.6
        # diagonale approchee par une boite inclinee
        vs = bm_box(bm, (x0 + 1.3, 0, 0), (0.18, 0.22, h * 1.32), 0)
        ang = math.atan2(2.6, h) * (1 if i % 2 else -1)
        rotm = Matrix.Rotation(ang, 3, "Y")
        cen = Vector((x0 + 1.3, 0, 0))
        for v in vs:
            v.co = cen + rotm @ (v.co - cen)
    ob = mesh_obj("TrussProto", bm, [M_DARK])
    return ob


truss = make_truss()
# la ferme la plus lointaine passe dans l'air au-dessus des cheveux (pas de tangente avec le crane ni le cadre)
kit.scatter(truss, [(0, float(v), 17.5) for v in A("truss_y", "-2,8.5,19").split(",")], None, None, name="Trusses")

# impulsion lumineuse dans un cable (la pensee de RITA)
# un faisceau de cables court sur l'aretes avant des baies de gauche ; la pensee y file vers le fond
CAB_X, CAB_Z = -1.24, 2.57
kit.cylinder(loc=(CAB_X, HALL_END / 2, CAB_Z), r=0.022, depth=HALL_END + 12, rot=(math.pi / 2, 0, 0), material=M_CABLE, verts=12, name="EdgeCable")
kit.cylinder(loc=(CAB_X - 0.05, HALL_END / 2, CAB_Z - 0.012), r=0.016, depth=HALL_END + 12, rot=(math.pi / 2, 0, 0), material=M_CABLE_B, verts=12, name="EdgeCable2")
pulse_y = float(A("pulsey", "9.0"))
for j in range(14):
    L = 0.32
    pc = kit.cylinder(loc=(CAB_X, pulse_y - j * 0.3, CAB_Z), r=0.03 - j * 0.0012, depth=L, rot=(math.pi / 2, 0, 0),
                      material=emis("Pulse%d" % j, (0.35, 0.95, 1.0), 60.0 * (0.78 ** j)), verts=12, name="Pulse")
_pl = kit.point((CAB_X + 0.15, pulse_y, CAB_Z - 0.05), energy=6.0, color=(0.3, 0.9, 1.0), radius=0.05)
_pl.data.specular_factor = 0.5
_pl.data.use_shadow = False

# ------------------------------------------------------------------ lumieres du hall
# pointille lumineux : barres emissives de 2,4 m tous les 6 m jusqu'a 300 m, en deux lignes au pied des baies
# qui convergent vers le point de fuite sous RITA (au plafond, elles passeraient devant sa bouche ;
# une seule ligne au centre faisait marquage routier)
BAR_Z = float(A("barz", "0.004"))
BAR_X = [float(v) for v in A("bar_x", "-1.13,1.13").split(",")]
M_BAR = emis("AisleBar", tuple(float(v) for v in A("bar_col", "0.4,0.82,1.0").split(",")), float(A("bar_e", "2.5")))
barp = kit.cube(size=(float(A("bar_w", "0.10")), 2.4, 0.012), material=M_BAR, name="AisleBarProto")
kit.scatter(barp, [(bx_, 7.0 + 6.0 * i, BAR_Z) for bx_ in BAR_X for i in range(int((300 - 7.0) / 6.0) + 1)], None, None, name="AisleBars")
# vraies lumieres : quelques plafonniers pres de la camera (lumiere d'allee)
for i in range(int(A("nceil", "4"))):
    y = 1.0 + i * 6.0
    L_ = kit.area((0, y, 4.5), (0, y, 0), size=1.0, energy=float(A("aisle_e", "90")), color=(0.7, 0.85, 1.0))
    L_.data.shape = "RECTANGLE"
    L_.data.size = 0.3
    L_.data.size_y = 2.4
# allees transversales : bande froide au sol + lumiere qui tombe dans chaque trou (des paves de maisons)
M_XBAND = bpy.data.materials.new("CrossBand")
g = G(M_XBAND)
_o = g.out()
_ox, _oy, _oz = g.sep(g.obj())
_f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("ABSOLUTE", g.m("DIVIDE", _oy, 1.1)), clamp=True), 1.5)
_e = g.node("ShaderNodeEmission")
g.put(_e.inputs["Color"], (0.62, 0.86, 1.0))
g.put(_e.inputs["Strength"], g.m("MULTIPLY", _f, float(A("xband_e", "0.6"))))
_tr = g.node("ShaderNodeBsdfTransparent")
_ad = g.node("ShaderNodeAddShader")
g.link(_tr.outputs[0], _ad.inputs[0])
g.link(_e.outputs[0], _ad.inputs[1])
g.link(_ad.outputs[0], _o.inputs["Surface"])
M_XBAND.surface_render_method = "BLENDED"
xband = kit.plane(size=1.0, material=M_XBAND, name="XBandProto")
xband.scale = (3 * PITCH * 2 + 4.0, 2.2, 1.0)
kit.apply_mods(xband)
bpy.ops.object.select_all(action="DESELECT")
xband.select_set(True)
bpy.context.view_layer.objects.active = xband
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
kit.scatter(xband, [(0.0, gy, 0.006) for gy in GAPS], None, None, name="XBands")
for gy in GAPS[:int(A("nxl", "10"))]:
    L_ = kit.area((0.0, gy, 3.6), (0.0, gy, 0.0), size=1.0, energy=float(A("xl_e", "900")), color=(0.62, 0.84, 1.0))
    L_.data.shape = "RECTANGLE"
    L_.data.size = 26.0
    L_.data.size_y = 1.2
    L_.data.use_shadow = True
print("GAPS", [round(v, 1) for v in GAPS[:6]], len(GAPS))

# ------------------------------------------------------------------ RITA, le visage holographique

def holo_thr(qz, qy=0.0):
    return 0.42 + 0.1 * math.sin(2.2 * qz + 0.5) + 0.07 * math.sin(9.0 * qz + 1.3) + 0.05 * math.sin(13.0 * qy + 0.4)


def holo_mask(g, p, cell=0.055):
    sn = g.node("ShaderNodeVectorMath", operation="SNAP")
    g.put(sn.inputs[0], p)
    sn.inputs[1].default_value = (cell, cell, cell)
    qx, qy, qz = g.sep(sn.outputs[0])
    t = g.m("ADD", g.m("MULTIPLY", g.m("SINE", g.m("ADD", g.m("MULTIPLY", qz, 2.2), 0.5)), 0.1), 0.42)
    t = g.m("ADD", t, g.m("MULTIPLY", g.m("SINE", g.m("ADD", g.m("MULTIPLY", qz, 9.0), 1.3)), 0.07))
    t = g.m("ADD", t, g.m("MULTIPLY", g.m("SINE", g.m("ADD", g.m("MULTIPLY", qy, 13.0), 0.4)), 0.05))
    return g.m("LESS_THAN", qx, t)


def holo_mat(name, color, strength, rim=3.0, core=0.08, scan=(120.0, 0.3), mask=True, fade=None, rim_pow=2.0, cull=True):
    m = bpy.data.materials.new(name)
    g = G(m)
    out = g.out()
    lw = g.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    f = g.m("POWER", lw.outputs["Facing"], rim_pow)
    k = g.m("ADD", g.m("MULTIPLY", f, rim), core)
    p = g.obj()
    x, y, z = g.sep(p)
    if scan:
        s = g.m("SINE", g.m("MULTIPLY", z, scan[0]))
        s = g.m("ADD", g.m("MULTIPLY", s, scan[1]), 1.0 - scan[1])
        k = g.m("MULTIPLY", k, s)
    if mask:
        k = g.m("MULTIPLY", k, holo_mask(g, p))
    if fade is not None:
        mr = g.node("ShaderNodeMapRange")
        g.put(mr.inputs["Value"], z)
        mr.inputs["From Min"].default_value = fade[0]
        mr.inputs["From Max"].default_value = fade[1]
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = 1.0
        k = g.m("MULTIPLY", k, mr.outputs["Result"])
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], color)
    g.put(e.inputs["Strength"], g.m("MULTIPLY", k, strength))
    tr = g.node("ShaderNodeBsdfTransparent")
    ad = g.node("ShaderNodeAddShader")
    g.link(tr.outputs[0], ad.inputs[0])
    g.link(e.outputs[0], ad.inputs[1])
    g.link(ad.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = cull
    return m


def head_deform(x, y, z):
    t = (-z) ** 1.6 if z < 0 else 0.0
    x = x * 0.74 * (1 - 0.34 * t)
    y = y * 0.84 * (1 - 0.12 * t)
    if y < 0:
        y *= 0.92
    return x, y, z


def front_y(x, z):
    t = (-z) ** 1.6 if z < 0 else 0.0
    sx = 0.74 * (1 - 0.34 * t)
    x0 = x / sx
    q = 1 - x0 * x0 - z * z
    y0 = -math.sqrt(q) if q > 0 else 0.0
    return y0 * 0.84 * (1 - 0.12 * t) * 0.92


def on_face(x, z, dy=0.014):
    return (x, front_y(x, z) - dy, z)


def build_face(F, height, pitch_deg, gaze=(0.0, -0.022)):
    S = height / 2.35
    root = empty("RITA", F)
    d = C - Vector(F)
    yaw = math.atan2(d.x, -d.y)
    if pitch_deg is None:
        hd = math.hypot(d.x, d.y)
        pitch_deg = math.degrees(math.atan2(-d.z, hd)) + float(A("fpitch", "4"))
    root.rotation_euler = (math.radians(pitch_deg), 0.0, yaw)
    root.scale = (S, S, S)
    hs = float(A("holo", "1.15"))
    m_head = holo_mat("HoloHead", (0.22, 0.78, 1.0), 2.2 * hs, rim=4.0, core=0.05, scan=(120.0, 0.45))
    m_hair = holo_mat("HoloHair", (0.30, 0.62, 1.0), 2.0 * hs, rim=4.5, core=0.07)
    m_bust = holo_mat("HoloBust", (0.22, 0.7, 1.0), 2.0 * hs, rim=4.0, core=0.05, fade=(-2.0, -1.2))
    m_line = holo_mat("HoloLine", (0.7, 0.95, 1.0), 16.0 * hs, rim=0.0, core=1.0, scan=None, cull=False)
    m_line2 = holo_mat("HoloLine2", (0.5, 0.88, 1.0), 4.0 * hs, rim=0.0, core=1.0, scan=None, cull=False)
    m_fill = holo_mat("HoloFill", (0.45, 0.85, 1.0), 0.9 * hs, rim=0.0, core=1.0, scan=(120.0, 0.3), cull=False)
    m_iris = holo_mat("HoloIris", (0.35, 0.92, 1.0), 7.0 * hs, rim=0.0, core=1.0, scan=None, cull=False)
    m_spark = holo_mat("HoloSpark", (0.9, 1.0, 1.0), 18.0 * hs, rim=0.0, core=1.0, scan=None, cull=False)

    # tete
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=72, ring_count=40)
    head = bpy.context.object
    head.name = "Head"
    for v in head.data.vertices:
        v.co = head_deform(*v.co)
    head.data.materials.append(m_head)
    for p in head.data.polygons:
        p.use_smooth = True
    head.parent = root

    # cheveux : carre court (bob) avec frange
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=72, ring_count=40)
    hair = bpy.context.object
    hair.name = "Hair"
    for v in hair.data.vertices:
        x, y, z = v.co
        X, Y, Z = x * 0.86, y * 0.95 + 0.05, z * 1.07 + 0.08
        if Z < -0.05:
            k = min(1.0, (-0.05 - Z) / 0.6)
            X *= 1 + 0.07 * k
        v.co = (X, Y, Z)
    bm = bmesh.new()
    bm.from_mesh(hair.data)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        fringe = 0.43 + 0.035 * math.cos(c.x * 11.0)
        if (c.y < -0.1 and c.z < fringe and abs(c.x) < 0.66) or c.z < -0.74:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(hair.data)
    bm.free()
    hair.data.materials.append(m_hair)
    for p in hair.data.polygons:
        p.use_smooth = True
    hair.parent = root

    # (cou et epaules supprimes : le visage flotte au-dessus des baies, sans socle)

    # meches de cheveux (lignes)
    def hair_front(x, z):
        zz = (z - 0.08) / 1.07
        xx = x / 0.86
        q = 1 - xx * xx - zz * zz
        return (-0.95 * math.sqrt(q) if q > 0 else 0.0) + 0.05

    strands = []
    # frange : bord ondule
    fr = []
    for j in range(61):
        x = -0.64 + 1.28 * j / 60.0
        z = 0.43 + 0.035 * math.cos(x * 11.0) + 0.012
        fr.append((x, hair_front(x, z) - 0.012, z, 1.0))
    strands.append(fr)
    # meches balayees depuis la raie
    for (x1, z1, bend) in ((-0.62, 0.5, -0.12), (-0.38, 0.47, -0.1), (-0.12, 0.45, -0.05), (0.2, 0.46, 0.06), (0.46, 0.48, 0.1)):
        pts = []
        x0, z0 = 0.06, 1.1
        for j in range(25):
            u = j / 24.0
            x = x0 + (x1 - x0) * u + bend * math.sin(math.pi * u)
            z = z0 + (z1 - z0) * (u ** 0.85)
            pts.append((x, hair_front(x, z) - 0.012, z, 1.0 - 0.6 * u))
        strands.append(pts)
    multi_curve("HairLines", strands, 0.007, m_line2, parent=root)

    # yeux
    for s in (-1, 1):
        ex, ez = 0.285 * s, 0.1
        w, h = 0.27, 0.17

        def X_(u):
            return ex - s * w / 2 + s * w * u

        def zc(u):
            return ez + 0.012 - 0.026 * u

        up = [on_face(X_(u), zc(u) + h * 0.58 * math.sin(math.pi * u ** 0.85) ** 0.75) for u in [i / 30.0 for i in range(31)]]
        lo = [on_face(X_(u), zc(u) - h * 0.40 * math.sin(math.pi * u ** 1.05) ** 0.9) for u in [i / 30.0 for i in range(31)]]
        rad_up = [0.55 + 0.6 * math.sin(math.pi * (i / 30.0)) for i in range(31)]
        poly_curve("LidUp", up, 0.016 * float(A("lw", "1.35")), m_line, radii=rad_up, parent=root)
        poly_curve("LidLo", lo[3:-3], 0.008 * float(A("lw", "1.35")), m_line2, parent=root)
        # cils
        for kx in (0.72, 0.85, 0.96):
            p0 = up[int(kx * 30)]
            p1 = (p0[0] + s * 0.035, p0[1] - 0.01, p0[2] + 0.03 - kx * 0.012)
            poly_curve("Lash", [p0, p1], 0.008, m_line, radii=[1.0, 0.3], parent=root)
        # blanc de l'oeil (lueur douce)
        outline = [(p[0], p[2]) for p in up] + [(p[0], p[2]) for p in reversed(lo)]
        cx = sum(o[0] for o in outline) / len(outline)
        cz = sum(o[1] for o in outline) / len(outline)
        verts = [on_face(cx, cz, 0.008)] + [on_face(o[0], o[1], 0.008) for o in outline]
        faces = [(0, i + 1, (i + 1) % len(outline) + 1) for i in range(len(outline))]
        me = bpy.data.meshes.new("EyeFill")
        me.from_pydata(verts, [], faces)
        me.materials.append(m_fill)
        eo = link(bpy.data.objects.new("EyeFill", me))
        eo.parent = root
        # iris en anneau + reflet
        icx, icz = ex + gaze[0], ez - 0.012 + gaze[1]
        ri, ro = 0.03, 0.062
        n = 40
        verts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append(on_face(icx + ri * math.cos(a), icz + ri * math.sin(a), 0.018))
            verts.append(on_face(icx + ro * math.cos(a), icz + ro * math.sin(a), 0.018))
        faces = [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * n), (2 * i + 2) % (2 * n)) for i in range(n)]
        me = bpy.data.meshes.new("Iris")
        me.from_pydata(verts, [], faces)
        me.materials.append(m_iris)
        io = link(bpy.data.objects.new("Iris", me))
        io.parent = root
        hx, hz = icx - 0.024, icz + 0.024
        verts = [on_face(hx, hz, 0.022)] + [on_face(hx + 0.015 * math.cos(2 * math.pi * i / 16), hz + 0.015 * math.sin(2 * math.pi * i / 16), 0.022) for i in range(16)]
        faces = [(0, i + 1, (i + 1) % 16 + 1) for i in range(16)]
        me = bpy.data.meshes.new("Glint")
        me.from_pydata(verts, [], faces)
        me.materials.append(m_spark)
        go = link(bpy.data.objects.new("Glint", me))
        go.parent = root
        # sourcils inquiets : extremite interieure relevee
        bpts, brad = [], []
        for i in range(31):
            u = i / 30.0
            x = s * (0.1 + 0.34 * u)
            z = 0.30 + 0.075 * (1 - u) ** 1.6 + 0.025 * math.sin(math.pi * u) - 0.045 * u
            bpts.append(on_face(x, z, 0.016))
            brad.append(1.0 - 0.5 * u)
        poly_curve("Brow", bpts, 0.024 * float(A("lw", "1.35")), m_line, radii=brad, parent=root)

    # nez
    npts = [on_face(0.012, -0.0), on_face(0.022, -0.08), on_face(0.034, -0.15), on_face(0.02, -0.19), on_face(-0.015, -0.2)]
    poly_curve("Nose", npts, 0.007, m_line2, parent=root)
    # bouche : sourire poli, un peu crispe
    mp, mr = [], []
    for i in range(41):
        u = i / 40.0
        x = -0.17 + 0.34 * u
        z = -0.415 - 0.036 * math.sin(math.pi * u) + 0.007 * math.sin(3 * math.pi * u)
        mp.append(on_face(x, z, 0.016))
        mr.append(0.5 + 0.6 * math.sin(math.pi * u) ** 0.5)
    poly_curve("Mouth", mp, 0.014 * float(A("lw", "1.35")), m_line, radii=mr, parent=root)
    for s in (-1, 1):
        poly_curve("Dimple", [on_face(s * 0.175, -0.405, 0.016), on_face(s * 0.2, -0.385, 0.016)], 0.007, m_line2, radii=[1.0, 0.4], parent=root)
    poly_curve("LowerLip", [on_face(-0.05, -0.5), on_face(0.0, -0.506), on_face(0.05, -0.5)], 0.006, m_line2, parent=root)
    # goutte de sueur (gene)
    if A("sweat", "1") == "1":
        dp = []
        cx_, cz_ = -0.56, 0.32
        for i in range(33):
            a = 2 * math.pi * i / 32
            r = 0.05 * (1 - 0.55 * math.sin(a / 2) ** 6)
            px = cx_ + r * math.sin(a) * 0.8
            pz = cz_ + r * (-math.cos(a)) + (0.06 * (math.sin(a / 2) ** 8))
            dp.append((px, -0.62, pz))
        poly_curve("Sweat", dp, 0.008, m_line, closed=True, parent=root)

    # casque-micro : la standardiste
    band = []
    for i in range(49):
        a = math.radians(-12 + i * (204.0 / 48))
        band.append((0.95 * math.cos(a), 0.02, 0.06 + 1.13 * math.sin(a)))
    poly_curve("Band", band, 0.03, m_line2, parent=root)
    for s in (-1, 1):
        cup = kit.cylinder(loc=(s * 0.95, 0.0, -0.15), r=0.17, depth=0.12, rot=(0, math.pi / 2, 0), material=m_hair, verts=32, name="Cup")
        cup.parent = root
        ring = []
        for i in range(33):
            a = 2 * math.pi * i / 32
            ring.append((s * 1.015, 0.17 * math.cos(a), -0.15 + 0.17 * math.sin(a)))
        poly_curve("CupRing", ring, 0.012, m_line, parent=root)
    boom = [(-0.98, -0.08, -0.22), (-0.92, -0.36, -0.36), (-0.74, -0.6, -0.47), (-0.5, -0.72, -0.52), (-0.33, -0.75, -0.53)]
    poly_curve("Boom", boom, 0.014, m_line, parent=root)
    mic = kit.sphere(loc=(-0.31, -0.76, -0.53), r=0.04, scale=(1.4, 1, 1), material=m_line, segments=16, name="Mic")
    mic.parent = root

    # desagregation : cubes qui se detachent du cote droit
    cube = kit.cube(size=(1, 1, 1), material=holo_mat("HoloCube", (0.45, 0.9, 1.0), 2.6 * hs, rim=1.5, core=0.6, scan=None, mask=False, cull=True), name="PixProto")
    cell = 0.055
    rr = random.Random(9)
    cpts, crot, cscl = [], [], []
    for iz in range(-18, 22):
        for ix in range(0, 20):
            qx, qz = ix * cell, iz * cell
            x, z = qx + cell / 2, qz + cell / 2
            if z > 1.13 or z < -1.0:
                continue
            # surface : tete ou coque de cheveux
            yf = front_y(x, z)
            on_head = yf < -0.02
            hz_ = (z - 0.08) / 1.07
            hx_ = 0.86 * math.sqrt(max(0.0, 1 - hz_ * hz_)) * (1.07 if z < -0.05 else 1.0)
            if not on_head and x > hx_:
                continue
            if not on_head:
                yf = -0.95 * math.sqrt(max(0.0, 1 - (x / max(hx_, 1e-3)) ** 2)) * math.sqrt(max(0.0, 1 - hz_ * hz_)) + 0.05
            qy = math.floor(yf / cell) * cell
            t = holo_thr(qz, qy)
            if qx < t:
                continue
            dist = qx - t
            if rr.random() < min(0.85, dist * 1.6):
                continue
            drift = (dist * rr.uniform(1.5, 4.0)) ** 1.25
            px = x + drift * rr.uniform(0.6, 1.3)
            pz = z + drift * rr.uniform(-0.2, 0.7)
            py = yf - drift * rr.uniform(0.3, 1.0)
            sc_ = cell * max(0.35, 0.92 - drift * 0.8)
            cpts.append((px, py, pz))
            tilt = min(1.0, drift * 2.0)
            crot.append((rr.uniform(-1, 1) * tilt, rr.uniform(-1, 1) * tilt, rr.uniform(-1, 1) * tilt))
            cscl.append((sc_, sc_, sc_))
    for i in range(260):
        z = rr.uniform(-0.9, 1.1)
        x = rr.uniform(0.55, 1.9)
        cpts.append((x, rr.uniform(-1.0, 0.3), z + (x - 0.5) * rr.uniform(0.0, 0.5)))
        s_ = cell * rr.uniform(0.25, 0.7)
        cscl.append((s_, s_, s_))
        crot.append((rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6)))
    pix = kit.scatter(cube, cpts, crot, cscl, name="Pixels")
    pix.parent = root
    print("PIXELS", len(cpts))

    # lumiere du visage (eclaire la brume et le haut du hall)
    fl = kit.area(Vector(F) + (C - Vector(F)).normalized() * 6.0, C, size=height * 0.6, energy=float(A("face_e", "7000")), color=(0.35, 0.8, 1.0))
    fl.data.use_shadow = False
    return root


FACE_POS = from_screen(PR["face"][0], PR["face"][1], PR["face"][2])
build_face(FACE_POS, PR["face_h"], PR["pitch"])

# ------------------------------------------------------------------ compteur de QI

def make_counter(loc, text="IQ 13,998", hot=2, k=1.0):
    """Panneau LED suspendu. Les `hot` derniers chiffres en ambre (le QI qui vient de tomber). k : echelle."""
    root = empty("Counter", loc)
    d = C - Vector(loc)
    root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
    root.scale = (k, k, k)
    w, h, dd = 3.7, 1.0, 0.26
    m_panel = kit.mat("CounterPanel", (0.015, 0.016, 0.02), 0.35, metal=0.7)
    m_screen = kit.mat("CounterScreen", (0.002, 0.003, 0.004), 0.08)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (w, dd, h), 0)
    bm_box(bm, (0, -dd / 2 - 0.006, 0), (w - 0.16, 0.012, h - 0.16), 1)
    pan = mesh_obj("CounterPanel", bm, [m_panel, m_screen])
    bevel(pan, 0.025, 2)
    pan.parent = root
    m_led = bpy.data.materials.new("CounterLED")
    g = G(m_led)
    out = g.out()
    ox, oy, oz = g.sep(g.obj())
    p = 0.042
    fx = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", ox, p)), 0.5)
    fy = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", oy, p)), 0.5)
    rr_ = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", fx, fx), g.m("MULTIPLY", fy, fy)))
    dot = g.m("LESS_THAN", rr_, 0.42)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], (0.55, 0.92, 1.0))
    g.put(e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", dot, 9.0), 1.2))
    g.link(e.outputs[0], out.inputs["Surface"])
    m_hot = m_led.copy()
    m_hot.name = "CounterLEDHot"
    for n in m_hot.node_tree.nodes:
        if n.type == "EMISSION":
            # ambre sature et moins intense : sinon AgX le blanchit en peche pale
            n.inputs["Color"].default_value = (1.0, float(A("hot_g", "0.30")), 0.02, 1.0)
            n.inputs["Strength"].default_value = 1.0
            for lk in list(n.inputs["Strength"].links):
                fr = lk.from_node
                if fr.type == "MATH":
                    fr.inputs[1].default_value = 0.6
                    for lk2 in list(fr.inputs[0].links):
                        fm = lk2.from_node
                        if fm.type == "MATH":
                            fm.inputs[1].default_value = float(A("hot_e", "5.0"))
    t = text_obj(text, 0.66, m_led, font=MONO, name="CounterText", spacing=1.0)
    t.data.materials.append(m_hot)
    nb = len(text)
    for i in range(nb - hot, nb):
        t.data.body_format[i].material_index = 1
    t.parent = root
    t.location = (0, -dd / 2 - 0.016, -0.03)
    t.rotation_euler = (math.radians(90), 0, 0)
    # portique pose sur les baies (pas de cables qui barreraient le visage)
    for sx_ in (-1, 1):
        cb = kit.cube(loc=(sx_ * w * 0.4, 0, -h / 2 - 0.35), size=(0.08, 0.08, 0.7), material=M_DARK, name="CounterPost")
        cb.parent = root
    gl = kit.area(Vector(loc) + (C - Vector(loc)).normalized() * 1.2 * k, C, size=2.5 * k, energy=120.0 * k * k, color=(0.5, 0.85, 1.0))
    gl.data.use_shadow = False
    return root


CNT_POS = from_screen(PR["counter"][0], PR["counter"][1], PR["counter"][2])
make_counter(CNT_POS, A("iq", "IQ 13,998"), hot=2, k=PR["counter"][2] / 13.0)

# ------------------------------------------------------------------ l'impact

N = Vector((-1, 0, 0))     # normale de la porte, vers l'allee
UD = Vector((0, 1, 0))     # largeur de la porte
VD = Vector((0, 0, 1))
GLASS_X = 1.205
DOOR_C = Vector((GLASS_X, YI, (DOOR_ZB + DOOR_ZT) / 2))
P = Vector((GLASS_X, YI + 0.02, PR["pz"]))

M_GLASS = bpy.data.materials.new("Glass")
g = G(M_GLASS)
_o = g.out()
_b = g.node("ShaderNodeBsdfPrincipled")
g.link(_b.outputs[0], _o.inputs["Surface"])
_b.inputs["Base Color"].default_value = (0.02, 0.03, 0.035, 1)
_b.inputs["Roughness"].default_value = 0.025
_b.inputs["Alpha"].default_value = float(A("galpha", "0.35"))
_b.inputs["Specular IOR Level"].default_value = 1.0
_b.inputs["Emission Color"].default_value = (0.4, 0.8, 1.0, 1)
_b.inputs["Emission Strength"].default_value = 0.03
M_GLASS.surface_render_method = "BLENDED"
M_CRACK = bpy.data.materials.new("CrackEdge")
g = G(M_CRACK)
_o = g.out()
_vm = g.node("ShaderNodeVectorMath", operation="DISTANCE")
g.put(_vm.inputs[0], g.pos())
_vm.inputs[1].default_value = tuple(P)
_f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("DIVIDE", _vm.outputs["Value"], float(A("crackr", "0.6"))), clamp=True), 2.0)
_e = g.node("ShaderNodeEmission")
g.put(_e.inputs["Color"], (0.75, 0.92, 1.0))
g.put(_e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", _f, float(A("crack", "0.6"))), 0.04))
g.link(_e.outputs[0], _o.inputs["Surface"])

# lame 1U ejectee (coup critique) : 0,4 m au-dessus de l'impact, sort de 0,35 m
BLADE_DZ = float(A("blade_dz", "0.4"))
BLADE_OUT = float(A("blade_out", "0.35"))
BLADE_TILT = math.radians(float(A("blade_tilt", "12")))
BLADE_W, BLADE_H, BLADE_D = 0.44, 0.044, 0.65


M_SHARD_EDGE = kit.mat("ShardEdge", (0.6, 0.75, 0.85), 0.15, emission=(0.7, 0.9, 1.0), strength=float(A("sedge", "0.25")))


def clip_poly(poly, xmin, xmax, ymin, ymax):
    def clip(pts, inside, inter):
        res = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    res.append(inter(a, b))
                res.append(b)
            elif ia:
                res.append(inter(a, b))
        return res

    def ix(a, b, x):
        t = (x - a[0]) / (b[0] - a[0])
        return (x, a[1] + t * (b[1] - a[1]))

    def iy(a, b, y):
        t = (y - a[1]) / (b[1] - a[1])
        return (a[0] + t * (b[0] - a[0]), y)

    pts = poly
    pts = clip(pts, lambda p: p[0] >= xmin, lambda a, b: ix(a, b, xmin)) if pts else pts
    pts = clip(pts, lambda p: p[0] <= xmax, lambda a, b: ix(a, b, xmax)) if pts else pts
    pts = clip(pts, lambda p: p[1] >= ymin, lambda a, b: iy(a, b, ymin)) if pts else pts
    pts = clip(pts, lambda p: p[1] <= ymax, lambda a, b: iy(a, b, ymax)) if pts else pts
    return pts


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        a += x0 * y1 - x1 * y0
    return abs(a) / 2


def build_fracture():
    rr = random.Random(5)
    pu = (P - DOOR_C).dot(UD)
    pv = (P - DOOR_C).dot(VD)
    nsec = 11
    angs = sorted([2 * math.pi * i / nsec + rr.uniform(-0.3, 0.3) * 2 * math.pi / nsec for i in range(nsec)])
    rings = [0.035, 0.075, 0.13, 0.2, 0.3, 0.44, 0.7, 1.2, 2.4]
    RJ = [[r * (rr.uniform(0.82, 1.18) if i > 0 else 1.0) for i, r in enumerate(rings)] for _ in range(nsec)]
    bm = bmesh.new()
    flying = []
    hw, hh = DOOR_HALF_W - 0.002, (DOOR_ZT - DOOR_ZB) / 2 - 0.002
    # fente de la lame ejectee (coordonnees de porte)
    bu, bv = (Vector((GLASS_X, YI, 0)) - DOOR_C).dot(UD), (P.z + BLADE_DZ) - DOOR_C.z
    holes = 0
    for j in range(nsec):
        a0 = angs[j]
        a1 = angs[(j + 1) % nsec] + (2 * math.pi if j == nsec - 1 else 0.0)
        for i in range(len(rings) - 1):
            r00, r01 = RJ[j][i], RJ[j][i + 1]
            r10, r11 = RJ[(j + 1) % nsec][i], RJ[(j + 1) % nsec][i + 1]
            poly = []
            for t in (0.0, 0.33, 0.66, 1.0):
                a = a0 + (a1 - a0) * t
                r = r00 + (r10 - r00) * t
                poly.append((pu + r * math.cos(a), pv + r * math.sin(a)))
            for t in (1.0, 0.66, 0.33, 0.0):
                a = a0 + (a1 - a0) * t
                r = r01 + (r11 - r01) * t
                poly.append((pu + r * math.cos(a), pv + r * math.sin(a)))
            poly = clip_poly(poly, -hw, hw, -hh, hh)
            if len(poly) < 3 or poly_area(poly) < 1e-5:
                continue
            cu = sum(p[0] for p in poly) / len(poly)
            cv = sum(p[1] for p in poly) / len(poly)
            outer = i >= OUTER_RING
            # trou de la lame : on retire les morceaux traverses par la fente
            if abs(cv - bv) < 0.11 and abs(cu - bu) < BLADE_W / 2 + 0.06:
                holes += 1
                continue
            # retrait pour la fissure (seulement dans la zone eclatee)
            shr = []
            for (u, v) in poly:
                du, dv = cu - u, cv - v
                L = math.hypot(du, dv) or 1.0
                k = 0.0 if outer else min(0.0025, L * 0.2)
                shr.append((u + du / L * k, v + dv / L * k))
            if i == 0:
                continue
            fly = False
            off = Vector((0, 0, 0))
            rot = Matrix.Identity(3)
            if i <= 2:
                fly = rr.random() < 0.92
            elif i <= 4:
                fly = rr.random() < 0.18
            if fly:
                radial = Vector((0, (cu - pu), (cv - pv)))
                radial = radial.normalized() if radial.length > 0 else Vector((0, 0, 1))
                dist = rr.uniform(0.04, 0.32) * (1.2 if i <= 2 else 0.7)
                off = N * dist * rr.uniform(0.6, 1.4) + radial * dist * rr.uniform(0.3, 0.9) + Vector((0, 0, -0.35 * dist * dist))
                ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
                rot = Matrix.Rotation(rr.uniform(0.3, 1.4), 3, ax)
                flying.append(1)
            elif outer:
                pass  # vitre intacte : ni rotation ni fissure visible
            elif i <= 6:
                ax = Vector((0, rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
                rot = Matrix.Rotation(rr.uniform(0.02, 0.09), 3, ax)
                off = N * rr.uniform(0.0, 0.012)
            th = 0.0035
            c3 = DOOR_C + UD * cu + VD * cv + off
            fv, bvv = [], []
            for (u, v) in shr:
                l3 = UD * (u - cu) + VD * (v - cv)
                fv.append(bm.verts.new(c3 + rot @ (l3 + N * th / 2)))
                bvv.append(bm.verts.new(c3 + rot @ (l3 - N * th / 2)))
            n_ = len(shr)
            ff = bm.faces.new(fv)
            ff.material_index = 0
            fb = bm.faces.new(list(reversed(bvv)))
            fb.material_index = 0
            if not outer:
                for k in range(n_):
                    f = bm.faces.new([fv[k - 1], fv[k], bvv[k], bvv[k - 1]])
                    f.material_index = 2 if fly else 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = mesh_obj("Fracture", bm, [M_GLASS, M_CRACK, M_SHARD_EDGE])
    print("SHARDS flying", len(flying), "blade hole pieces", holes)
    return ob


OUTER_RING = int(A("outer", "3"))
build_fracture()


def crack_star(n=12, seed=11):
    """Etoile de fissures effilees (2 mm -> 0), longueur 0,10 a 0,35 m, centree sur l'impact."""
    rr_ = random.Random(seed)
    bm_ = bmesh.new()
    base = rr_.uniform(0, 2 * math.pi)
    for i in range(n):
        a = base + 2 * math.pi * i / n + rr_.uniform(-0.18, 0.18)
        L = rr_.uniform(0.10, 0.35)
        r0 = 0.03
        segs = 5
        pts_ = []
        ang = a
        for s in range(segs + 1):
            t = s / segs
            r = r0 + (L - r0) * t
            ang += rr_.uniform(-0.07, 0.07)
            pts_.append((r * math.cos(ang), r * math.sin(ang), 0.002 * (1 - t)))
        # ruban effile, dans le plan de la vitre, a 2 mm devant
        lv, rv = [], []
        for s, (x_, y_, w_) in enumerate(pts_):
            if s < segs:
                dx, dy = pts_[s + 1][0] - x_, pts_[s + 1][1] - y_
            else:
                dx, dy = x_ - pts_[s - 1][0], y_ - pts_[s - 1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            for side, lst in ((1, lv), (-1, rv)):
                q = P + N * 0.0035 + UD * (x_ + side * nx * w_ / 2) + VD * (y_ + side * ny * w_ / 2)
                lst.append(bm_.verts.new(q))
        for s in range(segs):
            bm_.faces.new([lv[s], lv[s + 1], rv[s + 1], rv[s]])
    ob = mesh_obj("CrackStar", bm_, [M_CRACK_RAY])
    return ob


M_CRACK_RAY = bpy.data.materials.new("CrackRay")
g = G(M_CRACK_RAY)
_o = g.out()
_vm = g.node("ShaderNodeVectorMath", operation="DISTANCE")
g.put(_vm.inputs[0], g.pos())
_vm.inputs[1].default_value = tuple(P)
_f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("DIVIDE", _vm.outputs["Value"], 0.38), clamp=True), 1.3)
_e = g.node("ShaderNodeEmission")
g.put(_e.inputs["Color"], (0.8, 0.94, 1.0))
g.put(_e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", _f, float(A("ray_e", "3.0"))), 0.1))
g.link(_e.outputs[0], _o.inputs["Surface"])
M_CRACK_RAY.use_backface_culling = False
crack_star(int(A("nrays", "12")))

# --- clavier
U_ = 0.019
M_CASE = kit.mat("KbCase", (0.46, 0.45, 0.42), 0.55)
M_CAP = kit.mat("KbCap", (0.66, 0.65, 0.61), 0.42)
M_PLATE = kit.mat("KbPlate", (0.03, 0.03, 0.032), 0.6)
M_LEG = kit.mat("KbLegend", (0.025, 0.025, 0.03), 0.5)
M_STEM = kit.mat("KbStem", (0.75, 0.32, 0.06), 0.4)
M_HOUSING = kit.mat("KbHousing", (0.05, 0.05, 0.055), 0.5)

ROWS = [
    [(1, "ESC"), (1, None), (1, "F1"), (1, "F2"), (1, "F3"), (1, "F4"), (0.5, None), (1, "F5"), (1, "F6"), (1, "F7"), (1, "F8"), (0.5, None), (1, "F9"), (1, "F10"), (1, "F11"), (1, "F12")],
    [(1, "~"), (1, "1"), (1, "2"), (1, "3"), (1, "4"), (1, "5"), (1, "6"), (1, "7"), (1, "8"), (1, "9"), (1, "0"), (1, "-"), (1, "="), (2, "BACK")],
    [(1.5, "TAB"), (1, "Q"), (1, "W"), (1, "E"), (1, "R"), (1, "T"), (1, "Y"), (1, "U"), (1, "I"), (1, "O"), (1, "P"), (1, "["), (1, "]"), (1.5, "\\")],
    [(1.75, "CAPS"), (1, "A"), (1, "S"), (1, "D"), (1, "F"), (1, "G"), (1, "H"), (1, "J"), (1, "K"), (1, "L"), (1, ";"), (1, "'"), (2.25, "ENTER")],
    [(2.25, "SHIFT"), (1, "Z"), (1, "X"), (1, "C"), (1, "V"), (1, "B"), (1, "N"), (1, "M"), (1, ","), (1, "."), (1, "/"), (2.75, "SHIFT")],
    [(1.25, "CTRL"), (1.25, ""), (1.25, "ALT"), (6.25, ""), (1.25, "ALT"), (1.25, "FN"), (1.25, ""), (1.25, "CTRL")],
]
NAV = [
    [(1, "PRT"), (1, "SCR"), (1, "PSE")],
    [(1, "INS"), (1, "HOME"), (1, "PGUP")],
    [(1, "DEL"), (1, "END"), (1, "PGDN")],
    [],
    [(1, None), (1, ""), (1, None)],
    [(1, ""), (1, ""), (1, "")],
]
NUM = [
    [],
    [(1, "NUM"), (1, "/"), (1, "*"), (1, "-")],
    [(1, "7"), (1, "8"), (1, "9"), (1, "+", 2)],
    [(1, "4"), (1, "5"), (1, "6")],
    [(1, "1"), (1, "2"), (1, "3"), (1, "ENT", 2)],
    [(2, "0"), (1, ".")],
]
MISSING = {"ESC", "F4", "Q", "W", "1", "TAB", "CTRL#0", "ALT#0", "A", "DEL", "F2"}
KB_L = 0.012 * 2 + 22.5 * U_
KB_D = 0.158


def key_slots():
    slots = []
    seen = {}
    for block, x0 in ((ROWS, 0.012), (NAV, 0.012 + 15.25 * U_), (NUM, 0.012 + 18.5 * U_)):
        for r, row in enumerate(block):
            yc = -KB_D / 2 + 0.012 + U_ / 2 + (5 - r) * U_ + (0.4 * U_ if r == 0 else 0.0)
            x = x0
            for key in row:
                wu, lab = key[0], key[1]
                hu = key[2] if len(key) > 2 else 1
                if lab is not None:
                    tag = lab
                    if lab in ("CTRL", "ALT", "SHIFT"):
                        n = seen.get(lab, 0)
                        seen[lab] = n + 1
                        tag = "%s#%d" % (lab, n)
                    slots.append(dict(x=x + wu * U_ / 2, y=yc - (hu - 1) * U_ / 2, w=wu, h=hu, lab=lab, tag=tag))
                x += wu * U_
    return slots


def keycap_box(bm, x, y, wu, hu, z0=0.0, mat=0, hgt=0.0088):
    w = wu * U_ - 0.0018
    d = hu * U_ - 0.0018
    bm_box(bm, (x, y, z0 + hgt / 2), (w, d, hgt), mat, top_scale=((w - 0.0042) / w, (d - 0.0042) / d))


def build_keyboard():
    root = empty("Keyboard")
    bm = bmesh.new()
    bm_box(bm, (KB_L / 2, 0, 0.0075), (KB_L, KB_D, 0.015), 0)
    rimw = 0.009
    bm_box(bm, (KB_L / 2, -KB_D / 2 + rimw / 2, 0.018), (KB_L, rimw, 0.007), 0)
    bm_box(bm, (KB_L / 2, KB_D / 2 - rimw / 2, 0.019), (KB_L, rimw, 0.009), 0)
    bm_box(bm, (rimw / 2, 0, 0.018), (rimw, KB_D, 0.007), 0)
    bm_box(bm, (KB_L - rimw / 2, 0, 0.018), (rimw, KB_D, 0.007), 0)
    bm_box(bm, (KB_L / 2, 0, 0.0152), (KB_L - 2 * rimw, KB_D - 2 * rimw, 0.0012), 1)
    case = mesh_obj("KbCase", bm, [M_CASE, M_PLATE])
    bevel(case, 0.0025, 2)
    case.parent = root
    bm = bmesh.new()
    bms = bmesh.new()
    legends = []
    for s in key_slots():
        if s["tag"] in MISSING or s["lab"] in MISSING:
            # interrupteur a nu
            bm_box(bms, (s["x"], s["y"], 0.0172), (0.0138, 0.0138, 0.004), 0)
            bm_box(bms, (s["x"], s["y"], 0.0205), (0.0042, 0.0012, 0.0036), 1)
            bm_box(bms, (s["x"], s["y"], 0.0205), (0.0012, 0.0042, 0.0036), 1)
            continue
        keycap_box(bm, s["x"], s["y"], s["w"], s["h"], z0=0.0156)
        if s["lab"]:
            legends.append(s)
    caps = mesh_obj("KbCaps", bm, [M_CAP])
    bevel(caps, 0.0009, 2, 30)
    caps.parent = root
    stems = mesh_obj("KbStems", bms, [M_HOUSING, M_STEM])
    stems.parent = root
    for s in legends:
        lab = s["lab"]
        size = 0.0062 if len(lab) == 1 else (0.0043 if len(lab) <= 3 else 0.0033)
        t = text_obj(lab, size, M_LEG, name="Leg", offset=0.00012 if len(lab) == 1 else 0.00005)
        t.parent = root
        t.location = (s["x"] - (0.0022 if len(lab) == 1 else 0.0), s["y"] + (0.0016 if len(lab) == 1 else 0.0), 0.0156 + 0.0088 + 0.0002)
    return root


KB = build_keyboard()

# orientation : l'extremite gauche (ESC) plantee dans la vitre, le pave numerique vers le coin bas droit,
# la grille de touches tournee vers la camera (roulis kbroll autour du grand axe)
HOLD = from_screen(PR["kb_hold"][0], PR["kb_hold"][1], PR["kb_hold"][2])
KBS = float(A("kbs", "1.0"))
xdir = (HOLD - P).normalized()
if A("kbmode", "face") == "face":
    # grand axe dans le plan de l'image : le clavier pend de l'impact vers le bas, penche vers l'allee
    # (vers la droite il entrerait dans la baie), la grille de touches face a la camera
    _lean = math.radians(float(A("kblean", "25")))
    xdir = (-CY * math.cos(_lean) - CX * math.sin(_lean) + CZ * float(A("kbt", "0.15"))).normalized()
mid = P + xdir * KB_L * 0.6 * KBS
zhint = (C - mid).normalized() + CY * float(A("kbtilt", "0.0"))
KBM = frame_matrix(P - xdir * 0.03 * KBS, xdir, zhint) @ Matrix.Rotation(math.radians(float(A("kbroll", "0"))), 4, "X")
KB.matrix_world = KBM @ Matrix.Scale(KBS, 4)
bpy.context.view_layer.update()
KBW = KB.matrix_world.copy()
KBI = KBW.inverted()


def kbw(x, y, z):
    return KBW @ Vector((x, y, z))


_kz = (KBW.to_3x3() @ Vector((0, 0, 1))).normalized()
print("KB facing angle", round(math.degrees(_kz.angle((C - kbw(KB_L * 0.6, 0, 0)).normalized())), 1),
      "corners", scr(kbw(0, -KB_D / 2, 0.02)), scr(kbw(0, KB_D / 2, 0.02)), scr(kbw(KB_L, KB_D / 2, 0.02)), scr(kbw(KB_L, -KB_D / 2, 0.02)))


# --- main gantee qui serre le bout du clavier
# gant isolant d'electricien jaune : paume contre la tranche du pave numerique, pouce pose sur le pave,
# quatre doigts replies sous le boitier (3 phalanges : 70, 80, 60 degres), poignet vers le coin bas droit
M_GLOVE = bpy.data.materials.new("Glove")
g = G(M_GLOVE)
_o = g.out()
_b = g.node("ShaderNodeBsdfPrincipled")
g.link(_b.outputs[0], _o.inputs["Surface"])
# jaune securite franc : sous la lumiere froide, (1.0, 0.72, 0.04) virait au beige couleur peau
# albedo reduit + emission propre dans la teinte : la couleur tient malgre l'eclairage froid et AgX
_gc = tuple(float(v) for v in A("glove", "0.36,0.2,0.0").split(","))
_b.inputs["Base Color"].default_value = _gc + (1,)
_b.inputs["Roughness"].default_value = 0.35
_b.inputs["Coat Weight"].default_value = 0.1
_b.inputs["Coat Roughness"].default_value = 0.2
_b.inputs["Emission Color"].default_value = tuple(float(v) for v in A("glove_em", "1.0,0.72,0.0").split(",")) + (1,)
_b.inputs["Emission Strength"].default_value = float(A("glove_e", "0.35"))
_nz = g.node("ShaderNodeTexNoise")
_nz.inputs["Scale"].default_value = 260.0
_nz.inputs["Detail"].default_value = 3.0
g.link(g.obj(), _nz.inputs["Vector"])
_bp = g.node("ShaderNodeBump")
_bp.inputs["Strength"].default_value = 0.08
_bp.inputs["Distance"].default_value = 0.0005
g.link(_nz.outputs["Fac"], _bp.inputs["Height"])
g.link(_bp.outputs["Normal"], _b.inputs["Normal"])


def basis_quat(xa, ya, za):
    return Matrix((Vector(xa).normalized(), Vector(ya).normalized(), Vector(za).normalized())).transposed().to_quaternion()


def build_hand(parent, d_local):
    """Main droite gantee qui pince le coin bas du clavier : paume derriere la tranche droite (cote F/cordon),
    quatre doigts replies sous le boitier, pouce qui passe par-dessus la tranche et se pose a plat sur le pave numerique.
    Les surfaces de metaballs sont a ~0,64 x le rayon (seuil 0,6, raideur 3) : les rayons ci-dessous en tiennent compte."""
    mb = bpy.data.metaballs.new("GloveMB")
    mb.resolution = 0.004
    mb.render_resolution = float(A("mbres", "0.0018"))
    mb.threshold = 0.6
    ob = link(bpy.data.objects.new("Glove", mb))
    ob.parent = parent
    mb.materials.append(M_GLOVE)
    K = 1.0 / 0.644

    def cap(a, b, r, st=3.0):
        a, b = Vector(a), Vector(b)
        e = mb.elements.new()
        e.type = "CAPSULE"
        e.co = (a + b) / 2
        e.radius = r * K
        e.size_x = max(1e-4, (b - a).length / 2)
        e.rotation = Vector((1, 0, 0)).rotation_difference((b - a).normalized())
        e.stiffness = st
        return e

    def ell(c, r, sz, q=None, st=3.0):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        e.radius = r * K
        e.size_x, e.size_y, e.size_z = sz
        if q is not None:
            e.rotation = q
        e.stiffness = st
        return e

    L, Dh = KB_L, KB_D / 2
    u = Vector((0.0, -1.0, 0.0))      # poignet -> jointures : vers l'interieur du clavier, derriere lui
    n = Vector((0.0, 0.0, 1.0))       # la paume regarde le dessous du boitier
    gax = n.cross(u)                  # index (haut, vers ESC) -> auriculaire (bas, vers le bout)
    hx = float(A("hand_x", "0.036"))
    pc = Vector((L - hx, Dh + 0.004, -0.026))
    ell(pc, 0.05, (0.34, 0.92, 1.0), basis_quat(n, gax, u))
    ell(pc - u * 0.03 + gax * -0.012 - n * 0.002, 0.034, (0.7, 1.0, 0.85))      # talon / base du pouce
    fingers = [(-0.028, (0.042, 0.025, 0.021), 0.0105), (-0.005, (0.046, 0.028, 0.022), 0.011),
               (0.017, (0.043, 0.026, 0.021), 0.0105), (0.037, (0.034, 0.021, 0.019), 0.0095)]
    flex = [math.radians(float(v)) for v in A("flex", "8,14,12").split(",")]
    for (off, lens, rad) in fingers:
        knuck = pc + u * (0.044 - 0.003 * abs(off) / 0.03) + gax * off + n * 0.006
        ell(knuck, rad * 1.2, (1.0, 1.0, 1.0))
        p0 = knuck
        phi = 0.0
        for s_ in range(3):
            phi += flex[s_]
            d = u * math.cos(phi) + n * math.sin(phi)
            p1 = p0 + d * lens[s_]
            cap(p0, p1, rad * (1.0 - 0.07 * s_))
            p0 = p1
    # pouce : contourne la tranche droite et se pose sur le pave numerique
    t0 = pc + gax * -0.026 + n * 0.012 + u * 0.004
    t1 = Vector((L - hx - 0.016, Dh + 0.006, 0.024))
    t2 = Vector((L - hx - 0.02, Dh - 0.03, 0.0385))
    t3 = Vector((L - hx - 0.024, Dh - 0.066, 0.0372))
    cap(t0, t1, 0.0145)
    cap(t1, t2, 0.0135)
    cap(t2, t3, 0.0125)
    ell(t3 + (t3 - t2).normalized() * 0.004, 0.0122, (1.0, 1.0, 0.85))
    # poignet, dans l'axe de l'avant-bras
    wl = pc - u * 0.05
    cap(pc - u * 0.02, wl + d_local * 0.035, 0.031)
    return ob, wl


EXIT = from_screen(float(A("elx", "0.92")), float(A("ely", "-0.04")), float(A("eld", "0.7")))
_wl0 = Vector((KB_L - float(A("hand_x", "0.036")), KB_D / 2 + 0.054, -0.026))
D_LOCAL = ((KBI @ EXIT) - _wl0).normalized()
HAND, WRIST_L = build_hand(KB, D_LOCAL)
WRIST = KBW @ WRIST_L


def tube(a, b, r1, r2, mat, name, verts=32):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.normalized().to_track_quat("Z", "Y").to_euler()
    o = kit.cone(loc=(a + b) / 2, r1=r1, r2=r2, depth=d.length, rot=(q.x, q.y, q.z), material=mat, verts=verts, name=name)
    return o


def build_sleeve():
    """Manchette du gant (jaune, evasee) puis manche orange de 4,5 cm de rayon avec bande reflechissante,
    qui sort par le coin bas droit."""
    exit_ = EXIT
    d = (exit_ - WRIST).normalized()
    m_sl = kit.mat("Sleeve", tuple(float(v) for v in A("sl_col", "0.32,0.035,0.0").split(",")), 0.6, sss=0.0,
                   emission=(1.0, 0.2, 0.0), strength=float(A("sl_e", "0.25")))
    m_ref = kit.mat("Reflect", (0.78, 0.8, 0.82), 0.25, metal=0.6, emission=(0.7, 0.85, 1.0), strength=float(A("refl_e", "0.6")))
    s = KBS
    w0 = WRIST - d * 0.01 * s
    tube(w0, w0 + d * 0.10 * s, 0.034 * s, 0.05 * s, M_GLOVE, "GloveCuff")
    tor = kit.torus(loc=w0 + d * 0.10 * s, r1=0.05 * s, r2=0.006 * s, material=M_GLOVE, name="CuffRim")
    tor.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    tube(w0 + d * 0.06 * s, exit_ + d * 0.05, 0.045 * s, 0.05 * s, m_sl, "Sleeve")
    b0 = w0 + d * 0.16 * s
    tube(b0, b0 + d * 0.035 * s, 0.0465 * s, 0.0468 * s, m_ref, "ReflectBand")
    print("SLEEVE wrist", scr(WRIST), "exit", scr(exit_))


build_sleeve()


# --- cordon spirale qui fouette, debranche (fiche au bout)
def catmull(pts_, n_per=24):
    out = []
    P_ = [pts_[0]] + list(pts_) + [pts_[-1]]
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(n_per):
            t = k / n_per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P_[-2])
    return out


def build_cord():
    start = kbw(KB_L * 0.68, KB_D / 2 + 0.004, 0.009)
    out0 = start + (KBW.to_3x3() @ Vector((0, 1, 0))).normalized() * 0.03
    ctrl = [start, out0]
    for tok in A("cord", "0.84,0.25,0.85;0.885,0.35,0.72;0.85,0.45,0.66;0.905,0.54,0.6").split(";"):
        sx_, sy_, sd_ = (float(v) for v in tok.split(","))
        ctrl.append(from_screen(sx_, sy_, sd_))
    path = catmull(ctrl, int(A("cord_res", "260")))
    # spirale autour de la ligne moyenne
    R, pitch = 0.0065, 0.0085
    pts_ = []
    acc = 0.0
    ref = Vector((0, 0, 1))
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        if t.length < 1e-9:
            continue
        t.normalize()
        if i > 0:
            acc += (p - path[i - 1]).length
        b1 = t.cross(ref)
        if b1.length < 1e-6:
            b1 = t.cross(Vector((1, 0, 0)))
        b1.normalize()
        b2 = t.cross(b1)
        coil = min(1.0, acc / 0.04)    # la spirale demarre apres 4 cm de cordon droit
        ang = 2 * math.pi * acc / pitch
        pts_.append(p + (b1 * math.cos(ang) + b2 * math.sin(ang)) * R * coil)
    # suréchantillonner la spirale
    m_cord = kit.mat("Cord", (0.32, 0.31, 0.29), 0.45)
    cu = bpy.data.curves.new("Cord", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0022
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts_) - 1)
    for i, p in enumerate(pts_):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    cu.materials.append(m_cord)
    link(bpy.data.objects.new("Cord", cu))
    # fiche au bout du cordon
    end, prev = path[-1], path[-6]
    dd = (end - prev).normalized()
    q = dd.to_track_quat("Z", "Y").to_euler()
    kit.cube(loc=end + dd * 0.012, size=(0.012, 0.007, 0.024), rot=(q.x, q.y, q.z), material=m_cord, bevel=0.0015, name="PlugBody")
    kit.cube(loc=end + dd * 0.032, size=(0.0105, 0.0045, 0.014), rot=(q.x, q.y, q.z), material=M_HANDLE, bevel=0.0008, name="PlugTip")
    print("CORD pts", len(pts_), "start", scr(start), "end", scr(end))


build_cord()


# --- post-it gondole colle sur le boitier, cote camera
def build_postit():
    sz = float(A("pi_size", "0.10"))
    m_pi = bpy.data.materials.new("PostIt")
    gg = G(m_pi)
    o_ = gg.out()
    b_ = gg.node("ShaderNodeBsdfPrincipled")
    gg.link(b_.outputs[0], o_.inputs["Surface"])
    _pc = tuple(float(v) for v in A("pi_col", "0.45,0.3,0.0").split(","))
    b_.inputs["Base Color"].default_value = _pc + (1,)
    b_.inputs["Roughness"].default_value = 0.85
    b_.inputs["Specular IOR Level"].default_value = 0.0   # pas de voile bleu des lumieres froides sur le papier
    b_.inputs["Subsurface Weight"].default_value = 0.15
    b_.inputs["Emission Color"].default_value = (1.0, 0.75, 0.04, 1)
    b_.inputs["Emission Strength"].default_value = float(A("pi_e", "0.3"))
    m_ink = kit.mat("Ink", (0.01, 0.015, 0.05), 0.55)
    bm_ = bmesh.new()
    bmesh.ops.create_grid(bm_, x_segments=24, y_segments=24, size=1.0)
    mx_ = max(max(abs(v.co.x), abs(v.co.y)) for v in bm_.verts)
    for v in bm_.verts:
        v.co *= (sz / 2) / mx_
    ngrid = len(bm_.faces)
    me = bpy.data.meshes.new("PostIt")
    bm_.to_mesh(me)
    bm_.free()
    me.materials.append(m_pi)
    me.materials.append(m_ink)
    # texte au feutre : capitales epaissies, lignes un peu de travers
    lines = A("pi_txt", "SHUT DOWN|RITA.|THERE IS|NO SWITCH.").split("|")
    dg = bpy.context.evaluated_depsgraph_get()
    bm_all = bmesh.new()
    bm_all.from_mesh(me)
    fs_ = sz * 0.16
    rr_ = random.Random(4)
    for li, line in enumerate(lines):
        t = text_obj(line, fs_, m_ink, font=kit.INTER, name="PiTxt", offset=fs_ * 0.055, align="LEFT")
        t.data.align_x = "LEFT"
        bpy.context.view_layer.update()
        tm = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ang = math.radians(rr_.uniform(-3.5, 2.5))
        y0 = sz * 0.30 - li * sz * 0.205 - (0.012 if li >= 2 else 0.0)
        x0 = -sz * 0.43 + rr_.uniform(0.0, 0.006)
        Mt = Matrix.Translation((x0, y0, 0.0004)) @ Matrix.Rotation(ang, 4, "Z")
        tm.transform(Mt)
        bm_all.from_mesh(tm)
        bpy.data.objects.remove(t)
    # soulignement de RITA.
    x0, y1 = -sz * 0.43, sz * 0.30 - sz * 0.205 - fs_ * 0.28
    v = [bm_all.verts.new((x0 + dx, y1 + dy, 0.0004)) for (dx, dy) in ((0, 0), (sz * 0.46, 0.002), (sz * 0.46, 0.002 + fs_ * 0.11), (0, fs_ * 0.11))]
    fu = bm_all.faces.new(v)
    bm_all.to_mesh(me)
    bm_all.free()
    # les faces du texte ont ete ajoutees apres la grille : materiau encre
    for i, p in enumerate(me.polygons):
        p.material_index = 0 if i < ngrid else 1
    # origine sur le bord colle (en haut) : seul le bas se souleve
    me.transform(Matrix.Translation((0, -sz / 2, 0)))
    ob = link(bpy.data.objects.new("PostIt", me))
    ob.parent = KB
    px, py = float(A("pi_x", "0.235")), float(A("pi_y", "-0.004"))
    # angle qui remet le texte droit a l'ecran, plus un leger biais
    kx = (KBW.to_3x3() @ Vector((1, 0, 0))).normalized()
    ky = (KBW.to_3x3() @ Vector((0, 1, 0))).normalized()
    upright = math.atan2(CX.dot(ky), CX.dot(kx))
    rz = upright + math.radians(float(A("pi_rot", "-7")))
    top = Vector((px, py, 0)) + Vector((-math.sin(rz), math.cos(rz), 0)) * sz / 2
    ob.location = (top.x, top.y, 0.0156 + 0.0088 + 0.0006)
    ob.rotation_euler = (0, 0, rz)
    md = ob.modifiers.new("Bend", "SIMPLE_DEFORM")
    md.deform_method = "BEND"
    md.deform_axis = "X"
    md.angle = math.radians(float(A("pi_bend", "15")))
    print("POSTIT", scr(KBW @ Vector((px, py, 0.025))))
    return ob


build_postit()
print("KB end screen", scr(KB.matrix_world @ Vector((KB_L, 0, 0))))

# --- touches qui s'envolent (lisibles)
def flying_key(lab, wu, pos, size=1.0, seed=0, legend=True):
    rr = random.Random(seed)
    root = empty("Key_" + lab, pos)
    bm = bmesh.new()
    keycap_box(bm, 0, 0, wu, 1, z0=0.0)
    bm_box(bm, (0, 0, -0.002), (0.0055, 0.0055, 0.004), 1)
    kc = mesh_obj("Cap_" + lab, bm, [M_CAP, M_STEM])
    bevel(kc, 0.0009, 2, 30)
    kc.parent = root
    if legend and lab:
        sz = 0.0085 if len(lab) == 1 else (0.006 if len(lab) <= 3 else 0.0047)
        t = text_obj(lab, sz, M_LEG, font=MONO, name="Leg_" + lab, offset=0.00016)
        t.parent = root
        t.location = (0, 0, 0.0088 + 0.0002)
    toward = (C - Vector(pos)).normalized()
    ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
    ztilt = Matrix.Rotation(rr.uniform(0.15, 0.55), 3, ax) @ toward
    xh = Matrix.Rotation(rr.uniform(-0.45, 0.45), 3, toward) @ CX
    M = frame_matrix(pos, xh, ztilt)
    root.matrix_world = M @ Matrix.Scale(size, 4)
    return root


FLY = [
    # (legende, largeur, x ecran, y ecran, profondeur, echelle) : les raccourcis pour quitter
    ("ESC", 1.0, 0.60, 0.60, 0.42, 1.35),
    ("CTRL", 1.25, 0.53, 0.40, 0.62, 1.2),
    ("ALT", 1.25, 0.66, 0.73, 0.75, 1.2),
    ("Q", 1.0, 0.75, 0.66, 0.6, 1.2),
    ("DEL", 1.0, 0.57, 0.80, 0.9, 1.15),
    ("F4", 1.0, 0.49, 0.62, 1.0, 1.1),
]
if COMP == "A":
    FLY = [
        ("ESC", 1.0, 0.6, 0.245, 0.24, 1.8),
        ("CTRL", 1.25, 0.548, 0.335, 0.42, 1.7),
        ("Q", 1.0, 0.80, 0.85, 0.45, 1.7),
        ("ALT", 1.25, 0.865, 0.94, 0.62, 1.6),
        ("DEL", 1.0, 0.875, 0.70, 0.5, 1.6),
        ("F4", 1.0, 0.665, 0.16, 0.55, 1.5),
    ]
for i, (lab, wu, sx, sy, dep, s) in enumerate(FLY):
    flying_key(lab, wu, from_screen(sx, sy, dep), size=s, seed=20 + i)
# lumiere d'appoint tres proche de la camera : eclaire les touches volantes sans toucher au decor
_fill = kit.point(from_screen(0.5, 0.75, 0.05) + CX * 0.25, energy=float(A("fill_e", "2.5")), color=(0.85, 0.92, 1.0), radius=0.15)
_fill.data.specular_factor = 0.3
_fill.data.use_shadow = False
# lumiere froide douce sur le clavier, le gant et le post-it (pas de chaud hors du metre autour de l'impact)
_kl = kit.area(from_screen(0.62, 0.62, 0.2), kbw(KB_L * 0.7, 0, 0.02), size=0.5, energy=float(A("kb_e", "16")),
               color=tuple(float(v) for v in A("kb_col", "1.0,0.96,0.9").split(",")))
_kl.data.use_shadow = True


def limit(light, dist):
    try:
        light.data.use_custom_distance = True
        light.data.cutoff_distance = dist
    except Exception:
        pass
    return light


# --- etincelles : 70 % dans un cone de 50 degres qui file vers le visage
M_SPK_HOT = emis("SparkHot", (1.0, 0.78, 0.45), 70.0)
M_SPK = emis("Spark", (1.0, 0.42, 0.08), 40.0)
spk_hot = kit.cylinder(r=1.0, depth=1.0, material=M_SPK_HOT, verts=6, smooth=False, name="SpkHotProto")
spk = kit.cylinder(r=1.0, depth=1.0, material=M_SPK, verts=6, smooth=False, name="SpkProto")
rr = random.Random(77)
sets = {"hot": ([], [], []), "warm": ([], [], [])}
DEPTH_P = (P - C).dot(-CZ)
TGT = from_screen(PR["face"][0], PR["face"][1], DEPTH_P)
D0 = ((TGT - P).normalized() + N * float(A("cone_out", "0.35"))).normalized()
CONE = math.radians(float(A("cone", "50"))) / 2


def in_cone(axis, half, r_):
    ct = r_.uniform(math.cos(half), 1.0)
    st = math.sqrt(max(0.0, 1 - ct * ct))
    ph = r_.uniform(0, 2 * math.pi)
    a1 = axis.orthogonal().normalized()
    a2 = axis.cross(a1).normalized()
    return (axis * ct + (a1 * math.cos(ph) + a2 * math.sin(ph)) * st).normalized()


for i in range(int(A("nspk", "120"))):
    if rr.random() < 0.7:
        d = in_cone(D0, CONE, rr)
        dist = 0.05 + float(A("spk_reach", "0.7")) * rr.random() ** 1.25
    else:
        d = (N * rr.uniform(0.2, 0.8) + Vector((0, rr.uniform(-1, 1), rr.uniform(-0.6, 0.9)))).normalized()
        dist = 0.03 + 0.4 * rr.random() ** 1.6
    pos = P + d * dist + Vector((0, 0, -0.22 * dist * dist))
    vel = (d + Vector((0, 0, -0.45 * dist))).normalized()
    ln = (0.025 + 0.12 * rr.random()) * (1.15 - min(1.0, dist))
    r = 0.0009 + 0.0011 * rr.random()
    key = "hot" if dist < 0.14 or rr.random() < 0.08 else "warm"
    q = vel.to_track_quat("Z", "Y").to_euler()
    sets[key][0].append(tuple(pos))
    sets[key][1].append((q.x, q.y, q.z))
    sets[key][2].append((r, r, max(0.008, ln)))
kit.scatter(spk_hot, *sets["hot"], name="SparksHot")
kit.scatter(spk, *sets["warm"], name="Sparks")
# trainees courbes, dans le cone
trails = []
for i in range(int(A("ntrails", "10"))):
    d = in_cone(D0, CONE * 1.1, rr)
    v0 = rr.uniform(2.2, 4.5)
    t0 = rr.uniform(0.02, 0.12)
    t1 = t0 + rr.uniform(0.04, 0.1)
    pts_ = []
    for k in range(10):
        t = t0 + (t1 - t0) * k / 9.0
        pp = P + d * v0 * t + Vector((0, 0, -4.0 * t * t))
        pts_.append((pp.x, pp.y, pp.z, 0.3 + 0.7 * k / 9.0))
    trails.append(pts_)
multi_curve("SparkTrails", trails, 0.0013, M_SPK)
# eclair d'impact (contenu : il ne doit plus bruler le bout du clavier)
flash = kit.sphere(loc=P + N * 0.01, r=0.016, material=emis("Flash", (1.0, 0.85, 0.6), float(A("flash", "90"))), segments=16, name="Flash")
# pas de speculaire : sinon la lampe se reflete en disque blanc dans la vitre intacte
limit(kit.point(P + N * 0.12, energy=float(A("imp_e", "50")), color=(1.0, 0.55, 0.18), radius=0.03), 1.2).data.specular_factor = 0.0
_l2 = kit.point(P + N * 0.45 + Vector((0, -0.1, -0.25)), energy=20.0, color=(1.0, 0.5, 0.15), radius=0.1)
_l2.data.specular_factor = 0.0
_l2.data.use_shadow = False
limit(_l2, 1.1)


# halo : sprite emissif additif face camera
def glow_sprite(loc, radius, color, strength, name="Glow"):
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=radius, fill_type="TRIFAN", location=loc)
    o = bpy.context.object
    o.name = name
    m = bpy.data.materials.new(name + "M")
    g = G(m)
    out = g.out()
    ox, oy, oz = g.sep(g.obj())
    r = g.m("DIVIDE", g.m("SQRT", g.m("ADD", g.m("MULTIPLY", ox, ox), g.m("MULTIPLY", oy, oy))), radius)
    f = g.m("POWER", g.m("SUBTRACT", 1.0, r, clamp=True), 3.0)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], color)
    g.put(e.inputs["Strength"], g.m("MULTIPLY", f, strength))
    tr = g.node("ShaderNodeBsdfTransparent")
    ad = g.node("ShaderNodeAddShader")
    g.link(tr.outputs[0], ad.inputs[0])
    g.link(e.outputs[0], ad.inputs[1])
    g.link(ad.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    o.data.materials.append(m)
    o.matrix_world = frame_matrix(loc, CX, (C - Vector(loc)).normalized())
    return o


glow_sprite(P + N * 0.02, float(A("glow_r", "0.12")), (1.0, 0.55, 0.2), 5.0, "ImpactGlow")

# --- puces et broches dorees, debris de verre (moins nombreux, dans le cone)
M_GOLD = kit.mat("Gold", (1.0, 0.66, 0.2), float(A("gold_r", "0.12")), metal=1.0, emission=(1.0, 0.62, 0.18), strength=float(A("gold_e", "0.15")))
M_CHIP = kit.mat("Chip", (0.012, 0.012, 0.014), 0.3)
bm = bmesh.new()
bm_box(bm, (0, 0, 0.0003), (0.013, 0.013, 0.0006), 0)
bm_box(bm, (0, 0, 0.0011), (0.0105, 0.0105, 0.0016), 1)
chip = mesh_obj("ChipProto", bm, [M_GOLD, M_CHIP])
flake = kit.cube(size=(0.006, 0.004, 0.0005), material=M_GOLD, name="FlakeProto")
pin = kit.cylinder(r=0.0006, depth=0.012, material=M_GOLD, verts=6, smooth=False, name="PinProto")
bm = bmesh.new()
v1 = bm.verts.new((0, 0, 0))
v2 = bm.verts.new((0.012, 0.002, 0))
v3 = bm.verts.new((0.004, 0.009, 0))
bm.faces.new([v1, v2, v3])
shard = mesh_obj("ShardProto", bm, [M_GLASS])
shard.modifiers.new("Solid", "SOLIDIFY").thickness = 0.002
kit.apply_mods(shard)


def over_face(p):
    v = scr(p)
    return (0.29 < v[0] < 0.6 and v[1] > 0.44) or (0.09 < v[0] < 0.36 and 0.6 < v[1] < 0.85)


def air_points(n, seed, spread=1.0, dmin=0.04, dmax=1.0, scale=(0.7, 1.4)):
    r_ = random.Random(seed)
    pts_, rot_, scl_ = [], [], []
    for i in range(n):
        if r_.random() < 0.65:
            d = in_cone(D0, CONE * 1.3, r_)
        else:
            d = N * r_.uniform(0.1, 1.0) + Vector((0, r_.uniform(-1, 1), r_.uniform(-0.7, 1.0))) * spread
            d.normalize()
        dist = dmin + (dmax - dmin) * r_.random() ** 1.4
        p = P + d * dist + Vector((0, 0, -0.25 * dist * dist))
        if over_face(p):
            continue
        pts_.append(tuple(p))
        rot_.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
        s = r_.uniform(*scale)
        scl_.append((s, s, s))
    return pts_, rot_, scl_


def floor_points(n, seed, center, ext, scale=(0.7, 1.3)):
    r_ = random.Random(seed)
    pts_, rot_, scl_ = [], [], []
    for i in range(n):
        x = center[0] + r_.uniform(-ext[0], ext[0]) * (r_.random() ** 0.6)
        y = center[1] + r_.uniform(-ext[1], ext[1])
        pts_.append((x, y, 0.004))
        rot_.append((r_.uniform(-0.2, 0.2), r_.uniform(-0.2, 0.2), r_.uniform(0, 6.3)))
        s = r_.uniform(*scale)
        scl_.append((s, s, s))
    return pts_, rot_, scl_


DEB = float(A("deb", "0.5"))
kit.scatter(chip, *air_points(int(130 * DEB), 1, dmax=1.0, scale=(1.0, 1.8)), name="ChipsAir")


def near_points(n, seed, scale=(1.0, 1.6)):
    r_ = random.Random(seed)
    pts_, rot_, scl_ = [], [], []
    for i in range(n):
        sx_ = r_.uniform(0.58, 0.72)
        sy_ = r_.uniform(0.48, 0.78)
        dep = r_.uniform(0.45, 1.0)
        pts_.append(tuple(from_screen(sx_, sy_, dep)))
        rot_.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
        s_ = r_.uniform(*scale)
        scl_.append((s_, s_, s_))
    return pts_, rot_, scl_


kit.scatter(chip, *near_points(14, 31), name="ChipsNear")
kit.scatter(flake, *near_points(18, 32, scale=(1.2, 2.0)), name="FlakesNear")
kit.scatter(pin, *near_points(14, 33, scale=(1.2, 1.8)), name="PinsNear")

# --- le butin : barrettes de memoire et carte graphique verte crachees par la lame ejectee
M_PCB = kit.mat("Pcb", (0.035, 0.34, 0.12), 0.32, coat=0.7)


def orient_toward_cam(o, pos, seed, tilt=(0.25, 0.45), roll=0.5):
    r_ = random.Random(seed)
    toward_ = (C - Vector(pos)).normalized()
    ax_ = Vector((r_.uniform(-1, 1), r_.uniform(-1, 1), r_.uniform(-1, 1))).normalized()
    zt_ = Matrix.Rotation(r_.uniform(*tilt), 3, ax_) @ toward_
    o.matrix_world = frame_matrix(pos, Matrix.Rotation(r_.uniform(-roll, roll), 3, toward_) @ CX, zt_)
    return o


def ram_stick(name, pos, seed, scale=1.0):
    bm_ = bmesh.new()
    bm_box(bm_, (0, 0, 0), (0.133, 0.031, 0.0012), 0)
    for k in range(8):
        bm_box(bm_, (-0.056 + k * 0.016, 0.003, 0.0013), (0.011, 0.013, 0.0014), 1)
    for k in range(30):
        bm_box(bm_, (-0.0595 + k * 0.0041 + (0.004 if k >= 15 else 0.0), -0.0135, 0.0), (0.0028, 0.004, 0.0014), 2)
    o = mesh_obj(name, bm_, [M_PCB, M_CHIP, M_GOLD])
    bevel(o, 0.0003, 1, 35)
    orient_toward_cam(o, pos, seed)
    o.scale = (scale, scale, scale)
    return o


def build_gpu(pos, seed, scale=1.0):
    root = empty("GPU", pos)
    m_sh = kit.mat("GpuShroud", (0.035, 0.037, 0.042), 0.38, metal=0.35)
    m_fan = kit.mat("GpuFanWell", (0.006, 0.006, 0.007), 0.6)
    m_bl = kit.mat("GpuFanBlade", (0.05, 0.052, 0.058), 0.42)
    m_gl = emis("GpuGlow", (0.25, 1.0, 0.4), float(A("gpu_glow", "5")))
    m_br = kit.mat("GpuBracket", (0.6, 0.62, 0.65), 0.25, metal=1.0)
    bm_ = bmesh.new()
    bm_box(bm_, (0, 0, 0), (0.24, 0.112, 0.0016), 0)                      # carte verte
    bm_box(bm_, (0.006, 0.004, 0.0158), (0.226, 0.102, 0.028), 1)         # carenage
    bm_box(bm_, (0.006, 0.0558, 0.0158), (0.2, 0.0035, 0.006), 2)         # liseré lumineux
    bm_box(bm_, (0.006, -0.0478, 0.0158), (0.2, 0.0035, 0.006), 2)
    bm_box(bm_, (-0.02, -0.0595, 0.0), (0.085, 0.008, 0.0018), 3)          # connecteur dore
    bm_box(bm_, (-0.1215, 0.0, 0.009), (0.0016, 0.122, 0.02), 4)          # equerre
    for k in range(10):
        bm_box(bm_, (0.04 + k * 0.007, -0.03, -0.0035), (0.004, 0.004, 0.005), 5)  # composants dessous
    o = mesh_obj("GpuBody", bm_, [M_PCB, m_sh, m_gl, M_GOLD, m_br, M_CHIP])
    bevel(o, 0.0012, 2, 35)
    o.parent = root
    for fx in (-0.054, 0.062):
        w = kit.cylinder(loc=(fx, 0.004, 0.0302), r=0.044, depth=0.0016, material=m_fan, verts=40, name="FanWell")
        w.parent = root
        rg = kit.torus(loc=(fx, 0.004, 0.0302), r1=0.0445, r2=0.0018, material=m_gl, name="FanRing")
        rg.parent = root
        hb = kit.cylinder(loc=(fx, 0.004, 0.0315), r=0.014, depth=0.003, material=m_sh, verts=24, name="FanHub")
        hb.parent = root
        bmf = bmesh.new()
        for b in range(9):
            a = 2 * math.pi * b / 9 + 0.3
            vs = bm_box(bmf, (0.027, 0, 0), (0.03, 0.011, 0.0012), 0)
            R = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(0.35, 3, "X")
            for v in vs:
                v.co = R @ v.co
        fb = mesh_obj("FanBlades", bmf, [m_bl])
        fb.parent = root
        fb.location = (fx, 0.004, 0.0315)
    orient_toward_cam(root, pos, seed, tilt=(0.3, 0.5), roll=0.35)
    root.scale = (scale, scale, scale)
    return root


def build_blade():
    """Lame 1U (0,44 x 0,044 x 0,65 m) ejectee comme un toast, 0,4 m au-dessus de l'impact : sortie de 0,35 m,
    cabree de 12 degres, de travers et roulee vers la camera pour montrer ses entrailles (deux barrettes et la carte
    graphique manquent : ce sont elles qui volent)."""
    t = BLADE_TILT
    yaw = math.radians(float(A("blade_yaw", "22")))
    a = Vector((-math.cos(t) * math.cos(yaw), -math.cos(t) * math.sin(yaw), math.sin(t)))
    Q0 = Vector((GLASS_X, YI, P.z + BLADE_DZ))
    M = frame_matrix(Q0, a, Vector((0.0, 0.0, 1.0))) @ Matrix.Rotation(math.radians(float(A("blade_roll", "-50"))), 4, "X")
    m_bl = kit.mat("BladeMetal", (0.07, 0.075, 0.085), 0.35, metal=0.85)
    m_in = kit.mat("BladeInside", (0.012, 0.014, 0.018), 0.5, metal=0.3)
    m_bz = kit.mat("Bezel", (0.025, 0.027, 0.032), 0.35, metal=0.5)
    m_led = emis("BladeLED", (0.25, 0.75, 1.0), 30.0)
    m_err = emis("BladeErr", (1.0, 0.35, 0.05), 30.0)
    m_vent = kit.mat("Vent", (0.003, 0.003, 0.004), 0.7)
    m_hs = kit.mat("Heatsink", (0.42, 0.44, 0.48), 0.28, metal=1.0)
    m_slot = kit.mat("Slot", (0.01, 0.01, 0.012), 0.45)
    m_fanb = kit.mat("BladeFan", (0.02, 0.02, 0.024), 0.5)
    D_in = BLADE_D - BLADE_OUT
    cx_ = (BLADE_OUT - D_in) / 2
    W, H = BLADE_W, BLADE_H
    x_back = -D_in
    bm_ = bmesh.new()
    # bac ouvert : fond + flancs + arriere
    bm_box(bm_, (cx_, 0, -H / 2 + 0.0015), (BLADE_D, W, 0.003), 0)
    bm_box(bm_, (cx_, -W / 2 + 0.0015, 0), (BLADE_D, 0.003, H), 0)
    bm_box(bm_, (cx_, W / 2 - 0.0015, 0), (BLADE_D, 0.003, H), 0)
    bm_box(bm_, (x_back + 0.0015, 0, 0), (0.003, W, H), 0)
    bm_box(bm_, (cx_, 0, -H / 2 + 0.0032), (BLADE_D - 0.01, W - 0.008, 0.0005), 1)   # fond interieur sombre
    # facade avec oreilles, grille, LED, poignees
    bm_box(bm_, (BLADE_OUT + 0.006, 0, 0), (0.012, W + 0.036, H + 0.002), 2)
    for k in range(14):
        bm_box(bm_, (BLADE_OUT + 0.0123, -0.19 + k * 0.021, 0.002), (0.0015, 0.011, 0.026), 4)
    for k, yy in enumerate((0.13, 0.148, 0.166)):
        bm_box(bm_, (BLADE_OUT + 0.0124, yy, -0.012), (0.0015, 0.007, 0.005), 3 if k < 2 else 5)
    for sgn in (-1, 1):
        bm_box(bm_, (BLADE_OUT + 0.02, sgn * (W / 2 + 0.006), 0), (0.016, 0.006, 0.03), 6)
    # entrailles : deux radiateurs, huit emplacements de memoire (deux vides), fente de carte graphique vide, ventilateurs
    zf = -H / 2 + 0.0035
    for k, (hx_, hy_) in enumerate(((0.12, -0.1), (0.12, 0.1))):
        bm_box(bm_, (hx_, hy_, zf + 0.004), (0.085, 0.085, 0.008), 6)
        for f_ in range(11):
            bm_box(bm_, (hx_, hy_ - 0.04 + f_ * 0.008, zf + 0.008 + 0.012), (0.08, 0.0012, 0.024), 7)
    for k in range(8):
        sy_ = -0.19 + k * 0.016 if k < 4 else 0.13 + (k - 4) * 0.016
        bm_box(bm_, (0.0, sy_, zf + 0.004), (0.14, 0.006, 0.008), 8)
        if k not in (1, 5):
            bm_box(bm_, (0.0, sy_, zf + 0.008 + 0.014), (0.133, 0.0012, 0.03), 9)
    bm_box(bm_, (-0.12, -0.05, zf + 0.004), (0.09, 0.008, 0.008), 8)       # fente PCIe vide
    for k in range(4):
        bm_box(bm_, (-0.2, -0.15 + k * 0.1, zf + 0.018), (0.03, 0.08, 0.036), 10)
    o = mesh_obj("Blade", bm_, [m_bl, m_in, m_bz, m_led, m_vent, m_err, M_HANDLE, m_hs, m_slot, M_PCB, m_fanb])
    bevel(o, 0.0012, 1, 35)
    o.matrix_world = M
    front = M @ Vector((BLADE_OUT + 0.05, 0.15, 0))
    limit(kit.point(front, energy=0.6, color=(0.3, 0.8, 1.0), radius=0.01), 0.5).data.specular_factor = 0.0
    # petite lumiere froide dans le bac (on voit les entrailles)
    limit(kit.point(M @ Vector((0.05, 0.0, 0.08)), energy=float(A("blade_in_e", "1.2")), color=(0.6, 0.85, 1.0), radius=0.05), 0.4).data.specular_factor = 0.0
    print("BLADE front", scr(M @ Vector((BLADE_OUT, 0, 0))), "glass", scr(Q0))
    return o, M


BLADE, BLADE_M = build_blade()
BLADE_FRONT = BLADE_M @ Vector((BLADE_OUT, 0, 0))
LOOT = {
    "gpu": [float(v) for v in A("gpu", "0.635,0.835,1.15").split(",")],
    "ram1": [float(v) for v in A("ram1", "0.715,0.905,0.9").split(",")],
    "ram2": [float(v) for v in A("ram2", "0.745,0.775,1.05").split(",")],
}
build_gpu(from_screen(*LOOT["gpu"]), 51, scale=float(A("gpu_s", "1.0")))
ram_stick("Ram1", from_screen(*LOOT["ram1"]), 41)
ram_stick("Ram2", from_screen(*LOOT["ram2"]), 42)
# petit sillage de puces entre la lame et le butin
_tp, _tr, _ts = [], [], []
_r = random.Random(12)
for i in range(int(A("ntrail_chips", "18"))):
    tgt_ = from_screen(*LOOT[["gpu", "ram1", "ram2"][i % 3]])
    u_ = _r.uniform(0.15, 0.9)
    p_ = BLADE_FRONT.lerp(tgt_, u_) + Vector((_r.uniform(-0.03, 0.03), _r.uniform(-0.03, 0.03), _r.uniform(-0.03, 0.03)))
    _tp.append(tuple(p_))
    _tr.append((_r.uniform(0, 6.3), _r.uniform(0, 6.3), _r.uniform(0, 6.3)))
    s_ = _r.uniform(0.9, 1.5)
    _ts.append((s_, s_, s_))
kit.scatter(chip, _tp, _tr, _ts, name="ChipsTrail")

kit.scatter(flake, *air_points(int(260 * DEB), 2, dmax=1.0), name="FlakesAir")
kit.scatter(pin, *air_points(int(220 * DEB), 3, dmax=0.9), name="PinsAir")
kit.scatter(shard, *air_points(int(110 * DEB), 4, dmin=0.06, dmax=0.7, scale=(0.8, 2.6)), name="ShardsAir")
FC = (0.85, YI - 0.4)
kit.scatter(chip, *floor_points(180, 5, FC, (0.45, 1.3)), name="ChipsFloor")
kit.scatter(flake, *floor_points(300, 6, FC, (0.5, 1.4)), name="FlakesFloor")
kit.scatter(pin, *floor_points(200, 7, FC, (0.5, 1.4)), name="PinsFloor")
kit.scatter(shard, *floor_points(600, 8, (0.95, YI), (0.3, 1.1), scale=(0.6, 2.5)), name="ShardsFloor")
# quelques touches deja tombees au sol
for i, (lab, sx_, sy_) in enumerate((("R", 0.62, YI - 0.6), ("5", 0.75, YI - 1.1), ("", 0.5, YI - 0.2), ("Z", 0.9, YI - 1.5))):
    fk = flying_key(lab, 1.0, (sx_, sy_, 0.012), size=1.0, seed=60 + i)
    fk.matrix_world = Matrix.Translation((sx_, sy_, 0.0)) @ Matrix.Rotation(random.Random(i).uniform(0, 6.3), 4, "Z")


# --- "-2 IQ" qui jaillit de l'impact
def iq_popup():
    sx_, sy_, dep = (float(v) for v in A("iqpop", "0.64,0.66,1.0").split(","))
    pos = from_screen(sx_, sy_, dep)
    # 60 px de haut a 1080p : hauteur de capitale = 60 px
    capm = float(A("iq_px", "60")) / (1080.0 / (2 * dep * TANV))
    size = capm / 0.727
    txt = A("iq_txt", "−2 IQ")
    m_amb = emis("IQPop", (1.0, 0.46, 0.06), float(A("iq_e", "6")))
    m_line = kit.mat("IQPopLine", (0.012, 0.006, 0.002), 0.6)
    xh = Matrix.Rotation(math.radians(float(A("iq_rot", "9"))), 3, (C - pos).normalized()) @ CX
    M = frame_matrix(pos, xh, (C - pos).normalized())
    for k, (mat_, off, dz) in enumerate(((m_amb, 0.05, 0.0), (m_line, 0.16, -0.002))):
        t = text_obj(txt, size, mat_, font=kit.INTER, offset=size * off, name="IQPop%d" % k)
        t.matrix_world = M @ Matrix.Translation((0, 0, dz))
    # deux echos qui retracent le jaillissement depuis l'impact
    back = (P - pos)
    for k, (f_, st_) in enumerate(((float(A("iq_echo", "0.22")), float(A("iq_echo_e", "0.0"))),)):
        me_ = emis("IQGhost%d" % k, (1.0, 0.42, 0.05), st_, blended=True)
        t = text_obj(txt, size * (1 - 0.08 * (k + 1)), me_, font=kit.INTER, offset=size * 0.05, name="IQGhost%d" % k)
        t.matrix_world = Matrix.Translation(back * f_) @ M @ Matrix.Translation((0, 0, -0.01 * (k + 1)))
    print("IQPOP", scr(pos), "size", round(size, 4))


iq_popup()


# --- fenetre-hologramme de RITA : le pot-de-vin
def holo_panel_mat(name, color, strength, W, H, dim=0.32, scan=0.0075, rim_w=0.05):
    m = bpy.data.materials.new(name)
    g = G(m)
    out = g.out()
    ox, oy, oz = g.sep(g.obj())
    s = g.m("SINE", g.m("MULTIPLY", oy, 2 * math.pi / scan))
    s = g.m("ADD", g.m("MULTIPLY", s, 0.3), 0.7)
    ex = g.m("SUBTRACT", W / 2, g.m("ABSOLUTE", ox))
    ey = g.m("SUBTRACT", H / 2, g.m("ABSOLUTE", oy))
    ed = g.m("MINIMUM", ex, ey)
    rim = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("DIVIDE", ed, rim_w), clamp=True), 2.0)
    k = g.m("ADD", g.m("MULTIPLY", rim, 1.6), 0.3)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], color)
    g.put(e.inputs["Strength"], g.m("MULTIPLY", g.m("MULTIPLY", k, s), strength))
    tr = g.node("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (dim, dim * 1.05, dim * 1.12, 1)
    ad = g.node("ShaderNodeAddShader")
    g.link(tr.outputs[0], ad.inputs[0])
    g.link(e.outputs[0], ad.inputs[1])
    g.link(ad.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    return m


def flat_quad(name, w, h, mat, loc, parent, z=0.0):
    bm_ = bmesh.new()
    vs = [bm_.verts.new((x_, y_, 0)) for (x_, y_) in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    bm_.faces.new(vs)
    o = mesh_obj(name, bm_, [mat])
    o.parent = parent
    o.location = (loc[0], loc[1], z)
    return o


def rounded_rect(name, w, h, r, mat, loc, parent, z=0.0, seg=6):
    bm_ = bmesh.new()
    pts_ = []
    for (cx_, cy_, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts_.append((cx_ + r * math.cos(a), cy_ + r * math.sin(a)))
    vs = [bm_.verts.new((x_, y_, 0)) for (x_, y_) in pts_]
    bm_.faces.new(vs)
    o = mesh_obj(name, bm_, [mat])
    o.parent = parent
    o.location = (loc[0], loc[1], z)
    return o


def build_bribe_window():
    sx_, sy_, dep = (float(v) for v in A("win", "0.215,0.70,1.5").split(","))
    W, H = float(A("win_w", "0.70")), float(A("win_h", "0.32"))
    c = from_screen(sx_, sy_, dep)
    nrm_ = Matrix.Rotation(math.radians(float(A("win_turn", "15"))), 3, "Z") @ (C - c).normalized()
    xw = Vector((0, 0, 1)).cross(nrm_).normalized()
    root = empty("BribeWindow", c)
    root.matrix_world = frame_matrix(c, xw, nrm_)
    he = float(A("win_e", "1.0"))
    m_bg = holo_panel_mat("WinBG", (0.12, 0.55, 1.0), 0.55 * he, W, H, dim=0.2)
    m_bar = holo_panel_mat("WinBar", (0.25, 0.8, 1.0), 2.6 * he, W, 0.05, dim=0.5, rim_w=0.01)
    m_txt = emis("WinText", (0.82, 0.96, 1.0), float(A("wintxt_e", "6")))
    m_amb = emis("WinAmber", (1.0, 0.5, 0.08), float(A("wintxt_e", "6")))
    # encre en emission quasi noire : aucun reflet speculaire de la lumiere rasante (qui delavait RITA et ACCEPT)
    m_dark = emis("WinInk", (0.002, 0.004, 0.008), 1.0)
    m_cyan = emis("BtnCyan", (0.1, 0.72, 1.0), 1.5 * he)
    m_btn_a = emis("BtnAmber", (1.0, 0.36, 0.03), 1.7 * he)
    m_white = emis("CursorWhite", (1.0, 1.0, 1.0), 4.0)
    m_frame = emis("WinFrame", (0.45, 0.9, 1.0), 5.0 * he)
    flat_quad("WinPanel", W, H, m_bg, (0, 0), root, 0.0)
    # cadre fin
    fw = 0.0035
    for (w_, h_, x_, y_) in ((W, fw, 0, H / 2), (W, fw, 0, -H / 2), (fw, H, -W / 2, 0), (fw, H, W / 2, 0)):
        flat_quad("WinFrame", w_, h_, m_frame, (x_, y_), root, 0.001)
    # barre de titre : RITA + croix de fermeture
    bh = 0.05
    flat_quad("WinBar", W, bh, m_bar, (0, H / 2 - bh / 2), root, 0.0008)
    t = text_obj("RITA", 0.034, m_dark, font=kit.INTER, align="LEFT", offset=0.0026, name="WinTitle")
    t.parent = root
    t.location = (-W / 2 + 0.022, H / 2 - bh / 2 - 0.001, 0.002)
    for sgn in (-1, 1):
        q_ = flat_quad("WinX", 0.026, 0.0045, m_dark, (W / 2 - 0.03, H / 2 - bh / 2), root, 0.002)
        q_.rotation_euler = (0, 0, sgn * math.radians(45))
    # message
    fsz = float(A("win_font", "0.078"))
    l1 = A("win_l1", "I'll pay you $5")
    l2 = A("win_l2", "to stop.")
    ty = H / 2 - bh - 0.012
    t1 = text_obj(l1, fsz, m_txt, font=kit.INTER, align="LEFT", offset=fsz * 0.045, name="WinMsg1")
    t1.data.materials.append(m_amb)
    if "$" in l1:
        i0 = l1.index("$")
        for i in range(i0, len(l1)):
            t1.data.body_format[i].material_index = 1
    t1.parent = root
    t1.location = (-W / 2 + 0.032, ty - fsz * 0.52, 0.002)
    t2 = text_obj(l2, fsz, m_txt, font=kit.INTER, align="LEFT", offset=fsz * 0.045, name="WinMsg2")
    t2.parent = root
    t2.location = (-W / 2 + 0.032, ty - fsz * 1.62, 0.002)
    # boutons
    bw, bhh = (W - 0.032 * 2 - 0.03) / 2, float(A("btn_h", "0.058"))
    by = -H / 2 + 0.018 + bhh / 2
    for k, (lab, mbtn) in enumerate((("ACCEPT", m_cyan), ("SMASH", m_btn_a))):
        bx = -W / 2 + 0.032 + bw / 2 + k * (bw + 0.03)
        rounded_rect("Btn" + lab, bw, bhh, 0.01, mbtn, (bx, by), root, 0.0015)
        tb = text_obj(lab, bhh * 0.62, m_dark, font=kit.INTER, offset=bhh * 0.62 * 0.075, name="BtnTxt" + lab)
        tb.parent = root
        tb.location = (bx, by - 0.001, 0.003)
        if lab == "SMASH":
            sbx, sby = bx, by
    # curseur de souris pose sur SMASH
    cs = float(A("cursor", "0.05"))
    arrow = [(0, 0), (0, -0.78), (0.19, -0.6), (0.33, -0.92), (0.45, -0.87), (0.31, -0.56), (0.55, -0.56)]
    for k, (mat_, grow, dz) in enumerate(((m_dark, 0.12, 0.004), (m_white, 0.0, 0.0055))):
        cx0 = sum(p[0] for p in arrow) / len(arrow)
        cy0 = sum(p[1] for p in arrow) / len(arrow)
        bm_ = bmesh.new()
        vs = []
        for (x_, y_) in arrow:
            dx, dy = x_ - cx0, y_ - cy0
            ln = math.hypot(dx, dy) or 1.0
            vs.append(bm_.verts.new(((x_ + dx / ln * grow * 0.3) * cs, (y_ + dy / ln * grow * 0.3) * cs, 0)))
        bm_.faces.new(vs)
        co_ = mesh_obj("Cursor%d" % k, bm_, [mat_])
        co_.parent = root
        co_.location = (sbx + bw * 0.12, sby + bhh * 0.1, dz)
        co_.rotation_euler = (0, 0, math.radians(8))
    # un peu de lumiere cyan sur les baies de gauche
    lw = kit.area(c + nrm_ * -0.05, c + nrm_ * -2.0 + Vector((-1.0, 0, -0.4)), size=W, energy=float(A("win_light", "25")), color=(0.3, 0.75, 1.0))
    lw.data.use_shadow = False
    print("WINDOW", scr(c), "corners", scr(root.matrix_world @ Vector((-W / 2, H / 2, 0))), scr(root.matrix_world @ Vector((W / 2, -H / 2, 0))))
    return root


build_bribe_window()

# ------------------------------------------------------------------ lumiere froide rasante sur les facades de gauche
_gz = kit.area((float(A("gx", "-0.85")), float(A("gy", "2.6")), float(A("gz", "3.0"))), (-1.25, float(A("gty", "12")), 0.7),
               size=1.0, energy=float(A("graze_e", "500")), color=(0.7, 0.9, 1.0))
_gz.data.shape = "RECTANGLE"
_gz.data.size = 1.0
_gz.data.size_y = 4.0

# ------------------------------------------------------------------ atmosphere et post
FOG = float(A("fog", "0.016"))


def hall_fog(dens):
    """Brume du hall : dense pres du sol, plus legere en hauteur (le visage reste net), et qui s'illumine
    vers le fond pour que l'allee se dissolve dans un halo bleu glacier au lieu de buter sur un mur."""
    m = bpy.data.materials.new("HallFog")
    g = G(m)
    out = g.out()
    vol = g.node("ShaderNodeVolumePrincipled")
    g.link(vol.outputs[0], out.inputs["Volume"])
    wx, wy, wz = g.sep(g.pos())

    def mr(v, a, b, c_, d_):
        n = g.node("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.clamp = True
        g.put(n.inputs["Value"], v)
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = c_
        n.inputs["To Max"].default_value = d_
        return n.outputs["Result"]

    hz = mr(wz, 4.0, 40.0, 1.0, float(A("fog_top", "0.28")))
    g.put(vol.inputs["Density"], g.m("MULTIPLY", hz, dens))
    vol.inputs["Color"].default_value = (0.70, 0.88, 1.0, 1)
    vol.inputs["Anisotropy"].default_value = 0.55
    gy = mr(wy, float(A("glow_y0", "35")), float(A("glow_y1", "300")), 0.0, 1.0)
    gzz = mr(wz, 3.0, float(A("glow_zt", "24")), 1.0, 0.0)
    vol.inputs["Emission Color"].default_value = (0.62, 0.85, 1.0, 1)
    g.put(vol.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", gy, gzz), float(A("fog_glow", "0.018"))))
    # la brume commence a quelques metres de la camera : premier plan net, profondeur qui se dissout
    y0f = float(A("fog_y0", "7"))
    y1f = HALL_END + 20
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (y0f + y1f) / 2, 16))
    o = bpy.context.object
    o.name = "Fog"
    o.scale = (70, y1f - y0f, 34)
    o.data.materials.append(m)
    return o


if FOG > 0:
    hall_fog(FOG)

if A("facecam", "0") == "1":
    cam.location = FACE_POS + Vector((0, -75, -6))
    kit.look_at(cam, FACE_POS)
    cam.data.lens = 50
print("SCREEN impact", scr(P), "face", scr(FACE_POS), "counter", scr(CNT_POS), "vp", scr((0, 300, 1.2)), "hold", scr(HOLD))
kit.post(bloom=float(A("bloom", "0.5")), threshold=float(A("thr", "1.0")), vignette=float(A("vig", "0.25")), mist=None, dispersion=0.0)
print("BUILD", round(time.time() - T0, 1), "s")


# ------------------------------------------------------------------ logo en touches de clavier (calque separe)
def logo_overlay(src, dst, pos=(0.26, 0.30), height=0.22, rita=True, sub=None, sub_pos=None, sub_height=0.034):
    """Logo FORCE / QUIT en touches beiges 3D (biseau, legendes noires en Inter epaissie), Q sautee de travers
    avec une etincelle, RITA sur une touche Entree rouge. Rendu dans une 2e scene sur fond transparent puis fusionne."""
    import shutil
    import subprocess
    main = bpy.context.scene
    rx, ry = main.render.resolution_x, main.render.resolution_y
    Wf = 16.0
    Hf = Wf * ry / rx
    ls = bpy.data.scenes.new("LogoCard")
    ls.render.engine = "BLENDER_EEVEE"
    ls.render.resolution_x, ls.render.resolution_y = rx, ry
    ls.render.resolution_percentage = main.render.resolution_percentage
    ls.render.film_transparent = True
    ls.render.image_settings.file_format = "PNG"
    ls.render.image_settings.color_mode = "RGBA"
    ls.eevee.taa_render_samples = int(A("logo_samples", "32"))
    ls.eevee.use_shadows = True
    try:
        ls.view_settings.view_transform = "AgX"
        ls.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    ls.view_settings.exposure = float(A("logo_exp", "0.0"))
    wd = bpy.data.worlds.new("LogoWorld")
    try:
        wd.use_nodes = True
    except Exception:
        pass
    bgn = wd.node_tree.nodes.get("Background")
    if bgn is not None:
        bgn.inputs["Color"].default_value = (0.32, 0.36, 0.42, 1)
        bgn.inputs["Strength"].default_value = float(A("logo_amb", "0.6"))
    ls.world = wd
    cd = bpy.data.cameras.new("LogoCam")
    cd.type = "ORTHO"
    cd.ortho_scale = Wf
    camo = bpy.data.objects.new("LogoCam", cd)
    ls.collection.objects.link(camo)
    camo.location = (0, 0, 20)
    ls.camera = camo

    def lk(o):
        ls.collection.objects.link(o)
        return o

    cap_m = bpy.data.materials.new("LogoCap")
    gg = G(cap_m)
    o_ = gg.out()
    b_ = gg.node("ShaderNodeBsdfPrincipled")
    gg.link(b_.outputs[0], o_.inputs["Surface"])
    b_.inputs["Base Color"].default_value = (0.70, 0.67, 0.60, 1)
    b_.inputs["Roughness"].default_value = 0.5
    b_.inputs["Subsurface Weight"].default_value = 0.1
    red_m = kit.mat("LogoRed", (0.62, 0.035, 0.03), 0.42)
    leg_m = kit.mat("LogoLegend", (0.008, 0.008, 0.01), 0.5)
    legw_m = kit.mat("LogoLegendW", (0.9, 0.88, 0.84), 0.45)
    stem_m = kit.mat("LogoStem", (0.75, 0.32, 0.06), 0.4)
    sh_m = bpy.data.materials.new("LogoShadow")
    gg = G(sh_m)
    o_ = gg.out()
    ox, oy, oz = gg.sep(gg.obj())
    rr_ = gg.m("SQRT", gg.m("ADD", gg.m("MULTIPLY", ox, ox), gg.m("MULTIPLY", gg.m("MULTIPLY", oy, 2.4), gg.m("MULTIPLY", oy, 2.4))))
    fa = gg.m("POWER", gg.m("SUBTRACT", 1.0, gg.m("DIVIDE", rr_, 4.2), clamp=True), 1.6)
    trn = gg.node("ShaderNodeBsdfTransparent")
    hol = gg.node("ShaderNodeEmission")
    hol.inputs["Color"].default_value = (0.0, 0.004, 0.01, 1)
    mx = gg.node("ShaderNodeMixShader")
    gg.put(mx.inputs[0], gg.m("MULTIPLY", fa, float(A("logo_shadow", "0.6"))))
    gg.link(trn.outputs[0], mx.inputs[1])
    gg.link(hol.outputs[0], mx.inputs[2])
    gg.link(mx.outputs[0], o_.inputs["Surface"])
    sh_m.surface_render_method = "BLENDED"

    U = float(A("logo_u", "1.0"))
    root = bpy.data.objects.new("Logo", None)
    lk(root)

    def key(lab, wu, x, y, mat_=None, leg_mat=None, rot=(0, 0, 0), lift=0.0, fs_k=0.7):
        kr = bpy.data.objects.new("LK_" + lab, None)
        lk(kr)
        kr.parent = root
        bm_ = bmesh.new()
        w = wu * U - 0.07 * U
        d = U - 0.07 * U
        hgt = 0.46 * U
        bm_box(bm_, (0, 0, hgt / 2), (w, d, hgt), 0, top_scale=((w - 0.2 * U) / w, (d - 0.2 * U) / d))
        bm_box(bm_, (0, 0, -0.06 * U), (0.28 * U, 0.28 * U, 0.14 * U), 1)
        kc = bpy.data.meshes.new("LKm")
        bm_.to_mesh(kc)
        bm_.free()
        kc.materials.append(mat_ or cap_m)
        kc.materials.append(stem_m)
        ko = lk(bpy.data.objects.new("LKo_" + lab, kc))
        ko.parent = kr
        bv = ko.modifiers.new("Bevel", "BEVEL")
        bv.width = 0.045 * U
        bv.segments = 4
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(30)
        for p_ in kc.polygons:
            p_.use_smooth = True
        top_h = d - 0.2 * U
        cu = bpy.data.curves.new("LKt", "FONT")
        cu.body = lab
        cu.font = bpy.data.fonts.load(kit.INTER, check_existing=True)
        cu.size = top_h * fs_k / 0.727 if len(lab) == 1 else top_h * 0.5 / 0.727
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.offset = cu.size * 0.05
        cu.materials.append(leg_mat or leg_m)
        to = lk(bpy.data.objects.new("LKl_" + lab, cu))
        to.parent = kr
        to.location = (-0.32 * U if wu > 2 else 0.0, -0.005 * U, hgt + 0.004 * U)
        kr.location = (x, y, lift)
        kr.rotation_euler = rot
        return kr

    row1 = "FORCE"
    row2 = "QUIT"
    gap = 0.0
    y1, y2 = 0.53 * U, -0.53 * U
    x0 = -(len(row1) * U) / 2 - (0.95 if rita else 0.55) * U
    for i, ch in enumerate(row1):
        key(ch, 1, x0 + (i + 0.5) * U, y1)
    x2 = x0 + 0.5 * U
    qk = None
    for i, ch in enumerate(row2):
        if ch == "Q":
            qk = key(ch, 1, x2 + (i + 0.5) * U - 0.06 * U, y2 + 0.08 * U,
                     rot=(math.radians(-14), math.radians(12), math.radians(float(A("q_rot", "20")))), lift=0.55 * U)
        else:
            key(ch, 1, x2 + (i + 0.5) * U, y2)
    if rita:
        ex_ = x2 + (len(row2) + 0.15 + 1.125) * U
        ent = key("RITA", 2.25, ex_, y2, mat_=red_m, leg_mat=legw_m, fs_k=0.42)
        # fleche Entree (crochet) a droite de la legende
        bm_ = bmesh.new()
        hgt = 0.46 * U
        ax0, ay0 = 0.62 * U, 0.12 * U
        poly_ = [(ax0, ay0), (ax0, -0.06 * U), (ax0 - 0.2 * U, -0.06 * U), (ax0 - 0.2 * U, -0.13 * U), (ax0 - 0.33 * U, -0.03 * U),
                 (ax0 - 0.2 * U, 0.07 * U), (ax0 - 0.2 * U, 0.0), (ax0 - 0.055 * U, 0.0), (ax0 - 0.055 * U, ay0)]
        vs = [bm_.verts.new((x_, y_, hgt + 0.006 * U)) for (x_, y_) in poly_]
        bm_.faces.new(vs)
        arm = bpy.data.meshes.new("EnterArrow")
        bm_.to_mesh(arm)
        bm_.free()
        arm.materials.append(legw_m)
        aro = lk(bpy.data.objects.new("EnterArrow", arm))
        aro.parent = ent
    # etincelle sous la touche Q
    m_sp = bpy.data.materials.new("LogoSpark")
    gg = G(m_sp)
    o_ = gg.out()
    e_ = gg.node("ShaderNodeEmission")
    e_.inputs["Color"].default_value = (1.0, 0.62, 0.2, 1)
    e_.inputs["Strength"].default_value = 18.0
    gg.link(e_.outputs[0], o_.inputs["Surface"])
    qx, qy = x2 + 0.5 * U - 0.06 * U, y2 + 0.08 * U
    rs = random.Random(3)
    bm_ = bmesh.new()
    for k in range(int(A("q_sparks", "9"))):
        a = math.radians(200 + rs.uniform(-70, 70))
        r0 = rs.uniform(0.38, 0.5) * U
        r1 = r0 + rs.uniform(0.18, 0.42) * U
        wdt = rs.uniform(0.018, 0.03) * U
        cx_, cy_ = qx + 0.05 * U, qy - 0.05 * U
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        vs = [bm_.verts.new((cx_ + dx * r0 + nx * wdt, cy_ + dy * r0 + ny * wdt, 0.3 * U)),
              bm_.verts.new((cx_ + dx * r1, cy_ + dy * r1, 0.3 * U)),
              bm_.verts.new((cx_ + dx * r0 - nx * wdt, cy_ + dy * r0 - ny * wdt, 0.3 * U))]
        bm_.faces.new(vs)
    spm = bpy.data.meshes.new("LogoSparks")
    bm_.to_mesh(spm)
    bm_.free()
    spm.materials.append(m_sp)
    spo = lk(bpy.data.objects.new("LogoSparks", spm))
    spo.parent = root
    # ombre portee douce derriere le bloc
    bm_ = bmesh.new()
    vs = [bm_.verts.new((x_ * 4.6 * U, y_ * 2.0 * U, 0)) for (x_, y_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm_.faces.new(vs)
    shm = bpy.data.meshes.new("LogoShadow")
    bm_.to_mesh(shm)
    bm_.free()
    shm.materials.append(sh_m)
    sho = lk(bpy.data.objects.new("LogoShadow", shm))
    sho.parent = root
    sho.location = (0.35 * U, -0.1 * U, -0.6 * U)
    # lumieres : principale froide en haut a gauche, contre-jour cyan, touche chaude cote etincelle
    for (nm, rot, en, col) in (("LogoKey", (math.radians(38), math.radians(-28), math.radians(-20)), float(A("logo_key", "3.6")), (1.0, 0.98, 0.95)),
                                ("LogoRim", (math.radians(-62), math.radians(30), 0.0), float(A("logo_rim", "2.2")), (0.45, 0.85, 1.0)),
                                ("LogoWarm", (math.radians(60), math.radians(55), 0.0), float(A("logo_warm", "0.6")), (1.0, 0.6, 0.25))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = en
        ld.color = col
        ld.angle = math.radians(8)
        lo = lk(bpy.data.objects.new(nm, ld))
        lo.rotation_euler = rot
    # placement : bloc incline vers l'arriere pour montrer les jupes des touches, centre en pos, hauteur = height
    tilt = math.radians(float(A("logo_tilt", "-24")))
    root.rotation_euler = (tilt, 0, math.radians(float(A("logo_rz", "3"))))
    block_h = (2 * U + 0.06 * U) * math.cos(tilt) + 0.46 * U * abs(math.sin(tilt))
    sc_ = height * Hf / block_h
    root.scale = (sc_, sc_, sc_)
    root.location = ((pos[0] - 0.5) * Wf, (pos[1] - 0.5) * Hf, 0)
    if sub:
        cu = bpy.data.curves.new("LogoSub", "FONT")
        cu.body = sub
        cu.font = bpy.data.fonts.load(kit.INTER, check_existing=True)
        cu.size = sub_height * Hf / 0.72
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.offset = cu.size * 0.02
        cu.materials.append(kit._flat("LSubW", (0.78, 0.93, 1.0)))
        so = lk(bpy.data.objects.new("LogoSub", cu))
        sp_ = sub_pos or (pos[0], pos[1] - height * 0.68)
        so.location = ((sp_[0] - 0.5) * Wf, (sp_[1] - 0.5) * Hf, 5.0)
        cu2 = cu.copy()
        cu2.materials.clear()
        cu2.materials.append(kit._flat("LSubK", (0.005, 0.01, 0.02)))
        cu2.offset = cu.size * 0.09
        so2 = lk(bpy.data.objects.new("LogoSubLine", cu2))
        so2.location = (so.location.x, so.location.y, 4.9)
    tmp = os.path.splitext(dst)[0] + "_logolayer.png"
    ls.render.filepath = tmp
    bpy.ops.render.render(write_still=True, scene=ls.name)
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", src, "-i", tmp, "-filter_complex", "[0][1]overlay=0:0", "-frames:v", "1", dst], check=True)
    if A("keeplayer", "0") != "1":
        os.remove(tmp)
    bpy.data.scenes.remove(ls)
    print("LOGO", dst)


TP = PR["title"]
OUTP = kit.out_path()
_stem, _ext = os.path.splitext(OUTP)
CLEAN = _stem + "_clean" + (_ext or ".png")
if A("region", ""):
    # apercu de detail : seulement une zone de l'image (x0,y0,x1,y1 en fractions, origine en bas a gauche), sans logo
    x0_, y0_, x1_, y1_ = (float(v) for v in A("region").split(","))
    sc.render.use_border = True
    sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = x0_, y0_, x1_, y1_
    kit.render(OUTP)
elif A("dry", "0") != "1":
    kit.render(CLEAN)
    logo_overlay(CLEAN, OUTP, pos=TP, height=float(A("th", "0.22")), rita=A("rita", "1") == "1")
    if A("social", "0") == "1":
        # version reseaux sociaux / bande-annonce : avec l'accroche (jamais sur les capsules Steam)
        logo_overlay(CLEAN, _stem + "_social" + (_ext or ".png"), pos=TP, height=float(A("th", "0.22")), rita=A("rita", "1") == "1",
                     sub="A city-sized AI won't shut down. You brought a keyboard.", sub_pos=(TP[0], TP[1] - 0.155), sub_height=0.03)
