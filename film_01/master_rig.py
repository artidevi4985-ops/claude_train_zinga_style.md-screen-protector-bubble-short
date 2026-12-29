"""FILM 01 master humanoid rig: loads the Kesariya build and adds lip-sync, animation helpers and DEF-/CTRL- names.

  import master_rig; hero = master_rig.load()          # inside a scene script
  blender --background --python master_rig.py -- --save rigs/master_rig.blend
"""
import bpy, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = next(p for p in (os.path.join(HERE, 'rig_kesariya.py'), os.path.join(HERE, '..', 'kesariya_rig', 'rig_kesariya.py')) if os.path.exists(p))
VISEMES = ('A', 'E', 'I', 'O', 'U', 'MBP', 'FV')
DEV = {'अ': 'A', 'आ': 'A', 'ा': 'A', 'इ': 'I', 'ई': 'I', 'ि': 'I', 'ी': 'I', 'उ': 'U', 'ऊ': 'U', 'ु': 'U', 'ू': 'U', 'ए': 'E', 'ऐ': 'E', 'े': 'E', 'ै': 'E', 'ओ': 'O', 'औ': 'O', 'ो': 'O', 'ौ': 'O',
       'म': 'MBP', 'ब': 'MBP', 'प': 'MBP', 'भ': 'MBP', 'फ': 'FV', 'व': 'FV'}
VOWEL_SIGNS = set('ािीुूेैोौ्')
def visemes_of(text):
    """Rough mouth shapes from Hindi or Roman text, one entry per beat; '' is a closed rest."""
    out, t = [], text.lower()
    for i, ch in enumerate(t):
        if ch in DEV: out.append(DEV[ch])
        elif '\u0915' <= ch <= '\u0939': out.append('E')
        elif ch in 'aeiou': out.append(ch.upper())
        elif ch in 'mbp': out.append('MBP')
        elif ch in 'fvw': out.append('FV')
        elif ch in ' ,.!?।': out.append('')
        if '\u0915' <= ch <= '\u0939' and (i + 1 == len(t) or t[i + 1] not in VOWEL_SIGNS) and i + 1 < len(t) and t[i + 1] not in ' ,.!?।': out.append('A')
    return [v for i, v in enumerate(out) if i == 0 or v != out[i - 1]]
class Hero:
    def __init__(s, ns): s.ns = ns; s.arm = ns['arm']; s.clips = {n: (fn, L) for n, fn, L, _ in ns['CLIPS']}
    def pose(s, clip, t, frame=None, **over):
        """One of the 9 actions at t (0..1). Override any channel, e.g. at=(1,0,0), yaw=30, face={...}."""
        p = {**s.clips[clip][0](t), **over}; s.ns['apply'](p, frame); return p
    def say(s, text, start, end, strength=.9):
        """Keys the lip-sync shape keys for a line between two frames."""
        v = visemes_of(text); step = (end - start) / max(1, len(v))
        for o in s.ns['FACE'][1:]:
            if not o.data.shape_keys: continue
            for name in VISEMES:
                b = o.data.shape_keys.key_blocks.get('Vis_' + name)
                if not b: continue
                b.value = 0; b.keyframe_insert('value', frame=start - 2); b.keyframe_insert('value', frame=end + 2)
                for i, q in enumerate(v): b.value = strength if q == name else 0; b.keyframe_insert('value', frame=start + (i + .5) * step)
        return v
    def ik(s, arms=0, legs=0):
        for k in 'LR': s.arm['IK_arm_' + k] = float(arms); s.arm['IK_leg_' + k] = float(legs)
        s.arm.update_tag()
    def standard_names(s):
        """Renames bones to DEF-/CTRL- for retargeting. Do this last: pose() needs the short names."""
        for b in s.arm.data.bones:
            if not re.match('DEF-|CTRL-', b.name): b.name = ('DEF-' if b.use_deform else 'CTRL-') + b.name
def load(engine='EEVEE', extra=(), stage=False, cfg=None):
    """Clears the file and builds the hero. stage=False removes the white studio, its lights, camera and label."""
    keep, sys.argv = sys.argv, ['rig', '--', '--engine', engine, '--out', bpy.app.tempdir or '.', *extra]
    try: ns = {'__name__': 'rig_kesariya', '__file__': SRC, 'CFG': cfg or {}}; old = set(bpy.data.objects) if (cfg or {}).get('keep') else set(); exec(compile(open(SRC, encoding='utf-8').read(), SRC, 'exec'), ns)
    finally: sys.argv = keep
    if not stage:
        for o in [o for o in bpy.data.objects if o not in old]:
            if o.type in ('LIGHT', 'CAMERA', 'FONT') or o.name.startswith('Stage_'): bpy.data.objects.remove(o)
    h = Hero(ns); h.arm.scale = [(cfg or {}).get('height', 1)] * 3; return h
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; h = load(); h.pose('A-Pose', 0); h.standard_names()
    out = os.path.abspath(a[a.index('--save') + 1] if '--save' in a else 'master_rig.blend'); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('saved', out)
