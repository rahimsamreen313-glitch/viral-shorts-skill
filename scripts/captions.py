"""Captions for a HyperFrames film from whisper word times: python3 captions.py <project> <spec.json>

spec: {
  "words": "assets/words.json",          # [{text, start, end}], times on the FILM's clock (offset already applied)
  "duration": 56.2,                       # the film's length
  "style": "build" | "twoline",           # build: one line, words pop in one by one, the newest bigger (HeyHistorically)
                                          # twoline: small white lead-in + key phrase in big coloured capitals (onca)
  "top": 1300,                            # y of the caption block, px (keep faces out of y top..top+140)
  "groups": [[first, end_exclusive, key_first_or_null, "colour"], ...],   # optional; else made automatically
  "max_words": 4,                         # automatic groups: break at . , ? ! or after this many words
  "fix": {"heard": "shown"},              # spelling fixes agreed with the user (e.g. "Libya": "Llívia")
  "key_color": "#ff3d3d",                 # build style: colour of key words
  "keys": ["Spanish", "town"],            # build style: words shown in key_color
  "key_idx": [3, 4, 5],                   # build style: exact word positions shown in key_color (phrases)
  "font": "Montserrat", "size": 64        # build style: font and size
}
Writes compositions/captions.html (composition id "captions"); host it once over the whole film.
Never burn captions before the user has approved the words (transcribe -> fix mishearings -> OK -> build).
"""
import json, os, re, sys

proj, spec_path = sys.argv[1], sys.argv[2]
S = json.load(open(spec_path))
W = json.load(open(os.path.join(proj, S["words"])))
D = S["duration"]
FIX = {k.lower(): v for k, v in S.get("fix", {}).items()}
COL = {"g": "#4ef24a", "c": "#2ee6ff", "y": "#ffe23a", "o": "#ff9a1f", "p": "#ff4fd8", "r": "#ff3d3d", "w": "#ffffff"}


def shown(w):
    core = w["text"].strip().strip("\"'“”‘’").rstrip(".,!?;:")  # the channels show words without trailing punctuation
    return FIX.get(core.lower(), core)


groups = S.get("groups")
if not groups:
    groups, a = [], 0
    for i, w in enumerate(W):
        if re.search(r'[.,!?;:]["\'”’]*$', w["text"].strip()) or i - a + 1 >= S.get("max_words", 4) or i == len(W) - 1:
            # twoline: the group's last word is its key phrase, colours in turn (better: write groups with agreed keys)
            groups.append([a, i + 1, i if S.get("style") == "twoline" and i > a else None, "gcyopr"[len(groups) % 6]])
            a = i + 1
assert groups[-1][1] <= len(W), "a group ends past the last word"

LEAD = 0.05  # land a hair before the word, never after it
starts = [max(0.05, W[g[0]]["start"] - LEAD) for g in groups]
ends = [round(starts[i + 1] - 0.02, 2) for i in range(len(groups) - 1)] + [round(D - 0.04, 2)]
keys = {k.lower() for k in S.get("keys", [])}
key_idx = set(S.get("key_idx", []))  # exact word positions in words.json (a phrase, not every copy of a word)
html = []
for gi, (a, b, k, col) in enumerate(groups):
    span = lambda i, cls="w": f'<span class="{cls}" data-t="{max(0.05, W[i]["start"] - LEAD):.2f}">{shown(W[i])}</span>'
    if S.get("style") == "twoline":
        top = " ".join(span(i) for i in range(a, b if k is None else k))
        key = "" if k is None else " ".join(span(i) for i in range(k, b))
        h = f'<div class="cg" id="cap-g{gi + 1}">' + (f'<span class="top">{top}</span>' if top else "")
        h += (f'<span class="key" style="color:{COL.get(col, col)}">{key}</span>' if key else "") + "</div>"
    else:
        words = " ".join(span(i, "w k" if (i in key_idx or shown(W[i]).strip(".,!?").lower() in keys) else "w") for i in range(a, b))
        h = f'<div class="cg" id="cap-g{gi + 1}"><span class="line">{words}</span></div>'
    html.append(h)

top = S.get("top", 1300)
if S.get("style") == "twoline":
    css = f'''.cg {{ position:absolute; left:40px; right:40px; top:{top}px; text-align:center; opacity:0; }}
    .top, .key {{ display:block; font-family:"Nunito", sans-serif; font-weight:900; line-height:1.32; paint-order:stroke fill;
      -webkit-text-stroke:14px #000; text-shadow:0 7px 0 rgba(0,0,0,0.35); }}
    .top {{ font-size:72px; color:#fff; }} .key {{ font-size:98px; text-transform:uppercase; margin-top:6px; }}
    .w {{ display:inline-block; opacity:0; }}'''
    pop = 'tl.fromTo(w, { opacity: 0, scale: 0.55, y: 18 }, { opacity: 1, scale: 1, y: 0, duration: 0.14, ease: "back.out(2.6)", immediateRender: false }, t);'
else:
    # the newest word lands at 1.12x and settles when the next arrives; .3em margins keep the pop from eating the gap
    css = f'''.cg {{ position:absolute; left:{S.get("side", 60)}px; right:{S.get("side", 60)}px; top:{top}px; text-align:center; opacity:0; }}
    .line {{ font-family:"{S.get("font", "Montserrat")}", sans-serif; font-weight:900; font-size:{S.get("size", 64)}px; line-height:1.3; text-transform:uppercase;
      color:#fff; -webkit-text-stroke:13px #111; paint-order:stroke fill; letter-spacing:1px; }}
    .w {{ display:inline-block; opacity:0; margin:0 0.3em; text-shadow:0 6px 0 rgba(0,0,0,0.35); }}
    .w.k {{ color:{S.get("key_color", "#ff3d3d")}; }}'''
    pop = ('tl.fromTo(w, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1.12, duration: 0.14, ease: "back.out(2.4)", immediateRender: false }, t);'
           ' if (j + 1 < ws.length) tl.to(w, { scale: 1, duration: 0.12, ease: "power2.out" }, Number(ws[j + 1].dataset.t));')
out = f'''<template>
  <style>
    #cap-root {{ position:absolute; inset:0; }}
    {css}
  </style>
  <div id="cap-root" data-composition-id="captions" data-width="1080" data-height="1920">
    {"".join(html)}
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const groups = [...document.querySelectorAll('[data-composition-id="captions"] .cg')];
      const ends = {json.dumps(ends)};
      groups.forEach((g, i) => {{
        const ws = [...g.querySelectorAll(".w")];
        tl.set(g, {{ opacity: 1 }}, Number(ws[0].dataset.t));
        ws.forEach((w, j) => {{ const t = Number(w.dataset.t); {pop} }});
        tl.set(g, {{ opacity: 0 }}, ends[i]);
      }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
'''
os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)
open(os.path.join(proj, "compositions", "captions.html"), "w").write(out)
print(len(groups), "caption groups,", sum(b - a for a, b, *_ in groups), "words")
