"""Shared animation helpers: every frame is computed from its time, nothing is keyframed."""
import bpy, math, zawi as z
from zawi import R
ease = lambda t: max(0, min(1, t))**2*(3-2*max(0, min(1, t)))
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*t
DEF = dict(armL=(6,14,0), armR=(6,14,0), elbowL=16, elbowR=16, handL=(0,0,0), handR=(0,0,0), legL=(0,3), legR=(0,3), kneeL=0, kneeR=0, head=(0,0,0), chest=(0,0,0), hips=(0,0,0))
def at(keys, t, d0=.28):
    """keys: [(time, {pose})]; each pose is held, then eased into the next over at most d0 s."""
    ks = [(q, {**DEF, **p}) for q, p in keys]; p = ks[0][1]
    for (q0, p0), (q1, p1) in zip(ks, ks[1:]):
        d = min(d0, max(.01, q1-q0)); u = ease((t-(q1-d))/d); p = {k: lerp(p0[k], p1[k], u) for k in DEF} if t < q1 else p1
        if t < q1: break
    return p
def act(h, keys, t, exprs, look=(0, 0), alive=1):
    """Pose + face + breathing + blinking + swinging hair. exprs: [(time, name[, look])]"""
    p = at(keys, t); q = at(keys, t-.1); br = math.sin(t*5.2)*alive
    p['chest'] = (p['chest'][0]+1.2*br, p['chest'][1]+.8*alive*math.sin(t*2.3), p['chest'][2]); p['head'] = (p['head'][0]-.8*br, p['head'][1]+1.1*alive*math.sin(t*2.9), p['head'][2]); h.pose(**p)
    e = [x for x in exprs if x[0] <= t] or exprs[:1]; e = e[-1]; lk = e[2] if len(e) > 2 else look
    h.expr('closed' if ((t+1.2) % 2.7) < .09 and e[1] in ('neutral', 'happy', 'proud') else e[1], look=lk)
    lim = lambda v: max(-28, min(28, v)); h.sway(side=lim((q['head'][1]-p['head'][1])*1.6+(q['head'][2]-p['head'][2])*.9), fwd=lim((q['head'][0]-p['head'][0])*1.8))
def put(h, x, y, zz=0, turn=0, sc=1, sq=1, tilt=0):
    """sc is relative to the person's own height; sq = squash and stretch."""
    k = h.height*sc; h.root.location = (x, y, zz+.005); h.root.rotation_euler = (R(tilt), 0, R(turn)); h.root.scale = (k/math.sqrt(sq), k/math.sqrt(sq), k*sq)
def grow(t, t0):
    """Ageing pop: (jump, squash, done?) round time t0."""
    u = t-t0
    if u < -.18: return 0, 1
    if u < 0: return 0, 1-.16*ease((u+.18)/.18)
    if u < .26: return .22*math.sin(math.pi*u/.26), 1+.18*math.sin(math.pi*u/.26)
    w = u-.26; return 0, 1-.18*math.exp(-w*9)*math.cos(w*26)
def dolly(t, t0, t1, A, B, e=0): u = max(0, min(1, (t-t0)/(t1-t0))); u = ease(u) if e else u; z.cam(lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(float(A[2]), float(B[2]), u))
def flap(t, *spans):
    """Mouth open now? spans: (start, end) of speech."""
    return any(a < t < b and math.sin((t-a)*26) > -.25 for a, b in spans)
def walk(t, v=9, a=24):
    s = math.sin(t*v); c = math.cos(t*v); return dict(legL=(a*s, 3), legR=(-a*s, 3), kneeL=max(0, a*1.3*c), kneeR=max(0, -a*1.3*c), armL=(-a*s, 10, 0), armR=(a*s, 10, 0), hips=(0, 0, -.02+.03*abs(s)))
WAVE = lambda t, k='L': {'arm'+k: (20,135,0), 'elbow'+k: 35+28*math.sin(t*13)}
OPEN = dict(armL=(38,48,0), elbowL=95, armR=(38,48,0), elbowR=95); HEADHANDS = dict(armL=(45,62,0), elbowL=122, armR=(45,62,0), elbowR=122, head=(5,0,0))
PROUD = dict(armL=(25,70,0), elbowL=105, armR=(-22,40,0), elbowR=85, head=(-8,-5,0), chest=(-5,0,0)); SHRUG = dict(armL=(30,42,0), elbowL=78, armR=(30,42,0), elbowR=78, head=(-4,10,0))
