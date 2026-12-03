"""Synthesises the ad's sound bed (all original): low wooden knocks for each problem tile, bright ticks as each flips to its solution,
a heavier thud for the package card, a soft whoosh for the headline, a chime on the CTA,
over a quiet warm pad. Writes out/sfx.wav. Timings mirror scene.html."""
import os
import wave
import numpy as np

SR = 44100
DUR = 10.0
TILE_LAND = [0.55, 1.0, 1.43, 1.85, 2.26, 2.66]
CARD_LAND = 3.55
FLIPS = [4.55 + 0.17 * k + 0.16 for k in range(6)]
HEADLINE = 3.75
CTA = 6.2

t = np.arange(int(SR * DUR)) / SR
mix = np.zeros((2, t.size))
rng = np.random.default_rng(7)


def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    n = min(sig.size, t.size - i)
    l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
    mix[0, i:i + n] += sig[:n] * gain * l
    mix[1, i:i + n] += sig[:n] * gain * r


def env(n, attack, decay):
    x = np.arange(n) / SR
    return np.minimum(x / attack, 1.0) * np.exp(-x / decay)


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for k, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[k] = acc
    return y


def tock(pitch):
    n = int(0.35 * SR)
    x = np.arange(n) / SR
    body = (np.sin(2 * np.pi * pitch * x) + 0.45 * np.sin(2 * np.pi * pitch * 2.71 * x)) * env(n, 0.001, 0.045)
    click = lowpass(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.008) * 1.8
    return body + click


def thud():
    n = int(0.8 * SR)
    x = np.arange(n) / SR
    f = 70 + 60 * np.exp(-x / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.16)
    knock = tock(330) [:n] if n <= tock(330).size else np.pad(tock(330), (0, n - tock(330).size))
    return body * 1.2 + knock * 0.6


def whoosh(length=0.9):
    n = int(length * SR)
    x = np.linspace(0, 1, n)
    shape = np.sin(np.pi * x) ** 2
    return lowpass(rng.standard_normal(n), 1400) * shape * 0.9


def chime():
    n = int(2.2 * SR)
    x = np.arange(n) / SR
    s = np.zeros(n)
    for f, g, d in [(1318.5, 1.0, 0.9), (1975.5, 0.5, 0.6), (2637.0, 0.25, 0.35)]:
        s += g * np.sin(2 * np.pi * f * x) * env(n, 0.003, d)
    return s


# warm pad: Dmaj9-ish, slow swell
pad = np.zeros(t.size)
for f, g in [(146.83, 1.0), (220.0, 0.7), (277.18, 0.5), (329.63, 0.45), (440.0, 0.25)]:
    pad += g * np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * 0.21 * t))
pad *= np.clip(t / 1.2, 0, 1) * np.clip((DUR - t) / 0.8, 0, 1)
pad *= 0.6 + 0.4 * np.clip((t - CARD_LAND) / 0.6, 0, 1)   # opens up once it balances
mix += 0.035 * pad

for k, T in enumerate(TILE_LAND):
    place(tock(300 + 25 * k), T, gain=0.6, pan=-0.35)
place(thud(), CARD_LAND, gain=0.75, pan=0.3)
place(whoosh(), HEADLINE - 0.15, gain=0.12)
place(chime(), CTA + 0.05, gain=0.10, pan=0.1)
for k, T in enumerate(FLIPS):
    place(tock(880 + 110 * k) * 0.8, T, gain=0.35, pan=-0.3)

mix /= np.max(np.abs(mix)) / 0.85
pcm = (mix.T * 32767).astype('<i2')
os.makedirs(os.path.join(os.path.dirname(__file__), 'out'), exist_ok=True)
with wave.open(os.path.join(os.path.dirname(__file__), 'out', 'sfx.wav'), 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('wrote out/sfx.wav')
