"""FILM 01: four light, procedural sets. Each function builds geometry, a 3-point light rig and the world, around the origin.
Units match the hero (about 6 high, facing -Y)."""
import bpy, math, random
from mathutils import Vector as V
def mat(name, c, rough=.7, metal=0, glow=0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if glow: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = glow
    m.diffuse_color = (*c, 1); return m
def noise_rough(m, scale, lo, hi, dark=None):  # puddles, worn concrete
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .42; r.inputs[2].default_value = .58; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    if dark:
        c = nt.nodes.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value = (*dark, 1); c.inputs[7].default_value = b.inputs['Base Color'].default_value; r2 = nt.nodes.new('ShaderNodeMapRange'); r2.inputs[1].default_value = .4; r2.inputs[2].default_value = .6; nt.links.new(n.outputs[0], r2.inputs[0]); nt.links.new(r2.outputs[0], c.inputs[0]); nt.links.new(c.outputs[2], b.inputs['Base Color'])
CUBE = None
def box(c, s, m, rot=0, bevel=.04, name='Set'):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))) for v in bm.verts]
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(s) * .3), segments=2, affect='EDGES')
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); o.location = c; o.rotation_euler = (0, 0, math.radians(rot)); me.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def cyl(a, b, r, m, n=20, name='Set'):
    import bmesh
    a, b = V(a), V(b); me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=(b - a).length); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.8)
    o = bpy.data.objects.new(name, me); o.location = (a + b) / 2; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); me.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def light(name, loc, e, col, size=3, kind='AREA', aim=(0, 0, 3)):
    l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = size
    elif kind == 'SPOT': l.spot_size = math.radians(size); l.spot_blend = .35; l.shadow_soft_size = .4
    elif kind == 'SUN': l.angle = .05
    else: l.shadow_soft_size = .3
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (V(aim) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def three_point(key, fill, rim):  # each is (energy, colour)
    light('Key', (-6, -9, 9), key[0], key[1], 3); light('Fill', (9, -8, 4), fill[0], fill[1], 6); light('Rim', (4, 8, 9), rim[0], rim[1], 3)
def world(top, bottom, strength):
    w = bpy.data.worlds.new('Sky'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*bottom, 1); rp.color_ramp.elements[1].color = (*top, 1); rp.color_ramp.elements[1].position = .45
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
def rooftop_city(seed=4):
    R = random.Random(seed); con = mat('Concrete', (.2, .21, .25)); noise_rough(con, .5, .25, .9, (.11, .12, .15)); wall = mat('Parapet', (.3, .28, .32)); metal = mat('AC_Metal', (.5, .53, .58), .4, .6); dark = mat('Dark', (.02, .02, .03)); tank = mat('Tank', (.03, .1, .18), .5)
    box((0, 2, -.25), (36, 28, .5), con)
    for x, y, sx, sy in ((0, 16, 36, .7), (-18, 2, .7, 28), (18, 2, .7, 28)): box((x, y, .8), (sx, sy, 1.6), wall); box((x, y, 1.68), (sx + .25, sy + .25, .18), mat('Coping', (.45, .43, .46)))
    for x, y in ((-11.5, 11), (-8, 11.6), (11, 10)):
        box((x, y, 1.1), (2.8, 2, 2.2), metal); cyl((x, y - 1.02, 1.15), (x, y - 1.1, 1.15), .82, dark, 28)
        for i in range(5): box((x, y - 1.13, .55 + i * .3), (1.7, .04, .05), metal, 0, 0)
    for q in (-1, 1): cyl((13.5 + q, 13.5, 0), (13.5 + q, 13.5, 2.4), .13, dark)
    cyl((13.5, 13.5, 2.4), (13.5, 13.5, 5.6), 1.7, tank, 32); box((-14, 6, 2), (3.6, 4, 4), wall); box((-12.15, 6, 1.6), (.12, 1.6, 3.2), mat('Door', (.35, .06, .05)))
    win = [mat('Win_Warm', (1, .62, .22), .5, 0, 2.2), mat('Win_Cool', (.35, .7, 1), .5, 0, 1.6)]; bl = [mat('Tower%d' % i, c, .9) for i, c in enumerate(((.035, .04, .09), (.05, .045, .11), (.03, .055, .1)))]
    for side in range(4):  # skyline on every side, so orbit shots never see an empty horizon
        q = math.radians(90 * side); at = lambda x, y: (x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q))
        for i in range(34 if side == 0 else 20):
            x = (-52 + i * 3.2 if side == 0 else -48 + i * 5) + R.uniform(-1, 1); y = R.uniform(30, 52); w = R.uniform(4, 7); h = R.uniform(9, 26); box((*at(x, y), h / 2 - 9), (w, 4, h), R.choice(bl), 90 * side, 0); m_ = R.choice(win)
            for a in range(int(w / 1.1)):
                for b in range(int(h / 1.7)):
                    if b * 1.7 - 8 > -2 and R.random() < (.4 if side == 0 else .28): box((*at(x - w / 2 + .8 + a * 1.05, y - 2.03), b * 1.7 - 8), (.5, .05, .8), m_, 90 * side, 0)
    for x, c, n in ((-7, (1, .05, .5), 'Neon_Pink'), (6.5, (0, .75, 1), 'Neon_Cyan')): box((x, 15.5, 4.4), (5, .16, .22), mat(n, c, .4, 0, 14), 0, .05); box((x, 15.5, 3.6), (3.2, .16, .22), mat(n, c, .4, 0, 14), 0, .05); [cyl((x + q, 15.75, 1.6), (x + q, 15.75, 4.5), .06, dark) for q in (-1.5, 1.5)]; light(n, (x * 1.3, 11, 4.5), 700, c, 4, aim=(0, 0, 2))
    world((.01, .014, .05), (.12, .07, .2), .7); three_point((900, (.78, .86, 1)), (170, (.45, .5, 1)), (1000, (1, .3, .7)))
def villain_base():
    fl = mat('Slab', (.13, .13, .14)); noise_rough(fl, .45, .15, .7, (.06, .06, .07)); wl = mat('Brutal', (.17, .17, .19), .9); st = mat('Girder', (.2, .07, .045), .5, .5); hz = mat('Hazard_Y', (.9, .55, .02), .5); bk = mat('Hazard_K', (.02, .02, .02), .6); gl = mat('Red_Glow', (1, .04, .02), .4, 0, 9)
    box((0, 3, -.25), (34, 26, .5), fl); box((0, 15, 7), (34, 1, 15), wl); box((-16, 3, 7), (1, 26, 15), wl); box((16, 3, 7), (1, 26, 15), wl)
    for x in range(-14, 15, 4): box((x, 14.2, 7), (.9, .7, 15), wl, 0, .1)
    for x in (-10, 10): box((x, 8, 6), (.25, 1.1, 12), st); [box((x + q, 8, 6), (.18, 1.4, 12), st) for q in (-.45, .45)]
    for y in (2, 8): box((0, y, 11.6), (32, .9, .2), st); box((0, y, 12.6), (32, .9, .2), st); box((0, y, 12.1), (32, .2, 1), st)
    box((0, 11.5, 5.2), (31, 2.6, .22), mat('Catwalk', (.12, .12, .13), .4, .7)); [cyl((-15.5, 10.3, 5.2 + z), (15.5, 10.3, 5.2 + z), .05, hz) for z in (.7, 1.3)]; [cyl((x, 10.3, 5.2), (x, 10.3, 6.5), .05, hz) for x in range(-15, 16, 3)]
    for i in range(38): box((-15.2 + i * .82, 10.18, 5.2), (.82, .05, .3), hz if i % 2 else bk, 0, 0)
    for x in (-6, 0, 6): box((x, 14.35, 9.3), (2.6, .12, .35), gl)
    box((0, 13, 1), (5, 2, 2), wl); box((0, 13.2, 3.4), (2.6, .8, 3.6), bk, 0, .15); [box((q, 12.7, 2.4), (.5, 1.5, .6), bk, 0, .1) for q in (-1.3, 1.3)]
    for x, y in ((-12, 3), (12.5, 4.5), (11, 2.6)): box((x, y, 1), (2, 2, 2), mat('Crate', (.16, .17, .11), .7), x * 3, .08)
    light('Spot_Hero', (0, -1, 13), 5200, (1, .93, .8), 42, 'SPOT', (0, 0, 0)); light('Spot_Throne', (0, 9, 13), 3500, (1, .25, .15), 38, 'SPOT', (0, 13, 0)); [light('Red', (x, 12, 9), 420, (1, .08, .04), 2, aim=(x, 8, 0)) for x in (-9, 9)]; world((.012, .01, .014), (.05, .03, .035), 1.6); three_point((700, (1, .92, .85)), (320, (.4, .5, .9)), (900, (1, .2, .12)))
def emotional_sunset_rain(rain=1.0, seed=2):
    """rain=0 is the golden sunset, rain=1 the cool rain; key it for the change of mood."""
    R = random.Random(seed); mix = lambda a, b: tuple(p + (q - p) * rain for p, q in zip(a, b)); st = mat('Wet_Stone', (.12, .11, .115)); noise_rough(st, .35, .03, .45, (.05, .05, .055)); wood = mat('Bench', (.25, .11, .045), .5); ir = mat('Iron', (.03, .035, .04), .4, .8); leaf = mat('Leaf', (.03, .1, .045), .8)
    box((0, 6, -.25), (60, 44, .5), st, 0, 0)
    for x in range(-24, 25, 3): cyl((x, 13, 0), (x, 13, 1.9), .09, ir)
    for z in (1, 1.9): cyl((-27, 13, z), (27, 13, z), .08, ir)
    for z, y in ((1.25, 4.6), (1.75, 5.5), (2.35, 5.6)): box((5.2, y, z), (4.6, .55 if z < 1.5 else .16, .16 if z < 1.5 else .45), wood)
    for x in (3.4, 7): box((x, 5, .62), (.16, 1.2, 1.24), ir)
    cyl((-7.5, 7, 0), (-7.5, 7, 9), .15, ir); cyl((-7.5, 7, 9), (-5.9, 7, 9.2), .09, ir); box((-5.9, 7, 9), (.9, .6, .25), mat('Lamp', (1, .7, .35), .4, 0, 12)); light('Lamp', (-5.9, 6.6, 8.6), 420, (1, .68, .35), kind='POINT')
    cyl((12, 11, 0), (12.4, 11, 7), .45, mat('Bark', (.07, .045, .035), .9))
    for i in range(16):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=R.uniform(1.3, 2.3), location=(12.4 + R.uniform(-3, 3), 11 + R.uniform(-1.5, 1.5), 8.3 + R.uniform(-1.6, 1.9))); o = bpy.context.object; o.name = 'Set'; o.data.materials.append(leaf); o.data.shade_smooth()
    for i in range(26): box((-44 + i * 3.5, 48, R.uniform(1, 4)), (3.6, 3, R.uniform(4, 13)), mat('Far', mix((.2, .075, .08), (.055, .065, .09)), 1), 0, 0)
    if rain < .8: bpy.ops.mesh.primitive_uv_sphere_add(radius=3.6, location=(-9, 60, 10)); o = bpy.context.object; o.name = 'Set_Sun'; o.data.materials.append(mat('Sun', (1, .42, .1), .5, 0, 7))
    if rain > .05:
        import bmesh
        dr = mat('Rain', (.6, .75, 1), .2, 0, .55); me = bpy.data.meshes.new('Rain'); bm = bmesh.new()
        for i in range(int(1500 * rain)):
            p = V((R.uniform(-15, 15), R.uniform(-9, 13), R.uniform(0, 13))); d = V((.1, 0, .85)); w = V((.013, 0, 0)); bm.faces.new([bm.verts.new(q) for q in (p - w, p + w, p + w + d, p - w + d)])
        bm.to_mesh(me); bm.free(); me.materials.append(dr); o = bpy.data.objects.new('Set_Rain', me); bpy.context.scene.collection.objects.link(o)
        for f, z in ((1, 0), (13, -12)): o.location.z = z; o.keyframe_insert('location', frame=f)
        o2 = o.copy(); bpy.context.scene.collection.objects.link(o2); o2.animation_data_clear(); o2.location.z = 12
        for f, z in ((1, 12), (13, 0)): o2.location.z = z; o2.keyframe_insert('location', frame=f)
        for q in (o, o2):
            for c in fcurves(q): [setattr(k, 'interpolation', 'LINEAR') for k in c.keyframe_points]; c.modifiers.new('CYCLES')
    world(mix((.16, .13, .3), (.045, .06, .1)), mix((1, .36, .1), (.17, .21, .28)), .8); three_point((750 - 250 * rain, mix((1, .7, .42), (.7, .82, 1))), (170, mix((.7, .5, .8), (.4, .55, .9))), (1700 - 700 * rain, mix((1, .42, .12), (.6, .8, 1))))
def fcurves(o):  # Blender 4.4+ keeps curves in action layers
    a = o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def comedy_hangout():
    fl = mat('Tiles', (.62, .36, .2), .45); wl = mat('Warm_Wall', (.86, .5, .2), .9); lo = mat('Dado', (.1, .36, .38), .8); wd = mat('Wood', (.38, .17, .06), .5); rd = mat('Awning_R', (.8, .07, .05), .8); wh = mat('Awning_W', (.9, .85, .75), .8); st = mat('Steel', (.7, .72, .75), .25, .9); gr = mat('Plant', (.06, .3, .08), .7); bulb = mat('Bulb', (1, .75, .35), .4, 0, 16)
    box((0, 3, -.25), (34, 24, .5), fl, 0, 0); box((0, 11, 5.5), (34, .6, 12), wl); box((0, 10.62, 1.2), (34, .2, 2.4), lo); box((-15, 3, 5.5), (.6, 24, 12), wl)
    box((-6, 8.6, 1.5), (7.4, 1.8, 3), wd, 0, .08); box((-6, 8.5, 3.08), (7.9, 2.2, .18), mat('Top', (.75, .6, .42), .3))
    for i in range(10): box((-9.6 + i * .8, 8, 6.9), (.8, 3.2, .12), rd if i % 2 else wh, 0, 0).rotation_euler = (math.radians(20), 0, 0)
    for x in (-9.8, -2.2): cyl((x, 6.8, 0), (x, 6.8, 6.4), .1, wd)
    cyl((-7.6, 8.4, 3.17), (-7.6, 8.4, 4), .42, st); cyl((-7.6, 8.4, 4), (-7.6, 8.4, 4.08), .48, st); [cyl((-5.8 + i * .5, 8.1, 3.17), (-5.8 + i * .5, 8.1, 3.55), .15, mat('Glass_Tea', (.55, .22, .06), .15)) for i in range(5)]
    for x in (4.6, 9.4): cyl((x, 6.4, 1.35), (x, 6.4, 1.5), .75, rd, 28); [cyl((x + .5 * math.cos(a), 6.4 + .5 * math.sin(a), 0), (x + .35 * math.cos(a), 6.4 + .35 * math.sin(a), 1.4), .06, st) for a in (0, 2.1, 4.2)]
    cyl((7, 7.2, 0), (7, 7.2, 2.2), .14, st); cyl((7, 7.2, 2.2), (7, 7.2, 2.36), 1.35, wd, 36); box((9, 10.6, 6.6), (3.4, .16, 2.4), wd); box((9, 10.5, 6.6), (3, .1, 2), mat('Poster', (.12, .5, .6), .7)); [box((9 + q, 10.42, 6.6), (.5, .06, 1.1 + .3 * q), mat('Poster2', (1, .75, .15), .7), 0, .03) for q in (-.8, 0, .8)]
    for x, y in ((13, 9), (-13, 8.6)):
        cyl((x, y, 0), (x, y, 1.5), .75, mat('Pot', (.55, .17, .07), .8), 28)
        for i in range(9): a = i * .7; cyl((x, y, 1.4), (x + 1.3 * math.cos(a), y + .8 * math.sin(a), 3.4 + .5 * math.sin(i * 2.3)), .15, gr, 8)
    P = lambda t: V((-14 + 28 * t, 8 - 1.5 * math.sin(t * 9.42) ** 2, 9.6 - 1.3 * math.sin(t * 9.42) ** 2))
    for i in range(27):
        a, b = P(i / 27), P((i + 1) / 27); cyl(a, b, .03, mat('Wire', (.03, .03, .03)), 6)
        if i % 2: bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.17, location=a - V((0, 0, .2))); bpy.context.object.name = 'Set'; bpy.context.object.data.materials.append(bulb)
    [light('Bulbs', (x, 6.5, 8), 320, (1, .7, .38), 3, aim=(x, 6, 0)) for x in (-7, 6)]; world((.5, .55, .7), (.9, .65, .45), .55); three_point((1000, (1, .9, .75)), (420, (1, .82, .66)), (650, (1, .8, .55)))
SETS = dict(rooftop_city=rooftop_city, villain_base=villain_base, emotional_sunset_rain=emotional_sunset_rain, comedy_hangout=comedy_hangout)
