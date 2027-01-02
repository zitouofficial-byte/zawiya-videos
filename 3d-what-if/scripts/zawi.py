"""Zawi (hero) + Moroccan bedroom, cartoon shaded, built entirely from code. Units ~ metres, hero faces -Y."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
R = math.radians
INK = (.022, .012, .05)
MATS = {}

def hexc(h):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v)

def mood_node(nt):
    """One colour shared by every material: mood() changes it to turn day into evening or night."""
    g = bpy.data.node_groups.get('mood')
    if not g:
        g = bpy.data.node_groups.new('mood', 'ShaderNodeTree'); g.interface.new_socket('c', in_out='OUTPUT', socket_type='NodeSocketColor')
        v = g.nodes.new('ShaderNodeRGB'); v.name = 'tint'; v.outputs[0].default_value = (1, 1, 1, 1); g.links.new(v.outputs[0], g.nodes.new('NodeGroupOutput').inputs[0])
    n = nt.nodes.new('ShaderNodeGroup'); n.node_tree = g; m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; nt.links.new(n.outputs[0], m.inputs[1]); return m
def mood(c=(1, 1, 1)):
    g = bpy.data.node_groups.get('mood')
    if g: g.nodes['tint'].outputs[0].default_value = (*c, 1)

def toon(h):
    """Two-step cartoon shading: lit colour / purple-ish shadow colour."""
    if h in MATS: return MATS[h]
    c = hexc(h); m = bpy.data.materials.new('toon'+h); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1)
    s = N('ShaderNodeShaderToRGB'); r = N('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position = .40; e[1].position = .46
    e[0].color = (c[0]*.50, c[1]*.44, c[2]*.66, 1); e[1].color = (*c, 1)
    em = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial')
    L(d.outputs[0], s.inputs[0]); L(s.outputs[0], r.inputs[0]); mx = mood_node(nt); L(r.outputs[0], mx.inputs[0]); L(mx.outputs[0], em.inputs[0]); L(em.outputs[0], o.inputs[0])
    MATS[h] = m; return m

def flat(h, k=1, name='flat'):
    key = name+h+str(k)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*hexc(h), 1); em.inputs[1].default_value = k
    if name == 'flat': mx = mood_node(nt); mx.inputs[0].default_value = hexc(h); nt.links.new(mx.outputs[0], em.inputs[0])  # any other name (e.g. 'glow') stays bright at night
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs[0]); MATS[key] = m; return m

def ink():
    if 'ink' in MATS: return MATS['ink']
    m = flat('#000000', 1, 'ink'); m.node_tree.nodes['Emission'].inputs[0].default_value = (*INK, 1)
    m.use_backface_culling = True; m.use_backface_culling_shadow = True
    MATS['ink'] = m; return m

COL = None
def add(name, verts, faces, mat, parent=None, loc=(0, 0, 0), smooth=False, line=.014, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (COL or bpy.context.scene.collection).objects.link(o)
    o.location = loc; o.parent = parent; me.materials.append(mat)
    if smooth: me.shade_smooth()
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if line: outline(o, line)
    return o

def outline(o, t):
    o.data.materials.append(ink()); m = o.modifiers.new('ink', 'SOLIDIFY')
    m.thickness = t; m.offset = 1; m.use_flip_normals = True; m.use_rim = False
    m.material_offset = len(o.data.materials)-1

def bm_add(name, bm, mat, **k):
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
    v = [x.co.copy() for x in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me)
    return add(name, v, f, mat, **k)

def ball(name, r, mat, seg=32, rot=None, off=(0, 0, 0), **k):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=1)
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bm.transform(Matrix.Translation(off) @ (rot or Matrix()) @ Matrix.Diagonal((*r, 1))); k.setdefault('smooth', True)
    return bm_add(name, bm, mat, **k)

def box(name, size, mat, loc=(0, 0, 0), bevel=.02, **k):
    x, y, z = [s/2 for s in size]
    v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    return add(name, v, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], mat, loc=loc, bevel=bevel, **k)

def lathe(name, prof, mat, n=32, sy=1, **k):
    v, f = [], []
    for r, z in prof:
        for i in range(n): a = 2*math.pi*i/n; v.append((r*math.cos(a), r*math.sin(a)*sy, z))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
    f += [tuple(range(n)), tuple(range((len(prof)-1)*n, len(prof)*n))]; k.setdefault('smooth', True)
    return add(name, v, f, mat, **k)

def capsule(name, r1, r2, length, mat, **k):
    """From the joint (0,0,0) down -Z."""
    p = [(r2*math.sin(a), -length-r2*math.cos(a)) for a in [R(x) for x in range(5, 91, 17)]]
    p += [(r1*math.cos(a), r1*math.sin(a)) for a in [R(x) for x in range(0, 86, 17)]]
    return lathe(name, p, mat, n=20, **k)

def decals(name, polys, mat, plane='xz', **k):
    """Flat shapes on a wall/floor: many polygons, one mesh."""
    v, f = [], []
    for p in polys:
        f.append(tuple(range(len(v), len(v)+len(p))))
        v += [(a, 0, b) if plane == 'xz' else (a, b, 0) if plane == 'xy' else (0, a, b) for a, b in p]
    k.setdefault('line', 0); return add(name, v, f, mat, **k)

def star(cx, cz, r, n=8, q=.6, rot=0):
    return [(cx+(r if i % 2 == 0 else r*q)*math.cos(math.pi*i/n+rot), cz+(r if i % 2 == 0 else r*q)*math.sin(math.pi*i/n+rot)) for i in range(2*n)]
def rect(x, z, w, h): return [(x, z), (x+w, z), (x+w, z+h), (x, z+h)]

def joint(name, parent, loc):
    o = bpy.data.objects.new(name, None); o.empty_display_size = .05; COL.objects.link(o); o.parent = parent; o.location = loc; return o

def new_col(n):
    global COL
    COL = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(COL); return COL

# ---------------------------------------------------------------- HERO
HX, HY, HZ = .62, .57, .58
def on_head(x, z, off): return (x, -HY*math.sqrt(max(.02, 1-(x/HX)**2-(z/HZ)**2))-off, z)
def patch(name, pts, mat, parent, off=.012, rings=7, line=0):
    n = len(pts); cx = sum(p[0] for p in pts)/n; cz = sum(p[1] for p in pts)/n
    v = [on_head(cx, cz, off)]; f = []
    for r in range(1, rings+1):
        for x, z in pts: v.append(on_head(cx+(x-cx)*r/rings, cz+(z-cz)*r/rings, off))
    for i in range(n):
        j = (i+1) % n; f.append((0, 1+i, 1+j))
        for r in range(rings-1): a = 1+r*n; f.append((a+i, a+n+i, a+n+j, a+j))
    return add(name, v, f, mat, parent=parent, line=line)
def stroke(name, pts, w, mat, parent, off=.014):
    v, f = [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]; dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz)
        t = i/(len(pts)-1); ww = w*(.35+.65*math.sin(math.pi*t)**.5)
        nx, nz = -dz/l*ww, dx/l*ww; v += [on_head(x+nx, z+nz, off), on_head(x-nx, z-nz, off)]
    for i in range(len(pts)-1): f.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    return add(name, v, f, mat, parent=parent, line=0)

SKIN, HOOD, HOOD2, PANT, BELGHA, HAIR = '#E2A06E', '#1FA39A', '#F2E6CF', '#39407E', '#F7C531', '#2B1B2E'
class Hero:
    HIP = .61
    EXPR = {  # brow height, brow tilt(+ = worried), lid 0..1, pupil scale, mouth
        'happy':     (.02, 4, .0, 1.0, 'happy'),
        'surprised': (.10, 8, .0, .62, 'o'),
        'scared':    (.05, 24, .0, .42, 'teeth'),
        'proud':     (.03, -14, .46, 1.0, 'smirk'),
        'neutral':   (.0, 0, .08, 1.0, 'smile'),
        'angry':     (-.05, -26, .25, .9, 'frown'),
    }
    def __init__(s):
        new_col('Zawi'); W = .02
        s.root = joint('root', None, (0, 0, 0)); s.hips = joint('hips', s.root, (0, 0, .61))
        s.chest = joint('chest', s.hips, (0, 0, .1)); T = toon
        # hoodie
        lathe('torso', [(.05,-.16),(.27,-.15),(.315,-.1),(.325,0),(.30,.2),(.255,.38),(.19,.46),(.05,.49)], T(HOOD), sy=.8, parent=s.chest, line=W)
        lathe('hem', [(.05,-.19),(.285,-.19),(.335,-.17),(.335,-.09),(.3,-.07),(.05,-.07)], T(HOOD2), sy=.8, parent=s.chest, line=W)
        ball('hood', (.30,.24,.12), T('#178680'), parent=s.chest, loc=(0,.07,.47), line=W)
        # corner-bracket logo of the channel
        decals('logo', [[(-.1,.1),(.1,.1),(.1,.15),(-.1,.15)], [(.05,-.05),(.1,-.05),(.1,.11),(.05,.11)]], flat('#F47B20'), parent=s.chest, loc=(0,-.272,.13), line=0).rotation_euler.x = R(-9)
        for sx in (-1, 1):
            capsule('string', .014, .02, .06, T(HOOD2), parent=s.chest, loc=(sx*.1,-.2,.40), line=.01).rotation_euler.x = R(-16)
        # legs
        s.leg, s.knee, s.foot = {}, {}, {}
        for k, sx in (('L', 1), ('R', -1)):
            s.leg[k] = joint('leg'+k, s.hips, (sx*.15, 0, -.02)); capsule('thigh', .125, .105, .24, T(PANT), parent=s.leg[k], line=W)
            s.knee[k] = joint('knee'+k, s.leg[k], (0, 0, -.24)); capsule('shin', .105, .085, .2, T(PANT), parent=s.knee[k], line=W)
            s.foot[k] = joint('foot'+k, s.knee[k], (0, 0, -.22)); F = s.foot[k]
            ball('belgha', (.11,.2,.085), T(BELGHA), parent=F, loc=(0,-.075,-.02), line=W)
            box('sole', (.19,.36,.035), T('#B5651D'), parent=F, loc=(0,-.075,-.088), bevel=.016, line=.014)
            ball('tip', (.035,.06,.035), T(BELGHA), parent=F, loc=(0,-.275,.005), line=.014)
        # arms
        s.arm, s.elbow, s.hand = {}, {}, {}
        for k, sx in (('L', 1), ('R', -1)):
            s.arm[k] = joint('arm'+k, s.chest, (sx*.235, 0, .34)); capsule('upper', .095, .085, .25, T(HOOD), parent=s.arm[k], line=W)
            s.elbow[k] = joint('elbow'+k, s.arm[k], (0, 0, -.25)); capsule('fore', .085, .09, .2, T(HOOD), parent=s.elbow[k], line=W)
            lathe('cuff', [(.05,-.28),(.088,-.28),(.1,-.265),(.1,-.215),(.088,-.2),(.05,-.2)], T(HOOD2), n=20, parent=s.elbow[k], line=W)
            s.hand[k] = joint('hand'+k, s.elbow[k], (0, 0, -.29)); H = s.hand[k]
            ball('palm', (.06,.095,.095), T(SKIN), parent=H, loc=(0,0,-.07), line=W)
            for i, a in enumerate((-26, 0, 26)):
                c = capsule('finger', .037, .034, .085, T(SKIN), parent=H, loc=(0,math.sin(R(a))*.1,-.1-.03*math.cos(R(a))), line=.016); c.rotation_euler.x = R(a*.8)
            c = capsule('thumb', .036, .033, .07, T(SKIN), parent=H, loc=(0,-.075,-.045), line=.016); c.rotation_euler.x = R(-66)
        # head
        s.head = joint('head', s.chest, (0, -.01, .47)); s.face = joint('face', s.head, (0, 0, .52)); H = s.face
        capsule('neck', .1, .1, .1, T(SKIN), parent=s.head, loc=(0,0,.06), line=W)
        ball('skull', (HX,HY,HZ), T(SKIN), seg=64, parent=H, line=.026)
        for sx in (-1, 1):
            ball('ear', (.075,.06,.11), T(SKIN), parent=H, loc=(sx*.625,.02,-.06), line=W)
            patch('blush', [(sx*.37+.075*math.cos(a), -.2+.045*math.sin(a)) for a in [R(x) for x in range(0,360,20)]], flat('#E58263'), H, off=.006)
        ball('nose', (.052,.05,.045), T('#D48A58'), parent=H, loc=(0,-.585,-.07), line=.013)
        # curls: one cap under many balls
        random.seed(4)
        pts = []
        for i in range(400):
            z = 1-2*(i+.5)/400; a = i*2.39996; r = math.sqrt(1-z*z); p = Vector((r*math.cos(a), r*math.sin(a), z))
            edge = .83 if p.y < -.3 else .83-(p.y+.3)*1.35
            if p.z > edge and all((p-q).length > .27 for q in pts): pts.append(p)
        bm = bmesh.new()
        for p in pts:
            r = random.uniform(.125, .16)
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r, matrix=Matrix.Translation((p.x*HX*.99, p.y*HY*.99, p.z*HZ*1.04)))
        bm_add('curls', bm, T(HAIR), parent=H, smooth=True, line=.014)
        s.eye, s.pupil, s.lid, s.brow = {}, {}, {}, {}
        for k, sx in (('L', 1), ('R', -1)):
            e = s.eye[k] = joint('eye'+k, H, (sx*.215, -.485, .03)); e.rotation_euler.z = R(sx*17)
            ball('white', (.155,.07,.185), flat('#FFFFFF'), parent=e, line=.015)
            p = s.pupil[k] = joint('pupil'+k, e, (-sx*.02, -.068, 0))
            ball('iris', (.07,.016,.085), flat('#22131F'), parent=p, line=0)
            ball('glint', (.023,.01,.028), flat('#FFFFFF'), parent=p, loc=(.022,-.008,.03), line=0)
            # eyelid: slab clipped to the eye shape, scaled from the top
            l = s.lid[k] = joint('lid'+k, e, (0, 0, .195)); n = 24; v, f = [], []
            prof = [(.0), .25, .5, .75, 1.]
            for t in prof:
                for i in range(n+1):
                    a = math.pi*i/n; x = .164*math.cos(a); top = .195*math.sin(a); z = top*(1-t)+0*t
                    y = -math.sqrt(max(0, 1-(x/.166)**2-(z/.198)**2))*.105; v.append((x, y, z-.195))
            for j in range(4):
                for i in range(n): q = j*(n+1)+i; f.append((q, q+1, q+n+2, q+n+1))
            add('lidm', v, f, T(SKIN), parent=l, line=0, smooth=True)
            add('lash', [(*c,) for i in range(n+1) for c in ((.166*math.cos(math.pi*i/n), -math.sqrt(max(0,1-(math.cos(math.pi*i/n))**2*.97))*.112, -.190), (.166*math.cos(math.pi*i/n), -math.sqrt(max(0,1-(math.cos(math.pi*i/n))**2*.97))*.112, -.204))], [(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)], flat('#160C1F'), parent=l, line=0)
            b = s.brow[k] = joint('brow'+k, H, (sx*.215, -.53, .275))
            bar = capsule('browm', .033, .024, .15, T(HAIR), parent=b, loc=(-sx*.075,0,0), line=0); bar.rotation_euler = (0, R(-sx*90), R(sx*16))
        D, TE, TG = flat('#4A1020'), flat('#FFFFFF'), flat('#E8596B'); M = s.mouth = {}
        def grp(n): M[n] = joint('mouth_'+n, H, (0, 0, 0)); return M[n]
        arc = lambda w, z, h, a0, a1, n=20: [(w*math.cos(R(a0+(a1-a0)*i/n)), z+h*math.sin(R(a0+(a1-a0)*i/n))) for i in range(n+1)]
        def hole(pts, g, k=.016):
            c = (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts))
            hw = max(abs(p[0]-c[0]) for p in pts); hh = max(abs(p[1]-c[1]) for p in pts); big = [(c[0]+(x-c[0])*(1+k/hw), c[1]+(z-c[1])*(1+k/hh)) for x, z in pts]
            patch('rim', big, flat('#160C1F'), g, off=.009); patch('in', pts, D, g, off=.013)
        g = grp('happy'); hole(arc(.19,-.215,.19,180,360), g); patch('tg', arc(.10,-.345,.05,0,360), TG, g, .017); patch('te', [(-.165,-.22),(.165,-.22),(.15,-.262),(-.15,-.262)], TE, g, .017)
        g = grp('o'); hole(arc(.095,-.285,.125,0,360), g); patch('tg', arc(.058,-.355,.04,0,360), TG, g, .017)
        g = grp('teeth'); w = [(x/10*.2, -.215+.014*math.sin(x*.63)) for x in range(-10, 11)]; hole(w+[(x*.95, z-.115) for x, z in reversed(w)], g, .012); 
        patch('te', [(x*.93,z-.012) for x, z in w]+[(x*.88, z-.103) for x, z in reversed(w)], TE, g, .017)
        stroke('mid', [(x*.9, z-.057) for x, z in w], .006, flat('#160C1F'), g, .021)
        for x in (-.11,-.037,.037,.11): stroke('gap', [(x,-.222),(x,-.27),(x,-.322)], .005, flat('#160C1F'), g, .021)
        g = grp('smirk'); stroke('l', [(-.13+.3*i/14, -.285+.10*(i/14)**2.2-.03*math.sin(math.pi*i/14)) for i in range(15)], .016, flat('#160C1F'), g); stroke('d', [(.15,-.15),(.19,-.175),(.195,-.215)], .010, flat('#160C1F'), g)
        g = grp('smile'); stroke('l', arc(.13,-.22,.07,195,345), .015, flat('#160C1F'), g)
        g = grp('frown'); stroke('l', arc(.12,-.33,.07,20,160), .016, flat('#160C1F'), g)
        s.pose(); s.expr('neutral')

    def _k(s, o, path, f):
        if f is not None: o.keyframe_insert(path, frame=f)
    def expr(s, name, f=None, look=(0, 0), lid=None):
        bh, bt, ld, ps, mo = s.EXPR[name]; ld = ld if lid is None else lid
        for k, sx in (('L', 1), ('R', -1)):
            s.brow[k].location.z = .275+bh; s.brow[k].rotation_euler.y = R(sx*bt)
            s.lid[k].scale.z = max(.001, ld*2); s.lid[k].children[0].hide_render = s.lid[k].children[1].hide_render = (ld < .03 and f is None)
            s.pupil[k].scale = (ps, 1, ps); s.pupil[k].location = (-sx*.02+look[0]*.055, -.068+abs(look[0])*.012+abs(look[1])*.01, look[1]*.07)
            for o, p in ((s.brow[k], 'location'), (s.brow[k], 'rotation_euler'), (s.lid[k], 'scale'), (s.pupil[k], 'scale'), (s.pupil[k], 'location')): s._k(o, p, f)
        for n, g in s.mouth.items():
            for c in g.children: c.hide_render = c.hide_viewport = n != mo; s._k(c, 'hide_render', f)
    def pose(s, f=None, **p):
        """degrees. armL=(forward, out, twist) elbowL=bend handL=(x,y,z) legL=(forward,out) kneeL=bend, head/chest=(nod,tilt,turn), hips=(x,y,dz)"""
        g = p.get
        for k, sx in (('L', 1), ('R', -1)):
            a = g('arm'+k, (6, 14, 0)); s.arm[k].rotation_euler = (R(-a[0]), R(-sx*a[1]), R(sx*(a[2] if len(a) > 2 else 0)))
            s.elbow[k].rotation_euler = (R(-g('elbow'+k, 14)), 0, 0)
            h = g('hand'+k, (0, 0, 0)); s.hand[k].rotation_euler = (R(h[0]), R(sx*h[1]), R(sx*h[2]))
            l = g('leg'+k, (0, 3)); s.leg[k].rotation_euler = (R(-l[0]), R(-sx*l[1]), 0)
            kn = g('knee'+k, 0); s.knee[k].rotation_euler.x = R(kn); s.foot[k].rotation_euler = (R(g('foot'+k, l[0]-kn)), R(sx*l[1]), R(sx*12))
            for o in (s.arm[k], s.elbow[k], s.hand[k], s.leg[k], s.knee[k], s.foot[k]): s._k(o, 'rotation_euler', f)
        for n in ('chest', 'head'):
            x, y, z = g(n, (0, 0, 0)); o = getattr(s, n); o.rotation_euler = (R(x), R(y), R(z)); s._k(o, 'rotation_euler', f)
        h = g('hips', (0, 0, 0)); s.hips.location = (h[0], h[1], s.HIP+h[2]); s._k(s.hips, 'location', f)

# ---------------------------------------------------------------- ROOM
def arch(w, h, n=24):
    """Moroccan horseshoe arch outline, base centred at the origin."""
    r = w*.56; cz = h-r; a0 = math.asin(min(1, (r*.42)/r)); a = [-a0+(math.pi+2*a0)*i/n for i in range(n+1)]
    return [(w/2, 0)]+[(r*math.cos(t), cz+r*math.sin(t)) for t in a]+[(-w/2, 0)]
def plate(name, outer, holes, depth, mat, loc, rotz=0, line=.014):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth/2
    for p in [outer]+holes:
        sp = c.splines.new('POLY'); sp.points.add(len(p)-1); sp.use_cyclic_u = True
        for q, (x, z) in zip(sp.points, p): q.co = (x, z, 0, 1)
    t = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(Matrix.Rotation(R(90), 4, 'X'))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bpy.data.objects.remove(t)
    o = bm_add(name, bm, mat, loc=loc, line=line); o.rotation_euler.z = R(rotz); return o

def room():
    col = new_col('Room'); T = toon; X, Y, H = 3.3, 2.5, 4.8; random.seed(2)
    WALL, CREAM, WOOD, WOOD2 = '#E9A98C', '#FBE8CB', '#B8713A', '#8E4F2B'
    box('floor', (2*X+.4, 7.4, .1), T('#C98B52'), (0, Y-3.6, -.05), bevel=0, line=0)
    decals('planks', [rect(-X, Y-7.2+i*.42, 2*X, .018) for i in range(18)]+[rect(-X+(i*1.37) % 6.4, Y-7.2+i*.42, .018, .42) for i in range(18)], flat('#7A4526'), 'xy', loc=(0,0,.004))
    wx, wz, ww, wh = -.75, 1.25, 1.35, 1.75
    plate('wall', [(-X,0),(X,0),(X,H),(-X,H)], [[(wx+x, wz+z) for x, z in arch(ww, wh)]], .16, T(WALL), (0,Y+.08,0), line=0)
    plate('frame', [(wx+x*1.16, wz-.08+z*1.1) for x, z in arch(ww, wh)], [[(wx+x, wz+z) for x, z in arch(ww, wh)]], .1, T(CREAM), (0,Y-.03,0))
    box('sill', (1.9,.3,.08), T(CREAM), (wx,Y-.1,wz-.09))
    for a in (-.22, .22): box('bar', (.035,.05,1.68), T(CREAM), (wx+a,Y+.06,wz+.84), line=.01, bevel=0)
    box('bar', (1.34,.05,.035), T(CREAM), (wx,Y+.06,wz+.72), line=.01, bevel=0)
    for sx in (-1, 1): box('side', (.16, 7.2, H), T('#DD9A82'), (sx*(X+.08), Y-3.6+.16, H/2), bevel=0, line=0)
    # zellige: tiles + stars, back and both side walls
    q = .33; rows = 3; cols = '#1E7F86 #F4E3C1 #2C4F93'.split()
    def band(n0, n1, plane, loc):
        by = {c: [] for c in cols}; st = []; st2 = []; gr = []
        for i in range(n0, n1):
            for j in range(rows):
                c = cols[(i+j) % 3]; by[c].append(rect(i*q+.008, j*q+.008, q-.016, q-.016))
                (st2 if c == cols[1] else st).append(star(i*q+q/2, j*q+q/2, .125, 8, .62, math.pi/8)); gr.append(star(i*q+q/2, j*q+q/2, .05, 4, .6))
        d = Vector(loc); n = Vector((0,-1,0)) if plane == 'xz' else Vector((-1 if loc[0] > 0 else 1,0,0))
        for c in cols: decals('zel', by[c], T(c), plane, loc=d+n*.006)
        decals('zs', st, T('#F4E3C1'), plane, loc=d+n*.011); decals('zs2', st2, T('#D9572B'), plane, loc=d+n*.011); decals('zg', gr, T('#F2B632'), plane, loc=d+n*.016)
    decals('grout', [rect(-X, 0, 2*X, rows*q)], T('#CDB893'), loc=(0,Y-.003,0)); band(-10, 10, 'xz', (0,Y,0))
    for sx in (-1, 1): band(-12, 7, 'yz', (sx*X,.17,0))
    box('rail', (2*X,.07,.09), T(WOOD2), (0,Y-.03,rows*q+.045))
    for sx in (-1, 1): box('rail', (.07,7,.09), T(WOOD2), (sx*(X-.03),Y-3.5,rows*q+.045))
    decals('stars', [star(-X+.3+i*.55+(j % 2)*.27, 1.35+j*.46, .06, 4, .4) for i in range(12) for j in range(8) if abs(-X+.3+i*.55+(j % 2)*.27-wx) > .95], flat('#F6C7A6'), loc=(0,Y-.004,0))
    for sx in (-1, 1): decals('stars', [star(-4+i*.55+(j % 2)*.27, 1.35+j*.46, .06, 4, .4) for i in range(11) for j in range(8)], flat('#F0B898'), 'yz', loc=(sx*(X-.004),0,0))
    # outside: medina
    decals('sky', [rect(-9,-2,18,12)], flat('#8FD6F2'), loc=(0,Y+9,0)); ball('sun', .55, flat('#FFF0B0'), loc=(-2.2,Y+8.6,5.1), line=0)
    for x, z in ((-4.3,4.3),(-.3,4.9)):
        for d, r in ((0,.42),(.5,.55),(1.05,.38)): ball('cloud', (r*1.2,.1,r*.7), flat('#FFFFFF'), loc=(x+d,Y+8.3,z), line=0)
    for x, w, h, c in ((-5.2,1.5,2.5,'#E8B07A'),(-3.7,1.4,3.1,'#D98D5B'),(-2.4,1.2,2.2,'#F0C08C'),(-1.1,1.3,2.8,'#DE9A66'),(.3,1.5,2.3,'#EBB683'),(1.8,1.5,3,'#D98D5B')):
        box('house', (w,1,h), T(c), (x,Y+6,h/2), line=.03); 
        for i in range(2): decals('win', [[(x-.25+i*.5+a*.5, h-.85+b*.5) for a, b in arch(.42,.7)]], flat('#6B3A3A'), loc=(0,Y+5.47,0))
    mx = -1.75; box('minaret', (.62,.62,4.1), T('#C9764A'), (mx,Y+6.8,2.05), line=.03); box('min2', (.72,.72,.14), T(CREAM), (mx,Y+6.8,4.1), line=.03)
    box('min3', (.34,.34,.5), T('#C9764A'), (mx,Y+6.8,4.4), line=.03); ball('dome', (.2,.2,.24), T('#1E7F86'), loc=(mx,Y+6.8,4.72), line=.025)
    decals('mz', [star(mx,3.6,.17,8,.6), star(mx,3.1,.17,8,.6)], flat('#1E7F86'), loc=(0,Y+6.46,0))
    # curtains
    rod = capsule('rod', .03, .03, 2.5, T(WOOD2), loc=(wx-1.25,Y-.2,3.28)); rod.rotation_euler.y = R(-90)
    for sx in (-1, 1):
        v, f, n = [], [], 40
        for j, z in enumerate((3.27, 2.6, 2.0, 1.75, 1.35, .95)):
            wd = (.48, .44, .3, .22, .34, .42)[j]
            for i in range(n+1): t = i/n; v.append((wx+sx*(1.2-t*wd*.95), Y-.2+.045*math.sin(t*math.pi*9), z))
        for j in range(5):
            for i in range(n): a = j*(n+1)+i; f.append((a, a+1, a+n+2, a+n+1))
        c = add('curtain', v, f, T('#F2B632'), smooth=True, line=0); m = c.modifiers.new('s', 'SOLIDIFY'); m.thickness = .03; outline(c, .014)
        box('tie', (.25,.16,.07), T('#D9572B'), (wx+sx*1.09,Y-.2,1.75), bevel=.03)
    # bed (right), head against the back wall
    bx = 2.25; box('bedbase', (1.55,2.5,.34), T(WOOD), (bx,1.15,.3), bevel=.04)
    for a in (-.68, .68): box('leg', (.12,.12,.2), T(WOOD2), (bx+a,0,.08))
    hb = [(bx+x, z) for x, z in arch(1.5,1.65)]; plate('headb', [(bx-.82,0),(bx+.82,0),(bx+.82,1.0)]+[(bx+.82*math.cos(t), 1.0+.62*math.sin(t)) for t in [math.pi*i/20 for i in range(1,20)]]+[(bx-.82,1.0)], [], .12, T(WOOD), (0,2.36,0))
    decals('hstar', [star(bx,1.2,.24,8,.62)], T(CREAM), loc=(0,2.29,0)); decals('hstar2', [star(bx,1.2,.11,8,.62)], T('#D9572B'), loc=(0,2.285,0))
    box('mattress', (1.48,2.3,.26), T(CREAM), (bx,1.15,.58), bevel=.09)
    def quilt(y0, y1, c, g=0): box('quilt', (1.6+g,y1-y0,.42+g), T(c), (bx,(y0+y1)/2,.57), bevel=.07, line=.012)
    ys = [-.06,.2,.33,.62,.74,1.02,1.15,1.42]; cc = ['#C8324A','#FBE8CB','#C8324A','#F2B632','#C8324A','#FBE8CB','#C8324A']
    for a, b, c in zip(ys, ys[1:], cc): quilt(a, b, c, .012 if c != '#C8324A' else 0)
    box('fold', (1.64,.24,.45), T(CREAM), (bx,1.5,.575), bevel=.07)
    for dx, r, c in ((-.3,8,'#FFFFFF'),(.33,-10,'#1FA39A')):
        p = ball('pillow', (.38,.12,.27), T(c), loc=(bx+dx,2.08,.95)); p.rotation_euler = (R(-22),R(r),0)
    # shelf (left back)
    sx0 = -2.45; D = Y-.24
    for a in (-.62,.62): box('post', (.07,.42,2.5), T(WOOD), (sx0+a,D,1.25))
    for z in (.1,.7,1.3,1.9,2.48): box('shelf', (1.3,.42,.07), T(WOOD), (sx0,D,z))
    box('back', (1.22,.03,2.4), T(WOOD2), (sx0,Y-.03,1.25), line=0, bevel=0)
    pal = ['#C8324A','#1FA39A','#F2B632','#2C4F93','#F4E3C1','#D9572B','#7A4B9B','#5AA04B']
    def books(x, z, n):
        for i in range(n):
            w = random.uniform(.055,.095); h = random.uniform(.3,.45); c = pal[random.randrange(8)]
            box('book', (w,.28,h), T(c), (x+w/2,D-.03,z+.035+h/2), bevel=.008, line=.01); decals('sp', [rect(x+.008,z+h*.72,w-.016,.03)], flat('#FBE8CB'), loc=(0,D-.172,0)); x += w+.008
    books(sx0-.56,.1,7); books(sx0-.56,1.3,5); books(sx0+.12,1.9,5)
    bl = ball('football', .17, T('#FFFFFF'), loc=(sx0+.35,D-.05,.32)); 
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.171)
    for v in [v.co.copy() for v in bm.verts]: pass
    sp = [v.co.copy() for v in bm.verts]; bm.free()
    for p in sp: ball('ft', (.05,.05,.012), T('#2B1B2E'), seg=12, rot=p.to_track_quat('Z','Y').to_matrix().to_4x4(), off=p*.985, loc=bl.location, line=0)
    # teapot + glasses, globe, plant
    tp = (sx0-.25,D-.06,.735); lathe('pot', [(.05,0),(.11,0),(.15,.07),(.14,.15),(.07,.22),(.08,.24),(.03,.31),(.02,.36)], T('#C9CFDD'), loc=tp, line=.012)
    c = capsule('spout', .018, .03, .16, T('#C9CFDD'), loc=(tp[0]-.22,tp[1],tp[2]+.2), line=.01); c.rotation_euler.y = R(-48)
    for i, c in enumerate(('#5AA04B','#C8324A')): lathe('glass', [(.03,0),(.04,0),(.05,.13),(.045,.13)], T(c), loc=(sx0+.15+i*.2,D-.1,.735), line=.01)
    ball('globe', .16, T('#3B8FD1'), loc=(sx0+.33,D-.04,1.56)); ball('land', (.1,.05,.07), T('#5AA04B'), loc=(sx0+.3,D-.165,1.6), line=0); ball('land', (.05,.04,.06), T('#5AA04B'), loc=(sx0+.42,D-.15,1.5), line=0); lathe('gb', [(.09,0),(.09,.03),(.02,.06)], T(WOOD2), loc=(sx0+.33,D-.04,1.335), line=.01)
    lathe('potp', [(.07,0),(.1,.18),(.12,.18),(.12,.22),(.02,.22)], T('#D9572B'), loc=(sx0-.3,D-.03,1.935), line=.012)
    for i in range(7): 
        l = ball('leaf', (.035,.012,.13), T('#4C9A4A'), seg=12, off=(0,0,.12), loc=(sx0-.3,D-.04,2.15), line=.01); l.rotation_euler = (R(22*math.sin(i*2)),R(-66+i*22),0)
    # posters
    box('poster', (.62,.03,.82), T('#26315F'), (.62,Y-.03,2.35), bevel=0); ball('pl', (.17,.015,.17), T('#F2B632'), loc=(.62,Y-.05,2.38), line=.01)
    ring = lathe('ring', [(.2,0),(.27,.008),(.2,.016)], T('#F47B20'), loc=(.62,Y-.065,2.38), line=0); ring.scale.y = .28; ring.rotation_euler = (R(90),R(18),0)
    decals('ps', [star(.62+a,2.35+b,.025,4,.4) for a, b in ((-.2,.3),(.2,.27),(-.23,-.1),(.17,-.28),(-.1,-.3),(.24,0))], flat('#FFFFFF'), loc=(0,Y-.05,0))
    # rug
    decals('rug', [rect(-1.45,-.95,2.9,1.9)], T('#F4E3C1'), 'xy', loc=(0,.25,.012)); E = .09
    decals('rb', [rect(-1.45,-.95,2.9,E), rect(-1.45,.86,2.9,E), rect(-1.45,-.95,E,1.9), rect(1.36,-.95,E,1.9)], T('#C8324A'), 'xy', loc=(0,.25,.016))
    dia = lambda x, y, a, b: [(x-a,y),(x,y-b),(x+a,y),(x,y+b)]
    decals('rd', [dia(x,0,.42,.62) for x in (-.9,0,.9)], T('#2C4F93'), 'xy', loc=(0,.25,.016)); decals('rd2', [dia(x,0,.28,.42) for x in (-.9,0,.9)], T('#F2B632'), 'xy', loc=(0,.25,.020)); decals('rd3', [dia(x,0,.13,.2) for x in (-.9,0,.9)], T('#C8324A'), 'xy', loc=(0,.25,.024))
    decals('rd4', [dia(x,y,.13,.17) for x in (-.45,.45) for y in (-.62,.62)], T('#D9572B'), 'xy', loc=(0,.25,.016))
    decals('fr', [rect(sx*1.45+(0 if sx > 0 else -.12), -.94+i*.1, .12, .035) for sx in (-1,1) for i in range(19)], T('#F4E3C1'), 'xy', loc=(0,.25,.012))
    # leather pouf, lantern, desk with computer on the left
    lathe('pouf', [(.05,0),(.34,0),(.42,.1),(.42,.24),(.34,.34),(.05,.36)], T('#C0602C'), loc=(1.0,1.75,0)); decals('pf', [star(0,0,.28,8,.62)], T('#F2B632'), 'xy', loc=(1.0,1.75,.363))
    lx, ly = 1.55, .9; capsule('chain', .012, .012, 2.2, T(WOOD2), loc=(lx,ly,5.25), line=.008)
    lathe('lan', [(.02,.5),(.12,.38),(.1,.36),(.2,.2),(.2,.05),(.1,-.1),(.03,-.16)], T('#E0A030'), n=8, loc=(lx,ly,2.6), smooth=False)
    for i in range(8):
        a = math.pi*(i+.5)/4; g = decals('lg', [[(x,z) for x, z in dia(0,0,.05,.065)]], flat('#FFF2B0' if i % 2 else '#FF7A59'), loc=(lx+.19*math.cos(a),ly+.19*math.sin(a),2.725)); g.rotation_euler.z = a+R(90)
    box('desk', (.75,1.5,.07), T(WOOD), (-2.88,.55,.95)); 
    for y in (-.1,1.2): box('dl', (.6,.07,.92), T(WOOD2), (-2.88,y,.46))
    m = box('mon', (.06,.8,.5), T('#3A3550'), (-3.05,.55,1.38), bevel=.02); decals('scr', [rect(-.36,-.2,.72,.4)], flat('#FFD9B8'), 'yz', loc=(-3.015,.55,1.38)); decals('sbr', [rect(-.02,.06,.16,.04), rect(.10,-.08,.04,.15)], flat('#F47B20'), 'yz', loc=(-3.01,.5,1.38)); box('ms', (.08,.1,.16), T('#3A3550'), (-3.05,.55,1.06)); box('kb', (.18,.5,.03), T('#F4E3C1'), (-2.75,.55,1.0), bevel=.01)
    lathe('mug', [(.05,0),(.055,.14),(.045,.14)], T('#D9572B'), loc=(-2.75,1.1,.985), line=.012)
    for o in col.objects:  # walls must not put the room in the dark
        if o.name.split('.')[0] in ('wall', 'side', 'rail'): o.visible_shadow = False
    return col

def setup(w=1280, h=720, samples=8):
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = samples
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.fps = 30; s.view_settings.view_transform = 'Standard'
    s.render.use_persistent_data = True
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (1,1,1,1); b.inputs[1].default_value = .22
    nt = wd.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); sky = nt.nodes.new('ShaderNodeBackground'); mx = nt.nodes.new('ShaderNodeMixShader')  # above the walls the camera sees a ceiling colour, not grey
    sky.inputs[0].default_value = (*hexc('#7A4A52')[:3], 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(sky.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 2.6; l.angle = R(2); o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); o.rotation_euler = (R(50), R(-20), 0)
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o
    return s
def cam(loc, target, lens=35, f=None):
    o = bpy.context.scene.camera; o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.data.lens = lens
    if f is not None: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.data.keyframe_insert('lens', frame=f)
def render(path):
    s = bpy.context.scene; s.render.filepath = path; bpy.ops.render.render(write_still=True)
