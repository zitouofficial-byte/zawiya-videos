"""usage: look_cast.py OUT.png ages|family|faces [W H samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zawi as z, cast as c
out, what = sys.argv[1:3]; W, H, S = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (1280, 480, 6)
z.setup(W, H, S); ex = ('neutral',)*9
if what == 'family': L = [c.hero(12), c.mum(), c.grandpa(), c.simo(), c.shopkeeper()]; ex = ('happy', 'neutral', 'neutral', 'happy', 'proud')
elif what == 'faces': L = [c.hero(30), c.hero(72), c.grandpa()]; ex = ('surprised', 'sad', 'happy')
else: L = [c.hero(a) for a in (12, 16, 19, 29, 41, 52, 72)]; ex = ('happy', 'proud', 'scared', 'surprised', 'neutral', 'sad', 'sad')
n = len(L); D = 1.35
for i, h in enumerate(L): h.root.location = ((i-(n-1)/2)*D, 0, 0); h.pose(armL=(8, 20, 0), armR=(8, 20, 0)); h.expr(ex[i])
z.new_col('bg'); z.decals('bg', [z.rect(-15, -9, 30, 20)], z.flat('#E8B9A0'), loc=(0, 6, 0)); z.decals('fl', [z.rect(-15, -9, 30, 14)], z.toon('#C98B52'), 'xy')
w = n*D*(1.04 if what != 'family' else 1.2); zc = 1.95 if what == 'faces' else 1.32; d = 14
z.cam((0, -d, zc+.25), (0, 0, zc), 36*d/w); z.render(out)
