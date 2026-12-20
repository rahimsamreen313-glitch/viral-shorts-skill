"""Sound library for the shorts: a music bed, effects and the final mix, all made in code (numpy only, free).

Use it from a per-film sound.py:
    import sys; sys.path.insert(0, "<skill>/scripts"); from sfx import *
    N = samples(DUR); music = np.zeros(N); fx = np.zeros(N)
    place(fx, whoosh(0.36, True, 0.7), 2.25)          # one effect on every visible action, on its frame
    ...build a bed with ks()/harpsi()/woodblock()/shaker() on a BPM grid (see references/sound.md)...
    master("assets/voice.wav", music, fx, "assets/mix.wav")   # ducks the bed under the voice, -14 LUFS stereo
"""
import os, subprocess
import numpy as np

SR = 48000
rng = np.random.default_rng(11)


def samples(dur): return int(SR * dur)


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


def woodblock(gain=1.0, f=1250):
    n = int(0.09 * SR); t = tt(n)
    s = np.sin(2 * np.pi * f * t) * env_exp(n, 0.018) + 0.4 * np.sin(2 * np.pi * f * 1.52 * t) * env_exp(n, 0.01)
    return s * gain


def shaker(gain=1.0):
    n = int(0.06 * SR)
    return highpass(rng.normal(0, 1, n), 6000, 63) * env_exp(n, 0.012, 0.006) * gain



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


def load(path, dur=None):
    """Any audio file as mono float at SR."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    if dur is not None:
        out = np.zeros(samples(dur)); out[: min(len(out), len(x))] = x[: len(out)]; return out
    return x


def write(path, x, stereo=False):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-"] + (["-ac", "2"] if stereo else []) + [path],
                   input=pcm, check=True)


def master(voice, music, fx, out, music_gain=0.32, fx_gain=0.55, lufs=-14.0):
    """Mix voice (path or array), music and effects; duck the music under the voice; land on -14 LUFS, peak <= -1.4 dB.
    The mix is written in stereo from the start: a mono file played on both channels came out 3 dB too loud once."""
    v = load(voice, len(music) / SR) if isinstance(voice, str) else voice
    env = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, mode="same"))
    duck = 1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")
    mix = v + music * music_gain * duck + fx * fx_gain
    mix /= max(1e-9, np.abs(mix).max()) / 0.9
    d = os.path.dirname(out) or "."
    raw, norm = os.path.join(d, "_mix_raw.wav"), os.path.join(d, "_mix_norm.wav")
    write(raw, mix)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"pan=stereo|c0=c0|c1=c0,loudnorm=I={lufs}:TP=-1.0:LRA=7", "-ar", str(SR), norm], check=True)
    rep = subprocess.run(["ffmpeg", "-v", "info", "-i", norm, "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
    got = float([l for l in rep.splitlines() if "Input Integrated" in l][0].split()[2])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", norm, "-af", f"volume={lufs - got:.2f}dB,alimiter=limit=0.84:level=false", "-ar", str(SR), out], check=True)
    os.remove(raw); os.remove(norm)
    return out
