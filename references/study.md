# Studying a channel

Goal: pick ONE recent hit as the blueprint and turn its look, pacing, sound and script into numbers and rules.
Core rule, confirmed here: don't ask what a video looks like, measure it.

## 1. List the channel

    python3 <skill>/scripts/channel.py @handle --newest 30 --dates 12 --out <film>/study/channel.txt

- Choose from RECENT hits (the user's rule: "copy what works now"), not the all-time top.
- Rule out shorts that are not this channel's animation (onca's all-time top was re-cut talent-show footage),
  graphic violence, and anything the channel itself already made into the story you plan to tell.
- Show the user the top 3-5 candidates with views, date and length; the user picks the blueprint.

## 2. Download the blueprint (and 2 more of the channel's hits, for the look)

    yt-dlp -q -f "bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b" --merge-output-format mp4 -o "<film>/study/ref.mp4" -- <id>

Check the audio is the original language (YouTube can hand over a dub). Keep the reference files in the film's
study folder and copy them into the delivery folder's references/ at the end, for the side-by-side.

## 3. Measure

    python3 <skill>/scripts/study.py <film>/study/ref.mp4 <film>/study/ref

Gives size, fps, length, hard cuts (and the first 10 s cuts), motion per frame, % frames with no movement, pops,
saturation, brightness, flat-fill share, painted texture, edge and dark-outline density, LUFS; plus sheet.jpg
(1 frame/s) and first10.jpg (4 frames/s of the hook). Then transcribe with the flow_transcribe tool and compute
words per second (words / spoken seconds).

## 4. Look closely (full-size frames, not only sheets)

Pull 6 full-size frames where characters are big (ffmpeg -ss T -i ref.mp4 -frames:v 1) and write down:
- Characters: head shape and size, body height in heads, neck or chin-to-collar separation, hairstyle variety across the
  cast, limbs (stick, rubber hose, blocky), hands (mittens, 4 fingers), face (dots, decal, none), outline weight and
  colour, shading (flat, soft, 3D).
- World: flat painting, painted with depth layers, real 3D; detail level; map style if any.
- Camera: cuts vs travelling; pushes, pans, shakes, whips; how scenes change (e.g. HeyHistorically zooms through
  a round badge; MrSpherical glides over one globe).
- Captions: font weight, size, colour, outline, position (% down the frame), one line or two, word-by-word build,
  key words coloured.
- Sound: music bed under every second or not (measure the level between sentences), effects on actions.

## 5. The script formula (from the transcript)

Write down, for the blueprint and 2 more hits: the first sentence (usually a paradox or a shocking fact, no
intro), where it escalates, the pivot ("You see..." on Ricks Clips), the payoff, the last line twist, words per
second, sentence count, where the jokes land (a comedy beat on a body detail in onca's: "he was so short...").

## 6. Report to the user (one message, then wait)

A short table of the blueprint's numbers, 3-6 lines on the look, the script formula, the build route you propose
(references/routes.md) and why, and what you cannot match and why. Ask the user to confirm the route.

## Measured so far (for comparison)

| Channel | Blueprint | Size, fps | Cuts | Motion | Still % | Sat. | Texture | Words/s | LUFS |
|---|---|---|---|---|---|---|---|---|---|
| onca | 11-Year-Old STOLE A School BUS | 1080x1920, 60 | ~45/min | 8.3 | 0 | 0.42 | | 3.4 | |
| HeyHistorically | The WEIRD borders of the USA | 1080x1920, 60 | 5.7/min | 1.5-2.4 | 11-18 | 0.43 | 0.28 | 2.9 | -15.4 |
| MrSpherical | Russian Empire Collapse Speedrun | 1080x1080, 24 | 9/min | 4.9 | 0 | | | ~0.2 | -14.7 |
| Ricks Clips (@RicksClips3000) | The Ancient Jar That Warned an Empire | 1080x1920, 30 | 0.9/min (24-28 beats) | 5.92 | 4 | 0.402 | 0.876 | 3.64 | -14.1 |
