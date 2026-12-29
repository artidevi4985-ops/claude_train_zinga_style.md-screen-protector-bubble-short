"""SEQ 05, 02:30-04:00, "बालकनी का रास्ता": the first big fight. Hall floor, balcony, stairs, and the leap from sequence 01 again."""
import math, bpy
from mathutils import Vector as V, Euler
import environments as E, noor_talkies as T
from film import Shot, stand, put, local, ease
from scenes import seq03 as Q, seq01 as S1
CAST = ['kesariya', 'tara', 'aapa', 'bunty', 'rana', 'gunda1', 'gunda2', 'gunda3', 'gunda4']
SX = Q.SX; BZ = 6.85; MAD = {'BrowAngry': .8, 'EyesAngry': .6}; OUCH = {'EyesSqueeze': 1, 'MouthShout': .6, 'BrowSad': .6}
def build_set(place):
    if place == 'roof': return S1.build_set()
    T.hall('house'); P = {}; wd = E.mat('Lathi', (.55, .3, .1), .6); rd = E.mat('Prop_RedBox', (.6, .02, .015), .4); go = E.mat('Trim_Gold', T.GOLD, .3, .8); st = E.mat('Can_Steel', (.62, .64, .68), .22, .95)
    def group(n, parts):
        e = bpy.data.objects.new('Prop_' + n, None); bpy.context.scene.collection.objects.link(e); P[n] = e
        for o in parts: o.parent = e
        e.location = (0, 0, -9); return e
    group('box', [E.box((0, 0, .3), (1.5, 1.0, .6), rd, 0, .05, 'Prop')]); group('lid', [E.box((0, 0, 0), (1.56, 1.06, .16), rd, 0, .05, 'Prop'), E.box((0, -.54, -.1), (.3, .06, .26), go, 0, .02, 'Prop')])
    for n in ('s1', 's2', 's3'): group(n, [E.cyl((0, 0, -1.1), (0, 0, 1.1), .085, wd, 14, 'Prop')])        # half sticks: s1+s2 make one whole
    group('can', [E.cyl((0, 0, -.13), (0, 0, .13), .62, st, 40, 'Prop'), E.cyl((0, 0, .13), (0, 0, .2), .36, E.mat('Can_Label', (.65, .05, .03), .6), 30, 'Prop')])
    group('tk', [E.box((0, 0, 0), (.42, .02, .24), E.mat('Ticket', (.95, .8, .5), .8), 0, 0, 'Prop')]); group('tk2', [E.box((0, 0, 0), (.42, .02, .24), E.mat('Ticket', (.95, .8, .5), .8), 0, 0, 'Prop')])
    if place == 'balcony':
        w = E.mat('Door_Wood', (.3, .12, .04), .5); E.box((0, -18.4, BZ + 3.6), (31, .3, 7.4), E.mat('Hall_Wall', T.TEAL, .9), 0, 0); E.box((4.2, -18.15, BZ + 3), (3.9, .1, 6.2), E.mat('Hall_Dark', (.02, .015, .02)), 0, 0)
        for s, n in ((-1, 'dl'), (1, 'dr')): group(n, [E.box((-s * .97, 0, 3), (1.9, .2, 6), w, 0, .05, 'Prop'), E.box((-s * .97, .12, 3), (1.3, .08, 4.6), w, 0, .05, 'Prop')]); P[n].location = (4.2 + s * 1.95, -18.0, BZ)
        E.light('Balcony', (0, -9, 13), 900, (1, .82, .6), 4, aim=(1, -16, 8)); E.light('Balcony_Rim', (10, -15, 12.5), 420, (.7, .8, 1), 3, aim=(2, -16, 9))
    else: E.light('Stairs', (7, -1, 11.5), 800, (1, .84, .64), 3, aim=(13.5, -6.5, 5)); E.light('Fight', (0, -3, 12), 700, (1, .86, .66), 5, aim=(0, 6, 2))
    return P
def hand(h, k='R'): bpy.context.view_layer.update(); return h.arm.matrix_world @ h.arm.pose.bones['middle2.' + k].head
def stick(P, h, d, n=('s1', 's2'), k='R', off=.75):  # whole stick in a hand, pointing along d
    d = V(d).normalized(); p = hand(h, k); q = d.to_track_quat('Z', 'Y').to_euler()
    for i, m in enumerate(n): P[m].location = p + d * (off + (i * 2 - 1) * 1.08 if len(n) == 2 else off); P[m].rotation_euler = q
def leap(h, t, a, b, T_, top, yaw, **kw): u = max(0, min(1, t / T_)); at = V(a).lerp(V(b), u) + V((0, 0, top * 4 * u * (1 - u))); put(h, 'Jump' if 0 < u < 1 else 'Fight', .45 if 0 < u < 1 else 0, at=at, yaw=yaw, face=MAD, **kw)
def fly(h, t, a, b, T_, top, yaw, turn=-85, face=OUCH):  # knocked back: flies, lands, slides
    u = max(0, min(1, t / T_)); at = V(a).lerp(V(b), u ** .8) + V((0, 0, top * 4 * u * (1 - u))); r = ease(u * 1.15); fl = .5 * (1 - u)
    put(h, 'Jump', .5, at=at, yaw=yaw, tilt=(turn * r, 0, 0), hips=(0, 0, 0), curl=.2, legL=((.75, -.5 * r - .1, .7 + fl), (.3, -1, 0), (0, 0, 10)), legR=((-.7, -.2 * r, .55), (-.3, -1, 0), (0, 0, -10)), armL=((1.7, -.4, 4.6), (1, .3, .2)), armR=((-1.7, -.7, 4.3), (-1, .3, .2)), face=face)
def slump(h, t, at, yaw, **kw): Q.sit(h, t * .5, at, yaw, nod=22 + 2 * math.sin(t * 3), armL=((1.3, -.2, 1.9), (1, .5, 0)), armR=((-1.3, -.2, 1.9), (-1, .5, 0)), face={'EyesSad': .8, 'BrowSad': .8, 'MouthTalk': .3}, **kw)
def guard(h, t, at, yaw, **kw): b = math.sin(t * 7) * .05; stand(h, t * 2, at, yaw, **{**dict(armL=((.55, -1.15, 4.1 + b), (1, .2, -.6)), armR=((-.5, -.95, 3.95 - b), (-1, .2, -.6)), curl=1, spine=(6, 0, 0), legL=((.85, -.45, .46), (.4, -1, 0), (0, 0, 15)), legR=((-.75, .45, .46), (-.3, -1, 0), (0, 0, -20)), face=MAD), **kw})
def carry(h, t, P, at, yaw, x=0, **kw): a = math.radians(yaw); w = V(at) + V((math.sin(a) * 1.25 + x * math.cos(a), -math.cos(a) * 1.25 + x * math.sin(a), 2.75)); P['box'].location = w; P['box'].rotation_euler = (0, 0, a); P['lid'].location = w + V((0, 0, .66)); P['lid'].rotation_euler = (0, 0, a); stand(h, t, at, yaw, **{**dict(armL=((.86 + x, -1.25, 3.0), (1, .4, -.3)), armR=((-.86 + x, -1.25, 3.0), (-1, .4, -.3)), curl=.3), **kw})
K = V((-.5, 6.0, 0))
def s1(t, u, c, P):  # two men vault the seats, the box slides to the left hand
    x = .9 * ease((t - 1.6) / .5); carry(c['kesariya'], t, P, K, 10 * math.sin(t), x, look=30 * math.sin(t * 1.4), spine=(4, 0, 0), legL=((.85, -.35, .46), (.4, -1, 0), (0, 0, 15)), legR=((-.8, .4, .46), (-.3, -1, 0), (0, 0, -20)), face=MAD)
    for n, x0, d, tx in (('gunda1', -5.4, .6, -4.6), ('gunda2', 4.2, 1.1, 3.6)):
        g = c[n]; tt = t - d; yw = math.degrees(math.atan2(K.x - tx, -(K.y - 2.6)))
        if tt < 1.0: put(g, 'Run', (t * 1.3) % 1, at=(x0, -5.6 + 3.0 * max(0, tt), 0), yaw=180, face=MAD)
        elif tt < 2.0: leap(g, tt - 1, (x0, -2.6, 0), (tx, 2.6, 0), 1.0, 2.7, 180)
        else: guard(g, t, (tx, 2.6, 0), yw)
    stick(P, c['gunda2'], (.25, -.1, 1), off=.8)
def s2(t, u, c, P):  # Kesariya folds a seat down and ducks; the stick from behind breaks on its back
    x = SX(4); hit = 2.0; q = ease((t - 1.45) / .4); up = ease((t - 3.2) / .7); d = q * (1 - up)
    P['box'].location = (x - 2.4, 2.2, 0); P['lid'].location = (x - 2.4, 2.2, .66); stand(c['kesariya'], t, (x, 1.7, 0), 0, hips=(0, .1, -.04 - 1.0 * d), spine=(6 + 24 * d, 0, 0), chest=(4 + 12 * d, 0, 0), nod=-14 * d, look=0, armL=((.95, -1.1, 3.0 - .5 * d), (1, .3, -.2)), armR=((-.8, -1.2, 2.9 - .7 * d), (-1, .3, -.2)), curl=.6, legL=((.95, -.5, .46), (.6, -1, 0), (0, 0, 20)), legR=((-.95, .45, .46), (-.6, -1, 0), (0, 0, -24)), face={**MAD, 'EyesWide': .5 * (1 - q)})
    g = c['gunda2']; a = ease((t - .5) / .7); b = ease((t - 1.75) / .25); stand(g, t, (x + .3, 4.6 - .9 * b, 0), 0, spine=(-8 * a + 34 * b, 0, 0), chest=(-8 * a + 22 * b, 0, 0), curl=1, armR=(V((-.6, -1.0, 3.4)).lerp(V((-.35, .1, 6.1)), a).lerp(V((-.3, -1.7, 4.1)), b), (-1, .2, .1)), armL=(V((.6, -1.0, 3.4)).lerp(V((.35, .1, 6.1)), a).lerp(V((.3, -1.7, 4.1)), b), (1, .2, .1)), legL=((.8, -.6, .46), (.4, -1, 0), (0, 0, 10)), legR=((-.8, .5, .46), (-.4, -1, 0), (0, 0, -15)), face={**MAD, 'MouthShout': a * (1 - b), 'EyesWide': ease((t - 2.4) / .2), 'BrowUp': ease((t - 2.4) / .2)})
    dr = V((0, .8, .6)).lerp(V((0, .55, 1)), a).lerp(V((0, -1, -.12)), b); stick(P, g, dr, off=.9)
    if t > hit: w = t - hit; P['s2'].location = P['s2'].location + V((1.1 * w, -2.6 * w, 4.6 * w - 6.5 * w * w)) if w < .9 else V((x + 1.6, -1.6, 2.0)); P['s2'].rotation_euler = (w * 9 if w < .9 else 1.45, w * 5 if w < .9 else .3, .6)
def s3(t, u, c, P): g = c['gunda2']; stand(g, t * .6, (SX(4) + .5, 4.1, 0), 0, look=-6, nod=8, armR=((-.55, -1.1, 3.9), (-1, .2, -.3)), curl=1, face={'EyesWide': .7, 'BrowUp': .8, 'BrowSad': .4}); stick(P, g, (.15, -.4, 1), ('s1',), off=.55); stand(c['kesariya'], t, (SX(4), 1.6, 0), 0, look=-20 * ease((t - 2.6) / .5) + 14 * ease((t - 1.0) / .5), nod=14 * ease((t - .8) / .5) * (1 - ease((t - 2.5) / .4)), armL=((.95, -1.25, 3.6), (1, .3, -.2)), curl=.2, face={'BrowSad': .6 * (1 - ease((t - 5.6) / .5)), 'BrowAngry': .9 * ease((t - 5.6) / .5), 'BrowUp': 0, 'MouthFrown': .8})
def s4(t, u, c, P):  # shoulder charge
    h, g = c['kesariya'], c['gunda1']; hit = 1.55; a = V((3.4, 6.2, 0)); b = V((-1.7, 6.2, 0)); r = min(1, max(0, (t - .5) / 1.05)); p = a.lerp(b, r); w = V((-3.0, 6.2, 0))
    if t < .5: guard(h, t, a, -90)
    elif t < hit: put(h, 'Run', (t * 1.6) % 1, at=p, yaw=-90, spine=(26, 0, -20), chest=(12, 0, -26), face=MAD)
    else: k = ease((t - 2.4) / .6); stand(h, t, b, -90 + 40 * k, spine=(24 * (1 - k), 0, -16 * (1 - k)), chest=(12 * (1 - k), 0, -26 * (1 - k)), armL=((.6, -.9, 3.2), (1, .2, -.4)), curl=.9, legL=((.9, -.9, .46), (.4, -1, 0), (0, 0, 15)), legR=((-.8, .8, .46), (-.3, -1, 0), (0, 0, -20)), face=MAD)
    if t < hit: guard(g, t, w, 90)
    else: fly(g, t - hit, w, (-8.0, 6.2, .75), .85, 1.5, 90)
def s5(t, u, c, P):  # duck, turn at the waist, and seat him in his friend's lap
    h, g = c['kesariya'], c['gunda2']; lap = V((SX(2), -.35, 0)); slump(c['gunda1'], t, (SX(2), -.05, 0), 180); sw = ease((t - 1.0) / .35); d = ease((t - .95) / .2) * (1 - ease((t - 1.6) / .3)); at = V((-1.2, 4.6, 0)); sp = ease((t - 2.4) / .9)
    if t < 5.2:
        q = ease((t - 4.0) / 1.1); go = V((-3.6, 4.4, 0)).lerp(V((SX(2) + .6, 2.1, 0)), q); stand(h, t, at.lerp(V((-3.2, 3.2, 0)), sp), -90 + 45 * sp + 20 * q, hips=(0, 0, -.05 - .95 * d - .15 * sp), spine=(8 + 18 * d, 0, -30 * sp * (1 - q) + 25 * q), chest=(4 + 10 * d, 0, -20 * sp * (1 - q) + 15 * q), armL=(V((.6, -1.1, 3.9)).lerp(V((.75, -1.55, 3.3)), sp), (1, .2, -.4)), armR=(V((-.5, -.9, 3.9)).lerp(V((-.65, -1.55, 3.3)), sp), (-1, .2, -.4)), curl=1 - .6 * sp, legL=((.95, -.5, .46), (.6, -1, 0), (0, 0, 20)), legR=((-.95, .45, .46), (-.6, -1, 0), (0, 0, -24)), face=MAD)
        stand(g, t, go, 90 - 100 * sw * (1 - sp) * .4 + 260 * sp * .5, spine=(6 + 14 * sw, 0, 0), chest=(0, 0, 50 * sw * (1 - sp)), armR=(V((-1.4, .4, 4.4)).lerp(V((.7, -1.6, 4.5)), sw), (-1, .2, .1)), armL=((1.5, -.3, 3.6), (1, .4, .1)), curl=1 - .7 * sp, legL=((.7, -.5, .46 + .3 * abs(math.sin(t * 9)) * sp), (.4, -1, 0), (0, 0, 10)), legR=((-.7, .4, .46 + .3 * abs(math.cos(t * 9)) * sp), (-.4, -1, 0), (0, 0, -10)), face=MAD if sp < .3 else {'EyesWide': 1, 'BrowUp': 1, 'MouthShout': .5})
    else:
        v = t - 5.2; k = ease(v / .7); stand(h, t, V((-3.2, 3.2, 0)), -25 + 25 * ease((t - 6.6) / .6), spine=(20 * (1 - ease((v - .6) / .5)), 0, 0), armL=(V((.75, -1.7, 3.4)).lerp(V((.8, -.9, 3.0)), ease((v - .6) / .5)), (1, .2, -.4)), armR=(V((-.65, -1.7, 3.4)).lerp(V((-.8, -.9, 3.3)), ease((v - .6) / .5)), (-1, .2, -.4)), curl=.3, face={'BrowUp': .5, 'MouthLaugh': .6 * ease((v - .9) / .4)})
        if v < .7: fly(g, v, (SX(2) + .5, 2.1, 0), lap + V((0, .3, .55)), .9, .7, 180, -18)
        else: slump(g, t + 2, lap + V((.42, 1.0, .72)), 172)
def s6(t, u, c, P):  # Bunty tears both tickets
    slump(c['gunda1'], t, (SX(2), -.05, 0), 180); slump(c['gunda2'], t + 2, (SX(2) + .42, .65, .72), 172); r = ease((t - 2.2) / .25); at = (SX(2) + 2.9, 2.2, 0); h = c['bunty']; g = .04 * math.sin(t * 11); a, b = V((.2 + .5 * r, -1.35, 4.05 + g)), V((-.2 - .5 * r, -1.35, 4.05 - g)); stand(h, t * 1.4, at, 205, look=24 * ease((t - 3.4) / .4), nod=8 * (1 - r), spaceL='root', spaceR='root', armL=(a, (1, .2, -.6)), armR=(b, (-1, .2, -.6)), curl=.75, face={'BrowUp': .4 + .4 * r, 'BrowAngry': .4 * (1 - r), 'MouthLaugh': .4})
    P['tk'].location = hand(h, 'L') + V((0, 0, .22)); P['tk2'].location = hand(h, 'R') + V((0, 0, .22)); P['tk'].rotation_euler = (0, .35 * r, .5); P['tk2'].rotation_euler = (0, -.35 * r, .5)
def s7(t, u, c, P):  # Tara swings under the rail and hooks the stick between his feet
    h, g = c['tara'], c['gunda3']; bar = V((-1.5, -13.2, BZ + 2.15)); hit = 2.6
    for s in (-1, 1): P['dl' if s < 0 else 'dr'].rotation_euler = (0, 0, -s * 1.9)
    if t < 1.4: put(h, 'Run', (t * 1.1) % 1, at=(-1.5, -15.0 + 1.2 * ease(t / 1.4) , BZ), yaw=180, face=MAD)
    elif t < 3.4:
        q = (t - 1.4) / 2.0; a = math.radians(-20 + 115 * math.sin(q * math.pi) * (1 if q < .5 else 1)); an = 105 * math.sin(q * math.pi); R = Euler((math.radians(-an), 0, 0)).to_matrix(); loc = bar - R @ V((0, -.35, 5.6)); put(h, 'Jump', .5, at=loc, tilt=(-an, 0, 0), yaw=0, spaceL='root', spaceR='root', hips=(0, 0, 0), curl=.95, armL=((.55, -.37, 5.9), (1, .3, 0)), armR=((-.55, -.37, 5.9), (-1, .3, 0)), legL=((.3, -.55 - .6 * math.sin(q * math.pi), 1.0), (.2, -1, 0), (30, 0, 0)), legR=((-.3, -.45 - .6 * math.sin(q * math.pi), .8), (-.2, -1, 0), (30, 0, 0)), face=MAD)
    else: guard(h, t, (-1.5, -14.6, BZ), 118)
    gx = V((2.2, -15.2, BZ))
    if t < hit: guard(g, t, gx + V((1.4 * (1 - ease(t / 1.6)), 0, 0)), -90); stick(P, g, (-.8, 0, .5), off=.7)
    else:
        v = t - hit; k = min(1, v / .5); put(g, 'Jump', .5, at=gx + V((-.6 * k, 0, .3 * math.sin(k * math.pi))), yaw=-90, tilt=(84 * ease(k), 0, 0), curl=.1, armL=((1.1, -.8, 5.4), (1, .3, 0)), armR=((-1.1, -.8, 5.4), (-1, .3, 0)), legL=((.4, .2, .5), (.2, -1, 0), (30, 0, 0)), legR=((-.4, .4, .7), (-.2, -1, 0), (30, 0, 0)), face=OUCH)
        P['s1'].location = gx + V((.2, .3, .18)); P['s1'].rotation_euler = (1.5, 0, .2); P['s2'].location = gx + V((.6, 2.2, .18)); P['s2'].rotation_euler = (1.5, 0, .2)
def s8(t, u, c, P):  # the fourth man: both palms on the door
    h, g, g3 = c['tara'], c['gunda4'], c['gunda3']; cl = ease((t - 4.0) / .55); X = 4.2
    P['dl'].rotation_euler = (0, 0, 1.9 * (1 - cl)); P['dr'].rotation_euler = (0, 0, -1.9 * (1 - cl)); j = math.exp(-7 * max(0, t - 4.5)) * .05 * (t > 4.5) * math.sin(t * 50) + sum(math.exp(-9 * (t - b)) * .06 * math.sin((t - b) * 45) for b in (6.6, 7.3) if t > b)
    for n in ('dl', 'dr'): P[n].location.y = -18.0 + j
    back = ease((t - 2.4) / .9); y = -14.9 - 1.75 * ease((t - 2.2) / 1.6)
    if cl < .98: guard(g, t, (X - .6, -16.6 - 2.6 * back, BZ), 180 if t > 1 else 175, face=MAD if back < .2 else {'EyesWide': 1, 'BrowUp': 1}); guard(g3, t + 1, (X + .9, -17.6 - 1.6 * back, BZ), 180, face={'EyesSad': .6, 'BrowSad': .7})
    p = ease((t - 2.3) / .6) * (1 - ease((t - 5.4) / .5)); f = ease((t - 5.6) / .7); stand(h, t, (X, y, BZ), 0 + 160 * f, hips=(0, -.15 * p, -.1 - .25 * p), spine=(6 + 14 * p, 0, 0), chest=(4 + 8 * p, 0, 0), armL=(V((.6, -1.1, 4.0)).lerp(V((.85, -1.75, 4.15)), p).lerp(V((.9, -.45, 2.85)), f), (1, .3, -.3), ((0, -.25, 1), (0, -1, .2)) if p > .5 else None), armR=(V((-.55, -1.0, 3.9)).lerp(V((-.85, -1.75, 4.15)), p).lerp(V((-.9, -.45, 2.85)), f), (-1, .3, -.3), ((0, -.25, 1), (0, -1, .2)) if p > .5 else None), curl=.9 - .85 * p - .3 * f, legL=((.8, -.6, .46), (.4, -1, 0), (0, 0, 12)), legR=((-.7, .6, .46), (-.3, -1, 0), (0, 0, -15)), face=MAD if f < .5 else {'MouthLaugh': .5, 'BrowUp': .5})
R9, A9 = V((-9.6, 6.4, 0)), V((-5.4, 6.0, 0))
def s9(t, u, c, P): q = ease((t - .3) / .7); w = min(1, max(0, (t - 1.7) / 3.0)); stand(c['rana'], t, R9 + V((1.2 * ease((t - 2.2) / 1.6), 0, 0)), 20 + 70 * q, curl=.95, armR=((-.6, -1.0, 3.5), (-1, .2, -.5)), face=MAD); off = V((8.0 * w, -2.0 * w, 0)); (put(c['bunty'], 'Run', (t * .9) % 1, at=A9 + V((1.7, .3, 0)) + off, yaw=76, armR=((-1.0, .7, 3.1), (-1, .5, 0)), face={'EyesWide': 1, 'BrowUp': 1, 'MouthShout': .5}) if w > 0 else stand(c['bunty'], t * 2, A9 + V((1.7, .3, 0)), -60, armR=((-.9, -1.1, 3.2), (-1, .3, 0)), face={'EyesWide': 1, 'BrowUp': 1})); (put(c['aapa'], 'Walk', (t * 1.5) % 1, at=A9 + off, yaw=76, armL=((.8, -1.3, 3.3), (1, .4, 0)), face={'BrowSad': .6}) if w > 0 else stand(c['aapa'], t, A9, -50, nod=4, face={'BrowAngry': .5}))
def s10(t, u, c, P): up = V((9.6, 2.2, 0)); a = ease((t - 4.4) / .4); stand(c['rana'], t, (6.9, 3.0, 0), 60, look=6, nod=-8, curl=.95, armR=((-.6, -1.0, 3.6), (-1, .2, -.5)), face=MAD); stand(c['tara'], t, (10.4, 2.0, .9), -62, look=4, nod=6 + 3 * a, armL=((.62, -.55, 3.0), (1, .5, 0)), armR=(V((-.95, -.42, 2.85)).lerp(V((-.75, -1.6, 3.9)), a), (-1, .4, -.2)), curl=.6, face={'BrowUp': .6, 'MouthLaugh': .4})
def s11(t, u, c, P):  # Rana catches him on the stairs; the box bursts and the film can rolls out
    h, r = c['kesariya'], c['rana']; st = lambda k: V((13.6, -3.4 - k * .82, .56 + k * .55)); hit = 1.7; k = 4 + 1.5 * min(1, t / 1.4)
    if t < hit: carry(h, t, P, st(k), 0 if t < 1 else 0, .3, nod=-4, legL=((.45, -.7, .46 + .5), (.2, -1, 0), (0, 0, 5)), legR=((-.45, .3, .46), (-.2, -1, 0), (0, 0, -5)), face=MAD)
    else: q = ease((t - hit) / .3); stand(h, t, st(k), 90 * q, spine=(0, 0, 30 * q), armL=((.8, -1.2, 4.2), (1, .3, .1)), armR=((-1.2, -.3, 3.8), (-1, .3, .2)), curl=.9, legL=((.6, -.4, .46), (.3, -1, 0), (0, 0, 5)), legR=((-.5, .4, .46), (-.2, -1, 0), (0, 0, -5)), face={**MAD, 'EyesWide': .5}); w = t - hit; p = st(k) + V((-1.2, -1.0, 2.8)); P['box'].location = p + V((-1.6 * w, .6 * w, max(-2.8, 2.6 * w - 6 * w * w))); P['box'].rotation_euler = (w * 3, w * 4, 0) if w < .9 else (2.7, 3.6, 0); P['lid'].location = p + V((-2.6 * w, 1.5 * w, max(-3, 3.6 * w - 6 * w * w))); P['lid'].rotation_euler = (w * 6, w * 2, w); P['can'].location = p + V((.2 * w, -1.7 * w, max(-1.0, 3.4 * w - 5 * w * w) + .45 * max(0, w - .8))); P['can'].rotation_euler = (w * 5, math.pi / 2, 0)
    stand(r, t, st(1.6 + .9 * ease((t - .6) / .9)), 0, nod=-10, spine=(10, 0, 0), armR=(V((-.6, -1.0, 3.6)).lerp(V((-.3, -1.75, 4.5)), ease((t - 1.0) / .5)), (-1, .2, -.3)), curlR=.9 if t > 1.5 else .2, armL=((.9, -.8, 3.6), (1, .2, -.4)), legL=((.45, -.7, .96), (.2, -1, 0), (0, 0, 5)), legR=((-.45, .3, .46), (-.2, -1, 0), (0, 0, -5)), face={**MAD, 'MouthShout': .4 * ease((t - 1) / .4)})
def d1(t, u, c, P): S1.a2(.25 + t * .62, u, c, P)
def d2(t, u, c, P): S1.a3(t, u, c, P)
def d3(t, u, c, P): S1.a7(t + 3, 1, c, P)
def d4(t, u, c, P): S1.a4(t + 5, u, c, P)
def d5(t, u, c, P): S1.a7(t + 6, 1, c, P); c['kesariya'].talk
E1 = S1.EDGE
def orbit(t, u): a = math.radians(-62 + 78 * ease(u)); return V((K.x + 13.5 * math.sin(a), K.y - 13.5 * math.cos(a) + 1.5, 5.2 + 1.2 * u)) if K.y - 13.5 * math.cos(a) + 1.5 > -12 else V((0, -12, 6)), V((-.4, 4.4, 2.9)), 25
SHOTS = [
    Shot('orbit', 6, s1, orbit, place='hall'),
    Shot('seat_break', 5, s2, lambda t, u: (V((8.2 - .6 * u, -3.4, 5.3)), V((1.8, 2.0, 3.0)), 31), hits=(2.0,), place='hall'),
    Shot('repaired', 7, s3, lambda t, u: (V((.2, -5.2 + .4 * u, 4.9)), V((1.9, 1.9, 4.2)), 44), [('kesariya', 'ये सीट आपा ने कल ही ठीक कराई थी', 3.0, 5.4)], place='hall'),
    Shot('shoulder', 6, s4, lambda t, u: (V((-2.4 - 1.6 * u, -6.2, 6.5)), V((-2.4 - 1.6 * u, 6.2, 2.9)), 30), hits=(1.55, 2.4), place='hall'),
    Shot('lap', 10, s5, lambda t, u: (V((-9.6 + 1.2 * u, 11.0, 5.6)), V((-3.4 - 1.2 * u, 2.4, 2.7)), 30), hits=(5.9,), place='hall'),
    Shot('tickets', 8, s6, lambda t, u: (V((-6.4, 9.6 - .7 * u, 4.6)), V((-4.4, 1.4, 3.4)), 37), [('bunty', 'इंटरवल में उठना अब', 3.4, 5.2)], place='hall'),
    Shot('swing', 8, s7, lambda t, u: (V((-3.4 + 1.6 * u, -3.4, 9.6)), V((.2, -14.4, BZ + 2.2)), 30), hits=(2.6, 3.1), place='balcony'),
    Shot('door', 11, s8, lambda t, u: (V((-3.8 + .7 * u, -14.0, BZ + 3.9)), V((3.9, -16.7, BZ + 3.1)), 29), hits=(4.5, 6.6, 7.3), place='balcony'),
    Shot('aapa_out', 5, s9, lambda t, u: (V((-4.2 + 2.5 * u, -5.6, 6.6)), V((-5.6 + 3.6 * u, 6, 3.1)), 31), place='hall'),
    Shot('banter', 8, s10, lambda t, u: (V((6.8, -6.4 + .5 * u, 6.2)), V((8.7, 2.4, 4.25)), 40), [('rana', 'ऊपर किसे बचाएगी', .9, 2.5), ('tara', 'तुझे', 3.7, 4.3), ('tara', 'नीचे गिरेगा तो', 5.1, 6.6)], place='hall'),
    Shot('stairs', 5, s11, lambda t, u: (V((3.6, 1.0, 7.4)), V((13.2, -6.2, 6.0)), 32), hits=(1.7,), place='hall'),
    Shot('leap', 4, d1, lambda t, u: (V((10.5 - 1.5 * u, E1 - 7 + 1.0 * u, 2.2)), V((0, E1 + .2 - 1.6 * u, 3.0 - .8 * u)), 31, 4), place='roof'),
    Shot('side_wide', 3, d2, lambda t, u: (V((13.0, E1 - 7.5, 1.2)), V((.2, E1 - .4, -.4)), 30), hits=(.05,), place='roof'),
    Shot('empty', 1.4, d3, lambda t, u: (V((-1.3, E1 - 7.2, -4.9)), V((-.35, E1 - 1.3, -4.2)), 46), [('kesariya', 'खाली है', .2, 1.0)], place='roof'),
    Shot('let_go', 1.4, d4, lambda t, u: (V((-2.4, E1 - 6.2, .3)), V((.3, E1 + 1.0, 2.9)), 44), [('tara', 'बढ़िया अब छोड़ दे', .1, 1.3)], place='roof'),
    Shot('the_can', 1.2, d5, lambda t, u: (V((-1.0, E1 - 6.0, -4.9)), V((-.35, E1 - 1.3, -4.1)), 52), [('kesariya', 'डिब्बा ना', .2, 1.0)], place='roof'),
]
