import subprocess, sys, numpy as np
# every 1/10 s: is any frame edge (2 px band) pure black over a long stretch? that means the picture does not reach it
path = sys.argv[1]
W, H = 270, 480
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps=10,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
n = len(raw) // (W * H * 3)
fr = np.frombuffer(raw[: n * W * H * 3], np.uint8).reshape(n, H, W, 3)
bad = []
for i in range(n):
    f = fr[i].astype(int).sum(axis=2)
    for name, band in (("left", f[:, :2]), ("right", f[:, -2:]), ("top", f[:2, :]), ("bottom", f[-2:, :])):
        dark = (band < 4).mean()
        if dark > 0.6:
            bad.append((round(i / 10, 1), name, round(float(dark), 2)))
print(path.split("/")[-1], "frames:", n, "edge problems:", len(bad))
for b in bad[:40]:
    print(" ", b)
