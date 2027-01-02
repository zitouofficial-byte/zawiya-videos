"""Cast of video 2 ("ghedda"): the hero at every age, mum, grandpa, Simo, the shopkeeper. All share Me's pose()/expr()."""
import bpy, math, zawi as z, me
from mathutils import Vector
from zawi import R, add, ball, flat, lathe, stroke, toon
T = toon
def az_el(az, el, k=0):
    """Point on the head, seen from the front: az/el in degrees, k = distance off the skin (share of the radius)."""
    a, e = R(az), R(el); q = 1+k; return (z.HX*q*math.sin(a)*math.cos(e), -z.HY*q*math.cos(a)*math.cos(e), z.HZ*q*math.sin(e))
def beard(h, col, length=.0, full=1):
    """Cartoon beard from ear to ear, open round the mouth. length = how far the chin hangs (head units)."""
    n, m, v = 56, 12, []; span = 78 if full else 30
    for i in range(n+1):
        az = -span+2*span*i/n; u = abs(az)/span; top = -32+34*max(0, u-.28)**.8/.72**.8 if full else -33; c = math.sqrt(max(0, 1-u*u))
        bot = top-4-(44*c if full else 34*c); bot -= 2.5*abs(math.sin(i*math.pi/5))*c
        for j in range(m+1):
            t = j/m; x, y, q = az_el(az, top+(bot-top)*t, -.02+(.05+.09*c)*math.sin(math.pi*t**.8)**.6)
            v.append((x*(1-.3*length*c*t), y, q-length*c**1.5*t**1.6))
    f = [(i*(m+1)+j, i*(m+1)+j+1, (i+1)*(m+1)+j+1, (i+1)*(m+1)+j) for i in range(n) for j in range(m)]
    return add('beard', v, f, T(col), parent=h.face, smooth=True, line=.018)
def moustache(h, col, w=.17, th=.034, droop=.05):
    for s in (-1, 1):
        P = []
        for i in range(13):
            t = i/12; x = s*(.008+w*t); q = -.098-droop*t**2; y = -z.HY*math.sqrt(1-(x/z.HX)**2-(q/z.HZ)**2)-.006; P.append((x, y, q))
        me.tube('mous', P, lambda t: th*(.55+.45*math.sin(math.pi*min(1, t*1.3+.15)))*(1-t**4)+.002, T(col), parent=h.face, line=.01, flatten=.7)
def fuzz(h, n=3):
    """The six proud hairs."""
    for s in (-1, 1):
        for i in range(n): x = s*(.03+.034*i); stroke('fz', [(x+s*.012*k, -.088-.016*k) for k in range(4)], .0075, flat('#4A4150'), h.face, .012)
def wrinkles(h, k=1):
    G = flat('#CFC3BD')
    for i in range(k+1): stroke('w', [(-.13+.026*j, .36+.06*i+.008*math.sin(j*1.3)) for j in range(11)], .008, G, h.face)
    for s in (-1, 1):
        stroke('bag', [(s*(.13+.014*j), -.085-.02*math.sin(math.pi*j/10)) for j in range(11)], .008, G, h.face)
        for a in (-1, 0, 1): stroke('crow', [(s*(.30+.012*j), .035+a*.007*j) for j in range(5)], .007, G, h.face)
class P(me.Me):
    """A person: colours, then extras. brows = (colour, thickness): always shown."""
    def __init__(s, height=1, cream=None, hair=None, brows=None, bend=0, trousers=None):
        keep = {k: getattr(me, k) for k in ('CREAM', 'CREAM2', 'FOLD', 'ACC', 'HAIRC', 'BLACK')}
        if cream: me.CREAM, me.CREAM2, me.FOLD, me.ACC = cream
        if hair: me.HAIRC = hair
        if trousers: me.BLACK = trousers
        s.brows = None; s.bend = bend; super().__init__(); s.height = height; s.root.scale = (height,)*3
        for k, v in keep.items(): setattr(me, k, v)
        s.col = z.COL
        if brows:
            for b in s.brow.values(): c = b.children[0]; c.data.materials[0] = flat(brows[0]); c.scale = (brows[1], brows[1], 1)
            s.brows = brows; s.expr('neutral')
        s.pose()
    def expr(s, name, f=None, look=(0, 0), lid=None):
        super().expr(name, f, look, lid)
        if s.brows:
            for b in s.brow.values(): b.location.z += .0; b.children[0].hide_render = False
    def pose(s, f=None, **p):
        if s.bend:
            c = p.get('chest', (0, 0, 0)); h = p.get('head', (0, 0, 0)); p = {**p, 'chest': (c[0]+s.bend, c[1], c[2]), 'head': (h[0]-s.bend*.75, h[1], h[2])}
        super().pose(f, **p)
    def bald(s):
        for o in list(s.tuft.children): bpy.data.objects.remove(o)
INK, GREY, SNOW = '#2A2230', '#8B8490', '#C9C5D6'
HEIGHT = {12: .80, 13: .825, 14: .85, 15: .88, 16: .90, 17: .92, 18: .95, 19: .97, 20: .98, 21: .99}
def hero(age):
    hc = INK if age < 38 else GREY if age < 58 else SNOW
    h = P(HEIGHT.get(age) or (1 if age < 60 else .95), hair=hc, brows=(hc, 1.0 if age < 50 else 1.7) if age >= 25 else None, bend=0 if age < 45 else 6 if age < 58 else 20)
    if age > 12: short_trousers(h)
    if 14 <= age < 20: fuzz(h)
    if age >= 25: beard(h, hc, .04 if age < 40 else .12 if age < 58 else .34); moustache(h, hc, .15 if age < 58 else .19)
    if age >= 48: wrinkles(h, 1 if age < 58 else 2)
    return h
def nologo(h):
    for o in [o for o in h.chest.children if o.name.split('.')[0] == 'logo']: bpy.data.objects.remove(o)
def short_trousers(h, up=.13):
    """He grew, the trousers did not: bare ankles."""
    for K in h.knee.values():
        for o in [o for o in K.children if o.name.split('.')[0] in ('cuffp', 'shin')]:
            if o.name.split('.')[0] == 'cuffp': o.location.z = up
            else: o.scale.z = .66
        z.COL = h.col; z.capsule('ankle', .07, .066, .33, T(me.WHITE), parent=K, line=.016)
def skirt(h, c, line=.02): return lathe('skirt', [(.05,-.86),(.43,-.86),(.42,-.8),(.35,-.3),(.3,0),(.05,.03)], T(c), sy=.8, parent=h.hips, line=line)
def slippers(h, c):
    for F in h.foot.values():
        for o in F.children:
            if o.name.split('.')[0] in ('stripe', 'lace', 'tab'): o.hide_render = True
            elif o.name.split('.')[0] in ('shoe', 'toe'): o.data.materials[0] = T(c)
def cap(h, c, band, top=40):
    """Flat knitted cap that follows the skull."""
    n, v = 48, []; ring = [(top-6, .03), (top-4, .07), (top+14, .085), (top+26, .09), (top+36, .05), (90, .03)]
    for el, k in ring: v += [az_el(360*i/n, el, k) for i in range(n)]
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(ring)-1) for i in range(n)]
    o = add('cap', v, f, T(c), parent=h.face, smooth=True, line=.02)
    w = []
    for i in range(n*2):
        a = 360*i/(n*2); w.append(az_el(a, top+1, .087))
    for el in (top+7,): w += [az_el(360*i/(n*2), el+(3 if i % 4 < 2 else 0), .096) for i in range(n*2)]
    N = n*2; add('band', w, [(i, (i+1) % N, N+(i+1) % N, N+i) for i in range(N)], T(band), parent=h.face, line=0); return o
def grandpa():
    h = P(.93, cream=('#A9774A', '#8A5D38', '#6E4828', '#E9D3A6'), brows=(SNOW, 2.0), bend=13); h.bald(); nologo(h)
    skirt(h, '#A9774A'); slippers(h, '#F2C230'); beard(h, SNOW, .24); moustache(h, SNOW, .2, .04); wrinkles(h, 2); cap(h, '#FBF6EA', '#1E7F86'); return h
def simo():
    h = P(.80, cream=('#3E9B62', '#2F7C4E', '#25633D', '#FFFFFF'), trousers='#2C4F93'); h.bald()
    import random; rnd = random.Random(5); pts = []
    for i in range(260):  # curls
        q = 1-2*(i+.5)/260; a = i*2.39996; r = math.sqrt(1-q*q); p = (r*math.cos(a), r*math.sin(a), q)
        if q > (.62 if p[1] < -.2 else .62-(p[1]+.2)*.75) and all(sum((m-n)**2 for m, n in zip(p, o)) > .075 for o in pts): pts.append(p)
    for p in pts: ball('curl', rnd.uniform(.11, .145), T('#6B3A22'), seg=16, parent=h.face, loc=(p[0]*z.HX*.97, p[1]*z.HY*.97, p[2]*z.HZ*1.0), line=.016)
    for sx in (-1, 1):
        for a, b in ((.27,-.06),(.32,-.09),(.36,-.055)): z.patch('fr', [(sx*a+.009*math.cos(t), b+.009*math.sin(t)) for t in [math.pi*i/5 for i in range(10)]], flat('#D9A58C'), h.face, off=.008, rings=1)
    return h
def shopkeeper():
    h = P(1.0, cream=('#4C7FB8', '#3A6799', '#2D5179', '#FFFFFF'), brows=(INK, 1.7)); h.bald(); nologo(h); moustache(h, INK, .23, .06, .07)
    lathe('apron', [(.05,-.5),(.33,-.5),(.33,-.44),(.3,-.1),(.05,-.08)], T('#F3EAD8'), sy=.84, parent=h.hips, line=.018); cap(h, '#3A6799', '#F2B632', 46); return h
def mum():
    m = P(1.0, cream=('#E9A3AD', '#D98896', '#B5606F', '#F4D9DC')); m.bald(); nologo(m); V = '#CC6F80'; n, r = 64, 24; v = []
    for j in range(r+1):
        for i in range(n):
            p = 2*math.pi*i/n; t = .74+(math.pi-.74)*j/r; g = .012 if j == 0 else 0
            v.append(((z.HX+.05+g)*math.sin(t)*math.cos(p), -(z.HY+.055+g)*math.cos(t), (z.HZ+.05+g)*math.sin(t)*math.sin(p)-.01))
    add('hijab', v, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(r) for i in range(n)], T(V), parent=m.face, smooth=True, line=.026)
    lathe('drape', [(.05,-.9),(.43,-.88),(.47,-.82),(.42,-.66),(.36,-.5),(.3,-.36),(.05,-.3)], T(V), sy=.8, parent=m.face, line=.026); skirt(m, '#34323E'); return m
