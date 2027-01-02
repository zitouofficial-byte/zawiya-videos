"""Sound of video 2: voice + quiet effects (no music yet). usage: sound_ghedda.py edit.wav OUT.wav [seconds]   (numpy, soundfile)"""
import sys, os, json, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); V, SR = sf.read(sys.argv[1]); rng = np.random.default_rng(3)
if len(sys.argv) > 3: V = V[:int(float(sys.argv[3])*SR)]
FX = np.zeros(len(V)); TL = json.load(open(os.path.join(H, '..', '02-ghedda', 'timing.json'), encoding='utf8')); CUES = json.load(open(os.path.join(H, '..', '02-ghedda', 'cues.json')))
T = lambda d: np.arange(int(SR*d))/SR
def lp(x, fc): k = max(1, int(SR/fc/2)); return np.convolve(x, np.ones(k)/k, 'same')
def put(t, x, g):
    i = int(t*SR)
    if 0 <= i < len(FX): x = x/max(1e-9, abs(x).max())*g; n = min(len(x), len(FX)-i); FX[i:i+n] += x[:n]
def sweep(f0, f1, d, c=1.): t = T(d); f = f0*(f1/f0)**((t/d)**c); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(t/d, 0, 1))**.5
def clock(): t = T(.5); return np.sin(2*np.pi*1850*t)*np.exp(-t*95)+.8*np.sin(2*np.pi*410*t)*np.exp(-t*30)+.35*np.sin(2*np.pi*205*t)*np.exp(-t*9)
def tick(): t = T(.05); return np.sin(2*np.pi*1900*t)*np.exp(-t*130)
def pop(): t = T(.16); return np.sin(2*np.pi*(260*t+700*t*t))*np.exp(-t*22)
def whoosh(d=.45): return lp(rng.normal(size=int(SR*d)), 1500)*np.sin(np.pi*T(d)/d)**2
def rise(): return sweep(240, 900, .5, .9)
def fall(): return sweep(420, 70, .9, .8)
def thud(): t = T(.22); return np.sin(2*np.pi*85*t*(1-.6*t))*np.exp(-t*22)+.25*lp(rng.normal(size=len(t)), 700)*np.exp(-t*50)
KIND = dict(tick=(tick, .35), pop=(pop, .75), whoosh=(whoosh, .5), rise=(rise, .4), fall=(fall, .5), thud=(thud, .6), clock=(clock, 1.))
for l in TL:
    for t in l['ticks']: put(t, clock(), 1.)
for t, k in CUES: f, g = KIND[k]; put(t, f(), g)
act = np.abs(V) > .03; V = V*(.16/np.sqrt((V[act]**2).mean())); FX *= .42*np.percentile(np.abs(V), 99.9)  # loudest effect under half of the voice
M = V+FX; M *= min(1, .95/abs(M).max()); sf.write(sys.argv[2], M, SR); print('voice peak %.2f, effects peak %.2f, mix peak %.2f' % (abs(V).max(), abs(FX).max(), abs(M).max()))
