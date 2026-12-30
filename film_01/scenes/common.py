"""Fight, prop and weather helpers shared by sequences 06-12."""
import math, random, bpy
from mathutils import Vector as V, Euler
import environments as E, noor_talkies as T
from film import Shot, stand, put, local, ease
from scenes import seq03 as Q, seq05 as F
from scenes.seq05 import hand, stick, fly, slump, guard, leap, MAD, OUCH
SX = Q.SX; sit = Q.sit; WOW = {'EyesWide': .9, 'BrowUp': .9}; SAD = {'EyesSad': .6, 'BrowSad': 1, 'MouthFrown': .7}; GRIN = {'BrowUp': .5, 'MouthLaugh': .5}
def group(P, n, parts, loc=(0, 0, -9)):
    e = bpy.data.objects.new('Prop_' + n, None); bpy.context.scene.collection.objects.link(e); P[n] = e
    for o in parts: o.parent = e
    e.location = loc; return e
def key(P):
    go = E.mat('Trim_Gold', T.GOLD, .3, .8); return group(P, 'key', [E.cyl((0, 0, 0), (0, 0, .05), .13, go, 28, 'Prop'), E.cyl((0, -.12, .025), (0, -.62, .025), .035, go, 12, 'Prop'), E.box((.07, -.56, .025), (.12, .05, .05), go, 0, .01, 'Prop')] + [E.cyl((.15 * math.cos(i * .5236), .15 * math.sin(i * .5236), .025), (.22 * math.cos(i * .5236), .22 * math.sin(i * .5236), .025), .018, go, 8, 'Prop') for i in range(12)])
def deed(P):   # envelope, and the unfolded lease with the trust seal
    pa = E.mat('Paper_Old', (.82, .66, .4), .85); ink = E.mat('Paper_Ink', (.1, .06, .05), .8); red = E.mat('Seal_Red', (.7, .04, .03), .5); group(P, 'env', [E.box((0, 0, 0), (1.05, .05, .7), pa, 0, .01, 'Prop'), E.cyl((0, -.03, 0), (0, -.05, 0), .13, red, 24, 'Prop')])
    group(P, 'deed', [E.box((0, 0, 0), (1.15, .02, 1.55), pa, 0, 0, 'Prop')] + [E.box((-.02 + .05 * (i % 2), -.015, .55 - i * .13), (.86 - .12 * (i % 3), .01, .035), ink, 0, 0, 'Prop') for i in range(7)] + [E.cyl((.28, -.012, -.5), (.28, -.03, -.5), .19, red, 28, 'Prop')])
def rainmat():   # streaks fade out close to the lens, so none of them becomes a white bar
    m = bpy.data.materials.get('Rain_Drop')
    if m: return m
    m = bpy.data.materials.new('Rain_Drop'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); mx = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (.6, .75, 1, 1); em.inputs[1].default_value = .55; cd = N('ShaderNodeCameraData'); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = 4; mr.inputs[2].default_value = 10; mr.inputs[4].default_value = .6
    nt.links.new(cd.outputs['View Distance'], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def rain(P, n=700, area=17, y0=-14, seed=5):
    R = random.Random(seed); vs, fs = [], []
    for i in range(n):
        x, y, z = R.uniform(-area, area), R.uniform(y0, 14), R.uniform(0, 12); l = R.uniform(.45, .9); w = .011
        for k in (0, 12): q = len(vs); vs += [(x - w, y, z + k), (x + w, y, z + k), (x + w + .06, y, z + k + l), (x - w + .06, y, z + k + l)]; fs.append((q, q + 1, q + 2, q + 3))
    me = bpy.data.meshes.new('Rain'); me.from_pydata(vs, [], fs); me.materials.append(rainmat()); o = bpy.data.objects.new('Prop_Rain', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; P['rain'] = o
def pour(P, t): P['rain'].location = (0, 0, -(t * 21 % 12))
def roof(wet=True, face=False):
    """The rooftop at night. face=True also builds the street side used in sequence 01."""
    P = {}
    if face: from scenes import seq01; P = seq01.build_set()
    else: E.rooftop_city()
    E.box((0, -14.6, .4), (36, .7, 2.0), E.mat('Parapet', (.3, .28, .32)), 0, .05) if not face else None
    if wet: rain(P)
    E.light('Roof_Fill', (4, -11, 9), 520, (.62, .75, 1), 5, aim=(0, 2, 2)); return P
def kneel(h, t, at, yaw, **kw): stand(h, t, at, yaw, **{**dict(hips=(0, -.05, -1.12), spine=(14, 0, 0), chest=(8, 0, 0), legL=((.5, -.95, .46), (.25, -1, .5), (0, 0, 4)), legR=((-.45, .95, .55), (-.2, -1, -.8), (55, 0, 0))), **kw})
def low(h, t, at, yaw, **kw):  # on both knees
    stand(h, t, at, yaw, **{**dict(hips=(0, 0, -1.42), spine=(10, 0, 0), legL=((.5, 1.0, .5), (.15, -1, -.9), (62, 0, 4)), legR=((-.5, 1.0, .5), (-.15, -1, -.9), (62, 0, -4))), **kw})
def step(h, seat, t, at, yaw, **kw):  # sitting on a step whose top is `seat` above the feet
    k = h.arm.scale[0]; dz = seat / k - 2.05; stand(h, t, at, yaw, **{**dict(hips=(0, .15, dz), spine=(8, 0, 0), legL=((.42, -1.25, .46), (.15, -1, .3), (0, 0, 5)), legR=((-.42, -1.0, .46), (-.15, -1, .3), (0, 0, -5)), armL=((.8, -1.0, 2.6 + dz), (1, .4, 0)), armR=((-.8, -1.0, 2.6 + dz), (-1, .4, 0))), **kw})
def punch(h, t, at, yaw, k, side='R', z=4.2, **kw):  # k: 0 guard, 1 fully extended
    s = -1 if side == 'R' else 1; g = V((s * .5, -.95, 3.95)); a = {'arm' + side: (g.lerp(V((s * .1, -2.0, z)), k), (s, .2, -.3))}; guard(h, t, at, yaw, **{**a, 'chest': (4 + 6 * k, 0, -s * 34 * k), 'spine': (6 + 5 * k, 0, -s * 14 * k), 'hips': (0, -.3 * k, -.1 - .1 * k), **kw})
def recoil(h, t, at, yaw, k, **kw): guard(h, t, at, yaw, **{**dict(spine=(6 - 26 * k, 0, 10 * k), chest=(-14 * k, 0, 8 * k), nod=-22 * k, armL=(V((.55, -1.15, 4.1)).lerp(V((1.4, -.5, 3.6)), k), (1, .2, -.4)), armR=(V((-.5, -.95, 3.95)).lerp(V((-1.4, -.4, 3.5)), k), (-1, .2, -.4)), face=OUCH if k > .25 else MAD), **kw})
def bh(h, t, at, yaw, **kw): from scenes.seq04 import bh as f; f(h, t, at, yaw, **kw)
def pull(names_y, name, pivot):   # collects set pieces under one pivot so they can move together
    e = bpy.data.objects.new('Prop_' + name, None); bpy.context.scene.collection.objects.link(e); e.location = pivot
    for o in names_y: o.location = o.location - V(pivot); o.parent = e
    return e
def frame_pieces(): return [o for o in bpy.data.objects if o.name.startswith('Set') and o.type == 'MESH' and 16.6 < o.location.y < 17.7 and o.location.z > 1.6 and o.data.materials and o.data.materials[0].name.startswith(('Trim_Gold', 'Screen')) and abs(o.location.x) < 9 and o.location.z < 13]
