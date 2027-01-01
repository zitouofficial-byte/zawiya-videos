"""Voice + quiet sound effects for things we can see (no music). usage: kedba_sound.py VOICE OUT.wav   (needs ffmpeg or imageio-ffmpeg)"""
import sys, subprocess, wave, shutil, numpy as np
SR, DUR = 48000, 30.0; rng = np.random.default_rng(3)
ff = shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe()
voice = np.frombuffer(subprocess.run([ff,'-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout, np.float32).astype(float)
N = int(SR*DUR); V = np.zeros(N); V[:min(N, len(voice))] = voice[:N]; FX = np.zeros(N)
T = lambda d: np.arange(int(SR*d))/SR
def lp(x, fc): k = max(1, int(SR/fc/2)); return np.convolve(x, np.ones(k)/k, 'same')
def put(t, x, g): i = int(t*SR); x = x/max(1e-9, abs(x).max())*g; n = min(len(x), N-i); FX[i:i+n] += x[:n]
def sweep(f0, f1, d, c=1.): t = T(d); f = f0*(f1/f0)**((t/d)**c); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(t/d,0,1))**.5
def pop(f=520): t = T(.11); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*38)
def shrink(): d = .42; return sweep(1250, 210, d, .8)+.35*sweep(2500, 420, d, .8)+.25*lp(rng.normal(size=int(SR*d)), 2500)*np.sin(np.pi*T(d)/d)
def thud(f=85): t = T(.22); return np.sin(2*np.pi*f*t*(1-.6*t))*np.exp(-t*22)+.25*lp(rng.normal(size=len(t)), 700)*np.exp(-t*50)
def clink(f=2300): t = T(.5); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for a, r, k in ((1,1,11),(.6,1.53,15),(.4,2.41,22),(.25,3.3,30)))
def page(): t = T(.28); return (rng.normal(size=len(t))-lp(rng.normal(size=len(t)),1500))*np.exp(-((t-.11)/.06)**2)
def creak(): t = T(.75); f = 190+110*np.sin(2*np.pi*.9*t); p = np.cumsum(f)/SR; return lp(((p % 1) < .12).astype(float)-.12, 2600)*np.sin(np.pi*t/.75)*(1+.5*np.sin(2*np.pi*17*t))
def tick(): t = T(.05); return np.sin(2*np.pi*1900*t)*np.exp(-t*130)
for i, t in enumerate((1.67, 1.97, 2.27)): put(t, pop(430+150*i), .5)
put(4.72, page(), .35)
for t, land in ((8.0, 8.3), (11.45, 11.75), (17.1, None)): put(t, shrink(), .7); land and put(land, thud(), .5)
for t, f, g in ((13.92,2100,.55),(14.0,2750,.4),(14.11,1750,.35),(14.27,3100,.22)): put(t, clink(f), g)
put(17.95, clink(3000), .22)
for t in (20.77, 21.03, 21.29): put(t, thud(150), .18)
put(24.55, creak(), .5)
for t in (25.1, 25.42, 25.72): put(t, thud(70), .55)
put(26.5, sweep(300, 700, .22), .22); put(28.28, thud(130), .5)
for t in (28.9, 29.2, 29.56): put(t, tick(), .3)
act = np.abs(V) > .03; rms = np.sqrt((V[act]**2).mean()); V *= .16/rms           # steady voice level
FX *= .16*np.abs(V).max()/.7                                                     # loudest effect well under half the voice level
M = V+FX; M = np.tanh(M*1.05)/np.tanh(1.05) if abs(M).max() > .97 else M; M *= min(1, .95/abs(M).max())
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M*32767).astype('<i2').tobytes()); w.close()
db = lambda x: round(20*np.log10(x+1e-9), 1); loud = lambda x: np.sqrt(np.convolve(x**2, np.ones(SR//10)/(SR//10), 'same')).max()
print('voice peak', db(abs(V).max()), 'fx peak', db(abs(FX).max()), 'loudest 100ms: voice', db(loud(V)), 'fx', db(loud(FX)), 'mix peak', db(abs(M).max()))
