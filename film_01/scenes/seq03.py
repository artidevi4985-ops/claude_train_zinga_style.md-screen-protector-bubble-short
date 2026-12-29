"""SEQ 03, 01:15-02:00, "हाउसफुल": Bunty's tickets, Kesariya hides the whole screen, Rana asks about the key, three blows on the door."""
import math, bpy
from mathutils import Vector as V
import environments as E, noor_talkies as T
from film import Shot, stand, put, local, ease
CAST = ['kesariya', 'tara', 'bunty', 'rana', 'moh1', 'moh2', 'moh3', 'moh4']
SX = lambda i: -10.6 + i * 2.6 + (1.8 if i > 3 else 0)                  # seat positions
ROWS = {'moh1': (2, -4.7), 'moh3': (3, -4.7), 'moh2': (4, -4.7), 'bunty': (5, -4.7), 'moh4': (6, -4.7)}
def build_set(place):
    if place == 'yard': T.courtyard('golden'); return {}
    T.hall('house' if place == 'rana' else 'show'); P = dict(rows=[(o, o.location.copy()) for o in bpy.data.objects if o.name.startswith('Set') and o.type == 'MESH' and o.data.materials and o.data.materials[0].name in ('Seat_Red', 'Hall_Wood') and -9.7 < o.location.y < -4.5 and o.location.z < 3 and abs(o.location.x) < 11.6 and o.dimensions.x < 2.3])
    e = bpy.data.objects.new('Prop_Door', None); bpy.context.scene.collection.objects.link(e); wd = E.mat('Door_Wood', (.3, .12, .04), .5); ir = E.mat('Door_Iron', (.25, .26, .28), .35, .9); D = []
    for s in (-1, 1): D.append(E.box((0, s * 1.08, 3.75), (.28, 2.1, 7.4), wd, 0, .06, 'Prop')); D += [E.box((.17, s * 1.08, z), (.08, 1.6, 2.6), wd, 0, .05, 'Prop') for z in (2.1, 5.3)]
    b = E.box((.3, 0, 3.7), (.16, 2.0, .28), ir, 0, .04, 'Prop'); D += [E.box((.22, s * .7, 3.7), (.2, .16, .6), ir, 0, .03, 'Prop') for s in (-1, 1)]
    for o in D + [b]: o.parent = e
    e.location = (-15.7, 2, 0); go = E.mat('Trim_Gold', T.GOLD, .3, .8); k = bpy.data.objects.new('Prop_Key', None); bpy.context.scene.collection.objects.link(k)
    for o in [E.cyl((0, 0, 0), (0, 0, .05), .13, go, 28, 'Prop'), E.cyl((0, -.12, .025), (0, -.62, .025), .035, go, 12, 'Prop'), E.box((.07, -.56, .025), (.12, .05, .05), go, 0, .01, 'Prop')] + [E.cyl((.15 * math.cos(i * .5236), .15 * math.sin(i * .5236), .025), (.22 * math.cos(i * .5236), .22 * math.sin(i * .5236), .025), .018, go, 8, 'Prop') for i in range(12)]: o.parent = k
    for c in k.children: c.hide_render = place != 'rana'
    if place == 'hall': E.light('Crowd', (1, 6, 9), 900, (1, .9, .78), 6, aim=(1.5, -5, 3))
    if place == 'rana': E.light('Door_Key', (-8, -5, 8), 700, (1, .8, .6), 3, aim=(-14, 2, 3.5))
    P.update(door=e, bolt=b, key=k); return P
def sit(h, t, at, yaw=180, **kw):
    k = h.arm.scale[0]; dz = -.62 + (1 / k - 1) * 1.65; s = kw.pop('lean', 0); kw = {**dict(armL=((.78, -.95, 2.35 + dz + .62), (1, .4, 0)), armR=((-.78, -.95, 2.35 + dz + .62), (-1, .4, 0))), **kw}
    stand(h, t, at, yaw, hips=(0, .1, dz), pelvis=(-3, 0, 0), spine=(3, s * .6, 0), chest=(3, s * .5, 0), legL=((.5, -1.15, .46), (.15, -1, .3), (0, 0, 6)), legR=((-.5, -1.15, .46), (-.15, -1, .3), (0, 0, -6)), **kw)
def crowd(c, t, back=0, lean=lambda n: 0, face=None, talk=()):
    for i, (n, (seat, y)) in enumerate(ROWS.items()): sit(c[n], t + i * .7, (SX(seat), y - back, 0), 180, lean=lean(n), look=3 * math.sin(t * .7 + i), face=dict(face or {'MouthLaugh': .3}))
B0, T0 = (8.0, 7.6, 0), (5.3, 6.6, 0)
def ticket(t, u, c, P, who=0):
    b, r = c['bunty'], c['tara']; o = ease((t - .3) / .5) if who == 0 else 0; g = math.sin(t * 5)
    stand(b, t * 1.6, B0, -28, look=-10, nod=2 * g, armL=(V((1.0, -.6, 3.2)).lerp(V((1.95, -.55, 4.1 + .12 * g)), o), (.7, .4, -.8)), armR=(V((-1.0, -.7, 3.4)).lerp(V((-1.95, -.55, 4.1 - .12 * g)), o), (-.7, .4, -.8)), curl=.1, face={'BrowUp': .9, 'MouthLaugh': .5, 'EyesHappy': 0})
    stand(r, t, T0, 38, look=12, armL=((.62, -.55, 3.0), (1, .5, 0)), armR=((-.95, -.42, 2.85), (-1, .5, .1)), curl=.5, face={'BrowUp': .5 if who == 1 else .1, 'BrowAngry': .3 if who != 1 else 0, 'MouthLaugh': .2})
def bpunch(t, u, c, P):
    ticket(t, u, c, P, 2); q = ease((t - 1.5) / .35); g = math.sin(t * 6) * .05
    stand(c['bunty'], t, B0, -28, look=-8, nod=-4 * q, spine=(6 * q, 0, 0), armR=(V((-1.0, -.7, 3.4)).lerp(V((-.75, -1.6, 4.2 + g)), q), (-1, .3, -.5)), curlR=.35, armL=((.95, -.42, 2.85), (1, .5, .1)), face={'BrowUp': .9 * (1 - q), 'BrowAngry': .0, 'MouthLaugh': .5})
def walkin(t, u, c, P):  # Kesariya comes to the front seat and sits
    crowd(c, t); a = ease(t / 2.6); h = c['kesariya']; x = 9.0 + (SX(4) - 9.0) * a
    if t < 2.6: put(h, 'Walk', (t * .55) % 1, at=(x, .7, 0), yaw=-90)
    else: q = ease((t - 2.6) / .9); sit(h, t, (SX(4), .7 - .75 * q, 0), 180) if q > .5 else stand(h, t, (SX(4), .7, 0), -90 - 180 * q)
def pov(t, u, c, P): c['bunty'].on = False; sit(c['kesariya'], t, (SX(4), -.05, 0), 180, look=4 * math.sin(t))
def scrape(t, u, c, P):
    b = 1.0 * ease((t - 2.0) / .28); shake = .03 * math.sin(t * 60) * (2.0 < t < 2.35)
    for o, l in P['rows']: o.location = l + V((shake, -b, 0))
    crowd(c, t if t > 2 else 0, b, lambda n: 0, {'MouthLaugh': 0, 'EyesWide': .25, 'Blink': 1 if .95 < t < 1.08 else 0}); c['moh1'].on = True
def standup(t, u, c, P):
    for o, l in P['rows']: o.location = l + V((0, -1, 0))
    crowd(c, t, 1); sit(c['kesariya'], t, (SX(4), -.05, 0), 180, look=-20 * ease(t / .5), nod=3 + 4 * math.sin(t * 3), face={'BrowSad': .8, 'BrowUp': .4, 'MouthLaugh': .15})
def nahi(t, u, c, P):
    for o, l in P['rows']: o.location = l + V((0, -1, 0))
    y = ease((t - .35) / .2) * (1 - ease((t - 1.6) / .5))
    for i, (n, (seat, yy)) in enumerate(ROWS.items()): q = ease((t - .3 - i * .09) / .2) * (1 - ease((t - 1.7) / .5)); sit(c[n], t + i, (SX(seat), yy - 1, 0), 180, nod=-6 * q, armL=(V((.78, -.95, 2.6)).lerp(V((1.15, -1.15, 4.5 + .1 * math.sin(t * 20))), q), (1, .3, -.5)), armR=(V((-.78, -.95, 2.6)).lerp(V((-1.15, -1.15, 4.5 - .1 * math.sin(t * 20))), q), (-1, .3, -.5)), curl=.05, face={'MouthShout': q, 'EyesWide': q, 'BrowUp': q})
TR, RR = (-9.2, 8.2, 0), (-12.2, 9.3, 0)
def key_at(c, P, t, up):
    w = V(TR) + V((-.75, -1.25, 3.75 + .12 * up)); P['key'].location = w + V((0, -.1, .35)); P['key'].rotation_euler = (math.radians(80), 0, math.radians(18 * math.sin(t * 2))); return local(c['tara'], TR, -12, w + V((.02, .1, -.35)))
def rana(t, u, c, P):
    w = key_at(c, P, t, 1); stand(c['tara'], t, TR, -12, look=-40 * ease((t - 1.2) / .4), spaceR='root', armR=(w, (-1, .3, -.6)), curlR=.7, armL=((.95, -.42, 2.85), (1, .5, .1)), face={'BrowAngry': .5 * ease((t - 1.2) / .4), 'BrowUp': 0})
    s = ease(t / 1.3); at = (-14.2 + 2.0 * s, 9.4, 0); stand(c['rana'], t, at, 34, look=8, nod=4, armR=((-.75, -1.0, 3.55), (-1, .2, -.4)), curlR=.75, armL=((1.1, -.3, 2.6), (1, .6, 0)), curlL=.8, face={'EyesAngry': .35, 'BrowAngry': .7, 'LookDown': 0})
def retort(t, u, c, P):
    w = key_at(c, P, t + 5, 1 - ease((t - .2) / .6)); s = 'BrowUp'; g = math.sin(t * 3.2); stand(c['tara'], t + 5, TR, -12, look=-42 + 4 * g, nod=2 * g, spaceR='root', armR=(w, (-1, .3, -.6)), curlR=.7, armL=((1.55, -.8, 3.7 + .1 * g), (.6, .5, -.9)), curlL=.15, face={'BrowUp': .7, 'MouthLaugh': .35}); stand(c['rana'], t + 5, (-12.2, 9.4, 0), 34, look=8, armR=((-1.1, -.3, 2.6), (-1, .6, 0)), curl=.8, face={'EyesAngry': .35 + .3 * ease((t - 4.2) / .4), 'BrowAngry': .9, 'MouthFrown': .5})
HITS = (.9, 1.9, 2.9)
def door(t, u, c, P):
    j = sum(math.exp(-9 * (t - h)) * math.cos((t - h) * 38) for h in HITS if t >= h); P['door'].location = V((-15.7 + .16 * j, 2, 0)); P['door'].rotation_euler = (0, math.radians(1.2 * j), 0); n = sum(t >= h for h in HITS); P['bolt'].location = V((.3 + .1 * abs(j), 0, 3.7 + .25 * abs(j) + .05 * n)); P['bolt'].rotation_euler = (math.radians(5 * n + 9 * j), 0, 0)
SHOTS = [
    Shot('tickets', 5, ticket, lambda t, u: (V((5.6 + .3 * u, -2.2 + .5 * u, 4.6)), V((7.0, 8, 4.1)), 36), [('bunty', 'आगे वाली सीट दस रुपये', .7, 2.3), ('bunty', 'पीछे वाली बीस', 2.9, 4.1)], place='yard'),
    Shot('free', 2.5, lambda t, u, c, P: ticket(t, u, c, P, 1), lambda t, u: (V((7.4, -.6 + .3 * u, 4.6)), V((5.5, 6.6, 4.3)), 50), [('tara', 'शो तो मुफ़्त है', .4, 1.7)], place='yard'),
    Shot('punchline', 4.5, bpunch, lambda t, u: (V((5.4, .0 + .5 * u, 4.6)), V((7.8, 7.6, 4.45)), 48), [('bunty', 'शो मुफ़्त है', .3, 1.3), ('bunty', 'आगे बैठोगी तो केसरिया के पीछे बैठोगी', 1.7, 4.0)], place='yard'),
    Shot('walk_in', 4.5, walkin, lambda t, u: (V((-8.5 + .8 * u, -10.5, 8.2)), V((1.2, 3.0, 3.6)), 27), place='hall'),
    Shot('blocked', 3.0, pov, lambda t, u: (V((SX(4), -2.75 + .1 * u, 4.95)), V((SX(4) * .72, 10, 5.6)), 27), place='hall'),
    Shot('scrape', 3.5, scrape, lambda t, u: (V((2.2, 4.4, 8.3)), V((1.5, -5.4, 3.3)), 30), place='hall'),
    Shot('stand_up', 2.5, standup, lambda t, u: (V((3.6, 5.6 - .3 * u, 5.0)), V((SX(4) + .1, -1, 4.0)), 40), [('kesariya', 'मैं खड़ा हो जाता हूँ', .6, 2.0)], place='hall'),
    Shot('nahi', 2.8, nahi, lambda t, u: (V((2.0, 3.6 - .5 * u, 8.2)), V((1.5, -6.2, 3.4)), 31), place='hall'),
    Shot('rana', 5.2, rana, lambda t, u: (V((-9.6 - .3 * u, .9, 4.6)), V((-10.8, 9, 4.35)), 40), [('rana', 'पुरानी मशीन की है', 2.6, 4.2)], place='rana'),
    Shot('retort', 6.0, retort, lambda t, u: (V((-11.6, 1.6 + .5 * u, 4.6)), V((-9.9, 8.4, 4.45)), 44), [('tara', 'मशीन बिजली से चलती है', .7, 2.3), ('tara', 'आप कौन से ज़माने से चल रहे हैं', 2.8, 4.9)], place='rana'),
    Shot('blows', 5.5, door, lambda t, u: (V((-5.5 - 1.5 * u, -1.6, 3.4)), V((-15.6, 2, 3.8)), 38 + 8 * u), hits=HITS, place='rana'),
]
