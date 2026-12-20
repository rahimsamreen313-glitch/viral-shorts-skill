"""Film engine for the puppet shorts: python3 film.py <project> <film.json>

Every shot becomes its own sub-composition (compositions/<id>.html); index.html hosts them in order with the captions and
the mix. Two kinds of shot:
  still: a Flow picture with a camera move (push|pull|left|right|up|down|punch), hand-held shake, optional labels.
  stage: an empty Flow background (+ an optional foreground layer such as a table), puppets built from Flow parts
         (head, body, bendable arms; faces drawn in code), props, and a list of acts.
Character library (film.json "chars"): id -> {parts:{head,body,armL,armR}, neck, shoulder:[sy, si], face:{white, eye_y,
brow_y, mouth_y, dx}, arm_color?}. Cast (per shot): id -> {x, collar_y, scale, blinks?, phase?, holds?:{L|R:{name:{src,w,h,dx,dy,rot}}}}.
Acts (times are seconds inside the shot):
  {t, char, face}                                     swap expression
  {t, dur, char, part: head|body, rot?, x?, y?}       tween a part
  {t, dur, char, arm: L|R, to:[x,y] | rel:[dx,dy] | rest, layer?: 0|1|2, hold?: name|null, repeat?, ease?}
  {t, dur, char, move:[dx, dy], hop?: px}             move the whole puppet (hop = steps while it moves)
  {t, dur, prop, x?, y?, rot?, scale?, opacity?}      tween a prop
  {t, char, do: wave|shrug|scratch|raise|slam|point|rest|rub|thumbs, arm?, dur?, n?, to?}   presets, expanded here
"""
import json, math, os, sys
from PIL import Image

proj, spec_path = sys.argv[1], sys.argv[2]
F = json.load(open(spec_path))
A = os.path.join(proj, "assets")
LIB = F.get("chars", {})
os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)


def size(rel):
    return Image.open(os.path.join(proj, rel)).size


def part_src(name):
    return f"assets/parts/{name}.png"


# ------------------------------------------------------------------ faces (drawn in code, in head-image pixels)
def face_svg(pid, f, w, h):
    x0, y0, fw, fh = f["white"]
    cx, u = x0 + fw / 2, fw
    ey, by, my, dx = y0 + f["eye_y"] * fh, y0 + f["brow_y"] * fh, y0 + f["mouth_y"] * fh, f["dx"] * u
    er, bl, bt, mw, st = f.get("eye_r", 0.045) * u, f.get("brow_l", 0.10) * u, f.get("brow_t", 0.055) * u, f.get("mouth_w", 0.24) * u, f.get("stroke", 0.04) * u
    ink = f.get("ink", "#111")

    def brows(li, lo, ri, ro):
        def one(sign, inner, outer):
            xi, xo = cx + sign * (dx - bl), cx + sign * (dx + bl * 0.9)
            return f'<line x1="{xi:.1f}" y1="{by + inner * u:.1f}" x2="{xo:.1f}" y2="{by + outer * u:.1f}" stroke="{ink}" stroke-width="{bt:.1f}" stroke-linecap="round"/>'
        return "" if f.get("no_brows") else one(-1, li, lo) + one(1, ri, ro)

    def eyes(kind="dot"):
        if kind == "dot" and f.get("eye_style"):
            kind = f["eye_style"]
        out = ""
        for sign in (-1, 1):
            x = cx + sign * dx
            if kind == "dot":
                out += f'<ellipse class="eye" cx="{x:.1f}" cy="{ey:.1f}" rx="{er:.1f}" ry="{er * f.get("eye_tall", 1):.1f}" fill="{ink}"/>'
                if f.get("shine"):
                    out += f'<ellipse class="eye" cx="{x - er * 0.3:.1f}" cy="{ey - er * 0.5:.1f}" rx="{er * 0.32:.1f}" ry="{er * 0.4:.1f}" fill="#fff"/>'
            elif kind == "half":
                out += (f'<ellipse class="eye" cx="{x:.1f}" cy="{ey + er * 0.35:.1f}" rx="{er:.1f}" ry="{er * 0.6:.1f}" fill="{ink}"/>'
                        f'<line x1="{x - er * 1.6:.1f}" y1="{ey - er * 0.2:.1f}" x2="{x + er * 1.6:.1f}" y2="{ey - er * 0.2:.1f}" stroke="{ink}" stroke-width="{st:.1f}" stroke-linecap="round"/>')
            elif kind == "wide":
                out += f'<ellipse class="eye" cx="{x:.1f}" cy="{ey:.1f}" rx="{er * 1.15:.1f}" ry="{er * 1.3 * f.get("eye_tall", 1):.1f}" fill="{ink}"/>'
            elif kind == "arc":  # closed happy eyes
                out += f'<path d="M{x - er * 1.4:.1f},{ey + er * 0.4:.1f} Q{x:.1f},{ey - er * 1.4:.1f} {x + er * 1.4:.1f},{ey + er * 0.4:.1f}" stroke="{ink}" stroke-width="{st:.1f}" stroke-linecap="round" fill="none"/>'
        return out

    def mouth(kind, cx=cx + f.get("mouth_dx", 0) * u):  # mouth_dx: a profile face (an animal) has its mouth off the eye line
        L, R = cx - mw / 2, cx + mw / 2
        S = f'stroke="{ink}" stroke-width="{st:.1f}" stroke-linecap="round" fill="none"'
        if kind == "line":
            return f'<path d="M{L:.1f},{my:.1f} L{R:.1f},{my:.1f}" {S}/>'
        if kind == "frown":
            return f'<path d="M{L:.1f},{my + 0.03 * u:.1f} Q{cx:.1f},{my - 0.06 * u:.1f} {R:.1f},{my + 0.03 * u:.1f}" {S}/>'
        if kind == "grin":
            l2, r2 = cx - mw * 0.7, cx + mw * 0.7
            return (f'<path d="M{l2:.1f},{my - 0.02 * u:.1f} Q{cx:.1f},{my + 0.2 * u:.1f} {r2:.1f},{my - 0.02 * u:.1f} Z" fill="{ink}" stroke="{ink}" stroke-width="{st * 0.6:.1f}" stroke-linejoin="round"/>'
                    f'<ellipse cx="{cx:.1f}" cy="{my + 0.06 * u:.1f}" rx="{mw * 0.28:.1f}" ry="{0.03 * u:.1f}" fill="#d9534f"/>')
        if kind == "smirk":
            return f'<path d="M{L:.1f},{my + 0.01 * u:.1f} Q{cx + 0.05 * u:.1f},{my + 0.05 * u:.1f} {R:.1f},{my - 0.05 * u:.1f}" {S}/>'
        if kind == "o":
            return f'<ellipse cx="{cx:.1f}" cy="{my:.1f}" rx="{0.04 * u:.1f}" ry="{0.05 * u:.1f}" fill="{ink}"/>'
        if kind == "smile":
            return f'<path d="M{L:.1f},{my - 0.01 * u:.1f} Q{cx:.1f},{my + 0.07 * u:.1f} {R:.1f},{my - 0.01 * u:.1f}" {S}/>'
        if kind == "shout":
            if f.get("tongue"):
                return (f'<ellipse cx="{cx:.1f}" cy="{my + 0.03 * u:.1f}" rx="{0.11 * u:.1f}" ry="{0.09 * u:.1f}" fill="#3a1a1a" stroke="{ink}" stroke-width="{st * 0.6:.1f}"/>'
                        f'<ellipse cx="{cx:.1f}" cy="{my + 0.085 * u:.1f}" rx="{0.07 * u:.1f}" ry="{0.035 * u:.1f}" fill="#e88a8a"/>')
            return f'<ellipse cx="{cx:.1f}" cy="{my + 0.02 * u:.1f}" rx="{0.09 * u:.1f}" ry="{0.07 * u:.1f}" fill="{ink}"/>'
        return ""

    X = {
        "neutral": brows(0, 0.01, 0, 0.01) + eyes() + mouth("line"),
        "smile": brows(-0.01, 0, -0.01, 0) + eyes() + mouth("smile"),
        "happy": brows(-0.03, -0.02, -0.03, -0.02) + eyes("arc") + mouth("grin"),
        "sad": brows(-0.06, 0.03, -0.06, 0.03) + eyes() + mouth("frown"),
        "grin": brows(-0.04, -0.02, -0.04, -0.02) + eyes("wide") + mouth("grin"),
        "smug": brows(-0.08, -0.06, 0.02, 0.0) + eyes("half") + mouth("smirk"),
        "bored": brows(0.01, 0.01, 0.01, 0.01) + eyes("half") + mouth("line"),
        "puzzled": brows(0.0, 0.01, -0.09, -0.07) + eyes("wide") + mouth("o"),
        "angry": brows(0.05, -0.03, 0.05, -0.03) + eyes() + mouth("frown"),
        "shout": brows(0.06, -0.03, 0.06, -0.03) + eyes("wide") + mouth("shout"),
        "shock": brows(-0.08, -0.08, -0.08, -0.08) + eyes("wide") + mouth("o"),
    }
    extra = f.get("overlay", "")  # e.g. sunglasses drawn over the eyes
    return (f'<svg class="face" viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;overflow:visible">'
            + "".join(f'<g id="{pid}-x-{k}" style="opacity:{1 if k == "neutral" else 0}">{v}</g>' for k, v in X.items()) + extra + "</svg>")


# ------------------------------------------------------------------ stage geometry (same numbers the page uses)
def rig_geom(cid, c, lib):
    s = c["scale"]
    bw, bh = size(part_src(lib["parts"]["body"]))
    hw, hh = size(part_src(lib["parts"]["head"]))
    bx, by = c["x"] - bw * s / 2, c["collar_y"]
    sy, si = lib["shoulder"]
    arms = {}
    for side, frac in (("L", si), ("R", 1 - si)):
        m = json.load(open(os.path.join(A, "parts", lib["parts"]["arm" + side] + "-arm.json")))
        arms[side] = {"sx": bx + bw * frac * s, "sy": by + bh * sy * s + m["width"] * s * 0.35, "L": m["length"] * s, "w": m["width"] * s,
                      "color": lib.get("arm_color", m["color"]), "hand": f"assets/parts/{lib['parts']['arm' + side]}-hand.png",
                      "hw": m["hand"][0] * s, "hh": m["hand"][1] * s, "wy": m["wrist"][1] * s,
                      "cx": bx + bw * s / 2, "side": -1 if side == "L" else 1}
    head = {"x": bx + (bw / 2 - hw / 2) * s, "y": by + (-hh + hh * lib["neck"]) * s, "w": hw * s, "h": hh * s}
    return {"s": s, "bw": bw, "bh": bh, "hw": hw, "hh": hh, "bx": bx, "by": by, "arms": arms, "head": head, "rest_layer": lib.get("arm_rest_layer", 0)}


def r6_geom(cid, c, lib):
    """A Roblox R6 avatar: rigid head, torso, two arms, two legs, each swinging from its joint."""
    import numpy as np
    s, P = c["scale"], lib["parts"]
    tw, th = size(part_src(P["torso"]))
    a = np.asarray(Image.open(os.path.join(proj, part_src(P["torso"]))))[..., 3] > 128
    row = np.where(a[int(th * lib.get("span_y", 0.07))])[0]
    x0, x1 = (lib["span"] if "span" in lib else (int(row.min()), int(row.max())))
    ov = (x1 - x0) * 0.03
    sz = {k: size(part_src(v)) for k, v in P.items()}
    for k in ("armL", "armR"):  # Flow's arms come out long (hands at the knees): arm_scale shortens them
        if k in sz and lib.get("arm_scale"):
            sz[k] = (round(sz[k][0] * lib["arm_scale"]), round(sz[k][1] * lib["arm_scale"]))
    lay = {"torso": (0, 0)}
    at = th * lib.get("arm_top", 0.01)
    if "pivot" in lib:  # a cut-out: each arm's top sits on the shoulder socket drawn on the body, and swings from it
        inset = lib["pivot"] * tw
        piv = {"L": (x0 + inset, at), "R": (x1 - inset, at)}
        for side in "LR":
            if "arm" + side not in sz:  # an armless puppet (an animal: just a body and a head)
                continue
            aw, ah = sz["arm" + side]
            lay["arm" + side] = (piv[side][0] - aw / 2, piv[side][1] - ah * 0.08)
    else:
        lay["armL"] = (x0 - sz["armL"][0] + ov, at)
        lay["armR"] = (x1 - ov, at)
        piv = {"L": (x0 + ov, th * 0.06), "R": (x1 - ov, th * 0.06)}
    if "legL" in P:
        hip = th * lib.get("hip", 0.94)
        lay["legL"] = (x0 + (x1 - x0) * lib.get("leg_x", 0.27) - sz["legL"][0] / 2, hip)
        lay["legR"] = (x0 + (x1 - x0) * (1 - lib.get("leg_x", 0.27)) - sz["legR"][0] / 2, hip)
    hw, hh = sz["head"]
    mid = tw / 2 if "pivot" in lib else (x0 + x1) / 2
    lay["head"] = (mid - hw / 2 + lib.get("head_dx", 0) * hw, -hh + hh * lib.get("neck", 0.06))
    bx, by = c["x"] - mid * s, c["collar_y"]
    head = {"x": bx + lay["head"][0] * s, "y": by + lay["head"][1] * s, "w": hw * s, "h": hh * s}
    return {"s": s, "bw": tw, "bh": th, "bx": bx, "by": by, "lay": lay, "sz": sz, "head": head, "arms": {}, "r6": True,
            "shoulder": {k: (bx + v[0] * s, by + v[1] * s) for k, v in piv.items()}}


def expand(acts, geo):
    """Presets -> primitive acts, using each puppet's real shoulder and head positions."""
    out = []
    for a in acts:
        d = a.get("do")
        if not d and a.get("arm") and geo.get(a.get("char"), {}).get("r6"):
            g, side = geo[a["char"]], a["arm"]
            if a.get("hold") is not None:
                out.append({"t": a["t"], "dur": 0.001, "char": a["char"], "part": f"arm{side}-{a['hold']}", "opacity": 1})
            if a.get("dur"):
                if a.get("to") or a.get("rel"):
                    sx, sy = g["shoulder"][side]
                    to = a.get("to") or [sx + a["rel"][0], sy + a["rel"][1]]
                    deg = round(math.degrees(math.atan2(-(to[0] - sx), to[1] - sy)), 1)
                else:
                    deg = 0
                v = {"t": a["t"], "dur": a["dur"], "char": a["char"], "part": "arm" + side, "rot": deg, "ease": a.get("ease", "power2.inOut")}
                if a.get("repeat"):
                    v["repeat"] = a["repeat"]
                out.append(v)
            continue
        if not d:
            out.append(a)
            continue
        g = geo[a["char"]]
        if g.get("r6"):
            t, c = a["t"], a["char"]
            def rot(part, deg, at, dur=0.25, ease="back.out(1.8)", **kw):
                out.append({"t": at, "dur": dur, "char": c, "part": part, "rot": deg, "ease": ease, **kw})
            def aim(side, to):  # the rotation that points a hanging arm from its shoulder at a spot on screen
                sx, sy = g["shoulder"][side]
                return round(math.degrees(math.atan2(-(to[0] - sx), to[1] - sy)), 1)
            sg = 1 if a.get("arm", "R") == "L" else -1
            side = a.get("arm", "R")
            if d == "scratch":  # the mitten at the side of the head, where it shows (straight up hides it behind the head)
                rot("arm" + side, sg * 138, t, 0.3)
                out.append({"t": t + 0.3, "dur": 0.12, "char": c, "part": "arm" + side, "rot": sg * 128, "repeat": a.get("n", 5), "ease": "sine.inOut"})
                continue
            if d == "rub":  # both mittens meet in front of the tummy, then rub
                rot("armL", -38, t, 0.3); rot("armR", 38, t, 0.3)
                out.append({"t": t + 0.3, "dur": 0.12, "char": c, "part": "armL", "rot": -30, "repeat": a.get("n", 5), "ease": "sine.inOut"})
                out.append({"t": t + 0.3, "dur": 0.12, "char": c, "part": "armR", "rot": 30, "repeat": a.get("n", 5), "ease": "sine.inOut"})
                continue
            if d == "shrug":
                rot("armL", 48, t, 0.3); rot("armR", -48, t, 0.3)
                out.append({"t": t, "dur": 0.3, "char": c, "part": "head", "rot": a.get("tilt", 8), "y": 8})
                continue
            if d == "thumbs":
                rot("arm" + side, sg * 70, t, 0.3)
                continue
            if d == "slam":
                rot("arm" + side, sg * 150, t, 0.28, "power2.out")
                out.append({"t": t + 0.32, "dur": 0.1, "char": c, "part": "arm" + side, "rot": aim(side, a["to"]), "ease": "power4.in"})
                continue
            if d == "point" and a.get("to"):
                rot("arm" + side, aim(side, a["to"]), t, a.get("dur", 0.25), "power3.out")
                continue
            if d == "walk":
                n, st = a.get("n", 4), a.get("step", 0.22)
                for p, sgn in (("legL", 1), ("legR", -1), ("armL", -1), ("armR", 1)):
                    amp = a.get("amp", 28) * (0.8 if p.startswith("arm") else 1)
                    out.append({"t": t, "dur": st / 2, "char": c, "part": p, "rot": sgn * amp, "ease": "sine.out"})
                    out.append({"t": t + st / 2, "dur": st, "char": c, "part": p, "rot": -sgn * amp, "ease": "sine.inOut", "repeat": n * 2 - 1})
                    out.append({"t": t + st / 2 + st * n * 2, "dur": 0.15, "char": c, "part": p, "rot": 0})
                if a.get("move"):
                    out.append({"t": t, "dur": st * (n * 2 + 0.5), "char": c, "move": a["move"], "hop": n * 2, "ease": "none"})
            elif d == "wave":
                side = a.get("arm", "R"); sg = 1 if side == "L" else -1
                rot("arm" + side, sg * 150, t)
                out.append({"t": t + 0.25, "dur": a.get("dur", 0.16), "char": c, "part": "arm" + side, "rot": sg * 125, "repeat": a.get("n", 4) * 2 - 1, "ease": "sine.inOut"})
            elif d == "raise":
                side = a.get("arm", "R"); sg = 1 if side == "L" else -1
                rot("arm" + side, sg * a.get("deg", 165), t)
            elif d == "point":
                side = a.get("arm", "R"); sg = 1 if side == "L" else -1
                rot("arm" + side, sg * a.get("deg", 90), t, 0.22, "power3.out")
            elif d == "hips":  # a hero stance: arms angled out from the body
                rot("armL", 20, t); rot("armR", -20, t)
            elif d == "cross":
                rot("armL", -62, t); rot("armR", 62, t)
            elif d == "rest":
                for p in (["arm" + a["arm"]] if a.get("arm") else ["armL", "armR", "legL", "legR"]):
                    rot(p, 0, t, a.get("dur", 0.3), "power2.inOut")
            elif d == "jump":
                n, h = a.get("n", 3), a.get("h", 120)
                out.append({"t": t, "dur": a.get("dur", 0.3), "char": c, "part": "bob", "y": -h, "repeat": n * 2 - 1, "ease": "power2.out"})
                rot("legL", 18, t, 0.15); rot("legR", -18, t, 0.15)
            elif d == "shake":  # head shaking no
                out.append({"t": t, "dur": a.get("dur", 0.12), "char": c, "part": "head", "rot": 9, "repeat": a.get("n", 5), "ease": "sine.inOut", "from": {"rot": -9}})
            continue
        t, c = a["t"], a["char"]
        sides = [a["arm"]] if a.get("arm") else ["R"]
        for side in sides:
            arm = g["arms"][side]
            sgn, L, sx, sy = arm["side"], arm["L"], arm["sx"], arm["sy"]
            if d == "wave":
                n, dur = a.get("n", 4), a.get("dur", 0.16)
                up = [sx + sgn * L * 0.42, sy - L * 0.72]
                out += [{"t": t, "char": c, "arm": side, "layer": 1}, {"t": t, "dur": 0.25, "char": c, "arm": side, "to": up, "ease": "back.out(1.6)"},
                        {"t": t + 0.25, "dur": dur, "char": c, "arm": side, "to": [up[0] + sgn * L * 0.16, up[1] + L * 0.05], "repeat": n * 2 - 1, "ease": "sine.inOut"}]
            elif d == "raise":
                out += [{"t": t, "char": c, "arm": side, "layer": 1}, {"t": t, "dur": a.get("dur", 0.3), "char": c, "arm": side,
                        "to": [sx + sgn * L * 0.25, sy - L * 0.85], "ease": "back.out(2)"}]
            elif d == "point":
                out += [{"t": t, "char": c, "arm": side, "layer": a.get("layer", 1)}, {"t": t, "dur": a.get("dur", 0.3), "char": c, "arm": side, "to": a["to"], "ease": "power3.out"}]
            elif d == "thumbs":
                out += [{"t": t, "char": c, "arm": side, "layer": 1}, {"t": t, "dur": a.get("dur", 0.3), "char": c, "arm": side,
                        "to": [sx + sgn * L * 0.30, sy + L * 0.45], "ease": "back.out(2)"}]
            elif d == "rest":
                out += [{"t": t, "dur": a.get("dur", 0.4), "char": c, "arm": side, "rest": True}, {"t": t + a.get("dur", 0.4), "char": c, "arm": side, "layer": g.get("rest_layer", 0)}]
            elif d == "scratch":
                hd = g["head"]
                top = [hd["x"] + hd["w"] * (0.5 + 0.40 * sgn), hd["y"] + hd["h"] * 0.32]
                out += [{"t": t, "char": c, "arm": side, "layer": a.get("layer", 0)}, {"t": t, "dur": 0.3, "char": c, "arm": side, "to": top},
                        {"t": t + 0.3, "dur": 0.12, "char": c, "arm": side, "to": [top[0] + sgn * 18, top[1] + 10], "repeat": a.get("n", 5), "ease": "sine.inOut"}]
            elif d == "slam":
                up = [sx + sgn * L * 0.2, sy - L * 0.8]
                out += [{"t": t, "char": c, "arm": side, "layer": a.get("layer", 2)}, {"t": t, "dur": 0.28, "char": c, "arm": side, "to": up, "ease": "power2.out"},
                        {"t": t + 0.32, "dur": 0.1, "char": c, "arm": side, "to": a["to"], "ease": "power4.in"}]
        if d == "shrug":
            for side in ("L", "R"):
                arm = g["arms"][side]
                out += [{"t": t, "char": c, "arm": side, "layer": 1},
                        {"t": t, "dur": 0.3, "char": c, "arm": side, "to": [arm["sx"] + arm["side"] * arm["L"] * a.get("spread", 0.45), arm["sy"] + arm["L"] * 0.08], "ease": "back.out(2)"}]
            out += [{"t": t, "dur": 0.3, "char": c, "part": "head", "rot": a.get("tilt", 8), "y": 8}]
        if d == "rub":
            hd = g["head"]
            mid = a.get("to", [g["arms"]["L"]["cx"], hd["y"] + hd["h"] * 1.35])
            n = a.get("n", 5)
            out += [{"t": t, "char": c, "arm": "L", "layer": 1}, {"t": t, "char": c, "arm": "R", "layer": 1},
                    {"t": t, "dur": 0.3, "char": c, "arm": "L", "to": [mid[0] - 28, mid[1]]}, {"t": t, "dur": 0.3, "char": c, "arm": "R", "to": [mid[0] + 28, mid[1]]},
                    {"t": t + 0.3, "dur": 0.12, "char": c, "arm": "L", "to": [mid[0] - 12, mid[1] - 12], "repeat": n},
                    {"t": t + 0.3, "dur": 0.12, "char": c, "arm": "R", "to": [mid[0] + 12, mid[1] + 12], "repeat": n}]
    return out


# ------------------------------------------------------------------ a stage shot
def stage(sh):
    sid, D = sh["id"], round(sh["t"][1] - sh["t"][0], 3)
    cast = sh.get("cast", {})
    geo = {cid: (r6_geom if LIB[c.get("lib", cid)].get("rig") == "r6" else rig_geom)(cid, c, LIB[c.get("lib", cid)]) for cid, c in cast.items()}
    rigs, arms, rig_js, poses = [], [], {}, []
    for cid, c in cast.items():
        lib, g = LIB[c.get("lib", cid)], geo[cid]
        pid = f"{sid}-{cid}"
        if g.get("r6"):
            s = g["s"]
            k = sum(map(ord, cid + sid)) % 7
            def piece(part, z, origin):
                x, y = g["lay"][part]
                w, h = g["sz"][part]
                held = ""
                for hn, hd in c.get("holds", {}).get(part[-1] if part.startswith("arm") else "", {}).items():
                    vis = 1 if c.get("hold", {}).get(part[-1]) == hn else 0
                    held += (f'<img class="held" id="{pid}-{part}-{hn}" src="{hd["src"]}" alt="" style="position:absolute;left:{w / 2 - hd["w"] / 2 + hd.get("dx", 0):.1f}px;'
                             f'top:{h * 0.86 + hd.get("dy", 0):.1f}px;width:{hd["w"]}px;transform:rotate({hd.get("rot", 0)}deg);opacity:{vis}">')
                face = face_svg(pid, lib["face"], w, h) if part == "head" else ""
                return (f'<div class="p" id="{pid}-{part}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w}px;height:{h}px;transform-origin:{origin};z-index:{z}">'
                        f'<img src="{part_src(lib["parts"][part])}" alt="" style="width:{w}px;height:{h}px">{face}{held}</div>')
            bean = "pivot" in lib
            inner = ((piece("legL", 1, "50% 4%") + piece("legR", 1, "50% 4%")) if "legL" in lib["parts"] else "") + piece("torso", 2, "50% 100%")
            inner += "".join(piece(a, 3, ("50% 8%" if bean else o)) for a, o in (("armL", "70% 8%"), ("armR", "30% 8%")) if a in lib["parts"])
            inner += piece("head", 4, lib.get("head_origin", "50% 95%"))
            for part, deg in c.get("pose", {}).items():
                poses.append([f"{pid}-{part}", deg])
            rigs.append(f'<div class="rig" id="{pid}" style="left:0;top:0;width:{g["bw"]}px;height:{g["bh"]}px;transform-origin:0 0;z-index:{c.get("z", 10)}">'
                        f'<div class="bob" id="{pid}-bob" style="position:absolute;inset:0">{inner}</div></div>')
            blinks = c.get("blinks") or [round(0.5 + k * 0.17 + i * (2.3 + (k % 3) * 0.4), 2) for i in range(int(D / 2.3) + 1) if 0.5 + k * 0.17 + i * (2.3 + (k % 3) * 0.4) < D - 0.2]
            rig_js[cid] = {"blinks": blinks, "phase": c.get("phase", k * 0.9), "x": g["bx"], "y": g["by"], "s": s, "r6": True}
            continue
        s, bw, bh, hw, hh = g["s"], g["bw"], g["bh"], g["hw"], g["hh"]
        head_left, head_top = bw / 2 - hw / 2, -hh + hh * lib["neck"]
        body = f'<div class="p" id="{pid}-body" style="left:0;top:0;width:{bw}px;height:{bh}px;transform-origin:50% 100%;z-index:2"><img src="{part_src(lib["parts"]["body"])}" alt="" style="width:{bw}px;height:{bh}px"></div>'
        head = (f'<div class="p" id="{pid}-head" style="left:{head_left:.1f}px;top:{head_top:.1f}px;width:{hw}px;height:{hh}px;transform-origin:50% 92%;z-index:4">'
                f'<img src="{part_src(lib["parts"]["head"])}" alt="" style="width:{hw}px;height:{hh}px">{face_svg(pid, lib["face"], hw, hh)}</div>')
        rigs.append(f'<div class="rig" id="{pid}" style="left:0;top:0;width:{bw}px;height:{bh}px;transform-origin:0 0;z-index:{c.get("z", 10)}">'
                    f'<div class="bob" id="{pid}-bob" style="position:absolute;inset:0">{body}{head}</div></div>')
        k = sum(map(ord, cid + sid)) % 7
        blinks = c.get("blinks") or [round(0.5 + k * 0.17 + i * (2.3 + (k % 3) * 0.4), 2) for i in range(int(D / 2.3) + 1) if 0.5 + k * 0.17 + i * (2.3 + (k % 3) * 0.4) < D - 0.2]
        rig_js[cid] = {"blinks": blinks, "phase": c.get("phase", k * 0.9), "x": g["bx"], "y": g["by"], "s": s}
        for side, arm in g["arms"].items():
            holds = c.get("holds", {}).get(side, {})
            arms.append({**arm, "id": f"{cid}{side}", "char": cid, "phase": c.get("phase", 0),
                         "holds": [{"name": k, **v} for k, v in holds.items()], "start_hold": c.get("hold", {}).get(side),
                         "start": c.get("arm_start", {}).get(side), "start_layer": c.get("arm_layer", {}).get(side, lib.get("arm_rest_layer", 0))})
    props = ""
    for pid_, p in sh.get("props", {}).items():
        if p.get("rot"):
            poses.append([f"{sid}-{pid_}", p["rot"]])
        inner = p["svg"] if "svg" in p else f'<img src="{p["src"]}" alt="" style="width:{p["w"]}px;display:block">'
        props += (f'<div class="prop" id="{sid}-{pid_}" style="left:{p["x"]}px;top:{p["y"]}px;z-index:{p.get("z", 15)};opacity:{p.get("opacity", 1)};'
                  f'transform-origin:{p.get("origin", "50% 50%")}">{inner}</div>')
    ov = "".join(f'<div class="ov" id="{sid}-o{j}" style="left:{o["x"]}px;top:{o["y"]}px;font-size:{o.get("size", 100)}px;color:{o.get("color", "#fff")};'
                 f'transform:translate(-50%,-50%) rotate({o.get("rot", 0)}deg);opacity:0"><span>{o["text"]}</span></div>' for j, o in enumerate(sh.get("overlays", [])))
    cam = sh.get("cam", {"from": 1.0, "to": 1.04, "origin": [540, 960]})
    front = f'<img class="bgl" src="{sh["front"]}" alt="" style="z-index:20">' if sh.get("front") else ""
    acts = expand(sh.get("acts", []), geo)
    ovt = [{"t": o.get("t", 0.2), "end": o.get("end", D), "pop": o.get("pop", True)} for o in sh.get("overlays", [])]
    return f'''<template>
  <style>
    #{sid}-root {{ position:absolute; inset:0; overflow:hidden; background:#000; }}
    #{sid}-cam {{ position:absolute; inset:0; }}
    #{sid}-root .bgl {{ position:absolute; left:0; top:-7.5px; width:1080px; height:1935px; object-fit:cover; }}
    #{sid}-root .rig {{ position:absolute; }} #{sid}-root .p {{ position:absolute; }} #{sid}-root .p img {{ position:absolute; left:0; top:0; }}
    #{sid}-root .prop {{ position:absolute; }}
    #{sid}-root .arms {{ position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:visible; }}
    #{sid}-root .ov {{ position:absolute; font-family:"Archivo Black", sans-serif; -webkit-text-stroke:10px #1a1a1a; paint-order:stroke fill; white-space:nowrap; z-index:40; }}
    #{sid}-root .ov span {{ display:inline-block; }}
  </style>
  <div id="{sid}-root" data-composition-id="{sid}" data-width="1080" data-height="1920">
    <div id="{sid}-cam" data-layout-allow-overflow data-layout-allow-overlap>
      <img class="bgl" src="{sh["bg"]}" alt="">
      <svg id="{sid}-arms-0" class="arms" viewBox="0 0 1080 1920" style="z-index:9"></svg>
      {"".join(rigs)}
      <svg id="{sid}-arms-1" class="arms" viewBox="0 0 1080 1920" style="z-index:11"></svg>
      {props}
      {front}
      <svg id="{sid}-arms-2" class="arms" viewBox="0 0 1080 1920" style="z-index:21"></svg>
    </div>
    {ov}
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const q = (s) => document.querySelector('[data-composition-id="{sid}"] ' + s);
      const qa = (s) => [...document.querySelectorAll('[data-composition-id="{sid}"] ' + s)];
      const tl = gsap.timeline({{ paused: true }});
      const D = {D}, SID = "{sid}", RIGS = {json.dumps(rig_js)}, ARMS = {json.dumps(arms)}, ACTS = {json.dumps(acts)}, OV = {json.dumps(ovt)};
      const NS = "http://www.w3.org/2000/svg";
      gsap.set(q("#" + SID + "-cam"), {{ transformOrigin: "{cam.get("origin", [540, 960])[0]}px {cam.get("origin", [540, 960])[1]}px" }});
      const KEYS = {json.dumps(cam.get("keys", []))};
      if (!KEYS.length) tl.fromTo(q("#" + SID + "-cam"), {{ scale: {cam["from"]}, x: {cam.get("x", [0, 0])[0]}, y: {cam.get("y", [0, 0])[0]} }},
        {{ scale: {cam["to"]}, x: {cam.get("x", [0, 0])[1]}, y: {cam.get("y", [0, 0])[1]}, duration: D, ease: "{cam.get("ease", "sine.inOut")}" }}, 0);
      else {{  // keyframed camera: start pose, then each key in turn (a punch-in on a word, a drift between)
        gsap.set(q("#" + SID + "-cam"), {{ scale: {cam["from"]}, x: {cam.get("x", [0, 0])[0]}, y: {cam.get("y", [0, 0])[0]} }});
        KEYS.forEach((k) => {{ const v = {{ duration: k.dur, ease: k.ease || "power2.inOut" }}; ["scale", "x", "y"].forEach((p) => {{ if (k[p] !== undefined) v[p] = k[p]; }}); tl.to(q("#" + SID + "-cam"), v, k.t); }});
      }}
      {json.dumps(poses)}.forEach(([id, deg]) => gsap.set(q("#" + id), {{ rotation: deg }}));
      const R = {{}};  // each puppet's offset (moves, hops)
      Object.entries(RIGS).forEach(([id, r]) => {{
        R[id] = {{ x: 0, y: 0, hop: 0 }};
        r.blinks.forEach((t) => {{
          tl.to(qa(`#${{SID}}-${{id}}-head .eye`), {{ scaleY: 0.08, transformOrigin: "50% 50%", duration: 0.06, ease: "power1.in" }}, t);
          tl.to(qa(`#${{SID}}-${{id}}-head .eye`), {{ scaleY: 1, duration: 0.08, ease: "power1.out" }}, t + 0.1);
        }});
      }});
      const P = {{}};
      ARMS.forEach((a) => {{
        P[a.id] = {{ x: a.start ? a.sx + a.start[0] : a.sx + a.side * a.L * 0.06, y: a.start ? a.sy + a.start[1] : a.sy + a.L * 0.96,
                     layer: a.start_layer, hold: a.holds.findIndex((h) => h.name === a.start_hold) }};
        a.el = {{}};
        [0, 1, 2].forEach((layer) => {{
          const g = document.createElementNS(NS, "g");
          const o = document.createElementNS(NS, "path"), f = document.createElementNS(NS, "path"), h = document.createElementNS(NS, "image");
          o.setAttribute("fill", "none"); o.setAttribute("stroke", "#111"); o.setAttribute("stroke-width", a.w + 10); o.setAttribute("stroke-linecap", "round");
          f.setAttribute("fill", "none"); f.setAttribute("stroke", a.color); f.setAttribute("stroke-width", a.w); f.setAttribute("stroke-linecap", "round");
          h.setAttribute("href", a.hand); h.setAttribute("width", a.hw); h.setAttribute("height", a.hh);
          const hold = a.holds.map((x) => {{ const im = document.createElementNS(NS, "image"); im.setAttribute("href", x.src); im.setAttribute("width", x.w); im.setAttribute("height", x.h); return im; }});
          const back = hold.filter((_, i) => a.holds[i].behind), fore = hold.filter((_, i) => !a.holds[i].behind);
          g.append(...back, o, f, h, ...fore); q("#" + SID + "-arms-" + layer).append(g);
          a.el[layer] = {{ g, o, f, h, hold }};
        }});
      }});
      const draw = () => {{
        const t = tl.time();
        Object.entries(RIGS).forEach(([id, r]) => {{
          const b = Math.sin((t + r.phase) * 2.6), o = R[id];
          q(`#${{SID}}-${{id}}`).style.transform = `translate(${{(r.x + o.x).toFixed(1)}}px, ${{(r.y + o.y - Math.abs(Math.sin(o.hop * Math.PI)) * 18).toFixed(1)}}px) scale(${{r.s}})`;
          if (!r.r6) q(`#${{SID}}-${{id}}-bob`).style.transform = `translateY(${{(b * 3).toFixed(2)}}px) scaleY(${{(1 + b * 0.006).toFixed(4)}})`;
          else q(`#${{SID}}-${{id}}-torso`).style.scale = `1 ${{(1 + b * 0.008).toFixed(4)}}`;
        }});
        ARMS.forEach((a) => {{
          const p = P[a.id], o = R[a.char], bob = Math.sin((t + a.phase) * 2.6) * 3 - Math.abs(Math.sin(o.hop * Math.PI)) * 18;
          const sx = a.sx + o.x, sy = a.sy + o.y + bob, L1 = a.L * 0.5, L2 = a.L * 0.5;
          const px = p.x + o.x, py = p.y + o.y;
          let dx = px - sx, dy = py - sy, d = Math.hypot(dx, dy);
          d = Math.min(Math.max(d, 20), L1 + L2 - 0.5);
          const ang = Math.atan2(dy, dx), bend = Math.acos(Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)));
          const e1 = [sx + L1 * Math.cos(ang + bend), sy + L1 * Math.sin(ang + bend)], e2 = [sx + L1 * Math.cos(ang - bend), sy + L1 * Math.sin(ang - bend)];
          const out = (e) => (e[0] - a.cx - o.x) * a.side;
          const [ex, ey] = out(e1) >= out(e2) ? e1 : e2;
          const wx = sx + d * Math.cos(ang), wy = sy + d * Math.sin(ang);
          const cx = 2 * ex - (sx + wx) / 2, cy = 2 * ey - (sy + wy) / 2;
          const path = `M${{sx.toFixed(1)}},${{sy.toFixed(1)}} Q${{cx.toFixed(1)}},${{cy.toFixed(1)}} ${{wx.toFixed(1)}},${{wy.toFixed(1)}}`;
          const rot = Math.atan2(wy - cy, wx - cx) * 180 / Math.PI - 90;
          const tr = `rotate(${{rot.toFixed(2)}} ${{wx.toFixed(1)}} ${{wy.toFixed(1)}})`;
          [0, 1, 2].forEach((layer) => {{
            const e = a.el[layer], on = layer === Math.round(p.layer);
            e.g.style.display = on ? "" : "none";
            if (!on) return;
            e.o.setAttribute("d", path); e.f.setAttribute("d", path);
            e.h.setAttribute("x", wx - a.hw / 2); e.h.setAttribute("y", wy - a.wy); e.h.setAttribute("transform", tr);
            e.hold.forEach((im, i) => {{
              const hd = a.holds[i], show = Math.round(p.hold) === i;
              im.style.display = show ? "" : "none";
              if (!show) return;
              if (hd.upright) {{  // held like a tray: always level, sitting on the hand
                im.setAttribute("x", wx - hd.w / 2 + (hd.dx || 0)); im.setAttribute("y", wy - hd.h + (hd.dy || 0)); im.removeAttribute("transform");
              }} else {{
                im.setAttribute("x", wx - hd.w / 2 + (hd.dx || 0)); im.setAttribute("y", wy + (hd.dy || 0));
                im.setAttribute("transform", `rotate(${{(rot + (hd.rot || 0)).toFixed(2)}} ${{wx.toFixed(1)}} ${{wy.toFixed(1)}})`);
              }}
            }});
          }});
        }});
      }};
      const shown = {{}};
      ACTS.forEach((a) => {{
        if (a.face) {{
          const prev = shown[a.char] || "neutral";
          tl.set(q(`#${{SID}}-${{a.char}}-x-${{prev}}`), {{ opacity: 0 }}, a.t);
          tl.set(q(`#${{SID}}-${{a.char}}-x-${{a.face}}`), {{ opacity: 1 }}, a.t);
          tl.fromTo(q(`#${{SID}}-${{a.char}}-head`), {{ scaleY: 0.96 }}, {{ scaleY: 1, duration: 0.18, ease: "back.out(3)", immediateRender: false }}, a.t);
          shown[a.char] = a.face;
          return;
        }}
        if (a.arm) {{
          const arm = ARMS.find((x) => x.id === a.char + a.arm), p = P[arm.id];
          if (a.layer !== undefined) tl.set(p, {{ layer: a.layer }}, a.t);
          if (a.hold !== undefined) tl.set(p, {{ hold: arm.holds.findIndex((h) => h.name === a.hold) }}, a.t);
          if (!a.dur) return;
          const to = a.to ? {{ x: a.to[0], y: a.to[1] }} : a.rel ? {{ x: arm.sx + a.rel[0], y: arm.sy + a.rel[1] }} : {{ x: arm.sx + arm.side * arm.L * 0.06, y: arm.sy + arm.L * 0.96 }};
          const v = {{ ...to, duration: a.dur, ease: a.ease || "power2.inOut" }};
          if (a.repeat) {{ v.repeat = a.repeat; v.yoyo = a.yoyo !== false; }}
          tl.to(p, v, a.t);
          return;
        }}
        if (a.move) {{
          tl.to(R[a.char], {{ x: "+=" + a.move[0], y: "+=" + a.move[1], duration: a.dur, ease: a.ease || "none" }}, a.t);
          if (a.hop) tl.fromTo(R[a.char], {{ hop: 0 }}, {{ hop: a.hop, duration: a.dur, ease: "none", immediateRender: false }}, a.t);
          return;
        }}
        const target = a.prop ? q(`#${{SID}}-${{a.prop}}` + (a.sel ? " " + a.sel : "")) : q(`#${{SID}}-${{a.char}}-${{a.part}}`);
        const v = {{ duration: a.dur || 0.001, ease: a.ease || "power2.inOut" }};
        if (a.attr) v.attr = a.attr;
        ["rot", "x", "y", "opacity", "scale"].forEach((k) => {{ if (a[k] !== undefined) v[k === "rot" ? "rotation" : k] = a[k]; }});
        if (a.repeat) {{ v.repeat = a.repeat; v.yoyo = a.yoyo !== false; }}
        if (a.from) {{ const fv = {{}}; Object.entries(a.from).forEach(([k, x]) => (fv[k === "rot" ? "rotation" : k] = x)); tl.fromTo(target, fv, {{ ...v, immediateRender: false }}, a.t); }}
        else tl.to(target, v, a.t);
      }});
      OV.forEach((o, j) => {{
        const el = q(`#${{SID}}-o${{j}}`);
        tl.set(el, {{ opacity: 1 }}, o.t);
        if (o.pop) tl.fromTo(el.querySelector("span"), {{ scale: 0 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, o.t);
        if (o.end < D) tl.set(el, {{ opacity: 0 }}, o.end);
      }});
      tl.eventCallback("onUpdate", draw);
      draw();
      window.__timelines[SID] = tl;
    }})();
  </script>
</template>
'''


# ------------------------------------------------------------------ a still shot (a Flow picture with a camera move)
def ov_html(sid, j, o):
    style = (f'left:{o["x"]}px;top:{o["y"]}px;font-size:{o.get("size", 100)}px;color:{o.get("color", "#fff")};transform:translate(-50%,-50%) rotate({o.get("rot", 0)}deg);opacity:0;'
             + (f'font-family:{o["font"]},sans-serif;font-weight:{o.get("weight", 400)};-webkit-text-stroke:{o.get("strokew", 0)}px #000;text-shadow:{o.get("shadow", "none")};' if o.get("font") else ""))
    return f'<div class="ov" id="{sid}-o{j}" style="{style}"><span>{o["text"]}</span></div>'


def still(sh):
    sid, D = sh["id"], round(sh["t"][1] - sh["t"][0], 3)
    fx, fy = sh.get("focus", [0.5, 0.5])
    mv, Am, shake = sh.get("move", "push"), sh.get("amount", 0.1), sh.get("shake", 0.2)
    # a sign's text rides the picture (track); a label stays put on screen
    ov = "".join(ov_html(sid, j, o) for j, o in enumerate(sh.get("overlays", [])) if not o.get("track"))
    ov_in = "".join(ov_html(sid, j, o) for j, o in enumerate(sh.get("overlays", [])) if o.get("track"))
    ovt = [{"t": o.get("t", 0.2), "end": o.get("end", D)} for o in sh.get("overlays", [])]
    return f'''<template>
  <style>
    #{sid}-root {{ position:absolute; inset:0; overflow:hidden; background:#000; }}
    #{sid}-cam {{ position:absolute; inset:0; transform-origin:{fx * 100:.1f}% {fy * 100:.1f}%; }}
    #{sid}-hand {{ position:absolute; inset:0; }}
    #{sid}-hand img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
    #{sid}-root .ov {{ position:absolute; font-family:"Archivo Black", sans-serif; -webkit-text-stroke:10px #1a1a1a; paint-order:stroke fill; white-space:nowrap; z-index:40; }}
    #{sid}-root .ov span {{ display:inline-block; }}
  </style>
  <div id="{sid}-root" data-composition-id="{sid}" data-width="1080" data-height="1920">
    <div id="{sid}-cam" data-layout-allow-overflow><div id="{sid}-hand"><img src="{sh["img"]}" alt="">{ov_in}{"".join(f'<div class="fl" id="{sid}-f{j}" style="position:absolute;left:{f["x"] - f["r"]}px;top:{f["y"] - f["r"]}px;width:{2 * f["r"]}px;height:{2 * f["r"]}px;border-radius:50%;background:radial-gradient(circle, {f["color"]} 0%, {f["color"]}99 30%, transparent 70%);mix-blend-mode:screen;opacity:0"></div>' for j, f in enumerate(sh.get("flash", [])))}</div></div>
    {ov}
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const q = (s) => document.querySelector('[data-composition-id="{sid}"] ' + s);
      const tl = gsap.timeline({{ paused: true }});
      const D = {D}, A = {Am}, mv = "{mv}", K = {sum(map(ord, sid)) % 17};
      const cam = q("#{sid}-cam"), hand = q("#{sid}-hand");
      const from = {{ scale: 1.04, x: 0, y: 0 }}, to = {{ scale: 1.04, x: 0, y: 0 }};
      if (mv === "push") {{ from.scale = 1.02; to.scale = 1.02 + A; }}
      if (mv === "pull") {{ from.scale = 1.02 + A; to.scale = 1.02; }}
      if (mv === "left") {{ from.scale = to.scale = 1.06 + A; from.x = 540 * A; to.x = -540 * A; }}
      if (mv === "right") {{ from.scale = to.scale = 1.06 + A; from.x = -540 * A; to.x = 540 * A; }}
      if (mv === "up") {{ from.scale = to.scale = 1.06 + A; from.y = 576 * A; to.y = -576 * A; }}
      if (mv === "down") {{ from.scale = to.scale = 1.06 + A; from.y = -576 * A; to.y = 576 * A; }}
      if (mv === "punch") {{
        tl.fromTo(cam, {{ scale: 1.0 }}, {{ scale: 1.0 + A * 0.7, duration: Math.min(0.22, D * 0.3), ease: "power3.out" }}, 0);
        tl.to(cam, {{ scale: 1.0 + A, duration: D - Math.min(0.22, D * 0.3), ease: "sine.out" }}, Math.min(0.22, D * 0.3));
      }} else tl.fromTo(cam, from, {{ ...to, duration: D, ease: "{sh.get("ease", "sine.inOut")}" }}, 0);
      const handf = (t, k) => Math.sin(t * 1.7 + k) * 0.55 + Math.sin(t * 2.9 + k * 1.9) * 0.3 + Math.sin(t * 5.3 + k * 0.7) * 0.15;
      const p = {{ t: 0 }};
      tl.fromTo(p, {{ t: 0 }}, {{ t: D, duration: D, ease: "none", immediateRender: false, onUpdate: () => {{
        hand.style.transform = `translate(${{handf(p.t * 3, K) * 9 * {shake}}}px, ${{handf(p.t * 3, K + 5) * 9 * {shake}}}px) rotate(${{handf(p.t * 2, K + 9) * 0.35 * {shake}}}deg)`;
      }} }}, 0);
      {json.dumps(sh.get("flash", []))}.forEach((f, j) => {{  // police lights: each colour pulses in turn
        const el = q(`#{sid}-f${{j}}`), n = Math.floor((D - f.t0) / f.period);
        tl.fromTo(el, {{ opacity: 0 }}, {{ opacity: 1, duration: f.period / 2, ease: "power2.out", repeat: n * 2 - 1, yoyo: true, immediateRender: false }}, f.t0 + (f.offset || 0));
      }});
      {json.dumps(ovt)}.forEach((o, j) => {{
        const el = q(`#{sid}-o${{j}}`);
        tl.set(el, {{ opacity: 1 }}, o.t);
        tl.fromTo(el.querySelector("span"), {{ scale: 0 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, o.t);
        if (o.end < D) tl.set(el, {{ opacity: 0 }}, o.end);
      }});
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
'''


hosts = []
for k, sh in enumerate(F["shots"]):
    html = stage(sh) if sh["kind"] == "stage" else still(sh)
    open(os.path.join(proj, "compositions", sh["id"] + ".html"), "w").write(html)
    a, b = sh["t"]
    hosts.append(f'<div id="h-{sh["id"]}" data-composition-id="{sh["id"]}" data-composition-src="compositions/{sh["id"]}.html" data-start="{a}" '
                 f'data-duration="{round(b - a, 3)}" data-track-index="{1 + k % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
                 f'style="position:absolute;inset:0;z-index:1"></div>')
caps = "".join(f'<div id="cap{k}" data-composition-id="{os.path.splitext(os.path.basename(c))[0]}" data-composition-src="{c}" data-start="{a}" data-duration="{d}" '
               f'data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:5"></div>'
               for k, (c, a, d) in enumerate(F.get("captions", [])))
index = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}</style>
</head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{F["duration"]}" data-width="1080" data-height="1920">
  {"".join(hosts)}
  {caps}
  <audio id="mix" class="clip" src="{F["audio"]}" data-start="0" data-duration="{F["duration"]}" data-track-index="9" data-volume="1"></audio>
</div>
<script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
</body></html>
'''
open(os.path.join(proj, "index.html"), "w").write(index)
print("built", len(F["shots"]), "shots:", sum(s["kind"] == "stage" for s in F["shots"]), "stage,", sum(s["kind"] == "still" for s in F["shots"]), "still")
