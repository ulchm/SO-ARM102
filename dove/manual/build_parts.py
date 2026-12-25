"""Pack the STL exports in mesh/ into site/parts.json for the manual's 3D pictures.

Usage: python3 build_parts.py   (run in custom/manual)
Everything ends up in the camera arm's frame, in mm.
"""
import base64, json, math, os, re, subprocess, sys, tempfile
import numpy as np

def load(n):
    b = open(f'mesh/{n}.stl', 'rb').read(); k = int.from_bytes(b[80:84], 'little')
    d = np.frombuffer(b[84:84 + 50 * k], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return d['v'].reshape(-1, 3).astype(float)

def pack(v, grid):
    q = np.round(v / grid) * grid
    u, i = np.unique(np.round(q * 200).astype(int), axis=0, return_inverse=True)
    t = i.reshape(-1, 3)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    t = t[np.unique(np.sort(t, axis=1), axis=0, return_index=True)[1]]
    assert abs(u).max() < 32767 and len(u) < 65536
    return dict(p=base64.b64encode(u.astype('<i2').tobytes()).decode(),
                i=base64.b64encode(t.astype('<u2').tobytes()).decode(), n=len(t))

def disc(v, far):
    """The horn exports also hold the gear inside the servo: keep the connected pieces that are only a few mm deep."""
    u, i = np.unique(v.round(3), axis=0, return_inverse=True); t = i.reshape(-1, 3); par = np.arange(len(u))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in t: par[find(a)] = find(b); par[find(b)] = find(c)
    root = np.array([find(a) for a in range(len(u))])[t[:, 0]]; T = v.reshape(-1, 3, 3)
    return np.concatenate([T[root == k].reshape(-1, 3) for k in np.unique(root) if np.ptp(T[root == k][:, :, 1]) < far])

s = math.sqrt(3) / 2
IN = lambda *o: np.array([[.5, 0, -s, o[0]], [-s, 0, -.5, o[1]], [0, 1, 0, o[2]], [0, 0, 0, 1.]])   # along the camera axis
XM = lambda *o: np.array([[0, 0, -1, o[0]], [-1, 0, 0, o[1]], [0, 1, 0, o[2]], [0, 0, 0, 1.]])       # pointing to -x
XP = lambda *o: np.array([[0, 0, 1, o[0]], [1, 0, 0, o[1]], [0, 1, 0, o[2]], [0, 0, 0, 1.]])         # pointing to +x
first = dict(insert=IN(-15.162695, 50.262558, 21), m3x16=IN(-29.019102, 42.262558, 21), m3x10=XP(2, 37, 18))

CAM, HAND = [-3.8, 0, 0], [-8.0, 0, 0]      # camera-arm-v4: the camera and the gripper sit this much further from the wrist than in the frame they were drawn in
AHEAD = dict(plate=CAM, tray=CAM, clamp=CAM, board=CAM, plug=CAM, lensbase=CAM, lens=CAM, gservo=HAND, ghorn=HAND)
def ahead(m, d): return np.array([[1, 0, 0, d[0]], [0, 1, 0, d[1]], [0, 0, 1, d[2]], [0, 0, 0, 1.]]) @ m

out = dict(mesh={}, at={})
for n in ('arm plate tray clamp board plug lensbase lens insert m3x16 m3x10 '
          'wristservo wristhorn wconn gservo ghorn fservo fhorn gplate').split():
    v = disc(load(n), 6) if n in ('ghorn', 'wristhorn') else load(n)
    if n in ('wristservo', 'wristhorn', 'wconn', 'gservo', 'ghorn', 'fservo', 'fhorn'):   # assembly frame -> arm frame
        v = np.c_[v[:, 1] + 132.217, v[:, 2] - 150.35, v[:, 0] + .048]
    if n in AHEAD: v = v + AHEAD[n]
    if n in first:
        m = np.linalg.inv(first[n]); v = v @ m[:3, :3].T + m[:3, 3]
    out['mesh'][n] = pack(v, .3 if n in ('wristservo', 'wristhorn', 'gservo', 'ghorn', 'fservo', 'fhorn', 'wconn') else .02)
at = dict(insertA1=('insert', first['insert']), insertA2=('insert', IN(-15.162695, 50.262558, -21)),
          insertB1=('insert', XM(-3, 37, 18)), insertB2=('insert', XM(-3, 37, -18)),
          cam1=('m3x16', first['m3x16']), cam2=('m3x16', IN(-29.019102, 42.262558, -21)),
          joint1=('m3x10', first['m3x10']), joint2=('m3x10', XP(2, 37, -18)),
          **{f'horn{i+1}': ('m3x10', XM(2.35, y, z)) for i, (y, z) in enumerate([(-22.25, -4.95), (-22.25, 4.95), (-12.35, -4.95), (-12.35, 4.95)])})
for k in ('insertA1', 'insertA2', 'insertB1', 'insertB2', 'cam1', 'cam2', 'joint1', 'joint2'): at[k] = (at[k][0], ahead(at[k][1], CAM))
SIDE = lambda y, z, s: np.array([[s, 0, 0, -2.4], [0, 1, 0, y], [0, 0, s, z], [0, 0, 0, 1.]])      # pointing out along +-z
for i, (s, y) in enumerate([(1, 13), (1, -16.5), (-1, 13), (-1, -16.5)]):          # gripper plate to camera arm, from the two sides
    at[f'jins{i+1}'] = ('insert', SIDE(y, s * 17, -s)); at[f'jscr{i+1}'] = ('m3x10', SIDE(y, s * 21.25, s))
# ---- wrist: drawn in its own frame, (69.3, -17.3, 0) away from the arm's
for n, f in (('wristbody', 'w_body'), ('wristcover', 'w_cover')): out['mesh'][n] = pack(load(f) + [69.3, -17.3, 0], .02)
W = np.eye(4); W[:3, 3] = 69.3, -17.3, 0; count = {}
for name, t in json.load(open('mesh/wrist_hardware.json')):       # column-major placements from wrist-v1.sc
    kind = 's_wins' if 'insert' in name else 's_w10_'; count[kind] = count.get(kind, 0) + 1
    at[f'{kind}{count[kind]}'] = ('insert' if 'insert' in name else 'm3x10', W @ np.array(t).T)

# ---- stock pieces exported in the assembly frame
asm = lambda v: np.c_[v[:, 1] + 132.217, v[:, 2] - 150.35, v[:, 0] + .048]
for n, f in (('rods', 'a_rods'), ('s_gset', 'a_gset'), ('s_ghscrew', 'a_ghscrew'), ('s_whscrew', 'a_whscrew')): out['mesh'][n] = pack(asm(load(f)) + (HAND if n != 's_whscrew' else [0, 0, 0]), .05)

# ---- gripper: placements come from its generator, so the pictures follow the design
A = np.array([[0, 0, -1, -34.0002 + HAND[0]], [0, 1, 0, -41.2974], [1, 0, 0, 0], [0, 0, 0, 1.]])       # gripper frame -> arm frame
app = lambda v: v @ A[:3, :3].T + A[:3, 3]
for n, f in (('gframe', 'g_frame'), ('cap', 'g_cap'), ('jaw', 'g_jaw'), ('rack', 'g_rack'), ('washer', 'g_washer'), ('gear', 'g_gear'), ('pad', 'g_pad'), ('bearing', 'g_bearing')): out['mesh'][n] = pack(app(load(f)), .02)
out['mesh']['m3x8'] = pack(load('m3x8'), .02)
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['python3', '../tools/gripper_v1.py', d + '/g.json'], check=True, stdout=subprocess.DEVNULL)
    cmds = json.load(open(d + '/g.json'))['commands']
short = {'Rod cap': 'cap', 'Jaw': 'jaw', 'Rack': 'rack', 'TPU pad': 'pad', 'Bearing washer': 'washer', 'MF106ZZ bearing': 'bearing', 'Gear': 'gear'}
hard = {'M3x5x4 heat-set insert': ('s_ins', 'insert'), 'M3x8 BHCS (ISO 7380)': ('s_m8_', 'm3x8'), 'M3x10 BHCS (ISO 7380)': ('s_m10_', 'm3x10'), 'M2x8 SHCS (ISO 4762)': ('s_gm2_', 'm2x8')}
for c in cmds:
    if c['command'] != 'occurrence.move': continue
    comp, i = c['params']['occurrence'].rsplit(':', 1); m = np.vstack([np.array(c['params']['to_matrix']).reshape(3, 4), [0, 0, 0, 1]])
    if comp in hard: at[hard[comp][0] + i] = (hard[comp][1], A @ m)
    elif comp == 'Gear':        # turned to mesh with the racks; horn and set screws turn with it
        for n in ('gear', 'ghorn', 's_gset'): at[n] = (n, A @ m @ np.linalg.inv(A))
    elif i == '2': at[short[comp] + '2'] = (short[comp], A @ m @ np.linalg.inv(A))
# ---- arms and board holder: drawn in the world frame of the assembly. Far from the camera arm, so each mesh is stored round its own middle
B = np.array([[0, 1, 0, 132.217], [0, 0, 1, -150.35], [1, 0, 0, .048], [0, 0, 0, 1.]])       # world -> arm frame
wapp = lambda v: v @ B[:3, :3].T + B[:3, 3]
def far(n, v, grid=.02):
    c = np.round((v.min(0) + v.max(0)) / 2, 2); out['mesh'][n] = pack(v - c, grid); m = np.eye(4); m[:3, 3] = c; at[n] = (n, m)
for n, f in (('ubodyR', 'u_bodyR'), ('ubodyL', 'u_bodyL'), ('uplateR', 'u_plateR'), ('uplateL', 'u_plateL'), ('lhalf', 'l_half'), ('bholder', 'b_holder'), ('bbar', 'b_bar'), ('bcap', 'b_cap')): far(n, wapp(load(f)))
half = np.array([[-1, 0, 0, 0], [0, -1, 0, 33], [0, 0, 1, 0], [0, 0, 0, 1.]])      # second lower arm half: turned 180 deg about z
at['lhalf2'] = ('lhalf', B @ half @ np.linalg.inv(B) @ at['lhalf'][1])
v = load('m2x6') - [18, -54.62, 122.81]; out['mesh']['m2x6'] = pack(np.c_[v[:, 1], v[:, 2], v[:, 0]], .02)      # head seat at the origin, head along z
v = np.c_[v[:, 1], v[:, 2], v[:, 0]]; v[:, 2] -= 2 * (v[:, 2] < -3); out['mesh']['m2x8'] = pack(v, .02)         # the same, 2 mm longer
for i, (x, y, z) in enumerate([(-59, -10.25, 8.3), (-59, 10.25, 8.3), (-21.4, -10.25, 8.3), (-21.4, 10.25, 8.3)]): at[f's_wm2_{i+1}'] = ('m2x8', W @ (XM if i < 2 else XP)(x, y, z))      # servo 5
for i, (y, z) in enumerate([(15.45, 10.25), (15.45, -10.25), (-9, 10.25), (-9, -10.25)]): at[f's_pm2_{i+1}'] = ('m2x8', XP(-8.8, y, z))      # servo 6 to the gripper plate
KIND = (('insert', 'ins', 'insert'), ('M3x10', 'm10_', 'm3x10'), ('M3x8', 'm8_', 'm3x8'), ('M3x16', 'm16_', 'm3x16'), ('M2x6', 'm2_', 'm2x6'))
for pre, f in (('u', 'upper_hardware'), ('l', 'lower_hardware'), ('b', 'board_hardware'), ('c', 'base_hardware')):
    for name, t in json.load(open(f'mesh/{f}.json')):
        for key, short_, mesh in KIND:
            if key in name: at[f's_{pre}{short_}' + name.rsplit(':', 1)[1]] = (mesh, B @ np.array(t).T)
for n, f, g in (('cbase', 'c_base', .02), ('cbring', 'c_bring', .02), ('chwash', 'c_hwasher', .02), ('cbotring', 'c_botring', .02), ('cspacer', 'c_spacer', .02), ('cholder', 'c_holder', .02), ('cdoveR', 'c_doveR', .02), ('cdoveL', 'c_doveL', .02),
                ('sv1servo', 'a_s1case', .1), ('sv1horn', 'a_s1horn', .05), ('s_s1screw', 'a_s1screw', .05), ('brg6812', 'a_brg', .05), ('board', 'a_board', .35)):
    far('adapter' if n == 'board' else n, wapp(load(f)), g)
# servos 2 and 3 are servo 4's model in other places; its horns and horn screws split into the two sides
flex = lambda f: asm(load(f)).reshape(-1, 3, 3)
for n, f, g in (('fhornR', 'fhorn', .05), ('fhscR', 'fhsc', .05)):
    T = flex(f); r = T[:, :, 2].mean(1) > 0
    out['mesh'][n] = pack(T[r].reshape(-1, 3), g); out['mesh'][n[:-1] + 'L'] = pack(T[~r].reshape(-1, 3), g)
# the CAD servo has no output shaft, only a hole: draw its 25 teeth, so the driven side can be told from the plain stub on the plug side
def spline(cx=69.3, cy=-17.3, z0=-12, z1=-17.4, n=100, hole=1.25):
    a = np.arange(n) * 2 * math.pi / n; r = np.where(np.arange(n) % 4 < 2, 2.9, 2.5); T = []
    ring = lambda q, z: np.c_[cx + q * np.cos(a), cy + q * np.sin(a), np.full(n, z)]
    A, C, D, E = ring(r, z0), ring(r, z1), ring(np.full(n, hole), z1), ring(np.full(n, hole), z0)
    for i in range(n):
        j = (i + 1) % n
        for p, q in ((A, C), (C, D), (D, E)): T += [p[i], q[i], q[j], p[i], q[j], p[j]]
    return np.array(T)
out['mesh']['fspline'] = pack(spline(), .02)
def spl(face):       # the same teeth on a servo whose drive side faces -x: horn face at x = face, shaft at y -17.3, z 0
    m = np.eye(4); m[:3, :3] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]; m[:3, 3] = np.array([face, -17.3, 0]) - m[:3, :3] @ [69.3, -17.3, -19.2]; return m
at['fspline5'] = ('fspline', spl(10.0)); at['fspline6'] = ('fspline', spl(-38.2 + HAND[0]))
P = {k: np.array(v).T for k, v in json.load(open('mesh/servo_places.json')).items()}
up = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
for k, o in (('2', '89'), ('3', '103')):
    m = B @ up @ P[o] @ np.linalg.inv(up @ P['115']) @ np.linalg.inv(B)
    for n in ('fservo', 'fspline', 'fhornR', 'fhornL', 'fhscR', 'fhscL'): at[n + k] = (n, m)
# the CAD horns sit at any angle on their shafts: turn each one so its holes meet the screws. Degrees about the horn's axis, centre in the arm frame
def spin(n, ax, c, deg):
    a = math.radians(deg); i, j = [k for k in range(3) if k != ax]; R = np.eye(4); R[i, i] = R[j, j] = math.cos(a); R[i, j] = -math.sin(a); R[j, i] = math.sin(a)
    c = np.array([*c, 1.]); R[:3, 3] = (c - R @ c)[:3]; m, M = at.get(n, (n, np.eye(4))); at[n] = (m, R @ M)
spin('wristhorn', 0, (0, -17.3, 0), 45)
for n, deg in (('fhornR', -26), ('fhornR2', 26), ('fhornR3', 15.7), ('fhornL3', 41.7)):
    spin(n, 2, (at.get(n, (0, np.eye(4)))[1] @ [69.3, -17.3, 0, 1])[:3], deg)
# ---- housing with the Raspberry Pi: drawn in the world frame too, sizes from pi_housing_v1.py. The Pi and the bought parts are only blocks;
# the Pi's are given as in its board drawing (x, y, z above the board's underside)
sys.dont_write_bytecode = True; sys.path.insert(0, '../tools'); import pi_housing_v1 as ph
far('hfloor', wapp(load('h_floor'))); far('hcover', wapp(load('h_cover')))
def blocks(*bs, o=(ph.X0, ph.YP, ph.ZB)):
    T = []
    for x0, x1, y0, y1, z0, z1 in bs:
        c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): T += [c[q[0]], c[q[1]], c[q[2]], c[q[0]], c[q[2]], c[q[3]]]
    return wapp(np.array(T) + o)
def tube(x0, x1, y, z, r, k=24):
    a = np.linspace(0, 2 * np.pi, k + 1); P = [np.c_[np.full(k + 1, x), y + r * np.cos(a), z + r * np.sin(a)] for x in (x0, x1)]; T = []
    for i in range(k): T += [P[0][i], P[1][i], P[1][i + 1], P[0][i], P[1][i + 1], P[0][i + 1], [x0, y, z], P[0][i], P[0][i + 1], [x1, y, z], P[1][i + 1], P[1][i]]
    return np.array(T, float)
far('pi5', blocks((0, 85, 0, 56, 0, 1.4), (7.1, 57.9, 50, 55, 1.4, 9.9)))
far('piports', blocks((70.5, 88, 21.8, 36.3, 1.4, 17.5), (70.5, 88, 39.7, 54.2, 1.4, 17.5), (66.8, 88, 2.3, 18.2, 1.4, 14.6), (6.7, 15.7, -1.2, 6.1, 1.4, 4.6), (22.5, 29.1, -1.6, 6, 1.4, 4.7), (35.9, 42.5, -1.6, 6, 1.4, 4.7)))
far('picard', blocks((-3, 12, 22.3, 34.2, -1.6, -.4)))
fins = [(.3, 64.2, y, y + 1.1, 5.5, 12.5) for y in np.arange(6.5, 17, 2.4)]
far('picooler', blocks((.3, 64.2, 6.5, 49.3, 3.6, 5.5), *fins)); far('pifan', blocks((27.5, 57.5, 18, 48, 5.5, 14)))
w0 = (0, 0, 0); far('hconv', blocks((-ph.IN + .3, -ph.IN + .3 + ph.CONV[1], ph.WF + .3, ph.WF + .3 + ph.CONV[0], ph.zs + .3, ph.zs + .3 + ph.CONV[2]), o=w0))
far('hjack', wapp(np.r_[tube(ph.OUT, ph.OUT + 2.5, 84, 14, 7), tube(ph.OUT - 14, ph.OUT, 84, 14, 5.4)]))
far('hswitch', blocks((34 - 7.5, 34 + 7.5, 80 - 10.5, 80 + 10.5, ph.TOP, ph.TOP + 2), (34 - 6.3, 34 + 6.3, 80 - 9.5, 80 + 9.5, ph.TOP - 14, ph.TOP), (34 - 5, 34 + 5, 80 - 8, 80, ph.TOP + 2, ph.TOP + 4.5), o=w0))
def put(n, mesh, R, t): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; at[n] = (mesh, B @ m)
m = np.eye(4); m[:3, 3] = ph.AX, 0, ph.AZ; n, M = at.get('adapter', ('adapter', np.eye(4))); at['adapter2'] = (n, B @ m @ np.linalg.inv(B) @ M)      # the servo board, moved into the housing
back = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]      # screw head to the back
for i, s_ in enumerate((1, -1)):
    put(f's_ph6_{i+1}', 'm2x6', back, (ph.AX + s_ * 14, 70.1, 17.5 + ph.AZ)); put(f's_phb_{i+1}', 'm2x8', back, (s_ * 30, ph.IB + 1, 4))
    put(f's_phs_{i+1}', 'm2x8', [[0, 0, s_], [0, 1, 0], [-s_, 0, 0]], (s_ * (ph.IN + 1), 62.75, 40))
for i, (x, y) in enumerate(ph.HOLES): put(f's_php_{i+1}', 'm2x8', np.eye(3), (x, y, ph.ZB + 1.4))
out['wires'] = {k: np.round(wapp(np.array(w['points'], float)), 2).tolist() for k, w in json.load(open('../wires/wires.json')).items()}      # the same routes as the cables in the CAD
for k, (n, m) in at.items(): out['at'][k] = [n, np.round(m, 6).T.ravel().tolist()]   # column-major
open('site/parts.json', 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
print({k: v['n'] for k, v in out['mesh'].items()}, len(json.dumps(out)) // 1024, 'KB')
