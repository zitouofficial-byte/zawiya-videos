"""Finds when each story line is spoken. usage: align.py story.txt WORDS.json... OUT.json   (WORDS: [[start, end, word], ...], in time order)
OUT: [{n, chapter, text, pause, start, end, score}]; a clock-only line has start = None."""
import sys, re, json, numpy as np
num = {'12':'اثناعشر','14':'اربعطاش','15':'خمسطاش','16':'سطاش','18':'تمنطاش','19':'تسعطاش','72':'تنينوسبعين','60':'ستين','13':'تلطاش','17':'سبعطاش','20':'عشرين','21':'واحدوعشرين','29':'تسعودوعشرين','30':'تلاتين','31':'واحدوتلاتين','40':'ربعين','50':'خمسين','10':'عشره','5':'خمسه','1':'واحد','%':'فالميه'}
def N(s):
    s = re.sub('[\u064b-\u0652]', '', s)
    for a, b in ('أا','إا','آا','ىي','ةه','ذد','ثت','ظض','صس','طت','ضد'): s = s.replace(a, b)
    return re.sub(r'[^\u0621-\u064a]', '', num.get(s.strip(' .،'), s))
story, words, out = sys.argv[1], sys.argv[2:-1], sys.argv[-1]
L, ch, n = [], 0, 0
for l in open(story, encoding='utf8').read().split('\n'):
    if l[:1] == '#': ch += 1
    elif l and l[0] != '>': n += 1; t, p = l.rsplit(' | ', 1); L.append(dict(n=n, chapter=ch, text=t, pause=int(p)))
W = [w for f in words for w in json.load(open(f))]
A = [(c, i) for i, l in enumerate(L) for c in N(re.sub(r'(?<!\w)تك(?!\w)', '', l['text']))]; B = [(c, j) for j, w in enumerate(W) for c in N(w[2])]
a = np.array([ord(x[0]) for x in A]); b = np.array([ord(x[0]) for x in B]); m = len(b)
D = np.zeros((len(a)+1, m+1), np.int32); D[0] = -np.arange(m+1); idx = np.arange(m+1)
for i in range(1, len(a)+1):  # global alignment, gaps cost 1, match +2, mismatch -1
    d = np.empty(m+1, np.int32); d[0] = -i; d[1:] = np.maximum(D[i-1, :-1]+np.where(b == a[i-1], 2, -1), D[i-1, 1:]-1)
    D[i] = np.maximum.accumulate(d+idx)-idx
i, j = len(a), m; hit = {}
while i and j:
    s = 2 if a[i-1] == b[j-1] else -1
    if D[i, j] == D[i-1, j-1]+s:
        if s == 2: hit.setdefault(A[i-1][1], []).append(B[j-1][1])
        i -= 1; j -= 1
    elif D[i, j] == D[i-1, j]-1: i -= 1
    else: j -= 1
size = {}
for _, k in A: size[k] = size.get(k, 0)+1
for k, l in enumerate(L):
    h = sorted(hit.get(k, [])); l['score'] = round(len(h)/size[k], 2) if k in size else None
    l['start'], l['end'] = (W[h[0]][0], W[h[-1]][1]) if h else (None, None); l['heard'] = ' '.join(W[q][2] for q in range(h[0], h[-1]+1)) if h else ''
json.dump(L, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
used = {q for h in hit.values() for q in h}; S = [l['score'] for l in L if l['score'] is not None]
print(len(S), 'spoken lines, median', np.median(S), '| below .7:', sum(s < .7 for s in S))
for l in L:
    if l['score'] is not None and l['score'] < .7: print(l['score'], l['n'], l['start'], l['text'], '||', l['heard'])
run = []
for q in range(len(W)+1):
    if q < len(W) and q not in used: run.append(q)
    else:
        if len(run) > 2: print('EXTRA', W[run[0]][0], ' '.join(W[x][2] for x in run))
        run = []
