"""Builds the three script files from story.txt ('#' chapter, '>' picture only, 'line | pause seconds')."""
import os, re
D = os.path.dirname(os.path.abspath(__file__)); P = {1: 'وقفة قصيرة', 2: 'ثانية', 3: 'ثانيتين', 4: 'تلاتة ديال الثواني', 5: 'ربعة ديال الثواني'}; SEC = {1: .45, 2: 1, 3: 2, 4: 3, 5: 4}
say, rec, voice, n, words, gap = [], [], [], 0, 0, 0
rec.append('# كل مرة كتقول "غدا"، كيزيد عام فعمرك: ورقة التسجيل\n\n- قرا غير السطور اللي فيها **سجل**.\n- كلشي اللي فيه *ما تسجلش* غير للصورة. حتى العناوين والوقفات ما كيتسجلوش.\n- سجل كل جزء بوحدو فملف. إلا غلطتي، عاود غير داك السطر وكمل.\n- **"تك"** ديال المكانة: قولها بصوت قصير وناشف.\n')
for l in open(D+'/story.txt', encoding='utf8').read().split('\n'):
    if not l: continue
    if l[0] == '#':
        n += 1; rec.append(f'\n## {l[2:]} (ما تسجلش العنوان)\n\n| | الكلام | الوقفة (ما تسجلهاش) |\n|---|---|---|'); say.append(''); voice.append('')
    elif l[0] == '>': rec.append(f'| *ما تسجلش* | {l[2:]} | |')
    else:
        t, p = l.rsplit(' | ', 1); p = int(p); rec.append(f'| **سجل** | {t} | {P[p]} |'); say.append(t)
        voice.append(t+{1: ' [short pause]', 2: ' [pause]'}.get(p, ' [long pause]')); words += len(re.findall(r'[\u0621-\u064A]+', t)); gap += SEC[p]
for f, x in (('script.txt', say), ('script_recording.md', rec), ('script_for_voice.txt', voice)): open(f'{D}/{f}', 'w', encoding='utf8').write('\n'.join(x).strip()+'\n')
print('chapters', n, 'lines', len([x for x in say if x]), 'words', words, 'pauses', round(gap), 's')
