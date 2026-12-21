"""Add a second filament to an Orca project and print the named parts with it; everything else stays as it is.

Usage: python3 add_filament.py IN.3mf OUT.3mf ONE.3mf TWO.3mf COLOUR "Part name" ...
ONE.3mf and TWO.3mf are orca-slicer CLI exports of any small part, sliced with the new filament alone, and with the
project's filament plus the new one. TWO tells which settings are per filament, ONE holds the new filament's values.
"""
import json, re, sys, zipfile
src, out, one, two, colour, *names = sys.argv[1:]
C = 'Metadata/project_settings.config'; M = 'Metadata/model_settings.config'
cfg = lambda f: json.loads(zipfile.ZipFile(f).read(C))
b, a, c = cfg(src), cfg(one), cfg(two); assert len(b['filament_settings_id']) == 1, 'the project already has several filaments'
own = [k for k in b if isinstance(b[k], list) and len(b[k]) == 1 and isinstance(c.get(k), list) and isinstance(a.get(k), list) and a[k] and len(c[k]) > len(a[k])]
for k in own: b[k] = b[k] + [a[k][0]]
b['filament_colour'] = [b['filament_colour'][0], colour]
for k, v in (('filament_colour_type', '1'), ('filament_multi_colour', colour), ('filament_map', '1'), ('filament_self_index', '2')):
    if k in b: b[k] = [b[k][0], v]
b['flush_volumes_matrix'] = ['0', '140', '140', '0']
for k in ('different_settings_to_system', 'inherits_group'): b[k] = [b[k][0], b[k][1], a[k][1], b[k][2]]
zi = zipfile.ZipFile(src); ms = zi.read(M).decode()
for n in names:
    ms, k = re.subn(r'(<object id="\d+"[^>]*>\s*<metadata key="name" value="%s"/>\s*<metadata key="extruder" value=")1"' % re.escape(n), r'\g<1>2"', ms); assert k == 1, n
ms = re.sub(r'(<metadata key="filament_maps" value=")1"', r'\g<1>1 1"', ms)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
    for i in zi.infolist(): zo.writestr(i, json.dumps(b, indent=4, ensure_ascii=False) if i.filename == C else ms if i.filename == M else zi.read(i.filename))
print(len(own), 'per-filament settings doubled:', b['filament_settings_id'], b['nozzle_temperature'], b['hot_plate_temp'], b['inherits_group'])
print('not doubled, single:', sorted(k for k in b if k.startswith(('filament', 'fan', 'hot_plate', 'nozzle_temp')) and isinstance(b[k], list) and len(b[k]) == 1))
