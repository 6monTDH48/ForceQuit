# FORCE QUIT - pistes de logo de la direction C « BD saturée »
# Module commun des pistes (logo_1.py ... logo_4.py). Il s'appuie sur le style des planches
# (Tools/Blender/moodboard/C_bd-saturee/style.py : aplats, trame, bord coloré, encre) et ajoute ce qu'il faut à un logo :
#   - lettres en volume construites à la main depuis le contour de la police (face, flancs lissés, arrière) ;
#   - contour d'encre des lettres sans Solidify : une coque « de Minkowski » (un prisme par arête du contour et
#     un cylindre par coin saillant, normales retournées, faces arrière seules). Aucun pic dans les creux,
#     aucun éventail de triangles, épaisseur exacte. Même principe qu'une coque inversée dans Unity ;
#   - liserés d'autocollant (blanc, encre, ombre portée) : silhouette réelle du logo projetée depuis la caméra
#     sur un plan arrière, grossie par union de disques et de rectangles (somme de Minkowski) ;
#   - cadrage automatique : fond transparent au rapport du logo (mode=logo, ~2400 px de large), ou logo placé dans
#     une zone d'une image 1920 x 1080 sur un fond de la direction (mode=apercu).
# Repère : le logo est construit dans le plan XY, face vers +Z ; la caméra regarde vers -Z, le haut de l'image est +Y.
# Tout ce qui sort d'ici s'exporte tel quel (maillages scriptés) ; les liserés se refont en sprite ou en maillage plat.
import os
import sys
import math
import random

KIT = os.environ.get("FQ_KIT_DIR", "/Users/simonpaterlo/Downloads/Jeu Claude/ForceQuit/Tools/Blender")
for _p in (KIT, os.path.join(KIT, "moodboard", "C_bd-saturee")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import style as st  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

A = st.A
MODE = A("mode", "logo")
APERCU = MODE == "apercu"
FREDOKA = st.FREDOKA
OUT = st.kit.out_path()
SKIP = set()          # objets exclus du cadrage (fond, décor d'aperçu)
INFO = {}             # lettre -> données du glyphe (contours, triangles, profondeur)
_GCACHE = {}


# ------------------------------------------------------------------ scène
def setup(samples=32, logo_w=2400):
    res = (1920, 1080) if APERCU else (logo_w, logo_w // 2)
    sc = st.setup(samples=int(A("samples", str(samples))), res=res)
    sc.render.film_transparent = not APERCU
    sc.render.image_settings.color_mode = "RGB" if APERCU else "RGBA"
    sc.render.image_settings.color_depth = "8"
    return sc


def front_camera(dist=40.0, lens=70.0):
    cam = st.camera((0.0, 0.0, dist), (0.0, 0.0, 0.0), lens=lens)
    cam.data.clip_end = 5000.0
    cam.data.clip_start = dist * 0.2     # précision de profondeur pour les aplats superposés
    return cam


def lights(key=(0.42, -0.5, -0.76), rim=(1.0, 0.35, -0.45), rim_c="jaune", rim_w=0.6, shadow=False):
    """Clé en haut à gauche, un peu de face ; bord coloré à droite (calculé dans le shader)."""
    st.key_light(key, shadow=shadow, angle=0.5)
    st.rim_light(rim, rim_c, width=rim_w)


# ------------------------------------------------------------------ matériaux propres au logo
def face_mat(name, top, bottom=None, split=-0.12, glint=None):
    """Face de lettre en aplat (pas de trame, pas d'ombre) : couleur haute, couleur basse sous `split`
    (y local de la lettre, en mètres), et option `glint` = (pente, y0, épaisseur) : un reflet blanc franc en biais."""
    key = "BDLF_" + name
    if key in st._MATS:
        return st._MATS[key]
    m = bpy.data.materials.new(key)
    nb = st.NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    tc = nb.n("ShaderNodeTexCoord")
    ox, oy, oz = nb.sep(tc.outputs["Object"])
    c_top = tuple(st.lin(st.col(top))) + (1,)
    c = c_top
    if bottom is not None:
        c = nb.mix(nb.m("LESS_THAN", oy, split), c_top, tuple(st.lin(st.col(bottom))) + (1,))
    if glint is not None:
        k, y0, th = glint
        d = nb.m("SUBTRACT", nb.m("ADD", oy, nb.m("MULTIPLY", ox, k)), y0)
        band = nb.m("MULTIPLY", nb.m("GREATER_THAN", d, 0.0), nb.m("LESS_THAN", d, th))
        c = nb.mix(band, c, tuple(st.lin(st.col("blanc"))) + (1,))
    em = nb.n("ShaderNodeEmission")
    nb.put(em.inputs["Color"], c)
    st._no_cast(m, nb, em.outputs[0], out)
    st._MATS[key] = m
    return m


def side_mat(name, c, shade=None, deep=None, bias=0.06, rim=1.0, dots=1.0):
    """Flanc des lettres : toon trois tons + trame, bord coloré ; ne projette pas d'ombre."""
    return st.toon(name, c, shade=shade, deep=deep, rim=rim, bias=bias, dots=dots, cast=False)


# ------------------------------------------------------------------ texte : courbes de police
def _font(font):
    return bpy.data.fonts.load(font or FREDOKA, check_existing=True)


def _curve_mesh(cu, name):
    tmp = st.link(bpy.data.objects.new(name + "_c", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    return me


def _text_curve(body, size, font, extrude=0.0, offset=0.0, shear=0.0, spacing=1.0, bevel_d=0.0, res=8):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = body
    cu.font = _font(font)
    cu.size = size
    cu.extrude = extrude
    cu.offset = offset
    cu.shear = shear
    cu.space_character = spacing
    cu.bevel_depth = bevel_d
    cu.bevel_resolution = 2
    cu.align_x = "LEFT"
    cu.align_y = "BOTTOM_BASELINE"
    cu.resolution_u = res
    return cu


def _maxx(body, size, font, offset, shear, spacing):
    me = _curve_mesh(_text_curve(body, size, font, 0.0, offset, shear, spacing), "mes")
    mx = max((v.co.x for v in me.vertices), default=0.0)
    bpy.data.meshes.remove(me)
    return mx


def layout(text, size=1.0, font=None, offset=0.0, shear=0.0, spacing=1.0):
    """Position de chasse de chaque caractère, crénage de la police compris (mesuré par préfixes)."""
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            out.append((ch, None))
            continue
        x = _maxx(text[:i + 1], size, font, offset, shear, spacing) - _maxx(ch, size, font, offset, shear, spacing)
        out.append((ch, x))
    return out


def _turn(p0, p1, p2):
    """Angle de virage signé au point p1 (positif = virage à gauche)."""
    e0 = (p1[0] - p0[0], p1[1] - p0[1])
    e1 = (p2[0] - p1[0], p2[1] - p1[1])
    l0 = math.hypot(*e0)
    l1 = math.hypot(*e1)
    if l0 < 1e-12 or l1 < 1e-12:
        return 0.0
    return math.atan2((e0[0] * e1[1] - e0[1] * e1[0]) / (l0 * l1), (e0[0] * e1[0] + e0[1] * e1[1]) / (l0 * l1))


def glyph_data(body, size=1.0, font=None, offset=0.0, shear=0.0, res=8, spacing=1.0):
    """Remplissage de la police (triangles) et contours orientés matière à gauche, en 2D.
    Renvoie dict(verts=[(x, y)], tris=[(i, j, k)], loops=[[i, ...]], c=(cx, cy)) ; c = centre de la boîte."""
    key = (body, round(size, 6), font, round(offset, 6), round(shear, 6), res, round(spacing, 4))
    if key in _GCACHE:
        return _GCACHE[key]
    me = _curve_mesh(_text_curve(body, size, font, 0.0, offset, shear, spacing, 0.0, res), "glyphe")
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6 * size)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    verts = [(v.co.x, v.co.y) for v in bm.verts]
    tris, nxt = [], {}
    for f in bm.faces:
        vs = [v.index for v in f.verts]
        tris.append(tuple(vs))
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]
            e = bm.edges.get((bm.verts[a], bm.verts[b]))
            if e is not None and len(e.link_faces) == 1:
                nxt[a] = b
    loops, seen = [], set()
    for s in list(nxt.keys()):
        if s in seen:
            continue
        loop, v = [], s
        while v in nxt and v not in seen:
            seen.add(v)
            loop.append(v)
            v = nxt[v]
        if len(loop) >= 3:
            loops.append(loop)
    bm.free()
    xs = [p[0] for p in verts]
    ys = [p[1] for p in verts]
    gd = dict(verts=verts, tris=tris, loops=loops, c=((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
    _GCACHE[key] = gd
    return gd


def poly_data(pts):
    """Même structure que glyph_data pour un polygone simple (morceau de lettre cassée, panneau, bouton)."""
    pts = st.ccw([tuple(p) for p in pts])
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], 0.0)) for p in pts]
    f = bm.faces.new(vs)
    f.normal_update()       # sans normale, l'oreille-coupe projette mal : un polygone concave est rempli comme son enveloppe
    res = bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bm.verts.index_update()
    tris = []
    for t in res["faces"]:
        t.normal_update()
        if t.normal.z < 0:
            t.normal_flip()
        tris.append(tuple(v.index for v in t.verts))
    bm.free()
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return dict(verts=pts, tris=tris, loops=[list(range(len(pts)))], c=((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))


def _loops_xy(gd, c):
    V = gd["verts"]
    return [[(V[i][0] - c[0], V[i][1] - c[1]) for i in loop] for loop in gd["loops"]]


# ------------------------------------------------------------------ volumes
def extrude_obj(gd, depth, mats, name="Volume", parent=None, sharp=38.0, center=True, back_mat=None):
    """Volume extrudé depuis un glyphe ou un polygone : face avant en z = 0 (mats[0]), arrière en z = -depth,
    flancs (mats[1]) lissés sauf aux coins vifs (> `sharp` degrés). Origine au centre de la boîte du contour."""
    c = gd["c"] if center else (0.0, 0.0)
    V = gd["verts"]
    bm = bmesh.new()
    F = [bm.verts.new((x - c[0], y - c[1], 0.0)) for x, y in V]
    B = [bm.verts.new((x - c[0], y - c[1], -depth)) for x, y in V]
    for t in gd["tris"]:
        f = bm.faces.new([F[i] for i in t])
        f.material_index = 0
        f.smooth = False
        f = bm.faces.new([B[i] for i in reversed(t)])
        f.material_index = 2 if back_mat is not None else 0
        f.smooth = False
    for P in _loops_xy(gd, c):
        n = len(P)
        fin, fout, bin_, bout = [], [], [], []
        for i in range(n):
            x, y = P[i]
            a = bm.verts.new((x, y, 0.0))
            b = bm.verts.new((x, y, -depth))
            if abs(_turn(P[i - 1], P[i], P[(i + 1) % n])) > math.radians(sharp):
                a2 = bm.verts.new((x, y, 0.0))
                b2 = bm.verts.new((x, y, -depth))
            else:
                a2, b2 = a, b
            fin.append(a)
            bin_.append(b)
            fout.append(a2)
            bout.append(b2)
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((fout[i], bout[i], bin_[j], fin[j]))
            f.material_index = 1
            f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in list(mats) + ([back_mat] if back_mat is not None else []):
        me.materials.append(m)
    o = st.link(bpy.data.objects.new(name, me))
    if parent is not None:
        o.parent = parent
    INFO[o.name] = dict(gd=gd, c=c, depth=depth)
    return o


def _sdf(gd, w, step):
    """Distance signée exacte au contour (négative dedans), sur une grille qui déborde de w + 4 pas."""
    import numpy as np
    V = np.array(gd["verts"], dtype=np.float64)
    S = []
    for loop in gd["loops"]:
        idx = np.array(loop)
        S.append(np.hstack([V[idx], V[np.roll(idx, -1)]]))
    S = np.vstack(S)
    lo = V.min(0) - (w + 4 * step)
    hi = V.max(0) + (w + 4 * step)
    xs = lo[0] + step * np.arange(int(np.ceil((hi[0] - lo[0]) / step)) + 1)
    ys = lo[1] + step * np.arange(int(np.ceil((hi[1] - lo[1]) / step)) + 1)
    X, Y = np.meshgrid(xs, ys)
    px = X.reshape(-1, 1)
    py = Y.reshape(-1, 1)
    dmin = np.full(px.shape[0], np.inf)
    par = np.zeros(px.shape[0], dtype=np.int64)
    for k in range(0, S.shape[0], 24):
        s = S[k:k + 24]
        ax, ay, bx, by = s[:, 0], s[:, 1], s[:, 2], s[:, 3]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy + 1e-30
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0.0, 1.0)
        qx = ax + t * dx - px
        qy = ay + t * dy - py
        dmin = np.minimum(dmin, (qx * qx + qy * qy).min(1))
        cond = (ay > py) != (by > py)
        xint = ax + (py - ay) * dx / np.where(np.abs(dy) < 1e-30, 1e-30, dy)
        par += (cond & (px < xint)).sum(1)
    d = np.sqrt(dmin)
    F = np.where(par % 2 == 1, -d, d).reshape(Y.shape)
    return F, xs, ys


def _march(F, xs, ys, level):
    """Carrés marchants : contours fermés de {F < level}, intérieur à gauche (extérieurs trigo, trous horaires)."""
    import numpy as np
    ins = (F < level).astype(np.int64)
    idx = ins[:-1, :-1] + 2 * ins[:-1, 1:] + 4 * ins[1:, 1:] + 8 * ins[1:, :-1]
    js, is_ = np.nonzero((idx > 0) & (idx < 15))
    table = {1: [(0, 3)], 2: [(1, 0)], 4: [(2, 1)], 8: [(3, 2)], 14: [(3, 0)], 13: [(0, 1)], 11: [(1, 2)], 7: [(2, 3)],
             3: [(1, 3)], 12: [(3, 1)], 6: [(2, 0)], 9: [(0, 2)]}
    nxt = {}
    for j, i in zip(js.tolist(), is_.tolist()):
        c = int(idx[j, i])
        E = (("h", i, j), ("v", i + 1, j), ("h", i, j + 1), ("v", i, j))
        if c in (5, 10):
            mid = (F[j, i] + F[j, i + 1] + F[j + 1, i + 1] + F[j + 1, i]) / 4.0 < level
            if c == 5:
                pairs = [(0, 1), (2, 3)] if mid else [(0, 3), (2, 1)]
            else:
                pairs = [(3, 0), (1, 2)] if mid else [(1, 0), (3, 2)]
        else:
            pairs = table[c]
        for a, b in pairs:
            nxt[E[a]] = E[b]

    def pt(e):
        kind, i, j = e
        if kind == "h":
            fa, fb = F[j, i], F[j, i + 1]
            t = (level - fa) / (fb - fa)
            return (xs[i] + t * (xs[i + 1] - xs[i]), ys[j])
        fa, fb = F[j, i], F[j + 1, i]
        t = (level - fa) / (fb - fa)
        return (xs[i], ys[j] + t * (ys[j + 1] - ys[j]))
    loops, seen = [], set()
    for s in list(nxt.keys()):
        if s in seen:
            continue
        loop, e = [], s
        while e in nxt and e not in seen:
            seen.add(e)
            loop.append(pt(e))
            e = nxt[e]
        if len(loop) >= 3:
            loops.append(loop)
    return loops


def _simplify(loop, tol):
    """Retire les points presque alignés (écart < tol) d'un contour fermé."""
    out = []
    n = len(loop)
    for i in range(n):
        p0 = out[-1] if out else loop[i - 1]
        p1 = loop[i]
        p2 = loop[(i + 1) % n]
        dx, dy = p2[0] - p0[0], p2[1] - p0[1]
        L = math.hypot(dx, dy)
        if L > 1e-12 and abs((p1[0] - p0[0]) * dy - (p1[1] - p0[1]) * dx) / L < tol:
            continue
        out.append(p1)
    return out if len(out) >= 3 else loop


_OCACHE = {}


def offset_loops(gd, w, step=None):
    """Contours exacts de la somme de Minkowski glyphe + disque de rayon w (coins ronds, creux propres, trous qui
    se referment s'ils sont trop petits). Distance exacte sur grille, puis carrés marchants. Repère de la police."""
    V = gd["verts"]
    span = max(max(p[0] for p in V) - min(p[0] for p in V), max(p[1] for p in V) - min(p[1] for p in V))
    step = step or max(span / 260.0, w / 9.0)
    key = (id(gd), round(w, 6), round(step, 7))
    if key not in _OCACHE:
        F, xs, ys = _sdf(gd, w, step)
        _OCACHE[key] = [_simplify(lp, step * 0.04) for lp in _march(F, xs, ys, w)]
    return _OCACHE[key]


def _fill_loops(loops, name="remplissage"):
    """Triangule une région à trous (contours fermés) par le remplissage des courbes 2D de Blender."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    for lp in loops:
        sp = cu.splines.new("POLY")
        sp.points.add(len(lp) - 1)
        for i, p in enumerate(lp):
            sp.points[i].co = (p[0], p[1], 0.0, 1.0)
        sp.use_cyclic_u = True
    me = _curve_mesh(cu, name)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    tris = []
    for f in bm.faces:
        f.normal_update()
        vs = [tuple(v.co[:2]) for v in f.verts]
        if f.normal.z < 0:
            vs.reverse()
        tris.append(vs)
    bm.free()
    return tris


def ink_shell(obj, w, color="encre", eps=None, name=None, step=None):
    """Contour d'encre d'un volume fait par extrude_obj : un seul solide, le glyphe grossi de w (somme de Minkowski
    exacte), de z = -profondeur - w à z = -eps, faces retournées, faces arrière seules (coque inversée propre).
    Rien ne dépasse devant la face : aucune pointe dans les creux, aucun éventail, épaisseur exacte partout.
    L'objet suit la lettre (enfant, même repère)."""
    inf = INFO[obj.name]
    depth, c = inf["depth"], inf["c"]
    eps = eps if eps is not None else 0.003 + 0.02 * w
    z0, z1 = -depth - w, -eps
    loops = [[(x - c[0], y - c[1]) for x, y in lp] for lp in offset_loops(inf["gd"], w, step)]
    bm = bmesh.new()
    for lp in loops:
        n = len(lp)
        top = [bm.verts.new((x, y, z1)) for x, y in lp]
        bot = [bm.verts.new((x, y, z0)) for x, y in lp]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((top[i], bot[i], bot[j], top[j]))
    for t in _fill_loops(loops):
        bm.faces.new([bm.verts.new((x, y, z1)) for x, y in t])
        bm.faces.new([bm.verts.new((x, y, z0)) for x, y in reversed(t)])
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new((name or obj.name) + "_encre")
    bm.to_mesh(me)
    bm.free()
    mat = st.INK() if color == "encre" else st.ink_mat(color, name="BD_Contour_%s" % color, fog=0.0)
    me.materials.append(mat)
    sh = st.link(bpy.data.objects.new((name or obj.name) + "_encre", me))
    sh.parent = obj
    sh.visible_shadow = False
    return sh


def ink_flat(obj, w, z=None, color="encre", name=None):
    """Contour d'encre posé à plat dans le repère de la lettre (à la cote z locale, par défaut l'arrière du volume) :
    pour des lettres posées sur une surface (bouton, panneau), où une coque inversée ne peut pas dessiner sur le support."""
    inf = INFO[obj.name]
    c = inf["c"]
    z = -inf["depth"] if z is None else z
    loops = [[(x - c[0], y - c[1]) for x, y in lp] for lp in offset_loops(inf["gd"], w)]
    bm = bmesh.new()
    for t in _fill_loops(loops):
        bm.faces.new([bm.verts.new((x, y, z)) for x, y in t])
    me = bpy.data.meshes.new((name or obj.name) + "_encre_plat")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(st.flat("encre_plat_" + str(color), color))
    o = st.link(bpy.data.objects.new((name or obj.name) + "_encre_plat", me))
    o.parent = obj
    o.visible_shadow = False
    return o


def gd_from_loops(loops):
    """Données de forme (comme glyph_data) depuis des contours fermés orientés matière à gauche."""
    verts, idx, L_ = [], {}, []

    def key(p):
        return (round(p[0], 5), round(p[1], 5))
    for lp in loops:
        ids = []
        for p in lp:
            k = key(p)
            if k not in idx:
                idx[k] = len(verts)
                verts.append((p[0], p[1]))
            ids.append(idx[k])
        L_.append(ids)
    tris = []
    for t in _fill_loops(loops):
        tt = [idx.get(key(p)) for p in t]
        if None not in tt and len(set(tt)) == 3:
            tris.append(tuple(tt))
    xs = [p[0] for p in verts]
    ys = [p[1] for p in verts]
    return dict(verts=verts, tris=tris, loops=L_, c=((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))


def trim_glyph(gd, frac):
    """Coupe net un glyphe à droite (x > xmin + frac * largeur) : ouvre l'œil d'un C que le contour d'encre
    refermerait (sinon, en petit, le C se lit G). Intersection exacte par champ de distance, puis carrés marchants."""
    import numpy as np
    V = gd["verts"]
    xs = [p[0] for p in V]
    ys = [p[1] for p in V]
    xc = min(xs) + frac * (max(xs) - min(xs))
    step = max(max(xs) - min(xs), max(ys) - min(ys)) / 320.0
    F, gx, gy = _sdf(gd, 0.0, step)
    F2 = np.maximum(F, gx[None, :] - xc)
    loops = [_simplify(lp, step * 0.04) for lp in _march(F2, gx, gy, 0.0)]
    return gd_from_loops(loops)


def glyph(ch, size=1.0, font=None, depth=0.2, mats=None, offset=0.0, shear=0.0, name=None, parent=None, ink=None,
          back_mat=None, cut=None):
    """Une lettre en volume (face mats[0], flancs mats[1]) ; origine au centre de sa boîte, face avant en z = 0.
    cut : fraction de largeur au-delà de laquelle le glyphe est coupé net (voir trim_glyph).
    Renvoie (objet, centre du glyphe dans le repère de la police)."""
    gd = glyph_data(ch, size, font, offset, shear)
    if cut is not None:
        gd0 = gd
        gd = trim_glyph(gd, cut)
        gd["c"] = gd0["c"]
    mats = mats or (st.flat("encre_txt", "encre"), st.flat("encre_txt", "encre"))
    o = extrude_obj(gd, depth, mats, name=name or ("L_" + ch), parent=parent, back_mat=back_mat)
    if ink:
        ink_shell(o, ink)
    return o, Vector((gd["c"][0], gd["c"][1], 0.0))


def word(text, size=1.0, font=None, depth=0.2, mats=None, offset=0.0, shear=0.0, spacing=1.0, kern=None,
         parent=None, name="Mot", align="CENTER", ink=None, cuts=None):
    """Mot en lettres séparées, ligne de base en y = 0, centré en x (align CENTER) ou commençant en x = 0.
    kern : décalages supplémentaires par caractère (en unités de taille) ; cuts : {caractère: fraction} (trim_glyph).
    Renvoie (racine, lettres, largeur)."""
    root = st.empty(name, parent=parent)
    lay = layout(text, size, font, offset, shear, spacing)
    letters = []
    extra = 0.0
    for i, (ch, x) in enumerate(lay):
        if kern and i < len(kern):
            extra += kern[i] * size
        if ch == " " or x is None:
            continue
        o, c = glyph(ch, size, font, depth, mats, offset, shear, name="L_%s_%d" % (ch, i), parent=root, ink=ink,
                     cut=(cuts or {}).get(ch))
        o.location = (x + extra + c.x, c.y, 0.0)
        letters.append(o)
    bpy.context.view_layer.update()
    x0 = min(o.location.x - o.dimensions.x / 2 for o in letters)
    x1 = max(o.location.x + o.dimensions.x / 2 for o in letters)
    if align == "CENTER":
        for o in letters:
            o.location.x -= (x0 + x1) / 2
    return root, letters, x1 - x0


def flat_text(body, size, mat, font=None, offset=0.0, shear=0.0, spacing=1.0, z=0.0, parent=None, name="TexteAplat",
              align="CENTER"):
    """Texte plat (aplat sans épaisseur) : légendes, sous-titres."""
    cu = _text_curve(body, size, font, 0.0, offset, shear, spacing)
    cu.align_x = align
    me = _curve_mesh(cu, name)
    me.materials.append(mat)
    o = st.link(bpy.data.objects.new(name, me))
    o.location = (0, 0, z)
    if parent is not None:
        o.parent = parent
    return o


def center_text(o):
    """Recentre un texte plat sur son origine (boîte des sommets)."""
    xs = [v.co.x for v in o.data.vertices]
    ys = [v.co.y for v in o.data.vertices]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    o.data.transform(Matrix.Translation((-cx, -cy, 0.0)))
    return max(xs) - min(xs), max(ys) - min(ys)


# ------------------------------------------------------------------ contours d'objets quelconques
def hull(obj, w, c="encre"):
    """Coque inversée (Solidify) pour les maillages lisses et fermés (touches, têtes, câbles)."""
    return st.ink(obj, w=w, c=None if c == "encre" else c, fog=1.0 if c == "encre" else 0.0)


# ------------------------------------------------------------------ liserés d'autocollant (silhouette projetée)
def _cam_frame():
    cam = st.S["cam"]
    bpy.context.view_layer.update()
    return cam.matrix_world.copy(), cam.matrix_world.inverted()


def _project(Minv, p):
    q = Minv @ p
    d = max(1e-6, -q.z)
    return (q.x / d, q.y / d), d


def _hull2d(pts):
    pts = sorted(set((round(p[0], 7), round(p[1], 7)) for p in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def silhouette(objs):
    """Silhouette 2D (coordonnées tangentes x/-z, y/-z de la caméra) d'objets du logo.
    Volumes d'extrude_obj : faces avant et arrière exactes ; autres maillages : enveloppe convexe de chaque objet.
    Renvoie (triangles, segments, profondeur max)."""
    M, Minv = _cam_frame()
    dg = bpy.context.evaluated_depsgraph_get()
    tris, segs = [], []
    dmax = 0.0
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        inf = INFO.get(o.name)
        if inf is not None:
            gd, c, depth = inf["gd"], inf["c"], inf["depth"]
            V = gd["verts"]
            for z in (0.0, -depth):
                P = []
                for x, y in V:
                    t, d = _project(Minv, mw @ Vector((x - c[0], y - c[1], z)))
                    P.append(t)
                    dmax = max(dmax, d)
                for t in gd["tris"]:
                    tris.append(tuple(P[i] for i in t))
                for loop in gd["loops"]:
                    n = len(loop)
                    for i in range(n):
                        segs.append((P[loop[i]], P[loop[(i + 1) % n]]))
            continue
        oe = o.evaluated_get(dg)
        try:
            me = oe.to_mesh()
        except Exception:
            continue
        if me is None:
            continue
        P = []
        mwe = oe.matrix_world
        for v in me.vertices:
            t, d = _project(Minv, mwe @ v.co)
            P.append(t)
            dmax = max(dmax, d)
        oe.to_mesh_clear()
        H = _hull2d(P)
        if len(H) < 3:
            continue
        for i in range(1, len(H) - 1):
            tris.append((H[0], H[i], H[i + 1]))
        for i in range(len(H)):
            segs.append((H[i], H[(i + 1) % len(H)]))
    return tris, segs, dmax


def sticker(objs, layers, gap=0.25, segs_n=14, shadow=None, name="Autocollant", ref=None, fill=()):
    """Liserés plats derrière le logo, d'après sa silhouette vue de la caméra.
    layers = [(rayon, couleur), ...] du plus fin au plus large ; rayon en mètres à la distance du logo (`ref`).
    shadow = (dx, dy, couleur) : ombre portée de la dernière couche, décalée en mètres (x droite, y haut).
    fill : objets dont l'enveloppe convexe est ajoutée à la silhouette. Pour un C : sans elle, le milieu de l'œil,
    à plus d'un rayon de la lettre, laisse voir la couche d'encre du dessous, qui referme l'œil (le C se lit G).
    Chaque couche est une union de triangles, de rectangles et de disques posée sur un plan face caméra."""
    tris, segs, dmax = silhouette(objs)
    for o in fill:
        H = _hull2d([p for t in silhouette([o])[0] for p in t])
        for i in range(1, len(H) - 1):
            tris.append((H[0], H[i], H[i + 1]))
        for i in range(len(H)):
            segs.append((H[i], H[(i + 1) % len(H)]))
    M, Minv = _cam_frame()
    ref = ref or (M.translation.length if ref is None else ref)
    made = []
    specs = list(layers)
    if shadow is not None:
        specs.append((layers[-1][0], shadow[2], (shadow[0], shadow[1])))
    for k, spec in enumerate(specs):
        R, colr = spec[0], spec[1]
        off = spec[2] if len(spec) > 2 else (0.0, 0.0)
        r = R / ref
        ox, oy = off[0] / ref, off[1] / ref
        D = dmax + gap * (k + 1)
        bm = bmesh.new()

        def V(t):
            return bm.verts.new(M @ Vector(((t[0] + ox) * D, (t[1] + oy) * D, -D)))

        for t in tris:
            try:
                bm.faces.new([V(p) for p in t])
            except ValueError:
                pass
        if r > 0:
            circ = [(r * math.cos(2 * math.pi * i / segs_n), r * math.sin(2 * math.pi * i / segs_n)) for i in range(segs_n)]
            pts = set()
            for a, b in segs:
                dx, dy = b[0] - a[0], b[1] - a[1]
                L = math.hypot(dx, dy)
                if L > 1e-12:
                    nx, ny = -dy / L * r, dx / L * r
                    bm.faces.new([V((a[0] + nx, a[1] + ny)), V((a[0] - nx, a[1] - ny)), V((b[0] - nx, b[1] - ny)), V((b[0] + nx, b[1] + ny))])
                pts.add((round(a[0], 8), round(a[1], 8)))
            for p in pts:
                bm.faces.new([V((p[0] + x, p[1] + y)) for x, y in circ])
        me = bpy.data.meshes.new("%s_%d" % (name, k))
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = False
        me.materials.append(st.flat("stk_" + str(colr), colr))
        o = st.link(bpy.data.objects.new("%s_%d" % (name, k), me))
        o.visible_shadow = False
        made.append(o)
    return made


# ------------------------------------------------------------------ formes plates encrées
def inked(name, pts, fill, w=0.05, z=0.0, parent=None, ink_c="encre", stack=None, dz=0.004):
    """Aplat + contours plats empilés (polygones décalés posés derrière). stack = [(w, couleur), ...]."""
    stack = stack or [(w, ink_c)]
    a = st.shape(name, pts, st.flat("f_" + str(fill), fill), z=z, parent=parent)
    acc = 0.0
    for k, (ww, cc) in enumerate(stack):
        acc += ww
        st.shape("%s_k%d" % (name, k), st.offset_poly(pts, acc), st.flat("f_" + str(cc), cc), z=z - dz * (k + 1), parent=parent)
    return a


def burst(n=16, r1=1.0, r0=0.62, sx=1.0, sy=0.6, jitter=0.25, seed=1, rot=0.0):
    """Éclat d'impact : étoile irrégulière (rayons alternés), étirée en x/y."""
    return st.star_pts(n, r1, r0, jitter=jitter, seed=seed, rot=rot, sx=sx, sy=sy)


def shard2d(seed, r=1.0, n=None):
    rnd = random.Random(seed)
    n = n or rnd.choice((3, 4, 4, 5))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.35, 0.35)
        rr = r * rnd.uniform(0.55, 1.0) * (1.5 if i == 0 else 1.0)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return st.ccw(pts)


def chunk(name, pts, depth, face, side, w, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Éclat en volume (morceau de lettre, de panneau) avec son contour d'encre."""
    o = extrude_obj(poly_data(pts), depth, (face, side), name=name, parent=parent)
    o.location = loc
    o.rotation_euler = tuple(math.radians(v) for v in rot)
    ink_shell(o, w)
    return o


# ------------------------------------------------------------------ cadrage
def _visible(objs=None):
    objs = objs if objs is not None else bpy.context.scene.objects
    return [o for o in objs if o.type in ("MESH", "FONT", "CURVE") and not o.hide_render and o.name not in SKIP]


def tangent_bbox(objs=None):
    """Boîte englobante du logo dans le plan de l'image (coordonnées x/-z, y/-z de la caméra)."""
    cam = st.S["cam"]
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in _visible(objs):
        oe = o.evaluated_get(dg)
        try:
            me = oe.to_mesh()
        except Exception:
            continue
        if me is None:
            continue
        Mx = inv @ oe.matrix_world
        for v in me.vertices:
            p = Mx @ v.co
            if p.z < -1e-6:
                xs.append(p.x / -p.z)
                ys.append(p.y / -p.z)
        oe.to_mesh_clear()
    return min(xs), max(xs), min(ys), max(ys)


def fit_logo(margin=0.03, width=2400, objs=None):
    """Mode logo : la caméra serre le logo, l'image prend son rapport (marge égale tout autour)."""
    cam = st.S["cam"]
    sc = st.S["sc"]
    tx0, tx1, ty0, ty1 = tangent_bbox(objs)
    Mg = margin * (tx1 - tx0)
    wt = (tx1 - tx0) + 2 * Mg
    ht = (ty1 - ty0) + 2 * Mg
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.lens = cam.data.sensor_width / wt
    cam.data.shift_x = ((tx0 + tx1) / 2) / wt
    cam.data.shift_y = ((ty0 + ty1) / 2) / wt
    sc.render.resolution_x = int(width)
    sc.render.resolution_y = int(round(width * ht / wt / 2.0)) * 2
    st.set_look()
    print("FIT logo %d x %d" % (sc.render.resolution_x, sc.render.resolution_y))
    return sc.render.resolution_x, sc.render.resolution_y


def fit_apercu(box=(0.1, 0.18, 0.9, 0.86), objs=None):
    """Mode aperçu : le logo tient dans box = (x0, y0, x1, y1), fractions de l'image 1920 x 1080 (origine en bas à gauche)."""
    cam = st.S["cam"]
    sc = st.S["sc"]
    asp = sc.render.resolution_y / float(sc.render.resolution_x)
    tx0, tx1, ty0, ty1 = tangent_bbox(objs)
    bw, bh = box[2] - box[0], box[3] - box[1]
    Wt = max((tx1 - tx0) / bw, (ty1 - ty0) / (bh * asp))
    Ht = Wt * asp
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    left = cx - ((box[0] + box[2]) / 2) * Wt
    bottom = cy - ((box[1] + box[3]) / 2) * Ht
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.lens = cam.data.sensor_width / Wt
    cam.data.shift_x = (left + Wt / 2) / Wt
    cam.data.shift_y = (bottom + Ht / 2) / Wt
    st.set_look()


def fit(margin=0.03, box=(0.1, 0.18, 0.9, 0.86), objs=None):
    if APERCU:
        fit_apercu(box, objs)
    else:
        fit_logo(margin, width=int(A("width", "2400")), objs=objs)


# ------------------------------------------------------------------ fonds de la direction (mode aperçu)
def backdrop(c1="bleu", c2=None, kind="flat", center=(0.5, 0.5), n=24, cells=60.0, bands=None):
    o = st.backdrop(c1, c2, kind=kind, center=center, n=n, cells=cells, bands=bands)
    o.scale = (o.scale.x * 4.0, o.scale.y * 4.0, 1.0)
    SKIP.add(o.name)
    return o


def plate(path, depth=3000.0):
    """Fond d'aperçu : une image 1920 x 1080 (rendue par une scène de fond) plaquée en coordonnées d'écran,
    pixel pour pixel, sur un grand plan derrière le logo. Couleurs exactes (vue Standard, émission pure)."""
    cam = st.S["cam"]
    img = bpy.data.images.load(path, check_existing=True)
    m = bpy.data.materials.new("BD_Plaque")
    nb = st.NB(m.node_tree)
    out = nb.n("ShaderNodeOutputMaterial")
    tc = nb.n("ShaderNodeTexCoord")
    tx = nb.n("ShaderNodeTexImage")
    tx.image = img
    tx.interpolation = "Linear"
    tx.extension = "EXTEND"
    nb.L(tc.outputs["Window"], tx.inputs["Vector"])
    em = nb.n("ShaderNodeEmission")
    nb.L(tx.outputs["Color"], em.inputs["Color"])
    nb.L(em.outputs[0], out.inputs["Surface"])
    C, X, Y, Z = st.cam_axes()
    tanh = cam.data.sensor_width / 2.0 / cam.data.lens
    W = 2 * depth * tanh * 6.0
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    o = bpy.context.object
    o.name = "Plaque"
    o.matrix_world = st.frame_matrix(C - Z * depth, X, Z) @ Matrix.Diagonal((W, W, 1, 1))
    o.data.materials.append(m)
    o.visible_shadow = False
    SKIP.add(o.name)
    return o


def skip(*objs):
    for o in objs:
        if o is None:
            continue
        SKIP.add(o.name)
        for ch in o.children_recursive:
            SKIP.add(ch.name)


def world_pt(root, x, y, z=0.0):
    bpy.context.view_layer.update()
    return root.matrix_world @ Vector((x, y, z))


# ------------------------------------------------------------------ fin
def finish(bloom=0.0):
    st.post(bloom=bloom)
    st.render(OUT)


def screen_pt(sx, sy, depth):
    """Point du monde à la position d'écran (sx, sy) (fractions, origine en bas à gauche), à `depth` mètres."""
    return st.from_screen(sx, sy, depth)


def screen_poly(name, pts, color, depth=600.0):
    """Aplat de décor d'aperçu dessiné en coordonnées d'écran (fractions, origine en bas à gauche), à `depth` mètres.
    Exclu du cadrage. À appeler après fit()."""
    bm = bmesh.new()
    vs = [bm.verts.new(st.from_screen(sx, sy, depth)) for sx, sy in pts]
    try:
        f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    except ValueError:
        pass
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(st.flat("ecr_" + str(color), color))
    o = st.link(bpy.data.objects.new(name, me))
    o.visible_shadow = False
    SKIP.add(o.name)
    return o


def screen_disc(name, cx, cy, r, color, depth=600.0, n=28):
    asp = st.S["sc"].render.resolution_x / float(st.S["sc"].render.resolution_y)
    return screen_poly(name, [(cx + r * math.cos(2 * math.pi * i / n), cy + r * asp * math.sin(2 * math.pi * i / n)) for i in range(n)],
                       color, depth)


def skyline(seed=3, horizon=0.2, depth=600.0, towers=((0.07, 0.09, 0.23), (0.165, 0.068, 0.18), (0.865, 0.085, 0.22), (0.95, 0.062, 0.16))):
    """Vallée de datacenters au crépuscule (planche 05) : halls bas aux fenêtres allumées, tours de refroidissement
    qui fument, en aplats découpés sur les bandes du ciel."""
    rnd = random.Random(seed)
    x = -0.02
    k = 0
    while x < 1.02:
        w = rnd.uniform(0.05, 0.11)
        h = rnd.uniform(0.035, 0.1)
        screen_poly("hall%d" % k, [(x, horizon - 0.01), (x + w, horizon - 0.01), (x + w, horizon + h), (x, horizon + h)], "#1B1F3B", depth)
        for r_ in range(int(h / 0.022)):
            for c_ in range(int(w / 0.012)):
                if rnd.random() < 0.55:
                    cx = x + 0.007 + c_ * 0.012
                    cy = horizon + 0.012 + r_ * 0.022
                    col = rnd.choice(("cyan", "cyan", "jaune", "#8EE8FF"))
                    screen_poly("led", [(cx, cy), (cx + 0.005, cy), (cx + 0.005, cy + 0.006), (cx, cy + 0.006)], col, depth - 1.0)
        x += w + rnd.uniform(0.0, 0.015)
        k += 1
    for i, (tx, tw, th) in enumerate(towers):
        prof = []
        for j in range(13):
            t = j / 12.0
            if t < 0.7:
                hw = 0.31 * tw + (0.5 * tw - 0.31 * tw) * ((0.7 - t) / 0.7) ** 2
            else:
                hw = 0.31 * tw + (0.36 * tw - 0.31 * tw) * ((t - 0.7) / 0.3) ** 2
            prof.append((hw, horizon - 0.01 + th * t))
        pts = [(tx - p[0], p[1]) for p in prof] + [(tx + p[0], p[1]) for p in reversed(prof)]
        screen_poly("tour%d" % i, pts, "#273277", depth + 2.0)
        top = horizon - 0.01 + th
        for j, (dx, dy, r) in enumerate(((-0.002, 0.018, 0.018), (-0.022, 0.04, 0.022), (-0.048, 0.058, 0.025), (0.012, 0.045, 0.016),
                                         (-0.075, 0.075, 0.02))):
            screen_disc("fumee_encre", tx + dx, top + dy, r + 0.004, "encre", depth + 1.5)
            screen_disc("fumee", tx + dx, top + dy, r, "blanc", depth + 1.0 - 0.01 * j)
