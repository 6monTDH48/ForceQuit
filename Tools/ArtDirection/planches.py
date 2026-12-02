#!/usr/bin/env python3
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
MOOD = ROOT / "ArtDirection" / "moodboard"
LOGO = ROOT / "ArtDirection" / "logo"
FONTS = ROOT / "Assets" / "_Project" / "ThirdParty" / "Fonts" / "Inter"
SUBJECTS = [
    ("01_hall", "Le hall"),
    ("02_coup", "Le coup"),
    ("03_rita", "RITA selon son QI"),
    ("04_interface", "L'interface"),
    ("05_revendeur", "Le revendeur"),
    ("06_butin", "Le butin"),
    ("07_outils", "Les outils"),
    ("08_quartiers", "Les quartiers"),
]
BG = (14, 17, 24)
PANEL = (24, 29, 40)
FG = (232, 226, 210)
DIM = (150, 160, 175)
PAD = 16
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"Inter-{weight}.ttf"), size)


def directions():
    return sorted(d for d in MOOD.iterdir() if d.is_dir() and any(d.glob("0*_*.png")))


def title_of(folder):
    sheet = folder / "DIRECTION.md"
    if sheet.exists():
        for line in sheet.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return folder.name


def palette_of(folder):
    sheet = folder / "DIRECTION.md"
    if not sheet.exists():
        return []
    rows = re.findall(r"^\|([^|\n]*)\|([^|\n]*)\|\s*`?(#[0-9A-Fa-f]{6})`?\s*\|", sheet.read_text(encoding="utf-8"), re.M)
    return [(name.strip().strip("*").strip(), hexa) for _, name, hexa in rows][:12]


def thumb(path, w, h):
    im = Image.open(path).convert("RGB")
    im.thumbnail((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), PANEL)
    canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return canvas


def missing(draw, x, y, w, h):
    draw.rectangle((x, y, x + w - 1, y + h - 1), fill=PANEL)
    draw.text((x + w // 2, y + h // 2), "manquant", font=font("SemiBold", 24), fill=DIM, anchor="mm")


def swatches(draw, x, y, colors, limit_x):
    small = font("SemiBold", 15)
    for name, hexa in colors:
        if x + 104 > limit_x:
            break
        rgb = tuple(int(hexa[i:i + 2], 16) for i in (1, 3, 5))
        draw.rounded_rectangle((x, y, x + 92, y + 34), radius=6, fill=rgb, outline=(60, 66, 80))
        draw.text((x, y + 40), hexa.upper(), font=small, fill=DIM)
        x += 104


def direction_board(folder):
    w, h, cap, cols = 640, 360, 40, 4
    rows = (len(SUBJECTS) + cols - 1) // cols
    head = 160
    width = cols * w + (cols + 1) * PAD
    height = head + rows * (h + cap) + (rows + 1) * PAD
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    draw.text((PAD * 2, 22), title_of(folder), font=font("ExtraBold", 56), fill=FG)
    swatches(draw, PAD * 2, 100, palette_of(folder), width - PAD)
    for i, (key, label) in enumerate(SUBJECTS):
        x = PAD + (i % cols) * (w + PAD)
        y = head + PAD + (i // cols) * (h + cap + PAD)
        path = folder / f"{key}.png"
        if path.exists():
            img.paste(thumb(path, w, h), (x, y))
        else:
            missing(draw, x, y, w, h)
        draw.text((x, y + h + 8), f"{key[:2]}  {label}", font=font("SemiBold", 22), fill=DIM)
    out = (OUT / f"PLANCHE_{folder.name}.png") if OUT else folder / "PLANCHE.png"
    img.save(out, optimize=True)
    return out


def comparison_boards(folders):
    w, h, label = 640, 360, 230
    per_board = 4
    outs = []
    for part in range(0, len(SUBJECTS), per_board):
        subjects = SUBJECTS[part:part + per_board]
        head = 90
        width = label + len(folders) * (w + PAD) + PAD
        height = head + len(subjects) * (h + PAD) + PAD
        img = Image.new("RGB", (width, height), BG)
        draw = ImageDraw.Draw(img)
        for c, folder in enumerate(folders):
            x = label + c * (w + PAD)
            draw.text((x, 26), f"{chr(65 + c)}  {title_of(folder)}", font=font("ExtraBold", 38), fill=FG)
        for r, (key, name) in enumerate(subjects):
            y = head + PAD + r * (h + PAD)
            draw.text((PAD * 2, y + 8), key[:2], font=font("ExtraBold", 44), fill=FG)
            draw.multiline_text((PAD * 2, y + 66), name.replace(" ", "\n", 1), font=font("SemiBold", 24), fill=DIM, spacing=6)
            for c, folder in enumerate(folders):
                x = label + c * (w + PAD)
                path = folder / f"{key}.png"
                if path.exists():
                    img.paste(thumb(path, w, h), (x, y))
                else:
                    missing(draw, x, y, w, h)
        out = (OUT or MOOD) / f"COMPARAISON_{part // per_board + 1}.png"
        img.save(out, optimize=True)
        outs.append(out)
    return outs


def logo_board(folders):
    w, h, cols = 560, 315, 4
    rows = []
    for folder in folders:
        logo_dir = LOGO / folder.name
        previews = sorted(logo_dir.glob("logo_*_apercu.png")) if logo_dir.exists() else []
        rows.append((folder, previews))
    head = 40
    width = cols * w + (cols + 1) * PAD
    height = head + len(rows) * (h + 120) + PAD
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    for r, (folder, previews) in enumerate(rows):
        y = head + r * (h + 120)
        draw.text((PAD, y), f"{chr(65 + r)}  {title_of(folder)}", font=font("ExtraBold", 36), fill=FG)
        for c in range(cols):
            x = PAD + c * (w + PAD)
            if c < len(previews):
                img.paste(thumb(previews[c], w, h), (x, y + 56))
                draw.text((x, y + 56 + h + 8), f"Piste {c + 1}", font=font("SemiBold", 20), fill=DIM)
            else:
                missing(draw, x, y + 56, w, h)
    out = (OUT or LOGO) / "PLANCHE_LOGOS.png"
    img.save(out, optimize=True)
    return out


def main():
    if OUT:
        OUT.mkdir(parents=True, exist_ok=True)
    folders = directions()
    if not folders:
        print("aucune direction trouvée")
        return 1
    for folder in folders:
        print(direction_board(folder))
    for out in comparison_boards(folders):
        print(out)
    if LOGO.exists():
        print(logo_board(folders))
    return 0


if __name__ == "__main__":
    sys.exit(main())
