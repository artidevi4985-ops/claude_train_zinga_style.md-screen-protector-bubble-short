"""FILM 01: Noor Talkies, the main location: hall (stage, screen, seats, balcony), projector booth and courtyard.
Characters are about 6 units high. The hall screen is at +Y, the entrance on the left, the balcony and booth window at -Y."""
import bpy, math, random
from mathutils import Vector as V
from environments import box, cyl, light, mat, noise_rough, world, three_point
RED, GOLD, TEAL, WOOD = (.42, .015, .02), (.85, .48, .1), (.05, .2, .2), (.23, .1, .04)
def mesh(vs, fs, m, name='Set', smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    if smooth: me.shade_smooth()
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def cloth(a, b, z0, z1, m, waves=9, amp=.28, depth=(0, 1, 0), sag=0, n=90, rows=14, name='Set'):
    """Hanging cloth between floor points a and b."""
    a, b, d = V(a), V(b), V(depth); vs = []
    for j in range(rows):
        t = j / (rows - 1)
        for i in range(n): u = i / (n - 1); p = a.lerp(b, u); vs.append((p + d * amp * (.45 + .55 * t) * (math.sin(u * waves * 6.2832) + .35 * math.sin(u * waves * 2.7 * 6.2832 + 1))) + V((0, 0, z1 + (z0 - z1) * t - sag * math.sin(math.pi * u))))
    return mesh(vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(rows - 1) for i in range(n - 1)], m, name)
def text(s, loc, size, m, rot=(90, 0, 0), depth=.05):
    c = bpy.data.curves.new('Sign', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m); o = bpy.data.objects.new('Set_Sign', c); o.location = loc; o.rotation_euler = [math.radians(q) for q in rot]; bpy.context.scene.collection.objects.link(o); return o
def sign(name, loc, height, color, rot=(90, 0, 0), glow=0, prefix='Set_Sign'):
    """A flat sign from signs/<name>.png (white letters on transparent), so Hindi letters join correctly. height is the picture height."""
    import os
    im = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signs', name + '.png'), check_existing=True); w = height * im.size[0] / im.size[1]; k = 'Sign_%s_%s' % (name, '_'.join('%.2f' % c for c in color)); m = bpy.data.materials.get(k)
    if not m:
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Roughness'].default_value = .5
        if glow: bs.inputs['Emission Color'].default_value = (*color, 1); bs.inputs['Emission Strength'].default_value = glow
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.extension = 'CLIP'; nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
    me = bpy.data.meshes.new(prefix); me.from_pydata([(-w / 2, -height / 2, 0), (w / 2, -height / 2, 0), (w / 2, height / 2, 0), (-w / 2, height / 2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new(prefix, me); o.location = loc; o.rotation_euler = [math.radians(q) for q in rot]; bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; return o
def sun(c, r, m, axis='Y'):  # the emblem that is on the key and on the screen frame
    c = V(c); f = (lambda x, z: V((x, 0, z))) if axis == 'Y' else (lambda x, z: V((0, x, z))); d = V((0, .12, 0)) if axis == 'Y' else V((.12, 0, 0)); cyl(c - d, c + d, r * .5, m, 32)
    for i in range(12): a = i / 12 * 6.2832; cyl(c + f(math.cos(a), math.sin(a)) * r * .62, c + f(math.cos(a), math.sin(a)) * r, r * .07, m, 8)
def seat(x, y, m, w, yaw=0):
    parts = [((0, 0, 1.45), (1.9, 1.7, .4), m), ((0, -.95, 2.6), (1.9, .32, 2.5), m), ((0, -1.13, 2.6), (2, .1, 2.6), w)] + [((s * 1.08, -.1, 1.35), (.2, 1.9, 1.7), w) for s in (1, -1)]
    q = math.radians(yaw)
    for c, sz, mm in parts: box((x + c[0] * math.cos(q) - c[1] * math.sin(q), y + c[0] * math.sin(q) + c[1] * math.cos(q), c[2]), sz, mm, yaw, .1)
def hall(lights='show', screen=(1, .93, .8), broken=False):
    """lights: 'show' (dim, screen glowing), 'house' (warm lamps on), 'dark' (after the lens breaks)."""
    fl = mat('Hall_Floor', (.17, .075, .035), .45); wl = mat('Hall_Wall', TEAL, .9); wd = mat('Hall_Wood', WOOD, .45); rd = mat('Seat_Red', RED, .75); cu = mat('Curtain', (.36, .008, .018), .8); go = mat('Trim_Gold', GOLD, .3, .8); dk = mat('Hall_Dark', (.02, .015, .02)); cr = mat('Ceiling', (.1, .055, .04), .9)
    box((0, -1, -.25), (32, 40, .5), fl, 0, 0)
    for i in range(16): box((-15 + i * 2, -1, .003), (.05, 40, .012), dk, 0, 0)
    box((0, 18.6, 7), (32, .8, 15), wl); box((16, -1, 7), (.8, 40, 15), wl); box((-16, -10.5, 7), (.8, 21, 15), wl); box((-16, 11.5, 7), (.8, 15, 15), wl); box((-16, 2, 11), (.8, 4.6, 7), wl); box((0, -20.8, 7), (32, .8, 15), wl); box((0, -1, 14.4), (32, 40, .4), cr)
    for z, h in ((.5, 1), (3.4, .22), (12.6, .4)):
        for x in (-15.5, 15.5):
            for y, l in (((-10.5, 21), (11.5, 15)) if x < 0 and z < 7 else ((-1, 40),)): box((x, y, z), (.3, l, h), wd if z < 1 else go, 0, .03)
    for y in range(-17, 17, 5):  # wall pillars and lamps
        for s in (-1, 1):
            if s < 0 and y == 3: continue
            box((s * 15.4, y, 7), (.5, 1, 14), wd, 0, .08); cyl((s * 14.9, y, 7.1), (s * 14.9, y, 8.1), .34, mat('Lamp_%s' % lights, (1, .62, .28), .4, 0, dict(house=9, show=2.2, dark=0)[lights]), 20); cyl((s * 14.9, y, 6.95), (s * 14.9, y, 7.1), .4, go, 20)
    for x, z, sx, sz in ((-16, 4.2, .9, 0),): box((-15.9, -.35, 3.8), (1, .4, 7.6), wd); box((-15.9, 4.35, 3.8), (1, .4, 7.6), wd); box((-15.9, 2, 7.7), (1, 5.1, .4), wd)
    box((0, 15, .55), (27, 6.4, 1.1), wd, 0, .06); box((0, 11.75, 1.12), (27.2, .2, .14), go, 0, .02); [box((-13.8 + q * .9, 11.2 - q * .0, .28), (0, 0, 0), wd, 0, 0) for q in ()]; box((-11, 11.1, .3), (3, 1.2, .6), wd, 0, .05)
    glow = dict(show=2.6, house=.35, dark=0)[lights]; sc = mat('Screen_%s' % lights, screen if glow > 1 else (.75, .72, .66), .9, 0, glow); w, h, zc = 15, 8, 6.4; box((0, 17.6, zc), (w, .1, h), sc, 0, 0)
    for s in (-1, 1): box((s * (w / 2 + .35), 17.45, zc), (.7, .5, h + 1.4), go, 0, .1); box((0, 17.45, zc + s * (h / 2 + .35)), (w + 1.4, .5, .7), go, 0, .1)
    sun((0, 17.05, zc + h / 2 + 1), .95, go)
    for s in (-1, 1): cloth((s * 9.0, 16.4, 0), (s * 14.4, 16.4, 0), 1.1, 12.4, cu, 6, .32)
    cloth((-14.6, 15.9, 0), (14.6, 15.9, 0), 11, 13.8, cu, 17, .22); 
    for r in range(3):
        for i in range(8):
            x = -11.2 + i * 2.6 + (1.8 if i > 3 else 0); seat(x + .6, -1 - r * 3.7, rd, wd)
    ba = 6.6; box((0, -16.8, ba), (31, 7.4, .5), wd); box((0, -13.2, ba + .1), (31, .3, 1.1), go, 0, .05)
    for i in range(38): cyl((-14.6 + i * .79, -13.2, ba + .5), (-14.6 + i * .79, -13.2, ba + 2.3), .07, go, 8)
    box((0, -13.2, ba + 2.4), (31, .35, .22), wd); [cyl((x, -13.4, 0), (x, -13.4, ba), .3, wd, 20) for x in (-9, 0, 9)]
    for i in range(12): box((13.6, -3.4 - i * .82, .28 + i * .55), (3, .9, .56), wd, 0, .03)
    cyl((12, -3, 2.6), (12, -13, 9.2), .1, go, 10); [cyl((12, -3.4 - i * .82, .5 + i * .55), (12, -3.4 - i * .82, 2.8 + i * .55), .05, go, 8) for i in range(12)]
    bw = mat('Booth_Glow', (1, .8, .5), .5, 0, 0 if broken else 7); box((0, -20.3, ba + 4.2), (2.2, .2, 1.3), bw, 0, 0); [box((s * 1.25, -20.2, ba + 4.2), (.25, .3, 1.8), wd) for s in (-1, 1)]; box((0, -20.2, ba + 5.1), (2.75, .3, .25), wd); box((0, -20.2, ba + 3.35), (2.75, .3, .25), wd)
    if lights != 'dark':  # projector beam: a very faint cone
        m = bpy.data.materials.new('Beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .012; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .85, .6, 1); em.inputs[1].default_value = 1.6; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
        p = V((0, -20, ba + 4.2)); vs = [p + V((x, 0, z)) for x, z in ((-.5, -.3), (.5, -.3), (.5, .3), (-.5, .3))] + [V((x * w / 2, 17.5, zc + z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mesh([tuple(v) for v in vs], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], m, 'Set_Beam', False); o.visible_shadow = False
    if lights == 'show': light('Screen_Light', (0, 16.5, 6.4), 1500, screen, 9, aim=(0, 0, 3)); light('Key', (-9, -8, 11), 650, (1, .8, .6), 3); light('Fill', (10, -8, 6), 230, (.45, .6, 1), 6); world((.03, .025, .04), (.05, .03, .03), .8)
    elif lights == 'house': light('Key', (-7, -9, 12.5), 1250, (1, .84, .62), 4); light('Fill', (10, -8, 7), 500, (1, .75, .55), 6); light('Rim', (3, 14, 12), 1100, (1, .8, .55), 4); [light('Lamps', (s * 13, 4, 8), 260, (1, .6, .3), 2, aim=(0, 4, 2)) for s in (-1, 1)]; world((.09, .06, .05), (.1, .06, .05), 1)
    else: light('Moon', (-15, 2, 9), 900, (.4, .55, 1), 3, aim=(1, 1, 1)); light('Fill', (9, -9, 7), 160, (.35, .45, .9), 6); light('Rim', (4, 14, 11), 650, (.5, .65, 1), 4); world((.02, .025, .05), (.02, .02, .035), 1)
def reel(c, r, m, axis=(0, 1, 0), t=.14):
    c, a = V(c), V(axis); q = a.to_track_quat('Z', 'Y')
    for s in (-1, 1):
        rim = [c + a * t * s + q @ V((math.cos(i / 40 * 6.2832) * r, math.sin(i / 40 * 6.2832) * r, 0)) for i in range(40)]
        for i in range(40): cyl(rim[i], rim[(i + 1) % 40], r * .06, m, 6)
        for i in range(5): d = q @ V((math.cos(i / 5 * 6.2832), math.sin(i / 5 * 6.2832), 0)); cyl(c + a * t * s, c + a * t * s + d * r, r * .07, m, 6)
    cyl(c - a * t * .8, c + a * t * .8, r * .78, mat('Film_Roll', (.05, .02, .012), .25), 36); cyl(c - a * t * 1.4, c + a * t * 1.4, r * .16, m, 16)
def booth(broken=False):
    wl = mat('Booth_Wall', (.2, .13, .09), .95); wd = mat('Hall_Wood', WOOD, .45); ir = mat('Projector', (.05, .09, .08), .35, .6); st = mat('Steel', (.6, .62, .65), .25, .9); go = mat('Trim_Gold', GOLD, .3, .8); rd = mat('Red_Box', (.6, .02, .015), .4)
    box((0, 2, -.25), (22, 18, .5), mat('Booth_Floor', (.13, .07, .04), .7)); box((0, 9, 5), (22, .6, 11), wl); box((-10.5, 2, 5), (.6, 18, 11), wl); box((10.5, 2, 5), (.6, 18, 11), wl)
    box((-4, 8.6, 6.3), (4.2, .3, 2.6), wd); box((-4, 8.45, 6.3), (3.6, .1, 2), mat('Booth_Window', (1, .85, .6), .4, 0, 0 if broken else 3), 0, 0)
    cyl((-4, 4.5, 0), (-4, 4.5, 2.6), .55, ir, 24); box((-4, 4.5, .15), (2.6, 2.4, .3), ir); box((-4, 4.6, 3.9), (1.7, 3, 2.6), ir, 0, .2); cyl((-4, 6, 4.2), (-4, 7.4, 4.2), .42, st, 28); cyl((-4, 7.4, 4.2), (-4, 7.7, 4.2), .55, go, 28); box((-4, 3, 5.6), (1, 1, .9), ir, 0, .15); cyl((-4, 3, 6), (-4, 3, 7.6), .3, st, 20)
    cyl((-4.2, 5.2, 5), (-4.4, 6, 6.6), .12, st, 10); reel((-4.75, 6, 6.9), 1.15, st, (1, 0, 0)); cyl((-4.2, 4, 3), (-4.4, 3.2, 1.9), .12, st, 10); reel((-4.9, 3.1, 1.75), 1.0, st, (1, 0, 0))
    for z in (2.6, 4.8, 7): box((5.2, 8.1, z), (8.4, 1.4, .18), wd)
    R = random.Random(3)
    for z in (2.7, 4.9, 7.1):
        x = 1.6
        while x < 8.9:
            r = R.uniform(.5, .75)
            if R.random() < .55: [cyl((x + r, 8, z + k * .27), (x + r, 8, z + k * .27 + .23), r, R.choice((st, go, mat('Can', (.25, .28, .26), .4, .7))), 28) for k in range(R.randint(1, 5))]
            else: cyl((x + r, 7.8, z + r + .02), (x + r, 8.2, z + r + .02), r, st, 28)
            x += 2 * r + .12
    box((4.6, 3.6, 2.45), (4.8, 2.4, .22), wd); [box((4.6 + a * 2.1, 3.6 + b * .95, 1.2), (.25, .25, 2.4), wd) for a in (-1, 1) for b in (-1, 1)]; box((5.4, 3.7, 3.0), (1.7, 1.3, .9), rd, 12, .08); box((5.4, 3.02, 3.05), (.4, .1, .35), go, 12, .03); reel((3.4, 3.4, 2.75), .55, st, (0, 0, 1), .1)
    cyl((4.6, 3.6, 9.6), (4.6, 3.6, 8.2), .04, ir, 8); cyl((4.6, 3.6, 7.8), (4.6, 3.6, 8.2), .8, ir, 28); cyl((4.6, 3.6, 7.7), (4.6, 3.6, 7.8), .45, mat('Bulb', (1, .75, .35), .4, 0, 16), 20)
    c = V((-7.6, 1.2, 0)); box(c + V((0, 0, 1.7)), (1.7, 1.6, .2), wd); box(c + V((0, .75, 3)), (1.7, .2, 1.5), wd); [box(c + V((a * .7, b * .65, .85)), (.18, .18, 1.7), wd) for a in (-1, 1) for b in (-1, 1)]; [box(c + V((a * .7, .75, 2.2)), (.18, .18, 1.2), wd) for a in (-1, 1)]; text('ऑपरेटर', c + V((0, .62, 3.05)), .5, go, depth=.02)
    light('Table_Lamp', (4.6, 3.6, 7.5), 520, (1, .7, .38), 1.2, aim=(4.6, 3.6, 0)); light('Projector', (-4, 1, 6), 260, (1, .82, .55), 1.5, aim=(-4, 6, 4)); light('Key', (-3, -9, 9), 800, (1, .84, .66), 4); light('Fill', (9, -8, 4), 260, (.55, .65, 1), 6); world((.05, .04, .05), (.07, .045, .035), 1)
def courtyard(time='golden'):
    """time: 'golden' (first scene) or 'rain' (after the defeat)."""
    g = time == 'golden'; pl = mat('Plaster', (.72, .4, .2) if g else (.3, .24, .22), .95); tr = mat('Facade_Teal', (.04, .27, .28), .7); wd = mat('Hall_Wood', WOOD, .45); go = mat('Trim_Gold', GOLD, .3, .8); fl = mat('Yard_%s' % time, (.42, .27, .17) if g else (.1, .09, .09), .85)
    if not g: noise_rough(fl, .4, .03, .45, (.05, .045, .05))
    box((0, 0, -.25), (44, 34, .5), fl, 0, 0); box((0, 12, 6.5), (30, 2, 13), pl); box((0, 10.9, 9.6), (13, .5, 3.2), tr, 0, .1); box((0, 10.9, 13.2), (31, 1, .5), go, 0, .08); box((0, 10.9, 11.4), (13.6, .7, .3), go, 0, .05); box((0, 10.9, 7.9), (13.6, .7, .3), go, 0, .05)
    text('नूर टॉकीज़', (0, 10.55, 9.6), 2.3, mat('Sign_%s' % time, (1, .72, .25), .4, 0, 2.4 if g else .35), depth=.08); sun((0, 10.6, 14.6), 1.2, go)
    box((0, 10.95, 3.4), (6.4, .3, 6.8), mat('Doorway', (.03, .015, .012))); [box((s * 3.4, 10.8, 3.5), (.6, .6, 7), wd, 0, .08) for s in (-1, 1)]; [box((s * 4.4, 10.3, 3.4), (2.6, .25, 6.6), wd, s * 38, .08) for s in (-1, 1)]
    for s in (-1, 1):
        for k in (0, 1): cyl((s * (6.4 + k * 6.8), 10.6, 0), (s * (6.4 + k * 6.8), 10.6, 7.6), .42, pl, 24); cyl((s * (6.4 + k * 6.8), 10.6, 7.3), (s * (6.4 + k * 6.8), 10.6, 7.8), .62, go, 24)
    box((9.8, 10.9, 4.3), (4, .4, 3), tr, 0, .1); box((9.8, 10.65, 4.3), (3, .1, 2.1), mat('Ticket_In', (1, .6, .25), .5, 0, 1.6)); box((9.8, 10.2, 2.8), (4.2, 1.2, .2), wd); sign('ticket', (9.8, 10.9, 6.35), 1.35, (.32, .04, .02)); [cyl((8.7 + i * .55, 10.45, 3.3), (8.7 + i * .55, 10.45, 5.3), .04, go, 8) for i in range(5)]
    for i, (c, c2) in enumerate((((.65, .05, .04), (1, .75, .2)), ((.04, .22, .4), (.95, .5, .1)))): x = -11.6 + i * 3.4; box((x, 10.85, 4.4), (2.7, .2, 3.9), wd, 0, .05); box((x, 10.7, 4.4), (2.4, .08, 3.6), mat('Poster_%d' % i, c)); cyl((x, 10.68, 4.9), (x, 10.6, 4.9), .85, mat('Poster_b%d' % i, c2), 32); box((x, 10.62, 3.2), (1.8, .06, .4), mat('Poster_b%d' % i, c2), 0, 0)
    for s in (-1, 1): box((s * 18, 1, 5), (1.2, 30, 10), mat('Side_Wall', (.55, .28, .2) if g else (.2, .15, .16), .95)); [box((s * 17.3, y, 5.6), (.2, 2.4, 3), tr, 0, .05) for y in (-6, 1, 7)]
    SH = [(.85, .82, .76), (.75, .15, .1), (.95, .6, .12), (.12, .4, .42)]
    for n, (y, z) in enumerate(((5.5, 9.4), (1.5, 10.2))):  # washing lines with sheets
        for i in range(12): a, b = (V((-17.4 + 34.8 * (i + q) / 12, y, z - .9 * math.sin(math.pi * (i + q) / 12))) for q in (0, 1)); cyl(a, b, .03, mat('Rope', (.5, .4, .25)), 6)
        for k, x in enumerate(((-14.5, -8, 8.6), (-12.5, 9.5))[n]): u = (x + 2 + 17.4) / 34.8; zz = z - .9 * math.sin(math.pi * u); cloth((x, y, 0), (x + 4.2, y, 0), zz - 4.2, zz, mat('Sheet_%d' % ((k * 2 + n) % 4), SH[(k * 2 + n) % 4], .9), 2.4, .3)
    cyl((-14.6, 7.6, 0), (-14.6, 7.6, 1.4), 1, mat('Pot', (.55, .17, .07), .8), 28); [cyl((-14.6, 7.6, 1.3), (-14.6 + 1.6 * math.cos(i * .7), 7.6 + math.sin(i * .7), 3.8), .16, mat('Plant', (.06, .3, .08)), 8) for i in range(9)]
    if g: light('Sun', (14, -12, 17), 3.1, (1, .73, .42), kind='SUN', aim=(0, 4, 0)); light('Fill', (-9, -10, 6), 600, (.75, .75, 1), 7); light('Rim', (-5, 9, 11), 900, (1, .75, .45), 4); world((.3, .45, .75), (1, .7, .42), .75)
    else: light('Key', (-6, -9, 10), 620, (.6, .75, 1), 4); light('Doorway', (0, 9, 5), 420, (1, .6, .3), 3, aim=(0, 0, 1)); light('Rim', (5, 9, 11), 900, (.6, .78, 1), 4); world((.04, .055, .1), (.08, .1, .15), .8)
SETS = dict(noor_hall=hall, noor_booth=booth, noor_courtyard=courtyard)
