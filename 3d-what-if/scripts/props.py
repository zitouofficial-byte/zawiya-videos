"""Props of video 2: wall clock, age badge, mess of the room, phone."""
import bpy, os, math, random, zawi as z, me
from zawi import R, add, ball, box, capsule, decals, flat, lathe, rect, star, toon
T = toon; glow = lambda h: flat(h, 1, 'glow'); FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
def text(s, size, mat, parent=None, loc=(0, 0, 0), ar=False, ink=0):
    """Flat text mesh facing -Y, centred. Arabic needs presentation forms, already in visual order."""
    c = bpy.data.curves.new('t', 'FONT'); c.font = bpy.data.fonts.load(os.path.join(FD, f"lalezar-{'arabic' if ar else 'latin'}.ttf"), check_existing=True); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.offset = ink
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    v = [(p.co.x, 0, p.co.y) for p in m.vertices]; f = [tuple(p.vertices) for p in m.polygons]; cx = (min(q[0] for q in v)+max(q[0] for q in v))/2; cz = (min(q[2] for q in v)+max(q[2] for q in v))/2; bpy.data.meshes.remove(m)
    return add('text', [(a-cx, b, c-cz) for a, b, c in v], f, mat, parent=parent, loc=loc, line=0)
disc = lambda r, n=48: [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)) for i in range(n)]
class Clock:
    """Wall clock: set(hours)."""
    def __init__(s, x=1.12, y=2.46, h=3.2, r=.4):
        s.col = z.new_col('Clock'); j = s.root = z.joint('clock', None, (x, y, h)); q = lathe('rim', [(r*.9, .06), (r*1.12, .05), (r*1.14, -.02), (r*.9, -.04)], T('#8E4F2B'), n=48, parent=j, line=.014); q.rotation_euler.x = R(90)
        decals('face', [disc(r*.95)], T('#FFF6E6'), parent=j, loc=(0, -.07, 0)); decals('marks', [[(r*(.72 if i % 3 else .66)*math.sin(a)+math.cos(a)*.012*k, r*(.72 if i % 3 else .66)*math.cos(a)-math.sin(a)*.012*k) for k in (-1, 1)]+[(r*.84*math.sin(a)+math.cos(a)*.012*k, r*.84*math.cos(a)-math.sin(a)*.012*k) for k in (1, -1)] for i in range(12) for a in [i*math.pi/6]], flat('#2A2230'), parent=j, loc=(0, -.075, 0)); decals('cs', [star(0, 0, r*.3, 8, .62)], T('#F2B632'), parent=j, loc=(0, -.073, 0))
        s.hands = []
        for l, w, d in ((.48, .026, .085), (.72, .018, .092)): a = z.joint('hand', j, (0, -d, 0)); decals('hd', [[(-w, -.05), (w, -.05), (w*.5, r*l), (-w*.5, r*l)]], flat('#2A2230'), parent=a); s.hands.append(a)
        ball('cap', .028, T('#C8324A'), parent=j, loc=(0, -.095, 0), line=.006)
    def set(s, h): s.hands[0].rotation_euler.y = R(h*30); s.hands[1].rotation_euler.y = R(h*360)
class Badge:
    """Age counter in a corner of the picture, glued to the camera."""
    def __init__(s, ages):
        s.col = z.new_col('Badge'); cam = bpy.context.scene.camera; s.root = z.joint('badge', cam, (0, 0, 0)); s.root.rotation_euler.x = R(-90); j = s.in_ = z.joint('badgein', s.root, (0, 0, 0))
        decals('b0', [disc(1.16)], flat('#2A2230', 1, 'glow'), parent=j, loc=(0, .02, 0)); decals('b1', [disc(1.07)], glow('#FFF6E6'), parent=j, loc=(0, .015, 0)); decals('b2', [disc(.96)], glow('#F47B20'), parent=j, loc=(0, .01, 0))
        text('\u0645\uFE8E\uFECB', .62, glow('#FFF6E6'), j, (0, 0, -.58), ar=True); s.num = {a: text(str(a), 1.25, glow('#FFFFFF'), j, (0, 0, .2)) for a in ages}
    def set(s, age, since, lens, on=True):
        s.col.hide_render = not on; d = .3; w = 36/lens*d; k = w*.052; s.root.location = (-w/2+k*1.75, w*9/32-k*1.7, -d)
        q = 1+.45*math.exp(-since*7)*math.cos(since*22) if since < 1 else 1; s.in_.scale = (k*q,)*3
        for a, o in s.num.items(): o.hide_render = a != age
def tajine(x, y, h, s=1, parent=None):
    lathe('tj', [(.05*s, 0), (.2*s, 0), (.27*s, .07*s), (.27*s, .1*s), (.05*s, .1*s)], T('#B4532A'), parent=parent, loc=(x, y, h), line=.012); return lathe('tjl', [(.24*s, .1*s), (.23*s, .13*s), (.1*s, .27*s), (.05*s, .38*s), (.065*s, .42*s), (.02*s, .45*s)], T('#D9742F'), parent=parent, loc=(x, y, h), line=.012)
def sock(x, y, h, c, turn=0):
    j = z.joint('sock', None, (x, y, h)); j.rotation_euler.z = R(turn); me.tube('sk', me.curve((0, 0, .03), (.13, 0, .035), (.15, .13, .03)), lambda t: .038, T(c), parent=j, line=.01); me.tube('skb', [(-.01, 0, .03), (.03, 0, .03)], lambda t: .044, T('#FFFFFF'), parent=j, line=.008); return j
def cloth(x, y, c, s=1, seed=0):
    rnd = random.Random(seed)
    for i in range(4): a = rnd.uniform(0, 6.3); ball('cl', (rnd.uniform(.16, .28)*s, rnd.uniform(.12, .2)*s, rnd.uniform(.05, .11)*s), T(c), seg=20, loc=(x+.17*s*math.cos(a), y+.12*s*math.sin(a), .07+.03*i), line=.012)
def mess():
    """Clothes, socks, books and the old tajine."""
    c = z.new_col('Mess'); rnd = random.Random(1)
    for i, (x, y, col) in enumerate(((-1.75, -.55, '#1FA39A'), (-.9, .7, '#C8324A'), (.55, -.1, '#F3E2C0'), (1.15, .95, '#2C4F93'), (-2.0, .9, '#7A4B9B'))): cloth(x, y, col, 1.15, i)
    for x, y, h, col, r in ((-3.03, .25, 1.64, '#D9572B', 20), (-3.03, .75, 1.64, '#5AA04B', 200), (-.3, -.75, 0, '#F2B632', 60), (.95, -.75, 0, '#D9572B', 130), (-1.3, .05, 0, '#5AA04B', -20)): sock(x, y, h, col, r)
    for i, (x, y, r, col) in enumerate(((.0, .95, 25, '#F2B632'), (-1.35, -1.0, -35, '#2C4F93'), (1.3, -.35, 70, '#C8324A'))):
        b = box('bk', (.34, .44, .07), T(col), (x, y, .05), bevel=.01, line=.01); b.rotation_euler.z = R(r); b = box('bp', (.31, .41, .075), T('#FFFDF4'), (x+.02, y, .05), bevel=0, line=0); b.rotation_euler.z = R(r)
    tajine(-2.55, -.45, 0, 1.25)
    for i in range(3): me.tube('fume', [(-2.62+.09*i+.03*math.sin(j*.9+i), -.45, .68+.045*j) for j in range(9)], lambda t: .014*math.sin(math.pi*t)+.002, flat('#8BB04A'), n=8, line=0)
    return c
def phone(parent, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    j = z.joint('phone', parent, loc); j.rotation_euler = tuple(R(a) for a in rot); j.scale = (s,)*3; box('ph', (.15, .02, .28), T('#34323E'), parent=j, bevel=.012, line=.008); decals('sc', [rect(-.064, -.125, .128, .25)], glow('#8FD6F2'), parent=j, loc=(0, -.0115, 0)); return j
def homedoor():
    """Open/closed bedroom door on the right wall: returns (collection, hinge). Hinge 0 = closed, -105 = open."""
    c = z.new_col('Door'); X = 3.27; decals('open', [rect(-2.2, 0, 1.5, 3.05)], flat('#FFE3AE'), 'yz', loc=(X, 0, 0))
    for y in (-2.27, -.63): box('fr', (.14, .14, 3.15), T('#8E4F2B'), (X-.02, y, 1.57))
    box('fr', (.14, 1.78, .14), T('#8E4F2B'), (X-.02, -1.45, 3.12)); h = z.joint('hinge', None, (X-.06, -.72, 0)); bx = lambda n, sz, q, l, **k: box(n, sz, T(q), l, parent=h, **k); bx('leaf', (.08, 1.46, 3.02), '#1E7F86', (0, -.73, 1.53))
    for zz, hh in ((.75, 1.0), (2.05, 1.25)): bx('pan', (.1, 1.1, hh), '#2A98A0', (-.006, -.73, zz), line=.01)
    decals('ds', [star(-.73, 2.05, .26, 8, .62)], T('#F2B632'), 'yz', parent=h, loc=(-.062, 0, 0)); ball('knob', .06, T('#F2B632'), parent=h, loc=(-.09, -1.33, 1.4)); return c, h
