"""Checks for the Film 01 kit.  python preprod_test.py <out> envs|cams|lips|numbers  [CYCLES|EEVEE]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, master_rig, environments as E, cameras as C
from mathutils import Vector as V
out, what = os.path.abspath(sys.argv[1]), sys.argv[2]; eng = sys.argv[3] if len(sys.argv) > 3 else 'CYCLES'; os.makedirs(out, exist_ok=True)
pick = sys.argv[4].split(',') if len(sys.argv) > 4 else None
h = master_rig.load(eng); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 960, 540; s.view_settings.view_transform = 'AgX' if what != 'lips' else 'Khronos PBR Neutral'
if eng == 'CYCLES': s.cycles.samples = 16
def shot(n): s.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
def clear():
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' or o.name.startswith('Set'): bpy.data.objects.remove(o)
head = lambda: (h.arm.matrix_world @ h.arm.pose.bones['head'].matrix).to_translation() + V((0, 0, .55))
if what == 'envs':
    for n, clip, t, yaw, pos, aim, lens in (('rooftop_city', 'Fight', .95, -20, (3.5, -14, 2.6), (0, 0, 3.4), 32), ('villain_base', 'Shout', .6, 0, (-3, -15, 2.2), (0, 2, 4.2), 28), ('emotional_sunset_rain', 'Sad', .15, 10, (-3, -14, 3), (.8, 0, 3.4), 34), ('emotional_sunset', 'Talk', .16, 10, (-3, -14, 3), (.8, 0, 3.4), 34), ('comedy_hangout', 'Laugh', .1, 0, (2.5, -15, 3.8), (0, 0, 3.6), 30)):
        if pick and n not in pick: continue
        clear(); (E.emotional_sunset_rain(0) if n == 'emotional_sunset' else E.SETS[n]()); h.pose(clip, t, yaw=yaw); C.look(C.camera(lens), pos, aim); shot('env_' + n)
elif what == 'cams':
    E.rooftop_city(); src = C.impact_time(48, 16)
    for f in range(48): h.pose('Fight', .1 + src[f] / 48 * .5, f + 1)
    for nm, fr in (('B_orbit', (1, 24, 48)), ('C_closeup', (24,)), ('D_impact', (8, 18, 40))):
        if pick and nm not in pick: continue
        if nm[0] == 'B': C.combat_orbit(1, 48, hits=[17])
        elif nm[0] == 'C': s.frame_set(24); C.close_up(1, 48, lambda f, p=head(): p)
        else: C.impact_punch(1, 48, 17, (4, -13, 3.2), (.6, 0, 3.6))
        for f in fr: s.frame_set(f); shot(f'cam_{nm}_{f:02d}')
        s.camera.animation_data_clear(); s.camera.data.animation_data_clear()
elif what == 'lips':
    s.render.resolution_x = s.render.resolution_y = 300; E.world((.8, .85, 1), (.9, .9, .95), .6); E.three_point((700, (1, .95, .9)), (300, (.85, .9, 1)), (600, (1, 1, 1))); h.pose('A-Pose', 0); bpy.context.view_layer.update(); C.look(C.camera(85), head() + V((0, -7.2, 0)), head())
    for v in master_rig.VISEMES: h.ns['setface']({'Vis_' + v: 1}); shot('vis_' + v)
else:
    f = C.shake([10]); print('A before/at/after hit', f(9).length, max(f(q).length for q in range(10, 14)), f(60).length); t = C.impact_time(48, 16); print('D speed', [round(b - a, 2) for a, b in zip(t, t[1:])]); print('B radius', end=' '); C.combat_orbit(1, 48); P = []
    for q in (1, 24, 48): s.frame_set(q); P.append([round(x, 2) for x in s.camera.location])
    print(P); print('visemes', h.say('अब तेरा खेल खत्म', 5, 40)); names = len(h.arm.data.bones); h.pose('Fight', .5, 1); h.standard_names(); bad = [b.name for b in h.arm.data.bones if not b.name.startswith(('DEF-', 'CTRL-'))]; grp = {g.name for o in h.ns['FACE'] + [h.ns['body'], h.ns['ganji'], h.ns['pants']] for g in o.vertex_groups}
    print('bones', names, 'unnamed', bad, 'vertex groups without a bone', sorted(g for g in grp if g not in h.arm.data.bones)); print('ik', [c.subtarget for b in h.arm.pose.bones for c in b.constraints])
