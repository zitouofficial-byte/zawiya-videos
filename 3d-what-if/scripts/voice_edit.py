"""Cuts the one-take voice at each line, stretches the silences the story asks for and leaves room for the clock ("تك").
usage: voice_edit.py voice.wav ALIGNED.json OUT.wav OUT_timing.json [cuts.json]   (cuts.json: {line number: where it starts}, set by hand)"""
import sys, re, json, numpy as np, soundfile as sf
src, al, out, tj = sys.argv[1:5]; OVR = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}; a, sr = sf.read(src); L = json.load(open(al)); SEC = {1: .45, 2: .9, 3: 1.6, 4: 2.5, 5: 4.5}; TICK = .75
tick = lambda t: re.fullmatch(r'(تك[،. ]*)+', t); H = sr//100
e = np.array([np.sqrt(np.mean(a[i:i+H]**2)) for i in range(0, len(a)-H, H)]); es = np.convolve(e, np.ones(7)/7, 'same')
S = [l for l in L if not tick(l['text'])]; assert all(l['start'] is not None for l in S), 'a line has no time: add its number to align.py'
cut = [0.]
for p, q in zip(S, S[1:]):  # quietest moment between two lines
    lo, hi = int((p['end']-.25)*100), int((q['start']+.3)*100); hi = max(hi, lo+30); k = lo+int(np.argmin(es[lo:hi])); cut.append(OVR.get(str(q['n']), k/100))
cut.append(len(a)/sr); piece = {l['n']: (cut[i], cut[i+1]) for i, l in enumerate(S)}
def sound(x, y):
    k = np.where(e[int(x*100):int(y*100)] > .012)[0]; return (x+k[0]/100-.04, x+k[-1]/100+.10) if len(k) else (x, y)
R, t, T, last = [], 0., [], .3
def sil(d):
    global t; n = int(d*sr); R.append(np.zeros(n)); t += n/sr
sil(.4)
for l in L:
    o = dict(n=l['n'], chapter=l['chapter'], text=l['text'], ticks=[])
    if tick(l['text']):
        o['start'] = round(t, 3); c = l['text'].count('تك')
        for i in range(c): o['ticks'].append(round(t+.1, 3)); sil(TICK if c == 1 else .28)
        o['end'] = round(t, 3)
    else:
        if re.match(r'تك[،.]', l['text']): o['ticks'].append(round(t+.1, 3)); sil(TICK)
        x, y = sound(*piece[l['n']]); x = max(0, x); w = a[int(x*sr):int(y*sr)].copy(); f = int(.008*sr); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f)
        o['start'] = round(t, 3); R.append(w); t += len(w)/sr; o['end'] = round(t, 3)
        if re.search(r'(?<!\w)تك\.$', l['text']): sil(.1); o['ticks'].append(round(t, 3)); sil(.35)
    sil(SEC[l['pause']]); T.append(o)
sf.write(out, np.concatenate(R), sr); json.dump(T, open(tj, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
short = [(l['n'], round(l['end']-l['start'], 2), l['text']) for l in T if not tick(l['text']) and l['end']-l['start'] < .05*len(l['text'])*.55]
print(len(T), 'lines', round(t, 1), 's; ticks', sum(len(l['ticks']) for l in T), '; suspiciously short:', short)
