"""Builds ai_studio.html from story.txt: the style text and the whole story (and two halves as a fallback), each with a copy button, for Google AI Studio (Audio).
The clock ("تك") and the long silences are left out: they are added in the edit."""
import re, os, html, json
D = os.path.dirname(os.path.abspath(__file__))
STYLE = """Speak in Moroccan Darija, with a natural Casablanca accent. This is NOT Modern Standard Arabic: never read it like the news, never add grammatical endings (no tanwin). The word غدا is said "ghedda" and دابا is said "daba", both ending in a clean open "a", with no "n" after it.
You are a young Moroccan man, a funny and warm storyteller, telling a crazy story to a close friend. Talk like real life: relaxed, lively, close to the microphone.
Pace: medium, very clear, every word easy to understand. Leave a short breath after each sentence.
Mood: playful and surprised in the funny moments, a bit worried when he grows older, soft and slow in the sad moments with the grandfather, excited in the race against the clock.
When a character speaks (after كتقول or كيقول), change the tone a little: the mother is strict, the grandfather is slow and tender, the friend Simo is a cheerful child. Keep the same voice.
Read exactly the words written. Do not add, translate or skip anything."""
ch = []
for l in open(D+'/story.txt', encoding='utf8').read().split('\n'):
    if l[:1] == '#': ch.append([l[2:], []])
    elif l and l[0] != '>':
        t, p = l.rsplit(' | ', 1); t = re.sub(r'(?<!\w)تك(?!\w)[،.]?\s*', '', t).strip()
        if t: ch[-1][1].append((t, int(p)))
wc = lambda c: sum(len(t.split()) for t, _ in c[1])
def text(p):
    ls = [x for c in p for x in c[1]]
    return '\n'.join(t+(' <short pause>' if s >= 3 and i < len(ls)-1 else '') for i, (t, s) in enumerate(ls))
def card(n, title, sub, body, d):
    return f'<section><div class="h"><div><h2>{title}</h2><p>{sub}</p></div><button data-n="{n}">Copier</button></div><pre id="t{n}" dir="{d}">{html.escape(body)}</pre></section>'
tot = sum(map(wc, ch)); cut, acc = 0, 0
while acc < tot/2: acc += wc(ch[cut]); cut += 1
out = card(0, '1. Style', 'À coller dans le bouton Style.', STYLE, 'ltr')+card(1, '2. Script complet', f'{tot} mots, en une seule fois. Nom du fichier : voix', text(ch), 'rtl')
out += '<h1 class="s">Seulement si le script complet est refusé ou coupé</h1>'
for i, p in enumerate((ch[:cut], ch[cut:]), 2): out += card(i, f'Moitié {i-1}', f'{sum(map(wc, p))} mots. Nom du fichier : voix{i-1}', text(p), 'rtl'); print(i-1, sum(map(wc, p)), 'words', [c[0] for c in p])
open(D+'/ai_studio.html', 'w', encoding='utf8').write('''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ghedda: textes pour AI Studio</title><style>
:root{--bg:#f6f1ea;--fg:#2b2024;--card:#fff;--line:#dccfc4;--ac:#7a4a52;--mut:#6f6064}
@media(prefers-color-scheme:dark){:root{--bg:#1d1719;--fg:#f2e9e4;--card:#282022;--line:#43363a;--ac:#d99aa5;--mut:#b5a5a8}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}main{max-width:760px;margin:auto;padding:28px 16px 60px}
h1{font-size:26px;margin:0 0 20px}.s{font-size:18px;margin:36px 0 14px;color:var(--mut)}section{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:0 0 16px;padding:16px}
.h{display:flex;justify-content:space-between;gap:12px;align-items:center}h2{font-size:18px;margin:0}p{margin:2px 0 0;color:var(--mut);font-size:14px}
button{font:600 15px system-ui;padding:10px 18px;border:0;border-radius:8px;background:var(--ac);color:var(--bg);cursor:pointer;min-width:104px}
pre{white-space:pre-wrap;font:17px/1.8 system-ui,sans-serif;max-height:230px;overflow:auto;margin:14px 0 0}</style></head><body><main><h1>Ghedda: textes pour AI Studio</h1>'''+out+'''</main><script>
document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{const e=document.getElementById('t'+b.dataset.n),t=e.textContent;let ok=true;
try{await navigator.clipboard.writeText(t)}catch(_){const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();ok=document.execCommand('copy');a.remove()}
if(!ok){getSelection().selectAllChildren(e)}b.textContent=ok?'Copié ✓':'Cmd + C';})</script></body></html>''')
