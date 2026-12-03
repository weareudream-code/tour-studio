# Bakes lighting into the architecture, writes web/house.glb + web/colliders.json for the walk page.
# Run: HOUSE=... RES=3072 BSAMPLES=32 BEXP=0.15 python3 bake_export.py
import bpy, os, json, math, time, bmesh
from mathutils import Vector
D = os.environ['HOUSE']
OUT = D + '/web'; os.makedirs(OUT, exist_ok=True)
RES = int(os.environ.get('RES', 2048)); SAMPLES = int(os.environ.get('BSAMPLES', 16))
bpy.ops.wm.open_mainfile(filepath=D + '/house.blend')
sc = bpy.context.scene
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from gpu import use_best_device
use_best_device(sc)
ARCH = ('wall', 'header', 'sill', 'base', 'floor', 'ceiling', 'bath1floor', 'bath2floor', 'splash', 'closetdoor',
        'backdoor', 'frontdoor', 'stool', 'frame', 'rod', 'toekick')
def is_arch(o):
    n = o.name.split('.')[0]
    return o.type == 'MESH' and n in ARCH and o.parent is None

# ---- collision boxes (blender XY) ----
cols = []
for o in sc.objects:
    n = o.name.split('.')[0]
    if o.type == 'MESH' and n in ('wall', 'sill', 'backdoor', 'frontdoor', 'closetdoor') and o.parent is None:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cols.append([round(min(p.x for p in bb), 3), round(min(p.y for p in bb), 3), round(max(p.x for p in bb), 3), round(max(p.y for p in bb), 3)])
for o in sc.objects:   # furniture roots
    if o.type == 'EMPTY' and o.parent is None:
        pts = []
        def walk(x):
            for c in x.children:
                if c.type == 'MESH' and c.name.split('.')[0] not in ('pillow', 'throw', 'curtain'):
                    pts.extend(c.matrix_world @ Vector(v) for v in c.bound_box)
                walk(c)
        walk(o)
        if pts and max(p.z for p in pts) > 0.3 and min(p.z for p in pts) < 0.6:
            xs = [p.x for p in pts]; ys = [p.y for p in pts]
            if (max(xs) - min(xs)) < 3 and (max(ys) - min(ys)) < 3:
                cols.append([round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)])
for o in sc.objects:   # kitchen boxes etc.
    n = o.name.split('.')[0]
    if o.type == 'MESH' and o.parent is None and n in ('lowercab', 'fridge', 'rangecab', 'tub', 'vanity1', 'vanity2', 'toilet1', 'toilet2', 'sofabase'):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cols.append([round(min(p.x for p in bb), 3), round(min(p.y for p in bb), 3), round(max(p.x for p in bb), 3), round(max(p.y for p in bb), 3)])
json.dump(cols, open(OUT + '/colliders.json', 'w'))
print('colliders', len(cols))

for o in list(sc.objects):
    if o.name.split('.')[0] == 'roof': bpy.data.objects.remove(o, do_unlink=True)
# ---- join architecture into one mesh ----
arch = [o for o in sc.objects if is_arch(o)]
bpy.ops.object.select_all(action='DESELECT')
for o in arch:
    o.select_set(True)
    for m in list(o.modifiers):
        bpy.context.view_layer.objects.active = o
        try: bpy.ops.object.modifier_apply(modifier=m.name)
        except Exception: o.modifiers.remove(m)
bpy.context.view_layer.objects.active = arch[0]
bpy.ops.object.join()
A = bpy.context.object; A.name = 'architecture'
bmd = bmesh.new(); bmd.from_mesh(A.data)
X0, X1, Y0, Y1 = -0.15, 10.6, -0.15, 10.9
def outside(f):
    c = f.calc_center_median(); n = f.normal
    if n.z > 0.9 and c.z > 2.6005: return True          # wall tops above ceiling
    probe = c + n * 0.08
    # outside if probe leaves the footprint bounding box rectangle used by the house
    return False
kill = [f for f in bmd.faces if outside(f)]
bmesh.ops.delete(bmd, geom=kill, context='FACES'); bmd.to_mesh(A.data); bmd.free()
# UV unwrap
for uv in list(A.data.uv_layers): A.data.uv_layers.remove(uv)
bake_uv = A.data.uv_layers.new(name='bake'); A.data.uv_layers.active = bake_uv
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002, area_weight=1.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.002)
bpy.ops.object.mode_set(mode='OBJECT')
print('unwrapped', len(A.data.polygons), 'faces', flush=True)

img = bpy.data.images.new('archbake', RES, RES, float_buffer=True)
for m in A.data.materials:
    nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = img
    nt.nodes.active = n; n.select = True
    uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'bake'; nt.links.new(uvn.outputs['UV'], n.inputs['Vector'])
bpy.ops.object.select_all(action='DESELECT'); A.select_set(True); bpy.context.view_layer.objects.active = A
sc.cycles.samples = SAMPLES
sc.view_settings.exposure = float(os.environ.get('BEXP', 0.15))
sc.render.bake.use_pass_direct = True; sc.render.bake.use_pass_indirect = True
sc.render.bake.margin = 6
t = time.time()
bpy.ops.object.bake(type='COMBINED', pass_filter={'DIFFUSE', 'DIRECT', 'INDIRECT', 'EMIT', 'TRANSMISSION'}, use_clear=True)
print('baked in', round(time.time() - t), 's', flush=True)
# denoise with compositor-free approach: save float exr then denoise in python later; here save tonemapped png via save_render
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
try:
    tmp = OUT + '/arch_raw.exr'
    img.filepath_raw = tmp; img.file_format = 'OPEN_EXR'; img.save()
    ng = bpy.data.node_groups.new('den', 'CompositorNodeTree')
    sc.compositing_node_group = ng
    i = ng.nodes.new('CompositorNodeImage'); i.image = bpy.data.images.load(tmp)
    dn = ng.nodes.new('CompositorNodeDenoise')
    o = ng.nodes.new('NodeGroupOutput'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    ng.links.new(i.outputs['Image'], dn.inputs['Image']); ng.links.new(dn.outputs['Image'], o.inputs[0])
    sc.render.resolution_x = RES; sc.render.resolution_y = RES; sc.render.resolution_percentage = 100
    sc.render.use_compositing = True
    sc.render.filepath = OUT + '/arch_bake.png'
    # render with compositor only: use a camera-less trick -> bpy.ops.render.render requires camera; add dummy
    cd = bpy.data.cameras.new('dummy'); co = bpy.data.objects.new('dummy', cd); sc.collection.objects.link(co); sc.camera = co
    sc.cycles.samples = 1
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    print('denoised', flush=True)
except Exception as e:
    print('denoise failed', e, flush=True)
    img.save_render(OUT + '/arch_bake.png', scene=sc)

# ---- replace architecture materials with a single baked emissive material for export ----
bm = bpy.data.materials.new('baked'); bm.use_nodes = True
nt = bm.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(OUT + '/arch_bake.png')
uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'bake'
nt.links.new(uvn.outputs['UV'], ti.inputs['Vector']); nt.links.new(ti.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
A.data.materials.clear(); A.data.materials.append(bm)
for p in A.data.polygons: p.material_index = 0
# keep only bake uv
for uv in list(A.data.uv_layers):
    if uv.name != 'bake': A.data.uv_layers.remove(uv)

# ---- delete what the web scene doesn't need ----
for o in list(sc.objects):
    n = o.name.split('.')[0]
    if o.type in ('LIGHT', 'CAMERA') or n in ('glass', 'roof', 'ground'):
        bpy.data.objects.remove(o, do_unlink=True)
for o in sc.objects:
    if o.type == 'MESH' and o.name != 'architecture' and len(o.data.polygons) > 15000:
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = max(0.08, 15000 / len(o.data.polygons))
for im in bpy.data.images:
    if im.name in ('archbake',) or not im.has_data and not im.filepath: continue
    try:
        if im.size[0] > 512 and 'arch_bake' not in im.filepath: im.scale(384, 384)
    except Exception: pass
bpy.ops.export_scene.gltf(filepath=OUT + '/house.glb', export_format='GLB', export_image_format='JPEG',
                          export_jpeg_quality=88, export_apply=True, export_lights=False, export_cameras=False)
print('exported', os.path.getsize(OUT + '/house.glb'), flush=True)
