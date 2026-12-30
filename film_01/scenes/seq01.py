"""SEQ 01, 00:00-00:15, "हवा में": the can rolls off the roof, Kesariya dives, Tara holds one ankle. The can is empty."""
import math, bpy
from mathutils import Vector as V, Euler
import environments as E, noor_talkies as T
from film import Shot, put, ease, mix
CAST = ['kesariya', 'tara']; EDGE = -12.0; TARA = (0, EDGE + 1.7, 0); HAND = V((0, EDGE - 1.15, 1.1))   # HAND: where the ankle is held
def build_set():
    E.rooftop_city(); w = E.mat('Facade', (.2, .12, .15), .9); tr = E.mat('Facade_Trim', (.36, .2, .2), .8); wi = E.mat('Win_Warm', (1, .62, .22), .5, 0, 2.2); dk = E.mat('Dark', (.02, .02, .03)); st = E.mat('Can_Steel', (.62, .64, .68), .22, .95); pipe = E.mat('Pipe', (.12, .3, .32), .4, .5)
    E.box((0, EDGE + .6, -17), (36, 1.1, 33), w, 0, 0); E.box((0, EDGE - .05, -.35), (36.4, .7, .7), tr, 0, .08)
    for z in (-6, -13, -20):
        E.box((0, EDGE - .1, z + 3.1), (36, .5, .4), tr, 0, .05)
        for x in range(-15, 16, 6): E.box((x, EDGE + .02, z), (2.9, .15, 3.6), tr, 0, .05); E.box((x, EDGE - .06, z), (2.3, .12, 3), wi if (x + z) % 4 else dk, 0, 0)
    E.box((0, EDGE - 9, -33.2), (60, 20, .4), E.mat('Lane', (.05, .05, .065), .6), 0, 0); [E.light('Lane', (x, EDGE - 7, -25), 1500, (1, .6, .3), 3, aim=(x, EDGE - 5, -33)) for x in (-12, 4, 18)]
    for x in range(-24, 25, 8): E.box((x, EDGE - 24, -22 + (x % 5)), (7.4, 6, 24), E.mat('Opposite', (.09, .07, .12), .9), 0, 0); [E.box((x + q, EDGE - 20.9, -16 - r * 4), (1.4, .1, 2), wi if (x + q + r) % 3 else dk, 0, 0) for q in (-2, 0, 2) for r in range(3)]
    E.cyl((1.75, EDGE - .35, -33), (1.75, EDGE - .35, 4.2), .17, pipe, 18); [E.cyl((1.75, EDGE - .35, z), (1.75, EDGE - .35, z + .35), .25, pipe, 18) for z in (-14, -7, -1.5, 3.8)]; E.light('Hang_Key', (-7, EDGE - 11, 6), 1100, (1, .8, .68), 4, aim=(0, EDGE, -2)); E.light('Hang_Rim', (8, EDGE - 5, 5), 700, (.5, .6, 1), 3, aim=(0, EDGE - 1, -3))
    can = bpy.data.objects.new('Can', None); bpy.context.scene.collection.objects.link(can)   # local axis Z is the flat axis
    body = E.cyl((0, 0, -.13), (0, 0, .13), .62, st, 48, 'Prop_Can'); rim = E.cyl((0, 0, -.16), (0, 0, -.1), .65, st, 48, 'Prop_CanRim'); inside = E.cyl((0, 0, .131), (0, 0, .134), .57, E.mat('Can_Inside', (.62, .64, .68), .35, .35), 48, 'Prop_CanIn'); lid = bpy.data.objects.new('Lid', None); bpy.context.scene.collection.objects.link(lid); lid.parent = can
    top = E.cyl((0, 0, .1), (0, 0, .2), .66, st, 48, 'Prop_Lid'); lab = E.cyl((0, 0, .2), (0, 0, .206), .36, E.mat('Can_Label', (.65, .05, .03), .6), 40, 'Prop_Label')
    for o in (body, rim, inside): o.parent = can
    for o in (top, lab): o.parent = lid
    return dict(can=can, lid=lid)
def can(P, at, rot, open_=0): c = P['can']; c.location = at; c.rotation_euler = Euler([math.radians(q) for q in rot]); P['lid'].location = (1.0 * open_, 0, .35 * open_); P['lid'].rotation_euler = (0, math.radians(75 * open_), 0)
FALL = lambda t: V((-1.2 + .35 * t, EDGE - .4 - 3.0 * t, .65 + 2.2 * t - 5.2 * t * t))
# hanging: the rig is turned upside down round the held ankle
def hang(h, t, grab, sway=1, **kw):
    s = sway * (2.2 * math.sin(t * 2.1) + .8 * math.sin(t * 5)); th = math.radians(180 + 0); a = V((.36, .04, .55)); R = Euler((0, th, math.radians(s * 1.5)), 'XYZ').to_matrix(); loc = HAND - R @ a; k = .04 * math.sin(t * 7)
    put(h, 'Jump', .5, at=loc, tilt=(0, 180, s * 1.5), hips=(0, 0, .08), pelvis=(-4, 0, 0), spine=(-6, 0, 0), chest=(-6, 0, 0), head=(-18, 0, 0), curl=.25 if grab < .9 else .55, legL=((.36, .04, .5), (.2, -1, 0), (52, 0, 0)), legR=((-.62, .75 + k, 1.45), (-.6, -1, 0), (50, 0, -12)),
        armR=(V((-.85, -.7, 6.2)).lerp(V((-.74, -1.0, 6.2)), ease(grab)), (-1, .1, -.1)), armL=(V((1.2, -.4, 6.0 + k)).lerp(V((.74, -1.0, 6.2)), ease(grab)), (1, .1, -.1)), **kw); return loc
def canpos(h):  # between the two hands
    bpy.context.view_layer.update(); m = h.arm.matrix_world; return m @ ((h.arm.pose.bones['middle2.L'].head + h.arm.pose.bones['middle2.R'].head) / 2)
def tara_hold(h, t, **kw):
    b = .03 * math.sin(t * 6); put(h, 'Fight', 0, at=TARA, hips=(0, .1, -1.05 + b), pelvis=(18, 0, 0), spine=(18, 0, 0), chest=(8, 0, -8), head=(-6 + 10 * math.sin(t * 1.5) * .3, 0, 0), curl=.95, legL=((.95, -.75, .46), (.6, -1, 0), (0, 0, 18)), legR=((-.85, .9, .5), (-.5, -1, 0), (6, 0, -20)),
        spaceL='root', spaceR='root', armR=((.02, -2.72, 1.25 / .95), (-.8, .2, -.6)), armL=((1.72, -1.95, 2.9), (.8, .3, -.6)), **kw)
EFFORT = {'BrowAngry': .8, 'EyesAngry': .5, 'MouthFrown': .5}
def a1(t, u, c, P):  # the can rolls to the edge and drops
    x = min(t, 2.1); y = EDGE + 9.5 - 4.65 * x
    if t < 2.1: can(P, (-1.2, y, .66), (0, 90, 0)); P['can'].rotation_euler = Euler((-(EDGE + 9.5 - y) / .66, 0, 0)).to_matrix().to_4x4().to_euler() if False else Euler((math.radians(0), math.radians(90), 0)); P['can'].rotation_mode = 'XYZ'
    else: can(P, FALL((t - 2.1) * .8), (40 * (t - 2.1), 90, 25 * (t - 2.1)))
    if t > 1.15: q = (t - 1.15); put(c['kesariya'], 'Run', (q * .55) % 1, at=(-.2, EDGE + 13.5 - 6.2 * q, 0), face={'EyesWide': 1, 'BrowUp': .8, 'BrowAngry': 0})
def a2(t, u, c, P):  # the dive over the edge, slow at the top
    q = t if t < .55 else .55 + (t - .55) * .42 if t < 1.7 else 1.033 + (t - 1.7) * 1.1; can(P, V((-.5, EDGE - 3.4 - 1.1 * q, 2.6 + 1.2 * q - 2.3 * q * q)), (200 * q, 90, 60 * q)); r = ease(q / .9); y = EDGE + 3.6 - 4.4 * q; z = .2 + 3.4 * q - 2.35 * q * q
    put(c['kesariya'], 'Jump', .5, at=(0, y, z), tilt=(82 * r, 0, 0), hips=(0, 0, .05), head=(-38 * r, 0, 0), spine=(-8, 0, 0), curl=.05, legL=((.4, .25, .6), (.2, -1, 0), (48, 0, 0)), legR=((-.4, .75, 1.0), (-.3, -1, 0), (52, 0, 0)), armR=((-.5, -.9 - .5 * r, 5.75), (-.8, .5, 0)), armL=((.95, -.5, 5.2), (.8, .5, 0)), face={'MouthShout': .8 * r, 'MouthLaugh': 0, 'BrowAngry': .9, 'BrowUp': 0, 'EyesWide': .5})
    if t > .9: k = (t - .9) / 1.6; put(c['tara'], 'Run', (k * .8) % 1, at=(1.3 - 1.0 * k, EDGE + 8.5 - 6.3 * k, 0), face={'EyesWide': .9, 'BrowUp': .6, 'BrowAngry': 0, 'MouthShout': .6})
def a3(t, u, c, P):  # wide side view: one ankle, one pipe
    j = math.exp(-3.2 * t) * .45 * math.cos(t * 12); h = c['kesariya']; hang(h, t + j, 1, 1.4 + 4 * math.exp(-1.6 * t), face={'EyesSqueeze': max(0, 1 - t * 1.2), 'MouthLaugh': 0, 'BrowUp': 0, **{k: v * .7 for k, v in EFFORT.items()}, 'EyesWide': 0}); can(P, canpos(h) + V((0, -.32, .05)), (90, 0, 8 * math.sin(t * 3))); tara_hold(c['tara'], t, face={**EFFORT, 'EyesSqueeze': max(0, 1 - t)})
def a4(t, u, c, P): tara_hold(c['tara'], t + 3, face={'BrowAngry': .7, 'EyesAngry': .3, 'MouthFrown': .3, 'LookDown': 1}); hang(c['kesariya'], t + 3, 1, face={'MouthLaugh': 0}); can(P, canpos(c['kesariya']) + V((0, -.32, .05)), (90, 0, 0))
def a5(t, u, c, P): h = c['kesariya']; hang(h, t + 4.6, 1, face={'MouthLaugh': .7 if t > .2 else .2, 'BrowUp': .9, 'EyesWide': .5}); can(P, canpos(h) + V((0, -.32, .05)), (90, 0, 5 * math.sin(t * 4))); tara_hold(c['tara'], t + 4.6, face=EFFORT)
def a7(t, u, c, P):
    o = ease((t - .55) / .3); h = c['kesariya']; sad = ease((t - 1.3) / .4); hang(h, t + 7.4, 1, .6, face={'MouthLaugh': .5 * (1 - o), 'EyesWide': .9 * o, 'BrowUp': 1 - sad * .4, 'BrowSad': sad, 'MouthFrown': sad}); can(P, canpos(h) + V((0, -.32, .05)), (90, 0, 0), o)
W = lambda p: V(p)
SHOTS = [
    Shot('can_rolls', 3.0, a1, lambda t, u: (V((-5.2 + 1.6 * u, EDGE - 5.2, 1.5 + 3.2 * u)), V((-.9, EDGE + 7.5 - 8.5 * ease(u * 1.15), 1.2 + .3 * u)), 30, -4)),
    Shot('dive', 2.5, a2, lambda t, u: (V((9.5 - 1.5 * u, EDGE - 9 + 1.5 * u, 1.0)), V((0, EDGE - .6 - 1.2 * u, 3.0 - .8 * u)), 34, 5)),
    Shot('hanging', 2.6, a3, lambda t, u: (V((-7.5 - 1.2 * u, EDGE - 15.5, -.6 + .6 * u)), V((.2, EDGE - .5, -1.3)), 29), hits=(.05,)),
    Shot('tara', 1.4, a4, lambda t, u: (V((-2.6, EDGE - 6.6, .2)), V((.3, EDGE + 1.0, 2.9)), 42), [('tara', 'मिल गई', .25, 1.05)]),
    Shot('kesariya', 1.2, a5, lambda t, u: (V((-2.2, EDGE - 8.2, -4.6)), V((-.35, EDGE - 1.2, -3.9)), 48), [('kesariya', 'हाँ', .25, .8)]),
    Shot('tara_open', 1.7, a4, lambda t, u: (V((-2.2 + .3 * u, EDGE - 5.8, .5)), V((.3, EDGE + 1.0, 2.95)), 46), [('tara', 'तो खोल के देख', .2, 1.35)]),
    Shot('empty', 2.6, a7, lambda t, u: (V((-1.5 + .5 * u, EDGE - 7.6 + 1.5 * ease(u), -4.9)), V((-.35, EDGE - 1.3, -4.35)), 46 + 8 * u)),
]
