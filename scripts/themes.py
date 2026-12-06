"""World themes, picked at build time (python build.py ... --theme ice).

- golden: warm "Jerusalem stone", autumn jungle (the default look)
- ice:    a frozen temple: blue-white stone, snow instead of moss, frosted trees,
          white snow-monkeys
- lava:   a volcanic temple: black basalt with glowing cracks, burning moss,
          charred trees, black monkeys with ember fur
- desert: pale sandstone bleached by the sun, dry grass, sand-coloured monkeys
- candy:  pastel pink stone, mint "frosting" instead of moss, pink monkeys
- neon:   a night city: dark stone with cyan glowing joints, magenta moss, purple monkeys
- toxic:  dark green stone with radioactive glowing slime, green monkeys
"""
import numpy as np
from PIL import Image, ImageFilter

import restyle

THEMES = ('golden', 'ice', 'lava', 'desert', 'candy', 'neon', 'toxic')


def _arr(img):
    a = np.asarray(img.convert('RGBA'), np.float32) / 255
    return a[..., :3], a[..., 3:]


def _img(rgb, alpha):
    return Image.fromarray((np.concatenate([np.clip(rgb, 0, 1), alpha], -1) * 255).astype(np.uint8), 'RGBA')


def _lum(rgb):
    return rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11


def _greenness(img):
    hsv = np.asarray(img.convert('RGB').convert('HSV'), np.float32) / 255
    H, S = hsv[..., 0] * 360, hsv[..., 1]
    return np.clip(1 - np.abs(H - 95) / 50, 0, 1) * np.clip(S * 2.5, 0, 1)


def _cracks(L, radius=6):
    """How much darker each pixel is than its surroundings (joints and cracks)."""
    blur = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius)),
                      np.float32) / 255
    return np.clip((blur - L) * 4, 0, 1)


# ---- ice -------------------------------------------------------------------

def ice_stone(img):
    rgb, a = _arr(img)
    L = _lum(rgb)
    g = _greenness(img)[..., None]
    ice = np.stack([0.62 + 0.38 * L, 0.78 + 0.25 * L, 0.92 + 0.1 * L], -1) * (0.55 + 0.6 * L[..., None])
    snow = np.ones_like(rgb) * (0.88 + 0.12 * L[..., None])
    out = ice * (1 - g) + snow * g
    # a little frost sparkle
    rng = np.random.default_rng(4)
    sp = (rng.random(L.shape) > 0.997)[..., None]
    out = np.where(sp, 1.0, out)
    return _img(out, a)


def ice_trees(img):
    rgb, a = _arr(img)
    L = _lum(rgb)
    g = _greenness(img)[..., None]
    bark = np.stack([0.55 * L + 0.18, 0.6 * L + 0.22, 0.7 * L + 0.3], -1)
    snow = np.ones_like(rgb) * (0.85 + 0.15 * L[..., None])
    return _img(bark * (1 - g) + snow * g, a)


def ice_monkeys(img):
    rgb, a = _arr(img)
    L = _lum(rgb)
    fur = (L > 0.03) & (L < 0.85)
    white = np.stack([0.75 + 0.9 * L, 0.8 + 0.9 * L, 0.88 + 0.8 * L], -1)
    return _img(np.where(fur[..., None], white, rgb), a)


# ---- lava ------------------------------------------------------------------

def lava_stone(img):
    rgb, a = _arr(img)
    L = _lum(rgb)
    g = _greenness(img)[..., None]
    basalt = np.stack([0.2 + 0.3 * L, 0.12 + 0.18 * L, 0.1 + 0.14 * L], -1)
    c = _cracks(L)[..., None]
    glow = np.array([1.0, 0.42, 0.06])
    out = basalt * (1 - c) + glow * c
    ember = np.stack([0.55 + 0.45 * L, 0.12 + 0.25 * L, 0.03 * np.ones_like(L)], -1)
    out = out * (1 - g) + ember * g
    return _img(out, a)


def lava_trees(img):
    rgb, a = _arr(img)
    L = _lum(rgb)
    g = _greenness(img)[..., None]
    char = np.stack([0.1 + 0.25 * L, 0.08 + 0.15 * L, 0.07 + 0.12 * L], -1)
    c = _cracks(L, 4)[..., None]
    char = char * (1 - c) + np.array([1.0, 0.45, 0.08]) * c
    ember = np.stack([0.7 + 0.3 * L, 0.2 + 0.3 * L, 0.05 * np.ones_like(L)], -1)
    return _img(char * (1 - g) + ember * g, a)


def lava_monkeys(img):
    rgb, a = _arr(img)
    L = _lum(rgb)
    fur = (L > 0.03) & (L < 0.85)
    tips = np.clip((L - 0.15) * 3, 0, 1)[..., None]
    dark = np.stack([0.08 + 0.3 * L, 0.05 + 0.1 * L, 0.05 + 0.08 * L], -1)
    furc = dark * (1 - tips) + np.array([1.0, 0.35, 0.05]) * tips * 0.8
    return _img(np.where(fur[..., None], furc, rgb), a)


# ---- generic themes ----------------------------------------------------------

def _mix(lo, hi, L):
    lo, hi = np.array(lo, np.float32), np.array(hi, np.float32)
    return lo + (hi - lo) * L[..., None]


def _themed_stone(base_lo, base_hi, moss, glow=None, crack_r=6):
    def fn(img):
        rgb, a = _arr(img)
        L = _lum(rgb)
        g = _greenness(img)[..., None]
        out = _mix(base_lo, base_hi, L)
        if glow is not None:
            c = _cracks(L, crack_r)[..., None]
            out = out * (1 - c) + np.array(glow) * c
        return _img(out * (1 - g) + _mix(np.array(moss) * 0.6, moss, L) * g, a)
    return fn


def _themed_trees(bark_lo, bark_hi, leaf, glow=None):
    return _themed_stone(bark_lo, bark_hi, leaf, glow, 4)


def _themed_monkeys(dark, light):
    def fn(img):
        rgb, a = _arr(img)
        L = _lum(rgb)
        fur = (L > 0.03) & (L < 0.85)
        return _img(np.where(fur[..., None], _mix(dark, light, np.clip(L * 2.2, 0, 1)), rgb), a)
    return fn


GENERIC = {
    'desert': (_themed_stone((0.55, 0.45, 0.32), (1.0, 0.93, 0.78), (0.85, 0.75, 0.45)),
               _themed_trees((0.35, 0.27, 0.18), (0.85, 0.72, 0.52), (0.8, 0.7, 0.38)),
               _themed_monkeys((0.45, 0.33, 0.2), (0.95, 0.82, 0.6))),
    'candy': (_themed_stone((0.75, 0.45, 0.6), (1.0, 0.85, 0.93), (0.6, 1.0, 0.85)),
              _themed_trees((0.55, 0.3, 0.45), (1.0, 0.75, 0.88), (0.55, 1.0, 0.8)),
              _themed_monkeys((0.8, 0.35, 0.6), (1.0, 0.75, 0.9))),
    'neon': (_themed_stone((0.04, 0.04, 0.1), (0.3, 0.3, 0.45), (1.0, 0.2, 0.85), (0.1, 1.0, 1.0)),
             _themed_trees((0.03, 0.03, 0.08), (0.25, 0.22, 0.4), (1.0, 0.25, 0.9), (0.1, 1.0, 1.0)),
             _themed_monkeys((0.2, 0.05, 0.35), (0.7, 0.3, 1.0))),
    'toxic': (_themed_stone((0.05, 0.12, 0.07), (0.35, 0.45, 0.33), (0.55, 1.0, 0.1), (0.5, 1.0, 0.15)),
              _themed_trees((0.06, 0.1, 0.05), (0.35, 0.4, 0.28), (0.6, 1.0, 0.1), (0.5, 1.0, 0.15)),
              _themed_monkeys((0.1, 0.3, 0.05), (0.55, 1.0, 0.25))),
}


def get(theme):
    """(stone, trees, monkeys) recolour functions for a theme."""
    if theme == 'ice':
        return ice_stone, ice_trees, ice_monkeys
    if theme == 'lava':
        return lava_stone, lava_trees, lava_monkeys
    if theme in GENERIC:
        return GENERIC[theme]
    return restyle.restyle_stone, restyle.restyle_trees, restyle.restyle_monkeys
