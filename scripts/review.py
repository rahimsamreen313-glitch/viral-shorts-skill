"""Review sheets for a rendered film, made from the MP4 (never trust the preview alone).

python3 review.py <film.mp4> <out_dir> [--film film.json]

  whole.jpg            one frame a second over the whole film (pile-ups, things off screen, leftovers)
  shot_<id>.jpg        with --film: every 1/4 s of each puppet (stage) shot, 8 across (arms, hands, faces, props)
Look at every sheet before showing anything. references/checks.md lists what to look for.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
film = sys.argv[sys.argv.index("--film") + 1] if "--film" in sys.argv else None
os.makedirs(out, exist_ok=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)


def grab(t, w, h, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={w}:{h}", path])
    return Image.open(path)


def sheet(times, path, w=180, h=320, cols=8):
    rows = (len(times) + cols - 1) // cols
    c = Image.new("RGB", (w * cols, (h + 16) * rows), (20, 20, 24))
    d = ImageDraw.Draw(c)
    tmp = os.path.join(out, "_f.png")
    for i, t in enumerate(times):
        x, y = (i % cols) * w, (i // cols) * (h + 16)
        c.paste(grab(t, w, h, tmp), (x, y + 16))
        d.text((x + 3, y + 2), f"{t:.2f}s", fill=(255, 255, 255))
    os.remove(tmp)
    c.save(path, quality=82)


sheet([0.5 + i for i in range(int(dur))], os.path.join(out, "whole.jpg"), cols=10)
print("whole.jpg")
if film:
    F = json.load(open(film))
    for s in F["shots"]:
        if s["kind"] != "stage":
            continue
        a, b = s["t"]
        n = min(8, max(4, int((b - a) * 4)))
        sheet([a + 0.03 + (b - a - 0.06) * k / (n - 1) for k in range(n)], os.path.join(out, f"shot_{s['id']}.jpg"), w=200, h=356)
        print(f"shot_{s['id']}.jpg")
