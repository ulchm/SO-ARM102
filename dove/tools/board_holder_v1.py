"""Builds the DOVE electronics holder v1 (holder, clamp bar, cap; replaces SO102.02.101, 101-01, 4x M2x8, 4x M2 nut).

Usage: python3 board_holder_v1.py OUT.json ; solidcraft-cli run OUT.json --save board-holder-v1.sc --out board-holder-v1.step
Frame = the arm's world frame, mm: x across, y back, z up, table z 0. The holder's back (y 60) sits against the base; its dovetail
slot is the stock one plus 0.1 on the flanks and 0.4 at the bridged roof. The Bus Servo Adapter lies on y 68.5 to 70.1, x -16.5 to 16.5, z 15 to 57, holes at x +-14, z 17.5 and 54.5.
Printing: holder back (y 60) down, bar screw face (y 73.6) down, cap outer face (y 88) down."""
import json, os, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def op_(p, body, op, name): p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body])); p['name'] = name; return p
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (y, z), extrudes +x
ZX = lambda y: dict(origin=[0, y, 0], x_dir=[0, 0, 1], y_dir=[1, 0, 0])      # sketch (z, x), extrudes +y
XY = lambda z: dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0])      # sketch (x, y), extrudes +z
def prism(name, body, pts, plane, dist, op='cut'):
    cmd('sketch.create', plane=plane, name=name + ' sketch'); cmd('sketch.line', points=pts, closed=True); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=dist), body, op, name))
def rrect(name, body, x, z0, z1, r, y0, y1, op='cut'):                       # rounded rectangle +-x, z0..z1
    cmd('sketch.create', plane=ZX(y0), name=name + ' sketch'); cmd('sketch.rectangle.rounded', p0=[z0, -x], p1=[z1, x], radius=r); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=y1 - y0), body, op, name))
def box(name, body, a, b, op='cut'): cmd('solid.box', **op_(dict(corner=a, length=b[0]-a[0], width=b[1]-a[1], height=b[2]-a[2]), body, op, name))
def cyl(name, body, base, axis, d, h, op='cut'): cmd('solid.cylinder', **op_(dict(base=base, axis=axis, diameter=d, height=h), body, op, name))
Xp, Yp = [1, 0, 0], [0, 1, 0]
SIDES = ((1, 'R'), (-1, 'L')); lohi = lambda s, a, b: tuple(sorted((s * a, s * b)))
SC = (11, 9)                             # clamp screw x, z: 6.6 from the side and bottom walls, room for a soldering iron

# ---- holder
H = 'Board holder'
rrect('Case', H, 20, 0, 61, 7, 60, 88, 'new')
cmd('solid.chamfer', edges=[[0, 60, 61], [0, 88, 61]], distance=1.2, name='Case edges')
rrect('Cavity', H, 17.6, 2.4, 58.6, 4.6, 68.5, 90); rrect('Cap rebate', H, 18.4, 1.6, 59.4, 5.4, 86, 90)
box('Pin relief', H, [-17.6, 63, 20.2], [17.6, 69, 51.5]); box('Pin relief middle', H, [-10.5, 63, 13.6], [10.5, 69, 58.6])
prism('Dovetail slot', H, [[-9.65, 59], [-9.65, 60.5], [-10.75, 61.6], [-10.75, 63], [10.75, 63], [10.75, 61.6], [9.65, 60.5], [9.65, 59]], XY(-1), 11)
cyl('Power plug hole', H, [17, 76.6, 47.3], Xp, 12, 4); box('USB plug opening', H, [17, 67.9, 18.2], [21, 75.9, 31.8])
box('Servo wire slot', H, [-1.5, 72, 57], [1.5, 90, 62])
for s, n in SIDES:
    cyl(f'Clamp insert {n}', H, [s * SC[0], 64, SC[1]], Yp, 4.8, 5.8)      # the maker's 4.4 + 0.4: these holes print small; 1 mm floor over the dovetail slot, 1.6 under the M3x8
    cyl(f'Peg {n}', H, [s * 14, 67, 17.5], Yp, 2.1, 3.2, 'join'); cyl(f'Peg tip {n}', H, [s * 14, 70.2, 17.5], Yp, 1.5, .7, 'join')
    a, b = lohi(s, 11, 16); prism(f'Top lip {n}', H, [[68.75, 58.7], [68.75, 58.6], [71.75, 55.6], [72.6, 55.6], [72.6, 58.7]], YZ(a), 5, 'join')
    a, b = lohi(s, 2.6, 10.4)
    prism(f'Cap groove top {n}', H, [[73.1, 58.5], [73.8, 59.2], [75.1, 59.2], [75.8, 58.5]], YZ(a), 7.8)
    prism(f'Cap groove bottom {n}', H, [[73.1, 2.5], [73.8, 1.8], [75.1, 1.8], [75.8, 2.5]], YZ(a), 7.8)
    a, b = lohi(s, 18, 21); box(f'Cap pry notch {n}', H, [a, 86.8, 26.5], [b, 89, 34.5])

# ---- clamp bar: heel on the holder, fingers on the board's lower corners round the pegs
B = 'Board clamp bar'
prism('Bar', B, [[6.5, -17.2], [14.6, -17.2], [14.6, 17.2], [6.5, 17.2], [4.3, 14.6], [4.3, -14.6]], ZX(70.1), 3.5, 'new')
box('Bar heel', B, [-14.6, 68.65, 4.3], [14.6, 70.2, 6], 'join')
for s, n in SIDES:
    a, b = lohi(s, 11.4, 16.4); box(f'Bar finger {n}', B, [a, 70.1, 14], [b, 73.6, 19.4], 'join')
    cyl(f'Peg clearance {n}', B, [s * 14, 69, 17.5], Yp, 3.4, 2.4); cyl(f'Bar screw {n}', B, [s * SC[0], 68, SC[1]], Yp, 3.4, 7)

# ---- cap: snaps into the top and bottom walls, pulls off from the notches at the sides
K = 'Board cap'
rrect('Cap plate', K, 18.2, 1.8, 59.2, 5.2, 86, 88, 'new')
cmd('solid.chamfer', edges=[[0, 88, 59.2]], distance=.6, name='Cap edge')
leg = [[86.5, 58.45], [75.7, 58.45], [75.1, 59.05], [74.6, 59.05], [73.2, 57.65], [73.2, 57.25], [84.6, 57.25], [86, 55.85], [86.5, 55.85]]
for s, n in SIDES:
    a, b = lohi(s, 3, 10)
    prism(f'Leg top {n}', K, leg, YZ(a), 7, 'join'); prism(f'Leg bottom {n}', K, [[y, 61 - z] for y, z in leg], YZ(a), 7, 'join')
for b, c in ((H, '#2f353d'), (B, '#c8452f'), (K, '#2f353d')): cmd('appearance.assign', bodies=[b], color=c)

# ---- hardware
cmd('component.from_bodies', bodies=[H, B, K])
def put(comp, poses, make):
    for i, m in enumerate(poses):
        cmd('occurrence.copy', component=comp) if i else make()
        cmd('occurrence.move', occurrence=f'{comp}:{i+1}', to_matrix=m, move_grounded=True)
STEP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware', 'M3x5x4 heat-set insert.step')); N = 'M3x5x4 heat-set insert'
into = lambda x, y, z: [1, 0, 0, x, 0, 0, -1, y, 0, 1, 0, z]; out = lambda x, y, z: [1, 0, 0, x, 0, 0, 1, y, 0, -1, 0, z]   # local z along -y, +y
put(N, [into(s * SC[0], 68.5, SC[1]) for s in (1, -1)], lambda: cmd('file.insert_step', path=STEP, name=N, link=False))
S = 'M3x8 BHCS (ISO 7380)'
put(S, [out(s * SC[0], 73.6, SC[1]) for s in (1, -1)], lambda: cmd('parts.insert', family='button_head_cap_screw', size='M3', length=8, point=[0, 0, 0], name=S))
json.dump({'commands': C}, open(sys.argv[1], 'w')); print(len(C), 'commands')
