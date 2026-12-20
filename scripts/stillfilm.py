"""Still-film engine: turns a list of stills into a HyperFrames film where every frame moves.

python3 stillfilm.py <project-dir> <spec.json>
spec: {"duration": s, "fps": 60, "audio": "assets/mix.wav", "captions": ["compositions/captions.html", ...],
       "caption_hosts": [[start, dur], ...], "shots": [{"img": "assets/stills/x.jpg", "t": [a, b], "move": "push|pull|left|right|up|down|punch",
       "amount": 0.12, "shake": 0..1, "in": "cut|whip|flash|zoom", "focus": [fx, fy] (0-1, where the push heads), "overlays": [...]}]}
An overlay: {"text": "32", "x": 540, "y": 700, "size": 120, "color": "#ffb020", "font": "Archivo Black", "t": [a, b], "rot": 0,
             "stroke": "#000", "pop": true, "track": true}  (track: rides the shot's camera move, so it stays on the sign)
"""
import json, os, sys

proj, spec_path = sys.argv[1], sys.argv[2]
S = json.load(open(spec_path))
DUR = S["duration"]
shots = S["shots"]

layers, script = [], []
for i, sh in enumerate(shots):
    a, b = sh["t"]
    fx, fy = sh.get("focus", [0.5, 0.5])
    ov, ov_fixed = "", ""
    for j, o in enumerate(sh.get("overlays", [])):
        st = (f'position:absolute;left:{o["x"]}px;top:{o["y"]}px;transform:translate(-50%,-50%) rotate({o.get("rot", 0)}deg);'
              f'font-family:{o.get("font", "Archivo Black")},sans-serif;font-size:{o.get("size", 100)}px;font-weight:{o.get("weight", 400)};color:{o.get("color", "#fff")};'
              f'-webkit-text-stroke:{o.get("strokew", 0)}px {o.get("stroke", "#000")};paint-order:stroke fill;white-space:nowrap;'
              f'text-shadow:{o.get("shadow", "none")};letter-spacing:{o.get("ls", 0)}px;opacity:0')
        el = f'<div class="ov" id="o{i}-{j}" style="{st}"><span>{o["text"]}</span></div>'
        # track: rides the camera move (a sign in the picture); otherwise it stays put on screen
        if o.get("track", True): ov += el
        else: ov_fixed += el
    layers.append(f'<div class="shot" id="s{i}" style="opacity:0"><div class="cam" id="c{i}" style="transform-origin:{fx * 100:.1f}% {fy * 100:.1f}%">'
                  f'<div class="hand" id="h{i}"><img src="{sh["img"]}" alt="">{ov}</div></div>{ov_fixed}</div>')

js_shots = json.dumps([{"a": s["t"][0], "b": s["t"][1], "move": s.get("move", "push"), "amount": s.get("amount", 0.12),
                        "shake": s.get("shake", 0.0), "in": s.get("in", "cut"), "ease": s.get("ease", "sine.inOut"),
                        "ov": [{"t": o.get("t", s["t"]), "pop": o.get("pop", True)} for o in s.get("overlays", [])]} for s in shots])

html = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
  *{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
  #film{{position:absolute;inset:0;overflow:hidden;background:#000}}
  .shot{{position:absolute;inset:0;overflow:hidden}}
  .cam{{position:absolute;inset:0}}
  .hand{{position:absolute;inset:0}}
  .cam img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
  #flash{{position:absolute;inset:0;background:#fff;opacity:0}}
  .ov span{{display:inline-block}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <div id="film" data-layout-allow-overflow>
    {"".join(layers)}
    <div id="flash"></div>
  </div>
  {"".join(f'<div id="cap{k}" data-composition-id="{os.path.splitext(os.path.basename(c))[0]}" data-composition-src="{c}" data-start="{h[0]}" data-duration="{h[1]}" data-track-index="{3 + k}" data-track-kind="captions" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:5"></div>' for k, (c, h) in enumerate(zip(S.get("captions", []), S.get("caption_hosts", []))))}
  <audio id="mix" class="clip" src="{S["audio"]}" data-start="0" data-duration="{DUR}" data-track-index="9" data-volume="1"></audio>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  const SH = {js_shots};
  const q = (s) => document.querySelector(s);
  // a camera operator's hand: smooth seeded noise, so nothing ever stands still
  const hand = (t, k) => Math.sin(t * 1.7 + k) * 0.55 + Math.sin(t * 2.9 + k * 1.9) * 0.3 + Math.sin(t * 5.3 + k * 0.7) * 0.15;
  SH.forEach((s, i) => {{
    const shot = q("#s" + i), cam = q("#c" + i), d = s.b - s.a, A = s.amount;
    tl.set(shot, {{ opacity: 1 }}, s.a);
    if (i < SH.length - 1) tl.set(shot, {{ opacity: 0 }}, s.b);
    const from = {{ scale: 1.04, x: 0, y: 0 }}, to = {{ scale: 1.04, x: 0, y: 0 }};
    if (s.move === "push") {{ from.scale = 1.02; to.scale = 1.02 + A; }}
    if (s.move === "pull") {{ from.scale = 1.02 + A; to.scale = 1.02; }}
    if (s.move === "punch") {{ from.scale = 1.0; to.scale = 1.0 + A; }}
    if (s.move === "left") {{ from.scale = to.scale = 1.06 + A; from.x = 540 * A; to.x = -540 * A; }}
    if (s.move === "right") {{ from.scale = to.scale = 1.06 + A; from.x = -540 * A; to.x = 540 * A; }}
    if (s.move === "up") {{ from.scale = to.scale = 1.06 + A; from.y = 960 * A * 0.6; to.y = -960 * A * 0.6; }}
    if (s.move === "down") {{ from.scale = to.scale = 1.06 + A; from.y = -960 * A * 0.6; to.y = 960 * A * 0.6; }}
    tl.set(cam, from, s.a);
    if (s.move === "punch") {{
      tl.to(cam, {{ scale: 1.0 + A * 0.7, duration: Math.min(0.22, d * 0.3), ease: "power3.out" }}, s.a);
      tl.to(cam, {{ scale: to.scale, duration: d - Math.min(0.22, d * 0.3), ease: "sine.out" }}, s.a + Math.min(0.22, d * 0.3));
    }} else tl.to(cam, {{ ...to, duration: d, ease: s.ease }}, s.a);
    // the hand-held drift and shake ride on the image itself, inside the camera move
    if (s.shake > 0) {{
      // the shake moves the picture AND anything stuck on it (a sign's text), so they never slide apart
      const img = cam.querySelector(".hand"), p = {{ t: 0 }};
      tl.fromTo(p, {{ t: 0 }}, {{ t: d, duration: d, ease: "none", immediateRender: false, onUpdate: () => {{
        const t = p.t, k = i * 1.37;
        img.style.transform = `translate(${{hand(t * 3, k) * 9 * s.shake}}px, ${{hand(t * 3, k + 5) * 9 * s.shake}}px) rotate(${{hand(t * 2, k + 9) * 0.35 * s.shake}}deg)`;
      }} }}, s.a);
    }}
    // how it comes in
    if (s.in === "whip") tl.fromTo(shot, {{ x: 1080 }}, {{ x: 0, duration: 0.14, ease: "power3.out", immediateRender: false }}, s.a);
    if (s.in === "zoom") tl.fromTo(cam, {{ scale: from.scale * 1.6 }}, {{ scale: from.scale, duration: 0.35, ease: "power3.out", immediateRender: false }}, s.a);
    if (s.in === "flash") tl.fromTo(q("#flash"), {{ opacity: 0.9 }}, {{ opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }}, s.a);
    if (i + 1 < SH.length && SH[i + 1].in === "whip") tl.to(shot, {{ x: -1080, duration: 0.14, ease: "power3.in" }}, s.b - 0.14);
    s.ov.forEach((o, j) => {{
      const el = q(`#o${{i}}-${{j}}`);
      tl.set(el, {{ opacity: 1 }}, o.t[0]);
      if (o.pop) tl.fromTo(el.querySelector("span"), {{ scale: 0 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, o.t[0]);
      if (o.t[1] < s.b) tl.set(el, {{ opacity: 0 }}, o.t[1]);
    }});
  }});
  window.__timelines["main"] = tl;
</script>
</body></html>
'''
open(os.path.join(proj, "index.html"), "w").write(html)
print("built", len(shots), "shots,", DUR, "s")
