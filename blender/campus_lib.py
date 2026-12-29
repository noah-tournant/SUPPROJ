"""Bibliothèque de modélisation des assets du campus (Blender en arrière-plan ou via le MCP).

Toutes les coordonnées sont celles d'Unity : X à droite, Y en haut, Z devant, en mètres, origine au sol.
La conversion vers Blender est faite à la création des sommets, et l'export FBX redonne exactement ces coordonnées.
Tous les objets partagent un seul matériau : une palette (couleur + brillance, métal + émission) et une occlusion
ambiante calculée ici, stockée dans les couleurs de sommets.
"""
import math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SIZE = 1024
# nom : (couleur sRGB, brillance, métal, émission)
SWATCHES = {
    'white': ('F1F1EE', .45, 0, 0), 'offwhite': ('E2E0DA', .35, 0, 0), 'lightgrey': ('C3C6CB', .4, 0, 0),
    'grey': ('8B9099', .35, 0, 0), 'darkgrey': ('4A4E57', .35, 0, 0), 'charcoal': ('2A2D34', .4, 0, 0),
    'black': ('15171C', .5, 0, 0), 'rubber': ('1C1D20', .12, 0, 0), 'screen': ('0A0E18', .88, 0, 0),
    'steel': ('B9BEC6', .72, .75, 0), 'steeldark': ('6A7079', .65, .7, 0), 'chrome': ('DDE1E6', .9, .9, 0),
    'brass': ('C79A4B', .7, .8, 0), 'alu': ('CDD1D6', .55, .5, 0),
    'blue': ('2F5DB0', .4, 0, 0), 'bluedark': ('1C3F7E', .4, 0, 0), 'navy': ('16264F', .4, 0, 0),
    'bluelight': ('6F9BE0', .35, 0, 0), 'accent': ('1C3FAA', .5, 0, .25), 'cyan': ('4CE0D2', .5, 0, .9),
    'red': ('C2352F', .5, 0, 0), 'reddark': ('842420', .4, 0, 0), 'orange': ('E0803A', .4, 0, 0),
    'yellow': ('EDBE45', .4, 0, 0), 'cream': ('F2E3BF', .3, 0, 0), 'pink': ('E08A8F', .35, 0, 0),
    'green': ('3E8F4A', .3, 0, 0), 'greendark': ('25603A', .3, 0, 0), 'teal': ('2C7A8E', .35, 0, 0),
    'leafA': ('4C9A48', .3, 0, 0), 'leafB': ('347A3C', .3, 0, 0), 'leafC': ('6DB35A', .3, 0, 0), 'leafD': ('24592F', .3, 0, 0),
    'soil': ('3B2A20', .05, 0, 0), 'trunk': ('6B4A32', .15, 0, 0), 'trunkdark': ('4B3424', .15, 0, 0),
    'terracotta': ('B8623E', .2, 0, 0), 'potwhite': ('E9E7E1', .55, 0, 0), 'potdark': ('30343C', .45, 0, 0),
    'ceramic': ('F7F9FA', .88, 0, 0), 'water': ('9CC8DA', .95, 0, 0), 'mirror': ('B9CFDA', .97, .85, 0),
    'glassdark': ('2C3E52', .92, .1, 0), 'glassblue': ('6E93AE', .92, .15, 0), 'glasswarm': ('F3D9A0', .8, 0, .35),
    'light': ('FFFBF0', .3, 0, 1), 'ledgreen': ('4BE07A', .5, 0, 1), 'ledred': ('FF4538', .5, 0, 1), 'exit': ('1E9E54', .4, 0, .7),
    'board': ('1D3A30', .2, 0, 0), 'chalk': ('DDE5DF', .05, 0, 0), 'cork': ('BE8F5F', .1, 0, 0), 'paper': ('F6F4EC', .15, 0, 0),
    'seatblue': ('3A62AC', .1, 0, 0), 'seatgrey': ('5B6270', .1, 0, 0), 'seatdark': ('2B303B', .12, 0, 0), 'leather': ('23252B', .48, 0, 0),
    'brick': ('A8563E', .1, 0, 0), 'brickdark': ('86412F', .1, 0, 0), 'stone': ('D9CDB6', .15, 0, 0), 'stonedark': ('AFA48F', .15, 0, 0),
    'render': ('EAD9BC', .1, 0, 0), 'renderblue': ('B9C9D6', .1, 0, 0), 'slate': ('46505E', .3, 0, 0), 'slatedark': ('343C48', .3, 0, 0),
    'concrete': ('A9ABAE', .15, 0, 0), 'concretedark': ('7C7F84', .15, 0, 0), 'plastic': ('D5D8DC', .5, 0, 0),
    'carred': ('A92C2C', .85, .1, 0), 'carblue': ('2E5C93', .85, .1, 0), 'cargrey': ('8D949D', .85, .3, 0), 'field': ('3C9455', .2, 0, 0),
    'kraft': ('C9A274', .1, 0, 0), 'woodtrim': ('8E6440', .3, 0, 0), 'apple': ('C8402F', .6, 0, 0), 'banana': ('F0CB4A', .4, 0, 0),
}
PATTERNS = ['oak', 'walnut', 'whitewood', 'weaveblue', 'weavegrey', 'weavedark', 'brickwall', 'brickred', 'poster1', 'poster2',
            'poster3', 'poster4', 'clock', 'keys', 'terrazzo', 'roof', 'planks', 'vending', 'notice', 'map']
names = list(SWATCHES)
assert len(names) <= 128 and len(PATTERNS) <= 32


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def cell_uv(col):
    """(u0, v0, taille) d'une case ; les couleurs unies visent son centre."""
    if col in SWATCHES:
        i = names.index(col)
        return (i % 16) * 64 / SIZE, (i // 16) * 64 / SIZE, 64 / SIZE
    i = PATTERNS.index(col)
    return (i % 8) * 128 / SIZE, .5 + (i // 8) * 128 / SIZE, 128 / SIZE


def u2b(p):
    return Vector((-p[0], -p[2], p[1]))


def euler(r):
    rx, ry, rz = (math.radians(a) for a in r)
    return Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(rz, 3, 'Z')


def rrect(w, h, r, n=3, cx=0, cy=0):
    """Rectangle arrondi centré, en 2D."""
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return pts


class Model:
    def __init__(self, name, ground=True, ao=.62, reach=.5, wall=False, smooth=38):
        self.name, self.ground, self.ao, self.reach, self.wall, self.smooth = name, ground, ao, reach, wall, smooth
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.rng = random.Random(name)
        self.xf = [(Matrix.Identity(3), Vector((0, 0, 0)))]

    # ---- repère local empilable : with m.at((x,y,z), (rx,ry,rz)): ...
    def at(self, pos=(0, 0, 0), rot=(0, 0, 0), scale=1):
        model = self
        class _Ctx:
            def __enter__(s):
                R, T = model.xf[-1]
                model.xf.append((R @ euler(rot) * scale, R @ Vector(pos) + T))
            def __exit__(s, *a):
                model.xf.pop()
        return _Ctx()

    def add(self, verts, faces, col, fix=True, double=False):
        """verts en coordonnées Unity locales ; fix : normales recalculées vers l'extérieur (volumes fermés)."""
        verts = [Vector(v) for v in verts]
        R, T = self.xf[-1]
        lo = [min(v[i] for v in verts) for i in range(3)]
        ext = [max(max(v[i] for v in verts) - lo[i], 1e-6) for i in range(3)]
        bv = [self.bm.verts.new(u2b(R @ v + T)) for v in verts]
        u0, v0, s = cell_uv(col)
        made = []
        sets = [faces] + ([[tuple(reversed(f)) for f in faces]] if double else [])
        for k, fs in enumerate(sets):
            vs = bv if k == 0 else [self.bm.verts.new(v.co) for v in bv]
            for f in fs:
                face = self.bm.faces.new([vs[i] for i in f])
                made.append(face)
                if col in SWATCHES:
                    for l in face.loops: l[self.uv].uv = (u0 + s / 2, v0 + s / 2)
                    continue
                p = [verts[i] for i in f]
                n = Vector((0, 0, 0))
                for i in range(len(p)): n += (p[i] - p[0]).cross(p[(i + 1) % len(p)] - p[0])
                ax = max(range(3), key=lambda i: abs(n[i]))
                a, b = [i for i in range(3) if i != ax]
                if ax == 0: a, b = 2, 1
                if col in ('oak', 'walnut', 'whitewood', 'planks') and ext[b] > ext[a]: a, b = b, a   # fil du bois dans la longueur
                for l, q in zip(face.loops, p):
                    u, v = (q[a] - lo[a]) / ext[a], (q[b] - lo[b]) / ext[b]
                    l[self.uv].uv = (u0 + s * (.04 + .92 * u), v0 + s * (.04 + .92 * v))
        if fix and not double:
            bmesh.ops.recalc_face_normals(self.bm, faces=made)
        return made

    # ---- volumes
    def box(self, x, y, z, sx, sy, sz, col, b=.008, rot=None, seg=1):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1)
        for v in t.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        b = min(b, .45 * min(sx, sy, sz))
        if b > .0004:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=b, segments=seg, affect='EDGES', profile=.6)
        t.verts.ensure_lookup_table()
        R = euler(rot) if rot else Matrix.Identity(3)
        vs = [R @ v.co + Vector((x, y, z)) for v in t.verts]
        fs = [tuple(v.index for v in f.verts) for f in t.faces]
        t.free()
        return self.add(vs, fs, col)

    def bx(self, x0, x1, y0, y1, z0, z1, col, b=.008, seg=1):
        return self.box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), col, b, None, seg)

    def cushion(self, x, y, z, sx, sy, sz, col, r=.05, rot=None):
        return self.box(x, y, z, sx, sy, sz, col, r, rot, 2)

    def cyl(self, p0, p1, r, col, n=12, r2=None, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        r2 = r if r2 is None else r2
        d = (p1 - p0).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        vs = []
        for p, q in ((p0, r), (p1, r2)):
            vs += [p + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * max(q, 1e-4) for i in range(n)]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if caps: fs += [tuple(range(n)), tuple(range(n, 2 * n))]
        return self.add(vs, fs, col)

    def tube(self, pts, r, col, n=8, closed=False):
        pts = [Vector(p) for p in pts]
        m = len(pts); vs = []; prev = None
        for i, p in enumerate(pts):
            a = pts[(i - 1) % m] if (closed or i) else p
            b = pts[(i + 1) % m] if (closed or i < m - 1) else p
            d = (b - a).normalized()
            if prev is None: u = d.orthogonal().normalized()
            else:
                u = prev - d * prev.dot(d)
                u = u.normalized() if u.length > 1e-5 else d.orthogonal().normalized()
            prev = u; w = d.cross(u)
            vs += [p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
        fs = []
        for i in range(m if closed else m - 1):
            j = (i + 1) % m
            fs += [(i * n + k, i * n + (k + 1) % n, j * n + (k + 1) % n, j * n + k) for k in range(n)]
        if not closed: fs += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
        return self.add(vs, fs, col)

    def lathe(self, x, y, z, prof, col, n=16, sx=1, sz=1):
        """Révolution autour de Y : prof = [(rayon, hauteur)], fermée en haut et en bas."""
        vs = [(x + sx * r * math.cos(2 * math.pi * i / n), y + h, z + sz * r * math.sin(2 * math.pi * i / n)) for r, h in prof for i in range(n)]
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
        fs += [tuple(range(n)), tuple(range((len(prof) - 1) * n, len(prof) * n))]
        return self.add(vs, fs, col)

    def ball(self, x, y, z, rx, ry, rz, col, n=10, m=6):
        return self.lathe(x, y, z, [(max(.02, math.sin(math.pi * i / m)) * 1, -ry * math.cos(math.pi * i / m)) for i in range(m + 1)], col, n, rx, rz)

    def rock(self, x, y, z, r, col, jit=.18, sub=1, sy=1):
        """Boule irrégulière à facettes (feuillage)."""
        t = bmesh.new(); bmesh.ops.create_icosphere(t, subdivisions=sub, radius=1)
        t.verts.ensure_lookup_table()
        vs = []
        for v in t.verts:
            k = r * (1 + self.rng.uniform(-jit, jit)); vs.append((x + v.co.x * k, y + v.co.y * k * sy, z + v.co.z * k))
        fs = [tuple(v.index for v in f.verts) for f in t.faces]; t.free()
        return self.add(vs, fs, col)

    def prism(self, pts, axis, a, b, col, bevel=0):
        """Polygone 2D extrudé. axis 'y' : pts (x, z) ; 'z' : pts (x, y) ; 'x' : pts (z, y)."""
        n = len(pts)
        def P(p, t): return {'y': (p[0], t, p[1]), 'z': (p[0], p[1], t), 'x': (t, p[1], p[0])}[axis]
        if bevel:
            cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n
            def ins(p):
                d = Vector((p[0] - cx, p[1] - cy)); L = d.length
                return (p[0] - d.x / L * bevel, p[1] - d.y / L * bevel)
            sg = 1 if b > a else -1
            rings = [([ins(p) for p in pts], a), (pts, a + sg * bevel), (pts, b - sg * bevel), ([ins(p) for p in pts], b)]
        else:
            rings = [(pts, a), (pts, b)]
        vs = [P(p, t) for ring, t in rings for p in ring]
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
        fs += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
        return self.add(vs, fs, col)

    def quad(self, pts, col, double=False):
        """Face simple, normale vers celui qui voit les points tourner dans le sens horaire (repère Unity)."""
        return self.add(pts, [tuple(reversed(range(len(pts))))], col, fix=False, double=double)

    def leaf(self, base, tip, width, col, fold=.25, droop=0):
        """Feuille pliée le long de la nervure, visible des deux côtés."""
        base, tip = Vector(base), Vector(tip)
        d = tip - base
        side = d.cross(Vector((0, 1, 0)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        if up.y < 0: up = -up
        mid = base + d * .45 + up * (width * .15)
        vs = [base, mid + side * width / 2 + up * width * fold, tip - Vector((0, droop, 0)), mid - side * width / 2 + up * width * fold, mid]
        return self.add(vs, [(0, 4, 1), (1, 4, 2), (0, 3, 4), (3, 2, 4)], col, fix=False, double=True)

    # ---- finition
    def bake_ao(self, me):
        """Occlusion ambiante par lancer de rayons, une valeur par coin de face."""
        verts = [v.co.copy() for v in me.vertices]
        tris = [tuple(p.vertices) for p in me.polygons]
        if self.ground:
            k = len(verts); g = 50
            verts += [Vector((-g, -g, -.002)), Vector((g, -g, -.002)), Vector((g, g, -.002)), Vector((-g, g, -.002))]
            tris.append((k, k + 1, k + 2, k + 3))
        if self.wall:   # objet accroché au mur : plan z = 0 derrière lui
            k = len(verts); g = 50
            verts += [Vector((-g, -.002, -g)), Vector((g, -.002, -g)), Vector((g, -.002, g)), Vector((-g, -.002, g))]
            tris.append((k, k + 1, k + 2, k + 3))
        tree = BVHTree.FromPolygons(verts, tris)
        N = 24
        dirs = []
        for i in range(N):
            r = math.sqrt((i + .5) / N); a = i * 2.399963
            dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r)))
        attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        cache = {}
        for p in me.polygons:
            n = p.normal
            if n.length < .5: 
                for li in p.loop_indices: attr.data[li].color = (1, 1, 1, 1)
                continue
            a = n.orthogonal().normalized(); b = n.cross(a)
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                q = co.lerp(p.center, .04) + n * .0015
                key = (round(q.x, 3), round(q.y, 3), round(q.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in cache:
                    occ = 0
                    for d in dirs:
                        hit = tree.ray_cast(q, a * d[0] + b * d[1] + n * d[2], self.reach)
                        if hit[0] is not None: occ += 1 - .6 * hit[3] / self.reach
                    cache[key] = 1 - self.ao * occ / N
                c = cache[key]
                attr.data[li].color = (c, c, c, 1)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4])
        self.bm.to_mesh(me); self.bm.free()
        me.validate()
        self.bake_ao(me)
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(self.smooth))
        me.materials.append(material())
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


# ---------- Palette et textures ----------

def noise(w, h, cu, cv, seed):
    """Bruit de valeur raccordable."""
    g = np.random.default_rng(seed).random((cv, cu), np.float32)
    y, x = np.meshgrid(np.arange(h) * cv / h, np.arange(w) * cu / w, indexing='ij')
    x0, y0 = x.astype(int), y.astype(int); fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = g[y0 % cv, x0 % cu], g[y0 % cv, (x0 + 1) % cu]; c, d = g[(y0 + 1) % cv, x0 % cu], g[(y0 + 1) % cv, (x0 + 1) % cu]
    return ((a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy).astype(np.float32)


def fbm(w, h, cu, cv, seed, o=4):
    s = 0; t = 0
    for i in range(o):
        if cu * 2 ** i > w or cv * 2 ** i > h: break
        s = s + noise(w, h, cu * 2 ** i, cv * 2 ** i, seed + i) * .5 ** i; t += .5 ** i
    return s / t


def pattern(name, n=128):
    """Case à motif : couleur (n, n, 3) avec la ligne 0 en bas, brillance, métal, émission."""
    y, x = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij')
    f = lambda c: np.broadcast_to(rgb(c), (n, n, 3)).copy()
    gl, me, em = np.full((n, n), .3), np.zeros((n, n)), np.zeros((n, n))
    def rect(im, x0, x1, y0, y1, c): im[(x >= x0) & (x < x1) & (y >= y0) & (y < y1)] = rgb(c)
    def disc(im, cx, cy, r, c): im[(x - cx) ** 2 + (y - cy) ** 2 < r * r] = rgb(c)
    if name in ('oak', 'walnut', 'whitewood', 'planks'):
        base, dark = {'oak': ('D3A876', 'B98855'), 'walnut': ('7A5238', '553625'), 'whitewood': ('EFEBE3', 'DDD6CA'), 'planks': ('BC8C5C', '9A6D43')}[name]
        g = fbm(n, n, 2, 20, 3, 3) * .65 + .35 * (np.sin((y * 9 + 1.6 * fbm(n, n, 2, 3, 9, 2)) * 6.283) * .5 + .5)
        im = f(base) * (1 - g[..., None]) + f(dark) * g[..., None]
        if name == 'planks':
            k = np.floor(y * 5); im *= (.92 + .16 * ((k * .37) % 1))[..., None]; im[(y * 5) % 1 < .05] *= .55
        gl[:] = .38
    elif name.startswith('weave'):
        c = {'weaveblue': '3F69B5', 'weavegrey': '6B7280', 'weavedark': '343A46'}[name]
        k = np.sign(np.sin(x * 6.283 * 20) * np.sin(y * 6.283 * 20))
        im = f(c) * (1 + .07 * k + .1 * (fbm(n, n, 8, 8, 5, 2) - .5))[..., None]; gl[:] = .08
    elif name in ('brickwall', 'brickred'):
        r = np.floor(y * 16); xx = x * 8 + (r % 2) * .5
        idx = (np.floor(xx) % 8 * 7 + r * 13).astype(int)
        v = np.random.default_rng(4).random(400)[idx % 400]
        im = f('9C4F39' if name == 'brickwall' else 'B4654A') * (.84 + .3 * v)[..., None]
        im[((xx % 1) < .07) | (((y * 16) % 1) < .13)] = rgb('CDBFAA'); gl[:] = .08
    elif name == 'poster1':
        im = f('16264F'); rect(im, .0, 1, 0, .3, '1C3FAA'); disc(im, .5, .6, .24, '4CE0D2'); disc(im, .5, .6, .17, '16264F'); disc(im, .5, .6, .07, 'F1F1EE')
        for i in range(3): rect(im, .15, .85 - .15 * i, .22 - .06 * i, .245 - .06 * i, 'F1F1EE')
    elif name == 'poster2':
        im = f('F2E3BF')
        for i, c in enumerate(('C2352F', 'E0803A', 'EDBE45', '3E8F4A', '2C7A8E')): im[(np.abs(x + y - .75 - i * .13) < .05) & (y > .3)] = rgb(c)
        rect(im, .12, .88, .16, .21, '2A2D34'); rect(im, .12, .6, .09, .12, '2A2D34')
    elif name == 'poster3':
        im = f('C2352F'); im[(y < .75) & (y > .25) & (np.abs(x - .5) < (.75 - y) * .7)] = rgb('F2E3BF'); disc(im, .72, .8, .08, 'EDBE45'); rect(im, .1, .9, .1, .15, 'F1F1EE')
    elif name == 'poster4':
        im = f('F1F1EE')
        for i in range(6): rect(im, .12, .12 + .12 * ((i * 5) % 6 + 1), .25 + .1 * i, .31 + .1 * i, ('2F5DB0', '4CE0D2')[i % 2])
        rect(im, .12, .88, .9, .95, '16264F'); rect(im, .12, .5, .1, .14, '8B9099')
    elif name == 'clock':
        im = f('F6F4EC'); a = np.arctan2(x - .5, y - .5); d = np.hypot(x - .5, y - .5)
        k = np.abs(((a / 6.283 * 12 + .5) % 1) - .5); im[(d > .37) & (d < .45) & (k < .06)] = rgb('15171C')
        def hand(ang, L, w, c):
            ux, uy = math.sin(ang), math.cos(ang); t = (x - .5) * ux + (y - .5) * uy; s = np.abs((x - .5) * uy - (y - .5) * ux); im[(t > -.05) & (t < L) & (s < w)] = rgb(c)
        hand(-1.05, .24, .022, '15171C'); hand(.95, .36, .015, '15171C'); hand(3.6, .38, .006, 'C2352F'); disc(im, .5, .5, .03, '15171C')
    elif name == 'keys':
        im = f('1C1D20'); kx, ky = (x * 15) % 1, (y * 5) % 1; on = (kx > .12) & (kx < .88) & (ky > .12) & (ky < .88); im[on] = rgb('3A3E47')
        rect(im, .27, .67, .03, .17, '3A3E47'); gl[:] = .35
    elif name == 'terrazzo':
        im = f('CFCBC3'); q = np.random.default_rng(8)
        for i in range(170):
            cx, cy, r = q.random(), q.random(), .006 + .016 * q.random(); disc(im, cx, cy, r, ('A79E90', '8C8F95', 'E9E6DF', 'B8785A', '5E636B')[i % 5])
        gl[:] = .55
    elif name == 'roof':
        r = np.floor(y * 14); xx = x * 10 + (r % 2) * .5; v = np.random.default_rng(5).random(400)[((np.floor(xx) % 10) * 7 + r * 11).astype(int) % 400]
        im = f('4A5463') * (.82 + .3 * v)[..., None]; im[((xx % 1) < .06) | (((y * 14) % 1) < .14)] *= .6
    elif name == 'vending':
        im = f('20242C'); em[:] = .25; cs = ('C2352F', 'EDBE45', '2F5DB0', '3E8F4A', 'E0803A', '4CE0D2', 'E08A8F')
        for r in range(5):
            rect(im, 0, 1, .03 + r * .19, .05 + r * .19, 'B9BEC6')
            for c in range(6): rect(im, .05 + c * .155, .15 + c * .155, .05 + r * .19, .16 + r * .19 + .02 * ((r + c) % 2), cs[(r * 3 + c) % 7])
    elif name == 'notice':
        im = f('BE8F5F') * (.92 + .16 * fbm(n, n, 24, 24, 2, 2))[..., None]
        for x0, y0, w, h, c in ((.06, .5, .2, .4, 'F6F4EC'), (.32, .58, .16, .3, 'EDBE45'), (.54, .48, .18, .42, 'F6F4EC'), (.78, .55, .15, .3, '6F9BE0'), (.1, .1, .16, .3, 'E08A8F'), (.34, .12, .2, .34, 'F6F4EC'), (.62, .1, .28, .28, 'F6F4EC')):
            rect(im, x0, x0 + w, y0, y0 + h, c); rect(im, x0 + .02, x0 + w - .02, y0 + h * .7, y0 + h * .76, '4A4E57'); rect(im, x0 + .02, x0 + w * .7, y0 + h * .5, y0 + h * .55, '8B9099')
            disc(im, x0 + w / 2, y0 + h - .025, .014, 'C2352F')
    elif name == 'map':
        im = f('E8F0F2'); im[fbm(n, n, 4, 4, 21, 3) > .52] = rgb('8DBB7A'); im[np.abs(y - .4 - .1 * np.sin(x * 9)) < .012] = rgb('5FA0C8')
    return np.clip(im, 0, 1), gl, me, em


def save_png(path, arr, colorspace='sRGB'):
    h, w = arr.shape[:2]
    a = np.ones((h, w, 4), np.float32); a[..., :arr.shape[2]] = arr
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=arr.shape[2] == 4)
    im.alpha_mode = 'CHANNEL_PACKED'
    im.colorspace_settings.name = colorspace
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    return im


def write_palette(folder):
    """CampusPalette.png : couleur + brillance (alpha). CampusPaletteMask.png : rouge = métal, vert = émission."""
    col = np.zeros((SIZE, SIZE, 4), np.float32); mask = np.zeros((SIZE, SIZE, 3), np.float32)
    for i, k in enumerate(names):
        c, g, me, em = SWATCHES[k]; r, q = divmod(i, 16)
        s = np.s_[r * 64:(r + 1) * 64, q * 64:(q + 1) * 64]
        col[s][..., :3] = rgb(c); col[s][..., 3] = g; mask[s][..., 0] = me; mask[s][..., 1] = em
    for i, k in enumerate(PATTERNS):
        im, g, me, em = pattern(k); r, q = divmod(i, 8)
        s = np.s_[512 + r * 128:512 + (r + 1) * 128, q * 128:(q + 1) * 128]
        col[s][..., :3] = im; col[s][..., 3] = g; mask[s][..., 0] = me; mask[s][..., 1] = em
    save_png(folder + '/CampusPalette.png', col)
    save_png(folder + '/CampusPaletteMask.png', mask, 'Non-Color')


TEX = None


def material():
    m = bpy.data.materials.get('CampusProps')
    if m: return m
    m = bpy.data.materials.new('CampusProps'); m.use_nodes = True
    t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links
    a = t.nodes.new('ShaderNodeTexImage'); a.image = bpy.data.images.load(TEX + '/CampusPalette.png'); a.image.alpha_mode = 'CHANNEL_PACKED'
    k = t.nodes.new('ShaderNodeTexImage'); k.image = bpy.data.images.load(TEX + '/CampusPaletteMask.png'); k.image.colorspace_settings.name = 'Non-Color'
    v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L.new(a.outputs['Color'], mx.inputs[6]); L.new(v.outputs['Color'], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(a.outputs['Alpha'], inv.inputs[1]); L.new(inv.outputs[0], b.inputs['Roughness'])
    sp = t.nodes.new('ShaderNodeSeparateColor'); L.new(k.outputs['Color'], sp.inputs[0]); L.new(sp.outputs[0], b.inputs['Metallic'])
    L.new(a.outputs['Color'], b.inputs['Emission Color']); L.new(sp.outputs[1], b.inputs['Emission Strength'])
    return m


def export_fbx(ob, folder):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=f'{folder}/{ob.name}.fbx', use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
        global_scale=1, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=True,
        mesh_smooth_type='FACE', use_mesh_modifiers=False, colors_type='LINEAR', bake_anim=False, add_leaf_bones=False, path_mode='STRIP')
