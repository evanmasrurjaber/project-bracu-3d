"""Turns greenery points into textured leaf cards, and grows the trees (trunks, branches, leaf twigs)."""
from geom import *
TILE = {'vine': (0, 1, 2), 'shrub': (3, 4, 5), 'flower': (9, 10), 'hang': (11, 12)}
KIND = {0: 'vine', 1: 'shrub', 2: 'flower', 3: 'hang', 4: 'flower'}

def cards_from_points(L, seed=1):
    """(n,8) greenery points -> cards: centre(3) right(3) up(3) tile tint. Shrubs get three crossed cards, wall climbers one."""
    r = np.random.default_rng(seed); out = []
    for k, name in KIND.items():
        q = L[L[:, 7] == k]
        if not len(q): continue
        for rep in range(3 if name in ('shrub',) else 2 if name == 'flower' else 1):
            m = len(q); N = q[:, 3:6]+r.normal(0, .28 if rep == 0 else .8, (m, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; s = q[:, 6]*(1 if rep == 0 else .92)
            up = np.tile([0., 0, 1], (m, 1)) if name in ('vine', 'hang') else r.normal(0, 1, (m, 3)); up = up-(up*N).sum(1, keepdims=True)*N; up /= np.linalg.norm(up, axis=1, keepdims=True)+1e-9
            if name == 'vine': a = r.normal(0, .22, m)[:, None]; R_ = np.cross(up, N); up = up*np.cos(a)+R_*np.sin(a)
            tone = r.random(m)
            if name in ('vine', 'hang'):                 # whole strands share a tone; soft patches run lighter or drier
                a_ = np.where(np.abs(q[:, 3]) > np.abs(q[:, 4]), q[:, 1], q[:, 0]); h = np.sin(np.floor(a_/.9)*12.9898)*43758.5453; h -= np.floor(h); w_ = .5+.5*np.sin(a_*.55+1.3*np.sin(q[:, 2]*.21))*np.cos(q[:, 2]*.33+a_*.17); tone = np.clip(.45*h+.30*w_+.25*tone, 0, 1)
            right = np.cross(up, N); t = np.array(TILE[name])[r.integers(0, len(TILE[name]), m)]; c = q[:, :3]+(r.normal(0, .16, (m, 3)) if rep else 0)
            right = right*np.where(r.random(m) < .5, -1., 1.)[:, None] if name == 'vine' else right          # half of the patches mirrored, so the same three do not repeat
            out.append(np.c_[c, right*(s/2)[:, None], up*(s/2)[:, None]*(1.25 if name == 'hang' else 1.12 if name == 'vine' else 1), t, tone, N])
    return np.concatenate(out).astype(np.float32)

# ------------------------------------------------------------------ trees
# Every kind is grown, not assembled: a trunk and its main limbs are set as the species does it, then the finer branches grow step by step towards free light
# (points scattered in the foliage masses pull at the nearest wood and disappear when it reaches them). Wood gets as thick as the twigs it feeds, and the leaf
# twigs of the sheet from tree_atlas.py sit on the last branches. Models are made in metres at the usual height of the species and stored at height 1.
# Species after photographs of the campus: young bakul trees with rising limbs at the north entrance, full-grown broad crowns along the boundary, light feathery
# trees in layers on the terraces and at the lake, coconut palms and bamboo at the lake, frangipani in the sunken court and on the roof.
# number in the sheet: (height of the picture in metres, width in metres, droop of the tip, fold along the middle). The viewer bends the cards with the last two
# (web/src/shaders.js, bend_).
SHEET = {'bakul': (0, 1, 2), 'mango': (3, 4, 5), 'feather': (6, 7), 'bamboo': (8, 9), 'palmrow': (10,), 'palmtip': (11,), 'frangi': (12,), 'blossom': (13,), 'ficus': (14,), 'fresh': (15,)}
BARK = dict(brown=0, grey=1, palm=2, cane=3, frangi=4, rachis=5, nut=6, smooth=7)          # looks of the wood (shaders.js, MAT 60)
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9); UPV = np.array([0, 0, 1.])
class Tree:
    def __init__(s, seed, height): s.r = np.random.default_rng(seed); s.H = height; s.V, s.N, s.F, s.L, s.K, s.C, s.o = [], [], [], [], [], [], 0
    # ---- wood
    def tube(s, P, R, sides, bark, s0=0., flare=0., lobes=5):
        """Round wood along a line of points, corners shared. flare: root collar at the foot."""
        P = np.asarray(P, float); R = np.broadcast_to(R, len(P)).astype(float); d = unit(np.gradient(P, axis=0)); a = np.array([.3, .95, .02]) if abs(d[0] @ np.array([.3, .95, .02])) < .9 else np.array([1., 0, 0]); X = []
        for t in d: a = a-(a @ t)*t; a = a/np.linalg.norm(a); X.append(a)
        X = np.array(X); Y = np.cross(d, X); q = np.linspace(0, 2*np.pi, sides, endpoint=False)+s.r.uniform(0, 6.28); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = X[:, None]*np.cos(q)[None, :, None]+Y[:, None]*np.sin(q)[None, :, None]; rr = np.tile(R[:, None], (1, sides))
        if flare: g = np.exp(-np.maximum(P[:, 2:3], 0)/(R[0]*2.6)); rr = rr*(1+flare*g*(1+.42*np.cos(lobes*q+s.r.uniform(0, 6))[None]))
        s.V.append((P[:, None]+n*rr[..., None]).reshape(-1, 3)); s.N.append(n.reshape(-1, 3)); s.L.append(np.repeat(l+s0, sides)); s.K.append(np.full(len(P)*sides, BARK[bark])); i = np.arange(len(P)-1)[:, None]*sides; j = np.arange(sides); k = (j+1) % sides
        A, B, C, D = i+j, i+k, i+sides+k, i+sides+j; s.F.append(np.stack([A, B, C, A, C, D], -1).reshape(-1, 3)+s.o); s.o += len(P)*sides
    def grow(s, P, par, A, step, reach, kill, up=.10, keep=.45, noise=.10, limit=5000, rounds=160):
        """Adds wood to the nodes P (with parents par) until every point of light A is reached."""
        P, par, r = list(map(np.asarray, P)), list(par), s.r; Q = np.array(P, float); dr = np.array([unit(Q[i]-Q[p]) if p >= 0 else UPV for i, p in enumerate(par)]); A = np.asarray(A, float); D = np.linalg.norm(A[:, None]-Q[None], axis=2); near = D.argmin(1); dist = D.min(1); kids = np.bincount([p for p in par if p >= 0], minlength=len(par)).tolist()
        for _ in range(rounds):
            k = dist < reach
            if not k.any() or len(P) > limit: break
            i, inv = np.unique(near[k], return_inverse=True); g = np.zeros((len(i), 3)); np.add.at(g, inv, unit(A[k]-Q[near[k]])); g = unit(g); g = unit(g+keep*dr[i]+up*UPV+r.normal(0, noise, g.shape)); ok = np.array([kids[j] < 3 for j in i]); i, g = i[ok], g[ok]
            if not len(i): break
            new = Q[i]+g*step; a = len(P); P.extend(new); par.extend(i.tolist()); kids.extend([0]*len(i))
            for j in i: kids[j] += 1
            Q = np.concatenate([Q, new]); dr = np.concatenate([dr, g]); D = np.linalg.norm(A[:, None]-new[None], axis=2); m = D.min(1); b = m < dist; near = np.where(b, D.argmin(1)+a, near); dist = np.minimum(dist, m); live = dist > kill; A, near, dist = A[live], near[live], dist[live]
            if not len(A): break
        return Q, np.array(par)
    def wood(s, P, par, base, tip, bark, thin, sag=0., smooth=3, flare=.55, least=.0022):
        """Nodes -> smoothed limbs with thickness. thin: thinner wood is left to the leaf pictures. Returns radius, children, growth direction and twig order."""
        n = len(P); par = np.asarray(par); w = np.zeros(n); leaf = np.ones(n, bool); leaf[par[par >= 0]] = False; w[leaf] = 1
        for i in range(n-1, 0, -1): w[par[i]] += w[i]
        p = np.log(w[0])/np.log(base/tip); R = np.maximum(tip*w**(1/p), least); main = np.full(n, -1); best = np.zeros(n)
        for i in range(1, n):
            if w[i] > best[par[i]]: best[par[i]] = w[i]; main[par[i]] = i
        for _ in range(smooth): Q = P.copy(); k = np.flatnonzero((par >= 0) & (main >= 0)); Q[k] = .5*P[k]+.25*(P[par[k]]+P[main[k]]); P = Q
        if sag: h = np.zeros(n); [h.__setitem__(i, h[par[i]]+np.linalg.norm((P[i]-P[par[i]])[:2])/(1+R[i]*60)) for i in range(1, n)]; P = P-np.c_[np.zeros((n, 2)), sag*h**2]
        L = np.zeros(n); [L.__setitem__(i, L[par[i]]+np.linalg.norm(P[i]-P[par[i]])) for i in range(1, n)]; order = np.zeros(n, int); start = [0]+[i for i in range(1, n) if main[par[i]] != i]
        for i in start:
            c = [i]
            while main[c[-1]] >= 0: c.append(main[c[-1]])
            q = [par[i]]+c if par[i] >= 0 else c
            if R[c[0]] < thin and par[i] >= 0: continue
            q = [j for j in q if R[j] >= thin*.72 or j in q[:2]]; X, rad = P[q].copy(), R[q].copy()
            if par[i] >= 0: rad[0] = min(R[par[i]]*.8, R[c[0]]*1.45)
            if len(q) < 2: continue
            top = rad.max(); sides = 10 if top > .09 else 7 if top > .05 else 5 if top > .024 else 3; skip = 1 if top > .05 or len(q) < 4 else 2 if top > .024 else 4; idx = sorted(set(range(0, len(q), skip)) | {1, len(q)-1}); X, rad = X[idx], rad[idx]
            if par[i] < 0:
                t = X[0]+[0, 0, -.25]; X = np.r_[[t], X]; rad = np.r_[rad[:1], rad]; e = np.array([0, .05, .12, .22, .36, .55]); z = X[:, 2]; k = z > .62; X = np.r_[X[:1], [[np.interp(v, z, X[:, 0]), np.interp(v, z, X[:, 1]), v] for v in e], X[k]]; rad = np.r_[rad[:1], np.interp(e, z, rad), rad[k]]
            s.tube(X, rad, sides, bark, L[par[i]] if par[i] >= 0 else -.25, flare if par[i] < 0 else 0.)
        d = np.array([unit(P[i]-P[par[i]]) if par[i] >= 0 else UPV for i in range(n)]); return P, R, w, main, d
    # ---- leaves
    def spray(s, p, d, size, tile, face=None, tone=.5, out=None, wide=None, roll=.35):
        """One picture of leaves standing on the wood at p, growing along d, its upper side towards face."""
        r = s.r; d = unit(np.asarray(d, float)); f = unit((UPV if face is None else np.asarray(face, float))+r.normal(0, roll, 3)); f = f-(f @ d)*d; f = unit(f); x = np.cross(d, f); t = SHEET[tile]; h = size/2; s.C.append([*(np.asarray(p)+d*h*.96), *(x*h*(1. if wide is None else wide)), *(d*h), t[r.integers(len(t))], tone, *(unit(np.asarray(out, float)) if out is not None else f)])
    def finish(s, R_=.8, gain=1., keepn=False):
        """How deep each picture lies inside the crown (0..9) and its shading direction, then everything at height 1."""
        C = np.array(s.C); c, o = C[:, :3], C[:, 11:14]; look = unit(o*.7+UPV*.6); dk = np.zeros(len(C))
        for a in range(0, len(C), 256): v = c[None]-c[a:a+256, None]; l = np.linalg.norm(v, axis=2)+1e-6; dk[a:a+256] = (np.exp(-(l/R_)**2)*np.maximum(0, np.einsum('ijk,ik->ij', v, look[a:a+256])/l)).sum(1)
        q = np.quantile(dk, .92)+1e-6; dark = np.clip(dk/q*gain, 0, 1)
        if not keepn: C[:, 11:14] = unit(o+s.r.normal(0, .22, o.shape))
        C[:, 9] += 100*np.round(dark*9); C[:, 10] = np.clip(C[:, 10]-.10*dark, .02, .97); C[:, :9] /= s.H; W = tuple(map(np.concatenate, (s.V, s.N, s.F, s.L, s.K))); return dict(P=(W[0]/s.H).astype(np.float32), N=W[1].astype(np.float32), F=W[2].astype(np.uint32), L=(W[3]/s.H).astype(np.float32), K=W[4].astype(np.float32), C=C.astype(np.float32), H=s.H)

def line(a, d, L, n, r, bend=(0, 0, 0), jig=.05):
    """A limb: starts at a along d, bends evenly, wanders a little."""
    P = [np.asarray(a, float)]; d = unit(np.asarray(d, float)); w = np.zeros(3)
    for i in range(n): w = w*.6+r.normal(0, jig, 3); d = unit(d+np.asarray(bend)/n+w*.5); P.append(P[-1]+d*L/n)
    return np.array(P)
def blob(r, c, R, n, hollow=.35):
    d = unit(r.normal(0, 1, (n, 3))); return np.asarray(c)+d*np.asarray(R)*(hollow+(1-hollow)*r.random((n, 1))**.45)
def leaves_on(T, P, par, R, w, main, d, centre, tile, size, step, reach_, tone, lift=.25, side=.75, maxw=2, extra=None, wide=None, upface=.8, pick=1.):
    """Leaf twigs along the last branches: one at every end, others left and right in a spiral, none inside where the wood is thick."""
    r, n = T.r, len(P); ph = r.uniform(0, 6.28, n); order = np.argsort(w); done = np.zeros(n, bool); kids = np.bincount(par[par >= 0], minlength=n); run = np.zeros(n)
    for i in range(1, n): run[i] = run[par[i]]+np.linalg.norm(P[i]-P[par[i]])
    last = np.full(n, -9.); j = 0
    for i in range(1, n):
        last[i] = last[par[i]]
        if w[i] > maxw: continue
        end = kids[i] == 0
        if not end and run[i]-last[i] < step: continue
        if r.random() > pick and not end: continue
        last[i] = run[i]; c = centre(P[i]); o = unit(P[i]-c); j += 1; q = d[i]
        if not end: a = j*2.4; x = unit(np.cross(q, [.31, .95, .2])); y = np.cross(q, x); q = unit(q*(1-side)+(x*np.cos(a)+y*np.sin(a))*side+o*.35)
        g = unit(q+o*.35+UPV*lift+r.normal(0, .16, 3)); tl = tile if isinstance(tile, str) else tile[r.choice(len(tile), p=extra)]
        T.spray(P[i]-g*.02, g, r.uniform(*size)*(1 if end else .92), tl, UPV*upface+o*.7, tone(P[i], i), o*.8+UPV*.25+g*.2, wide)

def bakul(seed, H=5.4, slim=1.):
    """Young broad-leaved tree: a straight stem, limbs that rise steeply in a spiral, foliage in separate tufts at their ends, light between them."""
    T = Tree(seed, H); r = T.r; st = .085*H/5.4; k = H/5.4; tr = line((0, 0, 0), (r.normal(0, .04), r.normal(0, .04), 1), .86*H, int(.86*H/st), r, jig=.022); P = list(tr); par = [-1]+list(range(len(tr)-1)); A, M = [], []; nb = int(r.integers(10, 13)); a0 = r.uniform(0, 6.28)
    for i in range(nb):
        t = i/(nb-1); z = (.31+.50*t+r.uniform(-.02, .02))*H; b = int(z/(.86*H)*(len(tr)-1)); a = a0+i*2.4+r.normal(0, .25); inc = r.uniform(.70, .98)*(1-.42*t); L = (1.55-1.0*t**1.3)*k*slim*r.uniform(.80, 1.15); l = line(tr[b], (np.cos(a)*np.sin(inc), np.sin(a)*np.sin(inc), np.cos(inc)), L, max(3, int(L/st)), r, (0, 0, .35), .05); o = len(P); P.extend(l[1:]); par.extend([b]+list(range(o, o+len(l)-2)))
        for u, s_ in ((1., 1.), (.62, .72)): c = l[int(u*(len(l)-1))]+[0, 0, .10*k]; R_ = r.uniform(.40, .56)*k*s_*(1-.25*t); M.append(c); A.append(blob(r, c, (R_, R_, R_*.72), int(78*s_)))
    M.append(tr[-1]); A.append(blob(r, tr[-1]+[0, 0, .1*k], (.36*k, .36*k, .52*k), 80)); M = np.array(M); Q, par = T.grow(P, par, np.concatenate(A), st, .75*k, .165*k, .06, .4, .12)
    P_, R, w, main, d = T.wood(Q, par, .052*k**1.1, .0030, 'brown', .0036, flare=.45); m_ = r.uniform(-.10, .10, len(M)); near = lambda p: np.argmin(((M-p)**2).sum(1)); axis = lambda p: np.array([np.interp(p[2], tr[:, 2], tr[:, 0]), np.interp(p[2], tr[:, 2], tr[:, 1]), p[2]-.35*k])
    leaves_on(T, P_, par, R, w, main, d, lambda p: M[near(p)]*.6+axis(p)*.4, ('bakul', 'fresh'), (.38*k**.4, .52*k**.4), .125*k, 0, lambda p, i: .42+m_[near(p)]+.16*(p[2]/H-.6)+r.normal(0, .09), maxw=3, extra=(.86, .14)); return T.finish(.55*k)
def mature(seed, H=10., wide=1.):
    """Full-grown shade tree: a stout trunk that divides into a few strong limbs, a broad crown made of many separate masses with shadow between them."""
    T = Tree(seed, H); r = T.r; st = .16; ht = r.uniform(.24, .30)*H; tr = line((0, 0, 0), (r.normal(0, .06), r.normal(0, .06), 1), ht, int(ht/st), r, jig=.03); P = list(tr); par = [-1]+list(range(len(tr)-1)); A, M = [], []; nb = int(r.integers(5, 7)); a0 = r.uniform(0, 6.28)
    for i in range(nb+1):
        a = a0+i*2*np.pi/nb+r.normal(0, .22); inc = r.uniform(.62, .92) if i < nb else .12; L = r.uniform(.40, .48)*H*(1 if i < nb else 1.05)*(1+.12*(wide-1)); b = len(tr)-1-int(r.integers(0, 5))*(i < nb); l = line(tr[b], (np.cos(a)*np.sin(inc), np.sin(a)*np.sin(inc), np.cos(inc)), L, int(L/st), r, (0, 0, .22), .06); o = len(P); P.extend(l[1:]); par.extend([b]+list(range(o, o+len(l)-2))); l[:, :2] = l[0, :2]+(l[:, :2]-l[0, :2])
        e = l[-1]; n_ = 5 if i < nb else 4
        for j in range(n_):
            v = unit(np.array([np.cos(a), np.sin(a), .1])*(1. if i < nb else 0)+r.normal(0, .75, 3)*[1, 1, .55]); R_ = r.uniform(.085, .135)*H; c = (l[int(len(l)*.62)] if j == 0 else e)+v*np.array([1, 1, .62])*r.uniform(.08, .20)*H*(j > 0)*wide; M.append(c); A.append(blob(r, c, (R_, R_, R_*.62), int(100*(R_/1.1)**2)+24, .5))
    M = np.array(M); Q, par = T.grow(P, par, np.concatenate(A), st, 1.9, .34, .05, .35, .13); P_, R, w, main, d = T.wood(Q, par, .0165*H, .0052, 'brown', .0075, flare=.6); m_ = r.uniform(-.13, .13, len(M)); near = lambda p: np.argmin(((M-p)**2).sum(1)); cc = np.array([0, 0, .52*H])
    leaves_on(T, P_, par, R, w, main, d, lambda p: M[near(p)]*.75+cc*.25-[0, 0, .15], ('mango', 'bakul'), (.66, .92), .25, 0, lambda p, i: .40+m_[near(p)]+.22*(p[2]/H-.65)+r.normal(0, .08), lift=.10, maxw=4, extra=(.88, .12)); return T.finish(1.15)
def small(seed, H=2.4):
    """Little tree or tall shrub in the planters: several stems from the ground, dense small leaves."""
    T = Tree(seed, H); r = T.r; st = .055; P = [np.zeros(3)]; par = [-1]; A, M = [], []; n = int(r.integers(3, 5)); a0 = r.uniform(0, 6.28)
    for j in range(4): P.append(P[-1]+[r.normal(0, .004), r.normal(0, .004), st]); par.append(j)
    for i in range(n+1):
        a = a0+i*2*np.pi/n+r.normal(0, .3); inc = r.uniform(.32, .58) if i < n else .05; L = r.uniform(.58, .74)*H*(1.12 if i == n else 1); l = line(P[4], (np.cos(a)*np.sin(inc), np.sin(a)*np.sin(inc), np.cos(inc)), L, int(L/st), r, (0, 0, .15), .06); o = len(P); P.extend(l[1:]); par.extend([4]+list(range(o, o+len(l)-2)))
        for u in (1., .72, .5): c = l[int(u*(len(l)-1))]+r.normal(0, .05, 3); R_ = r.uniform(.17, .27)*H/2.4*(1.15 if u == 1 else .9); M.append(c); A.append(blob(r, c, (R_, R_, R_*.85), 34))
    M = np.array(M); Q, par = T.grow(P, par, np.concatenate(A), st, .5, .105, .08, .4, .12); P_, R, w, main, d = T.wood(Q, par, .030, .0024, 'smooth', .0030, flare=.25); near = lambda p: np.argmin(((M-p)**2).sum(1))
    leaves_on(T, P_, par, R, w, main, d, lambda p: M[near(p)]*.5+np.array([0, 0, .5*H])*.5, ('ficus', 'fresh'), (.26, .36), .10, 0, lambda p, i: .50+.2*(p[2]/H-.6)+r.normal(0, .10), maxw=3, extra=(.72, .28)); return T.finish(.32)
def clipped(seed, H=3.5):
    """Round-clipped tree: a bare stem and a dense ball that is not quite even."""
    T = Tree(seed, H); r = T.r; st = .08; c = np.array([0, 0, .66*H]); R_ = .30*H; tr = line((0, 0, 0), (0, 0, 1), .56*H, int(.56*H/st), r, jig=.02); P = list(tr); par = [-1]+list(range(len(tr)-1)); d_ = unit(r.normal(0, 1, (620, 3))); lump = 1+.07*np.sin(d_[:, 0]*5+1)*np.cos(d_[:, 1]*4+d_[:, 2]*3); Q, par = T.grow(P, par, c+d_*(R_*lump*r.uniform(.72, 1., 620))[:, None], st, 1.2, .13, .05, .5, .10); P_, R, w, main, d = T.wood(Q, par, .040, .0026, 'smooth', .0036, flare=.3)
    leaves_on(T, P_, par, R, w, main, d, lambda p: c, ('ficus',), (.28, .37), .13, 0, lambda p, i: .38+.12*(p[2]/H-.6)+r.normal(0, .07), lift=.0, maxw=3, extra=(1.,)); return T.finish(.35)
def feathery(seed, H=4.2, tiers=5):
    """Slender flame or rain tree: limbs nearly level in layers, forked in a zigzag, every end with an umbrella of twice feathered leaves. Sky between the layers."""
    T = Tree(seed, H); r = T.r; big = H > 6; st = .10 if not big else .16; tr = line((0, 0, 0), (r.normal(0, .08), r.normal(0, .08), 1), .84*H, int(.84*H/st), r, jig=.045); P = list(tr); par = [-1]+list(range(len(tr)-1)); a0 = r.uniform(0, 6.28); ends = []
    def fork(b, a, inc, L, k):
        l = line(P[b], (np.cos(a)*np.sin(inc), np.sin(a)*np.sin(inc), np.cos(inc)), L, max(2, int(L/st)), r, (0, 0, .12), .07); o = len(P); P.extend(l[1:]); par.extend([b]+list(range(o, o+len(l)-2))); e = len(P)-1; v = unit(l[-1]-l[-2])
        if k == 0: ends.append(e); return
        a_ = np.arctan2(v[1], v[0]); s_ = 1 if r.random() < .5 else -1; fork(e, a_+s_*r.uniform(.30, .60), r.uniform(1.12, 1.45), L*r.uniform(.60, .82), k-1); fork(e, a_-s_*r.uniform(.55, .95), r.uniform(1.10, 1.42), L*r.uniform(.42, .66), k-1)
        if r.random() < .45: fork(o+max(0, (len(l)-2)//2), a_+s_*r.uniform(.7, 1.1), r.uniform(1.05, 1.35), L*r.uniform(.35, .55), 0)
    i = 0
    for t in range(tiers):
        f = t/(tiers-1); z = (.42+.42*f)*H; m = int(r.integers(2, 4)) if not big else int(r.integers(3, 5))
        for _ in range(m): b = min(len(tr)-1, int((z+r.uniform(-.03, .03)*H)/(.84*H)*(len(tr)-1))); fork(b, a0+i*2.4+r.normal(0, .3), r.uniform(.95, 1.25)*(1-.25*f), (.21-.10*f)*H*r.uniform(.8, 1.2), 2 if big or f < .6 else 1); i += 1
    ends.append(len(tr)-1); Q, par = np.array(P), np.array(par); o_ = np.argsort(np.argsort([0]*len(par), kind='stable')); P_, R, w, main, d = T.wood(Q, par, .0105*H if not big else .0115*H, .0044, 'grey', .003, sag=.02, smooth=2, flare=.35)
    for e in ends:
        c, v = P_[e], d[e]; n = int(r.integers(7, 11)); a = r.uniform(0, 6.28); tone = .50+r.uniform(-.12, .12)+.12*(c[2]/H-.7); hz = unit(np.r_[v[:2], 0]+1e-6)
        for j in range(n):
            q = a+j*2.4; el = .62-.95*j/n; g = unit(np.array([np.cos(q)*np.cos(el), np.sin(q)*np.cos(el), np.sin(el)])+hz*.42); at = c-v*(.018*j); L = r.uniform(.40, .56)*(1.12 if big else 1)*(1-.18*(j == 0)); T.spray(at, g, L, 'feather', UPV, tone+r.normal(0, .06), UPV*.75+g*.45, .54, .22)
    return T.finish(.55, .9)
def palm(seed, H=11.):
    """Coconut palm: a leaning grey trunk with leaf scars, thick at the foot; about 26 leaves of 4 to 5 m with a strong axis, young ones upright, old ones hanging."""
    T = Tree(seed, H); r = T.r; a = r.uniform(0, 6.28); lean = r.uniform(.05, .13); n = 26; t = np.linspace(0, 1, n); ht = H-2.3*min(1, H/9); X = np.c_[np.cos(a)*lean*ht*(1.5*t-.5*t**2), np.sin(a)*lean*ht*(1.5*t-.5*t**2), ht*t]+np.c_[.05*np.sin(t*5+a), .05*np.cos(t*4), 0*t]*t[:, None]; X[0, 2] = -.2; rad = .115+.10*np.exp(-t*ht/.45)+.018*(1-t); T.tube(X, rad, 14, 'palm', -.2); top = X[-1]; ax = unit(X[-1]-X[-3]); T.tube(np.array([top, top+ax*.28, top+ax*.62]), [.125, .145, .05], 10, 'rachis'); nf = int(r.integers(24, 28)); F_ = min(1.12, .62+H/24)
    for i in range(nf):
        f = i/(nf-1); q = i*2.39996+r.normal(0, .10); el = 1.36-2.05*f**1.05+r.normal(0, .06); L = r.uniform(4.1, 4.9)*F_*(1-.30*(f < .10)); m = 12; e_ = el; p = top+ax*(.50-.42*f); hz = np.array([np.cos(q), np.sin(q), 0]); tw = r.normal(0, .25); pts, dr = [p], []; sag = (1.25+.35*f)*r.uniform(.85, 1.15); wd = r.normal(0, .12)
        for k in range(m): e_ = max(-1.45, el-sag*((k+.5)/m)**1.6); h_ = unit(hz+np.array([-hz[1], hz[0], 0])*wd*k/m); v = h_*np.cos(e_)+UPV*np.sin(e_); dr.append(v); pts.append(pts[-1]+v*L/m)
        pts = np.array(pts); dr = np.array(dr); T.tube(pts[:-1], np.linspace(.030, .0055, m)*F_, 4, 'rachis'); old = f > .82; tone = .46-.10*f+r.normal(0, .05)+(.46 if old and r.random() < .30 else 0); side0 = unit(np.cross(dr[0], UPV))*np.cos(tw)+UPV*np.sin(tw)*.2
        for k in range(2, m-1):
            v = dr[k]; sd = unit(side0-(side0 @ v)*v); nn = np.cross(sd, v); nn = nn if nn[2] > 0 else -nn; u = (k-1.5)/(m-2.5); wl = .78*F_*np.sin(np.pi*min(1, .30+.58*u))**.7*(1 if k > 2 else .72); dih = .18-.75*f*(.6+.4*u)+r.normal(0, .08)
            for s_ in (-1, 1): w = unit(sd*s_*np.cos(dih)+nn*np.sin(dih)); c = (pts[k]+pts[k+1])/2; T.C.append([*(c+w*wl/2), *(v*L/m*.535), *(w*wl/2), 10, np.clip(tone+r.normal(0, .035), .02, .97), *unit(nn*.8+w*.35+UPV*.2)])
        k = m-1; v = dr[k]; sd = unit(side0-(side0 @ v)*v); nn = np.cross(sd, v); nn = nn if nn[2] > 0 else -nn; hL = .86*F_; T.C.append([*(pts[k]+v*hL*.5), *(sd*.36*F_), *(v*hL*.5), 11, np.clip(tone, .02, .97), *unit(nn+UPV*.3)])
    for i in range(int(r.integers(5, 10))): q = r.uniform(0, 6.28); c = top+ax*r.uniform(-.12, .10)+np.array([np.cos(q), np.sin(q), 0])*r.uniform(.20, .30)-UPV*r.uniform(0, .18); u = np.linspace(-1, 1, 6); T.tube(c+np.c_[u*0, u*0, u*.125], .105*np.sqrt(np.maximum(1-u**2, .02)), 7, 'nut')
    return T.finish(.9, .85, True)
def bamboo(seed, H=5.):
    """Clump of canes that stand close together at the foot, lean apart and bow over at the top; side twigs from half height up, heavy with drooping leaves."""
    T = Tree(seed, H); r = T.r; n = int(r.integers(19, 24)); g_ = 2.39996
    for i in range(n):
        a = i*g_+r.normal(0, .3); rr = .36*np.sqrt((i+.5)/n); b = np.array([np.cos(a)*rr, np.sin(a)*rr, -.12]); L = H*r.uniform(.80, 1.14); out = np.array([np.cos(a), np.sin(a), 0]); m = 15; e = r.uniform(.03, .16)+.10*rr/.36; bow = r.uniform(.75, 1.45); P = [b]
        for k in range(m): q = e+bow*((k+.5)/m)**2.6; v = out*np.sin(q)+UPV*np.cos(q); P.append(P[-1]+v*L/m)
        P = np.array(P); T.tube(P, np.r_[np.linspace(.019, .012, 9), np.linspace(.0105, .0022, 7)]*r.uniform(.8, 1.15), 5, 'cane', -.12); d = unit(np.gradient(P, axis=0)); l = np.linspace(0, 1, m+1); tone = .50+r.uniform(-.16, .16); u = r.uniform(.30, .42); j = 0
        while u < 1.0:
            p = np.array([np.interp(u, l, P[:, c]) for c in range(3)]); v = np.array([np.interp(u, l, d[:, c]) for c in range(3)]); q = j*2.4+a; x = unit(np.cross(v, [.3, .9, .1])); y = np.cross(v, x); w = unit((x*np.cos(q)+y*np.sin(q))*.8+out*.35+UPV*.18*(1-u)); bl = r.uniform(.18, .44)*(1-.45*u)*H/5; e_ = p+w*bl-UPV*bl*.16
            if u < .92: T.tube(np.array([p, p+w*bl*.55, e_]), [.0040, .0028, .0016], 3, 'cane')
            for s_ in range(2 if u < .92 else 1): gg = unit(w*(.55 if u < .92 else 0)+v*(.2 if u < .92 else 1.)+r.normal(0, .30, 3)-UPV*(.42 if s_ == 0 else .15)); T.spray(e_ if s_ == 0 else p+w*bl*.5, gg, r.uniform(.44, .62), 'bamboo', UPV*.7+out*.5, tone+.12*(u-.6)+r.normal(0, .07), out*.55+UPV*.45+w*.35, .88, .45)
            u += r.uniform(.040, .062); j += 1
    return T.finish(.6)
def frangipani(seed, H=2.8):
    """Frangipani: thick grey arms that fork again and again like a candlestick, blunt ends with a wheel of long leaves and white flowers."""
    T = Tree(seed, H); r = T.r; ends = []
    def arm(p, d, L, R, k, s0):
        l = line(p, d, L, 4, r, (0, 0, .42), .045); T.tube(l, np.linspace(R, R*.84, 5), 8 if R > .025 else 6, 'frangi', s0, .18 if s0 == 0 else 0); e, v = l[-1], unit(l[-1]-l[-2])
        if k == 0: T.tube(np.array([e, e+v*.012, e+v*.03]), [R*.84, R*.9, R*.45], 6, 'frangi', s0+L); ends.append((e+v*.02, v)); return
        n = 3 if r.random() < .55 or k == 4 else 2; a = r.uniform(0, 6.28); x = unit(np.cross(v, [.31, .95, .1])); y = np.cross(v, x)
        for j in range(n): q = a+j*2*np.pi/n+r.normal(0, .18); op = r.uniform(.62, .92); arm(e-v*R*.5, unit(v*np.cos(op)+(x*np.cos(q)+y*np.sin(q))*np.sin(op)+UPV*.10), L*r.uniform(.62, .84), max(.0125, R*(.80 if n == 2 else .74)), k-1, s0+L)
    arm(np.array([0, 0, -.06]), np.array([r.normal(0, .08), r.normal(0, .08), 1]), .23*H, .058, 4, 0.)
    top = max(e[2] for e, _ in ends)
    for e, v in ends:
        a = r.uniform(0, 6.28); x = unit(np.cross(v, [.31, .95, .1])); y = np.cross(v, x); tone = .5+r.uniform(-.14, .14); n = int(r.integers(4, 6))
        if r.random() < .22: n = 2
        for j in range(n): q = a+j*2*np.pi/n+r.normal(0, .2); w = x*np.cos(q)+y*np.sin(q); el = r.uniform(.25, .75) if j % 2 else r.uniform(-.05, .35); g = unit(w*np.cos(el)+v*np.sin(el)); T.spray(e, g, r.uniform(.28, .37), 'frangi', v*.9+UPV*.3, tone+r.normal(0, .05), v*.5+g*.5+UPV*.3, 1.12, .15)
        if r.random() < .55: T.spray(e+v*.02, unit(v+r.normal(0, .22, 3)+UPV*.3), r.uniform(.17, .23), 'blossom', None, .6, v+UPV, None, .9)
    T.H = max(H*.8, top+.12); return T.finish(.35, .8)
# which model for which kind and height (metres): the leaves keep their real size, so a small tree is another model than a tall one
MODELS = {0: [(3.2, [(small, 11), (small, 23)]), (7.6, [(bakul, 31), (bakul, 47), (bakul, 59), (bakul, 67)]), (99, [(mature, 71), (mature, 83), (mature, 97)])], 1: [(99, [(clipped, 101)])], 2: [(6., [(feathery, 113), (feathery, 127), (feathery, 131)]), (99, [(feathery, 139, dict(H=8., tiers=6)), (feathery, 149, dict(H=8.4, tiers=6))])],
    3: [(8., [(palm, 151, dict(H=7.2)), (palm, 157, dict(H=7.6))]), (99, [(palm, 163, dict(H=11.5)), (palm, 173, dict(H=12.4)), (palm, 179, dict(H=11.))])], 4: [(99, [(bamboo, 181), (bamboo, 191), (bamboo, 193)])], 5: [(99, [(frangipani, 197), (frangipani, 199), (frangipani, 211)])]}
def _all():
    for kind, L in MODELS.items():
        v = 0
        for top, ms in L:
            for m in ms: yield (kind, v), top, m; v += 1
_P = {}
def prototypes():
    """(kind, number) -> model at height 1: wood P N F, L length along the limb, K kind of bark; C leaf cards (n,14): middle, right, up, tile+100*depth, tone, shading direction."""
    if not _P: _P.update({k: m[0](m[1], **(m[2] if len(m) > 2 else {})) for k, _, m in _all()})
    return _P
def place(TR, seed=9):
    """Tree list (x,y,z,h,kind) -> per tree: model, turn, place and height"""
    r = np.random.default_rng(seed); out = []; last = {}
    for x, y, z, h, k in TR:
        L = MODELS[int(k)]; n0 = 0
        for top, ms in L:
            if h <= top: break
            n0 += len(ms)
        v = int(r.integers(len(ms))); q = (int(k), n0)
        if len(ms) > 1 and last.get(q) == v: v = (v+1) % len(ms)          # neighbours in the list are neighbours in the garden: never twice the same one after another
        last[q] = v; out.append(((int(k), n0+v), float(r.uniform(0, 6.283)), (x, y, z, h)))
    return out
