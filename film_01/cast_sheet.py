"""One portrait per character.  python cast_sheet.py <out> tara,bhairav [CYCLES|EEVEE]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, cast, environments as E, cameras as C
out, names = os.path.abspath(sys.argv[1]), sys.argv[2].split(','); eng = sys.argv[3] if len(sys.argv) > 3 else 'CYCLES'; os.makedirs(out, exist_ok=True); POSE = dict(tara=('Fight', .95), bhairav=('Talk', .16), rana=('Fight', .5), bunty=('Laugh', .1), aapa=('Talk', .3), pita=('Talk', .16), chhota=('Jump', .5))
for n in names:
    h = cast.build([n], eng)[n]; s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 760, 560; s.view_settings.view_transform = 'Khronos PBR Neutral'
    if eng == 'CYCLES': s.cycles.samples = 12
    E.box((0, 4, -.25), (60, 40, .5), E.mat('Floor', (.75, .76, .8), .8), 0, 0); E.world((.8, .85, 1), (.88, .9, .95), .6); E.three_point((900, (1, .95, .9)), (350, (.85, .9, 1)), (800, (1, 1, 1)))
    s.render.film_transparent = False; h2 = h.arm.scale[0]; parts = []
    for tag, x, clip in (('a', 0, ('A-Pose', 0)), ('b', 0, POSE.get(n, ('Fight', .95)))):
        h.pose(*clip, yaw=0 if tag == 'a' else 14); C.look(C.camera(float(os.environ.get('LENS', 62))), (0, -20, 4.4), (0, 0, float(os.environ.get('AIM', 3.55)))); s.render.filepath = os.path.join(out, f'{n}_{tag}.png'); bpy.ops.render.render(write_still=True)
