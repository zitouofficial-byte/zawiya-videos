"""Video 1: every lie makes you smaller. Every frame is computed from its time, so any frame can be rendered alone.
usage: kedba.py OUTDIR START STEP [W H samples]   |   kedba.py OUTDIR stills I N [W H samples]"""
import sys, os, math, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, zawi as z, me
from zawi import R, add, ball, box, capsule, decals, flat, lathe, rect, toon
from mathutils import Vector
FPS, END = 30, 900
a = sys.argv; out = a[1]; stills = a[2] == 'stills'; W, H, S = [int(x) for x in a[-3:]] if len(a) >= (8 if stills else 7) else (640, 360, 6)
s = z.setup(W, H, S); s.render.fps = FPS; s.camera.data.clip_start = .01; z.room(); POT = [o for o in z.COL.objects if o.name.split('.')[0] in ('pot', 'spout')]

class Mum(me.Me):
    def __init__(m):
        keep = {k: getattr(me, k) for k in ('CREAM', 'CREAM2', 'FOLD', 'ACC')}
        me.CREAM, me.CREAM2, me.FOLD, me.ACC = '#E9A3AD', '#D98896', '#B5606F', '#F4D9DC'
        super().__init__()
        for k, v in keep.items(): setattr(me, k, v)
        for o in list(m.tuft.children): bpy.data.objects.remove(o)
        V = '#CC6F80'; n, r = 64, 24; v, f = [], []  # rings around the -Y axis, from the face opening to the back of the head
        for j in range(r+1):
            for i in range(n):
                p = 2*math.pi*i/n; t = .74+(math.pi-.74)*j/r; g = .012 if j == 0 else 0
                v.append(((z.HX+.05+g)*math.sin(t)*math.cos(p), -(z.HY+.055+g)*math.cos(t), (z.HZ+.05+g)*math.sin(t)*math.sin(p)-.01))
        f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(r) for i in range(n)]
        h = add('hijab', v, f, toon(V), parent=m.face, smooth=True, line=.026)
        lathe('drape', [(.05,-.9),(.43,-.88),(.47,-.82),(.42,-.66),(.36,-.5),(.3,-.36),(.05,-.3)], toon(V), sy=.8, parent=m.face, line=.026)
        lathe('skirt', [(.05,-.86),(.43,-.86),(.42,-.8),(.33,-.3),(.26,0),(.05,.03)], toon('#34323E'), sy=.8, parent=m.hips, line=.02)

def prop(n, fn): c = z.new_col(n); fn(); return c
T = toon
def p_door():
    X = 3.27; decals('open', [rect(-2.2, 0, 1.5, 3.05)], flat('#FFE3AE'), 'yz', loc=(X,0,0))
    for y in (-2.27, -.63): box('fr', (.14,.14,3.15), T('#8E4F2B'), (X-.02,y,1.57))
    box('fr', (.14,1.78,.14), T('#8E4F2B'), (X-.02,-1.45,3.12))
    h = z.joint('hinge', None, (X-.06,-.72,0)); bx = lambda n, sz, c, l, **k: box(n, sz, T(c), l, parent=h, **k)
    bx('leaf', (.08,1.46,3.02), '#1E7F86', (0,-.73,1.53))
    for zz, hh in ((.75,1.0),(2.05,1.25)): bx('pan', (.1,1.1,hh), '#2A98A0', (-.006,-.73,zz), line=.01)
    decals('ds', [z.star(-.73,2.05,.26,8,.62)], T('#F2B632'), 'yz', parent=h, loc=(-.062,0,0)); ball('knob', .06, T('#F2B632'), parent=h, loc=(-.09,-1.33,1.4)); return h
def p_book():
    b = z.joint('book', HERO.chest, (0,-.60,.2)); b.rotation_euler.x = R(-12); BOOK.append(b)
    box('cov', (.80,.03,.50), T('#C8324A'), parent=b); 
    for sx in (-1, 1):
        box('pg', (.375,.02,.46), T('#FFFDF4'), (sx*.19,-.022,0), parent=b, bevel=.008, line=.008); decals('ln', [rect(sx*.19-.15,-.16+i*.065,.3,.006) for i in range(6)], flat('#9FC3E6'), parent=b, loc=(0,-.034,0))
    decals('q', [rect(-.25,-.02,.02,.09)], flat('#FFFDF4'), parent=b, loc=(0,-.034,0))
    me.stroke  # (kept simple: the pages are empty on purpose)
def p_brush():
    b = z.joint('brush', None, (1.0,-.35,0)); b.rotation_euler = (0, R(7), 0); capsule('h', .05, .06, .95, T('#1FA39A'), parent=b, loc=(0,0,1.0), line=.014); box('hd', (.1,.09,.34), T('#1FA39A'), (0,0,1.18), parent=b, bevel=.03)
    for i in range(5): box('br', (.085,.15,.045), T('#FFFFFF' if i % 2 else '#8FD6F2'), (0,-.11,1.06+i*.06), parent=b, bevel=.01, line=.008)
def p_broken():
    G = '#C9CFDD'; J = [0,.05,-.02,.07,.01,.06,-.03,.04,.0,.065]
    def piece(prof, a0, a1, n, loc, rot, seed=0):
        v = [(q*math.cos(R(a0+(a1-a0)*i/n)), q*math.sin(R(a0+(a1-a0)*i/n)), h+(J[(i % n+seed) % 10] if k == len(prof)-1 else 0)) for k, (q, h) in enumerate(prof) for i in range(n+1)]
        f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(len(prof)-1) for i in range(n)]
        o = add('shard', v, f, T(G), line=0); o.location = loc; o.rotation_euler = tuple(R(q) for q in rot); m = o.modifiers.new('s','SOLIDIFY'); m.thickness = .02; z.outline(o, .01); return o
    B = (-.3,-.85,.035); piece([(.01,0),(.14,0),(.24,.06),(.29,.17),(.285,.27),(.25,.34)], 0, 360, 20, B, (0,0,0))
    me.tube('sp', me.curve((B[0]-.25,B[1]-.05,.13),(B[0]-.42,B[1]-.07,.14),(B[0]-.47,B[1]-.08,.40)), lambda t: .06-.03*t, T(G), line=.01)
    me.tube('hn', [(B[0]+.27+.17*math.sin(q), B[1]-.03, .21-.11*math.cos(q)) for q in [math.pi*i/14 for i in range(15)]], lambda t: .024, T(G), line=.01)
    piece([(.25,0),(.2,.08),(.12,.15)], 0, 120, 7, (.14,-1.02,.04), (78,0,20), 3).scale = (.6,)*3; piece([(.25,0),(.2,.08),(.12,.13)], 0, 90, 6, (-.62,-1.2,.04), (72,0,-50), 5).scale = (.55,)*3
    decals('tea', [[(-.15+(.52+.07*math.sin(5*t))*math.cos(t), -.9+(.27+.04*math.sin(4*t+1))*math.sin(t)) for t in [2*math.pi*i/48 for i in range(48)]]], T('#A85A1C'), 'xy', loc=(0,0,.03))
    l = lathe('lid', [(.02,0),(.15,0),(.12,.06),(.04,.08),(.05,.13),(.01,.16)], T(G), loc=(.62,-1.0,.06), line=.01); l.rotation_euler = (R(62),0,R(30))
def p_tray():
    lathe('tray', [(.05,0),(.42,0),(.5,.035),(.5,.05),(.42,.02),(.05,.02)], T('#E0A030'), loc=(0,-1.3,.03), n=48, line=.007)
    g = (.17,-1.3,.055); lathe('glass', [(.02,0),(.075,0),(.085,.02),(.10,.285),(.02,.285)], T('#D07A24'), loc=g, line=.007); lathe('rim', [(.096,.262),(.106,.262),(.108,.292),(.098,.292)], T('#F7D774'), loc=g, line=.005)
    decals('gs', [[(x+a, y+b) for a, b in z.star(0,0,.03,8,.5)] for x, y in ((-.045,.13),(.0,.17),(.045,.13),(0,.09))], flat('#F7D774'), loc=(g[0],g[1]-.099,g[2]))
    for i in range(4): l = ball('mint', (.022,.008,.05), T('#4C9A4A'), seg=12, off=(0,0,.045), loc=(g[0]-.02+.015*i,g[1],g[2]+.27), line=.004); l.rotation_euler = (R(15*(-1)**i),R(-50+33*i),0)
HERO = me.Me(); CH = z.COL; HERO.root.name = 'heroA'; BOOK = []
MINI = []
for i in range(3): m = me.Me(); MINI.append((m, z.COL))
MUM = Mum(); CM = z.COL
HINGE = []; C = dict(door=prop('door', lambda: HINGE.append(p_door())), book=prop('bookc', p_book), brush=prop('brushc', p_brush), broken=prop('broken', p_broken), tray=prop('tray', p_tray))

# ---- animation helpers
ease = lambda t: max(0, min(1, t))**2*(3-2*max(0, min(1, t)))
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*t
DEF = dict(armL=(6,14,0), armR=(6,14,0), elbowL=16, elbowR=16, handL=(0,0,0), handR=(0,0,0), legL=(0,3), legR=(0,3), kneeL=0, kneeR=0, head=(0,0,0), chest=(0,0,0), hips=(0,0,0))
def at(keys, t):
    """keys: [(time, {pose})]; each pose is held, then eased into the next over at most .28 s."""
    ks = [(q, {**DEF, **p}) for q, p in keys]; p = ks[0][1]
    for (q0, p0), (q1, p1) in zip(ks, ks[1:]):
        d = min(.28, q1-q0); u = ease((t-(q1-d))/d); p = {k: lerp(p0[k], p1[k], u) for k in DEF} if t < q1 else p1
        if t < q1: break
    return p
def act(h, keys, t, exprs, look=(0, 0)):
    p = at(keys, t); q = at(keys, t-.1); br = math.sin(t*5.2)
    p['chest'] = (p['chest'][0]+1.2*br, p['chest'][1]+.8*math.sin(t*2.3), p['chest'][2]); p['head'] = (p['head'][0]-.8*br, p['head'][1]+1.1*math.sin(t*2.9), p['head'][2]); h.pose(**p)
    e = [x for x in exprs if x[0] <= t][-1] if exprs[0][0] <= t else exprs[0]; lk = e[2] if len(e) > 2 else look
    h.expr('closed' if ((t+1.2) % 2.7) < .09 and e[1] in ('neutral', 'happy', 'proud') else e[1], look=lk)
    if h is not MUM: h.sway(side=max(-28, min(28, (q['head'][1]-p['head'][1])*1.6+(q['head'][2]-p['head'][2])*.9)), fwd=max(-28, min(28, (q['head'][0]-p['head'][0])*1.8)))
def put(h, x, y, zz=0, sc=1, turn=0, sq=1): h.root.location = (x, y, zz+.005); h.root.rotation_euler = (0, 0, R(turn)); h.root.scale = (sc/math.sqrt(sq), sc/math.sqrt(sq), sc*sq)
def pop(t, t0, a, b):
    """shrink with anticipation: returns scale, jump height (in units of size), squash"""
    u = t-t0
    if u < -.2: return a, 0, 1
    if u < 0: return a, 0, 1-.16*ease((u+.2)/.2)
    if u < .3: q = ease(u/.3); return a+(b-a)*q, .38*math.sin(math.pi*u/.3)*a, 1+.16*math.sin(math.pi*u/.3)
    w = u-.3; return b, 0, 1-.22*math.exp(-w*9)*math.cos(w*26)
def dolly(t, t0, t1, A, B): u = (t-t0)/(t1-t0); z.cam(lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(float(A[2]), float(B[2]), u))
flap = lambda t, a, b: a < t < b and math.sin((t-a)*26) > -.25
def show(*n):
    on = set(n)
    CH.hide_render = 'hero' not in on; CM.hide_render = 'mum' not in on
    for _, c in MINI: c.hide_render = 'mini' not in on
    for k, c in C.items(): c.hide_render = k not in on
    for o in POT: o.hide_render = T0 >= 13.9
WAVE = lambda t, k='L': {'arm'+k: (20,135,0), 'elbow'+k: 35+28*math.sin(t*13)}
OPEN = dict(armL=(38,48,0), elbowL=95, armR=(38,48,0), elbowR=95); CUP = dict(armL=(62,42,0), elbowL=112, armR=(62,42,0), elbowR=112, head=(-8,0,0)); HEADHANDS = dict(armL=(45,62,0), elbowL=122, armR=(45,62,0), elbowR=122, head=(5,0,0))
PROUD = dict(armL=(25,70,0), elbowL=105, armR=(-22,40,0), elbowR=85, head=(-8,-5,0), chest=(-5,0,0))
T0 = 0
# ---- shots: each gets absolute time t
def s1(t):
    show('hero','door'); put(HERO, .2, -.6); act(HERO, [(0,WAVE(t)),(1.0,dict(armL=(62,20,0),elbowL=18,head=(6,8,0),chest=(6,0,0)))], t, [(0,'happy')]); dolly(t,0,1.4,((.1,-5.2,1.9),(.1,1,1.6),28),((.15,-4.5,1.85),(.15,1,1.6),30))
def s2(t):
    show('hero','mini','door'); put(HERO, -1.35, -.5); act(HERO, [(1.4,{}),(1.9,dict(head=(6,0,18))),(2.8,dict(head=(14,4,26)))], t, [(1.4,'neutral',(.5,0)),(2.2,'surprised',(.8,-.4))])
    for i, (m, _) in enumerate(MINI):
        q = ease((t-(1.65+.3*i))/.16); ov = 1+.18*math.sin(max(0,min(1,(t-(1.65+.3*i))/.35))*math.pi); sc = (.72,.47,.26)[i]*max(.001,q)*ov; put(m, (-.2,.72,1.38)[i], -.5, 0, sc); act(m, [(0,[PROUD,OPEN,HEADHANDS][i])], t, [(0,('proud','surprised','scared')[i])])
    dolly(t,1.4,3.3,((0,-5.4,1.6),(0,1,1.45),27),((.1,-5.1,1.45),(.1,1,1.4),27))
def s3(t):
    show('mum','door'); HINGE[0].rotation_euler.z = R(-105); put(MUM, 2.75, -1.5, turn=-72); act(MUM, [(3.3,{}),(3.6,CUP),(4.4,CUP)], t, [(3.3,'open' if 0 else ('happy' if flap(t,3.55,4.45) else 'neutral'))]); dolly(t,3.3,4.7,((.0,-2.9,1.9),(2.9,-1.4,1.7),34),((.3,-2.8,1.95),(2.85,-1.42,1.8),36))
def s4(t):
    show('hero','book','door'); put(HERO, .2, -.6); hold = dict(armL=(38,16,0),elbowL=52,armR=(38,16,0),elbowR=52)
    act(HERO, [(4.7,{**hold,'head':(16,0,0)}),(5.5,{**hold,'head':(2,4,24)})], t, [(4.7,'surprised',(0,-.8)),(5.45,'scared',(.9,0))]); dolly(t,4.7,6.2,((.2,-4.0,2.0),(.2,-.6,1.72),38),((.2,-3.7,2.05),(.2,-.6,1.78),38))
def s5(t):
    show('hero','door'); put(HERO, .2, -.6); act(HERO, [(6.2,{}),(6.55,PROUD),(6.8,{**PROUD,'head':(9,-5,0)}),(7.05,PROUD)], t, [(6.2,'neutral',(.5,0)),(6.56,'happy'),(7.0,'proud')]); dolly(t,6.2,7.4,((.45,-3.5,2.15),(.2,-.6,2.0),40),((.4,-3.2,2.15),(.2,-.6,2.08),40))
def s6(t):
    show('hero','door'); sc, j, sq = pop(t,8.0,1,.5); put(HERO, .2, -.6, j, sc, sq=sq)
    act(HERO, [(7.4,PROUD),(7.75,dict(head=(14,0,0),legL=(14,4),legR=(14,4),kneeL=28,kneeR=28,hips=(0,0,-.05))),(8.1,dict(armL=(10,125,0),armR=(10,125,0),legL=(12,18),kneeL=30,legR=(-8,18),kneeR=30,head=(-8,0,0))),(8.5,OPEN),(8.85,{**OPEN,'head':(-10,0,-28)}),(9.2,{**OPEN,'head':(-10,0,28)})], t, [(7.4,'proud'),(7.7,'scared',(0,-.8)),(7.98,'surprised'),(8.75,'surprised',(-.7,.4)),(9.05,'scared',(.7,.4))])
    u = ease((t-7.95)/.55); z.cam(lerp((.3,-4.9,1.7),(.1,-3.7,.7),u), lerp((.2,0,1.45),(.2,0,.85),u), 27)
def s7(t):
    show('hero','brush','door'); put(HERO, .3, -.45, 0, .5, 14); act(HERO, [(9.3,dict(head=(-4,0,34))),(9.9,{**OPEN,'head':(-8,4,38)}),(10.45,dict(head=(4,-4,-22),armL=(20,20,0),armR=(20,20,0)))], t, [(9.3,'surprised',(.7,.3)),(10.3,'scared',(-.6,0))]); dolly(t,9.3,10.6,((.5,-3.5,.85),(.62,-.4,.75),42),((.55,-3.2,.85),(.64,-.4,.75),42))
def s8(t):
    show('hero','door'); sc, j, sq = pop(t,11.45,.5,.17); put(HERO, .3, -.45, j, sc, sq=sq); act(HERO, [(10.6,{}),(10.8,PROUD),(11.0,{**PROUD,'head':(10,-5,0)}),(11.2,PROUD),(11.5,dict(armL=(10,125,0),armR=(10,125,0),head=(-8,0,0)))], t, [(10.6,'proud'),(10.8,'happy'),(11.12,'proud'),(11.4,'surprised')]); dolly(t,10.6,11.7,((.45,-2.1,1.05),(.3,-.45,.98),44),((.42,-2.0,.95),(.3,-.45,.84),40))
def s9(t):
    show('hero'); put(HERO, 1.17, -.5, 0, .062, 142); act(HERO, [(11.7,{}),(12.1,dict(head=(-22,0,0),chest=(-10,0,0),armL=(10,50,0),armR=(10,50,0))),(13.0,dict(head=(-26,0,10),chest=(-12,0,0),armL=(20,110,0),armR=(20,110,0)))], t, [(11.7,'surprised')]); dolly(t,11.7,13.9,((.84,-.98,.10),(1.85,.3,.30),20),((.90,-.88,.045),(1.85,.3,.52),18))
def s10(t):
    show('hero','broken'); put(HERO, .34, -.62, 0, .18, -18); act(HERO, [(13.9,{}),(14.3,HEADHANDS),(15.0,{**HEADHANDS,'head':(6,6,-20)})], t, [(13.9,'surprised',(-.6,-.6)),(14.5,'scared',(-.7,-.5)),(15.2,'scared',(.6,.5))]); dolly(t,13.9,15.7,((-.15,-2.75,.62),(-.08,-.8,.24),42),((-.1,-2.45,.5),(-.05,-.8,.25),42))
def s11(t):
    show('hero','broken'); sc, j, sq = pop(t,17.1,.18,.11); put(HERO, .34, -.62, j, sc, sq=sq); w = math.sin((t-16.2)*17)*(1 if 16.2 < t < 17 else 0)
    act(HERO, [(15.7,{}),(16.2,dict(armL=(70,18+14*w,0),elbowL=62,armR=(70,18-14*w,0),elbowR=62,head=(0,0,20*w))),(16.95,dict(armL=(60,30,0),elbowL=62,armR=(60,30,0),elbowR=62)),(17.15,dict(armL=(10,125,0),armR=(10,125,0)))], t, [(15.7,'scared'),(16.28,'angry' if 0 else 'scared'),(17.0,'surprised')]); dolly(t,15.7,17.4,((.32,-1.5,.38),(.33,-.6,.33),44),((.33,-1.42,.36),(.33,-.6,.29),44))
def s12(t):
    show('hero','tray'); put(HERO, -.13, -1.3, .052, .11, 12); act(HERO, [(17.4,dict(head=(0,0,40))),(17.9,{**OPEN,'head':(-6,0,46)}),(18.5,dict(armL=(20,118,0),elbowL=6,head=(-4,-6,34)))], t, [(17.4,'neutral',(.6,.2)),(17.8,'surprised',(.7,.2)),(18.8,'scared',(0,0))]); dolly(t,17.4,19.4,((.03,-2.5,.34),(.03,-1.3,.21),48),((.03,-2.25,.28),(.03,-1.3,.21),48))
def s13(t):
    show('hero','tray'); b = abs(math.sin((t-20.75)*12))*.03 if 20.75 < t < 21.45 else 0; put(HERO, -.13, -1.3, .052+b, .11, 0); act(HERO, [(19.4,{}),(19.85,CUP),(20.7,{**CUP,'chest':(8,0,0)}),(20.85,{**CUP,'chest':(-8,0,0),'head':(-14,0,0)}),(21.55,dict(armL=(12,20,0),armR=(12,20,0),head=(12,0,0)))], t, [(19.4,'scared'),(19.9,'happy' if flap(t,19.9,21.4) else 'o' if 0 else 'surprised'),(21.45,'sad')]); dolly(t,19.4,21.7,((-.08,-1.98,.33),(-.1,-1.3,.27),44),((-.1,-1.88,.3),(-.11,-1.3,.27),44))
def s14(t):
    show('hero','door'); HINGE[0].rotation_euler.z = 0; b = abs(math.sin((t-21.7)*9))*.05 if t < 23.2 else 0; put(HERO, 2.0, -1.45, b, .11, 62); act(HERO, [(21.7,{**WAVE(t),**WAVE(t+.1,'R')}),(23.0,{**WAVE(t),**WAVE(t+.1,'R')}),(23.4,dict(head=(20,0,-30),chest=(10,0,0)))], t, [(21.7,'surprised'),(23.2,'sad',(-.5,-.5))]); dolly(t,21.7,24.2,((.3,-2.1,.75),(3.1,-1.4,.9),21),((.95,-1.88,.34),(3.1,-1.42,.42),21))
def s15(t):
    show('hero','door','mum'); HINGE[0].rotation_euler.z = R(-112*ease((t-24.55)/.6)); CM.hide_render = t < 24.85  # the swinging door reveals her
    put(HERO, 1.75, -1.72, 0, .13, 105); act(HERO, [(24.2,{}),(24.8,dict(armL=(10,110,0),armR=(10,110,0),chest=(-12,0,0),head=(-20,0,0)))], t, [(24.2,'surprised')]); put(MUM, 3.0-.45*ease((t-24.95)/.7), -1.5, turn=-88); wk = math.sin((t-24.8)*9) if 24.8 < t < 25.65 else 0
    act(MUM, [(24.2,dict(armR=(20,20,0))),(25.3,dict(legL=(14*wk,3),legR=(-14*wk,3))),(25.8,dict(head=(20,0,0),armL=(40,30,0),elbowL=80))], t, [(24.2,'happy' if flap(t,25.85,26.4) else 'neutral'),(25.5,'happy' if flap(t,25.85,26.4) else 'surprised',(0,-.7))]); dolly(t,24.2,26.5,((.45,-2.05,.25),(3.1,-1.42,1.25),18),((.38,-2.07,.22),(3.1,-1.42,1.42),17))
def s16(t):
    show('hero','mum','door'); HINGE[0].rotation_euler.z = R(-112); put(MUM, 2.3, -1.45, turn=-58); g = dict(armL=(0,18,0), armR=(68,8,0), elbowR=62, head=(8,6*math.sin((t-26.5)*4),-10)); act(MUM, [(26.5,g)], t, [(26.5,'happy' if flap(t,26.75,27.85) else 'neutral',(-.3,-.3))])
    bpy.context.view_layer.update(); p = MUM.hand['R'].matrix_world @ Vector((0,-.02,-.17)); put(HERO, p.x, p.y, p.z-.165, .15, -20); act(HERO, [(26.5,dict(armL=(0,38,0),armR=(0,38,0),elbowL=0,elbowR=0,legL=(0,8),legR=(0,8)))], 27, [(0,'scared')]); HERO.root.rotation_euler.y = R(9*math.sin((t-26.5)*7)); dolly(t,26.5,28.2,((.35,-4.1,2.1),(2.0,-1.7,1.93),44),((.5,-3.8,2.1),(1.98,-1.7,1.95),46))
def s17(t):
    show('hero'); x = -2.45+.02; d = t-28.2; put(HERO, x, 2.1, 1.335+.14*max(0,1-(d/.1)**2), .15, 0, 1-.2*math.exp(-max(0,d-.1)*9)*math.cos(max(0,d-.1)*26) if d > .1 else 1.08); act(HERO, [(28.2,dict(armL=(0,38,0),armR=(0,38,0),elbowL=0,elbowR=0))], 27 if t < 29.3 else t, [(0,'scared',(0,0) if t < 28.9 else (-.8,0) if t < 29.2 else (.8,0) if t < 29.5 else (0,0))]); 
    if 29.55 < t < 29.66: HERO.expr('closed')
    elif t >= 29.66: HERO.expr('smirk' if 0 else 'sad')
    dolly(t,28.2,30,((-2.35,-.1,1.62),(-2.43,2.2,1.56),48),((-2.38,.55,1.58),(-2.43,2.2,1.54),52))
SHOTS = [(0,s1,1.2),(1.4,s2,3.0),(3.3,s3,3.95),(4.7,s4,5.7),(6.2,s5,6.75),(7.4,s6,8.15),(9.3,s7,10.1),(10.6,s8,10.92),(11.7,s9,13.0),(13.9,s10,14.9),(15.7,s11,16.5),(17.4,s12,18.7),(19.4,s13,21.0),(21.7,s14,23.0),(24.2,s15,26.0),(26.5,s16,27.3),(28.2,s17,29.0)]
def frame(t):
    global T0; i = [k for k, x in enumerate(SHOTS) if x[0] <= t+1e-6][-1]; T0 = SHOTS[i][0]; HINGE[0].rotation_euler.z = 0; SHOTS[i][1](t)
if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    if stills: todo = [(f'{out}/s{i+1:02d}.png', x[2]) for i, x in enumerate(SHOTS)][int(a[3])::int(a[4])]
    else: todo = [(f'{out}/{f:04d}.png', (f-1)/FPS) for f in range(int(a[2]), END+1, int(a[3]))]
    todo = [q for q in todo if not os.path.exists(q[0])][:int(os.environ.get('CHUNK', 0) or 10**9)]
    for p, t in todo: frame(t); z.render(p); print('FRAME', p, flush=True)
