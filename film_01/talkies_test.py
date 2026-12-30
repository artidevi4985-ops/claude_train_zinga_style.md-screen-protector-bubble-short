"""Stills of Noor Talkies.  python talkies_test.py <out> hall_show,hall_back,hall_dark,booth,yard,yard_rain [CYCLES|EEVEE]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, cast, environments as E, noor_talkies as T, cameras as C
out, want = os.path.abspath(sys.argv[1]), sys.argv[2].split(','); eng = sys.argv[3] if len(sys.argv) > 3 else 'CYCLES'; os.makedirs(out, exist_ok=True)
P = cast.build(['kesariya', 'tara'], eng); k, t = P['kesariya'], P['tara']; s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 960, 540; s.view_settings.view_transform = 'AgX'
if eng == 'CYCLES': s.cycles.samples = 20
V = dict(hall_show=(lambda: T.hall('show'), (-2.5, -11.5, 5.6), (0, 8, 4.9), 25, (-1.8, 5), (2, 4.6)), hall_back=(lambda: T.hall('house'), (-6, 10, 4), (1.5, -8, 4.4), 24, (-1.5, 4.5), (2, 5)), hall_dark=(lambda: T.hall('dark', broken=True), (4, -6, 5), (-1, 9, 4.4), 28, (-1.5, 6), (1.8, 5)),
         booth=(T.booth, (0, -11.5, 5.2), (0, 3, 4.2), 27, (-.8, 1), (2.4, 0)), yard=(T.courtyard, (-3, -15, 4.6), (0, 4, 5.4), 26, (-1.8, 0), (1.8, -.4)), yard_rain=(lambda: T.courtyard('rain'), (4, -13, 3.2), (0, 3, 4.6), 28, (-1.6, 0), (2, 1)))
for n in want:
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' or o.name.startswith('Set'): bpy.data.objects.remove(o)
    f, pos, aim, lens, a, b = V[n]; f(); back = n == 'hall_back'; k.arm.location = (*a, 0); t.arm.location = (*b, 0); sad = n in ('hall_dark', 'yard_rain'); k.pose('Sad' if sad else 'Talk', .15, yaw=(150 if back else 20)); t.pose('Talk', .4, yaw=(200 if back else -35)); C.look(C.camera(lens), pos, aim); s.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
