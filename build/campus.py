"""BRAC University, Merul Badda: the building itself. All numbers in metres, from docs/MEASUREMENTS.md.
Frame: X east, Y north, Z up; origin = middle tower line x column row 0; plaza at z 0."""
import time; t0 = time.time()
from geom import *
G = Geo(); LEAF = []   # LEAF: greenery instances (x, y, z, nx, ny, nz, size, kind)   kinds: 0 vine, 1 shrub, 2 flowers, 3 hanging
rng = np.random.default_rng(3)

TX = [-54., -27., 0., 27., 54.]; HW = 5.05
PAN = [(14.01, 18.05), (18.53, 22.55), (23.02, 26.16), (26.59, 29.73), (30.20, 33.33), (33.80, 36.93), (37.40, 40.54), (40.98, 44.11), (44.55, 47.73)]
FL = [13.92, 18.44, 22.84, 26.43, 30.01, 33.60, 37.19, 40.80, 44.40]; ZB, ZR, ZT = 12.35, 49.0, 49.55
FIN = np.linspace(-4.44, 4.53, 16)
OUT = Polygon([(-59, 50.7), (59, 50.7), (59, 9.3), (61.4, 9.3), (61.4, -49), (59, -49), (59, -59.9), (22, -59.9), (22, -49), (19.6, -49), (19.6, -14.7), (-19, -14.7), (-19, -23.7), (-59, -23.7), (-59, 8.6), (-60.8, 8.6), (-60.8, 39.9), (-59, 39.9)])

def vines(axis, at, a0, a1, z0, z1, dens, out, depth=.5, kind=0, size=(.5, .85), top=1.0, streak=.9):
    """Leaf clusters on an upright plane. axis 'x': plane X=at spanning Y; axis 'y': plane Y=at spanning X. out = +-1 facing."""
    n = int(abs(a1-a0)*(z1-z0)*dens); a = rng.uniform(a0, a1, n); z = z0+(z1-z0)*rng.beta(1.25, 1.0, n)
    ph = np.floor((a-a0)/streak); h = np.sin(ph*12.9898)*43758.5453; h -= np.floor(h)          # each strand has its own length
    keep = (z-z0)/(z1-z0) > (h**2)*.55*rng.uniform(.5, 1.1, n); a, z = a[keep], z[keep]; c_ = a0+(np.floor((a-a0)/streak)+.5)*streak; f_ = np.clip((z-z0)/(z1-z0), 0, 1); a = c_+(a-c_)*(.62+.45*f_); k = len(a); d = rng.uniform(-.12, depth*.6, k)+depth*.9*np.clip(.5+.5*np.sin(a*.83+np.sin(z*.37)*1.6)*np.cos(z*.29+a*.21), 0, 1)**2
    nx = rng.normal(0, .35, k); nz = rng.normal(.25, .3, k); sz = rng.uniform(*size, k)*(1+.25*((z-z0)/(z1-z0) > .9)*top)
    if axis == 'x': LEAF.append(np.c_[at+out*d, a, z, np.full(k, out*1.), nx, nz, sz, np.full(k, kind)])
    else: LEAF.append(np.c_[a, at+out*d, z, nx, np.full(k, out*1.), nz, sz, np.full(k, kind)])
def shrubs(x0, y0, x1, y1, z, dens, size=(.7, 1.3), kind=1, dome=.4):
    n = max(1, int((x1-x0)*(y1-y0)*dens)); x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)
    LEAF.append(np.c_[x, y, z+rng.uniform(.05, dome, n), rng.normal(0, .5, n), rng.normal(0, .5, n), np.ones(n), rng.uniform(*size, n), np.full(n, kind)])
TREES = []            # x, y, z, height, kind   kinds: 0 broad, 1 round topiary, 2 feathery, 3 palm, 4 bamboo, 5 frangipani

def rail(x0, y0, x1, y1, z, h=1.05, m='precast', step=.34, t=.1, top=.12):
    """Balustrade: posts and a top bar."""
    L = np.hypot(x1-x0, y1-y0); n = max(2, int(L/step)); u = np.linspace(0, 1, n); x, y = x0+(x1-x0)*u, y0+(y1-y0)*u
    G.boxes(m, np.c_[x-t/2, y-t/2, np.full(n, z), x+t/2, y+t/2, np.full(n, z+h-top)], 'xXyY')
    G.box(m, min(x0, x1)-t/2, min(y0, y1)-t/2, z+h-top, max(x0, x1)+t/2, max(y0, y1)+t/2, z+h)

# ================================================================ towers
def tower(cx, s, yw, yf, back, flank_out=0, back_out=None):
    """One tower end. s=+1 faces north, -1 south. yw: main wall line, yf: front of the fins, back: where its side walls stop inside.
    Checked against close-up photos: per storey a solid band on top, three rows of openings below, plain upright fins, smooth edges."""
    F = lambda d: yf-s*d                       # d metres behind the fin fronts
    y_ch = F(.55); y_gl = F(1.2)
    for sx in (-1, 1): G.box('concrete', cx+sx*HW, y_ch, ZB, cx+sx*(HW-.55), back_out if sx == flank_out and back_out is not None else back, 48.35, 'xXyYz')         # side walls, smooth and continuous
    G.box('glass', cx-4.5, y_gl, 14.01, cx+4.5, y_gl-s*.05, 47.9, 'yY'); G.box('concrete', cx-4.5, y_ch, ZB, cx+4.5, F(1.3), 14.01)
    B_, C_ = [], []
    for i, (z0, z1) in enumerate(PAN):
        zt = z0+2.46; up = PAN[i+1][0] if i < 8 else 48.2
        G.box('concrete', cx-4.5, y_ch, zt, cx+4.5, y_gl, z1); G.box('concrete', cx-4.5, y_ch, z1, cx+4.5, y_gl, up)  # band above the windows, then the plain joint
        for z in (zt, z0+1.67, z0+.88): B_.append((cx-4.5, min(F(.03), y_gl), z-.045, cx+4.5, max(F(.03), y_gl), z+.045))
        for f in FIN: C_.append((cx+f-.0625, min(yf, y_gl), z0-.02, cx+f+.0625, max(yf, y_gl), z1-.08))
    G.boxes('concrete', B_, 'yYzZ'); G.boxes('concrete', C_)
    # outside flank: three pairs of slit windows with angled blades per storey
    if flank_out:
        xo = cx+flank_out*HW
        for z0, z1 in PAN:
            for d in (5.2, 6.5, 8.35, 9.7, 11.3, 12.5):
                y = F(d); G.box('glass', xo+flank_out*.012, y-.24, z0+.05, xo-flank_out*.02, y+.24, z1-.05, 'xXyYzZ')
                G.beam('concrete', (xo-flank_out*.02, y-s*.3, (z0+z1)/2), (xo+flank_out*.62, y+s*.30, (z0+z1)/2), z1-z0-.1, .1, up=(s*.7, -flank_out*.7, 0)) if False else G.hexa('concrete', [_blade(xo, y, flank_out, s, z0+.05, z1-.05)])
def _blade(x, y, o, s, z0, z1):
    a = np.array([x-o*.02, y-s*.27]); b = np.array([x+o*.55, y+s*.22]); d = (b-a)/np.linalg.norm(b-a); n = np.array([-d[1], d[0]])*.05
    r = [a-n, b-n, b+n, a+n]; r = r if (d[0]*n[1]-d[1]*n[0]) > 0 else r[::-1]
    return [(*p, z0) for p in r]+[(*p, z1) for p in r]

for i, cx in enumerate(TX): tower(cx, 1, 50.7, 55.1, 33.0, -1 if i == 0 else 1 if i == 4 else 0, 41.4)
tower(-54, -1, -23.7, -28.1, -6., -1, -12.2); tower(-27, -1, -23.7, -28.1, -6., 0); tower(0, -1, -14.7, -19.2, 3.)
tower(27, -1, -59.9, -64.3, -44., -1); tower(54, -1, -59.9, -64.3, -44., 1, -49.9)

# balconies/planter boxes stepping up the inner flanks of every tower
def balconies(cx, sx, s, yw, yf, flowers=False):
    xo = cx+sx*HW; y0, y1 = yf-s*1.6, yw-s*.6
    for i, z in enumerate(FL[2:]+[48.0]):
        a, b = sorted((y0, y1)); G.box('concrete', xo, a, z-.35, xo+sx*1.75, b, z-.05)
        G.box('concrete', xo+sx*1.6, a, z-.35, xo+sx*1.75, b, z+1.15); G.box('concrete', xo, y0, z-.35, xo+sx*1.75, y0-s*.14, z+(1.15 if i % 2 else .35))
        if i % 2 == 0 and z < 47: G.boxes('frame', [(xo+sx*.12+sx*q-.02, y0-s*.05-.02, z+.3, xo+sx*.12+sx*q+.02, y0-s*.05+.02, z+1.1) for q in np.arange(0, 1.5, .14)], 'xXyY')
        if z < 47: G.box('glass', xo+sx*.02, y0-s*.8, z, xo+sx*.03, y1+s*.3, z+2.3, 'xX')
        if flowers: shrubs(min(xo, xo+sx*1.7), a, max(xo, xo+sx*1.7), b, z+.4, 5.5, (.5, .95), 2, 1.1); shrubs(min(xo, xo+sx*1.7), a, max(xo, xo+sx*1.7), b, z+.3, 4, (.5, .9), 1, .9)
for i, cx in enumerate(TX):
    if i > 0: balconies(cx, -1, 1, 50.7, 55.1)
    if i < 4: balconies(cx, 1, 1, 50.7, 55.1)
balconies(-54, 1, -1, -23.7, -28.1); balconies(-27, -1, -1, -23.7, -28.1); balconies(-27, 1, -1, -23.7, -28.1); balconies(0, -1, -1, -14.7, -19.2); balconies(0, 1, -1, -14.7, -19.2)
balconies(27, 1, -1, -59.9, -64.3); balconies(54, -1, -1, -59.9, -64.3); balconies(27, -1, -1, -52.0, -57.6, True)

# ================================================================ bays between towers
def curtain(x0, x1, y, s, z0, z1, ribbons, m='panel', ledge=True, step=.746):
    """Metal-panel curtain wall with ribbon windows [(z0,z1)...], mullions and thin sun-shade ledges. Faces s."""
    n = max(1, round((x1-x0)/step)); xs = np.linspace(x0, x1, n+1); cuts = [z0]+[z for r in ribbons for z in r]+[z1]
    for i in range(len(cuts)-1): G.box('glass' if i % 2 else m, x0, y-s*(.10 if i % 2 else 0), cuts[i], x1, y-s*.35, cuts[i+1], 'yYzZ')
    G.boxes('frame', [(x-.03, min(y+s*.09, y-s*.1), z0, x+.03, max(y+s*.09, y-s*.1), z1) for x in xs], 'xXyY')
    for a, b in ribbons:
        for z in (a, (a+b)/2, b): G.box('frame', x0, y-s*.1, z-.035, x1, y+s*(.42 if ledge and z != (a+b)/2 else .1), z+.035)
    for z in (z0, z1): G.box('frame', x0, y-s*.1, z-.05, x1, y+s*.1, z+.05)
def terrace(x0, x1, y, s, z, deep, planters=True, trees=2):
    """Open garden terrace: slab, glass rail, concrete planters, trees."""
    ya, yb = sorted((y, y-s*deep)); G.box('inner', x0, ya, z-.5, x1, yb, z)
    n = round((x1-x0)/.746); G.boxes('frame', [(x-.025, y-s*.08-.03, z, x+.025, y-s*.08+.03, z+1.15) for x in np.linspace(x0, x1, n+1)], 'xXyY'); G.box('frame', x0, y-s*.13, z+1.12, x1, y-s*.03, z+1.18); G.box('pane', x0, y-s*.09, z+.05, x1, y-s*.07, z+1.1, 'yY')
    if planters:
        w = (x1-x0); c = (x0+x1)/2
        for k in (-1, 1):
            px = c+k*w*.24; hw = min(2.6, w*.19); yy = y-s*2.5
            G.hexa('precast', [[(px+u*(hw+.25), yy+v*1.35, z) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(px+u*hw, yy+v*1.1, z+1.0) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], 'xXyYZ')
            shrubs(px-hw+.2, yy-.9, px+hw-.2, yy+.9, z+1.0, 5.5, (.6, 1.3), 1, .7)
            if trees: TREES.append((px+rng.uniform(-.6, .6), yy, z+.9, rng.uniform(3.2, 5.0), 2 if rng.random() < .6 else 0))
def theatre(x0, x1, y, s, z0, z1, deep=17, bands=False):
    """Hanging lecture theatre as in the photos: a glass front that leans out at the top and narrows upwards from about a third of
    its height, 14 panes wide, solid rows at the bottom and near the top (bands=True: two storeys of ribbon windows), side facets
    folding back, side walls of ribbed sheet, a pale slab with a garden on top."""
    c, hw, yt, yb, T, W1 = (x0+x1)/2, (x1-x0)/2, y-s*.9, y-s*5.2, .30, .56; back = y-s*deep
    w = lambda v: 1. if v <= T else 1-(1-W1)*(v-T)/(1-T); q = lambda u, v: np.array([c+u*hw, yb+(yt-yb)*v, z0+(z1-z0)*v])
    rows = [(0, .115, 0), (.115, .20, 1), (.20, .36, 1), (.36, .49, 0), (.49, .575, 1), (.575, .735, 1), (.735, .87, 0), (.87, 1, 1)] if bands else [(0, .11, 0), (.11, .215, 1), (.215, .36, 1), (.36, .475, 1), (.475, .58, 1), (.58, .73, 1), (.73, .865, 0), (.865, 1, 1)]
    N = np.cross(q(1, 0)-q(-1, 0), q(-1, 1)-q(-1, 0)); N = N/np.linalg.norm(N)*(1 if N[1]*s > 0 else -1); off = N*.06
    for v0, v1, g in rows:
        for a, b in ((v0, min(v1, T)), (max(v0, T), v1)):
            if b-a > 1e-6: P = (q(-w(a), a), q(w(a), a), q(w(b), b), q(-w(b), b)); G.quad(('hallglass' if bands else 'glass') if g else 'panel', *(P if s < 0 else P[::-1]))
    for u in np.linspace(-1, 1, 15): v = 1. if abs(u) <= W1 else T+(1-abs(u))/(1-W1)*(1-T); G.beam('frame', q(u, 0)+off, q(u, v)+off, .06, .13, up=N)
    for v in [r[0] for r in rows]+[1.]: G.beam('frame', q(-w(v), v)+off, q(w(v), v)+off, .13 if v in (0, 1) else .065, .065, up=(0, 0, 1))
    for k in (-1, 1): G.beam('frame', q(k, 0)+off*1.6, q(k, T)+off*1.6, .17, .2, up=N); G.beam('frame', q(k, T)+off*1.6, q(k*W1, 1)+off*1.6, .19, .22, up=N)
    ya, yc = sorted((yb-s*.02, back)); G.box('inner', x0, ya, z0-.45, x1, yc, z0); G.box('inner', x0, min(yt, back), z1, x1, max(yt, back), z1+.45); G.box('precast', x0-.05, min(yt, yt+s*.12), z1+.02, x1+.05, max(yt, yt+s*.12), z1+.50, 'xXyYzZ')
    for k in (-1, 1):                              # side facets and side walls, one sheet each, facing outwards
        A, B, C = q(k, T), q(k*W1, 1), np.array([c+k*hw, yt-s*3.8, z1]); n = np.cross(B-A, C-A); f = [A, B, C] if n[0]*k > 0 else [A, C, B]; G.tris('glass', [f])
        for u in (.33, .66): G.beam('frame', A+(B-A)*u, A+(C-A)*u, .05)
        S_ = [(yb, z0), tuple(A[1:]), (yt-s*3.8, z1), (back, z1), (back, z0)]; x = c+k*hw; S_ = [(x, *p) for p in S_]; n = np.cross(np.subtract(S_[2], S_[0]), np.subtract(S_[3], S_[0])); S_ = S_ if n[0]*k > 0 else S_[::-1]; G.tris('ribs', [[S_[0], S_[i], S_[i+1]] for i in range(1, 4)])
    G.box('ribs', x0, min(back, back-s*.1), z0-.45, x1, max(back, back-s*.1), z1+.45); terrace(x0, x1, yt, s, z1+.5, 6.5)
def corridors(x0, x1, y0, y1, floors, skip=()):
    """Galleries on both sides of a bay running deep into the building: slab, ribbed balustrade, wall with doors and windows."""
    for z in floors:
        for sx, x in ((1, x0), (-1, x1)):
            G.box('inner', x, y0, z-.55, x+sx*2.5, y1, z); G.box('ribs', x+sx*2.42, y0, z-.55, x+sx*2.55, y1, z+1.1)
            G.box('inner', x, y0, z, x+sx*.02, y1, z+3.1, 'xX')
            for yy in np.arange(y0+2, y1-3, 4.5): G.box('glass', x+sx*.03, yy, z+.9, x+sx*.05, yy+2.8, z+2.5, 'xX')
def screen(x0, x1, y, s, z0, z1): G.box('ribs', x0, y, z0, x1, y-s*.25, z1)

GAP = [(-54+HW, -27-HW), (-27+HW, -HW), (HW, 27-HW), (27+HW, 54-HW)]
CW = [(14.75, 16.2), (19.25, 20.75)]
def bay(k, s, yw, low, th=None, extra=(), reach=24., vz=24.0, bands=False):
    """k: which gap, s: facing, yw: wall line, low: top of the lower curtain wall, th: theatre (z0,z1)."""
    x0, x1 = GAP[k]; y = yw+s*.35; xa, xb = x0+2.7, x1-2.7
    terrace(x0, x1, y, s, low+.05, 9.0)
    for sx, x in ((1, x0+2.6), (-1, x1-2.6)):   # green walls lining the bay, 4.4 m deep, with dark fins
        ya, yb = sorted((y+s*.3, y-s*4.3)); G.boxes('vinefin', [(x-.5 if sx > 0 else x-.1, q-.04, vz, x+.1 if sx > 0 else x+.5, q+.04, 49.6) for q in np.arange(ya, yb, .75)], 'xXyY')
        vines('x', x+sx*.12, ya, yb+.2, vz, 50.0, 8.0, sx, .55, size=(.36, .62)); vines('x', x-sx*.42, ya, yb, vz, 50.0, 4.5, -sx, .45, size=(.36, .62)); vines('y', y+s*.3, x-.7, x+.7, vz-1.5, 50.2, 15.0, s, .7, size=(.36, .62))
    if th: theatre(xa+.35, xb-.35, y-s*.2, s, *th, bands=bands)
    for e in extra: screen(xa, xb, yw-s*1.5, s, e, e+1.5); G.box('inner', x0, yw-s*1.5, e-.4, x1, yw-s*5, e)
# south
bay(0, -1, -23.7, 24.0, (28.8, 38.0), (44.2,)); curtain(*GAP[0], -23.9, -1, ZB, 24.0, CW)
bay(1, -1, -14.7, 27.6, (32.3, 41.6), bands=True); curtain(GAP[1][0], GAP[1][1], -14.9, -1, 20.9, 27.6, [(22.9, 24.6)])
bay(2, -1, -14.7, 24.0, (28.8, 38.0))
for k in (1, 2):                                 # open decks with panel fronts, dark gaps between
    for a, b in (((ZB, 14.9), (16.2, 19.3)) if k == 1 else ((ZB, 14.9), (16.2, 19.3), (20.8, 24.0))): curtain(*(GAP[k] if k == 1 else (HW, 19.0)), -14.9, -1, a, b, [])
curtain(*GAP[3], -60.1, -1, ZB, 24.0, CW); bay(3, -1, -59.9, 24.0); curtain(*GAP[3], -60.0, -1, 28.8, 38.2, [(31.1, 32.7), (35.0, 36.5)]); terrace(*GAP[3], -60.0, -1, 38.25, 9.0); G.box('inner', GAP[3][0], -59.7, 28.5, GAP[3][1], -46, 28.8); G.box('inner', GAP[3][0], -59.4, 28.8, GAP[3][1], -46., 38.0, 'yY')
# north (theatre heights read from the drone video and section D-D)
for k, low, th, ex in ((0, 24.0, (32.5, 41.7), ()), (1, 24.0, (29.1, 38.7), ()), (2, 27.4, (33.0, 42.5), ()), (3, 24.0, None, (43.2,))):
    bay(k, 1, 50.7, low, th, ex, bands=k != 1); curtain(*GAP[k], 50.9, 1, ZB, low, CW)
    for x in np.linspace(GAP[k][0]+4, GAP[k][1]-4, 3): G.box('frame', x-.6, 51.02, 17.4, x+.6, 51.06, 17.9)

# ================================================================ inside: stacks of rooms, galleries, stairs (seen through the bays)
for cx, y0, y1 in ((-54, -23, 50), (-27, -23, 50), (0, -14, 50), (27, -59, 50), (54, -59, 50)):
    G.box('inner', cx-HW+.6, y0, ZB+.1, cx+HW-.6, y1, 48.9, 'xXyY')
for k, y0, y1 in ((0, -18, 45), (1, -9, 45), (2, -9, 45), (3, -46, 45)): corridors(GAP[k][0], GAP[k][1], y0, y1, FL[3:])
low = OUT.buffer(-1.6, join_style='mitre'); G.prism(low, ZB+.05, 22.8, 'void', 'inner', None, 6)
for k in range(4):                               # cross stairs and bridges in the open core
    x = (GAP[k][0]+GAP[k][1])/2; yy = 4. if k < 3 else -8.
    for i, z in enumerate(FL[2:-1]):
        d = 1 if i % 2 else -1; y0 = yy-d*4.6; y1 = yy+d*4.6; st = 22; q = np.arange(st)/st
        ya, yb = y0+(y1-y0)*q, y0+(y1-y0)*(q+1/st); za = z+3.6*q
        G.boxes('inner', np.c_[np.full(st, x-1.8), np.minimum(ya, yb), za-.25, np.full(st, x+1.8), np.maximum(ya, yb), za+3.6/st])
        for sx in (-1.85, 1.85): G.hexa('inner', [[(x+sx+e, yy_, zz) for zz_ in (0, 1) for e, yy_, zz in ((-.05, y0, (z-.3, z+1.0)[zz_]), (.05, y0, (z-.3, z+1.0)[zz_]), (.05, y1, (z+3.3, z+4.6)[zz_]), (-.05, y1, (z+3.3, z+4.6)[zz_]))]])
        G.box('inner', GAP[k][0]+2.4, y1, z+3.05, GAP[k][1]-2.4, y1+d*4., z+3.6)
a = np.linspace(0, 2*np.pi*5.2, 260); hx, hy = 40.4+2.1*np.cos(a), -52.+2.1*np.sin(a); hz = 24.2+a/(2*np.pi)*3.6   # helical stair, bay D
for r in (2.35,): p = np.c_[40.4+r*np.cos(a), -52+r*np.sin(a), hz-.35]; G.strip('precast', p, p+[0, 0, 1.5]); p2 = np.c_[40.4+(r-.1)*np.cos(a), -52+(r-.1)*np.sin(a), hz-.35]; G.strip('precast', p2, p2+[0, 0, 1.5], flip=True); G.strip('precast', p+[0, 0, 1.5], p2+[0, 0, 1.5], False)
p = np.c_[40.4+.7*np.cos(a), -52+.7*np.sin(a), hz-.1]; G.strip('precast', np.c_[40.4+2.3*np.cos(a), -52+2.3*np.sin(a), hz-.1], p); G.strip('precast', np.c_[40.4+2.3*np.cos(a), -52+2.3*np.sin(a), hz-.28], p-[0, 0, .18], flip=True)

# ================================================================ long east and west sides
def greenwall(x, s, y0, y1):
    """Tall vertical fins every 0.9 m with climbers; the wall sits 1.2 m behind."""
    i_ = .9 if y1-y0 > 26 and abs(x) > 50 else 0; G.box('panel', x, y0+i_, ZB, x-s*.2, y1-i_, ZT, 'xXyYzZ')          # the ends of the long walls carry planted boxes: greenend()
    for z0, z1 in PAN: G.box('glass', x+s*.01, y0+i_+.3, z0+.9, x-s*.1, y1-i_-.3, z1-.5, 'xX')
    n = round((y1-y0)/.9); G.boxes('vinefin', [(min(x+s*.35, x+s*1.3), y-.05, ZB+.1, max(x+s*.35, x+s*1.3), y+.05, ZT+.15) for y in np.linspace(y0, y1, n+1)], 'xXyYZ')
    for z0, z1 in PAN: G.box('vinefin', x+s*.05, y0, z0-.12, x+s*1.2, y1, z0-.04)
    vines('x', x+s*1.15, y0-.2, y1+.2, ZB-.6, 50.4, 10.5, s, .6, size=(.38, .68)); vines('x', x+s*.5, y0, y1, ZB+1, 49.5, 1.4, s, .4)
greenwall(-60.8, -1, 8.6, 39.9); greenwall(61.4, 1, -49, 9.3); greenwall(19.6, -1, -49, -14.9); greenwall(-19.0, 1, -23.6, -15.2)
def bluewall(x, s, y0, y1):
    """Curtain wall of blue glass on the long sides, from an aerial photo of the lake side, street photos and the fourth-storey plan:
    glass from slab to slab, panes of .72 and 1.08 m in turn with a wide one on every column line, three grey sunshade blades 0.6 m deep
    on every storey, a pale solid panel 1.8 m either side of each column in the top row, windows hinged at the top."""
    r = np.random.default_rng(int(abs(x)*10+y0)); fl = FL+[48.0]; o = lambda d0, d1: (min(x+s*d0, x+s*d1), max(x+s*d0, x+s*d1))
    G.box('concrete', x+s*.02, y0, ZB, x-s*.5, y1, 13.95); G.box('concrete', x+s*.02, y0, 48.0, x-s*.5, y1, ZT)
    k = np.arange(np.floor(y0/1.8)-1, np.ceil(y1/1.8)+2); E = np.sort(np.r_[1.8*k-.54, 1.8*k+.54]); E = np.r_[y0, E[(E > y0+.2) & (E < y1-.2)], y1]
    for i in range(9):
        z0, z1 = fl[i], fl[i+1]; zt = z1-.32; zs = (z0+.45, z0+1.30, z0+2.15); ya = y0; e = E[E > ya+.05]; e = np.r_[ya, e]
        G.box('blueglass', x-s*.06, ya, z0+.02, x-s*.16, y1, zt+.02, 'xX')
        if i < 8: G.box('concrete', x+s*.12, y0, zt, x-s*.4, y1, z1+.03)
        G.boxes('frame', [(*(q := o(-.06, .03))[:1], y-.022, z0+.03, q[1], y+.022, zt) for y in e[1:-1]], 'xXyY')
        G.boxes('shade', [(o(-.05, .60)[0], ya, z-.028, o(-.05, .60)[1], y1, z+.028) for z in zs]); G.boxes('shade', [(o(-.04, .52)[0], y-.015, z-.11, o(-.04, .52)[1], y+.015, z-.03) for z in zs for y in e[1:-1:2]], 'xXyYz')
        for c in np.arange(-63, 64, 9.):                 # column behind the glass, pale panels beside it
            if ya+.5 < c < y1-.4: G.box('blindgrey', x-s*.052, c-.5, z0+.03, x-s*.03, c+.5, zt-.01, 'xXyY')
            for d in (-1.8, 1.8):
                if ya+.6 < c+d < y1-1.4: G.box('precast', x-s*.052, c+d-.52, zs[2]+.05, x-s*.02, c+d+.52, zt-.01, 'xXyYz')
        n = [j for j in range(len(e)-1) if .5 < e[j+1]-e[j] < .9]; j = 0          # the narrow panes open, in rows
        while j < len(n):
            if r.random() < (.10, .02, .06, .08, .12, .16, .04, .05, .06)[i]:
                rows = [(0, 1), (0, 1), (1,), (0,)][int(r.integers(0, 4))]
                for q in n[j:j+int(r.integers(2, 6))]:
                    for v in rows: ya_, yb_ = e[q]+.04, e[q+1]-.04; zb, z_ = zs[v]+.10, zs[v+1]-.09; w = .24; P = [(x+s*.0, ya_, z_), (x+s*.0, yb_, z_), (x+s*w, yb_, zb), (x+s*w, ya_, zb)]; G.hexa('frame', [[(p[0]-s*.012, p[1]+dy, p[2]) for p, dy in zip(P, (-.03, .03, .03, -.03))]+[(p[0]+s*.010, p[1]+dy, p[2]+.002) for p, dy in zip(P, (-.03, .03, .03, -.03))]]); G.hexa('blueglass', [[(p[0]+s*.012, p[1], p[2]) for p in P]+[(p[0]+s*.030, p[1], p[2]+.004) for p in P]])
                j += int(r.integers(4, 8))
            else: j += 2
def greenend(xw, xg, s, y, e):
    """End of a green wall, which stands 2 m proud of the glass: a concrete return with a window and a planted box on every storey. e: which way it looks."""
    a, b = sorted((xw-s*.1, xg)); G.box('concrete', a, min(y-e*.78, y-e*.98), ZB, b, max(y-e*.78, y-e*.98), ZT, 'xXyYzZ'); f = y-e*.78; fl = FL+[48.0]; c0, c1 = sorted((xw+s*.42, xg-s*.12)); p0, p1 = sorted((xw+s*.02, xg+s*.28))
    for i in range(9):
        z0, z1 = fl[i], fl[i+1]; G.box('glass', c0, min(f, f+e*.02), z0+.62, c1, max(f, f+e*.02), z1-.55, 'yYxXzZ'); m = (c0+c1)/2
        G.boxes('frame', [(q-.03, min(f, f+e*.06), z0+.62, q+.03, max(f, f+e*.06), z1-.55) for q in (c0, m, c1)]); G.boxes('frame', [(c0, min(f, f+e*.055), z-.025, c1, max(f, f+e*.055), z+.025) for z in (z0+1.75, z1-.55)])
        G.box('concrete', p0, min(f+e*.03, y), z0-.34, p1, max(f+e*.03, y), z0+.52); shrubs(p0+.1, min(f+e*.1, y-e*.08), p1-.1, max(f+e*.1, y-e*.08), z0+.5, 13, (.38, .72), 1, .75); vines('y', y+e*.04, p0, p1, z0-.55, z0+.75, 7., e, .35, size=(.3, .5)) if i % 3 != 1 else None
bluewall(-59.05, -1, -11.8, 8.6); bluewall(59.05, 1, 9.3, 38.7)
greenend(-59.05, -60.8, -1, 8.6, -1); greenend(-59.05, -60.8, -1, 39.9, 1); greenend(59.05, 61.4, 1, 9.3, 1); greenend(59.05, 61.4, 1, -49., -1)
for x, s, a, b in ((-59.05, -1, 39.9, 41.4), (59.05, 1, 38.7, 41.4), (59.05, 1, -49.9, -49), (-59.05, -1, -12.2, -11.8)): G.box('concrete', x, a, ZB, x-s*.5, b, ZT)
G.box('concrete', 22, -49, ZB, 22.5, -44, ZT); G.box('concrete', -19.05, -15.2, ZB, -19.5, -14.7, ZT)

# ================================================================ underside and roof deck
shell = unary = shapely.union_all([OUT]+[sbox(cx-HW, 50, cx+HW, 54.5) for cx in TX]+[sbox(cx-HW, -27.5, cx+HW, -23) for cx in (-54, -27)]+[sbox(-HW, -18.6, HW, -14)]+[sbox(cx-HW, -63.7, cx+HW, -59) for cx in (27, 54)])
G.flat('soffit', shell, ZB-.012, False, 3)
# ================================================================ solar canopy
CAN = Polygon([(-62.95, 47.46), (59.35, 47.46), (59.35, 11.4), (63.3, 11.4), (63.3, -61), (18, -61), (18, -16.35), (-17.55, -16.35), (-17.55, -24.3), (-59.06, -24.3), (-59.06, 2), (-62.95, 2)]).difference(sbox(-45.4, 2.35, 18, 28.8))
CORE = shapely.union_all([sbox(36.4, -19.2, 44.9, -6.8), sbox(36.4, -5.2, 44.9, -1.0)]); shapely.prepare(CAN)
CUT = [(-61.0, -38.75), (-37.75, -16.4), (-15.6, 1.85), (2.95, 28.25), (29.4, 47.46)]
PW = 1.06                                         # panel width: the strips nearly touch, as in the newest drone footage
for k in range(14):
    xc = -58.4+9*k
    for a, b in CUT:
        a, b = a+.25, b-.25; ny = max(1, round((b-a)/1.95)); ys = np.linspace(a, b, ny+1)
        for sd in (-1, 1):
            for c in range(4):
                x0, x1 = xc+sd*(c*PW+.01), xc+sd*((c+1)*PW-.012); z0, z1 = 58.15-(c*PW)*.152, 58.15-((c+1)*PW)*.152; lo, hi = min(x0, x1), max(x0, x1)
                cells = shapely.box(lo+.05, ys[:-1]+.05, hi-.05, ys[1:]-.05); ok = shapely.contains(CAN, cells) & ~shapely.intersects(CORE, cells); y0, y1 = ys[:-1][ok]+.012, ys[1:][ok]-.012; n = len(y0)
                if not n: continue
                e = lambda x, y, z: np.stack([np.full(n, x), y, np.full(n, z)], -1); q = np.stack([e(x0, y0, z0), e(x1, y0, z1), e(x1, y1, z1), e(x0, y1, z0)], 1); q = q if sd > 0 else q[:, ::-1]
                G.quads('pv', q); G.quads('pvback', q[:, ::-1]-[0, 0, .05])
        # steel under the panels: ridge, purlins along the strip, little trusses across
        for off, dz in ((0, .08), (-3.9, .72), (3.9, .72), (-1.95, .4), (1.95, .4)):
            seg = shapely.intersection(shapely.LineString([(xc+off, a), (xc+off, b)]), CAN.buffer(-.02).difference(CORE))
            for l in shapely.get_parts(seg):
                if l.length > 1: c = np.array(l.coords); G.beam('steel', (c[0][0], c[0][1], 58.05-dz), (c[-1][0], c[-1][1], 58.05-dz), .1, .16)
        for y in ys[::2]:
            if shapely.contains_xy(CAN, xc, y) and not shapely.intersects(CORE, shapely.Point(xc, y).buffer(1)):
                G.beam('steel', [(xc-3.9, y, 57.38), (xc, y, 58.0), (xc-3.9, y, 57.3), (xc, y, 57.3)], [(xc, y, 58.0), (xc+3.9, y, 57.38), (xc+3.9, y, 57.3), (xc, y, 58.0)], .07, .1)
def lines(P, step, along, z, w, h, m='steel', phase=0.):
    """Beams clipped to the canopy outline."""
    x0, y0, x1, y1 = P.bounds; R_ = np.arange(np.ceil(((y0 if along == 'x' else x0)-phase)/step)*step+phase, (y1 if along == 'x' else x1), step); A = []; B = []
    for v in R_:
        for l in shapely.get_parts(shapely.intersection(P, shapely.LineString([(x0-1, v), (x1+1, v)] if along == 'x' else [(v, y0-1), (v, y1+1)]))):
            if l.length > .5: c = np.array(l.coords); A.append((*c[0], z)); B.append((*c[-1], z))
    if A: G.beam(m, A, B, w, h)
inner = CAN.buffer(-.12, join_style='mitre')
for k in range(-1, 14):
    g_ = shapely.intersection(sbox(-58.4+9*k+4.26, -61, -58.4+9*k+4.74, 47.4), inner).difference(CORE)
    if not g_.is_empty: G.prism(g_, 57.28, 57.33, 'grate', 'grate', 'steel')
for y in (-38.25, -16.0, 2.4, 28.82): g_ = shapely.intersection(sbox(-63, y-.42, 63.4, y+.42), inner).difference(CORE); G.prism(g_, 57.36, 57.41, 'grate', 'grate', 'steel')
lines(inner, 9., 'x', 56.93, .28, .52); lines(inner, 9., 'y', 56.93, .28, .52, phase=4.5); lines(inner, 3., 'x', 57.1, .09, .2)
for q in [CAN.exterior, *CAN.interiors]:           # edge beam, walkway kerb and hand rail; the beam round the opening is shallow
    zc, hb = (.02, .62) if q is CAN.exterior else (.22, .36)
    c = np.array(q.coords)
    for a, b in zip(c[:-1], c[1:]):
        a3, b3 = np.array([*a, 57.0]), np.array([*b, 57.0]); G.beam('steel', a3+[0, 0, zc], b3+[0, 0, zc], .18, hb); n = max(2, int(np.hypot(*(b-a))/2)); u = np.linspace(0, 1, n)[:, None]; p = a3+(b3-a3)*u
        G.beam('frame', p, p+[0, 0, 1.25], .05); [G.beam('frame', a3+[0, 0, h], b3+[0, 0, h], .05) for h in (.55, .9, 1.25)]
for a, b in ((-62.9, 47.3), (59.2, 47.3), (63.2, -60.8)): pass
# ================================================================ light fittings (LAMP: centre, half sizes of a glowing face, facing direction)
LAMP = []
def lamp(x, y, z, a, b, d=(0, 0, -1), k=1.): LAMP.append((x, y, z, a, b, *d, k))
for x in np.arange(-54, 60, 9.):                                  # downlights in the underside of the building
    for y in np.arange(-54, 50, 9.):
        if shapely.contains_xy(OUT.buffer(-2), x+4.5, y+4.5): lamp(x+4.5, y+4.5, ZB-.03, .10, .10, k=.55)
for k, y0, y1 in ((0, -18, 45), (1, -9, 45), (2, -9, 45), (3, -46, 45)):  # strips along the galleries
    for z in FL[2:]:
        for sx, x in ((1, GAP[k][0]), (-1, GAP[k][1])):
            for y in np.arange(y0+3, y1, 9.): lamp(x+sx*1.25, y, z+2.9, .05, .8, k=.55)
for k in range(4):                                                # terraces under the theatres and beams
    for s, yw in ((1, 50.7), (-1, (-23.7, -14.7, -14.7, -59.9)[k])):
        for x in np.linspace(GAP[k][0]+4.5, GAP[k][1]-4.5, 3): lamp(x, yw-s*5.5, 28.3, .3, .06, k=.9)
for x in np.arange(-58.5, 60, 9.):                                # soft lights under the canopy
    for y in np.arange(-49.5, 46, 9.):
        if shapely.contains_xy(CAN.buffer(-3), x+2, y) and not (-51 < x < 22 and -3 < y < 35): lamp(x+2, y, 56.5, .12, .5, k=.5)
# the whole roof sits 0.25 m lower than drawn in roof.py: lawn 49.75, deck 48.40, rails 50.97 (levels read from the front photo)
import roof; DZ = -.25; g0 = Geo(); n1, n2, n3 = len(LEAF), len(TREES), len(LAMP); roof.build(g0, LEAF, TREES, vines, shrubs, rng, OUT, CAN, lamp)
for a in LEAF[n1:]: a[:, 2] += DZ
TREES[n2:] = [(*q[:2], q[2]+DZ, *q[3:]) for q in TREES[n2:]]; LAMP[n3:] = [(*q[:2], q[2]+DZ, *q[3:]) for q in LAMP[n3:]]
for m, v in g0.Q.items(): G.Q.setdefault(m, []).extend([q+[0, 0, DZ] for q in v])
for m, v in g0.T.items(): G.T.setdefault(m, []).extend([q+[0, 0, DZ] for q in v])
for m, v in g0.S.items(): G.S.setdefault(m, []).extend([(q+[0, 0, DZ], n) for q, n in v])
for k, v in g0.B.items(): G.B.setdefault(k, []).extend([(x0, y0, z0+DZ, x1, y1, z1+DZ) for x0, y0, z0, x1, y1, z1 in v])
BAL = [(cx, k, 1, 50.7, 55.1) for i, cx in enumerate(TX) for k in ((-1,) if i == 4 else (1,) if i == 0 else (-1, 1))]+[(-54, 1, -1, -23.7, -28.1), (-27, -1, -1, -23.7, -28.1), (-27, 1, -1, -23.7, -28.1), (0, -1, -1, -14.7, -19.2), (0, 1, -1, -14.7, -19.2), (27, 1, -1, -59.9, -64.3), (54, -1, -1, -59.9, -64.3)]
for cx, sx, s, yw, yf in BAL:                       # one bright lamp under every balcony on the tower flanks, the rows of light seen from the street
    for z in FL[3:]+[48.0]: lamp(cx+sx*(HW+.75), (yw+yf)/2+s*.6, z-.42, .11, .11, k=1.7)
for k, s, yw in ((0, -1, -23.7), (1, -1, -14.7), (2, -1, -14.7), (3, -1, -59.9), (0, 1, 50.7), (1, 1, 50.7), (2, 1, 50.7), (3, 1, 50.7)):      # rows of ceiling lights behind the lower ribbon windows
    for z in (17.2, 21.8):
        for x in np.linspace(GAP[k][0]+1.4, GAP[k][1]-1.4, 7): lamp(x, yw-s*1.9, z, .09, .09, k=.5)
L_ = np.array(LAMP); G.boxes('steel', np.c_[L_[:, 0]-L_[:, 3]-.04, L_[:, 1]-L_[:, 4]-.04, L_[:, 2]+.01, L_[:, 0]+L_[:, 3]+.04, L_[:, 1]+L_[:, 4]+.04, L_[:, 2]+.1], 'xXyYZ')
np.save(R+'/data/lamps_campus.npy', L_.astype(np.float32))

np.savez(R+'/data/campus_leaf.npz', leaf=np.concatenate(LEAF).astype(np.float32), trees=np.array(TREES, np.float32))
if __name__ == '__main__':
    out = G.build(3.2, dict(turf=2, soffit=3, deck=3)); save(R+'/data/campus.npz', out); report(out); print('leaf clusters', sum(map(len, LEAF)), 'trees', len(TREES), 'time %.1fs' % (time.time()-t0))
