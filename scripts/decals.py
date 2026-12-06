"""Things that do not belong in an ancient temple, painted onto the wall atlas
(wallTexture). All drawn from scratch here.

Where each part of the atlas shows in the game (found with marker tests):
- (512..767, 0..255)   the path floor, one 256x256 tile per floor block
- (512..767, 640..700) the stone bands on the temple gates
- (768..895, 640..767) the walls that close the path at turns
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from bidi.algorithm import get_display

FONT = 'C:/Windows/Fonts/ahronbd.ttf'


def _paint(base, layer, opacity=0.9, grain_seed=1):
    """Composite a paint layer with worn, grainy alpha so it looks painted on stone."""
    rng = np.random.default_rng(grain_seed)
    a = np.asarray(layer.split()[3], np.float32) / 255
    g = rng.random((layer.height // 2 + 1, layer.width // 2 + 1))
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(layer.size, Image.BILINEAR), np.float32) / 255
    a = a * opacity * np.clip(0.55 + 0.6 * g, 0, 1)
    # let the stone's shading show through the paint
    lum = np.asarray(base.convert('L'), np.float32) / 255
    rgb = np.asarray(layer.convert('RGB'), np.float32) * (0.55 + 0.6 * lum)[..., None]
    out = np.asarray(base.convert('RGBA'), np.float32).copy()
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + rgb.clip(0, 255) * a[..., None]
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


def road_markings(img):
    """Highway paint on the temple floor: white dashed centre line, yellow edge lines."""
    x0, y0 = 512, 0
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # the floor tile is mapped sideways: texture x runs along the path
    cy = y0 + 128
    for xa, xb in ((x0 + 24, x0 + 104), (x0 + 152, x0 + 232)):
        d.rectangle([xa, cy - 6, xb, cy + 6], fill=(250, 250, 245, 255))
    for ey in (y0 + 14, y0 + 242):
        d.rectangle([x0, ey - 4, x0 + 255, ey + 4], fill=(255, 205, 30, 255))
    return _paint(img, layer, 0.85, 3)


def _train(w, h):
    """Little side-view train pictogram (white on transparent)."""
    S = 4
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (255, 255, 255, 255)
    W, H = w * S, h * S
    # loco body, cab, chimney, wheels
    d.rounded_rectangle([0.05 * W, 0.35 * H, 0.62 * W, 0.78 * H], radius=0.06 * H, fill=c)
    d.rectangle([0.42 * W, 0.12 * H, 0.62 * W, 0.4 * H], fill=c)
    d.rectangle([0.12 * W, 0.12 * H, 0.2 * W, 0.38 * H], fill=c)
    d.rounded_rectangle([0.66 * W, 0.4 * H, 0.98 * W, 0.78 * H], radius=0.05 * H, fill=c)
    for wx in (0.15, 0.32, 0.52, 0.74, 0.9):
        r = 0.11 * H
        d.ellipse([wx * W - r, 0.8 * H - r, wx * W + r, 0.8 * H + r], fill=c)
    d.rectangle([0.62 * W, 0.6 * H, 0.66 * W, 0.66 * H], fill=c)
    return im.resize((w, h), Image.LANCZOS)


def station_sign(img):
    """Blue station sign on the gate bands: 'תחנת טמבל רץ' with a train."""
    x0, y0, w, h = 516, 644, 248, 56
    S = 4
    sign = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(sign)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=8 * S, fill=(25, 75, 160, 255),
                        outline=(245, 245, 245, 255), width=3 * S)
    f = ImageFont.truetype(FONT, 30 * S)
    text = get_display('תחנת טמבל רץ')
    l, t, r, b = f.getbbox(text)
    tx = w * S - 12 * S - (r - l) - l
    d.text((tx, (h * S - (b - t)) // 2 - t), text, font=f, fill=(255, 255, 255, 255))
    sign = sign.resize((w, h), Image.LANCZOS)
    tr = _train(58, 34)
    sign.alpha_composite(tr, (12, (h - 34) // 2))
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.alpha_composite(sign, (x0, y0))
    return _paint(img, layer, 0.95, 5)


def graffiti(img):
    """Spray-painted 'טמבל היה פה' on the walls at the turns."""
    x0, y0, w, h = 770, 650, 124, 110
    S = 3
    g = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    f = ImageFont.truetype(FONT, 40 * S)
    lines = [get_display('טמבל'), get_display('היה פה')]
    y = 6 * S
    for i, line in enumerate(lines):
        l, t, r, b = f.getbbox(line)
        x = (w * S - (r - l)) // 2 - l
        d.text((x, y - t), line, font=f, fill=(230, 30, 60, 255), stroke_width=1 * S, stroke_fill=(20, 20, 20, 255))
        y += (b - t) + 14 * S
    g = g.rotate(-5, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.3 * S))
    g = g.resize((w, h), Image.LANCZOS)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.alpha_composite(g, (x0, y0))
    return _paint(img, layer, 0.95, 7)


def apply(img):
    img = road_markings(img)
    img = station_sign(img)
    img = graffiti(img)
    return img


if __name__ == '__main__':
    import sys
    im = apply(Image.open(sys.argv[1]))
    im.crop((512, 0, 1024, 768)).save(sys.argv[2])
