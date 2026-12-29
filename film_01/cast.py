"""FILM 01 cast: every character is the master rig plus a sheet, so all 9 actions, lip-sync and IK work on everybody.
  import cast; people = cast.build(['kesariya', 'tara'], engine='EEVEE')     # first one clears the file"""
import math
from mathutils import Vector as V, Matrix
import bpy, bmesh, master_rig
def cap_hair(N, front=.75, side=.12, lumps=(), thick=.055, name='Hair', m='hair', keep=None):
    """Scalp shell with a hairline, plus lumps [(centre, radii)] in head units around the head centre."""
    C, R = N['HEAD_C'], N['HEAD_R']; c = N['Clay'](); c.bm.verts.ensure_lookup_table(); c.ell(C, (R + thick,) * 3); o = c.done(name, m, .035, 2)
    test = keep or (lambda q: q.z > side - front * q.y * (1 if q.y < 0 else .8) * (1 if q.y < 0 else 1)); N['cut'](o, lambda p: not test((p - C) / (R + thick))); N['tidy'](o, 6); N['cavity'](o, .6); N['rigid'](o, 'head')
    if lumps: blob(N, [(C + V(a) * R, [q * R for q in r]) for a, r in lumps], name + '_Lumps', m, 'head')
def blob(N, parts, name, m, bone, voxel=.03, k=.8, smooth=3):
    c = N['Clay']()
    for p in parts: c.cap(V(p[0]), V(p[1]), p[2], p[3], max(9, int((V(p[1]) - V(p[0])).length / min(p[2], p[3]) * 1.6))) if len(p) == 4 else c.ell(V(p[0]), p[1])
    o = c.done(name, m, voxel, smooth); N['cavity'](o, k); return N['rigid'](o, bone)
def on(N, a, e, l=0): return N['onhead'](a, e, l)
def stache(N, w=.34, e=-.2, r=.055, droop=.08, curl=0): blob(N, [q for s in (1, -1) for q in ((on(N, s * .03, e, .03), on(N, s * w * .6, e - droop * .4, .03), r, r * .85), (on(N, s * w * .6, e - droop * .4, .03), on(N, s * w, e - droop + curl, .03), r * .85, r * .3))], 'Moustache', 'hair', 'head', .016)
def mesh(N, verts, faces, name, m):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.shade_smooth(); return N['link'](me, name, m)
def torus(N, c, r, t, f, name, m, bone, ink=0):  # ring facing direction f
    q = V(f).to_track_quat('Z', 'Y'); a, b = 40, 10; vs = [V(c) + q @ V(((r + t * math.cos(j / b * 6.2832)) * math.cos(i / a * 6.2832), (r + t * math.cos(j / b * 6.2832)) * math.sin(i / a * 6.2832), t * math.sin(j / b * 6.2832))) for i in range(a) for j in range(b)]
    return N['rigid'](mesh(N, vs, [(i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + (j + 1) % b, i * b + (j + 1) % b) for i in range(a) for j in range(b)], name, m), bone, ink)
def skirt(N, hem=1.3, r0=.66, r1=.98, m='ganji', top=2.95, folds=11, open_front=0):
    """Kurta, coat or skirt tail: hangs from the waist and follows the thighs lower down."""
    ss = N['ss']; na, nz = 96, 22; vs = []
    for j in range(nz):
        t = j / (nz - 1); z = top + (hem - top) * t; r = r0 + (r1 - r0) * t ** .8
        for i in range(na): a = i / na * 6.2832; q = 1 + .05 * t * math.sin(a * folds + 1.3) + .02 * t * math.sin(a * 5); vs.append(V((r * q * math.sin(a), .02 - r * q * .84 * math.cos(a), z)))
    fs = [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(nz - 1) for i in range(na) if not (open_front and j > 6 and min(i, na - 1 - i) < open_front)]
    o = mesh(N, vs, fs, 'Skirt', m); q = o.modifiers.new('m', 'SOLIDIFY'); q.thickness = .035; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='m'); N['cavity'](o, .8)
    def w(p): u = .8 * ss(2.6, 1.7, p.z); l = ss(-.35, .35, p.x); return {'pelvis': 1 - u, 'thigh.L': u * l, 'thigh.R': u * (1 - l)}
    N['setw'](o, w); N['bind'](o); N['outline'](o); N['PARTS'].append(o); return o
def collar(N, m='ganji', r=.34, z=4.52, h=.2): return blob(N, [((r * .98 * math.sin(a), .05 - r * .95 * math.cos(a), z - .08 * math.cos(a)), (r * .95 * math.sin(a), .05 - r * .92 * math.cos(a), z + h - .1 * math.cos(a)), .055, .045) for a in [i / 28 * 6.2832 for i in range(28)]], 'Collar', m, 'chest')
def buttons(N, m='gold', y=-.62, zs=(3.0, 3.35, 3.7, 4.0)): return blob(N, [((0, front(N, z), z), (.055, .035, .055)) for z in zs], 'Buttons', m, 'chest', .012)
def front(N, z):  # outermost point of the shirt at the middle of the chest
    return min((v.co.y for v in N['ganji'].data.vertices if abs(v.co.x) < .08 and abs(v.co.z - z) < .06), default=-.5)

def x_moh1(N): cap_hair(N, .7, .12, [((0, -.4, .92), (.5, .4, .16))]); stache(N, .3); buttons(N)
def x_moh2(N): cap_hair(N, .3, .35, [((s * .85, .15, .15), (.16, .35, .3)) for s in (1, -1)]); stache(N, .42, r=.07); collar(N, 'ganji', .34, 4.46, .14)
def x_moh3(N): C, R = N['HEAD_C'], N['HEAD_R']; cap_hair(N, .7, .05, [((0, .95, .45), (.42, .4, .42)), ((.35, -.55, .82), (.4, .2, .2)), ((-.35, -.55, .82), (.4, .2, .2))]); [torus(N, on(N, s * 1.45, -.4, .08), .08, .025, (1, .3, 0), 'Hoop', 'gold', 'head') for s in (1, -1)]; collar(N, 'cloth2', .35, 4.46, .16)
def x_moh4(N): cap_hair(N, .75, .1, [((x, -.3, 1.0), (.22, .22, .2)) for x in (-.4, 0, .4)]); collar(N, 'ganji', .33, 4.44, .1)
def x_tara(N):  # long golden waves, hoops, zip jacket with a gold belt
    C, R = N['HEAD_C'], N['HEAD_R']; cap_hair(N, .72, .02, [((.4, -.6, .78), (.44, .22, .24)), ((-.28, -.62, .82), (.46, .22, .22)), ((.1, -.2, 1.0), (.6, .6, .2))]); H = lambda x, y, z: C + V((x, y, z)) * R; L = []
    for x, y, z, w in ((-.9, .5, -1.25, .3), (-.5, .92, -1.55, .33), (0, 1.05, -1.7, .35), (.5, .92, -1.55, .33), (.9, .5, -1.25, .3)):   # wavy back hair
        P = [H(x * .75, y * .72, .55), H(x * 1.12, y * 1.0, -.05), H(x * .98, y * 1.08, -.65), H(x * 1.2, y * 1.2, z + .3), H(x * 1.02, y * 1.12, z)]; Q = [w * .8, w, w * .92, w * .78, .05]; L += [(P[i], P[i + 1], Q[i], Q[i + 1]) for i in range(4)]
    blob(N, L, 'Long_Hair', 'hair', 'head', .03, .5, 12); blob(N, [q for s in (1, -1) for q in ((H(s * .62, -.62, .66), H(s * 1.0, -.38, .2), .17, .17), (H(s * 1.0, -.38, .2), H(s * 1.02, -.2, -.35), .17, .13), (H(s * 1.02, -.2, -.35), H(s * 1.14, -.24, -.8), .13, .03))], 'Side_Locks', 'hair', 'head', .025, .5, 8)
    [torus(N, on(N, s * 1.42, -.42, .1), .11, .025, (1, .3, 0), 'Hoop', 'gold', 'head') for s in (1, -1)]; collar(N, 'cloth2', .35, 4.46, .16); z0 = 2.95; blob(N, [((0, front(N, z) - .005, z), (0, front(N, z + .1) - .005, z + .1), .022, .022) for z in [z0 + i * .1 for i in range(13)]], 'Zip', 'gold', 'chest', .012)
def x_bhairav(N):
    cap_hair(N, .8, .1, [((.3, -.35, .9), (.3, .6, .14)), ((-.3, -.35, .9), (.3, .6, .14)), ((.9, .1, .1), (.13, .3, .4)), ((-.9, .1, .1), (.13, .3, .4))]); stache(N, .52, -.17, .075, .05, .13); blob(N, [(on(N, s * .1 * i, -.62 + .02 * i, .0), (.08, .07, .13)) for i in range(4) for s in (1, -1)], 'Beard', 'hair', 'head', .02)
    skirt(N, 1.15, .8, 1.04, open_front=3); collar(N, 'cloth2', .38, 4.5, .24); buttons(N, zs=(2.85, 3.2, 3.55, 3.9)); W, d, F = (N['J']['R'][k] for k in 'WdF'); g = W + d * .5 + N['J']['R']['O'] * -.1
    blob(N, [(g - F * -.35, g + F * -2.9, .055, .05)], 'Cane', 'dark', 'hand.R', .02); blob(N, [(g + F * .42, (.14, .14, .14))], 'Cane_Knob', 'gold', 'hand.R', .02)
def x_rana(N):
    cap_hair(N, .62, .22, thick=.02); collar(N, 'ganji', .35, 4.46, .26); blob(N, [(on(N, -.72, .42, .005), on(N, -.52, -.12, .005), .014, .008)], 'Scar', 'blush', 'head', .01); blob(N, [((s * .5, front(N, 3.0) + .12, 2.72), (0, front(N, 2.72) - .01, 2.72), .06, .06) for s in (1, -1)], 'Belt', 'dark', 'pelvis', .02); blob(N, [((0, front(N, 2.72) - .05, 2.72), (.12, .05, .09))], 'Buckle', 'silver', 'pelvis', .015)
def x_bunty(N):
    cap_hair(N, .7, .18)
    C, R = N['HEAD_C'], N['HEAD_R']; blob(N, [q for x, y, h, lx, ly in ((-.5, -.35, .75, -.25, -.1), (-.25, -.5, 1.1, -.12, -.1), (.02, -.55, 1.35, .05, -.05), (.3, -.5, 1.15, .22, -.05), (.52, -.32, .8, .34, 0), (-.35, -.05, .9, -.2, .15), (0, -.1, 1.25, .05, .12), (.36, -.05, .95, .25, .15), (0, .35, .8, .0, .3)) for b in [C + V((x, y, .72)) * R] for q in ((b, b + V((lx * .5, ly * .5, h * .5)), .24, .17), (b + V((lx * .5, ly * .5, h * .5)), b + V((lx, ly, h)), .17, .02))], 'Spikes', 'hair', 'head'); collar(N, 'cloth2', .34, 4.44, .1)
    P = [(x, z) for x, z in ((-.35, 3.95), (.32, 3.6), (-.3, 3.2), (.38, 2.95), (.4, 4.1), (-.05, 2.8))]; blob(N, [((x + .1 * math.cos(a), min((v.co.y for v in N['ganji'].data.vertices if abs(v.co.x - x) < .07 and abs(v.co.z - z) < .07), default=-.4) + .015, z + .1 * math.sin(a)), (.06, .03, .06)) for x, z in P for a in (0, 1.257, 2.513, 3.77, 5.027)], 'Flowers', 'cloth2', 'chest', .014, 0)
    blob(N, [((.75, .3, 3.0), (.3, .22, .36)), ((.62, .05, 2.7), (.12, .3, .1))], 'Bag', 'cloth2', 'pelvis'); blob(N, [((.66, front(N, 3.2) + .2, 3.1), (-.1, front(N, 3.9) - .02, 3.95), .04, .04), ((-.1, front(N, 3.9) - .02, 3.95), (-.42, .0, 4.5), .04, .04), ((-.42, .0, 4.5), (.1, .6, 3.95), .04, .04), ((.1, .6, 3.95), (.72, .38, 3.2), .04, .04)], 'Strap', 'dark', 'chest', .02)
def x_aapa(N):
    cap_hair(N, .74, -.05, [((0, .95, .55), (.42, .36, .42)), ((.88, -.05, .05), (.14, .4, .42)), ((-.88, -.05, .05), (.14, .4, .42))]); [torus(N, on(N, s * .47, .08, .05), .3, .02, on(N, s * .47, .08, 1) - N['HEAD_C'], 'Glasses', 'gold', 'head') for s in (1, -1)]; blob(N, [(on(N, -.1, .1, .06), on(N, .1, .1, .06), .018, .018), (on(N, .84, .1, .05), on(N, 1.5, .1, .02), .016, .016), (on(N, -.84, .1, .05), on(N, -1.5, .1, .02), .016, .016)], 'Glasses_Bar', 'gold', 'head', .01)
    skirt(N, 1.0, .74, 1.12, folds=13); [blob(N, [(on(N, s * 1.52, -.26, .03), (.05, .05, .07))], 'Earring', 'gold', 'head', .012) for s in (1, -1)]
    f = lambda z: front(N, z) - .1; blob(N, [q for s in (1, -1) for i in range(4) for o_ in [i * .075] for q in (((s * (.36 + o_), .3, 4.42), (s * (.36 + o_), f(4.05) + .1 + o_, 4.36), .06, .06), ((s * (.36 + o_), f(4.05) + .1 + o_, 4.36), (s * (.27 + o_ * .8), f(3.75) - .02 + o_ * .5, 3.8), .06, .055), ((s * (.27 + o_ * .8), f(3.75) - .02 + o_ * .5, 3.8), (s * (.3 + o_), min(f(3.1), f(2.9)) + .0 + o_ * .6, 2.55), .055, .06))], 'Dupatta', 'cloth2', 'chest')
def x_pita(N): cap_hair(N, .74, .1, [((.3, -.6, .8), (.45, .24, .18)), ((-.35, -.5, .84), (.4, .26, .16))]); stache(N, .3, -.19, .055, .06); collar(N, 'ganji', .34, 4.46, .12); buttons(N, 'white', zs=(2.9, 3.2, 3.5, 3.8, 4.05))
def x_chhota(N): cap_hair(N, .66, .2, [((.1, -.3, 1.0), (.4, .4, .2)), ((.2, -.35, 1.2), (.2, .2, .2)), ((-.1, -.1, 1.16), (.2, .24, .2))])
def x_gunda(col):
    def f(N):
        cap_hair(N, .74, .22, m='cloth2', name='Bandana', thick=.04); b = N['HEAD_C'] + V((.1, .78, .2)); blob(N, [(b, (.1, .1, .1)), (b, b + V((.28, .25, -.32)), .07, .11), (b, b + V((-.12, .3, -.36)), .07, .1)], 'Knot', 'cloth2', 'head'); blob(N, [(on(N, s * q * .11, -.6 + .03 * q, .0), (.07, .05, .09)) for q in range(5) for s in (1, -1)], 'Stubble', 'hair', 'head', .02) if col % 2 else stache(N, .32, -.2, .05, .16)
    return f
K = (.95, .235, .006); GS = ((.16, .2, .05), (.33, .11, .04), (.05, .16, .22), (.3, .07, .12)); GC = ((.6, .04, .03), (.75, .5, .05), (.7, .7, .7), (.05, .3, .15))
CAST = {'kesariya': {},
    'moh1': dict(skin=(.42, .2, .62), top=(.85, .55, .08), pants=(.2, .1, .05), shoe=(.3, .12, .05), iris=(.1, .3, .1), hair=(.02, .015, .02), bulk=.72, wide=.78, legs=.8, belly=.62, soft=60, muscle=.1, height=.93, shirt=1, sleeve=.62, extra=x_moh1),
    'moh2': dict(skin=(.2, .55, .3), top=(.75, .78, .85), pants=(.05, .07, .16), shoe=(.15, .15, .18), iris=(.35, .15, .03), hair=(.3, .3, .32), bulk=.66, wide=.74, legs=.76, soft=60, muscle=.1, height=.9, shirt=1, sleeve=1.05, extra=x_moh2),
    'moh3': dict(skin=(.9, .45, .55), top=(.1, .3, .7), pants=(.3, .05, .2), shoe=(.8, .7, .3), iris=(.05, .25, .5), hair=(.2, .03, .02), cloth2=(.95, .8, .3), curvy=1, bulk=.7, wide=.72, legs=.76, soft=45, muscle=.1, height=.88, shirt=1, sleeve=.9, lash=1.8, extra=x_moh3),
    'moh4': dict(skin=(.3, .5, .85), top=(.2, .55, .2), pants=(.35, .3, .25), shoe=(.7, .1, .05), iris=(.3, .12, .02), hair=(.05, .02, .01), bulk=.66, wide=.72, legs=.72, soft=80, muscle=.1, height=.66, shirt=1, sleeve=.6, extra=x_moh4),
    'tara': dict(skin=(.015, .42, .47), top=(.62, .025, .16), pants=(.025, .035, .1), shoe=(.8, .8, .82), iris=(.75, .3, .02), hair=(.86, .5, .1), cloth2=(.95, .55, .05), curvy=1, bulk=.78, wide=.76, legs=.86, muscle=.1, soft=45, height=.95, shirt=1, sleeve=1.35, lash=2.1, browk=.58, face=dict(hiH=.235, loH=.17, ir=.185, w=.235, bang=.2), extra=x_tara),
    'bhairav': dict(skin=(.27, .03, .15), top=(.02, .018, .03), pants=(.05, .02, .045), shoe=(.09, .035, .02), iris=(.85, .4, .01), hair=(.22, .22, .24), cloth2=(.6, .33, .05), bulk=1.12, wide=1.06, belly=.82, muscle=.6, height=1.2, shirt=1, sleeve=1.85, browk=1.5, face=dict(hiH=.125, loH=.12, ir=.13, bang=.55, w=.24, cv=-.03, side=.05), extra=x_bhairav),
    'rana': dict(skin=(.12, .19, .29), top=(.03, .035, .045), pants=(.045, .045, .055), shoe=(.05, .05, .06), iris=(.15, .8, .45), hair=(.02, .02, .025), bulk=.94, wide=.98, legs=.85, height=1.08, shirt=0, glove='R', browk=1.1, face=dict(hiH=.12, loH=.12, ir=.12, bang=.45, cv=0, side=0, w=.2), extra=x_rana),
    'bunty': dict(skin=(.93, .6, .025), top=(.75, .05, .03), pants=(.04, .11, .3), shoe=(.85, .85, .85), iris=(.12, .42, .06), hair=(.09, .03, .015), cloth2=(1, .78, .3), bulk=.66, wide=.7, belly=.6, legs=.82, soft=50, muscle=.3, height=.84, shirt=1, sleeve=.62, browk=.9, face=dict(hiH=.25, loH=.2, ir=.15, tilt=.02, bang=-.05, barc=.1, w=.32, cv=.12, side=.03), extra=x_bunty),
    'aapa': dict(skin=(.82, .24, .25), top=(.03, .2, .27), pants=(.75, .7, .6), shoe=(.35, .1, .04), iris=(.2, .09, .03), hair=(.75, .75, .78), cloth2=(.9, .66, .3), bulk=.7, wide=.74, belly=.7, legs=.62, soft=60, muscle=.15, height=.83, shirt=1, sleeve=1.6, lash=1.3, browk=.55, face=dict(hiH=.17, loH=.14, ir=.14, tilt=.0, bang=.0, barc=.1, w=.24, cv=.1, side=0), extra=x_aapa),
    'pita': dict(skin=K, top=(.35, .5, .68), pants=(.12, .075, .045), shoe=(.12, .05, .025), hair=(.03, .018, .012), bulk=.8, wide=.85, legs=.82, muscle=.35, height=.98, shirt=1, sleeve=.95, face=dict(bang=.1, barc=.08, tilt=.05, cv=.11, side=0), extra=x_pita),
    'chhota': dict(skin=K, top=(.75, .07, .05), pants=(.05, .13, .32), bulk=.62, wide=.66, belly=.55, legs=.8, soft=90, muscle=.1, height=.55, shirt=1, sleeve=.5, browk=.7, face=dict(hiH=.25, loH=.2, ir=.19, tilt=.03, bang=.05, barc=.08, w=.3, cv=.12, side=0), extra=x_chhota),
    **{f'gunda{i + 1}': dict(skin=GS[i], top=(.05, .05, .06) if i % 2 else (.11, .08, .06), pants=(.07, .07, .085) if i % 2 else (.09, .085, .04), shoe=(.06, .05, .05), iris=(.35, .16, .04), cloth2=GC[i], bulk=(1.0, .82, 1.1, .9)[i], wide=(1, .9, 1.05, .95)[i], belly=(0, 0, .85, 0)[i], muscle=.8, height=(1.02, .95, 1.1, .98)[i], browk=1.3, face=dict(hiH=.13, loH=.12, ir=.12, bang=.5, cv=-.04, side=0, w=.22), extra=x_gunda(i)) for i in range(4)}}
def build(names, engine='EEVEE'):
    out = {}
    for i, n in enumerate(names):
        out[n] = h = master_rig.load(engine, cfg={**CAST[n], 'keep': i > 0} if i or CAST[n] else None); h.name = n; h.arm.name = 'RIG_' + n
        for o in h.ns['PARTS']: o.name = f'{n}_{o.name.replace("Kesariya_", "")}'
    return out
