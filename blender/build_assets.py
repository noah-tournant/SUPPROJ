"""Génère les FBX et textures du campus.
blender -b --factory-startup --python blender/build_assets.py -- [--part i/n] [--only A,B] [--no-textures]"""
import os, sys, time
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import campus_lib as L
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(os.path.dirname(HERE), 'My project', 'Assets', 'Models', 'Campus')
L.TEX = os.path.join(OUT, 'Textures').replace('\\', '/')
os.makedirs(L.TEX, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
if '--no-textures' not in argv:
    import surfaces
    L.write_palette(L.TEX); surfaces.write(L.TEX)
if '--textures' in argv: sys.exit()
from assets_life import A
sel = list(A)
if '--only' in argv: sel = argv[argv.index('--only') + 1].split(',')
if '--part' in argv: i, n = map(int, argv[argv.index('--part') + 1].split('/')); sel = sel[i::n]
for k in sel:
    t = time.time(); ob = A[k](k); d = [round(v, 2) for v in ob.dimensions]
    L.export_fbx(ob, OUT.replace('\\', '/'))
    print('ASSET %-18s tris %5d  dim(x,z,y) %s  %.1fs' % (k, sum(len(p.vertices) - 2 for p in ob.data.polygons), d, time.time() - t), flush=True)
