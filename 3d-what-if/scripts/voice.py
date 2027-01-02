"""Reads a story.txt aloud in a cloned voice, offline on the CPU, one file per line so it can stop and resume.
Model: Jip7e/habibi-tts-doda-darija (Moroccan Darija, fine-tuned from SWivid/Habibi-TTS, whose card says CC BY-NC-SA 4.0: non-commercial).
usage: voice.py story.txt OUTDIR MODELDIR REF.wav "words of REF" CHAPTERS(1-3|all) [WORKER OF]   |   voice.py join story.txt OUTDIR CHAPTERS out.wav"""
import sys, os, re, numpy as np, soundfile as sf
SEC = {1: .45, 2: 1, 3: 2, 4: 3, 5: 4}; SR = 24000
def lines(p, ch):
    a, b = (1, 999) if ch == 'all' else (list(map(int, ch.split('-')))*2)[:2]; c = n = 0
    for l in open(p, encoding='utf8').read().split('\n'):
        if l[:1] == '#': c += 1
        elif l and l[0] != '>':
            n += 1; t, s = l.rsplit(' | ', 1)
            if a <= c <= b: yield n, t, SEC[int(s)]
def clean(t): return re.sub(r'\s+', ' ', t.replace('"', '').replace('...', '،')).strip()
tick = lambda t: re.fullmatch(r'(تك[،. ]*)+', t)  # the clock is a sound effect, not a word
def trim(w, th=.012):
    k = np.where(np.abs(w) > th)[0]
    return w[max(0, k[0]-int(.03*SR)):k[-1]+int(.09*SR)] if len(k) else w
if sys.argv[1] == 'join':
    _, _, story, out, ch, dst = sys.argv; r = [np.zeros(int(.3*SR))]
    for n, t, s in lines(story, ch):
        if tick(t): r.append(np.zeros(int((.5+s)*SR))); continue
        w = trim(sf.read(f'{out}/{n:03d}.wav')[0]); w = w*(.09/max(1e-4, np.sqrt(np.mean(w**2)))); w = np.clip(w, -.95, .95)
        f = int(.012*SR); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f); r += [w, np.zeros(int(s*SR))]
    w = np.concatenate(r); sf.write(dst, w, SR); print(round(len(w)/SR, 1), 's')
else:
    story, out, md, ref, rt, ch = sys.argv[1:7]; k, of = map(int, sys.argv[7:9]) if len(sys.argv) > 8 else (0, 1)
    import torch; torch.set_num_threads(max(1, os.cpu_count()//of))
    from f5_tts.infer.utils_infer import load_model, load_vocoder, infer_process
    from f5_tts.model import DiT
    DEV = os.environ.get('DEVICE') or ('mps' if torch.backends.mps.is_available() else 'cpu'); print('device', DEV, flush=True)
    m = load_model(DiT, dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4), md+'/m/model.safetensors', vocab_file=md+'/m/vocab.txt', device=DEV)
    v = load_vocoder('vocos', is_local=True, local_path=md+'/voc', device=DEV); os.makedirs(out, exist_ok=True)
    for i, (n, t, s) in enumerate(lines(story, ch)):
        p = f'{out}/{n:03d}.wav'
        if i % of != k or tick(t) or os.path.exists(p): continue
        torch.manual_seed(n); w, sr, _ = infer_process(ref, rt, clean(t), m, v, nfe_step=16, device=DEV, show_info=lambda *a: None)
        sf.write(p+'.tmp', w, sr, format='WAV'); os.rename(p+'.tmp', p); print('LINE', n, flush=True)
