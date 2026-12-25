"""Builds the DOVE electronics housing v1 as a SolidCraft command script: one box for the servo board, a Raspberry Pi 5 with its Active
Cooler and a 12 V to 5 V converter. It takes the place of the electronics box, its cap and the Pi case.

Usage: python3 pi_housing_v1.py OUT.json ; solidcraft-cli run OUT.json --save pi-housing-v1.sc --out pi-housing-v1.step
Frame = the arm's world frame, mm: x across (+x is the arm's left), y back, z up, table z 0. It slides onto the base's dovetail like the old box.
The Pi lies flat, parts up: its board drawing's (x, y) is (X0 + x, YP + y). USB and network look to +x, the SD card to -x, and the
power port to the servo board, where the converter's USB-C plug goes in. One 12 V plug feeds everything.
12 screws, no inserts: 4 M2x8 hold the Pi, 2 M2x6 the servo board (a pad and the cover hold its top edge), 4 M2x8 the cover.
Printing: floor as drawn, cover on its back wall. No supports."""
import json, math, sys
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def op_(p, body, op, name): p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body])); p['name'] = name; return p
YZ = lambda x: dict(origin=[x, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1])      # sketch (y, z), extrudes +x
XY = lambda z: dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0])      # sketch (x, y), extrudes +z
def prism(name, body, pts, plane, dist, op='cut', **k):
    cmd('sketch.create', plane=plane, name=name + ' sketch'); cmd('sketch.line', points=pts, closed=True); cmd('sketch.finish')
    cmd('solid.extrude', **op_(dict(sketch=name + ' sketch', distance=dist, **k), body, op, name))
def box(name, body, a, b, op='cut'): cmd('solid.box', **op_(dict(corner=a, length=b[0]-a[0], width=b[1]-a[1], height=b[2]-a[2]), body, op, name))
def cyl(name, body, base, axis, d, h, op='cut'): cmd('solid.cylinder', **op_(dict(base=base, axis=axis, diameter=d, height=h), body, op, name))
Xp, Yp, Zp = [1, 0, 0], [0, 1, 0], [0, 0, 1]

# ---- bought parts: measure them, then change these
CONV = (46.0, 27.0, 14.0)                # converter body: long (y), wide (x), thick (z)
JACK, SWITCH = 11.2, (13.0, 19.4)        # hole for the 12 V socket, opening for the rocker switch (x, y)

# ---- where things are
X0, YP, ZB = -43.9, 96.0, 8.4            # Pi: its SD edge, its power edge, its underside
WALL, OUT, IN = 2.4, 46.9, 44.5          # USB sockets end just inside, so that the cover drops over them; the SD card ends flush with the outside
FRONT, WF, BACK, IB = 60.0, 65.5, 155.6, 152.6      # front wall 60 to 65.5; back wall 152.6 to 155.6
TOP, KNEE, END = 53.0, 100.0, 31.0       # flat top up to the knee, then down to END at the back
S = (TOP - END) / (BACK - KNEE); T = WALL * math.hypot(1, S)
roof = lambda y: min(TOP - WALL, TOP - T - S * (y - KNEE))                    # the cover's inside height
AX, AZ = 5.0, -8.0                       # servo board, moved from its place in board-holder-v1; high enough for a hex key over the Pi's posts
at = lambda x, y: (X0 + x, YP + y)
HOLES = [at(3.5, 3.5), at(61.5, 3.5), at(3.5, 52.5), at(61.5, 52.5)]

# ---- floor: plate, front wall with the dovetail slot, posts
F = 'Housing floor'
box('Floor plate', F, [-IN + .3, FRONT, 0], [IN - .3, IB - .3, 2.4], 'new')
box('Front wall', F, [-IN + .3, FRONT, 0], [IN - .3, WF, TOP - WALL - .3], 'join')
prism('Dovetail slot', F, [[-9.65, 59], [-9.65, 60.5], [-10.75, 61.6], [-10.75, 63], [10.75, 63], [10.75, 61.6], [9.65, 60.5], [9.65, 59]], XY(-1), 11.6)
for i, (x, y) in enumerate(HOLES):
    cyl(f'Pi post {i+1}', F, [x, y, 1], Zp, 7, ZB - 1, 'join'); cyl(f'Pi screw {i+1}', F, [x, y, 1.2], Zp, 1.7, 10)     # M2x8 ends at 1.8
for s, n in ((1, 'R'), (-1, 'L')):
    x = AX + s * 14
    box(f'Board post {n}', F, [x - 3.3 + .8 * (s < 0), WF - 1, 1], [x + 3.3 - .8 * (s > 0), 68.5, 20.2 + AZ], 'join'); cyl(f'Board screw {n}', F, [x, 63.7, 17.5 + AZ], Yp, 1.7, 6)      # M2x6 ends at 64.1
    box(f'Cover block {n}', F, [s * 30 - 3.5, 146.3, 1], [s * 30 + 3.5, IB - .3, 6.4], 'join'); cyl(f'Cover back screw {n}', F, [s * 30, 145, 4], Yp, 1.7, 9)
    cyl(f'Cover side screw {n}', F, [s * 35.5, 62.75, 40], [s, 0, 0], 1.7, 9.5)
prism('Board pad', F, [[WF - 1, 48.8 + AZ], [WF, 49.8 + AZ], [68.5, 52.8 + AZ], [68.5, 57 + AZ], [WF - 1, 57 + AZ]], YZ(AX - 9), 10.5, 'join')

# ---- cover
K = 'Housing cover'
prism('Cover block', K, [[FRONT + .3, .4], [BACK, .4], [BACK, END], [KNEE, TOP], [FRONT + .3, TOP]], YZ(-OUT), 2 * OUT, 'new')
cmd('solid.chamfer', edges=[[OUT, BACK, 15], [-OUT, BACK, 15]], distance=3.5, name='Back corners')
cmd('solid.chamfer', edges=[[s * OUT, (FRONT + .3 + KNEE) / 2, TOP] for s in (1, -1)] + [[s * OUT, 127, TOP - S * (127 - KNEE)] for s in (1, -1)], distance=2.5, name='Top edges')
prism('Cover hollow', K, [[FRONT - 1, -1], [IB, -1], [IB, roof(IB)], [KNEE + (WALL - T) / S, TOP - WALL], [FRONT - 1, TOP - WALL]], YZ(-IN), 2 * IN)
# ports on the arm's left
for n, y0, y1, h in (('USB', 21.3, 54.7, 18), ('Network', 2.3, 18.2, 14.6)):                    # USB: room for the plugs' bodies too
    box(n, K, [IN - 1, YP + y0 - .5, ZB - .6], [OUT + 1, YP + y1 + .5, ZB + h + .5])
cyl('12 V socket', K, [IN - 1, 84, 14], Xp, JACK, 4)
box('Servo board USB', K, [IN - 1, 67.7, 18 + AZ], [OUT + 1, 76, 32 + AZ])
# SD card, power button, light on the arm's right; thin spot to cut out for the Pi's own supply
box('SD card', K, [-OUT - 1, YP + 22, 3.4], [-IN + 1, YP + 34.6, 12.4])
cyl('Button hole', K, [-OUT - 1, YP + 18.35, ZB + 2.75], Xp, 4, 4); cyl('Light hole', K, [-OUT - 1, YP + 13.3, ZB + 1.8], Xp, 2.2, 4)
box('Cut-out for a USB-C cable', K, [-OUT + .6, 72, 4.5], [-IN + 1, 86, 14.5])
# top: motor switch, servo wire
a, b = SWITCH; box('Motor switch', K, [34 - a / 2, 80 - b / 2, 49], [34 + a / 2, 80 + b / 2, 54])
box('Motor switch thin wall', K, [34 - a / 2 - 1.5, 80 - b / 2 - 1.5, 49], [34 + a / 2 + 1.5, 80 + b / 2 + 1.5, TOP - 1.6])
box('Servo wire slot', K, [-9.2, 68, 49], [-5.8, 76.5, 54]); box('Servo wire way in', K, [-8.2, 59, 49], [-6.8, 69, 54])      # the strands press in one by one
# screws: heads sunk, 1 mm left under them
for s, n in ((1, 'R'), (-1, 'L')):
    cyl(f'Back screw hole {n}', K, [s * 30, 151, 4], Yp, 2.4, 6); cyl(f'Back screw head {n}', K, [s * 30, IB + 1, 4], Yp, 4.4, 4)
    cyl(f'Side screw hole {n}', K, [s * 43.5, 62.75, 40], [s, 0, 0], 2.4, 5); cyl(f'Side screw head {n}', K, [s * (IN + 1), 62.75, 40], [s, 0, 0], 4.4, 4)
# air: over the fan, on down the back, and beside the fins
hexa = lambda c, l, w=2.4: [[c - w, -l], [c, -l - w * 1.15], [c + w, -l], [c + w, l], [c, l + w * 1.15], [c - w, l]]
d = [0, 1 / math.hypot(1, S), -S / math.hypot(1, S)]
for i in range(5):                                                            # between the converter's ribs
    x = -20 + 10 * i
    prism(f'Fan slot {i+1}', K, hexa(x, 14), dict(origin=[0, 128, TOP - S * 28], x_dir=[1, 0, 0], y_dir=d), 8, direction='symmetric')
    prism(f'Back slot {i+1}', K, hexa(x, 5), dict(origin=[0, 154, 18.5], x_dir=[1, 0, 0], y_dir=[0, 0, -1]), 6, direction='symmetric')
for i in range(5): y = 122 + 5.6 * i; box(f'Side slot {i+1}', K, [-OUT - 1, y - 1.2, 16], [-IN + 1, y + 1.2, 27])
# channel for the converter, slid in from the front: the front wall closes it
L, Wd, H = CONV; xr = -IN + Wd + .6; zt = roof(WF + L + .5) - .2; zs = zt - H - .6; ye = WF + L + .6
meet = lambda y, z: (TOP - T + S * KNEE + y - z) / (1 + S)                    # where a 45 degree line from (y, z) reaches the roof
y1 = meet(ye + 1, zs - 2.4); prism('Channel rib', K, [[WF + .3, TOP - 1.5], [WF + .3, zs - 2.4], [ye + 1, zs - 2.4], [y1 + .5, zs - 2.4 + y1 + .5 - ye - 1], [KNEE, TOP - 1.5]], YZ(xr), 2.4, 'join')
prism('Channel ledge R', K, [[xr + .5, WF + .3], [xr - 6, WF + .3], [xr - 6, ye - 5.5], [xr + .5, ye + 1]], XY(zs - 2.4), 2.4, 'join')
prism('Channel ledge L', K, [[-IN - .5, WF + .3], [-IN + 6, WF + .3], [-IN + 6, ye - 5.5], [-IN - .5, ye + 1]], XY(zs - 2.4), 2.4, 'join')
y2 = meet(ye + 1.6, zt - 7)
for i, x in enumerate((-IN + Wd * .3, -IN + Wd * .7)):
    prism(f'Channel stop {i+1}', K, [[WF + .3, TOP - 1.5], [WF + .3, zt], [ye, zt], [ye, zt - 7], [ye + 1.6, zt - 7], [y2 + .5, zt - 7 + y2 + .5 - ye - 1.6], [KNEE, TOP - 1.5]], YZ(x - 1), 2, 'join')
# rib that keeps the servo board's top edge back
prism('Board rib', K, [[70.4, TOP - 1.5], [70.4, 53 + AZ], [72.8, 53 + AZ], [71.3 + TOP - 53 - AZ, TOP - 1.5]], YZ(AX - 8.8), 7, 'join')
for b_, c in ((F, '#2f353d'), (K, '#2f353d')): cmd('appearance.assign', bodies=[b_], color=c)
if __name__ == '__main__': json.dump({'commands': C}, open(sys.argv[1], 'w')); print(len(C), 'commands; converter channel z', round(zs, 1), 'to', round(zt, 1), 'x to', round(xr, 1))
