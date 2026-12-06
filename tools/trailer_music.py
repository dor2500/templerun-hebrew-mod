"""Original trailer music, synthesized from scratch with numpy (no samples).

    python tools/trailer_music.py out.wav [seconds]

128 BPM: a rising whoosh into a big hit, then driving drums, an A-minor bass
riff and a simple lead, and a final hit with a long tail.
"""
import sys
import wave
import numpy as np

SR = 44100
BPM = 128
BEAT = 60 / BPM


def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / d)
    return e


def kick(n=int(0.4 * SR)):
    t = np.arange(n) / SR
    f = 50 + 120 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.18)


def snare(n=int(0.25 * SR), rng=np.random.default_rng(1)):
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * env(n, 0.001, 0.08)


def hat(n=int(0.06 * SR), rng=np.random.default_rng(2)):
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))          # crude high-pass
    return x * env(n, 0.0005, 0.02) * 0.5


def saw(freq, n):
    t = np.arange(n) / SR
    return 2 * ((t * freq) % 1) - 1


def note(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def lowpass(x, k=0.15):
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def place(buf, sig, t):
    i = int(t * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


def make(seconds=38.0):
    n = int(seconds * SR)
    drums = np.zeros(n)
    bass = np.zeros(n)
    lead = np.zeros(n)
    fx = np.zeros(n)
    rng = np.random.default_rng(5)

    intro = 3.0
    # riser: filtered noise sweeping up
    m = int(intro * SR)
    noise = rng.standard_normal(m)
    sweep = np.linspace(0.01, 0.6, m)
    r = np.zeros(m)
    acc = 0.0
    for i in range(m):
        acc += sweep[i] * (noise[i] - acc)
        r[i] = acc
    place(fx, r * np.linspace(0, 0.9, m) ** 2, 0)
    # big hit at the end of the intro
    hit = kick(int(1.5 * SR)) * 1.2
    hit += lowpass(rng.standard_normal(int(1.5 * SR)), 0.05) * env(int(1.5 * SR), 0.002, 0.6) * 0.8
    place(fx, hit, intro)

    riff = [57, 57, 60, 57, 64, 57, 62, 60]          # A minor, eighth notes
    melody = [69, 72, 76, 74, 72, 69, 67, 69]          # one note per beat
    t = intro
    end = seconds - 4.0
    bar = 0
    while t < end:
        for b in range(4):
            bt = t + b * BEAT
            if bt >= end:
                break
            place(drums, kick(), bt)
            if b in (1, 3):
                place(drums, snare(), bt)
            for h in (0, 0.5):
                place(drums, hat() * (1.0 if h else 0.6), bt + h * BEAT)
            for e in (0, 1):
                k = riff[(b * 2 + e) % len(riff)]
                nn = int(BEAT / 2 * SR)
                s = lowpass(saw(note(k - 12), nn), 0.12) * env(nn, 0.003, 0.18)
                place(bass, s, bt + e * BEAT / 2)
            if bar % 2 == 1 or bar > 4:
                k = melody[(bar * 4 + b) % len(melody)]
                nn = int(BEAT * 0.9 * SR)
                tt = np.arange(nn) / SR
                s = (np.sin(2 * np.pi * note(k) * tt) + 0.3 * np.sin(2 * np.pi * note(k) * 2 * tt)) * env(nn, 0.01, 0.35)
                place(lead, s, bt)
        t += 4 * BEAT
        bar += 1
    # final hit with a long tail
    tail = int(4 * SR)
    fin = kick(tail) * 1.2 + lowpass(rng.standard_normal(tail), 0.04) * env(tail, 0.002, 1.2) * 0.9
    tt = np.arange(tail) / SR
    fin += sum(np.sin(2 * np.pi * note(k) * tt) for k in (45, 57, 60, 64)) * env(tail, 0.01, 1.5) * 0.25
    place(fx, fin, end)

    mix = drums * 0.55 + bass * 0.45 + lead * 0.22 + fx * 0.6
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.89
    # fade out the last half second
    k = int(0.5 * SR)
    mix[-k:] *= np.linspace(1, 0, k)
    return mix


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    st = np.stack([pcm, pcm], -1).reshape(-1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())


if __name__ == '__main__':
    out = sys.argv[1]
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 38.0
    write(out, make(secs))
    print('music:', out, secs, 's')
