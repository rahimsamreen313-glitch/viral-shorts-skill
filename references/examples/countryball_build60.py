"""The one-minute Gran Colombia speedrun: python3 tools/build60.py -> compositions/globe.html + index.html (60 s).
Reuses the 10 s sample's drawing code (tools/build.py: map, balls, eyes, hat, labels) and writes a new 60 s timeline."""
import math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ns = {"__file__": os.path.join(ROOT, "tools/build.py")}
import json as _json
# Flow's art (2026-11-07): the balls are Flow's cut-outs, the map is Flow's globe, mirror-extended so the camera never sees
# its edge. The map is placed so each country's middle is where its ball stands (MAP below), and POS follows from it.
MAP = {"src": "assets/globe-wide.jpeg", "pad": [600, 200], "img": [1536, 2752], "s": 0.651, "x0": 166, "y0": 70}
_pt = lambda fx, fy: (MAP["x0"] + fx * MAP["img"][0] * MAP["s"], MAP["y0"] + fy * MAP["img"][1] * MAP["s"])
ns["POS_OVERRIDE"] = {"col": _pt(0.374, 0.566), "ven": _pt(0.627, 0.50), "ecu": _pt(0.20, 0.79), "pan": _pt(0.05, 0.52)}
ns["SPRITES"] = {"meta": _json.load(open(os.path.join(ROOT, "assets/cut/meta.json"))),
                 "map": {"gc": "gc-nohat", "ng": "ng", "col": "mini", "usc": "usc", "ven": "ven", "ecu": "ecu", "pan": "pan",
                         "es": "spain-ball", "usa": "usa", "star": "mini"}}
exec(open(ns["__file__"]).read(), ns)  # builds the 10 s files; we overwrite them below
DUR = 60.0
INK, R_BIG, R_KID, POS, proj = ns["INK"], ns["R_BIG"], ns["R_KID"], ns["POS"], ns["proj"]
cx, cy = POS["col"]
base_flag = ns["flag"]


def flag2(kind, r, pid):
    d = 2 * r
    y = lambda f: -r + f * d
    if kind == "es":
        return (f'<rect x="{-r}" y="{-r}" width="{d}" height="{d / 4 + 1}" fill="#c8102e"/><rect x="{-r}" y="{y(0.25)}" width="{d}" height="{d / 2 + 1}" fill="#ffc400"/>'
                f'<rect x="{-r}" y="{y(0.75)}" width="{d}" height="{d / 4}" fill="#c8102e"/>')
    if kind == "usa":
        s = "".join(f'<rect x="{-r}" y="{y(i / 13):.1f}" width="{d}" height="{d / 13 + 1:.1f}" fill="{"#c8102e" if i % 2 == 0 else "#ffffff"}"/>' for i in range(13))
        s += f'<rect x="{-r}" y="{-r}" width="{d * 0.48:.1f}" height="{d * 7 / 13:.1f}" fill="#22336b"/>'
        s += "".join(f'<circle cx="{-r + d * 0.05 + (i % 5) * d * 0.09 + (j % 2) * d * 0.045:.1f}" cy="{-r + d * 0.06 + j * d * 0.06:.1f}" r="{r * 0.03:.1f}" fill="#fff"/>'
                     for j in range(8) for i in range(5))
        return s
    if kind in ("star", "usc"):
        s = base_flag("col", r, pid)
        if kind == "star":
            return s + f'<path d="{ns["star_path"](0, y(0.62), r * 0.2)}" fill="#fff"/>'
        return s + "".join(f'<path d="{ns["star_path"](r * 0.5 * math.cos(math.radians(a)), y(0.625) + r * 0.08 * math.sin(math.radians(a)), r * 0.07)}" fill="#fff"/>'
                           for a in range(180, 361, 22))
    return base_flag(kind, r, pid)


ns["flag"] = flag2
ball = ns["ball"]
globe = ns["globe"]
_cm, _bm = ns["SPRITES"]["meta"]["crown"], ns["SPRITES"]["meta"]["spain-ball"]
_cs = 300 / _bm["r"]
# the crown cut from Flow's Spain ball, sitting exactly where it was drawn (its bottom meets the ball piece's top)
CROWN_IMG = (f'<g id="sp-crown"><image href="assets/cut/crown.png" x="{-_bm["cx"] * _cs:.1f}" y="{-_bm["cy"] * _cs - _cm["h"] * _cs + 300 * 0.86:.1f}" '
             f'width="{_cm["w"] * _cs:.1f}" height="{_cm["h"] * _cs:.1f}"/></g>')
_sm = ns["SPRITES"]["meta"]["shovel"]
SHOVEL_IMG = f'<g id="us-shovel"><image href="assets/cut/shovel.png" x="-42" y="-235" width="{84:.0f}" height="{84 * _sm["h"] / _sm["w"]:.0f}"/></g>'
CROWN = (f'<g id="sp-crown"><path d="M-130 -10 L-150 -120 L-80 -60 L-40 -150 L0 -70 L40 -150 L80 -60 L150 -120 L130 -10 Z" fill="#f2c230" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
         f'<rect x="-134" y="-34" width="268" height="34" fill="#e2a91c" stroke="{INK}" stroke-width="8"/>'
         + "".join(f'<circle cx="{x}" cy="-17" r="11" fill="{c}" stroke="{INK}" stroke-width="5"/>' for x, c in [(-80, "#c8102e"), (0, "#1f45a8"), (80, "#2f9e5a")]) + '</g>')
SHOVEL = (f'<g id="us-shovel"><path d="M0 0 L0 -230" stroke="#8a5a32" stroke-width="18" stroke-linecap="round"/><path d="M-26 -230 L26 -230" stroke="#8a5a32" stroke-width="18" stroke-linecap="round"/>'
          f'<path d="M-42 0 L42 0 L30 70 Q0 96 -30 70 Z" fill="#9aa3ad" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/></g>')
R_SP, R_US, R_MINI = 300, 140, 64
sp = f'<g id="sp" transform="translate({cx:.0f} {cy:.0f})" style="opacity:0;--foot:#c8102e"><g id="sp-pop">{ball("sp", "es", R_SP, "#c8102e")}<g transform="translate(0 {-R_SP * 0.86:.0f})">{CROWN_IMG}</g></g></g>'
US_AT = _pt(0.15, 0.33)  # the Caribbean, north of Panama, on Flow's map
us = (f'<g id="us" transform="translate({US_AT[0]:.0f} {US_AT[1]:.0f})" style="opacity:0;--foot:#22336b"><g id="us-pop">{ball("us", "usa", R_US, "#c8102e")}'
      f'<g transform="translate({R_US * 1.05:.0f} {R_US * 0.35:.0f}) rotate(18)"><g id="us-sh" style="opacity:0">{SHOVEL_IMG}</g></g></g></g>')
NGA = proj(-74.5, 4.8)
nga = f'<g id="nga" transform="translate({cx:.0f} {cy:.0f})" style="opacity:0;--foot:#d3202f"><g id="nga-pop">{ball("nga", "col", R_KID, "#f7cf1d")}</g></g>'
minis = ""
for i in range(8):
    a = math.radians(i * 45 + 22)
    mx, my = cx - 90 + math.cos(a) * 230, cy + 46 + math.sin(a) * 165
    minis += f'<g class="mini" id="mn{i}" transform="translate({mx:.0f} {my:.0f})" style="opacity:0;--foot:#d3202f"><g id="mn{i}-pop">{ball(f"mn{i}", "star", R_MINI, "#f7cf1d")}</g></g>'
usc_flag = f'<g id="gc-fl-usc" style="opacity:0">{ns["sprite_img"]("usc", R_BIG)}</g>'
PX, PY = POS["pan"]
canal = (f'<path id="canal" d="M{PX - 175:.0f} {PY + 175:.0f} Q{PX:.0f} {PY + 215:.0f} {PX + 175:.0f} {PY + 195:.0f}" '
         f'stroke="#3d8fd6" stroke-width="26" stroke-linecap="round" fill="none" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>')
lab = ns["label"]
labels = (lab("n-sp", "SPANISH EMPIRE", cx, cy + R_SP + 110, 56) + lab("n-nga", "NEW GRANADA", NGA[0], NGA[1] + R_KID + 70, 46)
          + lab("n-gcf", "GRANADINE CONFEDERATION", cx, cy + 330, 44) + lab("n-usc", "UNITED STATES OF COLOMBIA", cx, cy + R_BIG * 0.75 + 80, 44)
          + lab("n-rep", "REPUBLIC OF COLOMBIA", cx, cy + R_BIG * 0.75 + 80, 46) + lab("n-us", "USA", US_AT[0], US_AT[1] + R_US + 66, 48))

# --- splice the new pieces into the 10 s globe
globe = globe.replace('<g id="gc-fl-col" style="opacity:0">', usc_flag + '<g id="gc-fl-col" style="opacity:0">', 1)
globe = globe.replace('<g id="hatB"', nga + minis + '<g id="hatB"', 1)
globe = globe.replace('<g id="hatF"', sp + us + '<g id="hatF"', 1)
globe = globe.replace('<g id="qmarks"', labels + '<g id="qmarks"', 1)
_hcx, _hcy, _hr = MAP["x0"] + 783 * MAP["s"], MAP["y0"] + 2068 * MAP["s"], 1510 * MAP["s"]
HORIZON = (f'<path d="M-2000 -2000 H3200 V3600 H-2000 Z M{_hcx - _hr:.1f} {_hcy:.1f} a{_hr:.1f} {_hr:.1f} 0 1 0 {2 * _hr:.1f} 0 a{_hr:.1f} {_hr:.1f} 0 1 0 {-2 * _hr:.1f} 0 Z" '
           f'fill="#132042" fill-rule="evenodd"/>'
           + "".join(f'<circle cx="{(k * 197) % 1900 - 400}" cy="{(k * 131) % 700 - 380}" r="{1.6 + (k % 3)}" fill="#fff" opacity="{0.35 + (k % 4) * 0.15}"/>' for k in range(80))
           + f'<circle cx="{_hcx:.1f}" cy="{_hcy:.1f}" r="{_hr + 14:.1f}" fill="none" stroke="#7fd8ff" stroke-width="38" opacity="0.28"/>'
           + f'<circle cx="{_hcx:.1f}" cy="{_hcy:.1f}" r="{_hr + 4:.1f}" fill="none" stroke="#b9f0ff" stroke-width="12" opacity="0.95"/>')
# the drawn globe (space, atmosphere, sea, land, borders) becomes Flow's picture; the border paths the timeline animates stay, unseen
_a = globe.index('<rect x="-900" y="-900" width="2900" height="3800" fill="url(#g-space)"/>')
_e = globe.index('fill="url(#g-sides)"/>', _a); _e = globe.index("</g>", _e) + 4
_W, _H = (MAP["img"][0] + 2 * MAP["pad"][0]) * MAP["s"], (MAP["img"][1] + MAP["pad"][1] + 400) * MAP["s"]
globe = (globe[:_a] + f'<image href="{MAP["src"]}" x="{MAP["x0"] - MAP["pad"][0] * MAP["s"]:.1f}" y="{MAP["y0"] - MAP["pad"][1] * MAP["s"]:.1f}" width="{_W:.1f}" height="{_H:.1f}" preserveAspectRatio="none"/>'
         + "".join(f'<path id="b-{k}" d="M0 0" opacity="0" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>' for k in ("gc", "ven", "ecu", "pan"))
         + HORIZON + canal
         + globe[_e:])
head, _, tail = globe.partition("  <script>")
_, _, after = tail.partition("  </script>")

JS = r"""  <script>
    (function () {
      window.__timelines = window.__timelines || {};
      const q = (s) => document.querySelector('[data-composition-id="globe"] ' + s);
      const qa = (s) => [...document.querySelectorAll('[data-composition-id="globe"] ' + s)];
      const tl = gsap.timeline({ paused: true });
      const CX = __CX__, CY = __CY__, RB = __RB__;
      const P = { ven: [__VX__, __VY__], ecu: [__EX__, __EY__], pan: [__PX__, __PY__], nga: [__NX__, __NY__] };
      const cam = q("#g-cam");
      const at = (px, py, s) => ({ x: 540 - s * px, y: 960 - s * py, scale: s });
      const move = (t, px, py, s, dur, ease) => tl.to(cam, { ...at(px, py, s), duration: dur, ease: ease || "power2.inOut" }, t);
      const eyesTo = (who, kind, t) => { tl.set(qa(`[id^=${who}-e-]`), { opacity: 0 }, t); tl.set(q(`#${who}-e-${kind}`), { opacity: 1 }, t); };
      const look = (who, dx, dy, t, dur) => tl.to(q(`#${who}-eyes`), { x: dx, y: dy, duration: dur || 0.12, ease: "power2.out" }, t);
      const year = { v: 1808 };
      tl.set(q("#g-year"), { textContent: "1808" }, 0);
      const roll = (to, t, dur) => tl.to(year, { v: to, duration: dur, ease: "none", onUpdate: () => { q("#g-year").textContent = Math.round(year.v); } }, t);
      const stamp = (t) => tl.fromTo(q("#g-date span"), { scale: 1.35 }, { scale: 1, duration: 0.2, ease: "back.out(3)", immediateRender: false }, t);
      const talk = (who, t, dur) => { const n = Math.max(1, Math.round(dur / 0.16));
        tl.to(q(`#${who}-sq`), { scaleY: 0.93, scaleX: 1.05, transformOrigin: "50% 100%", duration: 0.08, yoyo: true, repeat: n * 2 - 1, ease: "sine.inOut" }, t); };
      const show = (sel, t, from) => { tl.set(q(sel), { opacity: 1 }, t); tl.fromTo(q(sel), { scale: from ?? 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.24, ease: "back.out(2.5)", immediateRender: false }, t); };
      const hide = (sel, t) => tl.set(q(sel), { opacity: 0 }, t);
      const crumbsOut = (t, dirx, diry) => qa(".crumb").slice(0, 6).forEach((c, i) => {
        const a = Math.atan2(diry, dirx) + (i - 2.5) * 0.35;
        tl.set(c, { opacity: 1, x: dirx * 0.9, y: diry * 0.9 }, t);
        tl.to(c, { x: dirx + Math.cos(a) * (170 + i * 30), y: diry + Math.sin(a) * (170 + i * 30) + 60, duration: 0.45, ease: "power2.out" }, t);
        tl.to(c, { opacity: 0, duration: 0.15 }, t + 0.32);
      });
      const tether = (p, t) => { if (!q("#t-" + p)) return; tl.to(q("#t-" + p), { attr: { rx: 110, cx: RB * 0.75 + 70 }, duration: 0.12, ease: "power2.out" }, t);
        tl.to(q("#t-" + p), { attr: { rx: 0, cx: RB * 0.75 }, duration: 0.1, ease: "power2.in" }, t + 0.14); };
      const popOut = (p, t, fromx, fromy, parent, to) => {
        const el = q("#" + p), [x, y] = to || P[p];
        if (q("#n-" + p)) tl.set(q("#n-" + p), { x: to ? to[0] - P[p][0] : 0, y: to ? to[1] - P[p][1] : 0 }, t);
        tl.set(el, { opacity: 1, x: CX + fromx, y: CY + fromy }, t);
        tl.fromTo(q(`#${p}-pop`), { scale: 0.25, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.32, ease: "back.out(1.6)", immediateRender: false }, t);
        tl.to(el, { x, duration: 0.36, ease: "power1.out" }, t);
        tl.to(el, { y: Math.min(y, CY + fromy) - 150, duration: 0.18, ease: "power2.out" }, t);
        tl.to(el, { y, duration: 0.18, ease: "power2.in" }, t + 0.18);
        tl.fromTo(q(`#${p}-sq`), { scaleY: 0.78, scaleX: 1.18, transformOrigin: "50% 100%" }, { scaleY: 1, scaleX: 1, duration: 0.3, ease: "elastic.out(1.1, 0.45)", immediateRender: false }, t + 0.36);
        tl.to(q(`#${parent}-sq`), { scaleX: 1.12, scaleY: 0.88, transformOrigin: "50% 100%", duration: 0.07, yoyo: true, repeat: 1 }, t);
        if (q("#b-" + p)) tl.to(q("#b-" + p), { attr: { "stroke-dashoffset": 0 }, duration: 0.4, ease: "power2.out" }, t + 0.05);
        if (q("#n-" + p)) show("#n-" + p, t + 0.42);
        crumbsOut(t, fromx, fromy);
      };
      const flyIn = (p, t) => {  // a piece bounces back into the middle and is swallowed
        const el = q("#" + p);
        tl.to(el, { x: CX, duration: 0.35, ease: "power1.in" }, t);
        tl.to(el, { y: CY - 140, duration: 0.17, ease: "power2.out" }, t);
        tl.to(el, { y: CY, duration: 0.18, ease: "power2.in" }, t + 0.17);
        tl.to(q(`#${p}-pop`), { scale: 0.3, transformOrigin: "50% 50%", duration: 0.35, ease: "power1.in" }, t);
        hide("#" + p, t + 0.35);
        if (q("#n-" + p)) hide("#n-" + p, t);
      };
      const hats = [q("#hatF"), q("#hatB")];
      const hatY = (s) => CY + 1.14 * RB - 2.0 * RB * s;
      tl.set(cam, at(CX, CY - 160, 1.05), 0);
      tl.set([q("#gc"), ...hats, q("#n-gc")], { opacity: 0 }, 0);
      tl.set(hats, { transformOrigin: "50% 100%" }, 0);

      // ---- 1808: the Spanish Empire sits on all of it
      tl.set(q("#sp"), { opacity: 1 }, 0);
      tl.fromTo(q("#sp"), { y: CY - 900 }, { y: CY, duration: 0.35, ease: "power2.in", immediateRender: false }, 0);
      tl.fromTo(q("#sp-sq"), { scaleY: 0.75, scaleX: 1.2, transformOrigin: "50% 100%" }, { scaleY: 1, scaleX: 1, duration: 0.4, ease: "elastic.out(1.2, 0.4)", immediateRender: false }, 0.35);
      tl.fromTo(q("#g-date span"), { scale: 0 }, { scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }, 0.05);
      show("#n-sp", 0.4);
      eyesTo("sp", "smug", 0);
      tl.to(q("#sp-crown"), { rotation: 6, transformOrigin: "50% 100%", duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut" }, 0.8);
      move(0.3, CX, CY - 120, 1.12, 2.4, "sine.inOut");
      roll(1810, 2.4, 0.4); stamp(2.8);
      tl.to(q("#sp-pop"), { x: 6, duration: 0.04, yoyo: true, repeat: 9, ease: "none" }, 2.45);
      eyesTo("sp", "worried", 2.5);
      move(2.9, CX + 80, CY - 60, 1.0, 0.5, "power2.out");
      popOut("ven", 3.0, 170, -100, "sp", [930, 860]); tl.to(q("#sp-pop"), { scale: 0.9, transformOrigin: "50% 100%", duration: 0.25 }, 3.0);
      eyesTo("sp", "shock", 3.0);
      popOut("nga", 3.9, -150, 40, "sp", [450, 1700]); tl.to(q("#sp-pop"), { scale: 0.8, transformOrigin: "50% 100%", duration: 0.25 }, 3.9);
      eyesTo("ven", "smug", 3.5); eyesTo("nga", "happy", 4.4);
      eyesTo("sp", "angry", 4.6); talk("sp", 4.65, 0.94);                       // "My colonies!"
      tl.to(q("#sp-crown"), { rotation: -12, transformOrigin: "50% 100%", duration: 0.08, yoyo: true, repeat: 5 }, 4.65);
      // Spain goes home, north-east across the ocean
      tl.to(q("#sp"), { x: CX + 900, y: CY - 1400, duration: 0.7, ease: "power2.in" }, 6.0);
      tl.to(q("#sp-pop"), { rotation: 200, scale: 0.4, transformOrigin: "50% 50%", duration: 0.7, ease: "power2.in" }, 6.0);
      hide("#n-sp", 6.0);
      // ---- 1819: Gran Colombia
      roll(1819, 6.6, 0.5); stamp(7.1);
      tl.set(q("#ecu"), { opacity: 1, x: P.ecu[0], y: P.ecu[1] }, 7.0);
      tl.fromTo(q("#ecu-pop"), { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, 7.0);
      eyesTo("ecu", "happy", 7.0);
      ["ven", "nga", "ecu"].forEach((p, i) => flyIn(p, 7.6 + i * 0.12));
      tl.set([q("#gc"), q("#n-gc")], { opacity: 1 }, 8.0); tl.set(q("#hatF"), { opacity: 1 }, 8.3);
      tl.set(q("#b-ven"), { attr: { "stroke-dashoffset": 100 } }, 8.0);
      tl.fromTo(q("#gc-pop"), { scale: 0.3, transformOrigin: "50% 100%" }, { scale: 1, duration: 0.45, ease: "elastic.out(1.1, 0.4)", immediateRender: false }, 8.0);
      tl.fromTo(hats, { y: hatY(1) - 700 }, { y: hatY(1), duration: 0.35, ease: "power2.in", immediateRender: false }, 8.3);
      tl.fromTo(q("#n-gc"), { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.22, ease: "back.out(2.5)", immediateRender: false }, 8.4);
      move(8.0, CX, CY - 100, 1.25, 1.6, "sine.inOut");
      eyesTo("gc", "smug", 8.0);
      eyesTo("gc", "happy", 10.4); talk("gc", 10.45, 0.86);                   // "Together forever!"
      tl.to(q("#gc-sq"), { y: -30, duration: 0.2, yoyo: true, repeat: 3, ease: "power2.out" }, 11.5);
      tl.to(hats, { y: hatY(1) - 30, duration: 0.2, yoyo: true, repeat: 3, ease: "power2.out" }, 11.5);
      // ---- 1826: Venezuela is restless
      roll(1826, 13.4, 0.5); stamp(13.9);
      eyesTo("gc", "neutral", 13.4);
      tl.to(q("#gc-pop"), { x: 7, duration: 0.05, yoyo: true, repeat: 11, ease: "none" }, 14.3);
      tl.to(hats, { x: "+=7", duration: 0.05, yoyo: true, repeat: 11, ease: "none" }, 14.3);
      look("gc", 22, 0, 14.4); eyesTo("gc", "worried", 14.4);
      tl.set(q("#ven"), { opacity: 1, x: CX + 175, y: CY - 30 }, 15.0);
      tl.fromTo(q("#ven-pop"), { scale: 0.2, transformOrigin: "50% 50%" }, { scale: 0.55, duration: 0.25, ease: "back.out(2)", immediateRender: false }, 15.0);
      eyesTo("ven", "neutral", 15.0);
      talk("ven", 15.4, 0.66);                                                    // "I'm bored."
      tl.to(q("#ven-pop"), { scale: 0.2, duration: 0.2, ease: "power2.in" }, 16.6); hide("#ven", 16.8);
      look("gc", 0, 0, 16.8); eyesTo("gc", "neutral", 17.0);
      // ---- 1830: they leave
      roll(1830, 18.5, 0.4); stamp(18.9);
      move(19.0, (CX + P.ven[0]) / 2, CY - 80, 1.15, 0.4, "power2.out");
      popOut("ven", 19.2, 150, -90, "gc"); tether("ven", 19.2);
      tl.to(q("#gc-pop"), { scale: 0.86, transformOrigin: "50% 100%", duration: 0.25, ease: "back.out(2)" }, 19.2);
      tl.to(hats, { y: hatY(0.86), scale: 0.86, duration: 0.25, ease: "back.out(2)" }, 19.2);
      eyesTo("gc", "shock", 19.2); look("gc", 18, -6, 19.25); eyesTo("ven", "smug", 19.7);
      move(20.4, (CX + P.ecu[0]) / 2 + 30, (CY + P.ecu[1]) / 2 - 60, 1.06, 0.4, "power2.out");
      popOut("ecu", 20.6, -120, 120, "gc"); tether("ecu", 20.6);
      tl.to(q("#gc-pop"), { scale: 0.75, transformOrigin: "50% 100%", duration: 0.25, ease: "back.out(2)" }, 20.6);
      tl.to(hats, { y: hatY(0.75), scale: 0.75, duration: 0.25, ease: "back.out(2)" }, 20.6);
      look("gc", -18, 8, 20.7); eyesTo("gc", "worried", 20.8); eyesTo("ecu", "happy", 21.0);
      // ---- 1831: the hat falls off; what is left is New Granada
      roll(1831, 22.5, 0.15); stamp(22.6);
      move(22.5, CX - 10, CY - 20, 1.2, 0.4, "power2.inOut");
      tl.to(hats, { x: CX - 150, y: hatY(0.75) - 24, rotation: -42, duration: 0.24, ease: "power2.in" }, 22.7);
      tl.set(q("#hatF"), { opacity: 0 }, 22.92); tl.set(q("#hatB"), { opacity: 1 }, 22.92);
      tl.to(hats, { x: CX - 330, y: CY + 1150, rotation: -140, duration: 0.65, ease: "power2.in" }, 22.94);
      tl.set(hats, { opacity: 0 }, 23.6);
      eyesTo("gc", "shock", 22.75); look("gc", 0, 0, 22.75);
      const flagTo = (from, to, t) => { tl.set(q("#gc-fl-" + from), { opacity: 0 }, t); tl.set(q("#gc-fl-" + to), { opacity: 1 }, t);
        tl.fromTo(q("#gc-sq"), { scaleX: 0.2 }, { scaleX: 1, duration: 0.18, ease: "back.out(2)", transformOrigin: "50% 50%", immediateRender: false }, t); };
      flagTo("gc", "ng", 23.1); hide("#n-gc", 23.1); show("#n-ng", 23.12);
      eyesTo("gc", "neutral", 23.6);
      [["ven", 5, -135], ["ecu", -30, 90]].forEach(([p, dx, dy]) => {
        tl.to([q("#" + p), q("#n-" + p)], { x: (i) => (i ? dx : P[p][0] + dx), y: (i) => (i ? dy : P[p][1] + dy), duration: 0.4, ease: "power2.inOut" }, 26.9);
        tl.to([q("#" + p), q("#n-" + p)], { x: (i) => (i ? 0 : P[p][0]), y: (i) => (i ? 0 : P[p][1]), duration: 0.4, ease: "power2.inOut" }, 38.3);
      });
      // the eight states take the stage: Venezuela's name steps aside for them, and comes back in 1863
      tl.set(q("#n-ven"), { opacity: 0 }, 27.6);
      tl.set(q("#n-ven"), { opacity: 1 }, 32.8);
      // ---- 1858: the Granadine Confederation, eight states
      roll(1858, 26.5, 0.8); stamp(27.3);
      move(27.3, CX, CY, 1.1, 0.5, "power2.inOut");
      hide("#gc", 27.6); hide("#n-ng", 27.6);
      qa(".mini").forEach((m, i) => { tl.set(m, { opacity: 1 }, 27.6); tl.fromTo(m, { x: CX, y: CY, scale: 0.2, transformOrigin: "50% 50%" }, { x: m.transform.baseVal[0].matrix.e, y: m.transform.baseVal[0].matrix.f, scale: 1, duration: 0.35, ease: "back.out(1.8)", immediateRender: false }, 27.6 + i * 0.03);
        tl.to(m, { y: "-=14", duration: 0.18, yoyo: true, repeat: 7, ease: "sine.inOut" }, 28.3 + i * 0.07); });
      show("#n-gcf", 27.9);
      for (let i = 0; i < 8; i++) { eyesTo("mn" + i, "neutral", 27.6); look("mn" + i, Math.cos(i) * 10, 0, 29.4); }
      talk("mn0", 29.6, 0.87); talk("mn3", 29.6, 0.87);                         // "We're... eight now?"
      for (let i = 0; i < 8; i++) eyesTo("mn" + i, "shock", 30.5);
      // ---- 1863: the United States of Colombia
      roll(1863, 32.0, 0.4); stamp(32.4);
      qa(".mini").forEach((m, i) => tl.to(m, { x: CX, y: CY, scale: 0.3, duration: 0.3, ease: "power2.in" }, 32.5));
      hide(".mini", 32.8); qa(".mini").forEach((m) => tl.set(m, { opacity: 0 }, 32.8));
      hide("#n-gcf", 32.5);
      tl.set(q("#gc-fl-ng"), { opacity: 0 }, 32.8); tl.set(q("#gc-fl-usc"), { opacity: 1 }, 32.8);
      tl.set(q("#gc"), { opacity: 1 }, 32.8);
      tl.fromTo(q("#gc-pop"), { scale: 0.3 }, { scale: 0.75, transformOrigin: "50% 100%", duration: 0.4, ease: "elastic.out(1.1, 0.45)", immediateRender: false }, 32.8);
      eyesTo("gc", "smug", 32.8); show("#n-usc", 33.0);
      move(33.6, (CX + __UX__) / 2 + 40, CY - 170, 1.0, 0.6, "power2.inOut");
      tl.set(q("#us"), { opacity: 1 }, 34.0);
      tl.fromTo(q("#us"), { y: __UY__ - 600 }, { y: __UY__, duration: 0.35, ease: "power2.in", immediateRender: false }, 34.0);
      tl.fromTo(q("#us-sq"), { scaleY: 0.75, scaleX: 1.2, transformOrigin: "50% 100%" }, { scaleY: 1, scaleX: 1, duration: 0.4, ease: "elastic.out(1.2, 0.4)", immediateRender: false }, 34.35);
      show("#n-us", 34.5);
      eyesTo("us", "angry", 34.6); look("us", 20, 8, 34.6);
      talk("us", 35.0, 0.89);                                                     // "Hey! That's my name!"
      eyesTo("gc", "shock", 35.3); look("gc", -20, -8, 35.3);
      tl.to(q("#us"), { x: __UX__ - 400, duration: 0.5, ease: "power2.in" }, 37.2); hide("#n-us", 37.2);
      // ---- 1886: just Colombia
      roll(1886, 38.0, 0.5); stamp(38.5);
      move(38.0, CX, CY - 60, 1.2, 0.5, "power2.inOut");
      flagTo("usc", "col", 38.7); hide("#n-usc", 38.7); show("#n-col", 38.72);
      eyesTo("gc", "smug", 38.7); look("gc", 0, 0, 38.7);
      talk("gc", 39.2, 1.16);                                                     // "Fine. Just Colombia."
      // ---- 1903: Panama, and a canal
      roll(1903, 41.5, 0.5); stamp(42.0);
      move(42.0, (CX + __PX__) / 2 + 90, (CY + __PY__) / 2 - 40, 1.04, 0.5, "power2.out");
      tl.set(q("#us"), { opacity: 1, x: __PX__ + 20, y: __PY__ - 360 }, 42.3);
      tl.fromTo(q("#us-pop"), { scale: 0, transformOrigin: "50% 50%" }, { scale: 0.85, duration: 0.3, ease: "back.out(2)", immediateRender: false }, 42.3);
      eyesTo("us", "smug", 42.3); show("#us-sh", 42.6);
      tl.to(q("#gc-pop"), { x: 6, duration: 0.04, yoyo: true, repeat: 7, ease: "none" }, 42.8);
      eyesTo("gc", "worried", 42.8);
      popOut("pan", 43.4, -140, -110, "gc"); tether("pan", 43.4);
      tl.to(q("#gc-pop"), { scale: 0.64, transformOrigin: "50% 100%", duration: 0.25, ease: "back.out(2)" }, 43.4);
      eyesTo("pan", "happy", 43.8); look("pan", 16, 6, 43.8);
      eyesTo("gc", "angry", 44.0); look("gc", -22, -10, 44.0);
      talk("gc", 44.1, 0.77);                                                     // "Not you too!"
      eyesTo("us", "happy", 45.4);
      talk("us", 45.5, 1.52);                                                     // "Don't mind me. Just digging a canal."
      tl.to(q("#us-sh"), { rotation: -25, transformOrigin: "50% 30%", duration: 0.18, yoyo: true, repeat: 7, ease: "sine.inOut" }, 45.5);
      tl.to(q("#canal"), { attr: { "stroke-dashoffset": 0 }, duration: 1.8, ease: "power1.inOut" }, 45.7);
      // ---- the end: three balls in the same colours look at each other
      move(48.6, 500, 1150, 1.05, 0.8, "power2.inOut");
      tl.to(q("#us"), { opacity: 0, duration: 0.3 }, 48.6);
      eyesTo("gc", "neutral", 48.8); eyesTo("ven", "neutral", 48.8); eyesTo("ecu", "neutral", 48.8);
      look("gc", 22, -6, 49.6); look("ven", -18, 4, 49.7); look("ecu", 16, -12, 49.8);
      look("gc", -20, 10, 50.8); look("ecu", 18, -14, 50.8); look("ven", -20, 8, 50.9);
      look("gc", 22, -6, 52.0); look("ven", -18, 4, 52.0);
      eyesTo("gc", "shock", 53.2); talk("gc", 53.2, 0.54);                      // "...wait."
      eyesTo("ven", "shock", 53.4); eyesTo("ecu", "shock", 53.45); look("gc", 0, -4, 53.2);
      tl.set(q("#qmarks"), { opacity: 1 }, 54.0);
      tl.fromTo(q("#qmarks"), { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.25, ease: "back.out(3)", immediateRender: false }, 54.0);
      eyesTo("pan", "smug", 54.1);
      tl.to(q("#qmarks"), { y: -12, duration: 0.3, yoyo: true, repeat: 9, ease: "sine.inOut" }, 54.3);
      // ---- life between the beats: every ball breathes, sways and blinks on its own rhythm, and the world drifts,
      // so no frame is ever still (MrSpherical's globe never stops turning)
      const idles = qa(".idle"), world = q("#g-cam svg");
      const life = { t: 0 };
      tl.fromTo(life, { t: 0 }, { t: 60, duration: 60, ease: "none", immediateRender: false, onUpdate: () => {
        const t = life.t;
        idles.forEach((g, i) => {
          const r = +g.dataset.r, k = i * 1.73, b = Math.sin(t * 3.1 + k);
          const sx = 1 + b * 0.035, sy = 1 - b * 0.035, rot = Math.sin(t * 2.3 + k * 1.3) * 3.5;
          g.setAttribute("transform", `translate(0 ${r}) rotate(${rot.toFixed(2)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(0 ${-r})`);
        });
        // the planet sways under everyone, turning about its own centre, like MrSpherical's globe
        world.style.transform = `translate(${(Math.sin(t * 0.9) * 30).toFixed(2)}px, ${(Math.sin(t * 0.7 + 1) * 22).toFixed(2)}px) rotate(${(Math.sin(t * 0.52) * 4.2 + Math.sin(t * 1.3) * 0.8).toFixed(3)}deg) scale(${(1.04 + Math.sin(t * 0.5) * 0.03).toFixed(4)})`;
      } }, 0);
      world.style.transformOrigin = `${__GCX__}px ${__GCY__}px`;
      qa(".blink").forEach((g, i) => {
        for (let t = 0.9 + (i * 0.77) % 2.4; t < 59.5; t += 2.6 + ((i * 1.31 + t) % 1.7)) {
          tl.to(g, { scaleY: 0.1, transformOrigin: "50% 50%", duration: 0.06, ease: "power1.in" }, t);
          tl.to(g, { scaleY: 1, duration: 0.08, ease: "power1.out" }, t + 0.1);
        }
      });
      window.__timelines["globe"] = tl;
    })();
  </script>"""
rep = {"__GCX__": f"{MAP['x0'] + 783 * MAP['s']:.0f}", "__GCY__": f"{MAP['y0'] + 2068 * MAP['s']:.0f}", "__CX__": f"{cx:.0f}", "__CY__": f"{cy:.0f}", "__RB__": str(R_BIG), "__VX__": f"{POS['ven'][0]:.0f}", "__VY__": f"{POS['ven'][1]:.0f}",
       "__EX__": f"{POS['ecu'][0]:.0f}", "__EY__": f"{POS['ecu'][1]:.0f}", "__PX__": f"{POS['pan'][0]:.0f}", "__PY__": f"{POS['pan'][1]:.0f}",
       "__NX__": f"{NGA[0]:.0f}", "__NY__": f"{NGA[1]:.0f}", "__UX__": f"{US_AT[0]:.0f}", "__UY__": f"{US_AT[1]:.0f}"}
for k, v in rep.items():
    JS = JS.replace(k, v)
globe = head + JS + after
open(os.path.join(ROOT, "compositions/globe.html"), "w").write(globe)
idx = re.sub(r'data-duration="10(\.0)?"', f'data-duration="{DUR}"', open(os.path.join(ROOT, "index.html")).read())
open(os.path.join(ROOT, "index.html"), "w").write(idx)
print("built 60 s; durations:", re.findall(r'data-duration="([0-9.]+)"', idx))
