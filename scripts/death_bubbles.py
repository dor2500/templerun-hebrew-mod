"""Comic speech bubbles on the game-over pictures (deathIllustration textures)."""
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display

FONT = 'C:/Windows/Fonts/ahronbd.ttf'
LINES = ['אופס!', 'לא שוב...', 'איפה ההגה?!', 'מי שם פה קיר?', 'טמבל!', 'רגע, יש פה כביש?',
         'שכחתי לבלום', 'הרכבת איחרה...', 'זה לא נחשב!', 'אמא!!!']


def bubble(text, max_w):
    S = 4
    f = ImageFont.truetype(FONT, 26 * S)
    vis = get_display(text)
    l, t, r, b = f.getbbox(vis)
    tw, th = r - l, b - t
    pw, ph = tw + 36 * S, th + 30 * S
    im = Image.new('RGBA', (pw, ph + 22 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, pw - 1, ph - 1], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=3 * S)
    d.polygon([(pw * 0.25, ph - 14 * S), (pw * 0.18, ph + 20 * S), (pw * 0.4, ph - 8 * S)],
              fill=(255, 255, 255, 255), outline=(20, 20, 20, 255))
    d.line([(pw * 0.25, ph - 12 * S), (pw * 0.4, ph - 8 * S)], fill=(255, 255, 255, 255), width=4 * S)
    d.text(((pw - tw) // 2 - l, (ph - th) // 2 - t), vis, font=f, fill=(20, 20, 20, 255))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    return im


def apply(img, name):
    im = img.convert('RGBA')
    text = LINES[zlib.crc32(name.encode()) % len(LINES)]
    b = bubble(text, int(im.width * 0.45))
    im.alpha_composite(b, (im.width - b.width - 8, 6))
    return im


if __name__ == '__main__':
    import sys
    c = Image.new('RGBA', (520, 60 * len(LINES)), (90, 120, 150, 255))
    for i, t in enumerate(LINES):
        c.alpha_composite(bubble(t, 240), (10 + (i % 2) * 260, (i // 2) * 120))
    c.save(sys.argv[1])
