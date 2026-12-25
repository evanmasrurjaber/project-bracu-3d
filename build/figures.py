"""People (smooth lofted figures) and paper-model trees -> data/pack_figs/*.  Attributes: position, normal, code.
People code = body part (0 skin 1 hair 2 top 3 bottom 4 bag/shoe) + 8 * limb (1/2 legs, 3/4 arms) for walking. Tree code = self-shadow 0..1."""
import numpy as np, os, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); O = R+'/data/pack_figs'; os.makedirs(O, exist_ok=True)
class M:
    def __init__(s): s.P, s.N, s.C, s.F, s.n = [], [], [], [], 0
    def add(s, P, N, F, c): s.P.append(np.asarray(P, np.float32)); s.N.append(np.asarray(N, np.float32)); s.C.append(np.full(len(P), c, np.float32) if np.isscalar(c) else np.asarray(c, np.float32)); s.F.append(np.asarray(F)+s.n); s.n += len(P)
    def loft(s, rings, c, n=9, cap=True):
        """rings: (x, y, z, rx, ry[, tilt x per ring]) from bottom to top"""
        r = np.array(rings, float); k = 2; t = np.linspace(0, len(r)-1, (len(r)-1)*k+1); i = np.arange(len(r)); r = np.stack([np.interp(t, i, r[:, j]) for j in range(5)], 1)   # finer, softened rings
        for _ in range(2): r[1:-1] = (r[:-2]+2*r[1:-1]+r[2:])/4
        a = np.arange(n)/n*2*np.pi; P = np.stack([r[:, None, 0]+r[:, None, 3]*np.cos(a), r[:, None, 1]+r[:, None, 4]*np.sin(a), np.repeat(r[:, None, 2], n, 1)], -1); d = np.gradient(r, axis=0); sl = np.hypot(d[:, 3], d[:, 4])/np.maximum(np.linalg.norm(d[:, :3], axis=1), 1e-5)*np.sign(d[:, 3]+d[:, 4])
        N = np.stack([np.cos(a)[None].repeat(len(r), 0)/r[:, None, 3], np.sin(a)[None].repeat(len(r), 0)/r[:, None, 4], np.zeros((len(r), n))], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); N[..., 2] = -sl[:, None]; N /= np.linalg.norm(N, axis=-1, keepdims=True); F = []
        for u in range(len(r)-1):
            for v in range(n): p, q = u*n+v, u*n+(v+1) % n; F += [(p, q, q+n), (p, q+n, p+n)]
        P, N = P.reshape(-1, 3), N.reshape(-1, 3)
        if cap:
            for e, z in ((0, -1), (len(r)-1, 1)): o = len(P); P = np.r_[P, r[e:e+1, :3]+[[0, 0, z*min(r[e, 3], r[e, 4])*.35]]]; N = np.r_[N, [[0, 0, z]]]; F += [(o, e*n+(v+1) % n, e*n+v) if z < 0 else (o, e*n+v, e*n+(v+1) % n) for v in range(n)]
        s.add(P, N, F, c)
    def ball(s, c, r, code, nu=9, nv=7, keep=None):
        u, v = np.meshgrid(np.arange(nu)/nu*2*np.pi, np.linspace(-np.pi/2, np.pi/2, nv)); D = np.stack([np.cos(v)*np.cos(u), np.cos(v)*np.sin(u), np.sin(v)], -1).reshape(-1, 3); r = np.array(r); P = np.array(c)+D*r; N = D/r; N /= np.linalg.norm(N, axis=1, keepdims=True); F = []
        for j in range(nv-1):
            for i in range(nu):
                p, q = j*nu+i, j*nu+(i+1) % nu
                for t in ((p, q, q+nu), (p, q+nu, p+nu)):
                    m = P[list(t)].mean(0)
                    if keep is None or keep(m): F.append(t)
        s.add(P, N, F, code)
    def save(s, name): P, N, C, F = map(np.concatenate, (s.P, s.N, s.C, s.F)); np.concatenate([P, N, C[:, None]], 1).astype('<f4').tofile(f'{O}/{name}_v.raw'); F.astype('<u2').tofile(f'{O}/{name}_i.raw'); print(name, len(P), 'verts', len(F), 'tris'); return dict(name=name, v=len(P), i=int(F.size))
def head(m, z, hair=True):
    m.loft([(0, 0, z-.17, .052, .050), (.004, 0, z-.09, .050, .048)], 0, 8, False); m.ball((.012, 0, z), (.092, .074, .115), 0, 10, 8); m.ball((.095, 0, z-.012), (.016, .014, .022), 0, 5, 4)
    if hair: m.ball((-.012, 0, z+.026), (.103, .086, .112), 1, 10, 8, lambda p: p[2] > z+.045 or p[0] < -.018 and p[2] > z-.06)
def leg(m, y, k, code=3, bend=0.):
    x = lambda z: -bend*max(0, .48-z)*.5
    m.loft([(x(.07), y, .07, .046, .042), (x(.28)-.012, y, .28, .062, .056), (x(.48), y, .48, .060, .056), (0, y, .68, .080, .074), (0, y*.95, .86, .094, .088)], code+8*k, 8); m.ball((.045+x(0), y*1.05, .040), (.128, .046, .042), 4+8*k, 8, 6)
def arm(m, y, k, z0, top=2, short=True, l=1.):
    s = np.sign(y); e = z0-.285*l; w = z0-.52*l; m.loft([(-.01, y+s*.035, e+.03, .040, .040), (-.005, y+s*.02, z0-.12, .047, .046), (0, y-s*.012, z0, .052, .050)], (top if not short else top)+8*k, 7); m.loft([(.055, y+s*.022, w, .024, .027), (.02, y+s*.040, (w+e)/2, .034, .034), (-.008, y+s*.036, e+.04, .038, .038)], (0 if short else top)+8*k, 7); m.ball((.066, y+s*.018, w-.045), (.026, .018, .055), 0+8*k, 6, 5)
def man(bag=True):
    m = M(); leg(m, .088, 1); leg(m, -.088, 2); m.loft([(0, 0, .80, .112, .160), (0, 0, .92, .112, .158), (0, 0, 1.06, .108, .150), (.008, 0, 1.24, .122, .178), (0, 0, 1.36, .112, .188), (-.006, 0, 1.425, .078, .128), (-.004, 0, 1.462, .052, .056)], 2, 12); arm(m, .205, 3, 1.375); arm(m, -.205, 4, 1.375); head(m, 1.605)
    if bag: m.loft([(-.165, 0, .98, .050, .115), (-.185, 0, 1.03, .075, .140), (-.190, 0, 1.24, .078, .142), (-.170, 0, 1.38, .050, .110)], 4, 10)
    return m
def woman(scarf=True):
    m = M(); leg(m, .075, 1); leg(m, -.075, 2); m.loft([(0, 0, .44, .158, .188), (0, 0, .62, .150, .182), (0, 0, .84, .130, .168), (0, 0, 1.01, .100, .128), (.012, 0, 1.15, .118, .148), (.004, 0, 1.27, .102, .160), (-.004, 0, 1.33, .074, .118), (-.004, 0, 1.365, .050, .054)], 2, 12); arm(m, .176, 3, 1.285, short=False, l=.93); arm(m, -.176, 4, 1.285, short=False, l=.93); head(m, 1.50, not scarf)
    if scarf: m.ball((-.010, 0, 1.512), (.108, .092, .120), 1, 11, 9, lambda p: not (p[0] > .030 and abs(p[1]) < .062 and 1.42 < p[2] < 1.585)); m.loft([(-.02, 0, 1.17, .122, .150), (-.015, 0, 1.29, .118, .150), (-.01, 0, 1.38, .088, .096), (-.012, 0, 1.44, .092, .082)], 1, 10, False)
    else: m.loft([(-.085, 0, 1.14, .030, .062), (-.085, 0, 1.30, .042, .078), (-.066, 0, 1.46, .050, .076)], 1, 8)
    return m
def sitter():
    m = M(); h = .44
    for y, k in ((.09, 0), (-.09, 0)):
        t = np.linspace(0, 1, 7); m.loft([(.40, y, .07, .044, .042), (.41, y, .26, .058, .054), (.40, y, .40, .064, .060)], 3, 8); q = M(); q.loft([(0, 0, 0, .078, .082), (0, 0, .22, .074, .072), (0, 0, .42, .066, .062)], 3, 8); P, N, F = q.P[0], q.N[0], q.F[0]; m.add(np.stack([P[:, 2], P[:, 1]+y, h+.02+P[:, 0]*-1], -1), np.stack([N[:, 2], N[:, 1], -N[:, 0]], -1), F, 3); m.ball((.46, y, .04), (.128, .046, .042), 4, 8, 6)
    m.loft([(0, 0, h-.06, .115, .165), (.0, 0, h+.12, .112, .158), (.02, 0, h+.30, .112, .160), (.045, 0, h+.47, .120, .182), (.05, 0, h+.57, .076, .126), (.052, 0, h+.60, .052, .056)], 2, 12)
    for y in (.2, -.2): s = np.sign(y); m.loft([(.18, y+s*.0, h+.17, .040, .038), (.10, y+s*.03, h+.30, .046, .044), (.045, y-s*.01, h+.51, .052, .050)], 2, 7); m.ball((.24, y*.7, h+.14), (.07, .03, .028), 0, 6, 5)
    q = M(); head(q, 0.); [m.add(p+[.075, 0, h+.745], n, f, c) for p, n, f, c in zip(q.P, q.N, [f-o for f, o in zip(q.F, np.cumsum([0]+[len(p) for p in q.P[:-1]]))], q.C)]; return m
def ico(d):
    t = (1+5**.5)/2; V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]; F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; V = [np.array(v)/np.linalg.norm(v) for v in V]
    for _ in range(d):
        mid = {}; G = []
        def h(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: v = V[a]+V[b]; V.append(v/np.linalg.norm(v)); mid[k] = len(V)-1
            return mid[k]
        for a, b, c in F: x, y, z = h(a, b), h(b, c), h(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)
def tree(seed, lobes=8, d=2):
    r = np.random.default_rng(seed); m = M(); V, F = ico(d); L = []
    for i in range(lobes): a = i*2.399+r.uniform(-.3, .3); q = np.sqrt((i+.4)/lobes); L.append((np.array([np.cos(a)*q*.235, np.sin(a)*q*.235, .70+.16*(1-q*q)-.055*q+r.uniform(-.03, .03)]), r.uniform(.125, .175)*(1.08-.22*q)))
    cc = np.array([0, 0, .64])
    for i, (c, s) in enumerate(L):
        w = 1+.10*np.sin(V[:, 0]*7+i)*np.sin(V[:, 1]*6+2*i)+.08*np.sin(V[:, 2]*9+V[:, 0]*5+i); P = c+V*(s*w)[:, None]*[1, 1, .86]; hid = np.zeros(len(P))
        for j, (k, t) in enumerate(L):
            if j != i: q = np.linalg.norm((P-k)/[1, 1, .86], axis=1)/t; hid = np.maximum(hid, np.clip(1.22-q, 0, 1)/.4)
        keep = [f for f in F if hid[f].min() < .70]; N = V*.72+(P-cc)/np.linalg.norm(P-cc, axis=1, keepdims=True)*.42; N /= np.linalg.norm(N, axis=1, keepdims=True); ao = np.clip(1-hid*.62, .25, 1)*np.clip(.62+.62*(P[:, 2]-.52)/.3, .42, 1); m.add(P, N, keep, ao)
    m.loft([(0, 0, 0, .026, .026), (.004, 0, .25, .018, .018), (0, .004, .60, .012, .012)], .55, 6, False)
    for c, s in L[:5]: m.loft([(0, 0, .40, .010, .010), (*(c*[.5, .5, 1]-[0, 0, .10]), .008, .008), (*c, .005, .005)], .45, 5, False)
    return m
if __name__ == '__main__': json.dump(dict(people=[man().save('man'), man(False).save('man2'), woman().save('woman'), woman(False).save('woman2'), sitter().save('sit')], trees=[tree(4).save('tree0'), tree(9, 7).save('tree1')]), open(O+'/figs.json', 'w'))
