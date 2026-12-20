# Lessons: every mistake made on the first three films, and what prevents it

These cost real rounds with the user in November 2026 (onca "Lamborghini kid", HeyHistorically "Llívia",
MrSpherical "Gran Colombia"). Read this before building, and again before showing anything.
Every later run adds to this file (SKILL.md, step 13 and "When the user sends notes"): new lessons go at the end.

## What the user means

- **"Animate" means the characters move.** Camera pushes and pans over unchanged pictures were rejected outright
  ("I thought you were supposed to animate these... like the stick men"). People walk, talk, blink, gesture; cars
  drive; balls breathe and sway. Painted shots with camera moves are fine only for places, maps and cutaways.
- **"Near identical" means the look, measured.** "Our version looks off" is answered with numbers from study.py
  (saturation, outline density, texture, motion, still frames) next to the reference's, never with adjectives.
- **"Free" means 0 credits on video, ever.** Images (Nano Banana) are 0 credits. Never generate a Flow video clip.
- **"No mistakes" means the user should not be the one finding them.** Every error the user found in this
  project was visible in a 1-frame-a-second sheet of the render. Make the sheets and look at them first.
- **When an agreed step fails, stop and ask.** Never switch method on your own (no quiet fallbacks).

## Style and analysis

- First attempt drew everything in code (SVG/three.js shapes). Measured against the channels, motion was 2-10x
  lower and still frames 4-12x higher; characters looked like "clip art". Flow art + code animation fixed it.
- The HeyHistorically look was misread twice. What it actually is (measured): white bean/marshmallow people (big
  round head straight on a pear-shaped body, NO neck, stubby legs, mitten hands), soft painted shading, slightly
  uneven charcoal outlines, saturation ~0.43, flat colour fills, simple places. Study close-ups of characters
  (full-res frames), not just contact sheets, and write down body proportions in heads.
- Painted places came out too textured (texture 0.77 vs theirs 0.28). Fix that worked: repaint each picture with
  ITSELF as the reference ("same composition, only change the painting style") so every placement stays valid.
  A local smoothing filter was tried and rejected (smears details, small gain).
- A Roblox/blocky-3D channel stays real 3D in code. A puppet version from stills was rejected: "barely any
  motion". Its numbers were 1.7-2.4 against the 3D version's 2.8-3.6.

## Flow (bulk stills)

- Storyboard first, then ONE bulk batch (flow_agent_images); never one image at a time, never separate tuning
  rounds. Put style variants into the same batch.
- Agent requests are chunked at 20 scenes automatically; 30-39 in one request came back with nothing drawn.
- If the agent draws nothing, the tool quotes its reply and stops; never fall back to one-by-one generation.
- Downloads go through a Flow collection as ONE ZIP (originals, no upscaling). Do not upscale.
- A style reference contaminates green-screen cut-outs: the agent copied the reference's map and hat onto 10 of
  13 balls. Cut-outs are made from words only, no reference attached.
- Look-alike subjects get swapped (two yellow-blue-red flags came back under each other's names). Check the
  identity of every cut-out and part against its prompt before using it.
- Parts sheets must have a BLANK face. Flow drew a small smile under the Spaniard's moustache; with the code
  mouth added he had two mouths (the user caught it). Look at every head at full size; paint out anything drawn
  in the face area before rigging, keeping hair, hats and moustaches.
- Flow may letter things itself (a "POOF" in a smoke cloud). Fine if it fits, otherwise regenerate.
- Never ask the image model for text. Signs, numbers, labels and titles are drawn in code on top.

## Rigging (film.py)

- Code-drawn rubber-hose arms clashed with painted bean bodies: white tubes across faces, arms sprouting from
  mid-body, hands stuck on table edges. Use Flow's own arm pieces, each swinging from the shoulder socket drawn
  on the body (rig "r6" + "pivot"). Every gesture is then a rotation.
- Heads must sit ON the collar: measure the neck stub on the body piece and set "neck" so the head covers it.
  A floating head on a white post or a grey neck happened twice (Spaniard, then Frenchman).
- A raised hand straight up disappears behind a big head (scratching looked one-armed). Gestures go to the side.
- A thumbs-up in a close-up went behind the table and left a blue arch: in close-ups, keep hands above the
  furniture or use a head gesture instead.
- Held things ride the hand and keep a sensible orientation (a model town held level, a flag upright).
- Who stands in front matters: the Spaniard's held town and stamp were hidden behind the Frenchman until his
  z-order was raised for those shots.
- Frame 0 of the film is the hook pose (the villager already waving his flag). Use "arm_start"/"pose" for the
  first frame; a tween that starts at t = 0 is not visible on frame 0.
- Characters must not stand behind the caption band (y ~1230-1370 at top 1300): move them, not the captions.
- Every shot is checked at its tightest camera moment (the end of a push): things leave the frame there.

## Places, props and maps

- Cars drove on the grass: measure the road in the picture (rows of road colour per column), place the car's
  wheels on that line, tilt it to the road's slope, and move it along the line.
- A barrier stood on the verge: things that block a road cross the road, at the height of the car's window.
- A gate sat behind the car: what the car meets must be in front of it, in its path.
- Hands holding a scroll on a table: keep them on the VISIBLE table top (the front edge hides everything below).
- Countryball placement by eye was wrong; segment the map picture's country regions and stand each ball on its
  own country. Then check every beat in motion: balls and labels piled on each other in 1810, 1858, 1863 and 1903.
- A prop that falls (the bicorne) must leave the stage; it sat half off the edge for 30 s.
- A long label hidden while a crowd is on stage beats one that overlaps it.

## Camera and render

- Pans that move past the picture's edge show black: zoom enough to cover the pan (edges.py finds it).
- Bigger camera moves raise motion, but check the end of every push: faces went under captions or out of frame.
- In the 3D film: heads through car roofs (scale and seat height), a black hood band (camera level with the
  windshield), a cut-off head (camera further back), a hug where one head hid the other (restage, check faces).
- Run at most two renders at a time. Three at once killed one at 38% with no error.
- After a render, look at the MP4 itself (review.py, edges.py, motion.py), not the preview.

## Captions and words

- Transcribe first, fix mishearings (names especially), get the user's OK, then build captions once.
- The newest word pops bigger; at 1.2x with a 0.17em gap it ate the space ("WHOLESPANISH"): 1.12x and 0.3em.
- Words run on the film's clock: when narration starts later (a second take at 10.9 s), offset the times.

## Delivery

- Deliver into the session's working folder (the app cannot open files elsewhere), with a phone copy
  (crf 26, 30 fps, faststart) under 30 MB for sending.
- Keep every earlier version; name the new one, never overwrite what the user has seen.
- Show the reference next to ours whenever comparing; say plainly where ours is still behind.

## First live run (2026-11-08, Pig War)

- flow_transcribe (and any Flow MCP tool) cannot open files under ~/Desktop: it answers "isn't a playable video".
  Copy or extract the audio to ~/flow-mcp-out/<film>/ first and transcribe that.
- The app's own Flow connector can be days older than the built code (Claude Desktop keeps its process). Sign: the
  flow_download tool has no `collection` option. Then run batches with scripts/flow_batch.mjs (the current build on
  port 8799, its own home), never through the old connector: the old one downloads one by one, has no 20-scene
  chunking and the weaker scene matching.
- "Similar to the original narrator" is answered by measurement: every male voice reads the ORIGINAL's opening line,
  each take is compared with the narrator (median pitch, pitch swing, brightness, MFCC timbre, pace), and the
  closest 3-4 are pitch-shifted (asetrate + atempo) and pace/loudness matched before the user listens.
  HeyHistorically's narrator: ~205 Hz on the hook, 174 Hz overall, 6.6-semitone swing; the user chose Kokoro
  am_santa +1.5 semitones.
- Google AI Studio's free TTS ran out after 7 takes. Use Kokoro for wide voice searches; save Google takes for
  finalists. A Google voice chosen late may have to wait for the daily reset (about 3am US Eastern).
- Always send the full narration file when asking the user to judge it (they asked "where is the narration?").
- In zsh, arrays start at 1: a names=(...) lookup by index shifted every label by one. Check labels against
  the tool output before comparing anything.
- Look up a word's time INSIDE its shot. "pig" is said nine times; a film-wide "first match" put shot 5's pop-up
  7 s before the shot began. Also check that no act starts before 0 or after its shot ends (print them).
- Rigid cut-out arms: no crossed arms (they poke out on both sides), no hand to the chin (a straight arm overshoots
  past the head), no salutes/raises straight up (they hide behind the head). Point at chests, hang, wave to the side.
- Two-piece animals show a ring at the neck from each piece's cut edge: merge head + body into one picture and
  paint the seam, then animate the whole animal (bob) with a transparent face layer for the code face.
- Furniture people stand behind needs a FRONT layer cut from the picture (rows below the table's back edge, or the
  table's own pixels on open ground); without it they stand on the table.
- Motion target: every shot >= the blueprint's median. What got there: each character sways on its own rhythm all
  the time, and every camera pushes >= 0.18 with a sideways drift that starts at 0 (a drift at scale 1.0 shows black).
  After adding drift, check the tightest frame for bubbles and faces pushed out of frame.
- Counters change number without popping each value (only the first pops). SVG ids (clipPath) must be unique per
  instance: a shared id left a later flag empty. A prop that leaves the story must leave the frame, pole and all.
- "Show them ON the island": establish the place from above and dive into the characters (a full-frame aerial layer
  scaling up ~14x and dissolving into the ground-level scene), then pull back on the line that names the place.
- Ask before a new idea only when it changes the story; a whole-film motion/composition fix is ours to make.
- (v1 notes, Pig War) The user wants to SEE THE PLACE: wide shots with people ~35-40% of the frame and a different
  background per beat (make extra places in one batch), close-ups only for big moments. Always-large characters on
  plain grass read as "static, zoomed in, no background".
- Arm length is the PROMPT's job: the Pig War parts prompt gave no length and every arm came out long (hands at the
  knees). The parts-sheet prompt now says how long; still measure every arm piece, and shorten with film.py
  arm_scale 0.8 if one runs long. A BENT arm piece is a reject even when it 'reads as marching': it puts the hand on
  the shoulder (Pig War privates, kept by mistake). Redraw it in the next batch, or borrow a straight pair from a
  character in the same sleeves.
- Camera like the blueprint: punch in/out on the words AND drift between beats (camz in the Pig War make_spec.py);
  zoom about a point with x,y = (1-s)(p-o) so no edge shows. A camera that holds between punches measured 17% still.
- "More action": every shot needs a movement through space (walk in, march, stomp off, fly in, pace), not only sway.
- Two hands meeting mid-frame read as a high-five: move one arm away before the other gestures.
- Peak: the master's limiter leaves ~-0.9 dBTP; trim 0.4 dB after it (-14.5 LUFS, -1.3 dBTP).

## Learned on later runs

One bullet per lesson: what went wrong, the real cause, what prevents it, and the run in brackets. Newest last.
- **Route-dependent Flow MCP prerequisite:** Forcing an IDE restart or Flow MCP sign-in before studying the channel and picking a route stalls active sessions needlessly. Procedural 3D routes (Blender `BLENDER_EEVEE` + local `whisper-cli` and Kokoro or Gemini TTS) generate zero Flow images and run cleanly without restarting the session; only require Flow MCP install/restart when the confirmed route needs Flow assets or Flow transcription `[ricksclips-01]`.
- **Channel-native script cadence over textbook narration:** Opening with a textbook year/date ("In 1932...") or spoiling the twist in sentence 1 misses the storytelling rhythm of narrative channels like Ricks Clips. Extract and mirror the blueprint's concrete devices across three transcripts: role-based characters ("the major", "the soldiers"), conversational setup pivot ("You see,"), short deadpan punchline fragments ("Easy.", "Click."), midpoint twist trigger ("Then, something weird happened."), shouted dialogue beats, and a punchy numeric payoff `[ricksclips-01]`.
- **Stylized 3D cartoon head anatomy and collar separation:** Plain spheres read as oversized balloons and burying the chin inside a shirt creates a tied-in neck seam. Shape stylized 2.5D/3D heads as a restrained, wider-cheek tapered ovoid rather than a plain sphere, use camera-space form shading (cool slate-blue crescent shadow plus curved upper-left cheek highlight ribbon and hat brim shadow), and lift the head pivot above a lowered torso/collar so an unbroken dark chin contour sits cleanly outside and on top of the shirt collar `[ricksclips-01]`.
- **Distinct cast hairstyles and sculptural ("almost 3D") props:** Cloning one hairstyle across cast members reads flat, and boxy primitive props break style parity. Build distinct 3D sculpted hairstyles per character (such as swept, curly tufts, buzz fade, spiky mop with 3D cowlick tufts, slick grey) with curved highlight-strand textures across varied tones; build hero props with multi-band metallic cel shaders, beveled hardware/rivets, and translucent tinted glass revealing interior details `[ricksclips-01]`.
- **Mandatory 3D FK probes and keyframe dry-run audit before bulk renders:** Launching a 1,500+ frame 3D render blind wastes GPU time on preventable framing errors. Guard scene CLI entry points with `if __name__ == "__main__":` so fast Blender world-space FK / `world_to_camera_view` probes can verify hand-to-prop contacts and held-prop margins; then render 2 to 3 representative keyframes per shot (~35 frames at low samples) into labeled contact sheets to catch lens occlusions, desk/prop clipping, hat margin grazes, and face-caption collisions before full batch rendering `[ricksclips-01]`.
- **Blender 5.2+ cel-3D rendering pitfalls and chunked queue:** In Blender 5.2 LTS, Actions store F-Curves inside layered `layers -> strips -> channelbag(slot).fcurves` (iterate with an `iter_fcurves` helper rather than `action.fcurves`); enable `film_transparent = True` and `use_pass_environment = True` so foreground Mist composites with zero halo over sky gradients; hide off-beat rigs with both deep placement and `CONSTANT` visibility keyframes so eyebrows/tops never poke behind props; reuse approved Step 10 proof frames and split remaining scenes into ~160 to 220 frame chunks across a rolling max-2-concurrent Blender queue `[ricksclips-01]`.
- **Audio, caption, and mobile encode gotchas:** `sfx.samples(dur)` returns an `int` (pass it to `np.zeros(sfx.samples(dur))`), and `words.json` uses key `"text"` (not `"word"`). Strip trailing quotes before sentence-punctuation checks so quoted exclamations like `"Fire!"` split onto their own caption beat; when Pillow scales pop-in caption overlays above `1.0x`, center-crop to canvas width and clamp `dest >= 0` before `alpha_composite`; for 70s+ 1080x1920 30fps cel-shaded renders, use `-crf 24 -maxrate 2900k -bufsize 5800k -b:a 128k` (or `-crf 26`) so the phone copy stays safely under `30 MB` `[ricksclips-01]`.
- **Era-appropriate `@RicksClips3000` body & clothing selection:** Uniform pill capsules read stiff and unauthentic, and one clothing silhouette does not fit every era. Always use an upward-tapering bean torso (~30% narrower toward the neck) and explicitly choose `robe_style` per era and character role (`none` + stick legs for modern/1800s-2000s vests/uniforms; two-part belted tapered torso over flared pleated `long` robes or knee-length `kilt` skirts with vertical fold lines for ancient/classical/robed settings) `[ricksclips-02-heron]`.
- **Head scale (~28-30%) and zero-seam face/hair geometry:** Heads at 37-40% height read bobblehead-ish, inward negative `bmesh.ops.solidify` on hair caps creates hairline Z-fighting, and shifting `z - 0.015` *after* `deform_head_pt` in `make_face_patch()` pushes upper face rows inside the head sphere causing EEVEE AO forehead sawtooth lines. Keep heads ~28-30% of height as varied rounded ovals, omit inward hair solidify (`na=72, nr=14`, `flare >= 1.068`, smooth rounded tuft spheres, circlets at `inflate >= 1.108`), apply face elevation offset *before* `deform_head_pt`, and set `visible_diffuse = False` on alpha face cards `[ricksclips-02-heron]`.
- **Ban camera-locked 2D backplates on Route B2 & enforce automated `verify_benchmark.py`:** Swapping full 3D Blender sets for camera-locked 2D `Emission` backplates looked crisp on static style-test PNGs (`0.6s/frame`) but collapsed animated motion `6.6x` (`5.73 -> 0.90`), spiked still frames (`0% -> 31%`), and flattened contrast/outlines (`brightness 0.829`, `dark_lines 0.022`). Always build full 360-degree 3D cel-shaded environments (`BLENDER_EEVEE` with real DOF, whip-pans, whip-zooms, orbits), keep `panic` separate from `worried`, center cutaway pulley drops, and run `scripts/verify_benchmark.py --ours <mp4> --benchmark study/benchmark.json` (`exit 0` required) against both the channel reference and prior approved build before showing any proof or final render `[ricksclips-02-heron]`.
- **Programmatic script word-count verification:** Verify spoken script word counts via Python regex before locking headers or recording TTS so target pacing (~235-240 words for ~64-65s at ~3.65 wps) matches the blueprint exactly `[ricksclips-02-heron]`.
- **Snapshot pre-set objects before multi-set offsets and guard sub-beat visibility toggles:** When building two 3D sets in one `.blend` scene (such as a sunlit courtyard plus an offset underground vault), name-prefix filters miss helper roots (like `TempleDoors`), leaving floating meshes inside the other set. Snapshot `pre = set(bpy.data.objects)` before building Set B and parent every newly created root (`ob not in pre and ob.parent is None`) to the offset empty; also exclude sub-beat toggled props from blanket collection visibility loops or keyframe them after the collection loop `[ricksclips-02-heron]`.
- **Quaternion beam alignment, explicit pre-cut hold keyframes, and per-frame `CONSTANT` modulo loops:** Hand-signed Euler angles on angled multi-leg rigs (like tripod hoists) easily invert; align beams directly from floor foot to apex with `vec.normalized().to_track_quat("Z", "Y")`. Always place explicit hold keyframes on `cut_frame` before snapping any character or prop at `cut_frame + 1` so `set_cam_cuts` does not glide characters through props during the preceding beat; keyframe modulo-wrapping flow beads or particles at `step=1` with `CONSTANT` interpolation so wrap resets never interpolate linearly through mid-air `[ricksclips-02-heron]`.
- **Time-of-day World sky ramps, caption-band dry-run guides, and hard-cut explainer beats:** Changing only `sun.data.color` leaves the World gradient midday blue; keyframe the World `ShaderNodeValToRGB` ColorRamp stops with `CONSTANT` interpolation on time-of-day shifts (such as sunset). Overlay dashed `y=66%..76%` caption-zone guide lines onto keyframe dry-run montages so character faces and close-to-lens props stay cleanly above lower-third captions, and break long mechanical cutaway explainers into crisp 2 to 4 second hard-cut beats showing cutaway interiors, live animated cause-and-effect connections, and upper/lower door continuity `[ricksclips-02-heron]`.
