"""Video 2, chapters 2 and 3: the first "tomorrow", and working out the rule."""
import math, bpy, props, cast, sets, zawi as z
from ghedda import A, B, TL, AGES, CUES, get, show, shot
from ghedda_shots import C, bed, hand_phone
from anim import *
from mathutils import Vector
TK = lambda n: TL[n]['ticks'][0]
AGES += [(TK(11)+.05, 13, True), (TK(20)+.05, 14, True), (TK(25)+.05, 15, True), (TK(43)+.05, 16, True)]
def tick_clock(n, h0, h1, next_=None):
    """Close-up of the clock: the minute hand jumps when it ticks."""
    k = TK(n)
    @shot(k-.25)
    def f(t, a, b):
        c = show('room', 'clock')[1]; u = ease((t-k)/.12); c.set(h0+(h1-h0)*u+.02*math.sin((t-k)*60)*math.exp(-max(0, t-k)*14)*(t > k)); q = .05*math.exp(-max(0, t-k)*8)*math.sin((t-k)*50)*(t > k)
        dolly(t, a, b, C((1.12+q, .3, 3.15), (1.12+q, 2.5, 3.2), 50), C((1.12+q, .55, 3.17), (1.12+q, 2.5, 3.2), 50))
def mum_door(t, a, keys, ex, turn=-72, x=2.75):
    m = get('mum'); get('door').rotation_euler.z = R(-105); put(m, x, -1.5, turn=turn); act(m, keys, t, ex)
# ---------------------------------------------------------------- 2
@shot(A(9)-.15)
def c9(t, a, b):
    show('room', 'door', 'mum'); s = A(9)+1.0; mum_door(t, a, [(a, {}), (s, dict(armL=(50, 34, 0), elbowL=84, head=(-4, 5, 0)))], [(a, 'happy' if flap(t, (s, B(9))) else 'neutral')]); dolly(t, a, b, C((.0, -2.9, 1.9), (2.9, -1.4, 1.75), 32), C((.3, -2.8, 1.95), (2.85, -1.42, 1.8), 35))
@shot(A(10)-.15)
def c10(t, a, b):
    """Does not even look up from the phone."""
    h = show('room', 'mess', 'clock', 'hero12')[3]; get('clock').set(5.05); ph = hand_phone(h); s = A(10)+.85
    bed(h, t, [(a, dict(armR=(44, 2, 0), elbowR=66, armL=(-4, 16, 0), legL=(0, 6), legR=(30, 2), kneeR=58, chest=(30, 0, 0), head=(24, 0, 0))), (s, dict(armR=(44, 2, 0), elbowR=66, armL=(30, 60, 0), elbowL=40+30*math.sin(t*12), legL=(0, 6), legR=(30, 2), kneeR=58, chest=(30, 0, 0), head=(24, 0, 0)))], [(a, 'happy' if flap(t, (s, B(10))) else 'neutral', (-.3, -.5))]); dolly(t, a, b, C((.5, -1.2, 2.2), (2.2, 1.15, 1.35), 38), C((.7, -.9, 2.15), (2.2, 1.2, 1.38), 38))
tick_clock(11, 5.05, 5.10)
@shot(A(12)-.3)
def c12(t, a, b):
    """Something changed: he has grown a little."""
    h = show('room', 'mess', 'clock', 'hero13')[3]; get('clock').set(5.07); put(h, .25, -.6, sq=grow(t, a+.15)[1]); act(h, [(a, {}), (a+.5, OPEN), (a+1.1, {**OPEN, 'head': (14, 0, 0)})], t, [(a, 'surprised'), (a+1.1, 'surprised', (0, -.9))]); dolly(t, a, b, C((.15, -4.9, 1.75), (.15, 1, 1.5), 30), C((.15, -4.5, 1.7), (.15, 1, 1.45), 30))
@shot(A(13)-.1)
def c13(t, a, b):
    """The trousers are short now."""
    h = show('room', 'hero13')[1]; w = math.sin((t-a)*7); put(h, .25, -.6); act(h, [(a, dict(legL=(10*max(0, w), 3), kneeL=18*max(0, w), legR=(10*max(0, -w), 3), kneeR=18*max(0, -w)))], t, [(a, 'surprised')]); dolly(t, a, b, C((.25, -2.6, .75), (.25, -.6, .32), 38), C((.25, -2.3, .65), (.25, -.6, .3), 38))
@shot(A(14)-.1)
def c14(t, a, b):
    s = A(14)+.6; h = show('room', 'mess', 'hero13')[2]; put(h, .25, -.6); act(h, [(a, {}), (s, SHRUG), (s+1, {**SHRUG, 'head': (-4, -10, 0)})], t, [(a, 'happy' if flap(t, (s, B(14))) else 'neutral')]); dolly(t, a, b, C((.2, -3.3, 1.8), (.25, 0, 1.6), 36), C((.2, -3.05, 1.8), (.25, 0, 1.62), 36))
@shot(A(15)-.15)
def c15(t, a, b):
    show('room', 'door', 'mum', 'mess'); u = t-a; mum_door(t, a, [(a, dict(head=(8, 0, 24))), (a+.7, dict(head=(10, 0, -24))), (a+1.1, dict(armL=(45, 62, 0), elbowL=122, armR=(45, 62, 0), elbowR=122, head=(6, 0, -6)))], [(a, 'neutral', (.7, -.5)), (a+.5, 'neutral', (-.7, -.5)), (a+.95, 'surprised')], turn=-60, x=2.5); dolly(t, a, b, C((.0, -3.6, 1.9), (2.6, -1.4, 1.6), 32), C((.1, -3.4, 1.9), (2.6, -1.4, 1.65), 33))
@shot(A(16)-.1)
def c16(t, a, b):
    """Clothes on the floor, socks on the computer."""
    show('room', 'mess'); k = A(16)+1.05
    if t < k: dolly(t, a, k, C((.6, -2.6, 1.3), (.3, .2, .2), 32), C((.1, -2.6, 1.3), (-.3, .2, .2), 32))
    else: dolly(t, k, b, C((-1.3, -.55, 1.75), (-3.05, .5, 1.45), 32), C((-1.5, -.45, 1.75), (-3.05, .5, 1.5), 34))
@shot(A(17)-.1)
def c17(t, a, b):
    """The tajine nobody can date. The lid rattles."""
    show('room', 'mess'); k = A(17)+1.6; r = (3*math.sin(t*31) if (k < t < k+.35 or k+.75 < t < k+1.0) else 0)
    for o in get('mess').objects:
        if o.name.split('.')[0] == 'tjl': o.rotation_euler = (0, R(r), 0); o.location.z = abs(r)*.008
        if o.name.split('.')[0] == 'fume': o.location.x = .02*math.sin(t*3); o.scale.z = 1+.06*math.sin(t*4)
    dolly(t, a, b, C((-2.1, -2.9, .9), (-2.45, -.4, .42), 40), C((-2.3, -2.2, .7), (-2.52, -.4, .42), 42))
@shot(A(18)-.15)
def c18(t, a, b):
    s = A(18)+.6; show('room', 'door', 'mum'); mum_door(t, a, [(a, {}), (s, dict(armR=(72, 16, 0), elbowR=14+10*math.sin(t*14), head=(6, 0, 4)))], [(a, 'angry' if not flap(t, (s, B(18))) else 'happy')], turn=-50, x=2.5); get('mum').point('R', t > s-.2); dolly(t, a, b, C((.6, -3.9, 2.0), (2.4, -1.5, 1.8), 36), C((.8, -3.6, 2.0), (2.4, -1.5, 1.82), 36))
@shot(A(19)-.1)
def c19(t, a, b):
    s = A(19)+.75; get('mum').point('R', False); h = show('room', 'mess', 'hero13')[2]; put(h, .25, -.6, turn=8); act(h, [(a, {}), (s, dict(armL=(30, 62, 0), elbowL=70+22*math.sin(t*12), head=(0, -6, -12)))], t, [(a, 'happy' if flap(t, (s, B(19))) else 'proud', (-.5, 0))]); dolly(t, a, b, C((.2, -3.2, 1.8), (.25, 0, 1.6), 36), C((.2, -3.0, 1.8), (.25, 0, 1.62), 36))
tick_clock(20, 5.12, 5.17)
@shot(A(21)-.25)
def c21(t, a, b):
    h = show('room', 'mess', 'hero14')[2]; j, sq = grow(t, a+.12); put(h, .25, -.6, j*.4, sq=sq); act(h, [(a, dict(armL=(10, 90, 0), armR=(10, 90, 0))), (a+.7, {**OPEN, 'head': (12, 0, -14)}), (a+1.3, {**OPEN, 'head': (12, 0, 14)})], t, [(a, 'surprised'), (a+1.2, 'scared')]); dolly(t, a, b, C((.15, -4.7, 1.75), (.2, 1, 1.5), 30), C((.15, -4.2, 1.75), (.2, 1, 1.55), 31))
BK = {}
def basket(m):
    """Shopping basket in mum's hand."""
    if m not in BK:
        z.COL = m.col; j = BK[m] = z.joint('basket', m.hand['R'], (0, 0, -.12)); q = z.lathe('bsk', [(.03, -.62), (.2, -.62), (.27, -.3), (.24, -.3), (.03, -.5)], z.toon('#D9A54E'), parent=j, line=.014); z.lathe('bsb', [(.235, -.47), (.25, -.47), (.262, -.4), (.24, -.4)], z.toon('#C8324A'), parent=j, line=0)
        props.me.tube('bh', [(.24*math.cos(x), 0, -.32+.3*math.sin(x)) for x in [math.pi*i/14 for i in range(15)]], lambda t: .018, z.toon('#8E4F2B'), parent=j, line=.008)
    return BK[m]
@shot(A(22)-.15)
def c22(t, a, b):
    s = A(22)+.75; show('room', 'door', 'mum'); k = basket(get('mum')); mum_door(t, a, [(a, dict(armR=(62, 10, 0), elbowR=18)), (s, dict(armR=(74, 10, 0), elbowR=10, head=(4, 6, 0)))], [(a, 'happy' if flap(t, (s, B(22))) else 'neutral')], turn=-48, x=2.35); k.rotation_euler.x = R(74+18); k.rotation_euler.y = R(5*math.sin(t*6)); dolly(t, a, b, C((.5, -4.0, 1.9), (2.1, -1.6, 1.6), 33), C((.7, -3.8, 1.9), (2.1, -1.6, 1.62), 34))
WORD = {}
def word(i=0):
    """The word "ghedda" as an object."""
    n = f'word{i}'
    if n not in WORD:
        c = z.new_col('Word'); j = z.joint('word', None, (0, 0, 0)); props.text('\u0627\uFEAA\uFECF', 1, z.flat('#2A2230', 1, 'glow'), j, (0, .01, 0), ar=True, ink=.045); props.text('\u0627\uFEAA\uFECF', 1, z.flat('#F47B20', 1, 'glow'), j, (0, 0, 0), ar=True); WORD[n] = j; import ghedda; ghedda.G[n] = j; ghedda.o_col[n] = c
    return n
MOUTH = lambda h: dict(armL=(58, 26, 0), elbowL=118, armR=(58, 26, 0), elbowR=118)
@shot(A(23)-.1)
def c23(t, a, b):
    s = A(23)+.65; h = show('room', 'mess', 'hero14')[2]; put(h, .25, -.6); act(h, [(a, {}), (s, dict(armL=(30, 62, 0), elbowL=80, head=(0, -6, 0))), (B(23)+.1, MOUTH(h))], t, [(a, 'neutral'), (s, 'happy'), (B(23)-.1, 'surprised')]); dolly(t, a, b, C((.25, -2.9, 1.8), (.25, 0, 1.68), 38), C((.25, -2.5, 1.82), (.25, 0, 1.75), 38))
@shot(A(24)-.1)
def c24(t, a, b):
    """He tries to hold it in, but the word gets out."""
    n = word(); s = A(24)+1.15; h = show('room', 'mess', 'hero14', n)[2]; put(h, .25, -.6); sh = math.sin(t*45)*2*(t < s); act(h, [(a, {**MOUTH(h), 'head': (4, sh, sh)}), (s+.1, {**OPEN, 'head': (-8, 0, 0)})], t, [(a, 'scared'), (s, 'surprised')]); w = get(n); u = max(0, t-s); q = .001 if t < s else .12+.5*ease(u/.45); w.scale = (q,)*3; w.location = (.25+.75*ease(u/.7), -1.35, 1.75+.55*ease(u/.7)+.05*math.sin(t*6)); w.rotation_euler.y = R(-8+6*math.sin(t*7)); dolly(t, a, b, C((.25, -3.5, 1.85), (.35, 0, 1.75), 36), C((.3, -3.9, 1.9), (.45, 0, 1.8), 36))
CUES.append((A(24)+1.15, 'rise'))
tick_clock(25, 5.18, 5.23)
@shot(A(26)-.25)
def c26(t, a, b):
    h = show('room', 'mess', 'hero15')[2]; j, sq = grow(t, a+.12); put(h, .25, -.6, j*.4, sq=sq); act(h, [(a, dict(armL=(10, 90, 0), armR=(10, 90, 0))), (a+.7, HEADHANDS)], t, [(a, 'surprised'), (a+.8, 'scared')]); dolly(t, a, b, C((.2, -3.9, 1.8), (.2, 0, 1.6), 34), C((.2, -3.6, 1.8), (.2, 0, 1.62), 34))
@shot(A(27)-.1)
def c27(t, a, b):
    """The voice falls down to the shoes."""
    h = show('room', 'hero15')[1]; put(h, .25, -.6); u = ease((t-a-.5)/1.3); act(h, [(a, {}), (a+.5, dict(head=(16, 0, 0)))], t, [(a, 'surprised' if t < a+.9 or flap(t, (a, b)) else 'neutral', (0, -.6))]); z.cam((.25, -2.7, 1.95-1.45*u), (.25, -.3, 1.85-1.68*u), 36)
CUES.append((A(27)+.5, 'fall'))
@shot(A(28)-.1)
def c28(t, a, b):
    s = A(28)+.6; h = show('room', 'mess', 'hero15')[2]; put(h, .25, -.6); act(h, [(a, {}), (s, dict(armL=(50, 40, 0), elbowL=120, head=(4, 0, 0)))], t, [(a, 'surprised' if flap(t, (s, B(28))) else 'sad')]); dolly(t, a, b, C((.25, -2.9, 1.8), (.25, 0, 1.72), 38), C((.25, -2.7, 1.8), (.25, 0, 1.74), 38))
@shot(A(29)-.1)
def c29(t, a, b):
    """Who is that man talking?"""
    h = show('room', 'mess', 'clock', 'hero15')[3]; get('clock').set(5.2); put(h, .25, -.6, turn=0 if t < a+1.5 else 150*ease((t-a-1.5)/.35)); act(h, [(a, dict(head=(0, 0, -38))), (a+.75, dict(head=(0, 0, 38))), (a+1.5, dict(head=(10, 0, 0), chest=(8, 0, 0))), (a+2.4, dict(head=(-6, 0, -30)))], t, [(a, 'scared', (-.8, 0)), (a+.6, 'scared', (.8, 0))]); dolly(t, a, b, C((.2, -4.4, 1.8), (.2, 0, 1.55), 32), C((.2, -4.1, 1.8), (.2, 0, 1.58), 32))
# ---------------------------------------------------------------- 3
@shot(A(30)-.5)
def c30(t, a, b):
    """To the mirror."""
    h = show('bath', 'hero15')[1]; u = ease((t-a)/1.1); put(h, -2.7+2.35*u, .0, turn=78 if u < .97 else 20); act(h, [(a, walk(t))] if u < .97 else [(a, {})], t, [(a, 'neutral')]); dolly(t, a, b, C((-.2, -4.6, 2.0), (-.2, 1, 1.75), 32), C((-.1, -4.3, 2.0), (-.15, 1, 1.78), 32))
@shot(A(31)-.1)
def c31(t, a, b):
    """Seen from the mirror: he leans in."""
    h = show('bath', 'hero15')[1]; put(h, 0, -.6); act(h, [(a, {}), (a+.5, dict(chest=(12, 0, 0), head=(-10, 0, 0)))], t, [(a, 'neutral'), (a+.55, 'surprised')]); dolly(t, a, b, C((0, -3.0, 1.95), (0, -.6, 1.82), 40), C((0, -2.55, 1.9), (0, -.6, 1.76), 42))
@shot(A(32)-.1)
def c32(t, a, b):
    """Six hairs, each going its own way."""
    h = show('bath', 'hero15')[1]; put(h, 0, -.6); act(h, [(a, dict(head=(0, 0, 0)))], t, [(a, 'neutral', (.3*math.sin(t*3), -.6))], alive=.3); dolly(t, a, b, C((-.1, -1.95, 1.8), (-.04, -.6, 1.72), 52), C((.1, -1.9, 1.8), (.04, -.6, 1.72), 56))
@shot(A(33)-.1)
def c33(t, a, b):
    """Proud of it for a minute."""
    h = show('bath', 'hero15')[1]; put(h, 0, -.6); act(h, [(a, PROUD), (a+.6, {**PROUD, 'head': (-8, 8, 0)}), (a+1.1, {**PROUD, 'head': (-12, -8, 0)})], t, [(a, 'proud'), (a+.6, 'happy')]); dolly(t, a, b, C((0, -3.5, 1.9), (0, 0, 1.65), 36), C((0, -3.2, 1.9), (0, 0, 1.68), 36))
@shot(A(34)-.1)
def c34(t, a, b):
    h = show('bath', 'hero15')[1]; put(h, 0, -.6); act(h, [(a, PROUD), (a+.5, HEADHANDS)], t, [(a, 'happy'), (a+.3, 'scared')]); u = ease((t-a-.3)/.4); z.cam((0, lerp(-3.2, -2.5, u), 1.9), (0, 0, lerp(1.68, 1.85, u)), 36)
MARK = {}
def marks():
    """Height marks on a wooden board by the door."""
    if 'marks' not in MARK:
        c = z.new_col('Marks'); z.box('brd', (.05, .5, 2.6), z.toon('#F0C08C'), (3.16, -.2, 1.3), line=.014)
        for i, h in enumerate((.55, .7, .84, .97, 1.09, 1.2, 1.3, 1.4)): z.decals('mk', [z.rect(-.19, h, .3 if i < 7 else .36, .022)], z.flat('#2A2230' if i < 7 else '#C8324A'), 'yz', loc=(3.13, -.2, 0)); 
        MARK['marks'] = 1; import ghedda; ghedda.G['marks'] = c; ghedda.o_col['marks'] = c
    return 'marks'
@shot(A(35)-.15)
def c35(t, a, b):
    """Mum used to measure him against the door."""
    show('room', marks(), 'mum', 'hero12'); m = get('mum'); h = get('hero12'); put(h, 2.72, -.2, turn=-90, sc=.72); put(m, 2.2, .75, turn=-10); act(h, [(a, dict(head=(-6, 0, 0)))], t, [(a, 'happy')]); act(m, [(a, dict(armL=(92, 6, 0), elbowL=8, head=(10, 0, -16)))], t, [(a, 'happy')]); dolly(t, a, b, C((-.9, -1.3, 1.75), (2.9, .1, 1.35), 31), C((-.6, -1.2, 1.75), (2.9, .1, 1.4), 32))
@shot(A(36)-.1)
def c36(t, a, b):
    """The last mark is from this morning."""
    show('room', marks()); dolly(t, a, b, C((1.3, -.35, .85), (3.1, -.2, .75), 40), C((1.5, -.35, 1.4), (3.1, -.2, 1.36), 44), 1)
@shot(A(37)-.1)
def c37(t, a, b):
    """And now it only reaches his chest."""
    show('room', marks(), 'hero15'); h = get('hero15'); put(h, 2.6, -.2, turn=-62); act(h, [(a, {}), (a+.6, dict(head=(16, 0, -14), armL=(52, 12, 0), elbowL=70)), (b-.5, dict(head=(0, 0, 0), armL=(30, 30, 0), elbowL=70))], t, [(a, 'neutral'), (a+.7, 'surprised', (0, -.8)), (b-.5, 'scared')]); dolly(t, a, b, C((-.6, -1.6, 1.7), (2.8, -.2, 1.45), 32), C((-.2, -1.45, 1.7), (2.8, -.2, 1.5), 34))
@shot(A(38)-.15)
def c38(t, a, b):
    """In a single day: the sun has barely moved."""
    k = show('room', 'clock')[1]; k.set(5.35); dolly(t, a, b, C((.35, -1.2, 2.6), (.35, 2.5, 2.6), 33), C((.5, -.6, 2.8), (.7, 2.5, 2.9), 34))
TH = {}
def things():
    """Homework, room, bread: three small floating pictures."""
    if 'things' not in TH:
        c = z.new_col('Things'); J = []
        def dsk(x): j = z.joint('th', None, (0, 0, 0)); z.decals('d0', [props.disc(.36)], z.flat('#2A2230', 1, 'glow'), parent=j, loc=(0, .05, 0)); z.decals('d1', [props.disc(.335)], z.flat('#FFF6E6', 1, 'glow'), parent=j, loc=(0, .045, 0)); J.append(j); return j
        j = dsk(0); z.box('bk', (.32, .05, .4), z.toon('#C8324A'), parent=j, bevel=.02, line=.01); z.decals('bl', [z.rect(-.1, .04, .2, .03), z.rect(-.1, -.03, .2, .03)], z.flat('#FFF6E6'), parent=j, loc=(0, -.03, 0)); z.decals('bs', [z.rect(-.145, -.2, .03, .4)], z.flat('#8C1F33'), parent=j, loc=(0, -.028, 0))
        j = dsk(1); z.decals('shirt', [[(-.13, -.2), (.13, -.2), (.13, .06), (.2, 0), (.26, .1), (.12, .2), (.05, .2), (0, .16), (-.05, .2), (-.12, .2), (-.26, .1), (-.2, 0), (-.13, .06)]], z.flat('#1FA39A'), parent=j, loc=(0, -.02, 0))
        j = dsk(2); q = z.lathe('br', [(.02, 0), (.24, .01), (.25, .05), (.18, .1), (.02, .12)], z.toon('#D79A4E'), parent=j, line=.012); q.rotation_euler.x = R(90); z.decals('bx', [z.rect(-.13, -.012, .26, .024), z.rect(-.012, -.13, .024, .26)], z.flat('#A8692B'), parent=j, loc=(0, -.125, 0))
        TH['things'] = J; import ghedda; ghedda.G['things'] = J; ghedda.o_col['things'] = c
    return 'things'
def pops(t, J, times, pos, s=1):
    for j, q, p in zip(J, times, pos): u = t-q; k = .001 if u < 0 else s*(1+.35*math.exp(-u*8)*math.cos(u*24)); j.scale = (k,)*3; j.location = (p[0], p[1], p[2]+.02*math.sin(t*3+p[0]*4))
P3 = ((-.95, -.9, 2.15), (.25, -.9, 2.86), (1.45, -.9, 2.15)); T3 = (A(39)+1.0, A(39)+1.95, A(39)+2.95)
@shot(A(39)-.1, B(39)-.2)
def c39(t, a, b):
    """Counting: homework, room, bread."""
    h = show('room', 'hero15', things())[1]; put(h, .25, -.6); pops(t, get('things'), T3, P3); i = sum(t > q-.1 for q in T3); act(h, [(a, dict(armL=(50, 30, 0), elbowL=100, head=(10, 0, 0)))]+[(q, dict(armL=(50, 30, 0), elbowL=100, armR=(60, 34, 0), elbowR=96, head=(-8, 0, r))) for q, r in zip(T3, (-16, 0, 16))], t, [(a, 'neutral', (0, -.5)), (T3[0], 'neutral', (-.6, .5)), (T3[1], 'neutral', (0, .8)), (T3[2], 'neutral', (.6, .5))]); dolly(t, a, b, C((.25, -5.1, 2.1), (.25, 0, 2.05), 31), C((.25, -4.9, 2.1), (.25, 0, 2.07), 31))
CUES.extend((q, 'pop') for q in T3)
T4 = (A(40)+.2, A(40)+.65, A(40)+1.1)
@shot(A(40)-.1, B(40)-.1)
def c40(t, a, b):
    """Three times the same word."""
    W = [word(i) for i in range(3)]; h = show('room', 'hero15', *W)[1]; put(h, .25, -.6); act(h, [(a, dict(head=(-6, 0, 0))), (T4[0], dict(head=(-8, 0, -16))), (T4[1], dict(head=(-10, 0, 0))), (T4[2], dict(head=(-8, 0, 16)))], t, [(a, 'surprised', (0, .7))]); pops(t, [get(w) for w in W], T4, P3, .72)
    for w in W: get(w).rotation_euler.y = 0
    dolly(t, a, b, C((.25, -4.9, 2.1), (.25, 0, 2.07), 31), C((.25, -4.75, 2.1), (.25, 0, 2.07), 31))
CUES.extend((q, 'pop') for q in T4)
PL = {}
def plus():
    if 'plus' not in PL:
        c = z.new_col('Plus'); J = []
        for i in range(3): j = z.joint('pl', None, (0, 0, 0)); z.decals('d0', [props.disc(.36)], z.flat('#FFF6E6', 1, 'glow'), parent=j, loc=(0, .05, 0)); z.decals('d1', [props.disc(.32)], z.flat('#C8324A', 1, 'glow'), parent=j, loc=(0, .045, 0)); props.text('+1', .46, z.flat('#FFFFFF', 1, 'glow'), j, (0, 0, .0)); J.append(j)
        PL['plus'] = J; import ghedda; ghedda.G['plus'] = J; ghedda.o_col['plus'] = c
    return 'plus'
@shot(A(41)-.1, B(41))
def c41(t, a, b):
    """Three years."""
    h = show('room', 'hero15', plus())[1]; put(h, .25, -.6); pops(t, get('plus'), (a+.1, a+.3, a+.5), P3); act(h, [(a, dict(head=(-8, 0, 0))), (a+.6, HEADHANDS)], t, [(a, 'surprised', (0, .7)), (a+.7, 'scared')]); dolly(t, a, b, C((.25, -4.9, 2.1), (.25, 0, 2.07), 31), C((.25, -4.6, 2.1), (.25, 0, 2.07), 31))
CUES.extend((A(41)-.1+q, 'pop') for q in (.1, .3, .5))
@shot(A(42)-.15, A(42)+1.5)
def c42(t, a, b):
    """Got it! No, not really. He will think about it... tomorrow."""
    s = A(42); k1, k2, k3 = s+.55, s+1.7, s+4.3; h = show('room', 'mess', 'hero15')[2]; put(h, .25, -.6); h.point('R', t < k2+.1)
    act(h, [(a, {}), (k1, dict(armR=(30, 128, 0), elbowR=30, head=(-8, 6, 0), chest=(-4, 0, 0))), (k2+.3, dict(armR=(36, 70, 0), elbowR=128, head=(10, 12, 0), chest=(5, 0, 0))), (k3, dict(armL=(30, 62, 0), elbowL=70+22*math.sin(t*12), head=(0, -6, 0))), (b-.35, MOUTH(h))], t, [(a, 'happy' if flap(t, (k1, k2)) else 'neutral'), (k2, 'neutral' if not flap(t, (k2+.2, k3-.3)) else 'sad', (.5, .6)), (k3-.1, 'happy' if flap(t, (k3-.1, B(42))) else 'proud'), (B(42)+.15, 'surprised')]); dolly(t, a, b, C((.2, -3.6, 1.85), (.25, 0, 1.62), 36), C((.25, -2.8, 1.85), (.25, 0, 1.72), 37))
tick_clock(43, 5.4, 5.45)
@shot(A(44)-.25)
def c44(t, a, b):
    get('hero15').point('R', False); h = show('room', 'mess', 'hero16')[2]; j, sq = grow(t, a+.12); put(h, .25, -.6, j*.4, sq=sq); act(h, [(a, dict(armL=(10, 90, 0), armR=(10, 90, 0))), (a+.6, {})], t, [(a, 'surprised'), (a+.7, 'sad')]); dolly(t, a, b, C((.2, -3.7, 1.85), (.25, 0, 1.65), 35), C((.2, -3.5, 1.85), (.25, 0, 1.67), 35))
@shot(A(45)-.1)
def c45(t, a, b):
    """Now he gets it: slow push in."""
    h = show('room', 'mess', 'hero16')[2]; put(h, .25, -.6); act(h, [(a, {}), (a+1.2, dict(head=(5, 0, 0)))], t, [(a, 'neutral'), (a+.9, 'scared')], alive=.5); dolly(t, a, b, C((.25, -3.3, 1.9), (.25, 0, 1.75), 36), C((.25, -2.3, 1.95), (.25, 0, 1.92), 38))
END = A(46)-.15
