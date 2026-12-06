"""Borrow the look of the game's own lettering for the new Hebrew art.

At build time the patcher reads the original sprite (from the user's own copy of
the game), keeps only its letter-fill pixels, fills the gaps between them, and
stretches the result into a fill texture for the Hebrew letters. Nothing from
the game is stored in the repository."""
import numpy as np
from PIL import Image, ImageFilter


def fill_mask(img, min_alpha=220, min_v=0.35, min_s=0.0):
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255
    hsv = np.asarray(img.convert('RGB').convert('HSV')).astype(np.float32) / 255
    m = (a[..., 3] >= min_alpha / 255) & (hsv[..., 2] >= min_v) & (hsv[..., 1] >= min_s)
    # stay away from the outline
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    return np.asarray(mi) > 127


def _blur(a, r):
    """Box blur (applied twice) of a float array, edge-padded."""
    k = max(1, int(r))
    for _ in range(2):
        for ax in (0, 1):
            p = np.pad(a, [(k, k) if i == ax else (0, 0) for i in range(a.ndim)], mode='edge')
            c = np.cumsum(p, axis=ax)
            c = np.concatenate([np.zeros_like(np.take(c, [0], axis=ax)), c], axis=ax)
            n = a.shape[ax]
            a = (np.take(c, np.arange(2 * k + 1, 2 * k + 1 + n), axis=ax) - np.take(c, np.arange(0, n), axis=ax)) / (2 * k + 1)
    return a


def inpaint(img, mask, passes=(2, 4, 8, 16, 32, 64)):
    """Fill pixels outside `mask` from the nearest masked colours (multi-scale normalised blur)."""
    rgb = np.asarray(img.convert('RGB')).astype(np.float32)
    w = mask.astype(np.float32)
    out = rgb * w[..., None]
    have = w.copy()
    for r in passes:
        num = np.stack([_blur(out[..., c], r) for c in range(3)], -1)
        den = _blur(have, r)
        est = num / np.maximum(den, 1e-4)[..., None]
        need = (have < 0.5) & (den > 1e-3)
        out[need] = est[need]
        have = np.where(need, 1.0, have)
    out[have < 0.5] = rgb[mask].mean(0) if mask.any() else 200
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def texture_from(sprite, size, **kw):
    """A fill texture of `size` (w, h) made from the letter pixels of `sprite`."""
    m = fill_mask(sprite, **kw)
    tex = inpaint(sprite, m)
    return tex.resize(size, Image.BICUBIC)
