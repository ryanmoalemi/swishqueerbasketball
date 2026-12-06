#!/usr/bin/env python3
"""Make web-sized variants (AVIF, WebP, JPG) of the large source images.

Run from the repo root:  python3 tools/make_responsive.py
Full-size sources go in tools/originals/ (git-ignored, not served). Outputs go to assets/.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'tools' / 'originals'
OUT = ROOT / 'assets'
Q = {'avif': 58, 'webp': 82, 'jpg': 80}


def save(img, path, kind):
    if kind == 'avif':
        img.save(path, 'AVIF', quality=Q['avif'], speed=4)
    elif kind == 'webp':
        img.save(path, 'WEBP', quality=Q['webp'], method=6)
    else:
        img.save(path, 'JPEG', quality=Q['jpg'], optimize=True, progressive=True, subsampling=0 if img.width > 1500 else 2)


def variants(src_name, stem, widths, kinds=('avif', 'webp', 'jpg'), crop=None):
    im = Image.open(SRC / src_name).convert('RGB')
    if crop:
        im = im.crop(crop)
    for w in widths:
        if w > im.width:
            continue
        h = round(im.height * w / im.width)
        r = im.resize((w, h), Image.LANCZOS)
        for k in kinds:
            save(r, OUT / f'{stem}-{w}.{k}', k)


if __name__ == '__main__':
    hero = 'lgbtq-pickup-basketball-rainbow-court.jpg'
    # Full frame for tablets and small laptops (viewport 521 to 1199 px).
    variants(hero, 'lgbtq-pickup-basketball-rainbow-court', [1024, 1600])
    (OUT / 'lgbtq-pickup-basketball-rainbow-court-1600.jpg').unlink()  # only the 1024 JPG is a fallback
    # Wide band for viewports of 1200 px and up. The hero box is only about 444 px
    # tall there, so the unseen top and bottom are trimmed. The crop keeps the same
    # 35% vertical anchor as the CSS object-position, so what you see is unchanged.
    W0, H0 = Image.open(SRC / hero).size
    bh = round(W0 / 2.7)
    top = round(0.35 * (H0 - bh))
    variants(hero, 'lgbtq-pickup-basketball-rainbow-court-wide', [1600, 1920, 2560], kinds=('avif', 'webp'), crop=(0, top, W0, top + bh))
    # Phone crop: the middle 69% of the image, which is all a phone ever shows.
    W, H = Image.open(SRC / hero).size
    cw = round(H * 1.22)
    x0 = (W - cw) // 2
    variants(hero, 'lgbtq-pickup-basketball-rainbow-court-phone', [640, 960, 1280], kinds=('avif', 'webp'), crop=(x0, 0, x0 + cw, H))
    # Social card
    im = Image.open(SRC / hero).convert('RGB')
    cw = round(H * 1200 / 630)
    x0 = (W - cw) // 2
    og = im.crop((x0, 0, x0 + cw, H)).resize((1200, 630), Image.LANCZOS)
    og.save(OUT / 'og-lgbtq-pickup-basketball-rainbow-court.jpg', 'JPEG', quality=82, optimize=True, progressive=True)
    for name, stem in [('united-center.jpg', 'united-center'), ('eugene-field-park-court.jpg', 'eugene-field-park-court')]:
        variants(name, stem, [480, 800, 1100])
