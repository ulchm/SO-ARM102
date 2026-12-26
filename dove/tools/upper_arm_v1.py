"""Builds the DOVE upper arm v1 (two body halves, two elbow plates) as a SolidCraft command script.

Usage: python3 upper_arm_v1.py OUT.json ; solidcraft-cli run OUT.json --save upper-arm-v1.sc --out upper-arm-v1.step
Frame W, mm, the arm's CAD pose (elbow folded): x across the arm, y back (gripper towards -y), z up.
Elbow axis along x at y 73, z 100. Wrist flex axis along x at y -62.917, z 133.055. Right = +x (the servo plugs' side).
Every part prints flat on its outer face: the body halves on |x| = 20, the elbow plates on |x| = 31."""
import json, math, os, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def ext(name, body, pts, plane, dist, op):
    cmd('sketch.create', plane=plane, name=name + ' sketch'); cmd('sketch.line', points=[[round(v, 9) for v in q] for q in pts], closed=True); cmd('sketch.finish')
    p = dict(sketch=name + ' sketch', distance=dist, name=name)
    p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body])); cmd('solid.extrude', **p)
def side(s):
    """Drawing tools for one side: x values are given as |x|, s = 1 right, -1 left."""
    def prism(name, body, pts, a, b, op='join'):             # outline in (y, z)
        lo = min(s * a, s * b); ext(name, body, pts, dict(origin=[lo, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1]), abs(b - a), op)
    def slab(name, body, pts, z0, z1, op='join'):             # outline in (|x|, y)
        ext(name, body, [[s * x, y] for x, y in pts], dict(origin=[0, 0, z0], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), z1 - z0, op)
    def cyl(name, body, y, z, a, b, d, op='cut'):
        p = dict(base=[min(s * a, s * b), y, z], axis=[1, 0, 0], diameter=d, height=abs(b - a), name=name, operation=op, targets=[body]); cmd('solid.cylinder', **p)
    def sunk(name, body, y, z, bed, seat, through, hd, d):
        """Screw hole whose head recess starts on the bed face; its roof is bridged in two printed layers (0.25 + n x 0.2)."""
        dep = bed - seat; k = math.ceil((dep - .35) / .2 - 1e-6); t1 = .25 + .2 * (k + 1); t2 = t1 + .2      # the two layers above the recess
        cyl(name + ' head', body, y, z, bed + 1, seat, hd); cyl(name, body, y, z, bed, through, d)
        prism(name + ' bridge 1', body, rect(y, z, hd / 2, d / 2), seat + .1, bed - t1, 'cut'); prism(name + ' bridge 2', body, rect(y, z, d / 2, d / 2), seat + .1, bed - t2, 'cut')
    return prism, slab, cyl, sunk
rect = lambda y, z, a, b: [[y - a, z - b], [y + a, z - b], [y + a, z + b], [y - a, z + b]]
def octo(y0, y1, z0, z1, c): return [[y0 + c, z0], [y1 - c, z0], [y1, z0 + c], [y1, z1 - c], [y1 - c, z1], [y0 + c, z1], [y0, z1 - c], [y0, z0 + c]]
EL, WF = (73, 100), (-62.917, 133.055)
INS, CLR, HEAD = 4.8, 3.4, 6.6          # insert hole (the maker's 4.4 + 0.4, they print small), M3 clearance, M3 button head recess
OUT, FACE = 31, 20                     # elbow plate's outer face; joint face between body and elbow plate
BACK = 21.2                            # elbow plate's face beside the lower arm (which ends at 20): 1.2 clear, was 1.0 on arm 1
LAP = [(1.5, 144.5), (1.5, 121.5), (42, 144.5), (42, 121.5)]      # M3x10, elbow plate to body
TIE = [(23.5, 144.5), (34.5, 144.5), (23.5, 121.5), (34.5, 121.5)]      # M3x16, left half to right half
SERVO = {1: (-54.617, -30.169), -1: (-54.617, -33.917)}          # servo 4 case screws, y; z = 122.805 and 143.305
HORN = {1: (18.2, 25.9), -1: (19.2, 26.5)}    # pad face on servo 3's horn, screw head seat (|x|). The plain horn's face is at 18: one print layer
                                               # of play, so the plates can't squeeze the horns; that horn slides on its stub
a0 = math.radians(41.72); ELB = [(73 + 7 * math.cos(a0 + i * math.pi / 2), 100 + 7 * math.sin(a0 + i * math.pi / 2)) for i in range(4)]
# side view of the body: stock outline, so the folded stop (Z 117 on the lower arm) and the open stop (the nose at y 73) stay
NOSE = [[43, 149], [48.3, 148.4], [53.3, 146.8], [58, 144.2], [62.3, 140.9], [66, 137], [72.4, 126.4]]
BODY = [[-57.7, 117], [60, 117], [63.7, 117.7], [67.2, 119.5], [69.8, 121.8], [72.4, 124.6]] + NOSE[::-1] + [[-57.7, 149], [-58.7, 148], [-58.7, 118]]
# plate edges are tangent to the r 13.5 elbow disc, parallel to the stock edges
R = 13.5; c1, s1, c2, s2 = [f(math.radians(a)) for a in (31, 231.4) for f in (math.cos, math.sin)]
T1 = (EL[0] + R * c1, EL[1] + R * s1); T2 = (EL[0] + R * c2, EL[1] + R * s2)
Y1 = T1[0] - (149 - T1[1]) * s1 / c1; Y2 = T2[0] - (117 - T2[1]) * s2 / c2
PLATE = [[-10, 117], [Y2, 117], T2, EL, T1, [Y1, 149], [-10, 149]]
PARTS = []
for s, n in ((1, 'right'), (-1, 'left')):
    prism, slab, cyl, sunk = side(s); B = f'Upper arm {n}'; P = f'Elbow plate {n}'; PARTS += [B, P]
    # ---- body half: a channel round servo 4, closed to a box by the four tie bars at the back
    prism('Web ' + n, B, BODY, 16.2, FACE, 'new')
    prism('Top flange ' + n, B, [[-58.7, 145.7], [-27.5, 145.7], [-27.5, 141.5], [46, 141.5], [46, 149], [-57.7, 149], [-58.7, 148]], 10, 17)
    prism('Bottom flange ' + n, B, [[-57.7, 117], [46, 117], [46, 124.5], [-27.5, 124.5], [-27.5, 120.4], [-58.7, 120.4], [-58.7, 118]], 10, 17)
    bar = [[.1, 19.7], [6.3, 19.7], [10, 16], [17, 16], [17, 46], [.1, 46]]; boss = [[13.4, -2], [15.4, -4], [17, -4], [17, 7], [15.4, 7], [13.4, 5]]
    for k, a, b in (('top', 140, 149), ('bottom', 117, 126)): slab(f'Tie bar {k} {n}', B, bar, a, b); slab(f'Front boss {k} {n}', B, boss, a, b)
    cyl('Wrist horn arc ' + n, B, *WF, 15, 21, 22)      # the real horn is 19.85 across, the CAD one 19.2
    for y in SERVO[s]:
        for z in (122.805, 143.305): sunk(f'Servo screw {y:.0f} {z:.0f} {n}', B, y, z, FACE, 18, 15, 4.8, 2.8)
    for y, z in LAP: cyl(f'Lap insert {y} {z:.0f} {n}', B, y, z, 21, 14.6, INS)
    for y, z in TIE:
        if s > 0: cyl(f'Tie insert {y:.0f} {z:.0f}', B, y, z, 0, 5.8, INS)
        else: sunk(f'Tie screw {y:.0f} {z:.0f}', B, y, z, FACE, 12, 0, HEAD, CLR)
    if s > 0:       # plugs and wires of servo 4: open window, and a gutter over and under the case for the wires to the wrist
        prism('Plug recess', B, [[-50.9, 123.5], [-32.9, 123.5], [-32.9, 126.6], [-24, 126.6], [-24, 139.5], [-32.9, 139.5], [-32.9, 142.6], [-50.9, 142.6]], 15, 18.3, 'cut')
        # the two plugs are 19.8 wide together and sit at y -51.3 to -46.4: 1.6 of room on both sides, and space towards the arm for fingers
        prism('Wire window', B, [[-52.2, 121.5], [-42.5, 121.5], [-37.4, 126.6], [-17, 126.6], [-14, 129.6], [-14, 136.5], [-17, 139.5], [-37.4, 139.5], [-42.5, 144.6], [-52.2, 144.6]], 15, 21, 'cut')
        prism('Wire gutter', B, octo(-50.9, -44.4, 118.8, 147.3, .8), 9, 18.8, 'cut')
    else: prism('Servo panel recess', B, [[-60, 125.6], [-24, 125.6], [-24, 140.5], [-60, 140.5]], 15, 17.8, 'cut')
    prism('Middle window ' + n, B, octo(8.5, 36.5, 127.5, 138.5, 3), 15, 21, 'cut')
    cmd('solid.chamfer', edges=[[s * 20, -58.7, 120.4], [s * 20, -58.7, 145.7], [s * 20, -20, 149], [s * 20, -20, 117], [s * 10, -36, 149], [s * 10, -36, 117], [s * 2.5, 19.7, 140], [s * 2.5, 19.7, 126], [s * 7, 46, 140], [s * 7, 46, 126]], distance=.8, name='Body edges ' + n)
    # ---- elbow plate: lies on the body's face (|x| 20), steps back to |x| 21.2 beside the lower arm
    prism('Plate ' + n, P, PLATE, BACK, OUT, 'new'); cyl('Elbow disc ' + n, P, *EL, BACK, OUT, 2 * R, 'join')
    cmd('solid.fillet', edges=[[s * 25.3, Y1, 149]], radius=28, name='Plate back curve ' + n); cmd('solid.fillet', edges=[[s * 25.3, Y2, 117]], radius=18, name='Plate inner curve ' + n)
    cmd('solid.chamfer', edges=[[s * OUT, 25, 149]], distance=1, name='Plate edges ' + n)
    prism('Lap pad ' + n, P, [[-10, 117], [60, 117], [63.7, 117.7], [67.2, 119.5], [69.6, 122.1], [72, 124.5]] + [[y - .3 * (y > 50), z - .3 * (y > 45)] for y, z in NOSE[::-1]] + [[-10, 149]], FACE, 21.5)
    slab('Plate front slope ' + n, P, [[22.8, -11], [22.8, -10], [OUT, -10 + OUT - 22.8], [OUT + 1, -10 + OUT - 22.8], [OUT + 1, -11]], 116, 150, 'cut')
    face, seat = HORN[s]; cyl('Horn pad ' + n, P, *EL, face, 21.5, 19.6, 'join')
    cyl('Horn centre screw ' + n, P, *EL, 17, 22.5, 6.8); cyl('Key hole ' + n, P, *EL, 22, 32, 4.4)
    for i, (y, z) in enumerate(ELB): sunk(f'Horn screw {i+1} {n}', P, y, z, OUT, seat, 17, HEAD, CLR)
    for y, z in LAP: sunk(f'Lap screw {y} {z:.0f} {n}', P, y, z, OUT, 26.2, 19, HEAD, CLR)
    prism('Plate window ' + n, P, octo(8.5, 36.5, 127.5, 138.5, 3), 19, 32, 'cut')
for b in PARTS: cmd('appearance.assign', bodies=[b], color='#2f353d' if 'arm' in b else '#c8452f')

# ---- hardware
cmd('component.from_bodies', bodies=PARTS)
def at(p, z):       # local z pointing along the axis z, origin at p
    x = [0, 1, 0] if z[1] == 0 else [1, 0, 0]; y = [z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]]
    return [x[i] if j == 0 else y[i] if j == 1 else z[i] if j == 2 else p[i] for i in range(3) for j in range(4)]
def put(comp, poses, make):
    for i, m in enumerate(poses):
        make() if i == 0 else cmd('occurrence.copy', component=comp)
        cmd('occurrence.move', occurrence=f'{comp}:{i+1}', to_matrix=[round(v, 9) for v in m], move_grounded=True)
X = lambda s: [s, 0, 0]; STEP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware', 'M3x5x4 heat-set insert.step')); N = 'M3x5x4 heat-set insert'
if '--no-inserts' not in sys.argv:
    put(N, [at([s * FACE, *q], X(-s)) for s in (1, -1) for q in LAP] + [at([.1, *q], X(1)) for q in TIE], lambda: cmd('file.insert_step', path=STEP, name=N, link=False))
def screw(fam, size, L, name, poses): put(name, poses, lambda: cmd('parts.insert', family=fam, size=size, length=L, point=[0, 0, 0], name=name))
if '--no-hardware' not in sys.argv:     # at() takes the underside of the head and the way the head points
    screw('button_head_cap_screw', 'M3', 10, 'M3x10 BHCS (ISO 7380)', [at([s * HORN[s][1], *q], X(s)) for s in (1, -1) for q in ELB] + [at([s * 26.2, *q], X(s)) for s in (1, -1) for q in LAP])
    screw('button_head_cap_screw', 'M3', 16, 'M3x16 BHCS (ISO 7380)', [at([-12, *q], X(-1)) for q in TIE])
    screw('socket_head_cap_screw', 'M2', 6, 'M2x6 SHCS (ISO 4762)', [at([s * 18, y, z], X(s)) for s in (1, -1) for y in SERVO[s] for z in (122.805, 143.305)])
json.dump({'commands': C}, open(sys.argv[1], 'w'))
print(len(C), 'commands')
