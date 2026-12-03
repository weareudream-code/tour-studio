# Renders extra free 360 spots (hallways etc.) from house.blend.  HOUSE=... SPOTS='[["hall",700,333]]' python3 extra_pano.py
import bpy, math, os
D=os.environ['HOUSE']
bpy.ops.wm.open_mainfile(filepath=D+'/house.blend')
sc=bpy.context.scene
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from gpu import use_best_device
use_best_device(sc)
print('exposure',sc.view_settings.exposure,'samples',sc.cycles.samples)
ct=None
import mathutils, json
S=float(os.environ.get('S',0.0213)); OX=float(os.environ.get('OX',435)); OY=float(os.environ.get('OY',545))
for nm,px,py in json.loads(os.environ['SPOTS']):   # e.g. SPOTS='[["hall",700,333]]'
    cd=bpy.data.cameras.new(nm); cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'
    o=bpy.data.objects.new(nm,cd); sc.collection.objects.link(o)
    o.location=((px-OX)*S,(OY-py)*S,1.5); o.rotation_euler=(math.radians(90),0,0)
    sc.camera=o
    sc.render.resolution_x=2048; sc.render.resolution_y=1024; sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
    sc.render.filepath=D+'/pano_%s.jpg'%nm
    bpy.ops.render.render(write_still=True); print('done',nm,flush=True)
