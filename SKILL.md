---
name: viral-short
description: Make a one-minute animated YouTube Short in the style of a viral channel, with our own story and zero credits. Studies the channel (picks a recent hit as the blueprint and measures its look, pacing, captions and sound), pitches true stories, writes the script, records the voice, storyboards every shot, makes all the pictures in one free Google Flow batch, animates them in code (characters that move, blink and gesture), adds captions and a music bed, checks every frame, and delivers it next to the reference. Use whenever the user types /viral-short with a channel, or asks to make a short "like" a channel or video, copy or match a Shorts channel's style, recreate a viral animated short, or make HeyHistorically / onca / MrSpherical / Ricks Clips style shorts, even if they don't say "skill".
---

# Viral short

Recreate a viral animated Shorts channel's look and formula with our own story, for free: no video generator, no
credits. Proven on five films (HeyHistorically, onca, MrSpherical, and two Ricks Clips builds: Great Emu War and Heron's Automatic Temple Doors); everything that
went wrong on them is in references/lessons.md, and the user expects none of it to happen again.

Invocation: `/viral-short <channel handle, channel URL or video URL>`. A channel: the skill lists its recent hits
and the user picks the blueprint. A single video link: THAT video is the blueprint (skip the pick in step 2; its
channel still supplies the two extra hits and the title list).

## Ground rules (the user's standing rules)

- **Ask, don't assume.** Every creative choice is the user's: story, length, voice, captions, look. Ask at the
  gates below with AskUserQuestion (up to 4 questions per call, the recommended option first), then wait.
- **Zero credits on video.** Flow images (Nano Banana) are free; never generate a Flow video clip. If a style
  truly needs video (photoreal, cinematic), say so and stop (references/routes.md, route D).
- **Characters move.** Camera moves over still pictures are not animation; people gesture, talk, blink, walk.
- **Measure, don't guess.** Compare with the reference in numbers (scripts/study.py) and side by side.
- **Storyboard first, then bulk.** All pictures are planned, then made in one Flow batch per kind; never one by one.
- **When a step fails, stop and ask.** Never switch method or fall back quietly (e.g. to one-by-one generation).
- **Our own story.** Follow the blueprint's structure, pacing and look, never its script, characters or shots.
  Every fact checked against at least two sources, linked in the script.
- **How people look is the user's call.** The storyboard says how each person is drawn (skin tone, age, clothes),
  and the user can change it at that gate. Real people are drawn true to life.
- **Captions only from approved words**: transcribe, fix mishearings, get the user's OK, then build.
- **The user finds no mistakes.** Run references/checks.md on every render before showing it.
- **Log every decision** in the film's DECISIONS.md (it later becomes the user's video script).
- Talk plainly and briefly; one status line while working, a short summary at each gate.

## Before starting: install whatever is missing (no questions)

Check each item; install anything missing yourself, saying in one line what you are installing. Never ask the user
to install things by hand, except the Google sign-in, which is theirs alone. `<skill>` below means this skill's folder.

- **Command-line tools:** `yt-dlp --version`, `ffmpeg -version`, `whisper-cli --help`, `node --version` (18+).
  Mac: `brew install yt-dlp ffmpeg whisper-cpp node` (no Homebrew: install it from brew.sh first). Windows:
  `winget install yt-dlp.yt-dlp Gyan.FFmpeg OpenJS.NodeJS.LTS`, plus `whisper-cli.exe` from the whisper.cpp releases
  on PATH. Linux: apt for ffmpeg and node, `pipx install yt-dlp`, whisper.cpp built from source.
- **Python:** `python3 -c "import numpy, PIL"`; if it fails, `python3 -m pip install --user numpy pillow`.
- **HyperFrames:** `npx --yes hyperframes@0.7.109 --version` (downloads it on first run).
- **Blender (when using Route B2):** `blender --version` (5.2+ LTS for `BLENDER_EEVEE` cel-3D pipeline).
- **Flow MCP** (for routes that need Flow images, or Flow voice/captions): only required when the confirmed route uses Flow image generation (routes A and C) or Flow tools; do NOT block or ask the user to restart an active session when a procedural 3D route (B or B2) with local `whisper-cli` and Kokoro/Gemini TTS needs zero Flow assets. If needed and no `flow_*` tools are present and `~/flow-mcp` does not exist, `git clone https://github.com/GTAI-1/flow-mcp ~/flow-mcp && cd ~/flow-mcp && npm install && npm run build`, then register it: `claude mcp add --scope user flow -- node ~/flow-mcp/dist/index.js` (use the absolute path). New tools only load after a restart: tell the user to restart and type the same `/viral-short` again.
- **Sign-in (when using Flow):** flow_status must show signed in with a project open. If not, run `npm run login` in ~/flow-mcp: it opens Flow's own Chrome window, and the user signs in to Google there by hand (never type credentials) and opens or creates a project. Then continue.
- The speech models (whisper, Kokoro voice) download by themselves the first time they are used.

## The workflow

### 1. Kickoff questions (before studying)
Ask, in one AskUserQuestion call:
- Length: one minute (recommended), the blueprint's own length, or other.
- Story: "pitch me three" (recommended) or the user's own topic.
- Captions: like the channel's, or none.
- Anything that must or must not appear (a character, a theme, a word).

### 2. Pick the blueprint
`python3 <skill>/scripts/channel.py <channel> --out <study>/channel.txt`. Show the 3-5 biggest RECENT shorts (views,
date, length, title). Rule out non-animation, graphic violence, and re-cuts. The user picks one.
Given a video link instead: `yt-dlp --print channel_url <video>` gives the channel for channel.py; that video is the
blueprint, so skip the pick (say in one line which video it is, its views and length).
Create the project: `<skill>/scripts/new_film.sh <slug>` (prints its folder). Download the blueprint and two more
hits of the channel (references/study.md).

### 3. Study it, propose the route
Follow references/study.md: measure (study.py), transcribe (flow_transcribe, on an audio copy outside ~/Desktop), look closely at full-size frames, write down the script formula, and write `study/benchmark.json` locking `ref_study`, `ref_first10`, and any prior approved sibling project on disk so long sessions never lose the baseline. Report in one message: a numbers table, the look in 3-6 lines, the script formula, the build route (references/routes.md: A flat cartoon people, B blocky 3D, B2 cel-shaded 3D in Blender, C mascots on a map, D needs video) and what we cannot match. **Gate:** the user confirms the route.

### 4. Story
Pitch three true stories in different directions (not three versions of one), each: a one-line logline, the hook
sentence in the blueprint's formula (e.g. a paradox in the first line), why it fits the blueprint's structure and
the route (route A needs people and places; C needs countries splitting or merging), and sources. Check the
channel has not told it already (channel.txt titles). **Gate:** the user picks.

### 5. Script
Write it to the blueprint's formula, storytelling cadence (match role-based cast names, conversational pivots like `"You see,"`, deadpan fragments, shouted beats, and numeric payoffs when the channel uses them, rather than textbook date openers or hook spoilers), and pace (its words per second x the target length), in our own words, every fact sourced. Give it as a page with a "Copy for Google Docs" button (template: <skill>/references/script-page.html; keep its
bar, styles and copy script and fill the article), published as a private artifact when that works, else
saved in the session folder and sent with SendUserFile. **Gate:** the user approves or edits.

### 6. Voice and words
Audition the opening line in the three best-fitting voices (flow_voices, flow_narrate; Kokoro is free and local),
report each take's length against the reference's pace. If the user wants it "like the original", measure every
male voice reading the original's own line against the narrator and offer the closest, pitch- and pace-matched
(references/lessons.md, first live run). Send the full take whenever asking for a verdict on it. **Gate:** the user picks by ear. Record the full script,
transcribe it, show the words with likely mishearings fixed. **Gate:** the user OKs the words. Save
assets/voice.wav and assets/words.json on the film's clock (references/sound.md).

### 7. Storyboard
From the word times: every shot with its start/end word, kind (stage = puppets acting; still = a painted picture
with a camera move), what is seen, who acts, what moves on which word, and every picture it needs (parts sheets,
empty places, props, painted shots, cut-outs), and how each person is drawn (skin tone, age, clothes; real people
true to life). Cut rate and camera behaviour follow the study's numbers. Give it as
a page. **Gate:** the user OKs the storyboard.

### 8. Style test (one batch)
On Flow routes (A / C): 3-4 subjects (a character parts sheet, a place, a painted shot, a prop) in the style line written from the study (references/flow-assets.md), with and without a reference frame attached. On Route B2 (Blender cel-3D): render 3-4 full-3D Blender `BLENDER_EEVEE` cel-shaded style frames (zero camera-locked 2D backplates) validating ~28-30% rounded oval head proportions, chin-above-collar separation, upward-tapering bean torsos with era-appropriate clothing (torso + stick legs for modern/1800s-2000s roles; layered tapered torso + flared pleated kilt/robe for ancient/classical roles), varied cast hairstyles, warm 3D environmental lighting/DOF, and sculptural props. Show them next to the reference with study.py's look numbers. **Gate:** the user picks the look.

### 9. All the pictures / assets (bulk)
On Flow routes (A / C): flow_agent_images in as few batches as the rules allow (if the app's flow_download tool has no `collection` option, its connector is stale: run each batch with `node <skill>/scripts/flow_batch.mjs batch.json` instead): characters with their references; cut-outs on green with no reference; repaints with their own picture as reference. Check every download against its prompt (identity, blank faces, pure green, separate pieces, nothing extra); regenerate only failures, in one batch. Cut parts (parts.py), key props (key.py), find each face box and neck overlap (references/puppet-film.md). On Route B2: build the full 360-degree 3D cel-shaded Blender architecture/sets alongside the modular 3D cast, era-matched UV costumes/skirts, distinct hairstyles, and sculptural cel-shaded props across all shots (never substitute camera-locked 2D backplates).

### 10. Proof shot
Build the hardest character beat (about 6-11 s) with film.py (route A), full-3D scene choreography with continuous whip-pans/zooms/orbits (B / B2), or the ball code (C), render it, run checks.md AND `python3 <skill>/scripts/verify_benchmark.py --ours renders/proof-vN.mp4 --benchmark study/benchmark.json` (MUST exit `0`), and show it next to the reference. **Gate:** the user approves the movement and look. Only then build the rest.

### 11. Build, render, check
Write make_spec.py -> film.json (references/examples/llivia_make_spec.py), captions.py, sound.py with scripts/sfx.py, build, `hyperframes check`, render (60 fps unless the reference is 24 or 30), then every check in references/checks.md: review.py sheets (look at each), edges.py, `python3 <skill>/scripts/verify_benchmark.py --ours renders/<name>-vN.mp4 --benchmark study/benchmark.json` (`exit 0` required), study.py numbers next to the reference, loudness, length. On 3D routes (B / B2), run `world_to_camera_view` FK probes plus a 2 to 3 keyframe-per-shot dry-run contact-sheet audit before bulk renders, reuse approved Step 10 proof frames, and keep at most two concurrent renders running. Fix and re-render until clean. Never show a render that has not passed.

### 12. Deliver
Phone copy and the reference short into the session's working folder (the app can only open files there), a
side-by-side frame, the numbers table, and one or two plain lines on where ours is still behind. New versions get
new names; earlier ones stay. Update DECISIONS.md. Then ask for the user's notes.

### 13. Learn (after the user approves the final)
The skill improves itself on every run. Go through DECISIONS.md and this run's notes and make sure every correction
the user gave, and every failure you caught yourself in checks.md, is in references/lessons.md (see "When the user
sends notes" for the format). If an existing lesson already covers it, sharpen that one instead of adding a near
copy. Tell the user in one line how many lessons were added or sharpened, and name them.

## When the user sends notes
Treat each note as a class of mistake, not a single frame: find every other place it happens (review.py sheets),
fix all of them, re-run checks.md, render a new version, and say what changed and what was checked.
Then save it, right away, so no later run repeats it:
- Add one bullet to the end of references/lessons.md, under "Learned on later runs": what went wrong, why (the
  real cause: a prompt that left something out, a default in the code, a misreading of the study), and what
  prevents it. Write it as a general rule for any channel, with the run named in brackets; never the user's
  personal details.
- If the cause lives in the skill itself (a prompt template in references/flow-assets.md, a default in
  scripts/film.py, a check missing from references/checks.md), fix it there too, so the fix is built in and not
  only written down.
- If the skill's folder cannot be written (a read-only install), save the lessons to LESSONS-NEW.md in the film's
  folder and tell the user to copy them in.

## References (read when you reach the step)
- references/lessons.md: every mistake from the first three films and what prevents it. Read before step 9 and
  again before showing any render.
- references/study.md: listing, downloading, measuring, the report. references/routes.md: which build route.
- references/flow-assets.md: prompt templates and batch rules. references/puppet-film.md: film.json, rigs, acts,
  placement by measurement. references/sound.md: voice, captions, music and effects.
- references/checks.md: the checks and delivery. references/examples.md: the three proven films and their code.
- references/script-page.html: the template for the script page and the storyboard page (step 5 and 7).

## Scripts
channel.py (list a channel), study.py (measure a short), new_film.sh (project), parts.py (cut a parts sheet),
key.py (green key), armkit.py (arm metadata for the rubber-hose rig), film.py (build the film), stillfilm.py
(painted-only films), flow_batch.mjs (a Flow batch on the current build), captions.py, sfx.py (sound library + master), review.py (frame sheets), edges.py (black
edges), motion.py (motion over a window).
