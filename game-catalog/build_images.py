"""Site card images for every game of the catalog: images/site/<key>.png|webp (285x120) and <key>@2x.png|webp (570x240).

Source art lives in images/src/<key>.<jpg|png|webp>. Wide art is cropped around the centre to the card proportions; a logo
(narrow or transparent image) is placed on the brand gradient; a game without any source gets a brand card with its name.
Run with the Pillow venv: <venv>/bin/python build_images.py
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, "images/src"), os.path.join(HERE, "images/site")
W, H = 570, 240  # the card at 2x
FONTS = ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/SFNS.ttf", "/Library/Fonts/Arial Bold.ttf"]
os.makedirs(OUT, exist_ok=True)


def gradient():
    """The MyGameHost blue: radial-looking from the top right to deep navy."""
    base = Image.new("RGB", (W, H), "#0b1b4d")
    glow = Image.new("RGB", (W, H), "#2563eb")
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((W * 0.35, -H * 1.1, W * 1.5, H * 0.9), fill=255)
    return Image.composite(glow, base, mask.filter(ImageFilter.GaussianBlur(70)))


def font(size):
    for f in FONTS:
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, size, index=1 if f.endswith(".ttc") else 0)
            except Exception:
                try: return ImageFont.truetype(f, size)
                except Exception: pass
    return ImageFont.load_default()


def find_source(key):
    for ext in ("jpg", "png", "webp"):
        p = os.path.join(SRC, "%s.%s" % (key, ext))
        if os.path.exists(p):
            try:
                im = Image.open(p); im.load(); return im
            except Exception:
                return None
    return None


def cover(im):
    im = im.convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def logo_card(im):
    card = gradient()
    im = im.convert("RGBA")
    box = (int(W * 0.78), int(H * 0.62))
    scale = min(box[0] / im.width, box[1] / im.height)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    card.paste(im, ((W - im.width) // 2, (H - im.height) // 2), im)
    return card


def name_card(name):
    card = gradient()
    d = ImageDraw.Draw(card)
    words, size = name, 64
    while size > 22:
        f = font(size)
        lines, line = [], ""
        for w in words.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) <= W * 0.8: line = t
            else: lines.append(line); line = w
        lines.append(line)
        if len(lines) <= 3 and all(d.textlength(l, font=f) <= W * 0.86 for l in lines): break
        size -= 4
    f = font(size); lh = int(size * 1.15); y = (H - lh * len(lines)) // 2
    for l in lines:
        d.text(((W - d.textlength(l, font=f)) // 2, y), l, font=f, fill="white"); y += lh
    return card


def is_logo(im):
    return im.mode in ("RGBA", "LA", "P") and "A" in im.convert("RGBA").getbands() and im.convert("RGBA").getextrema()[3][0] < 250 or im.width / im.height < 1.3


kinds = {}
for gm in D.G:
    key, src = gm["key"], find_source(gm["key"])
    if src is None: card, kind = name_card(gm["name"]), "name"
    elif is_logo(src): card, kind = logo_card(src), "logo"
    else: card, kind = cover(src), "art"
    kinds[key] = kind
    card.save(os.path.join(OUT, key + "@2x.png"), optimize=True)
    card.resize((285, 120), Image.LANCZOS).save(os.path.join(OUT, key + ".png"), optimize=True)
    for name in (key, key + "@2x"):
        subprocess.run(["cwebp", "-quiet", "-q", "86", os.path.join(OUT, name + ".png"), "-o", os.path.join(OUT, name + ".webp")], check=True)

for k in ("art", "logo", "name"):
    print(k, sum(1 for v in kinds.values() if v == k), [x for x, v in kinds.items() if v == k] if k != "art" else "")
