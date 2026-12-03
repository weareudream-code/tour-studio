# =====================================================================================
# HOUSE SCENE TEMPLATE  (worked example: 4668 Cleland Ave, LA - 3bd/2ba, 912 sq ft)
# Copy this per house and re-trace: S (metres per floor-plan pixel = sqrt(sqft*0.0929/footprint_px_area)),
# the X()/Y() origin, every wall() call with its door/window openings, floors, kitchen, baths,
# furniture place()/sofa()/bed() calls, curtains and the CAMS dict (pano_* cams at 1.5 m in each room centre,
# clear of furniture tops and NOT directly above the stove/table).
# Run:  ASSETS=... HOUSE=... SAMPLES=48 EXPOSURE=0.5 PW=2048 CAMS=pano_living,... python3 build_template.py
# =====================================================================================
import bpy, math, os, sys, mathutils
from mathutils import Vector

A = os.environ['ASSETS']            # folder made by get_assets.py
OUT = os.environ['HOUSE']           # this house's working folder
S = 0.0213            # metres per floor-plan pixel (from 912 sq ft footprint)
H = 2.6; DOOR_H = 2.1; SILL = 0.9; WIN_TOP = 2.15
X = lambda px: (px - 435) * S
Y = lambda py: (545 - py) * S

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------- materials ----------------
def tex_mat(name, base, rough=None, nor=None, scale=1.0, tint=None, roughv=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    def img(p, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p)
        n.image.colorspace_settings.name = cs; n.projection = 'BOX'; n.projection_blend = 0.2
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    d = img(base, 'sRGB')
    if tint:
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0; mix.inputs['B'].default_value = (*tint, 1)
        nt.links.new(d.outputs['Color'], mix.inputs['A']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    else:
        nt.links.new(d.outputs['Color'], b.inputs['Base Color'])
    if rough:
        r = img(rough, 'Non-Color'); nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = roughv
    if nor:
        n = img(nor, 'Non-Color'); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6
        nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

def bump(name, col, nor, scale, rough=0.9, strength=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(nor); n.image.colorspace_settings.name = 'Non-Color'
    n.projection = 'BOX'; n.projection_blend = 0.2; nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = strength
    nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

def flat(name, col, rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m

T = A + '/tex/'
M = dict(
    floor=tex_mat('oak', T+'laminate_floor_02_Diffuse.jpg', T+'laminate_floor_02_Rough.jpg', T+'laminate_floor_02_nor_gl.jpg', 0.55),
    wall=bump('paint', (0.80, 0.78, 0.74), T+'painted_plaster_wall_nor_gl.jpg', 0.5, 0.85, 0.15),
    ceil=flat('ceiling', (0.92, 0.92, 0.91), 0.9),
    trim=flat('trim', (0.95, 0.95, 0.94), 0.35),
    marble=tex_mat('marble', T+'marble_01_Diffuse.jpg', T+'marble_01_Rough.jpg', None, 0.8),
    tile=flat('tile', (0.80, 0.81, 0.80), 0.25),
    cab=flat('cabinet', (0.20, 0.27, 0.24), 0.45),
    porcelain=flat('porcelain', (0.93, 0.93, 0.92), 0.12),
    steel=flat('steel', (0.75, 0.75, 0.76), 0.25, 1.0),
    black=flat('black', (0.02, 0.02, 0.02), 0.3),
    frame=flat('winframe', (0.08, 0.08, 0.08), 0.4),
    linen=bump('linen', (0.82, 0.80, 0.76), T+'rough_linen_nor_gl.jpg', 3.0, 0.95, 0.6),
    duvet=bump('duvet', (0.86, 0.85, 0.82), T+'rough_linen_nor_gl.jpg', 2.5, 1.0, 0.8),
    curtain=bump('curtain', (0.84, 0.80, 0.72), T+'rough_linen_nor_gl.jpg', 2.0, 1.0, 0.5),
    backsplash=tex_mat('backsplash', T+'long_white_tiles_Diffuse.jpg', T+'long_white_tiles_Rough.jpg', T+'long_white_tiles_nor_gl.jpg', 1.6),
    brass=flat('brass', (0.8, 0.6, 0.35), 0.3, 1.0),
    throw=flat('throw', (0.55, 0.45, 0.35), 1.0),
    walnut=tex_mat('walnut', T+'wood_floor_deck_Diffuse.jpg', T+'wood_floor_deck_Rough.jpg', None, 1.2, tint=(0.55, 0.42, 0.32)),
    rug=tex_mat('rug', T+'poly_wool_herringbone_Diffuse.jpg', None, T+'poly_wool_herringbone_nor_gl.jpg', 1.2, tint=(1.0, 0.97, 0.9), roughv=1.0),
    rug2=tex_mat('rug2', T+'hessian_230_Diffuse.jpg', None, T+'hessian_230_nor_gl.jpg', 1.5, roughv=1.0),
    ground=flat('ground', (0.25, 0.32, 0.18), 1.0),
    glass=flat('glass', (1, 1, 1), 0.0, 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.0}),
    door=flat('door', (0.94, 0.94, 0.93), 0.4),
    fabric=tex_mat('fabric', T+'curly_teddy_natural_Diffuse.jpg', None, T+'curly_teddy_natural_nor_gl.jpg', 2.0, tint=(0.85, 0.82, 0.76), roughv=1.0),
    pillowA=flat('pillowA', (0.38, 0.44, 0.40), 1.0, **{'Sheen Weight': 0.5}),
    pillowB=flat('pillowB', (0.80, 0.72, 0.58), 1.0, **{'Sheen Weight': 0.5}),
)

def box(x0, y0, z0, x1, y1, z1, mat, name='box', bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    o.location = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); o.scale = (abs(x1-x0), abs(y1-y0), abs(z1-z0))
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3
    for p in o.data.polygons: p.use_smooth = bool(bevel)
    return o

# ---------------- walls ----------------
def wall(axis, fixed, a0, a1, t, openings=()):
    """axis 'h': runs along x at y=fixed; 'v': runs along y at x=fixed. Values in px."""
    ops = sorted(openings)
    segs = []; cur = a0
    for (s, e, kind) in ops:
        segs.append((cur, s, 'solid')); segs.append((s, e, kind)); cur = e
    segs.append((cur, a1, 'solid'))
    tm = t * S / 2
    for (s, e, kind) in segs:
        if e - s <= 0: continue
        if axis == 'h':
            xa, xb = sorted((X(s), X(e))); ya, yb = Y(fixed) - tm, Y(fixed) + tm
        else:
            ya, yb = sorted((Y(s), Y(e))); xa, xb = X(fixed) - tm, X(fixed) + tm
        if kind == 'solid':
            box(xa, ya, 0, xb, yb, H, M['wall'], 'wall')
            if axis == 'h': box(xa, ya - 0.012, 0, xb, yb + 0.012, 0.1, M['trim'], 'base')
            else: box(xa - 0.012, ya, 0, xb + 0.012, yb, 0.1, M['trim'], 'base')
        elif kind in ('door', 'closet'):
            box(xa, ya, DOOR_H, xb, yb, H, M['wall'], 'header')
            if kind == 'closet':   # white closet doors
                if axis == 'h': box(xa, (ya+yb)/2-0.02, 0, xb, (ya+yb)/2+0.02, DOOR_H, M['door'], 'closetdoor')
                else: box((xa+xb)/2-0.02, ya, 0, (xa+xb)/2+0.02, yb, DOOR_H, M['door'], 'closetdoor')
        elif kind == 'window':
            box(xa, ya, 0, xb, yb, SILL, M['wall'], 'sill')
            box(xa, ya, WIN_TOP, xb, yb, H, M['wall'], 'header')
            f = 0.035
            if axis == 'h':
                cy = (ya+yb)/2
                for (p, q, r, s2) in [(xa, xb, SILL, SILL+f), (xa, xb, WIN_TOP-f, WIN_TOP), ((xa+xb)/2-f/2, (xa+xb)/2+f/2, SILL, WIN_TOP), (xa, xa+f, SILL, WIN_TOP), (xb-f, xb, SILL, WIN_TOP)]:
                    box(p, cy-0.03, r, q, cy+0.03, s2, M['frame'], 'frame')
                box(xa, cy-0.004, SILL, xb, cy+0.004, WIN_TOP, M['glass'], 'glass')
                box(xa-0.03, ya-0.04, SILL-0.03, xb+0.03, yb+0.04, SILL, M['trim'], 'stool')
            else:
                cx = (xa+xb)/2
                for (p, q, r, s2) in [(ya, yb, SILL, SILL+f), (ya, yb, WIN_TOP-f, WIN_TOP), ((ya+yb)/2-f/2, (ya+yb)/2+f/2, SILL, WIN_TOP), (ya, ya+f, SILL, WIN_TOP), (yb-f, yb, SILL, WIN_TOP)]:
                    box(cx-0.03, p, r, cx+0.03, q, s2, M['frame'], 'frame')
                box(cx-0.004, ya, SILL, cx+0.004, yb, WIN_TOP, M['glass'], 'glass')
                box(xa-0.04, ya-0.03, SILL-0.03, xb+0.04, yb+0.03, SILL, M['trim'], 'stool')

EXT, INT = 10, 6
W = 'window'; D = 'door'; C = 'closet'
wall('h', 183, 435, 757, EXT, [(446, 485, W), (503, 534, D), (622, 660, W), (700, 745, W)])
wall('v', 435, 183, 545, EXT, [(462, 499, W)])
wall('h', 545, 435, 640, EXT, [(478, 515, W), (566, 599, D)])
wall('v', 640, 503, 545, EXT)
wall('h', 503, 640, 925, EXT, [(678, 716, W), (821, 859, W)])
wall('v', 925, 55, 503, EXT, [(72, 105, W), (189, 250, W), (404, 465, W)])
wall('h', 55, 757, 925, EXT, [(765, 800, W)])
wall('v', 757, 55, 183, EXT, [(72, 105, W)])
wall('v', 685, 183, 303, INT)
wall('h', 303, 540, 757, INT, [(718, 752, D)])
wall('h', 303, 757, 925, INT, [(765, 800, D), (815, 915, C)])
wall('h', 280, 612, 685, INT, [(622, 648, D)])
wall('v', 612, 280, 303, INT)
wall('v', 609, 303, 503, INT, [(312, 350, D)])
wall('h', 357, 655, 757, INT)
wall('v', 655, 357, 380, INT)
wall('h', 380, 609, 757, INT, [(620, 650, D), (662, 722, C)])
wall('v', 760, 357, 503, INT)
wall('h', 360, 757, 925, INT, [(765, 800, D), (815, 915, C)])
wall('v', 808, 303, 360, INT)
wall('h', 332, 808, 925, INT)
wall('h', 130, 803, 925, INT)
wall('v', 803, 55, 130, INT, [(92, 125, D)])
# exterior doors as solid panels (closed)
box(X(503), Y(183)-0.02, 0, X(534), Y(183)+0.02, DOOR_H, M['door'], 'backdoor')
box(X(566), Y(545)-0.02, 0, X(599), Y(545)+0.02, DOOR_H, M['door'], 'frontdoor')

# ---------------- floors & ceiling ----------------
def poly(pts, z, mat, name):
    me = bpy.data.meshes.new(name); me.from_pydata([(X(a), Y(b), z) for a, b in pts], [], [list(range(len(pts)))])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(mat)
    return o
foot = [(435, 183), (757, 183), (757, 55), (925, 55), (925, 503), (640, 503), (640, 545), (435, 545)]
fl = poly(foot, 0, M['floor'], 'floor')
cl = poly(foot, H - 0.002, M['ceil'], 'ceiling'); cl.data.flip_normals()
box(X(685), Y(303), 0.002, X(757), Y(183), 0.004, M['tile'], 'bath1floor')
box(X(803), Y(130), 0.002, X(925), Y(55), 0.004, M['tile'], 'bath2floor')

# roof slab so no light leaks
box(X(430), Y(560), H, X(930), Y(50), H + 0.25, M['wall'], 'roof')

# baseboards on main living walls
for (a, b, c, d) in [(X(435)+0.1, Y(545)+0.1, X(435)+0.11, Y(303)), ]:
    pass

# ---------------- kitchen ----------------
cy1 = Y(186); cd = 0.62
box(X(545), cy1 - cd, 0, X(680), cy1, 0.88, M['cab'], 'lowercab', 0.005)
box(X(543), cy1 - cd - 0.03, 0.88, X(682), cy1, 0.92, M['marble'], 'counter', 0.005)
box(X(600), cy1 - 0.5, 0.86, X(640), cy1 - 0.1, 0.92, M['steel'], 'sink')
box(X(545), cy1 - 0.35, 1.45, X(615), cy1, 2.25, M['cab'], 'upper1', 0.005)
box(X(665), cy1 - 0.35, 1.45, X(680), cy1, 2.25, M['cab'], 'upper2', 0.005)
yb = Y(301)
box(X(545), yb, 0, X(572), yb + 0.72, 1.82, M['steel'], 'fridge', 0.01)
box(X(574), yb, 0, X(612), yb + 0.62, 0.88, M['cab'], 'rangecab', 0.005)
box(X(574), yb, 0.88, X(612), yb + 0.65, 0.93, M['black'], 'cooktop', 0.003)
for k in range(12):   # cabinet door gaps
    pass

# ---------------- baths ----------------
box(X(690), Y(214), 0, X(754), Y(187), 0.55, M['porcelain'], 'tub', 0.03)
box(X(688), Y(255), 0, X(712), Y(228), 0.85, M['cab'], 'vanity1', 0.004)
box(X(688), Y(256), 0.85, X(713), Y(227), 0.9, M['marble'], 'vtop1', 0.004)
box(X(694), Y(298), 0, X(716), Y(272), 0.42, M['porcelain'], 'toilet1', 0.04)
box(X(810), Y(92), 0, X(842), Y(60), 0.85, M['cab'], 'vanity2', 0.004)
box(X(809), Y(93), 0.85, X(843), Y(59), 0.9, M['marble'], 'vtop2', 0.004)
box(X(852), Y(88), 0, X(874), Y(62), 0.42, M['porcelain'], 'toilet2', 0.04)

# ---------------- furniture ----------------
def place(name, x, y, rot=0, scale=1.0, z=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{A}/{name}/{name}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + '_root', None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rot)); root.scale = (scale,) * 3
    return root

# living room (x 435-609, y 303-545)
lx0, lx1 = X(440), X(604)
box(X(470), Y(505), 0.004, X(585), Y(355), 0.012, M['rug'], 'rug')
def sofa(cx, cy, length, rot):
    root = bpy.data.objects.new('sofa', None); sc.collection.objects.link(root)
    d = 0.95; L = length; p = []
    p.append(box(-L/2 + 0.17, -d/2 + 0.01, 0.12, L/2 - 0.17, d/2 - 0.01, 0.40, M['fabric'], 'sofabase', 0.03))
    for i in range(3):
        a = -L/2 + 0.18 + i * (L - 0.36) / 3
        p.append(box(a + 0.01, -d/2 + 0.02, 0.40, a + (L - 0.36) / 3 - 0.01, d/2 - 0.22, 0.52, M['fabric'], 'seat', 0.05))
        p.append(box(a + 0.01, d/2 - 0.24, 0.40, a + (L - 0.36) / 3 - 0.01, d/2 - 0.04, 0.86, M['fabric'], 'back', 0.06))
    p.append(box(-L/2, d/2 - 0.08, 0.12, L/2, d/2, 0.80, M['fabric'], 'backframe', 0.03))
    for sx in (-1, 1):
        p.append(box(sx*L/2 - (0.18 if sx > 0 else 0), -d/2, 0.12, sx*L/2 + (0 if sx > 0 else 0.18), d/2, 0.64, M['fabric'], 'arm', 0.05))
        for sy in (-1, 1):
            p.append(box(sx*(L/2-0.08)-0.025, sy*(d/2-0.08)-0.025, 0, sx*(L/2-0.08)+0.025, sy*(d/2-0.08)+0.025, 0.12, M['walnut'], 'leg'))
    for (x, m, r) in [(-L/2 + 0.42, M['pillowA'], 0.15), (-L/2 + 0.78, M['pillowB'], -0.1), (L/2 - 0.45, M['pillowA'], -0.12)]:
        pl = box(x - 0.2, d/2 - 0.36, 0.5, x + 0.2, d/2 - 0.22, 0.88, m, 'pillow', 0.07); pl.rotation_euler = (math.radians(-12), 0, r); p.append(pl)
    for o in p: o.parent = root
    root.location = (cx, cy, 0); root.rotation_euler = (0, 0, math.radians(rot)); return root
sofa(X(435) + 0.12 + 0.475, Y(430), 2.25, 90)
place('modern_coffee_table_01', X(510), Y(430), rot=0, scale=1.0)
place('modern_wooden_cabinet', X(600), Y(440), rot=90, scale=0.7)
place('mid_century_lounge_chair', X(565), Y(515), rot=135, scale=0.9)
place('side_table_01', X(452), Y(368), scale=0.8)
place('ceramic_vase_02', X(600), Y(470), z=0.48)
place('hanging_picture_frame_02', X(437) + 0.03, Y(430), rot=-90, scale=1.6, z=1.75)
# tv
box(X(605) - 0.06, Y(470), 0.75, X(605) - 0.02, Y(410), 1.47, M['black'], 'tv', 0.005)
# dining (x 435-540, y 185-303)
place('dining_table', X(487), Y(247), rot=90, scale=0.62)
for dx, dy, r in [(-0.45, 0.5, 0), (0.45, 0.5, 0), (-0.45, -0.5, 180), (0.45, -0.5, 180)]:
    pass
for (dx, r) in [(-0.62, -90), (0.62, 90)]:
    for dy in (-0.36, 0.36):
        place('modern_arm_chair_01', X(487) + dx, Y(247) + dy, rot=r, scale=0.82)
place('modern_ceiling_lamp_01', X(487), Y(247), z=H - 0.95 - 0.22)

def bed(cx, cy, w, l, rot):
    """bed with head at the -local-y end, rotated by rot degrees around (cx,cy)"""
    root = bpy.data.objects.new('bed', None); sc.collection.objects.link(root)
    parts = [box(-w/2-0.03, -l/2, 0, w/2+0.03, l/2, 0.32, M['walnut'], 'bedframe', 0.01),
             box(-w/2, -l/2+0.03, 0.32, w/2, l/2-0.03, 0.55, M['linen'], 'mattress', 0.04),
             box(-w/2-0.02, -l/2+0.55, 0.5, w/2+0.02, l/2-0.01, 0.6, M['duvet'], 'duvet', 0.05),
             box(-w/2+0.01, l/2-0.55, 0.59, w/2-0.01, l/2-0.15, 0.62, M['throw'], 'throw', 0.02),
             box(-w/2-0.05, -l/2-0.06, 0, w/2+0.05, -l/2, 1.05, M['walnut'], 'headboard', 0.01)]
    for side in (-1, 1):
        parts.append(box(side*w/4-w/4.6, -l/2+0.08, 0.55, side*w/4+w/4.6, -l/2+0.45, 0.72, M['duvet'], 'pillow', 0.06))
    for p in parts: p.parent = root
    root.location = (cx, cy, 0); root.rotation_euler = (0, 0, math.radians(rot))
    return root

# primary bedroom (757-925, 130-303), head on east wall
bed(X(925) - 1.2, Y(222), 1.6, 2.05, 90)
place('painted_wooden_nightstand', X(925) - 0.3, Y(222) + 1.15, rot=90)
place('painted_wooden_nightstand', X(925) - 0.3, Y(222) - 1.15, rot=90)
# bedroom 2 (760-925, 360-503), head on east wall
bed(X(925) - 1.15, Y(440), 1.4, 2.0, 90)
place('side_table_01', X(925) - 0.3, Y(440) + 1.05, scale=0.8)
# bedroom 1 (609-757, 380-503), head on west wall
bed(X(609) + 1.12, Y(445), 1.35, 1.95, -90)
place('Ottoman_01', X(700), Y(395), rot=0, scale=0.7)
place('hanging_picture_frame_02', X(925) - 0.07, Y(490), rot=90, scale=0.9, z=1.5)
box(X(800), Y(290), 0.004, X(880), Y(150), 0.012, M['rug'], 'rug2')
box(X(780), Y(495), 0.004, X(860), Y(385), 0.012, M['rug'], 'rug3')

# ---------------- curtains ----------------
def curtain_panel(cx, cy, along, width, normal_sign, axis):
    """vertical wavy panel. axis 'h' = window in a wall running along x."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=8, size=1)
    o = bpy.context.object; o.name = 'curtain'
    o.scale = (width, 2.45, 1); bpy.ops.object.transform_apply(scale=True)
    me = o.data
    for v in me.vertices:
        u = v.co.x / width
        v.co.z = 0.045 * math.sin(u * math.pi * 2 * width / 0.13) * (0.8 + 0.2 * (v.co.y + 1.2) / 2.45)
    o.rotation_euler = (math.radians(90), 0, 0 if axis == 'h' else math.radians(90))
    o.location = (cx, cy, 2.45 / 2 + 0.08)
    o.data.materials.append(M['curtain'])
    for p in me.polygons: p.use_smooth = True
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.004
    return o
def curtains(axis, fixed_px, a_px, b_px, inward):
    off = 0.12 * inward
    if axis == 'h':
        y = Y(fixed_px) + off
        for x in (X(a_px) - 0.18, X(b_px) + 0.18): curtain_panel(x, y, 0, 0.55, inward, 'h')
        box(X(a_px) - 0.5, y - 0.01, 2.5, X(b_px) + 0.5, y + 0.01, 2.52, M['black'], 'rod')
    else:
        x = X(fixed_px) + off
        for y in (Y(a_px) + 0.18, Y(b_px) - 0.18): curtain_panel(x, y, 0, 0.55, inward, 'v')
        box(x - 0.01, Y(b_px) - 0.5, 2.5, x + 0.01, Y(a_px) + 0.5, 2.52, M['black'], 'rod')
curtains('v', 435, 462, 499, +1)      # living west window
curtains('h', 545, 478, 515, +1)      # living south window
curtains('v', 925, 189, 250, -1)      # primary
curtains('v', 925, 404, 465, -1)      # bedroom 2
curtains('h', 503, 678, 716, +1)      # bedroom 3
curtains('h', 183, 446, 485, -1)      # dining

# ---------------- kitchen detail ----------------
box(X(545), cy1 - 0.02, 0.92, X(680), cy1, 1.45, M['backsplash'], 'splash')
n = 5; x0k, x1k = X(546), X(679)
for i in range(n):
    a = x0k + i * (x1k - x0k) / n
    box(a + 0.004, cy1 - cd - 0.012, 0.1, a + (x1k - x0k) / n - 0.004, cy1 - cd + 0.01, 0.86, M['cab'], 'cabdoor', 0.004)
    box(a + (x1k - x0k) / n / 2 - 0.08, cy1 - cd - 0.03, 0.74, a + (x1k - x0k) / n / 2 + 0.08, cy1 - cd - 0.015, 0.755, M['brass'], 'pull')
box(X(545), cy1 - cd + 0.02, 0, X(680), cy1 - cd + 0.06, 0.1, M['black'], 'toekick')
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.012, location=(X(620), cy1 - 0.12, 1.15), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(M['brass'])
box(X(620) - 0.012, cy1 - 0.14, 0.92, X(620) + 0.012, cy1 - 0.1, 1.15, M['brass'], 'faucet')
for i in range(3):
    box(X(574) + 0.08 + i * 0.22, yb + 0.1, 0.93, X(574) + 0.24 + i * 0.22, yb + 0.5, 0.935, M['steel'], 'burner')

# ---------------- decor ----------------
place('potted_plant_01', X(596), Y(372), scale=1.2)
place('potted_plant_02', X(530), Y(200), scale=1.1)
place('planter_pot_clay', X(560), cy1 - 0.3, z=0.92, scale=0.9)
place('potted_plant_04', X(560), cy1 - 0.3, z=1.05, scale=1.6)
place('wooden_bowl_01', X(510), Y(415), z=0.39)
place('ceramic_vase_01', X(487), Y(247), z=0.88 * 0.62 / 0.88 * 0.88 + 0.0, scale=0.8)
place('brass_vase_01', X(600), Y(415), z=0.48, scale=0.6)
place('wicker_basket_01', X(452), Y(495), scale=1.1)
place('throw_pillows_01', X(925) - 0.62, Y(222), rot=90, z=0.55, scale=1.0)
place('potted_plant_02', X(905), Y(290), scale=0.9)
place('potted_plant_01', X(778), Y(490), scale=0.9)

# ---------------- lights & world ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
env = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(T + 'sky_ground.hdr')
bg = w.node_tree.nodes['Background']; bg.inputs['Strength'].default_value = 1.0
mapn = w.node_tree.nodes.new('ShaderNodeMapping'); tcn = w.node_tree.nodes.new('ShaderNodeTexCoord')
mapn.inputs['Rotation'].default_value = (0, 0, math.radians(120))
w.node_tree.links.new(tcn.outputs['Generated'], mapn.inputs['Vector'])
w.node_tree.links.new(mapn.outputs['Vector'], env.inputs['Vector'])
w.node_tree.links.new(env.outputs['Color'], bg.inputs['Color'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = float(os.environ.get('SUN', 6.0)); sun.angle = math.radians(0.8); sun.color = (1.0, 0.86, 0.68)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = Vector((0.66, 0.62, -0.42)).to_track_quat('-Z', 'Y').to_euler()
# soft ceiling fill (recessed lights)
for (px, py, e) in [(520, 420, 60), (520, 245, 40), (610, 240, 40), (700, 330, 25), (840, 215, 50), (840, 430, 45), (683, 440, 40), (720, 245, 25), (865, 92, 20)]:
    L = bpy.data.lights.new('fill', 'AREA'); L.energy = e * float(os.environ.get('FILL', 0.35)); L.size = 0.6; L.color = (1.0, 0.92, 0.82)
    lo = bpy.data.objects.new('fill', L); sc.collection.objects.link(lo); lo.location = (X(px), Y(py), H - 0.02)

# ---------------- render settings ----------------
sc.render.engine = 'CYCLES'
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from gpu import use_best_device
use_best_device(sc)
sc.cycles.samples = int(os.environ.get('SAMPLES', 64))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = os.environ.get('LOOK', 'AgX - Base Contrast')
sc.view_settings.exposure = float(os.environ.get('EXPOSURE', 0.35))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90

def cam(name, px, py, z, look_px, look_py, look_z, lens=16, pano=False):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = 0.05
    if pano:
        c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o)
    o.location = (X(px), Y(py), z)
    d = Vector((X(look_px), Y(look_py), look_z)) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if pano: o.rotation_euler = (math.radians(90), 0, math.radians(float(os.environ.get('PANO_YAW', 0))))
    return o

CAMS = {
    'living': cam('living', 590, 537, 1.3, 455, 300, 1.25, 17),
    'dining': cam('dining', 448, 410, 1.3, 610, 210, 1.25, 17),
    'primary': cam('primary', 768, 140, 1.3, 915, 270, 1.2, 17),
    'bed2': cam('bed2', 770, 368, 1.3, 915, 495, 1.2, 17),
    'pano_living': cam('pano_living', 520, 400, 1.5, 0, 0, 0, pano=True),
    'pano_kitchen': cam('pano_kitchen', 590, 255, 1.5, 0, 0, 0, pano=True),
    'pano_primary': cam('pano_primary', 815, 220, 1.5, 0, 0, 0, pano=True),
    'pano_bed2': cam('pano_bed2', 810, 430, 1.5, 0, 0, 0, pano=True),
    'pano_bed1': cam('pano_bed1', 700, 440, 1.5, 0, 0, 0, pano=True),
}
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/house.blend')

which = [c for c in os.environ.get('CAMS', '').split(',') if c]   # empty = just build + save house.blend
for nm in which:
    sc.camera = CAMS[nm]
    if nm.startswith('pano'):
        sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('PW', 2048)), int(os.environ.get('PW', 2048)) // 2
    else:
        sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RW', 1280)), int(os.environ.get('RW', 1280)) * 9 // 16
    sc.render.resolution_percentage = 100
    sc.render.filepath = f'{OUT}/{nm}.jpg'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', nm, flush=True)
