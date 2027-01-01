"""Prompt 1: red rubber ball, wooden floor, three bounces. usage: ball_test.py OUTDIR START STEP"""
import bpy, sys, math, os, time
out, start, step = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 8
s.render.resolution_x, s.render.resolution_y = 1280, 720
s.render.fps = 24; s.frame_start, s.frame_end = 1, 120
s.view_settings.view_transform = 'Standard'
def mat(n, c, r=.5):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    return m
woods = [mat(f'w{i}', c, .45) for i, c in enumerate([(.36,.17,.07),(.42,.21,.09),(.31,.14,.055),(.39,.19,.08)])]
for i in range(-9, 10):
    for j in range(-4, 5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(j*3+(i % 3), i*.6, -.05)); o = bpy.context.object
        o.scale = (2.98, .585, .1); o.data.materials.append(woods[(i*7+j*3) % 4])
R = .5
bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=64, ring_count=32); ball = bpy.context.object
bpy.ops.object.shade_smooth(); ball.data.materials.append(mat('red', (.75,.02,.02), .3))
# physics: drop from h0, then bounces with restitution e
g, e, h0, fps = 9.8, .72, 3.2, 24
hits = [math.sqrt(2*h0/g)]; v = g*hits[0]; vs = []
for _ in range(3):
    v *= e; vs.append(v); hits.append(hits[-1]+2*v/g)
def state(t):
    if t < hits[0]: return h0-.5*g*t*t
    for k in range(3):
        if t < hits[k+1]:
            d = t-hits[k]; return vs[k]*d-.5*g*d*d
    return 0
for f in range(1, 121):
    t = (f-1)/fps; h = state(t)
    near = min((abs(t-x), i) for i, x in enumerate(hits))
    sq = .24*(.72**near[1])*max(0, 1-near[0]/.07)
    sz = 1-sq; sx = 1/math.sqrt(sz)
    x = -1.9+min(t, 3.6)*1.0 - (max(0, 3.6-t)**2*0)
    ball.location = (x, 0, h+R*sz); ball.scale = (sx, sx, sz)
    ball.keyframe_insert('location', frame=f); ball.keyframe_insert('scale', frame=f)
bpy.ops.object.light_add(type='AREA', location=(-3, -3, 6)); l = bpy.context.object
l.data.energy = 550; l.data.size = 3; l.rotation_euler = (math.radians(32), math.radians(-26), 0)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.55,.62,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
bpy.ops.object.camera_add(location=(0, -9, 2.6), rotation=(math.radians(81), 0, 0)); s.camera = bpy.context.object; s.camera.data.lens = 38
os.makedirs(out, exist_ok=True)
done = 0
for f in range(start, 121, step):
    p = f'{out}/{f:04d}.png'
    if os.path.exists(p): continue
    if done >= int(os.environ.get('CHUNK', 0) or 10**9): break
    done += 1
    s.frame_set(f); s.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time()-t, 2), flush=True)
