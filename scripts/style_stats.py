import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
def frames(path, n=24):
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path],capture_output=True,text=True).stdout)
    out=[]
    for k in range(n):
        t = dur*(k+0.5)/n
        raw = subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",path,"-frames:v","1","-vf","scale=540:960","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        out.append(np.frombuffer(raw,np.uint8).reshape(960,540,3))
    return out
def stats(fs):
    flat=[];sat=[];val=[];edge=[];dark=[];grain=[]
    for f in fs:
        crop=f[180:1150*960//1920]  # skip the caption band? keep upper/middle picture area
        im=Image.fromarray(f)
        hsv=np.asarray(im.convert("HSV")).astype(float)
        sat.append(hsv[...,1].mean()/255); val.append(hsv[...,2].mean()/255)
        g=np.asarray(im.convert("L")).astype(float)
        # flat fill: 5x5 neighbourhood almost constant
        from numpy.lib.stride_tricks import sliding_window_view
        w=sliding_window_view(g,(5,5))[::3,::3]
        sd=w.std(axis=(-1,-2))
        flat.append((sd<1.5).mean()); grain.append(np.median(sd[sd<8]) if (sd<8).any() else 0)
        e=np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES)).astype(float)
        edge.append((e>40).mean())
        dark.append((g<50).mean())
    r=lambda a: round(float(np.mean(a)),3)
    return dict(flat_fill=r(flat), texture=r(grain), saturation=r(sat), brightness=r(val), edges=r(edge), dark_lines=r(dark))
for name,p in [(a.split("=")[0],a.split("=")[1]) for a in sys.argv[1:]]:
    print(name, stats(frames(p)))
