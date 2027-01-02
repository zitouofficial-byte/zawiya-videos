"""The shots of video 2, in story order. Each shot is f(t, t0, t1)."""
import math, props, zawi as z
from ghedda import A, B, TL, AGES, CUES, SHOTS, get, show, shot, sets
from anim import *
C = lambda p, q, l: (p, q, l)
CUES += [(2.95, 'pop'), (3.55, 'pop'), (4.15, 'pop'), (7.5, 'pop'), (9.72, 'pop'), (13.9, 'pop'), (16.0, 'whoosh'), (18.8, 'whoosh')]+[(11.05+.13*i, 'tick') for i in range(11)]
# ================================================================ 1. opening
AGES += [(0, 12, True), (2.95, 29, True), (3.55, 52, True), (4.15, 72, True), (5.45, 12, False), (A(5)-.3, 12, True)]
@shot(0, 4.6)
def s1(t, a, b):
    """Says "tomorrow" and ages in three pops."""
    ag = 12 if t < 2.95 else 29 if t < 3.55 else 52 if t < 4.15 else 72; h = show('room', 'clock', f'hero{ag}')[2]; get('clock').set(5)
    j, sq = grow(t, min((2.95, 3.55, 4.15), key=lambda q: abs(t-q))); put(h, .15, -.7, j, sq=sq)
    act(h, [(0, WAVE(t)), (.9, WAVE(t)), (1.3, SHRUG), (2.6, dict(armL=(62, 30, 0), elbowL=70, head=(0, -8, 0))), (3.0, dict(armL=(10, 110, 0), armR=(10, 110, 0))), (3.6, OPEN), (4.3, HEADHANDS)], t, [(0, 'happy'), (1.3, 'neutral'), (2.0, 'happy' if flap(t, (2.25, 2.8)) else 'proud'), (2.9, 'surprised'), (4.2, 'scared')])
    dolly(t, 0, 2.8, C((.15, -5.3, 1.75), (.15, 1, 1.55), 30), C((.15, -4.6, 1.75), (.15, 1, 1.6), 31)) if t < 2.8 else dolly(t, 2.8, b, C((.15, -4.6, 1.75), (.15, 1, 1.6), 31), C((.15, -4.1, 1.85), (.15, 1, 1.72), 32))
@shot(A(2)-.15)
def s2(t, a, b):
    """No, not a pretend year: wagging finger."""
    h = show('room', 'clock', 'hero12')[2]; get('clock').set(5); put(h, .15, -.7); h.point('R', True)
    act(h, [(a, dict(armR=(38, 104, 0), elbowR=72+16*math.sin((t-a)*13), head=(0, 0, 13*math.sin((t-a)*9)), chest=(5, 0, 0)))], t, [(a, 'neutral')]); dolly(t, a, b, C((.0, -3.6, 1.65), (.0, 0, 1.5), 36), C((.0, -3.3, 1.65), (.0, 0, 1.52), 36))
@shot(A(3)-.1, 7.9)
def s3a(t, a, b):
    """A year on your face."""
    k = a+.42; h = show('room', 'hero72' if t > k else 'hero12')[1]; h.point('R', False); j, sq = grow(t, k); put(h, .15, -.7, j*.3, sq=1+(sq-1)*.6); act(h, [(a, HEADHANDS), (b, dict(armL=(52, 50, 0), elbowL=124, armR=(52, 50, 0), elbowR=124))], t, [(a, 'surprised')]); q = .22 if t <= k else 0
    dolly(t, a, b, C((.15, -3.0, 2.0-q*1.4), (.15, 0, 1.9-q*1.4), 42), C((.15, -2.75, 2.0-q*1.4), (.15, 0, 1.9-q*1.4), 42))
@shot(8.3)
def s3b(t, a, b):
    """On your back."""
    h = show('room', 'hero72')[1]; put(h, .2, -.7, turn=56); u = ease((t-a)/.35); act(h, [(a, dict(chest=(-16, 0, 0), head=(10, 0, 0))), (a+.45, dict(chest=(16, 0, 0), head=(-4, 0, 0), armR=(-46, 16, 0), elbowR=70, armL=(20, 10, 0), legL=(8, 3), kneeL=16))], t, [(a, 'scared')]); dolly(t, a, b, C((.1, -4.6, 1.5), (.1, 0, 1.45), 36), C((.1, -4.4, 1.5), (.1, 0, 1.45), 37))
@shot(9.22, 9.9)
def s3c(t, a, b):
    """In your hair: the tuft turns white."""
    k = a+.5; h = show('room', 'hero52' if t < k else 'hero72' if 0 else 'hero29' if t < k else 'hero72')[1]; h = show('room', 'hero29' if t < k else 'hero72')[1]; put(h, .15, -.7); act(h, [(a, {})], t, [(a, 'neutral', (0, .9)), (k, 'surprised', (0, 1))]); h.sway(side=14*math.sin((t-a)*11)*math.exp(-max(0, t-k)*2)); q = 2.62 if t < k else 2.38
    dolly(t, a, b, C((.15, -2.1, q), (.15, 0, q), 50), C((.15, -1.95, q), (.15, 0, q), 50))
@shot(A(4)-.1)
def s4(t, a, b):
    """One word, and a year is gone: the hands race round."""
    k = show('room', 'clock')[1]; u = ease((t-a-.25)/1.35); k.set(5+12*u); k.root.rotation_euler.y = R(3*math.sin(t*40)*(0 < u < 1)); dolly(t, a, b, C((1.12, .0, 3.1), (1.12, 2.5, 3.2), 44), C((1.12, .2, 3.15), (1.12, 2.5, 3.2), 47))
def bed(h, t, keys, ex, dz=0):
    """Lying on the bed, face up."""
    put(h, 2.2, .18, .93+dz, tilt=-90); act(h, keys, t, ex)
PH = {}
def hand_phone(h):
    if h not in PH: z.COL = h.col; PH[h] = props.phone(h.hand['R'], (0, -.03, -.2), (0, 0, 0), 1.25)
    return PH[h]
@shot(A(5)-.25)
def s5(t, a, b):
    """You are twelve."""
    get('hero12'); h = show('room', 'clock', 'mess', 'hero12')[3]; get('clock').set(5); hand_phone(h)
    bed(h, t, [(a, dict(armR=(44, 2, 0), elbowR=66, armL=(-4, 16, 0), legL=(0, 6), legR=(30, 2), kneeR=58, chest=(30, 0, 0), head=(24, 0, 0)))], [(a, 'neutral', (-.3, -.5))]); dolly(t, a, b, C((-.1, -2.3, 2.5), (2.1, .95, 1.2), 33), C((.1, -2.0, 2.4), (2.15, 1.0, 1.22), 34))
@shot(A(6)-.1)
def s6(t, a, b):
    """Sunday, five in the afternoon."""
    k = show('room', 'clock')[1]; k.set(5); dolly(t, a, b, C((1.1, -.1, 3.1), (1.1, 2.5, 3.18), 40), C((.25, -1.7, 2.55), (.25, 2.5, 2.55), 33), 1)
@shot(A(7)-.1)
def s7(t, a, b):
    """And a lot to do: pan over the mess."""
    show('room', 'mess', 'clock'); get('clock').set(5); dolly(t, a, b, C((-1.7, -3.6, 1.7), (-2.25, .2, .8), 28), C((.5, -3.4, 1.6), (.4, .4, .6), 29), 1)
@shot(A(8)-.1)
def s8(t, a, b):
    """But the bed is warm."""
    h = show('room', 'hero12')[1]; hand_phone(h); w = 7*math.sin((t-a)*5)
    bed(h, t, [(a, dict(armR=(10, 30, 0), armL=(10, 30, 0), head=(6, w, 0)))], [(a, 'closed')]); dolly(t, a, b, C((.95, .55, 2.75), (2.15, 1.75, 1.15), 34), C((1.15, .75, 2.6), (2.17, 1.78, 1.15), 36))
END = A(9)-.15
