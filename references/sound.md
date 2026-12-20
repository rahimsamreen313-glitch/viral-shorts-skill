# Voice, captions and sound

## Voice
- Engines: flow_narrate (Kokoro, free, local, default; or Google AI Studio). Audition the opening line in the
  three voices that best fit the reference (pace and accent from the study), report each take's length against
  the reference's words per second, and let the user pick by ear. Speed is set on the take, not by stretching.
- Record the whole script with the chosen voice. Long scripts may come back as two takes; keep the offsets.
- Countryball/mascot voices: a Kokoro voice pitched up (ffmpeg asetrate=48000*1.5,atempo=1/1.5 style; measured the
  blueprint's ball voice at ~286 Hz). Check each line with the transcript (a pitched "...wait" was heard as "Awake").

## Words and captions
1. flow_transcribe the narration -> word times. Put them on the film's clock (add each take's offset).
2. Show the user the words with likely mishearings fixed (names especially). Wait for OK.
3. Write assets/words.json ([{text,start,end}], note the word key is `"text"`) and a captions spec; build with
   `python3 <skill>/scripts/captions.py <film> <film>/captions.json` (style "build" = HeyHistorically word-by-word
   one line; "twoline" = onca's white lead-in + big coloured key phrase; Ricks Clips = single-line centered white bold
   with black outline and drop shadow in sentence case around ~70% down). Automatic grouping strips trailing quotes
   before punctuation checks so quoted exclamations (like `"Fire!"`) split cleanly onto their own card. Match the
   reference's position and size, but keep readable at a glance on a phone.
4. Channels without captions (MrSpherical): date/name labels in code instead; no captions.

## Music and effects (free, in code)
Write the film's sound.py with the library: `sys.path.insert(0, "<skill>/scripts"); from sfx import *` (note `samples(dur)` returns an `int`, so initialize buffers with `np.zeros(samples(dur))`).
- A bed under every second if the reference has one (measure the level between sentences; HeyHistorically's gaps
  sit 1-5 dB under speech): pick a tempo/key/instrument that fits (pizzicato/harpsichord for history, a ~133 BPM
  beat for onca-like stories, cumbia for Latin America...). ks()/harpsi() pluck notes, woodblock()/shaker() keep
  time, note("D4") gives a frequency.
- An effect on every visible action, on its frame: whoosh (camera moves, transitions), bloop (pops, eyes), thud
  (stamps, landings), wood_thock (signs), scribble (drawing lines), flap (flags), ding (reveals), click (counters),
  chirp, slide_whistle (falls, hops).
- master(voice, music, fx, "assets/mix.wav") ducks the bed under the voice and lands on -14 LUFS stereo.
- Full working example: references/examples/llivia_sound.py.
