"""Sharpen each photo-real view with the free Real-ESRGAN model and pack them into one atlas per spot, plus ext_photo.json.
usage: python build_atlas.py <shots dir> <out dir> [cell px]"""
import sys, os, json, math, subprocess
from PIL import Image
D, OUT = sys.argv[1], sys.argv[2]; CELL = int(sys.argv[3]) if len(sys.argv) > 3 else 1536
TS = os.path.expanduser('~/Projects/tour-studio')
V = json.load(open(os.path.join(D, 'views.json')))
spots, views = [], []
for v in V:
    if not any(s['id'] == v['spot'] for s in spots): spots.append({'id': v['spot'], 'x': v['x'], 'y': v['y'], 'n': 0})
for s in spots:
    vs = [v for v in V if v['spot'] == s['id']]
    s['cols'] = min(3, len(vs)) if len(vs) != 4 else 2; s['rows'] = math.ceil(len(vs) / s['cols'])
    at = Image.new('RGB', (s['cols'] * CELL, s['rows'] * CELL), (128, 128, 128))
    for k, v in enumerate(vs):
        src = os.path.join(D, 'p_' + v['name'] + '.png'); sharp = os.path.join(D, 'p_' + v['name'] + '_sharp.png')
        if not os.path.exists(sharp):
            subprocess.run([os.path.join(TS, '.venv/bin/python'), os.path.join(TS, 'kit/pano/upscale.py'), src, sharp, '--model', 'general', '--scale', '2'], check=True, capture_output=True)
        im = Image.open(sharp).convert('RGB').resize((CELL, CELL), Image.LANCZOS)
        col, row = k % s['cols'], k // s['cols']; at.paste(im, (col * CELL, row * CELL))
        views.append({**{key: v[key] for key in ('spot', 'x', 'y', 'h', 'yaw', 'pitch', 'name')}, 'col': col, 'row': row})
    s['file'] = 'x_' + s['id'] + '.jpg'; at.save(os.path.join(OUT, s['file']), quality=86, optimize=True)
    print(s['id'], at.size, os.path.getsize(os.path.join(OUT, s['file'])) // 1024, 'KB')
json.dump({'spots': [{k: s[k] for k in ('id', 'x', 'y', 'cols', 'rows', 'file')} for s in spots], 'views': views}, open(os.path.join(OUT, 'ext_photo.json'), 'w'), indent=1)
