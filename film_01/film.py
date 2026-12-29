"""FILM 01 scene engine. A sequence is a list of shots; each shot names its set, actors, camera and lines.
  python film.py seq01 --out frames [--size 640] [--step 2] [--samples 8] [--frames 1-450] [--engine CYCLES|EEVEE]
Frame files are numbered on the sequence timeline (30 fps), so parts can render on different machines."""
import sys, os, argparse, importlib, math, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, cast, environments as E, noor_talkies as T, cameras as C
from mathutils import Vector as V, Euler
FPS = 30
def ease(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
class Shot:
    """act(t, u, cast, props): called for every frame with t seconds into the shot and u = 0..1; poses everyone it needs.
    cam(t, u): returns (position, aim, lens[, roll]). lines: [(who, text, start, end)] in shot seconds."""
    def __init__(s, name, secs, act, cam, lines=(), hits=(), fstop=None, focus=None): s.name, s.secs, s.act, s.cam, s.lines, s.hits, s.fstop, s.focus = name, secs, act, cam, lines, hits, fstop, focus; s.n = round(secs * FPS)
def mouth(who, text, a, b, t):  # lip-sync weights without keyframes
    import master_rig
    if not a <= t < b: return {}
    v = master_rig.visemes_of(text); x = (t - a) / (b - a) * len(v); i = int(x); f = abs(x - i - .5) * 2; out = {}
    if v[i]: out['Vis_' + v[i]] = 1 - .45 * f
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('seq'); ap.add_argument('--out', default='frames'); ap.add_argument('--size', type=int, default=1920); ap.add_argument('--step', type=int, default=1); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--frames', default=''); ap.add_argument('--engine', default='EEVEE'); a = ap.parse_args()
    t0 = time.time(); q = importlib.import_module('scenes.' + a.seq); people = cast.build(q.CAST, a.engine); s = bpy.context.scene; props = q.build_set() or {}
    s.render.resolution_x, s.render.resolution_y = a.size, a.size * 9 // 16; s.render.fps = FPS; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; os.makedirs(a.out, exist_ok=True)
    if a.engine == 'CYCLES': s.cycles.samples = a.samples; s.cycles.max_bounces = 3
    else:
        try: s.eevee.taa_render_samples = a.samples
        except AttributeError: pass
    lo, hi = (int(x) for x in a.frames.split('-')) if a.frames else (1, 10 ** 9); f0 = 1; print('READY', round(time.time() - t0), 's', flush=True); done = 0
    for sh in q.SHOTS:
        shake = C.shake([h * FPS for h in sh.hits], .3, 6, FPS)
        for i in range(sh.n):
            fr = f0 + i
            if fr < lo or fr > hi or (fr - 1) % a.step: continue
            t = i / FPS; talk = {}
            for who, text, x, y in sh.lines: talk.setdefault(who, {}).update(mouth(who, text, x, y, t))
            for h in people.values(): h.on = False; h.talk = talk.get(h.name, {})
            sh.act(t, i / max(1, sh.n - 1), people, props)
            for h in people.values():
                for o in h.ns['PARTS']: o.hide_render = not h.on
            cam = sh.cam(t, i / max(1, sh.n - 1)); c = C.camera(cam[2]); C.look(c, *C.with_shake(cam[0], cam[1], shake(i)), roll=cam[3] if len(cam) > 3 else 0); d = c.data.dof; d.use_dof = bool(sh.fstop)
            if sh.fstop: d.aperture_fstop = sh.fstop; d.focus_distance = sh.focus(t) if sh.focus else (V(cam[1]) - V(cam[0])).length
            s.frame_current = fr; s.render.filepath = os.path.join(os.path.abspath(a.out), f'{a.seq}_{fr:05d}.png'); bpy.ops.render.render(write_still=True); done += 1
        f0 += sh.n
    print('DONE', done, 'frames', round(time.time() - t0), 's; sequence length', f0 - 1)
def put(h, clip, q, at=(0, 0, 0), yaw=0, tilt=(0, 0, 0), face=None, **over):
    """Places an actor for this frame: clip pose at q, world position, yaw, object tilt (degrees), extra face weights."""
    h.on = True; p = h.clips[clip][0](q); p.update(over); p['yaw'] = 0; f = {**p.get('face', {}), **(face or {})}
    if h.talk: f = {k: v for k, v in f.items() if not k.startswith('Mouth')}; f.update(h.talk)
    p['face'] = f; h.ns['apply'](p); h.arm.location = at; h.arm.rotation_mode = 'XYZ'; h.arm.rotation_euler = Euler([math.radians(x) for x in (tilt[0], tilt[1], tilt[2] + yaw)])
if __name__ == '__main__': sys.modules['film'] = sys.modules['__main__']; main()
