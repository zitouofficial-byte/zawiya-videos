"""Video 2: every time you say "tomorrow" you get a year older. Shots follow the recorded lines (02-ghedda/timing.json).
usage: ghedda.py OUTDIR START STEP [W H samples]   |   ghedda.py OUTDIR stills FIRST LAST I N [W H samples]   |   ghedda.py - length (also writes cues.json)"""
import sys, os, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, zawi as z, me, cast, sets, props
from anim import *
from zawi import R
TL = {l['n']: l for l in json.load(open(os.path.join(HERE, '..', '02-ghedda', 'timing.json'), encoding='utf8'))}; A = lambda n: TL[n]['start']; B = lambda n: TL[n]['end']
FPS = int(os.environ.get('FPS', 30)); a = sys.argv; out = a[1]; mode = a[2]; stills = mode == 'stills'; k0 = 7 if stills else 4
W, H, S = [int(x) for x in a[k0:k0+3]] if len(a) >= k0+3 else (640, 360, 6)
# ---- everything is built the first time a shot needs it
G = {}
def get(name):
    if name in G: return G[name]
    if name[:4] == 'hero': o = cast.hero(int(name[4:].rstrip('b'))); c = o.col
    elif name in ('mum', 'grandpa', 'simo', 'shopkeeper'): o = getattr(cast, name)(); c = o.col
    elif name == 'room': z.room(); o = c = z.COL
    elif name in ('street', 'roof', 'vault', 'bath'): o = c = getattr(sets, name)()
    elif name == 'mess': o = c = props.mess()
    elif name == 'door': c, o = props.homedoor()
    elif name == 'clock': o = props.Clock(); c = o.col
    elif name == 'bigclock': o = props.Clock(0, 0, 0, 1); c = o.col
    G[name] = o; o_col[name] = c; return o
o_col = {}
def show(*n):
    r = [get(x) for x in n]
    for k, c in o_col.items(): c.hide_render = k not in n
    return r if len(r) > 1 else r[0]
SHOTS = []
def shot(t0, still=None):
    """Registers a shot that starts at t0 and lasts until the next one."""
    def deco(f): SHOTS.append([t0, f, still]); return f
    return deco
CUES = []  # (time, sound effect)
AGES = []  # (time, age, shown?) for the counter
def age(t): return [x for x in AGES if x[0] <= t][-1]
sys.modules['ghedda'] = sys.modules[__name__]
import ghedda_shots, ghedda_ch2 as last  # noqa: fill SHOTS, AGES and CUES
SHOTS.sort(key=lambda s: s[0]); AGES.sort(); END = last.END; CUES.sort()
def frame(t):
    i = [k for k, x in enumerate(SHOTS) if x[0] <= t+1e-6][-1]; t1 = SHOTS[i+1][0] if i+1 < len(SHOTS) else END
    sets.mood('evening'); SHOTS[i][1](t, SHOTS[i][0], t1); q = age(t); BADGE.set(q[1], t-q[0], bpy.context.scene.camera.data.lens, q[2])
if __name__ == '__main__':
    if mode == 'length': print(len(SHOTS), 'shots', round(END, 2), 's', math.ceil(END*FPS), 'frames'); json.dump([[round(t, 2), k] for t, k in CUES], open(os.path.join(HERE, '..', '02-ghedda', 'cues.json'), 'w')); sys.exit()
    sc = z.setup(W, H, S); sc.render.fps = FPS; sc.camera.data.clip_start = .01; sets.sky(); BADGE = props.Badge(sorted({x[1] for x in AGES})); os.makedirs(out, exist_ok=True)
    if stills:
        L = [(i, s[2] or (s[0]+(SHOTS[i+1][0] if i+1 < len(SHOTS) else END))/2) for i, s in enumerate(SHOTS)]; f, l, i, n = map(int, a[3:7]); todo = [(f'{out}/s{k+1:03d}.png', t) for k, t in L if f <= k+1 <= l][i::n]
    else: todo = [(f'{out}/{f:05d}.png' if 0 else f'{out}/{f:04d}.png', (f-1)/FPS) for f in range(int(mode), math.ceil(END*FPS)+1, int(a[3]))]
    for p, t in [q for q in todo if not os.path.exists(q[0])][:int(os.environ.get('CHUNK', 0) or 10**9)]: frame(t); z.render(p); print('FRAME', p, flush=True)
