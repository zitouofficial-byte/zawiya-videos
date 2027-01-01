"""Prompt 2 pictures. usage: look.py OUTDIR faces|room [W H samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, zawi as z
out, what = sys.argv[1:3]; W, H, S = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (640, 360, 6)
os.makedirs(out, exist_ok=True)
if what == 'faces':
    s = z.setup(W, H, S); h = z.Hero(); z.new_col('bg'); z.decals('bg', [z.rect(-9,-6,18,14)], z.flat('#FBE3C4'), loc=(0,5,0))
    for e, look, p in (('happy',(0,0),dict(armL=(20,125,0),elbowL=40,armR=(20,125,0),elbowR=40,head=(0,5,0))), ('surprised',(0,.1),dict(armL=(35,50,0),elbowL=80,armR=(35,50,0),elbowR=80)),
                       ('scared',(.3,-.1),dict(armL=(40,62,0),elbowL=120,armR=(40,62,0),elbowR=120,head=(5,0,0))), ('proud',(0,0),dict(armL=(-25,42,0),elbowL=85,armR=(-25,42,0),elbowR=85,head=(-6,-5,0)))):
        h.pose(**p); h.expr(e, look=look); z.cam((0,-5.6,1.75),(0,0,1.45),56); z.render(f'{out}/face_{e}.png')
else:
    s = z.setup(W, H, S); z.room(); h = z.Hero(); h.pose(armL=(12,120,0),elbowL=35,armR=(-10,22,0),elbowR=40,head=(0,-4,-6)); h.expr('happy'); h.root.rotation_euler.z = z.R(-8); h.root.location = (.55,-.3,0)
    z.cam((-.1,-5.6,1.9),(0.1,1,1.45),27); z.render(f'{out}/room.png')
    bpy.ops.wm.save_as_mainfile(filepath=f'{out}/zawi_room.blend', compress=True)
