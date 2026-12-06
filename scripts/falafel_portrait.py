"""Original cartoon portrait for Falafel-Man, drawn from scratch with PIL.

A crispy falafel ball with a face, a parsley sprig on top, sitting in a pita
with a tahini drip. It replaces the conquistador's portrait cell
(storeItemConq@2x) in the two character-portrait atlases."""
import math
import numpy as np
from PIL import Image, ImageDraw

CELL = (0, 423, 96, 512)       # x0, y0, x1, y1 of the conquistador portrait in both atlases
S = 4

OUT = (52, 28, 12, 255)
CRUST = (176, 98, 34, 255)
CRUST_SH = (130, 64, 20, 255)
CRUST_HI = (214, 146, 66, 255)
PITA = (236, 206, 150, 255)
PITA_SH = (204, 164, 102, 255)
TAHINI = (250, 244, 226, 255)
PARSLEY = (70, 150, 52, 255)
PARSLEY_SH = (44, 108, 36, 255)
TOMATO = (214, 52, 40, 255)
WHITE = (252, 252, 248, 255)


def draw(w, h):
    W, H = w * S, h * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 2 * S

    def P(x, y):
        return (x * S, y * S)

    cx = w / 2
    # pita pocket (the "shoulders")
    d.chord([P(6, 52), P(w - 6, h + 30)], 180, 360, fill=PITA, outline=OUT, width=lw)
    d.chord([P(10, 60), P(w - 10, h + 30)], 200, 340, fill=PITA_SH)
    # salad peeking out of the pita
    for i, x in enumerate(range(12, w - 10, 9)):
        c = TOMATO if i % 3 == 1 else PARSLEY
        d.ellipse([P(x, 60), P(x + 9, 69)], fill=c, outline=OUT, width=S)
    # the falafel ball
    r = 27
    cy = 40
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], fill=CRUST, outline=OUT, width=lw)
    d.chord([P(cx - r + 2, cy - r + 6), P(cx + r - 2, cy + r - 1)], 20, 160, fill=CRUST_SH)
    d.ellipse([P(cx - r + 3, cy - r + 2), P(cx + r - 3, cy + r - 6)], fill=CRUST)
    d.ellipse([P(cx - 17, cy - 21), P(cx - 5, cy - 13)], fill=CRUST_HI)
    # crispy speckles
    rng = np.random.default_rng(8)
    for _ in range(70):
        a, rr = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 0.9))
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if abs(y - (cy + 2)) < 9 and abs(x - cx) < 17:
            continue          # keep the face clear
        s = rng.uniform(0.6, 1.4)
        c = CRUST_SH if rng.random() < 0.7 else CRUST_HI
        d.ellipse([P(x - s, y - s), P(x + s, y + s)], fill=c)
    # sesame seeds
    for x, y, a in ((cx - 10, cy - 18, 30), (cx + 6, cy - 22, -20), (cx + 15, cy - 12, 60)):
        seed = Image.new('RGBA', (8 * S, 4 * S), (0, 0, 0, 0))
        ImageDraw.Draw(seed).ellipse([0, 0, 8 * S - 1, 4 * S - 1], fill=TAHINI, outline=OUT, width=S // 2)
        seed = seed.rotate(a, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(seed, (int((x - 4) * S), int((y - 2) * S)))
    # eyes (with determined brows) and a big grin
    for ex in (cx - 8, cx + 8):
        d.ellipse([P(ex - 5, cy - 6), P(ex + 5, cy + 4)], fill=WHITE, outline=OUT, width=S)
        d.ellipse([P(ex - 2, cy - 3), P(ex + 2.5, cy + 2)], fill=OUT)
        d.ellipse([P(ex - 0.5, cy - 2.5), P(ex + 1, cy - 1)], fill=WHITE)
    d.line([P(cx - 13, cy - 10), P(cx - 4, cy - 8)], fill=OUT, width=2 * S)
    d.line([P(cx + 4, cy - 8), P(cx + 13, cy - 10)], fill=OUT, width=2 * S)
    d.chord([P(cx - 10, cy + 2), P(cx + 10, cy + 16)], 0, 180, fill=(120, 30, 20, 255), outline=OUT, width=S)
    d.rectangle([P(cx - 7, cy + 9), P(cx + 7, cy + 11)], fill=WHITE)
    # tahini drip from the top
    d.polygon([P(cx + 4, cy - 26), P(cx + 22, cy - 18), P(cx + 22, cy - 10), P(cx + 19, cy - 6),
               P(cx + 17, cy - 11), P(cx + 13, cy - 15), P(cx + 10, cy - 13), P(cx + 4, cy - 20)],
              fill=TAHINI, outline=OUT, width=S)
    # parsley sprig on top
    d.line([P(cx - 3, cy - 25), P(cx - 1, cy - 33)], fill=PARSLEY_SH, width=2 * S)
    for lx, ly in ((-8, -35), (-2, -39), (5, -35), (-1, -32)):
        d.ellipse([P(cx + lx - 4, cy + ly - 3), P(cx + lx + 4, cy + ly + 3)], fill=PARSLEY, outline=OUT, width=S)
    return im.resize((w, h), Image.LANCZOS)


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
    p = draw(CELL[2] - CELL[0], CELL[3] - CELL[1])
    bg = Image.new('RGBA', p.size, (60, 60, 60, 255))
    bg.alpha_composite(p)
    bg.resize((p.width * 4, p.height * 4), Image.NEAREST).save(sys.argv[1])
