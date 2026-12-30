"""SEQ 07, 05:15-06:00, "पर्दे के पीछे": the father's film, the sun on the frame, and what Bhairav was really after."""
from scenes.common import *
CAST = ['kesariya', 'tara', 'aapa', 'bhairav', 'pita', 'chhota']
def build_set(place):
    P = {}
    if place == 'old': E.light('Old_Key', (1, 4, 10), 1500, (1, 1, 1), 5, aim=(5, 13, 3))
    if place == 'booth':
        T.booth(); st = E.mat('Steel', (.6, .62, .65), .25, .9); inn = E.mat('Box_In', (.16, .05, .04), .9); group(P, 'reel', [E.cyl((0, 0, z), (0, 0, z + .04), .62, st, 36, 'Prop') for z in (-.13, .09)] + [E.cyl((0, 0, -.09), (0, 0, .09), .48, E.mat('Film_Roll', (.05, .02, .012), .25), 36, 'Prop')] + [E.cyl((.36 * math.cos(i * 1.2566), .36 * math.sin(i * 1.2566), -.14), (.36 * math.cos(i * 1.2566), .36 * math.sin(i * 1.2566), -.131), .12, inn, 20, 'Prop') for i in range(5)])
        E.light('Flicker', (-3.6, 7.5, 5), 300, (1, .9, .7), 1.2, aim=(-1, 0, 4)); b = E.box((0, -9.5, 5), (22, .3, 11), E.mat('Booth_Wall', (.2, .13, .09), .95), 0, 0); b.visible_camera = False
    else:
        T.hall('house' if place == 'old' else 'show', (.95, .8, .6)); deed(P); wd = E.mat('Rot_Wood', (.2, .09, .04), .9); dk = E.mat('Hall_Dark', (.02, .015, .02)); go = E.mat('Trim_Gold', T.GOLD, .3, .8)
        E.box((7.9, 17.19, 5.2), (1.2, .12, 1.3), dk, 0, .02); group(P, 'panel', [E.box((0, 0, 0), (1.3, .16, 1.4), go, 0, .04, 'Prop')], (7.9, 17.1, 5.2)); sun_(P); group(P, 'chip1', [E.box((0, 0, 0), (.5, .1, .16), wd, 0, .02, 'Prop')]); group(P, 'chip2', [E.box((0, 0, 0), (.36, .1, .2), wd, 0, .02, 'Prop')])
        if place == 'old': bk = E.mat('Cam_Body', (.03, .03, .035), .4, .3); group(P, 'cam', [E.box((0, 0, 0), (.5, .9, .7), bk, 0, .06, 'Prop'), E.cyl((0, -.45, .05), (0, -.75, .05), .16, bk, 20, 'Prop'), E.cyl((.25, .1, 0), (.42, .1, 0), .05, bk, 10, 'Prop'), E.cyl((.42, .1, 0), (.42, .1, .28), .04, bk, 10, 'Prop')])
        else: E.light('Frame_Light', (6.2, 9.5, 8), 480, (1, .8, .55), 2, aim=(8.4, 16, 5)); E.box((0, 13.4, .55), (0.1, .1, .1), dk)
    return P
def sun_(P):
    go = E.mat('Sun_Gold', (1, .62, .15), .25, .7); group(P, 'sun', [E.cyl((0, 0, 0), (0, -.06, 0), .26, go, 28, 'Prop')] + [E.cyl((.33 * math.cos(i * .5236), -.03, .33 * math.sin(i * .5236)), (.5 * math.cos(i * .5236), -.03, .5 * math.sin(i * .5236)), .035, go, 8, 'Prop') for i in range(12)], (7.9, 17.0, 5.2))
def load(t, u, c, P): q = ease((t - .4) / 1.4); h = c['tara']; at = V((-1.6, 3.0, 0)); w = V((-2.6, 2.4, 4.0)).lerp(V((-3.35, 3.2, 5.0)), q); P['reel'].location = w; P['reel'].rotation_euler = (0, math.pi / 2, 0); P['reel'].rotation_mode = 'XYZ'; stand(h, t, at, -80, look=4, spaceL='root', spaceR='root', armR=(local(h, at, -80, w + V((.25, .5, 0))), (-1, .2, -.3)), armL=(local(h, at, -80, w + V((.25, -.5, 0))), (1, .2, -.3)), curl=.5, face={'BrowAngry': .3}); stand(c['kesariya'], t, (1.6, 3.6, 0), -46, look=-12, armR=((-.5, -1.0, 3.6), (-1, .3, -.4)), armL=((.5, -1.0, 3.5), (1, .3, -.4)), curl=.7, face={'BrowSad': .7, 'BrowUp': .4, 'EyesWide': .4})
FX = V((7.9, 17.1, 5.2)); PF = V((6.7, 14.8, 1.1))
def kid(t, u, c, P):
    h = c['chhota']; at = V((3.6, 11.9 - 1.0, 0)); a = 18 + 26 * ease((t - 1.5) / 1.8); g = .05 * math.sin(t * 14); ra = math.radians(a); w = at + V((math.sin(ra) * .95, -math.cos(ra) * .95, 3.35)); P['cam'].location = w; P['cam'].rotation_euler = (0, 0, ra); s = h.arm.scale[0]; stand(h, t * 1.5, at, a, spine=(4, 0, 4 * math.sin(t * 5)), nod=3 * math.sin(t * 6), spaceL='root', spaceR='root', armL=((.55, -1.25, 5.05 + g), (1, .2, -.5)), armR=((-.45, -1.25, 4.95), (-1, .2, -.5)), curl=.7, face={'MouthLaugh': .9, 'BrowUp': .8, 'EyesHappy': .8 * (math.sin(t * 2) > .3)})
def father(t, u, c, P):  # hides the envelope, notices the camera, laughs
    h = c['pita']; q = ease((t - .3) / 1.3); d = ease((t - 2.2) / .5); at = PF; a = 168 - 160 * d; w = V((7.3, 15.9, 5.1)).lerp(V((7.9, 17.25, 5.15)), q); P['env'].location = w if t < 2.0 else (0, 0, -9); P['env'].rotation_euler = (0, .1, 0); P['panel'].location = V((7.9 - 1.25 * (1 - ease((t - 1.6) / .5)), 17.1, 5.2)); P['sun'].location = P['panel'].location + V((0, -.1, 0)); g = math.sin(t * 4); sh = ease((t - 2.7) / .4)
    stand(h, t, at, a, look=-10 * d, nod=6 * sh * (.5 + .5 * g), spaceL='root', spaceR='root', armR=(local(h, at, a, V((7.5, 16.5, 5.1))).lerp(V((-.95, -.75, 4.35 + .05 * g)), sh), (-1, .2, -.3)), armL=(V((1.0, -.6, 3.0)).lerp(V((1.25, -1.2, 3.8 + .1 * g)), sh), (1, .4, -.4)), curl=.2, face={'BrowUp': .8 * d, 'EyesHappy': .8 * (t > 5.9), 'MouthLaugh': .7 * d, 'BrowSad': .2 * d})
def pry(t, u, c, P):  # present day: the cane under the gold trim, right at the sun
    a = V((9.9, 15.0, 1.1)); h = c['bhairav']; k = .5 + .5 * math.sin(t * 5); bh(h, t, a, 222, look=-8, nod=-4, spine=(8, 0, 6 * k), armR=((.1, -1.55, 4.0 + .15 * k), (-1, .3, -.2), ((.2, -1, .3), (0, .2, 1))), armL=((.8, -1.4, 4.4), (1, .3, -.2)), curlL=.3, face={'EyesAngry': .5, 'BrowAngry': 1, 'MouthLaugh': .3}); P['panel'].rotation_euler = (0, .05 * k, 0); P['sun'].rotation_euler = (0, .05 * k, 0)
def window(t, u, c, P, m=0): stand(c['tara'], t + 3, (-1.9, 5.4, 0), -58 + 70 * ease((t - .6) / .4) * (m == 0), look=(-10 if m else 12), spaceR='chest', armR=(V((-1.0, -.4, 2.8)).lerp(V((-1.0, -1.6, 4.2)), ease((t - .8) / .3) * (1 - ease((t - 2.6) / .4)) if m == 0 else 0), (-1, .3, -.3)), curlR=.2, face={**MAD, 'EyesWide': .4} if m == 0 else {'EyesWide': .8, 'BrowUp': .6}); stand(c['kesariya'], t + 3, (.9, 5.8, 0), -20 + 20 * m, look=-18 + 40 * m, face={'BrowAngry': .7, 'EyesWide': .5}); q = ease((t - .4) / .3) * m; stand(c['aapa'], t + 3, (3.1, 4.6, 0), -28, look=-8, armR=(V((-.9, -.4, 2.7)).lerp(V((-.4, -.9, 4.0)), q), (-1, .3, -.4)), armL=(V((.9, -.4, 2.7)).lerp(V((.4, -.9, 3.9)), q), (1, .3, -.4)), curl=.3, face={'EyesWide': .9 * m, 'BrowUp': .9 * m, 'BrowSad': .3})
def dash(t, u, c, P): put(c['tara'], 'Run', (t * 1.15) % 1, at=(9.4 - 1.6 * min(t, 2.6), -8.6 + 5.6 * t, 0), yaw=178, face={**MAD, 'MouthShout': .4}); pry(t, u, c, P)
def smash(t, u, c, P):  # the rotten wood breaks, the envelope drops into his palm
    h = c['bhairav']; a = V((9.9, 14.9, 1.1)); w1 = ease((t - .5) / .6); hit = 1.5; k = ease((t - 1.3) / .2); r = ease((t - 2.6) / .7); d = t - hit; f = ease((t - 4.2) / .9)
    bh(h, t, a, 222 + 100 * f, spine=(-8 * w1 + 22 * k * (1 - r), 0, 14 * k * (1 - r)), armR=(V((-.9, -.8, 3.4)).lerp(V((-1.2, .1, 5.6)), w1).lerp(V((.0, -1.6, 4.1)), k).lerp(V((-1.0, -.75, 2.95)), r), (-1, .4, -.1), ((.1, -.9 * (1 - r), .4 - 1.4 * r), (.3, -.4, .8)) if t > .2 else None), armL=(V((.8, -1.0, 3.4)).lerp(V((.55, -1.6, 3.6)), r).lerp(V((.95, -1.35, 3.9)), f), (1, .3, -.3), ((.1, -.8, .5), (0, .3, 1)) if r > .3 else None), curlL=.25 + .3 * f, face={'BrowAngry': 1, 'EyesAngry': .5 * (1 - f), 'MouthShout': .5 * k * (1 - r), 'MouthLaugh': .8 * f, 'BrowUp': .3 * f})
    if d > 0:
        P['panel'].location = FX + V((-.5 * d, -1.6 * d, max(-3.9, .6 * d - 5 * d * d))); P['panel'].rotation_euler = (min(d, .9) * 5, 0, d if d < .9 else .9); P['sun'].location = P['panel'].location + V((0, 0, .1)); P['sun'].rotation_euler = P['panel'].rotation_euler
        for i, n in enumerate(('chip1', 'chip2')): P[n].location = FX + V(((.8 - 1.7 * i) * d, -2.6 * d, max(-4.0, (2.4 + i) * d - 5 * d * d))); P[n].rotation_euler = (d * 9, d * 6, 0)
    p = hand(h, 'L') + V((-.05, -.1, .22)); P['env'].location = V((7.9, 17.0, 5.1)).lerp(p, ease((t - 2.2) / .8)) if t < 3.0 else p + V((0, 0, .15 * f)); P['env'].rotation_euler = (.3 * (1 - f), 0, .5 * f)
SHOTS = [
    Shot('load', 4, load, lambda t, u: (V((3.6 - .5 * u, -4.8, 5.0)), V((-1.7, 3.6, 4.5)), 40), place='booth'),
    Shot('kid', 4, kid, lambda t, u: (V((4.6, 5.0 + .3 * u, 3.6)), V((3.9, 10.9, 3.1)), 44), place='old', look='old'),
    Shot('father', 8, father, lambda t, u: (V((4.4 + .07 * math.sin(t * 3), 6.6, 4.9 + .06 * math.sin(t * 4.1))), V((7.0, 15, 5.3)), 40), [('pita', 'अरे मेरी भी खींच ली', 3.0, 4.6), ('pita', 'अब राज़ कैसे रखेगा छोटे', 5.3, 7.3)], place='old', look='old'),
    Shot('same_sun', 4, pry, lambda t, u: (V((4.4, 8.6 + .8 * u, 5.4)), V((8.5 - .5 * ease(u), 16.4, 5.5)), 40 + 16 * ease(u)), place='hall'),
    Shot('understand', 5.5, window, lambda t, u: (V((2.6, -3.6 + .5 * u, 4.6)), V((-.9, 5.4, 4.3)), 46), [('tara', 'उसने हमें छत पर भेजा', .7, 2.3), ('tara', 'उसे रील नहीं चाहिए थी', 2.9, 4.6)], place='booth'),
    Shot('the_lease', 5.5, lambda t, u, c, P: window(t, u, c, P, 1), lambda t, u: (V((.8, -3.0 + .5 * u, 4.3)), V((2.3, 4.8, 4.05)), 50), [('aapa', 'पट्टे की असल प्रति', .6, 2.2), ('aapa', 'इसी पर ट्रस्ट की मुहर है', 2.8, 4.7)], place='booth'),
    Shot('dash', 4, dash, lambda t, u: (V((3.2, -13.0 + 5 * u, 6.4)), V((7.6, 5.0 + 3 * u, 4.0)), 30), place='hall'),
    Shot('smash', 10, lambda t, u, c, P: smash(t * .82, u, c, P), lambda t, u: (V((3.6 - .4 * u, 6.8 - .3 * u, 4.6)), V((8.9 + .5 * u, 15.4, 5.4 + .3 * u)), 37 + 4 * u), hits=(1.83,), place='hall'),
]
