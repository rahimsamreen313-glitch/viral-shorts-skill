"""Llívia, as a puppet film: python3 make_spec.py -> film.json, then python3 ../tools/film.py . film.json
Shot times come from the storyboard (hh-stills/storyboard.json), which came from the narration's word times."""
import json

SB = json.load(open("../hh-stills/storyboard.json"))["shots"]
OLD = json.load(open("../hh-still/spec.json"))["shots"]  # the camera moves already tuned for the still shots
T = [s["t"] for s in SB]

FACE = {"eye_y": 0.55, "brow_y": 0.43, "mouth_y": 0.76, "dx": 0.15, "eye_r": 0.042}
BEAN = {"rig": "r6", "pivot": 0.06, "arm_top": 0.10, "span_y": 0.12}  # cut-out arms on the drawn shoulder sockets
LIB = {  # v7: bean-shaped people; Flow's own arm pieces swing from the shoulder (no code-drawn arms)
    "es": {**BEAN, "parts": {"head": "es-2", "torso": "es-1", "armL": "es-4", "armR": "es-3"}, "neck": 0.13,
           "face": {**FACE, "white": [143, 72, 330, 330], "mouth_y": 0.79}},
    "fr": {**BEAN, "parts": {"head": "fr-2", "torso": "fr-1", "armL": "fr-4", "armR": "fr-3"}, "neck": 0.18,
           "face": {**FACE, "white": [91, 133, 262, 262]}},
    "vi": {**BEAN, "parts": {"head": "vi-2", "torso": "vi-1", "armL": "vi-3", "armR": "vi-4"}, "neck": 0.114,
           "face": {**FACE, "white": [79, 102, 326, 326]}},
    "gd": {**BEAN, "parts": {"head": "gd-2", "torso": "gd-1", "armL": "gd-4", "armR": "gd-3"}, "neck": 0.11,
           "face": {**FACE, "white": [16, 105, 340, 340]}},
    "my": {**BEAN, "parts": {"head": "my-2", "torso": "my-1", "armL": "my-4", "armR": "my-3"}, "neck": 0.12,
           "face": {**FACE, "white": [131, 103, 324, 324]}},
}
HALL = {"bg": "assets/bg/hall.jpeg", "front": "assets/bg/hall-front.png"}
ES = {"x": 335, "collar_y": 1060, "scale": 1.3}
FR = {"x": 765, "collar_y": 1040, "scale": 1.3}
SCROLL = ('<svg width="180" height="54" viewBox="0 0 180 54"><rect x="14" y="10" width="152" height="34" rx="6" fill="#f1e4c3" stroke="#111" stroke-width="5"/>'
          '<ellipse cx="16" cy="27" rx="12" ry="20" fill="#e6d3a6" stroke="#111" stroke-width="5"/><ellipse cx="164" cy="27" rx="12" ry="20" fill="#e6d3a6" stroke="#111" stroke-width="5"/>'
          '<line x1="40" y1="22" x2="140" y2="22" stroke="#8a7650" stroke-width="3"/><line x1="40" y1="32" x2="120" y2="32" stroke="#8a7650" stroke-width="3"/></svg>')
PAPER = ('<svg width="230" height="70" viewBox="0 0 230 70"><path d="M8 62 L38 8 L222 8 L192 62 Z" fill="#fbf6e9" stroke="#111" stroke-width="5" stroke-linejoin="round"/>'
         '<line x1="60" y1="22" x2="190" y2="22" stroke="#bbb" stroke-width="3"/><line x1="52" y1="34" x2="170" y2="34" stroke="#bbb" stroke-width="3"/></svg>')
MARK = ('<svg width="170" height="70" viewBox="0 0 170 70"><g transform="rotate(-8 85 35)"><rect x="8" y="10" width="154" height="50" rx="6" fill="none" stroke="#d62828" stroke-width="7"/>'
        '<text x="85" y="49" text-anchor="middle" font-family="Archivo Black" font-size="36" fill="#d62828">TOWN</text></g></svg>')
TAPE = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920"><path d="M440 1330 Q455 1690 500 1770 L542 905" stroke="#111" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" fill="none" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>'
        '<path d="M440 1330 Q455 1690 500 1770 L542 905" stroke="#f2c230" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg>')
FLAG = {"src": "assets/props/flag-es.png", "w": 190, "dx": -40, "dy": -150, "rot": 180}
TOWN = {"src": "assets/props/model-town.png", "w": 240, "dx": 0, "dy": -40, "rot": 70}
STAMP = {"src": "assets/props/stamp.png", "w": 140, "dx": 0, "dy": -30, "rot": 0}


def still(i, **kw):
    o = OLD[i]
    sh = {"id": f"s{i + 1:02d}", "t": T[i], "kind": "still", "img": f"assets/bg/still-{i + 1:02d}.jpeg", "move": o["move"], "amount": o["amount"],
          "shake": o["shake"], "focus": o.get("focus", [0.5, 0.5])}
    ov = []
    for x in o.get("overlays", []):
        ov.append({"text": x["text"], "x": x["x"], "y": x["y"], "size": x["size"], "color": x["color"], "t": round(x["t"][0] - T[i][0], 2)})
    if ov:
        sh["overlays"] = ov
    sh.update(kw)
    return sh


def stage(i, **kw):
    return {"id": f"s{i + 1:02d}", "t": T[i], "kind": "stage", **kw}


shots = [
    # 1 "This Spanish town..." the villager waves his little flag in front of the valley
    stage(0, bg="assets/bg/valley.jpeg", cam={"from": 1.0, "to": 1.06, "origin": [540, 1100]},
          cast={"vi": {"x": 540, "collar_y": 1090, "scale": 1.3, "holds": {"R": {"flag": FLAG}}, "hold": {"R": "flag"},
                       "pose": {"armR": -150}}},
          acts=[{"t": 0, "char": "vi", "face": "happy"},
                {"t": 0.0, "char": "vi", "do": "wave", "arm": "R", "n": 3, "dur": 0.14},
                {"t": 0, "dur": 1.2, "char": "vi", "move": [0, 0], "hop": 2}]),
    still(1),
    # 3 "in 1659" the two of them at the treaty table
    stage(2, **HALL, cam={"from": 1.06, "to": 1.16, "origin": [540, 1150]},
          props={"scroll": {"svg": SCROLL, "x": 365, "y": 1335, "z": 25}},
          cast={"es": ES, "fr": FR},
          acts=[{"t": 0.3, "dur": 0.5, "char": "fr", "part": "head", "rot": -4}, {"t": 0.6, "dur": 0.5, "char": "es", "part": "head", "rot": 3},
                {"t": 0.5, "char": "es", "face": "smile"}]),
    # 4 "Spain gave France 33 villages" the map slides across; France rubs his hands
    stage(3, **HALL, cam={"from": 1.18, "to": 1.24, "origin": [540, 1150]},
          props={"scroll": {"svg": SCROLL, "x": 365, "y": 1335, "z": 25}},
          cast={"es": ES, "fr": FR},
          acts=[{"t": 0, "char": "es", "face": "sad"}, {"t": 0, "dur": 0.35, "char": "es", "part": "head", "rot": 5, "y": 6},
                {"t": 0, "char": "es", "arm": "R", "layer": 2}, {"t": 0, "dur": 0.3, "char": "es", "arm": "R", "to": [430, 1350]},
                {"t": 0.35, "dur": 0.65, "char": "es", "arm": "R", "to": [640, 1350]}, {"t": 0.35, "dur": 0.65, "prop": "scroll", "x": 200},
                {"t": 0.45, "char": "fr", "face": "grin"}, {"t": 0.45, "char": "fr", "do": "rub", "to": [762, 1325], "n": 4}]),
    still(4),
    # 6 "but Spain said..." a smug finger, close
    stage(5, **HALL, cam={"from": 1.0, "to": 1.05, "origin": [540, 900]},
          cast={"es": {"x": 540, "collar_y": 1130, "scale": 1.9}},
          acts=[{"t": 0, "char": "es", "face": "smug"}, {"t": 0.05, "char": "es", "do": "raise", "arm": "L"},
                {"t": 0.05, "dur": 0.3, "char": "es", "part": "head", "rot": -6}]),
    # 7 "Llívia wasn't a village" he holds up the little town; France squints
    stage(6, **HALL, cam={"from": 1.15, "to": 1.2, "origin": [540, 1150]},
          cast={"es": {**ES, "holds": {"R": {"town": TOWN}}, "hold": {"R": "town"}}, "fr": FR},
          acts=[{"t": 0, "char": "es", "face": "smug"}, {"t": 0.0, "char": "es", "do": "point", "arm": "R", "to": [585, 1000], "layer": 1},
                {"t": 0.3, "char": "fr", "face": "puzzled"}, {"t": 0.3, "dur": 0.3, "char": "fr", "part": "head", "rot": 7}]),
    # 8 "it was a TOWN" the stamp comes down
    stage(7, **HALL, cam={"from": 1.2, "to": 1.24, "origin": [540, 1150]},
          props={"paper": {"svg": PAPER, "x": 430, "y": 1338, "z": 22}, "mark": {"svg": MARK, "x": 455, "y": 1333, "z": 23, "opacity": 0}},
          cast={"es": {**ES, "holds": {"R": {"stamp": STAMP}}, "hold": {"R": "stamp"}}, "fr": FR},
          acts=[{"t": 0, "char": "es", "face": "angry"}, {"t": 0.0, "char": "es", "do": "slam", "arm": "R", "to": [545, 1345]},
                {"t": 0.42, "dur": 0.001, "prop": "mark", "opacity": 1}, {"t": 0.42, "dur": 0.2, "prop": "mark", "from": {"scale": 1.4}, "scale": 1, "ease": "back.out(3)"},
                {"t": 0.42, "char": "es", "face": "grin"}, {"t": 0.45, "char": "fr", "face": "shock"},
                {"t": 0.42, "dur": 0.05, "char": "fr", "part": "body", "y": -10, "repeat": 1}]),
    # 9 "and France agreed" a lazy shrug and a thumbs up
    stage(8, **HALL, cam={"from": 1.0, "to": 1.05, "origin": [540, 900]},
          cast={"fr": {"x": 540, "collar_y": 1090, "scale": 1.75}},
          overlays=[{"text": "Oui.", "x": 540, "y": 330, "size": 160, "t": 0.35}],
          acts=[{"t": 0, "char": "fr", "face": "bored"}, {"t": 0.05, "dur": 0.4, "char": "fr", "part": "head", "rot": 9, "y": 6},
                {"t": 0.6, "dur": 0.16, "char": "fr", "part": "head", "rot": 3, "y": 10, "repeat": 3},
                {"t": 0.95, "char": "fr", "face": "smile"}, {"t": 0.95, "dur": 0.3, "char": "fr", "part": "head", "rot": -3, "y": 0}]),
    still(9), still(10),
    # 12 "how do you get home?" the villager at the blocked gate scratches his head
    stage(11, bg="assets/bg/gate.jpeg", cam={"from": 1.0, "to": 1.07, "origin": [420, 1100]},
          cast={"vi": {"x": 400, "collar_y": 1140, "scale": 1.15}},
          overlays=[{"text": "?", "x": 640, "y": 560, "size": 220, "color": "#ffffff", "t": 1.3}],
          acts=[{"t": 0, "char": "vi", "face": "puzzled"}, {"t": 0.3, "char": "vi", "do": "scratch", "arm": "R", "n": 7},
                {"t": 0.3, "dur": 0.5, "char": "vi", "part": "head", "rot": 7}, {"t": 1.4, "char": "vi", "face": "sad"}]),
    still(12),
    # 14 "about two kilometres long" he unrolls a measuring tape down the road
    stage(13, bg="assets/bg/road-straight.jpeg", cam={"from": 1.0, "to": 1.08, "origin": [540, 1000]},
          props={"tape": {"svg": TAPE, "x": 0, "y": 0, "z": 8}},
          cast={"vi": {"x": 300, "collar_y": 1020, "scale": 1.1}},
          acts=[{"t": 0, "char": "vi", "face": "smug"}, {"t": 0, "char": "vi", "do": "point", "arm": "R", "to": [440, 1330]},
                {"t": 0.2, "dur": 0.9, "prop": "tape", "sel": "path", "attr": {"stroke-dashoffset": 0}, "ease": "power2.out"},
                {"t": 0.2, "dur": 0.9, "prop": "tape", "sel": "path:last-child", "attr": {"stroke-dashoffset": 0}, "ease": "power2.out"},
                {"t": 0.9, "char": "vi", "face": "happy"}]),
    # 15 "that the treaty declared neutral" both point at the little post on the road
    stage(14, bg="assets/bg/road-straight.jpeg", cam={"from": 1.0, "to": 1.06, "origin": [540, 1100]},
          props={"post": {"src": "assets/props/post.png", "w": 120, "x": 480, "y": 1080, "z": 12}},
          cast={"es": {"x": 250, "collar_y": 1060, "scale": 1.1}, "fr": {"x": 830, "collar_y": 1045, "scale": 1.1}},
          overlays=[{"text": "NEUTRAL ROAD", "x": 540, "y": 330, "size": 84, "t": 0.95}],
          acts=[{"t": 0, "char": "es", "face": "smile"}, {"t": 0, "char": "fr", "face": "smile"},
                {"t": 0.2, "char": "es", "do": "point", "arm": "R", "to": [445, 1150]}, {"t": 0.3, "char": "fr", "do": "point", "arm": "L", "to": [640, 1150]},
                {"t": 0.9, "dur": 0.22, "char": "es", "part": "head", "rot": 5, "y": 6, "repeat": 3}, {"t": 1.0, "dur": 0.22, "char": "fr", "part": "head", "rot": -5, "y": 6, "repeat": 3}]),
    still(15),
    # 17 "Spaniards drove through France" the family car crosses the French fields
    stage(16, bg="assets/bg/road-fields.jpeg", cam={"from": 1.14, "to": 1.14, "x": [60, -60], "origin": [540, 1100]},
          props={"car": {"src": "assets/props/car-family.png", "w": 330, "x": -480, "y": 1059, "z": 12, "rot": -9.8}},
          acts=[{"t": 0, "dur": 1.6, "prop": "car", "x": 2060, "y": -354, "ease": "none"},
                {"t": 0, "dur": 0.09, "prop": "car", "rot": -8.6, "repeat": 17, "ease": "sine.inOut", "from": {"rot": -11}}]),
    still(17),
    # 19 "It only stopped being weird in 1995" a guard stops the little car at the barrier
    stage(18, bg="assets/bg/checkpoint.jpeg", cam={"from": 1.0, "to": 1.05, "origin": [600, 1200]},
          props={"barrier": {"src": "assets/props/barrier.png", "w": 420, "x": 350, "y": 1395, "z": 13, "origin": "100% 50%"},
                 "car": {"src": "assets/props/car-vi.png", "w": 340, "x": -520, "y": 1175, "z": 12, "rot": 8.5}},
          cast={"gd": {"x": 960, "collar_y": 1198, "scale": 0.7}},
          acts=[{"t": 0, "char": "gd", "face": "angry"}, {"t": 0, "dur": 1.1, "prop": "car", "x": 520, "y": 77, "ease": "power2.out"},
                {"t": 0, "dur": 0.09, "prop": "car", "rot": 9.5, "repeat": 11, "ease": "sine.inOut", "from": {"rot": 7.5}},
                {"t": 0.5, "char": "gd", "do": "raise", "arm": "L", "deg": 118}, {"t": 0.9, "char": "gd", "face": "shout"},
                {"t": 1.1, "dur": 0.08, "prop": "car", "rot": 6.5, "repeat": 1}, {"t": 1.6, "char": "gd", "face": "angry"}]),
    # 20 "when the border checks between France and Spain..." the barrier lifts, a bored wave through
    stage(19, bg="assets/bg/checkpoint.jpeg", cam={"from": 1.05, "to": 1.08, "origin": [600, 1200]},
          props={"barrier": {"src": "assets/props/barrier.png", "w": 420, "x": 350, "y": 1395, "z": 13, "origin": "100% 50%"},
                 "car": {"src": "assets/props/car-vi.png", "w": 340, "x": 0, "y": 1252, "z": 12, "rot": 8.5}},
          cast={"gd": {"x": 960, "collar_y": 1198, "scale": 0.7}},
          acts=[{"t": 0, "char": "gd", "face": "bored"}, {"t": 0.15, "dur": 0.45, "prop": "barrier", "rot": 75, "ease": "back.out(1.4)"},
                {"t": 0.3, "char": "gd", "do": "wave", "arm": "L", "n": 3, "dur": 0.2},
                {"t": 0.7, "dur": 1.2, "prop": "car", "x": 1150, "y": 173, "ease": "power2.in"},
                {"t": 0.7, "dur": 0.09, "prop": "car", "rot": 9.5, "repeat": 13, "from": {"rot": 7.5}}]),
    still(20),
    # 22 "Llívia still has its own Spanish mayor" waving from the town hall steps
    stage(21, bg="assets/bg/square.jpeg", cam={"from": 1.0, "to": 1.08, "origin": [540, 1050]},
          cast={"my": {"x": 540, "collar_y": 1130, "scale": 1.15}},
          acts=[{"t": 0, "char": "my", "face": "happy"}, {"t": 0.1, "char": "my", "do": "wave", "arm": "R", "n": 6, "dur": 0.17},
                {"t": 0, "dur": 2.4, "char": "my", "move": [0, 0], "hop": 3}]),
    # 23 "one of the oldest pharmacies in Europe, now a museum" the villager presses his face to the window
    stage(22, bg="assets/bg/pharmacy.jpeg", cam={"from": 1.0, "to": 1.1, "origin": [600, 1100]},
          cast={"vi": {"x": 800, "collar_y": 1180, "scale": 1.05}},
          overlays=[{"text": "FARMACIA", "x": 540, "y": 300, "size": 110, "t": 0.2}],
          acts=[{"t": 0, "char": "vi", "face": "puzzled"}, {"t": 0.2, "dur": 0.6, "char": "vi", "part": "head", "rot": -12, "x": -20},
                {"t": 0.2, "char": "vi", "do": "point", "arm": "L", "to": [480, 1160]}, {"t": 1.2, "char": "vi", "face": "grin"},
                {"t": 2.4, "char": "vi", "face": "happy"}]),
    still(23), still(24), still(25), still(26), still(27), still(28),
    # 30 "France and Spain have shared it like this since 1659" waving across the river
    stage(29, bg="assets/bg/river.jpeg", cam={"from": 1.0, "to": 1.1, "origin": [540, 1150]},
          cast={"es": {"x": 230, "collar_y": 1210, "scale": 0.85}, "fr": {"x": 850, "collar_y": 1195, "scale": 0.85}},
          overlays=[{"text": "SINCE 1659", "x": 540, "y": 330, "size": 110, "color": "#ffd23f", "t": 0.6}],
          acts=[{"t": 0, "char": "es", "face": "happy"}, {"t": 0, "char": "fr", "face": "happy"},
                {"t": 0.3, "char": "es", "do": "wave", "arm": "R", "n": 12, "dur": 0.18}, {"t": 0.5, "char": "fr", "do": "wave", "arm": "L", "n": 12, "dur": 0.18}]),
]
# v4 placements were tuned for tall bodies. Keep every character's feet where they stood and its overall height a
# little under what it was (bean people are wider), so the staging still works.
from PIL import Image
OLD = {"es": ("es-2", "es-1", 0.155), "fr": ("fr-1", "fr-2", 0.49), "vi": ("vi-2", "vi-1", 0.06), "gd": ("gd-2", "gd-1", 0.08), "my": ("my-2", "my-1", 0.06)}
def hb(folder, head, body):
    return Image.open(f"{folder}/{head}.png").size[1], Image.open(f"{folder}/{body}.png").size[1]
for sh in shots:
    for cid in list(sh.get("cast", {})):
        c = sh["cast"][cid] = dict(sh["cast"][cid])  # shots share placement dicts: convert a copy, once
        oh, obh = hb("../hh-film/assets/parts", OLD[cid][0], OLD[cid][1])
        nh, nbh = hb("assets/parts", LIB[cid]["parts"]["head"], LIB[cid]["parts"]["torso"])
        old_total = (oh * (1 - OLD[cid][2]) + obh) * c["scale"]
        feet = c["collar_y"] + obh * c["scale"]
        ns = 0.85 * old_total / (nh * (1 - LIB[cid]["neck"]) + nbh)
        if feet <= 1920:   # standing in the frame: keep the feet where they were
            collar = feet - nbh * ns
        else:              # a close-up (feet off screen): keep the head where it was
            head_top = c["collar_y"] - oh * (1 - OLD[cid][2]) * c["scale"]
            ns = max(ns, c["scale"] * oh / nh)  # a close-up keeps its head at least as big
            collar = head_top + nh * (1 - LIB[cid]["neck"]) * ns
        c["scale"], c["collar_y"] = round(ns, 3), round(collar, 1)
# the "Oui." close-up: the wig makes the head so wide that the converted size put his mouth behind the table
for sh in shots:
    if sh["id"] == "s09":
        sh["cast"]["fr"].update({"scale": 1.3, "collar_y": 1209})
    # the Spaniard stands in front of the Frenchman at the table, so his hand, the town and the stamp show
    if sh["id"] in ("s04", "s07", "s08"):
        sh["cast"]["es"]["z"] = 11
    # faces kept above the caption band (y 1230-1370): the pharmacy visitor and the two diplomats at the river
    if sh["id"] == "s23":
        sh["cast"]["vi"].update({"x": 760, "scale": 0.9, "collar_y": 1174})
    if sh["id"] == "s30":
        sh["cast"]["es"].update({"x": 290, "scale": 0.65, "collar_y": 1240})
        sh["cast"]["fr"].update({"x": 790, "scale": 0.8, "collar_y": 1221})
# v6: livelier camera (v5 measured 1.25-1.51 against HeyHistorically's 1.4): every puppet shot's move 1.7x, every
# painted shot's 1.3x, so the film keeps moving between the actions
for sh in shots:
    if sh["kind"] == "stage" and "cam" in sh and sh["id"] not in ("s23", "s30"):  # these two crowd a face at the edge or under the caption
        c = sh["cam"]
        c["to"] = round(c["from"] + (c["to"] - c["from"]) * 1.7, 3)
    elif sh["kind"] == "still":
        sh["amount"] = round(sh["amount"] * 1.3, 3)
film = {"duration": 56.2, "audio": "assets/mix.wav", "chars": LIB,
        "captions": [["compositions/captions.html", 0, 10.9], ["compositions/captions2.html", 10.9, 45.3]], "shots": shots}
json.dump(film, open("film.json", "w"), indent=1)
print(len(shots), "shots")
