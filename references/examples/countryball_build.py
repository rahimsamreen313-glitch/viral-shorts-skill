"""Builds the Gran Colombia speedrun: python3 tools/build.py -> index.html + compositions/globe.html

Countryballs over a cartoon globe, all drawn here as SVG. 1080x1920 (vertical, the user's call), 24 fps like the blueprint.
"""
import math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 10.0
INK = "#1f1a24"
LAND, LAND_SH, SEA = "#62b04b", "#4f9a3c", "#3d8fd6"

# ------------------------------------------------------------------ map of northern South America (rough, cartoon)
COLOMBIA = [(-77.4, 8.6), (-76.0, 9.4), (-75.3, 10.8), (-74.2, 11.3), (-72.6, 12.2), (-71.7, 12.4), (-71.3, 11.85), (-72.3, 11.1),
            (-73.0, 9.5), (-72.5, 8.0), (-72.3, 7.4), (-70.8, 7.0), (-69.5, 6.1), (-67.5, 6.2), (-67.8, 4.5), (-67.3, 2.5),
            (-66.9, 1.2), (-69.4, 1.0), (-69.9, -0.2), (-69.5, -1.2), (-70.0, -4.2), (-72.0, -2.4), (-73.6, -1.3), (-75.2, -0.1),
            (-77.0, 0.4), (-78.8, 1.4), (-77.6, 3.6), (-77.4, 6.6), (-77.9, 7.2), (-77.2, 7.9)]
VENEZUELA = [(-71.3, 11.85), (-70.2, 11.6), (-69.9, 12.1), (-68.5, 10.6), (-66.9, 10.6), (-64.2, 10.6), (-62.0, 10.7), (-61.0, 8.6),
             (-60.0, 8.5), (-61.2, 6.7), (-60.7, 5.2), (-62.8, 4.0), (-64.8, 4.1), (-64.0, 2.3), (-65.4, 1.1), (-66.9, 1.2),
             (-67.3, 2.5), (-67.8, 4.5), (-67.5, 6.2), (-69.5, 6.1), (-70.8, 7.0), (-72.3, 7.4), (-72.5, 8.0), (-73.0, 9.5), (-72.3, 11.1)]
ECUADOR = [(-78.8, 1.4), (-77.0, 0.4), (-75.2, -0.1), (-75.6, -1.5), (-76.6, -2.6), (-78.3, -3.4), (-80.3, -3.4), (-80.0, -2.4),
           (-80.9, -1.9), (-80.4, -0.4), (-80.1, 0.8), (-79.0, 1.5)]
PANAMA = [(-77.4, 8.6), (-78.9, 9.4), (-79.9, 9.35), (-81.3, 8.85), (-82.6, 9.4), (-82.9, 9.6), (-82.9, 8.0), (-81.0, 7.6),
          (-80.3, 7.4), (-80.4, 8.3), (-79.5, 8.95), (-78.4, 8.4), (-77.9, 7.2), (-77.2, 7.9)]
LANDMASS = [(-92, 16), (-86, 15.8), (-83.6, 14.9), (-83.5, 10.9), (-82.9, 9.6)] + PANAMA[5::-1][:0] + [
    (-82.6, 9.4), (-81.3, 8.85), (-79.9, 9.35), (-78.9, 9.4), (-77.4, 8.6), (-76.0, 9.4), (-75.3, 10.8), (-74.2, 11.3), (-72.6, 12.2),
    (-71.7, 12.4), (-71.3, 11.85), (-70.2, 11.6), (-69.9, 12.1), (-68.5, 10.6), (-66.9, 10.6), (-64.2, 10.6), (-62.0, 10.7),
    (-61.0, 8.6), (-60.0, 8.5), (-58.2, 6.8), (-55, 5.8), (-51.5, 4.4), (-50, 1.5), (-44, -2), (-38, -25), (-70.3, -25), (-71, -18), (-76.2, -14), (-77.6, -11),
    (-79.3, -7.2), (-81.2, -5.2), (-80.3, -3.4), (-80.0, -2.4), (-80.9, -1.9), (-80.4, -0.4), (-80.1, 0.8), (-79.0, 1.5),
    (-78.8, 1.4), (-77.6, 3.6), (-77.4, 6.6), (-77.9, 7.2), (-78.4, 8.4), (-79.5, 8.95), (-80.4, 8.3), (-80.3, 7.4),
    (-81.0, 7.6), (-82.9, 8.0), (-85.7, 9.9), (-85.9, 11.2), (-87.7, 13.0), (-92, 14.6)]
SX, SY, LON0, LAT0, X0, Y0 = 45, 48, -72, 4, 540, 1150


def proj(lon, lat):
    return (X0 + (lon - LON0) * SX, Y0 - (lat - LAT0) * SY)


def path(pts, close=True):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in (proj(*p) for p in pts)) + (" Z" if close else "")


def centroid(pts):
    xs, ys = zip(*(proj(*p) for p in pts))
    return sum(xs) / len(xs), sum(ys) / len(ys)


# where the balls stand (screen space at camera 1.0)
POS = globals().get("POS_OVERRIDE") or {"col": proj(-72.8, 4.8), "ven": proj(-65.6, 7.4), "ecu": proj(-79.2, -2.2), "pan": proj(-80.4, 8.7)}

# ------------------------------------------------------------------ countryballs


def flag(kind, r, pid):
    """Flag pattern for a ball of radius r, centred on 0,0."""
    d = 2 * r
    y = lambda f: -r + f * d
    if kind == "gc":  # Gran Colombia: yellow / blue / red with a small emblem
        return (f'<rect x="{-r}" y="{-r}" width="{d}" height="{d / 3 + 1}" fill="#f7cf1d"/><rect x="{-r}" y="{y(1 / 3)}" width="{d}" height="{d / 3 + 1}" fill="#1f45a8"/>'
                f'<rect x="{-r}" y="{y(2 / 3)}" width="{d}" height="{d / 3}" fill="#d3202f"/>')
    if kind == "ven":  # Venezuela: equal thirds and an arc of white stars
        stars = "".join(f'<circle cx="{r * 0.42 * math.cos(math.radians(a)):.1f}" cy="{r * 0.52 - r * 0.42 * math.sin(math.radians(a)):.1f}" r="{r * 0.05:.1f}" fill="#fff"/>'
                        for a in range(38, 143, 15))
        return (f'<rect x="{-r}" y="{-r}" width="{d}" height="{d / 3 + 1}" fill="#f7cf1d"/><rect x="{-r}" y="{y(1 / 3)}" width="{d}" height="{d / 3 + 1}" fill="#1f45a8"/>'
                f'<rect x="{-r}" y="{y(2 / 3)}" width="{d}" height="{d / 3}" fill="#d3202f"/>' + stars)
    if kind in ("col", "ecu"):  # yellow half, blue, red (Ecuador adds its coat of arms)
        s = (f'<rect x="{-r}" y="{-r}" width="{d}" height="{d / 2 + 1}" fill="#f7cf1d"/><rect x="{-r}" y="{y(0.5)}" width="{d}" height="{d / 4 + 1}" fill="#1f45a8"/>'
             f'<rect x="{-r}" y="{y(0.75)}" width="{d}" height="{d / 4}" fill="#d3202f"/>')
        if kind == "ecu":
            s += (f'<ellipse cx="0" cy="{y(0.66)}" rx="{r * 0.11}" ry="{r * 0.13}" fill="#8fcbe9" stroke="#7a4a1c" stroke-width="4"/>'
                  f'<path d="M{-r * 0.15} {y(0.57)} Q0 {y(0.53)} {r * 0.15} {y(0.57)} L0 {y(0.6)} Z" fill="#5a3a1a"/>')
        return s
    if kind == "ng":  # New Granada 1831: vertical red / blue / yellow
        return (f'<rect x="{-r}" y="{-r}" width="{d / 3 + 1}" height="{d}" fill="#d3202f"/><rect x="{-r + d / 3}" y="{-r}" width="{d / 3 + 1}" height="{d}" fill="#1f45a8"/>'
                f'<rect x="{-r + 2 * d / 3}" y="{-r}" width="{d / 3}" height="{d}" fill="#f7cf1d"/>')
    if kind == "pan":  # Panama: quarters with two stars
        star = lambda cx, cy, c: f'<path d="{star_path(cx, cy, r * 0.16)}" fill="{c}"/>'
        return (f'<rect x="{-r}" y="{-r}" width="{d}" height="{d}" fill="#fff"/><rect x="0" y="{-r}" width="{r}" height="{r}" fill="#d3202f"/>'
                f'<rect x="{-r}" y="0" width="{r}" height="{r}" fill="#1f45a8"/>' + star(-r / 2, -r / 2, "#1f45a8") + star(r / 2, r / 2, "#d3202f"))
    raise ValueError(kind)


def star_path(cx, cy, R):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = R if k % 2 == 0 else R * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def eye_shape(cx, cy, rx, ry, lid, w):
    """A white eye cut by a straight lid (lid = (y at left edge, y at right edge)), with the lid drawn as a thick line."""
    pts = [(cx + rx * math.cos(2 * math.pi * k / 72), cy + ry * math.sin(2 * math.pi * k / 72)) for k in range(72)]
    if lid is None:
        return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#fff" stroke="{INK}" stroke-width="{w:.1f}"/>'
    x0, x1 = cx - rx * 1.3, cx + rx * 1.3
    line = lambda x: lid[0] + (lid[1] - lid[0]) * (x - x0) / (x1 - x0)
    f = [y - line(x) for x, y in pts]
    poly, cuts = [], []
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        if f[i] >= 0: poly.append(pts[i])
        if (f[i] >= 0) != (f[j] >= 0):
            t = f[i] / (f[i] - f[j])
            q = (pts[i][0] + t * (pts[j][0] - pts[i][0]), pts[i][1] + t * (pts[j][1] - pts[i][1]))
            poly.append(q); cuts.append(q)
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"
    lidline = f'<path d="M{cuts[0][0]:.1f} {cuts[0][1]:.1f} L{cuts[1][0]:.1f} {cuts[1][1]:.1f}" stroke="{INK}" stroke-width="{w * 1.5:.1f}" stroke-linecap="round"/>' if len(cuts) == 2 else ""
    return f'<path d="{d}" fill="#fff" stroke="{INK}" stroke-width="{w:.1f}" stroke-linejoin="round"/>' + lidline


def eyes(prefix, r, kinds):
    """Countryball eyes: white ovals, no pupils. Each expression is its own group."""
    ex, ey, rx, ry = r * 0.3, -r * 0.16, r * 0.17, r * 0.22
    w = r * 0.055
    out = []
    for k in kinds:
        g = []
        for s in (-1, 1):
            cx = s * ex
            if k == "happy":
                g.append(f'<path d="M{cx - rx} {ey + ry * 0.2} Q{cx} {ey - ry * 1.1} {cx + rx} {ey + ry * 0.2}" fill="none" stroke="{INK}" stroke-width="{r * 0.07:.1f}" stroke-linecap="round"/>')
                continue
            hi, lo = ey - ry * 1.25, ey - ry * 0.15
            lid = {"neutral": None, "shock": None, "smug": (ey - ry * 0.1, ey - ry * 0.1),
                   "worried": (lo, hi) if s < 0 else (hi, lo), "angry": (hi, lo) if s < 0 else (lo, hi)}[k]
            sc = 1.25 if k == "shock" else 1.0
            g.append(eye_shape(cx, ey, rx * sc, ry * sc, lid, w))
        out.append(f'<g id="{prefix}-e-{k}" style="opacity:{1 if k == kinds[0] else 0}">{"".join(g)}</g>')
    return "".join(out)


SPR = globals().get("SPRITES")


def sprite_img(k, r):
    """Flow's own drawing of this ball, sized so its ball has radius r and its centre sits at 0,0."""
    name = SPR["map"][k]
    m = SPR["meta"][name]
    s = r / m["r"]
    star = f'<path d="{star_path(0, r * 0.24, r * 0.2)}" fill="#fff" stroke="{INK}" stroke-width="{r * 0.03:.1f}"/>' if k == "star" else ""
    return f'<image href="assets/cut/{name}.png" x="{-m["cx"] * s:.1f}" y="{-m["cy"] * s:.1f}" width="{m["w"] * s:.1f}" height="{m["h"] * s:.1f}"/>{star}'


def ball(prefix, kind, r, lid, kinds=("neutral", "happy", "worried", "angry", "shock", "smug"), extra_flags=(), lumps=()):
    """A countryball: flag clipped to a circle, soft shading, outline, eyes (which move as a group to look around)."""
    if SPR:  # Flow's shaded, lumpy ball; the eyes stay in code so they can blink, look and react
        flags = f'<g id="{prefix}-fl-{kind}">{sprite_img(kind, r)}</g>' + "".join(
            f'<g id="{prefix}-fl-{k}" style="opacity:0">{sprite_img(k, r)}</g>' for k in extra_flags)
        return f'''<g id="{prefix}-sq">
      <ellipse cx="0" cy="{r * 1.08}" rx="{r * 0.78}" ry="{r * 0.13}" fill="rgba(0,0,0,0.25)"/>
      {"".join(f'<circle id="{prefix}-l{i}" r="1" style="opacity:0"/>' for i, _ in enumerate(lumps))}
      <g class="idle" data-r="{r:.0f}">{flags}
      <g id="{prefix}-eyes"><g class="blink">{eyes(prefix, r, kinds)}</g></g></g>
    </g>'''
    flags = f'<g id="{prefix}-fl-{kind}">{flag(kind, r, prefix)}</g>' + "".join(
        f'<g id="{prefix}-fl-{k}" style="opacity:0">{flag(k, r, prefix)}</g>' for k in extra_flags)
    return f'''<g id="{prefix}-sq">
      <ellipse cx="0" cy="{r * 0.98}" rx="{r * 0.85}" ry="{r * 0.16}" fill="rgba(0,0,0,0.22)"/>
      <circle cx="{-r * 0.42}" cy="{r * 0.9}" r="{r * 0.16}" style="fill:var(--foot)" stroke="{INK}" stroke-width="{r * 0.05:.1f}"/>
      <circle cx="{r * 0.42}" cy="{r * 0.9}" r="{r * 0.16}" style="fill:var(--foot)" stroke="{INK}" stroke-width="{r * 0.05:.1f}"/>
      {"".join(f'<circle id="{prefix}-l{i}" cx="{x * r:.1f}" cy="{y * r:.1f}" r="{rr * r:.1f}" fill="{c}" stroke="{INK}" stroke-width="{r * 0.05:.1f}" style="opacity:0"/>' for i, (x, y, rr, c) in enumerate(lumps))}
      <clipPath id="{prefix}-clip"><circle r="{r}"/></clipPath>
      <g clip-path="url(#{prefix}-clip)">{flags}
        <circle r="{r}" fill="url(#ballshade)"/>
        <ellipse cx="{-r * 0.38}" cy="{-r * 0.5}" rx="{r * 0.32}" ry="{r * 0.2}" fill="rgba(255,255,255,0.35)" transform="rotate(-30 {-r * 0.38} {-r * 0.5})"/>
      </g>
      <circle r="{r}" fill="none" stroke="{INK}" stroke-width="{r * 0.06:.1f}"/>
      <g id="{prefix}-eyes">{eyes(prefix, r, kinds)}</g>
    </g>'''


BICORNE = (f'<g id="gc-hat"><path d="M-170 -10 Q-120 -120 0 -130 Q120 -120 170 -10 Q90 -40 0 -40 Q-90 -40 -170 -10 Z" fill="#1b1b22" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
           f'<path d="M-150 -18 Q-80 -50 0 -50 Q80 -50 150 -18" fill="none" stroke="#e2b23c" stroke-width="10"/>'
           f'<circle cx="0" cy="-78" r="26" fill="#d3202f" stroke="{INK}" stroke-width="6"/><circle cx="0" cy="-78" r="17" fill="#1f45a8"/><circle cx="0" cy="-78" r="8" fill="#f7cf1d"/></g>')

if SPR:  # Flow's bicorne, sitting where the drawn one did (brim at y -10)
    _hm = SPR["meta"]["hat"]; _hs = 380 / _hm["w"]
    BICORNE = f'<g id="gc-hat"><image href="assets/cut/hat.png" x="-190" y="{58 - _hm["h"] * _hs:.1f}" width="380" height="{_hm["h"] * _hs:.1f}"/></g>'

R_BIG, R_KID = 235, 134


def label(id_, text, x, y, size=48):
    return (f'<g transform="translate({x:.0f} {y:.0f})"><g id="{id_}" style="opacity:0"><text x="0" y="0" text-anchor="middle" font-family="Montserrat" '
            f'font-weight="900" font-style="italic" font-size="{size}" fill="#fff" stroke="{INK}" stroke-width="12" paint-order="stroke fill" letter-spacing="1">{text}</text></g></g>')


cx, cy = POS["col"]
kids = ""
for p, kind, foot in [("ven", "ven", "#d3202f"), ("ecu", "ecu", "#d3202f"), ("pan", "pan", "#1f45a8")]:
    x, y = POS[p]
    kids += f'<g id="{p}" transform="translate({cx:.0f} {cy:.0f})" style="opacity:0;--foot:{foot}"><g id="{p}-pop">{ball(p, kind, R_KID, "#f7cf1d" if p != "pan" else "#ffffff")}</g></g>'

tethers = "".join(
    f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({math.degrees(math.atan2(fy, fx)):.1f})"><ellipse id="t-{p}" cx="{R_BIG * 0.75:.0f}" cy="0" rx="0" ry="{R_BIG * 0.22:.0f}" fill="{c}" stroke="{INK}" stroke-width="10"/></g>'
    for p, fx, fy, c in [("ven", 150, -90, "#f7cf1d"), ("ecu", -120, 120, "#d3202f"), ("pan", -140, -110, "#f7cf1d")])
names = (label("n-gc", "GRAN COLOMBIA", cx, cy + R_BIG + 90, 54) + label("n-ng", "NEW GRANADA", cx, cy + R_BIG * 0.72 + 80, 50)
         + label("n-col", "COLOMBIA", cx, cy + R_BIG * 0.62 + 78, 50)
         + "".join(label(f"n-{p}", t, POS[p][0], POS[p][1] + R_KID + 70, 46) for p, t in [("ven", "VENEZUELA"), ("ecu", "ECUADOR"), ("pan", "PANAMA")]))
crumbs = "".join(f'<circle class="crumb" cx="0" cy="0" r="{9 + (k % 3) * 4}" fill="{c}" stroke="{INK}" stroke-width="4" style="opacity:0"/>'
                 for k, c in enumerate(["#f7cf1d", "#1f45a8", "#d3202f", "#f7cf1d", "#d3202f", "#1f45a8"] * 3))

globe = f'''<template>
  <style>
    #g-root {{ position:absolute; inset:0; overflow:hidden; background:#0a1838; }}
    #g-cam {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:0 0; }}
    #g-cam svg {{ position:absolute; left:0; top:0; overflow:visible; }}
    #g-date {{ position:absolute; left:0; right:0; top:150px; text-align:center; font-family:"Montserrat", sans-serif; font-weight:900;
      font-style:italic; font-size:170px; color:#fff; -webkit-text-stroke:18px {INK}; paint-order:stroke fill; letter-spacing:2px; }}
    #g-date span {{ display:inline-block; text-shadow:0 10px 0 rgba(0,0,0,0.35); }}
    #g-q {{ position:absolute; inset:0; }}
  </style>
  <div id="g-root" data-composition-id="globe" data-width="1080" data-height="1920">
    <div id="g-cam" data-layout-allow-overflow>
      <svg width="1080" height="1920" viewBox="0 0 1080 1920">
        <defs>
          <radialGradient id="g-space" cx="50%" cy="100%" r="90%"><stop offset="0" stop-color="#2a5bb0"/><stop offset="0.45" stop-color="#132d66"/><stop offset="1" stop-color="#070f26"/></radialGradient>
          <radialGradient id="g-shade" cx="50%" cy="10%" r="95%"><stop offset="0.55" stop-color="rgba(0,0,0,0)"/><stop offset="1" stop-color="rgba(0,10,40,0.38)"/></radialGradient>
          <linearGradient id="g-sides" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="rgba(0,10,40,0.42)"/><stop offset="0.28" stop-color="rgba(0,10,40,0)"/>
            <stop offset="0.72" stop-color="rgba(0,10,40,0)"/><stop offset="1" stop-color="rgba(0,10,40,0.42)"/></linearGradient>
          <radialGradient id="ballshade" cx="0.36" cy="0.32" r="0.78"><stop offset="0.5" stop-color="rgba(0,0,0,0)"/><stop offset="1" stop-color="rgba(0,0,20,0.26)"/></radialGradient>
          <clipPath id="g-globe"><circle cx="540" cy="3060" r="2600"/></clipPath>
        </defs>
        <rect x="-900" y="-900" width="2900" height="3800" fill="url(#g-space)"/>
        {"".join(f'<circle cx="{(k * 137) % 1900 - 400}" cy="{(k * 89) % 520 - 200}" r="{1.5 + (k % 3)}" fill="#fff" opacity="{0.35 + (k % 4) * 0.15}"/>' for k in range(70))}
        <circle cx="540" cy="3060" r="2622" fill="#8fd3ff" opacity="0.35"/>
        <circle cx="540" cy="3060" r="2608" fill="#bfe8ff" opacity="0.5"/>
        <g clip-path="url(#g-globe)">
          <rect x="-900" y="300" width="2900" height="3000" fill="{SEA}"/>
          {"".join(f'<path d="M{-400 + k * 160} {560 + (k % 5) * 170} q30 -14 60 0 t60 0" fill="none" stroke="#7fc0f0" stroke-width="6" stroke-linecap="round" opacity="0.6"/>' for k in range(16))}
          <path d="{path(LANDMASS)}" fill="{LAND}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
          <path d="{path(LANDMASS)}" fill="none" stroke="#9fd98a" stroke-width="5" stroke-linejoin="round" transform="translate(-6 -6)" opacity="0.55"/>
          <path d="{path([(-77.4, 8.6), (-76.0, 9.4), (-75.3, 10.8), (-74.2, 11.3), (-72.6, 12.2), (-71.7, 12.4), (-71.3, 11.85)], False)}" fill="none"/>
          <path id="b-gc" d="{path(COLOMBIA)} {path(VENEZUELA)} {path(ECUADOR)} {path(PANAMA)}" fill="#f2d34f" opacity="0.22"/>
          <path id="b-ven" d="{path([(-71.3, 11.85), (-72.3, 11.1), (-73.0, 9.5), (-72.5, 8.0), (-72.3, 7.4), (-70.8, 7.0), (-69.5, 6.1), (-67.5, 6.2), (-67.8, 4.5), (-67.3, 2.5), (-66.9, 1.2)], False)}"
            fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
          <path id="b-ecu" d="{path([(-78.8, 1.4), (-77.0, 0.4), (-75.2, -0.1), (-75.6, -1.5), (-76.6, -2.6), (-78.3, -3.4)], False)}"
            fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
          <path id="b-pan" d="{path([(-77.4, 8.6), (-77.2, 7.9), (-77.9, 7.2)], False)}"
            fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
          <path d="{path([(-75.2, -0.1), (-73.6, -1.3), (-72.0, -2.4), (-70.0, -4.2), (-69.5, -1.2), (-69.9, -0.2), (-69.4, 1.0), (-66.9, 1.2), (-65.4, 1.1), (-64.0, 2.3), (-64.8, 4.1), (-62.8, 4.0), (-60.7, 5.2), (-61.2, 6.7), (-60.0, 8.5)], False)}"
            fill="none" stroke="{INK}" stroke-width="5" stroke-dasharray="14 10" opacity="0.55"/>
          <rect x="-900" y="300" width="2900" height="3000" fill="url(#g-shade)"/>
          <rect x="-300" y="300" width="1680" height="3000" fill="url(#g-sides)"/>
        </g>
        {tethers}
        {kids}
        <g id="hatB" transform="translate({cx:.0f} {cy - R_BIG * 0.86:.0f})" style="opacity:0">{BICORNE.replace('id="gc-hat"', 'id="hatB-i"')}</g>
        <g id="gc" transform="translate({cx:.0f} {cy:.0f})" style="--foot:#d3202f"><g id="gc-pop">
          {ball("gc", "gc", R_BIG, "#f7cf1d", extra_flags=("ng", "col"), lumps=[(0.55, 0.78, 0.16, "#d3202f"), (0.12, 0.98, 0.15, "#d3202f"), (-0.58, 0.76, 0.16, "#d3202f"), (-0.18, 0.99, 0.13, "#d3202f"), (0.36, 0.93, 0.12, "#d3202f")])}
        </g></g>
        <g id="hatF" transform="translate({cx:.0f} {cy - R_BIG * 0.86:.0f})">{BICORNE.replace('id="gc-hat"', 'id="hatF-i"')}</g>
        <g id="crumbs" transform="translate({cx:.0f} {cy:.0f})">{crumbs}</g>
        {names}
        <g id="qmarks" style="opacity:0">{"".join(f'<text x="{POS[p][0] + dx:.0f}" y="{POS[p][1] - rr - 40:.0f}" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="110" fill="#fff" stroke="{INK}" stroke-width="12" paint-order="stroke fill">?</text>' for p, rr, dx in [("ven", R_KID, 0), ("ecu", R_KID * 0.1, -200), ("col", R_BIG * 1.15, -40)])}</g>
      </svg>
    </div>
    <div id="g-date"><span id="g-year">1819</span></div>
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const q = (s) => document.querySelector('[data-composition-id="globe"] ' + s);
      const qa = (s) => [...document.querySelectorAll('[data-composition-id="globe"] ' + s)];
      const tl = gsap.timeline({{ paused: true }});
      const cam = q("#g-cam");
      const at = (px, py, s) => ({{ x: 540 - s * px, y: 960 - s * py, scale: s }});
      const move = (t, px, py, s, dur, ease) => tl.to(cam, {{ ...at(px, py, s), duration: dur, ease: ease || "power2.inOut" }}, t);
      const eyesTo = (who, kind, t) => {{ tl.set(qa(`[id^=${{who}}-e-]`), {{ opacity: 0 }}, t); tl.set(q(`#${{who}}-e-${{kind}}`), {{ opacity: 1 }}, t); }};
      const look = (who, dx, dy, t, dur) => tl.to(q(`#${{who}}-eyes`), {{ x: dx, y: dy, duration: dur || 0.12, ease: "power2.out" }}, t);
      const year = {{ v: 1819 }};
      const roll = (to, t, dur) => tl.to(year, {{ v: to, duration: dur, ease: "none", onUpdate: () => {{ q("#g-year").textContent = Math.round(year.v); }} }}, t);
      const stamp = (t) => tl.fromTo(q("#g-date span"), {{ scale: 1.35 }}, {{ scale: 1, duration: 0.2, ease: "back.out(3)", immediateRender: false }}, t);
      const talk = (who, t, dur) => {{ const n = Math.max(1, Math.round(dur / 0.16));
        tl.to(q(`#${{who}}-sq`), {{ scaleY: 0.93, scaleX: 1.05, transformOrigin: "50% 100%", duration: 0.08, yoyo: true, repeat: n * 2 - 1, ease: "sine.inOut" }}, t); }};
      const crumbsOut = (t, dirx, diry) => qa(".crumb").slice(0, 6).forEach((c, i) => {{
        const a = Math.atan2(diry, dirx) + (i - 2.5) * 0.35;
        tl.set(c, {{ opacity: 1, x: dirx * 0.9, y: diry * 0.9 }}, t);
        tl.to(c, {{ x: dirx + Math.cos(a) * (170 + i * 30), y: diry + Math.sin(a) * (170 + i * 30) + 60, duration: 0.45, ease: "power2.out" }}, t);
        tl.to(c, {{ opacity: 0, duration: 0.15 }}, t + 0.32);
      }});
      const popOut = (p, t, fromx, fromy) => {{
        const el = q("#" + p);
        const [x, y] = {{ ven: [{POS["ven"][0]:.0f}, {POS["ven"][1]:.0f}], ecu: [{POS["ecu"][0]:.0f}, {POS["ecu"][1]:.0f}], pan: [{POS["pan"][0]:.0f}, {POS["pan"][1]:.0f}] }}[p];
        tl.set(el, {{ opacity: 1, x: {cx:.0f} + fromx, y: {cy:.0f} + fromy }}, t);
        tl.fromTo(q(`#${{p}}-pop`), {{ scale: 0.25, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.32, ease: "back.out(1.6)", immediateRender: false }}, t);
        tl.to(el, {{ x, duration: 0.36, ease: "power1.out" }}, t);
        tl.to(el, {{ y: Math.min(y, {cy:.0f} + fromy) - 150, duration: 0.18, ease: "power2.out" }}, t);
        tl.to(el, {{ y, duration: 0.18, ease: "power2.in" }}, t + 0.18);
        tl.fromTo(q(`#${{p}}-sq`), {{ scaleY: 0.78, scaleX: 1.18, transformOrigin: "50% 100%" }}, {{ scaleY: 1, scaleX: 1, duration: 0.3, ease: "elastic.out(1.1, 0.45)", immediateRender: false }}, t + 0.36);
        tl.to(q("#gc-sq"), {{ scaleX: 1.12, scaleY: 0.88, transformOrigin: "50% 100%", duration: 0.07, yoyo: true, repeat: 1 }}, t);
        tl.to(q("#b-" + p), {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 0.4, ease: "power2.out" }}, t + 0.05);
        tl.set(q("#n-" + p), {{ opacity: 1 }}, t + 0.42);
        tl.fromTo(q("#n-" + p), {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.22, ease: "back.out(2.5)", immediateRender: false }}, t + 0.42);
        crumbsOut(t, fromx, fromy);
      }};

      const hats = [q("#hatF"), q("#hatB")];
      const hatY = (s) => {cy:.0f} + {1.14 * R_BIG:.1f} - {2.0 * R_BIG:.1f} * s;   // the top of the head as the ball shrinks from its feet
      tl.set(hats, {{ transformOrigin: "50% 100%" }}, 0);
      tl.fromTo(hats, {{ y: hatY(1) - 700 }}, {{ y: hatY(1), duration: 0.3, ease: "power2.in", immediateRender: false }}, 0);
      tl.to(hats, {{ x: "+=6", duration: 0.04, yoyo: true, repeat: 9, ease: "none" }}, 1.55);
      tl.to(hats, {{ y: hatY(0.86), scale: 0.86, duration: 0.25, ease: "back.out(2)" }}, 2.0);
      tl.to(hats, {{ y: hatY(0.75), scale: 0.75, duration: 0.25, ease: "back.out(2)" }}, 3.0);
      const lump = (i, t) => {{ tl.set(q("#gc-l" + i), {{ opacity: 1 }}, t);
        tl.fromTo(q("#gc-l" + i), {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.25, ease: "back.out(3)", immediateRender: false }}, t); }};
      const tether = (p, t) => {{ tl.to(q("#t-" + p), {{ attr: {{ rx: 110, cx: {R_BIG * 0.75 + 70:.0f} }}, duration: 0.12, ease: "power2.out" }}, t);
        tl.to(q("#t-" + p), {{ attr: {{ rx: 0, cx: {R_BIG * 0.75:.0f} }}, duration: 0.1, ease: "power2.in" }}, t + 0.14); }};
      // 1819: Gran Colombia drops onto the map, proud
      tl.set(cam, at({cx:.0f}, {cy - 140:.0f}, 1.25), 0);
      tl.fromTo(q("#gc"), {{ y: {cy - 700:.0f} }}, {{ y: {cy:.0f}, duration: 0.3, ease: "power2.in", immediateRender: false }}, 0);
      tl.fromTo(q("#gc-sq"), {{ scaleY: 0.75, scaleX: 1.2, transformOrigin: "50% 100%" }}, {{ scaleY: 1, scaleX: 1, duration: 0.35, ease: "elastic.out(1.2, 0.4)", immediateRender: false }}, 0.3);
      tl.fromTo(q("#g-date span"), {{ scale: 0 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, 0.05);
      tl.set(q("#n-gc"), {{ opacity: 1 }}, 0.32);
      tl.fromTo(q("#n-gc"), {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.22, ease: "back.out(2.5)", immediateRender: false }}, 0.32);
      eyesTo("gc", "smug", 0);
      eyesTo("gc", "happy", 0.45); talk("gc", 0.45, 0.86);         // "Together forever!"
      move(0.3, {cx:.0f}, {cy - 80:.0f}, 1.32, 1.2, "sine.inOut");
      eyesTo("gc", "neutral", 1.4);
      tl.to(q("#gc-pop"), {{ x: 6, duration: 0.04, yoyo: true, repeat: 9, ease: "none" }}, 1.55);   // something is wrong
      eyesTo("gc", "worried", 1.6);
      roll(1830, 1.55, 0.4); stamp(1.95);
      // 1830: Venezuela, then Ecuador, pop out of it
      move(1.95, {(cx + POS["ven"][0]) / 2:.0f}, {cy - 80:.0f}, 1.15, 0.4, "power2.out");
      popOut("ven", 2.0, 150, -90); tether("ven", 2.0); lump(0, 2.1); lump(4, 2.2);
      tl.to(q("#gc-pop"), {{ scale: 0.86, transformOrigin: "50% 100%", duration: 0.25, ease: "back.out(2)" }}, 2.0);
      eyesTo("gc", "shock", 2.0); look("gc", 18, -6, 2.05);
      eyesTo("ven", "smug", 2.4); look("ven", -16, 0, 2.4);
      move(2.95, {(cx + POS["ecu"][0]) / 2:.0f}, {(cy + POS["ecu"][1]) / 2 - 60:.0f}, 1.15, 0.4, "power2.out");
      popOut("ecu", 3.0, -120, 120); tether("ecu", 3.0); lump(2, 3.1); lump(3, 3.2);
      tl.to(q("#gc-pop"), {{ scale: 0.75, transformOrigin: "50% 100%", duration: 0.25, ease: "back.out(2)" }}, 3.0);
      look("gc", -18, 8, 3.05); eyesTo("gc", "worried", 3.1);
      eyesTo("ecu", "happy", 3.4); look("ecu", 14, -8, 3.4);
      // 1831: the hat falls off; what is left is New Granada
      move(3.9, {cx - 60:.0f}, {cy - 20:.0f}, 1.38, 0.4, "power2.inOut");
      roll(1831, 3.9, 0.15); stamp(4.0);
      tl.to(hats, {{ x: {cx - 150:.0f}, y: hatY(0.75) - 24, rotation: -42, duration: 0.24, ease: "power2.in" }}, 4.0);
      tl.set(q("#hatF"), {{ opacity: 0 }}, 4.22); tl.set(q("#hatB"), {{ opacity: 1 }}, 4.22);
      tl.to(hats, {{ x: {cx - 290:.0f}, y: {cy + 120:.0f}, rotation: -16, duration: 0.3, ease: "power2.in" }}, 4.24);
      tl.to(hats, {{ y: {cy + 96:.0f}, duration: 0.09, yoyo: true, repeat: 1, ease: "power1.out" }}, 4.54);
      eyesTo("gc", "shock", 4.05); look("gc", 0, 0, 4.05);
      tl.set(q("#gc-fl-gc"), {{ opacity: 0 }}, 4.3); tl.set(q("#gc-fl-ng"), {{ opacity: 1 }}, 4.3);
      tl.fromTo(q("#gc-sq"), {{ scaleX: 0.2 }}, {{ scaleX: 1, duration: 0.18, ease: "back.out(2)", transformOrigin: "50% 50%", immediateRender: false }}, 4.3);
      tl.set(q("#n-gc"), {{ opacity: 0 }}, 4.3); tl.set(q("#n-ng"), {{ opacity: 1 }}, 4.32);
      tl.fromTo(q("#n-ng"), {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.22, ease: "back.out(2.5)", immediateRender: false }}, 4.32);
      eyesTo("gc", "neutral", 4.5);
      // the years run: 1861 it becomes Colombia, 1903 is coming
      roll(1903, 4.75, 0.75);
      const T1861 = 4.75 + 0.75 * (1861 - 1831) / (1903 - 1831);  // the flag changes the moment the counter reads 1861
      tl.set(q("#gc-fl-ng"), {{ opacity: 0 }}, T1861); tl.set(q("#gc-fl-col"), {{ opacity: 1 }}, T1861);
      tl.fromTo(q("#gc-sq"), {{ scaleX: 0.2 }}, {{ scaleX: 1, duration: 0.18, ease: "back.out(2)", transformOrigin: "50% 50%", immediateRender: false }}, T1861);
      tl.set(q("#n-ng"), {{ opacity: 0 }}, T1861); tl.set(q("#n-col"), {{ opacity: 1 }}, T1861 + 0.02);
      tl.fromTo(q("#n-col"), {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.22, ease: "back.out(2.5)", immediateRender: false }}, T1861 + 0.02);
      eyesTo("gc", "smug", 5.1);
      stamp(5.5);
      // 1903: Panama pops out too
      move(5.55, {(cx + POS["pan"][0]) / 2:.0f}, {(cy + POS["pan"][1]) / 2 - 40:.0f}, 1.18, 0.4, "power2.out");
      tl.to(q("#gc-pop"), {{ x: 6, duration: 0.04, yoyo: true, repeat: 7, ease: "none" }}, 5.6);
      eyesTo("gc", "worried", 5.6);
      popOut("pan", 6.0, -140, -110); tether("pan", 6.0); lump(1, 6.1);
      tl.to(q("#gc-pop"), {{ scale: 0.64, transformOrigin: "50% 100%", duration: 0.25, ease: "back.out(2)" }}, 6.0);
      eyesTo("pan", "happy", 6.4); look("pan", 16, 6, 6.4);
      eyesTo("gc", "angry", 6.4); look("gc", -22, -10, 6.4);
      talk("gc", 6.45, 0.77);                                          // "Not you too!"
      // the end: three balls in the same colours look at each other
      move(7.45, 500, 1150, 1.05, 0.6, "power2.inOut");
      eyesTo("gc", "neutral", 7.5);
      look("gc", 22, -6, 7.7); look("ven", -18, 4, 7.75); look("ecu", 16, -12, 7.8); eyesTo("ven", "neutral", 7.7); eyesTo("ecu", "neutral", 7.7);
      look("gc", -20, 10, 8.15); look("ecu", 18, -14, 8.15); look("ven", -20, 8, 8.2);
      eyesTo("gc", "shock", 8.7); talk("gc", 8.7, 0.54);              // "...wait."
      eyesTo("ven", "shock", 8.85); eyesTo("ecu", "shock", 8.9); look("gc", 0, -4, 8.7);
      tl.set(q("#qmarks"), {{ opacity: 1 }}, 9.25);
      tl.fromTo(q("#qmarks"), {{ scale: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, duration: 0.25, ease: "back.out(3)", immediateRender: false }}, 9.25);
      eyesTo("pan", "smug", 9.3);
      window.__timelines["globe"] = tl;
    }})();
  </script>
</template>
'''

index = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}</style>
</head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <div id="globe" data-composition-id="globe" data-composition-src="compositions/globe.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:1"></div>
  <audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="4" data-volume="1"></audio>
</div>
<script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }}); window.__timelines["main"] = tl;</script>
</body></html>
'''

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for name, text in [("compositions/globe.html", globe), ("index.html", index)]:
    with open(os.path.join(ROOT, name), "w") as f:
        f.write(text)
print("built", DUR, "s; balls at", {k: (round(x), round(y)) for k, (x, y) in POS.items()})
