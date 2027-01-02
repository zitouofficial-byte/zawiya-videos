"""Places of video 2: street (cafe, home door, vault door, shop, truck), roof, vault, bathroom; and the time of day.
Every set is its own collection, built round its own origin, hero side -Y."""
import bpy, math, random, zawi as z, me
from zawi import R, add, ball, box, capsule, decals, flat, lathe, plate, arch, rect, star, toon
from mathutils import Vector
T = toon; glow = lambda h, k=1: flat(h, k, 'glow'); CREAM, WOOD, WOOD2, TEAL = '#FBE8CB', '#B8713A', '#8E4F2B', '#1E7F86'
# ------------------------------------------------------------ sky and time of day
SKY = {}
def sky():
    """Big gradient sky, sun, moon, stars. It follows no set: put it with place()."""
    c = z.new_col('Sky'); m = bpy.data.materials.new('sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    g = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 16; r = N('ShaderNodeValToRGB'); e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial')
    L(g.outputs['Object'], s.inputs[0]); L(s.outputs[2], mr.inputs[0]); L(mr.outputs[0], r.inputs[0]); L(r.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0]); SKY['ramp'] = r.color_ramp
    root = SKY['root'] = z.joint('skyroot', None, (0, 0, 0)); decals('sky', [rect(-60, -20, 120, 70)], m, parent=root, loc=(0, 30, 0))
    rnd = random.Random(7); st = []
    for i in range(110): st.append(star(rnd.uniform(-22, 22), rnd.uniform(3.5, 20), rnd.choice((.05, .07, .07, .13)), 4, .35))
    SKY['stars'] = [decals('stars', st, glow('#FFF6D0'), parent=root, loc=(0, 29.5, 0))]
    mo = [(1.25*math.cos(a), 1.25*math.sin(a)) for a in [R(x) for x in range(0, 360, 8)]]; SKY['moon'] = [decals('moon', [mo], glow('#FFF3C4'), parent=root, loc=(5.5, 29, 11.5)), decals('crat', [[(x+r*math.cos(a), y+r*math.sin(a)) for a in [R(q) for q in range(0, 360, 20)]] for x, y, r in ((-.4, .3, .25), (.35, -.35, .32), (.3, .5, .14))], glow('#F0DC9C'), parent=root, loc=(5.5, 28.95, 11.5))]
    SKY['sun'] = [ball('sun', (1.3, .1, 1.3), glow('#FFE9A8'), parent=root, loc=(-7, 29, 9), line=0)]
    cl = SKY['clouds'] = []
    for x, q in ((-10, 12), (1, 14), (10, 10.5), (17, 13.5)):
        for d, r in ((0, .9), (1.1, 1.2), (2.4, .8)): cl.append(ball('cloud', (r*1.25, .1, r*.62), flat('#FFFFFF'), parent=root, loc=(x+d, 28.5, q), line=0))
    return c
MOODS = {  # tint of everything, sky at the horizon, sky above, night?
    'day':    ((1, 1, 1), '#DDF3F7', '#62BCEB', 0), 'evening': ((1, .88, .76), '#FFD08A', '#E88A6B', 0), 'dusk': ((.80, .62, .72), '#FF9A6B', '#4B3E92', 1),
    'night':  ((.36, .42, .78), '#3A4B9C', '#121A48', 1), 'vault': ((.50, .44, .74), '#121A48', '#121A48', 1), 'dawn': ((.95, .80, .84), '#FFC59B', '#7C8FD6', 0)}
def mood(name):
    t, lo, hi, n = MOODS[name]; z.mood(t); e = SKY['ramp'].elements; e[0].color = (*z.hexc(lo), 1); e[1].color = (*z.hexc(hi), 1)
    for k in ('stars', 'moon'): 
        for o in SKY[k]: o.hide_render = not n
    for o in SKY['sun']: o.hide_render = bool(n)
    for o in SKY['clouds']: o.hide_render = name == 'night' or name == 'vault'
# ------------------------------------------------------------ small things
def table(x, y, h=.72, c=TEAL, r=.42): lathe('table', [(.05, h-.04), (r, h-.04), (r, h), (.05, h)], T(c), loc=(x, y, 0), line=.014); capsule('tl', .035, .035, h-.08, T(WOOD2), loc=(x, y, h-.04), line=.01); lathe('tb', [(.05, 0), (.24, 0), (.2, .05), (.05, .07)], T(WOOD2), loc=(x, y, 0), line=.01)
def chair(x, y, turn=0, c='#D9572B', seat=.5):
    j = z.joint('chair', None, (x, y, 0)); j.rotation_euler.z = R(turn); box('seat', (.56, .52, .07), T(c), (0, 0, seat), parent=j)
    for a in (-.23, .23):
        for b in (-.21, .21): box('cl', (.05, .05, seat), T(WOOD2), (a, b, seat/2), parent=j, line=.008, bevel=0)
        box('cp', (.05, .05, .6), T(WOOD2), (a, .23, seat+.3), parent=j, line=.008, bevel=0)
    for q in (.28, .48): box('cb', (.5, .04, .13), T(c), (0, .23, seat+q), parent=j, line=.01)
    return j
def glass(x, y, h, c='#D07A24', s=1): lathe('glass', [(.02*s, 0), (.045*s, 0), (.055*s, .14*s), (.02*s, .14*s)], T(c), loc=(x, y, h), line=.007)
def pot(x, y, h, s=1): 
    lathe('pot', [(.05*s, 0), (.11*s, 0), (.15*s, .07*s), (.14*s, .15*s), (.07*s, .22*s), (.08*s, .24*s), (.03*s, .31*s), (.02*s, .36*s)], T('#C9CFDD'), loc=(x, y, h), line=.012); c = capsule('spout', .018*s, .03*s, .16*s, T('#C9CFDD'), loc=(x-.22*s, y, h+.2*s), line=.01); c.rotation_euler.y = R(-48)
def lamp(x, y, h):
    """Wall lantern with a pool of light."""
    box('arm', (.05, .5, .05), T('#34323E'), (x, y-.25, h+.42), line=.01, bevel=0); lathe('lant', [(.03, .36), (.15, .26), (.15, .22)], T('#34323E'), n=6, loc=(x, y-.48, h), smooth=False, line=.012); lathe('lg', [(.10, 0), (.13, .22), (.05, .23)], glow('#FFDF8A'), n=6, loc=(x, y-.48, h), smooth=False, line=.01)
def door(x, y, w, h, c, studs='#F2B632'):
    plate('dframe', [(x+a*1.22, b*1.07) for a, b in arch(w, h)], [[(x+a, b) for a, b in arch(w, h)]], .12, T(CREAM), (0, y-.05, 0)); plate('leaf', [(x+a, b) for a, b in arch(w, h)], [], .06, T(c), (0, y-.02, 0))
    decals('st', [star(x+a*w, b*h, .035, 6, .7) for a in (-.3, -.1, .1, .3) for b in (.14, .28, .42, .56)], T(studs), loc=(0, y-.06, 0)); ball('ring', (.07, .03, .07), T(studs), loc=(x+w*.28, y-.08, h*.45), line=.01)
def window(x, y, h, w=.8, hh=1.15, lit='#FFD77A'):
    plate('wf', [(x+a*1.25, h-.07+b*1.1) for a, b in arch(w, hh)], [[(x+a, h+b) for a, b in arch(w, hh)]], .1, T(CREAM), (0, y-.04, 0)); decals('wg', [[(x+a, h+b) for a, b in arch(w, hh)]], glow(lit), loc=(0, y-.01, 0))
    for a in (-.18, .0, .18): box('wb', (.025, .03, hh*.93), T('#34323E'), (x+a*w/.8, y-.05, h+hh*.47), line=0, bevel=0)
def crate(x, y, h=0, s=.62, c='#C98B4A', parent=None, turn=0):
    j = z.joint('crate', parent, (x, y, h)); j.rotation_euler.z = R(turn); box('cr', (s, s, s*.8), T(c), (0, 0, s*.4), parent=j, bevel=.02, line=.016)
    for q in (.12, .40, .68): box('sl', (s+.03, s+.03, .05), T('#9C6430'), (0, 0, s*q), parent=j, line=.006, bevel=0)
    return j
# ------------------------------------------------------------ street: cafe -9, home 0, vault 4.6, shop 9.6, truck 15.5
X = dict(cafe=-9, home=0, vault=4.6, shop=9.6, truck=15.6)
def street():
    c = z.new_col('Street'); rnd = random.Random(3); Y = 2.2
    box('ground', (46, 12, .1), T('#C9A27C'), (3, -3.2, -.05), bevel=0, line=0); st = {k: [] for k in ('#BD946D', '#D6B28E')}
    for i in range(44):
        for k in range(10): 
            if rnd.random() < .55: a, b = -18+i*.98+(k % 2)*.5, -7+k*.9; st[rnd.choice(list(st))].append(rect(a, b, .86, .78))
    for k, v in st.items(): decals('cob', v, T(k), 'xy', loc=(0, 0, .004))
    walls = [(-13.4, -4.6, '#D98D5B', 5.6), (-4.6, 2.6, '#E9A98C', 6.2), (2.6, 6.8, '#B9624A', 5.2), (6.8, 12.6, '#F0C08C', 5.8), (12.6, 19.6, '#D98D5B', 5.0)]
    for a, b, col, h in walls:
        x = (a+b)/2; w = b-a; box('wall', (w, .5, h), T(col), (x, Y+.25, h/2), bevel=0, line=.02); box('foot', (w, .08, 1.0), T(TEAL if col != '#B9624A' else '#6B2F3A'), (x, Y-.02, .5), bevel=0, line=.01)
        for i in range(int(w/.7)+1): box('mer', (.36, .5, .34), T(col), (a+.25+i*.7, Y+.25, h+.15), line=.014, bevel=0) if a+.25+i*.7 < b-.1 else None
    for a, w, h, col in ((-15, 4, 7.5, '#E8B07A'), (-7, 3.4, 8.2, '#C9764A'), (-2.4, 3, 7.4, '#EBB683'), (4, 3.6, 7.8, '#D98D5B'), (8.4, 3, 8.6, '#E8B07A'), (14, 4, 7, '#C9764A')): box('back', (w, 1, h), T(col), (a, Y+5, h/2), line=.03, bevel=0)
    # home
    door(0, Y, 1.5, 2.9, '#2A98A0'); window(-2.7, Y, 2.7); window(1.9, Y, 3.5, .62, .95); box('step', (2.1, .5, .14), T(CREAM), (0, Y-.3, .07)); lamp(-1.35, Y, 2.9)
    for i in range(3): lathe('fp', [(.1, 0), (.16, .3), (.18, .3), (.05, .32)], T('#D9572B'), loc=(-1.5-.5*i, Y-.35, 0), line=.014); [ball('lf', (.1, .1, .16+.05*(k % 2)), T('#4C9A4A'), loc=(-1.5-.5*i+.1*math.cos(k*2.1), Y-.35+.08*math.sin(k*2.1), .46+.06*(k % 3)), line=.01) for k in range(5)]
    # vault door: a dark horseshoe hole
    vx = X['vault']; plate('vf', [(vx+a*1.25, b*1.09) for a, b in arch(2.0, 3.3)], [], .14, T('#7E3B34'), (0, Y-.06, 0)); decals('hole', [[(vx+a, b) for a, b in arch(2.0, 3.3)]], flat('#1C1030'), loc=(0, Y-.15, 0)); decals('hole2', [[(vx+a*.66, b*.72) for a, b in arch(2.0, 3.3)]], flat('#0F0820'), loc=(0, Y-.16, 0))
    # shop: counter, shelves, goods, awning
    sx = X['shop']; decals('sin', [rect(sx-1.9, .9, 3.8, 2.4)], flat('#7A4A34'), loc=(0, Y-.03, 0)); pal = ['#C8324A', '#1FA39A', '#F2B632', '#2C4F93', '#FBE8CB', '#D9572B', '#5AA04B']
    for k in range(3):
        box('sh', (3.8, .34, .06), T(WOOD), (sx, Y-.18, 1.55+k*.58), line=.01); x = sx-1.75
        while x < sx+1.7:
            w = rnd.uniform(.14, .26); h = rnd.uniform(.22, .42); col = rnd.choice(pal)
            if rnd.random() < .5: lathe('can', [(.02, 0), (w/2, 0), (w/2, h*.85), (w/3, h), (.02, h)], T(col), n=14, loc=(x+w/2, Y-.2, 1.58+k*.58), line=.008)
            else: box('pk', (w, .18, h), T(col), (x+w/2, Y-.2, 1.58+k*.58+h/2), line=.008, bevel=.01); decals('lb', [rect(x+.02, 1.58+k*.58+h*.35, w-.04, h*.25)], T('#FFFFFF'), loc=(0, Y-.30, 0))
            x += w+.05
    box('counter', (4.1, .8, 1.02), T('#1FA39A'), (sx, Y-.75, .51), bevel=.03); box('ctop', (4.3, .95, .08), T(WOOD), (sx, Y-.75, 1.06)); decals('cst', [star(sx+q, .55, .24, 8, .62) for q in (-1.5, -.5, .5, 1.5)], T('#F2B632'), loc=(0, Y-1.16, 0))
    for i in range(10):
        v = [(sx-2.3+i*.46, Y-.05, 3.95), (sx-1.84+i*.46, Y-.05, 3.95), (sx-1.84+i*.46, Y-1.75, 3.25), (sx-2.3+i*.46, Y-1.75, 3.25), (sx-1.84+i*.46, Y-1.75, 3.0), (sx-2.07+i*.46, Y-1.75, 2.92), (sx-2.3+i*.46, Y-1.75, 3.0)]
        add('awn', v, [(0, 1, 2, 3), (3, 2, 4, 5, 6)], T('#C8324A' if i % 2 else '#FFF6E6'), line=0).visible_shadow = False  # keeps the shopkeeper's face lit
    for a, q in ((1.3, .22), (1.62, .2), (1.45, .22)): lathe('bread', [(.02, 0), (q, .01), (q, .07), (.02, .12)], T('#D79A4E'), loc=(sx+a, Y-.85, 1.1+(.1 if a == 1.45 else 0)), line=.012)
    for i, col in enumerate(('#F2B632', '#D9572B', '#5AA04B')):
        bx = sx-3.0+.0*i; crate(sx-2.75-(i % 2)*.2, Y-.5-i*.72, 0, .6); [ball('fr', .1, T(col), loc=(sx-2.75-(i % 2)*.2+.14*(k % 3-1), Y-.5-i*.72+.16*(k//3-.5), .52), line=.01) for k in range(6)]
    # cafe: counter of chairs on the pavement, TV in the window
    cx = X['cafe']; decals('cin', [rect(cx-3.2, .2, 6.4, 3.1)], flat('#6B3A3A'), loc=(0, Y-.03, 0)); box('ctr', (6.7, .12, .16), T(WOOD2), (cx, Y-.06, 3.36)); [box('cpo', (.16, .14, 3.3), T(WOOD2), (cx+q, Y-.06, 1.65)) for q in (-3.3, 3.3, 1.15)]
    box('tv', (1.9, .18, 1.15), T('#34323E'), (cx-.9, Y-.2, 2.45)); decals('tvs', [rect(cx-1.76, 1.97, 1.72, .96)], glow('#5FBF6A'), loc=(0, Y-.30, 0)); decals('tvl', [rect(cx-.92, 1.97, .03, .96), rect(cx-1.76, 2.2, .28, .03), rect(cx-.32, 2.2, .28, .03)], glow('#FFFFFF'), loc=(0, Y-.305, 0)); ball('tvb', (.05, .01, .05), glow('#FFFFFF'), loc=(cx-.6, Y-.31, 2.5), line=0)
    box('bar', (1.7, .6, 1.1), T('#C8324A'), (cx+2.2, Y-.5, .55)); box('mach', (.8, .4, .55), T('#C9CFDD'), (cx+2.3, Y-.45, 1.4)); [glass(cx+1.65+.0*i, Y-.55+.0*i, 1.1, '#3A2018') for i in range(1)]
    lamp(cx+1.15, Y, 3.0)
    # truck, seen from the side
    tx = X['truck']; y = -.1; box('bed', (3.2, 1.9, .22), T('#8E4F2B'), (tx+.3, y, 1.0)); [box('sd', (3.2, .08, .5), T('#F2B632'), (tx+.3, y+q, 1.3)) for q in (-.95, .95)]; box('cab', (1.5, 1.9, 1.75), T('#2C4F93'), (tx-2.1, y, 1.5), bevel=.14, line=.02); decals('cw', [rect(tx-2.65, 1.55, .95, .62)], T('#BFE6F2'), loc=(0, y-.97, 0)); box('bmp', (.2, 2.0, .3), T('#C9CFDD'), (tx-2.9, y, .72)); decals('td', [star(tx+q, 1.3, .17, 8, .6) for q in (-.9, .3, 1.5)], T('#C8324A'), loc=(0, y-1.0, 0))
    for a in (-2.0, 1.1):
        w = lathe('whl', [(.05, -.14), (.42, -.14), (.46, -.08), (.46, .08), (.42, .14), (.05, .14)], T('#34323E'), loc=(tx+a, y-.85, .46), line=.018); w.rotation_euler.x = R(90); w = lathe('hub', [(.03, -.16), (.2, -.16), (.2, .16), (.03, .16)], T('#C9CFDD'), loc=(tx+a, y-.85, .46), line=.01); w.rotation_euler.x = R(90)
    for a, h in ((-.6, 1.1), (.15, 1.1), (.9, 1.1), (-.2, 1.62)): crate(tx+a, y-.1, h, .68)
    return c
# ------------------------------------------------------------ roof
def roof():
    c = z.new_col('Roof'); rnd = random.Random(9); Y = 3.0
    box('rf', (13, 9, .1), T('#D9A074'), (0, -1.4, -.05), bevel=0, line=0); decals('rt', [rect(-6.5+i*.8, -5.9, .02, 9) for i in range(17)]+[rect(-6.5, -5.9+i*.8, 13, .02) for i in range(12)], flat('#B97F57'), 'xy', loc=(0, 0, .004))
    box('pw', (13, .3, .95), T('#F0C08C'), (0, Y, .47), bevel=0, line=.016); box('pt', (13.1, .42, .1), T(CREAM), (0, Y, 1.0), line=.012)
    for sx in (-1, 1): box('ps', (.3, 8.9, .95), T('#E8B07A'), (sx*6.4, -1.4, .47), bevel=0, line=.016); box('pt', (.42, 8.9, .1), T(CREAM), (sx*6.4, -1.4, 1.0), line=.012)
    # stair hut with the door
    box('hut', (2.3, 2.2, 2.9), T('#E9A98C'), (-5.0, 1.8, 1.45), line=.02); box('hutt', (2.5, 2.4, .14), T(CREAM), (-5.0, 1.8, 2.95)); door(-5.0, .68, 1.15, 2.25, '#2A98A0')
    # carpet, low table with tea
    decals('rug', [rect(-1.7, -.9, 3.4, 1.9)], T('#C8324A'), 'xy', loc=(0, .5, .012)); decals('rb', [rect(-1.55, -.75, 3.1, .1), rect(-1.55, .75, 3.1, .1), rect(-1.55, -.75, .1, 1.6), rect(1.45, -.75, .1, 1.6)], T('#F2B632'), 'xy', loc=(0, .5, .016)); decals('rd', [[(x-.35, 0), (x, -.5), (x+.35, 0), (x, .5)] for x in (-.9, 0, .9)], T('#2C4F93'), 'xy', loc=(0, .5, .018))
    lathe('lt', [(.05, .32), (.46, .32), (.46, .37), (.05, .37)], T(WOOD), loc=(0, 1.0, 0), line=.014); lathe('ltb', [(.05, 0), (.3, 0), (.22, .32), (.05, .32)], T(WOOD2), loc=(0, 1.0, 0), line=.012); pot(.08, 1.08, .37, .9); glass(-.22, .86, .37); glass(.3, .82, .37)
    for sx in (-1, 1): box('cush', (.85, .8, .2), T('#1FA39A'), (sx*1.15, .75, .1), bevel=.07)
    # washing line, dish, plants
    for x in (1.6, 5.6): box('pole', (.08, .08, 2.6), T(WOOD2), (x, 2.3, 1.3), line=.01, bevel=0)
    me.tube('wire', [(1.6+4*i/16, 2.3, 2.5-.5*(1-((i-8)/8)**2)*.4) for i in range(17)], lambda t: .012, T('#34323E'), n=6, line=0)
    for x, w, h, col in ((2.0, .7, .95, '#F3E2C0'), (2.95, .55, .6, '#C8324A'), (3.7, .8, 1.1, '#3B8FD1'), (4.75, .5, .55, '#FFFFFF')): box('cloth', (w, .03, h), T(col), (x+w/2, 2.3, 2.34-h/2), line=.012, bevel=0)
    d = lathe('dish', [(.02, 0), (.3, .03), (.52, .16), (.5, .17), (.02, .03)], T('#DDE1EA'), loc=(4.9, 2.9, 1.5), line=.014); d.rotation_euler = (R(58), 0, R(28)); box('dp', (.07, .07, .5), T('#34323E'), (4.9, 2.95, 1.25), line=.008, bevel=0)
    # medina below, mosque tower
    for i in range(20):
        x = -19+i*2.0+rnd.uniform(-.3, .3); h = rnd.uniform(.3, 2.0); y = rnd.choice((9, 11, 13.5)); col = rnd.choice(('#E8B07A', '#D98D5B', '#F0C08C', '#DE9A66', '#C9764A')); box('hs', (2.0, 1.4, 6), T(col), (x, y, h-3), line=.03, bevel=0)
        for k in range(rnd.choice((1, 2))): decals('hw', [[(x-.45+k*.85+a*.5, h-.95+b*.55) for a, b in arch(.5, .8)]], glow(rnd.choice(('#FFD77A', '#FFD77A', '#6B3A3A'))), loc=(0, y-.74, 0))
    mx = -2.9; my = 15; box('min', (1.3, 1.3, 9), T('#C9764A'), (mx, my, 1.5), line=.035, bevel=0); box('mn2', (1.5, 1.5, .22), T(CREAM), (mx, my, 6.0), line=.03); box('mn3', (.75, .75, 1.1), T('#C9764A'), (mx, my, 6.6), line=.03, bevel=0); ball('dm', (.45, .45, .5), T(TEAL), loc=(mx, my, 7.3), line=.03); decals('mz', [star(mx, q, .34, 8, .6) for q in (4.9, 3.8)], glow('#FFD77A'), loc=(0, my-.68, 0))
    return c
# ------------------------------------------------------------ vault: arches going away in the dark
def vault():
    c = z.new_col('Vault'); cols = ('#8A6A78', '#775A6C', '#66495F', '#553B53', '#442E47', '#33223A'); W, H = 7.0, 4.6
    box('vf', (10, 26, .1), T('#6E5563'), (0, 7, -.05), bevel=0, line=0); decals('vs', [rect(-5+(k % 2)*.5+i*1.0, -5+k*.9, .96, .86) for i in range(10) for k in range(26) if (i*7+k*3) % 5 < 2], T('#7F6472'), 'xy', loc=(0, 0, .004))
    for i, col in enumerate(cols):
        y = 1.6+i*2.9; plate('va', [(-8, -.5), (8, -.5), (8, 7.5), (-8, 7.5)], [[(a, b) for a, b in arch(W*.72, H)]], .7, T(col), (0, y, 0), line=.03)
    decals('vb', [rect(-9, 0, 18, 9)], flat('#170D24'), loc=(0, 19.2, 0))
    for sx in (-1, 1): box('vw', (.3, 9, 7.5), T('#8A6A78'), (sx*4.4, -2.6, 3.7), bevel=0, line=0); lathe('jar', [(.1, 0), (.26, .05), (.36, .35), (.3, .62), (.16, .74), (.2, .82), (.05, .84)], T('#A0553A'), loc=(sx*3.1, .7, 0), line=.016)
    for o in c.objects: o.visible_shadow = False
    return c
def rings(n=7):
    """Sound waves of the echo: thin rings facing the camera, scaled by the shot."""
    c = z.new_col('Echo'); out = []
    for i in range(n):
        k = 96; v = [(r*math.cos(2*math.pi*j/k), 0, r*math.sin(2*math.pi*j/k)) for r in (1, 1.05) for j in range(k)]; o = add('echo', v, [(j, (j+1) % k, k+(j+1) % k, k+j) for j in range(k)], glow('#FFC46B'), line=0); out.append(o)
    return c, out
# ------------------------------------------------------------ bathroom
def bath():
    c = z.new_col('Bath'); Y = 1.5; q = .36; by = {k: [] for k in ('#1E7F86', '#F4E3C1', '#2C4F93')}; ks = list(by)
    box('bf', (7, 6, .1), T('#E7D3B8'), (0, -1.2, -.05), bevel=0, line=0); box('bw', (7, .2, 4.8), T('#BFE3DC'), (0, Y+.1, 2.4), bevel=0, line=0)
    for i in range(-10, 10):
        for k in range(4): by[ks[(i+2*k) % 3]].append(rect(i*q+.01, k*q+.01, q-.02, q-.02))
    decals('gr', [rect(-3.5, 0, 7, 4*q)], T('#CDB893'), loc=(0, Y-.002, 0)); [decals('bt', v, T(k), loc=(0, Y-.006, 0)) for k, v in by.items()]; decals('bs', [star(i*q+q/2, k*q+q/2, .11, 8, .62) for i in range(-10, 10) for k in range(4) if (i+k) % 2], T('#F2B632'), loc=(0, Y-.012, 0)); box('bl', (7, .1, .1), T(WOOD2), (0, Y-.04, 4*q+.05), line=.01)
    plate('mir', [(a*1.18, 1.72+b*1.1) for a, b in arch(1.45, 1.75)], [[(a, 1.8+b) for a, b in arch(1.45, 1.75)]], .1, T('#F2B632'), (0, Y-.06, 0)); decals('mg', [[(a, 1.8+b) for a, b in arch(1.45, 1.75)]], flat('#DDF3F7'), loc=(0, Y-.02, 0)); decals('ms', [[(-.45, 2.1), (-.3, 2.1), (.2, 3.0), (.05, 3.0)], [(-.2, 2.1), (-.13, 2.1), (.37, 3.0), (.3, 3.0)]], flat('#FFFFFF'), loc=(0, Y-.03, 0))
    lathe('sink', [(.1, .78), (.3, .82), (.52, 1.0), (.55, 1.06), (.48, 1.06), (.3, .94), (.05, .92)], T('#FFFFFF'), sy=.72, loc=(0, Y-.5, 0), line=.016); lathe('ped', [(.2, 0), (.14, .15), (.12, .8), (.05, .82)], T('#FFFFFF'), loc=(0, Y-.4, 0), line=.014); me.tube('tap', me.curve((0, Y-.1, 1.06), (0, Y-.12, 1.42), (0, Y-.42, 1.26)), lambda t: .035, T('#C9CFDD'), line=.01)
    box('shl', (.9, .22, .05), T(WOOD), (1.45, Y-.12, 1.72), line=.01); lathe('cup', [(.05, 0), (.07, 0), (.08, .17), (.05, .17)], T('#D9572B'), loc=(1.3, Y-.13, 1.745), line=.01); box('tp', (.1, .1, .28), T('#FFFFFF'), (1.66, Y-.13, 1.88), line=.01)
    return c
def toothbrush(parent=None):
    """Toothbrush about .5 long, standing on its handle."""
    j = z.joint('tbrush', parent, (0, 0, 0)); capsule('h', .018, .022, .36, T('#1FA39A'), parent=j, loc=(0, 0, .38), line=.008); box('hd', (.04, .035, .13), T('#1FA39A'), (0, 0, .44), parent=j, bevel=.01, line=.007)
    for i in range(4): box('br', (.034, .06, .022), T('#FFFFFF' if i % 2 else '#8FD6F2'), (0, -.045, .395+i*.028), parent=j, bevel=0, line=.004)
    return j
# ------------------------------------------------------------ kite
def kite():
    """Returns (joint, tail list): a paper diamond with a ribbon tail, facing -Y."""
    c = z.new_col('Kite'); j = z.joint('kite', None, (0, 0, 0)); a, b, lo = .42, .5, -.72
    for i, (p, q, col) in enumerate((((-a, 0), (0, b), '#C8324A'), ((0, b), (a, 0), '#F2B632'), ((a, 0), (0, lo), '#1FA39A'), ((0, lo), (-a, 0), '#F47B20'))): add('kp', [(0, 0, 0), (p[0], 0, p[1]), (q[0], 0, q[1])], [(0, 1, 2)], T(col), parent=j, line=0)
    for p, q in (((-a, 0), (a, 0)), ((0, b), (0, lo))): me.tube('stk', [(p[0]+(q[0]-p[0])*i/6, -.012, p[1]+(q[1]-p[1])*i/6) for i in range(7)], lambda t: .012, T(WOOD2), n=6, parent=j, line=0)
    E = [(-a, 0), (0, b), (a, 0), (0, lo), (-a, 0)]
    for p, q in zip(E, E[1:]): me.tube('edge', [(p[0]+(q[0]-p[0])*i/4, 0, p[1]+(q[1]-p[1])*i/4) for i in range(5)], lambda t: .012, flat('#2A2230'), n=6, parent=j, line=0)
    tail = []
    for i in range(7): t = add('bow', [(0, 0, 0), (-.09, 0, .05), (-.09, 0, -.05), (.09, 0, .05), (.09, 0, -.05)], [(0, 1, 2), (0, 4, 3)], T(('#C8324A', '#F2B632', '#1FA39A')[i % 3]), parent=j, loc=(.03*math.sin(i*1.5), 0, lo-.12-.17*i), line=0); tail.append(t)
    return c, j, tail
def place(x, y=0):
    """Centre the sky behind a set."""
    SKY['root'].location = (x, y, 0)
