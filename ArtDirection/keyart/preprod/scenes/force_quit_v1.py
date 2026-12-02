# FORCE QUIT - key art
# Un coup de clavier de bureau dans une baie de serveurs, sous le visage geant de RITA qui supplie.
# Rendu : keyart/tools/render.sh scenes/force_quit.py sortie.png [pct=50 samples=16] [comp=A|B|C]
import os
import sys
import math
import random
import time

sys.path.insert(0, "/Users/simonpaterlo/Downloads/Jeu Claude/PreProd/keyart/tools")
import kit
import bpy
import bmesh
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
A = kit.arg
COMP = A("comp", "A")  # A = composition retenue ; B et C = esquisses ecartees
MONO = kit.FONTS + "/DejaVuSansMono.woff2"

sc = kit.setup(res=(1920, 1080), samples=64, look=A("look", "AgX - Punchy"), exposure=float(A("exp", "-0.1")))
ee = sc.eevee
ee.volumetric_end = 170.0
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
              yi=float(A("yi", "2.0")), pz=float(A("pz", "1.36")), face=(float(A("fx", "0.45")), float(A("fy", "0.675")), float(A("fd", "62"))),
              face_h=float(A("fh", "39")), pitch=None,
              counter=(float(A("ctx", "0.465")), float(A("cty", "0.475")), float(A("ctd", "13"))), title=(float(A("tlx", "0.3")), float(A("tly", "0.16"))),
              kb_hold=(float(A("khx", "0.92")), float(A("khy", "-0.08")), float(A("khd", "0.62")))),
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


M_FRONT = mat_rack_front(float(A("led", "10")), float(A("bar", "1.4")))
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


YS = row_ys(-6.0, 165.0)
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
            if k > 0 and y > 120:
                continue
            pts.append((xf, y, 0.0))
            rots.append((0.0, 0.0, 0.0 if side < 0 else math.pi))
            pts.append((xb, y, 0.0))
            rots.append((0.0, 0.0, math.pi if side < 0 else 0.0))
kit.scatter(RACK, pts, rots, None, name="Racks")
HIT = kit.instance(RACK, (1.2, YI, 0.0), rot=(0, 0, math.pi), name="HitRack")
print("RACKS", len(pts), "YI", YI)

# sol
floor = kit.plane(loc=(0, 70, 0), size=1.0, material=M_FLOOR, name="Floor")
floor.scale = (90, 260, 1)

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
            for i in range(0, 56):
                y = -4.5 + i * 3.0
                if k > 0 and y > 120:
                    continue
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
kit.scatter(truss, [(0, -2 + i * 11.0, 17.5) for i in range(int(A("trussn", "3")))], None, None, name="Trusses")

# impulsion lumineuse dans un cable (la pensee de RITA)
# un faisceau de cables court sur l'aretes avant des baies de gauche ; la pensee y file vers le fond
CAB_X, CAB_Z = -1.24, 2.57
kit.cylinder(loc=(CAB_X, 60.0, CAB_Z), r=0.022, depth=132.0, rot=(math.pi / 2, 0, 0), material=M_CABLE, verts=12, name="EdgeCable")
kit.cylinder(loc=(CAB_X - 0.05, 60.0, CAB_Z - 0.012), r=0.016, depth=132.0, rot=(math.pi / 2, 0, 0), material=M_CABLE_B, verts=12, name="EdgeCable2")
pulse_y = float(A("pulsey", "9.0"))
for j in range(14):
    L = 0.32
    pc = kit.cylinder(loc=(CAB_X, pulse_y - j * 0.3, CAB_Z), r=0.03 - j * 0.0012, depth=L, rot=(math.pi / 2, 0, 0),
                      material=emis("Pulse%d" % j, (0.35, 0.95, 1.0), 60.0 * (0.78 ** j)), verts=12, name="Pulse")
_pl = kit.point((CAB_X + 0.15, pulse_y, CAB_Z - 0.05), energy=6.0, color=(0.3, 0.9, 1.0), radius=0.05)
_pl.data.specular_factor = 0.5
_pl.data.use_shadow = False

# ------------------------------------------------------------------ lumieres du hall
for i in range(5):
    y = -2.0 + i * 6.0
    L_ = kit.area((0, y, 4.5), (0, y, 0), size=1.0, energy=float(A("aisle_e", "90")), color=(0.7, 0.85, 1.0))
    L_.data.shape = "RECTANGLE"
    L_.data.size = 0.3
    L_.data.size_y = 2.4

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

    # cou et epaules
    neck = kit.cylinder(loc=(0, 0.1, -1.05), r=0.27, depth=0.8, material=m_bust, verts=48, name="Neck")
    neck.parent = root
    sh = kit.sphere(loc=(0, 0.16, -1.62), r=1.0, scale=(1.55, 0.6, 0.42), material=m_bust, segments=48, name="Shoulders")
    sh.parent = root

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

def make_counter(loc, text="IQ 14,000"):
    root = empty("Counter", loc)
    d = C - Vector(loc)
    root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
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
    t = text_obj(text, 0.66, m_led, font=MONO, name="CounterText", spacing=1.0)
    t.parent = root
    t.location = (0, -dd / 2 - 0.016, -0.03)
    t.rotation_euler = (math.radians(90), 0, 0)
    for sx_ in (-1, 1):
        cb = kit.cylinder(loc=(sx_ * w * 0.38, 0, h / 2 + 6.0), r=0.012, depth=12.0, material=M_DARK, verts=8, name="CounterCable")
        cb.parent = root
    gl = kit.area(Vector(loc) + (C - Vector(loc)).normalized() * 1.2, C, size=2.5, energy=120.0, color=(0.5, 0.85, 1.0))
    gl.data.use_shadow = False
    return root


CNT_POS = from_screen(PR["counter"][0], PR["counter"][1], PR["counter"][2])
make_counter(CNT_POS)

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
g.put(_e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", _f, float(A("crack", "4.0"))), 0.04))
g.link(_e.outputs[0], _o.inputs["Surface"])


M_SHARD_EDGE = kit.mat("ShardEdge", (0.6, 0.75, 0.85), 0.15, emission=(0.7, 0.9, 1.0), strength=float(A("sedge", "0.6")))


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
            # retrait pour la fissure
            shr = []
            for (u, v) in poly:
                du, dv = cu - u, cv - v
                L = math.hypot(du, dv) or 1.0
                k = min(0.0025, L * 0.2)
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
            elif i <= 6:
                ax = Vector((0, rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
                rot = Matrix.Rotation(rr.uniform(0.02, 0.09), 3, ax)
                off = N * rr.uniform(0.0, 0.012)
            else:
                ax = Vector((0, rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
                rot = Matrix.Rotation(rr.uniform(0.0, 0.025), 3, ax)
            th = 0.0035
            c3 = DOOR_C + UD * cu + VD * cv + off
            fv, bv = [], []
            for (u, v) in shr:
                l3 = UD * (u - cu) + VD * (v - cv)
                fv.append(bm.verts.new(c3 + rot @ (l3 + N * th / 2)))
                bv.append(bm.verts.new(c3 + rot @ (l3 - N * th / 2)))
            n_ = len(shr)
            ff = bm.faces.new(fv)
            ff.material_index = 0
            fb = bm.faces.new(list(reversed(bv)))
            fb.material_index = 0
            for k in range(n_):
                f = bm.faces.new([fv[k - 1], fv[k], bv[k], bv[k - 1]])
                f.material_index = 2 if fly else 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = mesh_obj("Fracture", bm, [M_GLASS, M_CRACK, M_SHARD_EDGE])
    print("SHARDS flying", len(flying))
    return ob


build_fracture()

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
    # cordon
    cord = [(KB_L * 0.62, KB_D / 2, 0.012), (KB_L * 0.64, KB_D / 2 + 0.05, 0.02), (KB_L * 0.75, KB_D / 2 + 0.12, 0.0),
            (KB_L * 0.95, KB_D / 2 + 0.16, -0.05), (KB_L * 1.25, KB_D / 2 + 0.12, -0.08), (KB_L * 1.6, KB_D / 2 + 0.2, -0.02), (KB_L * 2.2, KB_D / 2 + 0.3, 0.05)]
    cu = bpy.data.curves.new("Cord", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0026
    cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS")
    sp.points.add(len(cord) - 1)
    for i, p in enumerate(cord):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    sp.order_u = 4
    sp.use_endpoint_u = True
    sp.resolution_u = 24
    cu.materials.append(kit.mat("Cord", (0.02, 0.02, 0.022), 0.4))
    co = link(bpy.data.objects.new("Cord", cu))
    co.parent = root
    return root


KB = build_keyboard()
def build_glove(parent):
    mb = bpy.data.metaballs.new("GloveMB")
    mb.resolution = 0.004
    mb.render_resolution = 0.0025
    mb.threshold = 0.6
    ob = link(bpy.data.objects.new("Glove", mb))
    ob.parent = parent
    mb.materials.append(kit.noise_mat("Glove", (0.045, 0.048, 0.055), (0.11, 0.115, 0.125), scale=90.0, detail=5.0, rough=0.85, bump=0.35))

    def cap(a, b, r):
        a, b = Vector(a), Vector(b)
        e = mb.elements.new()
        e.type = "CAPSULE"
        e.co = (a + b) / 2
        e.radius = r
        e.size_x = (b - a).length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference((b - a).normalized())
        e.stiffness = 2.0
        return e

    def ell(c, r, sz):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        e.radius = r
        e.size_x, e.size_y, e.size_z = sz
        e.stiffness = 2.0
        return e

    L = KB_L
    # dos de la main pose sur les touches, cote extremite
    ell((L - 0.035, 0.025, 0.05), 0.056, (0.9, 1.0, 0.5))
    # quatre doigts qui traversent le clavier et s'enroulent sur le bord avant
    for i in range(4):
        x = L - 0.074 + i * 0.024
        cap((x, 0.0, 0.05), (x - 0.002, -0.055, 0.046), 0.0135 - i * 0.0007)
        cap((x - 0.002, -0.055, 0.046), (x - 0.002, -0.08, 0.02), 0.0128 - i * 0.0007)
        cap((x, 0.012, 0.058), (x, 0.03, 0.06), 0.012)
    # pouce qui passe derriere le bord arriere
    cap((L - 0.078, 0.052, 0.045), (L - 0.083, 0.09, 0.014), 0.015)
    # poignet
    cap((L - 0.01, 0.04, 0.055), (L + 0.06, 0.055, 0.075), 0.036)
    return ob


def tube(a, b, r1, r2, mat, name, verts=32):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.normalized().to_track_quat("Z", "Y").to_euler()
    o = kit.cone(loc=(a + b) / 2, r1=r1, r2=r2, depth=d.length, rot=(q.x, q.y, q.z), material=mat, verts=verts, name=name)
    return o


def build_sleeve(kb):
    bpy.context.view_layer.update()
    M = kb.matrix_world
    wrist = M @ Vector((KB_L + 0.06, 0.048, 0.072))
    elbow = from_screen(float(A("elx", "1.32")), float(A("ely", "-0.2")), float(A("eld", "0.75")))
    d = (elbow - wrist).normalized()
    m_sl = kit.mat("Sleeve", (0.012, 0.018, 0.035), 0.75)
    m_cuff = kit.mat("Cuff", (0.85, 0.28, 0.03), 0.6)
    m_ref = kit.mat("Reflect", (0.75, 0.78, 0.8), 0.3, metal=0.5, emission=(0.55, 0.8, 1.0), strength=0.25)
    tube(wrist - d * 0.03, wrist + d * 0.075, 0.05 * KBS, 0.054 * KBS, m_cuff, "Cuff")
    tube(wrist + d * 0.06, elbow, 0.06 * KBS, 0.085 * KBS, m_sl, "Sleeve")
    tube(wrist + d * 0.2, wrist + d * 0.245, 0.0655 * KBS, 0.0665 * KBS, m_ref, "Band")


if A("glove", "0") == "1":
    build_glove(KB)
    _sleeve_pending = True
else:
    _sleeve_pending = False
# orientation : l'extremite gauche (ESC) plantee dans la vitre, l'autre vers le coin bas droit
HOLD = from_screen(PR["kb_hold"][0], PR["kb_hold"][1], PR["kb_hold"][2])
xdir = (HOLD - P).normalized()
mid = P + xdir * KB_L * 0.6
zhint = (C - mid).normalized() + CY * float(A("kbtilt", "0.5"))
KBS = float(A("kbs", "1.4"))
KB.matrix_world = frame_matrix(P - xdir * 0.03 * KBS, xdir, zhint) @ Matrix.Scale(KBS, 4)
bpy.context.view_layer.update()
print("KB Y axis (rangee F en haut si z>0):", tuple(round(c, 2) for c in (KB.matrix_world.to_3x3() @ Vector((0, 1, 0)))))
if _sleeve_pending:
    build_sleeve(KB)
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
    # (legende, largeur, x ecran, y ecran, profondeur, echelle)
    ("ESC", 1.0, 0.60, 0.60, 0.42, 1.35),
    ("CTRL", 1.25, 0.53, 0.40, 0.62, 1.2),
    ("ALT", 1.25, 0.66, 0.73, 0.75, 1.2),
    ("Q", 1.0, 0.75, 0.66, 0.6, 1.2),
    ("DEL", 1.0, 0.57, 0.80, 0.9, 1.15),
    ("F4", 1.0, 0.49, 0.62, 1.0, 1.1),
    ("W", 1.0, 0.80, 0.80, 1.05, 1.0),
    ("1", 1.0, 0.70, 0.50, 0.95, 1.0),
    ("A", 1.0, 0.86, 0.47, 0.8, 1.0),
    ("TAB", 1.5, 0.62, 0.30, 1.1, 1.0),
    ("F2", 1.0, 0.76, 0.86, 1.2, 1.0),
]
if COMP == "A":
    FLY = [
        ("ESC", 1.0, 0.6, 0.245, 0.24, 1.8),
        ("CTRL", 1.25, 0.535, 0.355, 0.42, 1.7),
        ("Q", 1.0, 0.665, 0.79, 0.42, 1.7),
        ("ALT", 1.25, 0.75, 0.9, 0.62, 1.6),
        ("DEL", 1.0, 0.84, 0.66, 0.5, 1.6),
        ("F4", 1.0, 0.69, 0.17, 0.55, 1.5),
        ("W", 1.0, 0.62, 0.6, 0.75, 1.3),
        ("1", 1.0, 0.6, 0.38, 0.7, 1.3),
        ("A", 1.0, 0.7, 0.55, 0.85, 1.3),
        ("TAB", 1.5, 0.52, 0.12, 0.6, 1.3),
        ("F2", 1.0, 0.565, 0.47, 0.95, 1.3),
    ]
for i, (lab, wu, sx, sy, dep, s) in enumerate(FLY):
    flying_key(lab, wu, from_screen(sx, sy, dep), size=s, seed=20 + i)
# lumiere d'appoint tres proche de la camera : eclaire les touches volantes sans toucher au decor
_fill = kit.point(from_screen(0.5, 0.75, 0.05) + CX * 0.25, energy=float(A("fill_e", "2.5")), color=(0.85, 0.92, 1.0), radius=0.15)
_fill.data.specular_factor = 0.3
_fill.data.use_shadow = False

# --- etincelles
M_SPK_HOT = emis("SparkHot", (1.0, 0.78, 0.45), 70.0)
M_SPK = emis("Spark", (1.0, 0.42, 0.08), 40.0)
spk_hot = kit.cylinder(r=1.0, depth=1.0, material=M_SPK_HOT, verts=6, smooth=False, name="SpkHotProto")
spk = kit.cylinder(r=1.0, depth=1.0, material=M_SPK, verts=6, smooth=False, name="SpkProto")
rr = random.Random(77)
sets = {"hot": ([], [], []), "warm": ([], [], [])}
TOWARD = (C - P).normalized()
D0 = (N * 0.85 + TOWARD * 0.25 + Vector((0, 0, 0.15))).normalized()
for i in range(int(A("nspk", "230"))):
    if rr.random() < 0.75:
        d = D0 + Vector((rr.uniform(-0.75, 0.75), rr.uniform(-0.75, 0.75), rr.uniform(-0.6, 0.75)))
    else:
        d = N * rr.uniform(0.1, 0.6) + Vector((0, rr.uniform(-1, 1), rr.uniform(-1, 1)))
    d.normalize()
    dist = 0.03 + 0.7 * rr.random() ** 1.6
    pos = P + d * dist + Vector((0, 0, -0.3 * dist * dist))
    vel = (d + Vector((0, 0, -0.6 * dist))).normalized()
    ln = (0.02 + 0.12 * rr.random()) * (1.1 - min(1.0, dist))
    r = 0.0009 + 0.0011 * rr.random()
    key = "hot" if dist < 0.16 or rr.random() < 0.08 else "warm"
    q = vel.to_track_quat("Z", "Y").to_euler()
    sets[key][0].append(tuple(pos))
    sets[key][1].append((q.x, q.y, q.z))
    sets[key][2].append((r, r, max(0.008, ln)))
kit.scatter(spk_hot, *sets["hot"], name="SparksHot")
kit.scatter(spk, *sets["warm"], name="Sparks")
# trainees courbes
trails = []
for i in range(18):
    d = D0 + Vector((rr.uniform(-0.8, 0.8), rr.uniform(-0.8, 0.8), rr.uniform(-0.3, 0.9)))
    d.normalize()
    v0 = rr.uniform(2.0, 4.5)
    t0 = rr.uniform(0.02, 0.18)
    t1 = t0 + rr.uniform(0.04, 0.12)
    pts_ = []
    for k in range(10):
        t = t0 + (t1 - t0) * k / 9.0
        pp = P + d * v0 * t + Vector((0, 0, -4.9 * t * t))
        pts_.append((pp.x, pp.y, pp.z, 0.3 + 0.7 * k / 9.0))
    trails.append(pts_)
multi_curve("SparkTrails", trails, 0.0013, M_SPK)
# eclair d'impact
flash = kit.sphere(loc=P + N * 0.01, r=0.022, material=emis("Flash", (1.0, 0.85, 0.6), 220.0), segments=16, name="Flash")
kit.point(P + N * 0.12, energy=float(A("imp_e", "90")), color=(1.0, 0.55, 0.18), radius=0.03)
_l2 = kit.point(P + N * 0.45 + Vector((0, -0.1, -0.25)), energy=25.0, color=(1.0, 0.5, 0.15), radius=0.1)
_l2.data.specular_factor = 0.0
_l2.data.use_shadow = False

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


glow_sprite(P + N * 0.02, 0.22, (1.0, 0.55, 0.2), 5.0, "ImpactGlow")

# --- puces et broches dorees, debris de verre
M_GOLD = kit.mat("Gold", (1.0, 0.66, 0.2), 0.2, metal=1.0, emission=(1.0, 0.62, 0.18), strength=float(A("gold_e", "1.4")))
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
    return 0.29 < v[0] < 0.63 and v[1] > 0.44


def air_points(n, seed, spread=1.0, dmin=0.04, dmax=1.0, scale=(0.7, 1.4)):
    r_ = random.Random(seed)
    pts_, rot_, scl_ = [], [], []
    for i in range(n):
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


kit.scatter(chip, *air_points(130, 1, dmax=1.1, scale=(1.0, 1.8)), name="ChipsAir")


def near_points(n, seed, scale=(1.0, 1.6)):
    r_ = random.Random(seed)
    pts_, rot_, scl_ = [], [], []
    for i in range(n):
        sx_ = r_.uniform(0.6, 0.8)
        sy_ = r_.uniform(0.18, 0.62)
        dep = r_.uniform(0.35, 1.0)
        pts_.append(tuple(from_screen(sx_, sy_, dep)))
        rot_.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
        s_ = r_.uniform(*scale)
        scl_.append((s_, s_, s_))
    return pts_, rot_, scl_


kit.scatter(chip, *near_points(26, 31), name="ChipsNear")
kit.scatter(flake, *near_points(40, 32, scale=(1.2, 2.0)), name="FlakesNear")
kit.scatter(pin, *near_points(30, 33, scale=(1.2, 1.8)), name="PinsNear")


def ram_stick(name, pos, seed):
    r_ = random.Random(seed)
    bm_ = bmesh.new()
    bm_box(bm_, (0, 0, 0), (0.133, 0.031, 0.0012), 0)
    for k in range(8):
        bm_box(bm_, (-0.056 + k * 0.016, 0.003, 0.0013), (0.011, 0.013, 0.0014), 1)
    bm_box(bm_, (0, -0.0135, 0.0), (0.125, 0.004, 0.0014), 2)
    o = mesh_obj(name, bm_, [kit.mat("Pcb", (0.0, 0.07, 0.085), 0.35, coat=0.6), M_CHIP, M_GOLD])
    toward_ = (C - Vector(pos)).normalized()
    ax_ = Vector((r_.uniform(-1, 1), r_.uniform(-1, 1), r_.uniform(-1, 1))).normalized()
    zt_ = Matrix.Rotation(r_.uniform(0.25, 0.45), 3, ax_) @ toward_
    o.matrix_world = frame_matrix(pos, Matrix.Rotation(r_.uniform(-0.5, 0.5), 3, toward_) @ CX, zt_)
    return o


ram_stick("Ram1", from_screen(0.555, 0.29, 0.7), 41)
ram_stick("Ram2", from_screen(0.715, 0.66, 0.95), 42)
kit.scatter(flake, *air_points(260, 2, dmax=1.2), name="FlakesAir")
kit.scatter(pin, *air_points(220, 3, dmax=1.0), name="PinsAir")
kit.scatter(shard, *air_points(110, 4, dmin=0.06, dmax=0.8, scale=(0.8, 2.6)), name="ShardsAir")
FC = (0.85, YI - 0.4)
kit.scatter(chip, *floor_points(180, 5, FC, (0.45, 1.3)), name="ChipsFloor")
kit.scatter(flake, *floor_points(300, 6, FC, (0.5, 1.4)), name="FlakesFloor")
kit.scatter(pin, *floor_points(200, 7, FC, (0.5, 1.4)), name="PinsFloor")
kit.scatter(shard, *floor_points(600, 8, (0.95, YI), (0.3, 1.1), scale=(0.6, 2.5)), name="ShardsFloor")
# quelques touches deja tombees au sol
for i, (lab, sx_, sy_) in enumerate((("R", 0.62, YI - 0.6), ("5", 0.75, YI - 1.1), ("", 0.5, YI - 0.2), ("Z", 0.9, YI - 1.5))):
    fk = flying_key(lab, 1.0, (sx_, sy_, 0.012), size=1.0, seed=60 + i)
    fk.matrix_world = Matrix.Translation((sx_, sy_, 0.0)) @ Matrix.Rotation(random.Random(i).uniform(0, 6.3), 4, "Z")

# ------------------------------------------------------------------ atmosphere et post
FOG = float(A("fog", "0.010"))
if FOG > 0:
    kit.fog(FOG, (0.55, 0.78, 1.0), anisotropy=0.55, center=(0, 84, 14), size=(80, 150, 30))

if A("facecam", "0") == "1":
    cam.location = FACE_POS + Vector((0, -75, -6))
    kit.look_at(cam, FACE_POS)
    cam.data.lens = 50
print("SCREEN impact", scr(P), "face", scr(FACE_POS), "counter", scr(CNT_POS), "vp", scr((0, 150, 1.2)), "hold", scr(HOLD))
kit.post(bloom=float(A("bloom", "0.5")), threshold=float(A("thr", "1.0")), vignette=float(A("vig", "0.45")), mist=None, dispersion=0.0)
print("BUILD", round(time.time() - T0, 1), "s")

def title_overlay2(src, dst, text, pos, height, color, outline, outline_w, shadow, font, weight, spacing,
                   sub, sub_pos, sub_height, sub_color, sub_font, sub_weight=0.0):
    """Variante locale de kit.title_overlay : police distincte pour l'accroche, position d'accroche libre."""
    import os, shutil, subprocess
    main = bpy.context.scene
    rx, ry = main.render.resolution_x, main.render.resolution_y
    W = 16.0
    H = W * ry / rx
    tsc = bpy.data.scenes.new("TitleCard2")
    tsc.render.engine = "BLENDER_EEVEE"
    tsc.render.resolution_x, tsc.render.resolution_y = rx, ry
    tsc.render.resolution_percentage = main.render.resolution_percentage
    tsc.render.film_transparent = True
    tsc.render.image_settings.file_format = "PNG"
    tsc.render.image_settings.color_mode = "RGBA"
    tsc.eevee.taa_render_samples = 16
    try:
        tsc.view_settings.view_transform = "Standard"
        tsc.view_settings.look = "None"
    except Exception:
        pass
    cd = bpy.data.cameras.new("TitleCam2")
    cd.type = "ORTHO"
    cd.ortho_scale = W
    tc = bpy.data.objects.new("TitleCam2", cd)
    tsc.collection.objects.link(tc)
    tc.location = (0, 0, 10)
    tsc.camera = tc

    def tobj(body, fnt, size, x, y, z, mat_, off, sp, align="CENTER"):
        cu = bpy.data.curves.new("T2", "FONT")
        cu.body = body
        cu.font = bpy.data.fonts.load(fnt, check_existing=True)
        cu.size = size
        cu.align_x = align
        cu.align_y = "CENTER"
        cu.space_character = sp
        cu.offset = off
        cu.materials.append(mat_)
        o = bpy.data.objects.new("T2", cu)
        tsc.collection.objects.link(o)
        o.location = (x, y, z)
        return o

    def block(body, fnt, p, h, col, sp, w, ow, sh):
        size = h * H / 0.72
        x = (p[0] - 0.5) * W
        y = (p[1] - 0.5) * H
        tobj(body, fnt, size, x, y, 0.2, kit._flat("TMain", col), w * size, sp)
        tobj(body, fnt, size, x, y, 0.1, kit._flat("TLine", outline), (w + ow) * size, sp)
        if sh > 0:
            dd = 0.045 * size
            tobj(body, fnt, size, x + dd, y - dd * 1.4, 0.0, kit._flat("TShadow", (0, 0, 0), sh), (w + ow) * size, sp)

    block(text, font, pos, height, color, spacing, weight, outline_w, shadow)
    if sub:
        block(sub, sub_font, sub_pos, sub_height, sub_color, 1.03, sub_weight, 0.09, 0.5)
    tmp = os.path.splitext(dst)[0] + "_titlelayer.png"
    tsc.render.filepath = tmp
    bpy.ops.render.render(write_still=True, scene=tsc.name)
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", src, "-i", tmp, "-filter_complex", "[0][1]overlay=0:0", "-frames:v", "1", dst], check=True)
    os.remove(tmp)
    print("TITLED", dst)


TP = PR["title"]
OUTP = kit.out_path()
_stem, _ext = os.path.splitext(OUTP)
CLEAN = _stem + "_clean" + (_ext or ".png")
kit.render(CLEAN)
title_overlay2(CLEAN, OUTP, "FORCE QUIT", pos=TP, height=float(A("th", "0.145")), color=(0.84, 0.96, 1.0),
               outline=(0.008, 0.016, 0.03), outline_w=0.07, shadow=0.65, font=MONO, weight=0.022, spacing=1.0,
               sub="A city-sized AI won't shut down. You brought a keyboard.",
               sub_pos=(TP[0], TP[1] - float(A("th", "0.145")) * 0.8), sub_height=0.036, sub_color=(0.72, 0.9, 1.0),
               sub_font=kit.INTER, sub_weight=0.004)
