# FORCE QUIT - logos de la direction B « Beige 1998 » : finitions hors de Blender (python3 + PIL + numpy).
#   python3 post.py logo   <rendu_rgba.png> <passe_emission.png> <sortie.png> [glow=1 glow_r=0.012 width=2400 pad=0.05]
#       halo des matieres lumineuses (passe d'emission floutee, ajoutee en lumiere), recadrage sur le logo, largeur finale.
#   python3 post.py apercu <logo.png> <fond_1920x1080.png> <sortie.png> [w=0.62 cx=0.5 cy=0.5 shadow=0.45 veil=0.0]
#       pose le logo sur un fond de la direction, avec une ombre portee douce.
#   python3 post.py capsule <logo.png> <fond.png> <sortie.png> [w=0.86 cx=0.5 cy=0.5]
#       capsule Steam 460 x 215 : le fond recadre et le logo reduit (test de lisibilite en petit).
#   python3 post.py planche <sortie.png> <dossier_logos> [n=4]
#       planche de controle : chaque logo a 460 px sur beige, sur encre, en apercu reduit et en capsule.
import os
import sys
import math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont


def opts(argv):
    d = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            d[k] = v
    return d


def s2l(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def _box(a, r, axis):
    """Flou en boite de rayon r le long d'un axe (somme cumulee), bords prolonges."""
    if r < 1:
        return a
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    p = np.pad(a, pad, mode="edge")
    c = np.cumsum(p, axis=axis, dtype=np.float64)
    n = a.shape[axis]
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)


def blur(arr, r):
    """Flou quasi gaussien (trois flous en boite) d'un tableau HxWxC, rayon r en pixels (ecart-type)."""
    if r < 0.5:
        return arr.copy()
    # trois boites de largeur w : variance totale = 3 * (w^2 - 1) / 12 = r^2
    w = max(1, int(round(math.sqrt(4.0 * r * r + 1.0))))
    rb = max(1, w // 2)
    out = arr.astype(np.float32)
    for _ in range(3):
        out = _box(out, rb, 0)
        out = _box(out, rb, 1)
    return out


def to_rgba8(prem_lin, alpha):
    a = np.clip(alpha, 0.0, 1.0)
    rgb = np.where(a > 1e-5, prem_lin / np.maximum(a, 1e-5), 0.0)
    rgb = l2s(rgb)
    out = np.concatenate([rgb, a], axis=2)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def resize_rgba(im, size):
    """Reduction sans franges sombres (en premultiplie)."""
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def cmd_logo(raw, emit, out, o):
    glow = float(o.get("glow", "1"))
    glow_r = float(o.get("glow_r", "0.012"))
    width = int(o.get("width", "2400"))
    pad = float(o.get("pad", "0.05"))
    im = np.asarray(Image.open(raw).convert("RGBA"), dtype=np.float32) / 255.0
    H, W = im.shape[:2]
    a = im[..., 3:4]
    prem = s2l(im[..., :3]) * a
    P = int(W * 0.08)
    prem = np.pad(prem, ((P, P), (P, P), (0, 0)))
    a = np.pad(a, ((P, P), (P, P), (0, 0)))
    if glow > 0 and os.path.exists(emit):
        E = np.asarray(Image.open(emit).convert("RGB"), dtype=np.float32) / 255.0
        E = s2l(E)
        E = np.pad(E, ((P, P), (P, P), (0, 0)))
        r = glow_r * W
        G = blur(E, r) * 0.9 + blur(E, r * 3.0) * 0.55 + blur(E, r * 8.0) * 0.35
        G *= glow
        prem = prem + G * (1.0 - 0.6 * a)
        ga = np.clip(np.max(G, axis=2, keepdims=True) * 1.25, 0.0, 1.0)
        a = a + (1.0 - a) * ga
    mask = a[..., 0] > 0.006
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    m = int(max(x1 - x0, y1 - y0) * pad)
    y0, y1 = max(0, y0 - m), min(a.shape[0], y1 + m)
    x0, x1 = max(0, x0 - m), min(a.shape[1], x1 + m)
    img = to_rgba8(prem[y0:y1, x0:x1], a[y0:y1, x0:x1])
    if img.width != width:
        img = resize_rgba(img, (width, int(round(img.height * width / img.width))))
    img.save(out, optimize=True)
    print("LOGO", out, img.size)


def cmd_apercu(logo, plate, out, o):
    bg = Image.open(plate).convert("RGBA").resize((1920, 1080), Image.LANCZOS)
    lg = Image.open(logo).convert("RGBA")
    w = int(1920 * float(o.get("w", "0.62")))
    h = int(round(lg.height * w / lg.width))
    hmax = int(1080 * float(o.get("hmax", "0.8")))
    if h > hmax:
        h = hmax
        w = int(round(lg.width * h / lg.height))
    lg = resize_rgba(lg, (w, h))
    cx, cy = float(o.get("cx", "0.5")), float(o.get("cy", "0.5"))
    x, y = int(1920 * cx - w / 2), int(1080 * cy - h / 2)
    veil = float(o.get("veil", "0"))
    if veil > 0:
        # voile doux derriere le logo : la lisibilite d'une capsule sur un decor charge
        al = np.zeros((1080, 1920), np.float32)
        a = np.asarray(lg, dtype=np.float32)[..., 3] / 255.0
        al[max(0, y):y + h, max(0, x):x + w] = a[max(0, -y):1080 - y, max(0, -x):1920 - x][:min(h, 1080 - y), :min(w, 1920 - x)]
        al = blur(al, w * 0.06)
        al = np.clip(al * 2.2, 0, 1) * veil
        col = o.get("veil_col", "1A1714").lstrip("#")
        c = [int(col[i:i + 2], 16) for i in (0, 2, 4)]
        v = Image.new("RGBA", (1920, 1080), tuple(c) + (0,))
        v.putalpha(Image.fromarray((al * 255).astype(np.uint8), "L"))
        bg = Image.alpha_composite(bg, v)
    sh = float(o.get("shadow", "0.45"))
    if sh > 0:
        a = lg.getchannel("A")
        s = Image.new("RGBA", lg.size, (24, 20, 16, 0))
        s.putalpha(a.point(lambda v: int(v * sh)))
        s = s.filter(ImageFilter.GaussianBlur(max(2, w * 0.012)))
        layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        layer.paste(s, (x + int(w * 0.006), y + int(w * 0.014)), s)
        bg = Image.alpha_composite(bg, layer)
    layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    layer.paste(lg, (x, y), lg)
    bg = Image.alpha_composite(bg, layer)
    bg.convert("RGB").save(out, optimize=True)
    print("APERCU", out)


def cmd_capsule(logo, plate, out, o):
    bg = Image.open(plate).convert("RGB")
    W, H = 460, 215
    # recadrage du fond au format capsule, centre
    k = max(W / bg.width, H / bg.height)
    bw, bh = int(bg.width * k + 0.5), int(bg.height * k + 0.5)
    bg = bg.resize((bw, bh), Image.LANCZOS)
    oy = int((bh - H) * float(o.get("bgy", "0.5")))
    bg = bg.crop(((bw - W) // 2, oy, (bw - W) // 2 + W, oy + H)).convert("RGBA")
    lg = Image.open(logo).convert("RGBA")
    w = int(W * float(o.get("w", "0.86")))
    h = int(round(lg.height * w / lg.width))
    hmax = int(H * float(o.get("hmax", "0.86")))
    if h > hmax:
        h = hmax
        w = int(round(lg.width * h / lg.height))
    lg = resize_rgba(lg, (w, h))
    x = int(W * float(o.get("cx", "0.5")) - w / 2)
    y = int(H * float(o.get("cy", "0.5")) - h / 2)
    a = lg.getchannel("A")
    s = Image.new("RGBA", lg.size, (24, 20, 16, 0))
    s.putalpha(a.point(lambda v: int(v * 0.45)))
    s = s.filter(ImageFilter.GaussianBlur(2))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(s, (x + 1, y + 2), s)
    layer2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer2.paste(lg, (x, y), lg)
    img = Image.alpha_composite(Image.alpha_composite(bg, layer), layer2)
    img.convert("RGB").save(out)
    print("CAPSULE", out)


def font(size):
    """Fredoka Bold (OFL) en ttf, tiree du woff2 du kit par fonts_ttf.py dans le cache des logos B.
    Aucune police systeme : si la conversion echoue, on s'arrete."""
    import tempfile
    import subprocess
    cache = os.path.join(tempfile.gettempdir(), "fq_logo_b_cache")
    p = os.path.join(cache, "Fredoka-Bold.ttf")
    if not os.path.exists(p):
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts_ttf.py"), cache], check=True)
    return ImageFont.truetype(p, size)


def cmd_planche(out, folder, o):
    n = int(o.get("n", "4"))
    plate = o.get("plate")
    cols = [("sur beige", (216, 207, 184)), ("sur encre", (42, 39, 35)), ("sur blanc nappe", (244, 241, 234))]
    cw, ch, gap = 460, 230, 18
    W = 60 + (cw + gap) * 5
    rows = []
    for i in range(1, n + 1):
        p = os.path.join(folder, "logo_%d.png" % i)
        if os.path.exists(p):
            rows.append((i, Image.open(p).convert("RGBA")))
    Hh = 50 + len(rows) * (ch + gap)
    sheet = Image.new("RGB", (W, Hh), (58, 54, 49))
    d = ImageDraw.Draw(sheet)
    f = font(18)
    heads = [c[0] for c in cols] + ["aperçu 1920 x 1080 réduit", "capsule 460 x 215"]
    for k, t in enumerate(heads):
        d.text((60 + k * (cw + gap), 16), t, fill=(232, 225, 204), font=f)
    for r, (i, lg) in enumerate(rows):
        y = 50 + r * (ch + gap)
        d.text((20, y + ch // 2 - 12), str(i), fill=(232, 225, 204), font=font(26))
        for k, (_, col) in enumerate(cols):
            cell = Image.new("RGBA", (cw, ch), col + (255,))
            w = 440
            h = int(round(lg.height * w / lg.width))
            if h > ch - 16:
                h = ch - 16
                w = int(round(lg.width * h / lg.height))
            s = resize_rgba(lg, (w, h))
            cell.alpha_composite(s, ((cw - w) // 2, (ch - h) // 2))
            sheet.paste(cell.convert("RGB"), (60 + k * (cw + gap), y))
        ap = os.path.join(folder, "logo_%d_apercu.png" % i)
        if os.path.exists(ap):
            a = Image.open(ap).convert("RGB").resize((cw, int(cw * 1080 / 1920)), Image.LANCZOS)
            sheet.paste(a, (60 + 3 * (cw + gap), y + (ch - a.height) // 2))
        cp = o.get("caps_dir")
        cpp = os.path.join(cp, "capsule_%d.png" % i) if cp else None
        if cpp and os.path.exists(cpp):
            c = Image.open(cpp).convert("RGB")
            sheet.paste(c, (60 + 4 * (cw + gap), y + (ch - c.height) // 2))
    sheet.save(out, optimize=True)
    print("PLANCHE", out, sheet.size)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "logo":
        cmd_logo(sys.argv[2], sys.argv[3], sys.argv[4], opts(sys.argv[5:]))
    elif mode == "apercu":
        cmd_apercu(sys.argv[2], sys.argv[3], sys.argv[4], opts(sys.argv[5:]))
    elif mode == "capsule":
        cmd_capsule(sys.argv[2], sys.argv[3], sys.argv[4], opts(sys.argv[5:]))
    elif mode == "planche":
        cmd_planche(sys.argv[2], sys.argv[3], opts(sys.argv[4:]))
