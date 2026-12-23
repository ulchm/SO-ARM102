"""Commands that lay the wires of wires.json as cables in dove-assembly.sc, each point fixed to the part it runs along.
Usage: python3 cables.py OUT.json [wire name ...]"""
import json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(D + '/wires.json')); C = []
def resample(p, on, step):
    """Catmull-Rom through the points, then evenly spaced along it; each new point keeps the part of the nearest given point."""
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, 1, 25)[:, None]
    c = np.concatenate([.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * u + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * u ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * u ** 3) for i in range(1, len(q) - 2)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = min(60, max(4, int(L[-1] / step)))
    r = np.array([[np.interp(s, L, c[:, k]) for k in range(3)] for s in np.linspace(0, L[-1], n)])
    return r, [on[int(((p - a) ** 2).sum(1).argmin())] for a in r]
for name, w in W.items():
    if w.get('draft') or (sys.argv[2:] and name not in sys.argv[2:]): continue
    r, on = resample(w['points'], w['on'], w.get('step', 4)); last = len(r) - 1
    r = r.round(3); keep = [0]      # leave out points on a straight run: SolidCraft cannot round a corner of almost nothing
    for i in range(1, last):
        a, b = r[i] - r[keep[-1]], r[i + 1] - r[i]
        if a @ b / np.linalg.norm(a) / np.linalg.norm(b) < np.cos(2e-3): keep.append(i)
    keep.append(last); r = r[keep]; on = [on[i] for i in keep]; last = len(r) - 1
    def bend(i):         # largest radius that fits: each corner may use 45% of its two spans
        a, b = r[i] - r[i - 1], r[i + 1] - r[i]; t = np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))
        return {} if t < 1e-7 else dict(round=True, radius=round(float(min(40, .45 * min(np.linalg.norm(a), np.linalg.norm(b)) / np.tan(t / 2))), 3))
    C.append(dict(command='route.create', params=dict(name=name, od=w['od'], anchors=[dict(occurrence=o, point=a.round(3).tolist(), **({} if i in (0, last) else bend(i))) for i, (a, o) in enumerate(zip(r, on))])))
    C.append(dict(command='route.body', params=dict(route=name, name=name + ' cable', body_name='WIRE ' + name)))
    C.append(dict(command='appearance.assign', params=dict(bodies=['WIRE ' + name], color=w['color'])))
json.dump(C, open(sys.argv[1], 'w')); print(len(C), 'commands')
