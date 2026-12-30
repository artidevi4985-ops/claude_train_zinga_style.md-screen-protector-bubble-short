"""SEQ 02, 00:15-01:15, "बारह मिनट पहले": into Noor Talkies, the father's reel, the empty operator chair, the red box and the key."""
import math, bpy
from mathutils import Vector as V, Euler
import environments as E, noor_talkies as T
from film import Shot, stand, put, local, ease
CAST = ['kesariya', 'tara', 'aapa']
K1, T1, A1 = (-.3, .2, 0), (2.0, .5, 0), (3.6, 1.0, 0)            # beside the projector
KC = (-5.75, .75, 0)                                              # at the chair
K3, T3, A3 = (2.75, 5.95, 0), (5.1, 6.0, 0), (7.35, 5.9, 0); BOX = V((5.1, 3.9, 2.56))   # behind the table
def build_set(place):
    if place == 'yard': T.courtyard('golden'); return {}
    T.booth(); P = {}
    for o in list(bpy.data.objects):
        if o.name.startswith('Set') and o.data.materials and (o.data.materials[0].name == 'Red_Box' or (o.location - V((5.4, 3.02, 3.05))).length < .1): bpy.data.objects.remove(o)
    E.light('Chair_Light', (-7.5, -4.5, 8), 420, (1, .82, .6), 2.5, aim=(-6.4, 1, 3.6)); E.box((0, -9.5, 5), (22, .3, 11), E.mat('Booth_Wall', (.2, .13, .09), .95), 0, 0).visible_camera = False
    e = bpy.data.objects.new('Prop_Strip', None); bpy.context.scene.collection.objects.link(e); P['strip'] = e; fm = E.mat('Film_Strip', (.16, .06, .02), .2); fr = E.mat('Film_Frame', (.95, .55, .22), .3, 0, .7); ho = E.mat('Film_Hole', (.9, .8, .65), .5, 0, .4)
    L = [E.box((0, 0, 0), (1.5, .015, .34), fm, 0, 0, 'Prop')] + [E.box((-.6 + i * .3, -.012, 0), (.25, .01, .2), fr, 0, 0, 'Prop') for i in range(5)] + [E.box((-.71 + i * .1, -.012, z), (.045, .01, .035), ho, 0, 0, 'Prop') for i in range(15) for z in (-.138, .138)]
    for o in L: o.parent = e
    rd = E.mat('Prop_RedBox', (.6, .02, .015), .4); go = E.mat('Trim_Gold', T.GOLD, .3, .8); st = E.mat('Steel', (.6, .62, .65), .25, .9); inn = E.mat('Box_In', (.16, .05, .04), .9); b = bpy.data.objects.new('Prop_Box', None); bpy.context.scene.collection.objects.link(b); lid = bpy.data.objects.new('Prop_Lid', None); bpy.context.scene.collection.objects.link(lid); lid.parent = b; b.location = BOX; W, D, H = 1.9, 1.3, .62; lid.location = (0, D / 2, H)
    B = [E.box((0, 0, .04), (W, D, .08), inn, 0, 0, 'Prop')] + [E.box((s * W / 2, 0, H / 2), (.08, D, H), rd, 0, .02, 'Prop') for s in (1, -1)] + [E.box((0, s * D / 2, H / 2), (W, .08, H), rd, 0, .02, 'Prop') for s in (1, -1)]; seal = E.cyl((0, -D / 2 - .05, H - .05), (0, -D / 2 - .1, H - .05), .15, E.mat('Seal', (.75, .3, .04), .4), 24, 'Prop'); B.append(seal)
    for o in B: o.parent = b
    T_ = [E.box((0, -D / 2, .1), (W + .08, D + .08, .2), rd, 0, .05, 'Prop'), E.box((0, -D - .05, .08), (.36, .06, .2), go, 0, .02, 'Prop')]
    for o in T_: o.parent = lid
    c = V((-.42, 0, .2)); R = [E.cyl(c + V((0, 0, z)), c + V((0, 0, z + .04)), .42, st, 36, 'Prop') for z in (0, .22)] + [E.cyl(c + V((0, 0, .04)), c + V((0, 0, .22)), .33, E.mat('Film_Roll', (.05, .02, .012), .25), 36, 'Prop'), E.cyl(c + V((0, 0, .26)), c + V((0, 0, .3)), .1, go, 20, 'Prop')]
    for i in range(5): a = i * 1.2566; R.append(E.cyl(c + V((.23 * math.cos(a), .23 * math.sin(a), .262)), c + V((.23 * math.cos(a), .23 * math.sin(a), .268)), .075, inn, 20, 'Prop'))
    for o in R: o.parent = b
    k = bpy.data.objects.new('Prop_Key', None); bpy.context.scene.collection.objects.link(k); k.parent = b; key = [E.cyl((0, 0, 0), (0, 0, .05), .13, go, 28, 'Prop'), E.cyl((0, -.12, .025), (0, -.62, .025), .035, go, 12, 'Prop'), E.box((.07, -.56, .025), (.12, .05, .05), go, 0, .01, 'Prop'), E.box((.06, -.45, .025), (.1, .05, .05), go, 0, .01, 'Prop')] + [E.cyl((.15 * math.cos(i * .5236), .15 * math.sin(i * .5236), .025), (.22 * math.cos(i * .5236), .22 * math.sin(i * .5236), .025), .018, go, 8, 'Prop') for i in range(12)]
    for o in key: o.parent = k
    P.update(lid=lid, key=k, seal=seal, box=b); return P
def film(h, t, P, at, yaw, slide=0, **kw):  # holding the strip up to the light
    c = V((.05, -1.45, 5.02 + .02 * math.sin(t * 2))); stand(h, t, at, yaw, armL=(c + V((.78 - slide * .1, .08, -.12)), (1, .1, -.6)), armR=(c + V((-.78, .08, -.12)), (-1, .1, -.6)), spaceL='root', spaceR='root', curl=.7, **kw)
    a = math.radians(yaw); w = V(at) + V((c.x * math.cos(a) - c.y * math.sin(a), c.x * math.sin(a) + c.y * math.cos(a), c.z)); P['strip'].location = w; P['strip'].rotation_euler = (math.radians(4 * math.sin(t * 1.7)), 0, a)
def hide(P, **on):
    for k, o in P.items():
        for c in [o, *o.children_recursive]: c.hide_render = not on.get(k, k in ('box', 'lid', 'key', 'seal'))
def yard(t, u, c, P): pass
def strip(t, u, c, P):
    hide(P, strip=True); p = ease((t - .5) / .6) * (1 - ease((t - 4.6) / .6)); film(c['kesariya'], t, P, K1, 12, p, face={'EyesWide': .35, 'MouthLaugh': .15}, look=6 * p)
    tip = V((K1[0] + 1.05, K1[1] - 1.35, 4.98)); rest = V((1.0, -.4, 2.9)); w = local(c['tara'], T1, -38, tip); stand(c['tara'], t, T1, -38, look=-14, spaceR='root', armR=(V((-.9, -.7, 3.0)).lerp(w, p), (-.8, .3, -.7)), curlR=.55, armL=((.95, -.42, 2.85), (1, .5, .1)), face={'BrowUp': .7 * (1 - p), 'BrowAngry': .35 * p, 'MouthLaugh': .15})
def papa(t, u, c, P): hide(P, strip=True); film(c['kesariya'], t + 6, P, K1, 12, look=16 * ease((t - .3) / .5), face={'BrowSad': .55, 'BrowUp': .4, 'EyesWide': .3}); stand(c['tara'], t + 6, T1, -38, look=-10, face={'BrowSad': .25})
def aapa1(t, u, c, P):
    hide(P, strip=True); g = math.sin(t * 2.4); stand(c['aapa'], t, (4.7, .1, 0), -30, look=-6 + 5 * math.sin(t * .9), nod=2 * g, armR=((-.72, -.85, 3.0 + .05 * g), (-.8, .4, -.5)), armL=((.72, -.95, 3.05 - .04 * g), (.8, .4, -.5)), curl=.35, face={'BrowSad': .35 * ease((t - 3.5) / 1), 'EyesHappy': .0, 'BrowUp': .3}); film(c['kesariya'], t + 9, P, K1, 40, look=12, face={'BrowSad': .5}); stand(c['tara'], t + 9, T1, 10, look=25, face={'BrowSad': .2})
def chair(t, u, c, P, talk=False):
    hide(P); h = c['kesariya']; x = -7.05 + .75 * ease(t / 4.2) if not talk else -6.45; w = local(h, KC, -62, (x, 1.98, 3.86)); stand(h, t, KC, -62, look=(-4 if not talk else 48 * ease((t - .2) / .7)), nod=14 if not talk else 5, spine=(9, 0, 0), chest=(7, 0, 6), spaceR='root', armR=(w, (-.9, .3, -.5), None), curlR=.25, face={'EyesSad': .35, 'BrowSad': .9, 'MouthFrown': .85}, sway=.6)
def aapa2(t, u, c, P): hide(P); g = math.sin(t * 2.0); s = ease((t - 3.6) / .8); stand(c['aapa'], t + 20, (-2.0, -.6, 0), -48, look=-8, nod=3 * g - 3 * s, armR=(V((-.75, -.8, 2.95)).lerp(V((-.28, -.72, 3.75)), s), (-.9, .4, -.4)), armL=((.8, -.8, 2.9 + .04 * g), (.8, .4, -.5)), curl=.3, face={'BrowSad': .6 * (1 - s), 'BrowUp': .5 * s, 'MouthLaugh': .15 * s})
def table(c, t, tara=None, kf=None, af=None, look=(24, 0, -24), nod=9):
    stand(c['kesariya'], t, K3, 8, look=look[0], nod=nod, armR=((-.7, -1.35, 2.78), (-1, .4, 0)), face=kf or {}); stand(c['aapa'], t, A3, -10, look=look[2], nod=nod, armL=((.72, -1.0, 2.95), (.9, .4, -.3)), face=af or {})
    a = tara or {}; stand(c['tara'], t, T3, 0, nod=a.pop('nod', nod), **a)
def tline(t, u, c, P): hide(P); P['lid'].rotation_euler = (0, 0, 0); P['seal'].hide_render = False; w = local(c['tara'], T3, 0, BOX + V((-.55, -.1, .95))); table(c, t, dict(nod=6 - 8 * math.sin(t * 1.2) ** 2, look=-16 * math.sin(t * .9), spaceR='root', armR=(w, (-1, .3, -.3)), curlR=.15, armL=((.95, -.42, 2.85), (1, .5, .1)), face={'BrowUp': .6, 'MouthLaugh': .3}), look=(20, 0, -20), nod=5, kf={'BrowUp': .5, 'EyesWide': .3}, af={'BrowUp': .3})
def openbox(t, u, c, P):
    hide(P); o = ease((t - 1.5) / .8); P['seal'].hide_render = t > .95; P['lid'].rotation_euler = (math.radians(-108 * o), 0, 0); lift = ease((t - 3.7) / .9); hold = V((.45, .1, .12)).lerp(V((.45, -.1, 1.5)), lift); P['key'].location = hold; P['key'].rotation_euler = (math.radians(80 * lift), 0, math.radians(20 - 20 * lift + 25 * lift * math.sin((t - 4.4) * 1.6)))
    j = -.12 * math.sin(max(0, min(1, (t - .6) / .35)) * math.pi); hx = lambda s, z: BOX + V((s * .72, -.62 + j, z)); up = BOX + V((.45, -.0, .3)).lerp(V((.45, .02, 1.62)), lift); g = ease((t - 2.8) / .7); a = V(hx(-1, .72)).lerp(BOX + V((-1.15, .2, .3)), ease((t - 1.5) / .6)); b = V(hx(1, .72)).lerp(BOX + V((1.15, .2, .3)), ease((t - 1.5) / .6)).lerp(up, g); L = lambda w: local(c['tara'], T3, 0, w)
    table(c, t + 6, dict(nod=16 - 10 * lift, spine=(12 - 6 * lift, 0, 0), chest=(8, 0, 0), spaceL='root', spaceR='root', armR=(L(a), (-1, .3, -.2)), armL=(L(b), (1, .3, -.2)), curl=.5, face={'EyesWide': .8 * o, 'BrowUp': .8 * o, 'MouthLaugh': .35 * lift}), look=(26, 0, -26), nod=14 - 8 * lift, kf={'EyesWide': .9 * o, 'BrowUp': .8 * o}, af={'EyesWide': .6 * o, 'BrowUp': .7 * o})
SHOTS = [
    Shot('yard', 11, yard, lambda t, u: (V((-9.5 + 9.0 * ease(u), -17 + 10.5 * ease(u), 13.5 - 9.4 * ease(u * 1.1))), V((-1 + 1 * u, 8, 5.4 - 1.2 * ease(u))), 27 + 3 * u, 2 * (1 - u)), place='yard'),
    Shot('strip', 6, strip, lambda t, u: (V((.4 + .3 * u, -9.2 + .5 * u, 4.7)), V((.75, 0, 4.25)), 42), [('tara', 'बीच में पकड़ेगा तो पूरी गली तेरे अँगूठे की फ़िल्म देखेगी', 1.0, 4.9)], place='booth'),
    Shot('papa', 3.5, papa, lambda t, u: (V((1.3, -7.2 + .5 * u, 4.9)), V((-.05, 0, 4.75)), 62), [('kesariya', 'इसमें पापा हैं', .9, 2.2)], place='booth'),
    Shot('aapa1', 7.5, aapa1, lambda t, u: (V((4.0 - .2 * u, -7.6 + .5 * u, 4.4)), V((4.15, .1, 4.05)), 48), [('aapa', 'कैमरा उन्हीं का था', .5, 1.9), ('aapa', 'हर साल तुम सबको खींचा', 2.3, 4.0), ('aapa', 'ख़ुद कभी सामने आए ही नहीं', 4.6, 6.7)], place='booth'),
    Shot('chair', 5, chair, lambda t, u: (V((-8.6 + .5 * u, -7.6, 4.3)), V((-6.5, 1.4, 3.95)), 37 + 4 * u), place='booth'),
    Shot('parking', 5, lambda t, u, c, P: chair(t, u, c, P, True), lambda t, u: (V((-6.6, -7.6 + .5 * u, 4.5)), V((-6.05, .7, 4.35)), 44), [('kesariya', 'कल से यहाँ पार्किंग होगी आपा', 1.1, 3.4)], place='booth'),
    Shot('aapa2', 8, aapa2, lambda t, u: (V((-4.6, -6.6 + .6 * u, 4.3)), V((-2.0, -.6, 3.95)), 50), [('aapa', 'भैरव का बोर्ड तो यही कहता है', .5, 2.7), ('aapa', 'तेरे अब्बा कहते थे ये जगह मोहल्ले की है', 3.7, 7.0)], place='booth'),
    Shot('tara_box', 6, tline, lambda t, u: (V((4.2 + .4 * u, -5.2 + .3 * u, 4.9)), V((5.0, 5, 4.0)), 40), [('tara', 'आज आख़िरी डिब्बा भी देख लेते हैं', .5, 2.6), ('tara', 'शायद अंकल कुछ छोड़ गए हों', 3.1, 5.0)], place='booth'),
    Shot('open', 8, openbox, lambda t, u: (V((5.0, -1.9 + .6 * ease(u), 6.2 - .5 * u)), V((5.1, 4.6, 3.75 + .5 * ease((t - 3.4) / 1.2))), 31 + 4 * u), place='booth'),
]
