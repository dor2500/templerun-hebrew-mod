"""Original cartoon portraits drawn with PIL:
SpongeBob, Patrick, Spider-Man, Batman, Iron Man, Goku, Buzz Lightyear, and Luffy.
"""
import numpy as np
from PIL import Image, ImageDraw

S = 4
OUT = (30, 22, 18, 255)
WHITE = (252, 252, 250, 255)

CELLS = {
    'spongebob': (160, 240, 232, 339),   # Wally Nut
    'patrick': (91, 140, 175, 245),      # Sigur Frostbeard
    'spiderman': (90, 415, 195, 512),    # Frost Pirate
    'batman': (0, 48, 86, 140),      # Edgar Twiggenbottom
    'ironman': (89, 240, 165, 338),      # Karma Lee
    'goku': (89, 331, 165, 425),         # Kai Xiang
    'buzz': (89, 58, 165, 145),          # Selena Celeste (Astronaut)
    'luffy': (0, 236, 88, 335),          # Simone Davis
    'hulk': (0, 141, 84, 240),           # Carnifex
    'elsa': (245, 325, 340, 425),        # Ghost of Roanoke
    'flash': (173, 56, 243, 150),        # Nidhi Nirmal
    'superman': (0, 330, 88, 425),       # Chronos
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
    d.rounded_rectangle([P(10, 8), P(w - 10, 74)], radius=6 * S, fill=yellow, outline=OUT, width=lw)
    for px, py, pr in ((16, 16, 3), (54, 15, 2.5), (15, 54, 2.5), (56, 56, 3)):
        d.ellipse([P(px - pr, py - pr), P(px + pr, py + pr)], fill=pore)
    d.rectangle([P(11, 66), P(w - 11, 80)], fill=WHITE, outline=OUT, width=lw)
    d.rectangle([P(11, 78), P(w - 11, h - 2)], fill=brown, outline=OUT, width=lw)
    d.polygon([P(33, 66), P(39, 66), P(41, 84), P(36, 90), P(31, 84)], fill=red, outline=OUT, width=S)
    for ex in (27, 45):
        d.ellipse([P(ex - 8, 22), P(ex + 8, 40)], fill=WHITE, outline=OUT, width=lw)
        d.ellipse([P(ex - 4, 27), P(ex + 4, 35)], fill=blue, outline=OUT, width=S)
        d.ellipse([P(ex - 2, 29), P(ex + 2, 33)], fill=OUT)
    d.ellipse([P(33, 36), P(39, 44)], fill=yellow, outline=OUT, width=S)
    d.arc([P(18, 36), P(54, 58)], 15, 165, fill=OUT, width=2 * S)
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
    d.polygon([P(42, 6), P(66, 44), P(74, 88), P(10, 88), P(18, 44)], fill=pink, outline=OUT, width=lw)
    d.rectangle([P(10, 82), P(74, h - 2)], fill=shorts, outline=OUT, width=lw)
    d.ellipse([P(20, 86), P(30, 95)], fill=purple)
    d.ellipse([P(52, 88), P(62, 97)], fill=purple)
    for ex in (32, 50):
        d.ellipse([P(ex - 7, 32), P(ex + 7, 48)], fill=WHITE, outline=OUT, width=lw)
        d.ellipse([P(ex - 2.5, 38), P(ex + 2.5, 43)], fill=OUT)
    d.line([P(24, 27), P(36, 30)], fill=OUT, width=2 * S)
    d.line([P(46, 30), P(58, 27)], fill=OUT, width=2 * S)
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
    d.polygon([P(6, h), P(16, 66), P(88, 66), P(w - 6, h)], fill=blue, outline=OUT, width=lw)
    d.polygon([P(32, 66), P(52, 92), P(72, 66)], fill=red, outline=OUT, width=lw)
    d.ellipse([P(22, 8), P(82, 74)], fill=red, outline=OUT, width=lw)
    cx, cy = 52, 42
    for ax, ay in ((24, 20), (80, 20), (22, 52), (82, 52), (52, 8), (52, 74)):
        d.line([P(cx, cy), P(ax, ay)], fill=OUT, width=S)
    d.arc([P(28, 16), P(76, 66)], 0, 360, fill=OUT, width=S)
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
    d.polygon([P(2, h), P(10, 60), P(58, 60), P(w - 2, h)], fill=cape, outline=OUT, width=lw)
    d.ellipse([P(24, 65), P(44, 77)], fill=gold, outline=OUT, width=S)
    d.polygon([P(16, 28), P(18, 4), P(28, 22)], fill=cowl, outline=OUT, width=lw)
    d.polygon([P(52, 28), P(50, 4), P(40, 22)], fill=cowl, outline=OUT, width=lw)
    d.rounded_rectangle([P(16, 16), P(52, 60)], radius=12 * S, fill=cowl, outline=OUT, width=lw)
    d.polygon([P(20, 42), P(48, 42), P(45, 58), P(23, 58)], fill=skin, outline=OUT, width=lw)
    d.line([P(28, 51), P(40, 51)], fill=OUT, width=int(1.6 * S))
    d.polygon([P(21, 32), P(31, 36), P(23, 39)], fill=WHITE)
    d.polygon([P(47, 32), P(37, 36), P(45, 39)], fill=WHITE)
    return im.resize((w, h), Image.LANCZOS)


def _draw_ironman(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    red = (198, 28, 32, 255)
    gold = (242, 194, 48, 255)
    cyan = (120, 238, 255, 255)
    d.polygon([P(4, h), P(12, 64), P(w - 12, 64), P(w - 4, h)], fill=red, outline=OUT, width=lw)
    d.ellipse([P(30, 72), P(46, 88)], fill=cyan, outline=OUT, width=lw)
    d.rounded_rectangle([P(16, 10), P(w - 16, 64)], radius=14 * S, fill=red, outline=OUT, width=lw)
    d.polygon([P(21, 20), P(55, 20), P(53, 54), P(45, 62), P(31, 62), P(23, 54)], fill=gold, outline=OUT, width=lw)
    d.polygon([P(24, 34), P(35, 36), P(33, 41), P(25, 40)], fill=cyan, outline=OUT, width=S)
    d.polygon([P(52, 34), P(41, 36), P(43, 41), P(51, 40)], fill=cyan, outline=OUT, width=S)
    d.line([P(32, 53), P(44, 53)], fill=OUT, width=int(1.6 * S))
    return im.resize((w, h), Image.LANCZOS)


def _draw_goku(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    orange = (242, 118, 28, 255)
    blue = (34, 78, 184, 255)
    gold = (252, 224, 56, 255)
    skin = (238, 188, 146, 255)
    d.polygon([P(4, h), P(12, 64), P(w - 12, 64), P(w - 4, h)], fill=orange, outline=OUT, width=lw)
    d.polygon([P(24, 64), P(38, 86), P(52, 64)], fill=blue, outline=OUT, width=lw)
    # Super Saiyan spiky hair
    d.polygon([P(10, 42), P(4, 22), P(22, 24), P(26, 4), P(38, 18), P(50, 4), P(54, 24), P(72, 22), P(66, 42)], fill=gold, outline=OUT, width=lw)
    d.rounded_rectangle([P(18, 26), P(w - 18, 66)], radius=11 * S, fill=skin, outline=OUT, width=lw)
    for ex in (29, 47):
        d.ellipse([P(ex - 4, 39), P(ex + 4, 46)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 2, 41), P(ex + 2, 45)], fill=(48, 178, 152, 255))
    d.line([P(23, 35), P(35, 38)], fill=gold, width=2 * S)
    d.line([P(41, 38), P(53, 35)], fill=gold, width=2 * S)
    d.arc([P(30, 50), P(46, 58)], 10, 170, fill=OUT, width=int(1.6 * S))
    return im.resize((w, h), Image.LANCZOS)


def _draw_buzz(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    purple = (118, 56, 168, 255)
    green = (128, 206, 56, 255)
    skin = (236, 186, 148, 255)
    d.polygon([P(4, h), P(10, 60), P(w - 10, 60), P(w - 4, h)], fill=WHITE, outline=OUT, width=lw)
    d.polygon([P(16, 62), P(38, 76), P(60, 62)], fill=green, outline=OUT, width=lw)
    d.rounded_rectangle([P(14, 10), P(w - 14, 60)], radius=15 * S, fill=purple, outline=OUT, width=lw)
    d.rounded_rectangle([P(20, 16), P(w - 20, 56)], radius=11 * S, fill=skin, outline=OUT, width=lw)
    for ex in (30, 46):
        d.ellipse([P(ex - 3.5, 29), P(ex + 3.5, 36)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 1.5, 31), P(ex + 1.5, 34.5)], fill=(52, 128, 204, 255))
    d.arc([P(30, 39), P(46, 48)], 15, 165, fill=OUT, width=int(1.6 * S))
    return im.resize((w, h), Image.LANCZOS)


def _draw_luffy(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    straw = (242, 208, 92, 255)
    red = (218, 38, 38, 255)
    skin = (236, 188, 148, 255)
    hair = (28, 24, 24, 255)
    d.polygon([P(8, h), P(14, 66), P(w - 14, 66), P(w - 8, h)], fill=red, outline=OUT, width=lw)
    d.polygon([P(32, 66), P(44, h), P(56, 66)], fill=skin)
    d.rounded_rectangle([P(22, 26), P(w - 22, 66)], radius=12 * S, fill=skin, outline=OUT, width=lw)
    d.polygon([P(22, 28), P(w - 22, 28), P(w - 20, 38), P(20, 38)], fill=hair)
    for ex in (34, 54):
        d.ellipse([P(ex - 3.5, 39), P(ex + 3.5, 45)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 1.5, 40.5), P(ex + 1.5, 43.5)], fill=OUT)
    d.line([P(31, 48), P(37, 51)], fill=OUT, width=S)  # scar
    d.chord([P(32, 50), P(56, 62)], 0, 180, fill=WHITE, outline=OUT, width=lw)
    # straw hat
    d.ellipse([P(4, 22), P(w - 4, 34)], fill=straw, outline=OUT, width=lw)
    d.chord([P(20, 6), P(w - 20, 30)], 180, 360, fill=straw, outline=OUT, width=lw)
    d.rectangle([P(20, 20), P(w - 20, 25)], fill=red, outline=OUT, width=S)
    return im.resize((w, h), Image.LANCZOS)




def _draw_hulk(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    green = (72, 174, 58, 255)
    hair = (22, 30, 22, 255)
    d.polygon([P(2, h), P(8, 56), P(w - 8, 56), P(w - 2, h)], fill=green, outline=OUT, width=lw)
    d.rounded_rectangle([P(14, 14), P(w - 14, 64)], radius=10 * S, fill=green, outline=OUT, width=lw)
    d.polygon([P(14, 24), P(w - 14, 24), P(w - 16, 10), P(16, 10)], fill=hair, outline=OUT, width=lw)
    d.line([P(24, 32), P(36, 36)], fill=OUT, width=2 * S)
    d.line([P(48, 36), P(60, 32)], fill=OUT, width=2 * S)
    for ex in (29, 55):
        d.ellipse([P(ex - 4, 37), P(ex + 4, 43)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 1.5, 39), P(ex + 1.5, 42)], fill=OUT)
    d.rectangle([P(28, 50), P(56, 57)], fill=WHITE, outline=OUT, width=lw)
    return im.resize((w, h), Image.LANCZOS)


def _draw_elsa(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    ice = (118, 212, 248, 255)
    blonde = (246, 232, 168, 255)
    skin = (246, 208, 184, 255)
    d.polygon([P(8, h), P(16, 62), P(w - 16, 62), P(w - 8, h)], fill=ice, outline=OUT, width=lw)
    d.rounded_rectangle([P(20, 12), P(w - 20, 68)], radius=14 * S, fill=blonde, outline=OUT, width=lw)
    d.rounded_rectangle([P(24, 18), P(w - 24, 58)], radius=12 * S, fill=skin, outline=OUT, width=lw)
    for ex in (36, 58):
        d.ellipse([P(ex - 4.5, 34), P(ex + 4.5, 42)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 2, 36), P(ex + 2, 40)], fill=(70, 168, 232, 255))
    d.arc([P(38, 45), P(56, 53)], 15, 165, fill=(198, 72, 92, 255), width=int(1.6 * S))
    return im.resize((w, h), Image.LANCZOS)


def _draw_flash(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    red = (218, 28, 28, 255)
    gold = (250, 206, 48, 255)
    skin = (236, 188, 150, 255)
    d.polygon([P(4, h), P(12, 62), P(w - 12, 62), P(w - 4, h)], fill=red, outline=OUT, width=lw)
    d.ellipse([P(26, 68), P(44, 86)], fill=WHITE, outline=gold, width=lw)
    d.rounded_rectangle([P(14, 10), P(w - 14, 58)], radius=14 * S, fill=red, outline=OUT, width=lw)
    d.polygon([P(18, 40), P(w - 18, 40), P(w - 22, 58), P(22, 58)], fill=skin, outline=OUT, width=lw)
    for ex in (27, 43):
        d.ellipse([P(ex - 3.5, 31), P(ex + 3.5, 37)], fill=WHITE, outline=OUT, width=S)
    d.polygon([P(8, 28), P(16, 20), P(14, 38)], fill=gold, outline=OUT, width=S)
    d.polygon([P(w - 8, 28), P(w - 16, 20), P(w - 14, 38)], fill=gold, outline=OUT, width=S)
    return im.resize((w, h), Image.LANCZOS)


def _draw_superman(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    P = lambda x, y: (x * S, y * S)
    blue = (30, 86, 200, 255)
    red = (214, 36, 36, 255)
    gold = (248, 208, 48, 255)
    skin = (236, 186, 148, 255)
    hair = (24, 24, 30, 255)
    d.polygon([P(4, h), P(12, 60), P(w - 12, 60), P(w - 4, h)], fill=blue, outline=OUT, width=lw)
    d.polygon([P(30, 66), P(58, 66), P(44, 84)], fill=gold, outline=red, width=lw)
    d.rounded_rectangle([P(20, 14), P(w - 20, 58)], radius=12 * S, fill=skin, outline=OUT, width=lw)
    d.polygon([P(20, 22), P(w - 20, 22), P(w - 22, 10), P(22, 10)], fill=hair, outline=OUT, width=lw)
    d.arc([P(36, 18), P(48, 30)], 0, 180, fill=hair, width=2 * S)
    for ex in (34, 54):
        d.ellipse([P(ex - 3.5, 34), P(ex + 3.5, 40)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 1.5, 35.5), P(ex + 1.5, 38.5)], fill=blue)
    d.arc([P(36, 44), P(52, 52)], 15, 165, fill=OUT, width=int(1.6 * S))
    return im.resize((w, h), Image.LANCZOS)


def apply(atlas):
    im = atlas.convert('RGBA')
    drawers = {
        'spongebob': _draw_spongebob,
        'patrick': _draw_patrick,
        'spiderman': _draw_spiderman,
        'batman': _draw_batman,
        'ironman': _draw_ironman,
        'goku': _draw_goku,
        'buzz': _draw_buzz,
        'luffy': _draw_luffy,
        'hulk': _draw_hulk,
        'elsa': _draw_elsa,
        'flash': _draw_flash,
        'superman': _draw_superman,
    }
    for key, (x0, y0, x1, y1) in CELLS.items():
        w, h = x1 - x0, y1 - y0
        arr = np.array(im)
        arr[y0:y1, x0:x1] = 0
        im = Image.fromarray(arr, 'RGBA')
        im.paste(drawers[key](w, h), (x0, y0))
    return im
