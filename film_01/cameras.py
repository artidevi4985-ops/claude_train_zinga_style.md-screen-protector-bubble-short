"""FILM 01: camera presets A-D. All of them write ordinary keyframes, so any shot can be adjusted by hand afterwards."""
import bpy, math
from mathutils import Vector as V, noise
def camera(lens=40):
    s = bpy.context.scene; c = s.camera
    if not c: c = bpy.data.objects.new('Film_Cam', bpy.data.cameras.new('Film_Cam')); s.collection.objects.link(c); s.camera = c
    c.data.lens = lens; return c
def look(c, pos, aim, frame=None, roll=0):
    c.rotation_mode = 'QUATERNION'; c.location = pos; q = (V(aim) - V(pos)).to_track_quat('-Z', 'Y')
    if roll: from mathutils import Quaternion; q = q @ Quaternion((0, 0, 1), math.radians(roll))
    if frame is not None and frame > bpy.context.scene.frame_start and q.dot(c.rotation_quaternion) < 0: q.negate()
    c.rotation_quaternion = q
    if frame is not None: c.keyframe_insert('location', frame=frame); c.keyframe_insert('rotation_quaternion', frame=frame)
def shake(hits, amp=.35, decay=5, fps=24):
    """Preset A: returns f(frame) -> (x, y) offset; hits are the collision frames."""
    def f(fr): a = sum(amp * math.exp(-decay * (fr - h) / fps) for h in hits if fr >= h); return V((noise.noise(V((fr * .9, 1.3, 0))) * a * 2, noise.noise(V((7.1, fr * .9, 0))) * a * 2))
    return f
def with_shake(pos, aim, off): d = (V(aim) - V(pos)).normalized(); r = d.cross(V((0, 0, 1))).normalized(); u = r.cross(d); o = r * off.x + u * off.y; return V(pos) + o, V(aim) + o * .6
def combat_orbit(f0, f1, centre=(0, 0, 3), radius=13, height=3.6, start=-125, sweep=180, lens=35, hits=()):
    """Preset B: wide orbit round the centre of mass; add hits for impact shake on top."""
    c = camera(lens); c.data.dof.use_dof = False; s = shake(hits)
    for f in range(f0, f1 + 1): t = (f - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t); a = math.radians(start + sweep * t); look(c, *with_shake(V(centre) + V((radius * math.cos(a), radius * math.sin(a), height - centre[2] + .6 * math.sin(math.pi * t))), centre, s(f)), f)
def close_up(f0, f1, head_at, side=.35, dist=9.5, push=.8, fstop=1.4):
    """Preset C: 85 mm portrait; head_at(frame) gives the head centre, focus follows it."""
    c = camera(85); c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    for f in range(f0, f1 + 1): h = V(head_at(f)); t = (f - f0) / max(1, f1 - f0); d = dist - push * t; p = h + V((d * math.sin(side), -d * math.cos(side), .1)); look(c, p, h, f); c.data.dof.focus_distance = (p - h).length - .8; c.data.dof.keyframe_insert('focus_distance', frame=f)
def impact_time(n, hit, slow=.2, ramp=3, hold=10):
    """Preset D, time: list of n source times (frames); motion runs at `slow` speed for `hold` frames after `hit`."""
    t, out = 0., []
    for f in range(n): out.append(t); k = min(1, max(0, (f - hit + ramp) / ramp)) * min(1, max(0, (hit + hold + ramp - f) / ramp)); t += 1 + (slow - 1) * k
    return out
def impact_punch(f0, f1, hit, pos, aim, lens=40, punch=1.75, hold=10):
    """Preset D, camera: fast zoom onto the contact point, held through the slow part, with shake."""
    c = camera(lens); c.data.dof.use_dof = False; s = shake([hit], .28)
    for f in range(f0, f1 + 1): k = max(0, min(1, (f - hit + 2) / 3)); r = max(0, min(1, (f - hit - hold) / 8)); k = k * k * (3 - 2 * k) * (1 - r * r * (3 - 2 * r)); look(c, *with_shake(pos, aim, s(f)), f, 5 * k); c.data.lens = lens * (1 + (punch - 1) * k); c.data.keyframe_insert('lens', frame=f)
