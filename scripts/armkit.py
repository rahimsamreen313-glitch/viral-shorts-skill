"""Turns a Flow arm piece into a bendable arm: the sleeve becomes a coloured stroke drawn in code, the hand stays Flow's.

python3 armkit.py <parts_dir> <arm_name> [more arm names...]
Writes <arm>-hand.png (the hand, and cuff if any, cut from the bottom of the piece) and <arm>-arm.json:
{length: shoulder to wrist in piece pixels, width: sleeve width, color: sleeve colour, hand: [w, h], wrist: [x, y] in the
hand image (where the sleeve meets it)}.
"""
import json, os, sys
import numpy as np
from PIL import Image


def kit(d, name, hand_frac=None):
    im = np.asarray(Image.open(os.path.join(d, name + ".png")).convert("RGBA")).astype(np.float32) / 255.0
    a, rgb = im[..., 3], im[..., :3]
    H, W = a.shape
    white = (rgb.min(axis=2) > 0.86) & (a > 0.5)
    rows = np.where(white.sum(axis=1) > 6)[0]
    # the hand starts where a run of white rows begins in the lower half (cuff lace or glove)
    low = rows[rows > H * 0.45]
    hand_top = int(low.min()) if len(low) else int(H * 0.75)
    # a white sleeve (the villager's shirt) is white all the way down: then the hand begins where the sleeve narrows
    widths = (a > 0.5).sum(axis=1)
    if hand_top < H * 0.5:
        mid = np.median(widths[int(H * 0.2): int(H * 0.6)])
        narrow = [y for y in range(int(H * 0.55), H) if widths[y] < mid * 0.8]
        hand_top = narrow[0] if narrow else int(H * 0.78)
    if hand_frac:  # a sleeve the same colour as the hand (a white shirt): the hand is the bottom of the piece
        hand_top = int(H * (1 - hand_frac))
    top = max(0, hand_top - 10)
    hand = (im[top:] * 255).astype(np.uint8)
    Image.fromarray(hand, "RGBA").save(os.path.join(d, name + "-hand.png"))
    mid_rows = slice(int(H * 0.25), int(hand_top * 0.9))
    sleeve_w = float(np.median(widths[mid_rows]))
    # sleeve colour: the median of the inside of the sleeve (away from the dark outline)
    ys = range(int(H * 0.3), int(hand_top * 0.85), 3)
    samples = []
    for y in ys:
        xs = np.where(a[y] > 0.5)[0]
        if len(xs) < 8:
            continue
        c = (xs.min() + xs.max()) // 2
        samples.append(rgb[y, c - 3: c + 4].mean(axis=0))
    col = np.median(np.array(samples), axis=0) if samples else np.array([0.2, 0.2, 0.2])
    meta = {"length": float(hand_top - 0.0), "width": sleeve_w, "color": "#%02x%02x%02x" % tuple(int(v * 255) for v in col),
            "hand": [int(W), int(H - top)], "wrist": [float(W / 2), 10.0]}
    json.dump(meta, open(os.path.join(d, name + "-arm.json"), "w"))
    return meta


if __name__ == "__main__":
    frac = None
    names = []
    for a in sys.argv[2:]:
        if a.startswith("--hand="):
            frac = float(a.split("=")[1])
        else:
            names.append(a)
    for n in names:
        print(n, kit(sys.argv[1], n, frac))
