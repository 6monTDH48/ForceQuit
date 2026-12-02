# Pistes de logo de la direction A « Neon clinique » (FORCE QUIT, phase 5) : outils Blender communs.
# Une scene fait :
#   KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
#   sys.path.insert(0, os.path.join(KIT, "logo", "A_neon-clinique")); import logo_a as L
# L reexporte le module de style de la direction (L.S) et les lettrages dessines (L.G).
# Contenu : scene de logo sur fond transparent, lettres extrudees depuis les polygones de glyphs.py (reunion par
# booleen, materiaux face / tranche / arete), contre-plaque par dilatation (copies decalees, instanciees),
# fissures en courbes, rendu en deux passes (alpha + couleur sur noir) pour les matieres additives.
# Le halo, le recadrage, les apercus et le test en capsule sont faits hors de Blender par post.py (PIL).
import os
import sys
import math
import random

KIT_DIR = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
HERE = os.path.join(KIT_DIR, "logo", "A_neon-clinique")
for p_ in (os.path.join(KIT_DIR, "moodboard", "A_neon-clinique"), HERE, KIT_DIR):
    if p_ not in sys.path:
        sys.path.insert(0, p_)
import style as S  # noqa: E402
import glyphs as G  # noqa: E402
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = S.A
U = 0.04  # metres par unite de la grille des lettres (capitale = 10 unites = 40 cm, une vraie lettre d'enseigne)


def F(k, d):
    return float(A(k, d))


# ------------------------------------------------------------------ lettrages de la direction

# Piste 1 : signaletique large a chanfreins (enseigne d'entreprise du datacenter)
SIGNAL = G.Face(H=10, s=2.15, t=1.95, m=1.75, c=dict(bl=1.9, br=1.9, tr=1.9, tl=1.9), term=0.0,
                widths=dict(F=6.3, O=8.6, R=7.7, C=7.6, E=6.5, Q=8.6, U=7.9, T=7.4, A=8.2), track=1.15, space=3.6)
# Piste 4 : etroit, penche, coupes d'elan en haut a droite et en bas a gauche (la frappe)
FRAPPE = G.Face(H=10, s=2.4, t=2.15, m=1.9, c=dict(bl=2.3, br=0.0, tr=2.3, tl=0.0), term=1.0,
                widths=dict(F=5.4, O=6.6, R=6.4, C=6.1, E=5.5, Q=6.6, U=6.8, T=6.1, A=6.8), track=0.9, space=2.6, slant=11.0,
                q_tail=(2.6, 2.8, 0.95))


# ------------------------------------------------------------------ scene


def setup(res=(2400, 1200), samples=64, exposure=0.0, transparent=True, look="AgX - Punchy", world=(0.004, 0.006, 0.010)):
    sc = S.setup(samples=samples, exposure=exposure, look=look, res=res, vend=60.0, world=world)
    sc.render.film_transparent = transparent
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    sc.render.use_motion_blur = False
    return sc


def root(name="Logo", loc=(0, 0, 0)):
    """Repere du logo : le plan XY des lettres devient le plan XZ du monde, +Z local regarde vers -Y (la camera)."""
    r = S.empty(name, loc)
    r.rotation_euler = (math.radians(90), 0, 0)
    return r


def parent_keep(o, parent):
    o.parent = parent
    return o


# ------------------------------------------------------------------ du polygone au volume


def curve_obj(name, contours, depth, scale=U, z=0.0):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth * scale / 2.0
    cu.resolution_u = 1
    for c in contours:
        sp = cu.splines.new("POLY")
        sp.points.add(len(c) - 1)
        for i, (x, y) in enumerate(c):
            sp.points[i].co = (x * scale, y * scale, 0.0, 1.0)
        sp.use_cyclic_u = True
    ob = S.link(bpy.data.objects.new(name, cu))
    ob.location = (0, 0, z)
    return ob


def to_mesh(ob):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    name = ob.name
    loc = ob.location.copy()
    bpy.data.objects.remove(ob)
    o = S.link(bpy.data.objects.new(name, me))
    o.location = loc
    return o


def solid(name, parts, depth, scale=U, shift=(0.0, 0.0)):
    """Volume d'un glyphe : chaque partie extrudee, puis reunion (booleen exact) des parties qui se recouvrent."""
    objs = []
    for i, part in enumerate(parts):
        cs = [[(x + shift[0], y + shift[1]) for (x, y) in c] for c in part]
        objs.append(to_mesh(curve_obj("%s_%d" % (name, i), cs, depth, scale)))
    base = objs[0]
    for o in objs[1:]:
        md = base.modifiers.new("Union", "BOOLEAN")
        md.operation = "UNION"
        for solver in ("EXACT", "MANIFOLD", "FLOAT"):
            try:
                md.solver = solver
                break
            except Exception:
                continue
        md.object = o
        kit.apply_mods(base)
        bpy.data.objects.remove(o)
    base.name = name
    return base


def assign_by_normal(ob, mats, thr=0.7):
    """mats = [face, dos, tranche] : la face regarde +Z (la camera une fois le logo debout)."""
    me = ob.data
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        nz = p.normal.z
        p.material_index = 0 if nz > thr else (1 if nz < -thr else 2)
    return ob


def bevel(ob, width, segs=3, angle=30.0, mat=-1):
    md = S.bevel(ob, width, segs, angle, harden=True)
    md.material = mat
    return md


def letters(F_, text, depth, mats, bev=0.1, scale=U, center=True, parent=None, name="Lettre", only=None):
    """Construit le mot : renvoie (objets, mise en page, centre). Chaque lettre a son origine au centre de sa boite,
    ce qui permet de la faire basculer sur elle-meme (lettre arrachee)."""
    lay = G.layout(F_, text)
    x0, y0, x1, y1 = G.bbox([p for (_, p, _, _) in lay])
    cx, cy = ((x0 + x1) / 2.0, F_.H / 2.0) if center else (0.0, 0.0)
    objs = []
    for k, (ch, parts, x, W) in enumerate(lay):
        if only is not None and k not in only:
            objs.append(None)
            continue
        bx0, by0, bx1, by1 = G.bbox([parts])
        gc = ((bx0 + bx1) / 2.0, F_.H / 2.0)
        o = solid("%s_%s%d" % (name, ch, k), parts, depth, scale, shift=(-gc[0], -gc[1]))
        o.location = ((gc[0] - cx) * scale, (gc[1] - cy) * scale, 0.0)
        assign_by_normal(o, mats)
        if bev > 0:
            bevel(o, bev * scale, 3, 30.0, mat=3 if len(mats) > 3 else -1)
        if parent is not None:
            o.parent = parent
        o["glyph_center"] = (gc[0] - cx, gc[1] - cy)
        objs.append(o)
    return objs, lay, (cx, cy)


def bold_text_mesh(body, size, mat, font=None, bold=0.05, n=8, spacing=1.0, align="CENTER", name="TxtGras", square=False):
    """Texte gras sans artefact. La graisse « offset » de Blender croise les contours dans les angles rentrants (le R de
    DejaVu Sans Mono se troue a la jonction de la jambe) ; ici le texte maigre est recopie n fois en couronne de rayon
    size * bold (dilatation de Minkowski), copies coplanaires de meme matiere, fusionnees en un seul maillage.
    square=True : couronne carree (angles vifs, lettrage de plaque machine) au lieu de ronde."""
    t = S.text_mesh(body, size, mat, font=font or S.MONO, align=align, offset=0.0, spacing=spacing, name=name)
    r = size * bold
    if r > 0 and n > 0:
        me = t.data
        bm = bmesh.new()
        bm.from_mesh(me)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        for i in range(n):
            a = 2.0 * math.pi * i / n
            k = 1.0 / max(abs(math.cos(a)), abs(math.sin(a))) if square else 1.0
            d = bmesh.ops.duplicate(bm, geom=geom)
            vs = [e for e in d["geom"] if isinstance(e, bmesh.types.BMVert)]
            bmesh.ops.translate(bm, verts=vs, vec=(r * k * math.cos(a), r * k * math.sin(a), 0.0))
        bm.to_mesh(me)
        bm.free()
    return t


def silhouette(name, lay, center, depth, mat, scale=U, holes=False, extra=None):
    """Maillage plat de la silhouette des lettres (contours exterieurs seulement : les contre-formes sont pleines)."""
    cx, cy = center
    objs = []
    for (ch, parts, x, W) in lay:
        for k, part in enumerate(parts):
            cs = part if holes else [part[0]]
            cs = [[(px - cx, py - cy) for (px, py) in c] for c in cs]
            objs.append(to_mesh(curve_obj("%s_%s%d" % (name, ch, k), cs, depth, scale)))
    for c in extra or []:
        cs = [[(px - cx, py - cy) for (px, py) in c]]
        objs.append(to_mesh(curve_obj(name + "_x", cs, depth, scale)))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.material_index = 0
    return o


def dilate(proto, d, n=24, scale=U, name="Dilatation", z=0.0, parent=None):
    """Contre-plaque : n copies decalees de la silhouette sur un cercle de rayon d (somme de Minkowski par un
    polygone a n cotes), par instances Geometry Nodes. Les faces avant sont coplanaires et de meme matiere :
    l'ensemble se lit comme une seule plaque."""
    pts = [(0.0, 0.0, z)] + [(d * scale * math.cos(2 * math.pi * k / n), d * scale * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    o = kit.scatter(proto, pts, None, None, name=name)
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ materiaux propres aux logos


def m_emit_grad(name, col_lo, col_hi, s_lo, s_hi, axis=1, base=(0.02, 0.04, 0.06), rough=0.12, coat=1.0, power=1.0,
                impact=None):
    """Face lumineuse : emission en degrade dans la boite de l'objet (coordonnees Generated), vernis brillant
    pour accrocher les reflets. impact = (x, y, rayon, couleur, force) en coordonnees objet (metres) : point chaud."""
    m = S.newmat(name)
    g = S.G(m)
    b = g.principled()
    b.inputs["Base Color"].default_value = tuple(base) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    gen = g.node("ShaderNodeTexCoord").outputs["Generated"]
    gx, gy, gz = g.sep(gen)
    t = [gx, gy, gz][axis]
    if power != 1.0:
        t = g.m("POWER", t, power)
    col = g.mixc(t, col_lo, col_hi)
    st = g.mixf(t, s_lo, s_hi)
    if impact is not None:
        ix, iy, ir, icol, istr = impact
        ox, oy, oz = g.sep(g.obj())
        dx = g.m("SUBTRACT", ox, ix)
        dy = g.m("SUBTRACT", oy, iy)
        dist = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", dx, dx), g.m("MULTIPLY", dy, dy)))
        f = g.m("POWER", g.m("SUBTRACT", 1.0, g.m("DIVIDE", dist, ir), clamp=True), 2.0)
        col = g.mixc(f, col, icol)
        st = g.m("ADD", st, g.m("MULTIPLY", f, istr))
    g.put(b.inputs["Emission Color"], col)
    g.put(b.inputs["Emission Strength"], st)
    return m


def world_camera_black():
    """Pour la passe « couleur sur noir » : la camera voit un monde noir, l'eclairage du monde ne change pas."""
    w = bpy.context.scene.world
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    src = out.inputs["Surface"].links[0].from_socket
    lp = nt.nodes.new("ShaderNodeLightPath")
    bk = nt.nodes.new("ShaderNodeBackground")
    bk.inputs["Color"].default_value = (0, 0, 0, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(src, mx.inputs[1])
    nt.links.new(bk.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])


def render_logo(path, two_pass=False):
    """Passe A : fond transparent (alpha des matieres opaques). Passe B (two_pass) : meme image sur noir, qui garde
    la lumiere des matieres additives (hologramme) ; post.py fusionne les deux. Sorties : path et <path>_noir.png."""
    sc = bpy.context.scene
    sc.render.film_transparent = True
    S.render(path)
    if two_pass:
        world_camera_black()
        sc.render.film_transparent = False
        sc.render.image_settings.color_mode = "RGB"
        S.render(os.path.splitext(path)[0] + "_noir.png")


# ------------------------------------------------------------------ fissures


def crack_objects(lines, z, mats, near=1.6, width=0.055, scale=U, parent=None, name="Fissure"):
    """lines : polylignes (x, y, distance au point d'impact) en unites de grille. Les troncons proches du point
    d'impact (distance < near) vont dans la courbe chaude, les autres dans la froide. width : demi-epaisseur."""
    hot, cold = [], []
    for pl in lines:
        run, run_hot = [pl[0]], None
        for a, b in zip(pl[:-1], pl[1:]):
            h = (a[2] + b[2]) / 2.0 < near
            if run_hot is None or h == run_hot:
                run.append(b)
                run_hot = h
            else:
                (hot if run_hot else cold).append(run)
                run, run_hot = [a, b], h
        if len(run) > 1:
            (hot if run_hot else cold).append(run)
    out = []
    for lst, m, nm in ((hot, mats[0], name + "Chaude"), (cold, mats[1], name + "Froide")):
        if not lst:
            continue
        sp = [[(x * scale, y * scale, z, 1.0) for (x, y, d) in run] for run in lst]
        o = S.multi_curve(nm, sp, width * scale, m, parent=parent, res=0)
        out.append(o)
    return out


def standoff(loc, r, h, mat, parent=None, axis_z=True, name="Entretoise"):
    o = kit.cylinder(loc=loc, r=r, depth=h, material=mat, verts=16, name=name)
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ etincelles a l'echelle


def sparks(P, axis, normal, scale=1.0, n=120, cone=50.0, reach=0.7, seed=77, frac=0.7, hot=18.0, warm=9.0, ntrails=0, thick=1.0,
           length=1.0, grav=0.22, name="Etincelles", col_hot=(1.0, 0.62, 0.26), col_warm=(1.0, 0.28, 0.02)):
    """Gerbe d'etincelles ambrees, comme S.sparks (batonnets emissifs orientes selon la vitesse, coeur clair et braise
    ambre), mais toutes les longueurs multipliees par scale : utilisable sur un objet de quelques centimetres.
    En Unity : particules en Stretched Billboard, couleur HDR, additives."""
    P, axis, normal = Vector(P), Vector(axis).normalized(), Vector(normal).normalized()
    m_hot = S.emis(name + "Coeur", col_hot, hot)
    m_warm = S.emis(name + "Braise", col_warm, warm)
    p_hot = kit.cylinder(r=1.0, depth=1.0, material=m_hot, verts=6, smooth=False, name=name + "ProtoC")
    p_warm = kit.cylinder(r=1.0, depth=1.0, material=m_warm, verts=6, smooth=False, name=name + "ProtoB")
    rr = random.Random(seed)
    sets = {"hot": ([], [], []), "warm": ([], [], [])}
    half = math.radians(cone) / 2
    side = normal.orthogonal().normalized()
    up = normal.cross(side).normalized()
    for i in range(n):
        if rr.random() < frac:
            d = S.in_cone(axis, half, rr)
            dist = (0.02 + reach * rr.random() ** 1.25) * scale
        else:
            d = (normal * rr.uniform(0.2, 0.8) + side * rr.uniform(-1, 1) + up * rr.uniform(-0.6, 0.9)).normalized()
            dist = (0.015 + 0.55 * reach * rr.random() ** 1.6) * scale
        pos = P + d * dist + Vector((0, 0, -grav * dist * dist / max(scale, 1e-6)))
        vel = (d + Vector((0, 0, -0.45 * dist / max(scale, 1e-6)))).normalized()
        ln = (0.025 + 0.12 * rr.random()) * (1.15 - min(1.0, dist / max(reach * scale, 1e-6))) * length * scale
        r = (0.0009 + 0.0011 * rr.random()) * thick * scale
        key = "hot" if dist < 0.14 * reach * scale / 0.7 or rr.random() < 0.08 else "warm"
        q = vel.to_track_quat("Z", "Y").to_euler()
        sets[key][0].append(tuple(pos))
        sets[key][1].append((q.x, q.y, q.z))
        sets[key][2].append((r, r, max(0.008 * scale, ln)))
    for key, proto, nm in (("hot", p_hot, "C"), ("warm", p_warm, "B")):
        if sets[key][0]:
            kit.scatter(proto, *sets[key], name=name + nm)
        else:
            kit.hide(proto)
    trails = []
    for i in range(ntrails):
        d = S.in_cone(axis, half * 1.1, rr)
        v0 = rr.uniform(2.2, 4.5) * reach / 0.7
        t0 = rr.uniform(0.02, 0.12)
        t1 = t0 + rr.uniform(0.04, 0.1)
        pts_ = []
        for k in range(10):
            t = t0 + (t1 - t0) * k / 9.0
            pp = P + (d * v0 * t + Vector((0, 0, -4.0 * t * t))) * scale
            pts_.append((pp.x, pp.y, pp.z, 0.3 + 0.7 * k / 9.0))
        trails.append(pts_)
    if trails:
        S.multi_curve(name + "Trainees", trails, 0.0013 * thick * scale, m_warm)
