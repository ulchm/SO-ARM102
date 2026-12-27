"""Builds the DOVE base v1 (base, base ring, horn washer, bottom ring, spacer ring, servo holder) as a SolidCraft command script.

Usage: python3 base_v1.py OUT.json [--no-hardware] [--washer-2.0] ; solidcraft-cli run OUT.json --save base-v1.sc --out base-v1.step
Frame W, mm: x across the arm, y back, z up, z 0 = table, base rotation axis = z axis. The .sc goes into the assembly with the
identity matrix. Stand still: base, base ring, washer (on servo 1's horn). Turn: bottom ring, spacer, servo holder, servo 1.
Replaces SO102.02.010 to .060. The stock top plate is gone: its floor is part of the servo holder, its bearing shoulder is the spacer.
The dove (custom/art/dove.json) is a pocket in both outer ear faces with a glued-in inlay; the pocket is 1.4 deep because the 1.2 inlay
prints about 1.25 thick and needs room for glue. Print the inlays with the visible side down.
Print: all as drawn (lowest face down) except the base ring and the horn washer, which print upside down."""
import json, math, os, sys
C = []; HW = '--no-hardware' not in sys.argv
def cmd(c, **p): C.append({'command': c, 'params': p})
def prism(name, body, pts, plane, dist, op='join'):
    cmd('sketch.create', plane=plane, name=name + ' sketch')
    cmd('sketch.line', points=[[round(a, 5) for a in q] for q in pts], closed=True)
    cmd('sketch.finish')
    p = dict(sketch=name + ' sketch', distance=dist, name=name)
    p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body]))
    cmd('solid.extrude', **p)
XY = lambda z: dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0])      # sketch (x, y), extrudes +z
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (y, z), extrudes +x
ZX = lambda y: dict(origin=[0, y, 0], x_dir=[0, 0, 1], y_dir=[1, 0, 0])      # sketch (z, x), extrudes +y
def box(name, body, a, b, op='join'):
    p = dict(corner=a, length=b[0] - a[0], width=b[1] - a[1], height=b[2] - a[2], name=name, operation=op)
    p.update(dict(body_name=body) if op == 'new' else dict(targets=[body])); cmd('solid.box', **p)
def cyl(name, body, base, axis, d, h, op='cut'):
    p = dict(base=base, axis=axis, diameter=d, height=h, name=name, operation=op)
    p.update(dict(body_name=body) if op == 'new' else dict(targets=[body])); cmd('solid.cylinder', **p)
def cone(name, body, base, axis, d1, d2, h, op='join'):
    cmd('solid.cone', base=base, axis=axis, radius=d1 / 2, top_radius=d2 / 2, height=h, name=name, operation=op, targets=[body])
Xp, Xm, Zp = [1, 0, 0], [-1, 0, 0], [0, 0, 1]
INS, CLR, HEAD = 4.8, 3.4, 6.6     # insert hole (the maker's 4.4 + 0.4, they print small), M3 clearance, BHCS head recess
pol = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
def seat(name, body, x, y, z0, z, head, hole, top):
    """Head recess from below (z0 to z) and hole up to top, with two bridging steps so it prints without a support or a skin."""
    c = math.sqrt(head * head - hole * hole) / 2 - .02; h = hole / 2
    cyl(name + ' head', body, [x, y, z0], Zp, head, z - z0)
    box(name + ' step 1', body, [x - h, y - c, z - .1], [x + h, y + c, z + .2], 'cut')
    box(name + ' step 2', body, [x - h, y - h, z], [x + h, y + h, z + .4], 'cut')
    cyl(name + ' hole', body, [x, y, z], Zp, hole, top - z)

HEX = [30, 90, 150, 210, 270, 330]                       # both 6-screw circles, same angles as stock
R0, SC = 48, 43.6                                        # outside radius and screw circle of the turning rings (stock 45 and 41.5)
PINS = [0, 60, 180]                                      # not symmetric, so the bottom ring goes on one way only
IN, OUT = 26, SC                                         # inner circle (base to base ring), outer circle (rings to servo holder)
S1, S2, S3 = 8.85, 14.85, 28.65                          # head seats: base, bottom ring, servo 1 screws

# ---- base: the stock outline, hub, stop height and board holder tongue
B = 'Base'
prism('Base plate', B, [[-46,50.01],[-46,60],[46,60],[46,50.01]], XY(0), 10, 'new')
def arc(cx, cy, r, a0, a1, n=10): return [[cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))] for i in range(n + 1)]
prism('Base outline', B, arc(50,-35,15,-90,-60) + arc(65,-26.34,15,-60,0) + arc(65,24.84,15,0,60) + arc(47.4,35.001,15.01,60,90)
      + arc(-47.4,35.001,15.01,90,120) + arc(-65,24.84,15,120,180) + arc(-65,-26.34,15,180,240) + arc(-50,-35,15,240,270), XY(0), 10)
cmd('solid.fillet', edges=[[46, 60, 5], [-46, 60, 5]], radius=4, name='Back corners')
prism('Board holder tongue', B, [[-9,59.9],[-9,60],[-10.5,61.5],[-10.5,62.5],[10.5,62.5],[10.5,61.5],[9,60],[9,59.9]], XY(0), 10)
prism('Tongue top chamfer', B, [[10.1,61.2],[8.8,62.5],[8.8,63],[10.1,63]], dict(origin=[-12,0,0], x_dir=[0,0,1], y_dir=[0,1,0]), -24, 'cut')
prism('Tongue foot chamfer', B, [[-.1,62.0],[.4,62.5],[.4,63],[-.1,63]], dict(origin=[-12,0,0], x_dir=[0,0,1], y_dir=[0,1,0]), -24, 'cut')
cyl('Bearing seat', B, [0, 0, 9], Zp, 64, 4, 'join'); cyl('Hub', B, [0, 0, 9], Zp, 59.74, 6, 'join')      # 6812 inner race, 0.13 slip a side
prism('Stop rib', B, [[9.9,-7.08],[20,-1.25],[20,1.25],[9.9,7.08]], ZX(50.7), 9.3)
w = lambda r, a: r * math.sin(math.radians(a))
prism('Stop blade', B, [[-w(48.4,1.9),48.4],[w(48.4,1.9),48.4],[w(51,1.9),51],[-w(51,1.9),51]], XY(9.9), 10.1)
cyl('Bore', B, [0, 0, -1], Zp, 42, 20)
for a in HEX:
    x, y = pol(IN, a); seat(f'Ring screw {a}', B, x, y, -1, S1, HEAD, CLR, 16)
    x, y = pol(OUT, a); cyl(f'Access hole {a}', B, [x, y, -1], Zp, 7, 12)
for x in (-40, 40):
    for y in (-40, 40): cyl(f'Table hole {x} {y}', B, [x, y, -1], Zp, 8.2, 12); cyl(f'Table bolt recess {x} {y}', B, [x, y, 5], Zp, 16.5, 6)
for s, n in ((1, 'R'), (-1, 'L')):
    for y in (-24, -8, 8, 24): prism(f'Window {n} {y}', B, [[s*x, y+d] for x, d in ((53,-4.5),(71,-4.5),(74,-1.5),(74,1.5),(71,4.5),(53,4.5))], XY(-1), 12, 'cut')

# ---- base ring: clamps the inner race, carries the horn screws; prints upside down
K = 'Base ring'
cyl('Ring body', K, [0, 0, 15.2], Zp, 59.74, 9.8, 'new'); cyl('Ring flange', K, [0, 0, 23], Zp, 64, 2, 'join')
cyl('Ring hollow', K, [0, 0, 14], Zp, 42, 4); cyl('Horn screw opening', K, [0, 0, 14], Zp, 6, 12)
for a in HEX:
    x, y = pol(IN, a); cyl(f'Ring insert {a}', K, [x, y, 20.6], Zp, INS, 5); cyl(f'Ring clearance {a}', K, [x, y, 15], Zp, CLR, 6)
    x, y = pol(18.5, a + 30); cyl(f'Ring window {a}', K, [x, y, 14], Zp, 14, 12)
for a in (0, 90, 180, 270):
    x, y = pol(7, a); cyl(f'Horn screw {a}', K, [x, y, 17], Zp, CLR, 9); cyl(f'Horn head {a}', K, [x, y, 17], Zp, HEAD, 3)   # seat z 20
PEGS = [45, 225]                                         # the washer's pegs: hole 4.4 (prints about 4.0), peg 4.0
for a in PEGS: x, y = pol(7, a); cyl(f'Washer peg hole {a}', K, [x, y, 21.4], Zp, 4.4, 5); cone(f'Washer peg mouth {a}', K, [x, y, 24.6], Zp, 4.4, 5.2, .4, 'cut')

# ---- washer between horn (face at z 26.8) and base ring; the stock 2.0 mm washer overlaps the horn by 0.2
# two pegs hold it on the ring with its screw holes in line; notches in the rim tell the sizes apart: one = 1.8, two = 2.0
WT = 2.0 if '--washer-2.0' in sys.argv else 1.8
W = 'Horn washer'
cyl('Washer disc', W, [0, 0, 25], Zp, 19.7, WT, 'new'); cyl('Washer centre', W, [0, 0, 24], Zp, 7.4, 4)
for a in (0, 90, 180, 270): x, y = pol(7, a); cyl(f'Washer hole {a}', W, [x, y, 24], Zp, CLR, 4)
for a in PEGS: x, y = pol(7, a); cyl(f'Washer peg {a}', W, [x, y, 22.8], Zp, 4, 2.4, 'join'); cone(f'Washer peg tip {a}', W, [x, y, 22], Zp, 3.2, 4, .8)
for a in ([135] if WT < 1.9 else [127, 143]): x, y = pol(9.85, a); cyl(f'Washer size notch {a}', W, [x, y, 24], Zp, 2, 4)

# ---- bottom ring: holds the outer race from below, carries the turn stop and three pins
G = 'Bottom ring'
cyl('Bottom ring body', G, [0, 0, 11], Zp, 2 * R0, 11.85, 'new')
prism('Turn stop', G, [[-w(47,2),-47],[-w(50,2),-50],[w(50,2),-50],[w(47,2),-47]], XY(11), 11.85)
cyl('Race pocket', G, [0, 0, 13], Zp, 78.3, 12); cyl('Lip bore', G, [0, 0, 10], Zp, 74.4, 5)
for a in HEX: x, y = pol(OUT, a); seat(f'Outer screw {a}', G, x, y, 10, S2, HEAD, CLR, 24)
for a in PINS: x, y = pol(OUT, a); cyl(f'Pin {a}', G, [x, y, 22], Zp, 4.4, 6.4, 'join'); cone(f'Pin tip {a}', G, [x, y, 28.4], Zp, 4.4, 3.2, .6)

# ---- spacer: the shoulder above the outer race
P = 'Spacer ring'
cyl('Spacer body', P, [0, 0, 23], Zp, 2 * R0, 4, 'new'); cyl('Spacer bore', P, [0, 0, 22], Zp, 74.4, 6)
for a in HEX: x, y = pol(OUT, a); cyl(f'Spacer screw {a}', P, [x, y, 22], Zp, 3.6, 6)
for a in PINS: x, y = pol(OUT, a); cyl(f'Spacer pin {a}', P, [x, y, 22], Zp, 5, 6)

# ---- servo holder: disc, two ears, front and back walls; prints upright on the disc
H = 'Servo holder'; XI, XO = 21, 32                       # ear inner face (stock) and outer face
cyl('Disc', H, [0, 0, 27], Zp, 2 * R0, 6, 'new')
cmd('solid.chamfer', body=H, edges=[[R0, 0, 27], [R0, 0, 33]], distance=.6, name='Disc edge')
a0 = math.atan2(100 - 33, -40 + 33.5); d0 = math.hypot(67, 6.5); t = a0 + math.asin(15 / d0); L = math.sqrt(d0 * d0 - 225)      # tangent to the ear nose
nose = [-33.5 + L * math.cos(t), 33 + L * math.sin(t)]
ear = [[-33.5, 32], [-33.5, 33], nose, [-40, 100], [-40, 115], [-12, 115], [25, 78], [25, 32]]
for s, n in ((1, 'R'), (-1, 'L')):
    x0 = min(s * XI, s * XO)
    prism('Ear ' + n, H, ear, YZ(x0), XO - XI); cyl('Ear nose ' + n, H, [x0, -40, 100], Xp, 30, XO - XI, 'join')
prism('Front wall', H, [[-XO,-30],[-XO,-34.5],[-25,-40],[-20,-41],[20,-41],[25,-40],[XO,-34.5],[XO,-30],[XI,-30],[XI,-36],[-XI,-36],[-XI,-30]], XY(32), 42)
back = [pol(40.6, a) for a in (38, 45, 52, 59, 66, 73, 81, 90)]           # inside the stock back: the forearm hangs close behind it
prism('Back wall', H, [[x, y] for x, y in back] + [[-x, y] for x, y in back[-2::-1]] + [[-XO,23],[-XI,23],[-XI,27],[-12.65,27],[-12.65,35.4],[12.65,35.4],[12.65,27],[XI,27],[XI,23],[XO,23]], XY(32), 42)
box('Servo front wall', H, [-22, -14.4, 32], [22, -10.4, 67])
for s, n in ((1, 'R'), (-1, 'L')):
    prism(f'Servo rail {n}', H, [[32, s*22], [32, s*12.65], [57, s*12.65], [60, s*13.65], [67.35, s*XI], [68.35, s*22]], ZX(-5), 4)
    prism('Foot gusset ' + n, H, [[32, s*31], [32, s*43], [33, s*43], [44, s*XO], [45, s*31]], ZX(-14), 28)
# servo 1: case pocket, horn opening, label panel recess, four M2 screws from below
box('Servo pocket', H, [-12.65, -10.4, 30], [12.65, 35.4, 34], 'cut'); cyl('Horn opening', H, [0, 0, 26], Zp, 21.6, 8)
box('Servo panel recess', H, [-7.5, 0, 28.4], [7.5, 35.4, 31], 'cut')
for x in (-10.25, 10.25):
    for y in (8.3, 29): seat(f'Servo screw {x} {y}', H, x, y, 26, S3, 4.8, 2.8, 31)
for a in HEX: x, y = pol(OUT, a); cyl(f'Disc insert {a}', H, [x, y, 26], Zp, INS, 5.65)
for a in PINS: x, y = pol(OUT, a); cyl(f'Disc pin hole {a}', H, [x, y, 26], Zp, 5.2, 3.6)
# shoulder horns: boss faces 0.1 back from the stock ones, seats as deep as the stock countersunk screws
for s, n, face, st in ((1, 'R', 19.3, 26.4), (-1, 'L', 18.1, 25.5)):
    ax = [s, 0, 0]
    cyl('Horn boss ' + n, H, [s * face, -40, 100], ax, 20, 23 - face, 'join')
    cone('Horn boss root ' + n, H, [s * 20, -40, 100], ax, 20, 22.4, 1.2)
    prism('Horn boss chamfer ' + n, H, [[80, s*(face-1)], [90.4, s*(face-1)], [91.4, s*face], [91.4 - (20.5 - face), s*20.5], [80, s*20.5]], ZX(-55), 30, 'cut')
    # open groove from the shoulder up, so the lower arm slides in with its horn screw (R) and the servo's rear stub (L) in place
    box('Horn slot ' + n, H, [min(s * 17, s * 21.2), -43.7, 100], [max(s * 17, s * 21.2), -36.3, 121], 'cut')
    cyl('Horn centre screw ' + n, H, [s * 17, -40, 100], ax, 7.4, 6); cyl('Horn centre ' + n, H, [s * 17, -40, 100], ax, 4, 20)
    for i, (y, z) in enumerate(((-33, 100), (-40, 107), (-47, 100), (-40, 93))):
        cyl(f'Shoulder screw {n}{i+1}', H, [s * 17, y, z], ax, CLR, 12); cyl(f'Shoulder head {n}{i+1}', H, [s * st, y, z], ax, HEAD, 9)
# dove on both outer faces: beak to the front, tips rounded to 0.4, eye left standing. The inlay is FIT smaller all round and its eye hole EYE
# wider than the post (0.15 and 0.3 did not go in: small holes print about 0.4 under). Its first layer, the visible side, is FOOT smaller again,
# because it gets squashed outwards on the bed.
def dense(P, step=.12):
    o = []
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        n = max(1, math.ceil(math.dist((a, b), (c, d)) / step)); o += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    return o
def offset(P, d):
    """Move a closed counter-clockwise polygon by d (out if positive), corners rounded, folded-over bits dropped."""
    Q = dense(P); n = len(Q); out = []; cells = {}
    for q in Q: cells.setdefault((int(q[0] // 1), int(q[1] // 1)), []).append(q)
    near = lambda p: min((math.dist(p, q) for i in (-1, 0, 1) for j in (-1, 0, 1) for q in cells.get((int(p[0] // 1) + i, int(p[1] // 1) + j), ())), default=9)
    for i, (x, y) in enumerate(Q):
        a1 = math.atan2(y - Q[i-1][1], x - Q[i-1][0]); a2 = math.atan2(Q[(i+1) % n][1] - y, Q[(i+1) % n][0] - x)
        t = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi; k = max(1, math.ceil(abs(t) / .2)) if t * d > 0 else 1
        for j in range(k + 1):
            w = a1 + t * j / k - math.pi / 2; p = (x + d * math.cos(w), y + d * math.sin(w))
            if near(p) > abs(d) - .004: out.append(p)
    return thin(out)
def thin(P, tol=.008):
    def dp(a):
        if len(a) < 3: return a
        (x0, y0), (x1, y1) = a[0], a[-1]; L = math.dist(a[0], a[-1]) or 1e-9
        h, i = max((abs((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / L, i) for i, (x, y) in enumerate(a[1:-1], 1))
        return [a[0], a[-1]] if h < tol else dp(a[:i+1])[:-1] + dp(a[i:])
    m = max(range(len(P)), key=lambda i: math.dist(P[0], P[i])); o = dp(P[:m+1])[:-1] + dp(P[m:] + P[:1])[:-1]
    return [q for i, q in enumerate(o) if math.dist(q, o[i-1]) > .02]
art = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'dove.json')))
DW, DY, DZ, DEEP, THICK = 58, -37.5, 48.5, 1.4, 1.2                      # width, front end, lowest point, pocket and inlay depth
FIT, EYE, FOOT, LAYER1 = .35, .9, .15, .25
u0, u1, v0 = min(q[0] for q in art['outline']), max(q[0] for q in art['outline']), min(q[1] for q in art['outline']); k = DW / (u1 - u0)
dove = [(DY + (u - u0) * k, DZ + (v - v0) * k) for u, v in art['outline']]
if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(dove, dove[1:] + dove[:1])) < 0: dove = dove[::-1]
pocket = offset(offset(dove, -.4), .4); inlay, face = (offset(offset(dove, -.4 - q), .4) for q in (FIT, FIT + FOOT))
def turn(i): a, b, c = dove[i-1], dove[i], dove[(i+1) % len(dove)]; return (math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi
notches = [dove[i] for i in range(len(dove)) if turn(i) < -.6]             # points of the pocket wall that stick into the inlay
ey, ez, er = DY + (art['eye'][0] - u0) * k, DZ + (art['eye'][1] - v0) * k, art['eye'][2] * k
for s, n, name in ((1, 'R', 'Dove inlay right'), (-1, 'L', 'Dove inlay left')):
    f = XO - DEEP
    prism('Dove tool ' + n, 'Dove tool ' + n, pocket, YZ(f if s > 0 else -XO - 1), DEEP + 1, 'new')
    cyl('Dove eye ' + n, 'Dove tool ' + n, [s * (f - 1), ey, ez], [s, 0, 0], round(2 * er, 3), 5)
    cmd('solid.combine', target=H, tools=['Dove tool ' + n], operation='cut', name='Dove pocket ' + n)
    top = f + THICK - LAYER1                              # the visible layer starts here
    prism(name, name, inlay, YZ(f if s > 0 else -top), THICK - LAYER1, 'new'); prism(name + ' face', name, face, YZ(top if s > 0 else -f - THICK), LAYER1)
    for i, (y, z) in enumerate(notches):
        cyl(f'{name} notch {i+1}', name, [s * (f - 1), y, z], [s, 0, 0], round(2 * FIT + .06, 3), 5)
        cyl(f'{name} face notch {i+1}', name, [s * top, y, z], [s, 0, 0], round(2 * (FIT + FOOT) + .06, 3), 5)
    cyl(name + ' eye', name, [s * (f - 1), ey, ez], [s, 0, 0], round(2 * er + EYE, 3), 5)
    cyl(name + ' face eye', name, [s * top, ey, ez], [s, 0, 0], round(2 * er + EYE + 2 * FOOT, 3), 5)
# wires: no zip ties. A notch with a narrow mouth in the top of the wall; the three wires are pressed in one at a time and stay below the edge,
# clear of the lower arm. Front: servo 1 to 2, in the wall ahead of servo 1. Back: from the adapter board.
def wire_notch(name, x, y, top, seat):      # mouth 2.6, seat 4.4 wide and 4 high
    m, w = 1.3, 2.2; z = seat + 4
    cmd('sketch.create', plane=dict(origin=[x, y[1], 0], x_dir=[1, 0, 0], y_dir=[0, 0, 1]), name=name + ' sketch')
    cmd('sketch.line', points=[[-w + .6, seat], [w - .6, seat], [w, seat + .6], [w, z - .9], [m, z], [m, top - 1], [m + 1.2, top + .2], [m + 1.2, top + 1], [-m - 1.2, top + 1], [-m - 1.2, top + .2], [-m, top - 1], [-m, z], [-w, z - .9], [-w, seat + .6]], closed=True); cmd('sketch.finish')
    cmd('solid.extrude', sketch=name + ' sketch', distance=y[1] - y[0], operation='cut', targets=[H], name=name)
wire_notch('Wire notch front', -4.5, (-16, -9), 67, 60.8); wire_notch('Wire notch back', 0, (34, 42), 74, 66)

for b, c in ((B,'#2f353d'),(K,'#c8452f'),(W,'#d9a441'),(G,'#c8452f'),(P,'#d9a441'),(H,'#2f353d'),('Dove inlay right','#f2efe6'),('Dove inlay left','#f2efe6')): cmd('appearance.assign', bodies=[b], color=c)
cmd('component.from_bodies', bodies=[B, K, W, G, P, H, 'Dove inlay right', 'Dove inlay left'])

def at(p, z):       # local z pointing along the axis z, origin at p
    x = [0, 1, 0] if z[1] == 0 else [1, 0, 0]; y = [z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]]
    return [[x[i], y[i], z[i], p[i]] for i in range(3)]
def put(comp, poses, make):
    for i, m in enumerate(poses):
        make() if i == 0 else cmd('occurrence.copy', component=comp)
        cmd('occurrence.move', occurrence=f'{comp}:{i+1}', to_matrix=[round(v, 9) for r in m for v in r], move_grounded=True)
up, dn = [0, 0, 1], [0, 0, -1]; ring = lambda r, z: [[*pol(r, a), z] for a in HEX]
SHO = [(-33, 100), (-40, 107), (-47, 100), (-40, 93)]
if HW:                                                   # screws: head seat at the origin, shank along -z
    STEP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware', 'M3x5x4 heat-set insert.step')); N = 'M3x5x4 heat-set insert'
    put(N, [at(p, dn) for p in ring(IN, 25)] + [at(p, up) for p in ring(OUT, 27)], lambda: cmd('file.insert_step', path=STEP, name=N, link=False))
    def screw(fam, size, length, name, poses): put(name, poses, lambda: cmd('parts.insert', family=fam, size=size, length=length, point=[0,0,0], name=name))
    screw('button_head_cap_screw', 'M3', 16, 'M3x16 BHCS (ISO 7380)', [at(p, dn) for p in ring(IN, S1) + ring(OUT, S2)])
    screw('button_head_cap_screw', 'M3', 10, 'M3x10 BHCS (ISO 7380)', [at([*pol(7, a), 20], dn) for a in (0, 90, 180, 270)]
          + [at([26.4, y, z], Xp) for y, z in SHO] + [at([-25.5, y, z], Xm) for y, z in SHO])
    screw('socket_head_cap_screw', 'M2', 6, 'M2x6 SHCS (ISO 4762)', [at([x, y, S3], dn) for x in (-10.25, 10.25) for y in (8.3, 29)])
json.dump({'commands': C}, open(sys.argv[1], 'w'))
print(len(C), 'commands')
