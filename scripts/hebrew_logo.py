"""Draw the Hebrew main-menu logo "טמבל רץ" (a playful Hebrew name) and put it in
the mainMenuLogo@2x sprite of the egUI_Buttons2x_previous atlas.

The lettering is drawn from scratch: heavy Hebrew font stretched tall, warm
gradient with grain, cracks and drips, thick dark outline."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from bidi.algorithm import get_display

FONT = 'C:/Windows/Fonts/ahronbd.ttf'
RECT = (1015, 1698, 628, 350)      # x, y, w, h of mainMenuLogo@2x in the 2048 atlas
TEXT = 'טמבל רץ'


def _mask(w, h, rng):
    """White-on-black letter mask, stretched tall and bent into a gentle arch."""
    vis = get_display(TEXT)
    size = 220
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(vis)
    m = Image.new('L', (r - l + 20, b - t + 20), 0)
    ImageDraw.Draw(m).text((10 - l, 10 - t), vis, font=f, fill=255)
    m = m.resize((w - 40, int(h * 0.56)), Image.LANCZOS)
    # arch: ends sink down
    a = np.array(m)
    mw, mh = m.size
    out = np.zeros((h, w), np.uint8)
    for x in range(mw):
        u = (x - mw / 2) / (mw / 2)
        dy = int(26 + 42 * u * u)
        out[dy:dy + mh, x + 20] = a[:, x]
    mask = Image.fromarray(out)
    # drips: short columns hanging from the bottom edge of the letters
    arr = np.array(mask) > 128
    d = ImageDraw.Draw(mask)
    cols = np.where(arr.any(0))[0]
    for x in rng.choice(cols, 26, replace=False):
        ys = np.where(arr[:, x])[0]
        y0 = ys.max()
        ln = int(rng.integers(12, 46))
        wd = int(rng.integers(6, 14))
        d.rounded_rectangle([x - wd // 2, y0 - 6, x + wd // 2, min(h - 8, y0 + ln)], radius=wd // 2, fill=255)
    # rough edges
    blur = np.array(mask.filter(ImageFilter.GaussianBlur(2.2)), np.float32)
    noise = rng.random((h // 3 + 1, w // 3 + 1)) - 0.5
    noise = np.array(Image.fromarray(((noise + 0.5) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) - 127
    mask = Image.fromarray(((blur + noise * 0.4) > 128).astype(np.uint8) * 255)
    return mask


def draw(w=RECT[2], h=RECT[3], seed=11, fill_tex=None):
    rng = np.random.default_rng(seed)
    mask = _mask(w, h, rng)
    m = np.array(mask, np.float32) / 255

    # fill: yellow top -> deep orange bottom, with grain
    yy = np.linspace(0, 1, h)[:, None]
    rgb = np.zeros((h, w, 3), np.float32)
    rgb[..., 0] = 255 - 25 * yy
    rgb[..., 1] = 205 - 125 * yy
    rgb[..., 2] = 40 - 30 * yy
    grain = rng.random((h // 4 + 1, w // 4 + 1))
    grain = np.array(Image.fromarray((grain * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    rgb *= (0.78 + 0.3 * grain)[..., None]
    fill = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    if fill_tex is not None:          # the game's own letter texture, sampled at build time
        fill = fill_tex.convert('RGB').resize((w, h))

    # cracks inside the lower half of the letters
    cracks = Image.new('L', (w, h), 0)
    cd = ImageDraw.Draw(cracks)
    pts = np.argwhere(np.array(mask)[h // 2:] > 0)
    for _ in range(35):
        y, x = pts[rng.integers(len(pts))]
        y += h // 2
        path = [(x, y)]
        for _ in range(int(rng.integers(2, 5))):
            x += int(rng.integers(-14, 15)); y += int(rng.integers(-12, 13))
            path.append((x, y))
        cd.line(path, fill=255, width=3)
    cracks = ImageChops.multiply(cracks, mask)
    dark = Image.new('RGB', (w, h), (70, 25, 5))
    fill = Image.composite(dark, fill, cracks)

    # inner shading at the edges of each letter
    inner = mask.filter(ImageFilter.GaussianBlur(5))
    shade = (np.array(inner, np.float32) / 255)[..., None]
    fill = Image.fromarray((np.array(fill, np.float32) * (0.55 + 0.45 * shade)).clip(0, 255).astype(np.uint8))

    # outline + soft shadow
    outline = mask.filter(ImageFilter.MaxFilter(11))
    shadow = mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(6))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh.putalpha(shadow.point(lambda v: int(v * 0.6)))
    out.alpha_composite(sh, (4, 6))
    ol = Image.new('RGBA', (w, h), (30, 12, 4, 255))
    ol.putalpha(outline)
    out.alpha_composite(ol)
    fl = fill.convert('RGBA')
    fl.putalpha(mask)
    out.alpha_composite(fl)
    return out


def apply(atlas):
    im = atlas.convert('RGBA')
    x, y, w, h = RECT
    import artfill
    tex = artfill.texture_from(im.crop((x, y, x + w, y + h)), (w, h), min_s=0.45, min_v=0.45)
    arr = np.array(im)
    arr[y:y + h, x:x + w] = 0
    im = Image.fromarray(arr, 'RGBA')
    im.alpha_composite(draw(w, h, fill_tex=tex), (x, y))
    return im


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2:             # preview with the real texture: <out.png> <atlas.png>
        x, y, w, h = RECT
        logo = apply(Image.open(sys.argv[2])).crop((x, y, x + w, y + h))
    else:
        logo = draw()
    bg = Image.new('RGBA', logo.size, (95, 80, 55, 255))
    bg.alpha_composite(logo)
    bg.save(sys.argv[1])
