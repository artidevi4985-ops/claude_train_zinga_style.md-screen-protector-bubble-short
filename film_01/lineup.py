"""The whole cast in one scene.  python lineup.py <out.png> [CYCLES|EEVEE]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, time, cast, environments as E, cameras as C
out = os.path.abspath(sys.argv[1]); eng = sys.argv[2] if len(sys.argv) > 2 else 'CYCLES'; t = time.time()
ROW = [('gunda3', -12.2, 2.6, 'A-Pose', 0, 8), ('gunda1', -9.6, 3.6, 'Fight', .5, 15), ('rana', -7.6, .6, 'Fight', .95, 22), ('bhairav', -4.6, 1.6, 'Talk', .16, 10), ('kesariya', -.9, 0, 'Fight', .5, 0), ('tara', 2.2, -.4, 'Fight', .95, -25), ('bunty', 5.2, .4, 'Laugh', .1, -8), ('aapa', 7.6, .2, 'Talk', .3, -14), ('chhota', 9.5, -1, 'Jump', .06, -14), ('pita', 11, 1.4, 'Talk', .16, -20), ('gunda2', -13.4, 5.6, 'Shout', .6, 10), ('gunda4', -6.6, 5.4, 'Shout', .6, 0)]
ppl = cast.build([r[0] for r in ROW], eng); print('BUILD', round(time.time() - t), 's', len(ppl))
for n, x, y, clip, q, yaw in ROW: ppl[n].arm.location = (x, y, 0); ppl[n].pose(clip, q, yaw=yaw)
s = bpy.context.scene; E.box((0, 4, -.25), (90, 60, .5), E.mat('Floor', (.75, .76, .8), .8), 0, 0); E.world((.8, .85, 1), (.88, .9, .95), .65)
for x in (-9, 0, 9): E.light('Key', (x - 4, -10, 11), 900, (1, .95, .9), 4, aim=(x, 0, 3)); E.light('Rim', (x + 3, 10, 9), 700, (1, 1, 1), 4, aim=(x, 0, 3))
s.render.resolution_x, s.render.resolution_y = 1920, 760; s.view_settings.view_transform = 'Khronos PBR Neutral'; C.look(C.camera(48), (-.8, -24, 5), (-.8, 0, 3.1)); s.render.filepath = out
if eng == 'CYCLES': s.cycles.samples = 20
bpy.ops.render.render(write_still=True); print('TOTAL', round(time.time() - t), 's')
