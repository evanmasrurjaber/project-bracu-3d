"""Coarse map of everything solid on and around the campus (2.5 m cells, one bit each). The viewer plans its flights from one place to the
next through the free cells. Run after campus.py, site_ground.py, city.py and one bake (which writes the tree crowns).  -> web/public/data/fly.bin, fly.json"""
import numpy as np, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 2.5; O = np.array([-200., -260., -10.]); N = np.array([160, 208, 44]); occ = np.zeros(N[::-1], bool)
def mark(P):
    c = np.floor((P-O)/S).astype(int); k = ((c >= 0) & (c < N)).all(1); c = c[k]; occ[c[:, 2], c[:, 1], c[:, 0]] = True
def tris(T, h=1.1):
    lo, hi = T.min(1), T.max(1); k = (hi > O).all(1) & (lo < O+N*S).all(1); T = T[k]; e = np.max(np.linalg.norm(T-np.roll(T, 1, 1), axis=2), 1); n = np.clip(np.ceil(e/h), 1, 220).astype(int)
    for m in np.unique(n):
        t = T[n == m]; i, j = np.meshgrid(np.arange(m+1), np.arange(m+1)); q = i+j <= m; u, v = i[q]/m, j[q]/m
        for a in range(0, len(t), max(1, 4_000_000//len(u))): b = t[a:a+max(1, 4_000_000//len(u))]; mark((b[:, None, 0]+(b[:, None, 1]-b[:, None, 0])*u[None, :, None]+(b[:, None, 2]-b[:, None, 0])*v[None, :, None]).reshape(-1, 3))
for f in ('campus.npz', 'ground.npz'):
    d = np.load(R+'/data/'+f)
    for k in d.files:
        if k.startswith('P_') and k[2:] not in ('pipe', 'poolbed', 'lily', 'stalk'): tris(d[k][d['F_'+k[2:]]].astype(float))
d = np.load(R+'/data/city_mesh.npz')
for m in ('n_paper', 'n_tin'): tris(d['P_'+m][d['F_'+m]].astype(float))
tris(d['Pwn'][d['Fwn']].astype(float))
c = np.load(R+'/data/cards.npz')
for k in ('greens', 'crowns'): mark(c[k][:, :3])
D = np.load(R+'/data/city.npz')
for x, y, r in D['trees'][:, :3]:                     # white trees of the city: a ball on a stem
    if abs(x) < 210 and abs(y) < 270: q = np.random.default_rng(1).normal(size=(40, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; mark(q*r*.9+[x, y, r*1.9])
gz = int((0-O[2])/S); occ[:gz] = True; occ[gz, :, :] = False          # below ground is solid; the ground layer itself stays open for eye-level views
for f in ('ground.npz',):                             # but walls, trunks and planters in that layer count
    d = np.load(R+'/data/'+f)
    for k in d.files:
        if k.startswith('P_') and k[2:] in ('concrete', 'brick', 'jali', 'doorred', 'bark', 'annexwall', 'brickred', 'shedwall', 'sheetgrey'): T = d[k][d['F_'+k[2:]]].astype(float); T = T[T[:, :, 2].max(1) > 1.2]; tris(T)
for x0, x1 in ((-44.6, -31.8), (-22., -4.8), (4.9, 22.2)): i0, j0, k0 = np.round((np.array([x0, 5., 0.])-O)/S).astype(int); i1, j1, k1 = np.round((np.array([x1, 48.5, 12.4])-O)/S).astype(int); occ[k0:k1, j0:j1, i0:i1] = True          # closed halls
np.packbits(occ.ravel()).tofile(R+'/web/public/data/fly.bin'); json.dump(dict(n=N.tolist(), o=O.tolist(), s=S), open(R+'/web/public/data/fly.json', 'w')); print('solid cells', int(occ.sum()), 'of', occ.size, os.path.getsize(R+'/web/public/data/fly.bin')//1024, 'kB')
