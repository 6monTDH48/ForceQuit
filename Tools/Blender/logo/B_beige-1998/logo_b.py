# FORCE QUIT - pistes de logo de la direction B « Beige 1998 » : module commun.
# Une scene fait :
#   KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
#   sys.path.insert(0, os.path.join(KIT, "logo", "B_beige-1998")); import logo_b as L
# L.S est le module de style des planches (moodboard/B_beige-1998/style.py) : palette, plastique ABS, ecrans
# cathodiques, clavier AZERTY, etincelles, butin... Ce module ajoute ce qu'il faut a un logo :
#   - scene sur fond transparent (Khronos PBR Neutral, comme les planches) et eclairage de studio ;
#   - lettres en volume depuis Fredoka Bold, une lettre par objet (origine sur la ligne de base), matiere
#     de face et de flanc separees par la normale ;
#   - fracture de Voronoi d'une lettre (morceaux prismatiques, cassure blanchie comme le vrai ABS) ;
#   - cadrage automatique : la camera et la hauteur d'image s'ajustent au logo ;
#   - rendu en deux fichiers (image RGBA + passe d'emission) puis post.py (PIL) : halo des matieres lumineuses,
#     recadrage, 2400 px de large.
import os
import sys
import math
import random
import shutil
import subprocess

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
HERE = os.path.join(KIT, "logo", "B_beige-1998")
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "moodboard", "B_beige-1998"))
import kit  # noqa: E402
import style as S  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
POST = os.path.join(HERE, "post.py")
PY = shutil.which("python3") or "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3"
OUT_DIR = os.path.normpath(os.path.join(KIT, "..", "..", "ArtDirection", "logo", "B_beige-1998"))


# ------------------------------------------------------------------ scene
def setup(width=2800, aspect=0.5, samples=64, amb=0.3, amb_col="#B4AD9B"):
    """Scene de logo : fond transparent, vue Khronos PBR Neutral, rebond chaud d'interieur."""
    sc = S.setup(samples=samples, res=(width, int(width * aspect)))
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    S.world_office(amb_col, float(A("amb", str(amb))))
    sc.eevee.use_volumetric_shadows = False
    return sc


def area(loc, target, size, energy, color="#FFF4E4", shadow=True, spec=1.0, name=None):
    L_ = kit.area(loc, target, size=size, energy=energy, color=S.lin(color) if isinstance(color, str) else color)
    L_.data.use_shadow = shadow
    L_.data.specular_factor = spec
    if name:
        L_.name = name
    return L_


def studio(center=(0, 0, 0), span=6.0, key=1.0, fill=1.0, rim=1.0, top=1.0, warm="#FFF6EC", cool="#EAF1FF"):
    """Eclairage de produit : grande cle douce en haut a gauche, debouchage a droite, contre-jour, plafonnier.
    Energies proportionnelles a span^2 (taille du logo en metres)."""
    c = Vector(center)
    k = span * span
    area(c + Vector((-0.55, -1.0, 0.75)) * span, c, span * 0.9, 38.0 * k * key, warm, name="Cle")
    area(c + Vector((0.9, -0.8, -0.05)) * span, c, span * 0.8, 7.0 * k * fill, cool, shadow=False, spec=0.5, name="Debouchage")
    area(c + Vector((0.2, 0.9, 0.7)) * span, c, span * 0.6, 32.0 * k * rim, "#FFFFFF", shadow=False, name="ContreJour")
    area(c + Vector((0.0, -0.3, 1.2)) * span, c, span * 1.2, 12.0 * k * top, S.HEX["neon"], shadow=False, spec=0.6, name="Plafonnier")


# ------------------------------------------------------------------ lettres
_CAP = {}


def cap_size(font):
    """Taille de police qui donne des capitales de 1,0."""
    if font in _CAP:
        return _CAP[font]
    cu = bpy.data.curves.new("Mesure", "FONT")
    cu.body = "H"
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = 1.0
    cu.align_y = "BOTTOM_BASELINE"
    o = bpy.data.objects.new("Mesure", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    h = max(v.co.y for v in me.vertices)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    _CAP[font] = 1.0 / h
    return _CAP[font]


def _islands(bm):
    bm.faces.ensure_lookup_table()
    seen = set()
    out = []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack = [f]
        seen.add(f.index)
        comp = []
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        out.append(comp)
    return out


def word(text, cap=1.0, depth=0.3, bevel=0.05, bres=4, font=None, weight=0.0, spacing=1.0, name="Mot"):
    """Mot en volume : une lettre par objet, dans l'ordre de lecture. Lettres dans le plan XY, face vers +Z,
    epaisseur `depth` (sans les arrondis), arrondi `bevel` ; origine de chaque lettre au milieu de sa base
    (ligne de base, centre en x, z = 0). Renvoie [(caractere, objet, x_centre)]."""
    font = font or S.FREDOKA
    size = cap * cap_size(font)
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = depth / 2.0
    cu.bevel_depth = bevel
    cu.bevel_resolution = bres
    cu.offset = weight
    cu.space_character = spacing
    cu.align_x = "LEFT"
    cu.align_y = "BOTTOM_BASELINE"
    src = bpy.data.objects.new(name + "Src", cu)
    bpy.context.scene.collection.objects.link(src)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
    bpy.data.objects.remove(src)
    bm = bmesh.new()
    bm.from_mesh(me)
    # le texte converti laisse les faces avant, arriere et les flancs separes : on soude pour avoir une lettre par ilot
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4 * cap)
    comps = _islands(bm)
    chars = [c for c in text if not c.isspace()]
    groups = []
    for comp in comps:
        xs = [v.co.x for f in comp for v in f.verts]
        ys = [v.co.y for f in comp for v in f.verts]
        groups.append([min(xs), max(xs), [comp], min(ys), max(ys)])
    # plus d'ilots que de lettres (queue de Q, accents) : le plus petit rejoint celui qui le recouvre le plus
    while len(groups) > len(chars):
        groups.sort(key=lambda g: (g[1] - g[0]) * (g[4] - g[3]))
        small = groups.pop(0)

        def ov(g):
            ox = max(0.0, min(g[1], small[1]) - max(g[0], small[0]))
            oy = max(0.0, min(g[4], small[4]) - max(g[3], small[3]))
            cx = abs((g[0] + g[1]) / 2 - (small[0] + small[1]) / 2)
            return ox * oy - 1e-3 * cx
        tgt = max(groups, key=ov)
        tgt[0], tgt[1] = min(tgt[0], small[0]), max(tgt[1], small[1])
        tgt[3], tgt[4] = min(tgt[3], small[3]), max(tgt[4], small[4])
        tgt[2].extend(small[2])
    groups.sort(key=lambda g: (g[0] + g[1]) / 2)
    if len(chars) != len(groups):
        print("WORD: %d glyphes pour %d groupes" % (len(chars), len(groups)))
    out = []
    for i, (x0, x1, comps_, _y0, _y1) in enumerate(groups):
        keep = set(f.index for comp in comps_ for f in comp)
        b2 = bm.copy()
        b2.faces.ensure_lookup_table()
        kill = [f for f in b2.faces if f.index not in keep]
        bmesh.ops.delete(b2, geom=kill, context="FACES")
        loose = [v for v in b2.verts if not v.link_faces]
        bmesh.ops.delete(b2, geom=loose, context="VERTS")
        xc = (x0 + x1) / 2.0
        for v in b2.verts:
            v.co.x -= xc
        m2 = bpy.data.meshes.new(name + "_%d" % i)
        b2.to_mesh(m2)
        b2.free()
        ch = chars[i] if i < len(chars) else "?"
        o = S.link(bpy.data.objects.new(name + "_" + ch, m2))
        out.append((ch, o, xc))
    bm.free()
    bpy.data.meshes.remove(me)
    return out


def face_side(ob, mats, nz=0.8, front_only=False):
    """Materiaux par normale : mats = (face, flanc[, dos]). Face : normale +Z (et le haut des arrondis)."""
    me = ob.data
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        if p.normal.z > nz:
            p.material_index = 0
        elif len(mats) > 2 and p.normal.z < -nz:
            p.material_index = 2
        else:
            p.material_index = 1
    S.smooth_all(ob)
    try:
        me.set_sharp_from_angle(angle=math.radians(50))
    except Exception:
        pass
    return ob


def front_z(ob):
    return max(v.co.z for v in ob.data.vertices)


def stand(ob, loc, rot_deg=(0.0, 0.0, 0.0)):
    """Dresse une lettre (plan XY, face +Z) dans le plan XZ face a -Y. rot_deg : (inclinaison avant, lacet, roulis)."""
    ob.location = loc
    rx, rz, ry = (math.radians(a) for a in rot_deg)
    ob.rotation_mode = "XYZ"
    M = Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(math.pi / 2 + rx, 4, "X")
    ob.rotation_euler = M.to_euler()
    return ob


def detail_root(letter, x, y, name="Detail"):
    """Repere colle sur la face d'une lettre : convention du module de style (plan XZ, face vers -Y)."""
    e = S.empty(name)
    e.parent = letter
    e.matrix_parent_inverse.identity()
    e.location = (x, y, front_z(letter) + 0.003)
    e.rotation_euler = (-math.pi / 2, 0, 0)
    return e


# ------------------------------------------------------------------ fracture de Voronoi (plan XY, prismes)
def fracture(ob, seeds, cut_mat, shrink=0.985, name=None):
    """Casse `ob` (maillage ferme, plan XY) en cellules de Voronoi 2D autour de `seeds` [(x, y)].
    La cassure recoit `cut_mat`. Renvoie [(objet, centre_local)] ; l'objet d'origine est supprime."""
    name = name or ob.name + "Morceau"
    mats = list(ob.data.materials) + [cut_mat]
    icut = len(mats) - 1
    out = []
    for i, si in enumerate(seeds):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for j, sj in enumerate(seeds):
            if i == j:
                continue
            mid = Vector(((si[0] + sj[0]) / 2.0, (si[1] + sj[1]) / 2.0, 0.0))
            n = Vector((sj[0] - si[0], sj[1] - si[1], 0.0)).normalized()
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            if not geom:
                break
            res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=mid, plane_no=n, clear_outer=True, dist=1e-6)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                fl = bmesh.ops.holes_fill(bm, edges=cut, sides=0)
                for f in fl["faces"]:
                    f.material_index = icut
        if len(bm.faces) < 4:
            bm.free()
            continue
        c = Vector((0, 0, 0))
        for v in bm.verts:
            c += v.co
        c /= len(bm.verts)
        for v in bm.verts:
            v.co = c + (v.co - c) * shrink
        me = bpy.data.meshes.new(name + "%d" % i)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = p.material_index != icut
        o = S.link(bpy.data.objects.new(name + "%d" % i, me))
        o.matrix_world = ob.matrix_world.copy()
        out.append((o, c))
    bpy.data.objects.remove(ob)
    return out


# ------------------------------------------------------------------ cadrage
def visible_points(exclude=()):
    """Coins des boites englobantes (evaluees : modificateurs et instances comprises) de tout ce qui se rend."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts, who = [], []
    for ob in bpy.context.scene.objects:
        if ob.type not in ("MESH", "CURVE", "FONT", "SURFACE", "META"):
            continue
        if ob.hide_render or ob.name in exclude or ob.get("noframe"):
            continue
        # maillages : boite evaluee (instances de Geometry Nodes comprises) ; courbes : la boite evaluee
        # d'une courbe biseautee deborde d'une unite dans Blender 5.2, on garde la boite d'origine
        ev = ob.evaluated_get(dg) if ob.type == "MESH" else ob
        M = ob.matrix_world
        for c in ev.bound_box:
            pts.append(M @ Vector(c))
            who.append(ob.name)
    visible_points.who = who
    return pts


def frame(cam, width=2800, margin=0.035, exclude=(), min_aspect=0.18, max_aspect=1.0):
    """Ajuste la focale, le decentrement et la hauteur d'image pour que tout le logo tienne dans le cadre."""
    sc = bpy.context.scene
    pts = visible_points(exclude)
    Mi = cam.matrix_world.inverted()
    tx, ty, nm = [], [], []
    for p, w in zip(pts, visible_points.who):
        q = Mi @ p
        if q.z > -1e-4:
            continue
        tx.append(q.x / -q.z)
        ty.append(q.y / -q.z)
        nm.append(w)
    for lab, arr in (("gauche", tx), ("bas", ty)):
        i0 = min(range(len(arr)), key=lambda i: arr[i])
        i1 = max(range(len(arr)), key=lambda i: arr[i])
        print("FRAME extremes", lab, nm[i0], round(arr[i0], 3), "|", nm[i1], round(arr[i1], 3))
    a0, a1, b0, b1 = min(tx), max(tx), min(ty), max(ty)
    dx, dy = a1 - a0, b1 - b0
    asp = max(min_aspect, min(max_aspect, dy / dx))
    sc.render.resolution_x = width
    sc.render.resolution_y = int(round(width * asp / 2.0)) * 2
    W, H = sc.render.resolution_x, sc.render.resolution_y
    k = (1.0 - 2 * margin) / max(dx, dy * W / H)
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.sensor_width = 36.0
    cam.data.lens = 36.0 * k
    cam.data.shift_x = -k * (a0 + a1) / 2.0
    cam.data.shift_y = -k * (b0 + b1) / 2.0
    # recentrage mesure (le decentrement vertical de Blender ne suit pas exactement le calcul ci-dessus)
    from bpy_extras.object_utils import world_to_camera_view

    def centre():
        bpy.context.view_layer.update()
        us, vs = [], []
        for p in pts:
            v = world_to_camera_view(sc, cam, p)
            if v.z > 0:
                us.append(v.x)
                vs.append(v.y)
        return (min(us) + max(us)) / 2.0, (min(vs) + max(vs)) / 2.0, max(us) - min(us), max(vs) - min(vs)

    for _ in range(3):
        cu, cv, du, dv = centre()
        sx0, sy0 = cam.data.shift_x, cam.data.shift_y
        cam.data.shift_x, cam.data.shift_y = sx0 + 0.01, sy0 + 0.01
        cu1, cv1, _, _ = centre()
        bx = (cu1 - cu) / 0.01
        by = (cv1 - cv) / 0.01
        cam.data.shift_x = sx0 + (0.5 - cu) / bx
        cam.data.shift_y = sy0 + (0.5 - cv) / by
    cu, cv, du, dv = centre()
    print("FRAME mesure centre %.3f %.3f etendue %.3f %.3f" % (cu, cv, du, dv))
    print("FRAME %dx%d lens %.1f shift %.3f %.3f (contenu %.3f x %.3f)" % (W, H, cam.data.lens, cam.data.shift_x, cam.data.shift_y, dx, dy))
    return W, H


def scr(cam, p):
    """Position d'ecran (0-1, origine en bas a gauche) d'un point du monde."""
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(bpy.context.scene, cam, Vector(p))
    return (round(v.x, 3), round(v.y, 3), round(v.z, 2))


# ------------------------------------------------------------------ rendu
def finish(path=None, glow=1.0, glow_r=0.012, width=2400, pad=0.05, extra=()):
    """Rend l'image RGBA et la passe d'emission, puis post.py : halo, recadrage, largeur finale."""
    sc = bpy.context.scene
    p = os.path.abspath(path or kit.out_path())
    stem = os.path.splitext(p)[0]
    d = os.path.dirname(p)
    os.makedirs(d, exist_ok=True)
    vl = bpy.context.view_layer
    vl.use_pass_emit = True
    g = bpy.data.node_groups.new("CompLogo", "CompositorNodeTree")
    sc.compositing_node_group = g
    rl = g.nodes.new("CompositorNodeRLayers")
    outn = g.nodes.new("NodeGroupOutput")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.links.new(rl.outputs["Image"], outn.inputs[0])
    fo = g.nodes.new("CompositorNodeOutputFile")
    fo.directory = d
    fo.file_name = os.path.basename(stem) + "_"
    fo.file_output_items.new("RGBA", "emit")
    fo.format.media_type = "IMAGE"
    fo.format.file_format = "PNG"
    fo.format.color_mode = "RGB"
    g.links.new(rl.outputs["Emission"], fo.inputs[0])
    raw = stem + "_raw.png"
    emitp = stem + "_emit.png"
    if A("dry", "0") == "1":
        print("DRY", p)
        return p
    kit.render(raw)
    cmd = [PY, POST, "logo", raw, emitp, p, "glow=%s" % A("glow", str(glow)), "glow_r=%s" % glow_r, "width=%d" % width,
           "pad=%s" % pad] + list(extra)
    print("POST", " ".join(cmd))
    subprocess.run(cmd, check=True)
    if A("keep", "0") != "1":
        for f in (raw, emitp):
            if os.path.exists(f):
                os.remove(f)
    import resource
    print("DONE PEAK RSS", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6), "MB")
    return p


# ------------------------------------------------------------------ petites pieces communes
def keycap_fly(label, pos, cam_pos, scale=6.0, kind="a", wu=1.0, seed=0, tilt=(0.25, 0.7), spin=0.6):
    """Touche qui s'envole, a l'echelle du logo, tournee a peu pres vers la camera (on lit sa legende)."""
    rr = random.Random(seed)
    k = S.keycap(label, wu=wu, kind=kind, name="Vol_" + label)
    pos = Vector(pos)
    toward = (Vector(cam_pos) - pos).normalized()
    ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
    zt = Matrix.Rotation(rr.uniform(*tilt), 3, ax) @ toward
    xh = Matrix.Rotation(rr.uniform(-spin, spin), 3, toward) @ Vector((1, 0, 0))
    k.matrix_world = S.frame_matrix(pos, xh, zt) @ Matrix.Scale(scale, 4)
    return k


def rrect_bm(bm, c, w, h, r, depth, seg=10, mat=0):
    """Prisme a section de rectangle arrondi dans le plan XZ (epaisseur selon Y), centre en c."""
    r = min(r, w / 2.0 - 1e-5, h / 2.0 - 1e-5)
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, 90.0), (-w / 2 + r, -h / 2 + r, 180.0), (w / 2 - r, -h / 2 + r, 270.0)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    yf, yb = c[1] - depth / 2.0, c[1] + depth / 2.0
    F = [bm.verts.new((c[0] + x, yf, c[2] + z)) for x, z in pts]
    B = [bm.verts.new((c[0] + x, yb, c[2] + z)) for x, z in pts]
    bm.faces.new(list(reversed(F))).material_index = mat
    bm.faces.new(B).material_index = mat
    n = len(pts)
    for k in range(n):
        bm.faces.new([F[k], F[(k + 1) % n], B[(k + 1) % n], B[k]]).material_index = mat
    return F, B


def pill(text, loc, cap=0.2, fill="red", ink="cloth", outline="ink", depth=0.05, rot=(0, 0, 0), name="Pastille", round_=1.0):
    """Pastille d'interface en volume (comme « -2 QI ») : gelule pleine a contour encre, lettres Fredoka.
    Plan XZ face a -Y."""
    root = S.empty(name, loc, rot=rot)
    t = S.text_obj(text, cap * cap_size(S.FREDOKA), S.flat(name + "Encre", S.HEX.get(ink, ink), 0.4), font=S.FREDOKA,
                   align="CENTER", alignv="CENTER", extrude=depth * 0.15, offset=cap * 0.02, name=name + "Txt", parent=root)
    t.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    w = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
    bpy.data.meshes.remove(me)
    W, H = w + cap * 1.3, cap * 2.0
    t.location = (0, -depth / 2 - depth * 0.15, 0.0)
    bm = bmesh.new()
    rrect_bm(bm, (0, depth * 0.1, 0), W + cap * 0.32, H + cap * 0.32, (H / 2 + cap * 0.16) * round_, depth, mat=0)
    o = S.mesh_obj(name + "Contour", bm, [S.flat(name + "ContourM", S.HEX.get(outline, outline), 0.5)])
    S.rounded(o, cap * 0.04, 2, 40)
    o.parent = root
    bm = bmesh.new()
    rrect_bm(bm, (0, -0.002, 0), W, H, H / 2 * round_, depth, mat=0)
    o = S.mesh_obj(name + "Fond", bm, [S.plastic(name + "FondM", fill, rough=0.32, yellow=0.0, grime=0.0, scratch=0.0, coat=0.7)])
    S.rounded(o, cap * 0.06, 3, 40)
    o.parent = root
    return root


# ------------------------------------------------------------------ images pour les ecrans cathodiques
import tempfile  # noqa: E402
CACHE = os.path.join(tempfile.gettempdir(), "fq_logo_b_cache")
os.makedirs(CACHE, exist_ok=True)


def screen_text_image(key, text, res=(480, 360), font=None, height=0.74, weight=0.06, cursor=False, dy=0.0, version="v2", stroke=0.0, clean=0, grow=0):
    """Pre-rendu d'un texte blanc sur fond noir (une lettre ou une ligne) pour S.crt_mat : height = hauteur des
    capitales en fraction de l'image, weight = epaississement (fraction de la taille). Mis en cache."""
    path = os.path.join(CACHE, "txt_%s_%dx%d_%s.png" % (key, res[0], res[1], version))
    if os.path.exists(path) and A("nocache", "0") != "1":
        return bpy.data.images.load(path, check_existing=True)
    font = font or S.MONO
    H = 10.0
    W = H * res[0] / res[1]
    size = height * H * cap_size(font)
    # mesure dans la scene principale (seule evaluee), puis passage dans la scene de pre-rendu
    m = S.emit("TxtBlanc", (1, 1, 1), 1.0)
    # stroke : graisse ajoutee par un biseau arrondi du contour (pas de pointes aux angles rentrants, contrairement a offset)
    t = S.text_obj(text, size, m, font=font, align="CENTER", alignv="CENTER", offset=weight * size, name="Txt_" + key, bevel=stroke * size)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    ys = [v.co.y for v in me.vertices]
    xs = [v.co.x for v in me.vertices]
    bpy.data.meshes.remove(me)
    bpy.context.scene.collection.objects.unlink(t)
    s = S._prepass_scene("PreTxt_" + key, res, samples=16)
    s.collection.objects.link(t)
    S._TARGET.append(s.collection)
    try:
        S._pre_cam(s, (0, 0, 10), (0, 0, 0), ortho=W)
        t.location = (-(min(xs) + max(xs)) / 2.0, dy * H - (min(ys) + max(ys)) / 2.0, 0)
        if cursor:
            bm = bmesh.new()
            x1 = max(xs) - (min(xs) + max(xs)) / 2.0
            S.bm_box(bm, (x1 + size * 0.42, -height * H / 2 + size * 0.05, 0), (size * 0.5, size * 0.11, 0.1), 0)
            S.mesh_obj("Curseur", bm, [m])
        s.render.filepath = path
        bpy.ops.render.render(write_still=True, scene=s.name)
    finally:
        S._TARGET.pop()
    if clean > 0 or grow > 0:
        _open_image(path, clean, grow)
    return bpy.data.images.load(path, check_existing=True)


def _open_image(path, r, grow=0):
    """Ouverture morphologique (erosion puis dilatation, disque de rayon r px) : efface les petites pointes que le
    remplissage des glyphes de Blender laisse aux jonctions (R de DejaVu Sans Mono)."""
    import numpy as np
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    a = px.reshape(h, w, 4)
    lum = a[..., :3].max(axis=2)
    offs = [(dx, dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if dx * dx + dy * dy <= r * r]

    def morph(x, fn):
        p = np.pad(x, r, mode="edge")
        out = None
        for dx, dy in offs:
            sh = p[r + dy:r + dy + h, r + dx:r + dx + w]
            out = sh.copy() if out is None else fn(out, sh)
        return out
    op = morph(morph(lum, np.minimum), np.maximum) if r > 0 else lum
    if grow > 0:
        r = grow
        offs = [(dx, dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if dx * dx + dy * dy <= r * r]
        op = morph(op, np.maximum)
    a[..., 0] = op
    a[..., 1] = op
    a[..., 2] = op
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


# ------------------------------------------------------------------ polices statiques (instances d'Inter, Fredoka en ttf)
def ttf(name):
    """Chemin d'une police statique du cache (Fredoka-Bold.ttf, InterDisplay-Black.ttf, InterDisplay-ExtraBold.ttf),
    creee au besoin par fonts_ttf.py (python3 systeme + fontTools)."""
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        subprocess.run([PY, os.path.join(HERE, "fonts_ttf.py"), CACHE], check=True)
    return path
