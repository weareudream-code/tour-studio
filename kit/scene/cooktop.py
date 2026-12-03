# Replaces flat burner slabs with a black-glass cooktop + rings, oven door and knobs; saves house.blend.
# Run after build_template.py, BEFORE rendering panos:  HOUSE=... python3 cooktop.py
import bpy, math, os, sys
D=os.environ['HOUSE']
bpy.ops.wm.open_mainfile(filepath=D+'/house.blend')
sc=bpy.context.scene
print('exposure',sc.view_settings.exposure,'samples',sc.cycles.samples)
ct=None
for o in list(sc.objects):
    n=o.name.split('.')[0]
    if n=='burner': bpy.data.objects.remove(o,do_unlink=True)
    elif n=='cooktop': ct=o
# black glass top
g=bpy.data.materials.new('glass_top'); g.use_nodes=True
b=g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.012,0.012,0.014,1); b.inputs['Roughness'].default_value=0.06
ct.data.materials.clear(); ct.data.materials.append(g)
bb=[ct.matrix_world@__import__('mathutils').Vector(c) for c in ct.bound_box]
x0=min(p.x for p in bb);x1=max(p.x for p in bb);y0=min(p.y for p in bb);y1=max(p.y for p in bb);z=max(p.z for p in bb)
ring=bpy.data.materials.new('ring'); ring.use_nodes=True
r=ring.node_tree.nodes['Principled BSDF']; r.inputs['Base Color'].default_value=(0.16,0.16,0.17,1); r.inputs['Roughness'].default_value=0.4
cx=(x0+x1)/2; cy=(y0+y1)/2; dx=(x1-x0)/4.2; dy=(y1-y0)/4.2
for i,(sx,sy,rad) in enumerate([(-1,-1,0.085),(1,-1,0.07),(-1,1,0.07),(1,1,0.095)]):
    for rr in (rad, rad*0.55):
        bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=0.0035,location=(cx+sx*dx,cy+sy*dy,z+0.0005))
        o=bpy.context.object; o.scale.z=0.15; o.data.materials.append(ring)
# stainless front with knobs on the side facing away from the back wall
steel=[m for m in bpy.data.materials if m.name.startswith('steel')][0]
front_y = y1 if abs(y1-cy)>0 else y0
rc=[o for o in sc.objects if o.name.split('.')[0]=='rangecab'][0]
rb=[rc.matrix_world@__import__('mathutils').Vector(c) for c in rc.bound_box]
ry0=min(p.y for p in rb); ry1=max(p.y for p in rb)
fy=ry1  # front face (room side)
bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,fy+0.006,0.47)); o=bpy.context.object; o.scale=(x1-x0-0.02,0.01,0.78); o.data.materials.append(steel)
bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,fy+0.013,0.42)); o=bpy.context.object; o.scale=(x1-x0-0.12,0.004,0.42)
gw=bpy.data.materials.new('ovenglass'); gw.use_nodes=True; gw.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.01,0.01,0.012,1); gw.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.05
o.data.materials.append(gw)
for k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018,depth=0.025,location=(x0+0.06+k*(x1-x0-0.12)/3,fy+0.022,0.8),rotation=(math.radians(90),0,0))
    bpy.context.object.data.materials.append(ring)
bpy.ops.wm.save_as_mainfile(filepath=D+'/house.blend')
print('cooktop ok')
