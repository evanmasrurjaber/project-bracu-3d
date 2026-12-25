"""Plants built leaf by leaf for the gardens that people walk through: water canna (Thalia), umbrella papyrus, heliconia and
canna with orange flowers, white ginger, giant bird of paradise fans. Leaves are single sheets that the viewer draws from both sides."""
import numpy as np

class Garden:
    def __init__(s, G, seed=21): s.G, s.r, s.Q = G, np.random.default_rng(seed), {}
    def _add(s, m, q): s.Q.setdefault(m, []).append(q)
    def flush(s):
        for m, L in s.Q.items():
            q = np.concatenate(L); n = np.cross(q[:, 2]-q[:, 0], q[:, 3]-q[:, 1]); q[n[:, 2] < 0] = q[n[:, 2] < 0][:, ::-1]; s.G.quads(m, q)
        s.Q = {}
    def blade(s, m, base, d, side, L, W, droop, seg=5, shape='paddle', fold=True):
        """One leaf: starts at base, runs along d, widens and bends down. All inputs are arrays of k leaves."""
        k = len(base); t = np.linspace(0, 1, seg+1); w = dict(paddle=lambda t: np.sin(np.pi*np.clip(t*.92+.06, 0, 1))**.62, sword=lambda t: (1-t)**.8*(.55+.45*np.minimum(1, t*6)), strap=lambda t: (1-.75*t**2))[shape](t); w[-1] *= .12
        d = d/np.linalg.norm(d, axis=1, keepdims=True); side = side/np.linalg.norm(side, axis=1, keepdims=True); L, W, droop = [np.broadcast_to(v, k).astype(float) for v in (L, W, droop)]
        P = base[:, None]+d[:, None]*(L[:, None]*t)[..., None]; P[..., 2] -= droop[:, None]*L[:, None]*t**2; o = side[:, None]*(W[:, None]*w/2)[..., None]; up = np.cross(side, d); mid = P-up[:, None]*(W[:, None]*w*.16)[..., None]*np.sign(up[:, None, 2:3]+1e-6)
        A, B = P-o, P+o
        for a, b in ((A, mid), (mid, B)) if fold else ((A, B),): s._add(m, np.stack([a[:, :-1], b[:, :-1], b[:, 1:], a[:, 1:]], 2).reshape(-1, 4, 3))
    def stems(s, m, a, b, w):
        """Thin three-sided stalks."""
        d = b-a; x = np.cross(d, [0.31, .95, .02]); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x); y /= np.linalg.norm(y, axis=1, keepdims=True); R = [x*np.cos(q)+y*np.sin(q) for q in (0, 2.094, 4.189)]
        for i in range(3): p, q = R[i]*w/2, R[(i+1) % 3]*w/2; s.G.quads(m, np.stack([a+q, a+p, b+p*.6, b+q*.6], 1)[:, ::-1])
    def thalia(s, x, y, z, n=11, h=1.9, spread=.42, big=False):
        """Water canna: long bare stalks from the water, one big paddle leaf each, held up and outwards."""
        r = s.r; a = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)); base = np.c_[x+np.cos(a)*q*spread*.55, y+np.sin(a)*q*spread*.55, np.full(n, z-.25)]; H = h*r.uniform(.55, 1.05, n); out = np.c_[np.cos(a), np.sin(a), np.zeros(n)]; top = base+out*(H*r.uniform(.12, .38, n))[:, None]; top[:, 2] = z+H*.72
        s.stems('stalk', base, top, .028); d = out*r.uniform(.35, 1.0, n)[:, None]+[0, 0, 1.]*1; d[:, 2] = r.uniform(.35, 1.15, n); side = np.cross(d, [0, 0, 1.])+r.normal(0, .25, (n, 3)); s.blade('leafbright', top, d, side, *((r.uniform(.46, .68, n), r.uniform(.19, .27, n)) if big else (r.uniform(.46, .70, n)*h/1.9*1.1, r.uniform(.19, .28, n)*h/1.9*1.1)), r.uniform(.05, .35, n), 5)
    def papyrus(s, x, y, z, n=11, h=1.35, spread=.55, rays=12, fine=False):
        """Umbrella papyrus: every stalk carries a wheel of narrow arching leaves."""
        r = s.r; a = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)); base = np.c_[x+np.cos(a)*q*spread, y+np.sin(a)*q*spread, np.full(n, z-.1)]; H = h*r.uniform(.6, 1.1, n); top = base+np.c_[np.cos(a)*H*.16, np.sin(a)*H*.16, H]; s.stems('stalk', base, top, .012)
        b = (np.arange(rays)*2*np.pi/rays)[None]+r.uniform(0, 1, (n, 1)); d = np.stack([np.cos(b), np.sin(b), r.uniform(.05, .45, b.shape)], -1).reshape(-1, 3); k = len(d); side = np.cross(d, [0, 0, 1.]); s.blade('leafdark', np.repeat(top, rays, 0), d, side, r.uniform(.33, .47, k) if fine else r.uniform(.26, .38, k)*h/1.35, .019 if fine else .021, r.uniform(.45, 1.0, k), 4 if fine else 2, 'sword', False)
    def dwarf(s, x, y, z, n=9, h=.62):
        """Dwarf papyrus: a dense tuft of fine stalks, each with a small round head of short needles."""
        r = s.r; a = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)); base = np.c_[x+np.cos(a)*q*.16, y+np.sin(a)*q*.16, np.full(n, z)]; H = h*r.uniform(.6, 1.15, n); top = base+np.c_[np.cos(a)*H*.22, np.sin(a)*H*.22, H]; o = np.c_[-np.sin(a), np.cos(a), np.zeros(n)]*.006
        s._add('leafbright', np.stack([base-o, base+o, top+o, top-o], 1)); m = 7; b = r.uniform(0, 6.283, (n, m)); d = np.stack([np.cos(b), np.sin(b), r.uniform(-.3, 1.0, b.shape)], -1); t = np.repeat(top[:, None], m, 1); e = np.stack([-np.sin(b), np.cos(b), np.zeros_like(b)], -1)*.007; L = r.uniform(.07, .13, (n, m, 1)); s._add('leafbright', np.stack([t-e, t+e, t+d*L+e*.3, t+d*L-e*.3], 2).reshape(-1, 4, 3))
    def clump(s, x, y, z, n=12, h=1.1, spread=.38, m='leafbright', flower=None, fl=2, lean=.55, wide=.15):
        """Canna, heliconia, ginger: stacked upright leaves, flowers above them."""
        r = s.r; a = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)); base = np.c_[x+np.cos(a)*q*spread, y+np.sin(a)*q*spread, z+h*r.uniform(.02, .48, n)]; e = a+r.normal(0, .5, n); d = np.c_[np.cos(e)*lean, np.sin(e)*lean, np.ones(n)]+r.normal(0, .12, (n, 3)); s.blade(m, base, d, np.cross(d, [0, 0, 1.]), h*r.uniform(.42, .66, n), h*wide*r.uniform(.8, 1.25, n), r.uniform(.05, .4, n), 3 if h > .5 else 2)
        k = max(3, n//3); c = base[:k].copy(); c[:, 2] = z; s.stems('stalk', c, base[:k]+[0, 0, h*.3], .022)
        if flower and fl:
            c = np.c_[x+r.normal(0, spread*.5, fl), y+r.normal(0, spread*.5, fl), z+h*r.uniform(.9, 1.12, fl)]; s.stems('stalk', c-[0, 0, h*.5], c, .014); f = 4; b = r.uniform(0, 6.28, (fl, f)); d = np.stack([np.cos(b), np.sin(b), r.uniform(.5, 1.5, b.shape)], -1).reshape(-1, 3); s.blade(flower, np.repeat(c, f, 0), d, np.cross(d, [0, 0, 1.]), .13, .06, .1, 2, fold=False)
    def fan(s, x, y, z, n=11, h=3.4, face=0.):
        """Giant bird of paradise: big torn paddles in one flat fan."""
        r = s.r; f = np.array([np.cos(face), np.sin(face), 0]); a = np.linspace(-1.05, 1.05, n)+r.normal(0, .06, n); d = f*np.sin(a)[:, None]+np.array([0, 0, 1.])*np.cos(a)[:, None]+r.normal(0, .05, (n, 3)); L = h*r.uniform(.42, .56, n); base = np.tile([x, y, z], (n, 1))+r.normal(0, .06, (n, 3))*[1, 1, 0]; top = base+d*L[:, None]; s.stems('stalk', base, top, .06)
        side = np.cross(d, np.cross(f, [0, 0, 1.]))+r.normal(0, .4, (n, 3)); s.blade('leafbright', top, d*[1, 1, .8], side, h*r.uniform(.38, .50, n), h*r.uniform(.12, .16, n), r.uniform(.15, .5, n), 7)
    def along(s, kind, line, step, jitter=.3, z=0., **kw):
        """Repeats a plant along a shapely line."""
        import shapely
        d = np.arange(step*.4, line.length, step)
        for p in shapely.get_coordinates(shapely.line_interpolate_point(line, d)): getattr(s, kind)(p[0]+s.r.normal(0, jitter), p[1]+s.r.normal(0, jitter), z, **{k: (v() if callable(v) else v) for k, v in kw.items()})
    def fill(s, kind, poly, per_m2, z=0., **kw):
        import shapely
        if poly.is_empty: return
        a, b, c, d = poly.bounds; n = int((c-a)*(d-b)*per_m2); x, y = s.r.uniform(a, c, n), s.r.uniform(b, d, n); k = shapely.contains_xy(poly, x, y)
        for i, j in zip(x[k], y[k]): getattr(s, kind)(i, j, z, **{q: (v() if callable(v) else v) for q, v in kw.items()})
