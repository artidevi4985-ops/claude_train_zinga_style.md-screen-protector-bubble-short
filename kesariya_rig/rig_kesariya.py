"""KESARIYA hero: procedural model, armature, 9 actions, contact sheet and motion reel. Blender 5.x.

  blender --background --python rig_kesariya.py -- --out out --blend --sheet
  blender --background --python rig_kesariya.py -- --out out --reel            (PNG frames for ffmpeg)
Options: --engine EEVEE|CYCLES (default EEVEE)  --samples N  --size N  --frames 1-120  --only Walk,Run
Units: about 6.1 high, faces -Y, .L is the character's left (+X). No image files are needed.
"""
import bpy, bmesh, sys, os, math, argparse
from mathutils import Vector as V, Matrix, Quaternion, noise, kdtree
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='out'); ap.add_argument('--engine', default='EEVEE'); ap.add_argument('--samples', type=int, default=24)
ap.add_argument('--size', type=int, default=560); ap.add_argument('--sheet', action='store_true'); ap.add_argument('--reel', action='store_true'); ap.add_argument('--blend', action='store_true')
ap.add_argument('--frames', default=''); ap.add_argument('--only', default='')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); OUT = os.path.abspath(A.out); os.makedirs(OUT, exist_ok=True)
CFG = globals().get('CFG', {}); CF = CFG.get   # film_01/cast.py passes a character sheet here; empty = Kesariya
if not CF('keep'): bpy.ops.wm.read_factory_settings(use_empty=True)
if A.engine.upper() == 'CYCLES': import addon_utils; addon_utils.enable('cycles')
scn = bpy.context.scene; rad = math.radians; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
def ss(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- materials
def mat(name, color, rough=.4, coat=0, sss=0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .04, .02)
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    m.diffuse_color = (*color, 1); return m
SAFFRON = CF('skin', (.95, .235, .006)); shade = lambda c, a=.36, b=1.35: (tuple(q * a for q in c), tuple(min(1, q * b + .02) for q in c)); TOP, PANTS, SHOE = CF('top', (.86, .86, .88)), CF('pants', (.012, .2, .055)), CF('shoe', (.86, .47, .07)); BULK = WIDE = 1.0
M = dict(head=mat('Kesariya_Head', SAFFRON, .16, 1, .05), skin=mat('Kesariya_Skin', SAFFRON, .36, .35, .06), ganji=mat('Ganji_White', TOP, .85, Sheen_Weight=.3), pants=mat('Jogger_Green', PANTS, .8, Sheen_Weight=.25),
         shoe=mat('Sneaker_Yellow', SHOE, .45, .2), sole=mat('Sneaker_White', (.85, .84, .8), .6), white=mat('Eye_White', (.95, .95, .97), .2, .8), iris=mat('Iris_Blue', CF('iris', (.01, .22, .88)), .2, .8),
         ring=mat('Iris_Rim', (.004, .03, .2), .2, .8), dark=mat('Line_Dark', (.02, .007, .004), .4), glint=mat('Glint', (1, 1, 1), .2, 0, Emission_Color=(1, 1, 1, 1), Emission_Strength=1.2), mouth=mat('Mouth', (.1, .004, .008), .5), tongue=mat('Tongue', (.75, .1, .1), .35, .5),
         lid=mat('Eyelid', (.62, .5, .74), .4), blush=mat('Blush', (.85, .05, .03), .5), sleeve=mat('Sleeve', CF('sleeve_col', TOP), .8, Sheen_Weight=.25), hair=mat('Hair', CF('hair', (.03, .015, .01)), .35, .3), gold=mat('Gold', (.85, .5, .1), .25, Metallic=1), silver=mat('Silver', (.75, .78, .82), .22, Metallic=1), cloth2=mat('Cloth2', CF('cloth2', (.8, .7, .5)), .85), tear=mat('Tear', (.25, .7, 1), .05, 1), cuff=mat('Jogger_Cuff', tuple(q * .7 for q in PANTS), .9))

# ---------------------------------------------------------------- mesh helpers
def paint(m, dark, light, a=.3, b=.5, c=.74):  # colour follows the 'cav' attribute: grooves darker, peaks lighter
    nt = M[m].node_tree; bs = nt.nodes['Principled BSDF']; base = bs.inputs['Base Color'].default_value[:]; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'cav'; rp = nt.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
    e[0].position, e[0].color = a, (*dark, 1); e[1].position, e[1].color = c, (*light, 1); q = e.new(b); q.color = base; nt.links.new(at.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], bs.inputs['Base Color'])
if CFG: [paint(n, *shade(c)) for n, c in (('skin', SAFFRON), ('ganji', TOP), ('sleeve', CF('sleeve_col', TOP)), ('pants', PANTS), ('hair', CF('hair', (.03, .015, .01))))]
else: paint('skin', (.42, .055, .004), (1, .4, .03)); paint('ganji', (.33, .34, .42), (.95, .95, .95), .28); paint('pants', (.002, .055, .018), (.03, .36, .1), .28)
paint('shoe', *(shade(SHOE) if CFG else ((.4, .17, .02), (.98, .65, .16)))); paint('sole', (.4, .37, .32), (.92, .9, .86))
def cavity(o, k=1.0, it=4):
    import numpy as np
    me = o.data; n = len(me.vertices); co = np.empty(n * 3); no = np.empty(n * 3); ed = np.empty(len(me.edges) * 2, int); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); me.edges.foreach_get('vertices', ed)
    co, no, ed = co.reshape(-1, 3), no.reshape(-1, 3), ed.reshape(-1, 2); deg = np.maximum(np.bincount(ed.ravel(), minlength=n), 1)
    def avg(q): return np.stack([np.bincount(ed[:, 0], q[ed[:, 1], i], n) + np.bincount(ed[:, 1], q[ed[:, 0], i], n) for i in range(q.shape[1])], 1) / deg[:, None]
    far = co
    for _ in range(10): far = avg(far)
    c = -((far - co) * no).sum(1)[:, None]
    for _ in range(it): c = avg(c)
    c = c[:, 0] - np.median(c); c = np.clip(.5 + c * 26 * k, 0, 1); at = me.attributes.new('cav', 'FLOAT', 'POINT'); at.data.foreach_set('value', c.astype('f'))
ink = bpy.data.materials.new('Ink_Outline'); ink.use_nodes = True; nt = ink.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); ge = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.05, .012, .003, 1)
lp = nt.nodes.new('ShaderNodeLightPath'); ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'SUBTRACT'; ma.inputs[0].default_value = 1; mb = nt.nodes.new('ShaderNodeMath'); mb.operation = 'MAXIMUM'
nt.links.new(lp.outputs['Is Camera Ray'], ma.inputs[1]); nt.links.new(ma.outputs[0], mb.inputs[0]); nt.links.new(ge.outputs['Backfacing'], mb.inputs[1]); nt.links.new(mb.outputs[0], mx.inputs[0]);  # the shell is seen by the camera only, so it blocks no light
nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); ink.use_backface_culling = True; ink.use_backface_culling_shadow = True
def outline(o, th=.017): o.data.materials.append(ink); q = o.modifiers.new('Ink', 'SOLIDIFY'); q.thickness = th; q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = 20
def link(me, name, m): o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); me.materials.append(M[m]); return o
class Clay:  # union of ellipsoids and capsules -> voxel remesh -> smooth
    def __init__(s): s.bm = bmesh.new()
    def at(s, c): return V((c[0] * WIDE, c[1], c[2])) if isinstance(c, tuple) and c[2] > 2.6 else V(c)   # torso parts follow the shoulder width
    def ell(s, c, r, ax=(X, Y, Z)):
        R = Matrix((ax[0], ax[1], ax[2])).transposed().to_4x4()
        bmesh.ops.create_icosphere(s.bm, subdivisions=4, radius=1, matrix=Matrix.Translation(s.at(c)) @ R @ Matrix.Diagonal((*(q * BULK for q in r), 1)))
    def cap(s, a, b, ra, rb, n=9):
        a, b = s.at(a), s.at(b)
        for i in range(n): k = i / (n - 1); bmesh.ops.create_icosphere(s.bm, subdivisions=3, radius=(ra + (rb - ra) * k) * BULK, matrix=Matrix.Translation(a.lerp(b, k)))
    def done(s, name, m, voxel=.03, smooth=5, edit=None, factor=.5):
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); o = link(me, name, m); bpy.context.view_layer.objects.active = o
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='r')
        if edit: edit(o.data)
        q = o.modifiers.new('s', 'SMOOTH'); q.factor = factor; q.iterations = smooth; bpy.ops.object.modifier_apply(modifier='s'); o.data.shade_smooth(); return o
def tidy(o, n=14):  # smooth the open edge left by cut()
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3): bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.is_boundary and len([e for e in v.link_edges if e.is_boundary]) == 2 and len(v.link_faces) == 1], context='VERTS')
    for _ in range(n):
        new = {v: sum(((e.other_vert(v)).co for e in v.link_edges if e.is_boundary), V()) / 2 for v in bm.verts if v.is_boundary and sum(e.is_boundary for e in v.link_edges) == 2}
        for v, q in new.items(): v.co = v.co.lerp(q, .5)
    bm.to_mesh(o.data); bm.free()
def cut(o, dead):  # delete vertices where dead(co)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if dead(v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free()
def folds(o, amp):  # cloth creases: amp(co) -> strength, coordinates squeezed along the fold direction
    ns = [v.normal.copy() for v in o.data.vertices]
    for v, n in zip(o.data.vertices, ns):
        a, q = amp(v.co)
        if a: v.co += n * a * (1 - 2 * abs(noise.noise(q)) ** .7 * 1.2)

# ---------------------------------------------------------------- joints of the bind pose (A-pose, arms 45 degrees)
WIDE = CF('wide', 1.0); J = {}; HEAD_C, HEAD_R = V((0, -.04, 5.23)), .8
for s, k in ((1, 'L'), (-1, 'R')):
    d = V((s * .7071, 0, -.7071)); S_ = V((s * .92 * WIDE, .02, 4.15)); E_ = S_ + d * 1.0 + Y * .05; W_ = S_ + d * 1.9
    J[k] = dict(S=S_, E=E_, W=W_, d=d, F=-Y, O=V((s * .7071, 0, .7071)), hip=V((s * .3, .02, 2.5)), knee=V((s * .5, -.06, 1.5)), ank=V((s * .62, .04, .46)), ball=V((s * .69, -.44, .14)), toe=V((s * .75, -.78, .12)))
FING = [(.215, .10), (.072, .03), (-.07, -.04), (-.205, -.12)]; FL = (.18, .14, .115)

# ---------------------------------------------------------------- body
BULK = CF('bulk', 1.0); CURVY = CF('curvy', 0); c = Clay()   # curvy: soft plus-size figure, no muscle shapes
c.ell((0, .03, 3.72), (.72, .46, .68)); c.ell((0, 0, 3.05), (.54, .37, .55)); c.ell((0, 0, 2.62), (.52, .38, .35)); c.cap((0, .06, 4.3), (0, 0, 4.8), .29, .25)
for s, k in ((1, 'L'), (-1, 'R')):
    j = J[k]; S_, E_, W_, d, F, O = (j[n] for n in ('S', 'E', 'W', 'd', 'F', 'O')); ax = (F, O, d); P = lambda b, l, f=0, o=0: b + d * l + F * f + O * o
    if not CURVY: c.ell((s * .35, -.27, 3.93), (.42, .27, .31)); c.ell((s * .56, .1, 3.62), (.3, .33, .58)); c.cap((s * .13, .1, 4.62), (s * .78, .05, 4.3), .22, .2); c.cap((s * .1, -.16, 4.3), (s * .8, -.08, 4.36), .07, .09); c.cap((s * .17, -.06, 4.75), (s * .07, -.17, 4.3), .1, .07); c.ell((0, -.05, 4.2), (.45, .24, .22))
    if CURVY: c.cap(S_, E_, .36, .3); c.cap(E_, W_, .3, .17); c.ell(P(E_, .25), (.29, .28, .4), ax)   # soft arms
    else:
        c.cap(S_, E_, .27, .22)
        c.ell(P(S_, .17, .16, .05), (.2, .25, .46), ax); c.ell(P(S_, .2, .0, .13), (.23, .23, .5), ax); c.ell(P(S_, .15, -.17, .05), (.2, .25, .43), ax)   # three heads of the deltoid
        c.ell(P(S_, .6, .17, -.03), (.22, .23, .36), ax); c.ell(P(S_, .5, -.17, -.05), (.2, .22, .43), ax); c.ell(P(S_, .56, -.2, .08), (.15, .16, .34), ax); c.ell(P(S_, .76, .02, .14), (.13, .13, .27), ax)
        c.cap(E_, W_, .21, .17); c.ell(P(E_, .14, .1, .1), (.18, .17, .4), ax); c.ell(P(E_, .28, -.08, .07), (.18, .17, .38), ax); c.ell(P(E_, .27, .03, -.1), (.21, .16, .38), ax)
    c.ell(P(W_, .22), (.27, .15, .27), ax); c.ell(P(W_, .15, .17, -.04), (.14, .12, .19), ax)
    j['f'] = []
    for w, fan in FING:
        p = P(W_, .4, w); u = (d + F * fan * 1.5).normalized(); pts = [p]
        for l in FL: pts.append(pts[-1] + u * l)
        j['f'].append(pts); c.cap(P(W_, .22, w * .8), pts[-1], .102, .085, 9)
    p = P(W_, .12, .21, -.04); u = (d * .72 + F * .62 - O * .12).normalized(); pts = [p, p + u * .2, p + u * .37, p + u * .5]; j['f'].append(pts); c.cap(p, pts[-1], .12, .095, 7)
    c.cap(j['hip'], j['knee'], .3, .24); c.cap(j['knee'], j['ank'], .24, .165); c.ell(j['ank'] + Z * .02 + X * s * .1, (.09, .09, .09)); c.cap(j['ank'], j['ank'] - Z * .2, .165, .15, 3)
body = c.done('Kesariya_Body', 'skin', .026, 7); cavity(body, CF('muscle', 1.0))
if CF('sleeve') is not None:  # arms inside a sleeve: recoloured and slightly puffed skin
    body.data.materials.append(M['sleeve']); lim = lambda p: min((p - J[k]['S']).dot(J[k]['d']) for k in ('L' if p.x > 0 else 'R',)); on = lambda p: abs(p.x) > .5 * WIDE and p.z > 2.3 and lim(p) < CF('sleeve')
    ns_ = [(v, v.normal.copy()) for v in body.data.vertices if on(v.co)]
    for f in body.data.polygons: f.material_index = int(on(f.center))
    vg = body.vertex_groups.new(name='sl'); ids = [v.index for v, _ in ns_]; vg.add(ids, 1, 'REPLACE'); q = body.modifiers.new('sm', 'SMOOTH'); q.vertex_group = 'sl'; q.factor = .5; q.iterations = CF('soft', 25); bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier='sm'); body.vertex_groups.clear()
    for v, n in [(body.data.vertices[i], body.data.vertices[i].normal.copy()) for i in ids]: v.co += n * .05
if CF('glove'):
    body.data.materials.append(M['silver']); gi = len(body.data.materials) - 1; gj = J[CF('glove')]
    for f in body.data.polygons:
        if (f.center - gj['W']).dot(gj['d']) > -.12 and (f.center - gj['S']).length < 3.2 and f.center.x * gj['W'].x > 0 and abs(f.center.x) > 1.2: f.material_index = gi

# ganji (plain, no logo): the torso, inflated and trimmed to a tank-top cut
c = Clay(); g = .05
if CURVY:
    c.ell((0, .05, 3.8), (.8, .56, .62)); c.ell((0, .02, 3.3), (.86, .64, .5)); c.ell((0, -.06, 3.0), (1.02, .76, .44)); c.ell((0, .06, 2.66), (1.22, .84, .44)); c.ell((0, -.34, 3.74), (.84, .46, .4))
    for s in (1, -1): c.ell((s * .4, -.33, 3.76), (.48, .42, .4)); c.cap((s * .13, .1, 4.6), (s * .78, .05, 4.2), .27, .34)
else: c.ell((0, .03, 3.72), (.72 + g, .46 + g, .68 + g)); c.ell((0, 0, 3.05), (.58 + g, .41 + g, .55)); c.ell((0, 0, 2.72), (.68, .52, .42)); c.ell((0, -.2, 3.88), (.74, .37, .36))
for s in (() if CURVY else (1, -1)): c.ell((s * .34, -.26, 3.93), (.42 + g, .27 + g, .31 + g)); c.ell((s * .56, .1, 3.62), (.3 + g, .33 + g, .56 + g)); c.cap((s * .56, .05, 3.68), (s * .3, 0, 2.7), .39, .37); c.cap((s * .13, .1, 4.6), (s * .74, .05, 4.27), .2 + g, .2 + g); c.cap((s * .1, -.2, 4.34), (s * .8, -.08, 4.36), .085 + g, .1 + g)
if CF('belly'): c.ell((0, -.16, 3.05), (CF('belly') / BULK, CF('belly') * .85 / BULK, .62))
ganji = c.done('Kesariya_Ganji', 'ganji', .03, 6)
xa = (lambda z: 1.02 * WIDE + (.8 * ss(3.6, 3.2, z) if CURVY else 0)) if CF('shirt') else lambda z: .6 * WIDE + .5 * max(0, (4.0 - z) / .42) ** 1.6
zn = lambda x, y: (4.06 if y < 0 else 4.32) + .6 * (abs(x) / .43 / WIDE) ** 3 + (.34 if CF('shirt') else 0)
folds(ganji, lambda p: ((.045 * (.35 if CURVY else 1) * ss(3.75, 2.8, p.z) + .008), V((p.x * .8 + p.z * .6, p.y * .8, p.z * 2.9 + p.x * 1.7))))
cut(ganji, lambda p: p.z < 2.58 or p.z > zn(p.x, p.y) or abs(p.x) > xa(p.z)); tidy(ganji); cavity(ganji, .45 if CF('shirt') else .8, 3)
for m_, kw in (('SMOOTH', dict(factor=.5, iterations=CF('soft', 26) if CF('shirt') else 3)), ('SOLIDIFY', dict(thickness=.035, offset=1))):
    bpy.context.view_layer.objects.active = ganji; q = ganji.modifiers.new('m', m_); [setattr(q, a, b) for a, b in kw.items()]; bpy.ops.object.modifier_apply(modifier='m')
ganji.data.shade_smooth()

BULK = CF('legs', 1.0)
# jogger pants with ribbed cuffs
c = Clay(); c.ell((0, .01, 2.6), (.6, .44, .38))
if CURVY: c.ell((0, .06, 2.45), (1.06, .74, .48)); [c.cap((s * .42, .02, 2.3), (s * .52, -.04, 1.55), .64, .48) for s in (1, -1)]
for s, k in ((1, 'L'), (-1, 'R')):
    j = J[k]; kn = j['knee']; c.cap((s * .29, .01, 2.5), (s * .43, -.03, 1.95), .4, .42); c.cap((s * .43, -.03, 1.95), kn, .42, .42); c.cap(kn, (s * .59, .02, 1.25), .42, .43); c.ell((s * .6, .02, 1.17), (.47, .46, .25)); c.cap((s * .6, .03, 1.0), (s * .605, .03, .86), .245, .235, 4)
pants = c.done('Kesariya_Joggers', 'pants', .03, 4)
def cloth(p):
    q = ss(.98, 1.12, p.z); m_ = .35 + .65 * max(ss(1.6, 1.1, p.z), 1 - abs(p.z - 1.6) * 2.2, ss(2.0, 2.4, p.z)); sx = abs(p.x); return .06 * q * m_, V((sx * .9 + p.z * .9, p.y * .9, p.z * 1.7 - sx * 2.0 + (5 if p.x > 0 else 0)))
folds(pants, cloth)
for v in pants.data.vertices:
    if v.co.z < .99: cx = math.copysign(.603, v.co.x); an = math.atan2(v.co.y - .03, v.co.x - cx); v.co += V((math.cos(an), math.sin(an), 0)) * .014 * math.sin(an * 22) * ss(.86, .9, v.co.z)
cavity(pants, .75, 3)
pants.data.materials.append(M['cuff'])
for f in pants.data.polygons: f.material_index = int(f.center.z < .99); f.use_smooth = True

BULK = 1.0
# sneakers
shoes = []
for s, k in ((1, 'L'), (-1, 'R')):
    a, toe = J[k]['ank'], J[k]['toe']; u = V((toe.x - a.x, toe.y - a.y, 0)).normalized(); H = V((a.x, a.y, 0)) - u * .1; w = V((-u.y, u.x, 0)); g_ = 1.13; P = lambda f, z, q=0: H + u * f * g_ + Z * z + w * q
    def clampz(lo, hi):
        def e(me):
            for v in me.vertices: v.co.z = min(hi, max(lo, v.co.z))
        return e
    c = Clay(); c.cap(P(0, .1), P(.35, .1), .3, .3, 6); c.cap(P(.35, .1), P(.68, .1), .3, .345, 6); sole = c.done('Sole.' + k, 'sole', .028, 3, clampz(.0, .19))
    c = Clay(); c.cap(P(.02, .24), P(.6, .2), .262, .295); c.cap(P(0, .4), P(.05, .56), .225, .215, 4); c.cap(P(.1, .44), P(.5, .33), .19, .17); up = c.done('Upper.' + k, 'shoe', .026, 4, clampz(.13, 9))
    c = Clay(); c.cap(P(.16, .72), P(.3, .57), .1, .1, 5)
    for i in range(4): f = .27 + .1 * i; z = .545 - .042 * i; [c.cap(P(f, z, q * .16), P(f + .07 * (-1) ** i, z + .035, -q * .05), .032, .032, 6) for q in (-1, 1)]
    lace = c.done('Laces.' + k, 'sole', .014, 2); shoes += [(o, k) for o in (sole, up, lace)]; [cavity(o) for o in (sole, up, lace)]

# ---------------------------------------------------------------- armature
arm = bpy.data.objects.new('KESARIYA_RIG', bpy.data.armatures.new('KESARIYA_RIG')); scn.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones; ORDER = []
def bone(n, h, t, p=None, deform=True, up=None):
    b = eb.new(n); b.head, b.tail = V(h), V(t); b.use_deform = deform
    if p: b.parent = eb[p]
    if up: b.align_roll(up)
    ORDER.append(n)
bone('root', (0, 0, 0), (0, .8, 0), None, False); bone('pelvis', (0, .02, 2.55), (0, .02, 2.95), 'root'); bone('spine', (0, .02, 2.95), (0, .03, 3.45), 'pelvis'); bone('chest', (0, .03, 3.45), (0, .05, 4.35), 'spine')
bone('neck', (0, .05, 4.35), (0, .0, 4.68), 'chest'); bone('head', (0, 0, 4.68), (0, 0, 6.05), 'neck')
for s, k in ((1, 'L'), (-1, 'R')):
    j = J[k]; bone('clavicle.' + k, (s * .12, 0, 4.3), j['S'], 'chest'); bone('upper_arm.' + k, j['S'], j['E'], 'clavicle.' + k, up=-Y); bone('forearm.' + k, j['E'], j['W'], 'upper_arm.' + k, up=-Y); bone('hand.' + k, j['W'], j['W'] + j['d'] * .38, 'forearm.' + k, up=-Y)
    for i, pts in enumerate(j['f']):
        for q in range(3): bone(f'{("index", "middle", "ring", "pinky", "thumb")[i]}{q + 1}.{k}', pts[q], pts[q + 1], 'hand.' + k if q == 0 else ORDER[-1], up=-Y)
    bone('thigh.' + k, j['hip'], j['knee'], 'pelvis', up=-Y); bone('shin.' + k, j['knee'], j['ank'], 'thigh.' + k, up=-Y); bone('foot.' + k, j['ank'], j['ball'], 'shin.' + k); bone('toe.' + k, j['ball'], j['toe'], 'foot.' + k)
for s, k in ((1, 'L'), (-1, 'R')):  # optional IK controls, see the IK sliders on the rig object
    j = J[k]; bone('IK_hand.' + k, j['W'], j['W'] + Z * .3, 'root', False); bone('IK_elbow.' + k, j['E'] + Y * 1.2, j['E'] + Y * 1.5, 'root', False); bone('IK_foot.' + k, j['ank'], j['ank'] + Y * .3, 'root', False); bone('IK_knee.' + k, j['knee'] - Y * 1.4, j['knee'] - Y * 1.7, 'root', False)
bpy.ops.object.mode_set(mode='OBJECT'); arm.show_in_front = True; RB = arm.data.bones; REST = {n: RB[n].matrix_local.copy() for n in ORDER}; PAR = {n: RB[n].parent.name if RB[n].parent else None for n in ORDER}
for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
for k in 'LR':
    for lo, tgt, pole, prop in (('forearm.', 'IK_hand.', 'IK_elbow.', 'IK_arm_'), ('shin.', 'IK_foot.', 'IK_knee.', 'IK_leg_')):
        arm[prop + k] = 0.0; arm.id_properties_ui(prop + k).update(min=0, max=1); pb = arm.pose.bones[lo + k]; ik = pb.constraints.new('IK'); ik.target = ik.pole_target = arm; ik.subtarget = tgt + k; ik.pole_subtarget = pole + k; ik.chain_count = 2
        up = pb.parent.bone; pv = RB[pole + k].head_local - up.head_local; axis = pb.bone.tail_local - up.head_local; pn = axis.cross(pv); proj = pn.cross(up.tail_local - up.head_local); xx = up.matrix_local.col[0].to_3d(); ang = xx.angle(proj)
        if xx.cross(proj).angle(up.tail_local - up.head_local) < 1: ang = -ang
        ik.pole_angle = -ang if False else ang; dr = ik.driver_add('influence').driver; dr.type = 'SUM'; va = dr.variables.new(); va.targets[0].id = arm; va.targets[0].data_path = f'["{prop + k}"]'

# ---------------------------------------------------------------- skinning
def auto(o, allow=None):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    off = [b for b in RB if allow and b.use_deform and not b.name.startswith(allow)]
    for b in off: b.use_deform = False
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in off: b.use_deform = True
    empty = sum(1 for v in o.data.vertices if not v.groups)
    if empty == len(o.data.vertices):   # bone heat gave up: weigh a coarser copy and take over its weights
        for vox in (.036, .045, .055):
            cp = o.copy(); cp.data = o.data.copy(); scn.collection.objects.link(cp); [cp.modifiers.remove(m) for m in list(cp.modifiers)]; cp.vertex_groups.clear(); cp.parent = None; bpy.ops.object.select_all(action='DESELECT'); cp.select_set(True); bpy.context.view_layer.objects.active = cp; r = cp.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; bpy.ops.object.modifier_apply(modifier='r'); arm.select_set(True); bpy.context.view_layer.objects.active = arm
            for b in off: b.use_deform = False
            bpy.ops.object.parent_set(type='ARMATURE_AUTO')
            for b in off: b.use_deform = True
            if any(v.groups for v in cp.data.vertices):
                src = [v for v in cp.data.vertices if v.groups]; k_ = kdtree.KDTree(len(src)); [k_.insert(v.co, i) for i, v in enumerate(src)]; k_.balance(); names = [g.name for g in cp.vertex_groups]; o.vertex_groups.clear(); vg = [o.vertex_groups.new(name=n) for n in names]
                for v in o.data.vertices:
                    near_ = k_.find_n(v.co, 4); W_ = {}; tot = sum(1 / (d + 1e-4) for _, _, d in near_)
                    for _, i, d in near_:
                        for g in src[i].groups: W_[g.group] = W_.get(g.group, 0) + g.weight / (d + 1e-4) / tot
                    for g, w in W_.items():
                        if w > 1e-3: vg[g].add([v.index], w, 'REPLACE')
                bpy.data.objects.remove(cp); break
            bpy.data.objects.remove(cp)
        empty = sum(1 for v in o.data.vertices if not v.groups)
    print('skin', o.name, len(o.data.vertices), 'verts, unweighted:', empty); return o
def bind(o): o.parent = arm; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = arm; return o
def setw(o, fn):
    for v in o.data.vertices:
        for n, w in fn(v.co).items():
            if w > 1e-4: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
auto(body); auto(pants, ('pelvis', 'thigh', 'shin'))
kd = kdtree.KDTree(len(body.data.vertices)); [kd.insert(v.co, v.index) for v in body.data.vertices]; kd.balance(); gn = [q.name for q in body.vertex_groups]
def near(p):  # the ganji copies the skin under it, so it cannot slide through it
    r, tot = {}, 0
    for _, i, d in kd.find_n(p, 6):
        w = 1 / (d + .01); tot += w
        for q in body.data.vertices[i].groups: r[gn[q.group]] = r.get(gn[q.group], 0) + q.weight * w
    out = {}
    for n, w in r.items(): n = 'pelvis' if n.startswith(('thigh', 'shin')) else 'chest' if n.startswith(('upper_arm', 'forearm')) else n; out[n] = out.get(n, 0) + w / tot
    return out
setw(ganji, near); bind(ganji)
for o, k in shoes: setw(o, lambda p, k=k: (lambda q: {'toe.' + k: q, 'foot.' + k: 1 - q})(ss(-.3, -.55, p.y))); bind(o)
cut(body, lambda p: (abs(p.x) < .9 and 2.4 < p.z < 3.45) or (abs(p.x) < 1.15 and (.88) < p.z <= 2.4) or (CF('shirt') and abs(p.x) < .5 * WIDE and 2.4 < p.z < 4.35))  # skin hidden under the clothes
for o in (body, ganji, pants): o.modifiers[-1].use_deform_preserve_volume = True
for o, n, f in ((body, 6, .4), (pants, 8, .5)): q = o.modifiers.new('Soften', 'CORRECTIVE_SMOOTH'); q.iterations = n; q.factor = f; q.use_only_smooth = False; q.rest_source = 'ORCO'
for o in (body, ganji, pants): outline(o)
for o, _ in shoes: outline(o, .013)

# ---------------------------------------------------------------- head and face (every expression is a shape key)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=HEAD_R, location=(0, 0, 0)); head = bpy.context.object; head.name = 'Kesariya_Head'; head.data.transform(Matrix.Translation(HEAD_C)); head.data.materials.append(M['head']); head.data.shade_smooth(); outline(head, .02)
def onhead(a, e, lift): return HEAD_C + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * (HEAD_R + lift)
BASE = dict(hiH=.17, loH=.15, tilt=.14, arc=0, lx=0, ly=.0, ir=.165, brow=0, bang=.36, barc=.05, w=.27, op=0, cv=.08, side=.045, teeth=0, tear=0); BASE.update(CF('face', {}))
KEYS = {'Blink': dict(hiH=-.14), 'EyesHappy': dict(hiH=.004, loH=.0, arc=.13, tilt=0), 'EyesWide': dict(hiH=.27, loH=.21, tilt=.03, ir=.135), 'EyesAngry': dict(hiH=.125, loH=.12, tilt=.13), 'EyesSad': dict(hiH=.05, loH=.05, arc=-.03, tilt=-.1), 'EyesSqueeze': dict(hiH=.004, loH=0, arc=.03, tilt=.13), 'LookL': dict(lx=.08), 'LookR': dict(lx=-.08), 'LookDown': dict(ly=-.05),
        'BrowUp': dict(brow=.11, bang=.04, barc=.09), 'BrowAngry': dict(brow=-.05, bang=.52, barc=.02), 'BrowSad': dict(brow=.04, bang=-.42, barc=.03),
        'MouthNeutral': dict(cv=.0, side=0, w=.17), 'MouthFrown': dict(cv=-.17, side=0, w=.17), 'MouthLaugh': dict(w=.34, op=.36, cv=.15, side=0, teeth=1), 'MouthTalk': dict(w=.2, op=.18, cv=.09, side=0, teeth=1), 'MouthShout': dict(w=.33, op=.46, cv=-.06, side=0, teeth=1), 'Tear': dict(tear=1),
        'Vis_A': dict(w=.22, op=.36, cv=.03, side=0, teeth=1), 'Vis_E': dict(w=.27, op=.15, cv=.07, side=0, teeth=1), 'Vis_I': dict(w=.3, op=.08, cv=.08, side=0, teeth=1), 'Vis_O': dict(w=.12, op=.3, cv=0, side=0), 'Vis_U': dict(w=.075, op=.15, cv=0, side=0), 'Vis_MBP': dict(w=.17, op=0, cv=.01, side=0), 'Vis_FV': dict(w=.2, op=.07, cv=.03, side=0, teeth=1)}
def face(p):  # returns {part: [points]}, same topology for every p
    R = {}
    for s, k in ((1, 'L'), (-1, 'R')):
        cx, cy, hw = .47, .08, .37
        mid = lambda x: cy + p['tilt'] * x + p['arc'] * (1 - x * x); hi = lambda x: mid(x) + p['hiH'] * max(0, 1 - abs(x) ** 2.4) ** .75; lo = lambda x: mid(x) - p['loH'] * max(0, 1 - x * x) ** .75
        hic = lambda x: max(hi(x), lo(x) + .004); at = lambda x, y, l: onhead(s * (cx + x * hw), y, l)
        R['white' + k] = [at(i / 14 - 1, lo(i / 14 - 1) + (hic(i / 14 - 1) - lo(i / 14 - 1)) * q / 8, .006) for i in range(29) for q in range(9)]
        R['lid' + k] = [at(i / 14 - 1, hic(i / 14 - 1) + (.014 + .085 * max(0, 1 - (i / 14 - 1) ** 2) ** .5) * q / 8, .007) for i in range(29) for q in range(9)]
        gx = s * p['lx'] - .03
        def disc(r, ox, oy, l):
            pts = []
            for q in range(6):
                for i in range(32):
                    t = i / 32 * 6.2832; x = min(.96, max(-.96, (gx + ox * s + r * q / 5 * math.cos(t)) / hw)); y = cy + .02 + p['ly'] + oy + r * 1.08 * q / 5 * math.sin(t); m = .004 * min(1, (hic(x) - lo(x)) / .03)
                    pts.append(at(x, max(lo(x) + m, min(hic(x) - m, y)), l))
            return pts
        ir = p['ir']; R['ring' + k] = disc(ir, 0, 0, .011); R['iris' + k] = disc(ir * .87, 0, 0, .015); R['pupil' + k] = disc(ir * .45, 0, 0, .019); R['glint' + k] = disc(ir * .26, -.045, .055, .023)
        def strip(fn, n, th, l):  # ribbon with a raised middle, tapered ends
            pts = []
            for i in range(n):
                t = i / (n - 1); x, y = fn(t); x2, y2 = fn(min(1, t + .02)); x1, y1 = fn(max(0, t - .02)); dx, dy = x2 - x1, y2 - y1; q = math.hypot(dx, dy) or 1; h = th(t)
                for o, li in ((-1, l * .3), (0, l), (1, l * .3)): pts.append(onhead(s * (x - dy / q * h * o), y + dx / q * h * o, li))
            return pts
        R['lash' + k] = strip(lambda t: (cx + (t * 2 - 1) * hw * 1.03, hic(t * 2 - 1) + .004), 33, lambda t: (.008 + .013 * t) * CF('lash', 1), .024); R['under' + k] = strip(lambda t: (cx + (t * 2 - 1) * hw, lo(t * 2 - 1)), 33, lambda t: .005, .013)
        R['brow' + k] = strip(lambda t: (cx - .3 + t * .62, cy + .33 + p['brow'] + p['bang'] * (t - .5) * .5 + p['barc'] * math.sin(t * 3.14)), 25, lambda t: (.008 + .046 * math.sin(3.14 * (1 - t) ** .75) ** .8) * CF('browk', 1), .03)
        for i in range(3): R[f'mark{i}{k}'] = strip(lambda t, i=i: (.66 + i * .075 + t * .045, -.32 + t * .11), 5, lambda t: .011, .008)
        if k == 'R': R['tearR'] = [onhead(-.5 + .045 * p['tear'] * math.cos(i / 24 * 6.2832) * (q / 4), -.2 * p['tear'] + .02 + p['tear'] * q / 4 * (.075 * math.sin(i / 24 * 6.2832) + (.06 if i == 6 else 0)), (.008 + .045 * math.sqrt(1 - (q / 4) ** 2)) if p['tear'] else -.05) for q in range(5) for i in range(24)]
    wm, op, cv = p['w'], p['op'], p['cv']; my = -.33 + .1 * op; mid = lambda x: my + cv * (x * x - .4) + p['side'] * x; up_ = lambda x: mid(x) + op * .3 * (1 - x * x) ** .5; dn = lambda x: mid(x) - op * .8 * (1 - x * x) ** .5
    G = [i / 16 - 1 for i in range(33)]; grid = lambda f0, f1, l, sx=1: [onhead(x * wm * sx, f0(x * sx) + (f1(x * sx) - f0(x * sx)) * q / 6, l) for x in G for q in range(7)]
    R['mouth'] = grid(dn, up_, .008); R['teeth'] = grid(lambda x: up_(x) - .24 * op * p['teeth'] * (1 - x * x) ** .5, up_, .013 if op else .004, .93); R['tongue'] = grid(dn, lambda x: dn(x) + op * .42 * max(0, 1 - (x / .7) ** 2) ** .5, .012 if op else .004, .7)
    ln = lambda f, l: [onhead(x * wm * 1.02 - 0, f(max(-1, min(1, x))) + o * (.013 - .006 * abs(x)), li) for x in G for o, li in ((-1, .008), (0, l), (1, .008))]
    R['lipU'] = ln(up_, .022); R['lipD'] = ln(dn, .02); return R
def quads(nu, nv, wrap=False): return [(i * nv + q, ((i + 1) % nu) * nv + q, ((i + 1) % nu) * nv + q + 1, i * nv + q + 1) for i in range(nu if wrap else nu - 1) for q in range(nv - 1)]
def discf(rings, n): return [(q * n + i, (q + 1) * n + i, (q + 1) * n + (i + 1) % n, q * n + (i + 1) % n) for q in range(rings - 1) for i in range(n)]
MATS = dict(white='white', lid='lid', ring='ring', iris='iris', pupil='dark', glint='glint', lash='dark', under='dark', brow='dark', mark='blush', tear='tear', mouth='mouth', teeth='white', tongue='tongue', lipU='dark', lipD='dark'); base = face(BASE); variants = {n: face({**BASE, **d}) for n, d in KEYS.items()}; FACE = [head]
for part, pts in base.items():
    t = next(q for q in sorted(MATS, key=len, reverse=True) if part.startswith(q)); n = len(pts)
    f = quads(29, 9) if t in ('white', 'lid') else discf(6, 32) if t in ('ring', 'iris', 'pupil', 'glint') else discf(5, 24) if t == 'tear' else quads(33, 7) if t in ('mouth', 'teeth', 'tongue') else quads(n // 3, 3)
    me = bpy.data.meshes.new('Face_' + part); me.from_pydata(pts, [], f); me.shade_smooth(); o = link(me, 'Face_' + part, MATS[t]); FACE.append(o)
    for key, var in variants.items():
        if max((a - b).length for a, b in zip(var[part], pts)) > 1e-5:
            if not me.shape_keys: o.shape_key_add(name='Basis')
            sk = o.shape_key_add(name=key); sk.value = 0
            for i, q in enumerate(var[part]): sk.data[i].co = q
for o in FACE: o.vertex_groups.new(name='head').add(range(len(o.data.vertices)), 1, 'REPLACE'); bind(o)
def setface(keys, frame=None):
    for o in FACE[1:]:
        if o.data.shape_keys:
            for b in o.data.shape_keys.key_blocks[1:]:
                b.value = keys.get(b.name, 0)
                if frame is not None: b.keyframe_insert('value', frame=frame)

def rigid(o, bone, ink=.015):  # hair, props and trims that follow one bone
    o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1, 'REPLACE'); bind(o); PARTS.append(o)
    if ink: outline(o, ink)
    return o
PARTS = [body, ganji, pants, *FACE, *(o for o, _ in shoes)]
if CF('extra'): CF('extra')(globals())
# ---------------------------------------------------------------- posing: targets for hands and feet are solved to plain FK rotations
def rotdeg(r): return Matrix.Rotation(rad(r[2]), 3, 'Z') @ Matrix.Rotation(rad(r[1]), 3, 'Y') @ Matrix.Rotation(rad(r[0]), 3, 'X')
def swing(a, b): return V(a).rotation_difference(V(b)).to_matrix()
def frame3(f, p): f = V(f).normalized(); p = V(p); p = (p - f * p.dot(f)).normalized(); return Matrix((f, p, f.cross(p))).transposed()
def two_bone(a, t, l1, l2, bend):
    d = t - a; L = min(d.length, (l1 + l2) * .998); d.normalize(); b = V(bend) - d * V(bend).dot(d); b.normalize(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); return a + d * x + b * h, a + d * L
hp = lambda n: REST[n].to_translation()
def solve(p):
    R, H = {}, {}
    def put(n, r, h=None): par = PAR[n]; H[n] = h if h is not None else H[par] + R[par] @ (hp(n) - hp(par)); R[n] = r
    put('root', rotdeg((0, 0, p.get('yaw', 0))), V(p.get('at', (0, 0, 0)))); rr, at = R['root'], H['root']; put('pelvis', rr @ rotdeg(p.get('pelvis', (0, 0, 0))), at + rr @ (hp('pelvis') + V(p.get('hips', (0, 0, 0)))))
    for n in ('spine', 'chest', 'neck', 'head'): put(n, R[PAR[n]] @ rotdeg(p.get(n, (0, 0, 0))))
    for s, k in ((1, 'L'), (-1, 'R')):
        j = J[k]; a = p.get('arm' + k); sp = p.get('space' + k, 'chest'); cl = p.get('shrug', 0); W = H[sp] + R[sp] @ (V(a[0]) - hp(sp)) if a else None
        if a: cl += 26 * ss(0, 1.3, (R['chest'].transposed() @ (W - H['chest'])).z - .55)
        put('clavicle.' + k, R['chest'] @ rotdeg((0, -s * cl, 0))); n1, n2, n3 = 'upper_arm.' + k, 'forearm.' + k, 'hand.' + k; pr = R['clavicle.' + k]; put(n1, pr)
        if a:
            E, W = two_bone(H[n1], W, (j['E'] - j['S']).length, (j['W'] - j['E']).length, R['chest'] @ V(a[1])); r1 = swing(pr @ (j['E'] - j['S']), E - H[n1]) @ pr; r2 = swing(r1 @ (j['W'] - j['E']), W - E) @ r1; r3 = r2
            if len(a) > 2 and a[2]:
                r3 = R[sp] @ frame3(*a[2]) @ frame3(j['d'], -j['O']).transposed(); ax = (W - E).normalized(); q = (r3 @ r2.transposed()).to_quaternion(); tw = 2 * math.atan2(V((q.x, q.y, q.z)).dot(ax), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi; r2 = Matrix.Rotation(tw * .55, 3, ax) @ r2
            R[n1] = r1; put(n2, r2); put(n3, r3)
        else: put(n2, pr); put(n3, pr)
        curl = p.get('curl' + k, p.get('curl', .12)); ax = j['d'].cross(-j['O'])
        for f in ('index', 'middle', 'ring', 'pinky'):
            for q, deg in ((1, 82), (2, 98), (3, 62)): nm = f'{f}{q}.{k}'; put(nm, R[PAR[nm]] @ Matrix.Rotation(rad(deg * curl), 3, ax))
        u = (j['d'] * .72 + j['F'] * .62 - j['O'] * .12).normalized()
        for q, w_ in ((1, (.7, .3, -.85)), (2, (.5, -.45, -.5)), (3, (.3, -.95, -.15))): nm = f'thumb{q}.{k}'; v_ = (j['d'] * w_[0] + j['F'] * w_[1] + j['O'] * w_[2]).normalized(); put(nm, R[n3] @ swing(u, u.lerp(v_, min(1, curl))))
        L = p.get('leg' + k); put('thigh.' + k, R['pelvis'])
        if L is None: L = (j['ank'], (s * .1, -1, 0), (0, 0, 0))
        Kn, An = two_bone(H['thigh.' + k], at + rr @ V(L[0]), (j['knee'] - j['hip']).length, (j['ank'] - j['knee']).length, rr @ V(L[1])); r1 = swing(R['pelvis'] @ (j['knee'] - j['hip']), Kn - H['thigh.' + k]) @ R['pelvis']; R['thigh.' + k] = r1; put('shin.' + k, swing(r1 @ (j['ank'] - j['knee']), An - Kn) @ r1); fr = rr @ rotdeg(L[2]); put('foot.' + k, fr); put('toe.' + k, fr @ rotdeg((-(L[3] if len(L) > 3 else 0), 0, 0)))
    return R, H
LASTQ = {}
def apply(p, frame=None):
    R, H = solve(p); PM = {n: Matrix.Translation(H[n]) @ (R[n] @ REST[n].to_3x3()).to_4x4() for n in R}
    for n in ORDER:
        if n not in PM: continue
        par = PAR[n]; rest = (PM[par] @ REST[par].inverted() @ REST[n]) if par else REST[n]; loc, q, _ = (rest.inverted() @ PM[n]).decompose()
        if n in LASTQ and q.dot(LASTQ[n]) < 0: q.negate()
        LASTQ[n] = q; b = arm.pose.bones[n]; b.rotation_quaternion = q; b.location = loc if n in ('root', 'pelvis') else (0, 0, 0)
        if frame is not None:
            b.keyframe_insert('rotation_quaternion', frame=frame)
            if n in ('root', 'pelvis'): b.keyframe_insert('location', frame=frame)
    setface(p.get('face', {}), frame)

# ---------------------------------------------------------------- the 9 actions; t runs 0..1 over each clip
sin, cos, pi = math.sin, math.cos, math.pi
def gait(t, A_, lift, duty, drop, lean, run):
    p = dict(hips=(0, 0, -drop + (.05 if run else .035) * cos(4 * pi * t + (0 if not run else pi))), spine=(lean, 0, 0), chest=(lean * .4, 0, 0), head=(-lean * 1.0, 0, 0), curl=.95 if run else .7); w = sin(2 * pi * (t + .25))
    p['pelvis'] = (lean * .3, 0, -8 * w); p['chest'] = (lean * .4, 0, 16 * w)
    for s, k, o in ((1, 'L', 0), (-1, 'R', .5)):
        q = (t + o) % 1
        if q < duty: u = q / duty; y = -A_ + 2 * A_ * u; z = 0; pitch = -18 * (1 - ss(0, .18, u)) + 38 * ss(.68, 1, u); z = .26 * ss(.68, 1, u) + .05 * (1 - ss(0, .18, u))
        else: u = (q - duty) / (1 - duty); y = A_ - 2 * A_ * ss(0, 1, u); z = .26 * (1 - u) + .05 * u + lift * sin(pi * u) ** (1 if not run else .8) * (1 if not run else (1.25 - u * .7)); pitch = 38 * (1 - u) * (1.7 if run else 1) - 18 * u
        p['leg' + k] = ((s * .36, y, .46 + z), (s * .12, -1, 0), (pitch, 0, s * 5), 30 * ss(.6, .95, q / duty) if q < duty else 0)
        a = -cos(2 * pi * (t + o)) * (.95 if run else .72)  # opposite arm swings forward
        if run: p['arm' + k] = ((s * (1.0 - .2 * max(0, a)), -.15 - .95 * a, 3.42 + .75 * max(0, a) + .1 * max(0, -a)), (s * .35, 1, -.5))
        else: p['arm' + k] = ((s * 1.42, -.1 - .85 * a, 2.62 + .32 * abs(a)), (s * .5, 1, -.1))
    return p
def a_pose(t): return dict(yaw=360 * t, face={})
def walk(t): return {**gait(t * 2 % 1, .74, .22, .6, .25, 5, False), 'yaw': 50, 'face': {}}
def run(t): return {**gait(t * 3 % 1, 1.15, .62, .42, .42, 20, True), 'yaw': 58, 'face': {'BrowAngry': .5}}
def jump(t):
    u = t * 1.0; c0 = ss(0, .16, u) * (1 - ss(.16, .28, u)) + ss(.8, .87, u) * (1 - ss(.87, 1, u)); air = min(1, max(0, (u - .22) / .6)); h = .6 * 4 * air * (1 - air); k_ = ss(.22, .4, u) * (1 - ss(.66, .82, u)); p = dict(yaw=12, hips=(0, .1 * c0, -.12 - .55 * c0 + h), spine=(18 * c0 - 8 * k_, 0, 0), head=(-10 * k_, 0, 0), curl=.95, face={'MouthLaugh': max(k_, .25), 'EyesWide': k_ * .8, 'BrowUp': k_})
    for s, k in ((1, 'L'), (-1, 'R')):
        up = ss(.16, .32, u) * (1 - ss(.7, .95, u)); lo, hi = V((s * 1.45, .35 * c0 - .15, 2.75)), V((s * 1.6, -.25, 5.2)); m = lo.lerp(hi, up) + V((s * .75 * sin(pi * up), 0, 0)); p['arm' + k] = (m, (s * .8, .7, -.35)); fold = (.85, .45) if s > 0 else (.35, .8)
        p['leg' + k] = ((s * (.55 + .12 * k_), .04 + fold[1] * k_, .46 + h * .95 + fold[0] * k_ * .75), (s * .55, -1, 0), (38 * k_ + 20 * (1 if 0 < air < 1 else 0) * (1 - k_), 0, s * 14))
    return p
def fight(t):
    j_ = lambda c_: ss(c_ - .09, c_, t) * (1 - ss(c_ + .13, c_ + .27, t)); L_, R_ = j_(.2) + j_(.86) * 0, j_(.55); L_ = max(L_, ss(.78, .87, t)); b = .03 * sin(t * 6 * pi); p = dict(yaw=0, hips=(.12 * L_ - .1 * R_, -.05, -.62 + b), pelvis=(4, 0, -14 * L_ + 16 * R_ * .8), spine=(8, 3 * L_, -8 * L_ + 12 * R_), chest=(3, 0, -12 * L_ + 26 * R_), head=(-6, 0, 38 * L_ - 22 * R_ + 6), curl=1, face={'BrowAngry': 1, 'EyesAngry': .8, 'MouthFrown': .6})
    g_ = V((.62, -.95, 4.2)); p['armL'] = (g_.lerp(V((2.75, -.55, 4.15)), L_), (.7, .25, -1)); p['armR'] = (V((-.6, -.92, 4.2)).lerp(V((-.35, -1.95, 4.15)), R_), (-.7, .25, -1))
    p['legL'] = ((1.08, -.12, .46), (.75, -1, 0), (0, 0, 28)); p['legR'] = ((-1.08, .12, .46), (-.75, -1, 0), (0, 0, -28)); return p
def sad(t):
    b = sin(t * 4 * pi); w = .045 * sin(t * 6 * pi); return dict(yaw=14, hips=(0, .06, -.05), pelvis=(3, 0, 0), spine=(11 + b, 0, 0), chest=(11 + b * 1.5, 0, 0), neck=(6, 0, 0), head=(7 + b, 3, 4), shrug=-7, spaceL='head', armL=((.62 + w, -1.0, 4.72), (.8, -.1, -1), ((-.2, .02, 1), (-.25, 1, 0))), curlL=.45, armR=((-1.2, -.25, 2.42), (-.4, 1, 0)), curlR=.45, face={'EyesSad': 1, 'BrowSad': 1, 'MouthFrown': 1, 'Tear': .6 + .4 * abs(b)})
def laugh(t):
    b = sin(t * 14 * pi); p = dict(yaw=0, hips=(0, -.1, -.1 + .02 * b), pelvis=(-3, 0, 0), spine=(-8 + 1.6 * b, 0, 0), chest=(-7 + 2 * b, 0, 0), head=(-9 + 2.5 * b, 5 * sin(t * 4 * pi), 0), shrug=3 + 2.5 * b, curl=.16, face={'EyesHappy': 1, 'BrowUp': .8, 'MouthLaugh': .85 + .15 * b})
    for s, k in ((1, 'L'), (-1, 'R')): p['arm' + k] = ((s * .82, -.74, 3.1 + .1 * s), (s, .3, -.25), ((-s, -.12, -.08), (0, 1, 0))); p['leg' + k] = ((s * .66, .04, .46), (s * .3, -1, 0), (0, 0, s * 8))
    return p
def talk(t):
    b = sin(t * 4 * pi); m = abs(sin(t * 9 * pi)); return dict(yaw=10, hips=(-.05, 0, -.05), pelvis=(0, 0, -3), spine=(0, 2, 0), chest=(1, 0, 6 + 3 * b), head=(-2 + 2 * b, -5, 6), curlL=.1, curlR=.3, armL=((1.62, -.95, 3.95 + .12 * b), (.5, .5, -1), ((.62, -.45, .62), (-.55, .1, .8))), armR=((-.95, -.42, 2.78), (-1, .5, .1), ((.75, -.6, -.3), (.5, .8, .1))), legL=((.68, -.02, .46), (.3, -1, 0), (0, 0, 10)), legR=((-.6, .04, .46), (-.2, -1, 0), (0, 0, -8)), face={'MouthTalk': .35 + .65 * m, 'EyesWide': .45, 'BrowUp': .75 + .25 * b})
def shout(t):
    k_ = ss(.0, .25, t) * (1 - .25 * ss(.88, 1, t)); q = .018 * sin(t * 60 * pi) * k_; p = dict(yaw=0, hips=(q, 0, -.12 - .4 * k_), pelvis=(5 * k_, 0, 0), spine=(6 * k_, 0, 0), chest=(-4 * k_, 0, 0), head=(-7 * k_, q * 90, 0), shrug=5 * k_, curl=1, face={'EyesSqueeze': k_, 'BrowAngry': k_, 'MouthShout': k_})
    for s, k in ((1, 'L'), (-1, 'R')): p['arm' + k] = (V((s * 1.45, -.2, 2.7)).lerp(V((s * 1.62, -.4 + q, 4.72 + q)), k_), (s * 1, .1, -.7)); p['leg' + k] = ((s * (.55 + .4 * k_), .04, .46), (s * .7, -1, 0), (0, 0, s * (8 + 16 * k_)))
    return p
CLIPS = [('A-Pose', a_pose, 48, 0), ('Walk', walk, 48, .0), ('Run', run, 42, .0), ('Jump', jump, 40, .5), ('Fight', fight, 48, .95), ('Sad', sad, 48, .15), ('Laugh', laugh, 44, .1), ('Talk', talk, 48, .16), ('Shout', shout, 40, .6)]
LABEL = dict(Fight='FIGHT / COMBAT', Sad='EMOTIONAL / SAD', Talk='TALK / GESTURING', Shout='SHOUT / ROAR')

# ---------------------------------------------------------------- stage
bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; fl.name = 'Stage_Floor'; fl.data.materials.append(mat('Stage', (.93, .93, .94), .9))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 14, 0), rotation=(pi / 2, 0, 0)); bpy.context.object.name = 'Stage_Wall'; bpy.context.object.data.materials.append(fl.data.materials[0])
def light(n, loc, e, size, col, aim=(0, 0, 3)): l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new(n, l); o.location = loc; o.rotation_euler = (V(aim) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); scn.collection.objects.link(o)
light('Key', (-5, -8, 9.5), 780, 4, (1, .95, .88)); light('Fill', (8, -7, 4), 260, 6, (.82, .9, 1)); light('Rim', (4, 7, 9), 620, 5, (1, .97, .95)); light('Wall', (0, 5, 11), 700, 9, (1, 1, 1), (0, 14, 4))
wd = bpy.data.worlds.new('World'); scn.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.82, .88, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .55
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); scn.collection.objects.link(cam); scn.camera = cam; cam.data.lens = 70; cam.location = (0, -16.8, 4.5); cam.rotation_euler = (V((0, 0, 3.12)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
tx = bpy.data.curves.new('Label', 'FONT'); tx.align_x = 'CENTER'; tx.size = .1; tx.materials.append(M['dark']); lab = bpy.data.objects.new('Label', tx); lab.parent = cam; lab.location = (0, -1.19, -5); scn.collection.objects.link(lab)
r = scn.render; r.engine = 'CYCLES' if A.engine.upper() == 'CYCLES' else 'BLENDER_EEVEE'; r.resolution_x = r.resolution_y = A.size; r.fps = 24; r.image_settings.file_format = 'PNG'; scn.view_settings.view_transform = 'Khronos PBR Neutral'
if r.engine == 'CYCLES': scn.cycles.samples = A.samples; scn.cycles.use_denoising = True; scn.cycles.max_bounces = 4; scn.cycles.transparent_max_bounces = 12; r.use_persistent_data = True
else:
    try: scn.eevee.taa_render_samples = max(32, A.samples); scn.eevee.use_raytracing = False
    except AttributeError: pass
only = A.only.split(',') if A.only else None
if A.sheet:
    for i, (n, fn, _, t) in enumerate(CLIPS):
        if only and n not in only: continue
        apply(fn(t)); tx.body = LABEL.get(n, n.upper()); r.filepath = os.path.join(OUT, f'pose_{i + 1:02d}_{n}.png'); bpy.ops.render.render(write_still=True)
if A.reel or A.blend:
    f = 1; lab_at = []
    for n, fn, L, _ in CLIPS:
        scn.timeline_markers.new(n, frame=f); lab_at.append((f, LABEL.get(n, n.upper())))
        for q in range(L): apply(fn(q / (L - 1) if n in ('A-Pose', 'Jump', 'Fight', 'Shout') else q / L), f + q)
        f += L
    scn.frame_start, scn.frame_end = 1, f - 1
    if A.blend: scn.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'kesariya_rig.blend'), compress=True)
    if A.reel:
        a, b = (int(q) for q in A.frames.split('-')) if A.frames else (1, f - 1)
        for q in range(a, b + 1):
            scn.frame_set(q); tx.body = [l for s, l in lab_at if s <= q][-1]; r.filepath = os.path.join(OUT, f'reel_{q:04d}.png'); bpy.ops.render.render(write_still=True)
    print('REEL_FRAMES', f - 1)
