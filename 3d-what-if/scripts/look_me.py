"""usage: look_me.py OUTDIR faces|turn|room [W H samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, zawi as z, me
out, what = sys.argv[1:3]; W, H, S = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (400, 400, 6)
os.makedirs(out, exist_ok=True); s = z.setup(W, H, S)
if what == 'room': z.room()
h = me.Me()
if what != 'room': z.new_col('bg'); z.decals('bg', [z.rect(-15,-9,30,20)], z.flat('#E8B9A0'), loc=(0,6,0))
if what == 'faces':
    z.cam((0,-6,2.05),(0,0,1.98),108)
    for e, p in (('happy',dict(armL=(25,120,0),elbowL=40,armR=(25,120,0),elbowR=40,head=(0,5,0))),('surprised',dict(armL=(35,45,0),elbowL=95,armR=(35,45,0),elbowR=95)),('scared',dict(armL=(45,50,0),elbowL=125,armR=(45,50,0),elbowR=125,head=(5,0,0))),('proud',dict(head=(-6,-5,0)))):
        h.pose(**p); h.expr(e); z.render(f'{out}/1_{e}.png')
elif what == 'turn':
    h.pose(armL=(4,18,0), armR=(4,18,0)); z.cam((0,-9,1.45),(0,0,1.32),100)
    for n, a in (('a_front',0),('b_side',80),('c_back',180)): h.root.rotation_euler.z = z.R(a); z.render(f'{out}/2_{n}.png')
else:
    h.pose(armL=(40,105,0), elbowL=8, armR=(40,20,0), elbowR=70, head=(0,-3,16), chest=(0,0,4)); h.point('L'); h.expr('happy', look=(.6,.2)); h.root.location = (.3,-.3,.02)
    z.cam((-.1,-5.8,1.9),(.1,1,1.5),27); z.render(f'{out}/room.png'); bpy.ops.wm.save_as_mainfile(filepath=f'{out}/me_room.blend', compress=True)
