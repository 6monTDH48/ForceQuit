# FORCE QUIT - direction B « Beige 1998 » - piste de logo 3 : la banniere d'imprimante matricielle.
# Glyphes matriciels dessines pour le logo (aucune police) et papier listing en shader :
#   - titre : lettres de 8 x 10 gros pixels, chaque gros pixel imprime en 2 x 2 points ;
#   - sous-titre : lettres de 5 x 7 points (meme taille de point que le titre) ;
#   - papier a bandes vertes, trous d'entrainement transparents, pointilles de pliage, verso sans encre,
#     bout dechire. Le texte est lu dans une petite image-masque (1 pixel = 1 point) : c'est ce que ferait un
#     Shader Graph dans Unity (masque en filtrage « Point » + points procéduraux).
import math
import random
import bpy
import bmesh
from mathutils import Vector

# ------------------------------------------------------------------ glyphes du titre (8 colonnes x 10 rangees)
BIG = {
    "F": ["########", "########", "##......", "##......", "######..", "######..", "##......", "##......", "##......", "##......"],
    "O": [".######.", "########", "##....##", "##....##", "##....##", "##....##", "##....##", "##....##", "########", ".######."],
    "R": ["#######.", "########", "##....##", "##....##", "########", "#######.", "##..##..", "##...##.", "##....##", "##....##"],
    "C": [".#######", "########", "##......", "##......", "##......", "##......", "##......", "##......", "########", ".#######"],
    "E": ["########", "########", "##......", "##......", "######..", "######..", "##......", "##......", "########", "########"],
    "Q": [".######..", "########.", "##....##.", "##....##.", "##....##.", "##....##.", "##..####.", "##...###.", "#########", ".#######.", "......##.", "........."],
    "U": ["##....##", "##....##", "##....##", "##....##", "##....##", "##....##", "##....##", "##....##", "########", ".######."],
    "I": ["######", "######", "..##..", "..##..", "..##..", "..##..", "..##..", "..##..", "######", "######"],
    "T": ["########", "########", "...##...", "...##...", "...##...", "...##...", "...##...", "...##...", "...##...", "...##..."],
    " ": ["......."] * 10,
}
# ------------------------------------------------------------------ glyphes du sous-titre (5 x 7)
SMALL = {
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "'": [".#", ".#", "#.", "..", "..", "..", ".."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def layout_big(text, gap=2):
    """Colonnes de gros pixels du titre : liste de colonnes (chacune = liste de 10 booleens, haut en premier),
    plus la ligne de base (rangee 10) ; le Q descend sous la ligne."""
    cols = []
    for i, ch in enumerate(text):
        g = BIG[ch]
        w = len(g[0])
        for c in range(w):
            cols.append([(g[r][c] == "#") if r < len(g) else False for r in range(12)])
        if i < len(text) - 1 and ch != " " and text[i + 1] != " ":
            for _ in range(gap):
                cols.append([False] * 12)
    return cols


def layout_small(text, gap=1):
    cols = []
    for i, ch in enumerate(text):
        g = SMALL[ch]
        w = len(g[0])
        for c in range(w):
            cols.append([g[r][c] == "#" for r in range(7)])
        if i < len(text) - 1:
            for _ in range(gap):
                cols.append([False] * 7)
    return cols


def mask_image(name, title, sub, sub_shift=0, sub_y0=0, gap_rows=3):
    """Image-masque a la resolution des points : x = colonne le long du papier, y = rangee en travers (0 = bord bas).
    R = encre du titre (chaque gros pixel = 2 x 2 points), G = encre du sous-titre (5 x 7 points).
    Du bas vers le haut : sous-titre (7 rangees), gap_rows, jambage du Q (4 rangees), titre (20 rangees).
    Renvoie (image, NX, NY, colonne de debut du titre, longueur du titre en points)."""
    tc = layout_big(title)
    sc_ = layout_small(sub)
    ntx = len(tc) * 2
    nsx = len(sc_)
    NX = max(ntx, nsx + 2 * abs(sub_shift)) + 2
    base = sub_y0 + 7 + gap_rows + 4
    NY = base + 20
    px = [0.0] * (NX * NY * 4)
    t0 = (NX - ntx) // 2
    s0 = (NX - nsx) // 2 + sub_shift

    def put(x, y, ch, v=1.0):
        if 0 <= x < NX and 0 <= y < NY:
            px[(y * NX + x) * 4 + ch] = v

    for ci, col in enumerate(tc):
        for r in range(12):
            if col[r]:
                yb = base + (9 - r) * 2
                for dx in (0, 1):
                    for dy in (0, 1):
                        put(t0 + ci * 2 + dx, yb + dy, 0)
    for ci, col in enumerate(sc_):
        for r in range(7):
            if col[r]:
                put(s0 + ci, sub_y0 + (6 - r), 1)
    for i in range(NX * NY):
        px[i * 4 + 3] = 1.0
    img = bpy.data.images.new(name, NX, NY, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px)
    img.pack()
    return img, NX, NY, t0, ntx


def paper_material(S, name, mask, NX, NY, d, Wp, v0, u0, v_end, seed=0.0, ink="#1F1C19", ink2="#D7263D", dot_r=0.6, band_w=0.045):
    """Papier listing imprime. UV : u en travers (0-1), v le long (metres). Le masque est cale pour que la colonne 0
    commence a v0 et la rangee 0 a u0 (metres), un point tous les d metres."""
    m = S.new_mat(name)
    g = S.G(m)
    out = g.out()
    b = g.bsdf()
    uvv = g.uv()
    u, v, _ = g.sep(uvv)
    um = g.m("MULTIPLY", u, Wp)
    # grille des points
    fx = g.m("DIVIDE", g.m("SUBTRACT", v, v0), d)
    fy = g.m("DIVIDE", g.m("SUBTRACT", um, u0), d)
    gx = g.m("FLOOR", fx)
    gy = g.m("FLOOR", fy)
    tex = g.node("ShaderNodeTexImage", image=mask, interpolation="Closest", extension="CLIP")
    g.link(g.comb(g.m("DIVIDE", g.m("ADD", gx, 0.5), NX), g.m("DIVIDE", g.m("ADD", gy, 0.5), NY), 0.0), tex.inputs["Vector"])
    sep = g.node("ShaderNodeSeparateColor")
    g.link(tex.outputs["Color"], sep.inputs[0])
    t_on = sep.outputs[0]
    s_on = sep.outputs[1]
    lx = g.m("SUBTRACT", g.m("FRACT", fx), 0.5)
    ly = g.m("SUBTRACT", g.m("FRACT", fy), 0.5)
    rr = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", lx, lx), g.m("MULTIPLY", ly, ly)))
    # point d'encre : bord doux, un peu de bavure, densite variable (usure du ruban, frappe inegale)
    jit = g.wn(g.comb(gx, gy, seed))
    rad = g.m("ADD", dot_r, g.m("MULTIPLY", jit, 0.05))
    t_ = g.m("DIVIDE", g.m("SUBTRACT", rad, rr), 0.1, clamp=True)
    dot = g.m("MULTIPLY", g.m("MULTIPLY", t_, t_), g.m("SUBTRACT", 3.0, g.m("MULTIPLY", t_, 2.0)))
    wear = g.m("ADD", 0.86, g.m("MULTIPLY", g.noise(g.comb(v, um, seed), scale=4.0, detail=3.0), 0.25))
    dens = g.m("MINIMUM", 1.0, g.m("MULTIPLY", wear, g.m("ADD", 0.9, g.m("MULTIPLY", jit, 0.12))))
    k_t = g.m("MULTIPLY", g.m("MULTIPLY", t_on, dot), dens)
    k_s = g.m("MULTIPLY", g.m("MULTIPLY", s_on, dot), dens)
    # papier : bandes vertes d'un demi-pouce, pointilles de pliage tous les 11 pouces, marges perforees
    band = g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", v, 2 * band_w)), 0.5)
    margin = g.m("MAXIMUM", g.m("LESS_THAN", u, 0.065), g.m("GREATER_THAN", u, 0.935))
    paper = g.mixc(g.m("MULTIPLY", band, g.m("SUBTRACT", 1.0, margin)), S.lin("#F4F2E9"), S.lin("#C5E2B8"))
    fold = g.m("MULTIPLY", g.smooth(g.m("ABSOLUTE", g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", v, 0.2794)), 0.5)), 0.4985, 0.5),
               g.m("GREATER_THAN", g.m("FRACT", g.m("DIVIDE", um, 0.006)), 0.45))
    paper = g.mixc(g.m("MULTIPLY", fold, 0.35), paper, S.lin("#8F9488"))
    # verso : pas d'encre, papier un peu plus gris
    geo = g.node("ShaderNodeNewGeometry")
    back = geo.outputs["Backfacing"]
    front = g.m("SUBTRACT", 1.0, back)
    col = g.mixc(g.m("MULTIPLY", k_t, front), paper, S.lin(ink))
    col = g.mixc(g.m("MULTIPLY", k_s, front), col, S.lin(ink2))
    col = g.mixc(g.m("MULTIPLY", back, 0.25), col, S.lin("#B9B6AA"))
    g.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = 0.82
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Specular IOR Level"].default_value = 0.25
    # trous d'entrainement (un demi-pouce) et bout dechire : transparents
    hu = g.m("SUBTRACT", g.m("ABSOLUTE", g.m("SUBTRACT", u, 0.5)), 0.5 - 0.032)
    hv = g.m("SUBTRACT", g.m("FRACT", g.m("DIVIDE", v, 0.0127)), 0.5)
    hr = g.m("SQRT", g.m("ADD", g.m("MULTIPLY", g.m("MULTIPLY", hu, Wp / 0.0127), g.m("MULTIPLY", hu, Wp / 0.0127)), g.m("MULTIPLY", hv, hv)))
    hole = g.smooth(hr, 0.21, 0.19)
    tear = g.m("ADD", v_end, g.m("MULTIPLY", g.m("SUBTRACT", g.noise(g.comb(um, 0.0, 3.0), scale=60.0, detail=4.0), 0.5), 0.05))
    cut = g.m("GREATER_THAN", v, tear)
    alpha = g.m("SUBTRACT", 1.0, g.m("MAXIMUM", hole, cut), clamp=True)
    tr = g.node("ShaderNodeBsdfTransparent")
    mx = g.node("ShaderNodeMixShader")
    g.link(alpha, mx.inputs[0])
    g.link(tr.outputs[0], mx.inputs[1])
    g.link(b.outputs[0], mx.inputs[2])
    g.link(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "DITHERED"
    m.use_backface_culling = False
    return m


def ribbon_mesh(name, ctrl, widths_dir, Wp, step=0.008):
    """Ruban de papier : axe central par Catmull-Rom (ctrl), direction de la largeur interpolee (widths_dir) et
    orthogonalisee. UV : u en travers (0 = bord bas), v = abscisse curviligne (m). Renvoie (objet, longueur)."""
    import style as S
    P = [Vector(p) for p in ctrl]
    dense = S.catmull(P, 40)
    pts = S.resample(dense, step)
    # direction de la largeur aux points de controle -> abscisse de chaque point de controle sur la courbe dense
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    ctrl_s = []
    for c in P:
        j = min(range(len(pts)), key=lambda k: (pts[k] - c).length)
        ctrl_s.append(cum[j])
    Wd = [Vector(w).normalized() for w in widths_dir]

    def wdir(s):
        if s <= ctrl_s[0]:
            return Wd[0]
        for k in range(len(ctrl_s) - 1):
            if ctrl_s[k] <= s <= ctrl_s[k + 1]:
                t = (s - ctrl_s[k]) / max(1e-6, ctrl_s[k + 1] - ctrl_s[k])
                t = t * t * (3 - 2 * t)
                return (Wd[k] * (1 - t) + Wd[k + 1] * t).normalized()
        return Wd[-1]

    verts, faces, uvs = [], [], []
    n = len(pts)
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        W = wdir(cum[i])
        W = (W - T * W.dot(T)).normalized()
        for k, sgn in enumerate((-0.5, 0.5)):
            verts.append(tuple(pts[i] + W * (sgn * Wp)))
            uvs.append((k * 1.0, cum[i]))
    for i in range(n - 1):
        faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    ob = S.link(bpy.data.objects.new(name, me))
    return ob, cum[-1], pts, cum
