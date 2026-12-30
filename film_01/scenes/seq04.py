"""SEQ 04, 02:00-02:30, "कब्ज़ा": Bhairav opens the door with his cane, four men block the exit, Tara hands out the plan."""
import math, bpy
from mathutils import Vector as V
import environments as E, noor_talkies as T
from film import Shot, stand, put, local, ease
from scenes import seq03 as Q
CAST = ['kesariya', 'tara', 'aapa', 'bhairav', 'rana', 'gunda1', 'gunda2', 'gunda3', 'gunda4']
DOOR = V((-15.7, 2, 0)); B, A, TT, K, R = (-11.6, 1.6, 0), (-6.6, 1.2, 0), (-5.6, 4.6, 0), (-3.4, 3.4, 0), (-8.6, 6.4, 0)
MEN = {'gunda1': (-14.0, -1.6, 0), 'gunda2': (-13.4, 5.4, 0), 'gunda3': (-14.6, .4, 0), 'gunda4': (-14.5, 3.6, 0)}
def build_set(place):
    P = Q.build_set('rana')
    for o in [o for o in bpy.data.objects if o.name in ('Prop_Door',)]:
        for c in list(o.children): bpy.data.objects.remove(c)
    for c in P['key'].children: c.hide_render = place != 'plan'
    P = dict(key=P['key']); wd = E.mat('Door_Wood', (.3, .12, .04), .5)
    for s, n in ((-1, 'dl'), (1, 'dr')):
        e = bpy.data.objects.new('Prop_Leaf', None); bpy.context.scene.collection.objects.link(e); e.location = DOOR + V((0, s * 2.15, 0)); P[n] = e
        for o in [E.box((0, -s * 1.07, 3.75), (.28, 2.1, 7.4), wd, 0, .06, 'Prop')] + [E.box((.17, -s * 1.07, z), (.08, 1.6, 2.6), wd, 0, .05, 'Prop') for z in (2.1, 5.3)]: o.parent = e
    E.box((-19, 2, 5), (.2, 14, 14), E.mat('Outside', (1, .72, .42), .9, 0, 1.2), 0, 0).name = 'Set_Out'; E.light('Door_Back', (-18, 2, 6), 900, (1, .76, .48), 4, aim=(-11, 2, 1)); E.light('Bhairav_Key', (-7, -4, 7), 260, (1, .8, .62), 2.5, aim=(-11.6, 1.6, 4.5))
    rd = E.mat('Prop_RedBox', (.6, .02, .015), .4); b = bpy.data.objects.new('Prop_Box', None); bpy.context.scene.collection.objects.link(b); P['box'] = b
    for o in [E.box((0, 0, .3), (1.5, 1.0, .6), rd, 0, .05, 'Prop'), E.box((0, 0, .66), (1.56, 1.06, .16), rd, 0, .05, 'Prop'), E.box((0, -.54, .55), (.3, .06, .26), E.mat('Trim_Gold', T.GOLD, .3, .8), 0, .02, 'Prop')]: o.parent = b
    return P
def leaves(P, o): P['dl'].rotation_euler = (0, 0, math.radians(-100 * o)); P['dr'].rotation_euler = (0, 0, math.radians(100 * o))
def boxat(P, w, yaw=0): P['box'].location = w; P['box'].rotation_euler = (0, 0, math.radians(yaw))
def hold(h, t, P, at, yaw, fwd=1.25, z=2.75, **kw):   # carrying the red box in both arms
    a = math.radians(yaw); w = V(at) + V((math.sin(a) * fwd, -math.cos(a) * fwd, z)); boxat(P, w, yaw); s = 1 / h.arm.scale[0]; stand(h, t, at, yaw, spaceL='root', spaceR='root', armL=((.86 * s, -fwd * s, (z + .25) * s), (1, .4, -.3)), armR=((-.86 * s, -fwd * s, (z + .25) * s), (-1, .4, -.3)), curl=.3, **kw)
def men(c, t, x=0):
    for i, (n, p) in enumerate(MEN.items()): stand(c[n], t + i, p, 84 + (8 if p[1] > 2 else -4), armL=((.55, -.85, 3.35), (1, .2, -.4)), armR=((-.55, -.95, 3.15), (-1, .2, -.4)), curl=.7, look=6 * math.sin(t + i), face={'BrowAngry': .7, 'EyesAngry': .4})
def bh(h, t, at, yaw, cane=1, **kw): stand(h, t * .7, at, yaw, **{**dict(armR=((-1.0, -.75, 2.95), (-1, .4, -.1), ((.1, 0, -1), (.3, -1, 0))), curlR=.85, armL=((1.15, -.25, 2.5), (1, .7, 0)), nod=2), **kw})
def entry(t, u, c, P):
    leaves(P, ease((t - .5) / .45) + .04 * math.exp(-4 * max(0, t - .95)) * math.sin(max(0, t - .95) * 20) * (t > .95)); boxat(P, (0, 0, -9)); x = -17.6 + 6.0 * ease((t - .9) / 2.9)
    if t < 3.7 and t > .9: put(c['bhairav'], 'Walk', ((t - .9) * .42) % 1, at=(x, 1.8, 0), yaw=90, face={'BrowAngry': .8, 'EyesAngry': .5})
    else: bh(c['bhairav'], t, (x, 1.8, 0), 90, face={'BrowAngry': .8, 'EyesAngry': .5})
    if t < .9: c['bhairav'].on = t > .4
    for i, (n, p) in enumerate(MEN.items()):
        q = ease((t - 2.2 - i * .2) / 1.7)
        if q <= 0: continue
        p0 = V((-18, 2, 0)); at = p0.lerp(V(p), q)
        if q < .97: put(c[n], 'Run', (t * .6 + i * .21) % 1, at=at, yaw=70 if p[1] < 2 else 110)
        else: stand(c[n], t + i, p, 86, curl=.8, face={'BrowAngry': .7})
def demand(t, u, c, P): leaves(P, 1); boxat(P, (0, 0, -9)); men(c, t); g = ease((t - .5) / .5) * (1 - ease((t - 3.8) / .5)); bh(c['bhairav'], t, B, 82, armL=(V((1.15, -.25, 2.5)).lerp(V((1.05, -1.5, 3.7)), g), (1, .5, -.3), ((.1, -1, .25), (0, -.2, 1)) if g > .3 else None), curlL=.08, face={'BrowAngry': .5, 'EyesAngry': .4, 'MouthLaugh': .25})
def paper(t, u, c, P): leaves(P, 1); hold(c['tara'], t, P, TT, -62, face={'BrowAngry': .7, 'MouthFrown': .5}); s = ease((t - .3) / .3); stand(c['aapa'], t, A, -66, nod=-6 * s, armL=((.95, -.42, 2.85), (1, .5, .1)), armR=(V((-1.0, -.4, 2.7)).lerp(V((-.55, -1.35, 3.9)), s), (-1, .3, -.5)), curlR=.12, face={'BrowAngry': .7, 'BrowUp': 0, 'MouthFrown': .7})
def rubble(t, u, c, P):
    leaves(P, 1); boxat(P, (0, 0, -9)); men(c, t); q = ease((t - 2.9) / .4); bh(c['bhairav'], t, B, 82, look=48 * q * 0 - 30 * q, armR=(V((-1.0, -.75, 2.95)).lerp(V((-.7, -1.5, 3.5)), q), (-1, .4, -.2), ((.1, -1 * q, -1 + .9 * q), (.3, -1 + q, q))), face={'BrowAngry': .6, 'EyesAngry': .5, 'MouthLaugh': .3 * (1 - q)})
    s = ease((t - 3.3) / .9); stand(c['rana'], t, V((-9.6, 6.4, 0)).lerp(V((-8.6, 5.6, 0)), s), 60, curl=.9, face={'BrowAngry': .8, 'EyesAngry': .5})
def secret(t, u, c, P):  # key to the wrist, reel into the jacket
    leaves(P, 1); boxat(P, (-4.9, 2.9, 1.62), 30); f = ease(t / .8); w = V(TT) + V((.38, -1.15, 3.12)); P['key'].location = w + V((.1, -.22, .45)); P['key'].rotation_euler = (math.radians(80), 0, math.radians(12 * math.sin(t * 5))); g = ease((t - 2.4) / .6); T_ = lambda x: local(c['tara'], TT, 0, x)
    wob = .05 * math.sin(t * 9) * (t < 2.3); rh = T_(w + V((-.35 + wob, -.12, .1 + wob))).lerp(V((.12, -.62, 3.35)), g); stand(c['tara'], t, TT, 0, look=-30 * ease((t - 2.9) / .3), nod=12 - 10 * g, spaceL='root', spaceR='root', armL=(T_(w + V((.12, .1, -.05))), (1, .2, -.4)), curlL=.8, armR=(rh, (-1, .2, -.4)), curlR=.7, face={'BrowAngry': .4, 'LookDown': 0})
def plan(t, u, c, P):  # hands the empty box to Kesariya and whispers
    leaves(P, 1); p = ease((t - .3) / .6); a, k = (-5.0, 3.7, 0), (-2.7, 3.9, 0); w = V((-4.2, 2.9, 2.75)).lerp(V((-3.0, 2.65, 2.75)), p); boxat(P, w, 10); la, lk = (lambda q: local(c['tara'], a, 40, q)), (lambda q: local(c['kesariya'], k, -14, q)); x = V((.8, 0, .28))
    stand(c['tara'], t, a, 40, look=6, spaceL='root', spaceR='root', armR=(la(w - V((.7, 0, 0)) + V((0, 0, .28))).lerp(V((-1.0, -.4, 2.7)), ease((t - 1.1) / .4)), (-1, .3, -.3)), armL=(la(w + V((.3, .5, .3))).lerp(V((.9, -1.0, 4.35)), ease((t - 1.1) / .4)), (1, .3, -.5)), curl=.25, face={'BrowAngry': .3, 'BrowUp': .3, 'MouthLaugh': .3})
    kk = ease((t - .5) / .4); stand(c['kesariya'], t, k, -14, look=-26 + 10 * ease((t - 4.6) / .4), nod=4 * math.sin(max(0, t - 4.4) * 7) * (t > 4.4), spaceL='root', spaceR='root', armL=(lk(w + x), (1, .3, -.3)), armR=(lk(w - x), (-1, .3, -.3)), curl=.3, face={'BrowUp': .5 * (1 - ease((t - 4.4) / .4)), 'MouthLaugh': .5 * ease((t - 4.4) / .4), 'BrowAngry': .6 * ease((t - 4.4) / .4)})
SHOTS = [
    Shot('entry', 6.0, entry, lambda t, u: (V((-6.2 + 1.6 * ease(u), 1.2, 1.3)), V((-15, 2, 3.9 + 1.3 * ease(u))), 25), hits=(.5, .95), place='door'),
    Shot('demand', 5.5, demand, lambda t, u: (V((-4.3 - .3 * u, -.8, 3.4)), V((-11.6, 1.7, 5.35)), 38), [('bhairav', 'आपा चाबी दीजिए', .7, 2.2), ('bhairav', 'सुबह मशीनें आएँगी', 3.0, 4.8)], place='door'),
    Shot('paper', 2.6, paper, lambda t, u: (V((-11.0, -1.6, 4.3)), V((-6.3, 2.0, 3.95)), 44), [('aapa', 'काग़ज़ दिखाओ', .5, 1.7)], place='door'),
    Shot('rubble', 5.4, rubble, lambda t, u: (V((-3.6, -1.2 + .4 * u, 4.4)), V((-11.2, 2.7, 5.2)), 37), [('bhairav', 'कल मलबे में ढूँढ़ लेना', .4, 2.3), ('bhairav', 'राणा लाल डिब्बा', 3.0, 4.5)], place='door'),
    Shot('secret', 4.0, secret, lambda t, u: (V((-5.3, -3.2 + .4 * u, 4.5)), V((-5.5, 4.4, 4.0)), 48), place='plan'),
    Shot('plan', 6.5, plan, lambda t, u: (V((-3.9, -4.0 + .5 * u, 4.4)), V((-3.8, 3.7, 4.0)), 42), [('tara', 'छत पे मिल', 1.3, 2.3), ('tara', 'इन्हें लंबा रास्ता दिखाना', 2.7, 4.4)], place='door'),
]
