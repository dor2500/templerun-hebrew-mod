"""Original cartoon portraits (SpongeBob, Patrick, Spider-Man, Batman) drawn with PIL.

Replaces Wally Nut, Sigur Frostbeard, Frost Pirate, and Edgar Twiggenbottom in the portrait atlases.
"""
import numpy as np
from PIL import Image, ImageDraw

S = 4
OUT = (30, 22, 18, 255)
WHITE = (252, 252, 250, 255)

CELLS = {
    'spongebob': (160, 240, 232, 339),   # Wally Nut slot
    'patrick': (91, 140, 175, 245),      # Sigur Frostbeard slot
    'spiderman': (90, 415, 195, 512),    # Frost Pirate slot
    'batman': (419, 428, 487, 512),      # Edgar Twiggenbottom slot
}


def _draw_spongebob(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    yellow = (252, 232, 48, 255)
    pore = (206, 184, 28, 255)
    brown = (128, 76, 36, 255)
    red = (224, 38, 38, 255)
    blue = (56, 154, 232, 255)

    # yellow sponge body
    d.rounded_rectangle([P(10, 8), P(w - 10, 74)], radius=6 * S, fill=yellow, outline=OUT, width=lw)
    # sponge pores
    for px, py, pr in ((16, 16, 3), (54, 15, 2.5), (15, 54, 2.5), (56, 56, 3)):
        d.ellipse([P(px - pr, py - pr), P(px + pr, py + pr)], fill=pore)
    # white shirt + brown shorts
    d.rectangle([P(11, 66), P(w - 11, 80)], fill=WHITE, outline=OUT, width=lw)
    d.rectangle([P(11, 78), P(w - 11, h - 2)], fill=brown, outline=OUT, width=lw)
    # red tie
    d.polygon([P(33, 66), P(39, 66), P(41, 84), P(36, 90), P(31, 84)], fill=red, outline=OUT, width=S)
    # big blue eyes
    for ex in (27, 45):
        d.ellipse([P(ex - 8, 22), P(ex + 8, 40)], fill=WHITE, outline=OUT, width=lw)
        d.ellipse([P(ex - 4, 27), P(ex + 4, 35)], fill=blue, outline=OUT, width=S)
        d.ellipse([P(ex - 2, 29), P(ex + 2, 33)], fill=OUT)
    # nose
    d.ellipse([P(33, 36), P(39, 44)], fill=yellow, outline=OUT, width=S)
    # big smile + two buck teeth
    d.arc([P(18, 36), P(54, 58)], 15, 165, fill=OUT, width=int(2 * S))
    d.rectangle([P(29, 51), P(35, 58)], fill=WHITE, outline=OUT, width=S)
    d.rectangle([P(37, 51), P(43, 58)], fill=WHITE, outline=OUT, width=S)
    return im.resize((w, h), Image.LANCZOS)


def _draw_patrick(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    pink = (248, 152, 168, 255)
    shorts = (134, 214, 72, 255)
    purple = (148, 72, 198, 255)

    # cone starfish head/body
    d.polygon([P(42, 6), P(66, 44), P(74, 88), P(10, 88), P(18, 44)], fill=pink, outline=OUT, width=lw)
    # green shorts at bottom
    d.rectangle([P(10, 82), P(74, h - 2)], fill=shorts, outline=OUT, width=lw)
    d.ellipse([P(20, 86), P(30, 95)], fill=purple)
    d.ellipse([P(52, 88), P(62, 97)], fill=purple)
    # eyes & goofy eyebrows
    for ex in (32, 50):
        d.ellipse([P(ex - 7, 32), P(ex + 7, 48)], fill=WHITE, outline=OUT, width=lw)
        d.ellipse([P(ex - 2.5, 38), P(ex + 2.5, 43)], fill=OUT)
    d.line([P(24, 27), P(36, 30)], fill=OUT, width=2 * S)
    d.line([P(46, 30), P(58, 27)], fill=OUT, width=2 * S)
    # big happy mouth
    d.chord([P(24, 52), P(60, 74)], 0, 180, fill=(168, 36, 56, 255), outline=OUT, width=lw)
    return im.resize((w, h), Image.LANCZOS)


def _draw_spiderman(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    red = (224, 32, 38, 255)
    blue = (32, 72, 178, 255)

    # shoulders (red/blue suit)
    d.polygon([P(6, h), P(16, 66), P(88, 66), P(w - 6, h)], fill=blue, outline=OUT, width=lw)
    d.polygon([P(32, 66), P(52, 92), P(72, 66)], fill=red, outline=OUT, width=lw)
    # mask head
    d.ellipse([P(22, 8), P(82, 74)], fill=red, outline=OUT, width=lw)
    # web lines
    cx, cy = 52, 42
    for ang_x, ang_y in ((24, 20), (80, 20), (22, 52), (82, 52), (52, 8), (52, 74)):
        d.line([P(cx, cy), P(ang_x, ang_y)], fill=OUT, width=S)
    d.arc([P(28, 16), P(76, 66)], 0, 360, fill=OUT, width=S)
    # white angular Spider-Man eyes
    d.polygon([P(27, 32), P(47, 40), P(44, 50), P(30, 44)], fill=WHITE, outline=OUT, width=lw)
    d.polygon([P(77, 32), P(57, 40), P(60, 50), P(74, 44)], fill=WHITE, outline=OUT, width=lw)
    return im.resize((w, h), Image.LANCZOS)


def _draw_batman(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)

    cowl = (32, 36, 48, 255)
    cape = (22, 24, 34, 255)
    skin = (232, 184, 146, 255)
    gold = (242, 200, 44, 255)

    # cape & chest
    d.polygon([P(2, h), P(10, 60), P(58, 60), P(w - 2, h)], fill=cape, outline=OUT, width=lw)
    d.ellipse([P(24, 65), P(44, 77)], fill=gold, outline=OUT, width=S)
    # bat ears
    d.polygon([P(16, 28), P(18, 4), P(28, 22)], fill=cowl, outline=OUT, width=lw)
    d.polygon([P(52, 28), P(50, 4), P(40, 22)], fill=cowl, outline=OUT, width=lw)
    # cowl head
    d.rounded_rectangle([P(16, 16), P(52, 60)], radius=12 * S, fill=cowl, outline=OUT, width=lw)
    # jaw
    d.polygon([P(20, 42), P(48, 42), P(45, 58), P(23, 58)], fill=skin, outline=OUT, width=lw)
    d.line([P(28, 51), P(40, 51)], fill=OUT, width=int(1.6 * S))
    # glowing white eyes
    d.polygon([P(21, 32), P(31, 36), P(23, 39)], fill=WHITE)
    d.polygon([P(47, 32), P(37, 36), P(45, 39)], fill=WHITE)
    return im.resize((w, h), Image.LANCZOS)


def apply(atlas):
    im = atlas.convert('RGBA')
    drawers = {
        'spongebob': _draw_spongebob,
        'patrick': _draw_patrick,
        'spiderman': _draw_spiderman,
        'batman': _draw_batman,
    }
    for key, (x0, y0, x1, y1) in CELLS.items():
        w, h = x1 - x0, y1 - y0
        arr = np.array(im)
        arr[y0:y1, x0:x1] = 0
        im = Image.fromarray(arr, 'RGBA')
        im.paste(drawers[key](w, h), (x0, y0))
    return im
