import sys, subprocess, numpy as np
def stats(path, t0, dur, fps=24):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", path, "-vf", f"fps={fps},scale=96:-2,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    w = 96
    h = len(raw) // (w * int(dur * fps)) if dur else 0
    fr = np.frombuffer(raw, np.uint8)
    n = len(fr) // (w * h)
    fr = fr[: n * w * h].reshape(n, h, w).astype(float)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    cuts = d > 25
    m = d[~cuts]
    still = (m < 0.6).mean()           # frames where (almost) nothing moves
    jumps = ((m > 3 * np.median(m) + 2)).mean()   # sudden jumps that are not cuts (pops)
    return dict(motion=round(float(np.median(m)), 2), still=round(float(still) * 100), pops=round(float(jumps) * 100, 1), cuts=int(cuts.sum()))
for name, path, t0 in [(a.split("=")[0], a.split("=")[1], float(a.split("=")[2])) for a in sys.argv[1:]]:
    print(name, stats(path, t0, 30))
