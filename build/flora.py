"""Turns greenery points into textured leaf cards, and builds the tree shapes (trunks, branches, crowns)."""
from geom import *
TILE = {'vine': (0, 1, 2), 'shrub': (3, 4, 5), 'tree': (6, 7, 8), 'flower': (9, 10), 'hang': (11, 12), 'feather': (13,), 'palm': (14,), 'bamboo': (15,)}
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
            out.append(np.c_[c, right*(s/2)[:, None], up*(s/2)[:, None]*(1.25 if name == 'hang' else 1.55 if name == 'vine' else 1), t, tone, N])
    return np.concatenate(out).astype(np.float32)

def tree(kind, seed):
    """-> (wood Geo, cards (n,14)) for a tree of height 1, crown normals pointing outwards for soft shading."""
    r = np.random.default_rng(seed); W = Geo(); C = []
    def card(p, n, s, tile, up=None):
        n = np.asarray(n, float); n = n/(np.linalg.norm(n)+1e-9); u = r.normal(0, 1, 3) if up is None else np.asarray(up, float); u = u-(u@n)*n; u /= np.linalg.norm(u)+1e-9; q = np.cross(u, n); C.append([*p, *(q*s/2), *(u*s/2), TILE[tile][r.integers(len(TILE[tile]))], r.random(), 0, 0, 0])
    def limb(a, b, ra, rb, n=5, bend=.05, sides=7, fine=1, flare=0.):
        t = np.linspace(0, 1, n)[:, None]; a, b = np.array(a, float), np.array(b, float); p = a+(b-a)*t+np.r_[np.zeros((1, 3)), r.normal(0, bend*np.linalg.norm(b-a), (n-2, 3)), np.zeros((1, 3))]; rad = ra+(rb-ra)*t[:, 0]
        if fine > 1:                                 # a smooth curve through the knots, thicker where it leaves the ground
            k = np.linspace(0, n-1, (n-1)*fine+1); i = np.clip(k.astype(int), 0, n-2); f = (k-i)[:, None]; q = np.r_[p[:1]*2-p[1:2], p, p[-1:]*2-p[-2:-1]]; p0, p1, p2, p3 = q[i], q[i+1], q[i+2], q[i+3]; p = .5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f**2+(3*p1-p0-3*p2+p3)*f**3); rad = (ra+(rb-ra)*k/(n-1))*(1+flare*np.exp(-k/(n-1)*11))
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); x = np.cross(d, [.31, .95, .02]); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x); an = np.linspace(0, 2*np.pi, sides+1)
        ring = p[:, None]+(x[:, None]*np.cos(an)[None, :, None]+y[:, None]*np.sin(an)[None, :, None])*rad[:, None, None]; nn = x[:, None]*np.cos(an)[None, :, None]+y[:, None]*np.sin(an)[None, :, None]
        g = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 4, 3); W.smooth('bark', g(ring), g(nn)); return p
    if kind == 3:                                                    # coconut palm
        top = np.array([.05, .03, .88]); limb((0, 0, 0), top, .021, .013, 9, .012)
        for i in range(24):
            a = i*2.399; e = 1.15-1.75*(i/24); d = np.array([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); L = r.uniform(.27, .33); p = top.copy(); seg = 5; w = .105
            for k in range(seg):
                dd = d+np.array([0, 0, -.42*(k/seg)*1.6]); dd /= np.linalg.norm(dd); q = p+dd*L/seg; side = np.cross(dd, [0, 0, 1]); side /= np.linalg.norm(side)+1e-9
                C.append([*((p+q)/2), *(side*w), *((q-p)/2), 14+(k+.0)*100+seg*1000, r.random(), 0, 0, 0]); p = q                  # tile code: 14 + segment*100 + count*1000
        cc = top
    elif kind == 4:                                                  # bamboo clump
        for i in range(15):
            a = r.uniform(0, 6.28); b = np.array([np.cos(a), np.sin(a), 0])*r.uniform(0, .09); t = b+np.array([np.cos(a)*r.uniform(.05, .28), np.sin(a)*r.uniform(.05, .28), r.uniform(.72, 1.)]); p = limb(b, t, .006, .003, 6, .015)
            for q in p[2:]:
                for _ in range(4): card(q+r.normal(0, .06, 3), r.normal(0, 1, 3)+[0, 0, .5], r.uniform(.17, .27), 'bamboo')
        cc = np.array([0, 0, .45])
    elif kind == 5:                                                  # frangipani: forked bare limbs with rosettes
        def fork(p, d, l, rad, k):
            q = p+d*l; limb(p, q, rad, rad*.75, 4, .03)
            if k == 0:
                for _ in range(5): card(q+r.normal(0, .035, 3), d+r.normal(0, .5, 3), r.uniform(.26, .36), 'shrub')
                return
            for j in range(3 if k > 1 else 2): a = r.uniform(0, 6.28); e = d*.75+np.array([np.cos(a), np.sin(a), .25])*.62; fork(q, e/np.linalg.norm(e), l*.74, rad*.7, k-1)
        fork(np.zeros(3), np.array([0, 0, 1.]), .24, .045, 3); cc = np.array([0, 0, .5])
    else:
        th = {0: .30, 1: .42, 2: .36}[kind]; crown = {0: (.40, .36, .62), 1: (.30, .30, .69), 2: (.50, .24, .74)}[kind]; rx, rz, cz = crown; lean = r.normal(0, .02, 2); fk = np.array([lean[0], lean[1], th]); limb((0, 0, 0), fk, .027 if kind != 1 else .019, .019 if kind != 1 else .014, 5, .028, 10, 3, .75); nb = {0: 9, 1: 6, 2: 8}[kind]; lob = []
        for i in range(nb):
            a = i*2.399+r.uniform(-.3, .3); rr = np.sqrt((i+.6)/nb)*.72; e = np.array([np.cos(a)*rx*rr, np.sin(a)*rx*rr, cz+rz*(.42-.55*rr)+r.uniform(-.05, .08)]); limb(fk-[0, 0, .012], e, .0135, .0045, 6, .05, 7, 2); lob.append((e, r.uniform(.42, .56)*rx if kind != 1 else rx*.6))
            for _ in range(4): w_ = r.normal(0, 1, 3); w_[2] = abs(w_[2])*.7; w_ /= np.linalg.norm(w_); g_ = fk+(e-fk)*r.uniform(.72, 1.); limb(g_, g_+w_*lob[-1][1]*r.uniform(.55, .95), .0042, .0010, 3, .07, 4)          # twigs that carry the leaves
        n = {0: 300, 1: 230, 2: 210}[kind]; cc = np.array([lean[0], lean[1], cz-rz*.25]); tl = 'feather' if kind == 2 else 'tree'
        for i in range(n):
            if kind == 1: d = r.normal(0, 1, 3); d /= np.linalg.norm(d); p = np.array([0, 0, cz])+d*np.array([rx, rx, rz*.86])*r.uniform(.72, 1.)
            else: e, R_ = lob[i % nb]; d = r.normal(0, 1, 3); d[2] = d[2]*.8+.25; d /= np.linalg.norm(d); p = e+d*np.array([R_, R_, R_*(.72 if kind == 0 else .4)])*r.uniform(.55, 1.05)
            card(p, d*.8+r.normal(0, .55, 3)+[0, 0, .35], r.uniform(.15, .23)*(1.25 if kind == 2 else 1), tl)
    C = np.array(C); nn = C[:, :3]-cc; nn[:, 2] += .10; nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-9; C[:, 11:14] = nn
    return W, C.astype(np.float32)
VAR = {0: 3, 1: 2, 2: 2, 3: 2, 4: 2, 5: 1}
def prototypes(): return {(k, v): tree(k, 100*k+v+3) for k, n in VAR.items() for v in range(n)}
def place(TR, seed=9):
    """Tree list (x,y,z,h,kind) -> per tree: proto key, rotation, scale"""
    r = np.random.default_rng(seed); return [((int(k), int(r.integers(VAR[int(k)]))), float(r.uniform(0, 6.283)), (x, y, z, h)) for x, y, z, h, k in TR]
