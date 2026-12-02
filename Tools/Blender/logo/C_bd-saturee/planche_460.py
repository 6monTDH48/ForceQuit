# Planche de lisibilité des pistes de logo C « BD saturée » (montage seul, Pillow, aucun rendu Blender) :
#   - chaque logo réduit à 460 px de large sur les trois fonds de la direction (bleu, jaune, nuit) ;
#   - l'aperçu 1920 x 1080 réduit à 460 px ;
#   - une vraie capsule Steam 460 x 215 : l'aperçu recadré au format 2,14:1 (le logo y est plus petit qu'à 460 px).
#   python3 planche_460.py <dossier des logos> <sortie.png>
import os
import sys
from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
W = 460
CAP = (460, 215)
PAD = 16
COLS = ((45, 127, 249), (255, 210, 63), (27, 31, 59))
HEAD = ("logo 460 px, fond bleu", "fond jaune", "fond nuit", "aperçu 1920 x 1080 réduit", "capsule Steam 460 x 215")


def font(size):
    for cand in ("/Applications/Blender.app/Contents/Resources/5.2/datafiles/fonts/Inter.woff2",
                 "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
        try:
            return ImageFont.truetype(cand, size)
        except Exception:
            continue
    return ImageFont.load_default()


F_NUM, F_HEAD = font(26), font(18)

rows = []
n = 1
while os.path.exists(os.path.join(src, "logo_%d.png" % n)):
    logo = Image.open(os.path.join(src, "logo_%d.png" % n)).convert("RGBA")
    sm = logo.resize((W, max(1, round(logo.size[1] * W / logo.size[0]))), Image.LANCZOS)
    ap = os.path.join(src, "logo_%d_apercu.png" % n)
    aps = cap = None
    if os.path.exists(ap):
        full = Image.open(ap).convert("RGB")
        aps = full.resize((W, round(full.size[1] * W / full.size[0])), Image.LANCZOS)
        h = round(full.size[0] * CAP[1] / CAP[0])
        y0 = (full.size[1] - h) // 2
        cap = full.crop((0, y0, full.size[0], y0 + h)).resize(CAP, Image.LANCZOS)
    rows.append((n, sm, aps, cap))
    n += 1

LW = 64
HH = 40
cell_h = [max(sm.size[1], aps.size[1] if aps else 0, CAP[1]) for _, sm, aps, _ in rows]
SW = LW + 5 * (W + PAD) + PAD
SH = HH + PAD + sum(h + PAD for h in cell_h)
sheet = Image.new("RGB", (SW, SH), (64, 64, 70))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(HEAD):
    d.text((LW + i * (W + PAD), PAD + 6), t, fill=(255, 248, 236), font=F_HEAD)
y = HH + PAD
for (k, sm, aps, cap), h in zip(rows, cell_h):
    d.text((PAD, y + h // 2 - 16), str(k), fill=(255, 248, 236), font=F_NUM)
    for i, c in enumerate(COLS):
        bg = Image.new("RGB", (W, h), c)
        bg.paste(sm, (0, (h - sm.size[1]) // 2), sm)
        sheet.paste(bg, (LW + i * (W + PAD), y))
    if aps is not None:
        sheet.paste(aps, (LW + 3 * (W + PAD), y + (h - aps.size[1]) // 2))
    if cap is not None:
        sheet.paste(cap, (LW + 4 * (W + PAD), y + (h - cap.size[1]) // 2))
    y += h + PAD
sheet.save(dst)
print(dst, sheet.size)
