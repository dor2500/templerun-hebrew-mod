"""Hebrew end-of-run messages in the InterfaceTexture2x atlas
(the sprites messageHighScore / messageNiceJob / messageTryAgain)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from bidi.algorithm import get_display

FONT = 'C:/Windows/Fonts/ahronbd.ttf'
MESSAGES = {
    # sprite rect (x, y, w, h) in the 1024 atlas : text
    (483, 761, 293, 53): 'שיא חדש!',
    (692, 841, 240, 52): 'כל הכבוד!',
    (418, 885, 272, 53): 'נסה שוב!',
}


def draw_label(text, w, h, fill_tex=None):
    S = 4
    W, H = w * S, h * S
    vis = get_display(text)
    stroke = 3 * S
    size = H
    while True:
        f = ImageFont.truetype(FONT, size)
        l, t, r, b = f.getbbox(vis, stroke_width=stroke)
        if (r - l) <= W - 4 * S and (b - t) <= H - 2 * S:
            break
        size -= 4
    mask = Image.new('L', (W, H), 0)
    ox = (W - (r - l)) // 2 - l
    oy = (H - (b - t)) // 2 - t
    ImageDraw.Draw(mask).text((ox, oy), vis, font=f, fill=255)
    outline = Image.new('L', (W, H), 0)
    ImageDraw.Draw(outline).text((ox, oy), vis, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
    yy = np.linspace(0, 1, H)[:, None]
    rgb = np.zeros((H, W, 3), np.float32)
    rgb[..., 0] = 255 - 20 * yy
    rgb[..., 1] = 236 - 70 * yy
    rgb[..., 2] = 170 - 110 * yy
    fill = Image.fromarray(rgb.astype(np.uint8))
    if fill_tex is not None:          # the game's own lettering texture, sampled at build time
        fill = fill_tex.convert('RGB').resize((W, H))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ol = Image.new('RGBA', (W, H), (40, 18, 6, 255))
    ol.putalpha(outline)
    out.alpha_composite(ol)
    fl = fill.convert('RGBA')
    fl.putalpha(mask)
    out.alpha_composite(fl)
    return out.resize((w, h), Image.LANCZOS)


def apply(atlas):
    im = atlas.convert('RGBA')
    import artfill
    texs = {r: artfill.texture_from(im.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])), (r[2], r[3]), min_v=0.5)
            for r in MESSAGES}
    arr = np.array(im)
    for (x, y, w, h), text in MESSAGES.items():
        arr[y:y + h, x:x + w] = 0
    im = Image.fromarray(arr, 'RGBA')
    for (x, y, w, h), text in MESSAGES.items():
        im.alpha_composite(draw_label(text, w, h, texs[(x, y, w, h)]), (x, y))
    return im


if __name__ == '__main__':
    import sys
    rows = [draw_label(t, w, h) for (x, y, w, h), t in MESSAGES.items()]
    W = max(r.width for r in rows)
    bg = Image.new('RGBA', (W, sum(r.height + 6 for r in rows)), (70, 60, 45, 255))
    y = 0
    for r in rows:
        bg.alpha_composite(r, ((W - r.width) // 2, y))
        y += r.height + 6
    bg.resize((bg.width * 2, bg.height * 2)).save(sys.argv[1])
