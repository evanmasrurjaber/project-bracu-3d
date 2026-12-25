"""The roof, rebuilt from drone frames and visitors' photos: lawn, planted bed, terraces on the tower tops, planting boxes with
hanging greenery, stair hoods, round-cornered voids, seating court, running track, pool deck. Levels here: deck 48.65, lawn 50.00;
campus.py lowers everything by 0.25 m to the levels measured in the photos."""
from geom import *
DECK, LAWN, PAR, RT = 48.65, 50.0, 49.80, 51.22
TX = [-54., -27., 0., 27., 54.]; GX = [-40.5, -13.5, 13.5, 40.5]
rbox = lambda x0, y0, x1, y1, r=.9: sbox(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=5)
VOID_N = [rbox(g-6.05, 37.5, g+6.05, 41.5) for g in GX]                                   # stair and light wells beside the lawn
VOID_S = [rbox(-46.3, -16.3, -34.6, -4.3), rbox(-19.6, -8.4, -7.5, -4.2), rbox(7.5, -8.4, 19.0, -4.2)]
OPEN_N = [sbox(g-5.9, 45.3, g+5.9, 52) for g in GX]                                       # the bays are open to the sky at the front
OPEN_S = [sbox(-46.4, -25, -34.6, -20.4), sbox(-18.7, -16, -7.9, -11.2), sbox(7.9, -16, 18.9, -11.2), sbox(34.6, -61, 46.4, -56.6)]
ESC = Polygon([(37.6, 10.6), (39.4, 8.6), (44.0, 8.6), (44.0, 21.4), (39.4, 21.4), (37.6, 19.4)])
POOL = sbox(34.3, -36.6, 46.4, -20.4)
HOODS = [(-27., 1, -1), (0., 1, 1), (27., 1, 1), (-27., -1, -1), (0., -1, 1)]             # tower, side, which way the opening faces
# planting boxes: x0, y0, x1, y1, side that faces out
BOX = [(c-4.65, 36.5, c+4.65, 46.0, 1) for c in TX]+[(-57.3, -21.8, -49.0, -12.6, -1), (-31.65, -22.1, -22.35, -5.3, -1), (-4.65, -12.85, 4.65, -5.3, -1), (22.35, -58.2, 31.65, -49.8, -1), (49.35, -58.2, 58.65, -49.8, -1)]
STRIP = [(22.0, -2.9, 31.7, 6.2), (22.0, 26.5, 31.7, 34.1), (22.3, -47.4, 31.7, -20.4), (22.3, -14.5, 31.7, -5.4), (49.1, -47.4, 58.4, -20.4), (49.1, -14.5, 58.4, 4.0), (49.1, 8.0, 58.4, 31.0)]
ROWS = [-2.4+9*k for k in range(-6, 6)]

def build(G, LEAF, TREES, vines, shrubs, rng, OUT, CAN, lamp):
    # ------------------------------------------------------------ small parts
    def fence(a, b, z=LAWN, h=RT-LAWN, step=.93, m='rail', w=.13):
        """Flat posts and a flat top bar, the railing used everywhere up here."""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); n = max(2, int(round(L/step))+1); u = np.linspace(0, 1, n)[:, None]; p = a+(b-a)*u; t = (b-a)/L; N = np.array([-t[1], t[0]])
        G.beam(m, np.c_[p, np.full(n, z)], np.c_[p, np.full(n, z+h-.05)], w, .045, up=(*N, 0)); G.beam(m, (*a, z+h-.025), (*b, z+h-.025), .14, .05, f='zZ')
    def ring_fins(c, z0, z1, pitch=.2, w=.10, t=.03, m='fin', cap=.14, mid=None):
        """Upright flat fins along a line of points, with a flat cap rail."""
        c = np.asarray(c, float); d = np.linalg.norm(np.diff(c, axis=0), axis=1); s = np.r_[0, np.cumsum(d)]; n = max(2, int(s[-1]/pitch)); q = (np.arange(n)+.5)*s[-1]/n; i = np.clip(np.searchsorted(s, q)-1, 0, len(d)-1); T = (c[i+1]-c[i])/d[i][:, None]; p = c[i]+T*(q-s[i])[:, None]
        G.beam(m, np.c_[p, np.full(n, z0)], np.c_[p, np.full(n, z1-.03)], w, t, up=np.c_[-T[:, 1], T[:, 0], np.zeros(n)])
        if cap: G.beam('rail', np.c_[c[:-1], np.full(len(d), z1)], np.c_[c[1:], np.full(len(d), z1)], cap, .05)
        if mid: G.beam('rail', np.c_[c[:-1], np.full(len(d), mid)], np.c_[c[1:], np.full(len(d), mid)], .04, .04)
    def kerbed(p, z0, z1, w=.2, m='precast'): G.prism(p.difference(p.buffer(-w, join_style='mitre')), z0, z1, m, m)
    def hedge(x0, y0, x1, y1, z, h, dens=34, size=(.22, .40)):
        """Clipped hedge: small leaves over a dark core."""
        G.box('hedge', x0+.12, y0+.12, z, x1-.12, y1-.12, z+h-.1, 'xXyYZ'); a = (x1-x0)*(y1-y0); n = int(a*dens); LEAF.append(np.c_[rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), z+h+rng.uniform(-.10, .05, n), rng.normal(0, .5, n), rng.normal(0, .5, n), np.ones(n), rng.uniform(*size, n), np.full(n, 0)])
        for ax, at, p, q, o in (('x', x0, y0, y1, -1), ('x', x1, y0, y1, 1), ('y', y0, x0, x1, -1), ('y', y1, x0, x1, 1)): face(ax, at, p, q, z, z+h, dens, o, size)
    def face(ax, at, a0, a1, z0, z1, dens, out, size=(.25, .45), depth=.10, kind=0):
        """Even leaf cover on an upright face."""
        n = int(abs(a1-a0)*(z1-z0)*dens); a, z = rng.uniform(a0, a1, n), rng.uniform(z0, z1, n); e = at+out*rng.uniform(-.02, depth, n); j, k = rng.normal(0, .4, n), rng.normal(.15, .35, n); s = rng.uniform(*size, n); o = np.full(n, out*1.); kk = np.full(n, kind)
        LEAF.append(np.c_[e, a, z, o, j, k, s, kk] if ax == 'x' else np.c_[a, e, z, j, o, k, s, kk])
    def drape(ax, at, a0, a1, out, top=LAWN+.10, foot=DECK+.06, dens=62):
        """Greenery hanging over a planting box right down to the paving: a closed green face, thicker at the top, covered with fine leaves."""
        b = sorted((at, at+out*.13)); G.box('hedge', *((b[0], a0+.05, foot, b[1], a1-.05, top-.04) if ax == 'x' else (a0+.05, b[0], foot, a1-.05, b[1], top-.04)), 'xXyYZ')
        n = int(abs(a1-a0)*(top-foot)*dens); a, f = rng.uniform(a0, a1, n), rng.uniform(0, 1, n); z = foot+(top-foot)*f; e = at+out*(.10+rng.uniform(0, .10, n)+.10*f*f+.05*np.sin(a*2.7+z*1.3)); o = np.full(n, out*1.); j, k = rng.normal(0, .38, n), rng.normal(.25, .3, n); s = rng.uniform(.17, .32, n); kk = np.zeros(n)
        LEAF.append(np.c_[e, a, z, o, j, k, s, kk] if ax == 'x' else np.c_[a, e, z, j, o, k, s, kk]); m = int(abs(a1-a0)*16); a = rng.uniform(a0, a1, m); e = at+out*rng.uniform(-.28, .12, m); z = top+rng.uniform(-.02, .14, m); LEAF.append(np.c_[e, a, z, rng.normal(0, .4, m), rng.normal(0, .4, m), np.ones(m), rng.uniform(.2, .36, m), np.zeros(m)] if ax == 'x' else np.c_[a, e, z, rng.normal(0, .4, m), rng.normal(0, .4, m), np.ones(m), rng.uniform(.2, .36, m), np.zeros(m)])
    # ------------------------------------------------------------ lawn
    lawn = sbox(-58.5, -2.95, 22.0, 34.15); G.prism(lawn, DECK-.2, LAWN, 'concrete'); G.flat('turf', sbox(-49.3, -2.75, 21.95, 33.95), LAWN, True, 1.5); G.flat('garden', sbox(-58.35, -2.75, -49.3, 33.95), LAWN-.03, True, 3)
    for b in ((-58.5, 33.95, 22.0, 34.15), (-58.5, -2.95, 22.0, -2.75), (-58.6, -2.95, -58.4, 34.15)): G.box('bench', b[0], b[1], LAWN-.1, b[2], b[3], LAWN+.045, 'xXyYZ')
    fence((-58.32, -2.8), (-58.32, 34.0))
    gaps = {1: [], -1: []}
    for cx, s, d in HOODS: gaps[s].append(sorted((cx-d*1.85, cx-d*4.62)))
    for s, y in ((1, 34.08), (-1, -2.88)):
        x = -58.45
        for a, b in sorted(gaps[s])+[(21.9, None)]:
            fence((x, y), (a, y)); x = b
    fence((22.05, 26.4), (22.05, 34.08)); hedge(-50.7, -1.6, -49.5, 32.9, LAWN-.02, .62)
    n = 900; LEAF.append(np.c_[rng.uniform(-58, -51, n), rng.uniform(-2.4, 33.6, n), LAWN+rng.uniform(.02, .14, n), rng.normal(0, .6, n), rng.normal(0, .6, n), np.ones(n), rng.uniform(.16, .34, n), np.full(n, 1)])
    shrubs(-58.2, -2.4, -56.9, 33.6, LAWN, 2.2, (.4, .8), 1, .35)
    for x, y, h, k in ((-53.6, 1.6, 4.4, 0), (-55.0, 29.8, 3.4, 5), (-56.4, 11.2, 2.6, 5), (-54.6, 19.5, 2.4, 5)): TREES.append((x, y, LAWN-.05, h, k))
    G.box('binb', -49.0, 16.2, LAWN, -48.35, 16.85, LAWN+.72); G.hexa('binb', [[(-49.05, 16.15, LAWN+.72), (-48.3, 16.15, LAWN+.72), (-48.3, 16.9, LAWN+.72), (-49.05, 16.9, LAWN+.72), (-48.95, 16.4, LAWN+.98), (-48.4, 16.4, LAWN+.98), (-48.4, 16.65, LAWN+.98), (-48.95, 16.65, LAWN+.98)]])
    # ------------------------------------------------------------ paving, with all wells and openings cut out
    towers = [sbox(c-4.8, 50, c+4.8, 54.2) for c in TX]+[sbox(c-4.8, -27.2, c+4.8, -23) for c in TX[:2]]+[sbox(-4.8, -18.3, 4.8, -14)]+[sbox(c-4.8, -63.4, c+4.8, -59) for c in TX[3:]]
    stairs = [sbox(min(cx-d*2., cx+d*3.9), min(y0+s*.32, y0+s*3.13), max(cx-d*2., cx+d*3.9), max(y0+s*.32, y0+s*3.13)) for cx, s, d in HOODS for y0 in [36.5 if s > 0 else -5.3]]
    holes = shapely.union_all(VOID_N+VOID_S+OPEN_N+OPEN_S+[ESC, POOL]+stairs); full = shapely.union_all([OUT.buffer(-.3, join_style='mitre')]+towers); deck = full.difference(lawn).difference(holes)
    G.flat('deck', deck, DECK, True, 3); slab = OUT.buffer(-.5, join_style='mitre').difference(shapely.union_all(VOID_N+VOID_S+OPEN_N+OPEN_S+[ESC]+stairs)); G.flat('inner', slab, 47.95, False, 4)
    for v in VOID_N+VOID_S+[ESC]:                       # edges of the floor inside each well
        c = np.array(shapely.geometry.polygon.orient(v, -1).exterior.coords); G.quads('inner', np.stack([np.c_[c[:-1], np.full(len(c)-1, 47.9)], np.c_[c[1:], np.full(len(c)-1, 47.9)], np.c_[c[1:], np.full(len(c)-1, DECK)], np.c_[c[:-1], np.full(len(c)-1, DECK)]], 1))
        kerbed(v.buffer(.16), DECK, DECK+.14, .16); ring_fins(v.buffer(.08).exterior.coords, DECK+.14, DECK+(1.35 if v is ESC else 1.08), mid=DECK+.78)
    edge = OUT.difference(OUT.buffer(-.35, join_style='mitre')).difference(shapely.union_all(OPEN_N+OPEN_S)).difference(shapely.union_all([t.buffer(.2) for t in towers]+[sbox(c+min(k*4.9, k*7.6), y-.6, c+max(k*4.9, k*7.6), y+.6) for c, y in [(c, 50.7) for c in TX]+[(-54., -23.7), (-27., -23.7), (0., -14.7), (27., -59.9), (54., -59.9)] for k in (-1, 1) if abs(c+k*6) < 57 and (c, y, k) != (27., -59.9, -1)])); G.prism(edge, 48.45, PAR, 'concrete', 'concrete')
    for o, s in [(o, 1) for o in OPEN_N]+[(o, -1) for o in OPEN_S]:   # band of pale fins hanging at the back of every bay, returning along both sides
        x0, y0, x1, y1 = o.bounds; yb, yf = (y0, 50.6) if s > 0 else (y1, y1-3.1)
        ring_fins([(x0, yb), (x1, yb)], 46.6, PAR+.12, .2, .12, .035, 'finpale'); G.box('inner', x0, yb-s*.35, 47.6, x1, yb-s*.05, DECK)
        for x in (x0, x1): ring_fins([(x, yb), (x, yf)], 47.7, PAR+.12, .2, .12, .035, 'finpale')
    # wooden seating steps inside the big south-west well
    for i in range(16): G.box('wood', -43.2, -5.0-i*.68, 47.9-i*.24, -36.2, -5.68-i*.68, 48.1-i*.24)
    G.box('inner', -43.2, -5, 43.6, -43.45, -15.9, 48.9); G.box('inner', -36.2, -5, 43.6, -35.95, -15.9, 48.9)
    # ------------------------------------------------------------ tower tops
    split = {(-27., 1), (0., 1), (27., 1), (-27., -1), (27., -1)}; tree = {(-27., -1): (3.6, 1), (27., -1): (3.2, 1), (-54., 1): (1.9, 0), (0., -1): (1.3, 0), (-54., -1): (1.1, 0)}
    for cx, s, yc in [(c, 1, 54.55) for c in TX]+[(-54., -1, -27.55), (-27., -1, -27.55), (0., -1, -18.65), (27., -1, -63.75), (54., -1, -63.75)]:
        F = lambda d: yc-s*d; back = 5.75 if s > 0 else 3.15
        for k in (-1, 1):
            G.box('concrete', cx+k*5.05, F(0), 48.6, cx+k*4.75, F(back), PAR); G.box('concrete', cx+k*4.75, F(0), 48.6, cx+k*4.42, F(.3), PAR)
        G.box('concrete', cx-4.42, F(0), 48.45, cx+4.42, F(.3), DECK+.1); q = np.arange(-4.36, 4.37, .11); G.boxes('rail', np.c_[cx+q-.011, np.full(len(q), min(F(.13), F(.16))), np.full(len(q), DECK+.1), cx+q+.011, np.full(len(q), max(F(.13), F(.16))), np.full(len(q), PAR-.05)], 'xXyY'); G.box('rail', cx-4.42, F(.09), PAR-.06, cx+4.42, F(.2), PAR)
        slabs = [(cx-2.0-1.3, cx-2.0+1.3), (cx+2.1-1.3, cx+2.1+1.3)] if (cx, s) in split else [(cx-3.45, cx+3.6)]
        for a, b in slabs:                              # white cast benches with rounded corners on a recessed foot
            y0, y1 = sorted((F(.87), F(3.37))); p = rbox(a, y0, b, y1, .42); G.prism(p, DECK+.26, DECK+.40, 'bench', 'bench', 'bench'); G.prism(p.buffer(-.28), DECK, DECK+.27, 'precast')
        for px in (-2.0, 2.1):                          # tapered planter with a little tree
            ym = F(2.05); ring = lambda r, z: [(cx+px-r, ym-r, z), (cx+px+r, ym-r, z), (cx+px+r, ym+r, z), (cx+px-r, ym+r, z)]; G.hexa('precast', [ring(.95, DECK+.40)+ring(.76, DECK+1.28)], 'xXyY'); kerbed(sbox(cx+px-.76, ym-.76, cx+px+.76, ym+.76), DECK+1.1, DECK+1.29, .10); G.flat('lawnbox', sbox(cx+px-.67, ym-.67, cx+px+.67, ym+.67), DECK+1.2)
            shrubs(cx+px-.55, ym-.55, cx+px+.55, ym+.55, DECK+1.2, 9, (.2, .36), 1, .16); h, k = tree.get((cx, s), (1.5, 0)); TREES.append((cx+px, ym, DECK+1.15, h*rng.uniform(.92, 1.1), k))
    # ------------------------------------------------------------ planting boxes behind the towers
    for i, (x0, y0, x1, y1, s) in enumerate(BOX):
        p = sbox(x0, y0, x1, y1); hood = next((h for h in HOODS if abs(h[0]-(x0+x1)/2) < 1 and h[1] == s and (h[1] > 0 or y1 > -6)), None); hy = (36.5, 39.95) if s > 0 else (-8.75, -5.3); inside = p.difference(sbox(hood[0]-6 if hood[2] < 0 else hood[0]-2.3, hy[0], hood[0]+2.3 if hood[2] < 0 else hood[0]+6, hy[1])) if hood else p
        G.prism(p.difference(p.buffer(-.22, join_style='mitre')), DECK, LAWN+.02, 'concrete', 'concrete'); G.flat('lawnbox', inside.buffer(-.2, join_style='mitre'), LAWN-.06, True, 2.5); yo, yi = (y1, y0) if s > 0 else (y0, y1)
        fence((x0+.1, yo-s*.12), (x1-.1, yo-s*.12)); [fence((x, yo-s*.12), (x, (yi+s*3.5 if (x-hood[0])*hood[2] > 0 else (34.2 if s > 0 else -3.0)) if hood else yi+s*.12)) for x in (x0+.12, x1-.12)]
        if not hood: fence((x0+.1, yi+s*.12), (x1-.1, yi+s*.12))
        drape('y', yo, x0-.05, x1+.05, s); [drape('x', x, y0+(3.6 if s > 0 and hood else .2), y1-(3.6 if s < 0 and hood else .2), k) for x, k in ((x0, -1), (x1, 1))]
        ya, yb = sorted((yo-s*.4, yo-s*1.5)); shrubs(x0+.4, ya, x1-.4, yb, LAWN, 3.2, (.45, .85), 1, .5); shrubs(x0+.4, min(yi, yo)+.5, x0+1.4, max(yi, yo)-.5, LAWN, 1.5, (.5, .95), 1, .6); shrubs(x1-1.4, min(yi, yo)+.5, x1-.4, max(yi, yo)-.5, LAWN, 1.5, (.5, .95), 1, .6)
        for q in range(2): TREES.append((rng.uniform(x0+1.4, x1-1.4), yo-s*rng.uniform(1.5, 3.4), LAWN-.05, rng.uniform(1.9, 3.0), 5 if rng.random() < .7 else 0))
    # ------------------------------------------------------------ stair hoods: raking concrete wedges beside the lawn
    for cx, s, d in HOODS:
        X = lambda a: cx+d*a; hi, lo = 5.3, -2.3; y0 = 36.5 if s > 0 else -5.3; Y = lambda b: y0+s*b; zt = lambda a: 50.3+(a-lo)*(54.04-50.3)/(hi-lo)
        def prof(a0, a1, b0, b1, zb, dz, m='concrete', f='xXyYzZ'):  # piece under the slope: from zb up to the slope minus dz
            G.hexa(m, [[(X(a), Y(b), zb(a) if callable(zb) else zb) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]+[(X(a), Y(b), zt(a)-dz) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]], f)
        for b in ((0, .32), (3.13, 3.45)): prof(lo, hi, *b, DECK-.1, 0)
        prof(lo, hi, .32, 3.13, lambda a: zt(a)-.36, 0, f='xXzZ'); prof(lo, lo+.3, .32, 3.13, DECK-.1, .36, f='xX')
        for i in range(18): G.box('inner', X(3.9-i*.33), Y(.32), DECK-(i+1)*.17-.2, X(3.9-(i+1)*.33), Y(3.13), DECK-(i+1)*.17)
        for b in (.32, 3.13): G.box('inner', X(3.9), Y(b), 45.0, X(-2.0), Y(b+(.02 if b < 1 else -.02)), DECK)
        o = -.035; q = lambda a, z: (X(a), Y(o), z); P = np.array([q(3.25, DECK+.12), q(.45, DECK+.12), q(.45, 50.80), q(3.25, 52.32)]); G.quad('louvre', *(P if np.cross(P[2]-P[0], P[3]-P[1])[1]*s < 0 else P[::-1]))
        for a in (3.3, 2.35, 1.4, .4): G.box('void' if a in (2.35, 1.4) else 'precast', X(a-.03), Y(-.05), DECK+.12, X(a+.03), Y(.0), min(zt(a)-1.05, 52.35))
        yw = 34.15 if s > 0 else -2.95; a0, a1 = -1.9, -4.65                # landing at lawn level and the short flight down to the paving
        G.box('precast', X(a0), yw, DECK, X(a1), Y(0), LAWN)
        for i in range(8): G.box('precast', X(a0+i*.3), yw, DECK, X(a0+(i+1)*.3), Y(0), LAWN-(i+1)*(LAWN-DECK)/9)
        G.beam('rail', (X(a0-.3), Y(-.12), LAWN+.95), (X(a0+2.5), Y(-.12), DECK+.98), .05); G.beam('rail', [(X(a0-.3), Y(-.12), LAWN), (X(a0+2.5), Y(-.12), DECK)], [(X(a0-.3), Y(-.12), LAWN+.95), (X(a0+2.5), Y(-.12), DECK+.98)], .05)
    # ------------------------------------------------------------ seating court between lawn and escalators
    E = 33.0; R = [sbox(21.95, 6.3, E, 26.3), rbox(23.05, 7.6, E+9, 22.0), rbox(23.85, 8.5, E+9, 21.1), rbox(24.65, 9.4, E+9, 20.2)]; clipx = sbox(0, 0, E, 40)
    for i, z in enumerate((LAWN+.03, 49.55, 49.10)): G.prism(R[i].difference(R[i+1]).intersection(clipx), DECK-.05, z, 'bench' if i == 0 else 'precast', 'precast', None, 2.0)
    for ya, yb in ((11.4, 14.2), (16.9, 19.7)):
        for x, z in ((23.05, 49.79), (23.85, 49.33), (24.65, 48.87)): G.box('precast', x, ya, DECK, x+.38, yb, z)
        ym = (ya+yb)/2; G.beam('rail', (22.95, ym, 51.0), (25.1, ym, 49.68), .06, .10); G.beam('rail', [(22.95, ym, 50), (24.05, ym, 49.1), (25.1, ym, DECK)], [(22.95, ym, 51.), (24.05, ym, 50.32), (25.1, ym, 49.68)], .06, .06)
    fence((22.7, 6.34), (E, 6.34)); fence((22.7, 26.25), (E+.8, 26.25)); G.box('precast', 35.6, 15.4, DECK, 36.5, 16.5, DECK+1.05)
    for x, m in ((36.6, 'binb'), (37.15, 'binr')): G.box(m, x, 7.3, DECK, x+.45, 7.8, DECK+.85); G.box('frame', x-.02, 7.28, DECK+.85, x+.47, 7.82, DECK+.93)
    # ------------------------------------------------------------ planted strips and hedges under the track, pool, lift lobby
    for x0, y0, x1, y1 in STRIP:
        p = sbox(x0, y0, x1, y1); G.prism(p.difference(p.buffer(-.22, join_style='mitre')), DECK, LAWN+.02, 'concrete', 'concrete'); G.flat('garden', p.buffer(-.2), LAWN-.06, True, 3); shrubs(x0+.3, y0+.3, x1-.3, y1-.3, LAWN-.05, 1.9, (.45, .95), 1, .6)
        for x, k in ((x0, -1), (x1, 1)): drape('x', x, y0+.2, y1-.2, k, dens=26); fence((x-k*.12, y0+.1), (x-k*.12, y1-.1))
    for x0, y0, x1, y1 in ((19.75, -48.6, 20.55, -15.3), (60.35, -48.6, 61.15, 8.9)): G.prism(sbox(x0, y0, x1, y1), DECK, DECK+.85, 'concrete', 'garden'); shrubs(x0, y0, x1, y1, DECK+.85, 7, (.4, .8), 0, .45); drape('x', x1 if x0 < 30 else x0, y0, y1, 1 if x0 < 30 else -1, DECK+.95, DECK+.1, 30)
    kerbed(POOL.buffer(.32, join_style='mitre'), 47.9, LAWN-.04, .32, 'concrete'); kerbed(POOL.buffer(.42, join_style='mitre'), LAWN-.04, LAWN+.02, .55, 'bench'); G.flat('pool', POOL, LAWN-.12, True, 2); [G.beam('frame', [(34.5, y, LAWN-.3), (34.0, y, LAWN+.75), (33.75, y, LAWN)], [(34.4, y, LAWN+.75), (33.8, y, LAWN+.75), (33.8, y, LAWN+.75)], .045) for y in (-34.2, -33.7)]
    G.box('precast', 36.9, -18.7, DECK, 44.3, -11.0, 59.95); G.box('deck', 36.9, -18.7, 59.95, 44.3, -11.0, 60.0, 'Z'); G.box('precast', 37.2, -4.8, 56.15, 44.0, -2.0, 59.15)
    for y0, y1 in ((-26.2, -18.7), (-11.0, -5.4)): G.box('precast', 36.0, y0, 55.35, 45.2, y1, 55.7); G.box('track', 31.5, y0, 52.45, 50.2, y1, 52.7); [G.box('concrete', x-.35, y0+.4 if y0 < -20 else y1-1.1, 52.7, x+.35, y0+1.1 if y0 < -20 else y1-.4, 55.35) for x in (37.2, 44.0)]
    for y, o in ((-18.72, -1), (-10.98, 1)): [G.box('frame', x-.75, y, DECK+k, x+.75, y+o*.04, DECK+k+2.2) for x in (38.6, 40.6, 42.6) for k in (0, 52.7-DECK)]
    G.box('pane', 33.4, -46.6, DECK, 47.4, -46.55, DECK+2.6, 'yY'); G.box('concrete', 33.2, -46.9, DECK+2.6, 47.6, -39.2, DECK+2.95); [G.box('frame', x-.05, -46.65, DECK, x+.05, -46.5, DECK+2.6) for x in np.arange(33.4, 47.5, 2.0)]; [G.box('concrete', x-.15, -46.6, DECK, x+.15, -39.4, DECK+2.6) for x in (33.4, 47.4)]; G.box('glass', 33.4, -39.5, DECK, 47.4, -39.4, DECK+2.6, 'yY')
    for x0, y0, x1, y1 in ((-56.2, -11.6, -51.0, -9.0), (33.6, 28.6, 36.2, 34.4)):    # roof lights: glass lids on white louvred boxes
        G.box('finpale', x0, y0, DECK, x1, y1, DECK+.72, 'xXyY'); [G.box('white', x0-.03, y0-.03, DECK+z, x1+.03, y1+.03, DECK+z+.03) for z in np.arange(.1, .7, .12)]; G.box('frame', x0-.08, y0-.08, DECK+.72, x1+.08, y1+.08, DECK+.86); G.box('glass', x0+.1, y0+.1, DECK+.86, x1-.1, y1-.1, DECK+.88, 'Z')
    # ------------------------------------------------------------ raised running track
    def oval(xc, hw, y0, y1, n=44):
        a = np.linspace(0, np.pi, n); ry = min(hw, (y1-y0)/2)*.86; p = np.r_[np.c_[xc+hw*np.cos(a), y1-ry+ry*np.sin(a)], np.c_[xc-hw*np.cos(a), y0+ry-ry*np.sin(a)]]; return np.r_[p, p[:1]]
    A, B = oval(40.8, 17.9, -49.7, 35.9), oval(40.8, 9.45, -44.1, 30.4); ring = Polygon(A).difference(Polygon(B)); G.flat('track', ring, 52.7, True, 2.5); G.flat('steel', ring, 52.05, False, 4)
    for c, f in ((A, False), (B, True)):
        ring_fins(c, 52.02, 55.0, .21, .115, .035, 'fin', .12); q = Polygon(c); G.prism(q.buffer(-.04).difference(q.buffer(-.14)) if not f else q.buffer(.14).difference(q.buffer(.04)), 51.98, 52.86, 'steel', 'steel', 'steel')
    # ------------------------------------------------------------ canopy columns, pads, pedestals, lights, struts
    soil = shapely.union_all([lawn, sbox(21.9, 6.3, 23.05, 26.3)]+[sbox(*b[:4]) for b in BOX]+[sbox(*b) for b in STRIP]); shapely.prepare(soil); cols = []
    for cx in TX:
        for k in (-1, 1):
            x = cx+k*4.5
            for y in ROWS:
                if not (shapely.contains_xy(CAN, x, y) and shapely.contains_xy(OUT, x, y)) or (-49 < x < 22 and 5 < y < 30): continue
                on = shapely.contains_xy(soil, x, y); cols.append((x, y, on))
                if on: G.box('bench', x-.36, y-.36, LAWN, x+.36, y+.36, LAWN+.06, 'xXyYZ')
                else: G.box('concrete', x-.44, y-.44, DECK, x+.44, y+.44, LAWN)
    for x, y, _ in cols: [lamp(x+k*.5, y, 53.10, .10, .10, (k*.12, 0, 1), 1.9) for k in (-1, 1)]          # uplights on every column: at night the whole underside of the solar roof glows
    c = np.array(cols, float); G.cyl('steel', c[:, 0], c[:, 1], .17, LAWN, 56.95, 12); G.cyl('steel', c[:, 0], c[:, 1], .215, 52.62, 52.74, 12)
    for x, y, on in cols:
        G.box('steel', x-.52, y-.03, 52.78, x+.52, y+.03, 52.86); [G.box('void', x+k*.5-.09, y-.13, 52.86, x+k*.5+.09, y+.13, 53.08) for k in (-1, 1)]
        if y > 30 and on: [lamp(x+k*.5, y-.15, 52.95, .10, .08, (0, -.85, -.53), .9) for k in (-1, 1)]
        if -4 < y < 0 and on: [lamp(x+k*.5, y+.15, 52.95, .10, .08, (0, .85, -.53), .9) for k in (-1, 1)]
    for cx, s, yo in [(c_, 1, 42.6) for c_ in TX]+[(-54., -1, -20.4), (-27., -1, -20.4), (27., -1, -56.4), (54., -1, -56.4)]:
        z = LAWN+.05
        for k in (-1, 1): x = cx+k*4.5; yi = yo-s*9; G.beam('steel', [(x, yo, z), (x, yi, z), (x, yo, z)], [(x, yo-s*4.2, 56.65), (x, yi+s*4.2, 56.65), (cx+k*.35, yo, 56.65)], .21, .21)
    return cols
