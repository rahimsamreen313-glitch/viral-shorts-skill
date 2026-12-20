"""Cuts a Flow puppet parts sheet (pieces on pure green) into one PNG per piece.

python3 parts.py <sheet.jpeg> <out_dir> <prefix>
Writes <prefix>-<n>.png for every piece (largest first) and <prefix>.json with each piece's box on the sheet, its size,
and the box of its white area (the blank face on a head), so faces can be drawn in code in the right place.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter


def alpha_of(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    spill = g - np.maximum(r, b)
    a = 1.0 - np.clip((spill - 0.12) / 0.22, 0, 1)
    a = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    return np.asarray(a).astype(np.float32) / 255.0


def label(mask):
    """4-connected components of a small boolean mask, by union-find. Returns an int array (0 = background)."""
    h, w = mask.shape
    parent = list(range(h * w + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    ids = np.zeros((h, w), np.int64)
    nxt = 1
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                continue
            up = ids[y - 1, x] if y else 0
            left = ids[y, x - 1] if x else 0
            if up and left:
                a, b = find(up), find(left)
                ids[y, x] = min(a, b)
                if a != b:
                    parent[max(a, b)] = min(a, b)
            elif up or left:
                ids[y, x] = find(up or left)
            else:
                ids[y, x] = nxt
                nxt += 1
    flat = ids.ravel()
    roots = np.array([find(int(v)) if v else 0 for v in range(nxt)])
    return roots[flat].reshape(h, w)


def cut(sheet, out_dir, prefix, step=4, pad=6):
    rgb = np.asarray(Image.open(sheet).convert("RGB")).astype(np.float32) / 255.0
    alpha = alpha_of(rgb)
    H, W = alpha.shape
    small = alpha[: H - H % step, : W - W % step].reshape(H // step, step, W // step, step).max(axis=(1, 3)) > 0.5
    # join hairline gaps inside one piece (an outline that breaks for a pixel)
    grown = small.copy()
    grown[1:] |= small[:-1]; grown[:-1] |= small[1:]; grown[:, 1:] |= small[:, :-1]; grown[:, :-1] |= small[:, 1:]
    lab = label(grown)
    keys, counts = np.unique(lab[lab > 0], return_counts=True)
    order = [k for k, c in sorted(zip(keys, counts), key=lambda kc: -kc[1]) if c > 0.004 * small.size]
    big = np.kron(lab, np.ones((step, step), np.int64))
    big = np.pad(big, ((0, H - big.shape[0]), (0, W - big.shape[1])), mode="edge")
    os.makedirs(out_dir, exist_ok=True)
    g2 = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) * 1.02 + 0.02)
    out = []
    for n, k in enumerate(order, 1):
        a = alpha * (big == k)
        ys, xs = np.where(a > 0.05)
        y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad)
        x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad)
        img = np.dstack([rgb[..., 0], g2, rgb[..., 2], a])[y0:y1, x0:x1]
        name = f"{prefix}-{n}.png"
        Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(out_dir, name))
        white = (rgb[y0:y1, x0:x1].min(axis=2) > 0.86) & (a[y0:y1, x0:x1] > 0.5)
        wy, wx = np.where(white)
        face = [int(wx.min()), int(wy.min()), int(wx.max() - wx.min()), int(wy.max() - wy.min())] if white.sum() > 400 else None
        out.append({"file": name, "box": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)], "white": face, "area": int((a > 0.5).sum())})
    json.dump(out, open(os.path.join(out_dir, f"{prefix}.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    for p in cut(*sys.argv[1:4]):
        print(p)
