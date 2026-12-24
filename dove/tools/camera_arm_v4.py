"""Builds the DOVE camera arm v4 and the gripper plate: the joint between the wrist, the camera and the gripper.

Usage: python3 camera_arm_v4.py OUT.json ; solidcraft-cli run OUT.json --save camera-arm-v4.sc --out camera-arm-v4.step
Frame = the camera arm's own, mm: x along the wrist's roll axis (+ = back to the wrist), y up, z across. The roll axis is y -17.3, z 0.
The hub sits on servo 5's horn at x 10, as before. Against v3 the camera moves 3.8 forward and servo 6 with the gripper 8.0.
Why: in v3 servo 6's plug had a 6 mm window, and two of its four screws hid behind the wrist. Now the gripper plate goes on
servo 6 on the bench, and four M3x10 from the sides hold it to the arm.
Printing: arm front (x -6.8) down, plate servo side (x -11) down. No supports."""
import json, os, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def op_(p, body, op, name): p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body])); p['name'] = name; return p
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (y, z), extrudes +x
XZ = lambda y: dict(origin=[0, y, 0], x_dir=[1, 0, 0], y_dir=[0, 0, -1])     # sketch (x, -z), extrudes +y
def prism(name, body, pts, plane, dist, op='cut'):
    cmd('sketch.create', plane=plane, name=name + ' sketch'); cmd('sketch.line', points=pts, closed=True); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=dist), body, op, name))
def box(name, body, a, b, op='cut'): cmd('solid.box', **op_(dict(corner=a, length=b[0]-a[0], width=b[1]-a[1], height=b[2]-a[2]), body, op, name))
def cyl(name, body, base, axis, d, h, op='cut'): cmd('solid.cylinder', **op_(dict(base=base, axis=axis, diameter=d, height=h), body, op, name))
Xp = [1, 0, 0]; SIDES = ((1, 'R'), (-1, 'L')); lohi = lambda s, a, b: tuple(sorted((s * a, s * b)))
XF, XB = -6.8, 2.0                       # front and back of the arm's block: 8.8 thick, 2 mm of wall on both sides of the insert holes
XS = -11.0                               # servo 6's screw pads: 4.2 of plate between it and the arm
XJ = (XF + XB) / 2                       # side screws, x
YJ = ((13, 'top'), (-16.5, 'low'))       # side screws, y
W, GAP, EAR = 17.0, .25, 4.0             # half width of the block, play per side, thickness of the ears

# ---- camera arm
A = 'Camera arm'
prism('Block', A, [[-29,-12],[-29,12],[-24,W],[20,W],[20,-W],[6,-W],[2,-21],[2,-22],[-6,-22],[-6,-21],[-10,-W],[-24,-W]], YZ(XF), XB - XF, 'new')
prism('Fork', A, [[19,-W],[19,W],[20,W],[28,25],[42,25],[42,11],[29,11],[25,7],[25,-7],[29,-11],[42,-11],[42,-25],[28,-25],[20,-W]], YZ(XF), 5, 'join')
cyl('Hub', A, [XB, -17.3, 0], Xp, 21.8, 7, 'join')
cmd('solid.cone', **op_(dict(base=[9, -17.3, 0], axis=Xp, radius=10.9, top_radius=9.9, height=1), A, 'join', 'Hub chamfer'))
prism('Wrist stop', A, [[2, 17], [4, 19], [8, 19], [8, 21], [7, 22], [2, 22]], XZ(-6), 8, 'join')
for y in (-22.25, -12.35):
    for z in (-4.95, 4.95):
        n = f'{y},{z}'
        cyl('Horn M3 ' + n, A, [XF - 1, y, z], Xp, 3.4, 20); cyl('Horn head ' + n, A, [XF - 1, y, z], Xp, 6.6, 2.35 - XF + 1)
        cyl('Skin ' + n, A, [2.35, y, z], Xp, 4.4, .4, 'join')          # prints as the pocket's roof; poke it out
cyl('Horn centre bore', A, [XF - 1, -17.3, 0], Xp, 6.5, 20)
# servo 6's two ports sit side by side, 19.8 wide with both plugs in: the openings are 20.6 there
sym = lambda h: h + [[y, -z] for y, z in reversed(h)]
prism('Wire opening', A, sym([[-6, 10], [-5.7, 10.3], [.5, 10.3], [1.8, 9], [17, 9], [18, 8]]), YZ(XF - 1), XB - XF + 10)
for s, n in SIDES:
    cyl(f'Fork M3 {n}', A, [XF - 1, 37, s * 18], Xp, 3.4, 8)
    for y, m in YJ: cyl(f'Side insert {m} {n}', A, [XJ, y, s * 10.7], [0, 0, s], 4.8, 8)      # the maker's 4.4 + 0.4: these holes print small

# ---- gripper plate
P = 'Gripper plate'; E = W + GAP; O = E + EAR
half = [[-28, 13], [-22, O], [-11, O], [-7, E], [3.5, E], [7.5, O], [18.5, O], [19.5, O - 1]]
prism('Plate', P, half + [[y, -z] for y, z in reversed(half)], YZ(XS), XF - XS, 'new')
for s, n in SIDES:
    for (y, m), (a, b) in zip(YJ, ((7.5, 18.5), (-22, -11))):
        lo, hi = lohi(s, E, O); box(f'Ear {m} {n}', P, [XF - 1, a, lo], [1.4, b, hi], 'join')
        cyl(f'Side screw {m} {n}', P, [XJ, y, s * (E - 1)], [0, 0, s], 3.4, EAR + 2)
prism('Plug window', P, sym([[-6.9, 13], [3, 13], [6.5, 9.5], [11.8, 9.5], [12.1, 9.8], [12.9, 9.1]]), YZ(XS - 1), XF - XS + 2)      # ports with room for fingers, and the raised label, straight through
cyl('Stub bore', P, [XS - 1, -17.3, 0], Xp, 8.4, 8)                      # servo 6's rear stub
for y in (15.45, -9):
    for s, n in SIDES:
        cyl(f'Servo screw {y} {n}', P, [XS - 1, y, s * 10.25], Xp, 2.7, 8); cyl(f'Servo screw head {y} {n}', P, [XS + 2.2, y, s * 10.25], Xp, 4.8, 8)       # M2x8: 5.8 in the servo, head flush
cmd('appearance.assign', bodies=[A], color='#2f353d'); cmd('appearance.assign', bodies=[P], color='#c8452f')

# ---- hardware
cmd('component.from_bodies', bodies=[A, P])
def put(comp, poses, make):
    for i, m in enumerate(poses):
        cmd('occurrence.copy', component=comp) if i else make()
        cmd('occurrence.move', occurrence=f'{comp}:{i+1}', to_matrix=m, move_grounded=True)
STEP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware', 'M3x5x4 heat-set insert.step')); N = 'M3x5x4 heat-set insert'
def zdir(p, s): return [s, 0, 0, p[0], 0, 1, 0, p[1], 0, 0, s, p[2]]        # local z along +-z
put(N, [zdir([XJ, y, s * W], -s) for s, _ in SIDES for y, _ in YJ], lambda: cmd('file.insert_step', path=STEP, name=N, link=False))
def xdir(p, s): return [0, 0, s, p[0], s, 0, 0, p[1], 0, 1, 0, p[2]]          # local z (the head's side) along +-x
def screw(family, size, length, name, poses): put(name, poses, lambda: cmd('parts.insert', family=family, size=size, length=length, point=[0, 0, 0], name=name))
screw('button_head_cap_screw', 'M3', 10, 'M3x10 BHCS (ISO 7380)', [zdir([XJ, y, s * O], s) for s, _ in SIDES for y, _ in YJ]
      + [xdir([2.35, y, z], -1) for y in (-22.25, -12.35) for z in (-4.95, 4.95)])                       # into servo 5's horn
screw('socket_head_cap_screw', 'M2', 8, 'M2x8 SHCS (ISO 4762)', [xdir([XS + 2.2, y, s * 10.25], 1) for y in (15.45, -9) for s, _ in SIDES])
json.dump({'commands': C}, open(sys.argv[1], 'w')); print(len(C), 'commands')
