"""Builds sfx_mix.wav (35 s, 48 kHz stereo) from scratch with numpy. No samples, no speech.
Times match the event table E in index.html."""
import sys, wave
import numpy as np
SR, DUR = 48000, 35.0
rng = np.random.default_rng(7)
dry = np.zeros((int(SR * DUR), 2)); wet = np.zeros_like(dry); music = np.zeros_like(dry)
T = lambda d: np.arange(int(d * SR)) / SR
def env(n, a=.005, r=.05):
    e = np.ones(n); a, r = min(n, int(a * SR)), min(n, int(r * SR))
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def add(x, t, g=1, pan=0, rev=.15, bus=None):
    i = int(t * SR); x = x[:max(0, len(dry) - i)]; s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * g * 1.414
    (dry if bus is None else bus)[i:i + len(x)] += s; wet[i:i + len(x)] += s * rev
def curve(d, pts): return np.interp(np.linspace(0, 1, int(d * SR)), *zip(*pts))
def osc(f, shape='sin'):
    p = np.cumsum(f) / SR
    return np.sin(2 * np.pi * p) if shape == 'sin' else 2 * (p % 1) - 1
def band(x, f, bw):  # resonator with moving centre
    f = np.broadcast_to(f, x.shape); y = np.zeros_like(x); r = np.exp(-np.pi * bw / SR); c = 2 * r * np.cos(2 * np.pi * f / SR); a = b = 0.
    for i in range(len(x)): v = (1 - r) * x[i] + c[i] * a - r * r * b; y[i] = v; b, a = a, v
    return y
norm = lambda x: x / (np.abs(x).max() + 1e-9)
def voice(d, pitch, forms, breath=.05, vib=0, a=.03, r=.08):  # forms: 3 formant curves
    f = curve(d, pitch) * (1 + vib * np.sin(2 * np.pi * 7 * T(d))); n = len(f)
    src = osc(f, 'saw') * .8 + rng.normal(0, 1, n) * breath
    return norm(sum(g * norm(band(src, curve(d, fm), bw)) for fm, g, bw in zip(forms, (1, .6, .25), (110, 140, 200)))) * env(n, a, r)
def noise(d, f, bw, a=.01, r=.1): n = rng.normal(0, 1, int(d * SR)); return norm(band(n, curve(d, f), bw)) * env(len(n), a, r)
const = lambda v: [(0, v), (1, v)]
def pop(p=1): d = .13; return osc(curve(d, [(0, 380 * p), (.3, 1300 * p), (1, 1700 * p)])) * np.exp(-T(d) * 32) + .5 * noise(d, const(2600), 900, .001) * np.exp(-T(d) * 70)
def blip(p): d = .12; return osc(curve(d, [(0, 500 * p), (1, 1150 * p)])) * np.exp(-T(d) * 26)
def bell(f, d=1.2, k=4): t = T(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)) * np.exp(-t * k) * env(len(t), .002, .05)
def marimba(f): t = T(.45); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * np.exp(-t * 9) * env(len(t), .003, .05)
def rub(d, f0, f1, j=.05):
    n = int(d * SR); w = np.interp(np.arange(n), np.arange(0, n + 900, 900), rng.normal(0, j, len(np.arange(0, n + 900, 900))))
    f = curve(d, [(0, f0), (1, f1)]) * (1 + w); return norm(osc(f) + .4 * osc(f * 2.02) + .2 * osc(f * 3.01)) * (.6 + .4 * np.sin(2 * np.pi * 23 * T(d))) * env(n, .02, .04)
def thud(f=120, d=.25): return osc(curve(d, [(0, f), (1, f * .45)])) * np.exp(-T(d) * 16)
def boing(d=.6, f=190): t = T(d); return norm(osc(f * (1 + .55 * np.exp(-t * 3) * np.sin(2 * np.pi * 13 * t)), 'saw') * .3 + osc(f * 2 * (1 + .55 * np.exp(-t * 3) * np.sin(2 * np.pi * 13 * t)))) * np.exp(-t * 5) * env(len(t))
AH, OO, UH, EE = (const(950), const(1500), const(3000)), (const(430), const(950), const(2700)), (const(650), const(1250), const(2700)), (const(400), const(2500), const(3300))
MM = (const(300), const(1100), const(2400))

# B01
add(noise(.8, [(0, 2500), (1, 700)], 500, .1, .1), .1, .22)
add(bell(2350, .7, 9), .9, .4); add(bell(3520, .5, 13), .9, .22); add(thud(210, .12), .9, .45)
for i, t in enumerate([1.0, 1.15, 1.3, 1.45, 1.6]): add(blip(1 + .13 * i), t, .42, [-.4, .4, -.4, .4, 0][i])
add(noise(.42, [(0, 900), (.6, 2300), (1, 2600)], 450, .16, .05), 1.8, .45); add(voice(.34, [(0, 420), (1, 760)], AH, .35, a=.1), 1.88, .33)
# B02
add(noise(.3, [(0, 700), (1, 2200)], 600, .1, .15), 5.9, .16, .3)
add(voice(.42, [(0, 235), (.4, 260), (1, 190)], UH, .15), 6.5, .42); add(voice(.55, [(0, 250), (.6, 300), (1, 215)], UH, .18), 7.5, .42)
for t, d, a, b in [(6.55, .4, 720, 980), (7.05, .38, 820, 1120), (7.55, .7, 900, 1650)]: add(rub(d, a, b), t, .2, .25)
add(pop(1), 8.3, .8, .25)
add(voice(.4, [(0, 620), (.5, 1150), (1, 980)], EE, .08), 9.3, .32); add(osc(curve(1.3, [(0, 420), (.5, 640), (1, 1250)]) * (1 + .06 * np.sin(2 * np.pi * 9 * T(1.3)))) * env(int(1.3 * SR), .05, .1), 9.4, .13, -.3); add(blip(1.6), 10.75, .35)
# B03
add(noise(.3, [(0, 600), (1, 2600)], 600, .15, .05), 14.2, .25); add(thud(170, .14), 14.5, .7); add(noise(.07, const(1900), 1500, .001, .05), 14.5, .6)
add(pop(1.15), 14.53, .65, -.4); add(boing(), 14.62, .33, .3)
add(voice(1.0, [(0, 560), (.3, 640), (1, 430)], EE, .1, .05, .08, .25), 15.5, .24); add(voice(.35, [(0, 520), (.3, 700), (1, 560)], AH, .12), 17.0, .36)
add(voice(.8, [(0, 600), (.25, 690), (1, 420)], EE, .1, .06, .08, .25), 19.7, .22); add(voice(.38, [(0, 540), (.3, 760), (1, 600)], AH, .12), 18.55, .36)
for t, p in [(17.1, .5), (18.55, .4), (19.05, -.4)]: add(boing(.45, 230), t, .22, p)
for i, t in enumerate([15.1, 15.35, 16.85, 17.0, 17.55, 18.4, 18.6, 18.95, 19.2]): add(rub(.13, 900 + 70 * i, 1300 + 60 * i), t, .15, (-1) ** i * .4)
# B04
add(noise(.8, [(0, 500), (.7, 1900), (1, 900)], 450, .2, .2), 21.05, .3, .6); add(rub(.25, 1500, 1000), 21.65, .15, .5)
add(voice(.72, [(0, 480), (.45, 900), (1, 700)], ([(0, 380), (1, 480)], [(0, 750), (1, 1000)], const(2700)), .05, .015, .05, .15), 22.05, .5, .4)
add(osc(curve(.5, [(0, 300), (1, 1100)])) * env(int(.5 * SR), .02, .2), 23.27, .2, .2)
add(noise(2.4, [(0, 700), (.5, 1700), (1, 3000)], 700, .3, .3), 23.8, .42, 0, .25); add(osc(curve(2.35, [(0, 520), (1, 1560)])) * env(int(2.35 * SR), .3, .3), 23.8, .07, 0, .4)
add(pop(1), 24.9, .6, -.2); add(pop(1.25), 24.98, .6, .1); add(pop(1.5), 26.1, .75, .3)
for i in range(4): add(pop(1.6 + .2 * i), 26.2 + .07 * i, .16, .3)
add(thud(150, .15), 26.9, .5, .4); add(bell(1568, .8, 6), 26.95, .16)
# B05
for i, f in enumerate([1046.5, 1318.5, 1568, 2093]): add(bell(f, 2.4, 2), 29.6 + .07 * i, .24, (i - 1.5) * .25, .5)
add(voice(.24, [(0, 330), (1, 300)], MM, .02, 0, .04, .06), 30.35, .4); add(voice(.36, [(0, 350), (.5, 450), (1, 400)], MM, .02, 0, .04, .12), 30.63, .42)
add(noise(.9, [(0, 1700), (1, 700)], 500, .2, .5), 32.0, .22); add(voice(.75, [(0, 430), (1, 260)], AH, .3, 0, .15, .35), 32.0, .15)
for i, t in enumerate([29.9, 30.9, 31.9, 32.7]): add(bell(3136 + 260 * i, .6, 8), t, .08, (-1) ** i * .5, .5)
for f in (523.3, 659.3, 784, 1046.5): add(bell(f, 1.7, 3), 33.3, .2, 0, .4)
add(thud(130, .3), 33.3, .35)

# light marimba bed, 120 bpm; follows the mood of each beat
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bed(t0, t1, notes, step, g):
    t, i = t0, 0
    while t < t1 - .01:
        n = notes[i % len(notes)]
        if n: add(marimba(hz(n)), t, g, ((i % 3) - 1) * .3, .1, music)
        t += step; i += 1
bed(0, .9, [72, 76, 79, 84], .25, .16)
bed(2.5, 8.1, [60, 0, 63, 0, 67, 0, 63, 0], .25, .15); bed(8.75, 14.25, [60, 63, 0, 66, 0, 63, 67, 0], .25, .15)
bed(15, 21, [72, 71, 72, 75, 74, 73, 72, 69], .125, .1); bed(15, 21, [48, 0, 54, 0], .25, .17)
bed(22, 29.5, [60, 67, 72, 76, 65, 69, 72, 77], .25, .15); bed(22, 29.5, [48, 0, 55, 0, 53, 0, 60, 0], .25, .17)
bed(29.5, 33.2, [72, 76, 79, 84, 83, 79, 76, 74], .25, .13); bed(29.5, 33.2, [48, 0, 55, 0], .25, .16)

k = int(.7 * SR); ir = rng.normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / SR * 8)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))  # short room
n = len(dry) + k; room = np.fft.irfft(np.fft.rfft(wet, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:len(dry)]
mix = np.tanh((dry + room * .8 + music) * 1.15); mix *= .89 / np.abs(mix).max(); mix[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None]
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'sfx_mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('sfx_mix.wav written, 35.0 s')
