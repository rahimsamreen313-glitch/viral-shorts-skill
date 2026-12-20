# Build routes: which method for which look

Pick the route from the study, tell the user why, and get a yes before building. Zero credits on video in all of
them: Flow images (Nano Banana) cost 0; nothing is generated as a video clip.

## A. Flat 2D cartoon people (HeyHistorically and most flat 2D history/explainer channels)

**Proven on Llívia v7.** Flow draws everything; code moves it.
- Characters: one Flow PARTS SHEET per character on pure green (head with a BLANK face, body, left arm, right
  arm), cut apart with parts.py, rigged in film.py as rig "r6" with "pivot" (each arm swings from the shoulder
  socket drawn on the body). Faces (eyes, brows, mouth) are drawn in code so they blink and change expression.
- Places: Flow paints each place EMPTY (no people), in the channel's look; a foreground layer (e.g. a table top)
  is cut from the same picture so characters stand behind it.
- Props: Flow, on green, keyed with key.py (a car seen exactly from the side, a flag, a stamp...).
- Maps, crowds, establishing shots: painted Flow stills with a camera move ("still" shots in film.py).
- Text on screen (signs, numbers, labels): drawn in code.
- Example: references/examples/llivia_make_spec.py; project hh-film-v7 (see examples.md).

## B. Blocky 3D game characters (onca and other Roblox-style channels)

**Proven on the Lamborghini kid (onca-60b).** Real 3D in code: three.js inside HyperFrames, every frame a
function of time (deterministic renders). Roblox avatars are blocks, so code builds them exactly; sets, cars,
lighting, motion blur, depth of field, bloom and camera moves come with it.
- A puppet version from Flow stills was tried and rejected ("barely any motion"). Do not offer it again.
- Example: references/examples/onca_3d_film.js (shots, map/FREEZE timing, cameras via place(), poses, armTo).
- This route is bespoke code per film: budget time for it and check every shot's framing (lessons.md).

## B2. Stylized 3D cel-shaded characters (Ricks Clips and similar Blender cel-3D channels)

**Proven on the Great Emu War (`ricksclips-01`) and Heron's Automatic Temple Doors (`ricksclips-02-heron`, Ricks Clips 2.0).** Procedural 3D in Blender 5.2+ LTS (`BLENDER_EEVEE` + `SOLIDIFY` inverted-hull ink outlines + `GREASEPENCIL` `LINEART` / soft shadow gradients), rendered locally at `$0` video credits.
- **Full-3D World Requirement & Ban on Camera-Locked 2D Backplates:** Route B2 (`@RicksClips3000` and Blender cel-3D channels) MUST build full 360-degree 3D Blender cel-shaded environments (3D terrain/courtyards, 3D columns/walls/props, real camera DOF, continuous 3D camera whip-pans, whip-zooms, and orbits targeting `motion >= 4.0`, `still_pct <= 8%`, `dark_lines >= 0.06`, `brightness` within `0.16` of reference). **Camera-locked 2D `Emission` backplates are strictly prohibited as primary sets on Route B2** because they destroy real 3D parallax, block orbits and 180-degree whip-pans, wash out contrast/dark lines, and collapse video motion even when static stills look crisp.
- **Character proportions & era-appropriate clothing rule (MANDATORY decision before rigging):**
  - Heads: restrained **~28–30% of total character height**, smooth softly rounded varied ovals per character (zero uniform spheres or top-heavy triangles), unbroken dark chin contour cleanly above the shoulders, with camera-space form shading (cool slate-blue crescent shadow + curved upper-left cheek highlight ribbon).
  - Torsos: **upward-tapering bean silhouette** (`make_ricks_tapered_torso`, narrowing ~30% toward the shoulders above a rounded lower U-hem, NEVER a uniform pill/sausage capsule).
  - Clothing decision by era/role:
    - **Modern / 1800s–2000s roles** (soldiers, farmers, railroad workers, suits, mirroring `@RicksClips3000` `f_02.0.png` / `f_18.0.png`): tapered torso + sleek black stick legs (`robe_style="none"`).
    - **Ancient / classical / robed roles** (Greek, Roman, imperial Chinese, medieval priests/citizens/inventors, mirroring `@RicksClips3000` `f_00.5.png`): two-part layered silhouette with the rounded lower U-hem of the tapered torso sitting cleanly in front of a flared pleated trapezoid skirt (`make_ricks_robe_skirt`) with vertical drapery fold lines (`robe_style="long"` to ankles for formal robes, `robe_style="kilt"` knee-length showing stick legs for workmen/inventors).
- **Mesh/shader cleanliness:** No inward negative `bmesh.ops.solidify` on hair caps; shift `make_face_patch()` elevation *before* `deform_head_pt(..., inflate=1.028)` with `visible_shadow = False`, `visible_diffuse = False`, and `NoLineArt` collection routing so EEVEE AO never draws forehead sawtooth seams. Distinct creative 3D sculpted hairstyles per character (never cloned).
- **Sets and props:** Sculptural cel-shaded 3D geometry with multi-band metallic cel shaders, beveled hardware/rivets, translucent tinted glass revealing interior details, and `film_transparent = True` + `use_pass_environment = True` for zero-halo Mist over sky gradients.
- **Workflow and render safety:** Guard CLI entry points with `if __name__ == "__main__":` so `world_to_camera_view` FK probes verify hand-to-prop contacts before rendering; run a mandatory 2 to 3 keyframe-per-shot dry-run contact-sheet audit (~35 frames) before bulk renders; reuse approved Step 10 proof frames and render remaining scenes in ~160 to 220 frame chunks across a rolling max-2-concurrent Blender queue.

## C. Mascot shapes on a map (countryballs, MrSpherical)

**Proven on Gran Colombia v7.** Flow draws each ball on green with NO face and NO style reference attached; key.py
cuts it out; eyes are drawn in code (they look around, blink, change mood). The map/globe is one Flow painting,
mirror-extended so the camera never sees its edge. Nothing ever stands still: balls breathe, sway and blink; the
planet turns slowly under them. Countries' positions come from segmenting the map picture, not from guessing.
- Example: references/examples/countryball_build60.py + countryball_build.py (bespoke code per film).

## D. Photoreal or cinematic (Bernard Films and similar)

Needs real video generation (about 120-210 Flow credits a minute). Out of scope for the free method. Tell the
user, and only continue if they explicitly choose to spend credits (and then with flow_generate, a quote first).

## Which route when it is not obvious

- People drawn flat with outlines: A. People as 3D blocks or game avatars: B. Stylized cel-shaded 3D people with ink outlines and 3D camera moves: B2. Shapes with faces on maps: C.
- When in doubt, make a 6-second proof shot of route A, B2, or C (one bulk batch of parts or modular 3D scene/rig, one render) and put it next to the reference before building the film. The user approves the proof, then the film.
