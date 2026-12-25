"""The space under the campus: hall fronts, auditorium doors, open staircases, the brick spine with its decks, passages and escalators.
Read from the ground plan and photographs, numbers in docs/MEASUREMENTS.md ("Under the campus")."""
from geom import *
ZB = 12.35; LV = (3.30, 6.35, 9.45); SOLID = []          # SOLID: what a visitor cannot walk through (walk.py)
G = None

def quad_n(m, pts, n):
    """Quad that faces n."""
    p = np.asarray(pts, float); c = np.cross(p[2]-p[0], p[3]-p[1]); G.quad(m, *(p if c@np.asarray(n, float) > 0 else p[::-1]))
def wall(x0, y0, x1, y1, z0=0., z1=ZB, f='xXyY', slots=None, zs=None, solid=True, m='brick'):
    """Brick wall. slots = {face: [(from, to), ...]}: pierced strips, along Y on multiples of 12.5 cm, along X 2.5 cm beside them, so that
    whole slots fit (the viewer draws them on the same marks). zs: height up to which they go."""
    slots = slots or {}; top = z1 if zs is None else zs
    for k in f:
        a0, a1 = (y0, y1) if k in 'xX' else (x0, x1); cut = [(a0, a1, 'brick' if m == 'brick' else m)]
        for s0, s1 in sorted(slots.get(k, [])):
            b0, _, _ = cut.pop(); cut += [(b0, s0, m), (s0, s1, 'jali'), (s1, a1, m)]
        for b0, b1, mm in cut:
            for za, zb, mk in (((z0, top, mm), (top, z1, m)) if mm == 'jali' and top < z1 else ((z0, z1, mm),)):
                if b1-b0 > .005: G.box(mk, *((x0, b0, za, x1, b1, zb) if k in 'xX' else (b0, y0, za, b1, y1, zb)), k)
    if solid and z0 < 1: SOLID.append(sbox(x0, y0, x1, y1))
jx = lambda a: round(round((a-.025)/.125)*.125+.025, 4)
jy = lambda a: round(round(a/.125)*.125, 4)

def rail(x0, y0, x1, y1, z, h=1.1):
    """Railing of upright flat bars, 11 cm apart, with a rail above and below."""
    L = np.hypot(x1-x0, y1-y0); n = max(1, round(L/.11)); u = (np.arange(n)+.5)/n; x, y = x0+(x1-x0)*u, y0+(y1-y0)*u; a, b = (.006, .02) if abs(x1-x0) > abs(y1-y0) else (.02, .006)
    G.boxes('railing', np.c_[x-a, y-b, np.full(n, z+.075), x+a, y+b, np.full(n, z+h-.035)], 'xXyY')
    for za, zb in ((z+.045, z+.075), (z+h-.035, z+h)): G.box('railing', min(x0, x1)-.022, min(y0, y1)-.022, za, max(x0, x1)+.022, max(y0, y1)+.022, zb)
def door(x, y, w, along, side, h=2.35, leaves=2):
    """Dark brown door with slim windows, standing 2 cm in front of a wall. along: 'x' or 'y', side: +1 or -1, where it faces."""
    for i in range(leaves):
        a0 = -w/2+w*i/leaves+.012; a1 = a0+w/leaves-.024; c = (a0+a1)/2; q = .10 if i < leaves/2 else -.10
        for m, u0, u1, z0, z1, d0, d1 in (('doordark', a0, a1, .02, h, .012, .035), ('glass', c+q-.055, c+q+.055, 1.0, 1.95, .035, .047), ('steelgrey', a1-.10 if i < leaves/2 else a0+.07, a1-.07 if i < leaves/2 else a0+.10, .95, 1.35, .035, .075)):
            f = ('yY'[side > 0]+'xXzZ') if along == 'x' else ('xX'[side > 0]+'yYzZ')
            G.box(m, *((x+u0, y+side*d0, z0, x+u1, y+side*d1, z1) if along == 'x' else (x+side*d0, y+u0, z0, x+side*d1, y+u1, z1)), f)

# Bays with a double door, counted from the west, by number of bays; the others are fixed glass. The architect's ground plan draws a door in every bay, the finished building has fewer
# (told by Evan Masrur Jaber); which bays they are is not confirmed by a photograph yet: change the numbers here.
DOORS = {1: (0,), 6: (1, 4), 8: (1, 3, 4, 6)}
def hall(x0, x1, fins, yf, yg, s):
    """Hall front: deep steel fins, glass and double doors behind them. yf: line of the fins, yg: line of the glass, s: outside (-1 south)."""
    y0, y1 = sorted((yf, yg)); G.boxes('findark', [(x-.12, y0, 0, x+.12, y1, 9.2) for x in fins], 'xXyY'); o = 'yY'[s > 0]
    G.box('hallglass', fins[0], yg-s*.03, 0, fins[-1], yg-s*.12, 9.2, o); g = yg+s*.0
    for a, b in ((x0, fins[0]-.12), (fins[-1]+.12, x1)): G.box('findark', a, yg+s*.10, 0, b, yg-s*.1, 9.2, o)
    for i, (a, b) in enumerate(zip(fins[:-1], fins[1:])):
        a, b = a+.12, b-.12; c = (a+b)/2; bx = lambda m, u0, u1, z0, z1, d=.03: G.box(m, u0, g-s*.02, z0, u1, g+s*d, z1, 'xXzZ'+o)
        for z in (2.42, 5.95): bx('findark', a, b, z, z+.07, .05)
        bx('findark', c-.03, c+.03, 2.49, 5.95); bx('findark', c-.03, c+.03, 6.02, 9.2)
        if i not in DOORS.get(len(fins)-1, ()): bx('findark', c-.03, c+.03, .09, 2.42); bx('findark', a, b, .02, .09); continue          # fixed glass: one post, one rail on the floor
        for u0, u1 in ((a, a+.06), (c-.062, c-.006), (c+.006, c+.062), (b-.06, b)): bx('findark', u0, u1, .02, 2.42)
        for u0, u1 in ((a+.06, c-.062), (c+.062, b-.06)): bx('findark', u0, u1, .02, .16); bx('findark', u0, u1, 2.34, 2.42)
        for u in (c-.12, c+.12): G.box('steelgrey', u-.015, g+s*.05, .85, u+.015, g+s*.08, 1.55)
    SOLID.append(sbox(x0, y0, x1, y1))
    G.box('precast', x0, y0-(.10 if s < 0 else 0), 9.2, x1, y1+(.10 if s > 0 else 0), 9.42, 'zZ'+o)
    if s < 0: G.box('hallred', x0, yf+.02, 9.42, x1, yf+.2, ZB, 'y')
def clear(x0, x1, y, s, balcony=0.):
    """Band of clear glass with bronze fins above the ledge on the north side; its last metres can be an open balcony."""
    z2 = 9.42; xb = x1-balcony; G.box('glass', x0, y, z2, xb, y-s*.1, ZB, 'yY'); m = max(2, round((xb-x0)/.93))
    G.boxes('bronze', [(x-(.05 if i % 2 else .075), min(y-s*.1, y+s*(.16 if i % 2 else .42)), z2, x+(.05 if i % 2 else .075), max(y-s*.1, y+s*(.16 if i % 2 else .42)), ZB) for i, x in enumerate(np.linspace(x0, xb, m+1))], 'xXyY'); G.box('bronze', x0, y-s*.05, z2+.62, xb, y+s*.06, z2+.67)
    if balcony: G.box('white', xb, y-s*1.9, z2, x1, y-s*2.0, ZB, 'yY'); G.box('inner', xb, y-s*2.0, z2+.01, x1, y, z2+.03, 'Z'); G.box('white', xb, y+s*.10, z2, x1, y+s*.16, z2+.36); G.boxes('bronze', [(x-.02, min(y+s*.11, y+s*.15), z2+.36, x+.02, max(y+s*.11, y+s*.15), z2+1.05) for x in np.linspace(xb+.1, x1-.1, 6)], 'xXyY'); G.box('bronze', xb, y+s*.10, z2+1.03, x1, y+s*.16, z2+1.08)

def ribbon(cx, m, y0, y1, prof, ends=(False, False)):
    """Concrete parapet between y0 and y1 that follows a stair. prof: (u from, u to, underside, top at from, top at to), u along the stair, m mirrors it."""
    X = lambda u: cx+m*u
    for i, (a, b, zb, t0, t1) in enumerate(prof):
        for y, n in ((y0, -1), (y1, 1)): quad_n('concrete', [(X(a), y, zb), (X(b), y, zb), (X(b), y, t1), (X(a), y, t0)], (0, n, 0))
        quad_n('concrete', [(X(a), y0, zb), (X(b), y0, zb), (X(b), y1, zb), (X(a), y1, zb)], (0, 0, -1)); quad_n('concrete', [(X(a), y0, t0), (X(b), y0, t1), (X(b), y1, t1), (X(a), y1, t0)], (0, 0, 1))
        if i and abs(prof[i-1][2]-zb) > 1e-3: z_ = prof[i-1][2]; quad_n('concrete', [(X(a), y0, z_), (X(a), y1, z_), (X(a), y1, zb), (X(a), y0, zb)], (m if z_ < zb else -m, 0, 0))
    for e, (u, zb, t), n in ((ends[0], (prof[0][0], prof[0][2], prof[0][3]), -m), (ends[1], (prof[-1][1], prof[-1][2], prof[-1][4]), m)):
        if e: quad_n('concrete', [(X(u), y0, zb), (X(u), y1, zb), (X(u), y1, t), (X(u), y0, t)], (n, 0, 0))
def flight(cx, m, y0, y1, u0, u1, z0, z1, n=11):
    """n risers from (u0, z0) to (u1, z1), stepped underneath too."""
    X = lambda u: cx+m*u; r = (z1-z0)/n; t = (u1-u0)/(n-1); s = m*np.sign(t)
    for i in range(n-1):
        a, b, z = u0+t*i, u0+t*(i+1), z0+r*(i+1); q = lambda zz: [(X(a), y0, zz), (X(b), y0, zz), (X(b), y1, zz), (X(a), y1, zz)]; v = lambda u, za, zb: [(X(u), y0, za), (X(u), y1, za), (X(u), y1, zb), (X(u), y0, zb)]
        quad_n('concrete', q(z), (0, 0, 1)); quad_n('concrete', v(a, z-r, z), (-s, 0, 0)); quad_n('concrete', q(z-.30), (0, 0, -1)); quad_n('concrete', v(b, z-.30, z-.30+r), (s, 0, 0))
    quad_n('concrete', [(X(u1), y0, z1-r), (X(u1), y1, z1-r), (X(u1), y1, z1), (X(u1), y0, z1)], (-s, 0, 0))
def saw(u0, u1, z0, z1, n=11, drop=.45):
    r = (z1-z0)/n; t = (u1-u0)/(n-1); f = lambda u: z0+(z1-z0)*(u-u0)/(u1-u0)+1.1; P = [(u0+t*i, u0+t*(i+1), z0+r*(i+1)-drop, f(u0+t*i), f(u0+t*(i+1))) for i in range(n-1)]
    return P if t > 0 else [(b, a, zb, tb, ta) for a, b, zb, ta, tb in P[::-1]]

def stairs(cx, m, xl, xr):
    """Open staircase round a column. m=+1: the storeys are reached on the east side, -1: on the west side. xl, xr: faces of the brick walls beside it."""
    X = lambda u: cx+m*u; lo, hi = sorted((m*(xl-cx), m*(xr-cx))); A, B, S = -1.45, 1.45, (6.0, 8.1, 9.7, 11.85)
    G.cyl('concrete', cx, 9., .78, 0, ZB, 28); SOLID.append(sbox(xl, 5.2, xr, 12.)); bx = lambda mt, a, b, y0, y1, z0, z1, f: G.box(mt, X(a), y0, z0, X(b), y1, z1, f)
    for z0, z1 in zip((0.,)+LV[:2], LV):
        zh = (z0+z1)/2; flight(cx, m, S[2], S[3], B, A, z0, zh); flight(cx, m, S[0], S[1], A, B, zh, z1)
        bx('concrete', lo, A, S[0], S[3], zh, zh, 'Z'); bx('concrete', lo, A, S[0], S[3], zh-.25, zh-.25, 'z'); bx('concrete', B, hi, S[0], S[3], z1, z1, 'Z'); bx('concrete', B, hi, S[0], S[3], z1-.31, z1-.31, 'z')
        quad_n('concrete', [(X(A), S[1], zh-.25), (X(A), S[2], zh-.25), (X(A), S[2], zh), (X(A), S[1], zh)], (m, 0, 0)); quad_n('concrete', [(X(B), S[1], z1-.31), (X(B), S[2], z1-.31), (X(B), S[2], z1), (X(B), S[1], z1)], (-m, 0, 0))
        ribbon(cx, m, 5.8, 6.0, [(lo, A, zh-.40, zh+1.1, zh+1.1)]+saw(A, B, zh, z1)+[(B, hi, z1-.31, z1+1.1, z1+1.1)])
        ribbon(cx, m, S[1]-.01, S[1]+.11, saw(A, B, zh, z1)+[(B, 1.95, z1-.31, z1+1.1, z1+1.1)], (True, True)); ribbon(cx, m, S[2]-.19, S[2]+.01, [(-2.0, A, zh-.40, zh+1.1, zh+1.1)]+saw(B, A, z0, zh)+([(B, 2.15, z0-.31, z0+1.1, z0+1.1)] if z0 else [(B, 2.15, 0, 1.1, 1.1)]), (True, True))
        for y, a, b, za, zb in ((S[1]-.07, A, B, zh, z1), (S[2]+.07, B, A, z0, zh)): e = .32*np.sign(b-a); G.beam('steelgrey', [(X(a), y, za+.98), (X(b), y, zb+.98)], [(X(b), y, zb+.98), (X(b+e), y, zb+.98)], .04)
    bx('concrete', lo, 2.15, 5.8, 6.0, 0, 1.1, 'xXyYZ'); bx('concrete', lo, 2.15, 5.3, 5.6, 0, .42, 'xXyYZ')
    G.box('brick', xl, 11.85, 0, xr, 12.0, ZB, 'y')
    for z in (0,)+LV: door(X(2.9), 11.85, .9, 'x', -1, leaves=1) if z == 0 else G.box('doordark', X(2.9)-.45, 11.82, z+.02, X(2.9)+.45, 11.84, z+2.3, 'xXyzZ')

def spine():
    """Two brick walls with the tall inner street between them, decks along the west side."""
    gaps = []; piers = [(9*k-1.85, 9*k+1.75) for k in range(-5, 1)]; E = [jx(31.275), jx(31.775)]
    for a, b in piers: j = [(a+.10, a+.60), (b-.625, b-.125)]; wall(31.2, a, 31.85, b, slots={'x': j, 'X': j, 'y': [E], 'Y': [E]})
    wall(31.2, -57.59, 31.85, -52.3, f='xXY', slots={'Y': [E], 'x': [(-53.0, -52.5)], 'X': [(-53.0, -52.5)]})
    wall(31.2, 4.45, 31.85, 19.7, f='XyY', slots={'y': [E], 'X': [(4.625, 5.125), (13.625, 17.)]}); wall(31.2, 4.45, 31.21, 11.85, f='x', slots={'x': [(4.625, 5.125)]}, solid=False)
    G.box('concrete', 31.17, 6.01, 3.31, 31.19, 11.84, 6.03, 'x')          # behind the second flight the wall is plain concrete
    wall(31.2, 21.6, 31.85, 32.4, f='XyY', slots={'X': [(23.625, 26.125), (27.75, 30.125)]}); wall(31.2, 33.6, 31.85, 39.1, f='XyY', slots={'X': [(34., 36.), (37., 39.)]}); wall(31.2, 41.8, 31.85, 49.4, f='XyY')
    gaps = [(-52.3, -46.85)]+[(a[1], b[0]) for a, b in zip(piers[:-1], piers[1:])]+[(1.75, 4.45)]
    for y0, y1 in ((19.7, 21.6), (32.4, 33.6), (39.1, 41.8)):          # ways into the blocks beside it: open on the ground, closed above
        G.box('void', 30.6, y0, 0, 30.7, y1, 2.99, 'X'); G.box('inner', 30.7, y0, 2.98, 31.85, y1, 2.99, 'z'); G.box('brick', 31.3, y0, 2.99, 31.84, y1, ZB, 'X'); SOLID.append(sbox(30, y0, 31.2, y1))
    for z in LV:
        for y0, y1 in gaps: G.box('concrete', 31.2, y0, z-.31, 31.85, y1, z, 'x'); G.box('deck', 31.2, y0, z-.3, 31.85, y1, z, 'Z'); G.box('concrete', 31.2, y0, z-.31, 31.45, y1, z-.2, 'z'); G.box('precast', 31.45, y0, z-.75, 31.85, y1, z-.31, 'xXz')
        for y0, y1 in ((-57.59, 49.4),): G.box('deck', 31.85, y0, z-.2, 36.75, y1, z, 'Z'); G.box('plaster', 31.85, y0, z-.31, 36.75, y1, z-.2, 'z'); G.box('concrete', 31.85, y1-.2, z-.31, 36.75, y1, z-.005, 'Y'); rail(31.9, y1-.1, 36.7, y1-.1, z)
        for i, (y0, y1) in enumerate(gaps):
            bal = z == LV[0] and i in (1, 3, 5)
            if bal:                                  # balcony that reaches past the opening on both sides
                a, b = y0-.8, y1+.8; G.box('concrete', 30.0, a, z-.31, 31.19, b, z, 'xXyYz'); G.box('deck', 30.0, a, z-.3, 31.19, b, z, 'Z'); rail(30.06, a+.05, 30.06, b-.05, z); rail(30.09, a+.05, 31.17, a+.05, z); rail(30.09, b-.05, 31.17, b-.05, z)
            else: rail(31.26, y0+.03, 31.26, y1-.03, z)
    for y0, y1 in gaps: G.box('precast', 31.45, y0, ZB-.44, 31.85, y1, ZB, 'xXz')
    W = [((-57.59, -39.7), []), ((-37.9, -34.3), []), ((-30.3, -21.7), [(-29.5, -26.5), (-25.5, -22.5)]), ((-18., -10.3), [(-17.5, -16.5), (-15., -12.)]), ((-8.8, 10.8), [(1.875, 7.125)]), ((16.2, 19.7), []), ((21.6, 31.5), [(23., 26.)]), ((32.7, 40.1), [(33., 35.), (37., 39.875)]), ((41.4, 49.4), [(41.5, 44.), (46., 47.5)])]
    Q = [((-57.59, -34.3), [(-56., -53.), (-51., -49.), (-45.5, -42.5), (-40., -37.)]), ((-30.3, -21.7), [(-29.5, -26.5), (-25.5, -22.5)]), ((-18., 10.8), [(-16.5, -13.5), (-12., -10.), (1.875, 7.125)]), ((16.2, 19.7), []), ((21.6, 49.4), [(23., 26.), (29., 32.), (33., 35.), (37., 40.), (41.5, 44.), (46., 47.5)])]
    for x0, x1, L in ((36.75, 37.35, W), (43.65, 44.35, Q)):
        for (a, b), j in L: wall(x0, a, x1, b, f='xXyY', slots={'x': j, 'X': j})
        for (_, a), (b, _) in zip([q[0] for q in L[:-1]], [q[0] for q in L[1:]]):
            for z in LV: G.box('concrete', x0, a, z-.31, x1, b, z, 'xXz'); G.box('deck', x0, a, z-.3, x1, b, z, 'Z')
            if x0 > 40: rail(x1-.1, a+.03, x1-.1, b-.03, LV[0])
    R = [(-44.4, -39.45), (-39.45, -28.3), (-28.3, -22.1), (-22.1, -10.0), (-10.0, .3), (.55, 9.3), (19.8, 49.1)]          # floors of the inner street, open above the escalators
    for z in LV:
        for a, b in R: G.box('deck', 37.35, a, z-.2, 43.65, b, z, 'Z'); G.box('plaster', 37.35, a, z-.31, 43.65, b, z-.2, 'z')
        for y, f in ((-44.4, 'y'), (9.3, 'Y'), (19.8, 'y')): G.box('concrete', 37.35, y-.1 if f == 'Y' else y, z-.31, 43.65, y if f == 'Y' else y+.1, z-.005, f); rail(39.7 if z == LV[1] else 37.4, y+(.1 if f == 'y' else -.1), 41.4 if z == LV[1] else 43.6, y+(.1 if f == 'y' else -.1), z)
    for a, b in ((-39.7, -39.45), (-28.5, -28.3), (-22.5, -22.1), (-10.3, -10.0), (.3, .55), (21.6, 21.85), (49.1, 49.4)): wall(37.35, a, 43.65, b, f='yY')
    for x in (38.8, 42.3): G.box('steelgrey', x-.55, .56, .02, x+.55, .58, 2.25, 'xXYZ'); G.box('precast', x-.68, .555, 0, x+.68, .565, 2.4, 'xXYZ')          # lifts
    for y, w in ((-47.75, 1.5), (-4.1, 1.8), (29.2, 1.6)): door(36.75, y, w, 'y', -1)
    for y, w in ((-47.75, 1.5), (-4.3, 1.8), (-20.0+13.2, 1.0), (28., 1.6), (35.9, .95), (44.9, .95)): door(44.35, y, w, 'y', 1)
    for y, x0, x1 in ((-55.7, 37.75, 39.25), (-55.7, 41.8, 43.3), (9.0, 37.85, 39.25), (9.0, 41.85, 43.25)):          # escalators, two storeys in one run
        xc = (x0+x1)/2; A, B = np.array([xc, y+.9, .0]), np.array([xc, y+11.9, 6.35]); G.beam('tankblack', A-[0, 0, .10], B-[0, 0, .10], 1.0, .16); G.beam('panel', A-[0, 0, .42], B-[0, 0, .42], 1.36, .44)
        for q in (-.60, .60): o = np.array([q, 0, 0]); G.beam('panel', A+o+[0, 0, .38], B+o+[0, 0, .38], .035, .72); G.beam('tankblack', [A+o+[0, 0, .80], A+o+[0, -.9, .80]], [B+o+[0, 0, .80], A+o+[0, 0, .80]], .08, .07); G.box('panel', xc+q-.0175, y, .02, xc+q+.0175, y+.95, .78, 'xXyY')
        G.box('steelgrey', x0, y-.7, .012, x1, y+1.0, .025, 'xXyYZ'); SOLID.append(sbox(x0, y-.2, x1, y+11.5))
    SOLID.append(sbox(37.35, -57.6, 43.65, -56.6))
    for y in np.arange(-47.5, 9, 4.5): G.box('concrete', 44.36, y-.17, 5.62, 52.4, y+.17, 6.19, 'yYz')          # beams over the drive

def fan(x, y, r=2.1):
    G.cyl('doorgrey', x, y, .03, 11.35, ZB, 8); G.cyl('doorgrey', x, y, .17, 11.18, 11.38, 14, cap=True); a = x*.7+np.arange(5)*2*np.pi/5
    G.beam('doorgrey', np.c_[x+.12*np.cos(a), y+.12*np.sin(a), np.full(5, 11.24)], np.c_[x+r*np.cos(a), y+r*np.sin(a), np.full(5, 11.24)], .19, .02)

def build(g):
    global G; G = g
    F1, F2 = [-44.05, -42.1, -40.2, -38.2, -36.25, -34.3, -32.35], [-21.2, -19.25, -17.3, -15.35, -13.45, -11.5, -9.55, -7.6, -5.65]
    hall(-44.65, -31.75, F1, 4.45, 5.60, -1); hall(-22.1, -4.75, F2, 4.45, 5.60, -1); hall(-44.65, -31.75, F1, 49.4, 48.3, 1); hall(-22.1, -4.75, F2, 49.4, 48.3, 1); clear(-44.65, -31.75, 49.2, 1); clear(-22.1, -4.75, 49.2, 1, 4.1)
    # brick walls between them: beside every staircase in the south and behind every stair drum in the north. Pierced only in the ground storey, in front
    for x0, x1 in ((-31.75, -31.2), (-22.7, -22.1), (-4.75, -4.25), (4.3, 4.85), (22.25, 22.8)):
        c = jx((x0+x1)/2-.25); wall(x0, 4.45, x1, 11.85, f='xXy', slots={'y': [(c, c+.5)]}, zs=2.99); wall(x0, 44.3, x1, 49.4, f='xXY', slots={'Y': [(c, c+.5)]}, zs=2.99)
    for xl, xr in ((-31.2, -22.7), (-4.25, 4.3), (22.8, 31.2)): G.box('brick', xl, 44.1, 0, xr, 44.3, ZB, 'Y'); SOLID.append(sbox(xl, 11.9, xr, 44.3))
    wall(31.19, 44.3, 31.195, 49.4, f='x', solid=False)
    wall(-45.2, 4.45, -44.65, 49.4, f='xyY', slots={'y': [(jx(-45.175), jx(-45.175)+.5)]}, zs=2.99)
    stairs(-27., -1, -31.2, -22.7); stairs(0., -1, -4.25, 4.3); stairs(27., 1, 22.8, 31.2)
    # auditorium: nine doors that turn on a pivot, ribbed cladding above a thin ledge; bare concrete at the back of its stage
    G.boxes('doorred', [(4.89+1.93*i, 4.45, .02, 4.81+1.93*(i+1), 4.53, 6.03) for i in range(9)], 'xXyzZ'); G.box('void', 4.85, 4.56, 0, 22.25, 4.6, 6.05, 'y'); G.box('precast', 4.86, 4.39, 6.05, 22.24, 4.6, 6.11); G.box('ribs', 4.85, 4.47, 6.11, 22.25, 4.6, ZB, 'y'); SOLID.append(sbox(4.8, 4.4, 22.3, 49.3))
    G.box('concrete', 4.85, 48.6, 0, 22.25, 49.2, ZB, 'Y')
    # passage at the west end, a front with one double door at either end of it
    wall(-49.7, 13.45, -49.1, 25.7); wall(-49.7, 28.3, -49.1, 40.45); wall(-49.7, 42.6, -49.1, 49.4); G.box('inner', -49.4, 25.7, 0, -49.3, 28.3, ZB, 'x'); SOLID.append(sbox(-49.7, 13.4, -44.6, 40.5))
    for yf, yg, s in ((13.45, 14.5, -1), (40.45, 39.4, 1)): hall(-49.1, -45.2, [-48.15, -46.2], yf, yg, s); G.box('hallred', -49.1, yf-s*.02, 9.42, -45.2, yf-s*.2, ZB, 'yY'[s > 0])
    for x0, x1 in ((-44.65, -31.75), (-22.1, -4.75), (4.85, 22.25)): G.box('hallfloor', x0, 5.62 if x0 < 0 else 4.6, .01, x1, 48.28, .03, 'Z')          # floors behind the glass
    spine()
    # solid walls beside the stair drums in the south, with a concrete coping
    for x0, x1, y0, y1 in ((-31.75, -31.15, -21.9, -13.6), (-22.7, -22.05, -22.6, -15.05), (-4.8, -4.2, -14.3, -4.6), (4.3, 4.9, -13.6, -4.6)): wall(x0, y0, x1, y1, -.6, 2.6); G.box('concrete', x0-.02, y0-.02, 2.6, x1+.02, y1+.02, 2.9)
    for x in (-40.5, -13.5, 13.5): [fan(x, y) for y in (-1.5, -7.5)]
    G.box('signblue', 22.84, 4.33, 2.06, 23.42, 4.36, 2.36)
