# Lettrages dessines pour les pistes de logo de la direction A « Neon clinique » (FORCE QUIT, phase 5).
# Python pur (aucun import de Blender) : le meme module sert aux scenes Blender et aux apercus 2D faits avec PIL.
# Unite : la grille du dessin de lettre (capitale = 10 unites). Polygones (x, y), contour exterieur dans le sens
# trigonometrique, contre-formes (trous) dans l'autre sens. Un glyphe = une liste de parties ; une partie = une liste
# de contours (le premier exterieur, les suivants trous). Les parties d'un meme glyphe se recouvrent (queue du Q) :
# elles sont reunies en 3D par un booleen, et en 2D en les peignant l'une apres l'autre.
import math
import random

SQ2 = math.sqrt(2.0)

# ------------------------------------------------------------------ polygones


def dedupe(pts, eps=1e-6):
    out = []
    for p in pts:
        p = (float(p[0]), float(p[1]))
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < eps and abs(out[0][1] - out[-1][1]) < eps:
        out.pop()
    return out


def area(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def orient(pts, ccw=True):
    pts = dedupe(pts)
    return pts if (area(pts) > 0) == ccw else pts[::-1]


def crect(x0, y0, x1, y1, bl=0.0, br=0.0, tr=0.0, tl=0.0):
    """Rectangle aux coins chanfreines a 45 degres (bas-gauche, bas-droit, haut-droit, haut-gauche)."""
    p = []
    p += [(x0, y0 + bl), (x0 + bl, y0)] if bl > 0 else [(x0, y0)]
    p += [(x1 - br, y0), (x1, y0 + br)] if br > 0 else [(x1, y0)]
    p += [(x1, y1 - tr), (x1 - tr, y1)] if tr > 0 else [(x1, y1)]
    p += [(x0 + tl, y1), (x0, y1 - tl)] if tl > 0 else [(x0, y1)]
    return orient(p)


def offset(pts, d, miter=3.0):
    """Decale un contour de d vers sa droite (exterieur pour un contour trigonometrique, interieur de la matiere pour
    un trou oriente dans l'autre sens) : la matiere grossit de d partout. Onglets bornes a miter * d."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(*e1) or 1.0
        l2 = math.hypot(*e2) or 1.0
        n1 = (e1[1] / l1, -e1[0] / l1)
        n2 = (e2[1] / l2, -e2[0] / l2)
        k = 1.0 + n1[0] * n2[0] + n1[1] * n2[1]
        if k < 1e-6:
            mx, my = n1
            s = d
        else:
            mx, my = (n1[0] + n2[0]) / k, (n1[1] + n2[1]) / k
            s = d
            ml = math.hypot(mx, my)
            if ml > miter:
                mx, my = mx / ml * miter, my / ml * miter
        out.append((p1[0] + mx * s, p1[1] + my * s))
    return out


def offset_part(part, d):
    """Grossit une partie (contour + trous) de d ; un trou qui se retourne disparait."""
    # contour trigonometrique : sa droite est l'exterieur ; trou horaire : sa droite est l'interieur du trou.
    # Decaler de +d vers la droite grossit donc la matiere dans les deux cas.
    res = []
    for k, c in enumerate(part):
        o = offset(c, d)
        if k > 0 and (area(o) > 0 or abs(area(o)) < 0.05 * abs(area(c))):
            continue
        res.append(o)
    return res


def shear(pts, k, y0=0.0):
    return [(x + (y - y0) * k, y) for (x, y) in pts]


def move(pts, dx, dy, sx=1.0, sy=None):
    sy = sx if sy is None else sy
    return [(x * sx + dx, y * sy + dy) for (x, y) in pts]


def bbox(parts_list):
    xs, ys = [], []
    for parts in parts_list:
        for part in parts:
            for c in part:
                for (x, y) in c:
                    xs.append(x)
                    ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def pip(pt, poly):
    x, y = pt
    ins = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if xi > x:
                ins = not ins
    return ins


def inside(pt, parts):
    for part in parts:
        c = sum(1 for poly in part if pip(pt, poly))
        if c % 2 == 1:
            return True
    return False


# ------------------------------------------------------------------ dessin de lettre a chanfreins


class Face:
    """Un lettrage a fut epais. c : chanfreins des coins exterieurs ; term : part du chanfrein appliquee aux
    terminaisons (bouts de futs et de barres) ; slant : inclinaison (degres)."""

    def __init__(self, H=10.0, s=2.1, t=1.9, m=1.7, c=None, term=0.0, widths=None, track=1.2, space=3.4, slant=0.0,
                 mid=0.25, kern=None, q_tail=(3.4, 2.4, 1.0), r_leg=0.36, a_roof=1.5):
        self.H, self.s, self.t, self.m = H, s, t, m
        self.c = dict(bl=1.9, br=1.9, tr=1.9, tl=1.9) if c is None else c
        self.term = term
        self.widths = widths or {}
        self.track, self.space = track, space
        self.slant = slant
        self.mid = mid
        self.kern = kern or {}
        self.q_tail = q_tail
        self.r_leg = r_leg
        self.a_roof = a_roof

    def ci(self, c, h=None):
        """Chanfrein interieur qui garde l'epaisseur du trait dans le coin."""
        h = self.t if h is None else h
        return max(0.0, c - (self.s + h) * (1.0 - 1.0 / SQ2))

    def tc(self, c, stroke):
        return min(c, stroke * 0.55) * self.term

    def yb(self):
        return (self.H - self.m) / 2.0 + self.mid


def _O(F, W):
    H, s, t, c = F.H, F.s, F.t, F.c
    out = crect(0, 0, W, H, c["bl"], c["br"], c["tr"], c["tl"])
    hole = crect(s, t, W - s, H - t, F.ci(c["bl"]), F.ci(c["br"]), F.ci(c["tr"]), F.ci(c["tl"]))
    return [[out, hole[::-1]]]


def _C(F, W):
    H, s, t, c = F.H, F.s, F.t, F.c
    bl, tl = c["bl"], c["tl"]
    br, tr = F.tc(c["br"], t), F.tc(c["tr"], t)
    ibl, itl = F.ci(bl), F.ci(tl)
    p = []
    p += [(0, bl), (bl, 0)] if bl else [(0, 0)]
    p += [(W - br, 0), (W, br)] if br else [(W, 0)]
    p += [(W, t)]
    p += [(s + ibl, t), (s, t + ibl)] if ibl else [(s, t)]
    p += [(s, H - t - itl), (s + itl, H - t)] if itl else [(s, H - t)]
    p += [(W, H - t)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    return [[orient(p)]]


def _E(F, W, inset=0.7):
    H, s, t, m, c = F.H, F.s, F.t, F.m, F.c
    bl, tl = c["bl"], c["tl"]
    br, tr = F.tc(c["br"], t), F.tc(c["tr"], t)
    ibl, itl = F.ci(bl), F.ci(tl)
    y0 = F.yb()
    y1 = y0 + m
    mtr = F.tc(c["tr"], m)
    p = []
    p += [(0, bl), (bl, 0)] if bl else [(0, 0)]
    p += [(W - br, 0), (W, br)] if br else [(W, 0)]
    p += [(W, t)]
    p += [(s + ibl, t), (s, t + ibl)] if ibl else [(s, t)]
    p += [(s, y0), (W - inset, y0)]
    p += [(W - inset, y1 - mtr), (W - inset - mtr, y1)] if mtr else [(W - inset, y1)]
    p += [(s, y1)]
    p += [(s, H - t - itl), (s + itl, H - t)] if itl else [(s, H - t)]
    p += [(W, H - t)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    return [[orient(p)]]


def _F(F, W, inset=0.9):
    H, s, t, m, c = F.H, F.s, F.t, F.m, F.c
    tl = c["tl"]
    tr = F.tc(c["tr"], t)
    bl, br = F.tc(c["bl"], s), F.tc(c["br"], s)
    itl = F.ci(tl)
    y0 = F.yb() - 0.15
    y1 = y0 + m
    mtr = F.tc(c["tr"], m)
    p = []
    p += [(0, bl), (bl, 0)] if bl else [(0, 0)]
    p += [(s - br, 0), (s, br)] if br else [(s, 0)]
    p += [(s, y0), (W - inset, y0)]
    p += [(W - inset, y1 - mtr), (W - inset - mtr, y1)] if mtr else [(W - inset, y1)]
    p += [(s, y1)]
    p += [(s, H - t - itl), (s + itl, H - t)] if itl else [(s, H - t)]
    p += [(W, H - t)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    return [[orient(p)]]


def _R(F, W):
    H, s, t, m, c = F.H, F.s, F.t, F.m, F.c
    tl, tr = c["tl"], c["tr"]
    brb = c["br"] * 0.8
    bl = F.tc(c["bl"], s)
    lbr = F.tc(c["br"], s)
    yb = F.yb()
    sl = s * 1.14
    xt0 = max(W * F.r_leg, s + 0.35)
    xt1 = xt0 + sl
    xb0 = W - sl
    itl, itr, ibr = F.ci(tl), F.ci(tr), F.ci(brb, m)
    p = []
    p += [(0, bl), (bl, 0)] if bl else [(0, 0)]
    p += [(s, 0), (s, yb), (xt0, yb), (xb0, 0)]
    p += [(W - lbr, 0), (W, lbr)] if lbr else [(W, 0)]
    p += [(xt1, yb)]
    p += [(W - brb, yb), (W, yb + brb)] if brb else [(W, yb)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    hole = crect(s, yb + m, W - s, H - t, 0, ibr, itr, itl)
    return [[orient(p), hole[::-1]]]


def _Q(F, W):
    parts = _O(F, W)
    L_in, L_out, wk = F.q_tail
    c = F.c["br"]
    ax, ay = W - c * 0.5, c * 0.5
    d = (1 / SQ2, -1 / SQ2)
    n = (1 / SQ2, 1 / SQ2)
    w = F.s * wk
    p0 = (ax - d[0] * L_in, ay - d[1] * L_in)
    p1 = (ax + d[0] * L_out, ay + d[1] * L_out)
    tail = [(p0[0] - n[0] * w / 2, p0[1] - n[1] * w / 2), (p1[0] - n[0] * w / 2, p1[1] - n[1] * w / 2),
            (p1[0] + n[0] * w / 2, p1[1] + n[1] * w / 2), (p0[0] + n[0] * w / 2, p0[1] + n[1] * w / 2)]
    parts.append([orient(tail)])
    return parts


def _U(F, W):
    H, s, t, c = F.H, F.s, F.t, F.c
    bl, br = c["bl"], c["br"]
    tl, tr = F.tc(c["tl"], s), F.tc(c["tr"], s)
    ibl, ibr = F.ci(bl), F.ci(br)
    p = []
    p += [(0, bl), (bl, 0)] if bl else [(0, 0)]
    p += [(W - br, 0), (W, br)] if br else [(W, 0)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(W - s, H)]
    p += [(W - s, t + ibr), (W - s - ibr, t)] if ibr else [(W - s, t)]
    p += [(s + ibl, t), (s, t + ibl)] if ibl else [(s, t)]
    p += [(s, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    return [[orient(p)]]


def _I(F, W):
    H, s, c = F.H, F.s, F.c
    return [[crect(0, 0, s, H, F.tc(c["bl"], s), F.tc(c["br"], s), F.tc(c["tr"], s), F.tc(c["tl"], s))]]


def _T(F, W):
    H, s, t, c = F.H, F.s, F.t, F.c
    x0 = (W - s) / 2.0
    x1 = x0 + s
    tl, tr = F.tc(c["tl"], t), F.tc(c["tr"], t)
    bl, br = F.tc(c["bl"], s), F.tc(c["br"], s)
    p = []
    p += [(x0, bl), (x0 + bl, 0)] if bl else [(x0, 0)]
    p += [(x1 - br, 0), (x1, br)] if br else [(x1, 0)]
    p += [(x1, H - t), (W, H - t)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    p += [(0, H - t), (x0, H - t)]
    return [[orient(p)]]


def _A(F, W):
    H, s, t, m, c = F.H, F.s, F.t, F.m, F.c
    tl, tr = c["tl"] * F.a_roof, c["tr"] * F.a_roof
    bl, br = F.tc(c["bl"], s), F.tc(c["br"], s)
    y0 = F.yb() - 0.7
    y1 = y0 + m
    p = []
    p += [(0, bl), (bl, 0)] if bl else [(0, 0)]
    p += [(s, 0), (s, y0), (W - s, y0), (W - s, 0)]
    p += [(W - br, 0), (W, br)] if br else [(W, 0)]
    p += [(W, H - tr), (W - tr, H)] if tr else [(W, H)]
    p += [(tl, H), (0, H - tl)] if tl else [(0, H)]
    hole = crect(s, y1, W - s, H - t, 0, 0, F.ci(tr), F.ci(tl))
    return [[orient(p), hole[::-1]]]


GLYPHS = {"O": _O, "C": _C, "E": _E, "F": _F, "R": _R, "Q": _Q, "U": _U, "I": _I, "T": _T, "A": _A}


def glyph(F, ch):
    W = F.widths.get(ch, 7.0) if ch != "I" else F.s
    return GLYPHS[ch](F, W), W


def layout(F, text, x0=0.0, y0=0.0):
    """Place le texte : renvoie [(lettre, parties, x, largeur)] ; l'inclinaison est appliquee aux points."""
    out = []
    x = x0
    k_slant = math.tan(math.radians(F.slant))
    prev = None
    for ch in text:
        if ch == " ":
            x += F.space
            prev = None
            continue
        if prev is not None:
            x += F.kern.get(prev + ch, 0.0)
        parts, W = glyph(F, ch)
        placed = []
        for part in parts:
            placed.append([shear(move(cnt, x, y0), k_slant, y0) for cnt in part])
        out.append((ch, placed, x, W))
        x += W + F.track
        prev = ch
    return out


# ------------------------------------------------------------------ afficheur a 16 segments


SEG16 = {
    "F": "a1 a2 f e g1 g2", "O": "a1 a2 b c d1 d2 e f", "R": "a1 a2 b f e g1 g2 m", "C": "a1 a2 f e d1 d2",
    "E": "a1 a2 f e d1 d2 g1 g2", "Q": "a1 a2 b c d1 d2 e f m", "U": "b c d1 d2 e f", "I": "a1 a2 i l d1 d2",
    "T": "a1 a2 i l", "A": "a1 a2 b c e f g1 g2", "S": "a1 a2 f g1 g2 c d1 d2", "M": "f e b c h j",
    "H": "f e b c g1 g2", "N": "f e b c h m", "D": "a1 a2 b c d1 d2 i l", "8": "a1 a2 b c d1 d2 e f g1 g2 i l h j k m",
}


def seg_shapes(W=6.0, H=10.0, th=1.05, gap=0.16):
    """Les 16 segments d'une cellule (hexagones a pointes, diagonales en losange etire)."""
    hw = th / 2.0
    cx, cy = W / 2.0, H / 2.0
    g = gap

    def hseg(x0, x1, y):
        x0, x1 = x0 + g + hw, x1 - g - hw
        return [(x0 - hw, y), (x0, y - hw), (x1, y - hw), (x1 + hw, y), (x1, y + hw), (x0, y + hw)]

    def vseg(y0, y1, x):
        y0, y1 = y0 + g + hw, y1 - g - hw
        return [(x, y0 - hw), (x + hw, y0), (x + hw, y1), (x, y1 + hw), (x - hw, y1), (x - hw, y0)]

    def dseg(p, q):
        # bande diagonale entre deux points, bouts coupes a l'horizontale, retrait pour laisser le jour
        (x0, y0), (x1, y1) = p, q
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        sh = g * 2.2 + th * 0.9
        x0, y0 = x0 + ux * sh, y0 + uy * sh
        x1, y1 = x1 - ux * sh, y1 - uy * sh
        w = th * 0.78 / max(0.3, abs(uy))
        return orient([(x0 - w / 2, y0), (x0 + w / 2, y0), (x1 + w / 2, y1), (x1 - w / 2, y1)])

    S = {
        "a1": hseg(0, cx, H), "a2": hseg(cx, W, H), "d1": hseg(0, cx, 0), "d2": hseg(cx, W, 0),
        "g1": hseg(0, cx, cy), "g2": hseg(cx, W, cy),
        "f": vseg(cy, H, 0), "e": vseg(0, cy, 0), "b": vseg(cy, H, W), "c": vseg(0, cy, W),
        "i": vseg(cy, H, cx), "l": vseg(0, cy, cx),
        "h": dseg((hw, H - hw), (cx, cy)), "j": dseg((W - hw, H - hw), (cx, cy)),
        "k": dseg((hw, hw), (cx, cy)), "m": dseg((W - hw, hw), (cx, cy)),
    }
    return {k: orient(v) for k, v in S.items()}


# ------------------------------------------------------------------ fissures (verre ou plexi etoile)


def _edge_point(a, b, parts, it=18):
    lo, hi = a, b
    for _ in range(it):
        mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
        if inside(mid, parts):
            lo = mid
        else:
            hi = mid
    return lo


def cracks(parts, P, rays=9, rings=(0.7, 1.5, 2.6, 4.0), seed=3, rmax=14.0, step=0.42, wob=0.22, branch=0.35):
    """Etoilement autour du point d'impact P, borne a la matiere du glyphe : rayons brises, anneaux de toile
    d'araignee entre rayons voisins, petites branches. Renvoie des polylignes (x, y, distance a P)."""
    rnd = random.Random(seed)
    out = []
    rays_pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for k in range(rays):
        a = a0 + 2 * math.pi * k / rays + rnd.uniform(-0.28, 0.28)
        pts = [P]
        r = 0.0
        ang = a
        while r < rmax:
            r += step * rnd.uniform(0.7, 1.35)
            ang += rnd.uniform(-wob, wob)
            q = (P[0] + r * math.cos(ang), P[1] + r * math.sin(ang))
            if not inside(q, parts):
                pts.append(_edge_point(pts[-1], q, parts))
                break
            pts.append(q)
            ang = a + (ang - a) * 0.6
        rays_pts.append(pts)
        out.append(pts)
    for rr in rings:
        for k in range(rays):
            A_, B_ = rays_pts[k], rays_pts[(k + 1) % rays]
            ia = min(range(len(A_)), key=lambda i: abs(math.hypot(A_[i][0] - P[0], A_[i][1] - P[1]) - rr * rnd.uniform(0.85, 1.15)))
            ib = min(range(len(B_)), key=lambda i: abs(math.hypot(B_[i][0] - P[0], B_[i][1] - P[1]) - rr * rnd.uniform(0.85, 1.15)))
            pa, pb = A_[ia], B_[ib]
            if ia == 0 or ib == 0:
                continue
            mid = ((pa[0] + pb[0]) / 2 + rnd.uniform(-0.12, 0.12), (pa[1] + pb[1]) / 2 + rnd.uniform(-0.12, 0.12))
            if math.hypot(pa[0] - pb[0], pa[1] - pb[1]) > rr * 1.4:
                continue
            if inside(mid, parts) and rnd.random() < 0.8:
                out.append([pa, mid, pb])
    for pts in list(rays_pts):
        for q in pts[2:-1]:
            if rnd.random() < branch * 0.25:
                ang = rnd.uniform(0, 2 * math.pi)
                L = rnd.uniform(0.5, 1.6)
                e = (q[0] + L * math.cos(ang), q[1] + L * math.sin(ang))
                if inside(e, parts):
                    out.append([q, e])
    res = []
    for pl in out:
        res.append([(x, y, math.hypot(x - P[0], y - P[1])) for (x, y) in pl])
    return res
