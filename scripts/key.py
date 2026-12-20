"""Green-screen keyer for Flow cut-outs: python3 key.py in.jpeg out.png [more pairs...]
Pure green (#00FF00-ish) becomes transparent, green spill on the edges is removed, the result is cropped to the subject."""
import sys
import numpy as np
from PIL import Image, ImageFilter


def key(src, dst, pad=12):
    im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    # how much greener than the other two channels a pixel is
    spill = g - np.maximum(r, b)
    alpha = 1.0 - np.clip((spill - 0.12) / 0.22, 0, 1)
    # tighten: remove isolated specks, soften the edge by one pixel
    a = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    alpha = np.asarray(a).astype(np.float32) / 255.0
    # despill: no channel may make an edge pixel greener than the other two allow
    g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 0.02)
    out = np.dstack([r, g2, b, alpha])
    ys, xs = np.where(alpha > 0.05)
    y0, y1 = max(0, ys.min() - pad), min(alpha.shape[0], ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(alpha.shape[1], xs.max() + pad)
    Image.fromarray((out[y0:y1, x0:x1] * 255).astype(np.uint8), "RGBA").save(dst)
    return (x1 - x0, y1 - y0)


if __name__ == "__main__":
    args = sys.argv[1:]
    for s, d in zip(args[0::2], args[1::2]):
        print(d, key(s, d))
