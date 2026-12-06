"""Original visual restyle for the Hebrew mod.

- Runner (Guy, playerTexture): khaki shirt -> light blue/white, green trousers -> navy,
  red hair -> dark brown.
- Temple stone (wallTexture, terrainTexture): mossy green -> warm golden "Jerusalem stone".
"""
import numpy as np
from PIL import Image


def _hsv(img):
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255.0
    rgb, alpha = a[..., :3], a[..., 3:]
    hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(np.float32) / 255.0
    return hsv, alpha


def _back(hsv, alpha):
    rgb = np.asarray(Image.fromarray((np.clip(hsv, 0, 1) * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(np.float32) / 255.0
    return Image.fromarray((np.concatenate([rgb, alpha], -1) * 255).astype(np.uint8), 'RGBA')


def _smooth(mask, r=1):
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(r))
    return np.asarray(m).astype(np.float32) / 255.0


def restyle_runner(img):
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    h, w = H.shape
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    out = hsv.copy()

    # hair: saturated orange in the head region (top-right)
    hair = ((H > 5) & (H < 40) & (Sa > 0.5) & (xx > 0.62) & (yy < 0.42)).astype(np.float32)
    hair = _smooth(hair)
    out[..., 0] = out[..., 0] * (1 - hair) + (25 / 360) * hair
    out[..., 1] = out[..., 1] * (1 - hair) + 0.55 * hair
    out[..., 2] = out[..., 2] * (1 - hair) + (V * 0.45) * hair

    # trousers: dark green -> navy
    pants = ((H > 55) & (H < 170) & (V < 0.6) & (Sa > 0.15)).astype(np.float32)
    pants = _smooth(pants)
    out[..., 0] = out[..., 0] * (1 - pants) + (222 / 360) * pants
    out[..., 1] = out[..., 1] * (1 - pants) + np.clip(Sa * 1.3 + 0.25, 0, 0.8) * pants
    out[..., 2] = out[..., 2] * (1 - pants) + (V * 0.8) * pants

    # shirt: pale khaki/green -> light sky blue
    shirt = ((H > 50) & (H < 135) & (Sa < 0.65) & (V >= 0.45)).astype(np.float32)
    shirt = _smooth(shirt) * (1 - hair)
    out[..., 0] = out[..., 0] * (1 - shirt) + (205 / 360) * shirt
    out[..., 1] = out[..., 1] * (1 - shirt) + np.clip(Sa * 0.6 + 0.18, 0, 0.45) * shirt
    out[..., 2] = out[..., 2] * (1 - shirt) + np.clip(V * 1.08, 0, 1) * shirt
    return _back(out, alpha)


def restyle_stone(img):
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    out = hsv.copy()
    moss = np.clip((1 - np.abs(H - 95) / 60), 0, 1) * np.clip(Sa * 2, 0, 1)
    # every pixel drifts toward warm sandstone; mossy pixels move fully
    k = 0.55 + 0.45 * moss
    out[..., 0] = H / 360 * (1 - k) + (38 / 360) * k
    out[..., 1] = Sa * (1 - k) + np.clip(Sa * 0.7 + 0.12, 0, 0.5) * k
    out[..., 2] = np.clip(V * (1.0 + 0.15 * k), 0, 1)
    return _back(out, alpha)


def _recolor(hsv, mask, hue, sat_mul=1.0, sat_add=0.0, val_mul=1.0, max_sat=0.85):
    m = _smooth(mask.astype(np.float32))
    Sa, V = hsv[..., 1], hsv[..., 2]
    hsv[..., 0] = hsv[..., 0] * (1 - m) + (hue / 360) * m
    hsv[..., 1] = hsv[..., 1] * (1 - m) + np.clip(Sa * sat_mul + sat_add, 0, max_sat) * m
    hsv[..., 2] = hsv[..., 2] * (1 - m) + np.clip(V * val_mul, 0, 1) * m


def restyle_scarlett(img):
    """Olive trousers -> wine red; black leather jacket -> deep teal."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (H > 50) & (H < 110) & (Sa > 0.2) & (V > 0.15), 345, 1.1, 0.15, 0.85)
    _recolor(hsv, (V < 0.28) & (Sa < 0.5), 185, 0.0, 0.45, 1.35, 0.6)
    return _back(hsv, alpha)


def restyle_barry(img):
    """Blue jeans -> sand khaki; grey vest -> olive."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (H > 185) & (H < 250) & (Sa > 0.25), 38, 0.75, 0.05, 1.15, 0.55)
    vest = ((Sa < 0.35) | ((H > 170) & (H < 270))) & (V > 0.15) & (V < 0.85) & ~((H > 10) & (H < 50) & (Sa > 0.3))
    _recolor(hsv, vest, 78, 0.0, 0.28, 0.95, 0.4)
    return _back(hsv, alpha)


def restyle_zack(img):
    """Blue football kit -> crimson."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (H > 165) & (H < 260) & (Sa > 0.12), 352, 1.0, 0.0, 0.85, 0.9)
    return _back(hsv, alpha)


def restyle_karma(img):
    """Red dress -> emerald green; pink blossoms -> sky blue."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    h, w = H.shape
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    head = ((xx > 0.55) & (yy < 0.4)) | ((xx > 0.55) & (xx < 0.8) & (yy > 0.38) & (yy < 0.6))
    _recolor(hsv, ((H < 22) | (H > 338)) & (Sa > 0.62) & (V > 0.2) & ~head, 152, 0.9, 0.0, 0.8, 0.85)
    _recolor(hsv, (H > 300) & (H <= 340) & (Sa > 0.15), 205, 1.0, 0.1, 1.0, 0.7)
    return _back(hsv, alpha)


def restyle_francisco(img):
    """Green-grey armour -> blued steel."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (H > 60) & (H < 170) & (Sa > 0.08), 212, 1.2, 0.12, 1.05, 0.55)
    return _back(hsv, alpha)


def make_ariel(img):
    """Ariel, an original Israeli explorer painted over the explorer texture:
    white/sky-blue shirt, olive trousers, sand-coloured hat, black hair."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    h, w = H.shape
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    hair = (H > 5) & (H < 40) & (Sa > 0.68) & (V > 0.3) & (xx > 0.72) & (yy < 0.33)
    _recolor(hsv, hair, 30, 0.3, 0.0, 0.22, 0.4)
    lower_left = (xx < 0.4) & (yy > 0.44)
    skin = ((xx > 0.8) & (yy > 0.6)) | ((xx > 0.7) & (yy < 0.35))
    shirt = (H > 25) & (H < 120) & (Sa < 0.5) & (V > 0.4) & ~lower_left & ~hair & ~skin
    _recolor(hsv, shirt, 208, 0.5, 0.08, 1.12, 0.32)
    pants = lower_left & ~((H > 5) & (H < 30) & (Sa > 0.55))
    _recolor(hsv, pants, 75, 0.9, 0.18, 0.95, 0.5)
    leather = (H > 8) & (H < 35) & (Sa > 0.55) & (V < 0.6) & ~hair
    _recolor(hsv, leather, 36, 0.55, 0.05, 1.45, 0.5)
    return _back(hsv, alpha)


def make_falafel(img):
    """Falafel-Man, an original character painted over the conquistador texture:
    the armour becomes a crispy, speckled falafel crust, the plume becomes parsley,
    the gold trim becomes tahini and the striped breeches become pita."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    h, w = H.shape
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    metal = (H > 60) & (H < 175) & (Sa > 0.05)
    plume = metal & (xx > 0.74) & (yy < 0.14)
    gold = (H > 32) & (H < 62) & (Sa > 0.45) & (V > 0.45)
    trim = gold & (yy > 0.45)
    armour = ((xx > 0.33) & (yy > 0.4)) | ((xx < 0.45) & (yy > 0.32) & (yy < 0.5))
    red = ((H < 20) | (H > 330)) & (Sa > 0.35)
    crust = (metal | (armour & (Sa < 0.25))) & ~plume & ~trim & ~red
    pita = gold & (yy < 0.33) & (xx < 0.6)
    _recolor(hsv, crust, 27, 0.0, 0.78, 0.95, 0.85)
    _recolor(hsv, plume, 105, 0.0, 0.55, 0.8, 0.6)
    _recolor(hsv, trim, 42, 0.0, 0.18, 1.15, 0.2)
    _recolor(hsv, pita, 36, 0.0, 0.42, 1.05, 0.45)
    # crispy crust: dark fried speckles and light crumbs
    rng = np.random.default_rng(31)
    n = rng.random((h // 2 + 1, w // 2 + 1))
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255
    m = _smooth(crust.astype(np.float32))
    V = hsv[..., 2]
    V = V * (1 - m * 0.45 * (n < 0.12)) * (1 + m * 0.2 * (n > 0.9))
    hsv[..., 2] = np.clip(V, 0, 1)
    return _back(hsv, alpha)


def restyle_trees(img):
    """Jungle green -> autumn amber; bark and rock stay."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    k = np.clip(1 - np.abs(H - 95) / 45, 0, 1) * np.clip(Sa * 3, 0, 1)
    hsv[..., 0] = H / 360 * (1 - k) + (24 / 360) * k
    hsv[..., 1] = Sa * (1 - k) + np.clip(Sa * 1.1 + 0.1, 0, 0.85) * k
    hsv[..., 2] = np.clip(V * (1 + 0.15 * k), 0, 1)
    return _back(hsv, alpha)


def restyle_effects(img):
    """Orange fire/wing effects -> violet; power-up icons (left column) untouched."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    h, w = H.shape
    xx = np.mgrid[0:h, 0:w][1] / w
    yy = np.mgrid[0:h, 0:w][0] / h
    icons = (xx < 0.3) & (yy < 0.28)
    _recolor(hsv, (H > 8) & (H < 66) & (Sa > 0.4) & ~icons, 280, 0.95, 0.0, 1.0, 0.9)
    return _back(hsv, alpha)


def restyle_monkeys(img):
    """Dark olive demon-monkey fur -> red desert-fox fur; eyes and teeth stay."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    fur = (V > 0.06) & (V < 0.8) & (Sa > 0.08)
    _recolor(hsv, fur, 20, 1.6, 0.25, 1.7, 0.8)
    return _back(hsv, alpha)


def hawaii_runner(img):
    """Guy's new outfit, plus a Hawaiian flower print on the shirt."""
    from PIL import ImageDraw
    hsv, _ = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    h, w = H.shape
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    skin = (H > 8) & (H < 38) & (Sa > 0.25)
    shirt = (xx > 0.405) & (xx < 0.655) & ~skin & (V > 0.35)
    shirt = np.asarray(Image.fromarray((shirt * 255).astype(np.uint8)).filter(
        __import__('PIL.ImageFilter', fromlist=['x']).MinFilter(3))) > 127
    out = restyle_runner(img).convert('RGBA')
    S = 4
    layer = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rng = np.random.default_rng(21)
    pts = np.argwhere(shirt)
    cols = [(255, 90, 140, 255), (255, 230, 70, 255), (255, 255, 255, 255), (255, 120, 40, 255)]
    for _ in range(int(len(pts) / 70)):
        y, x = pts[rng.integers(len(pts))]
        r = rng.uniform(2.2, 3.6) * S
        c = cols[rng.integers(len(cols))]
        cx, cy = x * S, y * S
        for k in range(5):
            a = k * 2 * np.pi / 5 + rng.uniform(0, 1)
            px, py = cx + np.cos(a) * r * 0.8, cy + np.sin(a) * r * 0.8
            d.ellipse([px - r * 0.55, py - r * 0.55, px + r * 0.55, py + r * 0.55], fill=c)
        d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35], fill=(250, 200, 40, 255))
        # a leaf
        lx, ly = cx + r * 1.4, cy + r * 0.6
        d.ellipse([lx - r * 0.9, ly - r * 0.35, lx + r * 0.9, ly + r * 0.35], fill=(40, 150, 70, 255))
    layer = layer.resize((w, h), Image.LANCZOS)
    a = np.asarray(layer.split()[3], np.float32) / 255 * shirt
    lum = np.asarray(img.convert('L'), np.float32) / 255
    rgb = np.asarray(layer.convert('RGB'), np.float32) * (0.6 + 0.5 * lum)[..., None]
    o = np.asarray(out, np.float32).copy()
    o[..., :3] = o[..., :3] * (1 - a[..., None]) + rgb.clip(0, 255) * a[..., None]
    return Image.fromarray(o.astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    import sys
    d = sys.argv[1]
    restyle_runner(Image.open(d + '/tex_playerTexture.png')).save(d + '/new_playerTexture.png')
    for n in ('wallTexture', 'terrainTexture'):
        restyle_stone(Image.open(d + f'/tex_{n}.png')).save(d + f'/new_{n}.png')
    a = Image.open(d + '/tex_playerTexture.png').convert('RGBA'); b = Image.open(d + '/new_playerTexture.png')
    c = Image.new('RGBA', (512, 256)); c.paste(a, (0, 0)); c.paste(b, (256, 0)); c.resize((768, 384)).save(d + '/cmp_player.png')
    a = Image.open(d + '/tex_wallTexture.png').convert('RGBA').resize((384, 384)); b = Image.open(d + '/new_wallTexture.png').resize((384, 384))
    c = Image.new('RGBA', (768, 384)); c.paste(a, (0, 0)); c.paste(b, (384, 0)); c.save(d + '/cmp_wall.png')


def restyle_spongebob(img):
    """Nutcracker -> bright SpongeBob yellow & brown shorts."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, V > 0.35, 54, 0.3, 0.72, 1.15, 0.95)
    _recolor(hsv, (V <= 0.35) & (V > 0.12), 26, 0.4, 0.55, 1.0, 0.75)
    return _back(hsv, alpha)


def restyle_spiderman(img):
    """Frost Pirate -> Spider-Man crimson red & royal blue."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (H > 160) & (H < 240) & (V > 0.35), 2, 0.5, 0.75, 1.1, 0.92)
    _recolor(hsv, (V <= 0.35) & (Sa > 0.15), 225, 0.6, 0.65, 1.05, 0.9)
    return _back(hsv, alpha)


def restyle_goku(img):
    """Kai Xiang -> Goku bright orange gi & golden aura."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (V > 0.25) & (Sa > 0.2), 26, 0.5, 0.78, 1.15, 0.95)
    return _back(hsv, alpha)


def restyle_elsa(img):
    """Ghost of Roanoke -> Elsa icy sky-blue & frost white."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, V > 0.2, 198, 0.35, 0.42, 1.25, 0.72)
    return _back(hsv, alpha)


def restyle_flash(img):
    """Nidhi Nirmal -> Flash crimson red & gold accents."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (Sa > 0.2) & (V > 0.2), 2, 0.6, 0.72, 1.1, 0.92)
    return _back(hsv, alpha)


def restyle_superman(img):
    """Chronos -> Superman royal blue & crimson."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, V > 0.35, 222, 0.5, 0.65, 1.1, 0.88)
    _recolor(hsv, (V <= 0.35) & (V > 0.12), 2, 0.5, 0.7, 1.05, 0.9)
    return _back(hsv, alpha)


def restyle_luffy(img):
    """Simone -> Luffy red vest & straw-gold."""
    hsv, alpha = _hsv(img)
    H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    _recolor(hsv, (V > 0.2) & (V < 0.65), 4, 0.5, 0.7, 1.1, 0.9)
    _recolor(hsv, V >= 0.65, 48, 0.4, 0.55, 1.08, 0.8)
    return _back(hsv, alpha)
