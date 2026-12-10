import json, os, re
here = os.path.dirname(os.path.abspath(__file__))
repo = os.path.dirname(here)
root = os.path.dirname(repo)
gj_path = os.path.join(root, 'operational-beats-gujjar-khan.geojson')
if not os.path.isfile(gj_path):
    gj_path = os.path.join(repo, 'operational-beats-gujjar-khan.geojson')
gj = json.load(open(gj_path, encoding='utf8'))

def rings(g):
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    return [[[[round(x, 5), round(y, 5)] for x, y in ring] for ring in poly] for poly in polys]

def uc_name(n):
    return n.replace(', Gujjar Khan', '').split(',')[0].strip() if n.startswith('UC') else n.strip()

ucs = {}
for f in gj['features']:
    p, g = f['properties'], f['geometry']
    L = p.get('layer')
    if L not in ('sanitation_beat', 'loader_rickshaw_beat', 'attendance_point'):
        continue
    k = p['area_name'].strip()
    u = ucs.setdefault(k, {'sb': [], 'lr': [], 'pts': []})
    if L == 'attendance_point':
        x, y = g['coordinates'][:2]
        u['pts'].append({'n': p['name'], 'lr': p.get('loader_rickshaw_beat'), 'x': round(x, 5), 'y': round(y, 5)})
        continue
    # assignee name only - CNIC deliberately stripped
    a = re.sub(r'\s*\(.*?\)', '', p.get('assignment') or '').strip()
    item = {'n': p['beat_name'], 'a': a, 'r': rings(g)}
    u['sb' if L == 'sanitation_beat' else 'lr'].append(item)

def rd(n):
    return open(os.path.join(here, n), encoding='utf8').read()

out = rd('template.html')
out = out.replace('/*LEAFLET_CSS*/', rd('leaflet.css'))
out = out.replace('/*LEAFLET_JS*/', rd('leaflet.js').replace('</script>', '<\\/script>'))
out = out.replace('/*DATA*/null', json.dumps({'ucs': ucs}, separators=(',', ':')))
open(os.path.join(here, 'index.html'), 'w', encoding='utf8').write(out)
print(len(ucs), 'UCs;', round(len(out) / 1024), 'KB')
