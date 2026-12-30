"""SEQ 08, 06:00-07:00, "अँधेरा": the curtain, the falling frame, the broken lens, and three frames of film in a wet hand."""
from scenes.common import *
CAST = ['kesariya', 'tara', 'aapa', 'bunty', 'bhairav', 'rana', 'moh1', 'moh3']; Z = 1.1
def build_set(place):
    P = {}
    if place == 'yard':
        T.courtyard('rain'); rain(P, 800, 17, -13); fm = E.mat('Film_Strip', (.16, .06, .02), .2); fr = E.mat('Film_Frame', (.95, .55, .22), .3, 0, 1.2); ho = E.mat('Film_Hole', (.9, .8, .65), .5, 0, .4)
        group(P, 'bit', [E.box((0, 0, 0), (.6, .22, .012), fm, 0, 0, 'Prop')] + [E.box((-.19 + i * .19, 0, .008), (.16, .13, .008), fr, 0, 0, 'Prop') for i in range(3)] + [E.box((-.26 + i * .065, y, .008), (.03, .02, .008), ho, 0, 0, 'Prop') for i in range(9) for y in (-.09, .09)]); E.light('Hand_Light', (-1, -3, 6), 260, (1, .8, .6), 1.5, aim=(-1, 1.5, 2)); return P
    if place == 'booth':
        T.booth(); gl = E.mat('Glass', (.75, .85, .95), .05, .3); R = random.Random(2); P['bits'] = []
        for i in range(26): group(P, 'g%d' % i, [E.box((0, 0, 0), (R.uniform(.05, .2), .02, R.uniform(.05, .18)), gl, 0, 0, 'Prop')]); P['bits'].append((P['g%d' % i], V((R.uniform(-1.6, 1.6), R.uniform(.6, 3.2), R.uniform(.5, 3.4))), R.uniform(4, 12)))
        return P
    dark = place == 'dark'; T.hall('dark' if dark else 'show', (.95, .8, .6), dark); deed(P); rp = E.mat('Rope', (.5, .4, .25)); group(P, 'rope', [E.cyl((0, 0, -3), (0, 0, 3), .07, rp, 8, 'Prop')]); P['frame'] = pull(frame_pieces(), 'frame', (0, 17.5, 2.0)); cu = E.mat('Curtain', (.36, .008, .018), .8)
    na, nz = 80, 16; vs = [((1.15 + .16 * math.sin(a * 9) + .1 * math.sin(a * 4 + j * .4)) * math.sin(a), -(1.05 + .16 * math.sin(a * 9) + .1 * math.sin(a * 4 + j * .4)) * math.cos(a), -2.7 + 4.5 * j / (nz - 1)) for j in range(nz) for a in [-2.5 + 5.0 * i / (na - 1) for i in range(na)]]
    w = T.mesh(vs, [(j * na + i, j * na + i + 1, (j + 1) * na + i + 1, (j + 1) * na + i) for j in range(nz - 1) for i in range(na - 1)], cu, 'Prop_wrap'); P['wrap'] = w; w.location = (0, 0, -20); st = E.mat('Shutter', (.3, .32, .35), .45, .7); group(P, 'shut', [E.box((0, 0, i * .32), (3.6, .12, .29), st, 0, .03, 'Prop') for i in range(22)])
    if dark: E.light('Stair_Blue', (7, 2, 10), 500, (.5, .65, 1), 3, aim=(13, -4, 3)); E.light('Storm', (3, -4, 11), 420, (.5, .65, 1), 5, aim=(0, 8, 2))
    else: E.light('Rope_Light', (3, -7, 12.5), 620, (1, .82, .62), 2.5, aim=(8.4, -14.6, 10)); E.light('Stage', (-4, 4, 11), 700, (1, .82, .6), 3, aim=(1, 14, 3))
    return P
def tilt(P, a): P['frame'].rotation_euler = (math.radians(a), 0, 0)
BP = V((3.4, 14.3, Z))
def wrap(P, at, yaw, s=1): P['wrap'].location = V(at) + V((0, 0, 3.0)); P['wrap'].rotation_euler = (0, 0, math.radians(yaw)); P['wrap'].scale = (s, 1, 1)
def onstage(t, u, c, P): x = min(1, t / 1.5); q = min(1, max(0, (t - 1.5) / .8)); a = V((-6.5, 3.5, 0)).lerp(V((-3.2, 9.4, 0)), x); put(c['kesariya'], 'Run', (t * 1.3) % 1, at=a, yaw=150, face=MAD) if x < 1 else (leap(c['kesariya'], t - 1.5, (-3.2, 9.4, 0), (-1.6, 13.2, Z), .8, .5, 150) if q < 1 else guard(c['kesariya'], t, (-1.6 + 1.0 * ease((t - 2.4) / 1.4), 13.4, Z), 100)); bh(c['bhairav'], t, BP, -70, armL=((.35, -1.3, 4.2), (1, .3, -.3)), curlL=.7, face={**MAD, 'MouthLaugh': .4}); P['env'].location = hand(c['bhairav'], 'L') + V((0, 0, .25))
def tangle(t, u, c, P):  # he steps aside and lets the speed do the work
    h, v = c['kesariya'], c['bhairav']; sd = ease((t - .9) / .4); r = min(1, max(0, (t - .4) / 1.1)); x = -3.0 + 9.6 * r; hit = 1.5; sw = ease((t - 1.9) / 1.4)
    bh(v, t, BP + V((-.4 * sd, -1.9 * sd, 0)), -70 + 150 * ease((t - 1.2) / .6), armR=(V((-1.0, -.75, 2.95)).lerp(V((-.6, -1.6, 3.6)), sd * (1 - ease((t - 1.8) / .4))), (-1, .4, -.1)), armL=((.35, -1.2, 4.2), (1, .3, -.3)), curlL=.7, look=20 * sd, face={**MAD, 'MouthLaugh': .5 * sd}); P['env'].location = hand(v, 'L') + V((0, 0, .25))
    if t < hit: put(h, 'Run', (t * 1.7) % 1, at=(x, 14.6 + .8 * r, Z), yaw=88, spine=(18, 0, 0), face={**MAD, 'MouthShout': .4}); return
    j = math.sin(t * 9) * (1 - .3 * sw); at = V((8.6 + .2 * j, 15.0, Z)); stand(h, t * 3, at, 88 - 70 * sw + 14 * j, spine=(10 + 5 * j, 6 * j, 0), look=20 * j, armL=((.9, -.9 - .2 * j, 4.4), (1, .3, .2)), armR=((-.9, -.8 + .3 * j, 3.6), (-1, .3, .2)), curl=.9, face={'EyesSqueeze': max(0, 1 - (t - hit) * 1.4), 'BrowAngry': 1, 'MouthFrown': .7}); a = math.radians(88 - 70 * sw + 14 * j); wrap(P, at + V((0, 0, -.35)), 88 - 70 * sw + 14 * j, 1)
def ropes(t, u, c, P): d = max(0, t - 1.3); P['rope'].location = (9.4, -12.2, 10.2 - 7 * d * d - 1.0 * d); stand(c['rana'], t, (8.4, -14.6, 6.85), 178, look=10, nod=8, armL=(V((-.2, -1.2, 4.6)).lerp(V((.9, -.8, 3.6)), ease((t - 1.3) / .3)), (1, .3, -.3)), armR=(V((-.6, -1.2, 4.0)).lerp(V((-.9, -.6, 3.0)), ease((t - 1.3) / .3)), (-1, .3, -.3)), curl=1 - .8 * (t > 1.3), face=MAD); tilt(P, 0)
def crowd2(c, t, at=((-1.2, 8.6), (1.9, 8.2)), **kw): [low(c[n], t + i, (*p, 0), 175 + 10 * i, nod=-24, armL=((.7, -1.0, 4.6), (1, .3, 0)), armR=((-.7, -1.0, 4.8), (-1, .3, 0)), curl=.1, face={**WOW, 'MouthShout': .8}) for i, (n, p) in enumerate(zip(('moh1', 'moh3'), at))]
def falling(t, u, c, P):
    a = 4 * math.sin(t * 9) * min(1, t) if t < 1.6 else 34 * ease((t - 1.6) / 1.7) ** 1.4; tilt(P, a); crowd2(c, t); s = ease((t - .7) / .2); stand(c['tara'], t, (-6.0, 6.4, 0), 128, armR=(V((-.9, -.5, 3)).lerp(V((-.5, -1.7, 4.4)), s), (-1, .3, -.3)), armL=(V((.9, -.5, 3)).lerp(V((.9, -1.0, 4.9)), s), (1, .3, -.3)), curl=.15, face={**WOW, 'MouthShout': .9 * s})
def hold(t, u, c, P):  # lets the envelope go, catches the frame
    h = c['kesariya']; q = min(1, t / .8); L_ = ease((t - 1.0) / .3); j = math.exp(-5 * max(0, t - 1.1)) * math.sin(t * 30) * (t > 1.1); a = 34 + 8 * min(1, t / 1.1) + 1.2 * j + .5 * math.sin(t * 13) * (t > 1.1); tilt(P, a); at = V((5.0, 13.0, Z)).lerp(V((.0, 11.0, 0)), q); crowd2(c, t)
    if q < 1: put(h, 'Run', (t * 1.6) % 1, at=at, yaw=-110, face=WOW)
    else: tr = .02 * math.sin(t * 27); stand(h, t, at, 180, hips=(0, 0, -.35 - .1 * j + tr), nod=-20, spine=(-4, 0, 0), armL=((1.3, -.75, 6.05 + tr), (1, .4, -.2), ((0, -.2, 1), (0, -1, 0))), armR=((-1.3, -.75, 6.05 + tr), (-1, .4, -.2), ((0, -.2, 1), (0, -1, 0))), curl=.1, legL=((1.0, -.6, .46), (.6, -1, 0), (0, 0, 18)), legR=((-1.0, .5, .46), (-.6, -1, 0), (0, 0, -18)), face={'EyesSqueeze': .5, 'BrowAngry': 1, 'MouthShout': .7})
def evac(t, u, c, P):
    tilt(P, 42 + .5 * math.sin(t * 13)); tr = .02 * math.sin(t * 27); stand(c['kesariya'], t, (0, 11.0, 0), 180, hips=(0, 0, -.45 - .1 * u + tr), nod=-16, armL=((1.3, -.75, 5.95 + tr), (1, .4, -.2), ((0, -.2, 1), (0, -1, 0))), armR=((-1.3, -.75, 5.95 + tr), (-1, .4, -.2), ((0, -.2, 1), (0, -1, 0))), curl=.1, legL=((1.0, -.6, .46), (.6, -1, 0), (0, 0, 18)), legR=((-1.0, .5, .46), (-.6, -1, 0), (0, 0, -18)), face={'EyesSqueeze': .6, 'BrowAngry': 1, 'MouthShout': .6})
    g = max(0, t - 1.0); x = min(1, g / 3.6)
    for a, b, p, d, yw in (('tara', 'moh1', (-1.4, 8.4), (-9, -2.5), -74), ('bunty', 'moh3', (1.9, 8.0), (9, -2.5), 74)):
        for n, o in ((b, 0), (a, 1.25)): s = 1 if yw > 0 else -1; put(c[n], 'Run', (t * 1.2 + o) % 1, at=(p[0] + d[0] * x + s * o, p[1] + d[1] * x + .2 * o, 0), yaw=yw, armL=((.9, -1.2, 3.6), (1, .3, 0)), face={**WOW, 'MouthShout': .5}) if g > 0 else stand(c[n], t * 2, (p[0] + s * o, p[1] + .2 * o, 0), yw, spine=(18, 0, 0), face=WOW)
def lens(t, u, c, P):  # one blow of the cane
    h = c['bhairav']; at = V((-1.1, 5.2, 0)); w1 = ease((t - .5) / .6); hit = 1.55; k = ease((t - 1.35) / .2); r = ease((t - 2.8) / .8); bh(h, t, at, -75, spine=(-8 * w1 + 20 * k * (1 - r), 0, 0), chest=(0, 0, 20 * w1 - 40 * k * (1 - r)), armR=(V((-.9, -.8, 3.4)).lerp(V((-1.3, .1, 5.4)), w1).lerp(V((-.3, -1.55, 4.0)), k).lerp(V((-1.0, -.75, 2.95)), r), (-1, .4, -.1), ((.2, -1 + 1.0 * r, .5 - 1.5 * r), (.3, -.3, .8))), face=MAD); d = t - hit
    for o, v, s in P['bits']:
        if d > 0: p = V((-4, 7.5, 4.2)) + V((v.x * d, -v.y * d, v.z * d - 5 * d * d)); p.z = max(.03, p.z); o.location = p; o.rotation_euler = (s * min(d, 1.2), s * .7 * min(d, 1.2), 0)
    f = bpy.data.objects.get('Projector'); f and setattr(f.data, 'energy', 260 if d < 0 else 260 * max(0, 1 - d * 3) * (1 if int(t * 20) % 2 else .3)); f = bpy.data.objects.get('Table_Lamp'); f and setattr(f.data, 'energy', 520 if d < 0 else 170)
def threat(t, u, c, P): tilt(P, 42); v = c['bhairav']; g = ease((t - 4.0) / .5); bh(v, t, (-7.6, 9.4, 0), 28, look=-6, nod=6, armL=((1.05, -1.3, 3.75 + .04 * math.sin(t * 2)), (1, .3, -.4)), curlL=.6, armR=(V((-1.0, -.75, 2.95)), (-1, .4, -.1), ((.1, 0, -1), (.3, -1, 0))), face={'BrowAngry': .7, 'EyesAngry': .4, 'MouthLaugh': .35}); P['env'].location = hand(v, 'L') + V((0, -.08, .3)); P['env'].rotation_euler = (.1, 0, .3); stand(c['kesariya'], t, (0, 11.0, 0), 180, hips=(0, 0, -.5), nod=-10, armL=((1.3, -.75, 5.9), (1, .4, -.2), ((0, -.2, 1), (0, -1, 0))), armR=((-1.3, -.75, 5.9), (-1, .4, -.2), ((0, -.2, 1), (0, -1, 0))), curl=.1)
def shutter(t, u, c, P): d = ease((t - 1.0) / .45); P['shut'].location = (13.4, -2.6, 7.2 - 7.1 * d + .1 * math.exp(-6 * max(0, t - 1.45)) * abs(math.sin(t * 30)) * (t > 1.45)); h = c['rana']; stand(h, t, (13.4, -4.0, .56), 0, nod=-6 + 10 * d, armL=(V((.6, -.9, 6.0)).lerp(V((.6, -.9, 2.4)), d), (1, .3, 0)), armR=(V((-.6, -.9, 6.0)).lerp(V((-.6, -.9, 2.4)), d), (-1, .3, 0)), curl=.9, face=MAD); tilt(P, 42)
KY, AY = V((-1.4, 2.4, 0)), V((.9, 2.7, 0))
def palm(t, u, c, P, m=0):
    pour(P, t + 9 * m); h = c['kesariya']; T0 = t + (0, 4, 9)[m]; o = ease((T0 - 1.0) / 1.6); w = KY + V((.1, -1.25, 2.35)); low(h, T0 * .6, KY, 4, nod=26 if m < 2 else 18, look=0 if m != 1 else 14 * ease((t - .4) / .8), spaceR='root', spaceL='root', armR=(local(h, KY, 4, w), (-1, .2, -.4), ((.6, -.7, .15), (0, .1, 1))), curlR=1 - .92 * o, armL=((.75, -.75, 1.5), (1, .3, 0)), face={'EyesSad': .55, 'BrowSad': 1, 'MouthFrown': .7, 'Tear': .7 * (m > 0)})
    if o > .3: P['bit'].location = w + V((.12, -.3, .24)); P['bit'].rotation_euler = (.85, 0, .2)
    if m == 2: x = ease((t - .2) / 2.2); low(c['aapa'], T0, AY + V((.9 * (1 - x), .4 * (1 - x), 0)), -26, look=-10, nod=12, hips=(0, 0, -1.42 * x), armR=(V((-.8, -.5, 2.0)).lerp(V((-1.55, -.55, 3.0)), ease((t - 2.4) / .8)), (-1, .3, 0)), curl=.25, face={'BrowSad': .9, 'EyesSad': .4, 'MouthFrown': .3})
pm = lambda m: lambda t, u, c, P: palm(t, u, c, P, m)
SHOTS = [
    Shot('on_stage', 4, onstage, lambda t, u: (V((-2.0 + 1.0 * u, -.6 + 1.5 * u, 6.0)), V((.4, 13.4, 4.4)), 33), place='hall'),
    Shot('tangle', 6, tangle, lambda t, u: (V((1.6 + 2.0 * u, 3.4, 5.6)), V((4.6 + 1.6 * u, 14.6, 4.5)), 31), hits=(1.5,), place='hall'),
    Shot('rope', 3, ropes, lambda t, u: (V((4.2, -5.6, 9.6)), V((8.6, -14, 10.4)), 34), place='hall'),
    Shot('falling', 4, falling, lambda t, u: (V((-6.6, -2.4, 5.6)), V((-1.0, 11.5, 4.9)), 26), [('tara', 'नीचे देख', .8, 1.7)], place='hall'),
    Shot('hold', 7, hold, lambda t, u: (V((9.8 - 1.2 * u, 3.6, 4.6)), V((.2, 11.2, 4.4)), 29), hits=(1.1,), place='hall'),
    Shot('evacuate', 6, evac, lambda t, u: (V((0, -5.6 + .8 * u, 6.8)), V((0, 10.5, 3.6)), 27), place='hall'),
    Shot('lens', 5, lens, lambda t, u: (V((-5.4 + .4 * u, -5.6, 5.2)), V((-2.3, 5.2, 4.9)), 36), hits=(1.55,), place='booth'),
    Shot('threat', 8, threat, lambda t, u: (V((-6.0, .4 + .7 * u, 3.8)), V((-6.9, 9.6, 5.3)), 38), [('bhairav', 'सुबह तक काग़ज़ भी सूख जाएगा', .8, 3.4), ('bhairav', 'फिर एक माचिस काफ़ी है', 4.6, 7.0)], place='dark'),
    Shot('shutter', 3, shutter, lambda t, u: (V((6.6, 5.6, 4.2)), V((13.0, -3.0, 4.0)), 34), hits=(1.45,), place='dark'),
    Shot('fist_opens', 4, pm(0), lambda t, u: (V((-.9, -3.2 + .6 * u, 4.2 - .2 * u)), V((-1.35, 1.6, 2.45)), 46 + 8 * u), place='yard'),
    Shot('two_seconds', 5, pm(1), lambda t, u: (V((1.4, -3.8 + .4 * u, 3.0)), V((-1.35, 2.2, 3.2)), 50), [('kesariya', 'बस दो सेकंड मिले थे आपा', .6, 2.3), ('kesariya', 'आवाज़ भी ठीक से नहीं सुनी', 2.8, 4.6)], place='yard'),
    Shot('only_rain', 5, pm(2), lambda t, u: (V((-.4, -8.0 - 1.6 * u, 4.2 + .8 * u)), V((-.2, 2.6, 3.0)), 36), place='yard'),
]
