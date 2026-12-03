# Renders cameras saved in house.blend (after cooktop.py).  HOUSE=... CAMS=pano_living,living PW=2048 RW=1600 SAMPLES=48 python3 render.py
import bpy, os
D = os.environ['HOUSE']
bpy.ops.wm.open_mainfile(filepath=D + '/house.blend')
sc = bpy.context.scene
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from gpu import use_best_device
use_best_device(sc)
if 'SAMPLES' in os.environ: sc.cycles.samples = int(os.environ['SAMPLES'])
if 'EXPOSURE' in os.environ: sc.view_settings.exposure = float(os.environ['EXPOSURE'])
os.makedirs(D + '/renders', exist_ok=True)
for nm in [c for c in os.environ['CAMS'].split(',') if c]:
    sc.camera = bpy.data.objects[nm]
    if nm.startswith('pano'):
        w = int(os.environ.get('PW', 2048)); sc.render.resolution_x, sc.render.resolution_y = w, w // 2
    else:
        w = int(os.environ.get('RW', 1600)); sc.render.resolution_x, sc.render.resolution_y = w, w * 9 // 16
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
    sc.render.filepath = f'{D}/renders/{nm}.jpg'
    bpy.ops.render.render(write_still=True); print('RENDERED', nm, flush=True)
