"""Draw a Hebrew "Take the idol if you dare / Play!" title into the Russian cell
of the Idol_Localized atlas, reusing the idol picture from the English cell."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from bidi.algorithm import get_display

FONT = 'C:/Windows/Fonts/ahronbd.ttf'
RU = (253, 1226, 511, 1500)          # Russian cell in the atlas (x0, y0, x1, y1)
EN_IDOL = (566, 1300, 686, 1416)     # idol picture inside the English cell
EN_PLAY = (520, 1420, 750, 1499)     # English "PLAY!" lettering: source of the letter texture

TOP = ['קח את הפסל', 'אם אתה מעז!']
BOTTOM = 'שחק!'


def _text_layer(text, size, stroke, fill_tex=None):
    f = ImageFont.truetype(FONT, size)
    vis = get_display(text)
    l, t, r, b = f.getbbox(vis, stroke_width=stroke)
    w, h = r - l + 4, b - t + 4
    fill_mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(fill_mask).text((2 - l, 2 - t), vis, font=f, fill=255)
    out_mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(out_mask).text((2 - l, 2 - t), vis, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
    # warm gradient (yellow-orange top -> red-orange bottom) with a little grunge
    yy = np.linspace(0, 1, h)[:, None]
    rgb = np.zeros((h, w, 3), np.float32)
    rgb[..., 0] = 250 - 30 * yy
    rgb[..., 1] = 170 - 120 * yy
    rgb[..., 2] = 40 - 25 * yy
    rng = np.random.default_rng(7)
    noise = np.array(Image.fromarray((rng.random((h // 3 + 1, w // 3 + 1)) * 255).astype(np.uint8))
                     .resize((w, h), Image.BILINEAR), np.float32) / 255
    rgb *= (0.82 + 0.25 * noise)[..., None]
    if fill_tex is not None:          # the game's own lettering texture, sampled at build time
        rgb = np.asarray(fill_tex.convert('RGB').resize((w, h)), np.float32)
    fm = np.array(fill_mask, np.float32)[..., None] / 255
    dark = np.array([45, 12, 5], np.float32)
    rgb = rgb * fm + dark * (1 - fm)
    a = np.array(out_mask)
    return Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), a]), 'RGBA')


def _arch(img, depth):
    """Bend a text line into an arch: centre up, ends down."""
    w, h = img.size
    out = Image.new('RGBA', (w, h + depth), (0, 0, 0, 0))
    src = np.array(img)
    dst = np.array(out)
    for x in range(w):
        u = (x - w / 2) / (w / 2)
        dy = int(round(depth * u * u))
        dst[dy:dy + h, x] = src[:, x]
    return Image.fromarray(dst, 'RGBA')


def _fit(img, max_w):
    if img.width <= max_w:
        return img
    return img.resize((max_w, round(img.height * max_w / img.width)), Image.LANCZOS)


def make(atlas):
    """atlas: the Idol_Localized RGBA image. Returns a new image."""
    im = atlas.convert('RGBA')
    x0, y0, x1, y1 = RU
    cw, ch = x1 - x0, y1 - y0
    idol = im.crop(EN_IDOL)
    import artfill
    tex = artfill.texture_from(im.crop(EN_PLAY), (240, 80), min_s=0.5, min_v=0.35)
    cell = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))

    l1 = _fit(_arch(_text_layer(TOP[0], 40, 4, tex), 14), cw - 6)
    l2 = _fit(_arch(_text_layer(TOP[1], 34, 4, tex), 10), cw - 40)
    play = _fit(_text_layer(BOTTOM, 78, 5, tex), cw - 30)
    play = play.rotate(4, resample=Image.BICUBIC, expand=True)

    cell.alpha_composite(l1, ((cw - l1.width) // 2, 2))
    cell.alpha_composite(l2, ((cw - l2.width) // 2, 2 + l1.height - 8))
    iy = 2 + l1.height - 8 + l2.height - 4
    cell.alpha_composite(idol, ((cw - idol.width) // 2, iy))
    py = min(ch - play.height, iy + idol.height - 6)
    cell.alpha_composite(play, ((cw - play.width) // 2, py))

    im.paste(Image.new('RGBA', (cw, ch), (0, 0, 0, 0)), (x0, y0))
    im.alpha_composite(cell, (x0, y0))
    return im


if __name__ == '__main__':
    import sys
    src = Image.open(sys.argv[1])
    out = make(src)
    prev = Image.new('RGBA', (RU[2] - RU[0], RU[3] - RU[1]), (30, 30, 30, 255))
    prev.alpha_composite(out.crop(RU))
    prev.resize((prev.width * 2, prev.height * 2)).save(sys.argv[2])
