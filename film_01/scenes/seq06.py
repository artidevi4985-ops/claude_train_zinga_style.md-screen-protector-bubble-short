"""SEQ 06, 04:00-05:15, "दो की जोड़ी": wall kick, rain, the shoulder tell, the pair move against Rana, and the shoelace."""
from scenes.common import *
from scenes import seq01 as S1
CAST = ['kesariya', 'tara', 'rana']; E1 = S1.EDGE; HOOK = V((1.75, E1 - .35, 2.9))
def build_set(place):
    if place == 'stairs':
        P = {}; w = E.mat('Stair_Wall', (.2, .16, .15), .95); st = E.mat('Stair', (.27, .24, .23), .8); ir = E.mat('Iron', (.03, .035, .04), .4, .8); E.box((0, 4, -.25), (14, 18, .5), st, 0, 0); E.box((0, 9, 6), (14, .6, 13), w); E.box((-5.6, 2, 6), (.5, 16, 13), w); E.box((5.8, 2, 6), (.5, 16, 13), w)
        for i in range(9): E.box((0, 3.2 + i * .95, .3 + i * .6), (9, 1.0, .6), st, 0, .04)
        E.cyl((4.6, 2.4, 2.8), (4.6, 10, 7.8), .1, ir, 10); [E.cyl((4.6, 2.8 + i * 1.6, .5 + i), (4.6, 2.8 + i * 1.6, 3.0 + i), .06, ir, 8) for i in range(5)]
        E.box((-2.6, 8.6, 9), (2.4, .1, 1.7), E.mat('Night_Win', (.25, .45, .9), .4, 0, 2.2), 0, 0); E.cyl((1.2, 4, 12), (1.2, 4, 10.4), .04, ir, 8); E.cyl((1.2, 4, 10.1), (1.2, 4, 10.4), .7, ir, 24); E.cyl((1.2, 4, 10.0), (1.2, 4, 10.1), .42, E.mat('Bulb', (1, .75, .35), .4, 0, 16), 20)
        E.light('Stair_Lamp', (1.2, 1.5, 9.6), 620, (1, .74, .42), 1.4, aim=(0, 2, 1.5)); E.light('Moon', (-5, -7, 8), 380, (.45, .6, 1), 4, aim=(0, 3, 2)); E.light('Rim', (3.5, 8, 9), 260, (.5, .65, 1), 2, aim=(0, 2, 3)); E.world((.03, .035, .06), (.05, .04, .045), 1); return P
    P = roof(place != 'dry', True); si = E.mat('Silver_Prop', (.75, .78, .82), .22, 1)
    group(P, 'glove', [E.cyl((0, 0, -.25), (0, 0, .2), .24, si, 20, 'Prop'), E.box((0, 0, .42), (.5, .3, .5), si, 0, .12, 'Prop')] + [E.cyl((x, 0, .6), (x, 0, .98), .075, si, 12, 'Prop') for x in (-.18, -.06, .06, .18)]); group(P, 'spark', [E.cyl((0, 0, -.02), (.0, 0, .5), .02, E.mat('Spark', (1, .7, .2), .4, 0, 30), 6, 'Prop')]); E.box((-15.9, 6, 2), (.3, .2, .2), si, 0, 0); return P
def lookoff(t, u, c, P): S1.can(P, (0, 0, -60), (0, 0, 0)); q = ease((t - 1.1) / .25); stand(c['rana'], t, (-7.5, 1.0, 0), 28 - 95 * q, look=-28 * q, curl=.95, spine=(6, 0, 0), armR=((-.7, -.9, 3.3), (-1, .3, -.4)), face={'BrowAngry': .8, 'EyesAngry': .4 * (1 - q), 'EyesWide': .4 * q})
def wallkick(t, u, c, P):  # Kesariya swings his feet to the wall and springs up, Tara rolls back and pulls
    S1.can(P, (0, 0, -60), (0, 0, 0)); h, r = c['kesariya'], c['tara']
    if t < 2.0: a = ease((t - .4) / 1.3); th = 180 - 95 * a; loc = V((0, E1 - 1.15 - .3 * a, 1.1)) + V((0, -2.4 * a, -4.6 + 1.0 * a)) * 0; S1.hang(h, t, 0, 1.5 * (1 - a), face=MAD) if a < .05 else put(h, 'Jump', .5, at=V((0, E1 - 2.6 - 1.2 * a, -4.4 + 1.2 * a)), yaw=180, tilt=(-28 * a, 0, 0), spaceL='root', spaceR='root', armR=((-.3, -1.6 - .3 * a, 6.0), (-1, .1, -.4)), armL=((.45, -1.5 - .3 * a, 5.9), (1, .1, -.4)), curl=.9, hips=(0, 0, -.5 * a), legL=((.45, -1.35, 1.7), (.4, -1, .4), (-70, 0, 0)), legR=((-.45, -1.35, 1.4), (-.4, -1, .4), (-70, 0, 0)), face=MAD); S1.tara_hold(r, t, face=S1.EFFORT)
    else:
        q = min(1, (t - 2.0) / 1.15); p = V((0, E1 - 3.8, -3.2)).lerp(V((.3, E1 + 5.0, 0)), q) + V((0, 0, 6.6 * q * (1 - q) * 1.9)); land = ease((t - 3.15) / .5)
        if q < 1: put(h, 'Jump', .5, at=p, yaw=180, tilt=(-28 + 70 * q, 0, 0), curl=.4, armL=((.5, -1.5, 5.6 - q), (1, .3, 0)), armR=((-.5, -1.5, 5.6 - q), (-1, .3, 0)), legL=((.5, .2 + .5 * q, 1.0), (.3, -1, 0), (30, 0, 0)), legR=((-.5, -.5, 1.3), (-.3, -1, 0), (10, 0, 0)), face={**MAD, 'MouthShout': .6})
        else: kneel(h, t, V((.3, E1 + 5.0, 0)), 180 + 150 * ease((t - 4.2) / 1.0), nod=8, armR=((-.6, -1.2, 1.6), (-1, .3, 0)), curl=.3, face=MAD if t < 4.6 else GRIN)
        w = min(1, (t - 2.0) / 1.0); roll = -360 * ease(w); bc = V((-1.6 * w, E1 + 1.7 + 6.2 * w, 1.55)); R = Euler((math.radians(-roll), 0, 0)).to_matrix() if 0 < w < 1 else None
        if R: put(r, 'Jump', .5, at=bc - R @ V((0, 0, 1.9)), tilt=(-roll, 0, 0), hips=(0, 0, -.5), spine=(40, 0, 0), chest=(28, 0, 0), head=(24, 0, 0), curl=.9, armL=((.5, -1.2, 2.6), (1, .3, 0)), armR=((-.5, -1.2, 2.6), (-1, .3, 0)), legL=((.4, -1.1, 1.4), (.3, -1, .4), (20, 0, 0)), legR=((-.4, -1.0, 1.2), (-.3, -1, .4), (20, 0, 0)), face=S1.EFFORT)
        else: kneel(r, t, (-1.6, E1 + 7.9, 0), 0 + 40 * ease((t - 4.2) / .8), armR=((-.7, -1.0, 2.2), (-1, .3, 0)), face=GRIN if t > 4.6 else MAD)
AC = V((11, 10, 0)); RP = V((8.6, 9.2, 0))
def scrapeac(t, u, c, P):
    pour(P, t); w = V((9.6 + 1.5 * u, 8.75, 2.36)); h = c['rana']; stand(h, t, (9.6, 7.2, 0), 160, look=25, nod=5, spaceL='root', spaceR='root', armR=(local(h, (9.6, 7.2, 0), 160, w), (-1, .2, .1)), curlR=.95, armL=((1.0, -.5, 2.8), (1, .4, 0)), curlL=.95, face={'BrowAngry': 1, 'EyesAngry': .6}); k = int(t * 30) % 4; P['spark'].location = w + V((.2 * k, 0, .1 * k)); P['spark'].rotation_euler = (.6 * k, 1.2 + .5 * k, 0)
TA, KA = V((-2.6, 3.2, 0)), V((.3, 2.7, 0))
def advice(t, u, c, P, m=0): pour(P, t + 5 * m); s = {0: 1, 1: 0, 2: 1}[m]; q = ease((t - .5) / .4) if m == 0 else 1; guard(c['tara'], t, TA, 52, look=(18 if m != 1 else 34), armR=(V((-.5, -.95, 3.95)).lerp(V((-.55, -1.05, 4.15)), q), (-1, .2, -.5)), face={'BrowAngry': .3, 'BrowUp': .3 * (m == 2), 'MouthLaugh': .35 * (m == 2)}); guard(c['kesariya'], t, KA, 44 if m != 1 else 20, look=10 - 60 * ease((t - .1) / .3) * (m > 0), face={'BrowUp': .7 * (m == 1), 'BrowAngry': .5 * (m != 1), 'MouthLaugh': .5 * ease((t - 2) / .4) * (m == 2)})
def tell(t, u, c, P): pour(P, t); q = ease((t - 1.4) / .5); x = 7.4 - 1.6 * u; stand(c['rana'], t, (x, 4.2, 0), -62, curl=1, chest=(4, -16 * q, 12 * q), spine=(8, -8 * q, 0), armL=(V((.55, -1.1, 3.9)).lerp(V((.95, -.5, 4.75)), q), (1, .3, .4)), armR=((-.8, -.3 - .2 * q, 3.5), (-1, .8, 0)), legL=((.85, -.5, .46), (.4, -1, 0), (0, 0, 15)), legR=((-.75, .5, .46), (-.3, -1, 0), (0, 0, -20)), face=MAD)
def pair(t, u, c, P):  # under the punch, Tara lifted at the waist, heel into the wrist
    pour(P, t); h, r, v = c['kesariya'], c['tara'], c['rana']; vp = V((3.0, 3.6, 0)); p = ease((t - .7) / .3) * (1 - ease((t - 2.5) / .25)); d = ease((t - .6) / .25) * (1 - ease((t - 1.6) / .5)); go = ease((t - 1.1) / .8); kick = ease((t - 2.0) / .35); dn = ease((t - 3.4) / .6); hit = ease((t - 2.35) / .12)
    if t < 2.35: punch(v, t, vp, -80, p, z=4.3)
    else: recoil(v, t, vp + V((.7 * ease((t - 2.35) / .5), 0, 0)), -80, 1 - .6 * ease((t - 4) / 1), armR=((-1.6, .1, 5.0 - ease((t - 3) / 1)), (-1, .3, .2)))
    guard(h, t, (-.6, 3.9, 0), 78, hips=(0, 0, -.1 - .8 * d), nod=-10 * d, spine=(8 + 14 * d, 0, 0), armR=(V((-.5, -.95, 3.95)).lerp(V((-.55, -1.5, 3.4)), go * (1 - dn)), (-1, .2, -.3)), armL=(V((.55, -1.15, 4.1)).lerp(V((.25, -1.7, 3.2)), go * (1 - dn)), (1, .2, -.3)), curl=1 - .8 * go * (1 - dn))
    a = go * (1 - dn); lift = 1.0 * ease((t - 1.5) / .5) * (1 - dn); tl = -48 * kick * (1 - dn); spin = -190 * (1 - ease((t - 1.6) / .75)); base = V((-2.6, 3.0, 0)).lerp(V((.75, 3.1, 0)), go) + V((0, 0, lift))
    if go < .15 or dn > .95: guard(r, t, base, 78)
    else: put(r, 'Jump', .5, at=base + V((.0, 0, 0)), yaw=80 + spin, tilt=(tl, 0, 0), curl=.7, spine=(6, 0, 0), hips=(0, 0, 0), armL=((1.3, .2, 4.2), (1, .4, 0)), armR=((-1.2, .5, 3.6), (-1, .4, 0)), legL=(V((.4, -.4, .8)).lerp(V((.25, -2.05, 2.75)), kick * (1 - dn)), (.2, -1, .3), (-20 * kick, 0, 0)), legR=((-.35, .3, .55), (-.2, -1, 0), (20, 0, 0)), face={**MAD, 'MouthShout': .8 * kick * (1 - dn)})
    w = t - 2.4; P['glove'].location = V((1.6 + 1.6 * w, 3.2 - .8 * w, 4.9 + 4.2 * w - 4.2 * w * w)) if 0 < w < 1.65 else (0, 0, -9); P['glove'].rotation_euler = (w * 7, w * 5, 0)
def glove(t, u, c, P): pour(P, t); w = min(t, .75); b = max(0, t - .75); z = 3.6 - 6.0 * w * w if t < .75 else .3 + abs(.7 * math.sin(b * 6)) * math.exp(-3 * b); P['glove'].location = (3.6 + .5 * min(t, 1.6), .2, z); P['glove'].rotation_euler = (1.5 + (1 - min(1, t / 1.6)) * 6, .3, min(t, 1.6) * 2); c['rana'].on = False
TK = V((13.5, 13.5, 0))
def tank(t, u, c, P):  # Kesariya runs him back against the water tank
    pour(P, t); q = ease((t - .2) / 1.6); d = V((0, 1, 0)); e = V((13.7, 11.1, 0)); s = V((13.7, 3.0, 0)); p = s.lerp(e, q); hit = 1.75; k = math.exp(-3 * max(0, t - hit)) * (t > hit); yw = 180
    if t < 3.2: put(c['kesariya'], 'Run', (t * 1.5) % 1, at=p - d * 1.55, yaw=yw, spine=(20, 0, 0), armL=((.55, -1.65, 3.9), (1, .3, -.3)), armR=((-.55, -1.65, 3.9), (-1, .3, -.3)), curl=.2, face=MAD) if t < hit else guard(c['kesariya'], t, p - d * 1.55, yw, armL=((.55, -1.65, 3.9), (1, .3, -.3)), armR=((-.55, -1.65, 3.9), (-1, .3, -.3)), curl=.2)
    else: z = ease((t - 3.2) / .8); guard(c['kesariya'], t, p - d * (1.55 + 1.6 * z), yw)
    sl = ease((t - 3.0) / 1.0); recoil(c['rana'], t, p + V((0, 0, .0)), yw + 180, .7 + .3 * k, **(dict(hips=(0, .1, -1.35 * sl), legL=((.6, -1.1 * sl - .1, .46), (.3, -1, .3), (0, 0, 10)), legR=((-.6, -1.2 * sl, .46), (-.3, -1, .3), (0, 0, -10)), nod=14 * sl)))
def opendoor(t, u, c, P): pour(P, t); q = ease((t - 1.6) / .5); stand(c['tara'], t, (-10.7, 6.0, 0), -90 + 120 * ease((t - 2.0) / .5), look=20 * q, armR=((-.55, -1.3, 3.2), (-1, .3, -.3)), armL=(V((.9, -.5, 2.9)).lerp(V((1.7, -.9, 4.5 + .25 * math.sin(t * 9))), ease((t - 2.3) / .3)), (1, .3, -.4)), curl=.2, face={**MAD, 'MouthShout': .6 * ease((t - 2.3) / .3)}); x = min(1, max(0, (t - 2.6) / 1.4)); put(c['kesariya'], 'Run', (t * 1.1) % 1, at=V((3, 3, 0)).lerp(V((-7.6, 5.2, 0)), x), yaw=-88, face=MAD)
TS, KS = V((.6, 2.3, 0)), V((-1.6, .5, 0))
def stairs(t, u, c, P, m=0):
    T0 = {0: 0, 1: 5, 2: 11, 3: 14, 4: 20.5}[m] + t; r, h = c['tara'], c['kesariya']; KA_ = 122 if m < 3 else 102; tr = .035 * math.sin(T0 * 34) * (1 if m < 2 else .4); hide_ = ease((T0 - 2.6) / .8) if m == 0 else 1
    step(r, 1.2, T0, TS, -14, look=(-6 - 26 * (m >= 2) * ease(t / .5 if m == 2 else 1)) if m != 1 else -10, nod=12 - 10 * (m >= 2), spaceL='root', spaceR='root', armL=(V((.35 + tr, -1.35, 3.0 + tr)).lerp(V((.75 + tr, -.2, 2.35)), hide_), (1, .5, 0)), armR=(V((.1, -1.3, 2.75)).lerp(V((.35, -.75, 2.5)), hide_), (-1, .3, -.2)), curl=.6, face={'BrowSad': .7 if m < 4 else .2, 'BrowUp': .3 if m == 2 else 0, 'MouthLaugh': .35 * (m == 4), 'MouthFrown': .4 * (m < 2)})
    if m == 0: x = ease((t - 1.6) / 2.2); stand(h, t, V((-4.4, -2.0, 0)).lerp(KS, x), 130, look=6, nod=10, face={'BrowSad': .5}) if t < 4 else kneel(h, t, KS, 128, nod=10, face={'BrowSad': .5}); return
    foot = TS + V((-.5, -1.55, .55)); g = .1 * math.sin(T0 * 4); w = (1 - ease((T0 - 10.2) / .6)); kneel(h, T0, KS, KA_, nod=(26 if m == 1 else 4), look=-4 + (12 if m in (2, 3) else 0), spaceL='root', spaceR='root', armL=(V((.6, -1.1, 2.4)).lerp(local(h, KS, KA_, foot + V((.12, -.05 + g, .28 + abs(g)))), w), (1, .3, 0)), armR=(V((-.6, -1.1, 2.3)).lerp(local(h, KS, KA_, foot + V((-.22, -.1 - g, .28 + abs(g)))), w), (-1, .3, 0)), curl=.6, face={'BrowSad': .9 if m >= 2 else .4, 'EyesSad': .3 if m == 3 else 0, 'BrowUp': .2, 'MouthFrown': .5 * (m == 3), 'MouthLaugh': .4 * ease((t - 1.8) / .5) * (m == 4)})
st = lambda m: lambda t, u, c, P: stairs(t, u, c, P, m)
SHOTS = [
    Shot('rana_looks', 3.5, lookoff, lambda t, u: (V((-4.0, -9.0, 3.8)), V((-7.2, 1, 4.1)), 44), place='dry'),
    Shot('wall_kick', 11.5, lambda t, u, c, P: wallkick(max(0, t - 3.2) * .8 if t < 9.0 else 4.64 + (t - 9) , u, c, P), lambda t, u: (V((-12.5 + 2.5 * u, E1 - 8.5 + 1.5 * u, 1.0 + 3.0 * ease((t - 4.5) / 2.5))), V((-.2, E1 - .6 + 5.0 * ease((t - 5) / 2.2), -1.4 + 3.6 * ease((t - 5) / 2))), 29), hits=(7.2,), place='dry'),
    Shot('glove_ac', 4, scrapeac, lambda t, u: (V((14.6, 4.6, 3.2)), V((10.2, 8.4, 3.3)), 40), place='wet'),
    Shot('advice', 5, advice, lambda t, u: (V((3.4, -5.0, 4.0)), V((-1.5, 2.8, 4.2)), 44), [('tara', 'ये दायाँ चलाने से पहले बायाँ कंधा उठाता है', .6, 4.4)], place='wet'),
    Shot('how', 2.5, lambda t, u, c, P: advice(t, u, c, P, 1), lambda t, u: (V((2.4, -4.4, 4.4)), V((-.5, 2.6, 4.45)), 54), [('kesariya', 'तू कैसे जानती है', .6, 1.9)], place='wet'),
    Shot('two', 3.5, lambda t, u, c, P: advice(t, u, c, P, 2), lambda t, u: (V((1.6, -4.4 + .3 * u, 4.3)), V((-1.9, 3.0, 4.2)), 52), [('tara', 'दो खा चुकी हूँ', .3, 1.4), ('tara', 'तीसरा तेरा है', 1.8, 2.9)], place='wet'),
    Shot('tell', 3, tell, lambda t, u: (V((1.4, -.6, 3.6)), V((6.4, 4.2, 4.2)), 42 + 8 * u), place='wet'),
    Shot('pair', 6, lambda t, u, c, P: pair(t if t < 2.2 else 2.2 + (t - 2.2) * .3 if t < 3.4 else 2.56 + (t - 3.4), u, c, P), lambda t, u: (V((1.2 + 2.6 * u, -8.4, 2.6 + 1.0 * u)), V((1.2, 3.4, 3.2)), 34, 3 * u), hits=(2.7,), place='wet'),
    Shot('glove_falls', 3, glove, lambda t, u: (V((4.4, -3.8, 1.0)), V((4.1, .2, .9)), 40), hits=(.75,), place='wet'),
    Shot('tank', 5, tank, lambda t, u: (V((5.4, 3.4 + 1.0 * u, 4.2)), V((13.2, 7.4 + 1.8 * u, 3.3)), 31), hits=(1.75,), place='wet'),
    Shot('way_out', 4, opendoor, lambda t, u: (V((-4.6, -1.4, 4.2)), V((-9.8, 5.8, 3.4)), 34), place='wet'),
    Shot('wrist', 5, st(0), lambda t, u: (V((-1.6, -7.8 + .5 * u, 4.4)), V((-.2, 2, 2.7)), 38), place='stairs'),
    Shot('lace', 6, st(1), lambda t, u: (V((2.6, -5.6 + .7 * u, 2.6)), V((-.3, 1.0, 1.5 + 1.0 * ease(u))), 40), place='stairs'),
    Shot('scared', 3, st(2), lambda t, u: (V((3.4, -5.0, 4.0)), V((.2, 2.0, 3.5)), 46), [('tara', 'डर लगा', .8, 1.7)], place='stairs'),
    Shot('confess', 6.5, st(3), lambda t, u: (V((4.1 - .4 * u, -2.6, 3.5)), V((-1.3, .5, 3.0)), 46), [('kesariya', 'जब तूने हाथ पकड़ा था तब नहीं', .5, 2.4), ('kesariya', 'अब लग रहा है', 2.8, 3.8), ('kesariya', 'अगर रील में भी पापा नहीं हुए तो', 4.3, 6.2)], place='stairs'),
    Shot('together', 3.5, st(4), lambda t, u: (V((2.8, -6.6, 3.9)), V((-.3, 1.5, 3.0)), 42), [('tara', 'साथ देखेंगे', .5, 1.4), ('tara', 'चल', 2.1, 2.6)], place='stairs'),
]
