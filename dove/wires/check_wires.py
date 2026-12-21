"""Gap of every wire in wires.json to the printed parts and servo cases, in the assembly's folded pose, and for the wrist joint
also with the wrist bent. Usage: python3 check_wires.py MESH_DIR REF_DIR [wire name ...]
The wires are flat ribbons of 1.5 mm conductors: a centre line 0.75 mm or more from a surface fits when the ribbon lies flat there."""
import json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); M, R, *only = sys.argv[1:]
def stl(p):
    b = open(p, 'rb').read(); k = int.from_bytes(b[80:84], 'little')
    return np.frombuffer(b[84:84 + 50 * k], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3).astype(float)
wrist = lambda v: np.c_[v[:, 2] - .05, v[:, 0] - 62.9172, v[:, 1] + 133.0547]      # wrist frame -> world
cam = lambda v: np.c_[v[:, 2] - .048, v[:, 0] - 132.217, v[:, 1] + 150.35]         # camera arm frame -> world
O = {}
for n in ('u_bodyR', 'u_bodyL', 'u_plateR', 'u_plateL'): O[n] = stl(f'{M}/{n}.stl')
h = stl(f'{M}/l_half.stl'); O['lower half +x'] = h; O['lower half -x'] = np.c_[-h[:, 0], 33 - h[:, 1], h[:, 2]]
for n in ('w_body', 'w_cover'): O[n] = wrist(stl(f'{M}/{n}.stl'))
for n in ('arm', 'plate', 'tray', 'clamp'): O['camera ' + n] = cam(stl(f'{M}/{n}.stl'))
for n in ('servo2-shoulder', 'servo3-elbow', 'servo4-wristflex', 'servo5-wristroll'): O[n] = stl(f'{R}/{n}.stl')
for n in ('c_base', 'c_botring', 'c_spacer', 'c_holder', 'b_holder', 'b_cap', 'b_bar'): O[n] = stl(f'{M}/{n}.stl')
O['servo1'] = stl(f'{M}/a_s1case.stl')
rng = np.random.default_rng(0)
def samp(v, d):
    t = v.reshape(-1, 3, 3); A = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; i = np.repeat(np.arange(len(t)), np.maximum(1, (A * d).astype(int)))
    u = rng.random((len(i), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]; q = t[i]; return q[:, 0] + u[:, :1] * (q[:, 1] - q[:, 0]) + u[:, 1:] * (q[:, 2] - q[:, 0])
S = {n: samp(v, 1.5 if 'servo' in n else 4) for n, v in O.items()}
def curve(p, k=8):
    p = np.array(p, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, 1, k)[:, None]; c = []
    for i in range(1, len(p) - 2): a, b, d, e = p[i - 1:i + 3]; c.append(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u ** 2 + (3 * b - a - 3 * d + e) * u ** 3))
    return np.concatenate(c)
W = json.load(open(D + '/wires.json')); C = {}
for n, w in W.items():
    c = C[n] = curve(w['points'])
    if only and n not in only: continue
    ends = min(w.get('skip', 4), 6); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; k = (L > ends) & (L < L[-1] - ends); r = []      # leave out the stretch inside the plugs
    for m, P in S.items():
        Q = P[((P > c.min(0) - 6) & (P < c.max(0) + 6)).all(1)]
        if len(Q): d = np.sqrt(((c[k][:, None] - Q[None]) ** 2).sum(2).min(1)); j = d.argmin(); r.append((round(float(d[j]), 2), m, c[k][j].round(1).tolist()))
    print(n, 'length', round(L[-1]), 'mm; centre line to', sorted(r)[:4])
N = list(C)
for i, a in enumerate(N):
    for b in N[i + 1:]:
        d = np.sqrt(((C[a][:, None] - C[b][None]) ** 2).sum(2)); j = np.unravel_index(d.argmin(), d.shape)
        if d.min() < 3: print('CLOSE', a, '|', b, d.min().round(2), 'at', C[a][j[0]].round(1).tolist())
