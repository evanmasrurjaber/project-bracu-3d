"""Small geometry kit: everything is quads/triangles in metres, grouped by material, with hard edges.
Long faces are cut into cells so light baked at the corners stays accurate."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(R, '.tools', 'pylib'))
import numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon, box as sbox

FACES = {'x': (0, 4, 7, 3), 'X': (1, 2, 6, 5), 'y': (0, 1, 5, 4), 'Y': (2, 3, 7, 6), 'z': (0, 3, 2, 1), 'Z': (4, 5, 6, 7)}

class Geo:
    def __init__(s):
        s.Q = {}   # material -> [(k,4,3)] flat quads
        s.S = {}   # material -> [((k,4,3), (k,4,3) normals)] smooth quads
        s.T = {}   # material -> [(k,3,3)] triangles
        s.B = {}   # (material, faces) -> [boxes]

    # ---- boxes
    def box(s, m, x0, y0, z0, x1, y1, z1, f='xXyYzZ'):
        s.B.setdefault((m, f), []).append((min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)))
    def boxes(s, m, A, f='xXyYzZ'):
        s.B.setdefault((m, f), []).extend(map(tuple, np.asarray(A, float)))
    def quad(s, m, a, b, c, d): s.Q.setdefault(m, []).append(np.array([[a, b, c, d]], float))
    def quads(s, m, Q): s.Q.setdefault(m, []).append(np.asarray(Q, float).reshape(-1, 4, 3))
    def tris(s, m, T): s.T.setdefault(m, []).append(np.asarray(T, float).reshape(-1, 3, 3))
    def smooth(s, m, Q, N): s.S.setdefault(m, []).append((np.asarray(Q, float).reshape(-1, 4, 3), np.asarray(N, float).reshape(-1, 4, 3)))

    def hexa(s, m, C, f='xXyYzZ'):
        """Boxes given by 8 corners each (k,8,3), corner order: bottom ring then top ring."""
        C = np.asarray(C, float).reshape(-1, 8, 3); c = C.mean(1); out = []
        for k in f:                                  # make sure every face looks outwards, whatever order the corners came in
            q = C[:, FACES[k]]; n = np.cross(q[:, 2]-q[:, 0], q[:, 3]-q[:, 1]); bad = (n*(q.mean(1)-c)).sum(1) < 0; q = q.copy(); q[bad] = q[bad][:, ::-1]; out.append(q)
        s.quads(m, np.concatenate(out))
    def beam(s, m, A, B, w, h=None, up=(0, 0, 1), f='xXyYzZ'):
        """Rectangular bars from A to B (arrays ok). w across, h along `up`."""
        A = np.atleast_2d(np.asarray(A, float)); B = np.atleast_2d(np.asarray(B, float)); h = w if h is None else h
        d = B-A; d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.broadcast_to(np.asarray(up, float), d.shape).copy()
        par = np.abs((d*up).sum(1)) > .98; up[par] = (0, 1, 0)
        x = np.cross(d, up); x /= np.linalg.norm(x, axis=1, keepdims=True); u = np.cross(x, d)
        x = x*w/2; u = u*h/2
        ring = lambda P: np.stack([P-x-u, P+x-u, P+x+u, P-x+u], 1)
        a, b = ring(A), ring(B); Q = [np.stack([a[:, i], b[:, i], b[:, (i+1) % 4], a[:, (i+1) % 4]], 1) for i in range(4)]
        if 'z' in f: Q.append(a)
        if 'Z' in f: Q.append(b[:, ::-1])
        s.quads(m, np.concatenate(Q))
    def cyl(s, m, x, y, r, z0, z1, n=20, r1=None, cap=False):
        """Upright cylinders/cones (arrays ok), smooth shaded."""
        x, y = np.atleast_1d(x).astype(float), np.atleast_1d(y).astype(float); r1 = r if r1 is None else r1
        a = np.linspace(0, 2*np.pi, n+1); c, q = np.cos(a), np.sin(a); k = len(x); sl = (r-r1)/max(z1-z0, 1e-6)
        P0 = np.stack([x[:, None]+r*c, y[:, None]+r*q, np.full((k, n+1), z0)], -1); P1 = np.stack([x[:, None]+r1*c, y[:, None]+r1*q, np.full((k, n+1), z1)], -1)
        N = np.broadcast_to(np.stack([c, q, np.full(n+1, sl)], -1)/np.hypot(1, sl), P0.shape)
        s.smooth(m, np.stack([P0[:, :-1], P0[:, 1:], P1[:, 1:], P1[:, :-1]], 2), np.stack([N[:, :-1], N[:, 1:], N[:, 1:], N[:, :-1]], 2))
        if cap: s.tris(m, np.stack([np.repeat(np.stack([x, y, np.full(k, z1)], -1)[:, None], n, 1), P1[:, :-1], P1[:, 1:]], 2))
    def strip(s, m, A, B, smooth=True, flip=False):
        """Ribbon between two polylines A (lower) and B (upper), both (n,3)."""
        A, B = np.asarray(A, float), np.asarray(B, float); Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1)
        if flip: Q = Q[:, ::-1]
        if not smooth: return s.quads(m, Q)
        n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 3]-Q[:, 0]); l = np.linalg.norm(n, axis=1); n /= l[:, None]+1e-9
        for k in np.flatnonzero(l < 1e-8): n[k] = n[k-1] if k else n[min(1, len(n)-1)]          # a repeated point has no direction of its own
        a, b = n.copy(), n.copy(); k = (n[1:]*n[:-1]).sum(1) > .55; a[1:][k] += n[:-1][k]; b[:-1][k] += n[1:][k]          # round where the ribbon bends gently, sharp at real corners
        a /= np.linalg.norm(a, axis=1, keepdims=True)+1e-9; b /= np.linalg.norm(b, axis=1, keepdims=True)+1e-9; N = np.stack([a, b, b, a], 1)
        s.smooth(m, Q, N)

    # ---- polygons
    @staticmethod
    def tri2d(p):
        """shapely polygon(s) -> (k,3,2) counter-clockwise triangles"""
        if p.is_empty: return np.zeros((0, 3, 2))
        p = shapely.set_precision(p, 1e-4); parts = [q for q in shapely.get_parts(p) if q.geom_type == 'Polygon' and q.area > 1e-5]
        if not parts: return np.zeros((0, 3, 2))
        t = shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(parts))); t = t[shapely.area(t) > 1e-7]
        if not len(t): return np.zeros((0, 3, 2))
        c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]; a = np.cross(np.c_[c[:, 1]-c[:, 0], np.zeros(len(c))], np.c_[c[:, 2]-c[:, 0], np.zeros(len(c))])[:, 2]
        c[a < 0] = c[a < 0][:, ::-1]; return c
    def flat(s, m, p, z, up=True, cell=None):
        """Horizontal polygon at height z; cell cuts it into squares first so light can vary across it."""
        if p.is_empty: return
        if cell:
            x0, y0, x1, y1 = p.bounds; gx, gy = np.meshgrid(np.arange(np.floor(x0/cell)*cell, x1, cell), np.arange(np.floor(y0/cell)*cell, y1, cell)); shapely.prepare(p)
            b = shapely.box(gx.ravel(), gy.ravel(), gx.ravel()+cell, gy.ravel()+cell); full = shapely.contains_properly(p, b); part = shapely.intersects(p, b) & ~full
            x, y = gx.ravel()[full], gy.ravel()[full]; Z = np.full(len(x), z)
            q = np.stack([np.stack([x, y, Z], -1), np.stack([x+cell, y, Z], -1), np.stack([x+cell, y+cell, Z], -1), np.stack([x, y+cell, Z], -1)], 1)
            if len(q): s.quads(m, q if up else q[:, ::-1])
            r = shapely.get_parts(shapely.get_parts(shapely.intersection(b[part], p))); r = r[(shapely.get_type_id(r) == 3) & (shapely.area(r) > 1e-7)]          # a cut can leave slivers and lines beside the polygons: keep polygons only
            t = Geo.trimany(r)
        else: t = Geo.tri2d(p)
        if len(t): T = np.concatenate([t, np.full((*t.shape[:2], 1), z)], -1); s.tris(m, T if up else T[:, ::-1])
    @staticmethod
    def trimany(r):
        """Many separate polygons -> triangles, each polygon on its own (neighbouring cells are not merged)."""
        r = shapely.set_precision(np.asarray(r), 1e-4); r = shapely.get_parts(r); r = r[(shapely.get_type_id(r) == 3) & (shapely.area(r) > 1e-6)]
        if not len(r): return np.zeros((0, 3, 2))
        t = shapely.get_parts(shapely.constrained_delaunay_triangles(r)); t = t[shapely.area(t) > 1e-7]
        if not len(t): return np.zeros((0, 3, 2))
        c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]; a = (c[:, 1, 0]-c[:, 0, 0])*(c[:, 2, 1]-c[:, 0, 1])-(c[:, 1, 1]-c[:, 0, 1])*(c[:, 2, 0]-c[:, 0, 0]); c[a < 0] = c[a < 0][:, ::-1]; return c
    def drape(s, m, p, zf, cell=1.):
        """Ground that follows a height function zf(x, y), cut into squares so slopes stay smooth."""
        p = p.buffer(0)
        if p.is_empty: return
        x0, y0, x1, y1 = p.bounds; gx, gy = np.meshgrid(np.arange(np.floor(x0/cell)*cell, x1, cell), np.arange(np.floor(y0/cell)*cell, y1, cell)); shapely.prepare(p)
        b = shapely.box(gx.ravel(), gy.ravel(), gx.ravel()+cell, gy.ravel()+cell); b = b[shapely.intersects(p, b)]
        r = shapely.get_parts(shapely.get_parts(shapely.intersection(b, p))); t = Geo.trimany(r[shapely.get_type_id(r) == 3])
        if len(t): s.tris(m, np.concatenate([t, zf(t[..., 0], t[..., 1])[..., None]], -1))
    def prism(s, p, z0, z1, side, top=None, bottom=None, cell=None):
        """Upright extrusion of a polygon (holes ok)."""
        for q in shapely.get_parts(p):
            if q.geom_type != 'Polygon' or q.area < 1e-4: continue
            q = shapely.geometry.polygon.orient(q, 1)
            if side is not None:
                for ring in [q.exterior, *q.interiors]:
                    c = np.array(ring.coords); a, b = c[:-1], c[1:]; e = lambda v, z: np.c_[v, np.full(len(v), z)]
                    s.quads(side, np.stack([e(a, z0), e(b, z0), e(b, z1), e(a, z1)], 1))
            if top is not None: s.flat(top, q, z1, True, cell)
            if bottom is not None: s.flat(bottom, q, z0, False, cell)

    # ---- output
    def build(s, L=3.0, cells=None, fine=None):
        """-> dict material: (P (n,3), N (n,3), F (m,3)). fine = (x0, y0, z0, x1, y1, z1, size, materials): smaller cells inside this box,
        where soft light changes over short distances"""
        cells = cells or {}
        for (m, f), b in s.B.items():
            b = np.array(b, float); x0, y0, z0, x1, y1, z1 = b.T
            C = np.stack([np.stack(t, -1) for t in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))], 1)
            s.Q.setdefault(m, []).append(np.concatenate([C[:, FACES[k]] for k in f]))
        s.B = {}; out = {}
        for m in sorted(set(s.Q) | set(s.S) | set(s.T)):
            P = []; N = []; F = []; o = 0; l = cells.get(m, L)
            def grid(Q, NQ):
                nonlocal o
                a = np.maximum(np.linalg.norm(Q[:, 1]-Q[:, 0], axis=1), np.linalg.norm(Q[:, 2]-Q[:, 3], axis=1)); b = np.maximum(np.linalg.norm(Q[:, 3]-Q[:, 0], axis=1), np.linalg.norm(Q[:, 2]-Q[:, 1], axis=1))
                lq = np.full(len(Q), float(l))
                if fine and m in fine[7]: c_ = Q.mean(1); lq[((c_ > np.array(fine[:3])) & (c_ < np.array(fine[3:6]))).all(1)] = min(l, fine[6])
                na = np.clip(np.ceil(a/lq-1e-3), 1, 200).astype(int); nb = np.clip(np.ceil(b/lq-1e-3), 1, 200).astype(int)
                for u, v in set(zip(na.tolist(), nb.tolist())):
                    k = (na == u) & (nb == v); q = Q[k]; nq = NQ[k]; U, V = np.meshgrid(np.linspace(0, 1, u+1), np.linspace(0, 1, v+1)); U, V = U.ravel()[None, :, None], V.ravel()[None, :, None]
                    lerp = lambda t: (t[:, None, 0]*(1-U)+t[:, None, 1]*U)*(1-V)+(t[:, None, 3]*(1-U)+t[:, None, 2]*U)*V
                    p = lerp(q); n = lerp(nq); n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-12; g = (u+1)*(v+1)
                    i = (np.arange(v)[:, None]*(u+1)+np.arange(u)).ravel(); f = np.concatenate([np.stack([i, i+1, i+u+2], -1), np.stack([i, i+u+2, i+u+1], -1)])
                    P.append(p.reshape(-1, 3)); N.append(n.reshape(-1, 3)); F.append((f[None]+(np.arange(len(q))*g)[:, None, None]).reshape(-1, 3)+o); o += len(q)*g
            if m in s.Q:
                Q = np.concatenate(s.Q[m]); n = np.cross(Q[:, 2]-Q[:, 0], Q[:, 3]-Q[:, 1]); ln = np.linalg.norm(n, axis=1); Q = Q[ln > 1e-7]; n = n[ln > 1e-7]/ln[ln > 1e-7][:, None]
                grid(Q, np.repeat(n[:, None], 4, 1))
            for q, n in s.S.get(m, []): grid(q, n)
            if m in s.T:
                T = np.concatenate(s.T[m]); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); ln = np.linalg.norm(n, axis=1); T = T[ln > 1e-8]; n = n[ln > 1e-8]/ln[ln > 1e-8][:, None]
                P.append(T.reshape(-1, 3)); N.append(np.repeat(n, 3, 0)); F.append(np.arange(len(T)*3).reshape(-1, 3)+o); o += len(T)*3
            if P: out[m] = (np.concatenate(P).astype(np.float32), np.concatenate(N).astype(np.float32), np.concatenate(F).astype(np.uint32))
        return out

def save(path, out, **extra):
    d = {}
    for m, (p, n, f) in out.items(): d['P_'+m] = p; d['N_'+m] = n; d['F_'+m] = f
    np.savez(path, **d, **extra)

def report(out):
    t = 0; v = 0
    for m, (p, n, f) in sorted(out.items(), key=lambda k: -len(k[1][2])): print(f'  {m:10s} {len(p):8d} verts {len(f):8d} tris'); t += len(f); v += len(p)
    print(f'  total      {v:8d} verts {t:8d} tris')
