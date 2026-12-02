# Direction artistique A : « Neon clinique » (FORCE QUIT, phase 5)
# Module commun aux huit planches du moodboard. Une scene fait :
#   KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
#   sys.path.insert(0, os.path.join(KIT, "moodboard", "A_neon-clinique")); import style as S
# Contenu : palette, setup() et post(), camera en coordonnees d'ecran, materiaux PBR (acier peint et perfore,
# caillebotis brillant, verre, plastique beige, or, cuivre, circuits), voyants par milliers (shader), brume du hall,
# et les elements modelises en Python : baie (lointaine et proche), hall a deux niveaux, clavier AZERTY, main gantee,
# post-it, touches volantes, vitre etoilee, etincelles, butin, visage de RITA (5 etats), calque 2D d'interface,
# et en fin de fichier les accessoires : six paliers d'outils, revendeur et camionnette, vallee, cinq quartiers.
import os
import sys
import math
import random
import shutil
import subprocess

KIT_DIR = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, Quaternion  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

A = kit.arg
INTER = kit.INTER
MONO = os.path.join(kit.FONTS, "DejaVuSansMono.woff2")
FREDOKA = os.path.join(KIT_DIR, "fonts", "Fredoka-Bold.woff2")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# ------------------------------------------------------------------ palette


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h, k=1.0):
    """'#RRGGBB' (sRGB) -> couleur lineaire pour Blender."""
    h = h.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255.0) * k for i in (0, 2, 4))


HEX = {
    "abysse": "#0B0F16", "nuit": "#151C28", "baie": "#3A4456", "sol": "#4C5566", "brume": "#2C3B4F",
    "glacier": "#7FD3FF", "holo": "#BFEFFF", "neon": "#BFD2E6", "ambre": "#FFB347", "or": "#E8B04A",
    "beige": "#E8E2D2", "postit": "#F4D35E", "nitrile": "#7C9BF0", "gant": "#F06400", "tyvek": "#E9EEF2",
    "vision": "#3DDC84", "memoire": "#FFB000", "froid": "#9EE7FF", "energie": "#A66BFF", "voix": "#FF4757",
}
C = {k: hexc(v) for k, v in HEX.items()}
# couleurs d'emission : plus saturees que la palette, sinon AgX les blanchit (un ambre vire au peche pale)
E = {
    "glacier": (0.22, 0.70, 1.0), "holo": (0.55, 0.90, 1.0), "neon": (0.70, 0.84, 1.0), "ambre": (1.0, 0.42, 0.07),
    "ambre_chaud": (1.0, 0.72, 0.38), "vision": (0.06, 1.0, 0.32), "memoire": (1.0, 0.46, 0.0), "froid": (0.42, 0.86, 1.0),
    "energie": (0.42, 0.12, 1.0), "voix": (1.0, 0.05, 0.09), "blanc": (1.0, 1.0, 1.0),
}
DISTRICTS = [("vision", "VISION"), ("memoire", "MÉMOIRE"), ("froid", "REFROIDISSEMENT"), ("energie", "ÉNERGIE"), ("voix", "VOIX")]

# ------------------------------------------------------------------ scene, post-traitement


def setup(samples=48, exposure=0.0, look="AgX - Punchy", res=(1920, 1080), vtile="4", vend=500.0, vsamples=64,
          shadow_pool="1024", world=(0.0025, 0.0036, 0.0062), seed=7):
    sc = kit.setup(res=res, samples=samples, look=A("look", look), exposure=float(A("exp", exposure)), seed=seed)
    ee = sc.eevee
    for k, v in (("shadow_pool_size", A("shadow_pool", shadow_pool)), ("volumetric_end", float(A("vend", vend))),
                 ("volumetric_tile_size", A("vtile", vtile)), ("volumetric_samples", int(A("vsamples", vsamples))),
                 ("clamp_surface_indirect", 10.0), ("volumetric_light_clamp", 0.0)):
        try:
            setattr(ee, k, v)
        except Exception as ex:
            print("eevee", k, ex)
    w = world
    kit.world_gradient(top=w, horizon=tuple(c * 0.8 for c in w), bottom=tuple(c * 0.35 for c in w), strength=1.0)
    return sc


def post(bloom=0.5, threshold=0.9, bloom_size=None, vignette=0.3, lift=0.5, dispersion=0.003, streaks=0.0,
         streak_thr=6.0, streak_len=None, mist=None):
    """Compositing : perspective aerienne optionnelle (passe Mist, sur la geometrie seulement : le ciel garde son
    degrade), leve les noirs vers l'abysse (ombres bleu nuit, jamais noires), bloom, trainees horizontales optionnelles
    sur les tres hautes lumieres (etincelles), dispersion chromatique legere, vignette.
    mist = dict(start=, depth=, color=(lineaire), amount=, falloff="LINEAR")."""
    sc = bpy.context.scene
    g = bpy.data.node_groups.new("CompA", "CompositorNodeTree")
    sc.compositing_node_group = g
    if mist:
        bpy.context.view_layer.use_pass_mist = True
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    last = rl.outputs["Image"]
    if mist:
        ms = sc.world.mist_settings
        ms.start = mist.get("start", 50.0)
        ms.depth = mist.get("depth", 5000.0)
        ms.falloff = mist.get("falloff", "LINEAR")
        geo = g.nodes.new("ShaderNodeMath")
        geo.operation = "LESS_THAN"
        g.links.new(rl.outputs["Mist"], geo.inputs[0])
        geo.inputs[1].default_value = 0.9995
        amt = g.nodes.new("ShaderNodeMath")
        amt.operation = "MULTIPLY"
        g.links.new(rl.outputs["Mist"], amt.inputs[0])
        amt.inputs[1].default_value = mist.get("amount", 0.7)
        fac = g.nodes.new("ShaderNodeMath")
        fac.operation = "MULTIPLY"
        g.links.new(amt.outputs[0], fac.inputs[0])
        g.links.new(geo.outputs[0], fac.inputs[1])
        mx0 = g.nodes.new("ShaderNodeMix")
        mx0.data_type = "RGBA"
        mx0.blend_type = "MIX"
        g.links.new(fac.outputs[0], mx0.inputs[0])
        g.links.new(last, mx0.inputs[6])
        mx0.inputs[7].default_value = tuple(mist.get("color", C["brume"])) + (1,)
        last = mx0.outputs[2]
    if lift > 0:
        mx = g.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        g.links.new(last, mx.inputs[6])
        mx.inputs[7].default_value = tuple(c * lift for c in C["abysse"]) + (1,)
        last = mx.outputs[2]
    if bloom > 0:
        gl = g.nodes.new("CompositorNodeGlare")
        try:
            gl.inputs["Type"].default_value = "Bloom"
        except Exception:
            pass
        gl.inputs["Threshold"].default_value = threshold
        gl.inputs["Strength"].default_value = bloom
        if bloom_size is not None:
            try:
                gl.inputs["Size"].default_value = bloom_size
            except Exception as ex:
                print("bloom size", ex)
        g.links.new(last, gl.inputs["Image"])
        last = gl.outputs["Image"]
    if streaks > 0:
        gs = g.nodes.new("CompositorNodeGlare")
        try:
            gs.inputs["Type"].default_value = "Streaks"
            gs.inputs["Streaks"].default_value = 2
            gs.inputs["Streaks Angle"].default_value = 0.0
        except Exception as ex:
            print("streaks", ex)
        gs.inputs["Threshold"].default_value = streak_thr
        gs.inputs["Strength"].default_value = streaks
        if streak_len is not None:
            try:
                gs.inputs["Size"].default_value = streak_len
            except Exception:
                pass
        g.links.new(last, gs.inputs["Image"])
        last = gs.outputs["Image"]
    if dispersion > 0:
        ld = g.nodes.new("CompositorNodeLensdist")
        ld.inputs["Dispersion"].default_value = dispersion
        g.links.new(last, ld.inputs["Image"])
        last = ld.outputs[0]
    if vignette > 0:
        em = g.nodes.new("CompositorNodeEllipseMask")
        em.inputs["Size"].default_value = (1.3, 1.3)
        bl = g.nodes.new("CompositorNodeBlur")
        try:
            bl.inputs["Size"].default_value = (320, 320)
        except Exception:
            pass
        g.links.new(em.outputs["Mask"], bl.inputs["Image"])
        mix = g.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = vignette
        g.links.new(last, mix.inputs[6])
        g.links.new(bl.outputs[0], mix.inputs[7])
        last = mix.outputs[2]
    g.links.new(last, outn.inputs[0])
    return g


def peak_mem():
    try:
        import resource
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(r / (1024 * 1024 * (1 if sys.platform == "darwin" else 1.0 / 1024)), 0)
    except Exception:
        return -1


def render(path=None):
    """Rend l'image ; avec l'argument region=x0,y0,x1,y1 (fractions, origine en bas a gauche), seulement cette zone."""
    sc = bpy.context.scene
    reg = A("region", "")
    if reg:
        x0, y0, x1, y1 = (float(v) for v in reg.split(","))
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = x0, y0, x1, y1
    kit.render(path or kit.out_path())
    print("PEAK_RSS_MB", peak_mem())


# ------------------------------------------------------------------ outils de base


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=None):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    if rot is not None:
        o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


class G:
    """Petit constructeur de noeuds de shader."""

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

    def vm(self, op, a, b=None, out="Vector"):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        return n.outputs[out]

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

    def noise(self, v, scale, detail=2.0, rough=0.5):
        n = self.node("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        return n.outputs["Fac"]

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

    def mr(self, v, a, b, c=0.0, d=1.0, smooth=True):
        n = self.node("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        n.clamp = True
        self.put(n.inputs["Value"], v)
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = c
        n.inputs["To Max"].default_value = d
        return n.outputs["Result"]

    def out(self):
        return self.node("ShaderNodeOutputMaterial")

    def pos(self):
        return self.node("ShaderNodeNewGeometry").outputs["Position"]

    def obj(self):
        return self.node("ShaderNodeTexCoord").outputs["Object"]

    def uv(self):
        return self.node("ShaderNodeTexCoord").outputs["UV"]

    def rnd(self):
        return self.node("ShaderNodeObjectInfo").outputs["Random"]

    def principled(self):
        out = self.out()
        b = self.node("ShaderNodeBsdfPrincipled")
        self.link(b.outputs[0], out.inputs["Surface"])
        return b

    def additive(self, color, strength, alpha_tint=None):
        """Emission additive sur fond transparent (hologrammes, halos)."""
        out = self.out()
        e = self.node("ShaderNodeEmission")
        self.put(e.inputs["Color"], color)
        self.put(e.inputs["Strength"], strength)
        tr = self.node("ShaderNodeBsdfTransparent")
        if alpha_tint is not None:
            self.put(tr.inputs["Color"], alpha_tint)
        ad = self.node("ShaderNodeAddShader")
        self.link(tr.outputs[0], ad.inputs[0])
        self.link(e.outputs[0], ad.inputs[1])
        self.link(ad.outputs[0], out.inputs["Surface"])
        return e


def newmat(name):
    return bpy.data.materials.new(name)


def cached(name):
    return bpy.data.materials.get(name)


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


def bm_xform(verts, M):
    for v in verts:
        v.co = M @ v.co


def bm_cyl(bm, c, r, h, n=16, mat=0, axis="Z", r2=None, smooth=True, M=None):
    """Cylindre (ou tronc de cone) dans un bmesh, centre en c, le long de l'axe donne."""
    r2 = r if r2 is None else r2
    rot = {"Z": Matrix.Identity(4), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(-math.pi / 2, 4, "X")}[axis]
    mtx = Matrix.Translation(Vector(c)) @ rot
    if M is not None:
        mtx = M @ mtx
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r2, depth=h, matrix=mtx)
    fs = {f for v in ret["verts"] for f in v.link_faces}
    for f in fs:
        f.material_index = mat
        if smooth and len(f.verts) == 4:
            f.smooth = True
    return ret["verts"]


def mesh_obj(name, bm, mats, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mt in mats:
        me.materials.append(mt)
    o = link(bpy.data.objects.new(name, me))
    if parent is not None:
        o.parent = parent
    return o


def mesh_data(name, verts, faces, mats, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for mt in mats:
        me.materials.append(mt)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    if parent is not None:
        o.parent = parent
    return o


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


def poly_curve(name, pts, bevel_d, mat, radii=None, closed=False, parent=None, res=2, kind="POLY"):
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


def multi_curve(name, splines, bevel_d, mat, parent=None, res=1, closed=False):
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
        sp.use_cyclic_u = closed
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    if parent is not None:
        o.parent = parent
    return o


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


# Crenage manuel des paires qui baillent : Blender n'applique pas la table de crenage des polices (« RIT A. »).
# Valeur portee par le premier caractere de la paire (espace apres lui), environ 0,013 em par unite.
KERN = {"TA": -4.5, "AT": -4.5, "AV": -3.5, "VA": -3.5, "LT": -4.5, "Te": -3.0, "Ta": -3.0, "To": -3.0, "Ty": -2.5,
        "T.": -3.5, "P.": -3.0, "Yo": -2.5, "r.": -1.5}


def kern(cu, table=None):
    """Applique KERN a une courbe texte (polices proportionnelles seulement : jamais sur la mono)."""
    b = cu.body
    t = table or KERN
    for i in range(len(b) - 1):
        k = t.get(b[i:i + 2])
        if k:
            cu.body_format[i].kerning = k


def text_obj(body, size, mat, font=None, align="CENTER", extrude=0.0, offset=0.0, name="Txt", spacing=1.0,
             align_y="CENTER", parent=None, bevel_d=0.0, kerning=False):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font or INTER, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = align_y
    cu.extrude = extrude
    cu.offset = offset
    cu.bevel_depth = bevel_d
    cu.space_character = spacing
    if kerning:
        kern(cu)
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    if parent is not None:
        o.parent = parent
    return o


def limit(light, dist):
    try:
        light.data.use_custom_distance = True
        light.data.cutoff_distance = dist
    except Exception:
        pass
    return light


def area_rect(loc, target, sx, sy, energy, color, shadow=True, spec=1.0, name="Area"):
    L = kit.area(loc, target, size=1.0, energy=energy, color=color)
    L.name = name
    L.data.shape = "RECTANGLE"
    L.data.size = sx
    L.data.size_y = sy
    L.data.use_shadow = shadow
    L.data.specular_factor = spec
    return L


def spot(loc, target, energy, color, size_deg=40.0, blend=0.4, radius=0.05, shadow=True, name="Spot"):
    d = bpy.data.lights.new(name, "SPOT")
    d.energy = energy
    d.color = color
    d.spot_size = math.radians(size_deg)
    d.spot_blend = blend
    d.shadow_soft_size = radius
    d.use_shadow = shadow
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    kit.look_at(o, target)
    return o


# ------------------------------------------------------------------ camera en coordonnees d'ecran


class Cam:
    """Camera + conversions ecran <-> monde. sx, sy : fractions de l'image (0,0 = bas gauche) ;
    depth : distance le long de l'axe de visee. Tient compte du decentrement (shift)."""

    def __init__(self, loc, target, lens=24.0, roll=0.0, shift=(0.0, 0.0), clip_start=0.03, clip_end=6000.0, sensor=36.0):
        self.ob = kit.camera(loc, target, lens=lens, shift=shift)
        d = self.ob.data
        d.clip_start = clip_start
        d.clip_end = clip_end
        d.sensor_width = sensor
        d.sensor_fit = "HORIZONTAL"
        if roll:
            q = self.ob.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(roll))
            self.ob.rotation_euler = q.to_euler()
        bpy.context.view_layer.update()
        self.update()

    def update(self):
        bpy.context.view_layer.update()
        M = self.ob.matrix_world.copy()
        R = M.to_3x3()
        self.C = M.translation.copy()
        self.X = (R @ Vector((1, 0, 0))).normalized()
        self.Y = (R @ Vector((0, 1, 0))).normalized()
        self.Z = (R @ Vector((0, 0, 1))).normalized()
        sc = bpy.context.scene
        d = self.ob.data
        self.tanh = (d.sensor_width / 2.0) / d.lens
        self.tanv = self.tanh * sc.render.resolution_y / sc.render.resolution_x
        self.shx, self.shy = d.shift_x, d.shift_y

    def ray(self, sx, sy):
        return (-self.Z + self.X * ((2 * sx - 1) * self.tanh + 2 * self.shx * self.tanh)
                + self.Y * ((2 * sy - 1) * self.tanv + 2 * self.shy * self.tanh))

    def at(self, sx, sy, depth):
        return self.C + depth * self.ray(sx, sy)

    def depth(self, p):
        return (Vector(p) - self.C).dot(-self.Z)

    def scr(self, p):
        v = world_to_camera_view(bpy.context.scene, self.ob, Vector(p))
        return (round(v.x, 3), round(v.y, 3), round(v.z, 2))

    def px_size(self, depth):
        """Taille d'un pixel (1080p) en metres a cette profondeur."""
        return 2 * depth * self.tanv / 1080.0

    def facing(self, loc, roll_deg=0.0):
        """Matrice d'un objet plat (normale +Z) qui regarde la camera, bord x parallele a l'ecran."""
        n = (self.C - Vector(loc)).normalized()
        xh = Matrix.Rotation(math.radians(roll_deg), 3, n) @ self.X
        return frame_matrix(loc, xh, n)

    def dof(self, focus, fstop):
        d = self.ob.data
        d.dof.use_dof = True
        d.dof.focus_distance = focus
        d.dof.aperture_fstop = fstop


def glow_sprite(loc, radius, color, strength, cam, name="Halo", power=3.0):
    """Halo : disque emissif additif face camera (equivalent d'un sprite additif dans Unity)."""
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=radius, fill_type="TRIFAN", location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    m = newmat(name + "M")
    g = G(m)
    ox, oy, oz = g.sep(g.obj())
    r = g.m("DIVIDE", g.m("SQRT", g.m("ADD", g.m("MULTIPLY", ox, ox), g.m("MULTIPLY", oy, oy))), radius)
    f = g.m("POWER", g.m("SUBTRACT", 1.0, r, clamp=True), power)
    g.additive(color, g.m("MULTIPLY", f, strength))
    m.surface_render_method = "BLENDED"
    o.data.materials.append(m)
    o.matrix_world = cam.facing(loc)
    return o


# ------------------------------------------------------------------ materiaux


def emis(name, color, strength, blended=False):
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    if blended:
        g.additive(color, strength)
        m.surface_render_method = "BLENDED"
    else:
        out = g.out()
        e = g.node("ShaderNodeEmission")
        g.put(e.inputs["Color"], color)
        e.inputs["Strength"].default_value = strength
        g.link(e.outputs[0], out.inputs["Surface"])
    return m


def m_simple(name, color, rough=0.5, metal=0.0, coat=0.0, coat_r=0.05, emission=None, strength=0.0, spec=0.5, sss=0.0):
    m = cached(name)
    if m is not None:
        return m
    m = kit.mat(name, color, rough, metal=metal, emission=emission, strength=strength, coat=coat, sss=sss)
    b = m.node_tree.nodes.get("Principled BSDF")
    if coat:
        b.inputs["Coat Roughness"].default_value = coat_r
    b.inputs["Specular IOR Level"].default_value = spec
    return m


def m_paint(name="A_Peinture", col=None, rough=0.42, metal=0.35, coat=0.25, coat_r=0.08, wear=0.0, wear_scale=14.0):
    """Acier peint, vernis leger ; wear > 0 : aretes et rayures a nu (metal clair)."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    col = col or C["baie"]
    if wear > 0:
        n = g.noise(g.obj(), wear_scale, 8.0, 0.65)
        w = g.mr(n, 0.70 - wear * 0.12, 0.74, 0.0, 1.0)
        g.put(b.inputs["Base Color"], g.mixc(w, col, (0.52, 0.55, 0.6)))
        g.put(b.inputs["Metallic"], g.mixf(w, metal, 1.0))
        g.put(b.inputs["Roughness"], g.mixf(w, rough, 0.28))
    else:
        g.put(b.inputs["Base Color"], col)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_r
    return m


def m_perforated(name="A_Perfore", col=None, pitch=0.011, r=0.0036, rough=0.42, metal=0.45, hole=(0.0015, 0.002, 0.003),
                 glow=None, glow_s=0.0, coat=0.15):
    """Acier perfore en quinconce (coordonnees objet, plan choisi selon la normale). glow : lumiere derriere les trous."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    col = col or C["baie"]
    tc = g.node("ShaderNodeTexCoord")
    ox, oy, oz = g.sep(tc.outputs["Object"])
    nx, ny, nz = g.sep(tc.outputs["Normal"])
    ax = g.m("GREATER_THAN", g.m("ABSOLUTE", nx), 0.5)
    ay = g.m("GREATER_THAN", g.m("ABSOLUTE", ny), 0.5)
    a = g.mixf(ax, ox, oy)
    bb = g.mixf(ax, g.mixf(ay, oy, oz), oz)
    u = g.m("DIVIDE", a, pitch)
    v = g.m("DIVIDE", bb, pitch * 0.866)
    rowi = g.m("FLOOR", v)
    odd = g.m("MULTIPLY", g.m("FRACT", g.m("MULTIPLY", rowi, 0.5)), 2.0)
    u2 = g.m("ADD", u, g.m("MULTIPLY", odd, 0.5))
    du = g.m("SUBTRACT", g.m("FRACT", u2), 0.5)
    dv = g.m("MULTIPLY", g.m("SUBTRACT", g.m("FRACT", v), 0.5), 0.866)
    d = g.m("MULTIPLY", g.m("SQRT", g.m("ADD", g.m("MULTIPLY", du, du), g.m("MULTIPLY", dv, dv))), pitch)
    holef = g.m("LESS_THAN", d, r)
    g.put(b.inputs["Base Color"], g.mixc(holef, col, hole))
    g.put(b.inputs["Roughness"], g.mixf(holef, rough, 0.95))
    g.put(b.inputs["Metallic"], g.mixf(holef, metal, 0.0))
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.1
    if glow is not None and glow_s > 0:
        g.put(b.inputs["Emission Color"], glow)
        g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", holef, glow_s))
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.0008
    g.put(bp.inputs["Height"], g.m("SUBTRACT", 1.0, holef))
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_grating(name="A_Caillebotis", px=0.034, py=0.1, col=None, under=None, under_s=0.0, rough=0.34, coat=0.45, wear=0.4,
              coords="world"):
    """Caillebotis peint et brillant : barres porteuses, entretoises, joints de dalles, usure a nu, lueur sous le sol."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    col = col or tuple(c * 0.9 for c in C["sol"])
    P = g.pos() if coords == "world" else g.obj()
    wx, wy, wz = g.sep(P)
    gx = g.m("FRACT", g.m("DIVIDE", wx, px))
    gy = g.m("FRACT", g.m("DIVIDE", wy, py))
    bar = g.m("MAXIMUM", g.m("LESS_THAN", gx, 0.2), g.m("LESS_THAN", gy, 0.085))
    tx = g.m("FRACT", g.m("DIVIDE", wx, 0.6))
    ty = g.m("FRACT", g.m("DIVIDE", wy, 1.2))
    seam = g.m("MAXIMUM", g.m("LESS_THAN", tx, 0.01), g.m("LESS_THAN", ty, 0.006))
    n = g.noise(P, 3.0, 6.0, 0.6)
    worn = g.m("MULTIPLY", g.mr(n, 0.66 - 0.1 * wear, 0.72, 0.0, 1.0), bar)
    gapc = (0.0012, 0.0015, 0.002)
    c0 = g.mixc(bar, gapc, col)
    c0 = g.mixc(worn, c0, (0.5, 0.53, 0.57))
    c0 = g.mixc(seam, c0, (0.004, 0.005, 0.006))
    g.put(b.inputs["Base Color"], c0)
    g.put(b.inputs["Metallic"], g.mixf(worn, 0.15, 1.0))
    rr = g.mixf(bar, 0.8, rough)
    g.put(b.inputs["Roughness"], g.mixf(worn, rr, 0.22))
    g.put(b.inputs["Coat Weight"], g.m("MULTIPLY", bar, coat))
    b.inputs["Coat Roughness"].default_value = 0.07
    if under is not None and under_s > 0:
        low = g.noise(P, 0.35, 2.0, 0.5)
        k = g.m("MULTIPLY", g.m("SUBTRACT", 1.0, bar), g.mr(low, 0.35, 0.7, 0.15, 1.0))
        g.put(b.inputs["Emission Color"], under)
        g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", k, under_s))
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.004
    g.put(bp.inputs["Height"], bar)
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_glass(name="A_Verre", alpha=0.22, tint=(0.02, 0.035, 0.045), rough=0.02, glow=0.02):
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    b.inputs["Base Color"].default_value = tuple(tint) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Specular IOR Level"].default_value = 1.0
    b.inputs["Emission Color"].default_value = E["glacier"] + (1,)
    b.inputs["Emission Strength"].default_value = glow
    m.surface_render_method = "BLENDED"
    return m


def m_chrome(name="A_Chrome"):
    return m_simple(name, (0.62, 0.66, 0.7), 0.16, metal=1.0)


def m_dark(name="A_AcierSombre"):
    return m_paint(name, col=(0.018, 0.021, 0.027), rough=0.38, metal=0.6, coat=0.1)


def m_gold(name="A_Or", emit=0.08):
    return m_simple(name, (1.0, 0.68, 0.24), 0.14, metal=1.0, emission=(1.0, 0.6, 0.16), strength=emit)


def m_copper(name="A_Cuivre"):
    return m_simple(name, (0.96, 0.45, 0.24), 0.22, metal=1.0, emission=(1.0, 0.35, 0.1), strength=0.03)


def m_pcb(name="A_CircuitVert", col=(0.03, 0.30, 0.11)):
    return m_simple(name, col, 0.32, coat=0.7, coat_r=0.12)


def m_chip(name="A_Puce"):
    return m_simple(name, (0.012, 0.012, 0.014), 0.3, coat=0.3)


def m_beige(name="A_Beige", col=(0.80, 0.68, 0.48), rough=0.46):
    """Plastique beige de bureau : la seule chaleur du decor."""
    return m_simple(name, col, rough, sss=0.04, spec=0.45)


def m_led_field(name="A_Voyants", led=16.0, ledon=0.52, white=0.12, amber=0.03, bar=3.0, dead=0.03):
    """Facade des lames vue a travers la vitre : rangees de 1U, voyants glacier par milliers (blancs et ambres rares),
    une rangee vide de temps en temps, un aleatoire par baie (Object Info > Random, comme un aleatoire par instance)."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    ox, oy, oz = g.sep(g.obj())
    rnd = g.rnd()
    rk = g.m("MULTIPLY", rnd, 977.0)
    U = 0.0445
    uz = g.m("DIVIDE", oz, U)
    row = g.m("FLOOR", uz)
    fz = g.m("FRACT", uz)
    rt = g.wn(g.comb(row, rk, 1.7))
    blank = g.m("LESS_THAN", rt, 0.12)
    store = g.m("GREATER_THAN", rt, 0.74)
    lx = g.m("DIVIDE", g.m("ADD", ox, 0.3), 0.017)
    col = g.m("FLOOR", lx)
    fx = g.m("FRACT", lx)
    dx = g.m("ABSOLUTE", g.m("SUBTRACT", fx, 0.5))
    dz = g.m("ABSOLUTE", g.m("SUBTRACT", fz, 0.5))
    dot = g.m("MULTIPLY", g.m("LESS_THAN", dx, 0.22), g.m("LESS_THAN", dz, 0.085))
    inzone = g.m("MULTIPLY", g.m("GREATER_THAN", ox, -0.235), g.m("LESS_THAN", ox, 0.235))
    zl = g.m("LESS_THAN", ox, -0.12)
    r1 = g.wn(g.comb(row, col, rk))
    thr = g.mixf(zl, 0.93, ledon)
    thr = g.mixf(store, thr, 0.62)
    on = g.m("GREATER_THAN", r1, thr)
    ledm = g.m("MULTIPLY", g.m("MULTIPLY", dot, inzone), on)
    ledm = g.m("MULTIPLY", ledm, g.m("SUBTRACT", 1.0, blank))
    r2 = g.wn(g.comb(g.m("ADD", row, 0.5), g.m("ADD", rk, 0.37), 3.1))
    hasbar = g.m("GREATER_THAN", r2, 0.7)
    barz = g.m("LESS_THAN", dz, 0.05)
    bary = g.m("MULTIPLY", g.m("GREATER_THAN", ox, 0.02), g.m("LESS_THAN", ox, 0.2))
    barm = g.m("MULTIPLY", g.m("MULTIPLY", hasbar, barz), bary)
    barm = g.m("MULTIPLY", barm, g.m("SUBTRACT", 1.0, blank))
    alive = g.m("GREATER_THAN", rnd, dead)
    rackb = g.m("MULTIPLY", g.m("ADD", g.m("MULTIPLY", g.wn(g.comb(rk, 7.7, 1.1)), 0.9), 0.4), alive)
    emi = g.m("ADD", g.m("MULTIPLY", ledm, led), g.m("MULTIPLY", barm, bar))
    emi = g.m("MULTIPLY", emi, rackb)
    r3 = g.wn(g.comb(row, col, g.m("ADD", rk, 5.5)))
    isw = g.m("GREATER_THAN", r3, 1.0 - white)
    isa = g.m("LESS_THAN", r3, amber)
    ec = g.mixc(isw, E["glacier"], (0.75, 0.9, 1.0))
    ec = g.mixc(isa, ec, E["ambre"])
    g.put(b.inputs["Emission Color"], ec)
    g.put(b.inputs["Emission Strength"], emi)
    groove = g.m("LESS_THAN", fz, 0.07)
    shade = g.wn(g.comb(row, rk, 9.1))
    base = g.mixc(shade, (0.010, 0.012, 0.016), (0.03, 0.034, 0.042))
    base = g.mixc(blank, base, (0.018, 0.021, 0.027))
    g.put(b.inputs["Base Color"], g.mixc(groove, base, (0.002, 0.002, 0.003)))
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.025
    return m


def m_label(name="A_Etiquette", s=1.4):
    return m_simple(name, (0.4, 0.5, 0.6), 0.5, emission=E["glacier"], strength=s)


# ------------------------------------------------------------------ baie de serveurs

RACK_W, RACK_D, RACK_H = 0.6, 1.1, 2.4


def rack_proto(name="BaieProto", h=RACK_H, led=16.0, ledon=0.52, label=1.4):
    """Baie lointaine, legere (pour des milliers d'instances). Repere : facade en y=0 tournee vers -Y,
    largeur en X, profondeur vers +Y, hauteur en Z."""
    bm = bmesh.new()
    W, D = RACK_W, RACK_D
    fw = 0.04
    bm_box(bm, (0, D / 2 + 0.02, h / 2 + 0.03), (W - 0.006, D - 0.04, h - 0.06), 0)
    bm_box(bm, (0, D / 2, 0.04), (W - 0.03, D - 0.06, 0.08), 1)
    bm_box(bm, (0, D / 2, h - 0.02), (W, D, 0.04), 1)
    bm_box(bm, (-W / 2 + fw / 2, -0.012, h / 2), (fw, 0.024, h - 0.08), 1)
    bm_box(bm, (W / 2 - fw / 2, -0.012, h / 2), (fw, 0.024, h - 0.08), 1)
    bm_box(bm, (0, -0.012, h - 0.075), (W, 0.024, 0.07), 1)
    bm_box(bm, (0, -0.012, 0.115), (W, 0.024, 0.11), 1)
    zb, zt = 0.17, h - 0.11
    bm_box(bm, (0, 0.006, (zb + zt) / 2), (W - 2 * fw - 0.004, 0.012, zt - zb), 2)
    bm_box(bm, (W / 2 - 0.022, -0.03, h * 0.52), (0.012, 0.014, 0.32), 3)
    bm_box(bm, (-0.12, -0.0245, h - 0.075), (0.16, 0.003, 0.026), 4)
    ob = mesh_obj(name, bm, [m_perforated("A_FlancPerfore"), m_dark(), m_led_field(led=led, ledon=ledon), m_chrome(),
                             m_label(s=label)])
    bevel(ob, 0.005, 1, 35)
    kit.apply_mods(ob)
    return ob


def blade_layout(h=RACK_H, seed=1):
    """Liste (u0, hauteur_en_U, type) des lames d'une baie, du bas vers le haut."""
    rr = random.Random(seed)
    U = 0.0445
    n = int((h - 0.3) / U)
    out = []
    u = 0
    while u < n:
        r = rr.random()
        if u >= n - 2:
            t, hu = "switch", 1
        elif r < 0.12:
            t, hu = "blank", rr.choice((1, 2))
        elif r < 0.34:
            t, hu = "store", 2
        elif r < 0.42:
            t, hu = "gpu", 2
        else:
            t, hu = "srv", 1
        hu = min(hu, n - u)
        out.append((u, hu, t))
        u += hu
    return out


def rack_hero(name="Baie", h=RACK_H, seed=1, door=True, glass=True, led_s=24.0, parent=None, skip_u=(), label=None, dead=False):
    """Baie proche, detaillee : chassis, flancs perfores, lames reelles (facades, tiroirs, voyants),
    porte vitree a cadre et poignee. Meme repere que rack_proto. Renvoie (racine, infos)."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    W, D = RACK_W, RACK_D
    fw = 0.04
    U = 0.0445
    if dead:
        m_led = m_simple("A_LedEteinte", (0.02, 0.03, 0.04), 0.3)
        m_ledw = m_led
        m_leda = emis("A_LedErreur", E["ambre"], led_s * 0.35)
    else:
        m_led = emis("A_LedLame", E["glacier"], led_s)
        m_ledw = emis("A_LedBlanc", (0.8, 0.92, 1.0), led_s * 0.8)
        m_leda = emis("A_LedAmbre", E["ambre"], led_s * 0.5)
    m_bez = m_paint("A_Facade", col=(0.03, 0.034, 0.042), rough=0.4, metal=0.5, coat=0.3)
    m_bez2 = m_paint("A_Facade2", col=(0.06, 0.066, 0.078), rough=0.35, metal=0.7, coat=0.2)
    m_vent = m_simple("A_Grille", (0.002, 0.002, 0.003), 0.8)
    m_port = m_simple("A_Port", (0.004, 0.004, 0.005), 0.6)
    m_cab = m_simple("A_CordonBleu", (0.02, 0.16, 0.42), 0.45, emission=E["glacier"], strength=0.08)
    bm = bmesh.new()
    # chassis ouvert a l'avant : flancs perfores, toit, socle, dos ; les lames se voient derriere la vitre
    for sx in (-1, 1):
        bm_box(bm, (sx * (W / 2 - 0.01), D / 2 + 0.03, h / 2 + 0.02), (0.02, D - 0.06, h - 0.1), 0)
    bm_box(bm, (0, D / 2, 0.04), (W - 0.03, D - 0.06, 0.08), 1)
    bm_box(bm, (0, D / 2, h - 0.02), (W, D, 0.04), 1)
    bm_box(bm, (0, D - 0.01, h / 2), (W - 0.04, 0.02, h - 0.1), 0)
    for sx in (-1, 1):
        bm_box(bm, (sx * (W / 2 - fw / 2), 0.03, h / 2), (fw, 0.06, h - 0.08), 1)
        bm_box(bm, (sx * 0.24, 0.06, h / 2), (0.012, 0.03, h - 0.24), 1)
    bm_box(bm, (0, 0.03, h - 0.075), (W, 0.06, 0.07), 1)
    bm_box(bm, (0, 0.03, 0.115), (W, 0.06, 0.11), 1)
    # fond sombre derriere les lames
    bm_box(bm, (0, 0.62, h / 2), (W - 2 * fw, 0.01, h - 0.2), 2)
    rr = random.Random(seed * 13 + 1)
    z0 = 0.17
    for (u0, hu, t) in blade_layout(h, seed):
        if u0 in skip_u:
            continue
        zc = z0 + (u0 + hu / 2) * U
        hh = hu * U - 0.002
        y0 = 0.07
        bw = 0.482
        if t == "blank":
            bm_box(bm, (0, y0, zc), (bw, 0.004, hh), 3)
            continue
        bm_box(bm, (0, y0 + 0.2, zc), (0.44, 0.4, hh - 0.003), 2)
        bm_box(bm, (0, y0, zc), (bw, 0.006, hh), 3)
        for sx in (-1, 1):
            bm_box(bm, (sx * 0.232, y0 - 0.006, zc), (0.012, 0.008, min(hh - 0.006, 0.03)), 4)
        if t == "srv":
            for k in range(9):
                bm_box(bm, (-0.05 + k * 0.024, y0 - 0.0035, zc), (0.016, 0.002, hh * 0.55), 5)
            nl = rr.randint(2, 4)
            for k in range(nl):
                r = rr.random()
                bm_box(bm, (-0.2 + k * 0.014, y0 - 0.0045, zc + 0.006), (0.006, 0.002, 0.004), 6 if r < 0.8 else (7 if r < (0.93 if dead else 0.95) else 8))
            bm_box(bm, (0.17, y0 - 0.004, zc), (0.06, 0.003, hh * 0.45), 4)
        elif t == "store":
            for k in range(12):
                x = -0.2 + k * 0.0365
                bm_box(bm, (x, y0 - 0.004, zc), (0.033, 0.004, hh - 0.01), 4)
                bm_box(bm, (x, y0 - 0.0064, zc - hh * 0.3), (0.026, 0.002, 0.006), 5)
                if rr.random() < 0.85:
                    bm_box(bm, (x + 0.011, y0 - 0.0068, zc + hh * 0.36), (0.004, 0.002, 0.004), 6 if rr.random() < 0.85 else 7)
        elif t == "gpu":
            for k in range(4):
                x = -0.16 + k * 0.107
                bm_box(bm, (x, y0 - 0.004, zc), (0.096, 0.004, hh - 0.012), 4)
                bm_box(bm, (x, y0 - 0.0066, zc), (0.07, 0.002, 0.004), 6)
        elif t == "switch":
            for k in range(24):
                x = -0.19 + (k % 12) * 0.026 + (0.0 if k < 12 else 0.0)
                z = zc + (0.009 if k < 12 else -0.009)
                bm_box(bm, (x, y0 - 0.004, z), (0.016, 0.004, 0.012), 9)
                if rr.random() < 0.7:
                    bm_box(bm, (x + 0.009, y0 - 0.0065, z + 0.006), (0.003, 0.002, 0.003), 6)
    # cordons de brassage du switch (arcs bleus)
    ob = mesh_obj(name + "Corps", bm, [m_perforated("A_FlancPerfore"), m_dark(), m_simple("A_Fond", (0.003, 0.003, 0.004), 0.7),
                                         m_bez, m_bez2, m_vent, m_led, m_ledw, m_leda, m_port], parent=root)
    bevel(ob, 0.0015, 1, 35)
    zs = z0 + (int((h - 0.3) / U) - 1.5) * U
    cables = []
    for k in range(7):
        x0 = -0.19 + k * 0.052
        pts = []
        for i in range(9):
            t = i / 8.0
            pts.append((x0 + 0.06 * math.sin(t * math.pi) * (1 if k % 2 else -1), 0.06 - 0.05 * math.sin(t * math.pi),
                        zs - 0.12 * math.sin(t * math.pi * 0.5) - 0.02 * t, 1.0))
        cables.append(pts)
    cb = multi_curve(name + "Brassage", cables, 0.0028, m_cab, parent=root, res=2)
    door_ob = None
    if door:
        bmd = bmesh.new()
        dz0, dz1 = 0.04, h - 0.04
        bm_box(bmd, (-W / 2 + 0.02, -0.012, (dz0 + dz1) / 2), (0.04, 0.024, dz1 - dz0), 0)
        bm_box(bmd, (W / 2 - 0.02, -0.012, (dz0 + dz1) / 2), (0.04, 0.024, dz1 - dz0), 0)
        bm_box(bmd, (0, -0.012, dz1 - 0.035), (W, 0.024, 0.07), 0)
        bm_box(bmd, (0, -0.012, dz0 + 0.06), (W, 0.024, 0.12), 0)
        bm_box(bmd, (W / 2 - 0.022, -0.034, h * 0.52), (0.014, 0.02, 0.34), 1)
        bm_box(bmd, (W / 2 - 0.022, -0.026, h * 0.52 - 0.21), (0.02, 0.006, 0.03), 1)
        bm_box(bmd, (-0.11, -0.0245, dz1 - 0.035), (0.2, 0.003, 0.03), 2)
        door_ob = mesh_obj(name + "Porte", bmd, [m_dark(), m_chrome(), m_label()], parent=root)
        bevel(door_ob, 0.003, 2, 35)
        if glass:
            bmg = bmesh.new()
            bm_box(bmg, (0, -0.012, (dz0 + 0.12 + dz1 - 0.07) / 2), (W - 0.08, 0.004, (dz1 - 0.07) - (dz0 + 0.12)), 0)
            mesh_obj(name + "Vitre", bmg, [m_glass()], parent=root)
        if label:
            t = text_obj(label, 0.02, emis("A_EtiquetteTxt", (0.02, 0.05, 0.08), 1.0), font=MONO, align="LEFT", name=name + "Id",
                         parent=root)
            t.location = (-0.2, -0.0265, dz1 - 0.042)
            t.rotation_euler = (math.radians(90), 0, 0)
    return root, dict(door=door_ob, cables=cb, body=ob)


def place_rack(proto_or_root, x_front, y, z=0.0, side=1):
    """side = +1 : baie a droite d'une allee (facade vers -X) ; -1 : a gauche (facade vers +X)."""
    rot = (0.0, 0.0, -side * math.pi / 2)
    return (x_front, y, z), rot


# ------------------------------------------------------------------ hall

def tray_proto(name="ChemineeProto", L=3.0, w=0.5):
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (w, L, 0.012), 0)
    bm_box(bm, (-w / 2 + 0.005, 0, 0.05), (0.01, L, 0.1), 0)
    bm_box(bm, (w / 2 - 0.005, 0, 0.05), (0.01, L, 0.1), 0)
    for j in range(5):
        bm_box(bm, (0, -L / 2 + 0.3 + j * 0.6, -0.012), (w + 0.02, 0.03, 0.012), 0)
    rr = random.Random(3)
    nc = int(w / 0.07)
    for j in range(nc):
        x = -w / 2 + 0.05 + j * (w - 0.1) / max(1, nc - 1)
        r = rr.uniform(0.014, 0.028)
        bm_box(bm, (x, 0, 0.006 + r + rr.uniform(0, 0.02)), (2 * r, L, 2 * r), 1 if j % 3 else 2)
    ob = mesh_obj(name, bm, [m_perforated("A_ChemPerfore", col=(0.08, 0.09, 0.105), pitch=0.02, r=0.006, metal=0.8),
                             m_simple("A_Cable", (0.008, 0.009, 0.011), 0.45),
                             m_simple("A_CableBleu", (0.01, 0.07, 0.16), 0.4, emission=E["glacier"], strength=0.05)])
    bevel(ob, 0.003, 1, 35)
    kit.apply_mods(ob)
    return ob


def truss_proto(name="FermeProto", span=60.0, h=1.6):
    bm = bmesh.new()
    bm_box(bm, (0, 0, h / 2), (span, 0.3, 0.26), 0)
    bm_box(bm, (0, 0, -h / 2), (span, 0.26, 0.22), 0)
    n = int(span / 2.0)
    for i in range(n):
        x0 = -span / 2 + i * 2.0
        vs = bm_box(bm, (x0 + 1.0, 0, 0), (0.12, 0.16, h * 1.35), 0)
        ang = math.atan2(2.0, h) * (1 if i % 2 else -1)
        rotm = Matrix.Rotation(ang, 3, "Y")
        cen = Vector((x0 + 1.0, 0, 0))
        for v in vs:
            v.co = cen + rotm @ (v.co - cen)
    return mesh_obj(name, bm, [m_dark("A_Charpente")])


def row_positions(y0, y1, every=16, gap=2.4, step=RACK_W):
    ys, y, i = [], y0, 0
    gaps = []
    while y < y1:
        ys.append(y + step / 2)
        y += step
        i += 1
        if every and i % every == 0:
            gaps.append(y + gap / 2)
            y += gap
    return ys, gaps


class Hall:
    """Hall a deux niveaux : une avenue centrale (fronts a +-avenue), des allees laterales, des baies au sol et sur
    une mezzanine a passerelles, des bandes froides au plafond, des puits de lumiere dans les allees transversales.
    L'avenue file vers +Y."""

    def __init__(self, length=240.0, y0=-2.0, avenue=2.4, side_aisles=2, tiers=2, every=16, gap=2.4, ceiling=10.0,
                 rack_h=RACK_H, z2=3.0, catwalk=0.85, led=16.0, ledon=0.52, skip=None, strips=True, seed=1,
                 lamp_e=7.0, edge_e=5.0, far_wall=True, under_s=0.08, strip_z=9.0, far_e=0.6, y_back=None,
                 avenue_strips=True, far_h=None, hangers=True):
        self.length, self.y0, self.avenue, self.ceiling, self.z2 = length, y0, avenue, ceiling, z2
        self.strip_z = strip_z
        self.rack_h, self.catwalk, self.tiers = rack_h, catwalk, tiers
        self.ys, self.gaps = row_positions(y0, y0 + length, every, gap)
        skip = skip or (lambda x, y, z: False)
        # rangees : (x de la facade, cote) ; cote +1 = facade vers -X
        rows = [(avenue, 1), (-avenue, -1)]
        c = avenue + RACK_D + 0.05 + RACK_D + 1.2
        self.aisles = [0.0]
        for k in range(side_aisles):
            for s in (-1, 1):
                rows.append((s * (c - 1.2), -s))
                rows.append((s * (c + 1.2), s))
                self.aisles.append(s * c)
            c += 1.2 + RACK_D + 0.05 + RACK_D + 1.2
        self.rows = rows
        self.width = c
        proto = rack_proto("BaieProto", rack_h, led=led, ledon=ledon)
        pts, rots = [], []
        zt = [0.0] + ([z2] if tiers > 1 else [])
        for (xf, side) in rows:
            for z in zt:
                for y in self.ys:
                    if skip(xf, y, z):
                        continue
                    pts.append((xf, y, z))
                    rots.append((0.0, 0.0, -side * math.pi / 2))
        self.n_racks = len(pts)
        kit.scatter(proto, pts, rots, None, name="Baies")
        self.proto = proto
        ya = y_back if y_back is not None else y0 - 15
        yb = y0 + length + 15
        L = yb - ya
        ym = (ya + yb) / 2
        self.ya = ya
        # sol (caillebotis) et lueur dessous
        self.m_floor = m_grating(under=E["glacier"], under_s=under_s)
        fl = kit.plane(loc=(0, ym, 0), size=1.0, material=self.m_floor, name="Sol")
        fl.scale = (2 * c + 6, L, 1)
        # mezzanine : dalle, passerelle en caillebotis, garde-corps, liseré lumineux sous la passerelle
        m_slab = m_paint("A_Dalle", col=(0.03, 0.036, 0.046), rough=0.5, metal=0.4, coat=0.1)
        self.m_edge = emis("A_Liseré", E["glacier"], edge_e)
        m_rail = m_paint("A_GardeCorps", col=(0.06, 0.07, 0.085), rough=0.35, metal=0.8, coat=0.2, wear=0.3)
        if tiers > 1:
            post = kit.cylinder(r=0.022, depth=1.05, material=m_rail, verts=10, name="PoteauProto")
            ppts = []
            for (xf, side) in rows:
                cw = catwalk if abs(xf) == avenue else 0.55
                xe = xf - side * cw
                xm = (xf + side * RACK_D + xe) / 2
                wid = abs(xf + side * RACK_D - xe)
                sl = kit.cube(loc=(xm, ym, z2 - 0.14), size=(wid, L, 0.28), material=m_slab, name="Dalle")
                gw = kit.plane(loc=((xf + xe) / 2, ym, z2 + 0.003), size=1.0, material=self.m_floor, name="Passerelle")
                gw.scale = (cw, L, 1)
                kit.cube(loc=(xe + side * 0.012, ym, z2 - 0.3), size=(0.025, L, 0.035), material=self.m_edge, name="Liseré")
                kit.cube(loc=(xe, ym, z2 + 0.06), size=(0.012, L, 0.12), material=m_rail, name="Plinthe")
                for zr in (0.55, 1.05):
                    kit.cylinder(loc=(xe, ym, z2 + zr), r=0.02, depth=L, rot=(math.pi / 2, 0, 0), material=m_rail, verts=10, name="Lisse")
                for i in range(int(L / 1.8)):
                    ppts.append((xe, ya + 0.3 + i * 1.8, z2 + 0.52))
            kit.scatter(post, ppts, None, None, name="Poteaux")
        # chemins de cables au-dessus des baies du haut
        tray = tray_proto()
        tp = []
        ztr = (z2 if tiers > 1 else 0.0) + rack_h + 0.45
        for (xf, side) in rows:
            xc = xf + side * RACK_D * 0.5
            for i in range(int(L / 3.0)):
                tp.append((xc, ya + 1.5 + i * 3.0, ztr))
        kit.scatter(tray, tp, None, None, name="Chemins")
        self.z_tray = ztr
        # plafond, fermes, bandes froides
        m_ceil = m_paint("A_Plafond", col=(0.008, 0.01, 0.014), rough=0.7, metal=0.2, coat=0.0)
        cp = kit.plane(loc=(0, ym, ceiling), size=1.0, material=m_ceil, name="Plafond")
        cp.scale = (2 * c + 6, L, 1)
        tr = truss_proto(span=2 * c + 4)
        kit.scatter(tr, [(0, ya + 3 + i * 7.5, ceiling - 1.0) for i in range(int(L / 7.5) + 1)], None, None, name="Fermes")
        self.m_lamp = emis("A_Bande", E["neon"], lamp_e)
        if strips:
            m_hang = m_dark("A_Suspente")
            hp = []
            for xs in self.aisles:
                if xs == 0.0 and not avenue_strips:
                    continue
                xs_list = (xs - 0.9, xs + 0.9) if xs == 0.0 else (xs,)
                for xl in xs_list:
                    kit.cube(loc=(xl, ym, strip_z), size=(0.14, L, 0.05), material=self.m_lamp, name="Bande")
                    kit.cube(loc=(xl, ym, strip_z + 0.06), size=(0.2, L, 0.07), material=m_hang, name="BandeCaisson")
                    for i in range(int(L / 9.0) if hangers else 0):
                        hp.append((xl, ya + 2 + i * 9.0, (strip_z + ceiling) / 2))
            if hp:
                hang = kit.cylinder(r=0.008, depth=ceiling - strip_z, material=m_hang, verts=6, smooth=False, name="SuspenteProto")
                kit.scatter(hang, hp, None, None, name="Suspentes")
        # mur du fond, tres loin : contre-jour dans la brume
        if far_wall:
            fh = far_h or ceiling
            fw_ = kit.plane(loc=(0, y0 + length + 8, fh / 2), size=1.0, rot=(math.radians(90), 0, 0),
                            material=emis("A_FondLumineux", E["neon"], far_e), name="FondLumineux")
            fw_.scale = (2 * c + 6, fh, 1)
        print("HALL racks", self.n_racks, "rows", len(rows), "gaps", len(self.gaps), "width", round(c, 2))

    def lights(self, cam_y=0.0, n_aisle=6, aisle_e=420.0, n_gap=8, gap_e=700.0, edge_n=5, edge_e=60.0, color=None):
        """Vraies lumieres pres de la camera ; le lointain est porte par les emissions et la brume."""
        col = color or (0.72, 0.85, 1.0)
        out = []
        for i in range(n_aisle):
            y = cam_y + 1.0 + i * 6.5
            for xl in (-0.9, 0.9):
                out.append(area_rect((xl, y, self.strip_z - 0.1), (xl, y, 0), 0.25, 5.0, aisle_e, col, name="Allee"))
        for gy in [g_ for g_ in self.gaps if g_ > cam_y][:n_gap]:
            out.append(area_rect((0.0, gy, self.z2 + 2.6 if self.tiers > 1 else 4.0), (0.0, gy, 0.0), self.width * 2, 1.0, gap_e,
                                 (0.62, 0.84, 1.0), name="Puits"))
        if self.tiers > 1:
            for i in range(edge_n):
                y = cam_y + 2.0 + i * 7.0
                for s in (-1, 1):
                    xe = s * (self.avenue - self.catwalk)
                    L_ = area_rect((xe, y, self.z2 - 0.35), (s * self.avenue, y, 0.8), 0.1, 6.5, edge_e, (0.55, 0.82, 1.0),
                                   name="Lisere")
                    out.append(L_)
        return out

    def gap_bands(self, n=12, e=0.7, cam_y=0.0):
        """Bande froide au sol de chaque allee transversale (lumiere qui tombe dans chaque trou)."""
        m = newmat("A_BandeTransversale")
        g = G(m)
        ox, oy, oz = g.sep(g.obj())
        f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("ABSOLUTE", g.m("DIVIDE", oy, 0.5)), clamp=True), 1.5)
        g.additive((0.62, 0.86, 1.0), g.m("MULTIPLY", f, e))
        m.surface_render_method = "BLENDED"
        pr = kit.plane(size=1.0, material=m, name="BandeTransProto")
        pr.scale = (2 * self.width, 2.2, 1.0)
        bpy.ops.object.select_all(action="DESELECT")
        pr.select_set(True)
        bpy.context.view_layer.objects.active = pr
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        pts = [(0.0, gy, 0.006) for gy in self.gaps if gy > cam_y][:n]
        pts += [(0.0, gy, self.z2 + 0.01) for gy in self.gaps if gy > cam_y][:n] if self.tiers > 1 else []
        kit.scatter(pr, pts, None, None, name="BandesTrans")

    def fog(self, density=0.014, y_start=6.0, glow=0.016, glow_y=(30.0, 220.0), top=0.25, color=(0.7, 0.86, 1.0),
            emit_col=(0.6, 0.82, 1.0), aniso=0.5):
        return hall_fog(density, (-self.width - 3, self.y0 + y_start, -0.5), (self.width + 3, self.y0 + self.length + 25,
                        self.ceiling + 30), glow=glow, glow_y=glow_y, top=top, color=color, emit_col=emit_col, aniso=aniso)


def hall_fog(dens, pmin, pmax, glow=0.016, glow_y=(30.0, 220.0), glow_z=(3.0, 22.0), top=0.25, top_z=(3.0, 36.0),
             color=(0.7, 0.86, 1.0), emit_col=(0.6, 0.82, 1.0), aniso=0.5, name="Brume"):
    """Brume du hall (cube local de volume) : dense pres du sol, plus legere en hauteur, et qui s'illumine vers le fond
    pour que l'allee se dissolve dans un halo bleu au lieu de buter sur un mur."""
    m = newmat(name + "M")
    g = G(m)
    out = g.out()
    vol = g.node("ShaderNodeVolumePrincipled")
    g.link(vol.outputs[0], out.inputs["Volume"])
    wx, wy, wz = g.sep(g.pos())
    hz = g.mr(wz, top_z[0], top_z[1], 1.0, top)
    g.put(vol.inputs["Density"], g.m("MULTIPLY", hz, dens))
    vol.inputs["Color"].default_value = tuple(color) + (1,)
    vol.inputs["Anisotropy"].default_value = aniso
    gy = g.mr(wy, glow_y[0], glow_y[1], 0.0, 1.0)
    gz = g.mr(wz, glow_z[0], glow_z[1], 1.0, 0.0)
    vol.inputs["Emission Color"].default_value = tuple(emit_col) + (1,)
    g.put(vol.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", gy, gz), glow))
    c = [(a + b) / 2 for a, b in zip(pmin, pmax)]
    s = [b - a for a, b in zip(pmin, pmax)]
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o = bpy.context.object
    o.name = name
    o.scale = s
    o.data.materials.append(m)
    return o


def counter(loc, cam, text="QI 14 000", hot=0, k=1.0, name="CompteurQI", color=None, posts=True):
    """Panneau a points LED suspendu (le QI de RITA au plafond). Les `hot` derniers caracteres en ambre."""
    root = empty(name, loc)
    d = cam.C - Vector(loc)
    root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
    root.scale = (k, k, k)
    w, h, dd = 0.62 * len(text) * 0.62 + 0.5, 1.0, 0.26
    m_panel = m_paint("A_CompteurCaisson", col=(0.02, 0.022, 0.028), rough=0.35, metal=0.7)
    m_screen = m_simple("A_CompteurEcran", (0.002, 0.003, 0.004), 0.08)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (w, dd, h), 0)
    bm_box(bm, (0, -dd / 2 - 0.006, 0), (w - 0.16, 0.012, h - 0.16), 1)
    pan = mesh_obj(name + "Caisson", bm, [m_panel, m_screen], parent=root)
    bevel(pan, 0.025, 2)

    def led_mat(nm, col, s_on, s_off):
        m = cached(nm)
        if m is not None:
            return m
        m = newmat(nm)
        g = G(m)
        out = g.out()
        ox, oy, oz = g.sep(g.obj())
        p = 0.042
        fx = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", ox, p)), 0.5)
        fy = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", oy, p)), 0.5)
        rr_ = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", fx, fx), g.m("MULTIPLY", fy, fy)))
        dot = g.m("LESS_THAN", rr_, 0.42)
        e = g.node("ShaderNodeEmission")
        g.put(e.inputs["Color"], col)
        g.put(e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", dot, s_on), s_off))
        g.link(e.outputs[0], out.inputs["Surface"])
        return m

    m_led = led_mat("A_CompteurLed", color or (0.55, 0.92, 1.0), 9.0, 1.0)
    m_hot = led_mat("A_CompteurLedChaud", (1.0, 0.3, 0.02), 5.0, 0.6)
    t = text_obj(text, 0.66, m_led, font=MONO, name=name + "Txt")
    t.data.materials.append(m_hot)
    nb = len(text)
    for i in range(nb - hot, nb):
        t.data.body_format[i].material_index = 1
    t.parent = root
    t.location = (0, -dd / 2 - 0.016, -0.03)
    t.rotation_euler = (math.radians(90), 0, 0)
    if posts:
        m_d = m_dark()
        for sx_ in (-1, 1):
            cb = kit.cylinder(loc=(sx_ * w * 0.4, 0, h / 2 + 3.0), r=0.012, depth=6.0, material=m_d, verts=8, name="Suspente")
            cb.parent = root
    gl = kit.area(Vector(loc) + (cam.C - Vector(loc)).normalized() * 1.2 * k, cam.C, size=2.5 * k, energy=90.0 * k * k,
                  color=(0.5, 0.85, 1.0))
    gl.data.use_shadow = False
    return root


# ------------------------------------------------------------------ RITA : hologramme (5 etats)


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


def head_halfwidth(z):
    t = (-z) ** 1.6 if z < 0 else 0.0
    q = 1 - z * z
    return 0.74 * (1 - 0.34 * t) * math.sqrt(q) if q > 0 else 0.0


def hair_halfwidth(z):
    zz = (z - 0.08) / 1.07
    q = 1 - zz * zz
    if q <= 0:
        return 0.0
    w = 0.86 * math.sqrt(q)
    if zz * 1.07 + 0.08 < -0.05:
        w *= 1.07
    return w


EXPR = {
    # brow : (base, interieur, arc, exterieur) ; mouth : (forme, amplitude)
    "poli": dict(eye=(1.0, 1.0), pupil=1.0, gaze=((0.0, -0.022), (0.0, -0.022)),
                 brow=((0.315, 0.0, 0.04, -0.012), (0.315, 0.0, 0.04, -0.012)), mouth=("smile", 0.042), sweat=False),
    "inquiet": dict(eye=(1.06, 1.06), pupil=0.9, gaze=((0.0, -0.022), (0.0, -0.022)),
                    brow=((0.30, 0.075, 0.025, -0.045), (0.30, 0.075, 0.025, -0.045)), mouth=("wobble", 0.012), sweat=True),
    "panique": dict(eye=(1.32, 1.32), pupil=0.55, gaze=((0.0, 0.0), (0.0, 0.0)),
                    brow=((0.35, 0.1, 0.02, -0.03), (0.35, 0.1, 0.02, -0.03)), mouth=("open", 0.1), sweat=True),
    "bete": dict(eye=(0.72, 1.18), pupil=1.05, gaze=((0.04, -0.012), (-0.045, 0.004)),
                 brow=((0.29, -0.035, 0.03, 0.0), (0.37, 0.05, 0.035, -0.02)), mouth=("grin", 0.06), sweat=False, tongue=True),
    "aie": dict(eye=(0.15, 0.15), pupil=0.0, gaze=((0.0, 0.0), (0.0, 0.0)),
                brow=((0.27, 0.09, 0.0, -0.06), (0.27, 0.09, 0.0, -0.06)), mouth=("open", 0.13), sweat=True, squint=True),
}


def feat_curves(expr="poli"):
    """Traits du visage en 2D (x, z) dans le repere de la tete : paupieres, iris, sourcils, nez, bouche, goutte."""
    ex_ = EXPR[expr]
    F = dict(lid_up=[], lid_lo=[], iris=[], brow=[], eye_c=[], squint=ex_.get("squint", False))
    for i, s in enumerate((-1, 1)):
        ex, ez = 0.285 * s, 0.1
        w = 0.27
        h = 0.17 * ex_["eye"][i]

        def X_(u):
            return ex - s * w / 2 + s * w * u

        def zc(u):
            return ez + 0.012 - 0.026 * u

        us = [k / 30.0 for k in range(31)]
        if F["squint"]:
            # yeux plisses en chevrons > <, pointe vers le nez
            def chev(u):
                if u < 0.5:
                    t = u / 0.5
                    return (ex + s * 0.11 - s * 0.21 * t, ez + 0.065 - 0.065 * t)
                t = (u - 0.5) / 0.5
                return (ex - s * 0.1 + s * 0.21 * t, ez - 0.065 * t)
            up = [chev(u) for u in us]
            lo = list(up)
        else:
            up = [(X_(u), zc(u) + h * 0.58 * math.sin(math.pi * u ** 0.85) ** 0.75) for u in us]
            lo = [(X_(u), zc(u) - h * 0.40 * math.sin(math.pi * u ** 1.05) ** 0.9) for u in us]
        F["lid_up"].append(up)
        F["lid_lo"].append(lo)
        gx, gz = ex_["gaze"][i]
        pr = ex_["pupil"]
        F["iris"].append((ex + gx, ez - 0.012 + gz, 0.03 * pr, 0.062 * pr * (0.9 + 0.1 * ex_["eye"][i])))
        F["eye_c"].append((ex, ez))
        base, inner, arch, outer = ex_["brow"][i]
        br = []
        for k in range(31):
            u = k / 30.0
            br.append((s * (0.1 + 0.34 * u), base + inner * (1 - u) ** 1.6 + arch * math.sin(math.pi * u) + outer * u))
        F["brow"].append(br)
    F["nose"] = [(0.012, -0.0), (0.022, -0.08), (0.034, -0.15), (0.02, -0.19), (-0.015, -0.2)]
    kind, amp = ex_["mouth"]
    F["mouth_closed"] = kind == "open"
    mp = []
    if kind == "open":
        for k in range(48):
            a = 2 * math.pi * k / 48
            mp.append((0.075 * math.sin(a), -0.44 - amp * 0.5 * math.cos(a) - 0.01))
    else:
        for k in range(41):
            u = k / 40.0
            x = -0.17 + 0.34 * u
            if kind == "smile":
                z = -0.415 - amp * math.sin(math.pi * u) + 0.007 * math.sin(3 * math.pi * u)
            elif kind == "wobble":
                z = -0.43 - amp * math.sin(math.pi * u) + 0.014 * math.sin(4 * math.pi * u)
            else:  # grin de travers
                z = -0.40 - amp * math.sin(math.pi * u) * (0.45 + 0.9 * u) + 0.03 * u
            mp.append((x, z))
    F["mouth"] = mp
    F["tongue"] = None
    if ex_.get("tongue"):
        tp = []
        for k in range(25):
            a = math.pi * k / 24
            tp.append((0.07 + 0.045 * math.cos(a), -0.47 - 0.05 * math.sin(a) + 0.0))
        F["tongue"] = tp
    F["sweat"] = None
    if ex_.get("sweat"):
        dp = []
        cx_, cz_ = -0.56, 0.32
        for k in range(33):
            a = 2 * math.pi * k / 32
            r = 0.05 * (1 - 0.55 * math.sin(a / 2) ** 6)
            dp.append((cx_ + r * math.sin(a) * 0.8, cz_ + r * (-math.cos(a)) + 0.06 * (math.sin(a / 2) ** 8)))
        F["sweat"] = dp
    return F


def m_holo_grid(name, color, strength, nu=44, nv=26, lw=0.07, nw=0.17, rim=3.0, core=0.03, line=1.0, node=3.5,
                scan=(150.0, 0.22), meridians=False, face_dim=0.55, fade=None, cull=True, rim_pow=2.2, node_col=None, flat=0.35,
                hair_mask=False):
    """Hologramme fil de fer : lignes de la grille UV (meridiens / paralleles), points lumineux aux croisements,
    liseré de Fresnel, lignes de balayage. Tout est dans le shader : en Unity, un Shader Graph additif sur un maillage UV."""
    m = newmat(name)
    g = G(m)
    lwn = g.node("ShaderNodeLayerWeight")
    lwn.inputs["Blend"].default_value = 0.5
    facing = g.m("POWER", lwn.outputs["Facing"], rim_pow)
    u, v, _ = g.sep(g.uv())
    fu = g.m("FRACT", g.m("MULTIPLY", u, nu))
    du = g.m("MINIMUM", fu, g.m("SUBTRACT", 1.0, fu))
    fv = g.m("FRACT", g.m("MULTIPLY", v, nv))
    dv = g.m("MINIMUM", fv, g.m("SUBTRACT", 1.0, fv))
    lu = g.m("LESS_THAN", du, lw)
    lv = g.m("LESS_THAN", dv, lw)
    lines = lu if meridians else g.m("MAXIMUM", lu, lv)
    nodes = g.m("MULTIPLY", g.m("LESS_THAN", du, nw), g.m("LESS_THAN", dv, nw))
    if meridians:
        nodes = g.m("MULTIPLY", nodes, 0.0)
    ox, oy, oz = g.sep(g.obj())
    if face_dim > 0:
        fe = g.m("ADD", g.m("POWER", g.m("DIVIDE", ox, 0.52), 2.0), g.m("POWER", g.m("DIVIDE", g.m("ADD", oz, 0.1), 0.6), 2.0))
        fm = g.m("MULTIPLY", g.mr(fe, 0.55, 1.0, 1.0, 0.0), g.m("LESS_THAN", oy, 0.0))
        lines = g.m("MULTIPLY", lines, g.m("SUBTRACT", 1.0, g.m("MULTIPLY", fm, face_dim)))
        nodes = g.m("MULTIPLY", nodes, g.m("SUBTRACT", 1.0, g.m("MULTIPLY", fm, face_dim * 0.7)))
    if hair_mask:
        fr = g.m("ADD", g.m("MULTIPLY", g.m("COSINE", g.m("MULTIPLY", ox, 11.0)), 0.035), 0.43)
        top = g.m("GREATER_THAN", oz, fr)
        sides = g.m("MULTIPLY", g.m("GREATER_THAN", g.m("ABSOLUTE", ox), 0.6), g.m("GREATER_THAN", oz, -0.74))
        cov = g.m("MAXIMUM", top, sides)
        keep = g.m("SUBTRACT", 1.0, g.m("MULTIPLY", cov, 0.92))
        lines = g.m("MULTIPLY", lines, keep)
        nodes = g.m("MULTIPLY", nodes, keep)
    k = g.m("ADD", g.m("MULTIPLY", facing, rim), core)
    relief = g.m("ADD", g.m("MULTIPLY", facing, 1.0 - flat), flat)
    k = g.m("ADD", k, g.m("MULTIPLY", g.m("MULTIPLY", lines, line), relief))
    k = g.m("ADD", k, g.m("MULTIPLY", g.m("MULTIPLY", nodes, node), relief))
    if scan:
        s = g.m("SINE", g.m("MULTIPLY", oz, scan[0]))
        s = g.m("ADD", g.m("MULTIPLY", s, scan[1]), 1.0 - scan[1])
        k = g.m("MULTIPLY", k, s)
    if fade is not None:
        k = g.m("MULTIPLY", k, g.mr(oz, fade[0], fade[1], 0.0, 1.0))
    col = g.mixc(nodes, color, node_col or (0.85, 0.97, 1.0))
    g.additive(col, g.m("MULTIPLY", k, strength))
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = cull
    return m


def m_holo_line(name, color, strength):
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    g.additive(color, strength)
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    return m


def m_holo_facets(name, color, strength, edge=0.018, edge_s=5.0, fill=0.55, rim=1.6, scan=(60.0, 0.2)):
    """Etat polygones : facettes plates qui s'allument selon leur orientation + aretes vives (noeud Wireframe)."""
    m = newmat(name)
    g = G(m)
    wf = g.node("ShaderNodeWireframe")
    wf.use_pixel_size = False
    wf.inputs["Size"].default_value = edge
    lwn = g.node("ShaderNodeLayerWeight")
    lwn.inputs["Blend"].default_value = 0.35
    fac = lwn.outputs["Facing"]
    ox, oy, oz = g.sep(g.obj())
    jitter = g.wn(g.comb(g.m("FLOOR", g.m("MULTIPLY", ox, 9.0)), g.m("FLOOR", g.m("MULTIPLY", oz, 9.0)), 1.3))
    k = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", 1.0, fac), fill), g.m("MULTIPLY", fac, rim))
    k = g.m("MULTIPLY", k, g.m("ADD", g.m("MULTIPLY", jitter, 0.5), 0.6))
    k = g.m("ADD", k, g.m("MULTIPLY", wf.outputs[0], edge_s))
    if scan:
        s = g.m("SINE", g.m("MULTIPLY", oz, scan[0]))
        k = g.m("MULTIPLY", k, g.m("ADD", g.m("MULTIPLY", s, scan[1]), 1.0 - scan[1]))
    g.additive(color, g.m("MULTIPLY", k, strength))
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    return m


def _uv_head(name, parent, mat, seg=64, rings=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=seg, ring_count=rings, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        v.co = head_deform(*v.co)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    o.parent = parent
    return o


def _uv_hair(name, parent, mat, seg=72, rings=40, cut=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=seg, ring_count=rings, location=(0, 0, 0))
    hair = bpy.context.object
    hair.name = name
    for v in hair.data.vertices:
        x, y, z = v.co
        X, Y, Z = x * 0.86, y * 0.95 + 0.05, z * 1.07 + 0.08
        if Z < -0.05:
            k = min(1.0, (-0.05 - Z) / 0.6)
            X *= 1 + 0.07 * k
        v.co = (X, Y, Z)
    if cut:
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
    hair.data.materials.append(mat)
    for p in hair.data.polygons:
        p.use_smooth = True
    hair.parent = parent
    return hair


def hair_front(x, z):
    zz = (z - 0.08) / 1.07
    xx = x / 0.86
    q = 1 - xx * xx - zz * zz
    return (-0.95 * math.sqrt(q) if q > 0 else 0.0) + 0.05


def _headset(root, m_line, m_line2, m_cup, k=1.0, poly=False):
    n = 12 if poly else 49
    band = []
    for i in range(n):
        a = math.radians(-12 + i * (204.0 / (n - 1)))
        band.append((0.95 * math.cos(a), 0.02, 0.06 + 1.13 * math.sin(a)))
    poly_curve("RitaArceau", band, 0.03 * k, m_line2, parent=root)
    for s in (-1, 1):
        cup = kit.cylinder(loc=(s * 0.95, 0.0, -0.15), r=0.17, depth=0.12, rot=(0, math.pi / 2, 0), material=m_cup,
                           verts=8 if poly else 32, name="RitaEcouteur")
        cup.parent = root
        ring = []
        nn = 8 if poly else 32
        for i in range(nn + 1):
            a = 2 * math.pi * i / nn
            ring.append((s * 1.015, 0.17 * math.cos(a), -0.15 + 0.17 * math.sin(a)))
        poly_curve("RitaCoussin", ring, 0.012 * k, m_line, parent=root)
    boom = [(-0.98, -0.08, -0.22), (-0.92, -0.36, -0.36), (-0.74, -0.6, -0.47), (-0.5, -0.72, -0.52), (-0.33, -0.75, -0.53)]
    poly_curve("RitaPerche", boom, 0.014 * k, m_line, parent=root)
    mic = kit.sphere(loc=(-0.31, -0.76, -0.53), r=0.04, scale=(1.4, 1, 1), material=m_line, segments=8 if poly else 16, name="RitaMicro")
    mic.parent = root


def _features_curves(root, F, m_line, m_line2, m_fill, m_iris, m_spark, lw=1.35, step=1, dy=0.016):
    """Dessine les traits (courbes lumineuses) sur la surface du visage. step > 1 : traits en segments droits (etat polygones)."""

    def dec(pts):
        if step <= 1:
            return pts
        out = pts[::step]
        if out[-1] != pts[-1]:
            out.append(pts[-1])
        return out

    for i in range(2):
        up, lo = dec(F["lid_up"][i]), dec(F["lid_lo"][i])
        ru = [0.55 + 0.6 * math.sin(math.pi * (k / max(1, len(up) - 1))) for k in range(len(up))]
        poly_curve("RitaPaupiere", [on_face(x, z, dy) for (x, z) in up], 0.016 * lw, m_line, radii=ru, parent=root)
        if not F["squint"]:
            poly_curve("RitaPaupiereBas", [on_face(x, z, dy) for (x, z) in lo[1:-1]], 0.008 * lw, m_line2, parent=root)
            s = -1 if i == 0 else 1
            for kx in (0.72, 0.85, 0.96):
                p0 = on_face(*F["lid_up"][i][int(kx * 30)], dy)
                p1 = (p0[0] + s * 0.035, p0[1] - 0.01, p0[2] + 0.03 - kx * 0.012)
                poly_curve("RitaCil", [p0, p1], 0.008, m_line, radii=[1.0, 0.3], parent=root)
            outline = list(F["lid_up"][i]) + list(reversed(F["lid_lo"][i]))
            cx = sum(o[0] for o in outline) / len(outline)
            cz = sum(o[1] for o in outline) / len(outline)
            verts = [on_face(cx, cz, dy * 0.5)] + [on_face(o[0], o[1], dy * 0.5) for o in outline]
            faces = [(0, k + 1, (k + 1) % len(outline) + 1) for k in range(len(outline))]
            mesh_data("RitaBlancOeil", verts, faces, [m_fill], parent=root)
            icx, icz, ri, ro = F["iris"][i]
            if ro > 0:
                n = 12 if step > 1 else 40
                verts = []
                for k in range(n):
                    a = 2 * math.pi * k / n
                    verts.append(on_face(icx + ri * math.cos(a), icz + ri * math.sin(a), dy + 0.004))
                    verts.append(on_face(icx + ro * math.cos(a), icz + ro * math.sin(a), dy + 0.004))
                faces = [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * n), (2 * k + 2) % (2 * n)) for k in range(n)]
                mesh_data("RitaIris", verts, faces, [m_iris], parent=root)
                hx, hz = icx - 0.024 * ro / 0.062, icz + 0.024 * ro / 0.062
                rg = 0.015 * ro / 0.062
                verts = [on_face(hx, hz, dy + 0.008)] + [on_face(hx + rg * math.cos(2 * math.pi * k / 16), hz + rg * math.sin(2 * math.pi * k / 16), dy + 0.008) for k in range(16)]
                faces = [(0, k + 1, (k + 1) % 16 + 1) for k in range(16)]
                mesh_data("RitaReflet", verts, faces, [m_spark], parent=root)
        br = dec(F["brow"][i])
        poly_curve("RitaSourcil", [on_face(x, z, dy) for (x, z) in br], 0.024 * lw, m_line,
                   radii=[1.0 - 0.5 * (k / max(1, len(br) - 1)) for k in range(len(br))], parent=root)
    poly_curve("RitaNez", [on_face(x, z) for (x, z) in F["nose"]], 0.007, m_line2, parent=root)
    mp = dec(F["mouth"])
    if F["mouth_closed"]:
        poly_curve("RitaBouche", [on_face(x, z, dy) for (x, z) in mp], 0.013 * lw, m_line, closed=True, parent=root)
        verts = [on_face(sum(p[0] for p in mp) / len(mp), sum(p[1] for p in mp) / len(mp), dy * 0.6)] + [on_face(x, z, dy * 0.6) for (x, z) in mp]
        faces = [(0, k + 1, (k + 1) % len(mp) + 1) for k in range(len(mp))]
        mesh_data("RitaBoucheFond", verts, faces, [m_fill], parent=root)
    else:
        rads = [0.5 + 0.6 * math.sin(math.pi * k / max(1, len(mp) - 1)) ** 0.5 for k in range(len(mp))]
        poly_curve("RitaBouche", [on_face(x, z, dy) for (x, z) in mp], 0.014 * lw, m_line, radii=rads, parent=root)
        if step <= 1:
            for s in (-1, 1):
                x0, z0 = mp[0] if s < 0 else mp[-1]
                poly_curve("RitaFossette", [on_face(x0 - s * 0.005, z0 + 0.01, dy), on_face(x0 + s * 0.03, z0 + 0.03, dy)], 0.007,
                           m_line2, radii=[1.0, 0.4], parent=root)
    if F["tongue"]:
        poly_curve("RitaLangue", [on_face(x, z, dy) for (x, z) in F["tongue"]], 0.01 * lw, m_line2, parent=root)
    if F["sweat"]:
        poly_curve("RitaGoutte", [(x, -0.62, z) for (x, z) in F["sweat"]], 0.008, m_line, closed=True, parent=root)


def _motes(root, n, seed, mat, r=0.012, spread=1.0, side_bias=0.6, name="RitaPoussiere"):
    """Points lumineux qui flottent autour de la tete (donnees qui s'echappent)."""
    rr = random.Random(seed)
    pts, rots, scl = [], [], []
    for _ in range(n):
        a = rr.uniform(0, 2 * math.pi)
        z = rr.uniform(-1.1, 1.3)
        rad = rr.uniform(1.0, 1.0 + 0.9 * spread)
        x = rad * math.cos(a) * 0.95
        y = rad * math.sin(a) * 0.8
        if rr.random() < side_bias:
            x = abs(x) + rr.uniform(0.0, 0.4)
        pts.append((x, min(y, 0.3), z))
        rots.append((0, 0, 0))
        s = rr.uniform(0.4, 1.3)
        scl.append((s, s, s))
    proto = kit.sphere(r=r, material=mat, segments=8, name=name + "Proto")
    o = kit.scatter(proto, pts, rots, scl, name=name)
    o.parent = root
    return o


def _disintegrate(root, mat, amount=0.6, cell=0.055, seed=9, side=1, n_free=200):
    """Cubes qui se detachent d'un cote du visage (glitch apres un coup)."""
    cube = kit.cube(size=(1, 1, 1), material=mat, name="RitaPixProto")
    rr = random.Random(seed)
    cpts, crot, cscl = [], [], []
    for iz in range(-18, 22):
        for ix in range(0, 20):
            qx, qz = ix * cell, iz * cell
            x, z = qx + cell / 2, qz + cell / 2
            if z > 1.13 or z < -1.0:
                continue
            yf = front_y(x, z)
            hw = hair_halfwidth(z)
            if yf > -0.02 and x > hw:
                continue
            if yf > -0.02:
                yf = hair_front(min(x, hw * 0.99), z)
            t = 0.9 - amount * 0.5 + 0.08 * math.sin(2.2 * qz + 0.5) + 0.06 * math.sin(9.0 * qz + 1.3)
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
            cpts.append((px * side, py, pz))
            tilt = min(1.0, drift * 2.0)
            crot.append((rr.uniform(-1, 1) * tilt, rr.uniform(-1, 1) * tilt, rr.uniform(-1, 1) * tilt))
            cscl.append((sc_, sc_, sc_))
    for i in range(n_free):
        z = rr.uniform(-0.9, 1.1)
        x = rr.uniform(0.6, 1.9)
        cpts.append((x * side, rr.uniform(-1.0, 0.3), z + (x - 0.5) * rr.uniform(0.0, 0.5)))
        s_ = cell * rr.uniform(0.25, 0.7)
        cscl.append((s_, s_, s_))
        crot.append((rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6)))
    pix = kit.scatter(cube, cpts, crot, cscl, name="RitaPixels")
    pix.parent = root
    return pix


def rita(F, height, cam, state="hd", expr="poli", hs=1.0, pitch=None, yaw_off=0.0, disint=0.0, light_e=6000.0,
         motes=260, name="RITA", tint=None, beam=False, lw=1.35):
    """Le visage holographique geant de RITA : fil de fer et points lumineux, bleu-blanc.
    state : 'hd' (grille fine), 'poly' (facettes), 'pix' (cubes), 'ascii' (caracteres), 'smiley'.
    F : centre de la tete (monde) ; height : hauteur totale (cheveux compris)."""
    S = height / 2.35
    root = empty(name, F)
    d = cam.C - Vector(F)
    yaw = math.atan2(d.x, -d.y) + yaw_off
    if pitch is None:
        pitch = math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y))) + 4.0
    root.rotation_euler = (math.radians(pitch), 0.0, yaw)
    root.scale = (S, S, S)
    col = tint or (0.22, 0.76, 1.0)
    colw = (0.72, 0.94, 1.0)
    Fc = feat_curves(expr) if state in ("hd", "poly", "pix", "ascii") else None
    if state == "hd":
        _rita_hd(root, Fc, hs, col, colw, motes, lw)
    elif state == "poly":
        _rita_poly(root, Fc, hs, col, colw)
    elif state == "pix":
        _rita_pix(root, Fc, hs, col, colw)
    elif state == "ascii":
        _rita_ascii(root, Fc, hs, col, colw)
    else:
        _rita_smiley(root, hs, col, colw)
    if disint > 0 and state in ("hd", "poly"):
        _disintegrate(root, m_holo_line("RitaPixM", (0.45, 0.9, 1.0), 2.6 * hs), amount=disint)
    if beam:
        _beam(root, hs)
    if light_e > 0:
        fl = kit.area(Vector(F) + d.normalized() * height * 0.25, cam.C, size=height * 0.6, energy=light_e, color=(0.35, 0.8, 1.0))
        fl.data.use_shadow = False
        fl.data.specular_factor = 0.4
    return root


def _rita_hd(root, Fc, hs, col, colw, motes, lw):
    m_head = m_holo_grid("RitaGrille", col, 1.7 * hs, nu=48, nv=28, lw=0.045, nw=0.09, rim=3.0, core=0.02, line=1.15,
                         node=3.4, face_dim=0.62, flat=0.3, hair_mask=True)
    _uv_head("RitaTete", root, m_head)
    m_hair = m_holo_grid("RitaCheveux", (0.3, 0.62, 1.0), 2.1 * hs, nu=150, nv=20, lw=0.12, rim=5.0, core=0.09, line=1.7,
                         meridians=True, face_dim=0.0, scan=(150.0, 0.3), flat=0.55)
    _uv_hair("RitaCoupe", root, m_hair)
    m_line = m_holo_line("RitaTrait", colw, 15.0 * hs)
    m_line2 = m_holo_line("RitaTrait2", (0.5, 0.88, 1.0), 4.5 * hs)
    m_fill = m_holo_line("RitaRemplissage", (0.45, 0.85, 1.0), 0.9 * hs)
    m_iris = m_holo_line("RitaIrisM", (0.35, 0.92, 1.0), 7.5 * hs)
    m_spark = m_holo_line("RitaEclat", (0.9, 1.0, 1.0), 20.0 * hs)
    m_cup = m_holo_grid("RitaEcouteurM", (0.3, 0.62, 1.0), 1.6 * hs, nu=16, nv=8, rim=3.0, core=0.05, face_dim=0.0, node=2.0)
    # frange : bord lumineux
    fr = []
    for j in range(61):
        x = -0.64 + 1.28 * j / 60.0
        z = 0.43 + 0.035 * math.cos(x * 11.0) + 0.012
        fr.append((x, hair_front(x, z) - 0.012, z, 1.0))
    multi_curve("RitaFrange", [fr], 0.009, m_line, parent=root)
    _hair_lines(root, m_line, m_line2)
    _features_curves(root, Fc, m_line, m_line2, m_fill, m_iris, m_spark, lw=lw)
    _headset(root, m_line, m_line2, m_cup, k=1.0)
    if motes:
        _motes(root, motes, 5, m_holo_line("RitaPoint", (0.7, 0.95, 1.0), 7.0 * hs), r=0.0075)


def _hair_lines(root, m_line, m_line2, k=1.0):
    """Meches balayees depuis la raie, meches laterales du carre, et contour du carre (comme sur la key art)."""
    strands = []
    for (x1, z1, bend) in ((-0.62, 0.5, -0.12), (-0.38, 0.47, -0.1), (-0.12, 0.45, -0.05), (0.2, 0.46, 0.06), (0.46, 0.48, 0.1)):
        pts = []
        x0, z0 = 0.06, 1.1
        for j in range(25):
            u = j / 24.0
            x = x0 + (x1 - x0) * u + bend * math.sin(math.pi * u)
            z = z0 + (z1 - z0) * (u ** 0.85)
            pts.append((x, hair_front(x, z) - 0.012, z, 1.0 - 0.6 * u))
        strands.append(pts)
    for s in (-1, 1):
        for (xr, zt) in ((0.66, 0.55), (0.74, 0.62), (0.8, 0.7)):
            pts = []
            for j in range(25):
                u = j / 24.0
                z = zt - (zt + 0.7) * u
                hw = hair_halfwidth(z)
                x = s * min(xr + 0.05 * u, hw * 0.97)
                pts.append((x, hair_front(x, z) - 0.012, z, 1.0 - 0.5 * u))
            strands.append(pts)
    multi_curve("RitaMeches", strands, 0.007 * k, m_line2, parent=root)
    outline = []
    for s in (-1, 1):
        pts = []
        for j in range(41):
            u = j / 40.0
            z = 1.12 - 1.86 * u
            hw = hair_halfwidth(z)
            pts.append((s * hw * 0.985, -0.12 - 0.15 * u, z, 1.0))
        pts.append((s * 0.84, -0.32, -0.77, 0.8))
        pts.append((s * 0.7, -0.42, -0.79, 0.5))
        outline.append(pts)
    multi_curve("RitaContourCarre", outline, 0.011 * k, m_line, parent=root)


def _rita_poly(root, Fc, hs, col, colw):
    m_face = m_holo_facets("RitaFacettes", col, 1.25 * hs, edge=0.02, edge_s=5.0, fill=0.45, rim=1.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, 0))
    head = bpy.context.object
    head.name = "RitaTetePoly"
    for v in head.data.vertices:
        v.co = head_deform(*v.co)
    head.data.materials.append(m_face)
    head.parent = root
    pts = [tuple(v.co) for v in head.data.vertices if v.co.y < 0.25]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, 0))
    hair = bpy.context.object
    hair.name = "RitaCoupePoly"
    bm = bmesh.new()
    bm.from_mesh(hair.data)
    for v in bm.verts:
        x, y, z = v.co
        X, Y, Z = x * 0.88, y * 0.97 + 0.06, z * 1.08 + 0.09
        if Z < -0.05:
            X *= 1.07
        v.co = (X, Y, Z)
    kill = [f for f in bm.faces if (f.calc_center_median().y < -0.1 and f.calc_center_median().z < 0.45 and abs(f.calc_center_median().x) < 0.66) or f.calc_center_median().z < -0.74]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(hair.data)
    bm.free()
    hair.data.materials.append(m_holo_facets("RitaCoupeFacettes", (0.3, 0.6, 1.0), 1.2 * hs, edge=0.02, edge_s=4.0, fill=0.5, rim=1.8))
    hair.parent = root
    m_pt = m_holo_line("RitaSommet", (0.8, 0.97, 1.0), 12.0 * hs)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.022, location=(0, 0, 0))
    pp = bpy.context.object
    pp.name = "RitaSommetProto"
    pp.data.materials.append(m_pt)
    sp = kit.scatter(pp, [(x, y - 0.01, z) for (x, y, z) in pts], None, None, name="RitaSommets")
    sp.parent = root
    m_line = m_holo_line("RitaTraitP", colw, 13.0 * hs)
    m_line2 = m_holo_line("RitaTraitP2", (0.5, 0.88, 1.0), 4.0 * hs)
    m_fill = m_holo_line("RitaRemplP", (0.45, 0.85, 1.0), 0.7 * hs)
    m_iris = m_holo_line("RitaIrisP", (0.35, 0.92, 1.0), 7.0 * hs)
    m_spark = m_holo_line("RitaEclatP", (0.9, 1.0, 1.0), 16.0 * hs)
    _features_curves(root, Fc, m_line, m_line2, m_fill, m_iris, m_spark, lw=1.5, step=6, dy=0.03)
    _headset(root, m_line, m_line2, m_holo_facets("RitaEcouteurP", (0.3, 0.6, 1.0), 1.2 * hs), poly=True)


def _raster_features(Fc, cell):
    """Cellules (ix, iz) touchees par les traits, avec leur type : 'trait', 'iris', 'bouche'."""
    marks = {}

    def mark_poly(pts, kind, thick=0.6):
        for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
            L = math.hypot(x1 - x0, z1 - z0)
            n = max(1, int(L / (cell * 0.3)))
            for k in range(n + 1):
                t = k / n
                x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                marks[(math.floor(x / cell), math.floor(z / cell))] = kind

    for i in range(2):
        mark_poly(Fc["lid_up"][i], "trait")
        if not Fc["squint"]:
            mark_poly(Fc["lid_lo"][i][3:-3], "trait")
            icx, icz, ri, ro = Fc["iris"][i]
            if ro > 0:
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        marks[(math.floor(icx / cell) + dx * (1 if ro > 0.05 else 0), math.floor(icz / cell) + dz * (1 if ro > 0.05 else 0))] = "iris"
        mark_poly(Fc["brow"][i], "trait")
    mark_poly(Fc["mouth"] + ([Fc["mouth"][0]] if Fc["mouth_closed"] else []), "bouche")
    if Fc["tongue"]:
        mark_poly(Fc["tongue"], "trait")
    return marks


def _rita_pix(root, Fc, hs, col, colw, cell=0.095, seed=4):
    rr = random.Random(seed)
    marks = _raster_features(Fc, cell)
    groups = {"peau": [], "cheveux": [], "trait": [], "iris": [], "bouche": [], "libre": []}
    for iz in range(-12, 13):
        for ix in range(-11, 11):
            x, z = (ix + 0.5) * cell, (iz + 0.5) * cell
            hw_h = head_halfwidth(z)
            hw_c = hair_halfwidth(z)
            in_head = abs(x) < hw_h * 0.98
            fringe = 0.43 + 0.035 * math.cos(x * 11.0)
            in_hair = abs(x) < hw_c * 0.97 and (z > fringe or abs(x) > 0.62 or (not in_head)) and z > -0.74
            key = (ix, iz)
            if key in marks and in_head:
                g = marks[key]
                y = front_y(x, z) - 0.03
            elif in_hair:
                g = "cheveux"
                y = hair_front(x, z) - 0.02
            elif in_head:
                g = "peau"
                y = front_y(x, z)
            else:
                continue
            if g in ("peau", "cheveux") and rr.random() < 0.05:
                continue
            groups[g].append((x, y, z))
    # cubes qui se detachent a droite
    for (x, y, z) in list(groups["cheveux"]) + list(groups["peau"]):
        if x > 0.35 and rr.random() < 0.18:
            d = rr.uniform(0.15, 0.9)
            groups["libre"].append((x + d, y - d * rr.uniform(0.2, 0.6), z + d * rr.uniform(-0.2, 0.5)))
    mats = {
        "peau": m_holo_line("RitaPixPeau", (0.2, 0.62, 1.0), 1.1 * hs),
        "cheveux": m_holo_line("RitaPixCheveux", (0.16, 0.42, 1.0), 1.4 * hs),
        "trait": m_holo_line("RitaPixTrait", colw, 9.0 * hs),
        "iris": m_holo_line("RitaPixIris", (0.4, 0.95, 1.0), 12.0 * hs),
        "bouche": m_holo_line("RitaPixBouche", colw, 9.0 * hs),
        "libre": m_holo_line("RitaPixLibre", (0.35, 0.8, 1.0), 2.5 * hs),
    }
    for gname, pts in groups.items():
        if not pts:
            continue
        bm = bmesh.new()
        bm_box(bm, (0, 0, 0), (1, 1, 1), 0)
        proto = mesh_obj("RitaPixProto_" + gname, bm, [mats[gname]])
        # liseré : un cube un peu plus petit et plus lumineux dessine l'arete de chaque pixel
        s = cell * (0.86 if gname != "libre" else 0.6)
        scl = [(s * rr.uniform(0.85, 1.0),) * 3 if gname == "libre" else (s, s * 0.6, s) for _ in pts]
        rots = [(rr.uniform(-0.4, 0.4), rr.uniform(-0.4, 0.4), rr.uniform(-0.4, 0.4)) if gname == "libre" else (0, 0, 0) for _ in pts]
        o = kit.scatter(proto, pts, rots, scl, name="RitaPix_" + gname)
        o.parent = root
    # cadre de pixels du casque (arceau en marches d'escalier)
    stairs = []
    for i in range(25):
        a = math.radians(-12 + i * (204.0 / 24))
        x, z = 0.95 * math.cos(a), 0.06 + 1.13 * math.sin(a)
        stairs.append((round(x / cell) * cell, 0.02, round(z / cell) * cell))
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), (1, 1, 1), 0)
    pr = mesh_obj("RitaPixCasqueProto", bm, [m_holo_line("RitaPixCasque", (0.5, 0.88, 1.0), 4.0 * hs)])
    o = kit.scatter(pr, stairs, None, [(cell * 0.7,) * 3 for _ in stairs], name="RitaPixCasque")
    o.parent = root


def _rita_ascii(root, Fc, hs, col, colw, cols=21, rows=18):
    """Etat ASCII : chaque rangee est une ligne de texte monospace. Cheveux en meches (barres obliques) depuis la raie,
    peau en points epars, traits en glyphes vifs (O, o, tilde, soulignement, barres)."""
    cw = 2.3 / cols
    ch = 2.35 / rows

    def cell(x, z):
        return (int(math.floor((x + 1.15) / cw)), int(math.floor((1.2 - z) / ch)))

    cellmark = {}
    for i in range(2):
        for (x, z) in Fc["lid_up"][i][4:-4:6]:
            cellmark[cell(x, z + 0.04)] = "-"
        icx, icz, ri, ro = Fc["iris"][i]
        if ro > 0:
            cellmark[cell(icx, icz)] = "O" if ro > 0.055 else "o"
        for (x, z) in Fc["brow"][i][::5]:
            cellmark[cell(x, z)] = "~"
    for k, (x, z) in enumerate(Fc["mouth"]):
        c = cell(x, z)
        if c not in cellmark:
            cellmark[c] = "_" if abs(x) < 0.07 else ("\\" if x < 0 else "/")
    if Fc["tongue"]:
        x, z = Fc["tongue"][12]
        cellmark[cell(x, z - 0.03)] = "U"
    lines = []
    for r in range(rows):
        z = 1.2 - (r + 0.5) * ch
        s_ = []
        for c in range(cols):
            x = -1.15 + (c + 0.5) * cw
            hw_h = head_halfwidth(z)
            hw_c = hair_halfwidth(z)
            in_head = abs(x) < hw_h
            fringe = 0.43 + 0.035 * math.cos(x * 11.0)
            in_hair = abs(x) < hw_c and (z > fringe or abs(x) > 0.62 or not in_head) and z > -0.74
            if (c, r) in cellmark and in_head:
                s_.append(cellmark[(c, r)])
            elif in_hair:
                if z > fringe and z - fringe < ch * 0.9 and abs(x) < 0.62:
                    s_.append("~")
                elif abs(x) < 0.12:
                    s_.append("|")
                else:
                    s_.append("/" if x < 0 else "\\")
            elif in_head:
                s_.append(":" if (c + r) % 3 == 0 else ".")
            else:
                s_.append(" ")
        lines.append("".join(s_).rstrip())
    m_txt = m_holo_line("RitaAscii", (0.25, 0.7, 1.0), 2.2 * hs)
    m_hair = m_holo_line("RitaAsciiCheveux", (0.3, 0.75, 1.0), 4.5 * hs)
    m_hot = m_holo_line("RitaAsciiTrait", colw, 16.0 * hs)
    size = cw / 0.602
    for r, line in enumerate(lines):
        if not line.strip():
            continue
        t = text_obj(line, size, m_txt, font=MONO, align="LEFT", name="RitaAsciiL%d" % r, parent=root, offset=size * 0.035)
        t.data.materials.append(m_hair)
        t.data.materials.append(m_hot)
        z = 1.2 - (r + 0.5) * ch
        for i_, chx in enumerate(line):
            x = -1.15 + (i_ + 0.5) * cw
            if (i_, r) in cellmark and chx == cellmark[(i_, r)]:
                t.data.body_format[i_].material_index = 2
            elif chx in "/|\\~":
                t.data.body_format[i_].material_index = 1
        t.location = (-1.15, -0.55, 1.2 - (r + 0.5) * ch - size * 0.3)
        t.rotation_euler = (math.radians(90), 0, 0)
    return lines


def _rita_smiley(root, hs, col, colw):
    m_line = m_holo_line("RitaSmiley", colw, 9.0 * hs)
    m_fill = m_holo_line("RitaSmileyFond", (0.2, 0.6, 1.0), 0.35 * hs)
    ring = [(0.82 * math.cos(2 * math.pi * k / 72), -0.4, 0.82 * math.sin(2 * math.pi * k / 72) + 0.05) for k in range(72)]
    poly_curve("RitaSmileyRond", ring, 0.055, m_line, closed=True, parent=root)
    verts = [(0, -0.39, 0.05)] + list(ring)
    mesh_data("RitaSmileyDisque", verts, [(0, k + 1, (k + 1) % 72 + 1) for k in range(72)], [m_fill], parent=root)
    for s in (-1, 1):
        e = kit.sphere(loc=(s * 0.27, -0.45, 0.28), r=0.09, scale=(0.8, 0.5, 1.25), material=m_line, segments=24, name="RitaSmileyOeil")
        e.parent = root
    arc = []
    for k in range(33):
        a = math.radians(205 + 130 * k / 32)
        arc.append((0.5 * math.cos(a), -0.42, 0.12 + 0.5 * math.sin(a)))
    poly_curve("RitaSmileyBouche", arc, 0.055, m_line, parent=root)


def _beam(root, hs):
    """Faisceau du projecteur, sous le visage (cone additif tres doux)."""
    m = newmat("RitaFaisceauM")
    g = G(m)
    ox, oy, oz = g.sep(g.obj())
    f = g.mr(oz, -6.0, -1.2, 0.0, 1.0)
    lwn = g.node("ShaderNodeLayerWeight")
    lwn.inputs["Blend"].default_value = 0.4
    k = g.m("MULTIPLY", f, g.m("POWER", lwn.outputs["Facing"], 3.0))
    g.additive((0.3, 0.75, 1.0), g.m("MULTIPLY", k, 0.35 * hs))
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    c = kit.cone(loc=(0, 0, -3.7), r1=0.08, r2=0.9, depth=5.0, material=m, verts=48, name="RitaFaisceau")
    c.parent = root
    return c


# ------------------------------------------------------------------ clavier de bureau AZERTY

U_KEY = 0.019
KB_ROWS = [
    [(1, "Échap"), (1, None), (1, "F1"), (1, "F2"), (1, "F3"), (1, "F4"), (0.5, None), (1, "F5"), (1, "F6"), (1, "F7"), (1, "F8"),
     (0.5, None), (1, "F9"), (1, "F10"), (1, "F11"), (1, "F12")],
    [(1, "²"), (1, "1"), (1, "2"), (1, "3"), (1, "4"), (1, "5"), (1, "6"), (1, "7"), (1, "8"), (1, "9"), (1, "0"), (1, "°"),
     (1, "+"), (2, "←")],
    [(1.5, "Tab"), (1, "A"), (1, "Z"), (1, "E"), (1, "R"), (1, "T"), (1, "Y"), (1, "U"), (1, "I"), (1, "O"), (1, "P"), (1, "¨"),
     (1, "£"), (1.5, "µ")],
    [(1.75, "Verr"), (1, "Q"), (1, "S"), (1, "D"), (1, "F"), (1, "G"), (1, "H"), (1, "J"), (1, "K"), (1, "L"), (1, "M"), (1, "%"),
     (2.25, "Entrée")],
    [(2.25, "Maj"), (1, "W"), (1, "X"), (1, "C"), (1, "V"), (1, "B"), (1, "N"), (1, "?"), (1, "."), (1, "/"), (1, "§"),
     (2.75, "Maj")],
    [(1.25, "Ctrl"), (1.25, ""), (1.25, "Alt"), (6.25, ""), (1.25, "Alt Gr"), (1.25, ""), (1.25, ""), (1.25, "Ctrl")],
]
KB_NAV = [
    [(1, "Impr"), (1, "Arrêt"), (1, "Pause")],
    [(1, "Inser"), (1, "Début"), (1, "Préc")],
    [(1, "Suppr"), (1, "Fin"), (1, "Suiv")],
    [],
    [(1, None), (1, ""), (1, None)],
    [(1, ""), (1, ""), (1, "")],
]
KB_NUM = [
    [],
    [(1, "Verr"), (1, "/"), (1, "*"), (1, "-")],
    [(1, "7"), (1, "8"), (1, "9"), (1, "+", 2)],
    [(1, "4"), (1, "5"), (1, "6")],
    [(1, "1"), (1, "2"), (1, "3"), (1, "Entr", 2)],
    [(2, "0"), (1, ".")],
]
KB_L = 0.012 * 2 + 22.5 * U_KEY
KB_D = 0.158


def key_slots():
    slots = []
    seen = {}
    for block, x0 in ((KB_ROWS, 0.012), (KB_NAV, 0.012 + 15.25 * U_KEY), (KB_NUM, 0.012 + 18.5 * U_KEY)):
        for r, row in enumerate(block):
            yc = -KB_D / 2 + 0.012 + U_KEY / 2 + (5 - r) * U_KEY + (0.4 * U_KEY if r == 0 else 0.0)
            x = x0
            for key in row:
                wu, lab = key[0], key[1]
                hu = key[2] if len(key) > 2 else 1
                if lab is not None:
                    tag = lab
                    if lab in ("Ctrl", "Alt", "Maj", ""):
                        n = seen.get(lab, 0)
                        seen[lab] = n + 1
                        tag = "%s#%d" % (lab, n)
                    slots.append(dict(x=x + wu * U_KEY / 2, y=yc - (hu - 1) * U_KEY / 2, w=wu, h=hu, lab=lab, tag=tag))
                x += wu * U_KEY
    return slots


def keycap_box(bm, x, y, wu, hu, z0=0.0, mat=0, hgt=0.0088):
    w = wu * U_KEY - 0.0018
    d = hu * U_KEY - 0.0018
    bm_box(bm, (x, y, z0 + hgt / 2), (w, d, hgt), mat, top_scale=((w - 0.0042) / w, (d - 0.0042) / d))


def kb_mats():
    return dict(case=m_beige("A_ClavierBoitier", (0.62, 0.52, 0.36), 0.52), cap=m_beige("A_ClavierTouche", (0.80, 0.70, 0.52), 0.42),
                plate=m_simple("A_ClavierPlaque", (0.03, 0.03, 0.032), 0.6), leg=m_simple("A_ClavierLegende", (0.02, 0.019, 0.02), 0.8),
                stem=m_simple("A_ClavierTige", (0.75, 0.32, 0.06), 0.4), housing=m_simple("A_ClavierSocle", (0.05, 0.05, 0.055), 0.5))


def keyboard(name="Clavier", missing=(), legends=True, parent=None):
    """Clavier de bureau beige (AZERTY). Repere : x de 0 (Echap) a KB_L (pave numerique), y en profondeur
    (+y = rangee du haut), z vers le haut (dessus des touches)."""
    M = kb_mats()
    root = empty(name)
    if parent is not None:
        root.parent = parent
    bm = bmesh.new()
    bm_box(bm, (KB_L / 2, 0, 0.0075), (KB_L, KB_D, 0.015), 0)
    rimw = 0.009
    bm_box(bm, (KB_L / 2, -KB_D / 2 + rimw / 2, 0.018), (KB_L, rimw, 0.007), 0)
    bm_box(bm, (KB_L / 2, KB_D / 2 - rimw / 2, 0.019), (KB_L, rimw, 0.009), 0)
    bm_box(bm, (rimw / 2, 0, 0.018), (rimw, KB_D, 0.007), 0)
    bm_box(bm, (KB_L - rimw / 2, 0, 0.018), (rimw, KB_D, 0.007), 0)
    bm_box(bm, (KB_L / 2, 0, 0.0152), (KB_L - 2 * rimw, KB_D - 2 * rimw, 0.0012), 1)
    # trois voyants (verr. num, maj, defil) au-dessus du pave numerique
    for k in range(3):
        bm_box(bm, (KB_L - 0.075 + k * 0.022, KB_D / 2 - 0.0045, 0.0226), (0.004, 0.0025, 0.001), 2 if k == 0 else 3)
    case = mesh_obj(name + "Boitier", bm, [M["case"], M["plate"], emis("A_ClavierVoyant", (0.2, 1.0, 0.4), 6.0),
                                            m_simple("A_ClavierVoyantOff", (0.02, 0.05, 0.03), 0.3)], parent=root)
    bevel(case, 0.003, 3)
    bm = bmesh.new()
    bms = bmesh.new()
    legs = []
    for s in key_slots():
        if s["tag"] in missing or s["lab"] in missing:
            bm_box(bms, (s["x"], s["y"], 0.0172), (0.0138, 0.0138, 0.004), 0)
            bm_box(bms, (s["x"], s["y"], 0.0205), (0.0042, 0.0012, 0.0036), 1)
            bm_box(bms, (s["x"], s["y"], 0.0205), (0.0012, 0.0042, 0.0036), 1)
            continue
        keycap_box(bm, s["x"], s["y"], s["w"], s["h"], z0=0.0156)
        if s["lab"]:
            legs.append(s)
    caps = mesh_obj(name + "Touches", bm, [M["cap"]], parent=root)
    bevel(caps, 0.0011, 2, 30)
    if len(bms.verts):
        mesh_obj(name + "Tiges", bms, [M["housing"], M["stem"]], parent=root)
    else:
        bms.free()
    if legends:
        for s in legs:
            lab = s["lab"]
            size = 0.0064 if len(lab) == 1 else (0.0045 if len(lab) <= 3 else 0.0033)
            t = text_obj(lab, size, M["leg"], name="Legende", offset=0.00014 if len(lab) == 1 else 0.00006, parent=root,
                         align="LEFT" if len(lab) > 1 else "CENTER")
            t.location = (s["x"] - (0.0 if len(lab) == 1 else s["w"] * U_KEY / 2 - 0.0035), s["y"] + (0.0016 if len(lab) == 1 else 0.003),
                          0.0156 + 0.0088 + 0.0002)
    return root


def flying_key(lab, wu, pos, cam, size=1.0, seed=0, legend=True, font=None, tilt=(0.15, 0.55), roll=0.45):
    """Touche qui s'envole, legende lisible tournee vers la camera."""
    M = kb_mats()
    rr = random.Random(seed)
    root = empty("Touche_" + lab, pos)
    bm = bmesh.new()
    keycap_box(bm, 0, 0, wu, 1, z0=0.0)
    bm_box(bm, (0, 0, -0.002), (0.0055, 0.0055, 0.004), 1)
    kc = mesh_obj("Cabochon_" + lab, bm, [M["cap"], M["stem"]], parent=root)
    bevel(kc, 0.0011, 2, 30)
    if legend and lab:
        sz = 0.0105 if len(lab) == 1 else (0.0064 if len(lab) <= 3 else (0.0048 if len(lab) == 4 else 0.0042))
        # legendes en mono, epaisses et lisibles meme floues ; en Inter, Blender perd la barre du A et la queue du Q
        # des qu'on epaissit (contours superposes de la police variable)
        t = text_obj(lab, sz, M["leg"], font=font or MONO, name="Leg_" + lab, offset=sz * 0.03, parent=root)
        t.location = (0, 0, 0.0088 + 0.0002)
    toward = (cam.C - Vector(pos)).normalized()
    ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
    ztilt = Matrix.Rotation(rr.uniform(*tilt), 3, ax) @ toward
    xh = Matrix.Rotation(rr.uniform(-roll, roll), 3, toward) @ cam.X
    M_ = frame_matrix(pos, xh, ztilt)
    root.matrix_world = M_ @ Matrix.Scale(size, 4)
    return root


def m_glove(name="A_GantNitrile"):
    """Gant de manutention en nitrile orange a picots (couleur du joueur, famille de l'ambre). L'ancien bleu
    pervenche (#7C9BF0) virait au lilas sous AgX et se confondait avec le violet du quartier Energie."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    b.inputs["Base Color"].default_value = tuple(hexc(HEX["gant"])) + (1,)
    # orange fluo (haute visibilite) : une pointe d'emission le garde sature sous la lumiere froide, sinon il vire chair
    b.inputs["Emission Color"].default_value = tuple(hexc(HEX["gant"])) + (1,)
    b.inputs["Emission Strength"].default_value = 0.22
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Coat Roughness"].default_value = 0.25
    vo = g.node("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 160.0
    g.link(g.obj(), vo.inputs["Vector"])
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.22
    bp.inputs["Distance"].default_value = 0.0005
    g.link(vo.outputs["Distance"], bp.inputs["Height"])
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_cuff(name="A_PoignetTricot"):
    """Poignet tricote anthracite du gant de manutention : sans lui, le gant orange se lisait comme une main nue."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    b.inputs["Base Color"].default_value = (0.018, 0.02, 0.024, 1)
    b.inputs["Roughness"].default_value = 0.9
    wv = g.node("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 60.0
    g.link(g.obj(), wv.inputs["Vector"])
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.002
    g.link(wv.outputs["Fac"], bp.inputs["Height"])
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_tyvek(name="A_Combinaison"):
    """Combinaison de salle blanche (blanc froid, froisse)."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    b.inputs["Base Color"].default_value = (0.62, 0.66, 0.7, 1)
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Subsurface Weight"].default_value = 0.05
    nz = g.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 22.0
    nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Distortion"].default_value = 1.2
    g.link(g.obj(), nz.inputs["Vector"])
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.004
    g.link(nz.outputs["Fac"], bp.inputs["Height"])
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def basis_quat(xa, ya, za):
    return Matrix((Vector(xa).normalized(), Vector(ya).normalized(), Vector(za).normalized())).transposed().to_quaternion()


def glove_hand(kb_root, d_local, hand_x=0.036, flex=(8, 14, 12), mat=None, res=0.0018):
    """Main droite gantee (metaballs) qui tient le bout du clavier (cote pave numerique) : paume derriere la tranche,
    doigts replies sous le boitier, pouce pose sur le pave. Repere du clavier. Renvoie (objet, poignet_local)."""
    mb = bpy.data.metaballs.new("GantMB")
    mb.resolution = 0.004
    mb.render_resolution = res
    mb.threshold = 0.6
    ob = link(bpy.data.objects.new("Gant", mb))
    ob.parent = kb_root
    mb.materials.append(mat or m_glove())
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
    u = Vector((0.0, -1.0, 0.0))
    n = Vector((0.0, 0.0, 1.0))
    gax = n.cross(u)
    pc = Vector((L - hand_x, Dh + 0.004, -0.026))
    ell(pc, 0.05, (0.34, 0.92, 1.0), basis_quat(n, gax, u))
    ell(pc - u * 0.03 + gax * -0.012 - n * 0.002, 0.034, (0.7, 1.0, 0.85))
    fingers = [(-0.028, (0.042, 0.025, 0.021), 0.0105), (-0.005, (0.046, 0.028, 0.022), 0.011),
               (0.017, (0.043, 0.026, 0.021), 0.0105), (0.037, (0.034, 0.021, 0.019), 0.0095)]
    fl = [math.radians(v) for v in flex]
    for (off, lens, rad) in fingers:
        knuck = pc + u * (0.044 - 0.003 * abs(off) / 0.03) + gax * off + n * 0.006
        ell(knuck, rad * 1.2, (1.0, 1.0, 1.0))
        p0 = knuck
        phi = 0.0
        for s_ in range(3):
            phi += fl[s_]
            dd = u * math.cos(phi) + n * math.sin(phi)
            p1 = p0 + dd * lens[s_]
            cap(p0, p1, rad * (1.0 - 0.07 * s_))
            p0 = p1
    t0 = pc + gax * -0.026 + n * 0.012 + u * 0.004
    t1 = Vector((L - hand_x - 0.016, Dh + 0.006, 0.024))
    t2 = Vector((L - hand_x - 0.02, Dh - 0.03, 0.0385))
    t3 = Vector((L - hand_x - 0.024, Dh - 0.066, 0.0372))
    cap(t0, t1, 0.0145)
    cap(t1, t2, 0.0135)
    cap(t2, t3, 0.0125)
    ell(t3 + (t3 - t2).normalized() * 0.004, 0.0122, (1.0, 1.0, 0.85))
    wl = pc - u * 0.05
    cap(pc - u * 0.02, wl + d_local * 0.035, 0.031)
    return ob, wl


def tube(a, b, r1, r2, mat, name, verts=32):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.normalized().to_track_quat("Z", "Y").to_euler()
    return kit.cone(loc=(a + b) / 2, r1=r1, r2=r2, depth=d.length, rot=(q.x, q.y, q.z), material=mat, verts=verts, name=name)


def sleeve(wrist, exit_, s=1.0, glove=None):
    """Manchette du gant puis manche de combinaison blanche (bande reflechissante glacier) jusqu'au bord de l'image."""
    d = (Vector(exit_) - Vector(wrist)).normalized()
    m_sl = m_tyvek()
    m_ref = m_simple("A_BandeRefl", (0.7, 0.75, 0.8), 0.25, metal=0.6, emission=E["glacier"], strength=0.5)
    gl = glove or m_cuff()
    w0 = Vector(wrist) - d * 0.01 * s
    tube(w0, w0 + d * 0.09 * s, 0.033 * s, 0.045 * s, gl, "Manchette")
    tor = kit.torus(loc=w0 + d * 0.09 * s, r1=0.045 * s, r2=0.005 * s, material=gl, name="ManchetteBord")
    tor.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    tube(w0 + d * 0.07 * s, Vector(exit_) + d * 0.05, 0.05 * s, 0.056 * s, m_sl, "Manche")
    b0 = w0 + d * 0.15 * s
    tube(b0, b0 + d * 0.03 * s, 0.0515 * s, 0.052 * s, m_ref, "BandeRefl")
    # deux plis discrets de la manche
    for k in range(2):
        p = w0 + d * (0.25 + 0.12 * k) * s
        if (p - Vector(wrist)).length > (Vector(exit_) - Vector(wrist)).length - 0.05:
            break
        t = kit.torus(loc=p, r1=0.053 * s, r2=0.004 * s, material=m_sl, name="Pli")
        t.rotation_euler = (d + Vector((0.15 * (k - 0.5), 0.1, 0))).normalized().to_track_quat("Z", "Y").to_euler()


def cord(start, ctrl_pts, R=0.0065, pitch=0.0085, res=200, name="Cordon"):
    """Cordon spirale du clavier (fiche USB au bout)."""
    path = catmull([Vector(start)] + [Vector(p) for p in ctrl_pts], res)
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
        coil = min(1.0, acc / 0.04)
        ang = 2 * math.pi * acc / pitch
        pts_.append(p + (b1 * math.cos(ang) + b2 * math.sin(ang)) * R * coil)
    m_cord = m_beige("A_Cordon", (0.5, 0.42, 0.3), 0.45)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0022
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts_) - 1)
    for i, p in enumerate(pts_):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    cu.materials.append(m_cord)
    link(bpy.data.objects.new(name, cu))
    end, prev = path[-1], path[-6]
    dd = (end - prev).normalized()
    q = dd.to_track_quat("Z", "Y").to_euler()
    kit.cube(loc=end + dd * 0.012, size=(0.012, 0.007, 0.024), rot=(q.x, q.y, q.z), material=m_cord, bevel=0.0015, name="Fiche")
    kit.cube(loc=end + dd * 0.032, size=(0.0105, 0.0045, 0.014), rot=(q.x, q.y, q.z), material=m_chrome(), bevel=0.0008, name="FicheMetal")
    return path


def postit(parent, lines, loc_xy, rz, sz=0.10, bend=15.0, z=0.0, col=(0.62, 0.42, 0.02), emit=0.25, font=None, underline=1, ink_shadow=False):
    """Post-it jaune gondole, texte au feutre (Fredoka Bold). loc_xy : position du bord colle, dans le repere du parent."""
    m_pi = cached("A_PostIt")
    if m_pi is None:
        m_pi = newmat("A_PostIt")
        gg = G(m_pi)
        b_ = gg.principled()
        b_.inputs["Base Color"].default_value = tuple(col) + (1,)
        b_.inputs["Roughness"].default_value = 0.85
        b_.inputs["Specular IOR Level"].default_value = 0.0
        b_.inputs["Subsurface Weight"].default_value = 0.15
        b_.inputs["Emission Color"].default_value = (1.0, 0.78, 0.1, 1)
        b_.inputs["Emission Strength"].default_value = emit
    m_ink = m_simple("A_Feutre", (0.008, 0.012, 0.045), 0.55)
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
    bm_all = bmesh.new()
    bm_all.from_mesh(me)
    nl = len(lines)
    lh = 0.27 if nl <= 3 else 0.215
    wmax = 0.0
    for line in lines:
        t = text_obj(line, 1.0, m_ink, font=font or FREDOKA, name="PiMesure", align="LEFT", kerning=True)
        bpy.context.view_layer.update()
        wmax = max(wmax, t.dimensions.x)
        bpy.data.objects.remove(t)
    fs_ = min(sz * (0.2 if nl <= 3 else 0.165), 0.86 * sz / max(wmax, 1e-3))
    rr_ = random.Random(4)
    for li, line in enumerate(lines):
        t = text_obj(line, fs_, m_ink, font=font or FREDOKA, name="PiTxt", align="LEFT", kerning=True)
        bpy.context.view_layer.update()
        tm = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ang = math.radians(rr_.uniform(-3.5, 2.5))
        y0 = sz * 0.33 - li * sz * lh
        x0 = -sz * 0.43 + rr_.uniform(0.0, 0.004)
        tm.transform(Matrix.Translation((x0, y0, 0.0004)) @ Matrix.Rotation(ang, 4, "Z"))
        bm_all.from_mesh(tm)
        bpy.data.objects.remove(t)
    if underline is not None:
        li = underline
        x0, y1 = -sz * 0.43, sz * 0.33 - li * sz * lh - fs_ * 0.3
        v = [bm_all.verts.new((x0 + dx, y1 + dy, 0.0004)) for (dx, dy) in ((0, 0), (sz * 0.5, 0.002), (sz * 0.5, 0.002 + fs_ * 0.1), (0, fs_ * 0.1))]
        bm_all.faces.new(v)
    bm_all.to_mesh(me)
    bm_all.free()
    for i, p in enumerate(me.polygons):
        p.material_index = 0 if i < ngrid else 1
    me.transform(Matrix.Translation((0, -sz / 2, 0)))
    ob = link(bpy.data.objects.new("PostIt", me))
    ob.parent = parent
    px, py = loc_xy
    top = Vector((px, py, 0)) + Vector((-math.sin(rz), math.cos(rz), 0)) * sz / 2
    ob.location = (top.x, top.y, z)
    ob.rotation_euler = (0, 0, rz)
    md = ob.modifiers.new("Bend", "SIMPLE_DEFORM")
    md.deform_method = "BEND"
    md.deform_axis = "X"
    md.angle = math.radians(bend)
    if ink_shadow:
        return ob
    # critique : l'encre, posee a 0,4 mm du papier, projetait sur lui une ombre decalee par lumiere (biais des cartes
    # d'ombre) : chaque ligne avait un ou deux « fantomes » flous dessous. On cuit la courbure, puis l'encre devient un
    # objet a part qui ne projette pas d'ombre (en jeu : un decal ou une texture, sans ce probleme).
    bpy.context.view_layer.update()
    baked = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.remove(md)
    ob.data = baked
    ink_me = baked.copy()
    for me_, keep in ((baked, 0), (ink_me, 1)):
        bmx = bmesh.new()
        bmx.from_mesh(me_)
        bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f.material_index != keep], context="FACES")
        bmx.to_mesh(me_)
        bmx.free()
    ink = link(bpy.data.objects.new("PostItEncre", ink_me))
    ink.parent = parent
    ink.location = ob.location
    ink.rotation_euler = ob.rotation_euler
    ink.visible_shadow = False
    return ob


# ------------------------------------------------------------------ etincelles, eclats, butin


def in_cone(axis, half, r_):
    ct = r_.uniform(math.cos(half), 1.0)
    st = math.sqrt(max(0.0, 1 - ct * ct))
    ph = r_.uniform(0, 2 * math.pi)
    a1 = axis.orthogonal().normalized()
    a2 = axis.cross(a1).normalized()
    return (axis * ct + (a1 * math.cos(ph) + a2 * math.sin(ph)) * st).normalized()


def sparks(P, axis, normal, n=120, cone=50.0, reach=0.7, seed=77, frac=0.7, hot=70.0, warm=36.0, ntrails=10,
           thick=1.0, length=1.0, grav=0.22, name="Etincelles"):
    """Gerbe d'etincelles ambrees : batonnets emissifs orientes selon la vitesse (coeur jaune-blanc, braise ambre),
    plus des trainees courbes. En Unity : un systeme de particules en Stretched Billboard."""
    P, axis, normal = Vector(P), Vector(axis).normalized(), Vector(normal).normalized()
    m_hot = emis("A_EtincelleCoeur", (1.0, 0.78, 0.45), hot)
    m_warm = emis("A_Etincelle", E["ambre"], warm)
    p_hot = kit.cylinder(r=1.0, depth=1.0, material=m_hot, verts=6, smooth=False, name=name + "ProtoC")
    p_warm = kit.cylinder(r=1.0, depth=1.0, material=m_warm, verts=6, smooth=False, name=name + "ProtoB")
    rr = random.Random(seed)
    sets = {"hot": ([], [], []), "warm": ([], [], [])}
    half = math.radians(cone) / 2
    side = normal.orthogonal().normalized()
    up = normal.cross(side).normalized()
    for i in range(n):
        if rr.random() < frac:
            d = in_cone(axis, half, rr)
            dist = 0.05 + reach * rr.random() ** 1.25
        else:
            d = (normal * rr.uniform(0.2, 0.8) + side * rr.uniform(-1, 1) + up * rr.uniform(-0.6, 0.9)).normalized()
            dist = 0.03 + 0.55 * reach * rr.random() ** 1.6
        pos = P + d * dist + Vector((0, 0, -grav * dist * dist))
        vel = (d + Vector((0, 0, -0.45 * dist))).normalized()
        ln = (0.025 + 0.12 * rr.random()) * (1.15 - min(1.0, dist / max(reach, 1e-3))) * length
        r = (0.0009 + 0.0011 * rr.random()) * thick
        key = "hot" if dist < 0.14 * reach / 0.7 or rr.random() < 0.08 else "warm"
        q = vel.to_track_quat("Z", "Y").to_euler()
        sets[key][0].append(tuple(pos))
        sets[key][1].append((q.x, q.y, q.z))
        sets[key][2].append((r, r, max(0.008, ln)))
    kit.scatter(p_hot, *sets["hot"], name=name + "C")
    kit.scatter(p_warm, *sets["warm"], name=name + "B")
    trails = []
    for i in range(ntrails):
        d = in_cone(axis, half * 1.1, rr)
        v0 = rr.uniform(2.2, 4.5) * reach / 0.7
        t0 = rr.uniform(0.02, 0.12)
        t1 = t0 + rr.uniform(0.04, 0.1)
        pts_ = []
        for k in range(10):
            t = t0 + (t1 - t0) * k / 9.0
            pp = P + d * v0 * t + Vector((0, 0, -4.0 * t * t))
            pts_.append((pp.x, pp.y, pp.z, 0.3 + 0.7 * k / 9.0))
        trails.append(pts_)
    if trails:
        multi_curve(name + "Trainees", trails, 0.0013 * thick, m_warm)


def chip_proto(name="PuceProto", s=1.0, lid=False):
    """Puce QFP : boitier noir sur semelle doree, broches dorees sur les quatre cotes. lid=True : capot dore (ceramique
    a couvercle d'or), la « puce doree » du butin, qui doit scintiller et non se lire en carre gris."""
    mg = m_gold()
    # capot : or plus profond et satine (un miroir parfait renvoie la lumiere froide et blanchit sous AgX)
    mc = m_simple("A_CapotOr", (0.62, 0.3, 0.035), 0.36, metal=1.0, emission=(1.0, 0.45, 0.06), strength=0.06) if lid else m_chip()
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.0003 * s), (0.011 * s, 0.011 * s, 0.0006 * s), 0)
    bm_box(bm, (0, 0, 0.0013 * s), (0.0095 * s, 0.0095 * s, 0.0018 * s), 1)
    for k in range(5):
        o = -0.0036 + k * 0.0018
        for (dx, dy, w, h) in ((o, 0.0065, 0.0008, 0.0024), (o, -0.0065, 0.0008, 0.0024), (0.0065, o, 0.0024, 0.0008), (-0.0065, o, 0.0024, 0.0008)):
            bm_box(bm, (dx * s, dy * s, 0.0004 * s), (w * s, h * s, 0.0004 * s), 0)
    return mesh_obj(name, bm, [mg, mc])


def flake_proto(name="PailletteProto"):
    return kit.cube(size=(0.006, 0.004, 0.0005), material=m_gold(), name=name)


def pin_proto(name="BrocheProto"):
    return kit.cylinder(r=0.0006, depth=0.012, material=m_gold(), verts=6, smooth=False, name=name)


def shard_proto(name="EclatProto", s=1.0, seed=0, mat=None):
    rr = random.Random(seed)
    bm = bmesh.new()
    n = rr.choice((3, 3, 4))
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n + rr.uniform(-0.4, 0.4)
        r = rr.uniform(0.5, 1.0) * 0.008 * s
        pts.append((r * math.cos(a) * rr.uniform(0.6, 1.6), r * math.sin(a), 0))
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    o = mesh_obj(name, bm, [mat or m_glass("A_VerreEclat", alpha=0.35, glow=0.06)])
    o.modifiers.new("Solid", "SOLIDIFY").thickness = 0.002 * s
    kit.apply_mods(o)
    return o


def ram_stick(name="Barrette", parent=None, heat=False):
    """Barrette de memoire : circuit vert, puces noires, peigne dore (repere local, a plat)."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    bm_ = bmesh.new()
    bm_box(bm_, (0, 0, 0), (0.133, 0.031, 0.0012), 0)
    for k in range(8):
        bm_box(bm_, (-0.056 + k * 0.016, 0.003, 0.0013), (0.011, 0.013, 0.0014), 1)
    for k in range(30):
        bm_box(bm_, (-0.0595 + k * 0.0041 + (0.004 if k >= 15 else 0.0), -0.0135, 0.0), (0.0028, 0.004, 0.0014), 2)
    bm_box(bm_, (0.0, 0.012, 0.0012), (0.02, 0.004, 0.0008), 3)
    o = mesh_obj(name + "Pcb", bm_, [m_pcb(), m_chip(), m_gold(), m_simple("A_Serigraphie", (0.6, 0.62, 0.6), 0.5)], parent=root)
    bevel(o, 0.0003, 1, 35)
    return root


def gpu(name="CarteGraphique", parent=None, glow=5.0, col=None):
    """Carte graphique : circuit vert, carenage sombre, deux ventilateurs cercles de vert, connecteur dore, equerre."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    m_sh = m_paint("A_GpuCarenage", col=(0.035, 0.037, 0.042), rough=0.38, metal=0.35, coat=0.3)
    m_fan = m_simple("A_GpuPuits", (0.006, 0.006, 0.007), 0.6)
    m_bl = m_simple("A_GpuPale", (0.05, 0.052, 0.058), 0.42)
    m_gl = emis("A_GpuLueur%03d_%d" % (int(round(glow * 10)), int((col or E["vision"])[0] * 100)), col or E["vision"], glow)
    m_br = m_simple("A_GpuEquerre", (0.6, 0.62, 0.65), 0.25, metal=1.0)
    bm_ = bmesh.new()
    bm_box(bm_, (0, 0, 0), (0.24, 0.112, 0.0016), 0)
    bm_box(bm_, (0.006, 0.004, 0.0158), (0.226, 0.102, 0.028), 1)
    bm_box(bm_, (0.006, 0.0558, 0.0158), (0.2, 0.0035, 0.006), 2)
    bm_box(bm_, (0.006, -0.0478, 0.0158), (0.2, 0.0035, 0.006), 2)
    bm_box(bm_, (-0.02, -0.0595, 0.0), (0.085, 0.008, 0.0018), 3)
    bm_box(bm_, (-0.1215, 0.0, 0.009), (0.0016, 0.122, 0.02), 4)
    for k in range(10):
        bm_box(bm_, (0.04 + k * 0.007, -0.03, -0.0035), (0.004, 0.004, 0.005), 5)
    o = mesh_obj(name + "Corps", bm_, [m_pcb(), m_sh, m_gl, m_gold(), m_br, m_chip()], parent=root)
    bevel(o, 0.0012, 2, 35)
    for fx in (-0.054, 0.062):
        w = kit.cylinder(loc=(fx, 0.004, 0.0302), r=0.044, depth=0.0016, material=m_fan, verts=40, name="Puits")
        w.parent = root
        rg = kit.torus(loc=(fx, 0.004, 0.0302), r1=0.0445, r2=0.0018, material=m_gl, name="Anneau")
        rg.parent = root
        hb = kit.cylinder(loc=(fx, 0.004, 0.0315), r=0.014, depth=0.003, material=m_sh, verts=24, name="Moyeu")
        hb.parent = root
        bmf = bmesh.new()
        for b in range(9):
            a = 2 * math.pi * b / 9 + 0.3
            vs = bm_box(bmf, (0.027, 0, 0), (0.03, 0.011, 0.0012), 0)
            R = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(0.35, 3, "X")
            for v in vs:
                v.co = R @ v.co
        fb = mesh_obj("Pales", bmf, [m_bl], parent=root)
        fb.location = (fx, 0.004, 0.0315)
    return root


def copper_coil(name, center, seed=0, n_wires=3, radius=0.03, length=0.25, parent=None):
    """Fils de cuivre denudes, boucles et tortilles (courbes)."""
    rr = random.Random(seed)
    splines = []
    for w in range(n_wires):
        pts = []
        a0 = rr.uniform(0, 6.28)
        turns = rr.uniform(1.2, 2.6)
        for k in range(60):
            t = k / 59.0
            a = a0 + turns * 2 * math.pi * t
            r = radius * (0.6 + 0.6 * math.sin(t * 3.1 + w))
            pts.append((center[0] + (t - 0.5) * length + r * math.cos(a) * 0.4, center[1] + r * math.sin(a), center[2] + 0.004 + 0.012 * abs(math.sin(a * 0.5)), 1.0))
        splines.append(pts)
    return multi_curve(name, splines, 0.0011, m_copper(), parent=parent, res=2)


# ------------------------------------------------------------------ vitre etoilee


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


def glass_fracture(DC, N, UD, VD, hw, hh, P, seed=5, nsec=11, rings=(0.035, 0.075, 0.13, 0.2, 0.3, 0.44, 0.7, 1.2, 2.4),
                   outer_ring=3, fly_inner=0.92, fly_mid=0.18, fly_dist=(0.04, 0.32), crack_r=0.6, crack_e=0.6, name="Vitre"):
    """Vitre etoilee autour de l'impact P : secteurs concentriques (morceaux du centre qui s'envolent, couronne fissuree,
    vitre intacte au-dela). DC centre de la vitre, N normale vers la camera, UD/VD axes du plan, hw/hh demi-dimensions."""
    DC, N, UD, VD, P = Vector(DC), Vector(N), Vector(UD), Vector(VD), Vector(P)
    m_g = m_glass()
    m_crack = newmat(name + "Fissure")
    g = G(m_crack)
    o_ = g.out()
    vm = g.vm("DISTANCE", g.pos(), tuple(P), out="Value")
    f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("DIVIDE", vm, crack_r), clamp=True), 2.0)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], (0.75, 0.92, 1.0))
    g.put(e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", f, crack_e), 0.04))
    g.link(e.outputs[0], o_.inputs["Surface"])
    m_edge = m_simple("A_ArreteEclat", (0.6, 0.75, 0.85), 0.15, emission=(0.7, 0.9, 1.0), strength=0.3)
    rr = random.Random(seed)
    pu = (P - DC).dot(UD)
    pv = (P - DC).dot(VD)
    angs = sorted([2 * math.pi * i / nsec + rr.uniform(-0.3, 0.3) * 2 * math.pi / nsec for i in range(nsec)])
    RJ = [[r * (rr.uniform(0.82, 1.18) if i > 0 else 1.0) for i, r in enumerate(rings)] for _ in range(nsec)]
    bm = bmesh.new()
    flying = []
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
            outer = i >= outer_ring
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
                fly = rr.random() < fly_inner
            elif i <= 4:
                fly = rr.random() < fly_mid
            if fly:
                radial = UD * (cu - pu) + VD * (cv - pv)
                radial = radial.normalized() if radial.length > 0 else VD
                dist = rr.uniform(*fly_dist) * (1.2 if i <= 2 else 0.7)
                off = N * dist * rr.uniform(0.6, 1.4) + radial * dist * rr.uniform(0.3, 0.9) + Vector((0, 0, -0.35 * dist * dist))
                ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
                rot = Matrix.Rotation(rr.uniform(0.3, 1.4), 3, ax)
                flying.append(1)
            elif not outer and i <= 6:
                ax = (UD * rr.uniform(-1, 1) + VD * rr.uniform(-1, 1)).normalized()
                rot = Matrix.Rotation(rr.uniform(0.02, 0.09), 3, ax)
                off = N * rr.uniform(0.0, 0.012)
            th = 0.0035
            c3 = DC + UD * cu + VD * cv + off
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
                    f_ = bm.faces.new([fv[k - 1], fv[k], bvv[k], bvv[k - 1]])
                    f_.material_index = 2 if fly else 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = mesh_obj(name, bm, [m_g, m_crack, m_edge])
    # etoile de fissures effilees
    m_ray = newmat(name + "Rayons")
    g = G(m_ray)
    o_ = g.out()
    vm = g.vm("DISTANCE", g.pos(), tuple(P), out="Value")
    f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("DIVIDE", vm, 0.38), clamp=True), 1.3)
    e = g.node("ShaderNodeEmission")
    g.put(e.inputs["Color"], (0.8, 0.94, 1.0))
    g.put(e.inputs["Strength"], g.m("ADD", g.m("MULTIPLY", f, 3.0), 0.1))
    g.link(e.outputs[0], o_.inputs["Surface"])
    m_ray.use_backface_culling = False
    bm_ = bmesh.new()
    rr_ = random.Random(seed + 6)
    base = rr_.uniform(0, 2 * math.pi)
    for i in range(12):
        a = base + 2 * math.pi * i / 12 + rr_.uniform(-0.18, 0.18)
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
        lv, rv = [], []
        for s, (x_, y_, w_) in enumerate(pts_):
            if s < segs:
                dx, dy = pts_[s + 1][0] - x_, pts_[s + 1][1] - y_
            else:
                dx, dy = x_ - pts_[s - 1][0], y_ - pts_[s - 1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            for sd, lst in ((1, lv), (-1, rv)):
                q = P + N * 0.0035 + UD * (x_ + sd * nx * w_ / 2) + VD * (y_ + sd * ny * w_ / 2)
                lst.append(bm_.verts.new(q))
        for s in range(segs):
            bm_.faces.new([lv[s], lv[s + 1], rv[s + 1], rv[s]])
    mesh_obj(name + "Etoile", bm_, [m_ray])
    print("FRACTURE flying", len(flying))
    return ob


# ------------------------------------------------------------------ calque 2D (interface, legendes)


class Overlay:
    """Calque 2D net, en pixels 1920x1080 (origine en haut a gauche, y vers le bas). Rendu orthographique sur fond
    transparent en vue Standard (couleurs exactes), puis fusion par ffmpeg ; les elements glow=True recoivent un halo."""

    def __init__(self, name="Calque", W=1920, H=1080):
        main = bpy.context.scene
        self.main = main
        self.W, self.H = W, H
        self.sc = sc = bpy.data.scenes.new(name)
        sc.render.engine = "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.resolution_percentage = main.render.resolution_percentage
        sc.render.film_transparent = True
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.eevee.taa_render_samples = 16
        try:
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = "None"
        except Exception:
            pass
        wd = bpy.data.worlds.new(name + "Monde")
        sc.world = wd
        try:
            bg = wd.node_tree.nodes.get("Background")
            if bg is not None:
                bg.inputs["Color"].default_value = (0, 0, 0, 1)
        except Exception:
            pass
        cd = bpy.data.cameras.new(name + "Cam")
        cd.type = "ORTHO"
        cd.ortho_scale = W
        cam = bpy.data.objects.new(name + "Cam", cd)
        sc.collection.objects.link(cam)
        cam.location = (W / 2, -H / 2, 100)
        sc.camera = cam
        self.z = 0.0
        self.glow = []
        self.objs = []
        self._mats = {}

    def mat(self, color, alpha=1.0):
        key = (tuple(round(c, 4) for c in color), round(alpha, 3))
        if key in self._mats:
            return self._mats[key]
        m = newmat("UI_%d" % len(self._mats))
        g = G(m)
        out = g.out()
        e = g.node("ShaderNodeEmission")
        g.put(e.inputs["Color"], color)
        e.inputs["Strength"].default_value = 1.0
        if alpha < 1.0:
            tr = g.node("ShaderNodeBsdfTransparent")
            mx = g.node("ShaderNodeMixShader")
            mx.inputs[0].default_value = alpha
            g.link(tr.outputs[0], mx.inputs[1])
            g.link(e.outputs[0], mx.inputs[2])
            g.link(mx.outputs[0], out.inputs["Surface"])
            m.surface_render_method = "BLENDED"
        else:
            g.link(e.outputs[0], out.inputs["Surface"])
        self._mats[key] = m
        return m

    def _add(self, o, glow):
        self.sc.collection.objects.link(o)
        self.z += 0.01
        o.location.z = self.z
        self.objs.append(o)
        if glow:
            self.glow.append(o)
        return o

    def _poly_obj(self, name, loops, color, alpha, glow, holes=None):
        bm = bmesh.new()
        vs = [bm.verts.new((x, -y, 0)) for (x, y) in loops]
        if holes is None:
            bm.faces.new(vs)
        else:
            hv = [bm.verts.new((x, -y, 0)) for (x, y) in holes]
            n = len(vs)
            for i in range(n):
                bm.faces.new([vs[i], vs[(i + 1) % n], hv[(i + 1) % n], hv[i]])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(self.mat(color, alpha))
        o = bpy.data.objects.new(name, me)
        return self._add(o, glow)

    @staticmethod
    def _rr_pts(x, y, w, h, r, seg=6):
        if r <= 0:
            return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        pts = []
        for (cx, cy, a0) in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(seg + 1):
                a = math.radians(a0 + 90 * k / seg)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts

    def rect(self, x, y, w, h, color, alpha=1.0, r=0.0, glow=False):
        return self._poly_obj("Rect", self._rr_pts(x, y, w, h, r), color, alpha, glow)

    def frame(self, x, y, w, h, t, color, alpha=1.0, r=0.0, glow=False):
        outer = self._rr_pts(x, y, w, h, r)
        inner = self._rr_pts(x + t, y + t, w - 2 * t, h - 2 * t, max(0.0, r - t))
        return self._poly_obj("Cadre", outer, color, alpha, glow, holes=inner)

    def line(self, x1, y1, x2, y2, t, color, alpha=1.0, glow=False):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * t / 2, dx / L * t / 2
        return self._poly_obj("Ligne", [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color, alpha, glow)

    def poly(self, pts, color, alpha=1.0, glow=False):
        return self._poly_obj("Poly", pts, color, alpha, glow)

    def circle(self, cx, cy, r, color, alpha=1.0, seg=48, glow=False):
        return self._poly_obj("Disque", [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)],
                              color, alpha, glow)

    def ring(self, cx, cy, r, t, color, alpha=1.0, a0=0.0, a1=360.0, seg=64, glow=False):
        if abs(a1 - a0) >= 359.9:
            outer = [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
            inner = [(cx + (r - t) * math.cos(2 * math.pi * k / seg), cy + (r - t) * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
            return self._poly_obj("Anneau", outer, color, alpha, glow, holes=inner)
        n = max(2, int(seg * abs(a1 - a0) / 360.0))
        pts = []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        for k in range(n, -1, -1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pts.append((cx + (r - t) * math.cos(a), cy + (r - t) * math.sin(a)))
        return self._poly_obj("Arc", pts, color, alpha, glow)

    def text(self, x, y, size, body, color, font=None, align="LEFT", weight=0.0, alpha=1.0, spacing=1.0, glow=False, hi=None):
        """y : ligne de base. size : corps en pixels (capitales ~0,72 x size en Inter).
        hi : liste de (debut, fin, couleur) pour colorer une partie du texte."""
        cu = bpy.data.curves.new("T", "FONT")
        cu.body = body
        cu.font = bpy.data.fonts.load(font or INTER, check_existing=True)
        cu.size = size
        cu.align_x = align
        cu.align_y = "BOTTOM_BASELINE"
        cu.space_character = spacing
        cu.offset = weight * size
        cu.materials.append(self.mat(color, alpha))
        for k, (i0, i1, col) in enumerate(hi or []):
            cu.materials.append(self.mat(col, alpha))
            for i in range(i0, min(i1, len(body))):
                cu.body_format[i].material_index = k + 1
        o = bpy.data.objects.new("T", cu)
        o.location = (x, -y, 0)
        return self._add(o, glow)

    def render(self, src, dst, glow_sigma=7.0, glow_opacity=0.75, keep=False):
        base = os.path.splitext(dst)[0]
        ui = base + "_ui.png"
        gl = base + "_uiglow.png"
        sc = self.sc
        sc.render.filepath = ui
        bpy.ops.render.render(write_still=True, scene=sc.name)
        if self.glow:
            hidden = []
            for o in self.objs:
                if o not in self.glow:
                    o.hide_render = True
                    hidden.append(o)
            sc.render.film_transparent = False
            sc.render.filepath = gl
            bpy.ops.render.render(write_still=True, scene=sc.name)
            for o in hidden:
                o.hide_render = False
            sc.render.film_transparent = True
            fc = ("[0:v]format=gbrp[bg];[1:v]format=gbrp,gblur=sigma=%.2f[g];[bg][g]blend=all_mode=screen:all_opacity=%.2f,format=rgba[b];"
                  "[b][2:v]overlay=0:0" % (glow_sigma * sc.render.resolution_percentage / 100.0, glow_opacity))
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-i", gl, "-i", ui, "-filter_complex", fc,
                            "-frames:v", "1", dst], check=True)
        else:
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-i", ui, "-filter_complex", "[0:v][1:v]overlay=0:0",
                            "-frames:v", "1", dst], check=True)
        if not keep:
            for p in (ui, gl):
                if os.path.exists(p):
                    os.remove(p)
        print("OVERLAY", dst)


def rgb(h):
    """'#RRGGBB' -> couleur lineaire (pour le calque 2D en vue Standard, la couleur affichee est exactement h)."""
    return hexc(h)


def finish(src, dst, grain=0.0):
    """Copie finale, grain de pellicule optionnel (ffmpeg)."""
    if grain > 0:
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-vf", "noise=alls=%d:allf=t" % int(grain), "-frames:v", "1", dst], check=True)
    else:
        shutil.copyfile(src, dst)


# ------------------------------------------------------------------ gerbes de debris, popups


def burst_points(P, axis, normal, n, seed, cone=60.0, frac=0.65, dmin=0.04, dmax=1.0, spread=1.0, scale=(0.7, 1.4),
                 grav=0.25, avoid=None, flat=False):
    """Points d'une gerbe de debris partant de P (65 % dans le cone, le reste en eventail devant la surface)."""
    P, axis, normal = Vector(P), Vector(axis).normalized(), Vector(normal).normalized()
    side = normal.orthogonal().normalized()
    up = normal.cross(side).normalized()
    r_ = random.Random(seed)
    half = math.radians(cone) / 2
    pts_, rot_, scl_ = [], [], []
    for i in range(n * 3):
        if len(pts_) >= n:
            break
        if r_.random() < frac:
            d = in_cone(axis, half, r_)
        else:
            d = (normal * r_.uniform(0.1, 1.0) + (side * r_.uniform(-1, 1) + up * r_.uniform(-0.7, 1.0)) * spread).normalized()
        dist = dmin + (dmax - dmin) * r_.random() ** 1.4
        p = P + d * dist + Vector((0, 0, -grav * dist * dist))
        if avoid is not None and avoid(p):
            continue
        pts_.append(tuple(p))
        if flat:
            rot_.append((r_.uniform(-0.2, 0.2), r_.uniform(-0.2, 0.2), r_.uniform(0, 6.3)))
        else:
            rot_.append((r_.uniform(0, 6.3), r_.uniform(0, 6.3), r_.uniform(0, 6.3)))
        s = r_.uniform(*scale)
        scl_.append((s, s, s))
    return pts_, rot_, scl_


def floor_points(n, seed, center, ext, z=0.004, scale=(0.7, 1.3), power=0.6):
    r_ = random.Random(seed)
    pts_, rot_, scl_ = [], [], []
    for i in range(n):
        x = center[0] + r_.uniform(-ext[0], ext[0]) * (r_.random() ** power)
        y = center[1] + r_.uniform(-ext[1], ext[1]) * (r_.random() ** power)
        pts_.append((x, y, z))
        rot_.append((r_.uniform(-0.2, 0.2), r_.uniform(-0.2, 0.2), r_.uniform(0, 6.3)))
        s = r_.uniform(*scale)
        scl_.append((s, s, s))
    return pts_, rot_, scl_


def popup(cam, sx, sy, depth, text="−2 QI", px=60.0, rot=8.0, color=None, strength=6.0, name="Popup", echo=0.0, P=None,
          font=None, bold=0.045):
    """Chiffre qui jaillit (« −2 QI ») : texte emissif ambre a liseré sombre, tourne vers la camera.
    px : hauteur des capitales en pixels (1080p). Police machine (DejaVu Sans Mono) : le Q d'Inter perd sa queue
    dans Blender (contours superposes de la police variable), et tout ce qui est chiffre ou QI parle en machine."""
    pos = cam.at(sx, sy, depth)
    capm = px * cam.px_size(depth)
    size = capm / 0.729
    fnt = font or MONO
    m_amb = emis(name + "Ambre", color or (1.0, 0.46, 0.06), strength)
    m_line = m_simple(name + "Lisere", (0.012, 0.006, 0.002), 0.6)
    M = cam.facing(pos, rot)
    for k, (mat_, off, dz) in enumerate(((m_amb, bold, 0.0), (m_line, bold + 0.11, -0.002))):
        t = text_obj(text, size, mat_, font=fnt, offset=size * off, name=name + "%d" % k)
        t.matrix_world = M @ Matrix.Translation((0, 0, dz))
    if echo > 0 and P is not None:
        me_ = emis(name + "Echo", (1.0, 0.42, 0.05), 0.0, blended=True)
        t = text_obj(text, size * 0.92, me_, font=fnt, offset=size * bold, name=name + "Echo")
        t.matrix_world = Matrix.Translation((Vector(P) - pos) * echo) @ M @ Matrix.Translation((0, 0, -0.01))
    return pos


def hero_racks(xf, side, ys, z=0.0, seed0=1, hit=None, labels=True, dead=(), noglass=()):
    """Baies proches detaillees le long d'une rangee. hit : y de la baie frappee (sans vitre : la vitre etoilee la remplace).
    dead : y des baies deja eteintes ; noglass : y des baies dont la vitre est deja tombee."""
    out = {}
    for i, y in enumerate(ys):
        is_hit = hit is not None and abs(y - hit) < 1e-6
        is_dead = any(abs(y - d) < 1e-6 for d in dead)
        ng = any(abs(y - d) < 1e-6 for d in noglass)
        root, info = rack_hero("BaieProche%d_%d" % (i, int(xf * 10)), seed=seed0 + i, glass=not (is_hit or ng),
                               label=("B-%02d·%03d" % (12, 40 + i)) if labels else None, dead=is_dead)
        root.location = (xf, y, z)
        root.rotation_euler = (0, 0, -side * math.pi / 2)
        out[y] = (root, info)
    return out


# ------------------------------------------------------------------ outils de modelisation (revolution, plaque)


def lathe(name, prof, n=48, mats=None, parent=None, smooth=True, seg_mat=None, arc=None):
    """Solide de revolution autour de Z. prof : [(r, z), ...] du centre du bas vers le centre du haut, normales vers
    l'exterieur. seg_mat : index de materiau par segment du profil. arc : (a0, a1) en degres pour une bande ouverte."""
    bm = bmesh.new()
    closed = arc is None
    if closed:
        angs = [2 * math.pi * k / n for k in range(n)]
    else:
        a0, a1 = math.radians(arc[0]), math.radians(arc[1])
        angs = [a0 + (a1 - a0) * k / (n - 1) for k in range(n)]
    rings = []
    for (r, z) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in angs])
    m = len(angs)
    kmax = m if closed else m - 1
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        if len(a) == 1 and len(b) == 1:
            continue
        mi = seg_mat[i] if seg_mat else 0
        for k in range(kmax):
            k1 = (k + 1) % m
            if len(a) == 1:
                vs = (a[0], b[k1], b[k])
            elif len(b) == 1:
                vs = (a[k], a[k1], b[0])
            else:
                vs = (a[k], a[k1], b[k1], b[k])
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            f.material_index = mi
            f.smooth = smooth
    return mesh_obj(name, bm, mats or [], parent=parent)


def slab(name, pts, thick, mats, parent=None, mat=0):
    """Plaque : polygone (x, z) extrude en epaisseur le long de Y ; thick : nombre ou fonction (x, z) -> epaisseur."""
    bm = bmesh.new()
    fr, bk = [], []
    for (x, z) in pts:
        t = (thick(x, z) if callable(thick) else thick) / 2.0
        fr.append(bm.verts.new((x, -t, z)))
        bk.append(bm.verts.new((x, t, z)))
    n = len(pts)
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    for k in range(n):
        bm.faces.new((fr[k], bk[k], bk[(k + 1) % n], fr[(k + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.material_index = mat
    return mesh_obj(name, bm, mats, parent=parent)


def kid(o, parent):
    o.parent = parent
    return o


def text_mesh(body, size, mat, font=None, align="CENTER", offset=0.0, spacing=1.0, name="TxtM"):
    """Texte converti en maillage (pour le courber ou le poser sur une plaque)."""
    t = text_obj(body, size, mat, font=font, align=align, offset=offset, spacing=spacing, name=name)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.materials.clear()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ materiaux des accessoires


def m_red(name="A_RougeIncendie"):
    return m_paint(name, col=(0.5, 0.008, 0.008), rough=0.3, metal=0.0, coat=0.7, coat_r=0.05, wear=0.3, wear_scale=26.0)


def m_wood(name="A_BoisVernis"):
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    wv = g.node("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
    wv.inputs["Scale"].default_value = 9.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    mp = g.node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 0.08)
    g.link(g.obj(), mp.inputs["Vector"])
    g.link(mp.outputs[0], wv.inputs["Vector"])
    g.put(b.inputs["Base Color"], g.mixc(wv.outputs["Fac"], (0.30, 0.11, 0.035), (0.16, 0.05, 0.015)))
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    return m


def m_fiber(name="A_FibreJaune"):
    return m_simple(name, (0.78, 0.42, 0.012), 0.34, coat=0.5, coat_r=0.1)


def m_rubber(name="A_Caoutchouc", col=(0.012, 0.012, 0.013)):
    return m_simple(name, col, 0.78, spec=0.3)


def m_steel(name="A_AcierForge"):
    return m_paint(name, col=(0.045, 0.048, 0.054), rough=0.42, metal=0.9, coat=0.0, wear=0.6, wear_scale=30.0)


def m_polished(name="A_AcierPoli"):
    return m_simple(name, (0.78, 0.79, 0.81), 0.1, metal=1.0)


def m_shell(name="A_CoqueRobot"):
    return m_simple(name, (0.58, 0.6, 0.62), 0.28, coat=0.6, coat_r=0.06)


# ------------------------------------------------------------------ les six paliers d'outils (base en z = 0, axe Z)


def extinguisher(name="Extincteur", parent=None):
    """Extincteur CO2 : bouteille rouge, robinet chrome, levier noir, flexible et diffuseur en corne, etiquette."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    red, blk, chrome = m_red(), m_rubber(), m_chrome()
    prof = [(0, 0.0), (0.066, 0.0), (0.075, 0.006), (0.079, 0.02), (0.08, 0.04), (0.08, 0.47), (0.078, 0.5),
            (0.07, 0.535), (0.055, 0.56), (0.035, 0.575), (0.022, 0.58), (0.0, 0.58)]
    lathe(name + "Corps", prof, 48, [red], root)
    lathe(name + "Pied", [(0, 0.0), (0.082, 0.0), (0.085, 0.005), (0.085, 0.028), (0.081, 0.033), (0, 0.033)], 48, [blk], root)
    lab_m = m_simple("A_EtiquetteBlanche", (0.72, 0.72, 0.7), 0.5)
    lathe(name + "Etiquette", [(0.0806, 0.2), (0.0806, 0.41)], 24, [lab_m], root, arc=(228, 312))
    ink = m_simple("A_EncreNoire", (0.01, 0.01, 0.012), 0.5)
    t = text_obj("CO2", 0.05, ink, font=MONO, offset=0.0012, name=name + "TxtCO2", parent=root)
    t.location = (0, -0.0815, 0.34)
    t.rotation_euler = (math.radians(90), 0, 0)
    t = text_obj("5 kg", 0.022, ink, font=MONO, name=name + "TxtKg", parent=root)
    t.location = (0, -0.0815, 0.29)
    t.rotation_euler = (math.radians(90), 0, 0)
    kid(kit.cube(loc=(0, -0.0812, 0.245), size=(0.09, 0.002, 0.012), material=m_red("A_RougeEtiquette")), root)
    kid(kit.cylinder(loc=(0, 0, 0.592), r=0.019, depth=0.03, material=chrome, verts=24), root)
    kid(kit.cube(loc=(0.005, 0, 0.622), size=(0.06, 0.04, 0.036), material=chrome, bevel=0.005), root)
    kid(kit.cube(loc=(0.06, 0, 0.628), size=(0.12, 0.024, 0.012), rot=(0, math.radians(-6), 0), material=blk, bevel=0.003), root)
    kid(kit.cube(loc=(0.058, 0, 0.66), size=(0.12, 0.024, 0.01), rot=(0, math.radians(-16), 0), material=blk, bevel=0.003), root)
    kid(kit.torus(loc=(0.012, -0.03, 0.645), r1=0.011, r2=0.0018, rot=(math.radians(90), 0, 0), material=m_fiber()), root)
    hose = [(-0.025, 0, 0.62), (-0.06, 0, 0.63), (-0.1, 0, 0.6), (-0.12, -0.005, 0.52), (-0.118, -0.01, 0.46)]
    kid(poly_curve(name + "Flexible", [Vector(p) for p in catmull([Vector(p) for p in hose], 8)], 0.0075, blk), root)
    horn = tube((-0.118, -0.01, 0.46), (-0.122, -0.02, 0.2), 0.016, 0.05, blk, name + "Corne", verts=32)
    kid(horn, root)
    kid(kit.torus(loc=(-0.12, -0.012, 0.42), r1=0.024, r2=0.003, material=chrome), root)
    return root


def fire_axe(name="Hache", parent=None, L=0.86):
    """Hache d'incendie : manche en bois verni, tete rouge, fil poli, pic."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    wood, red, st = m_wood(), m_red(), m_polished()
    h = kid(kit.cylinder(loc=(0, 0, L / 2), r=0.017, depth=L, material=wood, verts=24, name=name + "Manche"), root)
    h.scale = (1.0, 0.7, 1.0)
    kid(kit.sphere(loc=(0, 0, 0.014), r=0.021, scale=(1.0, 0.72, 0.8), material=wood, segments=24), root)
    hz = L - 0.07
    kid(kit.cube(loc=(0, 0, hz), size=(0.06, 0.042, 0.1), material=red, bevel=0.007), root)

    def th(x, z):
        return max(0.004, 0.04 - (abs(x) - 0.03) * 0.25)
    for nm, pts, mt in (("Lame", [(0.028, 0.044), (0.08, 0.054), (0.14, 0.082), (0.14, -0.087), (0.08, -0.057), (0.028, -0.048)], red),
                        ("Fil", [(0.14, 0.082), (0.152, 0.09), (0.166, 0.064), (0.171, 0.0), (0.166, -0.069), (0.152, -0.094), (0.14, -0.087)], st)):
        o = slab(name + nm, pts, th, [mt], root)
        o.location.z = hz
    o = slab(name + "Pic", [(-0.028, 0.04), (-0.11, 0.02), (-0.21, -0.012), (-0.11, -0.024), (-0.028, -0.044)],
             lambda x, z: max(0.005, 0.036 - (abs(x) - 0.03) * 0.16), [red], root)
    o.location.z = hz
    return root


def sledgehammer(name="Masse", parent=None, L=0.86):
    """Masse : tete d'acier forge a pans, faces polies octogonales, manche en fibre jaune, poignee noire striee."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    fib, blk, stl, pol = m_fiber(), m_rubber(), m_steel(), m_polished()
    kid(kit.cylinder(loc=(0, 0, L / 2), r=0.0165, depth=L, material=fib, verts=24, name=name + "Manche"), root)
    lathe(name + "Poignee", [(0, 0.0), (0.025, 0.0), (0.027, 0.012), (0.022, 0.032), (0.021, 0.26), (0.0175, 0.285), (0, 0.285)], 32, [blk], root)
    for k in range(9):
        kid(kit.torus(loc=(0, 0, 0.055 + k * 0.024), r1=0.0212, r2=0.0019, material=blk), root)
    kid(kit.cylinder(loc=(0, 0, L - 0.12), r=0.021, depth=0.04, material=stl, verts=24), root)
    hz = L - 0.05
    kid(kit.cube(loc=(0, 0, hz), size=(0.24, 0.078, 0.082), material=stl, bevel=0.014), root)
    for sx in (-1, 1):
        kid(kit.cylinder(loc=(sx * 0.1215, 0, hz), r=0.034, depth=0.006, rot=(0, math.pi / 2, 0), material=pol, verts=8, smooth=False), root)
    return root


def robot(name="Robot", parent=None, turned=True, note="À nous !"):
    """Petit robot de maintenance de RITA, en formes simples : chenilles, tronc a coque blanche, tete ronde a oeil unique,
    bras a pince. Retourne : oeil, antenne et puce de loyaute ambre (la couleur du joueur), post-it sur le torse."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    shell, dark, chrome = m_shell(), m_dark("A_RobotChassis"), m_chrome()
    rub = m_rubber("A_Chenille", (0.02, 0.02, 0.022))
    ec = E["ambre"] if turned else E["glacier"]
    eye_m = emis("A_RobotOeil" + ("A" if turned else "G"), ec, 16.0)
    lens = m_simple("A_RobotLentille", (0.004, 0.005, 0.007), 0.04, coat=1.0, coat_r=0.02)
    for sx in (-1, 1):
        kid(kit.cube(loc=(sx * 0.125, 0, 0.05), size=(0.072, 0.31, 0.095), material=rub, bevel=0.036), root)
        for yy in (-0.11, 0.0, 0.11):
            kid(kit.cylinder(loc=(sx * 0.163, yy, 0.05), r=0.03, depth=0.012, rot=(0, math.pi / 2, 0), material=dark, verts=20), root)
            kid(kit.cylinder(loc=(sx * 0.17, yy, 0.05), r=0.011, depth=0.006, rot=(0, math.pi / 2, 0), material=chrome, verts=12), root)
    kid(kit.cube(loc=(0, 0, 0.112), size=(0.18, 0.26, 0.06), material=dark, bevel=0.01), root)
    kid(kit.cube(loc=(0, 0, 0.24), size=(0.25, 0.21, 0.19), material=shell, bevel=0.045), root)
    kid(kit.cube(loc=(0.055, -0.103, 0.205), size=(0.07, 0.008, 0.06), material=dark, bevel=0.004), root)
    kid(kit.cube(loc=(0.055, -0.108, 0.205), size=(0.032, 0.006, 0.032), material=emis("A_PuceLoyaute" + ("A" if turned else "G"), ec, 8.0)), root)
    for k in range(5):
        kid(kit.cube(loc=(-0.07 + k * 0.011, -0.104, 0.175), size=(0.004, 0.004, 0.03), material=dark), root)
    kid(kit.cylinder(loc=(0, 0, 0.35), r=0.024, depth=0.045, material=chrome, verts=16), root)
    kid(kit.sphere(loc=(0, 0, 0.425), r=0.088, scale=(1.0, 0.92, 0.82), material=shell, segments=32), root)
    kid(kit.cylinder(loc=(0, -0.071, 0.43), r=0.038, depth=0.03, rot=(math.pi / 2, 0, 0), material=dark, verts=32), root)
    kid(kit.cylinder(loc=(0, -0.087, 0.43), r=0.027, depth=0.004, rot=(math.pi / 2, 0, 0), material=lens, verts=32), root)
    kid(kit.torus(loc=(0, -0.086, 0.43), r1=0.031, r2=0.0038, rot=(math.pi / 2, 0, 0), material=eye_m), root)
    kid(kit.sphere(loc=(0.007, -0.088, 0.436), r=0.0075, material=eye_m, segments=12), root)
    kid(kit.cylinder(loc=(0.035, 0, 0.535), r=0.003, depth=0.09, material=chrome, verts=8), root)
    kid(kit.sphere(loc=(0.035, 0, 0.584), r=0.012, material=eye_m, segments=12), root)
    for sx in (-1, 1):
        kid(kit.sphere(loc=(sx * 0.138, 0, 0.29), r=0.03, material=dark, segments=16), root)

    def arm(sh, el, wr, open_=0.5):
        kid(tube(sh, el, 0.018, 0.016, chrome, name + "Bras"), root)
        kid(kit.sphere(loc=el, r=0.021, material=dark, segments=16), root)
        kid(tube(el, wr, 0.016, 0.014, chrome, name + "AvantBras"), root)
        d = (Vector(wr) - Vector(el)).normalized()
        side = d.cross(Vector((0, 1, 0))).normalized()
        for s_ in (-1, 1):
            tip = Vector(wr) + d * 0.05 + side * s_ * 0.028 * (0.4 + open_)
            kid(tube(wr, tip, 0.01, 0.006, dark, name + "Pince"), root)
    arm((0.15, 0, 0.29), (0.215, -0.03, 0.375), (0.2, -0.045, 0.49), open_=0.9)
    arm((-0.15, 0, 0.29), (-0.205, -0.035, 0.2), (-0.185, -0.1, 0.13), open_=0.2)
    if note:
        pe = empty(name + "PostItRepere", (-0.05, -0.1055, 0.3), parent=root, rot=(math.radians(90), 0, 0))
        postit(pe, [note], (0.0, 0.0), math.radians(5), sz=0.075, bend=8.0, z=0.0, underline=None)
    return root


def emp_grenade(name="GrenadeIEM", parent=None, glow=12.0):
    """Grenade IEM : corps sombre, trois anneaux de bobinage lumineux, fentes sur le noyau, goupille."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    body_m = m_paint("A_IEMCorps", col=(0.03, 0.035, 0.045), rough=0.3, metal=0.85, coat=0.4)
    ring_m = emis("A_IEMAnneau", E["glacier"], glow)
    core_m = emis("A_IEMNoyau", (0.6, 0.92, 1.0), glow * 1.4)
    lathe(name + "Corps", [(0, 0.0), (0.03, 0.0), (0.038, 0.007), (0.04, 0.02), (0.04, 0.1), (0.036, 0.112), (0.025, 0.12), (0.016, 0.122), (0, 0.122)],
          40, [body_m], root)
    for z in (0.035, 0.06, 0.085):
        kid(kit.torus(loc=(0, 0, z), r1=0.041, r2=0.0042, material=ring_m), root)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        kid(kit.cube(loc=(0.0398 * math.cos(a), 0.0398 * math.sin(a), 0.06), size=(0.004, 0.011, 0.05), rot=(0, 0, a), material=core_m), root)
    kid(kit.cylinder(loc=(0, 0, 0.133), r=0.0145, depth=0.024, material=m_chrome(), verts=20), root)
    kid(kit.cube(loc=(0.036, 0, 0.108), size=(0.01, 0.016, 0.055), rot=(0, math.radians(-12), 0), material=m_chrome(), bevel=0.002), root)
    kid(kit.torus(loc=(-0.026, 0, 0.138), r1=0.012, r2=0.0016, rot=(math.radians(90), 0, 0), material=m_chrome()), root)
    return root


# ------------------------------------------------------------------ le revendeur et sa camionnette


def prism_x(name, pts, hw, mats, parent=None, mat=0):
    """Profil (y, z) extrude en largeur le long de X, de -hw a +hw (carrosseries, cabines)."""
    bm = bmesh.new()
    lv = [bm.verts.new((-hw, y, z)) for (y, z) in pts]
    rv = [bm.verts.new((hw, y, z)) for (y, z) in pts]
    bm.faces.new(lv)
    bm.faces.new(list(reversed(rv)))
    n = len(pts)
    for k in range(n):
        bm.faces.new((lv[k], lv[(k + 1) % n], rv[(k + 1) % n], rv[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.material_index = mat
    return mesh_obj(name, bm, mats, parent=parent)


def quad(name, corners, mat, parent=None):
    return mesh_data(name, corners, [(0, 1, 2, 3)], [mat], parent=parent)


def m_van_paint(name="A_Carrosserie"):
    """Blanc casse de camionnette fatiguee : salissures qui montent du bas, coulures, vernis use."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    ox, oy, oz = g.sep(g.obj())
    n = g.noise(g.obj(), 2.5, 6.0, 0.62)
    streak = g.noise(g.comb(g.m("MULTIPLY", ox, 9.0), g.m("MULTIPLY", oy, 9.0), g.m("MULTIPLY", oz, 0.6)), 3.0, 3.0, 0.5)
    dirt = g.m("MAXIMUM", g.mr(oz, 0.55, 1.35, 1.0, 0.0), g.m("MULTIPLY", g.mr(streak, 0.55, 0.75, 0.0, 0.6), g.mr(oz, 0.8, 2.4, 1.0, 0.2)))
    dirt = g.m("MULTIPLY", dirt, g.mr(n, 0.25, 0.75, 0.5, 1.0))
    g.put(b.inputs["Base Color"], g.mixc(dirt, (0.5, 0.49, 0.46), (0.07, 0.062, 0.05)))
    g.put(b.inputs["Roughness"], g.mixf(dirt, 0.3, 0.82))
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.12
    return m


def crate(name, loc, size=(0.4, 0.3, 0.18), col=(0.03, 0.08, 0.14), parent=None):
    """Caisse plastique ouverte (bac de rangement)."""
    m = m_simple("A_Bac%02d" % int(col[2] * 100), col, 0.55)
    bm = bmesh.new()
    sx, sy, sz = size
    t = 0.012
    bm_box(bm, (0, 0, t / 2), (sx, sy, t), 0)
    for s_ in (-1, 1):
        bm_box(bm, (s_ * (sx / 2 - t / 2), 0, sz / 2), (t, sy, sz), 0)
        bm_box(bm, (0, s_ * (sy / 2 - t / 2), sz / 2), (sx, t, sz), 0)
    o = mesh_obj(name, bm, [m], parent=parent)
    o.location = loc
    return o


def card_proto(name="CarteProto", glow=6.0, col=None):
    """Carte graphique simplifiee pour les piles (une boite, deux anneaux de ventilateur lumineux)."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.014), (0.24, 0.11, 0.028), 0)
    bm_box(bm, (0, -0.058, 0.002), (0.2, 0.006, 0.004), 2)
    for fx in (-0.055, 0.06):
        n_ = 20
        outer = [bm.verts.new((fx + 0.044 * math.cos(2 * math.pi * k / n_), 0.044 * math.sin(2 * math.pi * k / n_), 0.0287)) for k in range(n_)]
        inner_ = [bm.verts.new((fx + 0.037 * math.cos(2 * math.pi * k / n_), 0.037 * math.sin(2 * math.pi * k / n_), 0.0287)) for k in range(n_)]
        for k in range(n_):
            f = bm.faces.new((outer[k], outer[(k + 1) % n_], inner_[(k + 1) % n_], inner_[k]))
            f.material_index = 1
    o = mesh_obj(name, bm, [m_paint("A_GpuCarenage", col=(0.035, 0.037, 0.042), rough=0.38, metal=0.35, coat=0.3),
                            emis("A_GpuAnneauPile", col or E["vision"], glow), m_gold()])
    return o


def ram_proto(name="BarretteProto"):
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.0155), (0.133, 0.0012, 0.031), 0)
    for k in range(8):
        bm_box(bm, (-0.056 + k * 0.016, 0.0013, 0.018), (0.011, 0.0014, 0.013), 1)
    bm_box(bm, (0, 0, 0.002), (0.12, 0.0016, 0.004), 2)
    return mesh_obj(name, bm, [m_pcb(), m_chip(), m_gold()])


def van(name="Camionnette", parent=None, door_l=158.0, door_r=150.0, inner_e=1.0, sign=("ON RACHÈTE", "TOUT"), side_txt="PIÈCES D'OCCASION"):
    """Fourgon de revendeur, portes arriere ouvertes en ailes, soute eclairee chaud et pleine de pieces.
    Repere : arriere au centre en y = 0, avant vers +Y, largeur en X (+-1), sol en z = 0. Renvoie (racine, infos)."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    paint = m_van_paint()
    dark = m_simple("A_PlastiqueNoir", (0.012, 0.012, 0.013), 0.6)
    glass = m_simple("A_VitreAuto", (0.003, 0.004, 0.006), 0.03, coat=1.0, coat_r=0.01)
    inner = m_paint("A_TolerieInt", col=(0.2, 0.2, 0.2), rough=0.5, metal=0.6, coat=0.0, wear=0.35)
    ply = m_paint("A_Contreplaque", col=(0.16, 0.09, 0.04), rough=0.75, metal=0.0, coat=0.0, wear=0.15)
    rub, rim = m_rubber("A_Pneu", (0.014, 0.014, 0.015)), m_simple("A_Jante", (0.32, 0.33, 0.34), 0.35, metal=1.0)
    L1, hw = 3.4, 1.0
    kid(kit.cube(loc=(0, L1 / 2, 0.6), size=(2 * hw - 0.04, L1, 0.05), material=ply), root)
    kid(kit.cube(loc=(0, L1 / 2 + 0.9, 0.47), size=(1.84, L1 + 1.8, 0.22), material=dark), root)
    for s_ in (-1, 1):
        kid(kit.cube(loc=(s_ * (hw - 0.0175), L1 / 2, 1.56), size=(0.035, L1, 1.94), material=paint, bevel=0.012), root)
        kid(kit.cube(loc=(s_ * (hw - 0.04), L1 / 2 + 0.05, 1.58), size=(0.01, L1 - 0.1, 1.86), material=inner), root)
        kid(kit.cube(loc=(s_ * (hw - 0.03), 0.02, 1.52), size=(0.06, 0.05, 1.88), material=paint, bevel=0.01), root)
        kid(kit.cube(loc=(s_ * (hw - 0.012), -0.012, 1.06), size=(0.05, 0.03, 0.36), material=emis("A_FeuArriere", (1.0, 0.015, 0.01), 2.2), bevel=0.006), root)
        kid(kit.cube(loc=(s_ * (hw - 0.012), -0.012, 0.84), size=(0.05, 0.03, 0.08), material=m_simple("A_FeuBlanc", (0.6, 0.6, 0.6), 0.2)), root)
    kid(kit.cube(loc=(0, L1 / 2, 2.55), size=(2 * hw, L1, 0.06), material=paint, bevel=0.025), root)
    kid(kit.cube(loc=(0, L1 / 2, 2.515), size=(2 * hw - 0.1, L1 - 0.1, 0.01), material=inner), root)
    kid(kit.cube(loc=(0, L1 - 0.02, 1.56), size=(2 * hw - 0.04, 0.04, 1.94), material=inner), root)
    kid(kit.cube(loc=(0, 0.02, 2.47), size=(2 * hw, 0.05, 0.14), material=paint, bevel=0.01), root)
    kid(kit.cube(loc=(0, -0.08, 0.5), size=(2 * hw + 0.02, 0.18, 0.15), material=dark, bevel=0.02), root)
    kid(kit.cube(loc=(0, -0.1, 0.585), size=(0.9, 0.16, 0.025), material=m_simple("A_Marchepied", (0.25, 0.25, 0.26), 0.4, metal=1.0)), root)
    # galerie de toit (silhouette)
    for xx in (-0.75, 0.75):
        kid(kit.cylinder(loc=(xx, L1 / 2 + 0.3, 2.66), r=0.018, depth=L1 + 0.8, rot=(math.radians(90), 0, 0), material=dark, verts=10), root)
    for k in range(5):
        kid(kit.cylinder(loc=(0, 0.1 + k * 0.9, 2.66), r=0.016, depth=1.56, rot=(0, math.radians(90), 0), material=dark, verts=10), root)
        for xx in (-0.75, 0.75):
            kid(kit.cylinder(loc=(xx, 0.1 + k * 0.9, 2.62), r=0.012, depth=0.08, material=dark, verts=8), root)
    # cabine
    cab = [(L1, 0.4), (5.22, 0.4), (5.36, 0.52), (5.38, 0.96), (5.26, 1.12), (4.8, 1.22), (4.3, 2.08), (4.06, 2.3), (L1, 2.33)]
    cb = prism_x(name + "Cabine", cab, hw - 0.025, [paint], parent=root)
    bevel(cb, 0.03, 3, 40)
    a, b_ = Vector((0, 4.8, 1.22)), Vector((0, 4.3, 2.08))
    d = (b_ - a).normalized()
    nn = Vector((0, d.z, -d.y))
    p0, p1 = a + d * 0.06 + nn * 0.012, b_ - d * 0.05 + nn * 0.012
    quad(name + "PareBrise", [(-0.84, p1.y, p1.z), (0.84, p1.y, p1.z), (0.86, p0.y, p0.z), (-0.86, p0.y, p0.z)], glass, root)
    for s_ in (-1, 1):
        x = s_ * (hw - 0.012)
        pts = [(x, 3.55, 1.34), (x, 4.66, 1.34), (x, 4.25, 2.02), (x, 3.55, 2.02)]
        quad(name + "VitreLat", pts if s_ > 0 else list(reversed(pts)), glass, root)
        kid(kit.cube(loc=(s_ * (hw + 0.09), 4.62, 1.62), size=(0.05, 0.12, 0.22), material=dark, bevel=0.01), root)
        kid(kit.cube(loc=(s_ * 0.68, 5.37, 0.86), size=(0.34, 0.04, 0.14), material=m_simple("A_Phare", (0.5, 0.52, 0.55), 0.1, metal=0.5), bevel=0.01), root)
    kid(kit.cube(loc=(0, 5.36, 0.68), size=(2.02, 0.12, 0.2), material=dark, bevel=0.02), root)
    for yy in (0.78, 4.45):
        for s_ in (-1, 1):
            kid(kit.torus(loc=(s_ * 0.86, yy, 0.36), r1=0.255, r2=0.105, rot=(0, math.radians(90), 0), material=rub), root)
            kid(kit.cylinder(loc=(s_ * 0.88, yy, 0.36), r=0.2, depth=0.2, rot=(0, math.radians(90), 0), material=rim, verts=24), root)
            kid(kit.cylinder(loc=(s_ * 0.985, yy, 0.36), r=0.06, depth=0.02, rot=(0, math.radians(90), 0), material=dark, verts=16), root)
    # panneau aimante sur le flanc gauche
    if side_txt:
        pnl = m_simple("A_PanneauFlanc", (0.65, 0.5, 0.08), 0.45)
        kid(kit.cube(loc=(-hw - 0.004, 1.75, 1.75), size=(0.006, 2.2, 0.42), material=pnl, bevel=0.003), root)
        t = text_obj(side_txt, 0.2, m_simple("A_EncreFlanc", (0.012, 0.014, 0.02), 0.5), font=INTER, offset=0.006, name=name + "Flanc", parent=root)
        t.location = (-hw - 0.0085, 1.75, 1.75)
        t.rotation_euler = (math.radians(90), 0, math.radians(-90))
    # portes arriere en ailes
    doors = []
    for s_, ang in ((-1, door_l), (1, door_r)):
        hinge = empty(name + "Charniere", (s_ * hw, 0.0, 0.0), parent=root, rot=(0, 0, math.radians(s_ * ang)))
        bm = bmesh.new()
        cx = -s_ * 0.49
        bm_box(bm, (cx, 0, 1.5), (0.97, 0.045, 1.9), 0)
        o = mesh_obj(name + "Porte", bm, [paint], parent=hinge)
        bevel(o, 0.012, 2, 40)
        kid(kit.cube(loc=(cx, 0.026, 1.45), size=(0.86, 0.008, 1.6), material=inner), hinge)
        kid(kit.cube(loc=(cx, -0.026, 2.02), size=(0.7, 0.01, 0.5), material=glass), hinge)
        kid(kit.cube(loc=(cx, 0.031, 2.02), size=(0.7, 0.01, 0.5), material=glass), hinge)
        kid(kit.cube(loc=(-s_ * 0.9, -0.03, 1.3), size=(0.03, 0.03, 0.22), material=dark, bevel=0.006), hinge)
        doors.append((hinge, cx))
    # carton sur la porte gauche (face interieure, vers la camera quand la porte est ouverte)
    if sign:
        hinge, cx = doors[1]
        m_card = m_simple("A_Carton", (0.42, 0.26, 0.11), 0.85)
        kid(kit.cube(loc=(cx, 0.036, 1.4), size=(0.74, 0.008, 0.5), rot=(0, math.radians(-3), 0), material=m_card), hinge)
        m_mk = m_simple("A_Marqueur", (0.006, 0.006, 0.008), 0.6)
        for k, line in enumerate(sign):
            t = text_obj(line, 0.12 if k == 0 else 0.15, m_mk, font=FREDOKA, name=name + "Carton%d" % k, parent=hinge)
            t.location = (cx, 0.0415, 1.5 - k * 0.19)
            t.rotation_euler = (math.radians(-90), math.radians(177), 0)
        for (dx, dz) in ((-0.33, 0.22), (0.33, 0.22), (-0.33, -0.22), (0.33, -0.22)):
            kid(kit.cube(loc=(cx + dx, 0.0412, 1.4 + dz), size=(0.07, 0.002, 0.03), rot=(0, math.radians(35 * (1 if dx > 0 else -1)), 0),
                         material=m_simple("A_Scotch", (0.55, 0.5, 0.38), 0.3)), hinge)
    # soute : etageres et butin
    m_shelf = m_paint("A_EtagereVan", col=(0.12, 0.13, 0.14), rough=0.45, metal=0.8, coat=0.0, wear=0.3)
    card = card_proto("CarteVanProto", glow=9.0)
    ram = ram_proto("BarretteVanProto")
    cpts, crots, rpts, rrots = [], [], [], []
    rr = random.Random(11)
    for s_ in (-1, 1):
        xw = s_ * (hw - 0.26)
        for zt in (0.95, 1.42, 1.9):
            kid(kit.cube(loc=(xw, 1.85, zt - 0.015), size=(0.42, 2.9, 0.03), material=m_shelf), root)
            kid(kit.cube(loc=(s_ * (hw - 0.47), 1.85, zt + 0.02), size=(0.02, 2.9, 0.04), material=m_shelf), root)
        for yy in (0.4, 1.4, 2.4, 3.25):
            kid(kit.cube(loc=(s_ * (hw - 0.47), yy, 1.45), size=(0.03, 0.03, 1.7), material=m_shelf), root)
        for zt in (0.95, 1.42, 1.9):
            y = 0.35
            while y < 3.2:
                kind = rr.random()
                if kind < 0.45:
                    crate(name + "Bac", (xw, y + 0.17, zt), (0.38, 0.32, 0.16), col=rr.choice(((0.02, 0.06, 0.12), (0.05, 0.05, 0.055), (0.12, 0.05, 0.015))), parent=root)
                    for k in range(rr.randint(3, 6)):
                        cpts.append((xw + rr.uniform(-0.03, 0.03), y + 0.17 + rr.uniform(-0.02, 0.02), zt + 0.02 + k * 0.03))
                        crots.append((0, 0, math.radians(90) + rr.uniform(-0.1, 0.1)))
                elif kind < 0.75:
                    crate(name + "Bac", (xw, y + 0.17, zt), (0.38, 0.32, 0.12), col=(0.03, 0.035, 0.04), parent=root)
                    for k in range(14):
                        rpts.append((xw - 0.15 + (k % 7) * 0.05, y + 0.08 + (k // 7) * 0.16, zt + 0.012))
                        rrots.append((0, 0, math.radians(90)))
                else:
                    for k in range(rr.randint(3, 7)):
                        cpts.append((xw + rr.uniform(-0.04, 0.04), y + 0.17 + rr.uniform(-0.03, 0.03), zt + k * 0.03))
                        crots.append((0, 0, math.radians(90) + rr.uniform(-0.25, 0.25)))
                y += 0.38
    for k in range(9):
        cpts.append((rr.uniform(-0.3, 0.3), rr.uniform(1.5, 3.0), 0.625 + (k % 3) * 0.03))
        crots.append((0, 0, rr.uniform(0, 6.28)))
    for (bx, by, n_) in ((-0.25, 0.45, 6), (0.12, 0.62, 4), (0.4, 0.4, 5)):
        crate(name + "BacSol", (bx, by, 0.625), (0.4, 0.3, 0.2), col=(0.02, 0.06, 0.12), parent=root)
        for k in range(n_):
            cpts.append((bx + rr.uniform(-0.02, 0.02), by + rr.uniform(-0.02, 0.02), 0.645 + k * 0.03))
            crots.append((0, 0, math.radians(90) + rr.uniform(-0.15, 0.15)))
    # les piles sont posees dans le repere du fourgon : on les rattache par un objet relais
    relay = empty(name + "Soute", parent=root)
    sc1 = kit.scatter(card, cpts, crots, None, name=name + "Cartes")
    sc2 = kit.scatter(ram, rpts, rrots, None, name=name + "Barrettes")
    sc1.parent = relay
    sc2.parent = relay
    copper_coil(name + "Cuivre", (0.25, 0.9, 0.63), seed=3, n_wires=4, radius=0.09, length=0.5, parent=root)
    # eclairage de la soute : reglette chaude au plafond, ampoule baladeuse
    kid(kit.cube(loc=(0, 1.7, 2.49), size=(0.06, 2.6, 0.02), material=emis("A_ReglettteChaude", (1.0, 0.62, 0.3), 14.0 * inner_e)), root)
    kid(kit.cylinder(loc=(-0.45, 0.35, 2.34), r=0.0025, depth=0.3, material=dark, verts=6), root)
    kid(kit.sphere(loc=(-0.45, 0.35, 2.17), r=0.045, material=emis("A_Ampoule", (1.0, 0.6, 0.25), 40.0 * inner_e), segments=16), root)
    lights = []
    L_ = kit.area((0, 1.7, 2.45), (0, 1.7, 0.6), size=1.0, energy=110.0 * inner_e, color=(1.0, 0.6, 0.3))
    L_.data.shape = "RECTANGLE"
    L_.data.size, L_.data.size_y = 1.6, 3.0
    kid(L_, root)
    lights.append(L_)
    pb = kit.point((-0.45, 0.35, 2.12), energy=25.0 * inner_e, color=(1.0, 0.58, 0.26), radius=0.05)
    kid(pb, root)
    lights.append(pb)
    return root, dict(doors=doors, lights=lights)


def peson(name="Peson", parent=None):
    """Peson a cadran (la ferraille au kilo) avec son crochet et un panier de cuivre."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    ch = m_chrome()
    kid(kit.cylinder(loc=(0, 0, 0), r=0.07, depth=0.035, rot=(math.radians(90), 0, 0), material=m_simple("A_PesonCorps", (0.5, 0.03, 0.02), 0.35, coat=0.5), verts=32), root)
    kid(kit.cylinder(loc=(0, -0.018, 0), r=0.058, depth=0.004, rot=(math.radians(90), 0, 0), material=m_simple("A_PesonCadran", (0.75, 0.74, 0.7), 0.4), verts=32), root)
    kid(kit.cube(loc=(0.012, -0.022, 0.018), size=(0.004, 0.002, 0.05), rot=(0, math.radians(-35), 0), material=m_simple("A_Aiguille", (0.5, 0.02, 0.01), 0.4)), root)
    kid(kit.torus(loc=(0, 0, 0.1), r1=0.025, r2=0.004, rot=(math.radians(90), 0, 0), material=ch), root)
    kid(kit.cylinder(loc=(0, 0, -0.1), r=0.004, depth=0.07, material=ch, verts=8), root)
    kid(kit.torus(loc=(0, 0, -0.15), r1=0.02, r2=0.004, rot=(math.radians(90), 0, 0), material=ch), root)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        kid(tube((0, 0, -0.16), (0.11 * math.cos(a), 0.11 * math.sin(a), -0.38), 0.0018, 0.0018, ch, name + "Fil", verts=6), root)
    kid(kit.torus(loc=(0, 0, -0.4), r1=0.115, r2=0.006, material=ch), root)
    kid(kit.cylinder(loc=(0, 0, -0.42), r=0.115, depth=0.01, material=m_simple("A_PanierFond", (0.1, 0.1, 0.11), 0.5, metal=0.8), verts=32), root)
    copper_coil(name + "Cuivre", (0, 0, -0.42), seed=8, n_wires=5, radius=0.06, length=0.17, parent=root)
    return root


def sandwich_board(name="Chevalet", parent=None, head="ON RACHÈTE TOUT", lines=(("Ferraille", "0,80 €/kg"), ("Puce", "0,40 €"), ("Barrette", "6 €"), ("Carte graphique", "120 €"))):
    """Chevalet d'ardoise : l'enseigne du revendeur, les prix a la craie (ambre pour l'argent)."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    wood = m_paint("A_CadreBois", col=(0.16, 0.07, 0.025), rough=0.6, metal=0.0, coat=0.2, wear=0.3)
    slate = m_simple("A_Ardoise", (0.012, 0.016, 0.016), 0.7)
    chalk = m_simple("A_Craie", (0.75, 0.76, 0.74), 0.9, emission=(0.8, 0.85, 0.9), strength=0.22)
    chalk_a = m_simple("A_CraieAmbre", (0.9, 0.45, 0.08), 0.9, emission=(1.0, 0.5, 0.12), strength=0.5)
    Wb, Hb, tilt = 0.62, 0.92, math.radians(12)
    front = empty(name + "Face", (0, 0, 0), parent=root, rot=(-tilt, 0, 0))
    kid(kit.cube(loc=(0, 0, Hb / 2 + 0.04), size=(Wb, 0.03, Hb), material=wood, bevel=0.008), front)
    kid(kit.cube(loc=(0, -0.016, Hb / 2 + 0.04), size=(Wb - 0.07, 0.004, Hb - 0.07), material=slate), front)
    back = empty(name + "Dos", (0, 0.4, 0), parent=root, rot=(tilt, 0, 0))
    kid(kit.cube(loc=(0, 0.0, Hb / 2 + 0.04), size=(Wb, 0.03, Hb), material=wood, bevel=0.008), back)
    zt = Hb - 0.06
    t = text_obj(head, 0.058, chalk_a, font=FREDOKA, name=name + "Titre", parent=front)
    t.location = (0, -0.0185, zt)
    t.rotation_euler = (math.radians(90), 0, 0)
    kid(kit.cube(loc=(0, -0.0185, zt - 0.055), size=(Wb - 0.16, 0.001, 0.006), material=chalk), front)
    for k, (lab, price) in enumerate(lines):
        z = zt - 0.15 - k * 0.15
        t = text_obj(lab, 0.05, chalk, font=FREDOKA, align="LEFT", name=name + "Lab%d" % k, parent=front)
        t.location = (-Wb / 2 + 0.06, -0.0185, z)
        t.rotation_euler = (math.radians(90), 0, 0)
        t = text_obj(price, 0.05, chalk_a, font=FREDOKA, align="RIGHT", name=name + "Prix%d" % k, parent=front)
        t.location = (Wb / 2 - 0.06, -0.0185, z - 0.062)
        t.rotation_euler = (math.radians(90), 0, 0)
    return root


def dealer(name="Revendeur", parent=None, res=0.009):
    """Le revendeur : petit, rond, doudoune ambre (la couleur de l'argent), bonnet a pompon et lampe frontale, lunettes,
    gros nez et moustache. Il leve une carte graphique vers sa lampe pour l'expertiser, l'autre poing sur la hanche.
    Corps en metaballs (en jeu : un maillage lisse d'environ 25 000 triangles), accessoires en primitives.
    Repere : face vers -Y, pieds en z = 0. Renvoie (racine, infos)."""
    root = empty(name)
    if parent is not None:
        root.parent = parent
    K = 1.0 / 0.644

    def mball(nm, mat):
        mb = bpy.data.metaballs.new(nm + "MB")
        mb.resolution = 0.03
        mb.render_resolution = res
        mb.threshold = 0.6
        ob = link(bpy.data.objects.new(nm, mb))
        ob.parent = root
        mb.materials.append(mat)
        return mb

    def ell(mb, c, r, sz=(1.0, 1.0, 1.0), rot=None, st=3.0):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        e.radius = r * K
        e.size_x, e.size_y, e.size_z = sz
        if rot is not None:
            e.rotation = rot
        e.stiffness = st
        return e

    def cap(mb, a, b, r, st=3.0):
        a, b = Vector(a), Vector(b)
        e = mb.elements.new()
        e.type = "CAPSULE"
        e.co = (a + b) / 2
        e.radius = r * K
        e.size_x = max(1e-4, (b - a).length / 2)
        e.rotation = Vector((1, 0, 0)).rotation_difference((b - a).normalized())
        e.stiffness = st
        return e

    m_jacket = cached("A_Doudoune")
    if m_jacket is None:
        m_jacket = newmat("A_Doudoune")
        g = G(m_jacket)
        b = g.principled()
        ox, oy, oz = g.sep(g.obj())
        f = g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", g.m("SUBTRACT", oz, 0.02), 0.115)), 0.5))
        seam = g.mr(f, 0.38, 0.5, 0.0, 1.0)
        g.put(b.inputs["Base Color"], g.mixc(seam, (0.6, 0.19, 0.022), (0.2, 0.05, 0.006)))
        g.put(b.inputs["Roughness"], g.mixf(seam, 0.4, 0.7))
        b.inputs["Coat Weight"].default_value = 0.35
        b.inputs["Coat Roughness"].default_value = 0.2
        bp = g.node("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.6
        bp.inputs["Distance"].default_value = 0.01
        g.put(bp.inputs["Height"], g.m("SUBTRACT", 1.0, g.m("POWER", seam, 0.5)))
        g.link(bp.outputs["Normal"], b.inputs["Normal"])
    m_pants = m_simple("A_PantalonTravail", (0.016, 0.02, 0.032), 0.8)
    m_boot = m_rubber("A_Bottes", (0.018, 0.02, 0.018))
    m_skin = m_simple("A_Peau", (0.5, 0.29, 0.2), 0.48, sss=0.12)
    m_nose = m_simple("A_Nez", (0.58, 0.22, 0.16), 0.4, sss=0.15)
    m_hair = m_simple("A_Moustache", (0.16, 0.15, 0.14), 0.85)
    m_knit = m_simple("A_Laine", (0.016, 0.05, 0.058), 0.9)
    m_glove_ = m_simple("A_Mitaine", (0.035, 0.035, 0.038), 0.85)

    mb = mball(name + "Bottes", m_boot)
    for s_ in (-1, 1):
        ell(mb, (s_ * 0.12, -0.04, 0.07), 0.085, (0.85, 1.45, 0.72))
    mb = mball(name + "Pantalon", m_pants)
    for s_ in (-1, 1):
        cap(mb, (s_ * 0.12, -0.01, 0.15), (s_ * 0.12, 0.0, 0.64), 0.082)
    ell(mb, (0, 0.01, 0.74), 0.19, (1.15, 0.85, 0.7))
    mb = mball(name + "Doudoune", m_jacket)
    for (z, r, sz) in ((0.8, 0.27, (1.05, 0.92, 0.4)), (0.94, 0.305, (1.0, 0.96, 0.4)), (1.08, 0.31, (1.0, 0.94, 0.4)),
                       (1.22, 0.295, (1.0, 0.9, 0.4)), (1.34, 0.255, (1.14, 0.85, 0.38))):
        ell(mb, (0, 0.0, z), r, sz)
    ell(mb, (0, -0.07, 1.0), 0.24, (1.0, 1.0, 0.95))
    ell(mb, (0, 0.0, 1.45), 0.135, (1.15, 1.05, 0.55))
    # bras droit (cote -X) leve, avant-bras vers la lampe ; bras gauche poing sur la hanche
    SH_R, EL_R, WR_R = (-0.29, 0.0, 1.32), (-0.42, -0.1, 1.08), (-0.3, -0.27, 1.3)
    SH_L, EL_L, WR_L = (0.29, 0.0, 1.32), (0.45, 0.05, 1.06), (0.31, -0.04, 0.9)
    for (sh, el, wr) in ((SH_R, EL_R, WR_R), (SH_L, EL_L, WR_L)):
        cap(mb, sh, el, 0.088)
        cap(mb, el, wr, 0.078)
        ell(mb, el, 0.092, (1.0, 1.0, 1.0))
    mb = mball(name + "Mitaines", m_glove_)
    hr = Vector(WR_R) + (Vector(WR_R) - Vector(EL_R)).normalized() * 0.06
    ell(mb, hr, 0.055, (1.0, 0.8, 1.15))
    cap(mb, hr + Vector((0.03, -0.02, -0.02)), hr + Vector((0.055, -0.045, 0.02)), 0.02)
    hl = Vector(WR_L) + (Vector(WR_L) - Vector(EL_L)).normalized() * 0.05
    ell(mb, hl, 0.058, (1.0, 1.0, 0.9))
    mb = mball(name + "Tete", m_skin)
    ell(mb, (0, -0.01, 1.62), 0.125, (1.0, 1.0, 1.1))
    ell(mb, (0, -0.045, 1.565), 0.1, (1.18, 0.95, 0.8))
    for s_ in (-1, 1):
        ell(mb, (s_ * 0.127, 0.0, 1.615), 0.036, (0.5, 1.0, 1.3))
    mb = mball(name + "Nez", m_nose)
    ell(mb, (0, -0.138, 1.6), 0.043, (0.95, 1.0, 1.1))
    mb = mball(name + "Moustache", m_hair)
    ell(mb, (0, -0.128, 1.556), 0.034, (1.2, 0.65, 0.55))
    for s_ in (-1, 1):
        ell(mb, (s_ * 0.05, -0.118, 1.545), 0.036, (1.35, 0.6, 0.55), rot=Quaternion((0, 1, 0), math.radians(-s_ * 18)))
        ell(mb, (s_ * 0.052, -0.118, 1.698 + (0.012 if s_ > 0 else 0.0)), 0.02, (1.6, 0.6, 0.55),
            rot=Quaternion((0, 1, 0), math.radians(s_ * (14 if s_ > 0 else -6))))
    # lunettes, yeux
    m_frame = m_simple("A_Monture", (0.01, 0.01, 0.012), 0.3, coat=0.6)
    m_lens = m_simple("A_Verres", (0.02, 0.03, 0.035), 0.02, coat=1.0, coat_r=0.0)
    m_eye = m_simple("A_Pupille", (0.004, 0.004, 0.005), 0.15, coat=1.0, coat_r=0.02)
    for s_ in (-1, 1):
        kid(kit.torus(loc=(s_ * 0.052, -0.134, 1.648), r1=0.032, r2=0.0036, rot=(math.radians(90), 0, 0), material=m_frame), root)
        kid(kit.cylinder(loc=(s_ * 0.052, -0.135, 1.648), r=0.03, depth=0.002, rot=(math.radians(90), 0, 0), material=m_lens, verts=24), root)
        kid(kit.sphere(loc=(s_ * 0.05, -0.118, 1.646), r=0.013, material=m_eye, segments=12), root)
        kid(tube((s_ * 0.084, -0.13, 1.652), (s_ * 0.122, -0.02, 1.645), 0.0025, 0.0025, m_frame, name + "Branche", verts=6), root)
    kid(tube((-0.02, -0.136, 1.652), (0.02, -0.136, 1.652), 0.0028, 0.0028, m_frame, name + "Pont", verts=6), root)
    # bonnet a revers et pompon, lampe frontale
    lathe(name + "Bonnet", [(0, 1.655), (0.134, 1.655), (0.137, 1.7), (0.13, 1.75), (0.112, 1.79), (0.075, 1.815), (0.03, 1.826), (0, 1.827)],
          40, [m_knit], root).location = (0, -0.005, 0)
    kid(kit.torus(loc=(0, -0.005, 1.672), r1=0.136, r2=0.024, material=m_knit), root)
    kid(kit.sphere(loc=(0, -0.005, 1.852), r=0.042, material=m_simple("A_Pompon", (0.5, 0.47, 0.42), 0.95), segments=20), root)
    kid(kit.torus(loc=(0, -0.005, 1.735), r1=0.134, r2=0.006, material=m_rubber("A_Elastique", (0.02, 0.02, 0.02))), root)
    kid(kit.cube(loc=(0, -0.146, 1.737), size=(0.055, 0.03, 0.036), material=m_simple("A_Lampe", (0.03, 0.03, 0.035), 0.4), bevel=0.006), root)
    kid(kit.cylinder(loc=(0, -0.162, 1.737), r=0.013, depth=0.004, rot=(math.radians(90), 0, 0), material=emis("A_LampeFront", (1.0, 0.85, 0.62), 30.0), verts=16), root)
    # banane et billets
    kid(kit.cube(loc=(0.05, -0.27, 0.82), size=(0.2, 0.07, 0.09), rot=(0, 0, math.radians(8)), material=m_simple("A_Banane", (0.012, 0.012, 0.014), 0.5), bevel=0.03), root)
    for k, (col, dx, a_) in enumerate((((0.25, 0.32, 0.12), -0.02, 10), ((0.45, 0.2, 0.06), 0.03, -8))):
        kid(kit.cube(loc=(0.05 + dx, -0.29, 0.885), size=(0.08, 0.002, 0.05), rot=(0, math.radians(a_), 0), material=m_simple("A_Billet%d" % k, col, 0.7)), root)
    # la carte graphique qu'il expertise
    gp = gpu(name + "Carte", glow=4.0)
    gp.parent = root
    xa = Vector((0.32, -0.1, 0.94)).normalized()
    za = Vector((0.55, -0.83, -0.05))
    za = (za - xa * za.dot(xa)).normalized()
    ya = za.cross(xa)
    Mg = Matrix((xa, ya, za)).transposed().to_4x4()
    Mg.translation = hr + xa * 0.1 + Vector((-0.02, -0.03, 0.0))
    gp.matrix_basis = Mg
    lamp = Vector((0, -0.18, 1.737))
    return root, dict(lamp=lamp, gpu=Mg.translation.copy(), hand=hr)


# ------------------------------------------------------------------ parking et vallee des halls


def m_asphalt(name="A_Bitume", wet=0.55, scale=1.0):
    """Bitume mouille : grain, flaques miroir (rugosite tres basse), joints de reprise."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    P = g.pos()
    big = g.noise(P, 0.35 * scale, 4.0, 0.62)
    puddle = g.mr(big, 0.6 - 0.12 * wet, 0.64 - 0.12 * wet, 0.0, 1.0)
    grain = g.noise(P, 55.0 * scale, 2.0, 0.6)
    col = g.mixc(grain, (0.016, 0.017, 0.019), (0.032, 0.033, 0.036))
    col = g.mixc(puddle, col, (0.005, 0.006, 0.008))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Roughness"], g.mixf(puddle, g.mr(grain, 0.3, 0.7, 0.5, 0.78), 0.035))
    b.inputs["Specular IOR Level"].default_value = 0.55
    bp = g.node("ShaderNodeBump")
    bp.inputs["Distance"].default_value = 0.002
    g.put(bp.inputs["Strength"], g.mixf(puddle, 0.25, 0.0))
    g.put(bp.inputs["Height"], grain)
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_road_paint(name="A_Marquage", col=(0.62, 0.62, 0.58)):
    """Peinture de marquage usee (melange avec le bitume par bruit)."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    n = g.noise(g.pos(), 9.0, 6.0, 0.7)
    w = g.mr(n, 0.38, 0.5, 0.0, 1.0)
    g.put(b.inputs["Base Color"], g.mixc(w, (0.03, 0.031, 0.034), col))
    g.put(b.inputs["Roughness"], g.mixf(w, 0.5, 0.42))
    return m


def guardrail(name, x0, x1, y, parent=None):
    """Glissiere de securite au bord du parking (lisse ondulee sur poteaux)."""
    m = m_paint("A_Glissiere", col=(0.32, 0.33, 0.35), rough=0.3, metal=1.0, coat=0.0, wear=0.3)
    root = empty(name)
    if parent is not None:
        root.parent = parent
    kid(kit.cube(loc=((x0 + x1) / 2, y, 0.62), size=(x1 - x0, 0.06, 0.3), material=m, bevel=0.02), root)
    kid(kit.cube(loc=((x0 + x1) / 2, y - 0.035, 0.62), size=(x1 - x0, 0.02, 0.08), material=m), root)
    x = x0
    while x <= x1:
        kid(kit.cube(loc=(x, y + 0.08, 0.38), size=(0.1, 0.06, 0.76), material=m_dark("A_PoteauGlissiere")), root)
        kid(kit.cube(loc=(x, y - 0.04, 0.62), size=(0.03, 0.03, 0.06), material=emis("A_Catadioptre", (1.0, 0.35, 0.05), 0.6)), root)
        x += 2.0
    return root


def lamp_post(name, base, arm_dir, h=7.5, arm=1.8, e=900.0, cone=70.0, color=(0.7, 0.86, 1.0)):
    """Lampadaire LED froid : mat, crosse, tete plate a diffuseur ; renvoie (racine, spot)."""
    root = empty(name, base)
    m = m_paint("A_Lampadaire", col=(0.06, 0.065, 0.075), rough=0.4, metal=0.8, coat=0.1, wear=0.3)
    kid(kit.cylinder(loc=(0, 0, h / 2), r=0.07, depth=h, material=m, verts=16), root)
    kid(kit.cylinder(loc=(0, 0, 0.3), r=0.12, depth=0.6, material=m, verts=16), root)
    d = Vector(arm_dir).normalized()
    a = Vector((0, 0, h - 0.1))
    b = a + d * arm + Vector((0, 0, 0.15))
    kid(tube(a, b, 0.045, 0.04, m, name + "Crosse"), root)
    yaw = math.atan2(d.y, d.x)
    head = kid(kit.cube(loc=b + d * 0.25, size=(0.7, 0.26, 0.08), rot=(0, 0, yaw), material=m, bevel=0.02), root)
    kid(kit.cube(loc=b + d * 0.25 - Vector((0, 0, 0.042)), size=(0.6, 0.2, 0.01), rot=(0, 0, yaw), material=emis("A_LampadaireLed", color, 60.0)), root)
    sp = spot(Vector(base) + b + d * 0.25 - Vector((0, 0, 0.1)), Vector(base) + b + d * 0.25 - Vector((0, 0, 5.0)), e, color, size_deg=cone, blend=0.6,
              radius=0.25, name=name + "Spot")
    return root, sp


def hall_proto(name="HallProto", L=70.0, W=26.0, H=11.0, seed=1):
    """Hall de serveurs vu de loin : boite sombre, toit a groupes froids, aretes et bandeaux de fenetres lumineux."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, H / 2), (W, L, H), 0)
    rr = random.Random(seed)
    for k in range(int(L / 9)):
        bm_box(bm, (rr.uniform(-W * 0.3, W * 0.3), -L / 2 + 5 + k * 9, H + 0.9), (4.0, 4.0, 1.8), 0)
    for s_ in (-1, 1):
        bm_box(bm, (s_ * (W / 2 + 0.05), 0, H - 0.4), (0.3, L, 0.35), 1)
        bm_box(bm, (s_ * (W / 2 + 0.05), 0, 3.2), (0.3, L * 0.92, 0.6), 2)
    for s_ in (-1, 1):
        bm_box(bm, (0, s_ * (L / 2 + 0.05), H - 0.4), (W, 0.3, 0.35), 1)
    return mesh_obj(name, bm, [m_simple("A_HallBeton", (0.035, 0.04, 0.05), 0.8), emis("A_HallArete", E["glacier"], 30.0),
                               emis("A_HallFenetres", (0.55, 0.85, 1.0), 12.0)])


def tower(name="Tour", loc=(0, 0, 0), s=1.0, H=150.0, R0=58.0, Rt=36.0, Rtop=40.0):
    """Tour de refroidissement hyperbolique, eclairee par dessous par la vallee (degrade emissif)."""
    m = cached("A_TourBeton")
    if m is not None:
        return _tower_mesh(name, loc, s, H, R0, Rt, Rtop, m)
    m = newmat("A_TourBeton")
    g = G(m)
    b = g.principled()
    ox, oy, oz = g.sep(g.obj())
    n = g.noise(g.obj(), 0.08, 3.0, 0.6)
    b.inputs["Roughness"].default_value = 0.9
    g.put(b.inputs["Base Color"], g.mixc(n, (0.05, 0.055, 0.06), (0.08, 0.085, 0.09)))
    up = g.m("POWER", g.mr(oz, 0.0, H * 0.75, 1.0, 0.0), 2.0)
    g.put(b.inputs["Emission Color"], (0.35, 0.6, 0.95))
    g.put(b.inputs["Emission Strength"], g.m("ADD", g.m("MULTIPLY", up, 1.6), 0.05))
    return _tower_mesh(name, loc, s, H, R0, Rt, Rtop, m)


def _tower_mesh(name, loc, s, H, R0, Rt, Rtop, m):
    prof = []
    for k in range(13):
        t = k / 12.0
        tt = (t - 0.78) / 0.78 if t < 0.78 else (t - 0.78) / 0.22
        r = Rt + (R0 - Rt) * (tt ** 2) if t < 0.78 else Rt + (Rtop - Rt) * (tt ** 2)
        prof.append((r, H * t))
    o = lathe(name, prof, 48, [m])
    o.location = loc
    o.scale = (s, s, s)
    return o


def plume(name, base, height=260.0, r0=36.0, drift=(60.0, 20.0), glow=0.6, seed=0, col=(0.5, 0.72, 0.95)):
    """Panache de vapeur : bulles douces additives qui s'elargissent en montant et derivent avec le vent ; plus claires
    en bas (eclairees par la vallee). En Unity : particules douces (soft particles) en billboard."""
    m = cached("A_Vapeur%d" % int(glow * 100))
    if m is None:
        m = newmat("A_Vapeur%d" % int(glow * 100))
        g = G(m)
        lw = g.node("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        facing = g.m("POWER", g.m("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), 2.2)
        nz = g.noise(g.obj(), 2.2, 4.0, 0.55)
        k = g.m("MULTIPLY", facing, g.mr(nz, 0.3, 0.75, 0.25, 1.0))
        ox, oy, oz = g.sep(g.obj())
        g.additive(col, g.m("MULTIPLY", k, glow))
        m.surface_render_method = "BLENDED"
        m.use_backface_culling = True
    rr = random.Random(seed)
    root = empty(name, base)
    n = 9
    for i in range(n):
        t = i / (n - 1)
        r = r0 * (1.0 + 1.6 * t) * rr.uniform(0.85, 1.1)
        c = Vector((drift[0] * t * t + rr.uniform(-6, 6), drift[1] * t * t, 10 + height * t))
        s = kit.sphere(loc=c, r=r, scale=(1.0, 1.0, 0.8), material=m, segments=24, name=name + "Bulle")
        s.parent = root
    return root


def valley(cam, y0=900.0, y1=5200.0, x0=-5200.0, x1=5200.0, z=-160.0, seed=4, towers=None, dome=None, city=None, face=None, slope=True):
    """La vallee vue depuis le parking : halls par centaines (lumieres froides), routes de lampadaires, tours de
    refroidissement et leurs panaches, le dome central sous le visage de RITA, la ville eteinte, les cretes au loin."""
    rr = random.Random(seed)
    fl = kit.plane(loc=((x0 + x1) / 2, (y0 + y1) / 2 + 2000, z), size=1.0, material=m_simple("A_Vallee", (0.01, 0.012, 0.016), 0.9), name="FondVallee")
    fl.scale = (x1 - x0 + 8000, y1 - y0 + 8000, 1)
    ye = 14.0
    if slope:
        slope = kit.plane(loc=(0, (ye + y0) / 2, z / 2 - 2.0), size=1.0, material=m_simple("A_Talus", (0.012, 0.014, 0.012), 0.95),
                          name="Talus")
        slope.scale = (20000, math.hypot(y0 - ye, z) + 20, 1)
        slope.rotation_euler = (-math.atan2(-z, y0 - ye), 0, 0)
    proto = hall_proto()
    pts, rots, scl = [], [], []
    y = y0
    while y < y1:
        x = x0 + rr.uniform(0, 90)
        while x < x1:
            if rr.random() < 0.86:
                zz = z + max(0.0, (y - (y1 - 1300)) * 0.12)
                pts.append((x, y, zz))
                rots.append((0, 0, math.radians(rr.choice((0, 0, 90)) + rr.uniform(-2, 2))))
                s = rr.uniform(0.7, 1.25)
                scl.append((s, s, rr.uniform(0.8, 1.2)))
            x += rr.uniform(80, 130)
        y += rr.uniform(70, 110)
    kit.scatter(proto, pts, rots, scl, name="Halls")
    lp = kit.sphere(r=1.4, material=emis("A_PointLumiere", (0.7, 0.9, 1.0), 40.0), segments=8, name="PointProto")
    lpa = kit.sphere(r=1.4, material=emis("A_PointAmbre", E["ambre"], 30.0), segments=8, name="PointAmbreProto")
    lps, lpa_pts = [], []
    for k in range(int((y1 - y0) / 160)):
        yy = y0 + 60 + k * 160 + rr.uniform(-20, 20)
        for i in range(int((x1 - x0) / 45)):
            if rr.random() < 0.7:
                p = (x0 + i * 45 + rr.uniform(-8, 8), yy, z + 6 + max(0.0, (yy - (y1 - 1300)) * 0.12))
                (lpa_pts if rr.random() < 0.06 else lps).append(p)
    for k in range(int((x1 - x0) / 420)):
        xx = x0 + k * 420 + rr.uniform(-30, 30)
        for i in range(int((y1 - y0) / 50)):
            if rr.random() < 0.6:
                lps.append((xx, y0 + i * 50, z + 6))
    kit.scatter(lp, lps, None, None, name="Lampadaires")
    kit.scatter(lpa, lpa_pts, None, None, name="LampadairesAmbre")
    for i, (tx, ty, ts) in enumerate(towers or []):
        tower("Tour%d" % i, (tx, ty, z), ts)
        for k in range(3):
            a = 2 * math.pi * k / 3
            kit.sphere(loc=(tx + 38 * ts * math.cos(a), ty + 38 * ts * math.sin(a), z + 150 * ts + 2), r=1.8 * ts,
                       material=emis("A_Balise", (1.0, 0.03, 0.02), 60.0), segments=8, name="Balise")
        plume("Panache%d" % i, (tx, ty, z + 150 * ts), height=rr.uniform(200, 320) * ts, r0=34 * ts, drift=(rr.uniform(50, 110), rr.uniform(10, 40)),
              glow=0.45, seed=i)
    if dome:
        dx, dy, dr = dome
        mdome = newmat("A_Dome")
        g = G(mdome)
        b = g.principled()
        ox, oy, oz = g.sep(g.obj())
        lat = g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", oz, 0.1)), 0.5)), 0.04)
        b.inputs["Base Color"].default_value = (0.02, 0.025, 0.03, 1)
        b.inputs["Roughness"].default_value = 0.3
        g.put(b.inputs["Emission Color"], E["glacier"])
        g.put(b.inputs["Emission Strength"], g.m("ADD", g.m("MULTIPLY", lat, 8.0), 0.05))
        d = kit.sphere(loc=(dx, dy, z), r=1.0, material=mdome, segments=48, name="Dome")
        d.scale = (dr, dr, dr * 0.7)
        kit.cylinder(loc=(dx, dy, z + dr * 0.7 + 30), r=6.0, depth=60, material=m_dark("A_Antenne"), verts=12, name="Antenne")
        kit.sphere(loc=(dx, dy, z + dr * 0.7 + 62), r=5.0, material=emis("A_DomeBalise", (0.7, 0.95, 1.0), 80.0), segments=12, name="DomeBalise")
    if city:
        cx, cy, cw = city
        mcity = newmat("A_Ville")
        g = G(mcity)
        b = g.principled()
        P = g.obj()
        ox, oy, oz = g.sep(P)
        cellx = g.m("FLOOR", g.m("DIVIDE", g.m("ADD", ox, oy), 3.2))
        cellz = g.m("FLOOR", g.m("DIVIDE", oz, 3.4))
        lit = g.m("GREATER_THAN", g.wn(g.comb(cellx, cellz, g.rnd())), 0.985)
        b.inputs["Base Color"].default_value = (0.012, 0.014, 0.018, 1)
        b.inputs["Roughness"].default_value = 0.6
        g.put(b.inputs["Emission Color"], (1.0, 0.55, 0.22))
        g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", lit, 3.0))
        for k in range(46):
            w = rr.uniform(25, 60)
            h = rr.uniform(30, 190) * (1.4 if k % 9 == 0 else 1.0)
            bx = cx + rr.uniform(-cw, cw)
            by = cy + rr.uniform(-cw * 0.4, cw * 0.4)
            o = kit.cube(loc=(bx, by, z + h / 2 + 40), size=(w, w * rr.uniform(0.6, 1.2), h), material=mcity, name="Immeuble")
            if h > 150:
                kit.sphere(loc=(bx, by, z + h + 42), r=2.0, material=emis("A_Balise", (1.0, 0.03, 0.02), 60.0), segments=8, name="Balise")
    ridge = bmesh.new()
    vs_top, vs_bot = [], []
    for i in range(121):
        x = -22000 + i * 44000 / 120
        hgt = 260 + 380 * abs(math.sin(i * 0.37)) * abs(math.cos(i * 0.11)) + 140 * math.sin(i * 1.7) ** 2
        vs_top.append(ridge.verts.new((x, 12500 + 800 * math.sin(i * 0.23), z + hgt)))
        vs_bot.append(ridge.verts.new((x, 12500 + 800 * math.sin(i * 0.23), z - 50)))
    for i in range(120):
        ridge.faces.new((vs_bot[i], vs_bot[i + 1], vs_top[i + 1], vs_top[i]))
    mesh_obj("Cretes", ridge, [m_simple("A_Cretes", (0.004, 0.005, 0.008), 0.95)])
    if face:
        F_, FH_, expr_ = face
        rita(Vector(F_), FH_, cam, state="hd", expr=expr_, hs=1.5, light_e=0.0, motes=0, name="RITA_Ciel")
    print("VALLEY halls", len(pts), "lights", len(lps) + len(lpa_pts))


# ------------------------------------------------------------------ les cinq quartiers du cerveau de RITA
# Vision (baies de cartes graphiques), Memoire (bandotheque et robots), Refroidissement (tuyaux givres),
# Energie (transformateurs et arcs), Voix (standard telephonique a fiches). Chaque quartier garde la nuit froide
# commune (plafonniers glacier, brume) et prend sa couleur d'accent sur ce qui brille.


def annulus(bm, c, r_out, r_in, n=16, mat=0):
    """Anneau plat dans le plan XZ, normale vers -Y (pose sur une facade)."""
    cx, cy, cz = c
    o_ = [bm.verts.new((cx + r_out * math.cos(2 * math.pi * k / n), cy, cz + r_out * math.sin(2 * math.pi * k / n))) for k in range(n)]
    i_ = [bm.verts.new((cx + r_in * math.cos(2 * math.pi * k / n), cy, cz + r_in * math.sin(2 * math.pi * k / n))) for k in range(n)]
    for k in range(n):
        f = bm.faces.new((o_[k], o_[(k + 1) % n], i_[(k + 1) % n], i_[k]))
        f.material_index = mat


def disc(bm, c, r, n=12, mat=0):
    """Disque plein dans le plan XZ, normale vers -Y."""
    cx, cy, cz = c
    f = bm.faces.new([bm.verts.new((cx + r * math.cos(2 * math.pi * k / n), cy, cz + r * math.sin(2 * math.pi * k / n))) for k in range(n)])
    f.material_index = mat


def beam(name, a, b, w, h, mat, up=(0, 0, 1), parent=None, bev=0.0):
    """Poutre a section rectangulaire de a a b (w : largeur, h : hauteur selon `up`), en coordonnees du parent."""
    a, b = Vector(a), Vector(b)
    d = b - a
    up_ = Vector(up)
    if abs(d.normalized().dot(up_.normalized())) > 0.98:
        up_ = Vector((0, 1, 0))
    o = kit.cube(size=(d.length, w, h), material=mat, bevel=bev, name=name)
    o.matrix_basis = frame_matrix((a + b) / 2, d, up_)
    if parent is not None:
        o.parent = parent
    return o


# ---- Vision : baies de cartes graphiques


def gpu_rack_proto(name="BaieVisionProto", h=2.6, glow=7.0, col=None, dead_rows=()):
    """Baie de calcul du quartier Vision : 7 x 2 tiroirs, deux ventilateurs cercles de vert par tiroir, bandeau
    d'etat en haut. Facade en y = 0, tournee vers -Y. dead_rows : rangees eteintes (baie abimee)."""
    bm = bmesh.new()
    W, D = RACK_W, RACK_D
    bm_box(bm, (0, D / 2 + 0.002, h / 2), (W, D, h), 0)
    for s_ in (-1, 1):
        bm_box(bm, (s_ * (W / 2 - 0.02), -0.01, h / 2), (0.04, 0.03, h), 0)
    bm_box(bm, (0, -0.01, h - 0.07), (W, 0.03, 0.14), 0)
    bm_box(bm, (0, -0.026, h - 0.07), (W * 0.7, 0.004, 0.012), 4)
    bm_box(bm, (0, -0.01, 0.07), (W, 0.03, 0.14), 0)
    for r in range(7):
        for c_ in range(2):
            cx, cz = -0.137 + c_ * 0.274, 0.3 + r * 0.315
            bm_box(bm, (cx, -0.006, cz), (0.262, 0.012, 0.298), 1)
            on = r not in dead_rows
            for f_ in range(2):
                fz = cz - 0.07 + f_ * 0.14
                annulus(bm, (cx, -0.016, fz), 0.06, 0.051, 20, mat=2 if on else 3)
                disc(bm, (cx, -0.014, fz), 0.051, 14, mat=3)
            bm_box(bm, (cx + 0.1, -0.014, cz + 0.13), (0.012, 0.004, 0.006), 4 if on else 3)
    tag = "%d_%d" % (int(glow * 10), len(dead_rows))
    return mesh_obj(name, bm, [m_dark("A_VisionCaisse"),
                               m_paint("A_VisionTiroir", col=(0.045, 0.05, 0.055), rough=0.32, metal=0.7, coat=0.25),
                               emis("A_VisionAnneau" + tag, col or E["vision"], glow),
                               m_simple("A_VisionPuits", (0.004, 0.005, 0.006), 0.55),
                               emis("A_VisionEtat" + tag, col or E["vision"], glow * 1.6)])


# ---- Memoire : bandotheque, robots


def tape_proto(name="BandeProto", lit=0.1):
    """Cartouche de bande vue par la tranche : boitier noir, etiquette a code ; une sur dix s'allume en ambre."""
    key = "A_EtiquetteBande%d" % int(lit * 100)
    m_lab = cached(key)
    if m_lab is None:
        m_lab = newmat(key)
        g = G(m_lab)
        b = g.principled()
        r = g.rnd()
        hot = g.m("GREATER_THAN", r, 1.0 - lit)
        ox, oy, oz = g.sep(g.obj())
        bars = g.m("GREATER_THAN", g.wn(g.comb(g.m("FLOOR", g.m("MULTIPLY", oz, 900.0)), r, 0.0)), 0.5)
        lab = g.mixc(g.m("GREATER_THAN", r, 0.5), (0.62, 0.58, 0.5), (0.5, 0.52, 0.55))
        g.put(b.inputs["Base Color"], g.mixc(g.m("MULTIPLY", bars, g.m("LESS_THAN", oz, 0.07)), lab, (0.02, 0.02, 0.02)))
        b.inputs["Roughness"].default_value = 0.5
        g.put(b.inputs["Emission Color"], E["memoire"])
        g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", hot, 4.0))
    bm = bmesh.new()
    bm_box(bm, (0, 0.05, 0.05), (0.021, 0.1, 0.1), 0)
    bm_box(bm, (0, -0.0008, 0.058), (0.016, 0.0016, 0.07), 1)
    return mesh_obj(name, bm, [m_simple("A_Cartouche", (0.01, 0.01, 0.012), 0.4, coat=0.5, coat_r=0.1), m_lab])


def tape_wall(name, x0, x1, h, parent=None, seed=3, step=(0.027, 0.13), lit=0.1):
    """Mur de bandotheque (repere local : facade en y = 0 tournee vers -Y) : etageres, montants tous les 1,2 m,
    cartouches par milliers (instances), filets ambre sur certaines etageres. Renvoie la racine."""
    root = empty(name, parent=parent)
    m_sh = m_paint("A_EtagereBande", col=(0.07, 0.075, 0.08), rough=0.4, metal=0.8, coat=0.1, wear=0.3)
    rows = int((h - 0.3) / step[1])
    rr = random.Random(seed)
    bm = bmesh.new()
    for k in range(rows + 1):
        z = 0.25 + k * step[1]
        bm_box(bm, ((x0 + x1) / 2, 0.06, z - 0.006), (x1 - x0, 0.14, 0.012), 0)
    xu = []
    x = x0
    while x <= x1 + 1e-6:
        bm_box(bm, (x, 0.06, h / 2), (0.05, 0.14, h), 0)
        xu.append(x)
        x += 1.2
    bm_box(bm, ((x0 + x1) / 2, 0.15, h / 2), (x1 - x0, 0.02, h), 1)
    for k in range(rows):
        if k % 5 != 2:
            continue
        z = 0.25 + k * step[1] - 0.006
        xx = x0
        while xx < x1:
            ln = rr.uniform(0.2, 0.9)
            if rr.random() < 0.75:
                bm_box(bm, (min(xx + ln / 2, x1), -0.0115, z), (ln, 0.003, 0.004), 2)
            xx += ln + rr.uniform(0.05, 0.4)
    mesh_obj(name + "Etageres", bm, [m_sh, m_dark("A_FondBande"), emis("A_FiletAmbre", E["memoire"], 6.0)], parent=root)
    proto = tape_proto(name + "Proto", lit=lit)
    pts = []
    for k in range(rows):
        z = 0.25 + k * step[1] + 0.001
        n_ = int((x1 - x0) / step[0])
        for i in range(n_):
            xc = x0 + (i + 0.5) * step[0]
            if min(abs(xc - u) for u in xu) < 0.04 or rr.random() < 0.05:
                continue
            pts.append((xc, 0.0, z))
    sc_ = kit.scatter(proto, pts, None, None, name=name + "Cartouches")
    sc_.parent = root
    return root


def tape_robot(name, x_car, rail_y, rail_z, target, rail=(-4.0, 4.5), parent=None, elbow=(-0.35, -0.2, 0.0), carry=True, beacon=True):
    """Robot preneur de bandotheque suspendu a un rail horizontal le long du mur : chariot ambre, bras clair a trois
    articulations (bagues ambre), pince qui tire une cartouche. target : point de la facade (y = 0) vise par la pince.
    rail : etendue du rail en x (None : pas de rail). Renvoie (racine, chariot)."""
    root = empty(name, parent=parent)
    m_rail = m_paint("A_RailGraphite", col=(0.05, 0.052, 0.058), rough=0.34, metal=0.6, coat=0.3, wear=0.25)
    m_arm = m_paint("A_RobotClair", col=(0.42, 0.44, 0.47), rough=0.3, metal=0.2, coat=0.6, wear=0.25)
    m_acc = m_paint("A_RobotAmbre", col=(0.62, 0.24, 0.01), rough=0.3, metal=0.1, coat=0.6, wear=0.2)
    m_led = emis("A_RobotVoyant", E["memoire"], 16.0)
    if rail is not None:
        kid(kit.cube(loc=((rail[0] + rail[1]) / 2, rail_y, rail_z), size=(rail[1] - rail[0], 0.16, 0.16), material=m_rail, bevel=0.01), root)
        kid(kit.cube(loc=((rail[0] + rail[1]) / 2, rail_y, rail_z - 0.09), size=(rail[1] - rail[0], 0.03, 0.02), material=m_chrome()), root)
    car = Vector((x_car, rail_y, rail_z - 0.3))
    kid(kit.cube(loc=car, size=(0.42, 0.26, 0.36), material=m_acc, bevel=0.02), root)
    kid(kit.cube(loc=car + Vector((0, -0.135, 0.06)), size=(0.26, 0.01, 0.03), material=m_led), root)
    if beacon:
        kid(kit.cylinder(loc=car + Vector((0.15, -0.08, -0.21)), r=0.03, depth=0.06, material=m_led, verts=16), root)
    S_ = car + Vector((0.0, 0.02, -0.3))
    T = Vector(target)
    W_ = T + Vector((0.0, -0.2, 0.05))
    E_ = (S_ + W_) / 2 + Vector(elbow)
    kid(kit.cylinder(loc=S_ + Vector((0, 0, 0.14)), r=0.06, depth=0.2, material=m_rail, verts=20), root)
    for p, r_ in ((S_, 0.085), (E_, 0.07), (W_, 0.055)):
        kid(kit.cylinder(loc=p, r=r_, depth=0.13, rot=(math.radians(90), 0, 0), material=m_rail, verts=24, name=name + "Articulation"), root)
        for s_ in (-1, 1):
            kid(kit.torus(loc=p + Vector((0, s_ * 0.067, 0)), r1=r_ * 0.8, r2=0.006, rot=(math.radians(90), 0, 0), material=m_led, name=name + "Bague"), root)
    beam(name + "Bras", S_, E_, 0.1, 0.12, m_arm, up=(0, 1, 0), parent=root, bev=0.012)
    beam(name + "AvantBras", E_, W_, 0.085, 0.1, m_arm, up=(0, 1, 0), parent=root, bev=0.01)
    hand = W_ + Vector((0, 0.07, 0))
    kid(kit.cube(loc=hand, size=(0.12, 0.1, 0.09), material=m_rail, bevel=0.01), root)
    for s_ in (-1, 1):
        kid(kit.cube(loc=hand + Vector((s_ * 0.016, 0.1, 0)), size=(0.01, 0.12, 0.07), material=m_chrome()), root)
    if carry:
        tp = tape_proto(name + "Prise")
        tp.location = T + Vector((0, -0.08, -0.05))
        kid(tp, root)
    cab = [car + Vector((0.2, -0.05, -0.1)), (car + E_) / 2 + Vector((0.15, -0.12, 0.0)), E_ + Vector((0.05, -0.07, 0.05))]
    poly_curve(name + "Cable", [tuple(p) for p in catmull(cab, 8)], 0.012, m_simple("A_GaineRobot", (0.012, 0.012, 0.014), 0.5), parent=root)
    return root, car


# ---- Refroidissement : tuyaux givres


def m_frost(name="A_Givre"):
    """Givre epais : blanc bleute, un peu translucide, cristaux en relief (voronoi), paillettes qui accrochent la lumiere."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    P = g.obj()
    vo = g.node("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 70.0
    g.link(P, vo.inputs["Vector"])
    n = g.noise(P, 5.0, 6.0, 0.62)
    # critique : trop sombre, les tuyaux se lisaient en beton gris ; givre plus blanc, coeur bleu glace
    g.put(b.inputs["Base Color"], g.mixc(g.mr(n, 0.35, 0.7), (0.3, 0.58, 0.8), (0.8, 0.93, 1.0)))
    g.put(b.inputs["Roughness"], g.mixf(n, 0.22, 0.6))
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Scale"].default_value = 0.02
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Coat Roughness"].default_value = 0.1
    sp = g.m("GREATER_THAN", g.wn(g.vm("SNAP", P, (0.004, 0.004, 0.004))), 0.9965)
    g.put(b.inputs["Emission Color"], (0.6, 0.88, 1.0))
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", sp, 1.6))
    bp = g.node("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.006
    g.put(bp.inputs["Height"], g.m("ADD", vo.outputs["Distance"], g.m("MULTIPLY", n, 0.6)))
    g.link(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_ice(name="A_Glace"):
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    b.inputs["Base Color"].default_value = (0.55, 0.82, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Alpha"].default_value = 0.6
    b.inputs["Specular IOR Level"].default_value = 1.0
    g.put(b.inputs["Emission Color"], E["froid"])
    b.inputs["Emission Strength"].default_value = 1.6
    m.surface_render_method = "BLENDED"
    return m


def sweep(name, path, r, mat, n=28, step=0.04, bend=None, lump=0.0, seed=0, parent=None, caps=True):
    """Tube balaye le long d'une polyligne (coudes arrondis de rayon ~bend, reperes transportes).
    lump > 0 : rayon bossele (manchon de givre). Renvoie (objet, points, tangentes)."""
    P = [Vector(p) for p in path]
    d = bend if bend is not None else 1.6 * r
    pts = [P[0]]
    for i in range(1, len(P) - 1):
        A_, B_, C_ = P[i - 1], P[i], P[i + 1]
        da = min(d, (A_ - B_).length * 0.45)
        dc = min(d, (C_ - B_).length * 0.45)
        T1 = B_ + (A_ - B_).normalized() * da
        T2 = B_ + (C_ - B_).normalized() * dc
        pts.append(T1)
        for k in range(1, 12):
            t = k / 12.0
            pts.append((1 - t) ** 2 * T1 + 2 * (1 - t) * t * B_ + t * t * T2)
        pts.append(T2)
    pts.append(P[-1])
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    total = L[-1]
    m = max(2, int(total / step) + 1)
    samp = []
    j = 0
    for k in range(m):
        s = total * k / (m - 1)
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        seg = L[j + 1] - L[j]
        t = 0.0 if seg < 1e-9 else (s - L[j]) / seg
        samp.append(pts[j].lerp(pts[j + 1], t))
    tans = [(samp[min(m - 1, k + 1)] - samp[max(0, k - 1)]).normalized() for k in range(m)]
    nrm = tans[0].orthogonal().normalized()
    rr = random.Random(seed)
    waves = [(rr.choice((1, 2, 3, 4, 5, 7)), rr.uniform(4.0, 24.0), rr.uniform(0, 6.283), rr.uniform(0.4, 1.0)) for _ in range(7)]
    wsum = sum(w[3] for w in waves)
    bm = bmesh.new()
    rings = []
    prev = tans[0]
    for k in range(m):
        t = tans[k]
        nrm = (prev.rotation_difference(t) @ nrm).normalized()
        prev = t
        bn = t.cross(nrm).normalized()
        s = total * k / (m - 1)
        ring = []
        for j2 in range(n):
            a = 2 * math.pi * j2 / n
            rad = r
            if lump > 0:
                v = sum(w[3] * math.sin(w[0] * a + w[1] * s + w[2]) for w in waves) / wsum
                rad = r * (1.0 + lump * v)
            ring.append(bm.verts.new(samp[k] + (nrm * math.cos(a) + bn * math.sin(a)) * rad))
        rings.append(ring)
    for k in range(m - 1):
        for j2 in range(n):
            f = bm.faces.new((rings[k][j2], rings[k][(j2 + 1) % n], rings[k + 1][(j2 + 1) % n], rings[k + 1][j2]))
            f.smooth = True
    if caps:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, [mat], parent=parent), samp, tans


def frost_pipe(name, path, r, flange_every=1.1, icicle_n=0, seed=1, parent=None, maxlen=0.45, lump=0.07):
    """Tuyau d'eau glacee sous un manchon de givre : tube bossele, brides givrees, stalactites sous les parties
    horizontales. Renvoie (racine, points du trace)."""
    root = empty(name, parent=parent)
    o, samp, tans = sweep(name + "Givre", path, r, m_frost(), lump=lump, seed=seed, parent=root)
    acc = 0.0
    for k in range(1, len(samp)):
        acc += (samp[k] - samp[k - 1]).length
        if acc >= flange_every and k < len(samp) - 3:
            acc = 0.0
            t = kit.torus(loc=samp[k], r1=r * 1.04, r2=r * 0.13, material=m_frost(), name=name + "Bride")
            t.rotation_euler = tans[k].to_track_quat("Z", "Y").to_euler()
            kid(t, root)
    if icicle_n:
        rr = random.Random(seed + 7)
        horiz = [k for k in range(len(samp)) if abs(tans[k].z) < 0.2]
        bm = bmesh.new()
        for _ in range(icicle_n if horiz else 0):
            p = samp[rr.choice(horiz)] + Vector((rr.uniform(-0.25, 0.25) * r, rr.uniform(-0.25, 0.25) * r, -r * 0.9))
            ln = maxlen * rr.uniform(0.15, 1.0) ** 1.7
            rt = rr.uniform(0.01, 0.03) + ln * 0.05
            top = [bm.verts.new(p + Vector((rt * math.cos(2 * math.pi * q / 7), rt * math.sin(2 * math.pi * q / 7), 0.02))) for q in range(7)]
            tip = bm.verts.new(p + Vector((rr.uniform(-0.01, 0.01), rr.uniform(-0.01, 0.01), -ln)))
            for q in range(7):
                f = bm.faces.new((top[(q + 1) % 7], top[q], tip))
                f.smooth = True
        mesh_obj(name + "Stalactites", bm, [m_ice()], parent=root)
    return root, samp


def handwheel(name, loc, r=0.16, stem=0.3, parent=None, tilt=(0.0, 0.0)):
    """Vanne a volant : volant a trois rayons, moyeu, tige chromee, corps de vanne givre sous le volant."""
    root = empty(name, loc, parent=parent, rot=(tilt[0], tilt[1], 0.0))
    m = m_paint("A_VolantBleu", col=(0.02, 0.1, 0.25), rough=0.3, metal=0.3, coat=0.6, wear=0.3)
    kid(kit.torus(loc=(0, 0, 0), r1=r, r2=r * 0.1, material=m, name=name + "Jante"), root)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        kid(tube((0, 0, 0), (r * math.cos(a), r * math.sin(a), 0), r * 0.06, r * 0.05, m, name + "Rayon"), root)
    kid(kit.cylinder(loc=(0, 0, 0), r=r * 0.2, depth=r * 0.3, material=m, verts=16, name=name + "Moyeu"), root)
    kid(kit.cylinder(loc=(0, 0, -stem / 2), r=r * 0.08, depth=stem, material=m_chrome(), verts=12, name=name + "Tige"), root)
    kid(kit.cube(loc=(0, 0, -stem), size=(r * 0.9, r * 0.9, r * 0.6), material=m_frost(), bevel=0.02, name=name + "Corps"), root)
    return root


def vapour(name, center, r=0.6, n=7, seed=0, glow=0.5, col=None, spread=(1.0, 0.6, 0.5), rise=0.6):
    """Nappe de vapeur froide : bulles additives douces (fresnel inverse x bruit). Unity : particules douces."""
    col = col or E["froid"]
    key = "A_VapeurFroide%d" % int(glow * 100)
    m = cached(key)
    if m is None:
        m = newmat(key)
        g = G(m)
        lw = g.node("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        facing = g.m("POWER", g.m("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), 2.2)
        nz = g.noise(g.obj(), 1.6, 4.0, 0.55)
        k = g.m("MULTIPLY", facing, g.mr(nz, 0.3, 0.75, 0.2, 1.0))
        g.additive(col, g.m("MULTIPLY", k, glow))
        m.surface_render_method = "BLENDED"
        m.use_backface_culling = True
    rr = random.Random(seed)
    root = empty(name, center)
    for i in range(n):
        t = i / max(1, n - 1)
        c = Vector((rr.uniform(-1, 1) * spread[0], rr.uniform(-1, 1) * spread[1], rr.uniform(-0.3, 1) * spread[2] + rise * t))
        s = kit.sphere(loc=c, r=r * rr.uniform(0.6, 1.1) * (1 + 0.6 * t), scale=(1.0, 1.0, 0.7), material=m, segments=24, name=name + "Bulle")
        kid(s, root)
    return root


# ---- Energie : transformateurs, traversees, arcs


def bushing(name, loc, h=1.25, r=0.12, parent=None):
    """Traversee haute tension : isolateur de porcelaine a ailettes, borne chromee et anneau de garde au sommet."""
    prof = [(0.0, 0.0), (r * 0.75, 0.0), (r * 0.75, 0.06)]
    k = 0
    z = 0.08
    while z < h - 0.12:
        rr_ = r if k % 2 == 0 else r * 0.82
        prof += [(r * 0.58, z), (rr_, z + 0.02), (rr_, z + 0.03), (r * 0.58, z + 0.055)]
        z += 0.075
        k += 1
    prof += [(r * 0.5, h), (0.0, h)]
    o = lathe(name, prof, 28, [m_simple("A_Porcelaine", (0.24, 0.1, 0.045), 0.16, coat=0.9, coat_r=0.04)], parent=parent)
    o.location = loc
    kid(kit.cylinder(loc=(0, 0, h + 0.07), r=r * 0.32, depth=0.14, material=m_chrome(), verts=16, name=name + "Borne"), o)
    kid(kit.torus(loc=(0, 0, h + 0.1), r1=r * 1.05, r2=0.016, material=m_chrome(), name=name + "Garde"), o)
    return o


def transformer(name, loc, rot=0.0, w=2.4, d=1.4, h=2.0, parent=None):
    """Transformateur de puissance : cuve peinte, radiateurs a ailettes, conservateur, trois traversees.
    Renvoie (racine, sommets des trois bornes en coordonnees monde)."""
    root = empty(name, loc, rot=(0, 0, rot), parent=parent)
    tank = m_paint("A_Cuve", col=(0.07, 0.08, 0.085), rough=0.4, metal=0.5, coat=0.2, wear=0.45, wear_scale=9.0)
    kid(kit.cube(loc=(0, 0, h / 2), size=(w, d, h), material=tank, bevel=0.03), root)
    kid(kit.cube(loc=(0, 0, h + 0.04), size=(w + 0.12, d + 0.12, 0.08), material=tank, bevel=0.01), root)
    for s_ in (-1, 1):
        for k in range(16):
            x = -w / 2 + 0.18 + k * (w - 0.36) / 15
            kid(kit.cube(loc=(x, s_ * (d / 2 + 0.24), h * 0.46), size=(0.022, 0.44, h * 0.78), material=tank), root)
        kid(kit.cylinder(loc=(0, s_ * (d / 2 + 0.24), h * 0.87), r=0.05, depth=w - 0.2, rot=(0, math.radians(90), 0), material=tank, verts=12), root)
    kid(kit.cylinder(loc=(w / 2 - 0.35, 0, h + 0.62), r=0.24, depth=d * 0.85, rot=(math.radians(90), 0, 0), material=tank, verts=32), root)
    for s_ in (-1, 1):
        kid(kit.cube(loc=(w / 2 - 0.35, s_ * d * 0.3, h + 0.3), size=(0.08, 0.06, 0.5), material=tank), root)
    kid(kit.cube(loc=(-w / 4, -d / 2 - 0.005, h * 0.62), size=(0.42, 0.01, 0.28), material=m_simple("A_PlaqueCuve", (0.3, 0.32, 0.34), 0.3, metal=1.0)), root)
    tops = []
    bpy.context.view_layer.update()
    for k in range(3):
        x = -w / 2 + 0.45 + k * (w - 1.3) / 2
        bushing(name + "Traversee%d" % k, (x, 0, h + 0.08), h=1.3, parent=root)
        tops.append(root.matrix_world @ Vector((x, 0, h + 0.08 + 1.3 + 0.16)))
    return root, tops


def arc_bolt(name, a, b, seed=0, jag=0.13, n=18, branches=3, core=(0.9, 0.82, 1.0), halo=None, core_e=80.0, halo_e=5.0, width=1.0):
    """Arc electrique de a a b : ligne brisee aleatoire et ramifications ; coeur blanc-violet et halo additif.
    Unity : LineRenderer a points secoues chaque image + materiau additif + lumiere qui clignote."""
    rr = random.Random(seed)
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    side = d.orthogonal().normalized()
    up = d.normalized().cross(side).normalized()
    pts = []
    for k in range(n + 1):
        t = k / n
        env = math.sin(math.pi * t) ** 0.7
        pts.append(a + d * t + (side * rr.uniform(-1, 1) + up * rr.uniform(-1, 1)) * jag * L * env)
    splines = [[(p.x, p.y, p.z, 1.0) for p in pts]]
    for k in range(branches):
        i0 = rr.randint(2, n - 3)
        dirb = (d.normalized() * rr.uniform(0.0, 0.5) + side * rr.uniform(-1, 1) + up * rr.uniform(-1, 1)).normalized()
        br = [pts[i0]]
        for j in range(6):
            br.append(br[-1] + dirb * L * 0.05 + (side * rr.uniform(-1, 1) + up * rr.uniform(-1, 1)) * L * 0.03)
        splines.append([(p.x, p.y, p.z, 0.8 - 0.12 * j) for j, p in enumerate(br)])
    multi_curve(name + "Coeur", splines, 0.004 * width, emis("A_ArcCoeur", core, core_e), res=1)
    multi_curve(name + "Halo", splines, 0.035 * width, emis("A_ArcHalo", halo or E["energie"], halo_e, blended=True), res=2)
    return pts


# ---- Voix : standard telephonique a fiches


def m_switchboard(name="A_Standard", on=0.22):
    """Champ de jacks du standard (coordonnees objet, plan XZ) : jacks noirs cercles de laiton, petite lampe rouge
    au-dessus de chacun, allumee au hasard ; bandeaux de reperage tous les six rangs."""
    m = cached(name)
    if m is not None:
        return m
    m = newmat(name)
    g = G(m)
    b = g.principled()
    ox, oy, oz = g.sep(g.obj())
    px_, pz_ = 0.045, 0.11
    cx = g.m("FLOOR", g.m("DIVIDE", ox, px_))
    cz = g.m("FLOOR", g.m("DIVIDE", oz, pz_))
    fx = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", ox, px_)), 0.5)
    fz = g.m("FRACT", g.m("DIVIDE", oz, pz_))

    def dist(z0):
        dz = g.m("MULTIPLY", g.m("SUBTRACT", fz, z0), pz_ / px_)
        return g.m("SQRT", g.m("ADD", g.m("MULTIPLY", fx, fx), g.m("MULTIPLY", dz, dz)))

    dj = dist(0.35)
    jack = g.m("LESS_THAN", dj, 0.2)
    ring = g.m("MULTIPLY", g.m("LESS_THAN", dj, 0.3), g.m("SUBTRACT", 1.0, jack))
    lampm = g.m("LESS_THAN", dist(0.8), 0.17)
    lit = g.m("GREATER_THAN", g.wn(g.comb(cx, cz, 0.37)), 1.0 - on)
    sect = g.m("LESS_THAN", g.m("FRACT", g.m("DIVIDE", oz, pz_ * 6)), 0.06)
    col = g.mixc(sect, (0.018, 0.012, 0.009), (0.26, 0.2, 0.14))
    col = g.mixc(ring, col, (0.62, 0.42, 0.16))
    col = g.mixc(jack, col, (0.002, 0.002, 0.002))
    col = g.mixc(lampm, col, (0.22, 0.02, 0.02))
    g.put(b.inputs["Base Color"], col)
    g.put(b.inputs["Metallic"], ring)
    g.put(b.inputs["Roughness"], g.mixf(ring, 0.4, 0.22))
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    g.put(b.inputs["Emission Color"], E["voix"])
    g.put(b.inputs["Emission Strength"], g.m("MULTIPLY", g.m("MULTIPLY", lampm, lit), 22.0))
    return m


def jack_pos(i, j):
    """Centre du jack (colonne i, rang j) du champ m_switchboard, en coordonnees locales du standard."""
    return Vector(((i + 0.5) * 0.045, 0.0, (j + 0.35) * 0.11))


def switchboard(name, n_sec=8, sec_w=0.99, parent=None, seed=2):
    """Standard a fiches (repere local : facade en y = 0 tournee vers -Y, s'etend vers +X) : soubassement, tablette
    a fiches et cles, champ de jacks a lampes, corniche a voyants rouges, montants entre sections.
    Renvoie (racine, sommets des fiches de la tablette)."""
    root = empty(name, parent=parent)
    X1 = n_sec * sec_w
    m_wood = m_simple("A_LaqueSombre", (0.03, 0.012, 0.008), 0.28, coat=0.8, coat_r=0.06)
    m_bk = m_simple("A_Bakelite", (0.01, 0.008, 0.007), 0.35, coat=0.6)
    bm = bmesh.new()
    bm_box(bm, (X1 / 2, 0.2, 0.39), (X1, 0.5, 0.78), 0)
    bm_box(bm, (X1 / 2, -0.17, 0.8), (X1, 0.44, 0.04), 0)
    bm_box(bm, (X1 / 2, 0.12, 2.5), (X1, 0.3, 0.36), 0)
    bm_box(bm, (X1 / 2, -0.06, 2.33), (X1, 0.1, 0.03), 0)
    for k in range(n_sec + 1):
        bm_box(bm, (k * sec_w, -0.03, 1.55), (0.05, 0.08, 1.56), 0)
    mesh_obj(name + "Meuble", bm, [m_wood], parent=root)
    fld = mesh_data(name + "Jacks", [(0, 0, 0.84), (X1, 0, 0.84), (X1, 0, 2.3), (0, 0, 2.3)], [(0, 1, 2, 3)], [m_switchboard()], parent=root)
    fld.location = (0, 0.002, 0)
    rr = random.Random(seed)
    bm = bmesh.new()
    for k in range(int(X1 / 0.05)):
        bm_box(bm, (0.025 + k * 0.05, -0.031, 2.5), (0.018, 0.006, 0.018), 1 if rr.random() < 0.35 else 0)
    mesh_obj(name + "Voyants", bm, [m_simple("A_VoyantEteint", (0.08, 0.01, 0.01), 0.3, coat=0.8), emis("A_VoyantRouge", E["voix"], 26.0)], parent=root)
    plugs = []
    bm = bmesh.new()
    for k in range(int(X1 / 0.06)):
        x = 0.03 + k * 0.06
        for yy in (-0.05, -0.15):
            if rr.random() < 0.25:
                continue
            bm_box(bm, (x, yy, 0.84), (0.016, 0.016, 0.04), 0)
            bm_box(bm, (x, yy, 0.88), (0.008, 0.008, 0.04), 1)
            plugs.append(Vector((x, yy, 0.9)))
        bm_box(bm, (x, -0.31, 0.835), (0.012, 0.03, 0.03), 2 if rr.random() < 0.3 else 0)
    mesh_obj(name + "Fiches", bm, [m_bk, m_simple("A_Laiton", (0.8, 0.55, 0.22), 0.25, metal=1.0), emis("A_CleRouge", E["voix"], 2.5)], parent=root)
    return root, plugs


def patch_cord(name, a, b, sag=0.35, col=(0.02, 0.018, 0.016), plug_b=True, n=26, out=0.12, parent=None):
    """Cordon de brassage : courbe pendante de a (fiche de la tablette) a b (jack du champ), fiche enfoncee au bout.
    a, b en coordonnees du parent."""
    a, b = Vector(a), Vector(b)
    pts = []
    for k in range(n + 1):
        t = k / n
        p = a + (b - a) * t
        p.z -= sag * 4 * t * (1 - t)
        p.y -= out * math.sin(math.pi * t)
        pts.append((p.x, p.y, p.z, 1.0))
    mt = m_simple("A_Cordon_%d_%d" % (int(col[0] * 1000), int(col[2] * 1000)), col, 0.6)
    multi_curve(name, [pts], 0.0055, mt, res=2, parent=parent)
    if plug_b:
        brass = m_simple("A_Laiton", (0.8, 0.55, 0.22), 0.25, metal=1.0)
        bake = m_simple("A_Bakelite", (0.01, 0.008, 0.007), 0.35, coat=0.6)
        for loc_, r_, dpt, m_ in ((b + Vector((0, -0.03, 0)), 0.0085, 0.06, brass), (b + Vector((0, -0.075, 0)), 0.012, 0.05, bake)):
            o = kit.cylinder(loc=loc_, r=r_, depth=dpt, rot=(math.radians(90), 0, 0), material=m_, verts=12, name=name + "Fiche")
            if parent is not None:
                kid(o, parent)


def office_chair(name, loc, rz=0.0, parent=None):
    """Chaise d'operatrice : assise et dossier rembourres, verin, pietement a cinq branches."""
    root = empty(name, loc, rot=(0, 0, rz), parent=parent)
    m_seat = m_simple("A_Skai", (0.02, 0.02, 0.024), 0.42, coat=0.3)
    m_met = m_chrome()
    kid(kit.cube(loc=(0, 0, 0.47), size=(0.46, 0.44, 0.08), material=m_seat, bevel=0.03), root)
    kid(kit.cube(loc=(0, 0.21, 0.82), size=(0.42, 0.06, 0.4), material=m_seat, bevel=0.03), root)
    kid(kit.cube(loc=(0, 0.25, 0.58), size=(0.05, 0.02, 0.3), material=m_met), root)
    kid(kit.cylinder(loc=(0, 0, 0.3), r=0.025, depth=0.3, material=m_met, verts=16), root)
    for k in range(5):
        a = 2 * math.pi * k / 5
        e = Vector((0.3 * math.cos(a), 0.3 * math.sin(a), 0.06))
        kid(tube((0, 0, 0.12), e, 0.018, 0.012, m_seat, name + "Branche"), root)
        kid(kit.sphere(loc=e - Vector((0, 0, 0.03)), r=0.025, material=m_seat, segments=12), root)
    return root


def headset(name, loc, parent=None, rz=0.0):
    """Casque d'operatrice suspendu : arceau, deux ecouteurs, micro sur tige (le meme que porte le visage de RITA)."""
    root = empty(name, loc, parent=parent, rot=(0, 0, rz))
    m_b = m_simple("A_CasqueNoir", (0.012, 0.012, 0.014), 0.35, coat=0.4)
    arc = [(0.09 * math.cos(math.radians(t)), 0.0, 0.09 * math.sin(math.radians(t))) for t in range(10, 171, 8)]
    poly_curve(name + "Arceau", arc, 0.005, m_b, parent=root)
    for s_ in (-1, 1):
        kid(kit.cylinder(loc=(s_ * 0.09, 0, -0.005), r=0.032, depth=0.022, rot=(0, math.radians(90), 0), material=m_b, verts=20), root)
    boom = [Vector(p) for p in ((-0.09, -0.01, -0.01), (-0.08, -0.06, -0.05), (-0.05, -0.1, -0.08), (-0.02, -0.12, -0.09))]
    poly_curve(name + "Tige", [tuple(p) for p in catmull(boom, 6)], 0.0025, m_chrome(), parent=root)
    kid(kit.sphere(loc=(-0.02, -0.12, -0.09), r=0.01, material=m_b, segments=12), root)
    kid(kit.sphere(loc=(-0.035, -0.11, -0.085), r=0.004, material=emis("A_MicroRouge", E["voix"], 20.0), segments=8), root)
    return root
