"""Campus land the architects' drawings do not show, built from photos and videos of September to December 2026:
the two annex blocks, the paver road, the north lawn with its cricket nets, the canteen pavilion, sheds, the fenced football
field in the south-west and the wood in the south. Metres, campus frame."""
from geom import *
TH = np.radians(3.7); O0 = np.array([33.8, 65.4]); U = np.array([-np.sin(TH), np.cos(TH)]); V = np.array([np.cos(TH), np.sin(TH)])   # the annex stands 3.7 degrees off the main building
def ax(s, t): return O0+np.multiply.outer(np.asarray(s, float), U)+np.multiply.outer(np.asarray(t, float), V)
apoly = lambda P: Polygon([tuple(ax(s, t)) for s, t in P])
LS = shapely.LineString
# ------------------------------------------------------------------ ground areas (site_ground.py cuts them into the garden)
RL_ = [(28.6, 55.2), (27.7, 64), (26.4, 80), (24.2, 114), (21.6, 150), (20.1, 172.6)]
ROAD = LS(RL_).buffer(3.1, cap_style='flat', join_style='round'); ENTR = apoly([(50.6, -9), (57.2, -9), (57.2, 3.0), (50.6, 3.0)]); ZIG = shapely.union_all([ROAD, ENTR]).buffer(3.4).buffer(-3.4)
ZIG = ZIG.difference(apoly([(-2, .0), (51.2, .0), (51.2, 21), (-2, 21)])).difference(apoly([(56.6, 1.8), (107, 1.8), (107, 22), (56.6, 22)]))
# From the promenade between the two ponds: a paved walkway with a concrete path beside it that turns off round the pond (video of September
# 2026), a bend to the annex road, and the canteen's slab path starting on the outside of the bend (October 2026). Grey pavers all the way.
def smooth(P, n=3):
    P = np.array(P, float)
    for _ in range(n): P = np.concatenate([P[:1], np.stack([P[:-1]*.75+P[1:]*.25, P[:-1]*.25+P[1:]*.75], 1).reshape(-1, 2), P[-1:]])
    return P
LC_ = [(-29.0, 68.3), (-28.2, 70.6), (-23.9, 78.4), (-18.0, 86.5), (-15.6, 90.4)]
LOOP = LS(smooth(LC_+[(-12.9, 93.5), (-7.6, 94.7), (-1.6, 92.7), (2.9, 85.6), (4.9, 76.5), (4.1, 68.6), (.2, 63.3), (-7.8, 62.0), (-22.6, 62.0), (-27.6, 63.6)])).buffer(.92, cap_style='flat')
_r = shapely.get_coordinates(LS(smooth(LC_+[(-13.4, 94.0)])).offset_curve(2.42)); REDL = smooth(np.r_[_r[:-1:3], [(-14.9, 96.4), (-12.3, 99.4)]], 1); REDW = LS(REDL).buffer(1.6, cap_style='flat')
WAYL = smooth([tuple(REDL[-1]), (-9.4, 103.4), (-6.2, 108.9), (-2.7, 113.4), (2.6, 117.0), (9.5, 118.9), (17, 119.3), (24.2, 119.2)]); WAYN = LS(WAYL).buffer(1.6, cap_style='flat')
_w = shapely.union_all([REDW, WAYN]).buffer(.6).buffer(-1.1).buffer(.5).difference(LOOP.buffer(.01)); _w = max(shapely.get_parts(_w), key=lambda q: q.area); REDW = _w.intersection(sbox(-60, 50, 60, 99.0)); WAYN = _w.difference(sbox(-60, 50, 60, 99.0))          # one grey paved walkway, in two parts only for reckoning heights
APRON = Polygon([(-33.2, 57.9), (-31.2, 60.2), (-31.7, 62.6), (-33.2, 65.2), (-34.6, 67.6), (-33.4, 70.9), (-31.4, 70.6), (-27.9, 69.2), (-27.0, 66.4), (-26.2, 63.6), (-25.0, 60.8), (-23.4, 57.9)]).difference(shapely.union_all([REDW, LOOP]))
WALKN = LS([(-4.4, 115.1), (-5.2, 118.4), (-5.8, 121.4), (-6.1, 124.2), (-6.6, 131), (-7.3, 138), (-7.9, 145), (-9.6, 150.2), (-13.2, 154.6), (-17.8, 157.6), (-22.2, 159.4)])     # 0.6 x 0.3 m slabs in threes
LAWN = Polygon([(-7.0, 126.2), (-8.3, 137), (-8.9, 145), (-10.6, 151), (-14.6, 155.8), (-20.2, 158.3), (-39.4, 158.3), (-39.4, 116.2), (-26, 119.3), (-17.2, 117.9), (-16.2, 113.6), (-12.7, 116.4), (-9.6, 121)])
COURT = Polygon([(-17.2, 117.7), (-25.9, 119), (-32.6, 94.1), (-23.4, 92.5)])
PAV = Polygon([(-34.6, 161.4), (-24.2, 161.4), (-24.2, 170.6), (-34.6, 170.6)])
YARDN = Polygon([(-39.6, 158.3), (-21.2, 158.3), (-20.6, 173.8), (-39.8, 173.8)])
NZONE = Polygon([(-33.6, 88), (-33.9, 114.2), (-39.6, 115.6), (-39.8, 150), (-40, 174), (49.5, 174), (51, 150), (52.4, 139.5), (55.4, 91.6), (61.4, 70.6), (62, 57.5), (9.5, 57.5), (7, 88)])
FIELD = Polygon([(-53.9, -32.6), (-49.6, -77.8), (-78.4, -79.8), (-80.7, -59.4), (-90.3, -59.4), (-88.8, -36.9)])
CLEAR = Polygon([(21, -97.5), (36, -94.5), (38, -99), (33, -107), (24, -110.5), (18.5, -104)]); HUTS = Polygon([(12.9, -92.6), (18.8, -92.6), (19.2, -103.4), (12.9, -104.4)]); RED = Polygon([(18.8, -93.4), (24.2, -93.8), (24.0, -99.5), (19.0, -99.2)])

def build(G, LEAF, TREES, LAMP, leaves, hang, rng):
    def lb(m, B, f='xXyYzZ'):
        """Boxes in the annex frame: (s0, s1, t0, t1, z0, z1)."""
        B = np.asarray(B, float).reshape(-1, 6); C = []
        for i in ((0, 2), (0, 3), (1, 3), (1, 2)): C.append(np.c_[O0+B[:, i[0], None]*U+B[:, i[1], None]*V, B[:, 4]])
        G.hexa(m, np.stack(C+[np.c_[c[:, :2], B[:, 5]] for c in C], 1), f)
    def bar(m, a, b, w=.05, h=None): a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float)); G.beam(m, np.c_[ax(0, 0)+a[:, :1]*U+a[:, 1:2]*V, a[:, 2]], np.c_[ax(0, 0)+b[:, :1]*U+b[:, 1:2]*V, b[:, 2]], w, h)
    pt = lambda s, t, z: (*ax(s, t), z)
    H = 11.4; EAVE = 10.9
    def fans(C, n, r):                               # round fan openings of the outdoor units: dark disc, two rings and a hub
        C = np.asarray(C, float).reshape(-1, 3); n = np.array([*n, 0.]); u = np.cross([0, 0, 1.], n); a = np.linspace(0, 2*np.pi, 17); e = np.outer(np.cos(a), u)+np.outer(np.sin(a), [0, 0, 1.]); T = []
        for c in C: T += [[c, c+e[i]*r, c+e[i+1]*r] for i in range(16)]
        G.tris('void', np.array(T)); Q = []
        for c in C:
            for q, w in ((r, .03), (r*.68, .012), (r*.36, .012), (r*.10, r*.10)): Q += [[c+n*.012+e[i]*(q-w), c+n*.012+e[i]*q, c+n*.012+e[i+1]*q, c+n*.012+e[i+1]*(q-w)] for i in range(16)]
        G.quads('acunit', np.array(Q))
    # -------------------------------------------------------------- the two blocks
    def windows(face, at, o, s0, s1, bay):
        """Three storeys of paired sliding windows with a thin shade over each pair and steel climbing frames between the bays."""
        n = max(1, round((s1-s0)/bay)); L = (s1-s0)/n; gl, fr, sh, tr = [], [], [], []
        P = (lambda a0, a1, d0, d1, z0, z1: (a0, a1, *sorted((at+o*d0, at+o*d1)), z0, z1)) if face == 's' else (lambda a0, a1, d0, d1, z0, z1: (*sorted((at+o*d0, at+o*d1)), a0, a1, z0, z1))
        for i in range(n):
            c = s0+(i+.5)*L
            for f in range(3):
                z = 1.05+3.62*f
                for k in (-1, 1):
                    a, b = sorted((c+k*.32, c+k*2.12)); gl.append(P(a, b, .012, -.05, z, z+1.32)); fr += [P(a-.05, b+.05, .05, 0, z-.05, z+.01), P(a-.05, b+.05, .05, 0, z+1.31, z+1.37)]+[P(q-.028, q+.028, .05, 0, z, z+1.32) for q in (a, (a+b)/2, b)]
                sh += [P(c-2.4, c+2.4, .46, 0, z+1.62, z+1.70), P(c-2.3, c+2.3, .12, 0, z-.16, z-.05)]
            if i < n:
                for q in ([s0+i*L] if i else []):
                    for k in (-.95, .95):
                        for e in (-.29, .29): tr.append(P(q+k+e-.022, q+k+e+.022, .40, .355, .3, 10.2))
                        tr += [P(q+k-.29, q+k+.29, .395, .36, z, z+.035) for z in np.arange(.75, 10.1, .62)]; tr += [P(q+k-.02, q+k+.02, .38, 0, z, z+.035) for z in (1.4, 4.4, 7.4, 9.6)]; sh.append(P(q+k-.4, q+k+.4, .62, .1, -.3, .28))
        lb('glass', gl); lb('white', fr); lb('annexwall', sh); lb('frame', tr) if tr else None
    def block(s0, s1, t0, t1, flat, hip):
        lb('annexwall', [(s0, s1, t0, t1, .45, H if flat[0] < flat[1] else H)], 'xXyY'); lb('precast', [(s0-.06, s1+.06, t0-.06, t1+.06, -.6, .47)], 'xXyYZ')
        a, b = flat; lb('annexwall', [(a, b, t0, t0+.2, H, H+.35), (a, b, t1-.2, t1, H, H+.35), (a if a == s0 else b-.2, a+.2 if a == s0 else b, t0, t1, H, H+.35)]); lb('concrete', [(a, b, t0+.1, t1-.1, H-.12, H-.06)], 'Z')
        q = []                                          # outdoor units of the air conditioning in two rows on the flat roof
        for r in (.32, .62): q += [(a+(b-a)*r, a+(b-a)*r+.42, t, t+1.0, H+.12, H+1.02) for t in np.arange(t0+2.2, t1-2.6, 1.55)]
        lb('acunit', q); fans([pt(x0-.008, (y0+y1)/2-.10, (z0+z1)/2) for x0, x1, y0, y1, z0, z1 in q], -U, .33)
        a, b = hip; e = .92; z0, zr = EAVE+.42, EAVE+2.55; w = (t1-t0)/2; m0, m1 = a+w*.92, b-w*.92; tm = (t0+t1)/2        # hipped roof of pale blue sheet with a deep ribbed edge
        A, B, C, D = pt(a-.25, t0-e, z0), pt(b+.25, t0-e, z0), pt(b+.25, t1+e, z0), pt(a-.25, t1+e, z0); M0, M1 = pt(m0, tm, zr), pt(m1, tm, zr); up = lambda *Q: (lambda n: Q if n[2] > 0 else Q[::-1])(np.cross(np.subtract(Q[2], Q[0]), np.subtract(Q[-1], Q[1])))
        G.quad('bluesheet', *up(A, B, M1, M0)); G.quad('bluesheet', *up(C, D, M0, M1)); [G.tris('bluesheet', [t if np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))[2] > 0 else t[::-1]]) for t in ([B, C, M1], [D, A, M0])]
        lb('fascia', [(a-.25, b+.25, t0-e, t0-e+.05, EAVE-.12, z0), (a-.25, b+.25, t1+e-.05, t1+e, EAVE-.12, z0), (a-.25, a-.2, t0-e, t1+e, EAVE-.12, z0), (b+.2, b+.25, t0-e, t1+e, EAVE-.12, z0)]); lb('white', [(a-.2, b+.2, t0-e+.05, t0, EAVE-.1, EAVE-.06), (a-.2, b+.2, t1, t1+e-.05, EAVE-.1, EAVE-.06)])
        for t, o in ((t0, -1), (t1, 1)): windows('s', t, o, s0, s1, 8.5)
    lb('precast', [(51.25, 56.55, 2.95, 20.7, -.1, .075)], 'xXyYZ')          # floor of the entrance hall
    block(0, 51.2, 0, 20, (0, 8.2), (8.2, 51.2)); block(56.6, 105.8, 1.8, 20.8, (97.6, 105.8), (56.6, 97.6)); windows('t', 0, -1, 1, 19, 6.2); windows('t', 105.8, 1, 2.8, 19.8, 6.2)
    # the link with the entrance: open floors behind low walls, name board across the top
    lb('annexwall', [(51.2, 56.6, 4.2, 17, H-1.2, H+.1), (51.2, 56.6, 4.2, 4.4, 3.35, 4.75), (51.2, 56.6, 4.2, 4.4, 6.95, 8.35), (51.2, 56.6, 16.8, 17, 0, H)]); lb('inner', [(51.2, 56.6, 4.4, 16.8, 3.35, 3.65), (51.2, 56.6, 4.4, 16.8, 6.95, 7.25), (51.2, 56.6, 9.5, 9.6, 0, H-1.2)]); lb('annexwall', [(51.2, 51.5, 1.2, 4.4, 0, H), (56.3, 56.6, 1.2, 4.4, 0, H)], 'xXyYZ')
    lb('nameboard', [(51.45, 56.35, 1.05, 1.2, 8.7, 10.25)]); lb('frame', [(51.5, 56.3, 2.9-.07*i, 2.96-.07*i, 3.05+.075*i, 3.1+.075*i) for i in range(8)]+[(q-.04, q+.04, 4.05, 4.15, 0, 2.95) for q in np.linspace(51.6, 56.2, 6)]+[(51.5, 56.3, 4.05, 4.15, 2.4, 2.48)]); lb('glass', [(51.5, 52.9, 4.08, 4.12, 0, 2.95), (54.9, 56.3, 4.08, 4.12, 0, 2.95)], 'yY')
    lb('precast', [(51.0, 56.8, -1.0, 4.4, -.1, .06)], 'xXyYZ'); [LAMP.append((*ax(53.9, t), z, .5, .07, 0, 0, -1, k)) for t, z, k in ((7, 2.9, 1.), (7, 6.5, .8), (7, 10.0, .8), (2.6, 8.6, .5))]
    # -------------------------------------------------------------- outside steel stairs
    def stairs(s0, t):
        """Two-storey zigzag stair in front of the wall at t: grey steel, grating treads, wire mesh on the outer side."""
        S = lambda a: s0+a; T_ = lambda d: t-d; W = 3.45; col = [(a, d) for a in (0, 2.9, 7.3, 9.6) for d in (.35, W)]; g = []
        lb('steelgrey', [(S(a)-.12, S(a)+.12, T_(d)-.12, T_(d)+.12, 0, 7.5 if a < 5 else 5.8) for a, d in col]); lb('precast', [(S(a)-.38, S(a)+.38, T_(d)-.38, T_(d)+.38, -.4, .42) for a, d in col])
        for z in (3.68, 7.3): g += [(S(-.15), S(3.0), T_(W), T_(.0), z-.12, z)]
        for z in (1.84, 5.49): g += [(S(7.2), S(9.75), T_(W), T_(.3), z-.12, z)]
        fl = [(7.2, 0., 3.0, 1.84, 0)]                    # flights: from (a, z) to (a, z), lane
        fl = [(2.9, 0., 7.2, 1.84, 1), (7.2, 1.84, 3.0, 3.68, 0), (3.0, 3.68, 7.2, 5.49, 1), (7.2, 5.49, 3.0, 7.3, 0)]
        for a0, z0, a1, z1, lane in fl:
            d0, d1 = ((W, 1.95) if lane else (1.75, .3)); q = np.arange(11)
            g += [(min(S(a0+(a1-a0)*i/11), S(a0+(a1-a0)*(i+1)/11)), max(S(a0+(a1-a0)*i/11), S(a0+(a1-a0)*(i+1)/11)), T_(d0), T_(d1), z0+(z1-z0)*(i+1)/11-.04, z0+(z1-z0)*(i+1)/11) for i in q]
            for d in (d0, d1): bar('steelgrey', (S(a0), T_(d), z0+.02), (S(a1), T_(d), z1-.06), .06, .24); [bar('steelgrey', (S(a0), T_(d), z0+k), (S(a1), T_(d), z1+k), .045) for k in (.5, 1.0)]
        lb('grate', g)
        for z in (3.68, 7.3): [bar('steelgrey', [(S(-.15), T_(W), z+k), (S(-.15), T_(W), z+k)], [(S(3.), T_(W), z+k), (S(-.15), T_(0), z+k)], .045) for k in (.4, .75, 1.1)]; [bar('steelgrey', (S(a), T_(W), z), (S(a), T_(W), z+1.1), .045) for a in (-.1, 1.45, 2.95)]
        for z in (1.84, 5.49): [bar('steelgrey', [(S(7.2), T_(W), z+k), (S(9.72), T_(W), z+k)], [(S(9.72), T_(W), z+k), (S(9.72), T_(.3), z+k)], .045) for k in (.4, .75, 1.1)]
        bar('steelgrey', [(S(0), T_(W), .5), (S(2.9), T_(W), .5), (S(0), T_(W), 4.0), (S(2.9), T_(W), 4.0), (S(7.3), T_(W), .4), (S(9.6), T_(W), .4)], [(S(1.45), T_(W), 3.5), (S(1.45), T_(W), 3.5), (S(1.45), T_(W), 7.1), (S(1.45), T_(W), 7.1), (S(9.6), T_(W), 5.4), (S(7.3), T_(W), 5.4)], .13)
        lb('doorgrey', [(S(1.0), S(2.0), t-.06, t, z, z+2.15) for z in (3.7, 7.32)]); a, b = pt(S(2.9), T_(W+.02), 0), pt(S(9.7), T_(W+.02), 0); G.quads('meshgrey', [[(*a[:2], .3), (*b[:2], .3), (*b[:2], 6.6), (*a[:2], 6.6)]])
    stairs(9.0, 0.0); stairs(87.0, 1.8)
    # ladders and small windows on the south end wall come from windows('t'); fire hydrants, booth and name plate along the road
    for s, t in ((44, -4.6), (99, -4.2), (3, -4.4)):
        x, y = ax(s, t); G.cyl('redpaint', x, y, .10, 0, .95, 12, cap=True); G.cyl('redpaint', x, y, .19, .95, 1.02, 12, cap=True); G.cyl('redpaint', x, y, .19, .0, .06, 12, cap=True); G.cyl('redpaint', x, y, .055, 1.02, 1.2, 8, cap=True); G.beam('redpaint', (x-.34, y, .72), (x+.34, y, .72), .11); G.beam('redpaint', (x, y-.26, .72), (x, y, .72), .13)
    for s in (6, 24, 42): LAMP.append((*ax(s, -.5), 9.9, .3, .06, *(-V*.4), -.9, -.7))          # lamps under the eaves along the road
    for s in (62, 80, 98): LAMP.append((*ax(s, 1.3), 9.9, .3, .06, *(-V*.4), -.9, -.7))
    # -------------------------------------------------------------- road edge, booth, trees with bamboo props
    edge = shapely.union_all([ZIG.buffer(.24)]).difference(ZIG).difference(WAYN.buffer(.02)).difference(sbox(-60, 0, 90, 57.6)).difference(apoly([(-2, .0), (107, .0), (107, 22), (-2, 22)])); G.prism(edge, -.1, .13, 'precast', 'precast')
    L = LS(RL_); d = np.arange(38, L.length-3, 5.4); p = shapely.get_coordinates(shapely.line_interpolate_point(L.offset_curve(4.5), d))
    for i, (x, y) in enumerate(p):
        if -8.2 < x-(-9.5) < 1 or shapely.contains_xy(WAYN.buffer(1.1), x, y): continue
        h = rng.uniform(4.6, 6.2); TREES.append((x, y, .0, h, 2)); [G.beam('bamboo', (x+k*.34, y+.12*k, -.1), (x+k*.05, y, rng.uniform(2.6, 3.4)), .055) for k in (-1, 1)]; G.cyl('bark', x, y, .55, -.05, .10, 12, r1=.32, cap=True)
    bx, by = 15.0, 170.6; G.box('white', bx-1.5, by-1.2, 0, bx+1.5, by+1.2, 2.55); G.box('frame', bx-1.8, by-1.5, 2.55, bx+1.8, by+1.5, 2.7); G.box('glass', bx-1.1, by-1.22, .95, bx+1.1, by-1.2, 2.1, 'y'); G.box('glass', bx+1.5, by-.7, .1, bx+1.52, by+.4, 2.1, 'X'); G.box('nameboard2', 23.4, 166.0, .9, 26.6, 166.08, 2.3); [G.box('redpaint', x-.04, 166.0, 0, x+.04, 166.08, .9) for x in (23.6, 26.4)]
    # -------------------------------------------------------------- sheds west of the road
    lb('shedwall', [(11.3, 32, -17.0, -11.2, 0, 2.95)], 'xXyY'); lb('sheetgrey', [(11.0, 32.3, -14.4, -10.5, 2.95, 3.10)]); lb('sheetwhite', [(11.0, 32.3, -17.3, -14.4, 2.98, 3.14)]); q = (13.5, 17.4, 21.4, 25.2, 29.4); lb('acunit', [(s, s+.85, -11.2, -10.82, 1.75, 2.4) for s in q]); fans([pt(s+.38, -10.812, 2.075) for s in q], V, .235)
    lb('doorgrey', [(15.6, 16.5, -11.22, -11.18, 0, 2.1), (23.2, 24.1, -11.22, -11.18, 0, 2.1)]); lb('glass', [(19.2, 20.4, -11.21, -11.18, 1.0, 2.0)], 'yY'); lb('inner', [(11.8, 22.3, -21.1, -17.5, 0, 2.35)], 'xXyY'); lb('sheetgrey', [(11.4, 22.7, -21.5, -17.32, 2.35, 2.46)])
    lb('tinred', [(1.5, 6.2, -15.6, -12.0, 0, 2.55)], 'xXyY'); lb('sheetgrey', [(.9, 6.8, -16.2, -11.3, 2.55, 2.66)]); lb('doorgrey', [(4.7, 5.6, -12.02, -11.96, 0, 2.05)]); lb('void', [(2.1, 3.9, -12.02, -11.96, 1.0, 1.95)]); lb('white', [(57.9, 59.05, -11.2, -10.6, 0, 2.3)]); lb('frame', [(57.85, 59.1, -11.25, -11.2, z, z+.04) for z in (.05, 1.1, 2.24)])
    def tinshade(P, h0, h1, m='tinrust', post='steelgrey'):   # corrugated sheets on posts; P: four corners, the first two carry the high edge
        z = (h1, h1, h0, h0); Q = [(*p, q) for p, q in zip(P, z)]; n = np.cross(np.subtract(Q[2], Q[0]), np.subtract(Q[3], Q[1])); Q = Q if n[2] > 0 else Q[::-1]; G.quad(m, *Q); G.quad('sheetgrey', *[(a, b, c-.03) for a, b, c in Q[::-1]]); [G.beam(post, (*p, 0), (*p, q), .09) for p, q in zip(P, z)]
        for a, b in ((0, 1), (3, 2)): G.beam(post, (*P[a], z[a]-.08), (*P[b], z[b]-.08), .07, .1)
    tinshade([(-35.1, 91.6), (-27.3, 93.0), (-25.9, 82.4), (-33.9, 80.9)], 2.5, 3.1, 'sheetgrey'); tinshade([(40.5, 63.2), (52.5, 64.2), (52.8, 60.0), (40.8, 59.2)], 2.6, 3.2, 'tinrust')
    q = Polygon([(-34.9, 91.2), (-27.7, 92.4), (-26.4, 82.8), (-33.7, 81.3)]); G.prism(q, -.9, 2.42, 'jali')          # brick store with pierced walls
    for x, y, r, h in ((9.4, 84.5, .82, 1.75), (9.2, 82.3, .62, 1.35)): G.cyl('void', x, y, r, 0, h, 22); G.cyl('void', x, y, r, h, h+.22, 22, r1=r*.35, cap=True)
    for x, y, k in ():     # stacks of paving slabs and bricks, sand heaps
        for i in range(6): G.box('precast' if k else 'brickred', x-.85+.02*i, y-.55, i*.13, x+.85-.03*i, y+.55, i*.13+.115)
    for x, y, r in (): G.cyl('sand', x, y, r, -.05, r*.42, 18, r1=.08, cap=True)
    # -------------------------------------------------------------- cricket nets on the old red court
    c = np.array(COURT.exterior.coords)[:-1]; h = 4.3; k = np.linspace(0, 1, 6)
    for a, b in ((c[0], c[3]), (c[1], c[2])): p = a+(b-a)*k[:, None]; G.cyl('frame', p[:, 0], p[:, 1], .055, 0, h, 8); G.beam('frame', (*a, h), (*b, h), .06); G.quads('net', [[(*a, .05), (*b, .05), (*b, h), (*a, h)]])
    for t in k: a, b = c[0]+(c[3]-c[0])*t, c[1]+(c[2]-c[1])*t; G.beam('frame', (*a, h), (*b, h), .05)
    G.quads('net', [[(*c[0], h), (*c[3], h), (*c[2], h), (*c[1], h)], [(*c[3], .05), (*c[2], .05), (*c[2], h), (*c[3], h)]]); m = (c[0]+c[1])/2, (c[2]+c[3])/2; G.quads('net', [[(*m[0], .05), (*m[1], .05), (*m[1], h), (*m[0], h)]])
    q = Polygon([(-26.1, 118.8), (-29.4, 117.9), (-28.9, 115.4), (-25.7, 116.2)]); G.prism(q, 0, 1.95, 'sheetgrey'); G.prism(q.buffer(.25, join_style='mitre'), 1.95, 2.03, 'tinrust', 'tinrust', 'tinrust'); G.hexa('void', [[(-26.35, 118.76, 1.0), (-27.1, 118.56, 1.0), (-27.1, 118.6, 1.0), (-26.35, 118.8, 1.0), (-26.35, 118.76, 1.7), (-27.1, 118.56, 1.7), (-27.1, 118.6, 1.7), (-26.35, 118.8, 1.7)]])
    # -------------------------------------------------------------- slab path to the canteen
    s = np.arange(.2, WALKN.length-.2, .34); p = shapely.get_coordinates(shapely.line_interpolate_point(WALKN, s)); q = shapely.get_coordinates(shapely.line_interpolate_point(WALKN, s+.05)); t = (q-p)/np.linalg.norm(q-p, axis=1)[:, None]; nrm = np.c_[-t[:, 1], t[:, 0]]; C = []
    for i in range(len(s)):
        for j in (-1, 0, 1):
            o = p[i]+nrm[i]*(j*.64+(i % 3-1)*.20+rng.uniform(-.015, .015)); w, l = .30, .15; C.append([(*(o+nrm[i]*a*w+t[i]*b*l), z) for z in (-.05, .035) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    G.hexa('slab', np.array(C), 'xXyYZ')
    # -------------------------------------------------------------- canteen pavilion: red tiled sheet roof on log posts, brick walls, counter
    x0, y0, x1, y1 = PAV.bounds; e = 1.3; ze, zr = 2.75, 4.75; w = (y1-y0)/2+e; ym = (y0+y1)/2; A, B, C_, D = (x0-e, y0-e, ze), (x1+e, y0-e, ze), (x1+e, y1+e, ze), (x0-e, y1+e, ze); M0, M1 = (x0-e+w*.9, ym, zr), (x1+e-w*.9, ym, zr)
    G.quad('redtile', A, B, M1, M0); G.quad('redtile', C_, D, M0, M1); G.tris('redtile', [[B, C_, M1], [D, A, M0]]); G.quad('sheetgrey', *[(a, b, c-.05) for a, b, c in (D, C_, B, A)])
    for x in np.linspace(x0-.6, x1+.6, 6): G.cyl('log', x, y0-.7, .12, 0, ze+.1, 9, r1=.10); G.beam('log', (x, y0-e, ze+.02), (x, y1+e, ze+.02), .09, .12)
    G.box('precast', x0-1.1, y0-1.2, -.1, x1+1.1, y1+.4, .18); G.box('brickred', x0, y1-.25, .1, x1, y1, ze); G.box('brickred', x0, y0+2.6, .1, x0+.25, y1, ze); G.box('brickred', x1-.25, y0-.3, .1, x1, y1, ze); G.box('white', x0+.4, y0+2.7, .1, x1-1.6, y0+3.1, 1.12); G.boxes('void', [(x, y0+2.68, .16, x+.09, y0+2.7, 1.06) for x in np.arange(x0+.45, x1-1.7, .2)]); G.box('frame', x0+.35, y0+2.6, 1.12, x1-1.55, y0+3.15, 1.18); G.box('glass', x0+1.5, y0+2.75, 1.18, x0+4.5, y0+3.05, 1.75)
    G.box('inner', x0+.2, y1-1.1, .1, x1-.3, y1-.3, 2.2)
    for x, y, r in ((-23.4, 160.0, .2), (-31.5, 159.6, .1), (-36.4, 163.0, 1.5)):              # wooden tables with benches
        cs, sn = np.cos(r), np.sin(r); f = lambda a, b, z: (x+a*cs-b*sn, y+a*sn+b*cs, z); bx_ = lambda a0, a1, b0, b1, z0, z1: G.hexa('wood', [[f(a, b, z) for z in (z0, z1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]])
        bx_(-1.3, 1.3, -.38, .38, .74, .79); [bx_(-1.3, 1.3, o-.15, o+.15, .43, .47) for o in (-.8, .8)]; [bx_(a-.04, a+.04, -.8, .8, .35, .43) for a in (-1.1, 1.1)]; [bx_(a-.04, a+.04, o-.04, o+.04, 0, .74 if abs(o) < .5 else .43) for a in (-1.1, 1.1) for o in (-.8, -.3, .3, .8)]
    P = np.array([(-39.4, 158.4), (-33.6, 158.3), (-27.6, 158.2), (-23.3, 158.2)]); P2 = np.array([(-21.2, 160.8), (-21.0, 167), (-20.8, 173.7)])   # wire fence round the canteen yard, gate between
    for Q in (P, P2):
        for a, b in zip(Q[:-1], Q[1:]): u = np.linspace(0, 1, max(2, int(np.hypot(*(b-a))/2.6)+1))[:, None]; p = a+(b-a)*u; G.cyl('steelgrey', p[:, 0], p[:, 1], .045, 0, 2.6, 8); G.beam('steelgrey', (*a, 2.55), (*b, 2.55), .05); G.beam('steelgrey', (*a, .15), (*b, .15), .04); G.quads('meshgrey', [[(*a, .1), (*b, .1), (*b, 2.55), (*a, 2.55)]])
        leaves(LS(Q).buffer(.5), .2, 3.0, (.5, 1.0), 1, 1.7)
    y0_, y1_, xf, xb = 159.4, 164.2, -36.0, -39.2; G.box('brickred', xb, y0_, 0, xb+.25, y1_, 3.0); G.box('brickred', xb, y0_, 0, xf, y0_+.25, 3.0); G.box('brickred', xb, y1_-.25, 0, xf, y1_, 3.0); G.box('concrete', xb-.1, y0_-.1, 3.0, xf+.1, y1_+.1, 3.14); an = np.linspace(0, np.pi, 13); yc_, ra = (y0_+y1_)/2, 1.7
    for m0, m1 in ((y0_, yc_-ra), (yc_+ra, y1_)): G.box('brickred', xf-.3, m0, 0, xf, m1, 3.0)
    for a, b in zip(an[:-1], an[1:]): u0, u1 = yc_-ra*np.cos(a), yc_-ra*np.cos(b); v0, v1 = 1.05+1.55*np.sin(a), 1.05+1.55*np.sin(b); G.hexa('brickred', [[(xf-.3, u0, v0), (xf, u0, v0), (xf, u1, v1), (xf-.3, u1, v1), (xf-.3, u0, 3.0), (xf, u0, 3.0), (xf, u1, 3.0), (xf-.3, u1, 3.0)]])
    G.box('void', xb+.3, y0_+.3, 0, xb+.35, y1_-.3, 2.9, 'X'); G.box('wood', xb+.5, y0_+.5, .72, xb+1.1, y1_-.5, .78)
    for x, y, h, k in ((-23.0, 171.6, 5.4, 0), (-37.4, 156.9, 4.4, 0), (-28.6, 159.9, 5.6, 0), (-14.0, 168.8, 3.6, 2), (-5.0, 171.6, 3.0, 2), (1.5, 170.9, 6.0, 2), (-38.0, 168.5, 5.0, 2)): TREES.append((x, y, 0, h, k))
    # the young tree that leans over the lawn beside the path
    c_ = np.array([(-14.0, 136.4, -.1), (-13.75, 136.4, .7), (-13.3, 136.35, 1.5), (-12.7, 136.3, 2.35)]); G.beam('bark', c_[:-1], c_[1:], .15); tips = np.array([(-13.4, 136.0, 3.7), (-12.0, 136.9, 3.9), (-10.9, 136.2, 3.1), (-14.3, 136.7, 3.3), (-12.5, 135.2, 4.4)]); G.beam('bark', np.repeat(c_[-1:], 5, 0), tips, .07)
    for q in tips: m = 34; d = rng.normal(0, 1, (m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; r = rng.uniform(.15, .75, m)[:, None]; LEAF.append(np.c_[q+d*r*[1.1, 1.1, .6], d*[1, 1, .5]+[0, 0, .6], rng.uniform(.32, .55, m), np.zeros(m)])
    # -------------------------------------------------------------- boundary walls of the north land
    def bwall(P, h=2.15, pipe=False, inner=1):
        P = np.array(P, float)
        for a, b in zip(P[:-1], P[1:]):
            L = np.hypot(*(b-a)); d = (b-a)/L; n = max(1, round(L/3.2)); o = np.array([-d[1], d[0]])*inner; G.beam('brickred', (*a, h/2-.15), (*b, h/2-.15), .24, h+.3); G.beam('precast', (*a, h+.03), (*b, h+.03), .32, .09); u = a+d*(np.arange(n+1)*L/n)[:, None]; G.beam('concrete', np.c_[u, np.full(n+1, -.2)], np.c_[u, np.full(n+1, h+.16)], .34, .34, up=(*d, 0))
            if pipe: q0, q1 = a+o*.42, b+o*.42; G.beam('redpaint', (*q0, .95), (*q1, .95), .16); G.beam('redpaint', np.c_[u[::2]+o*.42, np.zeros(len(u[::2]))], np.c_[u[::2]+o*.42, np.full(len(u[::2]), .9)], .09)
    bwall([(-33.7, 88), (-34.0, 114.1), (-39.7, 115.5), (-39.9, 150), (-40.1, 174)], 1.9, inner=-1); bwall([(-40.1, 174), (12.6, 174)], pipe=True, inner=-1); bwall([(17.2, 174), (49.5, 174)], inner=-1); bwall([(49.5, 174), (51, 150), (52.4, 139.5), (55.4, 91.6), (61.4, 70.6), (62, 57)], 2.5, inner=-1)
    G.box('doorgrey', 12.7, 173.9, 0, 17.1, 174.0, 2.3)
    leaves(LS([(-32.8, 96), (-33.0, 112)]).buffer(.7), .0, 1.4, (.5, 1.1), 1, .8); leaves(LS([(-38.6, 118), (-38.8, 156)]).buffer(.8), .0, 1.2, (.5, 1.1), 1, .8); leaves(LS([(-15, 173), (10, 173)]).buffer(.45), 0, 1.4, (.35, .7), 1, .5)
    for x, y, h, k in ((-37.4, 118.8, 9.4, 0), (-31.0, 116.2, 6.4, 0), (-38.0, 127, 7.5, 0), (-38.2, 136.5, 8.4, 0), (-38.4, 146, 7, 0), (-31.6, 104, 6.5, 0), (47.0, 60.2, 6, 0), (57.0, 62.5, 7.5, 0), (58.4, 68.4, 6.5, 0),
        (17.8, 101.4, 8.0, 3), (14.4, 98.6, 7.2, 3), (8.0, 105.6, 6.2, 0), (3.2, 103.0, 5.2, 0), (.6, 95.4, 3.8, 0), (-14.4, 106.2, 5.6, 2), (-17.0, 103.6, 5.2, 3), (-15.6, 100.4, 6.4, 0), (-21.4, 92.0, 4.6, 0), (-19.5, 95.6, 5.4, 0), (-18.0, 98.6, 4.2, 2), (-31.6, 77.0, 4.8, 0), (-29.2, 80.0, 3.6, 0), (-24.6, 90.0, 5.8, 3), (-9.6, 113.6, 4.4, 0), (-4.4, 145.8, 6.2, 0), (3.2, 145.6, 5.4, 0), (-.7, 151.8, 5.8, 2), (-15.6, 110.4, 5.4, 4), (-15.0, 111.2, 4.8, 4), (-16.0, 109.2, 5.0, 4)): TREES.append((x, y, 0, h, k))
    RT = shapely.union_all([REDW, WAYN, LOOP, WALKN.buffer(1.1)]).buffer(.45); leaves(LS([(-15.0, 108.4), (-10.4, 109.6)]).buffer(.8), 0, 3.2, (.6, 1.1), 1, 1.2); leaves(Polygon([(-12, 100), (12, 98), (12, 110), (-5, 112)]).difference(RT), 0, .35, (.6, 1.3), 1, .8); leaves(Polygon([(-6, 114.5), (11, 114.5), (11, 119.5), (-6, 121)]).difference(RT), 0, .5, (.35, .7), 1, .4)
    leaves(LS(REDL).offset_curve(2.5).buffer(.75).difference(RT), 0, 3.4, (.5, 1.0), 1, 1.3)          # undergrowth along the brick path
    # -------------------------------------------------------------- football field: grass, goals, tall green fence, floodlights
    c = np.array(FIELD.exterior.coords); hf = 7.4
    for a, b in zip(c[:-1], c[1:]):
        L = np.hypot(*(b-a)); n = max(1, round(L/4.4)); u = np.linspace(0, 1, n+1)[:, None]; p = a+(b-a)*u; G.cyl('greenpost', p[:, 0], p[:, 1], .06, -.1, hf, 8); [G.beam('greenpost', (*a, z), (*b, z), .055) for z in (.12, 2.45, 4.9, hf)]; G.quads('meshgreen', [[(*a, .1), (*b, .1), (*b, hf), (*a, hf)]])
        for q in p[1:-1:3]: d = np.array([-(b-a)[1], (b-a)[0]])/L; G.beam('greenpost', [(*(q-d*.55), 0), (*(q-d*.55), 0), (*(q-d*.55), 1.2)], [(*(q-d*.55), 2.45), (*q, 1.2), (*q, 2.4)], .05)
    for a, b in ((c[1], c[2]), (c[2], c[3]), (c[3], c[4]), (c[4], c[5])): G.beam('brickred', (*(a+(b-a)*.004), 1.05), (*(b-(b-a)*.004), 1.05), .22, 2.3); G.quads('netgreen', [[(*a, 2.2), (*b, 2.2), (*b, 4.6), (*a, 4.6)]])
    A_ = np.radians(5.5); D_ = np.array([np.sin(A_), -np.cos(A_)]); S_ = np.array([np.cos(A_), np.sin(A_)]); mid = np.array([-67.3, -57.2])
    for k in (-1, 1):                                   # goals: 5 x 2.1 m, white posts, slack net
        g = mid+D_*k*18.6; a, b = g-S_*2.5, g+S_*2.5; r = D_*k*1.35; G.beam('white', [(*a, 0), (*b, 0), (*a, 2.1)], [(*a, 2.1), (*b, 2.1), (*b, 2.1)], .10); G.beam('white', [(*a, 2.1), (*b, 2.1), (*(a+r), 0)], [(*(a+r), 0), (*(b+r), 0), (*(b+r), 0)], .05)
        G.quads('net', [[(*a, 2.1), (*b, 2.1), (*(b+r), .02), (*(a+r), .02)]]); G.tris('net', [[(*a, 0), (*a, 2.1), (*(a+r), 0)], [(*b, 0), (*b, 2.1), (*(b+r), 0)]])
    for x, y in ((-54.6, -36.0), (-50.6, -74.5), (-79.0, -76.6), (-88.2, -40.2)):
        d = mid-(x, y); d /= np.hypot(*d); G.cyl('greenpost', x, y, .09, 0, 9.4, 9, r1=.06); G.beam('steel', (x-d[1]*.7, y+d[0]*.7, 9.4), (x+d[1]*.7, y-d[0]*.7, 9.4), .08); [G.beam('steel', (x+d[1]*k-d[0]*.04, y-d[0]*k-d[1]*.04, 9.55), (x+d[1]*k+d[0]*.08, y-d[0]*k+d[1]*.08, 9.45), .42, .3) for k in (-.5, .5)]; LAMP.append((x+d[0]*.12, y+d[1]*.12, 9.45, .34, .2, d[0]*.72, d[1]*.72, -.69, -3.0))
    G.box('signgreen', -62.6, -33.7, 1.5, -61.0, -33.64, 2.4); [G.box('greenpost', x-.03, -33.7, 0, x+.03, -33.64, 1.5) for x in (-62.4, -61.2)]
    # -------------------------------------------------------------- the wood in the south, with a clearing and a sheet-roofed hut
    x0, y0, x1, y1 = 13.6, -103.6, 18.6, -93.2; G.box('shedwall', x0, y0, 0, x1, y1, 2.9, 'xXyY'); z0, z1 = 2.9, 4.1; xm = (x0+x1)/2; G.quad('sheetwhite', (x0-.4, y0-.4, z0), (xm, y0-.4, z1), (xm, y1+.4, z1), (x0-.4, y1+.4, z0)); G.quad('sheetwhite', (xm, y0-.4, z1), (x1+.4, y0-.4, z0), (x1+.4, y1+.4, z0), (xm, y1+.4, z1)); G.tris('shedwall', [[(x0, y0, z0), (x1, y0, z0), (xm, y0, z1)], [(x1, y1, z0), (x0, y1, z0), (xm, y1, z1)]]); G.box('doorgrey', x1, -100, 0, x1+.03, -98.9, 2.1)
    wood = Polygon([(16, -88.5), (61, -86.8), (59.3, -91), (57.8, -98.4), (53, -98.8), (49.6, -105.4), (44, -104.2), (37, -104.2), (29, -108.2), (21, -113), (14.4, -115.6), (14, -105.5), (20, -92.5)]).difference(shapely.union_all([CLEAR.buffer(.5), HUTS.buffer(1.4), RED])); a, b, c_, d_ = wood.bounds; P = []
    for _ in range(4000):
        x, y = rng.uniform(a, c_), rng.uniform(b, d_)
        if len(P) > 61: break
        if shapely.contains_xy(wood, x, y) and all((x-u)**2+(y-v)**2 > 8.5 for u, v in P): P.append((x, y))
    TREES.extend([(x, y, 0, rng.uniform(6.5, 12.5)*(.62 if y > -96 else 1), 0 if rng.random() < .82 else 2) for x, y in P]); leaves(wood, .0, 1.1, (.8, 1.7), 1, 1.0)
