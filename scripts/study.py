"""Measure a reference short (or one of ours) so the style is matched by numbers, not opinion.

python3 study.py <video.mp4> <out_dir> [--fps-sheet 1]

Writes <out_dir>/study.json and contact sheets:
  sheet.jpg      one frame a second, the whole short
  first10.jpg    every 1/4 s of the first 10 s (the hook: count its shots and what happens on each)
Measures: size, fps, duration; hard cuts (and cuts per minute); motion per frame and the share of frames with no
movement (24 fps, 96 px wide, cuts excluded); pops (sudden jumps); colour saturation, brightness, flat-fill share,
painted texture, edge and dark-outline density; integrated loudness (LUFS).
Words per second needs the transcript: run flow_transcribe on the same file and divide.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
from numpy.lib.stride_tricks import sliding_window_view

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)


def probe(entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entries, "-of", "default=nw=1", src], capture_output=True, text=True).stdout
    return dict(l.split("=", 1) for l in r.splitlines() if "=" in l)


info = probe("stream=width,height,r_frame_rate:format=duration")
dur = float(info["duration"])
num, den = info["r_frame_rate"].split("/")
fps = round(float(num) / float(den), 2)

# cuts: scene score > 0.3, merged when closer than 0.2 s
sc = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "select='gt(scene,0.30)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
cuts = []
for l in sc.splitlines():
    if "pts_time:" in l:
        t = float(l.split("pts_time:")[1].split()[0])
        if not cuts or t - cuts[-1] > 0.2:
            cuts.append(round(t, 2))

# motion, at 24 fps, 96 px wide
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "fps=24,scale=96:-2,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
w = 96
h = int(96 * int(info["height"]) / int(info["width"]) / 2) * 2  # the height ffmpeg's scale=96:-2 gives (rounded down to even)
fr = np.frombuffer(raw, np.uint8)
n = len(fr) // (w * h)
fr = fr[: n * w * h].reshape(n, h, w).astype(float)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
m = d[d <= 25]
motion = dict(motion=round(float(np.median(m)), 2), still_pct=round(float((m < 0.6).mean()) * 100),
              pops_pct=round(float((m > 3 * np.median(m) + 2).mean()) * 100, 1))

# look: 24 frames spread over the film
looks = []
for k in range(24):
    t = dur * (k + 0.5) / 24
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", "scale=540:960", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(raw) < 540 * 960 * 3:
        continue
    im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(960, 540, 3))
    hsv = np.asarray(im.convert("HSV")).astype(float)
    g = np.asarray(im.convert("L")).astype(float)
    sd = sliding_window_view(g, (5, 5))[::3, ::3].std(axis=(-1, -2))
    e = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES)).astype(float)
    looks.append([hsv[..., 1].mean() / 255, hsv[..., 2].mean() / 255, (sd < 1.5).mean(), float(np.median(sd[sd < 8])) if (sd < 8).any() else 0,
                  (e > 40).mean(), (g < 50).mean()])
L = np.array(looks).mean(axis=0)
look = dict(saturation=round(L[0], 3), brightness=round(L[1], 3), flat_fill=round(L[2], 3), texture=round(L[3], 3), edges=round(L[4], 3), dark_lines=round(L[5], 3))

lufs = None
lo = subprocess.run(["ffmpeg", "-nostats", "-i", src, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
for l in lo.splitlines()[::-1]:
    if l.strip().startswith("I:"):
        lufs = float(l.split()[1])
        break

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "fps=1,scale=180:-2,tile=10x{}".format(max(1, int(dur) // 10 + 1)), "-frames:v", "1",
                os.path.join(out, "sheet.jpg")])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "10", "-i", src, "-vf", "fps=4,scale=180:-2,tile=8x5", "-frames:v", "1", os.path.join(out, "first10.jpg")])

report = dict(file=os.path.basename(src), size=f'{info["width"]}x{info["height"]}', fps=fps, duration=round(dur, 2), cuts=cuts,
              cuts_per_min=round(len(cuts) / dur * 60, 1), first10_cuts=[c for c in cuts if c < 10], **motion, **look, lufs=lufs)
json.dump(report, open(os.path.join(out, "study.json"), "w"), indent=1)
print(json.dumps(report, indent=1))
