"""Builds the DOVE lower arm v1 (two identical halves, replaces 2x SO102.02.070) as a SolidCraft command script.

Usage: python3 lower_arm_v1.py OUT.json ; solidcraft-cli run OUT.json --save lower-arm-v1.sc --out lower-arm-v1.step
Frame = the arm's world frame, mm: x across, y back, z up; shoulder axis y -40 z 100, elbow axis y 73 z 100, halves meet at x 0.
The half is drawn on the +x side (servo 2 front, servo 3 back); the other is the same part turned 180 deg about the vertical
line x 0, y 16.5. A half is symmetric about z 100, so there is no wrong way up. It prints with the outer face (x 20) on the bed."""
import json, math, os, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
A = 'Lower arm half'
def op_(p, op, name): p.update(dict(operation='new', body_name=A) if op == 'new' else dict(operation=op, targets=[A])); p['name'] = name; return p
def prism(name, pts, plane, dist, op='cut'):
    cmd('sketch.create', plane=plane, name=name + ' sketch'); cmd('sketch.line', points=pts, closed=True); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=dist), op, name))
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (y, z), extrudes +x
ZX = lambda y: dict(origin=[0, y, 0], x_dir=[0, 0, 1], y_dir=[1, 0, 0])      # sketch (z, x), extrudes +y
XY = lambda z: dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0])      # sketch (x, y), extrudes +z
def box(name, a, b, op='cut'): cmd('solid.box', **op_(dict(corner=a, length=b[0]-a[0], width=b[1]-a[1], height=b[2]-a[2]), op, name))
def cyl(name, y, z, x0, x1, d, op='cut'): cmd('solid.cylinder', **op_(dict(base=[x0, y, z], axis=[1, 0, 0], diameter=d, height=x1 - x0), op, name))
def sym(pts): return pts + [[y, 200 - z] for y, z in pts[::-1]]      # upper half of a (y, z) outline -> closed outline about z 100

SH, EL, IN, OUT = -40, 73, 16, 20        # joint axes, servo pad plane, outer face
W = 12.65                                # half height of the servo pockets: 0.3 per side round a 24.7 case

# ---- outside: inside the stock envelope, 45 deg edges instead of the R3 rounding on the bed side
prism('Outline', [[83.6, 0], [83, .6], [83, 17.5], [85.5, 20], [114.5, 20], [117, 17.5], [117, .6], [116.4, 0]], ZX(-40), 113, 'new')
end = [[-1, 55], [0, 55], [1.6, 58.6], [14.6, 71.6], [16.4, 72.7], [19, 73], [20, 72], [21, 72], [21, 75], [-1, 75]]
prism('Elbow end', end, XY(80), 40); prism('Shoulder end', [[x, 33 - y] for x, y in end], XY(80), 40)

# ---- pockets: servo 2 (front side here), wire bay, servo 3 (back side here)
box('Servo 2 pocket', [-1, -60, 100 - W], [IN, -4.55, 100 + W]); box('Servo 3 pocket', [-1, 37.55, 100 - W], [IN, 90, 100 + W])
prism('Wire bay', sym([[-1.6, 106.6], [6.6, 106.6], [11.8, 111.8], [21.2, 111.8], [26.4, 106.6], [34.6, 106.6]]), YZ(-1), IN + 1)
box('Bulkhead opening', [-1, -5, 93.4], [IN, 38, 106.6])
box('Servo 2 panel recess', [IN - 1, -45, 92.2], [17.5, -4.55, 107.8])
# wires of servo 3: open window over the plugs and the raised panel (4.0 deep at the plugs, 1.9 over the panel; the tower's ears
# and the elbow plates pass 0.95 outside). It runs on to the wire bay, so the servo 2 to servo 3 wire can be pushed through and
# plugged in from outside once the arm is closed. The real plug ends flush with the servo's back, so its three wires leave at x 16
# and have to turn there: the closed 3.4 pocket of the first version was too shallow for that.
prism('Servo 3 wire recess', sym([[37, 107.4], [43.5, 107.4], [45.5, 109.4], [51, 109.4], [52.2, 110.6], [60.6, 110.6], [61.4, 109.8]]), YZ(IN - 1), 4.4)
prism('Servo 3 wire window', sym([[23.5, 104.1], [26, 106.6], [36, 106.6], [37.1, 105.5], [41, 105.5], [42.5, 107], [43.5, 107], [45.9, 109.4], [51, 109.4], [52.8, 111.2], [62.2, 111.2], [62.2, 108.6], [63, 107.8]]), YZ(IN - 1), 6)      # 1.3 beside the two plugs, which are 19.8 wide together
prism('Wire ramp', [[15, 30.9], [16, 30.9], [16.4, 31.9], [19.4, 34.9], [19.4, 38], [15, 38]], XY(93.4), 13.2)      # eased top edge
prism('Servo 3 panel recess', sym([[42.9, 109.5], [47.5, 109.5], [52, 114], [60, 114], [61.4, 112.6]]), YZ(IN - 1), 3)
for s, n in ((1, 'top'), (-1, 'bottom')):       # the wires leave between servo 3 and the wall, 2.45 mm gap
    z = lambda v: 100 + s * v
    prism(f'Wire exit {n} 1', [[z(10), 18.8], [z(13.6), 18.8], [z(14.8), 17.6], [z(14.8), -1], [z(12), -1], [z(12), 16], [z(10), 16]], ZX(51), 9.6)      # over the edge of the case
    prism(f'Wire exit {n} 2', [[59, z(12)], [59, z(14.8)], [80, z(14.8)], [80, z(12)]], YZ(-1), 15)
cmd('solid.chamfer', edges=[[8, 65, 114.8], [8, 65, 85.2]], distance=.5, name='Wire exit edges')
for y, n in ((SH, 'shoulder'), (EL, 'elbow')): cyl(f'Horn clearance {n}', y, 100, -1, 21, 22)      # the real horn is 19.85 across, the CAD one 19.2

# ---- servo screws M2x6: pad 1.6 thick, 0.2 skin over the 2.4 deep head recess so it prints without support
for y, ax in ((-31.7, SH), (-11, 0), (40.25, 0), (64.7, EL)):
    for z in (89.75, 110.25):
        cyl(f'M2 hole {y} {z}', y, z, 15, 17.4, 2.8); cyl(f'M2 head {y} {z}', y, z, 17.6, 21, 4.8)
        if ax:                               # next to a horn the wall would be 0.1 mm: open the recess to the horn instead
            a = math.atan2(100 - z, ax - y); c, s = math.cos(a), math.sin(a)
            prism(f'M2 head opening {y} {z}', [[y + u * c - v * s, z + u * s + v * c] for u, v in ((0, -2.4), (4, -2.4), (4, 2.4), (0, 2.4))], YZ(17.6), 3)

# ---- halves bolted to each other: M3x16 BHCS from this side at y 3.5, insert for the other half's screw at y 29.5
SEAT = 11.6
for z in (88.8, 111.2):
    cyl(f'M3 head {z}', 3.5, z, SEAT, 21, 6.6); cyl(f'M3 hole {z}', 3.5, z, -1, SEAT - .4, 3.4)      # 0.4 skin
    cyl(f'M3 insert {z}', 29.5, z, -1, 5.4, 4.8)      # the maker's 4.4 + 0.4: these holes print small

# ---- zip tie for the servo 2 to servo 3 wire: two slots through the floor, joined by a groove outside
for y in (12.5, 19): box(f'Tie slot {y}', [15, y, 98], [21, y + 1.6, 102])
box('Tie groove', [18.4, 12.5, 98], [21, 20.6, 102])
cmd('appearance.assign', bodies=[A], color='#2f353d')

# ---- assembly
cmd('component.from_bodies', bodies=[A])
def mul(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) + (a[i][3] if j == 3 else 0) for j in range(4)] for i in range(3)]
I = [[1,0,0,0],[0,1,0,0],[0,0,1,0]]; TURN = [[-1,0,0,0],[0,-1,0,33],[0,0,1,0]]
def at(p, z): x = [0, 1, 0]; y = [z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]]; return [[x[i], y[i], z[i], p[i]] for i in range(3)]
def put(comp, poses, make=None):
    for i, m in enumerate(poses):
        if i or make: cmd('occurrence.copy', component=comp) if i else make()
        if m != I: cmd('occurrence.move', occurrence=f'{comp}:{i+1}', to_matrix=[round(v, 9) for r in m for v in r], move_grounded=True)
both = lambda ms: ms + [mul(TURN, m) for m in ms]
put(A, [I, TURN])
STEP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware', 'M3x5x4 heat-set insert.step')); N = 'M3x5x4 heat-set insert'
put(N, both([at([0, 29.5, z], [1, 0, 0]) for z in (88.8, 111.2)]), lambda: cmd('file.insert_step', path=STEP, name=N, link=False))
def screw(n, fam, size, L, poses): put(n, poses, lambda: cmd('parts.insert', family=fam, size=size, length=L, point=[0,0,0], name=n))
screw('M3x16 BHCS (ISO 7380)', 'button_head_cap_screw', 'M3', 16, both([at([SEAT, 3.5, z], [1, 0, 0]) for z in (88.8, 111.2)]))
screw('M2x6 SHCS (ISO 4762)', 'socket_head_cap_screw', 'M2', 6, both([at([17.6, y, z], [1, 0, 0]) for y in (-31.7, -11, 40.25, 64.7) for z in (89.75, 110.25)]))
json.dump({'commands': C}, open(sys.argv[1], 'w')); print(len(C), 'commands')
