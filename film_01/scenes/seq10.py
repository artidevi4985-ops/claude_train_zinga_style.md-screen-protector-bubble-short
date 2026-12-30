"""SEQ 10, 07:45-09:15, "छत पर आख़िरी राउंड": two against four in the rain, the thrown key, the lease, one shoulder."""
from scenes.common import *
CAST = ['kesariya', 'tara', 'bhairav', 'rana', 'gunda1', 'gunda2']; BP = V((5.0, 7.0, 0))
def build_set(place):
    P = roof(True); deed(P); key(P); ye = E.mat('Flame', (1, .5, .08), .4, 0, 14); st = E.mat('Steel', (.6, .62, .65), .25, .9)
    group(P, 'lighter', [E.box((0, 0, 0), (.17, .1, .3), st, 0, .02, 'Prop')]); group(P, 'flame', [E.cyl((0, 0, 0), (0, 0, .2), .045, ye, 10, 'Prop'), E.cyl((0, 0, .16), (0, 0, .32), .022, ye, 8, 'Prop')]); pu = E.mat('Puddle', (.13, .16, .24), .22, 0); group(P, 'puddle', [E.cyl((0, 0, 0), (0, 0, .012), 1.6, pu, 40, 'Prop')], (3.6, 4.2, 0)); group(P, 'ring', [E.cyl((math.cos(i * .2618) * 1, math.sin(i * .2618) * 1, 0), (math.cos((i + 1) * .2618), math.sin((i + 1) * .2618), 0), .02, E.mat('Splash', (.7, .85, 1), .1, 0, 1.2), 6, 'Prop') for i in range(24)])
    ir = E.mat('Iron_Rail', (.35, .37, .4), .35, .9); [E.cyl((-15, y, z), (-6, y, z), .07, ir, 10) for y, z in ((-9.6, 1.4), (-9.6, 2.7))]; [E.cyl((x, -9.6, 0), (x, -9.6, 2.7), .06, ir, 8) for x in range(-15, -5, 1)]
    if place == 'lighter': E.light('Bh_Key', (6.4, 3.0, 8), 520, (1, .8, .62), 2.5, aim=(10.6, 11.4, 4.5))
    if place == 'door': w = E.mat('Door', (.35, .06, .05)); group(P, 'leaf', [E.box((0, .8, 1.75), (.14, 1.65, 3.5), w, 0, .04, 'Prop')], (-12.0, 5.2, 0))
    return P
def rivals(c, t, r=(-2.6, 4.0, 0), g=((-6.5, 5.5, 0), (-9.4, 3.0, 0)), b=BP, yaw=0): guard(c['rana'], t, r, yaw); [guard(c[n], t + i, p, yaw) for i, (n, p) in enumerate(zip(('gunda1', 'gunda2'), g))]; bh(c['bhairav'], t, b, yaw, face=MAD)
def wide(t, u, c, P):
    pour(P, t); rivals(c, t)
    for n, x, d in (('kesariya', -3.8, 2.4), ('tara', 1.6, 2.9)):
        v = t - d
        if v < 0: c[n].on = False; continue
        put(c[n], 'Run', (t * 1.3) % 1, at=(x, -23 + 7.0 * v, .9 if v < .9 else 0), yaw=180, face=MAD) if v < .95 else leap(c[n], v - .95, (x, -16.4, .4), (x, -11.4, 0), .9, 1.6, 180) if v < 1.85 else guard(c[n], t, (x, -11.4 + 1.6 * ease((v - 1.85) / 1), 0), 180)
def cross(t, u, c, P):
    pour(P, t); rivals(c, t)
    for n, x, d in (('kesariya', -3.6, .2), ('tara', -.4, .75)): v = t - d; leap(c[n], max(0, v), (x, -17.4, .6), (x, -9.6, 0), 1.05, 1.5, 180, armL=((1.3, -.7, 4.4), (1, .3, 0)), armR=((-1.2, .3, 3.4), (-1, .4, 0))) if v < 1.05 else (kneel(c[n], t, (x, -9.6, 0), 180, armR=((-.7, -1.1, 1.7), (-1, .3, 0)), curl=.8, face=MAD) if v < 1.6 else guard(c[n], t, (x, -9.6 + .7 * ease((v - 1.6) / .8), 0), 180))
def split(t, u, c, P):
    pour(P, t); s = ease(t / 1.2); guard(c['tara'], t, (1.8 + .6 * s, -5.4, 0), 170); guard(c['rana'], t, (6.0 - 3.0 * s, -.6 - 1.6 * s, 0), -10, armL=(V((.55, -1.1, 4.1)).lerp(V((1.7, -.6, 4.2)), ease((t - 1) / .4) * (1 - ease((t - 2.2) / .5))), (1, .3, -.3))); guard(c['kesariya'], t, (-4.6, -5.2, 0), 180 + 20 * math.sin(t * 2)); bh(c['bhairav'], t, BP, 0)
    for n, x, d in (('gunda1', -7.4, .8), ('gunda2', -1.9, 1.4)): q = min(1, max(0, (t - d) / 1.6)); p = V((x, 4.5, 0)).lerp(V((-4.6 + (x + 4.6) * .55, -2.6, 0)), q); put(c[n], 'Run', (t * 1.4) % 1, at=p, yaw=math.degrees(math.atan2(-4.6 - x, 7.8)), face={**MAD, 'MouthShout': .7}) if 0 < q < 1 else guard(c[n], t, p, math.degrees(math.atan2(-4.6 - p.x, 2.6)))
KP = V((3.4, 5.8, 0))
def palmblock(t, u, c, P):  # first fist caught in the palm; the second one gets through
    pour(P, t); h, a, b = c['kesariya'], c['gunda1'], c['gunda2']; at = V((-2.0, 6.0, 0)); p1 = ease((t - .7) / .2); p2 = ease((t - 3.2) / .2) * (1 - ease((t - 3.9) / .3)); r = ease((t - 3.36) / .15); sl = ease((t - 3.4) / .9); x = at + V((-2.4 * sl, .3 * sl, 0))
    guard(h, t, x, 82, spine=(6 - 4 * p1 + 22 * r * (1 - ease((t - 5) / 1)), 0, -20 * r * (1 - ease((t - 5) / 1))), armL=(V((.55, -1.15, 4.1)).lerp(V((.25, -1.5, 4.35)), p1).lerp(V((.7, -.9, 3.9)), r), (1, .3, -.3), ((0, -.1, 1), (0, -1, 0)) if .5 < p1 and r < .3 else None), curlL=1 - .85 * p1 * (1 - r), armR=(V((-.5, -.95, 3.95)).lerp(V((-.35, -.7, 3.1)), r), (-1, .3, -.2)), face={**(OUCH if .3 < r and t < 4.5 else MAD)})
    punch(a, t, at + V((3.3, .4, 0)), -84, p1 * (1 - ease((t - 3.4) / .3)), z=4.3); punch(b, t, at + V((2.4, -1.9 + .6 * p2, 0)), -58, p2, 'L', z=3.3)
def flip(t, u, c, P):  # foot on the AC, over their heads, both shoved from behind
    pour(P, t); h = c['kesariya']; a = V((-5.0, 6.6, 0)); ac = V((-8.0, 9.6, 2.2)); q1 = min(1, t / .9); q2 = min(1, max(0, (t - .9) / 1.1)); e = V((-3.4, 3.2, 0))
    if q1 < 1: put(h, 'Run', (t * 1.7) % 1, at=a.lerp(ac + V((.6, -.8, -.6)), q1) + V((0, 0, .5 * math.sin(q1 * math.pi))), yaw=-140, face=MAD)
    elif q2 < 1: th = -360 * ease(q2); bc = ac.lerp(e, q2) + V((0, 0, 2.2 + 6.4 * q2 * (1 - q2))); R = Euler((math.radians(th), 0, math.radians(40)), 'XYZ').to_matrix(); put(h, 'Jump', .5, at=bc - R @ V((0, 0, 2.6)), tilt=(th, 0, 0), yaw=40, hips=(0, 0, -.2), spine=(26, 0, 0), chest=(20, 0, 0), curl=.9, armL=((.8, -1.2, 3.0), (1, .3, 0)), armR=((-.8, -1.2, 3.0), (-1, .3, 0)), legL=((.4, -1.0, 1.4), (.3, -1, .4), (20, 0, 0)), legR=((-.4, -.8, 1.2), (-.3, -1, .4), (20, 0, 0)), face=MAD)
    else: guard(h, t, e, 215)
    for i, n in enumerate(('gunda1', 'gunda2')): x = V((-2.4 - 1.6 * i, 5.4 + .9 * i, 0)).lerp(V((-6.0 + .6 * i, 7.0 - .8 * i, 0)), ease(t / 1.4)); w = ease((t - 1.6) / .6); guard(c[n], t, x, -125 + 150 * w, nod=-16 * (t > .9) * (1 - w), face=MAD if t < 1.0 else WOW)
def shove(t, u, c, P):  # both through the door
    pour(P, t); q = min(1, max(0, (t - .4) / 1.6)); d = ease((t - 2.4) / .3); x = -5.2 - 4.4 * q; h = c['kesariya']; put(h, 'Run', (t * 1.4) % 1, at=(x, 6.0, 0), yaw=-90, spine=(24, 0, 0), armL=((.75, -1.6, 3.9), (1, .3, -.3)), armR=((-.75, -1.6, 3.9), (-1, .3, -.3)), curl=.2, face={**MAD, 'MouthShout': .5}) if 0 < q < 1 else guard(h, t, (x, 6.0, 0), -90 + 110 * ease((t - 3.6) / .6), armR=(V((-.75, -1.6, 3.9)).lerp(V((-.5, -.95, 3.95)), ease((t - 3) / .5)), (-1, .3, -.3)))
    for i, n in enumerate(('gunda1', 'gunda2')):
        X = x - 1.9 - .5 * i
        if X > -13.4 and t < 2.5: recoil(c[n], t, (X - 1.8 * ease((t - 1.6) / .7), 5.6 + .9 * i, 0), 90, .8, legL=((.7, -.5, .5 + .3 * abs(math.sin(t * 11))), (.4, -1, 0), (0, 0, 10)), face={**WOW, 'MouthShout': .7})
    if 'leaf' in P: P['leaf'].rotation_euler = (0, 0, -1.7 * (1 - d) + .04 * math.sin(t * 40) * sum(math.exp(-8 * (t - b)) for b in (2.7, 3.5, 4.1) if t > b))
RP, TP = V((4.4, .2, 0)), V((1.4, -.4, 0))
def feint(t, u, c, P):  # the shoulder lies this time
    pour(P, t); s = ease((t - .8) / .35); p = ease((t - 1.5) / .16) * (1 - ease((t - 2.1) / .3)); r = ease((t - 1.62) / .12) * (1 - ease((t - 3.0) / .8)); punch(c['rana'], t, RP, -84, p, 'L', z=4.55, **({} if p > .02 else dict(chest=(4, -14 * s, 10 * s), armL=(V((.55, -1.1, 3.9)).lerp(V((.95, -.5, 4.75)), s), (1, .3, .4)))))
    d = ease((t - 1.0) / .3); recoil(c['tara'], t, TP + V((-.9 * ease((t - 1.65) / .5), 0, 0)), 84, r, **(dict(hips=(0, 0, -.1 - .3 * d), chest=(4, 0, -18 * d)) if r < .02 else dict(armR=(V((-.5, -.95, 3.95)).lerp(V((-.42, -.72, 5.1)), ease((t - 2.6) / .4)), (-1, .3, -.3)))))
def words(t, u, c, P, m=0): T0 = t + 5 + 3 * m; pour(P, T0); guard(c['rana'], T0, RP, -84, look=4, face={**MAD, 'MouthLaugh': .3}); kx = TP + V((-.9, 0, 0)); w = kx + V((.75, -1.1, 3.75)); q = ease((t - 1.0) / .5) * m; guard(c['tara'], T0, kx, 60, look=22, armR=(V((-.42, -.72, 5.1)).lerp(V((-.5, -.95, 3.95)), ease(t / .5)) if m == 0 else V((-.5, -.95, 3.95)).lerp(V((-.1, -1.5, 4.1)), q), (-1, .3, -.3)), face={'BrowAngry': .7, 'MouthLaugh': .4 * m, 'MouthFrown': .5 * (1 - m)}); k = hand(c['tara'], 'R'); P['key'].location = k + V((0, -.05, .42)) if m else (0, 0, -9); P['key'].rotation_euler = (1.4, 0, .5 + .3 * math.sin(T0 * 3))
def toss(t, u, c, P):  # the key goes up, his eyes follow, and her leg does the rest
    pour(P, t); kx = TP + V((-.9, 0, 0)); th = ease((t - .5) / .25); d = t - .7; up = ease((t - .95) / .2); sw = ease((t - 1.7) / .35); dn = ease((t - 1.95) / .55); P['key'].location = kx + V((1.0, -.8, 4.4)) + (V((1.0 * d, .2 * d, 8.6 * d - 4.3 * d * d)) if d > 0 else V((-.3, 0, -.3 + .3 * th))); P['key'].rotation_euler = (max(0, d) * 9, .3, max(0, d) * 4)
    r = c['rana']; stand(r, t, RP + V((-.5 * dn, 0, 0)), -84, hips=(0, 0, -.05 - 1.37 * dn), nod=-34 * up * (1 - dn) + 10 * dn, spine=(6 + 10 * dn, 0, 0), armL=(V((.55, -1.1, 4.1)).lerp(V((.9, -.9, 5.3)), up * (1 - dn)).lerp(V((.8, -1.2, 1.7)), dn), (1, .3, 0)), armR=(V((-.5, -.95, 3.9)).lerp(V((-.8, -1.2, 1.7)), dn), (-1, .3, 0)), curl=1 - .7 * up, legL=(V((.85, -.5, .46)).lerp(V((.5, 1.0, .5)), dn), (.3, -1, -.9 * dn), (62 * dn, 0, 5)), legR=(V((-.75, .5, .46)).lerp(V((-.5, 1.0, .5)), dn), (-.3, -1, -.9 * dn), (62 * dn, 0, -5)), face={**(MAD if up < .3 else WOW if dn < .6 else OUCH)})
    cr = ease((t - 1.2) / .35) * (1 - ease((t - 2.4) / .6)); guard(c['tara'], t, kx + V((.9 * cr, 0, 0)), 60 + 95 * sw * (1 - ease((t - 2.4) / .6)), hips=(0, 0, -.1 - 1.15 * cr), spine=(6 + 14 * cr, 0, 0), armR=(V((-.1, -1.5, 4.1)).lerp(V((-.3, -1.3, 5.2)), th).lerp(V((-.9, -.4, 1.9)), cr), (-1, .3, -.2)), legL=(V((.85, -.45, .46)).lerp(V((.9, -1.75, .5)), cr), (.4, -1, .3), (-10 * cr, 0, 15)))
def railing(t, u, c, P):
    pour(P, t); at = V((-9.4, -7.9, 0)); w = V((-9.6, -9.55, 2.0)); q = ease((t - .6) / .4); y = .05 * math.sin(t * 24) * (t > 1.4); low(c['rana'], t * 1.5, at, 6, nod=6, spaceR='root', armR=(V((-.6, -1.2, 2.2)).lerp(local(c['rana'], at, 6, w + V((y, y, 0))), q), (-1, .3, .1)), armL=((.7, -1.2 + 2 * y, 2.3), (1, .3, .1)), curl=1, spine=(10 - 200 * y * .2, 0, 0), face={'BrowAngry': 1, 'EyesWide': .6 * q, 'MouthShout': .5 * (t > 1.4)})
    s = ease((t - 1.1) / .8); stand(c['tara'], t, (-7.4 + 3.4 * s, -7.6 + 2.6 * s, 0), -70 + 190 * ease((t - .9) / .4), look=-26 * (1 - s), armR=(V((-.6, -1.6, 2.6)).lerp(V((-.8, -.8, 3.2)), ease((t - .8) / .3)), (-1, .3, 0)), face=GRIN); P['key'].location = hand(c['tara'], 'R') + V((0, 0, .35)) if t > .9 else (0, 0, -9); P['key'].rotation_euler = (1.4, 0, .4)
TB = V((10.6, 11.4, 0))
def lighter(t, u, c, P, m=0):
    T0 = t + 4 * m; pour(P, T0); h = c['bhairav']; q = ease((T0 - .3) / .7); tick = [1.2, 1.9, 2.6]; lit = T0 > 2.6; bh(h, T0, TB, -6, look=-8 * (m == 0) - 16 * m, nod=10 - 12 * m, spaceL='root', armL=((1.15, -1.3, 3.75), (1, .3, -.3)), curlL=.6, armR=(V((-1.0, -.75, 2.95)).lerp(V((-.18, -1.4, 3.55 + .04 * any(0 < T0 - k < .12 for k in tick))), q), (-1, .3, -.3)), face={'BrowAngry': .7, 'EyesAngry': .3, 'MouthLaugh': .45 * m}); a = hand(h, 'L'); b = hand(h, 'R'); P['deed'].location = a + V((.05, -.12, .55)); P['deed'].rotation_euler = (.05, .06 * math.sin(T0 * 5), .1); P['lighter'].location = b + V((.02, -.1, .3)); fl = lit or any(0 < T0 - k < .1 for k in tick); P['flame'].location = b + V((.02, -.1, .47)) if fl else (0, 0, -9); s = 1 + .2 * math.sin(T0 * 31); P['flame'].scale = (1, 1, s)
def answer(t, u, c, P): pour(P, t + 8); stand(c['kesariya'], t, (2.6, 2.4, 0), 128, spine=(3, 0, 0), look=-4, armL=((1.15, -.3, 2.7), (1, .6, 0)), armR=((-1.15, -.3, 2.7), (-1, .6, 0)), curl=1, face={'BrowAngry': .9, 'EyesAngry': .2, 'MouthLaugh': .3 * (t > 2)}); lighter(t, u, c, {**P}, 2)
CB, CK = V((4.4, 4.6, 0)), V((2.0, 4.2, 0))
def lock(t, u, c, P):  # cane trapped under the arm, both turn, the lighter lands in the water
    pour(P, t); h, v = c['kesariya'], c['bhairav']; g = ease((t - .5) / .35); a = 300 * ease((t - 1.1) / 2.2); m = V((3.2, 4.4, 0)); r = 1.55; A = math.radians(a); pk = m + V((-r * math.cos(A), -r * math.sin(A), 0)); pv = m + V((r * math.cos(A), r * math.sin(A), 0)); st_ = abs(math.sin(t * 8)) * (1.1 < t < 3.4) * .3
    guard(h, t, pk, 90 + a, armR=(V((-.5, -.95, 3.95)).lerp(V((-.75, -.55, 3.5)), g), (-1, .5, .1)), armL=(V((.55, -1.15, 4.1)).lerp(V((.1, -1.35, 3.6)), g), (1, .3, -.2)), legL=((.85, -.45, .46 + st_), (.4, -1, 0), (0, 0, 15)), face=MAD)
    bh(v, t, pv, -90 + a, spine=(6, 8 * math.sin(t * 5) * g, 0), armR=(V((-.8, -1.0, 4.6)).lerp(V((-.55, -1.35, 3.0)), g), (-1, .4, -.1), ((.3, -1, .1), (0, -.2, 1)) if g > .3 else None), armL=(V((.6, -1.1, 4.0)).lerp(V((1.6, -.2, 4.4)), ease((t - 1.3) / .3)), (1, .3, .1)), curlL=.6 - .5 * (t > 1.5), legR=((-.7, .3, .46 + .3 - st_ if st_ else .46), (-.3, -1, 0), (0, 0, -10)), face={**(MAD if t < 1.4 else WOW)}); d = t - 1.6; P['env'].location = pv + V((.5 * math.sin(A) + .1, .6, 3.4)); P['env'].rotation_euler = (0, 0, A)
    if d < 0: P['lighter'].location = hand(v, 'L') + V((0, 0, .25))
    else: k = min(d, 1.05); P['lighter'].location = V((4.4, 3.6, 5.2)).lerp(V((3.6, 2.4, .05)), k / 1.05) + V((0, 0, 3.4 * (k / 1.05) * (1 - k / 1.05))); P['lighter'].rotation_euler = (k * 11, k * 7, 0)
    P['puddle'].location = (3.6, 2.2, 0); w = t - 2.65; w > 0 and (setattr(P['ring'], 'location', (3.6, 2.4, .04)), setattr(P['ring'], 'scale', (.2 + 1.5 * w, .2 + 1.5 * w, 1)))
def headbutt(t, u, c, P):
    pour(P, t); v = c['bhairav']; b = ease((t - .5) / .4); k = ease((t - .95) / .13); r = ease((t - 1.4) / .5); bh(v, t, (4.6, 4.4, 0), -90, spine=(-8 * b * (1 - k) + 22 * k * (1 - r), 0, 0), chest=(14 * k * (1 - r), 0, 0), nod=-20 * b * (1 - k) + 26 * k * (1 - r), armR=((-.55, -1.35, 3.2), (-1, .4, -.1)), armL=((.8, -1.2, 3.6), (1, .3, 0)), face=MAD); P['env'].location = V((4.4, 5.1, 3.3)); P['env'].rotation_euler = (0, .3, 1.4)
    guard(c['kesariya'], t, (2.0, 4.4, 0), 90, look=0) if t < 1.05 else fly(c['kesariya'], t - 1.05, (2.0, 4.4, 0), (-1.6, 4.4, .6), .75, .9, 90)
def tug(t, u, c, P, m=0):
    T0 = t + 3 * m; pour(P, T0); v, r = c['bhairav'], c['tara']; x = .12 * math.sin(T0 * 7); q = ease((T0 - .5) / .7); w = V((3.1 + x, 6.6, 4.1)); tp = V((-.4, 8.4, 0)).lerp(V((1.5 + x, 6.7, 0)), q)
    bh(v, T0, (4.9 + x, 6.5, 0), -84, spine=(-6, 0, 0), armL=((.2, -1.45, 3.55), (1, .3, -.2)), curlL=.8, armR=((-1.2, -.4, 3.2), (-1, .4, 0)), face={**MAD, 'EyesWide': .4 * q}); guard(r, T0, tp, 90, spine=(-10 * q + 6, 0, 0), spaceL='root', spaceR='root', armL=(V((.55, -1.15, 4.1)).lerp(local(r, tp, 90, w + V((-.5, .12, 0))), q), (1, .3, -.2)), armR=(V((-.5, -.95, 3.95)).lerp(local(r, tp, 90, w + V((-.5, -.12, -.2))), q), (-1, .3, -.2)), look=-34 * ease((t - .1) / .3) * m, face=MAD); P['deed'].location = w; P['deed'].rotation_euler = (0, 1.57 + .05 * math.sin(T0 * 9), .1); P['deed'].scale = (.9, 1, .9)
    k = ease((T0 - 1.2) / 1.4); kk = V((-2.6, 3.6, 0)); (low if k < .5 else kneel)(c['kesariya'], T0, kk, 125, nod=4, armR=((-.7, -1.1, 1.6), (-1, .3, 0)), curl=.5, face=MAD)
def elbow(t, u, c, P):  # push, not pull: the grip opens
    pour(P, t); v, r, h = c['bhairav'], c['tara'], c['kesariya']; p = ease((t - .9) / .35); op = ease((t - 1.35) / .2); f = ease((t - 1.7) / .8); vp = V((4.9 - .5 * p, 6.5, 0)); w = V((3.1 - .6 * p, 6.6, 4.1)); tp = V((1.5 - .8 * p - .8 * f, 6.7 + .8 * f, 0)); mi = ease((t - 2.9) / .3) * (1 - ease((t - 3.5) / .4)); s = ease(t / .8)
    bh(v, t, vp + V((-.4 * mi, 0, 0)), -84 - 16 * mi, spine=(10 * p + 16 * mi, 0, 24 * mi), armL=(V((.2, -1.45, 3.55)).lerp(V((.6, -1.6, 3.8)), p), (1, .3, -.2)), curlL=.8 - .75 * op, armR=(V((-1.2, -.4, 3.2)).lerp(V((-1.3, .2, 4.6)), ease((t - 2.3) / .4)).lerp(V((.5, -1.75, 4.5)), mi), (-1, .3, .1)), curlR=1, face={**MAD, 'EyesWide': .8 * op * (1 - mi), 'MouthShout': .8 * mi})
    guard(h, t, V((5.6, 1.6, 0)).lerp(V((5.9, 3.9, 0)), s), 185, spaceL='root', spaceR='root', armR=(V((-.5, -1.0, 3.6)).lerp(V((-.35, -1.7, 3.3)), p * (1 - f)), (-1, .3, -.2)), armL=(V((.55, -1.1, 3.7)).lerp(V((.35, -1.7, 3.2)), p * (1 - f)), (1, .3, -.2)), curl=.4, face=MAD)
    hug = V((.2, -.75, 3.6)); guard(r, t, tp, 90 + 40 * f, spaceL='root', spaceR='root', armL=(local(r, tp, 90, w + V((-.5, .12, 0))).lerp(hug + V((.12, 0, 0)), f), (1, .3, -.2)), armR=(local(r, tp, 90, w + V((-.5, -.12, -.2))).lerp(hug - V((.3, 0, 0)), f), (-1, .3, -.2)), curl=.7, look=-20 * f, face=MAD if f < .5 else GRIN)
    if f < .6: P['deed'].location = w.lerp(tp + V((.6, -.3, 3.6)), f); P['deed'].rotation_euler = (0, 1.57, .1); P['deed'].scale = (.9 - .6 * f, 1, .9)
def finish(t, u, c, P):  # camera D: one shoulder, chest height
    T0 = t; pour(P, T0 * .4); v, h = c['bhairav'], c['kesariya']; q = min(1, T0 / .55); hit = .55; p = V((-3.6, 5.6, 0)).lerp(V((2.5, 5.6, 0)), q); d = max(0, T0 - hit); sq = min(1, d / .16)
    put(h, 'Run', (T0 * 1.9) % 1, at=p, yaw=90, spine=(28, 0, 22), chest=(14, 0, 26), curl=1, face={**MAD, 'MouthShout': .7}) if d == 0 else stand(h, T0, p + V((.6 * min(1, d / .5), 0, 0)), 90, spine=(26, 0, 24), chest=(12, 0, 26), armL=((.6, -.9, 3.4), (1, .3, -.2)), curl=1, legL=((.9, -1.1, .46), (.4, -1, 0), (0, 0, 10)), legR=((-.7, 1.0, .6), (-.3, -1, 0), (30, 0, -10)), face={**MAD, 'MouthShout': .7})
    if d == 0: bh(v, T0, (4.4, 5.6, 0), -90, spine=(10, 0, 20), armR=((.4, -1.6, 4.2), (-1, .3, .1)), curlR=1, face=MAD)
    else: fly(v, d, (4.4, 5.6, 0), (8.2, 8.4, .8), 1.15, 1.5, -90 + 0, -80, {**OUCH, 'EyesWide': .0})
def rollstop(t, u, c, P): pour(P, t); q = ease(t / 1.1); a = 540 * (1 - q); put(c['bhairav'], 'Jump', .5, at=V((4.6, 8.0, .95)).lerp(V((7.0, 12.0, .95)), q), tilt=(-90, a, 0), yaw=-50, curl=.2, hips=(0, 0, 0), legL=((.5, -.2, .6), (.3, -1, 0), (0, 0, 0)), legR=((-.5, .1, .7), (-.3, -1, 0), (0, 0, 0)), armL=((1.1, -.5, 2.8), (1, .3, 0)), armR=((-1.1, -.5, 2.8), (-1, .3, 0)), face={'EyesSqueeze': 1, 'BrowSad': .8, 'MouthTalk': .5})
def slow(t): return t if t < .5 else .5 + (t - .5) * .13 if t < 1.7 else .656 + (t - 1.7) * .95
w_ = lambda m: lambda t, u, c, P: words(t, u, c, P, m)
SHOTS = [
    Shot('wide', 6, wide, lambda t, u: (V((3.0 - 4 * u, -20 + 1.0 * u, 13.5 - 1.5 * u)), V((-.6, 1.5, .8)), 27), place='roof'),
    Shot('cross', 4, cross, lambda t, u: (V((7.4, -6.6, 2.4)), V((-1.6, -12.0, 3.9)), 25), hits=(1.25, 1.8), place='roof'),
    Shot('split', 5, split, lambda t, u: (V((-1.6 + 2 * u, -16.0, 7.0)), V((-1.6, -1.5, 2.2)), 29), place='roof'),
    Shot('palm_block', 6, palmblock, lambda t, u: (V((-2.4 + 13 * math.sin(math.radians(-28 + 52 * u)), 5.6 - 13 * math.cos(math.radians(-28 + 52 * u)), 4.4)), V((-1.6 - 1.0 * u, 5.8, 3.4)), 33), hits=(.85, 3.36), place='roof'),
    Shot('ac_flip', 4.5, flip, lambda t, u: (V((-3.0, -6.4, 4.2)), V((-5.2 + 1.4 * u, 6.6, 3.9)), 28), place='roof'),
    Shot('shove', 5.5, shove, lambda t, u: (V((-3.4, -4.2 + .6 * u, 4.0)), V((-9.2, 5.8, 3.0)), 32), hits=(.5, 2.65, 3.5), place='door'),
    Shot('feint', 5, feint, lambda t, u: (V((2.8 - .8 * u, -10.2, 3.9)), V((2.5 - .5 * u, 0, 3.7)), 40), hits=(1.62,), place='roof'),
    Shot('rana_line', 3, w_(0), lambda t, u: (V((-1.2, -5.0, 4.4)), V((3.9, .1, 4.4)), 50), [('rana', 'पुरानी आदत बदल ली', .6, 2.3)], place='roof'),
    Shot('tara_line', 3, w_(1), lambda t, u: (V((3.4, -5.0, 4.2)), V((.6, -.4, 4.25)), 50), [('tara', 'पर नज़र अभी भी चाबी पे है', .5, 2.6)], place='roof'),
    Shot('key_toss', 5.5, lambda t, u, c, P: toss(t if t < 1.0 else 1.0 + (t - 1.0) * .55 if t < 2.2 else 1.66 + (t - 2.2), u, c, P), lambda t, u: (V((1.6, -9.6, 2.4)), V((2.0, 0, 4.0 + 1.2 * ease((t - .7) / .4) - 1.6 * ease((t - 2.2) / .6))), 32), hits=(2.6,), place='roof'),
    Shot('railing', 5.5, lambda t, u, c, P: railing(t * .8, u, c, P), lambda t, u: (V((-4.8, -14.0, 3.2)), V((-8.4, -8.2, 2.6)), 38), place='roof'),
    Shot('lighter', 4, lighter, lambda t, u: (V((7.6, 3.2 + .6 * u, 4.4)), V((10.4, 11.2, 5.1)), 42 + 8 * u), place='lighter'),
    Shot('bones', 4, lambda t, u, c, P: lighter(t, u, c, P, 1), lambda t, u: (V((9.0, 3.8, 4.0)), V((10.5, 11.2, 5.4)), 44), [('bhairav', 'एक गली के लिए कितनी हड्डियाँ तुड़वाएगा', .5, 3.6)], place='lighter'),
    Shot('you_first', 3, answer, lambda t, u: (V((7.6, 5.9, 4.6)), V((2.7, 2.4, 4.4)), 40 + 4 * u), [('kesariya', 'गिनती कमज़ोर है', .4, 1.5), ('kesariya', 'तू शुरू कर', 1.9, 2.7)], place='roof'),
    Shot('cane_lock', 4.5, lock, lambda t, u: (V((3.2 + 2 * u, -7.6, 3.0)), V((3.2, 4.4, 3.3)), 32), hits=(2.65,), place='roof'),
    Shot('headbutt', 2.5, headbutt, lambda t, u: (V((1.6, -4.6, 3.9)), V((2.0 - .8 * u, 4.4, 3.8)), 31), hits=(1.05,), place='roof'),
    Shot('tug', 3, tug, lambda t, u: (V((1.6, -2.8, 4.2)), V((2.9, 6.6, 4.0)), 34), place='roof'),
    Shot('push_to_me', 4, lambda t, u, c, P: tug(t, u, c, P, 1), lambda t, u: (V((4.6, -1.6, 4.0)), V((2.0, 6.4, 4.0)), 42), [('tara', 'खींचा तो फटेगा', .5, 1.7), ('tara', 'मेरी तरफ़ धकेल', 2.1, 3.5)], place='roof'),
    Shot('elbow', 5, lambda t, u, c, P: elbow(t * .86, u, c, P), lambda t, u: (V((-1.8 + 1 * u, -2.6, 5.0)), V((3.4, 5.8, 3.7)), 33), hits=(1.3,), place='roof'),
    Shot('one_shoulder', 4, lambda t, u, c, P: finish(slow(t), u, c, P), lambda t, u: (V((3.6 + 2.2 * ease((t - 1.6) / 1.2), -5.0 - 1.6 * ease((t - 1.8) / 1), 3.0)), V((3.2 + 3.2 * ease((t - 1.6) / 1.2), 5.8, 3.6)), 34 + 24 * ease((t - .35) / .2) * (1 - ease((t - 1.6) / .4)), 5 * ease((t - .35) / .2) * (1 - ease((t - 1.6) / .4))), hits=(.62,), place='roof'),
    Shot('stops', 3.0, rollstop, lambda t, u: (V((2.6, 3.6, 3.6)), V((6.4, 11.0, 1.7)), 34), place='roof'),
]
