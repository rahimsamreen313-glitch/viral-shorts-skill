# The five proven films

Reference project layouts (`hh-film-v7`, `onca-60b`, `ms-grancolombia`, `ricksclips-01`, `ricksclips-02-heron`) store per-project `DECISIONS.md`, scripts, and renders inside `$VIRAL_SHORTS_DIR` or `~/viral-shorts/`.

| Film | Route | Project | Spec / code | Final |
|---|---|---|---|---|
| Llívia (HeyHistorically) | A, bean puppets | hh-film-v7 | make_spec.py -> film.json -> film.py | llivia-v7.mp4 |
| Lamborghini kid (onca) | B, three.js | onca-60b | src/film.js, src/kit.js, src/sets.js | lamborghini-kid.mp4 |
| Gran Colombia (MrSpherical) | C, cut-out balls | ms-grancolombia | tools/build60.py on tools/build.py | gran-colombia.mp4 |
| Great Emu War (Ricks Clips) | B2, Blender 5.2 cel-3D | ricksclips-01 | blender/*.py, full_sound.py, full_post.py | final-v1.mp4 |
| Heron's Automatic Temple Doors (Ricks Clips 2.0) | B2, Blender 5.2 cel-3D | ricksclips-02-heron | blender/scene_02..07.py, env_sets_3d.py, full_sound.py, full_post.py | heron-final.mp4 |

Copies of the key code: references/examples/ (llivia_make_spec.py, llivia_sound.py, onca_3d_film.js,
countryball_build60.py, countryball_build.py). Read the matching one before building a film of that route.

Flow pictures: ~/flow-mcp-out/ShortsShowdown-hh-v5 (parts, places, props), -hh-v6a/b/c (repaints),
-onca-assets, -ms-cutouts, -ms-stills (globe and maps).

Measured results (motion per frame / % still frames):
- Llívia v7: 1.94 / 7% first half, 1.42 / 11% second half (HeyHistorically 1.52 / 12%, 2.36 / 11%); saturation
  0.44 (theirs 0.43); texture 0.77 (theirs 0.28: still the visible gap).
- Lamborghini kid (3D): 3.65 / 4%, 2.77 / 10% (onca 8.3 / 0%: real game animation moves more).
- Gran Colombia: 1.83 / 2%, 1.45 / 2% (MrSpherical 4.9 / 0%).
- Great Emu War (Ricks Clips, `73.14s`, 22 shots): 4.27 / 3% (Ricks Clips REF 5.92 / 4%); saturation 0.502 (REF 0.402, HIT2 0.495); brightness 0.683 (HIT2 0.660); texture 0.849 (REF 0.876); -14.0 LUFS (REF -14.1 LUFS).
- Heron's Automatic Temple Doors (Ricks Clips 2.0, `69.00s`, 25 cuts / 21.7 cuts/min): motion 6.73 / 1% still (Ricks Clips REF 5.92 / 4%); saturation 0.446 (REF 0.402); brightness 0.601 (REF 0.566); dark_lines 0.097 (REF 0.129); -14.0 LUFS (REF -14.1 LUFS); 0 edge problems; `$0` AI video credits.
