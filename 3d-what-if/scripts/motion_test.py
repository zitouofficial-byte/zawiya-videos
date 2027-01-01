"""Acting test: Zawi lies ("yes, I did it!"), then pops down to half size. usage: motion_test.py OUTDIR START STEP [W H samples]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, zawi as z
out, a, step = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); W, H, S = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (960, 540, 6)
END = 96
s = z.setup(W, H, S); s.render.fps = 24; z.room(); import me; h = z.Hero() if os.environ.get('HERO') == 'zawi' else me.Me(); h.root.location = (.35, -.2, .02)
P, E = h.pose, h.expr
rest = dict(armL=(8,16,0), elbowL=18, armR=(8,16,0), elbowR=18)
# 1 listening to mum (off screen, his left)
P(1, **rest, head=(0,4,14)); E('neutral', 1, (.7,.1)); P(10, **rest, head=(2,9,20), chest=(0,2,5)); E('neutral', 10, (.9,.1))
# 2 the lie: chest out, hand up, two nods
lie = dict(armL=(25,70,0), elbowL=105, armR=(-22,40,0), elbowR=85)
P(15, **rest, head=(8,0,8), hips=(0,0,-.05), kneeL=12, legL=(6,3), kneeR=12, legR=(6,3))
P(21, **lie, head=(-10,-5,0), chest=(-5,0,0)); E('proud', 18); P(26, **lie, head=(6,-5,0), chest=(-4,0,0)); P(31, **lie, head=(-8,-5,0), chest=(-5,0,0)); P(36, **lie, head=(3,-5,0), chest=(-4,0,0)); P(41, **lie, head=(-4,-4,0), chest=(-4,0,0)); E('proud', 41)
# 3 something is wrong: look down, then pop
P(46, **rest, head=(12,0,0)); E('scared', 44, (0,-.8)); E('scared', 50, (0,-.8))
P(51, armL=(20,35,0), elbowL=60, armR=(20,35,0), elbowR=60, head=(14,0,0), hips=(0,0,-.09), legL=(18,4), kneeL=36, legR=(18,4), kneeR=36)
fly = dict(armL=(10,120,0), elbowL=20, armR=(10,120,0), elbowR=20, legL=(12,18), kneeL=30, legR=(-8,18), kneeR=30)
P(55, **fly, head=(-10,0,0)); P(60, **fly, head=(-6,0,0)); E('surprised', 54)
P(65, **rest, hips=(0,0,-.09), legL=(18,6), kneeL=36, legR=(18,6), kneeR=36, head=(8,0,0)); P(69, **rest, head=(0,0,0))
# 4 looks at the giant room
hands = dict(armL=(38,48,0), elbowL=95, armR=(38,48,0), elbowR=95)
P(74, **hands, head=(-10,0,-26)); E('surprised', 72, (-.8,.5)); P(81, **hands, head=(-10,0,-26)); E('surprised', 80, (-.8,.5))
P(86, **hands, head=(-12,0,26)); E('scared', 84, (.8,.5)); P(96, **hands, head=(-13,3,24)); E('scared', 96, (.8,.5))
def root(f, sc, zz, sq=1):
    h.root.scale = (sc/math.sqrt(sq), sc/math.sqrt(sq), sc*sq); h.root.location.z = .02+zz
    h.root.keyframe_insert('scale', frame=f); h.root.keyframe_insert('location', frame=f)
root(1,1,0); root(48,1,0); root(51,1,0,.86); root(54,.86,.28,1.15); root(57,.55,.30,1.1); root(60,.46,.20); root(64,.45,0,1); root(65,.45,0,.80); root(68,.45,0,1.08); root(71,.45,0); 
z.cam((.15,-4.6,1.75),(.3,0,1.5),28,1); z.cam((.25,-4.0,1.7),(.35,0,1.58),28,44); z.cam((.25,-4.0,1.5),(.35,0,1.55),25,54); z.cam((.15,-2.9,.5),(.32,0,.74),28,70); z.cam((.18,-2.3,.45),(.33,0,.74),28,96)
if hasattr(h, 'sway'):  # hair follows a little late, and flies up in the jump
    for f, sd, fw in ((1,0,0),(13,-10,0),(20,6,0),(24,0,14),(29,0,-12),(34,0,12),(39,0,-8),(46,0,0),(52,0,16),(56,0,-26),(62,0,18),(67,0,-14),(72,0,6),(77,14,0),(82,0,0),(88,-16,0),(93,4,0),(96,0,0)): h.sway(f, sd, fw)
os.makedirs(out, exist_ok=True)
done = 0
for f in range(a, END+1, step):
    p = f'{out}/{f:04d}.png'
    if os.path.exists(p): continue
    if done >= int(os.environ.get('CHUNK', 0) or 10**9): break
    done += 1
    s.frame_set(f); t = time.time(); z.render(p); print('FRAME', f, round(time.time()-t, 2), flush=True)
