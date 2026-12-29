"""Planches de contrôle : rend chaque FBX exporté. blender -b --factory-startup --python preview.py -- sortie.png [--part i/n] [--only A,B] [--size px]"""
import os, sys, math
import bpy, numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import campus_lib as L
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.join(os.path.dirname(HERE), 'My project', 'Assets', 'Models', 'Campus'); L.TEX = OUT + '/Textures'
sel = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith('.fbx'))
if '--only' in argv: sel = argv[argv.index('--only') + 1].split(',')
if '--part' in argv: i, n = map(int, argv[argv.index('--part') + 1].split('/')); sel = sel[i::n]
P = int(argv[argv.index('--size') + 1]) if '--size' in argv else 380
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16
s.view_settings.view_transform = 'Standard'; s.render.resolution_x = s.render.resolution_y = P
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .65, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.2; sun.rotation_euler = (math.radians(48), 0, math.radians(150))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60
MAT = L.material()
MAT.name = 'Preview'
cols = math.ceil(math.sqrt(len(sel))); rows = math.ceil(len(sel) / cols); sheet = np.zeros((rows * P, cols * P, 4), np.float32); tmp = argv[0] + '.tmp.png'
back = {'DeskStudent', 'BuildingA', 'BuildingB', 'BuildingC', 'BuildingD', 'ChairTask', 'ChairVisitor', 'ChairExecutive', 'ElevatorFrame', 'ElevatorLeaf', 'Projector'}  # face vers +Z
for i, k in enumerate(sel):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{OUT}/{k}.fbx', colors_type='LINEAR'); obs = [o for o in bpy.data.objects if o not in before]
    pts = []
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(MAT); pts += [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector([min(p[j] for p in pts) for j in range(3)]); hi = Vector([max(p[j] for p in pts) for j in range(3)]); c = (lo + hi) / 2; r = (hi - lo).length / 2
    d = Vector((.55, -1 if k in back else 1, -.6 if k in ('LightPanel',) else .5)).normalized(); cam.location = c + d * r * 3.55; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = 1000
    sun.rotation_euler = (math.radians(50), 0, math.radians(35 if k in back else 145)); s.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(tmp); px = np.empty(P * P * 4, np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im)
    y, x = divmod(i, cols); sheet[(rows - 1 - y) * P:(rows - y) * P, x * P:(x + 1) * P] = px.reshape(P, P, 4)
    for o in obs: bpy.data.objects.remove(o)
sheet[..., 3] = 1; os.remove(tmp); L.save_png(argv[0], sheet); print('ORDER', cols, sel)
