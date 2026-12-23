"""Add STL parts to an Orca project as a new plate, leaving everything already in it as it is.

Usage: python3 add_plate.py IN.3mf OUT.3mf "Plate name" "Part name=file.stl@x,y" ...
If the project already has a plate with that name, the parts go on it. Add ",100%" after x,y for a solid part
(this also turns off combined infill layers for it: with both on, Orca 2.5.4 fails to slice the gripper gear).
x,y is the part's centre on the plate, in mm. Close Orca before replacing a project it has open.
"""
import json, re, struct, sys, uuid, zipfile
src, out, plate_name, *parts = sys.argv[1:]
zi = zipfile.ZipFile(src); T = {n: zi.read(n) for n in zi.namelist()}
model = T['3D/3dmodel.model'].decode(); ms = T['Metadata/model_settings.config'].decode(); rel = T['3D/_rels/3dmodel.model.rels'].decode()
bed = json.loads(T['Metadata/project_settings.config'])['printable_area']; bw = max(float(p.split('x')[0]) for p in bed); bh = max(float(p.split('x')[1]) for p in bed)
names = re.findall(r'key="plater_name" value="([^"]*)"', ms); old = plate_name in names
n = names.index(plate_name) + 1 if old else ms.count('<plate>') + 1; total = max(n, ms.count('<plate>')); cols = next(c for c in range(1, 99) if c * c >= total); old_cols = next(c for c in range(1, 99) if c * c >= n - 1)
if not old and n > 2 and cols != old_cols:       # Orca lays plates out in a near-square grid: move every part with its plate to the new grid
    spot = lambda k, c: ((k % c) * bw * 1.2, -(k // c) * bh * 1.2); moved = 0
    for k, pl in enumerate(re.findall(r'<plate>.*?</plate>', ms, re.S)):
        (a, b), (c, d) = spot(k, old_cols), spot(k, cols)
        for o in re.findall(r'key="object_id" value="(\d+)"', pl):
            def shift(m, dx=c - a, dy=d - b): t = m[2].split(); t[9] = '%.9g' % (float(t[9]) + dx); t[10] = '%.9g' % (float(t[10]) + dy); return m[1] + ' '.join(t) + m[3]
            model, q = re.subn(r'(<item objectid="%s"[^>]*transform=")([^"]+)(")' % o, shift, model); assert q == 1, o; moved += 1
    print(f'grid went from {old_cols} to {cols} columns, {moved} parts moved with their plates')
ox, oy = ((n - 1) % cols) * bw * 1.2, -((n - 1) // cols) * bh * 1.2
nid = max(map(int, re.findall(r'(?:<object id|objectid|<part id)="(\d+)"', model + ms))) + 1
iid = max(map(int, re.findall(r'identify_id" value="(\d+)"', ms)), default=100) + 20
U = lambda: str(uuid.uuid4()); head = model[:model.index(' <metadata')]
new, res, items, rels, objs, inst, asm = {}, '', '', '', '', '', ''
for i, p in enumerate(parts):
    name, rest = p.split('='); f, xy = rest.rsplit('@', 1); x, y, *solid = xy.split(','); x, y = float(x), float(y)
    infill = f'    <metadata key="sparse_infill_density" value="{solid[0]}"/>\n    <metadata key="infill_combination" value="0"/>\n' if solid else ''
    b = open(f, 'rb').read(); k = struct.unpack('<I', b[80:84])[0]; idx, V, F = {}, [], []
    for j in range(k):
        v = struct.unpack('<9f', b[96 + 50 * j:132 + 50 * j]); t = []
        for q in (0, 3, 6):
            c = tuple(round(a, 5) for a in v[q:q + 3])
            if c not in idx: idx[c] = len(V); V.append(c)
            t.append(idx[c])
        if len(set(t)) == 3: F.append(t)
    m, o = nid + 2 * i, nid + 2 * i + 1; path = f'/3D/Objects/{name}_{m}.model'; assert path[1:] not in T
    new[path[1:]] = (head + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n' + f'  <object id="{m}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n' + ''.join('     <vertex x="%s" y="%s" z="%s"/>\n' % c for c in V) + '    </vertices>\n    <triangles>\n' + ''.join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(t) for t in F) + '    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n').encode()
    res += f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="{path}" objectid="{m}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n'
    items += f'  <item objectid="{o}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x + ox:g} {y + oy:g} 0" printable="1"/>\n'
    rels += f' <Relationship Target="{path}" Id="rel-{m + 100}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
    objs += f'  <object id="{o}" auto_drop="1">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="1"/>\n{infill}    <part id="{m}" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="source_file" value="{f.split("/")[-1]}"/>\n      <metadata key="source_object_id" value="0"/>\n      <metadata key="source_volume_id" value="0"/>\n      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n'
    inst += f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{iid + 20 * i}"/>\n    </model_instance>\n'
    asm += f'   <assemble_item object_id="{o}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 {x + ox:g} {y + oy:g} 0" offset="0 0 0" />\n'
def put(s, before, add): assert s.count(before) == 1, before; return s.replace(before, add + before)
model = put(put(model, ' </resources>', res), ' </build>', items); rel = put(rel, '</Relationships>', rels)
a = ms.index('  <plate>'); ms = ms[:a] + objs + ms[a:]
pl = f'  <plate>\n    <metadata key="plater_id" value="{n}"/>\n    <metadata key="plater_name" value="{plate_name}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n    <metadata key="filament_maps" value="1"/>\n{inst}  </plate>\n'
if old:
    a = ms.index('</plate>', ms.index(f'key="plater_name" value="{plate_name}"')); a = ms.rindex('  </plate>', 0, a + 8); ms = ms[:a] + inst + ms[a:]
else: e = ms.rindex('  </plate>\n') + len('  </plate>\n'); ms = ms[:e] + pl + ms[e:]
if '  </assemble>' in ms: ms = put(ms, '  </assemble>', asm)
T.update({'3D/3dmodel.model': model.encode(), 'Metadata/model_settings.config': ms.encode(), '3D/_rels/3dmodel.model.rels': rel.encode()}); T.update(new)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
    for k, v in T.items(): zo.writestr(k, v)
print('added to plate' if old else 'added plate', n, repr(plate_name), 'at', (ox, oy), 'with', len(parts), 'parts')
