"""The user's own character: white round head, oval black eyes, cream hoodie, black trousers, white sneakers. Same pose()/expr() as Hero."""
import math, zawi as z
from zawi import add, ball, box, capsule, decals, flat, joint, lathe, patch, stroke, toon, outline, R
from mathutils import Vector
WHITE, CREAM, CREAM2, BLACK, SHOE, INKH = '#FBFAF6', '#F3E2C0', '#E2CB9F', '#34323E', '#FFFFFF', '#1B1620'
FOLD, HAIRC, ACC = '#B99C6B', '#2A2230', '#F47B20'
def tube(name, pts, rad, mat, n=12, flatten=1, **k):
    """Tapered tube along points: rad is a function of 0..1."""
    P = [Vector(p) for p in pts]; v, f = [], []
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a); q = max(.0015, rad(i/(len(P)-1)))
        v += [p+a*q*math.cos(2*math.pi*j/n)+b*q*flatten*math.sin(2*math.pi*j/n) for j in range(n)]
    for i in range(len(P)-1): f += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
    f += [tuple(range(n)), tuple(range((len(P)-1)*n, len(P)*n))]; k.setdefault('smooth', True); return add(name, v, f, mat, **k)
def curve(a, b, c, n=14):
    a, b, c = Vector(a), Vector(b), Vector(c); return [a*(1-t)**2+b*2*t*(1-t)+c*t*t for t in [i/n for i in range(n+1)]]
class Me(z.Hero):
    HIP = .93
    EXPR = {  # eye (w,h), brow shown, brow height, brow tilt(+ = worried), mouth
        'neutral':   ((1, 1), 0, 0, 0, 'smile'),
        'happy':     ((1.05, 1.05), 1, .05, 4, 'open'),
        'surprised': ((1.15, 1.25), 1, .09, 6, 'o'),
        'scared':    ((.72, .72), 1, .04, 26, 'teeth'),
        'sad':       ((1, .9), 1, .0, 24, 'frown'),
        'proud':     ((1.1, .55), 1, .0, -12, 'smirk'),
        'angry':     ((1, .75), 1, -.05, -26, 'frown'),
        'closed':    ((1.2, .1), 0, 0, 0, 'smile'),
    }
    def __init__(s):
        z.new_col('Me'); W = .018; T = toon; C = T(CREAM)
        s.root = joint('root', None, (0, 0, 0)); s.hips = joint('hips', s.root, (0, 0, s.HIP)); s.chest = joint('chest', s.hips, (0, 0, .1)); B = s.chest
        lathe('torso', [(.05,-.16),(.25,-.16),(.295,-.1),(.305,.05),(.29,.28),(.25,.46),(.17,.55),(.05,.58)], C, sy=.72, parent=B, line=W)
        lathe('hem', [(.05,-.21),(.255,-.21),(.275,-.19),(.275,-.12),(.255,-.1),(.05,-.1)], T(CREAM2), sy=.74, parent=B, line=W)
        # hood: thick collar that opens in front, and the bag of the hood behind
        col = [(.235*math.sin(t), .03-.19*math.cos(t), .50+.055*(1-math.cos(t))/2) for t in [R(14+332*i/30) for i in range(31)]]
        tube('collar', col, lambda t: .062+.028*math.sin(math.pi*t), C, parent=B, line=W)
        ball('inner', (.2,.16,.05), T(FOLD), parent=B, loc=(0,.01,.535), line=0)
        ball('hoodb', (.225,.13,.2), C, parent=B, loc=(0,.2,.43), line=W)
        prof = [(-.16,.25),(-.1,.295),(.05,.305),(.28,.29),(.46,.25)]
        def rz(q):
            for (a, ra), (b, rb) in zip(prof, prof[1:]):
                if q <= b: return ra+(rb-ra)*(q-a)/(b-a)
            return .25
        def on(x, q, back=1): return (x, -back*.72*math.sqrt(max(.0004, rz(q)**2-x*x))-back*.002, q)
        for sx in (-1, 1):  # cloth folds
            for x0, z0, x1, z1, bk in ((.27,.22,.17,.17,1),(.275,.02,.19,.07,1),(.24,-.07,.2,.0,1),(.27,.2,.13,.16,-1),(.27,.03,.15,.06,-1)):
                tube('fold', [on(sx*(x0+(x1-x0)*i/8), z0+(z1-z0)*i/8-.012*math.sin(math.pi*i/8), bk) for i in range(9)], lambda t: .0075*(1-t)+.001, T(FOLD), n=6, parent=B, line=0)
        for a, b in (((.115,.27),(.185,.27)),((.185,.27),(.185,.2))):  # small corner-bracket logo
            tube('logo', [on(a[0]+(b[0]-a[0])*i/4, a[1]+(b[1]-a[1])*i/4) for i in range(5)], lambda t: .0115, flat(ACC), n=8, flatten=.4, parent=B, line=0)
        k = add('pocket', [(-.17,0,-.08),(.17,0,-.08),(.17,0,0),(.11,0,.1),(-.11,0,.1),(-.17,0,0),(-.17,.05,-.08),(.17,.05,-.08),(.17,.05,0),(.11,.05,.1),(-.11,.05,.1),(-.17,.05,0)],
                [(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)], C, parent=B, loc=(0,-.235,0), line=.011)
        for sx in (-1, 1):
            tube('string', curve((sx*.06,-.215,.5),(sx*.075,-.245,.42),(sx*.06,-.235,.33+.02*sx)), lambda t: .011, T(WHITE), n=8, parent=B, line=.008)
            ball('tip', (.017,.017,.026), T(ACC), parent=B, loc=(sx*.06,-.238,.325+.02*sx), line=.008)
        s.leg, s.knee, s.foot, s.arm, s.elbow, s.hand = {}, {}, {}, {}, {}, {}
        for k, sx in (('L', 1), ('R', -1)):
            s.leg[k] = joint('leg'+k, s.hips, (sx*.135, 0, 0)); capsule('thigh', .128, .108, .42, T(BLACK), parent=s.leg[k], line=W)
            s.knee[k] = joint('knee'+k, s.leg[k], (0, 0, -.42)); capsule('shin', .108, .1, .32, T(BLACK), parent=s.knee[k], line=W)
            F = s.foot[k] = joint('foot'+k, s.knee[k], (0, 0, -.38)); ball('shoe', (.1,.185,.085), T(SHOE), parent=F, loc=(0,-.07,-.03), line=W)
            lathe('cuffp', [(.06,-.33),(.112,-.33),(.118,-.315),(.118,-.27),(.11,-.255),(.06,-.255)], T('#45424F'), n=24, parent=s.knee[k], line=.014)
            for q in (-.02, .035): tube('kf', [(x, -math.sqrt(.113**2-x*x), q-.1*abs(x)) for x in [-.06+.015*i for i in range(9)]], lambda t: .005*math.sin(math.pi*t)+.001, flat('#1E1C27'), n=6, parent=s.knee[k], line=0)
            O = [(.105*math.copysign(abs(math.cos(t))**.8, math.cos(t)), -.07+.2*math.copysign(abs(math.sin(t))**.8, math.sin(t))) for t in [2*math.pi*i/36 for i in range(36)]]
            def slab(n, z0, z1, g, m, l): add(n, [(x*g, (y+.07)*g-.07, q) for q in (z0, z1) for x, y in O], [tuple(range(36)), tuple(range(36, 72))]+[(i, (i+1) % 36, 36+(i+1) % 36, 36+i) for i in range(36)], m, parent=F, line=l)
            slab('sole', -.135, -.085, 1, T('#F1EEF4'), .014); slab('stripe', -.105, -.095, 1.012, flat(ACC), 0)
            ball('toe', (.088,.09,.055), T('#E9E6EE'), parent=F, loc=(0,-.17,-.06), line=.01)
            for i in range(3): tube('lace', [(x, -.095-.035*i, .052-.02*i-2.2*x*x) for x in [-.05+.0125*q for q in range(9)]], lambda t: .009, T('#FFFFFF'), n=8, parent=F, line=.006)
            ball('tab', (.045,.02,.05), flat(ACC), parent=F, loc=(0,.1,.03), line=.01)
            s.arm[k] = joint('arm'+k, B, (sx*.225, 0, .43)); capsule('upper', .098, .085, .3, C, parent=s.arm[k], line=W)
            for q in (-.25, -.3): tube('ef', [(-sx*.0+x, .1*-math.sqrt(1-(x/.095)**2), q-.25*abs(x)) for x in [-.05+.0125*i for i in range(9)]], lambda t: .006*math.sin(math.pi*t)+.001, T(FOLD), n=6, parent=s.arm[k], line=0)
            s.elbow[k] = joint('elbow'+k, s.arm[k], (0, 0, -.3)); capsule('fore', .085, .088, .24, C, parent=s.elbow[k], line=W)
            lathe('cuff', [(.05,-.33),(.076,-.33),(.084,-.315),(.084,-.265),(.076,-.25),(.05,-.25)], T(CREAM2), n=20, parent=s.elbow[k], line=W)
            H = s.hand[k] = joint('hand'+k, s.elbow[k], (0, 0, -.33)); ball('palm', (.045,.078,.08), T(WHITE), parent=H, loc=(0,0,-.06), line=.015)
            s_f = getattr(s, 'fingers', None) or setattr(s, 'fingers', {}) or s.fingers; s_f[k] = []
            for i, a in enumerate((-24, 0, 24)):
                c = capsule('finger', .029, .025, .085, T(WHITE), parent=H, loc=(0,math.sin(R(a))*.09,-.085-.03*math.cos(R(a))), line=.013); c.rotation_euler.x = R(a*.7); s_f[k].append(c)
            capsule('thumb', .028, .025, .065, T(WHITE), parent=H, loc=(0,-.06,-.035), line=.013).rotation_euler.x = R(-62)
        s.head = joint('head', B, (0, -.01, .56)); H = s.face = joint('face', s.head, (0, 0, .45)); H.scale = (.76,)*3
        capsule('neck', .075, .075, .1, T(WHITE), parent=s.head, loc=(0,0,.07), line=W)
        ball('skull', (z.HX,z.HY,z.HZ), T(WHITE), seg=64, parent=H, line=.03)
        # tchwika: three locks standing on top; s.tuft is a joint, so the hair swings
        t = s.tuft = joint('tuft', H, (0, -.03, z.HZ-.035)); G = T(HAIRC)
        for a, b, c, w in (((0,0,-.02),(-.02,-.02,.27),(.19,-.05,.33),.066), ((-.055,.01,-.03),(-.13,0,.17),(-.07,-.02,.29),.05), ((.06,.01,-.03),(.13,0,.07),(.25,-.03,.13),.046)):
            tube('lock', curve(a, b, c, 18), lambda q, w=w: w*(1-q)**.75*(.8+.9*q), G, n=16, parent=t, line=.018)
        for sx in (-1, 1): patch('blush', [(sx*.345+.06*math.cos(a), -.115+.034*math.sin(a)) for a in [R(x) for x in range(0,360,20)]], flat('#F7C9BE'), H, off=.005)
        K = flat(INKH); s.eye, s.brow, s.gaze = {}, {}, {}
        for k, sx in (('L', 1), ('R', -1)):
            ang = math.asin(.2/z.HX); s.gaze[k] = joint('gaze'+k, H, (0, 0, 0)); s.eye[k] = joint('eye'+k, s.gaze[k], (sx*.2, -z.HY*math.cos(ang), .04))  # gaze turns around the head centre, so eyes stay on the surface
            e = ball('oval', (.055,.032,.095), K, parent=s.eye[k], loc=(0,.004,0), line=0); e.rotation_euler.z = R(sx*17); g = ball('glint', (.017,.008,.025), flat('#FFFFFF'), parent=s.eye[k], loc=(.008,-.029,.038), line=0)
            b = s.brow[k] = joint('brow'+k, H, (sx*.2, -.505, .235)); c = capsule('browm', .019, .013, .13, K, parent=b, loc=(-sx*.065,0,0), line=0); c.rotation_euler = (0, R(-sx*90), R(sx*18))
        arc = lambda w, zc, h, a0, a1, n=20: [(w*math.cos(R(a0+(a1-a0)*i/n)), zc+h*math.sin(R(a0+(a1-a0)*i/n))) for i in range(n+1)]
        M = s.mouth = {n: joint('mouth_'+n, H, (0,0,0)) for n in ('smile','open','o','teeth','frown','smirk')}; D, TG = flat('#4A1020'), flat('#E8596B')
        stroke('l', arc(.07,-.15,.04,195,345), .011, K, M['smile']); stroke('l', arc(.07,-.21,.045,20,160), .012, K, M['frown'])
        stroke('l', [(-.07+.15*i/10, -.18+.045*(i/10)**2) for i in range(11)], .012, K, M['smirk'])
        patch('r', arc(.112,-.135,.135,180,360), K, M['open'], .009); patch('i', arc(.096,-.145,.11,180,360), D, M['open'], .013); patch('t', arc(.05,-.222,.026,0,360), TG, M['open'], .017)
        patch('r', arc(.062,-.2,.08,0,360), K, M['o'], .009); patch('i', arc(.049,-.2,.066,0,360), D, M['o'], .013)
        q = lambda w, h: [(w*math.copysign(abs(math.cos(t))**.4, math.cos(t)), -.19+h*math.copysign(abs(math.sin(t))**.4, math.sin(t))) for t in [2*math.pi*i/40 for i in range(40)]]
        patch('r', q(.12,.055), K, M['teeth'], .009); patch('i', q(.107,.042), flat('#FFFFFF'), M['teeth'], .013)
        stroke('m', [(-.1+.02*i,-.19) for i in range(11)], .006, K, M['teeth'], .018)
        for x in (-.05,0,.05): stroke('g', [(x,-.15),(x,-.19),(x,-.23)], .004, K, M['teeth'], .018)
        s.pose(); s.expr('neutral')
    def expr(s, name, f=None, look=(0, 0), lid=None):
        (w, h), show, bh, bt, mo = s.EXPR[name]
        for k, sx in (('L', 1), ('R', -1)):
            e = s.eye[k]; e.scale = (w, 1, h); ga = s.gaze[k]; ga.rotation_euler = (R(-look[1]*9), 0, R(look[0]*11)); b = s.brow[k]; b.location.z = .235+bh; b.rotation_euler.y = R(sx*bt); c = b.children[0]; c.hide_render = not show
            for o, p in ((e,'scale'),(ga,'rotation_euler'),(b,'location'),(b,'rotation_euler'),(c,'hide_render')): s._k(o, p, f)
        for n, g in s.mouth.items():
            for c in g.children: c.hide_render = n != mo; s._k(c, 'hide_render', f)
    def point(s, k='L', on=True, f=None):
        """Index finger out, the others folded."""
        for i, c in enumerate(s.fingers[k]):
            c.scale.z = .45 if on and i else 1; s._k(c, 'scale', f)
    def sway(s, f=None, side=0, fwd=0):
        """Lean the tchwika, degrees. Key it 2-3 frames after each head move."""
        s.tuft.rotation_euler = (R(-fwd), R(side), 0); s._k(s.tuft, 'rotation_euler', f)
