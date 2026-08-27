"""
generate_assets.py
-------------------
Programmatically generates docs/banner.png, docs/icon.png, and docs/icon.ico
using the canonical Tukdify Falcon branding and Obsidian theme tokens.

Run:  python docs/generate_assets.py
"""

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
BRANDING = ROOT / 'assets' / 'branding'
ASSETS = ROOT / 'assets'


def _font(name: str, size: int):
    candidates = [
        f'/usr/share/fonts/truetype/liberation/{name}.ttf',
        f'/usr/share/fonts/truetype/dejavu/{name}.ttf',
        f'C:/Windows/Fonts/{name}.ttf',
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_icons():
    falcon = BRANDING / 'tukdify_falcon_256.png'
    ico = ASSETS / 'tukdify.ico'
    if falcon.exists():
        shutil.copy2(falcon, DOCS / 'icon.png')
    if ico.exists():
        shutil.copy2(ico, DOCS / 'icon.ico')
    print('[ok] icon.png + icon.ico synced from canonical branding')


def make_banner():
    W, H = 1280, 420
    bg = Image.new('RGB', (W, H), '#0A0D14')
    d = ImageDraw.Draw(bg)

    # Ambient subtle gradient
    for y in range(H):
        t = y / (H - 1)
        r = int(10 + (14 - 10) * t)
        g = int(13 + (19 - 13) * t)
        b = int(20 + (31 - 20) * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))

    # Glow overlay
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for rad in range(260, 0, -20):
        alpha = int((1.0 - rad / 260) * 45)
        gd.ellipse([140 - rad, 210 - rad, 140 + rad, 210 + rad], fill=(37, 99, 235, alpha))
        gd.ellipse([640 - rad * 2, -100 - rad, 640 + rad * 2, 100 + rad], fill=(6, 182, 212, alpha // 3))

    bg = Image.alpha_composite(bg.convert('RGBA'), glow)
    d = ImageDraw.Draw(bg)

    # Falcon logo
    falcon_path = BRANDING / 'tukdify_falcon_256.png'
    if falcon_path.exists():
        falcon = Image.open(falcon_path).convert('RGBA').resize((190, 190), Image.LANCZOS)
        bg.alpha_composite(falcon, (75, 115))

    font_title = _font('LiberationSans-Bold', 58)
    font_sub = _font('LiberationSans-Regular', 24)
    font_badge = _font('LiberationSans-Bold', 18)

    d.text((310, 110), 'Tukdify MultiCompressor', font=font_title, fill='#F8FAFC')
    d.text((315, 185), 'Universal Media Optimizer — Fast, 100% Offline & Private', font=font_sub, fill='#94A3B8')

    badges = [
        ('🎯 Target Size Solver', '#2563EB', '#F8FAFC'),
        ('🎬 Video · 🖼️ Image · 🎵 Audio · 📄 PDF · 📦 7Z', '#0E131F', '#06B6D4'),
        ('⚡ Multi-Core Engine', '#0E131F', '#10B981'),
        ('🔒 100% Offline & Private', '#0E131F', '#F8FAFC'),
    ]

    bx = 315
    by = 240
    for text, bgcolor, textcolor in badges:
        tw = d.textlength(text, font=font_badge)
        bh = 38
        d.rounded_rectangle([bx, by, bx + tw + 28, by + bh], radius=10, fill=bgcolor, outline='#1E293B', width=1)
        d.text((bx + 14, by + 8), text, font=font_badge, fill=textcolor)
        bx += tw + 28 + 14
        if bx > W - 150:
            bx = 315
            by += bh + 12

    bg.convert('RGB').save(DOCS / 'banner.png', quality=95)
    print('[ok] banner.png generated')


if __name__ == '__main__':
    make_icons()
    make_banner()
