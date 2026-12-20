"""Music bed and sound effects for the Llívia sample, made in code (numpy only), mixed with the voice.

python3 tools/sound.py  ->  assets/mix.wav (48 kHz stereo, -14 LUFS), assets/stems/*.wav
A playful pizzicato bed (like the blueprint's bed, loud under every line), a baroque harpsichord layer once we are
in 1659, a stop-time hit on the TOWN stamp, and an effect on every visible action.
"""
import os, subprocess, numpy as np

SR = 48000
DUR = 56.2
OFF = 10.9  # the second narration starts here
N = int(SR * DUR)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(11)


def tt(n): return np.arange(n) / SR


def fir_lowpass(fc, taps=255):
    m = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * fc / SR * m) * np.blackman(taps)
    return h / h.sum()


def lowpass(x, fc, taps=255): return np.convolve(x, fir_lowpass(fc, taps), mode="same")
def highpass(x, fc, taps=255): return x - lowpass(x, fc, taps)
def bandpass(x, lo, hi, taps=255): return lowpass(x, hi, taps) - lowpass(x, lo, taps)


def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig))
    buf[max(0, i):j] += sig[max(0, -i):j - i] * gain


def env_exp(n, decay, attack=0.002):
    t = tt(n)
    return np.clip(t / attack, 0, 1) * np.exp(-t / decay)


def ks(freq, dur, bright=0.5, decay=0.996):
    """Karplus-Strong plucked string."""
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    buf = lowpass(np.concatenate([buf, buf, buf]), 2000 + 9000 * bright, 31)[p:2 * p]
    out = np.zeros(n)
    for i in range(n):
        v = buf[i % p]
        out[i] = v
        buf[i % p] = decay * 0.5 * (v + buf[(i + 1) % p])
    return out * env_exp(n, dur * 0.6, 0.001)


def harpsi(freq, dur=0.5):
    """A bright, short pluck with a second string a hair sharp: reads as harpsichord."""
    a = ks(freq, dur, 0.95, 0.993)
    b = ks(freq * 2.003, dur * 0.7, 0.95, 0.99)
    a[: len(b)] += 0.6 * b
    return a * 0.6


def note(name):
    names = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((names[pitch] + 12 * (octave + 1) - 69) / 12)


# ---------------------------------------------------------------- music
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
music = np.zeros(N)
CHORDS = [("D2", ["D4", "F#4", "A4", "D5"]), ("G2", ["D4", "G4", "B4", "D5"]), ("A2", ["C#4", "E4", "A4", "C#5"]),
          ("D2", ["D4", "F#4", "A4", "D5"]), ("B1", ["D4", "F#4", "B4", "D5"]), ("G2", ["D4", "G4", "B4", "D5"]),
          ("A2", ["C#4", "E4", "G4", "A4"]), ("D2", ["D4", "F#4", "A4", "D5"])]
ARP = [0, 1, 2, 3, 2, 1, 2, 1]


def woodblock(gain=1.0, f=1250):
    n = int(0.09 * SR); t = tt(n)
    s = np.sin(2 * np.pi * f * t) * env_exp(n, 0.018) + 0.4 * np.sin(2 * np.pi * f * 1.52 * t) * env_exp(n, 0.01)
    return s * gain


def shaker(gain=1.0):
    n = int(0.06 * SR)
    return highpass(rng.normal(0, 1, n), 6000, 63) * env_exp(n, 0.012, 0.006) * gain


STOP0, STOP1 = 8.6, 9.14  # stop-time around the TOWN stamp


def in_stop(t): return STOP0 <= t < STOP1


bar = 0
t = 0.0
while t < 55.2:
    root, tones = CHORDS[bar % len(CHORDS)]
    for b in range(4):
        tb = t + b * BEAT
        if tb >= 55.2 or in_stop(tb): continue
        if b in (0, 2):
            place(music, ks(note(root) * (1.5 if b == 2 else 1), 0.5, 0.3, 0.994), tb, 0.95)
        if b in (1, 3):
            place(music, woodblock(0.28), tb)
        for e in range(2):
            te = tb + e * BEAT / 2
            if te >= 55.2 or in_stop(te): continue
            k = (b * 2 + e) % 8
            place(music, ks(note(tones[ARP[k]]), 0.28, 0.55, 0.993), te, 0.3)
            place(music, shaker(0.08), te + BEAT / 4)
            if te >= 2.62:  # 1659: the harpsichord joins, doubling the line an octave up on sixteenths
                place(music, harpsi(note(tones[ARP[k]]) * 2, 0.35), te, 0.12)
                place(music, harpsi(note(tones[ARP[(k + 2) % 8]]) * 2, 0.3), te + BEAT / 4, 0.08)
    bar += 1
    t += BAR

# a stab as France agrees, and the button at the very end
for nm in ["D2", "A2", "D4", "F#4", "A4"]:
    place(music, ks(note(nm), 0.9, 0.6, 0.996), 10.32, 0.25)
for nm in ["D2", "A2", "D4", "F#4", "A4", "D5", "F#5"]:
    place(music, ks(note(nm), 1.2, 0.6, 0.996), 55.3, 0.35)
place(music, harpsi(note("D6"), 1.0), 55.3, 0.2)
place(music, woodblock(0.4, 900), 55.3)

# ---------------------------------------------------------------- effects
sfx = np.zeros(N)


def noise_sweep(dur, lo0, hi0, lo1, hi1, steps=12):
    n = int(dur * SR)
    out = np.zeros(n)
    x = rng.normal(0, 1, n + 2000)
    seg = n // steps
    for k in range(steps):
        f = k / max(1, steps - 1)
        lo, hi = lo0 + (lo1 - lo0) * f, hi0 + (hi1 - hi0) * f
        a, b = max(0, k * seg - seg // 2), min(n, (k + 1) * seg + seg // 2)
        chunk = bandpass(x[a:b + 255], lo, hi, 127)[: b - a]
        out[a:b] += chunk * np.hanning(b - a)
    return out


def whoosh(dur, up=True, gain=1.0):
    s = noise_sweep(dur, 300, 900, 1800, 5000) if up else noise_sweep(dur, 1800, 5000, 300, 900)
    return s * np.sin(np.linspace(0, np.pi, len(s))) ** 1.5 * gain


def bloop(f0=380, f1=980, dur=0.09, gain=1.0):
    n = int(dur * SR); t = tt(n)
    f = f0 + (f1 - f0) * (t / dur) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, dur * 0.5, 0.003) * gain


def thud(f=80, decay=0.08, gain=1.0):
    n = int(0.3 * SR); t = tt(n)
    s = np.sin(2 * np.pi * f * t) * env_exp(n, decay)
    s += lowpass(rng.normal(0, 1, n), 900, 63) * env_exp(n, 0.014) * 0.7
    return s * gain


def wood_thock(gain=1.0):
    n = int(0.16 * SR)
    s = bandpass(rng.normal(0, 1, n), 500, 2400, 127) * env_exp(n, 0.02)
    s += np.sin(2 * np.pi * 210 * tt(n)) * env_exp(n, 0.04) * 0.8
    return s * gain


def scribble(dur, gain=1.0, rate=14):
    n = int(dur * SR); t = tt(n)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * rate * t) ** 2
    return bandpass(rng.normal(0, 1, n), 1800, 6500, 127) * am * np.sin(np.linspace(0, np.pi, n)) * gain


def flap(gain=1.0):
    n = int(0.25 * SR)
    s = np.zeros(n)
    for k in range(3):
        b = bandpass(rng.normal(0, 1, int(0.05 * SR)), 300, 2200, 63) * np.hanning(int(0.05 * SR))
        place(s, b, k * 0.06)
    return s * gain


def ding(f=1568, gain=1.0, dur=0.9):
    n = int(dur * SR); t = tt(n)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (dur * d)) for m, a, d in [(1, 1, 0.4), (2.76, 0.4, 0.15), (5.4, 0.2, 0.07)])
    return s * env_exp(n, 10, 0.001) * gain


def click(f=2400, gain=1.0):
    n = int(0.03 * SR)
    return bandpass(rng.normal(0, 1, n), f * 0.6, f * 1.6, 63) * env_exp(n, 0.006) * gain


def chirp(gain=1.0):
    n = int(0.12 * SR); t = tt(n)
    f = 3200 + 1800 * np.sin(np.pi * t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12) * gain


def slide_whistle(f0, f1, dur, gain=1.0):
    n = int(dur * SR); t = tt(n)
    f = f0 + (f1 - f0) * np.sin(np.pi / 2 * t / dur)
    vib = 1 + 0.01 * np.sin(2 * np.pi * 6 * t)
    s = np.sin(2 * np.pi * np.cumsum(f * vib) / SR)
    return s * np.sin(np.linspace(0, np.pi, n)) ** 0.8 * gain


place(sfx, bloop(420, 1000, 0.1, 0.5), 0.12)                    # the badge pops in
place(sfx, flap(0.4), 0.02); place(sfx, flap(0.35), 0.4)       # the local waves his flag
place(sfx, bloop(600, 1000, 0.06, 0.3), 0.78)                    # he points
place(sfx, slide_whistle(700, 300, 0.36, 0.14), 1.12)            # and hops away
place(sfx, bloop(700, 1200, 0.06, 0.25), 0.3)                    # the arrow
place(sfx, flap(0.6), 0.3)                                       # the flag runs up
place(sfx, wood_thock(0.8), 0.86)                                # the sign lands
place(sfx, scribble(0.42, 0.35, 18), 1.2)                        # the border is drawn round the town
place(sfx, bloop(500, 900, 0.07, 0.4), 1.24)                     # the eyes
place(sfx, bloop(560, 700, 0.05, 0.25), 1.62)                    # they look left
place(sfx, bloop(560, 700, 0.05, 0.25), 1.98)                    # and right
for i in range(10):                                              # French flags pop up all round
    place(sfx, bloop(500 + 40 * i, 900 + 60 * i, 0.06, 0.28), 1.6 + i * 0.05)
place(sfx, whoosh(0.36, True, 0.7), 2.25)                        # into the badge
place(sfx, whoosh(0.4, False, 0.45), 2.62)                       # out into the hall
place(sfx, thud(70, 0.1, 0.9), 3.0)                              # 1659 stamps down
import re
FLIPS = [float(x) for x in re.search(r"const flips = \[([^\]]*)\]", open(os.path.join(ROOT, "compositions/hall.html")).read()).group(1).split(",")]
place(sfx, flap(0.45), 4.32)                                     # the map slides across the table
place(sfx, whoosh(0.32, True, 0.6), 4.52)                        # dive into the map
for i, t0 in enumerate(FLIPS):                                   # 33 villages turn French as the border sweeps
    place(sfx, bloop(520 + 9 * i, 760 + 14 * i, 0.05, 0.22), t0)
place(sfx, scribble(0.35, 0.4, 22), 5.3)                         # the ring round Llívia
place(sfx, bloop(450, 900, 0.08, 0.35), 5.6)                     # its name
place(sfx, whoosh(0.26, False, 0.5), 6.1)                        # back out of the map
place(sfx, ding(1568, 0.35), 5.06)                               # 33
place(sfx, ding(2093, 0.4, 0.7), 6.3)                            # the finger goes up
place(sfx, whoosh(0.24, True, 0.5), 6.7)                         # he snatches Llívia back
place(sfx, bloop(400, 800, 0.08, 0.35), 6.94)
place(sfx, wood_thock(0.6), 6.95)                                # the sign
place(sfx, flap(0.35), 7.2)                                      # the paper tag swings in
place(sfx, scribble(0.12, 0.6, 30), 7.62)                        # the cross
place(sfx, scribble(0.12, 0.6, 30), 7.78)
place(sfx, thud(55, 0.14, 1.2), 8.66)                            # TOWN
place(sfx, bandpass(rng.normal(0, 1, int(0.08 * SR)), 2000, 7000, 63) * env_exp(int(0.08 * SR), 0.02) * 0.5, 8.67)
place(sfx, whoosh(0.28, True, 0.55), 9.13)                       # whip to France
place(sfx, slide_whistle(520, 880, 0.3, 0.16), 9.33)             # the shrug
place(sfx, bloop(450, 950, 0.09, 0.4), 9.86)                     # "Oui."

# ---- the second half (part2 times + OFF)
def P(t): return OFF + t
for i in range(9): place(sfx, bloop(500 + 40 * i, 900 + 60 * i, 0.05, 0.2), P(3.38 + i * 0.03))   # the flags bounce
place(sfx, bloop(400, 800, 0.08, 0.4), P(4.46))                    # the little car
place(sfx, bloop(600, 1100, 0.07, 0.35), P(5.85))                  # "?"
for k in range(2): place(sfx, bloop(700, 700, 0.09, 0.3), P(6.3 + k * 0.16))   # beep beep
place(sfx, wood_thock(0.6), P(6.4))
place(sfx, scribble(1.4, 0.3, 12), P(7.1))                          # the road draws itself
place(sfx, bloop(500, 1000, 0.07, 0.35), P(9.36))
place(sfx, wood_thock(0.7), P(11.66))
place(sfx, thud(70, 0.1, 0.9), P(12.97))                           # 300 YEARS
place(sfx, lowpass(rng.normal(0, 1, int(3.6 * SR)), 260, 127) * 1.4 * np.clip(np.sin(np.linspace(0, np.pi, int(3.6 * SR))) * 3, 0, 1), P(13.9))  # the car putters along
place(sfx, wood_thock(0.7), P(16.94))
place(sfx, bloop(450, 900, 0.08, 0.35), P(17.8))                   # the checkpoint
place(sfx, thud(70, 0.1, 0.9), P(19.37))                           # 1995
place(sfx, slide_whistle(400, 900, 0.3, 0.12), P(21.0))            # the barrier lifts
place(sfx, lowpass(rng.normal(0, 1, int(0.5 * SR)), 1400, 127) * env_exp(int(0.5 * SR), 0.15) * 1.2, P(22.5))   # poof
place(sfx, whoosh(0.5, True, 0.5), P(22.65))
place(sfx, whoosh(0.32, True, 0.6), P(22.93))                      # into the badge
for k in range(8): place(sfx, chirp(0.08), P(23.4 + k * 0.6))       # birds in the street
place(sfx, bloop(500, 900, 0.08, 0.35), P(24.85))                  # the mayor
place(sfx, ding(1760, 0.3, 0.7), P(26.65))                         # FARMÀCIA
place(sfx, flap(0.35), P(28.15))                                   # MUSEUM
place(sfx, whoosh(0.4, False, 0.45), P(28.78))                     # the map
place(sfx, whoosh(1.4, True, 0.25), P(29.45))
place(sfx, bloop(380, 760, 0.09, 0.45), P(30.95))                  # the pin
place(sfx, whoosh(0.42, True, 0.55), P(31.12))
place(sfx, bloop(500, 900, 0.07, 0.3), P(31.6)); place(sfx, wood_thock(0.6), P(32.95))
place(sfx, bloop(450, 850, 0.08, 0.3), P(34.5))
for t in (35.2, 35.9, 37.55, 39.12, 41.7, 42.3, 42.9, 43.5, 44.1, 44.7):   # the flag flips
    place(sfx, noise_sweep(0.12, 1500, 4000, 3000, 8000, 6) * np.hanning(int(0.12 * SR)) * 0.7, P(t))
for i in range(12): place(sfx, click(2600, 0.3), P(36.5 + i * 0.12))  # calendar pages
place(sfx, bloop(500, 900, 0.08, 0.35), P(40.45)); place(sfx, bloop(560, 980, 0.08, 0.35), P(40.95))
place(sfx, thud(70, 0.1, 0.9), P(43.5))                            # SINCE 1659

# ---------------------------------------------------------------- voice and mix
voice = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "assets/voice.m4a"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True).stdout
voice = np.frombuffer(voice, np.float32).astype(float)
vbuf = np.zeros(N)
vbuf[: min(N, len(voice))] = voice[:N]
voice2 = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "assets/voice2.m4a"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
place(vbuf, np.frombuffer(voice2, np.float32).astype(float), OFF)

env = np.sqrt(np.convolve(vbuf ** 2, np.ones(2400) / 2400, mode="same"))
duck = 1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")
mix = vbuf * 1.0 + music * 0.32 * duck + sfx * 0.55
mix /= max(1e-9, np.abs(mix).max()) / 0.9

os.makedirs(os.path.join(ROOT, "assets/stems"), exist_ok=True)


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", path], input=pcm, check=True)


write(os.path.join(ROOT, "assets/stems/music.wav"), music / max(1e-9, np.abs(music).max()) * 0.9)
write(os.path.join(ROOT, "assets/stems/sfx.wav"), sfx / max(1e-9, np.abs(sfx).max()) * 0.9)
raw = os.path.join(ROOT, "assets/stems/mix_raw.wav")
write(raw, mix)
norm = os.path.join(ROOT, "assets/stems/mix_norm.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "pan=stereo|c0=c0|c1=c0,loudnorm=I=-14:TP=-1.0:LRA=7", "-ar", str(SR), norm], check=True)
out = subprocess.run(["ffmpeg", "-v", "info", "-i", norm, "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
got = float([l for l in out.splitlines() if "Input Integrated" in l][0].split()[2])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", norm, "-af", f"volume={-14.0 - got:.2f}dB,alimiter=limit=0.84:level=false", "-ar", str(SR),
                os.path.join(ROOT, "assets/mix.wav")], check=True)
print("wrote assets/mix.wav")
