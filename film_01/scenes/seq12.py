"""SEQ 12, 09:45-10:00, "सीट": the free seats behind Kesariya, and the hair in front of him."""
from scenes.common import *
CAST = ['kesariya', 'tara', 'aapa', 'bunty', 'moh1', 'moh2', 'moh3', 'moh4']; X = SX(4)
def build_set(place):
    T.hall('house' if place == 'note' else 'show'); P = {}; pa = E.mat('Note', (1, .93, .7), .9); ink = E.mat('Paper_Ink', (.1, .06, .05), .8); e = group(P, 'note', [E.box((0, 0, 0), (1.75, .02, 1.05), pa, 0, 0, 'Prop')], (X, -2.16, 2.9))
    T.sign('note', (0, -.02, 0), 1.0, (.12, .05, .04), prefix='Prop_Sign').parent = e
    E.light('Crowd', (1, 6, 9), 900, (1, .9, .78), 6, aim=(1.5, -4, 3)); E.light('Back', (2, -9, 9), 420, (1, .85, .65), 4, aim=(2, -2, 3)); return P
def note(t, u, c, P): b = c['bunty']; at = V((X + 1.75, -3.6, 0)); q = ease((t - .4) / .5); pr = .05 * math.sin(max(0, t - 1.0) * 12) * (1.0 < t < 2.1); d = ease((t - 2.3) / .5); w = V((X + .7, -2.35, 3.2 + pr)); stand(b, t, at, 150 - 120 * d, look=-10, spaceR='root', spaceL='root', armR=(V((-.9, -.6, 3.0)).lerp(local(b, at, 150, w + V((-.6, 0, -.3))), q * (1 - d)), (-1, .3, -.2)), armL=(V((.9, -.6, 3.0)).lerp(local(b, at, 150, w), q * (1 - d)), (1, .3, -.2)), curl=.15 + .4 * d, face={'BrowUp': .8, 'MouthLaugh': .6 * d}); P['note'].location = V((X, -2.16 - .5 * (1 - q), 2.9))
G = (('moh1', 0, -4.7), ('moh3', 1, -4.7), ('moh2', 6, -4.7), ('moh4', 7, -4.7))
def nobody(t, u, c, P, floor=0):
    for i, (n, s, y) in enumerate(G): sit(c[n], t + i, (SX(s), y, 0), 180, look=(18 if s > 3 else -18) * (0 if floor else 1) * ease((t - .4) / .4), face={'BrowUp': .5, 'MouthLaugh': .15})
    sit(c['tara'], t, (SX(3), -.05, 0), 180, look=20, face={'MouthLaugh': .5, 'BrowUp': .5}); sit(c['aapa'], t, (SX(2), -.05, 0), 180, look=-8, face={'MouthLaugh': .4}); h = c['kesariya']
    if not floor: sit(h, t, (X, -.05, 0), 180, look=-26 * math.sin(min(t, 2) * 2.2), face={'BrowSad': .7, 'BrowUp': .3}); return
    r = ease((t - .3) / .6); d = ease((t - 1.1) / .8); stand(h, t, (X, -.05 + 1.9 * r, 0), 180, hips=(0, .1, -.62 * (1 - r) * 1 - 1.85 * d), spine=(4, 0, 0), legL=((.5 + .25 * d, -1.15 * (1 - r) - 1.45 * d, .46), (.15 + .5 * d, -1, .3), (0, 0, 6)), legR=((-.5 - .25 * d, -1.15 * (1 - r) - 1.45 * d, .46), (-.15 - .5 * d, -1, .3), (0, 0, -6)), armL=((.9, -1.0, 2.6 - 1.3 * d), (1, .4, 0)), armR=((-.9, -1.0, 2.6 - 1.3 * d), (-1, .4, 0)), face={'BrowUp': .5, 'MouthLaugh': .6})
def hair(t, u, c, P, m=0):  # Bunty rises into frame: hair first, then the grin
    b = c['bunty']; nobody(t + 3, u, c, P, 1); pat = ease((t - .9) / .3) * m; w = ease((t - .15) / .9) if m == 0 else 1; d = ease((t - 1.1) / .45) if m == 0 else 1
    if d <= 0: put(b, 'Walk', (t * .9) % 1, at=(X + 4.2 * (1 - w), .75, 0), yaw=-90)
    else: sit(b, t, (X, -.05 + .8 * (1 - d), .75 * (1 - d)), 180, nod=-4, armR=(V((-.78, -.95, 2.6)).lerp(V((-.7, -.7, 5.75 + .12 * math.sin(t * 11))), pat), (-1, .3, -.2)), curl=.2, face={'BrowUp': .9, 'MouthLaugh': .6})
def shout(t, u, c, P): nobody(t + 3, u, c, P, 1); sit(c['bunty'], t, (X, -.05, 0), 180, face={'BrowUp': .9, 'EyesWide': .5}); [sit(c[n], t + i, (SX(s), y, 0), 180, nod=-8, armL=((1.1, -1.2, 4.6 + .1 * math.sin(t * 20)), (1, .3, -.5)), armR=((-1.1, -1.2, 4.6 - .1 * math.sin(t * 20)), (-1, .3, -.5)), curl=.1, face={'BrowAngry': .5, 'BrowUp': .5, 'MouthShout': .9}) for i, (n, s, y) in enumerate(G)]
SHOTS = [
    Shot('note', 3.5, note, lambda t, u: (V((X - .9, -6.6 + .4 * u, 5.6)), V((X + .55, -2.4, 3.35)), 34), place='note'),
    Shot('nobody', 2.5, nobody, lambda t, u: (V((X - .4, 7.4, 6.6)), V((X - .7, -3.0, 2.9)), 27), place='show'),
    Shot('floor', 3, lambda t, u, c, P: nobody(t, u, c, P, 1), lambda t, u: (V((X - .3, 9.0, 4.6)), V((X - .5, -.5, 2.6)), 29), place='show'),
    Shot('hair', 2.5, hair, lambda t, u: (V((X - .1, -2.7, 5.3)), V((X + .1, 9, 5.0)), 30), place='show'),
    Shot('bunty', 1.3, shout, lambda t, u: (V((X - 1.0, 8.4, 8.0)), V((X - 1.1, -3.0, 2.7)), 21), [(n, 'बंटी', .2, 1.0) for n in ('moh1', 'moh2', 'moh3', 'moh4')], place='show'),
    Shot('sit_hair', 2.2, lambda t, u, c, P: hair(t, u, c, P, 1), lambda t, u: (V((X - .6, 7.6, 4.6)), V((X, 0, 4.15)), 42), [('bunty', 'बाल भी बैठा दूँ क्या', .55, 1.8)], place='show'),
]
