"""Render every frame in short-lived processes: software EEVEE segfaults after a few dozen renders.
usage: render_all.py SCRIPT OUTDIR NFRAMES [extra args for SCRIPT]"""
import os, subprocess, sys, threading
script, out, n, extra = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
JOBS = int(os.environ.get('JOBS', 2)); env = dict(os.environ, CHUNK='12'); missing = lambda i: [f for f in range(i, n+1, JOBS) if not os.path.exists(f'{out}/{f:04d}.png')]
def work(i):
    stuck = 0
    while (m := missing(i)) and stuck < 3:
        subprocess.run([sys.executable, script, out, str(i), str(JOBS), *extra], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        stuck = stuck+1 if len(missing(i)) == len(m) else 0
ts = [threading.Thread(target=work, args=(i,)) for i in range(1, JOBS+1)]
[t.start() for t in ts]; [t.join() for t in ts]
left = [f for i in range(1, JOBS+1) for f in missing(i)]
print('missing', left) if left else print('complete', n); sys.exit(bool(left))
