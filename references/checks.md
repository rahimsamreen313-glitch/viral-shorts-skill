# Checks before showing anything

Run on the rendered MP4. Fix, re-render, re-run. Show the user only a film that passes.

    npx --yes hyperframes@0.7.109 check --json                 # 0 errors before rendering
    npx --yes hyperframes@0.7.109 render --fps 60 --quality high --output renders/<name>-vN.mp4   (24 fps for 24 fps refs)
    python3 <skill>/scripts/review.py renders/<name>-vN.mp4 <film>/review --film film.json
    python3 <skill>/scripts/edges.py renders/<name>-vN.mp4            # 0 edge problems (pure-black bands)
    python3 <skill>/scripts/study.py renders/<name>-vN.mp4 <film>/study/ours   # numbers next to the reference's
    python3 <skill>/scripts/verify_benchmark.py --ours renders/<name>-vN.mp4 --benchmark <film>/study/benchmark.json  # MUST exit 0
    ffprobe ... duration                                             # equals the narration's length

At most two renders at once. If a render dies, delete its renders/.<name>.hf-transaction-* and work-* folders
and render again on its own.

For 3D/Blender routes (B / B2): before launching multi-minute full-frame renders, render a 2 to 3 keyframe-per-shot dry-run contact-sheet audit (~35 frames at low samples) and inspect every shot for camera lens occlusion, desk/prop clipping, and hat or edge margin grazes.

## Look at every sheet (review/whole.jpg and every shot_*.jpg) for:

Characters
- [ ] Every head sits cleanly outside/on top of its collar (no neck post, no gap, no tied-in chin seam); faces have exactly one mouth, two eyes, brows.
- [ ] Cast members have distinct, varied hairstyles (never cloned across characters).
- [ ] Arms attach at the shoulders, never cross a face, never vanish behind a head or furniture.
- [ ] Hands are visible and doing the action the words say; held things sit in the hand, right way up.
- [ ] The character who acts is in front (z); nobody's face is hidden by another's head.
- [ ] Expressions change on the right words; blinks happen; nobody is frozen for more than ~1 s.

Places and props
- [ ] Cars and walkers stay on the road/floor line, tilted to its slope; what blocks a road crosses it.
- [ ] Props that leave the story leave the frame; nothing sits half off an edge.
- [ ] Map subjects stand on their own regions; no two subjects or labels overlap at any beat.

Frame
- [ ] Frame 0 is the hook pose, not a rest pose.
- [ ] No face under the caption band; nothing important outside 60-1020 x 120-1800.
- [ ] The tightest moment of every camera push still frames the subject.
- [ ] No black edges (edges.py), no text from the image model that should not be there.

Sound and captions
- [ ] -14 LUFS (+-0.5), peak <= -1 dB, stereo. Music under the words like the reference; an effect on visible actions.
- [ ] Captions are the approved words, land on time, split quoted exclamations cleanly (e.g., `"Fire!"`), never overlap each other, and never cover a face.

Against the reference (study.json of both)
- [ ] Motion and still % at least as good as the reference's (or say plainly where not).
- [ ] Saturation and outline density within ~0.05 of the reference's; texture noted.
- [ ] Put one frame of each next to each other and look: would a viewer think it's the same channel?

## Deliver

- Phone copy (< 30 MB): `ffmpeg -i vN.mp4 -c:v libx264 -preset medium -crf 26 -r 30 -c:a aac -b:a 160k -movflags +faststart` (for 70s+ 1080x1920 30fps cel-shaded renders that exceed 30 MB, cap bitrate with `-crf 24 -maxrate 2900k -bufsize 5800k -b:a 128k`).
- Copy the phone copy and the reference into the session's working folder (the app can only open files there),
  give clickable links, keep earlier versions, and say what still falls short in one or two lines.
- Log every decision and fix in the film's DECISIONS.md as you go (it becomes the video script later).

## Added after the first live run
- Per-shot motion and still % (24 fps frame differences, each shot's window): no shot far below the blueprint.
- Print every act whose time is < 0 or past its shot's end: must be none.
- Tightest frame of every shot: nothing important cut by the camera's push AND drift (bubbles, faces, counters).
