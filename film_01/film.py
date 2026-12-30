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
    def __init__(s, name, secs, act, cam, lines=(), hits=(), fstop=None, focus=None, place=None, look=None): s.place = place; s.look = look; s.name, s.secs, s.act, s.cam, s.lines, s.hits, s.fstop, s.focus = name, secs, act, cam, lines, hits, fstop, focus; s.n = round(secs * FPS)
def mouth(who, text, a, b, t):  # lip-sync weights without keyframes
    import master_rig
    if not a <= t < b: return {}
    v = master_rig.visemes_of(text); x = (t - a) / (b - a) * len(v); i = int(x); f = abs(x - i - .5) * 2; out = {}
    if v[i]: out['Vis_' + v[i]] = 1 - .45 * f
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('seq'); ap.add_argument('--out', default='frames'); ap.add_argument('--size', type=int, default=1920); ap.add_argument('--step', type=int, default=1); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--frames', default=''); ap.add_argument('--engine', default='EEVEE'); ap.add_argument('--resume', action='store_true', help='leave frames that already exist'); a = ap.parse_args()
    t0 = time.time(); q = importlib.import_module('scenes.' + a.seq); people = cast.build(q.CAST, a.engine); s = bpy.context.scene; now = q.SHOTS[0].place; props = (q.build_set(now) if now else q.build_set()) or {}
    s.render.resolution_x, s.render.resolution_y = a.size, a.size * 9 // 16; s.render.fps = FPS; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; os.makedirs(a.out, exist_ok=True)
    if a.engine == 'CYCLES': s.cycles.samples = a.samples; s.cycles.max_bounces = 3; s.cycles.transparent_max_bounces = 12
    else:
        try: s.eevee.taa_render_samples = a.samples
        except AttributeError: pass
    rec = lambda: [(o, o.location.copy(), o.rotation_euler.copy(), o.hide_render) for o in bpy.data.objects if o.name.startswith(('Set', 'Prop')) and o.type != 'LIGHT']; home = rec()
    lo, hi = (int(x) for x in a.frames.split('-')) if a.frames else (1, 10 ** 9); f0 = 1; print('READY', round(time.time() - t0), 's', flush=True); done = 0
    for sh in q.SHOTS:
        shake = C.shake([h * FPS for h in sh.hits], .3, 6, FPS)
        for i in range(sh.n):
            fr = f0 + i
            if fr < lo or fr > hi or (fr - 1) % a.step or (a.resume and os.path.exists(os.path.join(os.path.abspath(a.out), f'{a.seq}_{fr:05d}.png'))): continue
            if sh.place != now: clear_set(); now = sh.place; props = q.build_set(now) or {}; home = rec()
            t = i / FPS; talk = {}
            for who, text, x, y in sh.lines: talk.setdefault(who, {}).update(mouth(who, text, x, y, t))
            for o, l_, r_, hd in home: o.location, o.rotation_euler, o.hide_render = l_, r_, hd   # every frame starts from the built set, so frames can render in any order
            for h in people.values(): h.on = False; h.talk = talk.get(h.name, {})
            sh.act(t, i / max(1, sh.n - 1), people, props)
            for h in people.values():
                for o in h.ns['PARTS']: o.hide_render = not h.on
            cam = sh.cam(t, i / max(1, sh.n - 1)); c = C.camera(cam[2]); C.look(c, *C.with_shake(cam[0], cam[1], shake(i)), roll=cam[3] if len(cam) > 3 else 0); d = c.data.dof; d.use_dof = bool(sh.fstop)
            if sh.fstop: d.aperture_fstop = sh.fstop; d.focus_distance = sh.focus(t) if sh.focus else (V(cam[1]) - V(cam[0])).length
            s.frame_current = fr; s.render.filepath = os.path.join(os.path.abspath(a.out), f'{a.seq}_{fr:05d}.png'); bpy.ops.render.render(write_still=True); done += 1; sh.look == 'old' and old_film(s.render.filepath, fr)
        f0 += sh.n
    print('DONE', done, 'frames', round(time.time() - t0), 's; sequence length', f0 - 1)
def old_film(path, fr):
    """Old home movie: sepia, grain, flicker, scratches, dark round edges, rounded gate. Works on the saved picture."""
    import numpy as np
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); R = np.random.default_rng(fr); g = a[..., :3] @ np.array([.3, .59, .11], 'f'); g = np.clip(g * 1.25, 0, 1) ** .9; g = np.clip((g - .5) * 1.1 + .53, 0, 1) * (1 + .05 * math.sin(fr * 1.7) + R.uniform(-.03, .03))
    n = R.normal(0, .026, (h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w]; y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; v = np.clip(1.25 - .75 * (x * x * .8 + y * y * .8) ** 1.3, 0, 1); g = (g + n) * v
    for _ in range(R.integers(0, 3)): c = R.integers(0, w - 2); g[:, c:c + max(1, w // 900)] += .22
    e = np.maximum(np.abs(x) - .9, 0) ** 2 / .0064 + np.maximum(np.abs(y) - .86, 0) ** 2 / .0144; g = np.clip(g, 0, 1) * (e < 1); a[..., :3] = np.stack([g ** .82 * 1.0, g ** .98 * .84, g ** 1.2 * .58], -1); im.pixels.foreach_set(np.clip(a, 0, 1).ravel()); im.save(); bpy.data.images.remove(im)
def clear_set():
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' or o.name.startswith(('Set', 'Prop')): bpy.data.objects.remove(o)
def local(h, at, yaw, w):
    """World point -> the actor's own coordinates, for hands that touch things (use with spaceR='root')."""
    a = math.radians(-yaw); d = V(w) - V(at); k = h.arm.scale[0]; return V((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z)) / k
def blink(t, seed=0): return max(0, 1 - abs(((t + seed * 1.37) % 3.1) - .1) / .09)
def stand(h, t, at, yaw=0, look=0, nod=0, face=None, sway=1, **over):
    """Relaxed standing: breathing, small weight shifts, blinking. look turns the head (degrees), nod tips it."""
    sd = sum(map(ord, h.name)) % 7; b = math.sin(t * 2.1 + sd) * sway; w = math.sin(t * .8 + sd) * sway; q = dict(hips=(.05 * w, 0, -.04 + .008 * b), pelvis=(0, 0, 2 * w), spine=(1 + .6 * b, 0, 0), chest=(1 + .8 * b, 0, -2 * w), head=(nod + b * .8, 1.5 * w, look), curl=.3,
        armL=((1.12, -.22, 2.5), (.6, 1, 0)), armR=((-1.12, -.22, 2.5), (-.6, 1, 0)), legL=((.62, -.02, .46), (.25, -1, 0), (0, 0, 10)), legR=((-.62, .04, .46), (-.25, -1, 0), (0, 0, -10)))
    q.update(over); f = {'Blink': blink(t, sd), 'BrowUp': .15, **(face or {})}; h.on = True
    if h.talk: f = {k: v for k, v in f.items() if not k.startswith('Mouth')}; f.update(h.talk)
    q['face'] = f; h.ns['apply'](q); h.arm.location = at; h.arm.rotation_mode = 'XYZ'; h.arm.rotation_euler = (0, 0, math.radians(yaw))
def put(h, clip, q, at=(0, 0, 0), yaw=0, tilt=(0, 0, 0), face=None, **over):
    """Places an actor for this frame: clip pose at q, world position, yaw, object tilt (degrees), extra face weights."""
    h.on = True; p = h.clips[clip][0](q); p.update(over); p['yaw'] = 0; f = {**p.get('face', {}), **(face or {})}
    if h.talk: f = {k: v for k, v in f.items() if not k.startswith('Mouth')}; f.update(h.talk)
    p['face'] = f; h.ns['apply'](p); h.arm.location = at; h.arm.rotation_mode = 'XYZ'; h.arm.rotation_euler = Euler([math.radians(x) for x in (tilt[0], tilt[1], tilt[2] + yaw)])
if __name__ == '__main__': sys.modules['film'] = sys.modules['__main__']; main()
