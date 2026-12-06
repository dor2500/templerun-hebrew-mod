"""Original Subway Surfers-inspired cartoon portraits (Jake, Tricky, Fresh) drawn with PIL.

Replaces Zack Wonder, Scarlett Fox, and Barry Bones in the character-portrait atlases.
"""
import numpy as np
from PIL import Image, ImageDraw

S = 4
OUT = (34, 24, 20, 255)
WHITE = (250, 250, 248, 255)

CELLS = {
    'jake': (166, 332, 244, 422),      # Zack Wonder slot
    'tricky': (352, 423, 419, 512),    # Scarlett Fox slot
    'fresh': (273, 429, 351, 512),     # Barry Bones slot
}


def _draw_jake(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    skin = (232, 182, 140, 255)
    skin_sh = (198, 144, 102, 255)
    hoodie = (38, 118, 224, 255)
    hoodie_sh = (24, 82, 170, 255)
    cap_red = (224, 44, 44, 255)
    cap_sh = (168, 26, 26, 255)
    hair = (112, 66, 32, 255)

    # hoodie shoulders + collar
    d.polygon([P(4, h), P(10, 66), P(25, 58), P(53, 58), P(68, 66), P(w - 4, h)], fill=hoodie, outline=OUT, width=lw)
    d.polygon([P(10, h), P(14, 70), P(24, 63), P(24, h)], fill=hoodie_sh)
    # white hoodie drawstrings
    d.line([P(32, 63), P(31, 82)], fill=WHITE, width=int(2.2 * S))
    d.line([P(46, 63), P(47, 82)], fill=WHITE, width=int(2.2 * S))
    # neck
    d.rectangle([P(32, 50), P(46, 64)], fill=skin_sh)
    # ears
    d.ellipse([P(17, 34), P(25, 45)], fill=skin, outline=OUT, width=lw)
    d.ellipse([P(53, 34), P(61, 45)], fill=skin, outline=OUT, width=lw)
    # face
    d.rounded_rectangle([P(22, 20), P(56, 56)], radius=14 * S, fill=skin, outline=OUT, width=lw)
    d.chord([P(22, 38), P(56, 57)], 0, 180, fill=skin_sh)
    d.rounded_rectangle([P(24, 20), P(54, 53)], radius=13 * S, fill=skin)
    # hair peeking from cap
    d.polygon([P(22, 24), P(55, 24), P(54, 32), P(46, 28), P(30, 28), P(22, 33)], fill=hair)
    # eyes & grin
    for ex in (32, 46):
        d.ellipse([P(ex - 3, 35), P(ex + 3, 41)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 1.4, 36.2), P(ex + 1.6, 39.8)], fill=(45, 95, 165, 255))
    d.arc([P(31, 43), P(47, 52)], 15, 165, fill=OUT, width=int(1.8 * S))
    # red baseball cap
    d.chord([P(18, 5), P(59, 34)], 180, 360, fill=cap_red, outline=OUT, width=lw)
    d.polygon([P(18, 22), P(60, 22), P(72, 27), P(56, 30), P(20, 27)], fill=cap_sh, outline=OUT, width=lw)
    d.rectangle([P(33, 12), P(45, 19)], fill=WHITE)
    return im.resize((w, h), Image.LANCZOS)


def _draw_tricky(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    skin = (242, 198, 164, 255)
    skin_sh = (212, 162, 128, 255)
    blonde = (242, 202, 78, 255)
    beanie = (224, 42, 48, 255)
    beanie_sh = (172, 26, 32, 255)
    top = (244, 244, 248, 255)

    # white top + teal collar
    d.polygon([P(4, h), P(9, 66), P(22, 58), P(45, 58), P(58, 66), P(w - 4, h)], fill=top, outline=OUT, width=lw)
    d.polygon([P(22, 58), P(33.5, 72), P(45, 58)], fill=skin)
    # blonde hair flowing down
    d.rounded_rectangle([P(12, 20), P(55, 68)], radius=12 * S, fill=blonde, outline=OUT, width=lw)
    # face
    d.rounded_rectangle([P(18, 20), P(49, 55)], radius=13 * S, fill=skin, outline=OUT, width=lw)
    # round glasses + eyes
    for ex in (27, 40):
        d.ellipse([P(ex - 4.2, 33), P(ex + 4.2, 41)], fill=WHITE, outline=(60, 60, 70, 255), width=int(1.6 * S))
        d.ellipse([P(ex - 1.5, 35.5), P(ex + 1.5, 38.5)], fill=(50, 130, 90, 255))
    d.line([P(31.2, 37), P(35.8, 37)], fill=(60, 60, 70, 255), width=int(1.5 * S))
    d.arc([P(27, 43), P(40, 50)], 20, 160, fill=OUT, width=int(1.6 * S))
    # red knit beanie
    d.chord([P(15, 3), P(52, 32)], 180, 360, fill=beanie, outline=OUT, width=lw)
    d.rounded_rectangle([P(14, 19), P(53, 27)], radius=4 * S, fill=beanie_sh, outline=OUT, width=lw)
    return im.resize((w, h), Image.LANCZOS)


def _draw_fresh(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    skin = (146, 94, 58, 255)
    skin_sh = (110, 66, 38, 255)
    hair = (24, 22, 26, 255)
    green = (42, 186, 84, 255)
    yellow = (245, 208, 48, 255)

    # green/yellow hip-hop jersey
    d.polygon([P(4, h), P(10, 62), P(24, 55), P(54, 55), P(68, 62), P(w - 4, h)], fill=green, outline=OUT, width=lw)
    d.polygon([P(26, 55), P(39, 72), P(52, 55)], fill=yellow, outline=OUT, width=S)
    # neck
    d.rectangle([P(32, 48), P(46, 60)], fill=skin_sh)
    # high-top fade hair
    d.polygon([P(21, 5), P(57, 5), P(55, 26), P(23, 26)], fill=hair, outline=OUT, width=lw)
    # face
    d.rounded_rectangle([P(22, 20), P(56, 54)], radius=13 * S, fill=skin, outline=OUT, width=lw)
    # cool sunglasses
    d.rounded_rectangle([P(23, 30), P(37, 39)], radius=2 * S, fill=(20, 20, 28, 255), outline=WHITE, width=S)
    d.rounded_rectangle([P(41, 30), P(55, 39)], radius=2 * S, fill=(20, 20, 28, 255), outline=WHITE, width=S)
    d.line([P(37, 34), P(41, 34)], fill=WHITE, width=int(1.5 * S))
    # smile
    d.arc([P(32, 41), P(46, 49)], 15, 165, fill=WHITE, width=int(1.6 * S))
    return im.resize((w, h), Image.LANCZOS)


def apply(atlas):
    im = atlas.convert('RGBA')
    drawers = {'jake': _draw_jake, 'tricky': _draw_tricky, 'fresh': _draw_fresh}
    for key, (x0, y0, x1, y1) in CELLS.items():
        w, h = x1 - x0, y1 - y0
        arr = np.array(im)
        arr[y0:y1, x0:x1] = 0
        im = Image.fromarray(arr, 'RGBA')
        im.paste(drawers[key](w, h), (x0, y0))
    return im
