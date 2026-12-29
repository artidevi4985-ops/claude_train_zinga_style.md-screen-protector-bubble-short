"""Draft sound for the whole film: scratch voices (Piper), synthesised music and effects. No outside samples.
  python sound.py <dir with timeline.json> <voices dir> <out.wav>
The Piper voices pratham and priyamvada are CC BY-NC-SA: for the draft only, never for a monetised upload."""
import sys, os, json, math, subprocess, wave
import numpy as np
SR = 44100; D, VO, OUT = sys.argv[1:4]; T = json.load(open(os.path.join(D, 'timeline.json'))); END = T[-1]['start'] + T[-1]['secs']; N = int((END + .5) * SR); R = np.random.default_rng(7)
voice, music, fx = (np.zeros((N, 2), 'f') for _ in range(3))
def add(bus, x, t, g=1., pan=0.):
    i = int(t * SR); 
    if i >= N or i + len(x) <= 0: return
    x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]; bus[i:i + len(x), 0] += x * g * math.cos((pan + 1) * math.pi / 4) * 1.41; bus[i:i + len(x), 1] += x * g * math.sin((pan + 1) * math.pi / 4) * 1.41
tt = lambda s: np.arange(int(s * SR), dtype='f') / SR
def lp(x, f): # one-pole smoothing done in the frequency domain
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 4), len(x)).astype('f')
def hp(x, f): return x - lp(x, f)
noise = lambda s: R.normal(0, 1, int(s * SR)).astype('f')
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---- voices
CAST = dict(kesariya=('rohan', -2, 1.0), tara=('priyamvada', .6, .94), bhairav=('pratham', -5, 1.12), rana=('pratham', -2.4, 1.0), bunty=('rohan', 3.2, .92), aapa=('priyamvada', -3, 1.1), pita=('pratham', .5, 1.05), moh1=('rohan', .5, 1), moh2=('pratham', 1.5, 1), moh3=('priyamvada', 2, 1), moh4=('rohan', 6, .95))
LOADED = {}
def say(who, text, slot, path):
    v, p, sc = CAST[who]; raw = path + '.raw.wav'
    if os.path.exists(path): w = wave.open(path); return np.frombuffer(w.readframes(w.getnframes()), 'i2').astype('f') / 32768   # delete v_*.wav to record again
    from piper import PiperVoice, SynthesisConfig
    if v not in LOADED: LOADED[v] = PiperVoice.load(os.path.join(VO, v + '.onnx'))
    with wave.open(raw, 'wb') as f: LOADED[v].synthesize_wav(text, f, syn_config=SynthesisConfig(length_scale=sc))
    w = wave.open(raw); L = w.getnframes() / w.getframerate(); sp = min(1.45, max(1, L / (slot + .3))); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', raw, '-af', f'silenceremove=start_periods=1:start_threshold=-45dB,rubberband=pitch={2 ** (p / 12):.4f}:tempo={sp:.3f}:formant=shifted,highpass=f=80,acompressor=threshold=-20dB:ratio=3:makeup=2,loudnorm=I=-17:TP=-2,aresample=44100', '-ac', '1', path], check=True)
    w = wave.open(path); return np.frombuffer(w.readframes(w.getnframes()), 'i2').astype('f') / 32768
duck = np.zeros(N, 'f'); k = 0; long_ = []
for s in T:
    for who, text, a, b in s['lines']:
        k += 1; p = os.path.join(D, 'v_%03d_%s.wav' % (k, who)); x = say(who, text, b - a, p); g = .45 if who.startswith('moh') else 1.
        if s['look'] == 'old': x = hp(lp(x, 3200), 350) * 1.5
        add(voice, x, a, g); i, j = int((a - .15) * SR), int((a + len(x) / SR + .2) * SR); duck[max(0, i):j] = 1
        if len(x) / SR > b - a + .6: long_.append((text, round(len(x) / SR, 2), round(b - a, 2)))
print('voices', k, 'too long for their slot:', long_)
# ---- instruments
def pluck(m, s=1.6, b=.5): t = tt(s); f = hz(m); return sum(np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t * (2.2 + 1.5 * h * (1 - b))) / h ** 1.1 for h in range(1, 9)).astype('f') * np.minimum(1, t * 400) * .3
def flute(m, s): t = tt(s); f = hz(m); v = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 1.5); ph = 2 * np.pi * np.cumsum(f * v) / SR; e = np.minimum(1, t * 7) * np.minimum(1, (s - t) * 6); return ((np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph) + .02 * lp(noise(s)[:len(t)], 4000)) * e * .22).astype('f')
def pad(ms, s): t = tt(s); e = np.minimum(1, t / 1.2) * np.minimum(1, (s - t) / 1.2); return sum(np.sin(2 * np.pi * hz(m) * d * t + q) / h for m in ms for d, h, q in ((1, 1, 0), (1.004, 1.2, 1), (2.002, 3, 2), (.5, 2, 0))).astype('f') * e * .055
def bass(m, s=.4): t = tt(s); return (np.tanh(2.2 * np.sin(2 * np.pi * hz(m) * t) + .6 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 5) * .4).astype('f')
def dhol(v=1): t = tt(.5); return (np.sin(2 * np.pi * (62 * t + 5.5 * (1 - np.exp(-t * 22)))) * np.exp(-t * 8) * .9 + lp(noise(.5), 1800) * np.exp(-t * 60) * .35).astype('f') * v
def tak(v=1): t = tt(.16); return (hp(noise(.16), 1500) * np.exp(-t * 45) * .22 + np.sin(2 * np.pi * 410 * t) * np.exp(-t * 40) * .3).astype('f') * v
def hat(v=1): t = tt(.07); return (hp(noise(.07), 6500) * np.exp(-t * 70) * .13).astype('f') * v
def brass(ms, s): t = tt(s); e = np.minimum(1, t * 25) * np.exp(-t * 1.6) * np.minimum(1, (s - t) * 10); return sum(np.tanh(1.6 * sum(np.sin(2 * np.pi * hz(m) * h * t) / h for h in range(1, 7))) for m in ms).astype('f') * e * .11
RAAG = [62, 64, 66, 69, 71, 74, 76, 78, 81]; MIN = [62, 65, 67, 68, 69, 72, 74, 77, 79]
def score(style, a, b):  # fills film time a..b
    L = b - a; g = np.random.default_rng(int(a * 10) + 3); t = 0.
    if style == 'warm':
        while t < L - 1: add(music, pad([50, 57, 62, 66] if int(t / 6) % 2 == 0 else [50, 55, 59, 62], min(7.2, L - t + .5)), a + t, .8); t += 6
        t = .4; i = 4
        while t < L - 1: i = int(np.clip(i + g.integers(-2, 3), 0, 8)); add(music, pluck(RAAG[i]), a + t, .55, g.uniform(-.4, .4)); t += g.choice([.5, .5, 1., 1.5])
    if style == 'sad':
        while t < L - 1: add(music, pad([50, 57, 62, 65] if int(t / 7) % 2 == 0 else [46, 53, 58, 62], min(8.2, L - t + .5)), a + t, .7); t += 7
        t = 1.0; i = 5
        while t < L - 2: i = int(np.clip(i + g.integers(-2, 2), 1, 8)); s_ = float(g.choice([1.2, 1.8, 2.4])); s_ = min(s_, L - t); add(music, flute(MIN[i], s_), a + t, .5); i = 5 if i <= 1 else i; t += s_ * .95 + g.choice([0, .6])
    if style == 'comic':
        B = .3; n = int(L / B); pat = [0, None, 2, None, 3, 2, None, 1]
        for i in range(n):
            if i % 4 == 0: add(music, bass(38 + (7 if i % 8 else 0), .22), a + i * B, .7)
            p = pat[i % 8]; p is not None and add(music, pluck(RAAG[p + (i // 8 % 3)] , .28, .2), a + i * B, .7, .2); i % 2 and add(music, hat(), a + i * B, .8)
    if style in ('action', 'epic'):
        B = 60 / 138 / 2; n = int(L / B); dp = [1, 0, 0, .7, 0, 0, 1, 0, .8, 0, .6, 0, 1, 0, .5, .6]; tp = [0, 0, .7, 0, 1, 0, 0, .6, 0, .7, 0, 0, 1, 0, .8, 0]; ro = [38, 38, 41, 36]
        for i in range(n):
            q = i % 16; bar = i // 16; w = .75 if bar % 4 == 3 else 1
            if dp[q]: add(music, dhol(dp[q]), a + i * B, .62 * w)
            if tp[q]: add(music, tak(tp[q]), a + i * B, .7, .25)
            add(music, hat(1 if i % 2 else .5), a + i * B, .8, -.3); q % 2 == 0 and add(music, bass(ro[bar % 4] + (12 if q in (6, 14) else 0), .2), a + i * B, .5)
            if q == 0 and bar % 2 == 0: add(music, brass([ro[bar % 4] + 24, ro[bar % 4] + 31] + ([ro[bar % 4] + 36] if style == 'epic' else []), 1.3), a + i * B, .55)
            if style == 'epic' and q in (0, 3, 6, 10, 12): add(music, pluck(MIN[[0, 2, 4, 5, 4][(0, 3, 6, 10, 12).index(q)] + (bar % 3)], .5, .6), a + i * B, .5)
    if style == 'tense':
        while t < L - .5: add(music, pad([38, 45, 50, 51], min(6.2, L - t + .4)), a + t, 1.0); t += 5
        for i in range(int(L / 1.0)): add(music, dhol(.5), a + i, .5); add(music, dhol(.3), a + i + .22, .5)
    if style == 'grand':
        ch = [[50, 57, 62, 66], [55, 59, 62, 67], [57, 61, 64, 69], [50, 57, 62, 69]]; i = 0
        while t < L - .6: add(music, pad(ch[i % 4], min(3.4, L - t + .3)), a + t, 1.0); add(music, dhol(.6), a + t, .5); [add(music, pluck(ch[i % 4][q % 4] + 12, 1.2), a + t + q * .375, .5, .3 * (-1) ** q) for q in range(8) if t + q * .375 < L - .3]; t += 3; i += 1
at = {(s['seq'], s['name']): s for s in T}; sa = lambda q, n: at[(q, n)]['start']; q0 = lambda q: next(s['start'] for s in T if s['seq'] == q)
for st, a, b in (('action', q0(1), sa(1, 'hanging')), ('comic', sa(1, 'tara'), q0(2)), ('warm', q0(2), q0(3)), ('comic', q0(3), sa(3, 'blocked')), ('comic', sa(3, 'stand_up') + .2, sa(3, 'rana')), ('tense', sa(3, 'rana'), sa(4, 'entry')), ('tense', sa(4, 'entry') + 1, q0(5)), ('action', q0(5), sa(5, 'seat_break') + 2.0), ('action', sa(5, 'shoulder'), sa(5, 'tickets')), ('comic', sa(5, 'tickets'), sa(5, 'swing')), ('action', sa(5, 'swing'), sa(5, 'side_wide')), ('comic', sa(5, 'side_wide') + 1.5, q0(6)),
        ('action', q0(6), sa(6, 'glove_ac')), ('tense', sa(6, 'glove_ac'), sa(6, 'tell')), ('epic', sa(6, 'tell'), sa(6, 'wrist')), ('sad', sa(6, 'wrist'), q0(7)), ('warm', q0(7), sa(7, 'same_sun')), ('tense', sa(7, 'same_sun'), q0(8)), ('epic', q0(8), sa(8, 'lens') + 1.5), ('tense', sa(8, 'threat'), sa(8, 'fist_opens')), ('sad', sa(9, 'question'), sa(9, 'sheets')), ('warm', sa(9, 'sheets'), sa(9, 'three_beats')), ('epic', q0(10), sa(10, 'lighter')), ('tense', sa(10, 'lighter'), sa(10, 'cane_lock')), ('epic', sa(10, 'cane_lock'), sa(10, 'one_shoulder') + .5), ('grand', sa(10, 'stops') + .8, sa(11, 'tick')), ('grand', sa(11, 'sit_with_me'), q0(12)), ('comic', q0(12), sa(12, 'nobody')), ('comic', sa(12, 'floor') + .8, sa(12, 'bunty'))):
    score(st, a, b)
# ---- effects
def boom(v=1): t = tt(.9); return ((np.sin(2 * np.pi * (48 * t + 7 * (1 - np.exp(-t * 18)))) * np.exp(-t * 6) + lp(noise(.9), 900) * np.exp(-t * 22) * 1.3 + hp(noise(.9), 2500) * np.exp(-t * 70) * .3) * .8 * v).astype('f')
def whoosh(s=.35): t = tt(s); return (hp(lp(noise(s), 2600), 350) * np.sin(np.pi * t / s) ** 2 * .7).astype('f')
def metal(fs, s=1.2, v=.3): t = tt(s); return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (3 + i * 1.5)) for i, f in enumerate(fs)) * v / len(fs) * 2).astype('f')
def wood(): t = tt(.35); return ((np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) + noise(.35) * np.exp(-t * 55) * .7) * .8).astype('f')
def glass(): x = np.zeros(int(1.6 * SR), 'f'); [x.__setitem__(slice(i, i + len(m)), x[i:i + len(m)] + m) for _ in range(28) for i, m in [(int(abs(R.normal(0, .25)) * SR), metal([R.uniform(2200, 7500), R.uniform(3000, 9000)], .22, .22))] if i + len(m) < len(x)]; return x
def bed(kind, a, b):
    s = b - a; e = np.minimum(1, np.minimum(tt(s) * 4, (s - tt(s)) * 4)); x = noise(s)[:len(e)]
    if kind == 'rain': add(fx, (hp(x, 900) * .05 + lp(x, 500) * .1) * e, a, .8); [add(fx, metal([R.uniform(900, 2600)], .04, .06), a + R.uniform(0, s), 1, R.uniform(-.8, .8)) for _ in range(int(s * 14))]
    if kind == 'projector': n = np.zeros(len(e), 'f'); c = tak(.35); [n.__setitem__(slice(i, i + len(c)), n[i:i + len(c)] + c) for i in range(0, len(n) - len(c), int(SR / 12))]; add(fx, (n * .35 + lp(x, 260) * .06) * e, a)
    if kind == 'city': add(fx, lp(x, 300) * .09 * e, a)
    if kind == 'crowd': m = hp(lp(x, 900), 250); add(fx, m * (.06 + .03 * np.sin(2 * np.pi * .7 * tt(s)[:len(e)])) * e, a)
for s in T:
    a, b, q, n, pl = s['start'], s['start'] + s['secs'], s['seq'], s['name'], s['place']
    wet = (q == 6 and pl == 'wet') or (q in (8, 9) and pl in ('yard', 'dark')) or q == 10
    wet and bed('rain', a, b); (pl == 'booth' or s['look'] == 'old' or n == 'tick') and not (q == 8) and bed('projector', a, b); (q == 1 or pl in ('roof', 'dry')) and not wet and bed('city', a, b); q in (3, 12) and pl in ('hall', 'show') and bed('crowd', a, b)
    for h in s['hits']: add(fx, whoosh(), h - .3, .6); add(fx, boom(), h, .9)
A = lambda q, n, dt, x, g=1.: add(fx, x, sa(q, n) + dt, g)
A(1, 'can_rolls', 0, lp(noise(2.1), 700) * .22 * (1 + .6 * np.sin(2 * np.pi * 5 * tt(2.1)))); A(1, 'can_rolls', 2.1, whoosh(.6)); A(1, 'empty', .55, metal([1250, 1890, 3100]), 1.2); A(2, 'open', .7, wood(), .5); A(2, 'open', 1.6, metal([620, 940], .6)); A(2, 'open', 3.9, metal([2400, 3700], .8)); A(3, 'scrape', 2.0, lp(noise(.5), 1400) * .5)
for h in (0, .9): A(3, 'blows', 4.0 + h * .3, metal([520, 830, 1300], .5), .5)
A(4, 'entry', .5, wood(), 1.); A(5, 'seat_break', 2.0, wood(), 1.3); A(5, 'tickets', 2.2, hp(noise(.3), 2500) * .3 * np.linspace(1, 0, int(.3 * SR))); A(6, 'rana_looks', 1.0, metal([310, 470, 760, 1210], 1.4), 1.2); A(6, 'glove_ac', .3, hp(noise(3.2), 3000) * .07 * (1 + np.sin(2 * np.pi * 3 * tt(3.2)))); A(6, 'glove_falls', .75, metal([700, 1130, 1900], 1.0), 1.); A(7, 'smash', 1.83, wood(), 1.4); A(8, 'rope', 1.3, whoosh(.9), 1.); A(8, 'falling', 1.6, lp(noise(2.2), 350) * .32 * np.linspace(0, 1, int(2.2 * SR)) ** 2); A(8, 'lens', 1.55, glass(), 1.3); A(8, 'lens', 1.8, (np.sin(2 * np.pi * np.cumsum(np.linspace(140, 25, int(2.8 * SR))) / SR) * np.linspace(.25, 0, int(2.8 * SR))).astype('f')); A(8, 'shutter', 1.0, metal([240, 390, 610], .8), 1.4)
for h in (1.0, 1.7, 2.4): A(9, 'three_beats', h, dhol(1.), 1.6)
for h in (1.2, 1.9, 2.6): A(10, 'lighter', h, metal([3100, 4700], .07), .8)
A(10, 'key_toss', .7, metal([2900, 4300], .9), .7); A(10, 'cane_lock', 2.65, hp(noise(.5), 700) * .4 * np.exp(-tt(.5) * 9)); A(10, 'shove', 2.65, metal([170, 260, 410], 1.), 1.2); [A(11, 'alone', d, hat(3), 1.) for d in (.6, 1.1, 1.3, 2.2, 2.9)]; A(12, 'hair', .6, whoosh(.8), .6)
# ---- mix
def room(x, d=.09, g=.16): y = x.copy(); [y.__iadd__(np.vstack([np.zeros((int(d * i * SR), 2), 'f'), x[:len(x) - int(d * i * SR)]]) * g ** i * 1.4) for i in (1, 2, 3)]; return y
n_ = int(.25 * SR); c_ = np.cumsum(np.pad(duck.astype('d'), (n_, n_))); dk = ((c_[n_:-n_] - c_[:-2 * n_]) / n_).astype('f')[:, None]; dk = np.clip(dk, 0, 1); m = music * (1 - .62 * dk) * .5 + room(voice) * .95 + fx * (1 - .25 * dk) * .75; fade = np.clip((END - np.arange(N) / SR) * 3, 0, 1)[:, None]; m = np.tanh(m * 1.1) * .92 * fade
W = wave.open(OUT, 'w'); W.setnchannels(2); W.setsampwidth(2); W.setframerate(SR); W.writeframes((m[:int(END * SR)] * 32767).astype('<i2').tobytes()); W.close(); print('mixed', END, 's, peak', float(np.abs(m).max()))
