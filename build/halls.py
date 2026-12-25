"""The big halls between the towers, seen through the open fronts from outside: floors and garden levels, galleries with slatted
fronts, zigzag stairs, seating steps, ribbed ceilings with fans, the open decks of the two middle bays and, in the widest bay, the
lift core, the round stair and the escalators. Sizes from the architects' sections and the fourth-storey plan, checked against
photographs from inside and outside (docs/MEASUREMENTS.md, "Halls between the towers"). campus.py calls build() before the roof."""
from geom import *
FL = [13.92, 18.44, 22.84, 26.43, 30.01, 33.60, 37.19, 40.80, 44.40]; RF = 47.70          # floors, underside of the roof slab
C = [-40.5, -13.5, 13.5, 40.5]; YS = [-23.7, -14.7, -14.7, -59.9]; YN = 50.7                # middle of each bay, its south and north front
E, W = 5.95, 8.40                                 # edge of the galleries and wall of the rooms, measured from the middle of the bay
GRID = np.arange(-54., 46., 9.)                   # column lines, a main beam on each
RIBS = (-5.6, -4.0, -2.4, -.8, .8, 2.4, 4.0, 5.6)
DEEP = 20.45                                      # how far the hanging theatres reach in from the front
S0, S1 = 13.8, 22.6                               # the stair shaft of bays A, B and C lies between these two slab edges
CORE = (-3.8, 3.8, -19.4, 1.9)                    # bay D: lift core
WELL_S, WELL_N = (-2.95, 2.95, -44.7, -30.8), (-3.24, 3.24, 14., 29.4)                       # bay D: openings in the 22.84 floor above the escalators
DINE = (-43.9, -5.2), (-28.4, -5.2)               # bay D: open dining rooms beside the hall floor, west and east
DECK = shapely.union_all([sbox(-21.9, -14.5, -12., -2.2), sbox(-21.9, -2.2, 19.9, 4.9), sbox(12.6, -14.5, 19.55, -2.2)]).difference(sbox(-4.9, -2.3, 5.05, -.45))   # open decks at 13.92 and 18.44


def build(G, lamp, shrubs, TREES):
    # ================================================================ small parts
    def look(m, q, d):
        """Quads turned so that they look towards d."""
        q = np.asarray(q, float).reshape(-1, 4, 3); n = np.cross(q[:, 2]-q[:, 0], q[:, 3]-q[:, 1]); q = q.copy(); b = n@np.asarray(d, float) < 0; q[b] = q[b][:, ::-1]; G.quads(m, q)
    def face(m, c, x, sx, y0, y1, z0, z1): G.box(m, c+sx*x, y0, z0, c+sx*(x+.02), y1, z1, 'x' if sx > 0 else 'X')                    # upright, along the hall, looking to its middle
    def across(m, x0, x1, y, s, z0, z1): G.box(m, x0, y, z0, x1, y-s*.02, z1, 'Y' if s > 0 else 'y')                                    # upright, across the hall, looking to s
    def top(x0, x1, y0, y1, z, m='hallfloor'): G.box(m, x0, y0, z-.01, x1, y1, z, 'Z')
    def under(x0, x1, y0, y1, z, m='hallceil'): G.box(m, x0, y0, z, x1, y1, z+.01, 'z')
    def slats(p, z, lo=-1.10, hi=1.25):
        """Screen of upright slats along a line of points, looking to the left of the way. The viewer draws the single slats."""
        p = np.asarray(p, float); a, b = p[:-1], p[1:]; e = lambda v, h: np.c_[v, np.full(len(v), h)]; G.quads('slats', np.stack([e(b, z+lo), e(a, z+lo), e(a, z+hi), e(b, z+hi)], 1))
    def wall(m, x0, x1, y, zb, zt, f='xXzZyY'):
        """Wall along Y whose foot and top follow broken lines."""
        y, zb, zt = map(lambda v: np.asarray(v, float), (y, zb, zt)); p = lambda x, i, z: np.c_[np.full(len(i), x), y[i], z[i]]; i, j = np.arange(len(y)-1), np.arange(1, len(y))
        for x, d, k in ((x0, -1, 'x'), (x1, 1, 'X')):
            if k in f: look(m, np.stack([p(x, i, zb), p(x, j, zb), p(x, j, zt), p(x, i, zt)], 1), (d, 0, 0))
        for z, d, k in ((zb, -1, 'z'), (zt, 1, 'Z')):
            if k in f: look(m, np.stack([p(x0, i, z), p(x1, i, z), p(x1, j, z), p(x0, j, z)], 1), (0, 0, d))
        up = 1 if y[-1] > y[0] else -1
        for q, d in ((0, -up), (-1, up)):
            if 'y' in f: look(m, [[(x0, y[q], zb[q]), (x1, y[q], zb[q]), (x1, y[q], zt[q]), (x0, y[q], zt[q])]], (0, d, 0))
    def fan(x, y, z):
        """Ceiling fan with five long blades."""
        G.box('steelgrey', x-.03, y-.03, z, x+.03, y+.03, z+1.5, 'xXyY'); G.cyl('steelgrey', x, y, .17, z-.10, z+.10, 8); a = np.arange(5)*2*np.pi/5+x*1.7+y*.9; d, n = np.c_[np.cos(a), np.sin(a)], np.c_[-np.sin(a), np.cos(a)]
        P = [np.c_[np.array([x, y])+d*r+n*w, np.full(5, z+h)] for r, w, h in ((.2, -.09, .02), (2.4, -.12, .0), (2.4, .12, .05), (.2, .09, .05))]; q = np.stack(P, 1); G.quads('steelgrey', q); G.quads('steelgrey', q[:, ::-1]-[0, 0, .015])
    def ceiling(c, y0, y1, z, ends=(1, 1), fans=True, x=E):
        """Main beams on the column lines and white ribs along the hall under a slab whose underside is at z."""
        b = ([(y0, y0+.5)] if ends[0] else [])+[(g-.25, g+.25) for g in GRID if y0+1.3 < g < y1-1.3]+([(y1-.5, y1)] if ends[1] else [])
        for u, v in b: G.box('plaster', c-x, u, z-1., c+x, v, z, 'yYz')
        e = [y0]+[q for p in b for q in p]+[y1]
        for u, v in zip(e[::2], e[1::2]):
            if v-u < .3: continue
            G.boxes('plaster', [(c+r-.175, u, z-.48, c+r+.175, v, z) for r in RIBS if abs(r)+.2 < x], 'xXz')
            if fans and v-u > 5.5: fan(c, (u+v)/2, z-1.65)
    def slab(c, i, y0, y1, ends=(1, 1), floor=True, soffit=True, fans=True):
        """Floor between the galleries, with its beams. ends: which ends are free edges."""
        z = FL[i]
        if floor: top(c-E, c+E, y0, y1, z)
        if soffit:
            under(c-E, c+E, y0, y1, z-.30); ceiling(c, y0, y1, z-.30, ends, fans)
            for q, y, s in ((ends[0], y0, -1), (ends[1], y1, 1)):
                if q: across('plaster', c-E, c+E, y, s, z-.30, z)
    def gallery(c, i, y0, y1, runs):
        """Galleries on both sides: tiled floor, plaster edge, dark ceiling hung lower behind it, slats in front along `runs`."""
        z = FL[i]
        for sx in (-1, 1):
            a, b = sorted((c+sx*E, c+sx*W)); m = c+sx*6.3; top(a, b, y0, y1, z); face('plaster', c, E, sx, y0, y1, z-.48, z); under(*sorted((c+sx*E, m)), y0, y1, z-.48); face('hallceil', c, 6.3, sx, y0, y1, z-1.08, z-.48); under(*sorted((m, c+sx*W)), y0, y1, z-1.08)
            for y, s in ((y0, -1), (y1, 1)): across('plaster', a, b, y, s, z-1.08, z)
            for u, v in runs: slats([(c+sx*(E-.06), v), (c+sx*(E-.06), u)] if sx < 0 else [(c+sx*(E-.06), u), (c+sx*(E-.06), v)], z)
    def row(x0, x1, y, s, z): slats([(x0, y+s*.06), (x1, y+s*.06)][::s], z)                                                          # slats across the hall, looking to s
    def edge(c, i, y, s, gaps, solid=False):
        """Free end of a slab: slats (or a closed plaster parapet) between the gaps, looking to s. gaps: (from, to) seen from the middle."""
        q = [-E]+[v for g in gaps for v in g]+[E]; z = FL[i]
        for u, v in zip(q[::2], q[1::2]):
            if v-u < .15: continue
            if solid: G.box('plaster', c+u, y-s*.01, z-.02, c+v, y-s*.15, z+1.30, 'xXyYZ')
            else: row(c+u, c+v, y, s, z)
    def flight(c, i, d, xs):
        """Two flights of twelve steps with a landing from floor i to the next, going up towards d, between closed parapets."""
        z0, r, t, yf = FL[i], (FL[i+1]-FL[i])/24, 3.7/11, 13.5 if d > 0 else 22.9; y = lambda s: yf+d*np.asarray(s, float); s = np.r_[np.arange(12)*t, 5.4+np.arange(12)*t]; z = z0+r*np.arange(1, 24); B = [(min(y(s[j]), y(s[j+1])), z[j]-r, max(y(s[j]), y(s[j+1])), z[j]) for j in range(23)]
        q = np.array([0., 3.7, 5.4, 9.1]); zs = z0+r/t*(np.minimum(q, 3.7)+np.maximum(q-5.4, 0))-.32
        for xa, xb in xs:
            G.boxes('plaster', [(c+xa, a, u, c+xb, b, v) for a, u, b, v in B], 'Z'+('y' if d > 0 else 'Y')); wall('plaster', c+xa, c+xb, y(q), zs, zs+.1, 'z')
            for xo, xi in ((xa-.14, xa), (xb, xb+.14)): wall('plaster', c+xo, c+xi, y(q), zs, zs+.32+1.17)
            n = (xa+xb)/2; w = xb-xa
            for lx in ((n,) if w < 2.5 else (n-w/4, n+w/4)):
                for a, b, za, zb in ((q[0], q[1], zs[0], zs[1]), (q[2], q[3], zs[2], zs[3])):
                    for f in (.22, .52, .82):
                        if i > 2 or za > z0 or f > .3: lamp(c+lx, float(y(a+(b-a)*f)), za+(zb-za)*f-.13, .55, .03, k=.45)
    def rooms(c, y0, y1, floors, sides=(-1, 1)):
        for i in floors: [face('hallwall', c, W, sx, y0, y1, FL[i], FL[i+1]-1.08 if i < 8 else RF) for sx in sides]
    def strips(c, y0, y1, floors, k=.5):
        """Light strips in the ceilings of the galleries."""
        for i in floors:
            for sx in (-1, 1):
                for y in np.arange(np.ceil((y0+2-4.5)/9)*9+4.5, y1-1, 9.): lamp(c+sx*7.35, y, (FL[i+1]-1.08 if i < 8 else RF)-.12, .06, .65, k=k)
    def roofdeck(c, i, yw, s): G.flat('hallfloor', Polygon([(c+u, yw-s*d) for u, d in ((-2.9, .34), (2.9, .34), (5.32, 3.6), (E, 3.6), (E, DEEP+.05), (-E, DEEP+.05), (-E, 3.6), (-5.32, 3.6))]), FL[i], True, 3)
    BROAD, PAIR = ((-1.73, 1.73),), ((-5.05, -3.15), (3.15, 5.05)); gb, gp = (-1.87, 1.87), ((-5.19, -3.01), (3.01, 5.19))          # stairs, and the gaps they leave in an edge

    # ================================================================ bays A, B and C
    for k in (0, 1, 2):
        c, ys, yn = C[k], YS[k], YN; ts, tn = ys+DEEP, yn-DEEP; f0, f1 = ys+4.7, yn-4.7; g0, g1 = ys+.70, yn-.70; o = k != 1          # o: bays A and C; bay B is their mirror image
        # floors between the galleries, and where the galleries have slats
        if o:
            top(c-W, c+W, ys+.16, 34.3, FL[2]); R_ = {3: [(f0, S1), (32.3, 43.1)], 4: [(S0, f1)], 5: [(ts, S1)], 6: [(S0, tn)], 7: [(f0, S1)], 8: [(S0, f1)]}
            slab(c, 3, S1, 32.3); top(c-E, c+E, 43.1, yn-.2, FL[3]); slab(c, 4, ts, S0, (0, 1)); slab(c, 5, S1, tn, (1, 0)); roofdeck(c, 6, ys, -1); slab(c, 6, ts, S0, (0, 1)); slab(c, 7, S1, tn, (1, 0)); roofdeck(c, 7, yn, 1); slab(c, 8, ys+4.4, S0)
            edge(c, 3, 32.3, 1, ()); edge(c, 8, ys+4.4, -1, ()); [flight(c, i, -1, BROAD) for i in (3, 5, 7)]; [flight(c, i, 1, PAIR) for i in (2, 4, 6)]
            for i in (3, 5, 7): edge(c, i, S1, -1, (gp[0], gb, gp[1]), True)
            for i in (4, 6): edge(c, i, S0, 1, (gp[0], gb, gp[1]))
            edge(c, 8, S0, 1, (gb,)); hy = (S0-1.9, S0-.4)
        else:
            top(c-W, c+W, 1.7, yn-.16, FL[2]); R_ = {3: [(-7.1, 3.7), (S0, f1)], 4: [(f0, S1)], 5: [(S0, tn)], 6: [(ts, S1)], 7: [(S0, f1)], 8: [(f0, S1)]}
            slab(c, 3, 3.7, S0); top(c-E, c+E, ys+.2, -7.1, FL[3]); slab(c, 4, S1, tn, (1, 0)); slab(c, 5, ts, S0, (0, 1)); slab(c, 6, S1, tn, (1, 0)); roofdeck(c, 6, yn, 1); roofdeck(c, 7, ys, -1); slab(c, 7, ts, S0, (0, 1)); slab(c, 8, S1, yn-4.4)
            edge(c, 3, 3.7, -1, ()); edge(c, 8, yn-4.4, 1, ()); [flight(c, i, 1, BROAD) for i in (3, 5, 7)]; [flight(c, i, -1, PAIR) for i in (2, 4, 6)]
            for i in (3, 5, 7): edge(c, i, S0, 1, (gp[0], gb, gp[1]), True)
            for i in (4, 6): edge(c, i, S1, -1, (gp[0], gb, gp[1]))
            edge(c, 8, S1, -1, (gb,)); hy = (S1+.4, S1+1.9)
        for i in range(3, 9): gallery(c, i, g0, g1, R_[i])
        for sx in (-1, 1): G.box('precast', c+sx*1.95, hy[0], FL[8], c+sx*3.7, hy[1], FL[8]+1.2, 'xXyYZ')          # boxes beside the head of the top flight
        for sx in (-1, 1): top(*sorted((c+sx*E, c+sx*W)), *((g1, yn-.2) if o else (ys+.2, g0)), FL[3])          # the garden floor reaches the front all the way across
        # the galleries reach the side walls of the hanging theatres
        for i, y0, y1 in ((4, f0, ts), (5, f0, ts), (5, tn, f1), (6, tn, f1)) if o else ((5, f0, ts), (6, f0, ts), (4, tn, f1), (5, tn, f1)):
            for sx in (-1, 1): a, b = sorted((c+sx*5.43, c+sx*E)); top(a, b, y0, y1, FL[i]); under(a, b, y0, y1, FL[i]-.48)
        # seating steps between the garden on the 26.43 floor and the hall floor below: wide seats in the middle, normal steps beside them
        ya, yb, d = (43.1, 34.3, -1) if o else (-7.1, 1.7, 1); h = (FL[3]-FL[2])/8; q = lambda n, N: ya+(yb-ya)*n/(N-1)
        for xa, xb, N in ((-3.1, 3.1, 8), (-5., -3.1, 16), (3.1, 5., 16)):
            hh = h*8/N; G.boxes('plaster', [(c+xa, min(q(n, N), q(n+1, N)), FL[3]-(n+2)*hh, c+xb, max(q(n, N), q(n+1, N)), FL[3]-(n+1)*hh) for n in range(N-1)], 'Z'); G.boxes('plaster', [(c+xa, min(q(n, N), q(n, N)-d*.02), FL[3]-(n+1)*hh, c+xb, max(q(n, N), q(n, N)-d*.02), FL[3]-n*hh) for n in range(N)], 'Y' if d > 0 else 'y')
        for sx in (-1, 1):
            a, b = sorted((c+sx*5., c+sx*5.14)); wall('plaster', a, b, (ya-d*.4, ya, yb), (FL[2],)*3, (FL[3]+1.17, FL[3]+1.17, FL[2]+1.17)); a, b = sorted((c+sx*5.14, c+sx*E)); G.box('plaster', a, ya-d*.15, FL[2], b, ya, FL[3]+1.17, 'yYZ')
        rooms(c, g0, g1, range(2, 9)); strips(c, g0, g1, range(2, 9))
        # the roof slab seen from below, with gaps where the wells are cut through it
        for y0, y1, en in (((-20.3, -16.5, (1, 1)), (-4.1, 37.3, (1, 1)), (41.7, 45.2, (1, 1))) if k == 0 else ((-11.1, -8.6, (1, 1)), (-4.0, 37.3, (1, 1)), (41.7, 45.2, (1, 1)))): ceiling(c, y0, y1, RF, en)

    # ================================================================ open decks of bays B and C, 13.92 and 18.44
    P = shapely.geometry.polygon.orient(DECK, 1)
    for i in (0, 1):
        z, zc = FL[i], FL[i+1]-.5; G.flat('hallfloor', P, z, True, 3); G.flat('hallceil', P, zc, False, 3)
        for ring in [P.exterior, *P.interiors]:
            q = np.array(ring.coords)
            for a, b in zip(q[:-1], q[1:]):
                if min(a[1], b[1]) < -14.45 and a[1] == b[1]: continue                       # the open front
                n = np.array([-(b-a)[1], (b-a)[0]]); look('hallwall', [[(*a, z), (*b, z), (*b, zc), (*a, zc)]], (*n, 0))
        for y in (-12., -7.5, -3., 1.5):
            for x in np.arange(-20., 20., 4.5):
                if P.buffer(-.6).contains(shapely.Point(x, y)): lamp(x, y, zc-.12, .28, .05, k=.5)
        for x0, x1 in ((-21.9, -12.05), (12.65, 19.5)): G.boxes('plaster', [(x0, g-.25, zc-.55, x1, g+.25, zc) for g in (-9.,)], 'yYz')
        G.boxes('plaster', [(-21.9, -.25, zc-.55, 19.85, .25, zc)], 'yYz')
    for x0, x1 in ((-12., -5.05), (5.05, 12.6)): [across('hallwall', x0, x1, -14.46, -1, FL[i], FL[i+1]-.5) for i in (0, 1)]          # rooms close to the front

    # ================================================================ bay D
    c, ys, yn = C[3], YS[3], YN; f0, f1 = ys+4.7, yn-4.7; g0, g1 = ys+.70, yn-.70; A0, A1, B0, B1, H = -45., -24.5, 9.5, 26., 1.8          # atriums: south A0..A1, north B0..B1; H: cut corners
    for x0, x1, y0, y1 in ((-W, W, ys+.16, WELL_S[2]), (-W, WELL_S[0], *WELL_S[2:]), (WELL_S[1], W, *WELL_S[2:]), (-W, W, WELL_S[3], CORE[2]), (-W, CORE[0], *CORE[2:]), (CORE[1], W, *CORE[2:]), (-W, W, CORE[3], WELL_N[2]), (-W, WELL_N[0], *WELL_N[2:]), (WELL_N[1], W, *WELL_N[2:]), (-W, W, WELL_N[3], yn-.16)): top(c+x0, c+x1, y0, y1, FL[2])
    for x0, x1, y0, y1 in (WELL_S, WELL_N): top(c+x0-.3, c+x1+.3, y0-.3, y1+.3, FL[0])
    G.box('plaster', c+CORE[0], CORE[2], FL[2], c+CORE[1], CORE[3], RF, 'xXyY')
    for sx in (-1, 1): G.box('wood', c+sx*3.28, CORE[2]-.03, FL[2], c+sx*3.82, CORE[2]-.01, RF, 'xXy')
    for i in range(2, 9): G.boxes('doorgrey', [(c+x-.6, CORE[2]-.05, FL[i], c+x+.6, CORE[2]-.02, FL[i]+2.2) for x in (-1.5, 1.5)], 'xXyZ')
    def corner(i, sx, y, d):
        """Cut corner of an atrium: a triangle of floor behind a slanting stretch of slats. d: towards the opening."""
        z = FL[i]; p = [(c+sx*E, y), (c+sx*(E-H), y), (c+sx*E, y+d*H)]; t = Polygon(p); G.flat('hallfloor', t, z); G.flat('hallceil', t, z-.48, False); a, b = np.array(p[1]), np.array(p[2]); m = np.array([c, y+d*9.])
        n = np.array([-(b-a)[1], (b-a)[0]]); n = n/np.linalg.norm(n)*(1 if n@(m-a) > 0 else -1); look('plaster', [[(*a, z-.48), (*b, z-.48), (*b, z), (*a, z)]], (*n, 0)); a, b = a+n*.06, b+n*.06; left = np.array([-(b-a)[1], (b-a)[0]]); slats([a, b] if left@n > 0 else [b, a], z)
    X_ = (.7, 2.1)                                 # bridge from every floor to the round stair
    for i in range(3, 9):
        S = []                                     # where the galleries have slats
        if i < 8:                                  # the south atrium goes up to the 44.40 floor, which closes it
            slab(c, i, A1, CORE[2]-.2, (1, 0), fans=False); q = -E+H; z = FL[i]
            for u, v in ((q, X_[0]), (X_[1], -q)): row(c+u, c+v, A1, -1, z)
            [corner(i, sx, A1, -1) for sx in (-1, 1)]; S.append((A0+(H if i > 3 else 0), A1-H) if i > 3 else (f0, A1-H))
            G.box('plaster', c+X_[0]-.1, -26.6, z-.35, c+X_[1]+.1, A1, z, 'xXyz'); top(c+X_[0]-.1, c+X_[1]+.1, -26.6, A1, z); [G.box('plaster', c+x-.06, -25.9, z, c+x+.06, A1-.1, z+1.15, 'xXyYZ') for x in X_]
        else: slab(c, 8, ys+11.4, CORE[2]-.2, (1, 0), fans=False); edge(c, 8, ys+11.4, -1, ()); S.append((f0, ys+11.4))
        for sx in (-1, 1): a, b = sorted((c+sx*(CORE[1]+.02), c+sx*E)); top(a, b, CORE[2]-.2, CORE[3]+.2, FL[i]); under(a, b, CORE[2]-.2, CORE[3]+.2, FL[i]-.48)
        slab(c, i, CORE[3]+.2, B0, (0, 1), fans=False); y1 = 45.3 if i == 6 else 30.; slab(c, i, B1, y1, fans=False); S.append((B0+H, B1-H)); S.append((y1, f1) if i != 6 else (45.3, f1)); q = -E+H
        for y, s in ((B0, 1), (B1, -1)): [corner(i, sx, y, s) for sx in (-1, 1)]
        go = {4: ((-2.9, 2.9),), 8: ((-2.9, 2.9),)}.get(i, ()); w = [q]+[v for g in go for v in g]+[-q]                                 # escalators start and arrive at the south end on 30.01 and 44.40, at the north end on 37.19
        for u, v in zip(w[::2], w[1::2]): row(c+u, c+v, B0, 1, FL[i])
        w = [q]+([-2.9, 2.9] if i == 6 else [])+[-q]
        for u, v in zip(w[::2], w[1::2]): row(c+u, c+v, B1, -1, FL[i])
        edge(c, i, y1, 1, ())
        if i == 3: P3 = ((-1, 4.4, -53.0, -51.1), (1, 4.7, -44.0, -41.2)); gallery(c, 3, g0, g1, [s for s in S if s[0] != f0])
        else: gallery(c, i, ys+.3 if i in (4, 5, 6) else g0, g1, S if i != 6 else [(A0+H, A1-H), (B0+H, B1-H), (45.3, f1)])
    # two boxes of slats that jut out from the galleries of the 26.43 floor, behind the south front
    for sx, x, y0, y1 in P3:
        z = FL[3]; X = c+sx*(E-.06); xi = c+sx*x; p = [(X, f0), (X, y0), (xi, y0), (xi, y1), (X, y1), (X, A1-H)]; slats(p if sx > 0 else p[::-1], z); a, b = sorted((xi+sx*.05, c+sx*E)); top(a, b, y0+.05, y1-.05, z); G.box('plaster', a, y0+.05, z-.48, b, y1-.05, z-.02, 'xXyYz')
    # rooms on two floors behind the upper front, the garden of the 37.19 floor on top of them
    under(c-E, c+E, ys+.26, A0, FL[4]-.30); ceiling(c, ys+.26, A0, FL[4]-.30, (0, 1), False); across('hallwall', c-E, c+E, A0, 1, FL[4], FL[5]-.02); across('hallwall', c-E, c+E, A0, 1, FL[5], FL[6]-1.08); across('plaster', c-E, c+E, A0, 1, FL[4]-.30, FL[4]); across('plaster', c-E, c+E, A0, 1, FL[6]-1.08, FL[6]); across('plaster', c-E, c+E, A0, 1, FL[5]-.02, FL[5])
    top(c-E, c+E, ys+.3, A0, FL[6]); edge(c, 6, A0, 1, ())
    [slats([(c+sx*(E-.06), A0), (c+sx*(E-.06), A0+H)] if sx > 0 else [(c+sx*(E-.06), A0+H), (c+sx*(E-.06), A0)], FL[i]) for sx in (-1, 1) for i in (4, 5, 6, 7)]; [slats([(c+sx*(E-.06), f0), (c+sx*(E-.06), A0)] if sx > 0 else [(c+sx*(E-.06), A0), (c+sx*(E-.06), f0)], FL[7]) for sx in (-1, 1)]
    rooms(c, g0, g1, range(3, 9)); strips(c, g0, g1, range(2, 9))
    # hall floor: white walls with grey doors near the front, then open dining rooms behind white columns on the column lines (two video frames with fitted cameras)
    z, zc = FL[2], FL[3]-1.08
    for sx, ya, yb in ((-1, *DINE[0]), (1, *DINE[1])):
        s = lambda u, v: sorted((c+sx*u, c+sx*v)); a, b = s(W, 17.2); face('plaster', c, W, sx, g0, ya, z, zc); face('hallwall', c, W, sx, yb, g1, z, zc); top(a, b, ya, yb, z); under(a, b, ya, yb, zc)
        across('plaster', a, b, ya, 1, z, zc); across('plaster', a, b, yb, -1, z, zc); face('plaster', c, 17.2, sx, ya, yb, z, zc); face('rust', c, 17.17, sx, ya+1, yb-1, z+.95, z+2.45)
        a, b = s(W, W+1.3); G.boxes('plaster', [(a, y-.65, z, b, y+.65, zc) for y in (-36., -27., -18., -9.) if y > ya+1.5], 'xXyY'); a, b = s(W+2.6, 16.); R_ = np.arange(ya+1.6, yb-1, 1.8)
        G.boxes('bronze', [(a, y-.38, z+.71, b, y+.38, z+.76) for y in R_], 'xXyYzZ'); G.boxes('bronze', [(a, y+q-.15, z+.41, b, y+q+.15, z+.45) for y in R_ for q in (-.62, .62)], 'xXyYzZ'); G.boxes('steelgrey', [(x-.03, y-.55, z, x+.03, y+.55, z+.71) for y in R_ for x in (a+.4, b-.4)], 'xXyY')
        [lamp(c+sx*x, y, zc-.12, .65, .06, k=.45) for x in (11., 14.6) for y in np.arange(ya+2.6, yb, 4.5)]
    G.boxes('doorgrey', [(c-W, a, z, c-W+.03, b, z+2.25) for a, b in ((-49., -47.75), (-47.6, -46.45))]+[(c+W-.03, a, z, c+W, b, z+2.25) for a, b in ((-49., -48.05), (-47.2, -46.4), (-39.2, -37.6))], 'xXyYZ'); G.box('wood', c+W-.03, -45.2, z, c+W, -44.25, z+2.25, 'xyYZ'); G.box('bronze', c+W-.03, -36.7, z+1.3, c+W, -31.9, z+2.05, 'xyYzZ')
    for y0, y1 in ((-56.5, -20.6), (-20.6, 8.4), (21.6, 37.3), (41.7, 45.2)):
        if y0 != -20.6: ceiling(c, y0, y1, RF, fans=False)
        else: [G.box('plaster', *((c+a, g-.25, RF-1., c+b, g+.25, RF)), 'yYz') for g in (-18., -9., 0.) for a, b in ((-E, CORE[0]-.02), (CORE[1]+.02, E))]
    # slatted parapet round the escalator well of the hall floor
    r = .7; a = np.linspace(0, np.pi/2, 5); x, y = WELL_S[1]+.12, WELL_S[2]-.12; G.boxes('plaster', [(c+sx*u-.075, y-.02, FL[2]+.03, c+sx*u+.075, y+.02, FL[2]+1.2) for sx in (-1, 1) for u in np.arange(1.54, x-r, .185)], 'xXyY'); G.boxes('plaster', [(c+q-.48, y-.035, FL[2]+h, c+q+.48, y+.035, FL[2]+h+.05) for q in (-1.92, 1.92) for h in (.02, .82, 1.19)])          # pale front, dark gaps
    for sx in (-1, 1):
        p = [*[(c+sx*(x-r+r*np.sin(t)), y+r-r*np.cos(t)) for t in a], (c+sx*x, WELL_S[3]+.3)]; slats(p if sx > 0 else p[::-1], FL[2], 0, 1.24); q = np.array(p)+np.array([-sx*.10, .10]); slats(q[::-1] if sx > 0 else q, FL[2], -.4, 1.24)
        p = [(c+sx*2.6, WELL_N[3]+.12), (c+sx*3.36, WELL_N[3]+.12), (c+sx*3.36, WELL_N[2]-.12), (c, WELL_N[2]-.12)]; slats(p[::-1] if sx > 0 else p, FL[2], 0, 1.24)
    # the round stair from the hall floor to the 40.80 floor: a closed pale band, two steps of floor height per turn
    hx, hy, t0 = 40.4, -28.1, np.radians(50); n = 5*32+1; a = np.linspace(0, 2*np.pi*5, n); z = np.interp(a/(2*np.pi), np.arange(6), FL[2:8]); u = np.c_[np.cos(a+t0), np.sin(a+t0)]; R = lambda r, h: np.c_[hx+r*u[:, 0], hy+r*u[:, 1], np.maximum(z+h, FL[2]) if h < 0 else z+h]
    G.strip('stairband', R(2.4, -.80), R(2.4, 1.28)); G.strip('stairband', R(2.3, -.80), R(2.3, 1.28), flip=True); G.strip('stairband', R(2.4, 1.28), R(2.3, 1.28), False); G.strip('plaster', R(2.3, .0), R(.35, .0), False); G.strip('plaster', R(2.4, -.80), R(.35, -.30), False, flip=True); G.cyl('plaster', hx, hy, .35, FL[2], FL[7]+1.2, 16)
    # escalators. Inner pair and outer pair take turns: in the north bank the inner ones go up to the north, the outer ones back to the south
    def escalator(x, i, j, y0, d, z1=None, up=2.):
        """One moving stair from floor i to floor j, 30 degrees. y0: outer end of its lower landing, d: which way it goes up."""
        za, zb = FL[i], FL[j] if z1 is None else z1; run = (zb-za)/np.tan(np.radians(30)); s = np.array([0., 2.3, 2.7, 2.3+run-.2, 2.3+run+.4, 2.3+run+up]); k = np.tan(np.radians(30)); h = np.array([0., 0., .12, zb-za-.2, zb-za, zb-za]); y = y0+d*s; z = za+h
        lo = np.maximum(z-np.r_[.02, .3, .95, 1.05, .95, .5], za-.9); wall('white', x-.78, x+.78, y, lo, z, 'xXzy'); wall('steel', x-.5, x+.5, y, z-.02, z+.02, 'Z'); [wall('steelgrey', *sorted((x+q*.5, x+q*.78)), y, z, z+.20, 'xXZy') for q in (-1, 1)]
        for q in (-1, 1):
            xx = x+q*.64; e = np.r_[1, 2, 3, 4]; P = lambda o: np.c_[np.full(4, xx), y[e]+0*o, z[e]+o]; look('pane', np.stack([P(.2)[:-1], P(.2)[1:], P(.92)[1:], P(.92)[:-1]], 1), (q, 0, 0)); T = np.r_[[(xx, y[0]+d*.7, za+.55)], [(xx, y[0]+d*.9, za+.95)], P(.98), [(xx, y[-1]-d*.9, zb+.95)], [(xx, y[-1]-d*.7, zb+.55)]]; G.beam('void', T[:-1], T[1:], .075, .075)
    for x in (-.67, .67):
        escalator(c+x, 0, 2, -25.3, -1); escalator(c+x, 0, 2, 9.7, 1); escalator(c+x, 4, 6, B0-.2, 1); escalator(c+x, 8, 8, B0-.2, 1, 48.40, 2.8)
    for x in (-2.12, 2.12): escalator(c+x, 2, 4, B1+.2, -1); escalator(c+x, 6, 8, B1+.2, -1)
    # the dining hall behind the lower front of bay D, places read from a visitor's video: round white tables, a long wooden one, yellow chairs
    def chair(x, y, a):
        z = FL[2]; R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); at = lambda P: np.c_[np.asarray(P, float)[:, :2]@R+[x, y], np.asarray(P, float)[:, 2]+z]
        G.hexa('chairs', [at([(-.21, -.2, .43), (.21, -.2, .43), (.21, .22, .43), (-.21, .22, .43), (-.21, -.2, .46), (.21, -.2, .46), (.21, .22, .46), (-.21, .22, .46)]), at([(-.2, .19, .50), (.2, .19, .50), (.2, .22, .50), (-.2, .22, .50), (-.2, .28, .86), (.2, .28, .86), (.2, .31, .86), (-.2, .31, .86)])])
        G.beam('white', at([(-.19, -.18, 0), (.19, -.18, 0), (-.19, .24, 0), (.19, .24, 0)]), at([(-.17, -.16, .43), (.17, -.16, .43), (-.18, .2, .5), (.18, .2, .5)]), .024, f='')
    r = np.random.default_rng(8)
    for x, y in ((37.4, -53.5), (36.9, -50.5), (43.0, -50.2), (42.6, -52.6), (42.3, -54.8), (45.0, -52.4), (43.5, -56.9), (40.2, -57.9), (37.2, -56.5), (45.6, -49.4)):
        G.cyl('white', x, y, .45, FL[2]+.72, FL[2]+.75, 16, cap=True); G.cyl('steelgrey', x, y, .035, FL[2], FL[2]+.72, 6); a0 = r.uniform(0, 6.28)
        for j in range(4): a = a0+j*np.pi/2+r.uniform(-.25, .25); d = r.uniform(.62, .8); chair(x+np.sin(a)*d, y+np.cos(a)*d, a+r.uniform(-.3, .3))
    G.box('steelgrey', c-1.42, -47.05, FL[2]+.002, c+1.42, -44.95, FL[2]+.012, 'xXyYZ')          # plate at the foot of the escalators
    G.box('wood', 39.4, -55.85, FL[2]+.71, 40.6, -50.3, FL[2]+.76); G.boxes('steelgrey', [(x-.03, y-.03, FL[2], x+.03, y+.03, FL[2]+.71) for x in (39.55, 40.45) for y in (-55.6, -53.1, -50.5)], 'xXyY')
    for y in np.arange(-55.4, -50.5, .88):
        for x, a in ((39.05, -np.pi/2), (40.95, np.pi/2)): chair(x+r.uniform(-.08, .08), y+r.uniform(-.08, .08), a+r.uniform(-.25, .25))
