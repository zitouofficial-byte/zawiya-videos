"""usage: look_sets.py OUTDIR NAME [W H samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zawi as z, cast as c, sets as s
out, n = sys.argv[1:3]; W, H, S = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (960, 540, 6)
z.setup(W, H, S); s.sky(); os.makedirs(out, exist_ok=True)
if n in ('home', 'shop', 'cafe', 'truck', 'vdoor'):
    s.street(); x = s.X[n if n != 'vdoor' else 'vault']; s.place(x); s.mood({'home': 'day', 'shop': 'evening', 'cafe': 'evening', 'truck': 'evening', 'vdoor': 'night'}[n])
    h = c.hero({'home': 12, 'shop': 29, 'cafe': 31, 'truck': 30, 'vdoor': 72}[n]); h.root.location = (x-.9, -.6, 0); h.expr('surprised'); h.pose(armL=(30, 30, 0), elbowL=60)
    if n == 'shop': k = c.shopkeeper(); k.root.location = (x+.4, 1.35+.55, .25); k.expr('proud')
    if n == 'home': k = c.simo(); k.root.location = (x+.9, -.6, 0); k.expr('happy')
    if n == 'cafe': s.chair(x+1, -.3, 20); s.table(x+.2, -.9); s.glass(x+.1, -1, .72, '#3A2018')
    z.cam((x, -8.2, 1.9), (x, 1, 1.9), 34)
elif n == 'roof':
    s.roof(); s.place(0); s.mood('night'); h = c.hero(12); h.root.location = (1.15, .5, 0); h.expr('happy'); k = c.grandpa(); k.root.location = (-1.25, .5, 0); _, j, t = s.kite(); j.location = (.8, 3, 4.6); z.cam((0, -7.6, 1.9), (0, 3, 2.7), 30)
elif n == 'vault':
    s.vault(); s.mood('vault'); h = c.hero(41); h.root.location = (0, -.2, 0); h.expr('scared'); _, r = s.rings(4)
    for i, o in enumerate(r): o.location = (0, 1.0, 1.9); o.scale = (1+i*.7,)*3
    z.cam((0, -7, 1.9), (0, 1, 2.0), 32)
else:
    s.bath(); s.mood('day'); h = c.hero(18); h.root.location = (-.3, .0, 0); h.expr('neutral'); b = s.toothbrush(); b.location = (1.3, 1.37, 1.76); z.cam((0, -5.4, 2.0), (0, 1, 1.9), 34)
z.render(f'{out}/{n}.png')
