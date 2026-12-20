# Building a puppet film (routes A and C use Flow art; film.py assembles route A)

Engine: `python3 <skill>/scripts/film.py <project> <project>/film.json` writes compositions/<shot>.html for every
shot and index.html (shots in order, captions, the mix). Write film.json from a make_spec.py in the project so a
change is made once; the full working example is references/examples/llivia_make_spec.py.

## Project layout

    <film>/
      study/                ref.mp4, ref/ (study.json, sheets), channel.txt
      assets/parts/         cut character pieces (+ <prefix>.json from parts.py)
      assets/props/         keyed props (PNG)
      assets/bg/            empty places (<name>.jpeg), foreground layers (<name>-front.png), painted shots (still-NN.jpeg)
      assets/voice.wav, assets/words.json, assets/mix.wav
      compositions/         written by film.py and captions.py
      make_spec.py, film.json, sound.py
      renders/
    Create it with: <skill>/scripts/new_film.sh <film-slug>   (folders + HyperFrames config + DECISIONS.md)

## film.json

    {"duration": 56.2, "audio": "assets/mix.wav", "chars": {...}, "captions": [["compositions/captions.html", 0, 56.2]],
     "shots": [ {"id": "s01", "t": [0, 1.2], "kind": "stage"|"still", ...}, ... ]}

Shot times come from the narration's word times: each shot starts on the word that begins its beat.

### still shot (a painted picture with a camera move)

    {"id","t","kind":"still","img":"assets/bg/still-02.jpeg","move":"push|pull|left|right|up|down|punch",
     "amount":0.08, "shake":0.25, "focus":[0.5,0.5], "ease":"sine.inOut",
     "overlays":[{"text":"NEUTRAL ROAD","x":540,"y":330,"size":84,"color":"#fff","t":0.95,"track":false}],
     "flash":[{"x":300,"y":900,"r":420,"color":"#ff2a2a","t0":0,"period":0.24,"offset":0}]}   # pulsing lights
track:true makes a label ride the picture (text on a sign); false keeps it on screen. Labels stay above y 1200.

### stage shot (puppets on an empty place)

    {"id","t","kind":"stage","bg":"assets/bg/hall.jpeg","front":"assets/bg/hall-front.png",
     "cam":{"from":1.06,"to":1.16,"origin":[540,1150],"x":[0,0],"y":[0,0]},
     "cast":{"es":{"x":335,"collar_y":1060,"scale":1.3,"z":10,"holds":{"R":{"town":{...}}},"hold":{"R":"town"},
                   "pose":{"armR":-150},"arm_start":{"R":[178,-306]},"blinks":[...],"phase":0}},
     "props":{"car":{"src":"assets/props/car-vi.png","w":340,"x":-520,"y":1175,"z":12,"rot":8.5,"opacity":1},
              "scroll":{"svg":"<svg>...</svg>","x":365,"y":1335,"z":25}},
     "overlays":[...], "acts":[...]}

- x = the body's centre; collar_y = top of the body piece on the 1080x1920 canvas; scale = piece pixels -> canvas.
- z: 9 arms-behind layer, 10 bodies, 11 arms-in-front, 15 props, 20 the foreground layer, 21 arms over it, 40 labels.
  Raise one character's z to bring them (and what they hold) in front of another.
- "pose" sets a part's starting rotation (degrees) on frame 0; "arm_start" does the same for rubber-hose arms.
- Blinks are automatic (every ~2.3-3 s, each character on its own rhythm); breathing is automatic.

### Characters ("chars")

Route A, bean people (proven, rig "r6" + "pivot": Flow's own arm pieces swing from the shoulder sockets):

    "es": {"rig":"r6","pivot":0.06,"arm_top":0.10,"span_y":0.12,
           "parts":{"head":"es-2","torso":"es-1","armL":"es-4","armR":"es-3"}, "neck":0.13,
           "face":{"white":[x,y,w,h],"eye_y":0.55,"brow_y":0.43,"mouth_y":0.79,"dx":0.15,"eye_r":0.042}}

- parts: piece names from parts.py (largest first; the body is usually 1, the head 2, arms 3-4; check by eye).
  Which arm is "L": the one that goes on the viewer's left.
- neck: how far the head overlaps down onto the body, as a fraction of the head's height. Measure: the body's
  collar/neck stub height vs the head's chin; raise until the stub is hidden. Check in a snapshot.
- face.white: the blank face box inside the head image (from the widest white row in the head's lower half);
  eye_y/brow_y/mouth_y are fractions down that box; dx is half the eye spacing as a fraction of its width.
  With a drawn moustache, mouth_y sits just under it, and any mouth Flow drew there is painted out first.
- span/hip/leg_x/arm_top: for blocky R6 bodies with separate legs (onca puppets); bean bodies include their legs.
- Faces available: neutral smile happy sad grin smug bored puzzled angry shout shock (+ "overlay" SVG, e.g. sunglasses).

### Acts (times inside the shot)

    {"t":0,"char":"es","face":"sad"}
    {"t":0.4,"dur":0.3,"char":"es","part":"head","rot":5,"y":6}           # parts: head, torso/body, armL, armR, bob
    {"t":0,"dur":0.3,"char":"es","arm":"R","to":[430,1350]}             # r6: the arm rotates to point at the spot
    {"t":0,"dur":1.1,"prop":"car","x":520,"y":77,"ease":"power2.out"}    # x/y are offsets from the prop's start
    {"t":0,"dur":0.09,"prop":"car","rot":9.5,"repeat":11,"from":{"rot":7.5}}
    {"t":0.2,"dur":0.9,"prop":"tape","sel":"path","attr":{"stroke-dashoffset":0}}
    {"t":0,"dur":2.4,"char":"my","move":[0,0],"hop":3}                    # bounce on the spot / walk with hops
    presets: {"t":0.1,"char":"vi","do":"wave"|"raise"|"point"|"scratch"|"shrug"|"rub"|"thumbs"|"slam"|"rest"|
              "walk"|"hips"|"cross"|"jump"|"shake", "arm":"L"|"R", "n":4, "dur":0.16, "deg":118, "to":[x,y]}

Time every gesture to its word (words.json). One clear action per beat; small idle motion between beats.

## Measuring before placing (do this, don't guess)

- Floor/road line: for columns across the picture, find the rows of road colour; the road's centre line gives the
  y for wheels/feet at each x and its slope (tilt cars by that angle, move them along it).
- Table top: the first row (lower half) where most pixels are wood colour; the front layer starts ~44 px below it
  (canvas y = image row x 1.40625 - 7.5 for a 768x1376 picture shown 1080 wide).
- Map regions: label connected land regions (parts.label on a land mask) and stand each subject on its region's
  centre; check labels don't overlap at every beat.

## Recipe for one shot

1. Place the cast and props; build; snapshot the shot's middle and its last frame.
2. Fix framing (faces out of the caption band, nothing cut at the edges at the tightest camera moment).
3. Add the acts on the words; snapshot every 1/4 s (review.py after rendering) and fix arms, hands, props, z-order.
4. Only then move on. Build the whole film, render, run checks.md.
