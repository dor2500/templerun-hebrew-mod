"""Original cartoon portrait for Ariel, drawn from scratch with PIL.

It replaces the explorer's portrait cell in the two character-portrait atlases."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CELL = (192, 424, 273, 512)   # x0, y0, x1, y1 of the explorer portrait in both atlases
S = 4                          # supersampling

OUT = (40, 26, 18, 255)
SKIN = (222, 168, 124, 255)
SKIN_SH = (190, 132, 94, 255)
HAIR = (28, 24, 26, 255)
HAT = (214, 186, 128, 255)
HAT_SH = (176, 146, 92, 255)
BAND = (92, 104, 52, 255)
SHIRT = (178, 214, 240, 255)
SHIRT_SH = (132, 176, 214, 255)
WHITE = (250, 250, 246, 255)
BLUE = (30, 80, 170, 255)


def draw(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S
    cx = W // 2

    def P(x, y):
        return (x * S, y * S)

    # shoulders / shirt
    d.polygon([P(4, h), P(10, 70), P(26, 63), P(55, 63), P(71, 70), P(w - 4, h)], fill=SHIRT, outline=OUT, width=lw)
    d.polygon([P(10, h), P(14, 74), P(22, 68), P(22, h)], fill=SHIRT_SH)
    # collar V
    d.polygon([P(30, 63), P(40, 78), P(51, 63), P(46, 61), P(40, 70), P(35, 61)], fill=WHITE, outline=OUT, width=S)
    # neck
    d.rectangle([P(33, 52), P(48, 66)], fill=SKIN_SH)
    d.polygon([P(33, 60), P(40, 70), P(48, 60), P(48, 64), P(40, 72), P(33, 64)], fill=SKIN)
    # star of David pin on the shirt
    sx, sy, r = 60 * S, 77 * S, 4.2 * S
    for rot in (math.pi / 2, -math.pi / 2):
        pts = [(sx + r * math.cos(rot + k * 2 * math.pi / 3), sy - r * math.sin(rot + k * 2 * math.pi / 3)) for k in range(3)]
        d.polygon(pts, outline=BLUE, width=max(1, S))
    # ears
    d.ellipse([P(19, 33), P(27, 45)], fill=SKIN, outline=OUT, width=lw)
    d.ellipse([P(54, 33), P(62, 45)], fill=SKIN, outline=OUT, width=lw)
    # face
    d.rounded_rectangle([P(24, 18), P(57, 58)], radius=14 * S, fill=SKIN, outline=OUT, width=lw)
    d.chord([P(24, 40), P(57, 60)], 0, 180, fill=SKIN_SH)
    d.rounded_rectangle([P(26, 18), P(55, 55)], radius=13 * S, fill=SKIN)
    # hair under the hat
    d.polygon([P(24, 22), P(57, 22), P(57, 32), P(52, 27), P(29, 27), P(24, 34)], fill=HAIR)
    # eyebrows, eyes
    d.line([P(30, 33), P(37, 31)], fill=HAIR, width=2 * S)
    d.line([P(44, 31), P(51, 33)], fill=HAIR, width=2 * S)
    for ex in (33.5, 47.5):
        d.ellipse([P(ex - 3, 35), P(ex + 3, 40)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 1.4, 36), P(ex + 1.6, 39.5)], fill=(60, 40, 26, 255))
    # nose and smile
    d.line([P(40.5, 38), P(39, 45), P(42, 46)], fill=SKIN_SH, width=int(1.5 * S))
    d.arc([P(33, 44), P(48, 53)], 20, 160, fill=OUT, width=int(1.6 * S))
    # bush hat: brim, crown, band
    d.ellipse([P(6, 18), P(75, 30)], fill=HAT, outline=OUT, width=lw)
    d.ellipse([P(12, 22), P(69, 29)], fill=HAT_SH)
    d.rounded_rectangle([P(22, 3), P(59, 25)], radius=9 * S, fill=HAT, outline=OUT, width=lw)
    d.line([P(40, 5), P(40, 14)], fill=HAT_SH, width=2 * S)
    d.rectangle([P(23, 17), P(58, 22)], fill=BAND, outline=OUT, width=S)

    im = im.resize((w, h), Image.LANCZOS)
    return im


def apply(atlas):
    im = atlas.convert('RGBA')
    x0, y0, x1, y1 = CELL
    w, h = x1 - x0, y1 - y0
    arr = np.array(im)
    arr[y0:y1, x0:x1] = 0
    im = Image.fromarray(arr, 'RGBA')
    im.alpha_composite(draw(w, h), (x0, y0))
    return im


if __name__ == '__main__':
    import sys
    p = draw(81, 88)
    bg = Image.new('RGBA', p.size, (60, 60, 60, 255))
    bg.alpha_composite(p)
    bg.resize((324, 352), Image.NEAREST).save(sys.argv[1])
