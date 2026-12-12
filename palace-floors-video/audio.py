"""Synthesizes the 10 s soundtrack: tanpura-like drone, transition whooshes,
and clicks synced to the animation (sync.json from render.js)."""
import json, sys, wave
import numpy as np

SR = 48000
DUR = 10.0
sync = json.load(open(sys.argv[1]))
out = sys.argv[2]
N = int(SR * DUR)
t = np.arange(N) / SR
rs = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[: j - i] * gain
    L[i:j] += s * (1 - pan) ** .5 * .9
    R[i:j] += s * (1 + pan) ** .5 * .9

# --- drone: Sa (C#3 ~138.6 Hz) and Pa, soft harmonics ---
sa = 138.59
drone = np.zeros(N)
for f, a in [(sa / 2, .5), (sa, .35), (sa * 1.5, .18), (sa * 2, .12), (sa * 3, .05)]:
    drone += a * np.sin(2 * np.pi * f * t + rs.random() * 6) * (1 + .15 * np.sin(2 * np.pi * .3 * t + rs.random() * 6))
env = np.clip(t / 1.2, 0, 1) * np.clip((DUR - t) / .6, 0, 1)
L += drone * env * .16; R += drone * env * .16

# --- tanpura plucks: Pa, Sa', Sa', Sa cycle ---
def pluck(f, dur=1.6):
    n = int(SR * dur); tt = np.arange(n) / SR
    s = np.zeros(n)
    for h in range(1, 12):
        s += (1 / h ** 1.1) * np.sin(2 * np.pi * f * h * tt * (1 + .0008 * h)) * np.exp(-tt * (1.5 + h * .35))
    s *= np.minimum(tt / .004, 1)
    return s / 3
cycle = [sa * 1.5 / 2, sa, sa, sa / 2]
k = 0; tp = .2
while tp < DUR - .8:
    add(pluck(cycle[k % 4]), tp, .5, pan=(-.3, .2, .3, -.2)[k % 4]); k += 1; tp += .65

# --- whoosh for paper transitions ---
def whoosh(d=.55):
    n = int(SR * d); x = rs.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((np.log(fr + 1) - np.log(1800)) ** 2) / 1.2)
    y = np.fft.irfft(X, n); tt = np.arange(n) / n
    y *= np.sin(np.pi * tt) ** 2
    return y / np.abs(y).max()
for ts in (2.6, 5.2, 7.8):
    add(whoosh(), ts - .1, .45, pan=.4)
    add(whoosh(.35), ts + .05, .25, pan=-.4)

# --- clicks ---
def click(f=1900, d=.09, noise=.3):
    n = int(SR * d); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 60) + noise * rs.standard_normal(n) * np.exp(-tt * 250)
    return s
def thud(f=90, d=.25):
    n = int(SR * d); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt * (1 - tt)) * np.exp(-tt * 18)

add(thud(), .27, .7); add(thud(70), .55, .6)               # title lines
add(click(2600, .06, .5), 1.0, .35)                         # highlighter
for i, lt in enumerate(sync['PETAL_LAND']):                 # stones set in marble
    add(click(1500 + 120 * i, .1, .25), 2.6 + lt, .45, pan=(-1) ** i * .3)
add(thud(120, .2), 2.6 + 1.6, .5)
for h in range(sync['HOPS']):                                # pachisi pieces
    add(click(900, .06, .6), 5.2 + sync['HOP_START'] + (h + 1) * sync['HOP_DT'] - .05, .3)
# polishing scrape (8.25 - 9.65)
n = int(SR * 1.4); x = rs.standard_normal(n); tt = np.arange(n) / SR
X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-((fr - 3500) / 1500) ** 2)
scr = np.fft.irfft(X, n); scr = scr / np.abs(scr).max() * (.5 + .5 * np.abs(np.sin(2 * np.pi * 3.0 * tt))) * np.sin(np.pi * tt / 1.4)
add(scr, 8.25, .12)
add(thud(60, .5), 9.0, .9); add(click(3200, .2, .1), 9.18, .3)   # end strip

mix = np.stack([L, R], 1)
mix *= .89 / np.abs(mix).max()
pcm = (mix * 32767).astype('<i2')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', out)
