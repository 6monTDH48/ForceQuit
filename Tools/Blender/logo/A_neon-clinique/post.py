# Finition des logos de la direction A « Neon clinique », hors de Blender (Python systeme + numpy + PIL).
#   python3 post.py logo <passeA.png> <sortie.png> [noir=<passeB.png>] [thr=0.62] [glow=1.0] [shadow=0.45] [width=2400] [margin=0.035]
#                        [crop_thr=0.035]
#       halo des parties lumineuses cuit dans l'alpha (le PNG reste transparent), ombre portee douce couleur abysse,
#       recadrage sur le contenu (alpha > crop_thr, plus une marge ou le halo s'eteint en fondu), largeur finale.
#       Avec noir= : fusion de la passe sur noir (matieres additives).
#   python3 post.py apercu <fond.png> <logo.png> <sortie.png> [w=0.62] [cx=0.5] [cy=0.42] [veil=0.5]
#   python3 post.py capsule <fond.png> <logo.png> <sortie.png> [w=0.86] [h=0.78] [size=460x215] [veil=0.5]
#   python3 post.py planche <sortie.png> <image> [<image> ...] [cols=2] [scale=2] [pad=24]
#   python3 post.py planche_logos <sortie.png> <dossier apercus> <dossier capsules> <legendes.txt> [titre=...]
# Les couleurs sont celles du PNG (deja passees par AgX) : le halo est une approximation en espace d'affichage,
# l'equivalent d'un bloom de post-traitement Unity applique au logo.
import math
import sys

import numpy as np
from PIL import Image

ABYSSE = np.array([11, 15, 22], np.float32) / 255.0


def load(path):
    im = Image.open(path).convert("RGBA")
    return np.asarray(im).astype(np.float32) / 255.0


def save(arr, path):
    a = np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a, "RGBA" if a.shape[2] == 4 else "RGB").save(path, optimize=True)


def box1d(a, r, axis):
    """Moyenne glissante de rayon r par somme cumulee (float32 : l'erreur reste sous le quart de niveau 8 bits)."""
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    p = np.pad(a, pad, mode="constant")
    c = np.cumsum(p, axis=axis, dtype=np.float32)
    del p
    n = a.shape[axis]
    hi = [slice(None)] * a.ndim
    lo = [slice(None)] * a.ndim
    hi[axis] = slice(2 * r + 1, 2 * r + 1 + n)
    lo[axis] = slice(0, n)
    out = c[tuple(hi)] - c[tuple(lo)]
    out *= np.float32(1.0 / (2 * r + 1))
    return out


def gauss(a, sigma):
    """Flou gaussien approche par trois flous en boite (bords transparents), canal par canal (memoire)."""
    if sigma < 0.6:
        return a
    if a.ndim == 3:
        return np.stack([gauss(a[..., c], sigma) for c in range(a.shape[2])], axis=2)
    w = math.sqrt(12.0 * sigma * sigma / 3.0 + 1.0)
    r = max(1, int(round((w - 1.0) / 2.0)))
    for _ in range(3):
        a = box1d(a, r, 0)
        a = box1d(a, r, 1)
    return a


def down(a, f):
    """Reduction d'un facteur entier f par moyenne de blocs (bords completes par des zeros)."""
    h, w = a.shape[:2]
    H2, W2 = (h + f - 1) // f * f, (w + f - 1) // f * f
    if (H2, W2) != (h, w):
        p = np.zeros((H2, W2) + a.shape[2:], np.float32)
        p[:h, :w] = a
    else:
        p = a
    return p.reshape((H2 // f, f, W2 // f, f) + a.shape[2:]).mean(axis=(1, 3), dtype=np.float32)


def up(a, f, h, w):
    """Agrandissement bilineaire d'un facteur f, recoupe a (h, w)."""
    sh = (a.shape[1] * f, a.shape[0] * f)
    if a.ndim == 2:
        return np.asarray(Image.fromarray(np.ascontiguousarray(a), "F").resize(sh, Image.BILINEAR))[:h, :w]
    return np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(a[..., c]), "F").resize(sh, Image.BILINEAR))[:h, :w]
                     for c in range(a.shape[2])], axis=2)


def blur(a, sigma, f=4):
    """Flou gaussien ; les grands rayons sont calcules a resolution reduite d'un facteur f puis remontes."""
    if sigma < 24:
        return gauss(a, sigma)
    h, w = a.shape[:2]
    return up(gauss(down(a, f), sigma / f), f, h, w)


def glow_layer(P, thr, knee, layers, f=2):
    """Halo des zones lumineuses ; calcule a demi-resolution (un halo est lisse), puis remonte."""
    L = P.max(axis=2)
    m = np.clip((L - thr) / max(knee, 1e-4), 0.0, 1.0) ** 2
    del L
    h, w = P.shape[:2]
    small = down(P * m[..., None], f)
    del m
    g = np.zeros_like(small)
    for (s, k) in layers:
        g += blur(small, s / f) * k
    return up(g, f, h, w)


def finish_logo(passA, out, noir=None, thr=0.62, knee=0.3, glow=1.0, shadow=0.45, width=2400, margin=0.035, sat=1.0,
                glow_alpha=1.0, crop=True, crop_thr=0.035):
    img = load(passA)
    A = img[..., 3].copy()
    P = img[..., :3] * A[..., None]
    del img
    if noir is not None:
        P = np.ascontiguousarray(load(noir)[..., :3])
        A = np.maximum(A, np.clip(P.max(axis=2) * 1.15, 0.0, 1.0))
    H0, W0 = A.shape
    k = W0 / 2400.0
    # marge transparente : le halo ne bute jamais contre le bord du cadre de rendu
    pad = int(round(270 * k))
    P = np.pad(P, ((pad, pad), (pad, pad), (0, 0)))
    A = np.pad(A, pad)
    H, W = A.shape
    g = glow_layer(P, thr, knee, ((6 * k, 0.55 * glow), (20 * k, 0.42 * glow), (60 * k, 0.32 * glow), (140 * k, 0.18 * glow)))
    P += g
    A2 = np.clip(A + g.max(axis=2) * glow_alpha, 0.0, 1.0)
    del g
    if shadow > 0:
        sa = np.roll(blur(A, 26 * k) * shadow, int(10 * k), axis=0)
        sa *= 1.0 - A2
        P += ABYSSE[None, None, :] * sa[..., None]
        A2 += sa
        del sa
    del A
    P /= np.maximum(A2, 1e-4)[..., None]
    P[A2 <= 1e-4] = 0.0
    np.clip(P, 0.0, 1.0, out=P)
    if crop:
        ys, xs = np.nonzero(A2 > crop_thr)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        del ys, xs
        mg = int(margin * (x1 - x0))
        y0, x0 = max(0, y0 - mg), max(0, x0 - mg)
        y1, x1 = min(H, y1 + mg), min(W, x1 + mg)
        P = np.ascontiguousarray(P[y0:y1, x0:x1])
        A2 = np.ascontiguousarray(A2[y0:y1, x0:x1])
        # fondu des bords : le halo s'eteint en douceur avant le bord du PNG (aucune coupure nette)
        hh, ww = A2.shape
        fy = np.clip(np.minimum(np.arange(hh), hh - 1 - np.arange(hh)) / max(mg, 1), 0.0, 1.0)
        fx = np.clip(np.minimum(np.arange(ww), ww - 1 - np.arange(ww)) / max(mg, 1), 0.0, 1.0)
        win = fy[:, None] * fx[None, :]
        A2 *= (win * win * (3.0 - 2.0 * win)).astype(np.float32)
        del win
        print("RECADRAGE", (ww, hh), "depuis", (W0, H0), "agrandissement" if width and ww < width else "reduction")
    res = np.concatenate([P, A2[..., None]], axis=2)
    del P, A2
    im = Image.fromarray(np.clip(res * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")
    del res
    if width and im.width != width:
        im = im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)
    im.save(out, optimize=True)
    print("LOGO", out, im.size)
    return im


def _veil(layer, strength, sigma):
    """Voile sombre doux sous le logo (alpha flou, couleur abysse) : le titre se detache d'un fond lumineux."""
    if strength <= 0:
        return layer
    a = np.asarray(layer).astype(np.float32)[..., 3] / 255.0
    v = np.clip(gauss(a, sigma) * strength, 0.0, 1.0)
    out = np.zeros(a.shape + (4,), np.float32)
    out[..., :3] = ABYSSE * 255.0
    out[..., 3] = v * 255.0
    veil = Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "RGBA")
    return Image.alpha_composite(veil, layer)


def apercu(bg, logo, out, w=0.62, cx=0.5, cy=0.42, veil=0.0, veil_sigma=0.03):
    B = Image.open(bg).convert("RGBA")
    Lg = Image.open(logo).convert("RGBA")
    tw = int(B.width * w)
    th = round(Lg.height * tw / Lg.width)
    if th > B.height * 0.8:
        th = int(B.height * 0.8)
        tw = round(Lg.width * th / Lg.height)
    Lg = Lg.resize((tw, th), Image.LANCZOS)
    layer = Image.new("RGBA", B.size, (0, 0, 0, 0))
    layer.paste(Lg, (int(B.width * cx - tw / 2), int(B.height * cy - th / 2)))
    layer = _veil(layer, veil, veil_sigma * B.width)
    res = Image.alpha_composite(B, layer).convert("RGB")
    res.save(out, optimize=True)
    print("APERCU", out, res.size)


def capsule(bg, logo, out, w=0.86, h=0.78, size=(460, 215), veil=0.0, veil_sigma=0.03):
    B = Image.open(bg).convert("RGBA")
    ar = size[0] / size[1]
    bw, bh = B.size
    if bw / bh > ar:
        nw = int(bh * ar)
        B = B.crop(((bw - nw) // 2, 0, (bw - nw) // 2 + nw, bh))
    else:
        nh = int(bw / ar)
        B = B.crop((0, (bh - nh) // 2, bw, (bh - nh) // 2 + nh))
    B = B.resize(size, Image.LANCZOS)
    Lg = Image.open(logo).convert("RGBA")
    s = min(size[0] * w / Lg.width, size[1] * h / Lg.height)
    Lg = Lg.resize((max(1, round(Lg.width * s)), max(1, round(Lg.height * s))), Image.LANCZOS)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    layer.paste(Lg, ((size[0] - Lg.width) // 2, (size[1] - Lg.height) // 2))
    layer = _veil(layer, veil, veil_sigma * size[0])
    res = Image.alpha_composite(B, layer).convert("RGB")
    res.save(out, optimize=True)
    print("CAPSULE", out, res.size, "logo", Lg.size)


def planche(out, paths, cols=2, scale=2, pad=24, bg=(11, 15, 22)):
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims = [im.resize((im.width * scale, im.height * scale), Image.NEAREST if scale >= 2 else Image.LANCZOS) for im in ims]
    cw = max(im.width for im in ims)
    ch = max(im.height for im in ims)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * pad, rows * ch + (rows + 1) * pad), bg)
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        sheet.paste(im, (pad + c * (cw + pad), pad + r * (ch + pad)))
    sheet.save(out, optimize=True)
    print("PLANCHE", out, sheet.size)


FONTS = "/Applications/Blender.app/Contents/Resources/5.2/datafiles/fonts"


def planche_logos(out, apercus, capsules, labels, titre="", pad=32):
    """Planche de comparaison : par piste, l'apercu 1920x1080 reduit a 960x540 et, dessous, la capsule 460x215 a taille
    reelle suivie de sa legende (titre de la piste, nom teste). Polices : Inter et DejaVu Sans Mono de Blender."""
    from PIL import ImageDraw, ImageFont
    f_t = ImageFont.truetype(FONTS + "/Inter.woff2", 30)
    f_h = ImageFont.truetype(FONTS + "/Inter.woff2", 26)
    f_b = ImageFont.truetype(FONTS + "/Inter.woff2", 19)
    f_m = ImageFont.truetype(FONTS + "/DejaVuSansMono.woff2", 15)
    cw, ah, ch = 960, 540, 215
    cell_h = ah + 16 + ch
    head = 70 if titre else 0
    cols = 2
    rows = (len(apercus) + cols - 1) // cols
    W = cols * cw + (cols + 1) * pad
    H = head + rows * cell_h + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), (11, 15, 22))
    d = ImageDraw.Draw(sheet)
    if titre:
        d.text((pad, pad + 6), titre, font=f_t, fill=(127, 211, 255))
    for i, (ap, cap, lab) in enumerate(zip(apercus, capsules, labels)):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = head + pad + r * (cell_h + pad)
        a = Image.open(ap).convert("RGB").resize((cw, ah), Image.LANCZOS)
        sheet.paste(a, (x, y))
        cp = Image.open(cap).convert("RGB")
        sheet.paste(cp, (x, y + ah + 16))
        d.rectangle((x - 1, y + ah + 15, x + cp.width, y + ah + 16 + cp.height), outline=(48, 62, 80))
        tx, ty = x + cp.width + 28, y + ah + 26
        d.text((tx, ty), lab[0], font=f_h, fill=(255, 179, 71))
        d.text((tx, ty + 42), lab[1], font=f_b, fill=(191, 210, 230))
        if len(lab) > 2:
            d.text((tx, ty + 74), lab[2], font=f_b, fill=(150, 168, 190))
        d.text((tx, y + ah + 16 + ch - 22), "capsule 460 x 215, taille réelle", font=f_m, fill=(110, 128, 150))
    sheet.save(out, optimize=True)
    print("PLANCHE", out, sheet.size)


def _kw(args):
    kw, pos = {}, []
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            kw[k] = v
        else:
            pos.append(a)
    return pos, kw


if __name__ == "__main__":
    cmd = sys.argv[1]
    pos, kw = _kw(sys.argv[2:])
    f = lambda k, d: float(kw.get(k, d))  # noqa: E731
    if cmd == "logo":
        finish_logo(pos[0], pos[1], noir=kw.get("noir"), thr=f("thr", 0.62), knee=f("knee", 0.3), glow=f("glow", 1.0),
                    shadow=f("shadow", 0.45), width=int(f("width", 2400)), margin=f("margin", 0.035),
                    glow_alpha=f("glow_alpha", 1.0), crop=kw.get("crop", "1") == "1", crop_thr=f("crop_thr", 0.035))
    elif cmd == "apercu":
        apercu(pos[0], pos[1], pos[2], w=f("w", 0.62), cx=f("cx", 0.5), cy=f("cy", 0.42), veil=f("veil", 0.0))
    elif cmd == "capsule":
        sz = tuple(int(v) for v in kw.get("size", "460x215").split("x"))
        capsule(pos[0], pos[1], pos[2], w=f("w", 0.86), h=f("h", 0.78), size=sz, veil=f("veil", 0.0))
    elif cmd == "planche_logos":
        # python3 post.py planche_logos <sortie.png> <dossier apercus> <dossier capsules> <legendes.txt> [titre=...]
        #   apercus : logo_N_apercu.png ; capsules : logo_N_capsule.png ; legendes : une ligne par piste, champs separes par |
        labs = [l_.rstrip("\n").split("|") for l_ in open(pos[3], encoding="utf-8") if l_.strip()]
        n = len(labs)
        planche_logos(pos[0], [pos[1] + "/logo_%d_apercu.png" % (j + 1) for j in range(n)],
                      [pos[2] + "/logo_%d_capsule.png" % (j + 1) for j in range(n)], labs, titre=kw.get("titre", ""))
    elif cmd == "planche":
        planche(pos[0], pos[1:], cols=int(f("cols", 2)), scale=int(f("scale", 2)), pad=int(f("pad", 24)))
