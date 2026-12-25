"""The white model city around the campus -> data/city_mesh.npz
Rings: A detailed (balconies, shades, tanks), B blocks with parapets and roof rooms, C plain blocks to the horizon.
Every wall vertex carries window coordinates (window column, storey) so the viewer can draw windows without extra geometry."""
import time, json; T0 = time.time()
from geom import *
from shapely import wkt
rng = np.random.default_rng(11)
D = np.load(R+'/data/city.npz'); F = json.load(open(R+'/data/city_flat.json')); bv, bo, H, K = D['bv'].astype(float), D['bo'], D['h'].astype(float), D['kind']
n = len(H); cen = np.array([bv[bo[i]:bo[i+1]].mean(0) for i in range(n)]); dist = np.hypot(cen[:, 0], cen[:, 1]+4)
RA, RB, RL = 175., 460., 460.          # detail ring, baked ring
drop = K == ord('h')
poly = lambda i: bv[bo[i]:bo[i+1]]
WP, WN, WU, WF = [], [], [], []; wo = 0

def walls(Ps, hs, z0=0., cell=None, storey=3.15, win=True, wsp=2.9):
    """Upright walls for many outlines. Adds window coordinates: u counts windows along each wall, v counts storeys (v<0: blank wall)."""
    global wo
    A = np.concatenate(Ps); L = np.array([len(p) for p in Ps]); B = np.concatenate([np.roll(p, -1, 0) for p in Ps]); h = np.repeat(np.asarray(hs, float), L); z0 = np.broadcast_to(z0, len(Ps)) if np.ndim(z0) == 0 else np.asarray(z0); z0 = np.repeat(z0, L)
    d = B-A; l = np.hypot(d[:, 0], d[:, 1]); ok = l > .05; A, B, h, z0, d, l = A[ok], B[ok], h[ok], z0[ok], d[ok], l[ok]
    N = np.c_[d[:, 1]/l, -d[:, 0]/l, np.zeros(len(l))]; cols = np.maximum(0, np.floor((l-.7)/wsp)); cols[(l < 2.4)] = 0; blank = (rng.random(len(l)) < .16) & (l < 14); cols[blank] = 0
    if not win: cols[:] = 0
    na = np.ones(len(l), int) if not cell else np.clip(np.ceil(l/cell), 1, 30).astype(int); nb = np.ones(len(l), int) if not cell else np.clip(np.ceil((h-z0)/cell), 1, 30).astype(int)
    for a, b in set(zip(na.tolist(), nb.tolist())):
        k = (na == a) & (nb == b); m = k.sum(); U, V = np.meshgrid(np.linspace(0, 1, a+1), np.linspace(0, 1, b+1)); U, V = U.ravel(), V.ravel(); g = len(U)
        xy = A[k][:, None]+d[k][:, None]*U[None, :, None]; z = z0[k][:, None]+(h-z0)[k][:, None]*V[None]; P = np.concatenate([xy, z[..., None]], -1)
        c = cols[k][:, None]; uv = np.stack([np.where(c > 0, U[None]*c, -9.), np.broadcast_to((z)/storey, (m, g))], -1)
        i = (np.arange(b)[:, None]*(a+1)+np.arange(a)).ravel(); f = np.concatenate([np.stack([i, i+1, i+a+2], -1), np.stack([i, i+a+2, i+a+1], -1)])
        WP.append(P.reshape(-1, 3)); WN.append(np.repeat(N[k], g, 0)); WU.append(uv.reshape(-1, 2)); WF.append((f[None]+(np.arange(m)*g)[:, None, None]).reshape(-1, 3)+wo); wo += m*g
def tops(Ps, hs, mat, G):
    pg = shapely.polygons([shapely.linearrings(p) for p in Ps]); t, j = shapely.get_parts(shapely.constrained_delaunay_triangles(pg), return_index=True); a = shapely.area(t) > 1e-6; t, j = t[a], j[a]
    c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]; e1, e2 = c[:, 1]-c[:, 0], c[:, 2]-c[:, 0]; neg = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0] < 0; c[neg] = c[neg][:, ::-1]
    G.tris(mat, np.concatenate([c, np.repeat(np.asarray(hs, float)[j][:, None, None], 3, 1)], -1))
def obb(p):
    """Longest-edge box: centre, unit axis u (long), v, half sizes"""
    e = np.roll(p, -1, 0)-p; l = np.hypot(*e.T); u = e[l.argmax()]/l.max(); v = np.array([-u[1], u[0]]); a, b = p@u, p@v; hu, hv = np.ptp(a)/2, np.ptp(b)/2; c = u*(a.min()+hu)+v*(b.min()+hv)
    return (c, u, v, hu, hv) if hu >= hv else (c, v, -u, hv, hu)
def inset(p, d):
    q = Polygon(p).buffer(-d, join_style='mitre'); q = max(q.geoms, key=lambda t: t.area) if q.geom_type == 'MultiPolygon' else q
    return None if q.is_empty or q.area < 4 else np.array(shapely.geometry.polygon.orient(q, 1).exterior.coords)[:-1]
def obox(G, m, c, u, v, hu, hv, z0, z1, f='xXyYZ'):
    if u[0]*v[1]-u[1]*v[0] < 0: v = -v
    q = [c+a*u*hu+b*v*hv for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; G.hexa(m, [[(*p, z0) for p in q]+[(*p, z1) for p in q]], f)

N = Geo(); FAR = Geo()                              # near (baked) and far geometry
near = (dist < RB) & ~drop; A_ = (dist < RA) & ~drop; far = (dist >= RB) & ~drop
# ---------------------------------------------------------------- near ring
sheds = [i for i in np.flatnonzero(near) if K[i] == ord('s')]; blocks = [i for i in np.flatnonzero(near) if K[i] in (ord('b'), ord('y'), ord('t'))]; frames = [i for i in np.flatnonzero(near) if K[i] == ord('u')]
Pw, hw, Pi, hi = [], [], [], []; site = wkt.loads(F['site'])
for i in blocks:
    p = poly(i); h = H[i]; q = inset(p, .2) if h > 6 else None
    if q is None: Pw.append(p); hw.append(h); Pi.append(p); hi.append(h); continue
    par = .95; Pw.append(p); hw.append(h+par); Pi.append(q); hi.append(h)
    rp = Polygon(p, [q]); N.flat('paper', rp, h+par); qa, qb = q, np.roll(q, -1, 0); e = lambda t, z: np.c_[t, np.full(len(t), z)]; N.quads('paper', np.stack([e(qb, h), e(qa, h), e(qa, h+par), e(qb, h+par)], 1))
    c, u, v, hu, hv = obb(p); Q = Polygon(q)
    if h > 7 and hu*hv > 14:                        # stair room, tank, unfinished column stubs, small sheds: what Dhaka roofs look like
        big = K[i] == ord('y'); a, b = (3.0, 2.2) if big else (rng.uniform(1.5, 2.2), rng.uniform(1.8, 2.7)); s1, s2 = rng.choice([-1, 1], 2); o = c+u*s1*max(0, hu-a-rng.uniform(.4, hu*.5+.4))+v*s2*max(0, hv-b-.5)*rng.uniform(.3, 1)
        if big: o = c+u*hu*-.12
        if Q.buffer(.4).contains(Polygon([o+x*u*a+y*v*b for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])):
            z = h+rng.uniform(2.5, 2.9); obox(N, 'paper', o, u, v, a, b, h, z, 'xXyY'); obox(N, 'paper', o, u, v, a+.22, b+.22, z, z+.16, 'xXyYzZ'); obox(N, 'paper', o+v*(-s2)*b, u, v, .45, .03, h, h+2.05, 'xXyYZ')
            if rng.random() < .75: t = o+u*rng.uniform(-.5, .5)*a; N.cyl('paper', t[0], t[1], .62, z+.16, z+1.55, 14, cap=True); N.cyl('paper', t[0], t[1], .2, z+1.55, z+1.68, 10, cap=True)
        if rng.random() < .45:
            m = rng.integers(1, 4); t = c+u*rng.uniform(-.7, .7, m)[:, None]*hu+v*rng.uniform(-.7, .7, m)[:, None]*hv; ok = shapely.contains_xy(Q.buffer(-.8), t[:, 0], t[:, 1])
            if ok.any(): N.cyl('paper', t[ok, 0], t[ok, 1], .55, h, h+1.35, 14, cap=True)
        if rng.random() < .35 and dist[i] < 330:
            for w in q[::1]: d = c-w; d = d/np.hypot(*d); N.beam('paper', (*(w+d*.35), h), (*(w+d*.35), h+rng.uniform(1.3, 2.2)), .26)
        if rng.random() < .3: t = c+u*rng.uniform(-.5, .5)*hu; obox(N, 'paper', t, u, v, 1.1, .8, h, h+rng.uniform(.5, 1.1))
    if A_[i] and h > 7:                             # balconies and window shades on the closest buildings
        P2 = np.roll(p, -1, 0)
        for a, b in zip(p, P2):
            d = b-a; l = np.hypot(*d)
            if l < 2.6: continue
            d /= l; o = np.array([d[1], -d[0]]); m = int((l-.7)//2.9); mid = (a+b)/2+o*2.2
            if any(shapely.contains_xy(Polygon(poly(j)), *mid) for j in np.flatnonzero(np.hypot(*(cen-mid).T) < 22) if j != i): continue
            fl = int(h/3.15); bal = set(rng.choice(m, min(m, 1+int(m > 3)), replace=False).tolist()) if m and rng.random() < .62 else set()
            for w in range(m):
                x = a+d*(w+.5)*l/m
                for f in range(1, fl):
                    z = f*3.15
                    if w in bal:
                        for (c0, h1, h2, z0, z1) in ((x+o*.55, 1.3, .55, z-.12, z+.02), (x+o*1.06, 1.3, .05, z+.02, z+.95), (x-d*1.25+o*.55, .05, .55, z+.02, z+.95), (x+d*1.25+o*.55, .05, .55, z+.02, z+.95)): obox(N, 'paper', c0, d, o, h1, h2, z0, z1, 'xXyYzZ')
                    else: obox(N, 'paper', x+o*.22, d, o, .82, .22, z+2.28, z+2.36, 'xXyYzZ')
c5 = 3.6; walls(Pw, hw, cell=c5); tops(Pi, hi, 'paper', N)
Ps, hs = [], []
for i in sheds:                                     # tin sheds: low pitched roofs
    p = poly(i); h = H[i]; c, u, v, hu, hv = obb(p); Ps.append(p); hs.append(h-.5)
    if len(p) <= 6 and Polygon(p).area > .72*4*hu*hv:
        r = min(1.5, hv*.32); q = lambda a, b, z: (*(c+u*a*(hu+.2)+v*b*(hv+.25)), z); z = h-.55
        for b in (-1, 1): Q = [q(-1, b, z), q(1, b, z), q(1, 0, z+r), q(-1, 0, z+r)]; N.quad('tin', *(Q if b < 0 else Q[::-1])); N.quad('paper', *((Q[::-1] if b < 0 else Q)))
        for a in (-1, 1): t = [q(a*.985, -1, z), q(a*.985, 1, z), q(a*.985, 0, z+r)]; N.tris('paper', [t if a > 0 else t[::-1]])
    else: tops([p], [h-.5], 'tin', N)
walls(Ps, hs, cell=c5, wsp=4.2)
for i in frames:                                    # unfinished concrete frames
    p = poly(i); h = H[i]; q = Polygon(p); c, u, v, hu, hv = obb(p); lv = max(1, round(h/3.2))
    for f in range(1, lv+1): N.prism(q, f*h/lv-.18, f*h/lv, 'paper', 'paper', 'paper')
    g = np.array([(a, b) for a in np.linspace(-.9, .9, max(2, int(hu/2.2))) for b in np.linspace(-.88, .88, max(2, int(hv/2.4)))]); pts = c+g[:, :1]*u*hu+g[:, 1:]*v*hv; pts = pts[shapely.contains_xy(q, pts[:, 0], pts[:, 1])]
    if len(pts): N.beam('paper', np.c_[pts, np.zeros(len(pts))], np.c_[pts, np.full(len(pts), h+1.2)], .32)
i = int(np.argmax(np.where(K == ord('t'), H, 0))); p = poly(i); h = H[i]   # glass tower on DIT Road: strong vertical ribs
for a, b in zip(p, np.roll(p, -1, 0)):
    d = b-a; l = np.hypot(*d); d /= l; o = np.array([d[1], -d[0]]); w = np.linspace(.3, l-.3, max(2, int(l/3.2))); q = a+d*w[:, None]
    for t in q: obox(N, 'paper', t+o*.2, d, o, .35, .2, 4, h+.9)

# ---------------------------------------------------------------- far rings
fi = np.flatnonzero(far); mid = fi[dist[fi] < 1500]; out = fi[dist[fi] >= 1500]
walls([poly(i) for i in mid], H[mid]+.7); tops([poly(i) for i in mid], H[mid]+.7, 'far', FAR)
rr = [i for i in mid if H[i] > 9 and rng.random() < .75]; q = [obb(poly(i)) for i in rr]
for i, (c, u, v, hu, hv) in zip(rr, q): obox(FAR, 'far', c+u*hu*rng.uniform(-.5, .5)+v*hv*rng.uniform(-.4, .4), u, v, min(1.9, hu*.5), min(2.4, hv*.6), H[i]+.5, H[i]+3.4)
nearw = wo
bx = [obb(poly(i)) for i in out]; sq = [np.array([c-u*a-v*b, c+u*a-v*b, c+u*a+v*b, c-u*a+v*b]) for c, u, v, a, b in bx]; walls(sq, H[out]+.5); Q = np.array(sq); FAR.quads('far', np.concatenate([Q, np.repeat((H[out]+.5)[:, None, None], 4, 1)], -1))
print('near', near.sum(), 'detailed', A_.sum(), 'mid', len(mid), 'far', len(out), '%.1fs' % (time.time()-T0), flush=True)

# ---------------------------------------------------------------- ground board with roads cut in, water, campus left out
ok_ = lambda q: shapely.union_all([t for t in shapely.get_parts(shapely.make_valid(q)) if 'Polygon' in t.geom_type])
g = {k: ok_(wkt.loads(F[k])) for k in ('major', 'minor', 'foot', 'water', 'turf')}; site = ok_(site); Z = Geo(); disc = shapely.Point(0, 0).buffer(1500, 48); rim = shapely.Point(0, 0).buffer(3600, 48)
roads = ok_(shapely.set_precision(shapely.union_all([g['major'], g['minor']], grid_size=.01).simplify(.12), .01)); water = ok_(g['water'].simplify(.4)); rd = roads.intersection(disc).difference(water).difference(site); hole = shapely.union_all([rd, water, site])
board = disc.difference(hole); nb = shapely.Point(0, 0).buffer(RL, 24)
DEP = .28
def edge(P, z0, z1, m):                             # small upright faces where the board is cut
    for q in shapely.get_parts(P):
        if q.geom_type != 'Polygon': continue
        for r in [q.exterior, *q.interiors]:
            c = np.array(r.coords); Z.quads(m, np.stack([np.c_[c[1:], np.full(len(c)-1, z0)], np.c_[c[:-1], np.full(len(c)-1, z0)], np.c_[c[:-1], np.full(len(c)-1, z1)], np.c_[c[1:], np.full(len(c)-1, z1)]], 1))
Z.flat('board', board, 0.); Z.flat('road', rd, -DEP); edge(rd.intersection(shapely.Point(0, 0).buffer(900)), -DEP, 0, 'board'); w = water.intersection(rim); Z.flat('lake', w, -1.3); edge(w, -1.3, 0, 'board')
Z.flat('board', rim.difference(disc).difference(w), 0.); maj = g['major'].intersection(rim.difference(disc)).difference(w); Z.flat('road', maj, .06)
g['turf'] = g['turf'].difference(site)
if not g['turf'].is_empty: Z.flat('court', g['turf'], .05)
Z.quad('board', (-9000, -9000, -12.), (9000, -9000, -12.), (9000, 9000, -12.), (-9000, 9000, -12.))          # below the campus ponds and the basement ramps
# lane marks, medians, kerbs on the main roads; flyovers with piers
for P, w in F['lines']:
    L = shapely.LineString(P)
    if L.distance(shapely.Point(0, 0)) > 900: continue
    for o in np.arange(-w/2+3.4, w/2-1.5, 3.4):
        l = L.offset_curve(o)
        for q in shapely.get_parts(l):
            if q.length < 8: continue
            d = np.arange(1, q.length-3, 6.5); a = shapely.get_coordinates(shapely.line_interpolate_point(q, d)); b = shapely.get_coordinates(shapely.line_interpolate_point(q, d+2.4)); v = b-a; v /= np.hypot(*v.T)[:, None]+1e-9; m = np.c_[-v[:, 1], v[:, 0]]*.08; zz = np.full(len(a), -DEP+.012); Z.quads('mark', np.stack([np.c_[a-m, zz], np.c_[b-m, zz], np.c_[b+m, zz], np.c_[a+m, zz]], 1)[:, ::-1] if False else np.stack([np.c_[a+m, zz], np.c_[a-m, zz], np.c_[b-m, zz], np.c_[b+m, zz]], 1))
def archbridge():
    """Second Hatirjheel bridge: three pairs of concrete arches with spans of 53.7, 73 and 40.5 m either side of a four-lane deck,
    ribs leaning in towards each other, thin hangers, cross beams over the crown. Proportions read from photographs."""
    A, B = np.array([-1065.6, -715.5]), np.array([-1200.8, -576.5]); d = (B-A)/np.linalg.norm(B-A); n = np.array([-d[1], d[0]]); c = (A+B)/2; zd = 5.6; P = lambda s, o, z: np.c_[c+np.outer(s, d)+np.outer(np.broadcast_to(o, np.shape(s)), n), np.broadcast_to(z, np.shape(s))]
    s = np.linspace(-97, 97, 40); ramp = zd*np.minimum(1, (97-np.abs(s))/14.+.15)**.7; w = 9.0
    Z.strip('road', P(s, -w, ramp), P(s, w, ramp), flip=False); [Z.strip('paper', P(s, k*w, ramp-1.5), P(s, k*w, ramp+.25), flip=k > 0) for k in (-1, 1)]; [Z.strip('paper', P(s, k*w, ramp-1.5), P(s, k*w, ramp+.25), flip=k < 0) for k in (-1, 1)]; Z.strip('paper', P(s, w, ramp-1.5), P(s, -w, ramp-1.5))
    for k in (-1, 1): Z.beam('paper', P(s[:-1], k*(w-.15), ramp[:-1]+1.05), P(s[1:], k*(w-.15), ramp[1:]+1.05), .09); q = np.arange(-83, 84, 2.); Z.beam('paper', P(q, k*(w-.15), zd), P(q, k*(w-.15), zd+1.05), .07)
    x0 = -83.6
    for span, rise in ((53.74, 11.0), (73.0, 18.5), (40.5, 9.2)):
        u = np.linspace(0, 1, 29); sx = x0+span*u; H = rise+zd-.8; z = .8+H*(1-(2*u-1)**2); off = 10.1-2.1*np.clip((z-zd)/rise, 0, 1)
        for k in (-1, 1):
            Q = P(sx, k*off, z); Z.beam('paper', Q[:-1], Q[1:], 1.25, 1.75); h = np.arange(4, span-3, 4.6)/span; hz = .8+H*(1-(2*h-1)**2); ok = hz > zd+1.5; h, hz = h[ok], hz[ok]; Z.beam('paper', P(x0+span*h, k*9.3, zd), P(x0+span*h, k*(10.1-2.1*(hz-zd)/rise), hz-.7), .13); Z.box('paper', *(np.minimum(*(P([e], k*10.1, 0)[0, :2]+[[-1.5, -1.5], [1.5, 1.5]]))), -DEP, *(np.maximum(*(P([e], k*10.1, 0)[0, :2]+[[-1.5, -1.5], [1.5, 1.5]]))), 2.2) if (e := x0) is not None else None
        v = np.array([.30, .40, .50, .60, .70]); vz = .8+H*(1-(2*v-1)**2); vo = 10.1-2.1*np.clip((vz-zd)/rise, 0, 1); L_, R__ = P(x0+span*v, -vo, vz), P(x0+span*v, vo, vz); Z.beam('paper', L_, R__, .7, .9); Z.beam('paper', L_[:-1], R__[1:], .45, .5); x0 += span
archbridge()
for P, w in F['up']:
    P = np.array(P); L = shapely.LineString(P)
    if np.hypot(*(P.mean(0)-[-1133, -646])) < 40: continue
    if L.length < 12 or L.distance(shapely.Point(0, 0)) > 2400: continue
    m = max(3, int(L.length/4)); s = np.linspace(0, L.length, m); c = shapely.get_coordinates(shapely.line_interpolate_point(L, s)); t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]+1e-9; o = np.c_[-t[:, 1], t[:, 0]]*w/2; top = 6.2 if w > 3.5 else 5.4; ramp = np.minimum(1, np.minimum(s, L.length-s)/min(55., L.length*.35)); z = top*ramp**.8 if w > 3.5 else np.full(m, top)
    l0, r0 = np.c_[c+o, z], np.c_[c-o, z]; dn = [0, 0, -.9]; Z.strip('road', r0, l0, flip=False); Z.strip('paper', l0+dn, l0+[0, 0, .8], flip=True); Z.strip('paper', l0+dn, l0+[0, 0, .8]); Z.strip('paper', r0+dn, r0+[0, 0, .8]); Z.strip('paper', r0+dn, r0+[0, 0, .8], flip=True); Z.strip('paper', l0+dn, r0+dn)
    for j in range(2, m-2, 6): Z.box('paper', c[j, 0]-.6, c[j, 1]-.6, -DEP, c[j, 0]+.6, c[j, 1]+.6, z[j]-.8, 'xXyY') if z[j] > 1.6 else None
# street lamps: both kerbs of the main road, one side of the lanes
SL = []; bt = shapely.STRtree([Polygon(poly(i)) for i in np.flatnonzero(dist < 520)])
def poles(L, off, step, h, arm):
    for q in shapely.get_parts(L.offset_curve(off)):
        if q.length < step: continue
        s = np.arange(step*.4, q.length, step); p = shapely.get_coordinates(shapely.line_interpolate_point(q, s)); f = shapely.get_coordinates(shapely.line_interpolate_point(L, shapely.line_locate_point(L, shapely.points(p)))); d = f-p; d /= np.hypot(*d.T)[:, None]+1e-9
        for a, b in zip(p, d):
            if np.hypot(*a) > 440 or site.buffer(1).contains(shapely.Point(a)) or len(bt.query(shapely.Point(a).buffer(.3), predicate='intersects')): continue
            Z.cyl('pole', a[0], a[1], .085, 0, h, 7, r1=.05); e = a+b*arm; Z.beam('pole', (*a, h-.05), (*e, h+.25), .07); Z.box('pole', e[0]-.28, e[1]-.28, h+.22, e[0]+.28, e[1]+.28, h+.3); SL.append((*e, h+.215, .24, .24, 0, 0, -1, 2.2 if h > 7 else .9))
for P, w in F['lines']: poles(shapely.LineString(P), w/2+.8, 27, 9.0, 2.2)
for k in ('residential', 'living_street', 'tertiary', 'unclassified'):
    for P, w in F.get('mlines', {}).get(k, []): poles(shapely.LineString(P), w/2-.1, 30, 5.6, .9)
np.save(R+'/data/lamps_city.npy', np.array(SL, np.float32)); print('street lamps', len(SL))
outN = N.build(3.6); outF = FAR.build(1e9); outZ = Z.build(1e9)
allm = {**{'n_'+k: v for k, v in outN.items()}, **{'f_'+k: v for k, v in outF.items()}, **{'g_'+k: v for k, v in outZ.items()}}
P, NN, U, Fc = np.concatenate(WP).astype(np.float32), np.concatenate(WN).astype(np.float32), np.concatenate(WU).astype(np.float32), np.concatenate(WF).astype(np.uint32)
nv = sum(len(p) for p in WP); hall = np.concatenate([np.full(len(p), i, np.int32) for i, p in enumerate(WP)])
r = np.hypot(P[:, 0], P[:, 1]+4); fr = r[Fc].min(1) < RL+25; isn = np.zeros(len(P), bool); isn[Fc[fr].ravel()] = True
def sub(mask, keepF): idx = np.cumsum(mask)-1; return P[mask], NN[mask], U[mask], idx[keepF].astype(np.uint32)
a = sub(isn, Fc[fr]); oth = np.zeros(len(P), bool); oth[Fc[~fr].ravel()] = True; b = sub(oth, Fc[~fr])
save(R+'/data/city_mesh.npz', allm, Pwn=a[0], Nwn=a[1], Uwn=a[2], Fwn=a[3], Pwf=b[0], Nwf=b[1], Uwf=b[2], Fwf=b[3])
report(allm); print('walls near %d verts %d tris | far %d verts %d tris | %.1fs' % (len(a[0]), len(a[3]), len(b[0]), len(b[3]), time.time()-T0))
