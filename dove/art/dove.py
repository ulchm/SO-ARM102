"""The dove for the base: one closed outline, facing left, 100 units wide. Writes dove.json (points) and dove.svg."""
import json, os
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
# (cubic Bezier segments: control 1, control 2, end), y up
start = (2, 50)
seg = [((6, 53), (8, 55), (10, 58)), ((13, 64), (22, 67), (29, 62)),                         # beak, crown, nape
       ((31, 60.5), (32, 60), (33.5, 60)), ((28, 72), (27, 84), (31, 97)),                   # far wing, leading edge
       ((37, 92), (41, 87), (44, 81)), ((45, 86), (48, 92), (54, 99)),                       # gap between the wings, near wing leading edge
       ((60, 96), (66, 91), (70, 85)), ((68, 85.5), (67, 85.6), (66, 85.5)),                 # feather 1
       ((71, 81), (75, 76), (77, 70)), ((75, 71), (73.5, 71.5), (72, 71.7)),                 # feather 2
       ((75, 67.5), (77, 62.5), (77.5, 57)), ((76, 58.2), (74, 59), (72.5, 59.3)),           # feather 3
       ((74, 55.5), (74.5, 53), (74.2, 50)), ((81, 51.5), (90, 53), (99, 58)),               # feather 4, top of the tail
       ((97.5, 53.5), (95.5, 50.5), (93, 48)), ((95, 47.3), (97, 46), (98.5, 44)),           # tail notch 1
       ((94, 43.5), (91.5, 42.5), (89, 41)), ((90.5, 39.5), (91.5, 37.5), (92, 35)),         # tail notch 2
       ((84, 37), (77, 37.5), (70, 36)), ((58, 25), (40, 21), (27, 27)),                     # under the tail, belly
       ((17, 32), (12, 40), (10.5, 47)), ((8, 48.8), (5, 49.6), (2, 50))]                    # breast, throat
eye = (17.2, 57.3, 1.7)
def outline(n=10):
    p, a = [], np.array(start, float)
    for c1, c2, e in seg:
        c1, c2, e = map(lambda q: np.array(q, float), (c1, c2, e))
        for t in np.linspace(0, 1, n + 1)[:-1]: p.append((1-t)**3*a + 3*(1-t)**2*t*c1 + 3*(1-t)*t*t*c2 + t**3*e)
        a = e
    return np.array(p)
if __name__ == '__main__':
    p = outline(); json.dump(dict(outline=p.round(3).tolist(), eye=eye), open(D + '/dove.json', 'w'))
    path = f'M{start[0]} {100-start[1]}' + ''.join('C' + ' '.join(f'{x:g} {100-y:g}' for x, y in s) for s in seg) + 'Z'
    open(D + '/dove.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 82"><path fill="#fff" d="{path}"/><circle cx="{eye[0]}" cy="{100-eye[1]}" r="{eye[2]}" fill="#2f353d"/></svg>')
