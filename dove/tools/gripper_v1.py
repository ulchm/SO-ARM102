"""Builds the DOVE gripper v1 (frame, rod cap, jaw, rack, gear, washer, TPU pad) as a SolidCraft command script.

Usage: python3 gripper_v1.py OUT.json [CLOSING_MM] ; solidcraft-cli run OUT.json --save gripper-v1.sc --out gripper-v1.step
Frame G, mm: X along the rods (0 = gear axis), Y up (gear axis at 24, rods at 8 and 40), Z forward, 0 = the stock frame's back.
Assembly to G: X = x + 0.048, Y = z - 109.05, Z = -166.22 - y. The right-hand jaw is drawn fully open; the left one is the
same part turned 180 deg about the gear axis. The rods, bearings and servo are the stock ones. Gear and racks have bigger teeth
than the stock RB9.01.062.040 (module 1.25 instead of 0.8, 5.5 wide in contact instead of 4.4): they don't mix with stock ones."""
import json, math, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def prism(name, body, pts, plane, dist, op='join'):
    cmd('sketch.create', plane=plane, name=name + ' sketch')
    cmd('sketch.line', points=pts, closed=True)
    cmd('sketch.finish')
    p = dict(sketch=name + ' sketch', distance=dist, name=name)
    p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body]))
    cmd('solid.extrude', **p)
XY = lambda z: dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0])      # sketch (X, Y), extrudes +Z
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (Y, Z), extrudes +X
ZX = lambda y: dict(origin=[0, y, 0], x_dir=[0, 0, 1], y_dir=[1, 0, 0])      # sketch (Z, X), extrudes +Y
def box(name, body, a, b, op='join'):
    p = dict(corner=a, length=b[0] - a[0], width=b[1] - a[1], height=b[2] - a[2], name=name, operation=op)
    p.update(dict(body_name=body) if op == 'new' else dict(targets=[body])); cmd('solid.box', **p)
def cyl(name, body, base, axis, d, h, op='cut'):
    p = dict(base=base, axis=axis, diameter=d, height=h, name=name, operation=op)
    p.update(dict(body_name=body) if op == 'new' else dict(targets=[body])); cmd('solid.cylinder', **p)
Xp, Zp = [1, 0, 0], [0, 0, 1]
# teeth: 12 on the gear, 25 deg flanks (no undercut), 0.2 play in all; one turn moves each jaw 47.1 mm. 12 is divisible by 2 and
# 4, so both racks fit at any position and the gear can go on the horn any way round
M, NT, AL, ROUND = 1.25, 12, math.radians(25), .35
RP, PITCH, THIN = M * NT / 2, math.pi * M, .1
BY = 5.2; BACK = BY + 5     # the bearing's height, and the rack's back rolling on it (they were 6 and 11: this gives a thicker rack)
def gear_points():      # tooth 0 centred on +Y: rounded root as a rack cutter leaves it, then the involute flank
    rb, ra, tan = RP * math.cos(AL), RP + M, math.tan(AL)
    inv = lambda q: math.sqrt(max(0, (q / rb) ** 2 - 1)) - math.acos(min(1, rb / q))
    half = lambda q: (math.pi * M / 2 - THIN) / 2 / RP + math.tan(AL) - AL - inv(q)
    depth = 1.25 * M - ROUND                                    # centre of the cutter's rounded corner, below its pitch line
    cx = PITCH / 4 + THIN / 2 - depth * tan - ROUND / math.cos(AL)
    root = []
    for i in range(7):                                          # the corner rolls from the bottom of the gap up to the flank
        a = math.radians(90 - (90 - math.degrees(AL)) * i / 6)
        u = depth / math.tan(a) if i else 0
        x, y, turn = u + ROUND * math.cos(a), RP - depth - ROUND * math.sin(a), (u - cx) / RP
        root.append((math.hypot(x, y), math.pi / NT - (math.atan2(x, y) - turn)))
    flank = [(q, half(q)) for q in (rb + .02 + (ra - rb - .02) * (i / 8) for i in range(9))]
    side = [(q, a) for q, a in root if q < flank[0][0]] + flank
    return [[q * math.sin(c + a), 24 + q * math.cos(c + a)] for k in range(NT) for c in [2 * math.pi * k / NT]
            for q, a in [(q, -a) for q, a in side] + side[::-1]]
INS, CLR = 4.8, 3.4     # insert hole (the maker's 4.4 + 0.4, they print small), M3 clearance

# ---- frame: flat back at Z 1 (the stock 1 mm servo recess is now the back face), prints as drawn
F = 'Gripper frame'
prism('Frame plate', F, [[-66,0],[66,0],[66,48],[26.5,48],[15,59.5],[-15,59.5],[-26.5,48],[-66,48]], XY(1), 5, 'new')
for s, n in ((1, 'R'), (-1, 'L')):
    w = [[23,7],[48,7],[53,12],[53,36],[48,41],[23,41],[18,36],[18,12]]
    prism('Window ' + n, F, [[s * x, y] for x, y in w], XY(0), 7, 'cut')
    x0, x1 = sorted((s * 9, s * 58)); a, b = sorted((s * 58, s * 66))
    box('Lower rail ' + n, F, [x0, 0, 5], [x1, 7, 10]); box('Upper rail ' + n, F, [x0, 41, 5], [x1, 48, 10])
    box('Rod wall ' + n, F, [a, 0, 5], [b, 48, 19])
    for y, k in ((0, 'lower'), (41, 'upper')):
        prism(f'Gusset {k} {n}', F, [[9.5, s * 55.5], [9.5, s * 58.5], [12.5, s * 58.5], [12.5, s * 58], [10, s * 55.5]], ZX(y), 7)
    for y in (8, 40): cyl(f'Rod seat {y} {n}', F, [min(s * 57, s * 62.7), y, 19], Xp, 6.1, 5.7)
    for y in (17, 31): cyl(f'Cap insert {y} {n}', F, [s * 62, y, 14.2], Zp, INS, 6)
cyl('Gear opening', F, [0, 24, 0], Zp, 21.5, 8)
box('Servo panel slot', F, [-7.8, 24, 0], [7.8, 60, 2.4], 'cut')
for y in (BY, 48 - BY):
    cyl(f'Bearing shoulder {y}', F, [0, y, 5], Zp, 8, 2, 'join'); cyl(f'Bearing post {y}', F, [0, y, 6.5], Zp, 5.9, 3.4, 'join')
    cyl(f'Bearing insert {y}', F, [0, y, 2.2], Zp, INS, 4.6); cyl(f'Bearing screw {y}', F, [0, y, 6], Zp, CLR, 5)
cyl('Insert lead-in', F, [0, BY, 0], Zp, 5.4, 2.4)
box('Bridge step 1', F, [-7.8, 48 - BY - INS / 2, 2], [7.8, 48 - BY + INS / 2, 2.6], 'cut')       # so the insert hole prints over the slot
box('Bridge step 2', F, [-INS / 2, 48 - BY - INS / 2, 2], [INS / 2, 48 - BY + INS / 2, 2.8], 'cut')
for x, y in ((-10.25, 53), (10.25, 53), (10.25, 32.36)):
    cyl(f'Servo screw {x} {y}', F, [x, y, 0], Zp, 2.6, 8); cyl(f'Servo head {x} {y}', F, [x, y, 4], Zp, 4.8, 4)      # M2x8: 5 mm in the servo, head flush

# ---- rod cap, two of them; prints front face down
K = 'Rod cap'
prism('Cap block', K, [[58,2],[59.5,.5],[64.5,.5],[66,2],[66,46],[64.5,47.5],[59.5,47.5],[58,46]], XY(19.3), 6, 'new')
for y in (8, 40): cyl(f'Cap rod seat {y}', K, [57, y, 18.9], Xp, 6.1, 5.7)
for y in (17, 31): cyl(f'Cap screw {y}', K, [62, y, 18], Zp, CLR, 9)

# ---- jaw, prints grip face (X 42) down
J = 'Jaw'; h = lambda z: 23 - (z - 25.5) * 15.5 / 61
o = [[-19.4,13.2],[-23,17],[-23,25.5],[-h(85.5),85.5],[-h(85.5)+1,86.5]]
prism('Jaw outline', J, [[24 + y, z] for y, z in o] + [[24 - y, z] for y, z in o[::-1]], YZ(42), 16, 'new')
prism('Jaw back slope', J, [[40.7, 58], [86.5, 46], [87, 46], [87, 60], [40.7, 60]], ZX(-1), 50, 'cut')
w = [[9.4,18],[9.4,22.5],[16.7,32.5],[h(50)-4.5,50],[9.5,52.5]]
prism('Jaw window', J, [[24 - y, z] for y, z in w] + [[24 + y, z] for y, z in w[::-1]], YZ(41), 18, 'cut')
for y in (8, 40):       # 6.3 lands, ten 1 mm relief slots; 6.1 printed too tight for the 6 mm rods
    cyl(f'Rod bore {y}', J, [41, y, 19], Xp, 6.3, 18)
    for i in range(5):
        a = math.radians(36 * i); c, s = math.cos(a), math.sin(a)
        prism(f'Rod relief {y} {i+1}', J, [[y + u * c - v * s, 19 + u * s + v * c] for u, v in ((-5,-.5),(5,-.5),(5,.5),(-5,.5))], YZ(41), 18, 'cut')
box('Rack boss', J, [42, 14.6, 17], [58, 21.5, 20.5])
box('Rack key pocket', J, [50, 12.6, 13], [56.8, 19.8, 14.7], 'cut')
cyl('Rack insert', J, [53.6, 16.6, 14], Zp, INS, 5.2)
cyl('Pad boss pocket', J, [41, 24, 60], Xp, 11, 4)
cyl('Pad screw hole', J, [45.4, 24, 60], Xp, CLR, 6)          # 0.4 skin at X 45 to 45.4, pushed through by the screw
cyl('Pad insert', J, [48.2, 24, 60], Xp, INS, 10); cyl('Pad insert face', J, [52.4, 24, 60], Xp, 7.5, 7)
# snap groove round the tip: a band minus the tip shrunk by 0.7
def tip(off, z0, zf): return [[24 - h(z0) - off * 1.032, z0], [24 - h(zf) - off * 1.032, zf], [24 + h(zf) + off * 1.032, zf], [24 + h(z0) + off * 1.032, z0]]
prism('Snap groove tool', 'Groove tool', tip(6, 50, 92), YZ(43.4), 1.2, 'new')
prism('Snap groove core', 'Groove tool', tip(-.7, 40, 85.8), YZ(43), 2, 'cut')
cmd('solid.combine', target=J, tools=['Groove tool'], operation='cut', name='Snap groove')

# ---- rack, prints back face (Z 7) down. Its pitch line is 7.5 from the gear axis; it reaches 9.3 past the axis with the jaw
# fully open, so a whole tooth is still to come there
R = 'Rack'; LINE = 24 - RP
def rack_teeth(x0, n):       # tooth i is centred on x0 + i pitches; rounded roots, tips broken 0.15
    tan, top, bot, out = math.tan(AL), LINE + M, LINE - 1.25 * M, []
    w = lambda y: PITCH / 4 - THIN / 2 - (y - LINE) * tan
    for i in range(n):
        c = x0 + PITCH * i; s = []
        yc = bot + ROUND; xc = w(yc) + ROUND / math.cos(AL)
        for k in range(5):
            a = math.radians(90 - (90 - math.degrees(AL)) * k / 4); s.append((xc - ROUND * math.cos(a), yc - ROUND * math.sin(a)))
        s += [(w(top - .15), top - .15), (w(top) - .12, top)]
        out += [[c - u, y] for u, y in s] + [[c + u, y] for u, y in s[::-1]]
    return out
teeth = rack_teeth(-6.6, 13)
prism('Rack body', R, [[-9.3, 12.5], [-9.3, teeth[0][1]]] + teeth + [[43.4, LINE - 1.25 * M], [44.6, LINE + M], [57.8, LINE + M], [57.8, BACK], [-7.8, BACK]], XY(7), 5.8, 'new')
prism('Rack rib', R, [[BACK + .05, 10.2], [BACK - 1.4, 11.65], [BACK - 1.4, 12.8], [BACK + .05, 12.8]], YZ(-7.8), 65.6)         # over the bearing's washer, beside its screw head
prism('Rack foot', R, [[47.5, BACK], [47.5, 16.6], [51.5, 20.6], [57.8, 20.6], [57.8, BACK]], XY(7), 6.2)
box('Rack key', R, [50.1, 12.7, 13], [56.7, 19.7, 14.6])
prism('Bearing flange relief', R, [[BACK - 1, 6.5], [BACK + 1.733, 6.5], [BACK, 8.5], [BACK - 1, 8.5]], YZ(-10), 57.5, 'cut')
cyl('Rack screw', R, [53.6, 16.6, 9.25], Zp, CLR, 6); cyl('Rack screw head', R, [53.6, 16.6, 6], Zp, 6.6, 2.85)

# ---- gear, prints flange down. Flange and bore as the stock gear; four M3 set screws come through the horn into the flange
G = 'Gear'
cyl('Gear flange', G, [0, 24, 4.2], Zp, 20, 2.1, 'new')
prism('Gear teeth', G, gear_points(), XY(6.2), 6.3)
cyl('Gear bore', G, [0, 24, 4], Zp, 6, 10)
for i, (x, y) in enumerate(((7, 24), (0, 31), (-7, 24), (0, 17))): cyl(f'Set screw hole {i+1}', G, [x, y, 4], Zp, 2.8, 2.3)

# ---- bearing washer, two of them
cyl('Washer disc', 'Bearing washer', [0, BY, 10], Zp, 7.8, 1, 'new'); cyl('Washer hole', 'Bearing washer', [0, BY, 9], Zp, CLR, 3)

# ---- TPU pad, prints lying on its grip face (X 36.5 down), so the rim, the snap ridge and the boss all grow upwards. Nothing on the grip face
# is flatter than 45 degrees, so TPU has nothing to bridge. (Standing on end it was 38 mm tall on 150 mm2, with the boss starting in the air.)
# Two V grooves, 9 wide and 4.5 deep, hold round handles both ways; a herringbone tread fills the flats, in long ridges rather than loose cubes.
T = 'TPU pad'; FACE = 36.5      # the jaw's face is at X 42
prism('Pad block', T, tip(2.1, 50, 88.5), YZ(FACE), 44.8 - FACE, 'new')
prism('Pad tip pocket', T, tip(.1, 40, 86.6), YZ(42), 4, 'cut')
prism('Pad ridge tool', 'Ridge', tip(1, 50, 87.5), YZ(43.5), 1, 'new'); prism('Pad ridge core', 'Ridge', tip(-.4, 40, 86.1), YZ(43), 2, 'cut')
cmd('solid.combine', target=T, tools=['Ridge'], operation='join', name='Pad snap ridge')
cyl('Pad boss', T, [41.5, 24, 60], Xp, 10.6, 3.5, 'join')
DOWN = lambda y, z, a: dict(origin=[0, y, z], x_dir=[0, math.cos(a), math.sin(a)], y_dir=[1, 0, 0])      # sketch (across, X), extrudes along (0, sin a, -cos a)
vee = lambda at: [[at - 5.5, FACE - 1], [at, FACE + 4.5], [at + 5.5, FACE - 1]]
prism('Grip groove across', T, [[z, x] for z, x in vee(74)], ZX(0), 50, 'cut')                    # for a handle standing upright
prism('Grip groove along', T, vee(24), DOWN(0, 45, 0), -37, 'cut')                                # for a handle pointing ahead; ends before the tip
notch = [[-1, FACE - .1], [0, FACE + .9], [1, FACE - .1]]
for i, z in enumerate((83.4, 86)): prism(f'Tip notch {i+1}', T, [[z + u, x] for u, x in notch], ZX(0), 50, 'cut')
for i in range(8):       # from the long groove outwards and towards the tip, 3.2 apart
    z = 37.5 + i * 3.2 * math.sqrt(2)
    prism(f'Tread R{i+1}', T, notch, DOWN(27, z, math.radians(135)), 26, 'cut'); prism(f'Tread L{i+1}', T, notch, DOWN(21, z, math.radians(-135)), 26, 'cut')
cyl('Pad head recess', T, [FACE - 1, 24, 60], Xp, 6.4, 44 - FACE); cyl('Pad screw clearance', T, [FACE - 1, 24, 60], Xp, 3.6, 12)
box('Head bridge 1', T, [43, 22.2, 57.5], [43.2, 25.8, 62.5], 'cut'); box('Head bridge 2', T, [43, 22.2, 58.2], [43.4, 25.8, 61.8], 'cut')      # so the hole prints over the head recess
for b, c in ((F,'#2f353d'),(K,'#c8452f'),(J,'#c8452f'),(R,'#2f353d'),(G,'#c8452f'),('Bearing washer','#c8452f'),(T,'#3b82c4')): cmd('appearance.assign', bodies=[b], color=c)

# ---- bearing MF106ZZ, flange against the frame so the racks drop straight in past it
B = 'MF106ZZ bearing'
cyl('Bearing body', B, [0, BY, 7], Zp, 10, 3, 'new'); cyl('Bearing flange', B, [0, BY, 7], Zp, 11.2, .6, 'join'); cyl('Bearing bore', B, [0, BY, 6], Zp, 6, 5)

# ---- assembly: S mm of closing travel (0 = open)
S = float(sys.argv[2]) if len(sys.argv) > 2 else 0
cmd('component.from_bodies', bodies=[F, K, J, R, G, 'Bearing washer', T, B])
def mul(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) + (a[i][3] if j == 3 else 0) for j in range(4)] for i in range(3)]
I = [[1,0,0,0],[0,1,0,0],[0,0,1,0]]; TURN = [[-1,0,0,0],[0,-1,0,48],[0,0,1,0]]        # the left-hand side
shift = lambda s: [[1,0,0,s],[0,1,0,0],[0,0,1,0]]; RIGHT = shift(-S); LEFT = mul(shift(S), TURN); up = lambda d: [[1,0,0,0],[0,1,0,d],[0,0,1,0]]
def at(p, z):       # local z pointing along the axis z, origin at p
    x = [0, 1, 0] if z[1] == 0 else [1, 0, 0]; y = [z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]]
    return [[x[i], y[i], z[i], p[i]] for i in range(3)]
def put(comp, poses, make=None):
    for i, m in enumerate(poses):
        if i or make: cmd('occurrence.copy', component=comp) if i else make()
        if i == 0 and m == I: continue
        cmd('occurrence.move', occurrence=f'{comp}:{i+1}', to_matrix=[round(v, 9) for r in m for v in r], move_grounded=True)
for c in (J, R, T): put(c, [RIGHT, LEFT])
a = -math.radians(5.42) - S / RP; c, s = math.cos(a), math.sin(a)        # the gear turned to mesh with the racks
put(G, [[[c, -s, 0, 24 * s], [s, c, 0, 24 - 24 * c], [0, 0, 1, 0]]])
put(K, [I, TURN]); put('Bearing washer', [I, up(48 - 2 * BY)]); put(B, [I, up(48 - 2 * BY)])
both = lambda m: [mul(RIGHT, m), mul(LEFT, m)]; hw = lambda z, *ps: [at(p, z) for p in ps]
fwd, back, inn, out = [0,0,1], [0,0,-1], [-1,0,0], [1,0,0]
rot = lambda ms: ms + [mul(TURN, m) for m in ms]
import os; STEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware', 'M3x5x4 heat-set insert.step')
N = 'M3x5x4 heat-set insert'
put(N, hw(fwd, [0,BY,2.4], [0,48-BY,2.4]) + rot(hw(back, [62,17,19], [62,31,19])) + both(at([53.6,16.6,14.7], fwd)) + both(at([52.4,24,60], inn)),
    lambda: cmd('file.insert_step', path=os.path.normpath(STEP), name=N, link=False))
def bhcs(L, poses):
    n = f'M3x{L} BHCS (ISO 7380)'
    put(n, poses, lambda: cmd('parts.insert', family='button_head_cap_screw', size='M3', length=L, point=[0,0,0], name=n))
bhcs(8, hw(fwd, [0,BY,11], [0,48-BY,11]))
bhcs(10, rot(hw(fwd, [62,17,25.3], [62,31,25.3])) + both(at([53.6,16.6,8.85], back)) + both(at([43,24,60], inn)))
n = 'M2x8 SHCS (ISO 4762)'       # frame to servo 6
put(n, hw(fwd, [-10.25,53,4], [10.25,53,4], [10.25,32.36,4]), lambda: cmd('parts.insert', family='socket_head_cap_screw', size='M2', length=8, point=[0,0,0], name=n))
json.dump({'commands': C}, open(sys.argv[1], 'w'))
print(len(C), 'commands')
