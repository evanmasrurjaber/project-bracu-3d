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
    a0, a1 = min(a0, a1), max(a0, a1); W, H = a1-a0, z1-z0; r = np.random.default_rng(int(abs(at*977+a0*131+a1*53+z0*17+out*7)*100) % 2**32)          # every curtain grows its own way
    e = [a0]
    while e[-1] < a1: e.append(e[-1]+streak*r.choice([.38, .65, 1., 1.6, 2.5], p=[.20, .24, .26, .20, .10])*r.uniform(.8, 1.25))
    e = np.array(e); e[-1] = a1; m = len(e)-1; c_, hw = (e[1:]+e[:-1])/2, np.maximum((e[1:]-e[:-1])/2, .05); p = r.uniform(0, 6.283, 8)
    wave = lambda q: np.clip(.5+.32*np.sin(q*.43+p[0])+.28*np.sin(q*1.03+p[1]), 0, 1)          # stretches of several metres that grow longer and thicker than others
    short = r.beta(.75, 2.4, m)*(.30+.42*wave(c_)); lush = np.where(r.random(m) < .09, .22, r.uniform(.62, 1.3, m)); fat = r.uniform(.35, 1.45, m); big = r.uniform(.84, 1.2, m); sway, fr, ph = r.uniform(.05, .34, m)*min(1, H/12), r.uniform(.10, .34, m), r.uniform(0, 6.283, m)
    longer = np.where(r.random(m) < .16, r.uniform(.3, 1.5, m), 0.) if H > 15 else np.zeros(m)          # a few tendrils hang below the others
    n = int(W*H*dens*1.22); a = r.uniform(a0, a1, n); i = np.clip(np.searchsorted(e, a, 'right')-1, 0, m-1); lo = z0-longer[i]; z = lo+(z1-lo)*r.beta(1.25, 1., n); f = (z-lo)/(z1-lo); u = (a-c_[i])/hw[i]
    end = short[i]*r.uniform(.70, 1.08, n)+.07*u*u*r.random(n); thin = np.sin(a*1.27+p[2]+.8*np.sin(z*.31+p[3]))*np.sin(z*.52+p[4]+a*.23)+.55*np.sin(a*.41-z*.27+p[5])          # patches where the wall behind shows through
    ok = (f > end) & ((r.random(n) < lush[i]*np.where(thin < -.80, .38, 1.)) | (f > .93)); a, z, f, i, u, end = a[ok], z[ok], f[ok], i[ok], u[ok], end[ok]; k = len(a)
    a = np.clip(c_[i]+(a-c_[i])*(.50+.62*np.clip((f-end)/.30, 0, 1))+sway[i]*(1-f)*np.sin(z*fr[i]+ph[i])*1.6, a0-.18, a1+.18)          # strands wander and run out to a tip
    if W < 4.5 and H > 6: q = (a0+a1)/2; a = q+(a-q)*np.clip(.80+.40*np.sin(z*.41+p[0])+.30*np.sin(z*1.03+p[1]), .28, 1.5)+.24*np.sin(z*.27+p[2])*(1-f); ok = r.random(k) < np.where(np.sin(z*.74+p[3])+.6*np.sin(z*1.9+p[4]) < -.95, .35, 1.); a, z, f, i, u, end = a[ok], z[ok], f[ok], i[ok], u[ok], end[ok]; k = len(a)          # narrow ones swell and thin out on their way down
    d = r.uniform(-.12, depth*.55, k)+depth*fat[i]*(.30*np.clip(1-u*u, 0, 1)+.75*np.clip(.5+.5*np.sin(a*.83+np.sin(z*.37+p[6])*1.6)*np.cos(z*.29+a*.21+p[7]), 0, 1)**2)
    nx = r.normal(0, .35, k); nz = r.normal(.25, .3, k); sz = r.uniform(*size, k)*big[i]*(1+.25*(f > .9)*top)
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

# balconies up the inner flanks of every tower, the same on every storey; sizes from a film frame with a fitted camera
def balcony(cx, sx, s, yf, zb, zt, zr, door=None):
    """One balcony between the tower and the green strip: a deep concrete band (zb..zt), bars beside the tower and a closed end beside the
    plants up to zr. Its front stands 3.86 m behind the fins of the tower. door: floor height, for the openings in the tower wall."""
    xo = cx+sx*HW; X = lambda d: xo+sx*d; Y = lambda d: yf-s*d; a, b = 3.86, 4.02
    G.box('concrete', X(0), Y(a), zb, X(2.35), Y(b), zt, 'xXyYzZ'); G.box('concrete', X(1.65), Y(a), zt, X(2.35), Y(b), zr, 'xXyYZ'); G.box('concrete', X(2.21), Y(b), zb, X(2.35), Y(8.3), zr, 'xXyYzZ')
    G.box('concrete', X(0), Y(b), zb, X(2.21), Y(8.3), zb+.05, 'z'); G.box('concrete', X(0), Y(b), zt-.15, X(2.21), Y(5.1), zt-.10, 'Z')
    q = np.arange(.09, 1.62, .166); y = Y(a+.08); G.boxes('frame', [(X(d)-.017, y-.017, zt, X(d)+.017, y+.017, zr-.05) for d in q], 'xXyY'); G.box('frame', X(0), y-.03, zr-.05, X(1.65), y+.03, zr, 'xXyYzZ')
    if door is not None: [G.box('glass', X(.06), Y(u), door+.02, X(.075), Y(v), door+2.35, 'xXyY') for u, v in ((4.88, 6.15), (6.95, 8.2))]
BALC = [(TX[k+j], 1-2*j, 1, 55.1, range((4, 3, 4, 3)[k], 9)) for k in range(4) for j in (0, 1)]          # tower, which flank, front, floors: from the garden of the bay upwards
BALC += [(-54, 1, -1, -28.1, range(3, 9)), (-27, -1, -1, -28.1, range(3, 9)), (-27, 1, -1, -28.1, range(1, 9)), (0, -1, -1, -19.2, range(4, 9)), (0, 1, -1, -19.2, range(3, 9)), (27, 1, -1, -64.3, (3, 7, 8)), (54, -1, -1, -64.3, (3, 7, 8))]
for cx, sx, s, yf, floors in BALC:
    for i in floors: balcony(cx, sx, s, yf, FL[i]-1.16, FL[i]+.10, FL[i]+1.30, FL[i])
    balcony(cx, sx, s, yf, 46.95, 48.50, 49.55)
def flowerboxes(cx, sx, y0, y1):
    """Planted boxes on every storey of the west flank of the south-east block, with bougainvillea hanging over the edge."""
    xo = cx+sx*HW; a, b = sorted((xo, xo+sx*1.7))
    for z in FL[2:]+[48.0]:
        G.box('concrete', xo, y0, z-.35, xo+sx*1.75, y1, z-.05); G.box('concrete', xo+sx*1.6, y0, z-.05, xo+sx*1.75, y1, z+.85, 'xXyYZ'); [G.box('concrete', xo, y, z-.05, xo+sx*1.6, y+.14, z+.85, 'yYZ') for y in (y0, y1-.14)]
        if z < 47: G.box('glass', xo+sx*.02, y0+.3, z, xo+sx*.03, y1-.3, z+2.3, 'xX')
        shrubs(a, y0, b, y1, z+.4, 5.5, (.5, .95), 2, 1.1); shrubs(a, y0, b, y1, z+.3, 4, (.5, .9), 1, .9)
flowerboxes(27, -1, -56.0, -51.4)

# ================================================================ bays between towers
def curtain(x0, x1, y, s, z0, z1, storeys=(), pairs=(), singles=(), step=.746):
    """Closed front between two towers, read from the south photograph: sheet metal with one window band per storey. A band starts at the
    floor and is cut by two deep ledges (0.89 and 2.37 m above the floor) and a thin bar between them; on the two tall lower storeys a low
    row of panes stands above the upper ledge. White units fill single panes of the sheet metal, or stand behind the lowest panes. Faces s."""
    n = max(1, round((x1-x0)/step)); xs = np.linspace(x0, x1, n+1); W = [(FL[i]+.02, FL[i]+2.80, i) if i < 2 else (FL[i]+.10, FL[i]+2.37, i) for i in storeys]; cuts = [z0]+[z for w in W for z in w[:2]]+[z1]
    for i in range(len(cuts)-1): G.box('glass' if i % 2 else 'panel', x0, y-s*(.10 if i % 2 else 0), cuts[i], x1, y-s*.35, cuts[i+1], 'yYzZ')
    G.boxes('frame', [(x-.03, min(y+s*.09, y-s*.1), z0, x+.03, max(y+s*.09, y-s*.1), z1) for x in xs], 'xXyY')
    for a, b, i in W:
        for z in [a, FL[i]+1.62]+([b, FL[i]+3.27] if i < 2 else []): G.box('frame', x0, y-s*.1, z-.03, x1, y+s*.1, z+.03)
        for z in (FL[i]+.89, FL[i]+2.37): G.box('frame', x0, y-s*.1, z-.035, x1, y+s*.42, z+.035)
        for j in {0: pairs, 1: singles}.get(i, range(1, n-1, 4)):          # white units, two panes wide or one
            for q in (j,) if i == 1 else (j, j+1):
                d0, d1, za, zb = (0, .06, 3.47, 4.06) if i == 0 else (0, .06, 2.84, 3.23) if i == 1 else (-.085, -.03, .20, .56); ya, yb = sorted((y+s*d0, y+s*d1)); G.box('white', xs[q]+.05, ya, FL[i]+za, xs[q+1]-.05, yb, FL[i]+zb, 'xXzZ'+('y' if s < 0 else 'Y'))
    for z in (z0, z1): G.box('frame', x0, y-s*.1, z-.05, x1, y+s*.1, z+.05)
def glassrail(x0, x1, y, s, z):
    """Clear glass between slim posts under a flat bar, along the front of an open floor at height z."""
    n = round((x1-x0)/.746); G.boxes('frame', [(x-.025, y-s*.08-.03, z, x+.025, y-s*.08+.03, z+1.15) for x in np.linspace(x0, x1, n+1)], 'xXyY'); G.box('frame', x0, y-s*.13, z+1.12, x1, y-s*.03, z+1.18); G.box('pane', x0, y-s*.09, z+.05, x1, y-s*.07, z+1.1, 'yY')
def terrace(x0, x1, y, s, z, boxes=None):
    """Front of a garden floor at height z: glass rail, pale planting boxes right behind it, shrubs and small trees. The floor itself is in halls.py."""
    glassrail(x0, x1, y, s, z); c = (x0+x1)/2
    for a, b in ((c-6.1, c-2.3), (c+2.0, c+6.1)) if boxes is None else boxes:
        q = sbox(a, min(y-s*.62, y-s*2.5), b, max(y-s*.62, y-s*2.5)); G.prism(q, z, z+1.15, 'precast'); G.prism(q.difference(q.buffer(-.12, join_style='mitre')), z+.9, z+1.151, None, 'precast'); G.flat('garden', q.buffer(-.12, join_style='mitre'), z+1.08)
        shrubs(a+.3, q.bounds[1]+.3, b-.3, q.bounds[3]-.3, z+1.1, 6.5, (.55, 1.2), 1, .75); shrubs(a+.3, q.bounds[1]+.2, a+1.5, q.bounds[3]-.3, z+1.2, 5, (.5, .9), 2, .8)
        for t in ((a+b)/2+rng.uniform(-.4, .4),) if b-a < 3 else (a+(b-a)*.28, a+(b-a)*.74): TREES.append((t, y-s*1.55, z+1.05, rng.uniform(3.0, 4.4), 2 if b-a > 3 else 0))
def facing(m, d, *Q):
    """Four-cornered faces turned so that they look towards d."""
    q = np.asarray(Q, float); n = np.cross(q[:, 2]-q[:, 0], q[:, 3]-q[:, 1]); b = n@np.asarray(d, float) < 0; q[b] = q[b][:, ::-1]; G.quads(m, q)
def theatre(x0, x1, y, s, th, bands=False, deep=20.6):
    """Hanging lecture theatre, two storeys high from floor th, from the architects' section and a film frame with a fitted camera. The glass front
    leans out until its top edge stands in line with the wall of the bay; two upright side facets cut its corners off along slanting posts, and the
    grid of panes runs on round the corner. On every storey: a solid row over the edge of the floor, a short and a tall row of glass (bands=False:
    the row in the middle is glass too). The top row is clear glass with no room behind it: it is the barrier of the garden on the roof."""
    c, hw = (x0+x1)/2, (x1-x0)/2; f0, f1, zf = FL[th], FL[th+1], FL[th+2]; Z = [f0-1.13, f0+.06, f0+.94, f1-1.13, f1+.06, f1+.94, zf-1.12, zf+.10, zf+.95]; g_ = 'hallglass'; M = ['panel', g_, g_, 'panel' if bands else g_, g_, g_, 'panel', 'pane']
    z0, H = Z[0], Z[-1]-Z[0]; V = [(z-z0)/H for z in Z]; T, W1 = .145, .487; yt, yb, back = y, y-s*4.3, y-s*deep
    w = lambda v: 1. if v <= T else 1-(1-W1)*(v-T)/(1-T); q = lambda u, v: np.array([c+u*hw, yb+(yt-yb)*v, z0+H*v]); ya = q(0, T)[1]
    e = lambda k, g, v: np.array([c+k*hw*(W1+(1-W1)*g), yt+(ya-yt)*g, z0+H*v]); post = lambda v: 1-(v-T)/(1-T)          # a point on a side facet: g 0 at the top corner, 1 at the side wall
    N = np.cross(q(1, 0)-q(-1, 0), q(-1, 1)-q(-1, 0)); N = N/np.linalg.norm(N)*(1 if N[1]*s > 0 else -1); off = N*.06
    for v0, v1, m in zip(V[:-1], V[1:], M):
        for a, b in ((v0, min(v1, T)), (max(v0, T), v1)):
            if b-a > 1e-6:
                for o in (0, .02) if m == 'pane' else (0,): facing(m, N*(1 if o == 0 else -1), (q(-w(a), a)-N*o, q(w(a), a)-N*o, q(w(b), b)-N*o, q(-w(b), b)-N*o))
    for n in range(-6, 7): u = abs(n/7); G.beam('frame', q(n/7, 0)+off, q(n/7, 1. if u <= W1 else T+(1-u)/(1-W1)*(1-T))+off, .06, .13, up=N)
    for v in V: G.beam('frame', q(-w(v), v)+off, q(w(v), v)+off, .13 if v in (0, 1) else .065, .065, up=(0, 0, 1))
    for k in (-1, 1):                              # posts, side facets, side walls
        G.beam('frame', q(k, 0)+off*1.6, q(k, T)+off*1.6, .17, .2, up=N); G.beam('frame', q(k, T)+off*1.6, q(k*W1, 1)+off*1.6, .19, .22, up=N); n = np.array([k*abs(ya-yt), s*hw*(1-W1), 0]); n /= np.linalg.norm(n); o_ = n*.05
        for v0, v1, m in zip(V[:-1], V[1:], M):
            a = max(v0, T)
            if v1-a > 1e-6:
                for o in (0, .02) if m == 'pane' else (0,): facing(m, n*(1 if o == 0 else -1), (e(k, post(a), a)-n*o, e(k, 1, a)-n*o, e(k, 1, v1)-n*o, e(k, post(v1), v1)-n*o))
                G.beam('frame', e(k, post(v1), v1)+o_, e(k, 1, v1)+o_, .13 if v1 == 1 else .065, .065)
        for j in (4, 5, 6): u = j/7; G.beam('frame', e(k, (u-W1)/(1-W1), T+(1-u)/(1-W1)*(1-T))+o_, e(k, (u-W1)/(1-W1), 1)+o_, .06, .10, up=n)
        G.beam('frame', e(k, 1, T)+o_, e(k, 1, 1)+o_, .08, .12, up=n); x, zT = c+k*hw, q(0, T)[2]
        facing('ribs', (k, 0, 0), [(x, yb, z0), (x, back, z0), (x, back, zT), (x, ya, zT)], [(x, ya, zT), (x, back, zT), (x, back, zf), (x, ya, zf)])
    G.box('inner', x0, min(yb-s*.02, back), z0-.45, x1, max(yb-s*.02, back), z0); G.box('ribs', x0, min(back, back-s*.1), z0-.45, x1, max(back, back-s*.1), zf-.03)
    cap = [e(-1, 1, 1), e(-1, 0, 1), e(1, 0, 1), e(1, 1, 1)]; G.beam('frame', cap[:-1], cap[1:], .16, .09); roofgarden(c, hw, yt, s, zf, W1)
def roofgarden(c, hw, yt, s, z, W1):
    """Garden on top of a theatre, from the architects' film and section: flower pots behind the clear glass, a pale railing that follows its
    outline, two long planting boxes with rounded corners and white benches beside the way between them."""
    P = lambda u, d: (c+u, yt-s*d); way = [P(-hw+.55, 4.3), P(-hw*W1+.30, 1.05), P(hw*W1-.30, 1.05), P(hw-.55, 4.3)]
    for a, b in zip(way[:-1], way[1:]):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); at = lambda n: a+(b-a)*np.linspace(0, 1, n)[:, None]; e = lambda p, h: np.c_[p, np.full(len(p), z+h)]; p = at(max(2, round(L/1.05)+1)); G.beam('precast', e(p, 0), e(p, 1.04), .11, .07, f=''); p = at(max(2, round(L/.17)+1)); G.beam('frame', e(p, .05), e(p, 1.04), .02, f=''); G.beam('precast', (*a, z+1.07), (*b, z+1.07), .12, .07)
    for u in (-1.95, -.65, .65, 1.95): x, y = P(u, .75); G.box('precast', x-.22, y-.18, z, x+.22, y+.18, z+.45, 'xXyYZ'); shrubs(x-.2, y-.15, x+.2, y+.15, z+.5, 50, (.4, .75), 2, .65)
    for k in (-1, 1):
        q = Polygon([P(k*u, d) for u, d in ((1.5, 2.7), (2.7, 2.7), (4.3, 5.1), (4.3, 9.2), (1.5, 9.2))]).buffer(-.4).buffer(.4, quad_segs=4); i = q.buffer(-.16); G.prism(q, z, z+1.20, 'precast'); G.prism(q.difference(i), z+1.05, z+1.201, None, 'precast'); G.flat('garden', i, z+1.10)
        x0, y0, x1, y1 = i.bounds; shrubs(x0+.1, y0+(.2 if s < 0 else 1.2), x1-.1, y1-(1.2 if s < 0 else .2), z+1.12, 9, (.75, 1.35), 1, 1.0); shrubs(x0+.2, y0+.4, x1-.2, y1-.4, z+1.3, 1.1, (.4, .8), 2, .6)
        for d in (3.4, 6.6): a, b = P(k*.98, d), P(k*1.48, d+2.3); G.box('bench', a[0], a[1], z+.08, b[0], b[1], z+.45, 'xXyYzZ')

GAP = [(-54+HW, -27-HW), (-27+HW, -HW), (HW, 27-HW), (27+HW, 54-HW)]
def bay(k, s, yw, g, th=None, bands=False, boxes=None, green=(0, 0), fins=None):
    """k: which gap, s: facing, yw: wall line, g: floor of the open garden, th: floor on which the hanging theatre starts (two storeys high),
    green: heights at which the creepers left and right of the gap end (0: at the garden floor, None: bare fins), fins: heights of the dark fins."""
    x0, x1 = GAP[k]; y = yw+s*.35; xa, xb = x0+2.7, x1-2.7; vz = FL[g]
    terrace(x0, x1, y, s, vz, boxes)
    for sx, x, gz in ((1, x0+2.6, green[0]), (-1, x1-2.6, green[1])):   # green walls lining the bay, 4.4 m deep, with dark fins
        ya, yb = sorted((y+s*.3, y-s*4.3)); G.boxes('vinefin', [(min(x-sx*.2, x+sx*.1), q-.04, f0, max(x-sx*.2, x+sx*.1), q+.04, f1) for f0, f1 in fins or [(vz, 49.6)] for q in np.arange(ya, yb, .75) if f1 > 49 or s*(q-yw) < -.4], 'xXyY')
        if gz is None: continue
        vz_ = gz or vz
        vines('x', x+sx*.12, ya, yb+.2, vz_, 50.0, 8.0, sx, .55, size=(.36, .62)); vines('x', x-sx*.15, ya, yb, vz_, 50.0, 4.5, -sx, .15, size=(.36, .62)); vines('y', y+s*.3, *sorted((x-sx*.4, x+sx*.95)), vz_-.5, 50.2, 15.0, s, .7, size=(.36, .62))
    if th: theatre(xa+.35, xb-.35, y-s*.2, s, th, bands)
# south: gardens on the 22.84 floor (bay B: 26.43). The creepers end at different heights (south photograph)
bay(0, -1, -23.7, 2, 4, green=(24.3, 29.0)); curtain(*GAP[0], -23.9, -1, ZB, FL[2]+.06, (0, 1), (2, 8, 14, 20), (7, 16))
bay(1, -1, -14.7, 3, 5, True, green=(30.5, 32.8)); curtain(*GAP[1], -14.9, -1, FL[2]-1.65, FL[3]+.06, (2,))
bay(2, -1, -14.7, 2, 4, green=(36.0, None)); curtain(HW, 19.0, -14.9, -1, FL[2]-1.65, FL[2]+.06)
for x0, x1 in (GAP[1], (HW, 19.0)):               # open decks: a panel below, clear glass above, dark gaps between
    for i in (0, 1): curtain(x0, x1, -14.9, -1, max(ZB, FL[i]-1.65), FL[i]+.06); glassrail(x0, x1, -14.98, -1, FL[i])
curtain(*GAP[3], -60.1, -1, ZB, FL[2]+.06, (0, 1), (2, 8, 14, 20), (7, 16)); bay(3, -1, -59.9, 2, boxes=((32.5, 34.7), (45.6, 47.9)), green=(41.0, 40.2), fins=[(FL[2], 28.8), (FL[6], 49.6)]); curtain(*GAP[3], -60.0, -1, 28.85, FL[6]+.06, (4, 5)); terrace(*GAP[3], -60.0, -1, FL[6], ((35.5, 37.9), (40.1, 45.6)))
# north: gardens on the 26.43 floor in bays A and C, on the 22.84 floor in B and D (heights read from a drone picture with a fitted camera).
# The same picture shows bare fins without creepers in bay D and an open floor without planting boxes in bay C
for k, g, th in ((0, 3, 5), (1, 2, 4), (2, 3, 5), (3, 2, None)):
    bay(k, 1, 50.7, g, th, k != 1, boxes=() if k == 2 else None, green=(None, None) if k == 3 else (0, 0)); curtain(*GAP[k], 50.9, 1, ZB, FL[g]+.06, (0, 1, 2)[:g], (5, 11, 17), (5, 6, 11, 12, 17, 18))

# ================================================================ inside: the stacks of rooms; everything between them is in halls.py
import halls
for cx, y0, y1, cut in ((-54, -23, 50, ()), (-27, -23, 50, ()), (0, -14, 50, ()), (27, -59, 50, halls.DINE[0]), (54, -59, 50, halls.DINE[1])):
    a, b = cx-HW+.6, cx+HW-.6; za, zb = 22.6, 26.2
    if not cut: G.box('inner', a, y0, ZB+.1, b, y1, 48.9, 'xXyY'); continue
    G.boxes('inner', [(a, y0, ZB+.1, b, y1, za), (a, y0, zb, b, y1, 48.9), (a, y0, za, b, cut[0]-.05, zb), (a, cut[1]+.05, za, b, y1, zb)], 'xXyY')          # room for the dining halls beside bay D
low = OUT.buffer(-1.6, join_style='mitre').difference(shapely.union_all([halls.DECK.buffer(.1, join_style='mitre')]+[sbox(halls.C[3]+a-.3, c, halls.C[3]+b+.3, d) for a, b, c, d in (halls.WELL_S, halls.WELL_N)])); G.prism(low, ZB+.05, 22.8, 'void', None, None, 6)

# ================================================================ long east and west sides
def greenwall(x, s, y0, y1):
    """Tall vertical fins every 0.9 m with climbers; the wall sits 1.2 m behind."""
    i_ = .9 if y1-y0 > 26 and abs(x) > 50 else 0; G.box('panel', x, y0+i_, ZB, x-s*.2, y1-i_, ZT, 'xXyYzZ')          # the ends of the long walls carry planted boxes: greenend()
    for z0, z1 in PAN: G.box('glass', x+s*.01, y0+i_+.3, z0+.9, x-s*.1, y1-i_-.3, z1-.5, 'xX')
    n = round((y1-y0)/.9); G.boxes('vinefin', [(min(x+s*.35, x+s*1.3), y-.05, ZB+.1, max(x+s*.35, x+s*1.3), y+.05, ZT+.15) for y in np.linspace(y0, y1, n+1)], 'xXyYZ')
    for z0, z1 in PAN: G.box('vinefin', x+s*.05, y0, z0-.12, x+s*1.2, y1, z0-.04)
    vines('x', x+s*1.15, y0-.2, y1+.2, ZB-.6, 50.4, 10.5, s, .6, size=(.38, .68)); vines('x', x+s*.5, y0, y1, ZB+1, 49.5, 1.4, s, .4)
greenwall(-60.8, -1, 8.6, 39.9); greenwall(61.4, 1, -49, 9.3); greenwall(19.6, -1, -49, -14.9); greenwall(-19.0, 1, -23.6, -15.2); G.box('vinefin', -19.55, -23.62, ZB, -19.0, -23.5, ZT, 'xXyYzZ'); vines('y', -23.7, -19.7, -17.4, ZB-.4, 50.4, 14., -1, .6, size=(.38, .68))          # the green wall runs round its south end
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
G.flat('soffit', shell, ZB-.012, False, .9)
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
for k, s, yw, z in ((0, -1, -23.7, FL[4]-1.71), (1, -1, -14.7, FL[5]-1.71), (2, -1, -14.7, FL[4]-1.71), (3, -1, -61.9, FL[4]-.42), (0, 1, 50.7, FL[5]-1.71), (1, 1, 50.7, FL[4]-1.71), (2, 1, 50.7, FL[5]-1.71), (3, 1, 48.7, FL[6]-.42)):
    for x in (-3.2, 0., 3.2): lamp(halls.C[k]+x, yw-s*5.5, z, .3, .06, k=.9)          # gardens under the theatres and beams
halls.build(G, lamp, shrubs, TREES)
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
for cx, sx, s, yf, floors in BALC:                  # one bright lamp under every balcony on the tower flanks, the rows of light seen from the street
    for z in [FL[i]-1.16 for i in floors]+[46.95]: lamp(cx+sx*(HW+1.1), yf-s*5.3, z-.07, .11, .11, k=1.7)
for k, s, yw in ((0, -1, -23.7), (1, -1, -14.7), (2, -1, -14.7), (3, -1, -59.9), (0, 1, 50.7), (1, 1, 50.7), (2, 1, 50.7), (3, 1, 50.7)):      # rows of ceiling lights behind the lower ribbon windows
    for z in (17.2, 21.8):
        for x in np.linspace(GAP[k][0]+1.4, GAP[k][1]-1.4, 7): lamp(x, yw-s*1.9, z, .09, .09, k=.5)
L_ = np.array(LAMP); D_ = L_[:, 7] < -.9; G.boxes('steel', np.c_[L_[:, 0]-L_[:, 3]-.02, L_[:, 1]-L_[:, 4]-.02, L_[:, 2]+np.where(D_, -.03, .01), L_[:, 0]+L_[:, 3]+.02, L_[:, 1]+L_[:, 4]+.02, L_[:, 2]+.1], 'xXyYZ')          # the glowing face sits a little inside its housing
np.save(R+'/data/lamps_campus.npy', L_.astype(np.float32))

np.savez(R+'/data/campus_leaf.npz', leaf=np.concatenate(LEAF).astype(np.float32), trees=np.array(TREES, np.float32))
if __name__ == '__main__':
    out = G.build(3.2, dict(turf=2, soffit=3, deck=3, hallfloor=2, hallceil=2.2, hallwall=1.6, slats=1.6, plaster=2.4)); save(R+'/data/campus.npz', out); report(out); print('leaf clusters', sum(map(len, LEAF)), 'trees', len(TREES), 'time %.1fs' % (time.time()-t0))
