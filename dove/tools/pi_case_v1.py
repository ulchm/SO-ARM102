"""Builds the DOVE Raspberry Pi 5 case v1 (tray, lid, and a cap that joins it to the electronics box) as a SolidCraft command script.

Usage: python3 pi_case_v1.py OUT.json ; solidcraft-cli run OUT.json --save pi-case-v1.sc --out pi-case-v1.step
Frame = the arm's world frame, mm: x across, y back, z up, table z 0. It stands on the table behind the electronics box, whose cap ends at y 88.
The Pi lies flat, parts up, a quarter turn round: its board drawing's (x, y) is (y - Y0, HALF - x) here. So USB and network look back,
power and HDMI to +x (away from the user's bins), and the SD card to the electronics box.
Four M2x8 from below go through tray and board into the lid. The cap is the electronics box's own cap with two holes: two M3x8 from
inside it hold the tray, then cap and case snap on together.
Printing: tray as drawn, lid upside down (top on the bed), cap outer face (y 88) down. No supports."""
import json, math, os, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def op_(p, body, op, name): p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body])); p['name'] = name; return p
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (y, z), extrudes +x
ZX = lambda y: dict(origin=[0, y, 0], x_dir=[0, 0, 1], y_dir=[1, 0, 0])      # sketch (z, x), extrudes +y
XY = lambda z: dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0])      # sketch (x, y), extrudes +z
def prism(name, body, pts, plane, dist, op='cut'):
    cmd('sketch.create', plane=plane, name=name + ' sketch'); cmd('sketch.line', points=pts, closed=True); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=dist), body, op, name))
def rrect(name, body, x0, x1, y0, y1, r, z0, z1, op='cut'):                  # rounded rectangle standing on z0
    cmd('sketch.create', plane=XY(z0), name=name + ' sketch'); cmd('sketch.rectangle.rounded', p0=[x0, y0], p1=[x1, y1], radius=r); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=z1 - z0), body, op, name))
def box(name, body, a, b, op='cut'): cmd('solid.box', **op_(dict(corner=a, length=b[0]-a[0], width=b[1]-a[1], height=b[2]-a[2]), body, op, name))
def cyl(name, body, base, axis, d, h, op='cut'): cmd('solid.cylinder', **op_(dict(base=base, axis=axis, diameter=d, height=h), body, op, name))
Yp, Zp = [0, 1, 0], [0, 0, 1]
INS, CLR = 4.8, 3.4                      # M3 insert hole (the maker's 4.4 + 0.4, they print small), M3 clearance

# ---- where things are
WALL, FLOOR = 2.4, 2.4
Y0, HALF, ZB = 97.0, 28.0, 7.4           # board: its SD edge (the power button there must stay clear of the ribs), half its width, its underside
IN_X, IN_Y1 = HALF + .6, Y0 + 85.6       # inside faces of the side and back walls
OUT_X, FRONT, BACK = IN_X + WALL, 88.0, IN_Y1 + WALL
SPLIT, TOP = 6.4, 28.2                   # tray below, lid above; the USB sockets end 17.5 above the underside
ROOF = TOP - WALL                        # 25.8
at = lambda x, y: (HALF - y, Y0 + x)     # board drawing to here
HOLES = [at(3.5, 3.5), at(61.5, 3.5), at(3.5, 52.5), at(61.5, 52.5)]
PAD = 17.5                               # the tall front piece of the tray is this far to each side
SX, SZ = 12.5, 14.0                      # the two M3 that hold the cap

# ---- tray
T = 'Pi tray'
rrect('Tray block', T, -OUT_X, OUT_X, FRONT + .4, BACK, 4, 0, SPLIT, 'new')
cmd('solid.chamfer', edges=[[0, BACK, 0]], distance=.6, name='Tray bottom edge')
rrect('Tray hollow', T, -IN_X, IN_X, FRONT + WALL, IN_Y1, 1.6, FLOOR, SPLIT + 1)
box('Tray front piece', T, [-PAD, FRONT, .6], [PAD, FRONT + WALL, ROOF - .2], 'join')
for s in (1, -1):
    a, b = sorted((s * 7.5, s * PAD)); n = 'R' if s > 0 else 'L'
    box(f'Tray rib {n}', T, [a, FRONT, .6], [b, 95.2, ROOF - .2], 'join')
    cyl(f'Cap insert {n}', T, [s * SX, FRONT - .5, SZ], Yp, INS, 6.9)        # 0.8 skin behind it; M3x8 through the 2 mm cap reaches 6
for i, (x, y) in enumerate(HOLES):
    cyl(f'Post {i+1}', T, [x, y, 1], Zp, 7.4, 4.6, 'join'); cyl(f'Post tip {i+1}', T, [x, y, 5], Zp, 5.8, ZB - 5, 'join')
for i, (x, y) in enumerate(HOLES):
    head, hole, z = 4.4, 2.4, 5.0; c = math.sqrt(head * head - hole * hole) / 2 - .02; h = hole / 2      # M2 head recess with two bridging steps
    cyl(f'M2 head {i+1}', T, [x, y, -1], Zp, head, z + 1)
    box(f'M2 step a {i+1}', T, [x - h, y - c, z - .1], [x + h, y + c, z + .2]); box(f'M2 step b {i+1}', T, [x - h, y - h, z], [x + h, y + h, z + .4])
    cyl(f'M2 hole {i+1}', T, [x, y, z], Zp, hole, 4)

# ---- lid
L = 'Pi lid'
rrect('Lid block', L, -OUT_X, OUT_X, FRONT + .4, BACK, 4, SPLIT, TOP, 'new')
cmd('solid.chamfer', edges=[[0, BACK, TOP]], distance=1.2, name='Lid top edge')
rrect('Lid hollow', L, -IN_X, IN_X, FRONT + WALL, IN_Y1, 1.6, SPLIT - 1, ROOF)
box('Lid front opening', L, [-PAD - .3, FRONT - 1, SPLIT - 1], [PAD + .3, FRONT + WALL + .1, ROOF])
for i, (x, y) in enumerate(HOLES):                                           # posts down onto the board, each tied to its side wall
    s = 1 if x > 0 else -1; a, b = sorted((x, s * (IN_X + .5)))
    cyl(f'Lid post {i+1}', L, [x, y, ZB + 1.5], Zp, 4.6, ROOF - ZB - 1.5 + .5, 'join')     # board 1.3 to 1.5 thick
    box(f'Lid post rib {i+1}', L, [a, y - .8, ZB + 6.5], [b, y + .8, ROOF + .5], 'join')
for i, (x, y) in enumerate(HOLES): cyl(f'Lid screw {i+1}', L, [x, y, ZB], Zp, 1.7, 8)
def port(name, x0, x1, z1, y0, y1): box(name, L, [x0, y0, SPLIT - 1], [x1, y1, z1])
for n, y0, y1, h in (('USB 3', 21.8, 36.3, 17.53), ('USB 2', 39.7, 54.2, 17.53), ('Network', 2.3, 18.2, 14.6)):      # back wall
    port(n, HALF - y1 - .5, HALF - y0 + .5, ZB + h + .5, IN_Y1 - 1, BACK + 1)
for n, x, w, z0, z1 in (('Power', 11.2, 13.4, 5.6, 14), ('HDMI 0', 25.8, 11.8, 5.6, 13.8), ('HDMI 1', 39.2, 11.8, 5.6, 13.8)):      # +x wall: room for the plugs' bodies
    y = Y0 + x; box(n, L, [IN_X - 1, y - w / 2, SPLIT - 1], [OUT_X + 1, y + w / 2, z1]); box(n + ' tray', T, [IN_X - 1, y - w / 2, z0], [OUT_X + 1, y + w / 2, SPLIT + 1])
# air: in over the fan, out over the fins, at the front corners and through the -x wall
fx, fy = at(42.5, 33)
for i in range(-3, 4):
    u = i * 4.2; l = math.sqrt(max(15.2 ** 2 - u * u, 0)); box(f'Fan slot {i+4}', L, [fx - l, fy + u - 1.2, ROOF - 1], [fx + l, fy + u + 1.2, TOP + 1])
for i in range(4): y = Y0 + 7 + i * 4.2; box(f'Fin slot {i+1}', L, [-17, y - 1.2, ROOF - 1], [17, y + 1.2, TOP + 1])
for s in (1, -1):
    for k, x in enumerate((21, 25)): a, b = sorted((s * x - 1, s * x + 1)); box(f'Corner slot {s} {k}', L, [a, FRONT - 1, 11], [b, FRONT + WALL + .5, 22])
for i in range(6): y = Y0 + 9 + i * 4.2; box(f'Side slot {i+1}', L, [-OUT_X - 1, y - 1.1, 11], [-IN_X + .5, y + 1.1, 22])

# ---- cap: as in board_holder_v1.py, plus the two screw holes
K = 'Pi case cap'
cmd('sketch.create', plane=ZX(86), name='Cap plate sketch'); cmd('sketch.rectangle.rounded', p0=[1.8, -18.2], p1=[59.2, 18.2], radius=5.2); cmd('sketch.finish')
cmd('solid.extrude', **op_(dict(sketch='Cap plate sketch', distance=2), K, 'new', 'Cap plate'))
cmd('solid.chamfer', edges=[[0, 88, 59.2]], distance=.6, name='Cap edge')
leg = [[86.5, 58.45], [75.7, 58.45], [75.1, 59.05], [74.6, 59.05], [73.2, 57.65], [73.2, 57.25], [84.6, 57.25], [86, 55.85], [86.5, 55.85]]
for s, n in ((1, 'R'), (-1, 'L')):
    a, b = sorted((s * 3, s * 10))
    prism(f'Leg top {n}', K, leg, YZ(a), 7, 'join'); prism(f'Leg bottom {n}', K, [[y, 61 - z] for y, z in leg], YZ(a), 7, 'join')
    cyl(f'Cap screw {n}', K, [s * SX, 85, SZ], Yp, CLR, 4)
for b, c in ((T, '#2f353d'), (L, '#2f353d'), (K, '#c8452f')): cmd('appearance.assign', bodies=[b], color=c)
json.dump({'commands': C}, open(sys.argv[1], 'w')); print(len(C), 'commands')
