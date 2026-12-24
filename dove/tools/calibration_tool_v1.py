"""Builds the DOVE calibration tool v1: a clip for the hand camera that holds a focus card 200 mm in front of the lens, and a flat
checker board for measuring the lens.

Usage: python3 calibration_tool_v1.py OUT.json STL_DIR ; solidcraft-cli run OUT.json --save calibration-tool-v1.sc --out calibration-tool-v1.step
       export the body "Camera clip" as camera-clip.stl, then python3 calibration_tool_v1.py center camera-clip.stl   (for add_plate.py)
Frame, mm: X ahead along the lens (0 = its front), Y up, Z across, the lens in the middle at Z 15.
Everything prints flat without supports, clip on its side. Card and board take two colours: a light base, then at Z 2.65 (end of a layer: 0.25 + 12 x 0.2) a pause to
change to a dark filament for the last 0.4. The board is OpenCV's ChArUco 7 x 9, DICT_4X4_50, squares 20 mm, markers 15 mm."""
import json, os, random, struct, sys
if sys.argv[1] == 'center':
    b = bytearray(open(sys.argv[2], 'rb').read()); at = [96 + 50 * i + 12 * k for i in range(struct.unpack('<I', b[80:84])[0]) for k in range(3)]; v = [struct.unpack_from('<3f', b, a) for a in at]
    mid = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in (0, 1)] + [min(p[2] for p in v)]
    for a, p in zip(at, v): struct.pack_into('<3f', b, a, *[p[i] - mid[i] for i in range(3)])
    open(sys.argv[2], 'wb').write(b); sys.exit()
C = []
def cmd(c, **p): C.append({'command': c, 'params': p})
def prism(name, body, pts, z, h, op='join'):
    cmd('sketch.create', plane=dict(origin=[0, 0, z], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), name=name + ' sketch'); cmd('sketch.line', points=pts, closed=True); cmd('sketch.finish')
    p = dict(sketch=name + ' sketch', distance=h, name=name); p.update(dict(operation='new', body_name=body) if op == 'new' else dict(operation=op, targets=[body])); cmd('solid.extrude', **p)
FACE, W = 200, 30                       # the card's printed face; width of clip and card holder
BASE, INK = 2.65, 0.4                    # light base, dark pattern
# the camera stack is 16 thick (X -35.9 to -19.9); plate top at Y 21, tray and clamp top at Y 18.6
K = 'Camera clip'
prism('Clip', K, [[-38.8, 0], [-38.1, -0.7], [-36.6, -0.7], [-35.6, 1.3], [-35.6, 2.7], [-36, 5], [-36, 21.2], [-31.2, 21.2], [-31.2, 18.8], [-19.7, 18.8], [-19.7, 10.5], [-15.5, 10.5], [-15.5, 26], [-7.5, 34], [-36, 34], [-38.8, 31.2]], 0, W, 'new')
prism('Beam', K, [[-20, 26], [200, 26], [200, 34], [-20, 34]], 0, 10)
prism('Card holder', K, [[188, 34], [188, 30], [196.4, 21.6], [FACE, 21.6], [FACE, 32], [FACE + 3.3, 32], [FACE + 3.3, 21.6], [FACE + 6.7, 21.6], [FACE + 6.7, 32.5], [FACE + 5.2, 34]], 0, W)
cmd('solid.box', corner=[FACE + INK, -30, 15 - 28], length=BASE, width=61.8, height=56, name='Card base', operation='new', body_name='Focus card')
cmd('solid.box', corner=[-20, -260, -80], length=156, width=196, height=BASE, name='Board base', operation='new', body_name='Checker board')
for b, c in ((K, '#c8452f'), ('Focus card', '#e8e8e8'), ('Checker board', '#e8e8e8')): cmd('appearance.assign', bodies=[b], color=c)
json.dump({'commands': C}, open(sys.argv[1], 'w'))

# ---- card and board with their patterns, as they print: each dark patch is a closed box that starts inside the base
def box(x0, y0, z0, x1, y1, z1):
    p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return [(p[a], p[b], p[c]) for f in q for a, b, c in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]
def cells(grid, s, x0, y0):             # rows from the top; runs of dark cells become one box
    T = []
    for r, row in enumerate(grid):
        y = y0 + (len(grid) - 1 - r) * s; c = 0
        while c < len(row):
            if row[c]:
                e = c
                while e < len(row) and row[e]: e += 1
                T += box(x0 + c * s, y, BASE - .2, x0 + e * s, y + s, BASE + INK); c = e
            else: c += 1
    return T
def stl(f, T):
    with open(os.path.join(sys.argv[2], f), 'wb') as o:
        o.write(b'\0' * 80 + struct.pack('<I', len(T)) + b''.join(struct.pack('<12fH', 0, 0, 0, *[v for p in t for v in p], 0) for t in T))
# marker bits row by row, 1 = light, as cv2 draws them (squares 2.5 mm: 8 to a square)
BITS = 'b532 0f9a 332d 9946 549e 79cd 9e2e c4f2 feda cf56 f991 11a7 0eb7 2a0f 24b1 263e 4665 6600 6c5e 76af 868b b02b ccd5 dd82 fe47 9471 ace4 a554 2123 346f 4415'.split()
n = [[0] * 56 for _ in range(72)]; k = 0
for r in range(9):
    for c in range(7):
        if (r + c) % 2 == 0:
            for i in range(8):
                for j in range(8): n[r * 8 + i][c * 8 + j] = 1
        else:
            b = int(BITS[k], 16); k += 1
            for i in range(6):
                for j in range(6): n[r * 8 + 1 + i][c * 8 + 1 + j] = 1 if i in (0, 5) or j in (0, 5) else 1 - (b >> (15 - 4 * (i - 1) - (j - 1)) & 1)
stl('checker-board.stl', box(-78, -98, 0, 78, 98, BASE) + cells(n, 2.5, -70, -90))
R = random.Random(4); f = [[R.random() < .5 for _ in range(26)] for _ in range(24)]          # patches of 2 mm: detail wherever one looks
stl('focus-card.stl', box(-28, -30.9, 0, 28, 30.9, BASE) + cells(f, 2, -26, -29.4))
print(len(C), 'commands')
