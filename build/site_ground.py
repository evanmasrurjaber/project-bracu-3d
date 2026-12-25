"""Campus grounds: undercroft columns and stairs, brick halls, ponds, paths, gate, walkway, planting -> data/ground.npz"""
import time, json; T0 = time.time()
from geom import *
from shapely import wkt
import annex; from plants import Garden
rng = np.random.default_rng(5); G = Geo(); LEAF = []; TREES = []
px = lambda P: [((x-1300)/7.722, (910.4-y)/7.722) for x, y in P]; pg = lambda P: Polygon(px(P)).buffer(0)
F = json.load(open(R+'/data/city_flat.json')); site = wkt.loads(F['site']).buffer(0); ZB = 12.35
TX = [-54., -27., 0., 27., 54.]

def leaves(p, z, dens, size, kind=1, dome=.5):
    """Shrubs over a polygon."""
    if p.is_empty: return
    x0, y0, x1, y1 = p.bounds; n = int((x1-x0)*(y1-y0)*dens); x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n); k = shapely.contains_xy(p, x, y); x, y = x[k], y[k]; m = len(x)
    if m: LEAF.append(np.c_[x, y, z+rng.uniform(.1, dome, m), rng.normal(0, .55, m), rng.normal(0, .55, m), np.full(m, .9), rng.uniform(*size, m), np.full(m, kind)])
def hang(x0, y0, x1, y1, ztop, drop, dens, kind=3, size=(.5, .9)):
    """Creepers hanging over an edge."""
    L = np.hypot(x1-x0, y1-y0); n = int(L*drop*dens); u = rng.random(n); st = np.floor(u*L/.45); h = np.sin(st*78.233)*43758.5453; h -= np.floor(h); d = rng.beta(1, 1.6, n)*drop*(.35+.65*h)
    nx, ny = (y1-y0)/L, -(x1-x0)/L; o = rng.uniform(-.12, .28, n); LEAF.append(np.c_[x0+(x1-x0)*u+nx*o, y0+(y1-y0)*u+ny*o, ztop-d, np.full(n, nx)+rng.normal(0, .3, n), np.full(n, ny)+rng.normal(0, .3, n), rng.normal(.2, .2, n), rng.uniform(*size, n), np.full(n, kind)])

# ---------------------------------------------------------------- water
W1 = pg([(815,508),(846,508),(846,578),(896,578),(896,612),(878,612),(878,870),(895,870),(895,955),(950,966),(1055,966),(1055,950),(1120,950),(1120,980),(1265,980),(1265,1040),(1168,1040),(1100,1040),(1100,1125),(1050,1125),(1050,1046),(850,1046),(848,880),(822,860)])
W2 = pg([(1338,981),(1476,981),(1476,1015),(1523,1015),(1523,1300),(1545,1300),(1545,1482),(1440,1482),(1440,1338),(1427,1338),(1427,1165),(1400,1165),(1400,1010),(1338,1010)])
W3 = pg([(850,1100),(922,1100),(960,1122),(850,1122)]); W4 = pg([(1052,1126),(1138,1126),(1138,1156),(1052,1156)])
HM = pg([(828,360),(842,332),(870,320),(905,326),(950,342),(1000,378),(1038,418),(1056,445),(850,445),(833,412)]).buffer(-.6).buffer(.6)
BP = pg([(1113,405),(1118,370),(1148,312),(1190,247),(1215,224),(1240,218),(1270,228),(1300,262),(1315,310),(1318,350),(1302,385),(1270,406),(1200,413),(1130,413)]).buffer(-3).buffer(3)
WATER = shapely.union_all([W1, W2, W3, W4, HM, BP]); WN = shapely.union_all([HM, BP])
LOWN = shapely.union_all([sbox(-66, 60.0, 6.5, 91.5), sbox(-17.0, 91.0, 6.5, 96.4)]); LOWS = Polygon([(5.5, -20.3), (13.0, -20.3), (13.0, -32.9), (16.5, -32.9), (16.5, -55.3), (18.2, -55.3), (18.2, -74.3), (21.1, -74.3), (21.1, -76.9), (11.2, -76.9), (2.0, -30.0)]); LOWE = Polygon([(18.2, -55.3), (18.2, -74.3), (21.1, -74.3), (21.1, -76.9), (11.2, -76.9), (11.2, -55.3)])
LEVEL = [(LOWE, -.92), (LOWS, -.55)]
# north garden: low ground round the ponds, six shallow steps below the promenade; the apron, the brick path and the way to the annex slope through it
ROUTE = shapely.union_all([annex.APRON, annex.REDW, annex.WAYN]).buffer(.01); NREG = shapely.union_all([LOWN.buffer(3.3), ROUTE.buffer(2.7)]).intersection(sbox(-200, 58.05, 200, 200)); shapely.prepare(LOWN); shapely.prepare(ROUTE)
_sm = lambda q: (lambda c: c*c*(3-2*c))(np.clip(q, 0, 1)); zr = lambda y: -.04-.69*_sm((y-58.4)/10.2)+.73*_sm((y-82.)/15.)
def Hn(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); P = shapely.points(x, y); d, e = shapely.distance(LOWN, P), shapely.distance(ROUTE, P); h = np.where(y < 59.995, 0., -.75*(1-_sm(d/3.2)))
    return np.where((y < 59.995) & (e > .02), h, zr(y)+(h-zr(y))*_sm(e/2.6))
lev = lambda x, y: float(Hn(x, y)) if y > 58.1 else next((z for q, z in LEVEL if shapely.contains_xy(q, x, y)), 0.)
br1 = pg([(977,940),(1001,940),(1001,1085),(977,1085)]); br2 = pg([(1185,975),(1209,975),(1209,1075),(1185,1075)])      # foot bridges
isl = sbox(21.8, -71.6, 29.4, -64.3); WATER = WATER.difference(shapely.union_all([br1, br2, isl]))
pads = shapely.union_all([sbox(-54-1.72, y-1.72, -54+1.72, y+1.72) for y in (36, 27, 18, 9, 0, -9)]+[sbox(27-1.72, y-1.72, 27+1.72, y+1.72) for y in (-18, -27, -36, -45)]+[sbox(-27-1.72, -10.72, -27+1.72, -7.28)]); WATER = WATER.difference(pads)
# ---------------------------------------------------------------- hard ground
OUT = Polygon([(-59, 54), (59, 54), (59, 9.3), (61.4, 9.3), (61.4, -49), (59, -64), (22, -64), (22, -49), (19.6, -49), (19.6, -14.7), (6, -19), (-19, -20), (-19, -28), (-59, -28)])
PROM = shapely.union_all([sbox(-59.6, 49.6, 45.8, 58.05), sbox(-69.9, 50.55, -59.5, 58.05)]); PAVE = shapely.union_all([sbox(-49.6, -9, -4.5, 5), sbox(-49.6, 4, -45, 55), sbox(-19, -9, 31.6, 12), sbox(31.6, -82, 36.9, 55), sbox(36.9, -82, 44.2, 55), sbox(22.7, -14.7, 31.6, 12), sbox(29, -50, 31.7, -9), sbox(-59, 49, 59, 55)]+[sbox(c-7.6, 50, c+7.6, 57.6) for c in TX]).difference(sbox(-80, 49.6, 80, 58.1))          # the promenade is washed concrete, not brick (video)
NR = pg([(760,455),(1785,455),(1800,500),(1800,520),(760,520)]).union(pg([(1040,380),(1062,440),(1062,460),(1020,460)]))                        # north service road
WAY = sbox(-91, 68.7, -82.6, 73.3)               # passage through the green-roofed block at the end of the west drive
WDR = shapely.union_all([shapely.LineString([(-110.6, 72.4), (-92.4, 71.0)]).buffer(2.35, cap_style='flat'), sbox(-93, 68.7, -78.6, 73.3), sbox(-83.6, 60, -78.6, 73.3)])
YARD = pg([(664,375),(812,375),(812,690),(745,690),(745,460),(664,460)])
# drive on the east side, traced from the ground-floor plan: in along the building, round the north stair, back on the outer lane.
# RA, RB: the two car ramps to the basement, both open at their south end and going down northwards
ER = pg([(1654,462),(1718,466),(1745,472),(1766,486),(1780,508),(1787,545),(1782,600),(1778,640),(1783,690),(1783,900),(1779,912),(1779,1244),(1813,1244),(1816,1262),(1828,1288),(1850,1304),(2070,1372),(2110,1385),(2128,1597),(2095,1590),(2055,1527),(1778,1503),(1654,1503)])
RA = pg([(1725,702),(1754,702),(1754,911),(1725,911)]); RB = pg([(1780,981),(1811,981),(1811,1244.4),(1780,1244.4)]); VENT = pg([(1779,912),(1811,960),(1811,981),(1779,981)])
islN = pg([(1695,522),(1701,511),(1718,505),(1735,511),(1741,522),(1741,620),(1747,650),(1753,680),(1754.5,702),(1725,702),(1725,911),(1722,918),(1714,921),(1707,918),(1704,911),(1704,697),(1696,675),(1695,660)]); islS = pg([(1755,918),(1755,1252),(1752,1263),(1741,1271),(1728,1274),(1714,1270),(1705,1260),(1703,1250),(1703,985),(1708,970),(1722,960),(1738,950),(1748,935)])
isl1 = shapely.union_all([islN.buffer(-.45).buffer(.45), islS.buffer(-.7).buffer(.7)]); isl2 = pg([(1690,1312),(1770,1320),(1790,1340),(1850,1360),(2050,1408),(2070,1418),(2050,1428),(1720,1400),(1720,1462),(2060,1485),(2055,1500),(1850,1475),(1710,1470),(1686,1440)]).buffer(-.3).buffer(.3); chev = pg([(1720,1402),(1845,1402),(2050,1428),(2055,1484),(1845,1462),(1720,1462)])
PATH = shapely.union_all([shapely.LineString(px(P)).buffer(w) for P, w in (([(1150,1060),(1385,1060)], 1.5), ([(1040,1075),(1040,1165)], 1.5), ([(1082,1170),(1082,1275)], 1.3), ([(850,1132),(960,1132),(975,1100)], 1.2), ([(1062,1165),(1150,1165),(1160,1070)], 1.3), ([(600,365),(640,320),(720,300),(800,305),(880,298),(960,322),(1020,350),(1070,372)], 1.6), ([(690,1050),(850,1050)], 3.0))])
SQ = shapely.union_all([sbox(9.7, -33.2, 12.65, -19.4), sbox(11.0, -35.6, 16.1, -32.8), sbox(13.9, -54.8, 16.1, -35.4), sbox(12.9, -76.6, 17.86, -54.6), sbox(17.8, -76.6, 31.4, -74.34)]); PLZ = pg([(690,1040),(850,1035),(850,1115),(690,1175)]); SDK = pg([(1450,1540),(1610,1490),(1778,1506),(1778,1570),(1608,1580),(1538,1589),(1460,1618)])
FORE = pg([(2084,1300),(2230,1300),(2230,1660),(2052,1660)]); STAIRZ = sbox(22.4, -64.0, 31.1, -51.7); CIRC = shapely.Point(-13.5, -2.0).buffer(6.7, quad_segs=24); STEPN = shapely.union_all([sbox(-63, 58.05, -33.42, 60.33), sbox(-23.18, 58.05, 8.6, 60.33)]); STEPZ = sbox(21.1, -76.7, 26.72, -74.3); COURTZ = sbox(21.8, -71.6, 29.4, -64.3)
WATER = WATER.difference(STAIRZ).difference(COURTZ.buffer(.0))
CWALK = shapely.LineString(px([(1420,1515),(1778,1515),(2055,1545),(2092,1549)])).buffer(1.72, cap_style='flat', join_style='mitre')          # floor of the covered walkway: grey concrete, as beside the creeper wall in the September video
A2_ = shapely.union_all([PROM, annex.APRON]); drum = shapely.union_all([shapely.LineString([(c, 45.0), (c, 51.0)]).buffer(4.45) for c in TX if c < 50])
A3_ = shapely.union_all([A2_, annex.LOOP, annex.REDW]).buffer(.03).buffer(-.03)
BAND = shapely.union_all([A3_.difference(A3_.buffer(-.36)).intersection(A2_).intersection(sbox(-200, 50.3, 45.4, 200)), drum.difference(drum.buffer(-.36)).intersection(PROM)]).difference(shapely.union_all([annex.ROAD, annex.REDW, annex.LOOP]).buffer(.05))          # red brick bands
order = [('water', WATER), ('mandala', CIRC), ('conpath', STAIRZ), ('box', shapely.union_all([pads, STEPZ, COURTZ, STEPN])), ('redband', BAND), ('promen', A2_), ('way', shapely.union_all([annex.REDW, annex.WAYN, annex.LOOP]).buffer(.05).buffer(-.05)), ('conpath2', CWALK), ('paver', PAVE), ('npath', shapely.union_all([PATH, PLZ]).intersection(sbox(-200, 58.05, 200, 200))), ('path', shapely.union_all([PATH, br1, br2, isl, SQ, PLZ])), ('chev', chev), ('ramps', shapely.union_all([RA, RB, VENT])), ('garden', isl1.union(isl2)), ('drive', shapely.union_all([ER, FORE])), ('slabdrive', WDR), ('turfstone', YARD), ('plaza', SDK),
    ('zig', annex.ZIG), ('slabbed', annex.PAV), ('courtred', annex.COURT), ('grass', annex.LAWN.difference(annex.WALKN.buffer(1.3))), ('field', annex.FIELD), ('sand', annex.CLEAR), ('rough', annex.NZONE.union(annex.YARDN).union(annex.LAWN))]
used = Polygon(); Z = {}
for k, p in order: Z[k] = p.intersection(site.buffer(.01)).difference(used).buffer(0); used = used.union(p)
Z['garden'] = Z['garden'].union(site.difference(used)).buffer(0)
BASE = {'garden': .10, 'drive': -.04, 'promen': -.04, 'redband': -.04, 'rough': .02, 'field': .03}; NAME = {'path': 'alpana', 'npath': 'conpath', 'slabbed': 'plaza', 'way': 'zig', 'conpath2': 'conpath', 'redpave': 'paver'}
for k, p in Z.items():
    if k in ('water', 'box', 'chev', 'ramps'): continue
    if k == 'garden': p = p.difference(sbox(18.3, -74.37, 31.42, -73.97))          # the pool wall stands here, not soil
    nz = p.intersection(NREG)
    if nz.area > 1e-3: G.drape(NAME.get(k, k), nz, lambda x, y, b=0. if k in ('promen', 'redband') else BASE.get(k, 0.): b+Hn(x, y), 1.); p = p.difference(NREG)
    rest = p
    for q, z in LEVEL: G.flat(NAME.get(k, k), rest.intersection(q), BASE.get(k, 0.)+z, True, 6); rest = rest.difference(q)
    G.flat(NAME.get(k, k), rest, BASE.get(k, 0.), True, 6)
def levv(x, y):
    h = np.where(y > 58.06, Hn(x, y), 0.); q = shapely.points(x, y)
    for P_, z_ in LEVEL[::-1]: h = np.where(shapely.contains(P_, q), z_, h)
    return h
def skirt(P, m, base, drop=.34):                    # planted ground stands a little higher than paths: close its edge so no gap shows
    for q in shapely.get_parts(P):
        if q.geom_type != 'Polygon' or q.area < .02: continue
        q = shapely.geometry.polygon.orient(q, 1)
        for r in [q.exterior, *q.interiors]:
            c = shapely.get_coordinates(shapely.segmentize(r, 1.2)); a, b = c[:-1], c[1:]; d = b-a; l = np.linalg.norm(d, axis=1); k = l > .004; a, b, d = a[k], b[k], d[k]/l[k][:, None]; n = np.c_[-d[:, 1], d[:, 0]]*.02
            k = ~shapely.contains_xy(NOSK, *((a+b)/2).T); a, b, d, n = a[k], b[k], d[k], n[k]
            za, zb = levv(*(a+n+d*.01).T)+base, levv(*(b+n-d*.01).T)+base; G.quads(m, np.stack([np.c_[a, za-drop], np.c_[b, zb-drop], np.c_[b, zb], np.c_[a, za]], 1))
# not where a ramp wall or a kerb stands in the same plane
NOSK = shapely.union_all([g.boundary for g in (chev, RA, RB, Z['drive'], annex.REDW, annex.LOOP, annex.WAYN, annex.APRON)]).buffer(.045); shapely.prepare(NOSK)
for k_ in ('garden', 'rough', 'field'):
    if k_ in Z: skirt(Z[k_], k_, BASE[k_])
G.flat('drive', chev.intersection(sbox(97.09, -80, 99, -60)), -.04)
def edging(P, m, w=.10, z0=-.35, z1=.125, skip=None):           # low upright edge along a path, following the ground
    for q in shapely.get_parts(P):
        c = shapely.get_coordinates(shapely.segmentize(shapely.geometry.polygon.orient(q, 1).exterior, 1.)); a, b = c[:-1], c[1:]; d = (b-a)/np.maximum(np.linalg.norm(b-a, axis=1), 1e-9)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]*w; e = (a+b)/2+n/2
        k = np.linalg.norm(b-a, axis=1) > .02
        if skip is not None: k &= ~shapely.contains_xy(skip, e[:, 0], e[:, 1])
        a, b, n = a[k], b[k], n[k]; ha, hb = Hn(a[:, 0], a[:, 1]), Hn(b[:, 0], b[:, 1]); G.hexa(m, np.stack([np.c_[a, ha+z0], np.c_[a+n, ha+z0], np.c_[b+n, hb+z0], np.c_[b, hb+z0], np.c_[a, ha+z1], np.c_[a+n, ha+z1], np.c_[b+n, hb+z1], np.c_[b, hb+z1]], 1), 'xXyYZ')
_J = shapely.union_all([annex.REDW, annex.LOOP, annex.WAYN, annex.ROAD, Z['npath'], annex.WALKN.buffer(1.05), PROM]).buffer(.04)
edging(shapely.union_all([annex.REDW, annex.WAYN, annex.LOOP]).buffer(.05).buffer(-.05), 'precast', skip=shapely.union_all([annex.ROAD, annex.APRON, annex.WALKN.buffer(1.05), Z['npath']]).buffer(.05))
edging(shapely.union_all([annex.APRON, annex.REDW, annex.LOOP]).intersection(sbox(-40, 58.05, -20, 69.5)), 'concrete', w=.24, z0=-1.3, z1=.10, skip=shapely.union_all([sbox(-60, 40, 0, 58.2), sbox(-60, 69.2, 0, 80), PATH.buffer(.05), annex.LOOP.buffer(.05)]))
hard = Z['drive']; kerb = hard.buffer(.17, join_style='mitre').difference(hard).intersection(Z['garden']).difference(shapely.union_all([sbox(p_.bounds[0]-.05, p_.bounds[1]-1.2, p_.bounds[2]+.05, p_.bounds[1]+.6) for p_ in (RA, RB)]+[sbox(96.0, -74.6, 99, -66.6)])); G.prism(kerb, -.12, .13, 'precast', 'precast')
# bus ramp to the basement: from the gate down to the first basement floor (6.07 m below ground in the architects' section)
RX0, RX1, RZ = 54.4, 95.5, -6.07; ryn = lambda x: np.interp(x, [54.4, 70.6, 97.1], [-63.7, -63.7, -67.0]); rys = lambda x: np.interp(x, [54.4, 70.6, 97.4], [-71.4, -71.4, -74.25])
def rz(x): s_ = np.clip((RX1-np.asarray(x, float))/(RX1-RX0), 0, 1); return -.04+(RZ+.04)*(s_-np.sin(2*np.pi*s_)/(2*np.pi)*.22)
rx = np.linspace(RX0, 97.1, 38); ru = np.linspace(0, 1, 6)
G.quads('rampdrive', [[(rx[i], ryn(rx[i])+(rys(rx[i])-ryn(rx[i]))*ru[j+1], rz(rx[i])), (rx[i+1], ryn(rx[i+1])+(rys(rx[i+1])-ryn(rx[i+1]))*ru[j+1], rz(rx[i+1])), (rx[i+1], ryn(rx[i+1])+(rys(rx[i+1])-ryn(rx[i+1]))*ru[j], rz(rx[i+1])), (rx[i], ryn(rx[i])+(rys(rx[i])-ryn(rx[i]))*ru[j], rz(rx[i]))] for i in range(len(rx)-1) for j in range(5)])
top_ = np.where(rx > 93.5, .95-(rx-93.5)*.18, .95)
for f_, sg_ in ((ryn, 1), (rys, -1)):                    # retaining walls that rise to a parapet above the planting
    a_, b_ = np.c_[rx, f_(rx), rz(rx)-.25], np.c_[rx, f_(rx), top_]; c_ = np.c_[rx, f_(rx)+sg_*.30, top_]; e_ = np.c_[rx, f_(rx)+sg_*.30, np.full(len(rx), -.15)]
    G.strip('concrete', a_, b_, flip=sg_ < 0); G.strip('concrete', b_, c_, False, flip=sg_ < 0); G.strip('concrete', e_, c_, flip=sg_ > 0); y_ = float(f_(97.1)); G.box('concrete', 97.05, min(y_, y_+sg_*.3), -.2, 97.25, max(y_, y_+sg_*.3), top_[-1])
RT_ = sbox(33.0, -71.4, RX0, -63.7); G.flat('rampdrive', RT_, RZ, True, 1.6); G.flat('inner', RT_, -.78, False, 2); G.box('concrete', 33.0, -71.7, RZ-.2, RX0, -71.4, -.7, 'Y'); G.box('concrete', 33.0, -63.7, RZ-.2, RX0, -63.4, -.7, 'y'); G.box('void', 32.9, -71.4, RZ, 33.0, -63.7, -.78, 'X')
G.box('concrete', RX0-.45, -71.72, -1.15, RX0, -63.38, .95); G.box('grate', RX0+.35, -71.35, RZ+.01, RX0+.70, -63.75, RZ+.055, 'xXyYZ')
for x_ in (38.5, 45.0, 51.5): [G.cyl('concrete', x_, y_, .3, RZ, -.78, 16) for y_ in (-71.0, -64.1)]; [G.boxes('stepy', [(x_-.31, y_-.31, RZ+.0, x_+.31, y_+.31, RZ+1.1)]) for y_ in (-71.0, -64.1)] if False else None
def carramp(P, zend, east=.95, west=.45):
    """Car ramp: level with the drive at its south end, going down northwards under a header wall into a dark tunnel."""
    x0, ys_, x1, yn_ = P.bounds; y = np.linspace(ys_, yn_, 26); s_ = (y-ys_)/(yn_-ys_); z = -.04+(zend+.04)*(s_-np.sin(2*np.pi*s_)/(2*np.pi)*.20); xs = np.linspace(x0, x1, 4)
    G.quads('rampcar', [[(xs[j], y[i], z[i]), (xs[j+1], y[i], z[i]), (xs[j+1], y[i+1], z[i+1]), (xs[j], y[i+1], z[i+1])] for i in range(25) for j in range(3)])
    for x, sg, tp in ((x1, 1, east), (x0, -1, west)):
        a, b = np.c_[np.full(26, x), y, z-.25], np.c_[np.full(26, x), y, np.full(26, tp)]; c = b+[sg*.24, 0, 0]; e = c*[1, 1, 0]+[0, 0, -.15]
        G.strip('concrete', a, b, flip=sg > 0); G.strip('concrete', b, c, False, flip=sg > 0); G.strip('concrete', e, c, flip=sg < 0); G.box('concrete', min(x, x+sg*.24), ys_-.02, -.2, max(x, x+sg*.24), ys_, tp)
    G.box('concrete', x0-.24, yn_-.02, -.95, x1+.24, yn_+.30, .95); zt = zend-1.2; q = sbox(x0, yn_, x1, yn_+11)
    G.quads('rampcar', [[(x0, yn_+i*2.2, zend-i*.24), (x1, yn_+i*2.2, zend-i*.24), (x1, yn_+(i+1)*2.2, zend-(i+1)*.24), (x0, yn_+(i+1)*2.2, zend-(i+1)*.24)] for i in range(5)]); G.flat('inner', q, -.92, False, 2.2); G.box('concrete', x0-.2, yn_, zt-.3, x0, yn_+11, -.9, 'X'); G.box('concrete', x1, yn_, zt-.3, x1+.2, yn_+11, -.9, 'x'); G.box('void', x0, yn_+11, zt-.3, x1, yn_+11.1, -.9, 'y'); return x0, x1, ys_, yn_, zend
CR = [carramp(RA, -3.75), carramp(RB, -4.6)]
G.prism(VENT.difference(VENT.buffer(-.28, join_style='mitre')), -.2, 1.05, 'concrete', 'concrete'); G.prism(VENT.buffer(-.28, join_style='mitre'), .82, .86, None, 'grate')
ZWS, ZWN, ZWB = -.20, -1.20, -1.90                       # water levels: south pools, half-moon pond, round pond
G.flat('water', WATER.difference(WN).difference(sbox(29.3, -69.3, 31.728, -65.8)), ZWS, True, 3); G.flat('pond', HM, ZWN, True, 3); G.flat('pond', BP, ZWB, True, 3); G.flat('poolbed', WATER.difference(WN), -.95, True, 4); G.flat('garden', WN, -2.6, True, 6)
def rim(P, z0, z1, m='precast'):                        # upright edges round a pond, facing the water (also round bridges and planters standing in it)
    for q in shapely.get_parts(P):
        q = shapely.geometry.polygon.orient(q, 1)
        for r in [q.exterior, *q.interiors]: c = np.array(r.coords); G.quads(m, np.stack([np.c_[c[1:], np.full(len(c)-1, z0)], np.c_[c[:-1], np.full(len(c)-1, z0)], np.c_[c[:-1], np.full(len(c)-1, z1)], np.c_[c[1:], np.full(len(c)-1, z1)]], 1))
rim(WATER.difference(WN), -1., 0.); rim(HM, -1.6, -.72)
gar = shapely.union_all([LOWS, LOWE]); cur = W2.buffer(.34, join_style='mitre').difference(W2).intersection(gar.buffer(.5)).difference(shapely.union_all([W1, sbox(18.4, -80, 40, -70)])); G.prism(cur, -1.0, -.05, 'concrete', 'concrete'); LOWWALL = cur          # low wall between the pool and the sunken path
for i, (x0, x1) in enumerate(((21.1, 21.5), (21.5, 23.7), (23.7, 24.1), (24.1, 26.3), (26.3, 26.7), (26.7, 26.73))): z = -.92+(i+1)*.153; G.box('alpana' if i % 2 else 'conpath', x0, -76.66, -1.1, x1, -74.32, z); G.box('stepy', x0-.004, -76.62, z-.05, x0+.05, -74.36, z+.004)
G.box('concrete', 18.35, -74.36, -1.1, 31.35, -74.0, .35)          # wall between the pool and the walkway, height from the architect's photograph
for i in range(2): G.box('plaza', 12.9, -54.95-i*.42, -1.1, 17.86, -54.6-i*.42+.07, -.55-(i+1)*.185)
for xa_, xb_ in ((-63, -33.42), (-23.18, 8.6)):          # broad concrete steps down to the garden, with a gap for the apron
    for i in range(6): z_ = -.04-.71*(i+1)/7; G.box('plaza', xa_, 58.05+i*.38, -1.0, xb_, 58.05+(i+1)*.38, z_, 'xXYZ')
    [G.box('concrete', x, 58.0, -1.05, x+.24, 60.4, .10, 'xXyYZ') for x in (xa_ if xa_ < -40 else xa_-.24, xb_ if xb_ < 0 else xb_-.0)]
for i in range(3): r0, r1 = BP.buffer(.05+.82*i), BP.buffer(.87+.82*i); G.prism(r1.difference(r0), -2.4, -1.62+.36*i, 'gabion', 'gabion')              # stepped stone cages round the pond, overgrown now
rimZ = site.buffer(.02).difference(site.buffer(-.22)).difference(pg([(2040,1330),(2180,1330),(2180,1610),(2040,1610)])).difference(pg([(1590,1560),(1650,1560),(1650,1600),(1590,1600)])).difference(shapely.union_all([annex.NZONE.buffer(1.5), annex.FIELD.buffer(1.0)])); G.prism(rimZ, -1.1, .55, 'brick', 'concrete')       # boundary wall and fence
c = np.array(site.buffer(-.1).exterior.coords); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; t = np.arange(0, s[-1], .16); fx, fy = np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1]); k = shapely.contains_xy(rimZ.buffer(.2), fx, fy); fx, fy = fx[k], fy[k]
G.boxes('vinefin', np.c_[fx-.02, fy-.02, np.full(len(fx), .55), fx+.02, fy+.02, np.full(len(fx), 2.3)], 'xXyY')

# ---------------------------------------------------------------- undercroft: columns, racetrack stairs
col = [(-54, y) for y in (36, 27, 18, 9, 0, -9, -18)]+[(-27, 0), (-27, -9), (-27, -18), (0, 0), (0, -9)]+[(27, y) for y in (0, -9, -18, -27, -36, -45)]+[(54, y) for y in (36, 27, 18, 9, 0, -9, -18, -27, -36, -45)]
st = [(c, 45.1, 1) for c in TX]+[(-54, -18.2, -1), (-27, -18.2, -1), (0, -9.2, -1), (27, -54.3, -1), (54, -54.3, -1)]
C = np.array(col, float); G.cyl('concrete', C[:, 0], C[:, 1], .78, -1., 11.3, 32); G.cyl('concrete', C[:, 0], C[:, 1], .80, 11.25, 12.02, 32, r1=1.36); G.cyl('concrete', C[:, 0], C[:, 1], 1.36, 12.02, 12.16, 32, r1=1.38); G.cyl('void', C[:, 0], C[:, 1], 1.30, 12.16, ZB, 32)
PLANTERS = []; PADS = np.array([(-54, y) for y in (36, 27, 18, 9, 0, -9)]+[(27, y) for y in (-18, -27, -36, -45)]+[(-27, -9)], float)
for x, y in PADS:                                  # concrete box standing in the water, creeper on a wire cage round the column
    p = sbox(x-1.72, y-1.72, x+1.72, y+1.72); G.prism(p.difference(p.buffer(-.16, join_style='mitre')), -1.0, 1.0, 'concrete', 'concrete'); G.flat('garden', p.buffer(-.15, join_style='mitre'), .86, True)
    a = np.linspace(0, 2*np.pi, 25); r = .83; ring = np.c_[x+r*np.cos(a), y+r*np.sin(a)]
    for z in 10.45-1.14*np.arange(9): G.beam('steelgrey', np.c_[ring[:-1], np.full(24, z)], np.c_[ring[1:], np.full(24, z)], .05)
    G.beam('steelgrey', np.c_[ring[:-1:3], np.full(8, .9)], np.c_[ring[:-1:3], np.full(8, 11.2)], .016)
    a0 = 1.2 if x > 0 else rng.uniform(0, 6.28); m = 620; q = a0+rng.normal(0, .85, m); st_ = np.floor(q/.34); h = (np.abs(np.sin(st_*12.9898+x+y*3.1)*43758.5453) % 1)**.8; z = 1.0+rng.random(m)**1.25*(2.2+8.0*h); o = r+rng.uniform(.02, .22, m); LEAF.append(np.c_[x+o*np.cos(q), y+o*np.sin(q), z, np.cos(q), np.sin(q), rng.normal(.0, .35, m), rng.uniform(.24, .46, m), np.zeros(m)])
    leaves(p.buffer(-.2), .85, 11, (.4, .8), 1, .6); PLANTERS.append((x, y))
def stair(cx, yb, s):
    """Rounded stair drum from the storey plan: two flights of nine steps along the sides, a flight of four across the back.
    s=+1 stands on the north side, s=-1 is the same turned round. Levels as measured in photos of the north and south drums."""
    ro, b0, b1, R_, rise = 3.02, .45, 7.4, 2.15, 3.07; z0 = .28-9/22*rise; closed = False; bridge = s < 0 and cx == 27; mm = -1 if s > 0 or bridge else 1
    G.cyl('concrete', cx, yb+s*4.4, .75, -.3, ZB, 28); G.cyl('concrete', cx, yb, .80, -.3, ZB, 28)
    O, I, L, K_ = [], [], [], []                     # outer edge, inner edge, level inside one turn, kind (0 landing, 1 flight)
    def add(o, i, l, k=0): O.append(o); I.append(i); L.append(l); K_.append(k)
    arc = lambda ca, cb, q0, q1, n=9: [(ca+R_*np.cos(q), cb+R_*np.sin(q)) for q in np.linspace(q0, q1, n)]; h = np.pi/2; c = ro-R_
    add((.45, b0), (.45, 2.7), 0); add((c, b0), (.71, 2.7), 0)
    for p in arc(c, b0+R_, -h, 0)[1:]: add(p, (.71, 2.7), 0)
    for j in range(10): add((ro, 2.95+2.2*j/9), (.71, 2.95+2.2*j/9), j/22, 1 if j < 9 else 0)
    for p in (arc(c, b1-R_, 0, h) if not bridge else [(ro, 5.15), (4.05, 5.15), (4.05, b1), (c, b1)]): add(p, (.71, 5.15), 9/22)
    for p in arc(-c, b1-R_, h, 2*h): add(p, (-.71, 5.15), 9/22)
    for j in range(10): add((-ro, 5.15-2.2*j/9), (-.71, 5.15-2.2*j/9), (9+j)/22, 1 if j < 9 else 0)
    for p in arc(-c, b0+R_, 2*h, 3*h): add(p, (-.71, 2.7), 18/22)
    for j in range(4): add((-.45+.9*j/4, b0), (-.45+.9*j/4, 2.7), (18+j)/22, 1)
    O, I, L, K_ = np.array(O), np.array(I), np.array(L), np.array(K_); n = len(O); W_ = lambda P, z: np.c_[cx+s*mm*P[:, 0], yb+s*P[:, 1], z]; fl = mm < 0
    z = np.concatenate([z0+(L+k)*rise for k in range(-1, 5)]); o, i, kd = W_(np.tile(O, (6, 1)), z), W_(np.tile(I, (6, 1)), z), np.tile(K_, 6); j = (z > -.2) & (z < ZB+.05); o, i, kd = o[j], i[j], kd[j]; z = o[:, 2]
    d = i[:, :2]-o[:, :2]; oi = o.copy(); oi[:, :2] = o[:, :2]+d*(.16/np.linalg.norm(d, axis=1))[:, None]; top = np.minimum(z+1.1, ZB); top = np.where(z > 10.2, ZB, top) if closed else top
    T1, T2 = np.c_[o[:, :2], top], np.c_[oi[:, :2], top]; dn, dn2 = np.array([0, 0, -.5]), np.array([0, 0, -.3])
    G.strip('concrete', o+dn, T1, flip=fl); G.strip('concrete', oi, T2, flip=not fl); G.strip('concrete', T1, T2, False, flip=fl); G.strip('concrete', i+dn2, o+dn, False, flip=fl); G.strip('concrete', i+dn2, i, flip=not fl)
    for q in range(len(o)-1):
        if kd[q]:                                      # one step: the tread is a slab, its front edge painted yellow or orange
            zt = o[q+1, 2]; P = [oi[q], i[q], i[q+1], oi[q+1]]; P = [(p[0], p[1]) for p in P]; P = P if Polygon(P).exterior.is_ccw else P[::-1]
            G.hexa('concrete', [[(*p, zt-.32) for p in P]+[(*p, zt) for p in P]]); A_, B_ = oi[q, :2], i[q, :2]; d_ = (oi[q+1, :2]-A_)/np.linalg.norm(oi[q+1, :2]-A_); f_ = lambda u: A_+(B_-A_)*u-d_*.012       # riser: yellow at both ends, orange between
            for u0, u1, m_ in ((.04, .28, 'stepy'), (.28, .72, 'stepo'), (.72, .98, 'stepy')): Q_ = [(*f_(u0), zt-.13), (*f_(u1), zt-.13), (*f_(u1), zt-.012), (*f_(u0), zt-.012)]; n_ = np.cross(np.subtract(Q_[1], Q_[0]), np.subtract(Q_[3], Q_[0])); G.quad(m_, *(Q_ if n_[:2]@d_ < 0 else Q_[::-1]))
        else: G.quads('concrete', [[o[q], o[q+1], i[q+1], i[q]] if not fl else [i[q], i[q+1], o[q+1], o[q]]])
    for k in (-1, 1): G.cyl('precast', cx+k*2.78, yb+s*5.9, .075, -.1, 2.95, 10) if s > 0 else None
for a in st: stair(*a)
for cx, yb, s in st:                               # the solid base wall beside each stair
    G.box('brick', cx-3.6, yb-s*1.2, 0, cx-3.25, yb+s*3.6, 2.6 if s < 0 else 1.2)
    if s < 0 and cx != 27: G.box('brick', cx-3.6, yb+s*3.4, -.3, cx+.3, yb+s*7.7, .9); G.box('concrete', cx-3.7, yb+s*3.4, .9, cx+.4, yb+s*7.8, 1.0)

G.box('brick', 21.4, -58.1, -1., 22.4, -46.9, 3.10); G.box('concrete', 21.35, -58.15, 3.10, 22.45, -46.85, 3.34); G.prism(shapely.union_all([sbox(22.45, -54.4, 31.2, -51.6), sbox(22.45, -57.5, 24.0, -54.4)]), 3.08, 3.32, 'concrete', 'concrete', 'concrete')
G.box('void', 22.4, -52.1, -1., 31.2, -52.0, 3.08, 'Y'); G.boxes('steelgrey', [(x-.035, -52.0, -.3, x+.035, -51.9, 3.0) for x in np.arange(22.5, 31.15, .14)], 'xXY'); G.box('steelgrey', 22.4, -52.02, 2.94, 31.2, -51.86, 3.06); G.box('steelgrey', 22.4, -52.02, -.12, 31.2, -51.86, .0)
# pipes on the pool floor, seen through the water
PIPE = [((13.0, -17.5), (28.8, -17.5)), ((16.8, -10.8), (16.8, -62.0)), ((20.6, -15.2), (20.6, -46.0)), ((13.0, -31.4), (28.8, -31.4)), ((16.9, -44.2), (28.8, -44.2))]
for (x0, y0), (x1, y1) in PIPE: G.beam('pipe', (x0, y0, -.88), (x1, y1, -.88), .09)
G.box('precast', 20.0, -15.6, -.95, 21.2, -14.8, -.84, 'xXyYZ')
# ---------------------------------------------------------------- halls at ground level
def bronze(x0, x1, y, s, z0=0., balcony=0.):
    """Hall glazing as in the lawn photo: dark glass between slim red-brown posts, a pale sill, a band of clear glass with bronze
    fins above it; the first metres of that band can be an open balcony."""
    z1, z2 = 9.2, 9.62; G.box('hallglass', x0, y, z0, x1, y-s*.1, z1, 'yY'); n = max(2, round((x1-x0)/1.92)); xs = np.linspace(x0, x1, n+1)
    G.boxes('mullion', [(x-.045, min(y, y+s*.24), z0, x+.045, max(y, y+s*.24), z1) for x in xs], 'xXyYz'); G.boxes('mullion', [(x-.02, min(y, y+s*.07), z0, x+.02, max(y, y+s*.07), z1) for x in (xs[1:]+xs[:-1])/2], 'xXyYz')
    for z in (2.95, 6.1): G.box('mullion', x0, y-s*.05, z-.03, x1, y+s*.08, z+.03)
    G.box('precast', x0-.1, y-s*.3, z1, x1+.1, y+s*.42, z2); xb = x1-balcony; G.box('glass', x0, y, z2, xb, y-s*.1, ZB, 'yY'); m = max(2, round((xb-x0)/.93))
    G.boxes('bronze', [(x-(.05 if i % 2 else .075), min(y-s*.1, y+s*(.16 if i % 2 else .42)), z2, x+(.05 if i % 2 else .075), max(y-s*.1, y+s*(.16 if i % 2 else .42)), ZB) for i, x in enumerate(np.linspace(x0, xb, m+1))], 'xXyY'); G.box('bronze', x0, y-s*.05, z2+.62, xb, y+s*.06, z2+.67)
    if balcony: G.box('white', xb, y-s*1.9, z2, x1, y-s*2.0, ZB, 'yY'); G.box('inner', xb, y-s*2.0, z2-.02, x1, y, z2, 'Z'); G.box('white', xb, y+s*.30, z2, x1, y+s*.36, z2+.36); G.boxes('bronze', [(x-.02, min(y+s*.31, y+s*.35), z2+.36, x+.02, max(y+s*.31, y+s*.35), z2+1.05) for x in np.linspace(xb+.1, x1-.1, 6)], 'xXyY'); G.box('bronze', xb, y+s*.30, z2+1.03, x1, y+s*.36, z2+1.08); G.box('white', x1-.12, y+s*.2, z2, x1, y+s*.4, ZB)
def block(x0, y0, x1, y1, m='brick', z1=ZB): G.box(m, x0, y0, 0, x1, y1, z1, 'xXyY')
block(-49.6, 6, -45, 41); G.box('brick', -45.6, 4.5, 0, -45, 49.4, ZB); G.box('brick', -4.5, 4.5, 0, -3.9, 49.4, ZB)
for y, s in ((49.2, 1), (4.7, -1)):
    bronze(-45, -31.4, y, s); bronze(-22.6, -4.5, y, s, balcony=4.1 if s > 0 else 0.); G.box('inner', -31.4, y-s*2, 0, -22.6, y-s*2.2, ZB, 'yY')
    for x in (-31.4, -22.6, -45, -4.5): G.box('brick', x-.45, y-s*2.5, 0, x+.45, y+s*.9, ZB)
G.box('inner', -45, 26.8, 0, -4.5, 27.2, ZB, 'yY'); block(-3.9, 12, 4.7, 40)
G.box('concrete', 4.7, 48.6, 0, 22.7, 49.2, ZB); G.box('brick', 4.2, 47.5, 0, 4.8, 50.3, ZB); G.box('brick', 22.5, 47.5, 0, 23.1, 50.3, ZB); G.box('brick', 4.7, 12, 0, 22.7, 48.6, ZB, 'xX')
G.box('ribs', 4.7, 11.4, 5.7, 22.7, 12, ZB); G.box('glass', 4.7, 12.6, 0, 22.7, 12.7, 5.7, 'yY'); G.boxes('frame', [(x-.04, 12.4, 0, x+.04, 12.6, 5.7) for x in np.linspace(4.9, 22.5, 13)], 'xXyY')
block(22.7, 7, 31.6, 48.6); G.box('glass', 22.7, 6.95, 0.2, 31.6, 7, 3.2, 'y')
for y in np.arange(-56, 49, 9.):                   # brick spine: piers with jali screens either side of the tall void
    for x in (37.0, 43.9): G.box('brick', x-.32, y, 0, x+.32, y+4.6, ZB); G.box('jali', x-.2, y+4.6, 3.3, x+.2, y+9, ZB, 'xX'); G.box('concrete', x-.24, y+4.6, 2.95, x+.24, y+9, 3.3)
for k in range(-6, 1):                             # west edge: pairs of brick piers at every column, decks with metal balustrades
    for d in (-1.35, 1.35):
        if -57.5 < 9*k+d < 6.5: G.box('brick', 31.25, 9*k+d-.5, 0, 31.85, 9*k+d+.5, ZB)
for z in (3.3, 6.35, 9.45):
    G.box('inner', 31.3, -57.9, z-.35, 36.7, 6.9, z); G.box('precast', 31.12, -57.9, z-.42, 31.3, 6.9, z+.02)
    for k in range(-6, 1): y0, y1 = max(9*k-7.1, -57.8), 9*k-1.9; G.box('steel', 31.2, y0, z+1.05, 31.28, y1, z+1.11) if y1 > y0 else None; G.boxes('panel', [(31.22, a, z+.08, 31.25, a+.62, z+1.05) for a in np.arange(y0+.05, y1-.6, .68)])
G.box('brick', 37.3, 20, 0, 43.6, 20.3, ZB, 'yY'); G.box('brick', 37.3, -12, 0, 43.6, -11.7, ZB, 'yY')
def glassroom(x0, y0, x1, y1, z0, z1):            # two-storey rooms of glass hanging from the building
    G.box('glass', x0, y0, z0+.35, x1, y1, z1, 'xXyY'); G.box('precast', x0-.12, y0-.12, z0, x1+.12, y1+.12, z0+.35); n = round((y1-y0)/1.5); m = round((x1-x0)/1.5)
    for x, s in ((x0, -1), (x1, 1)): G.boxes('frame', [(min(x, x+s*.12), y-.03, z0+.35, max(x, x+s*.12), y+.03, z1) for y in np.linspace(y0, y1, n+1)], 'xXyY'); G.boxes('frame', [(min(x, x+s*.08), y0, z-.04, max(x, x+s*.08), y1, z+.04) for z in (z0+1.3, z0+3.3, z0+4.3)])
    for y, s in ((y0, -1), (y1, 1)): G.boxes('frame', [(x-.03, min(y, y+s*.12), z0+.35, x+.03, max(y, y+s*.12), z1) for x in np.linspace(x0, x1, m+1)], 'xXyY'); G.boxes('frame', [(x0, min(y, y+s*.08), z-.04, x1, max(y, y+s*.08), z+.04) for z in (z0+1.3, z0+3.3, z0+4.3)])
glassroom(44.3, -50, 52.4, 9.2, 6.2, ZB); glassroom(28.5, -47.2, 31.1, -20.4, 6.2, ZB)
# south portal, measured in the aerial close-up: two piers with decks between, a garden terrace at 6.35 m between long brick walls
for x0, x1 in ((31.1, 31.9), (36.75, 37.3)): G.box('brick', x0, -65.0, 0, x1, -57.6, 9.4); G.box('concrete', x0-.03, -65.03, 9.4, x1+.03, -57.6, 9.65); [G.box('concrete', x0-.02, -65.02, z-.36, x1+.02, -57.6, z) for z in (3.3, 6.35)]
for z in (3.3, 6.35, 9.45): G.box('precast', 31.9, -65.02, z-.42, 36.75, -64.8, z+.02); G.box('inner', 31.9, -64.8, z-.34, 36.75, -57.8, z)
G.boxes('steel', [(x-.018, -64.9, 3.3, x+.018, -64.86, 4.4) for x in np.arange(32.0, 36.7, .13)], 'xXyY'); G.box('steel', 31.9, -64.93, 4.38, 36.75, -64.83, 4.44); G.box('concrete', 32.6, -63.4, 6.35, 36.0, -62.6, 7.05)
G.box('concrete', 29.6, -66.9, 9.2, 37.7, -63.2, 9.7); leaves(sbox(29.3, -67.6, 37.9, -63.0), 9.6, 10, (.6, 1.2), 1, 1.7); leaves(sbox(29.3, -67.6, 37.9, -65.4), 9.0, 7, (.6, 1.1), 1, .9); leaves(sbox(30.5, -66.8, 37.0, -64.0), 10.6, 1.2, (.45, .8), 2, .9); hang(29.4, -67.3, 37.8, -67.3, 9.6, 3.4, 12); hang(29.4, -65.2, 29.4, -67.3, 9.6, 2.2, 9)
Wx, Ex, Tk = 37.3, 44.25, .45                     # west and east wall of the terrace: faces at 37.3 and 44.7
G.box('brick', Wx, -71.3, 3.3, Wx+Tk, -57.6, 6.4); G.box('concrete', Wx-.05, -71.3, 6.4, Wx+Tk+.05, -57.6, 6.7); G.box('concrete', Wx-.03, -71.3, 2.95, Wx+Tk+.03, -65.0, 3.3); G.box('jali', Wx-.02, -71.2, 3.7, Wx+.1, -64.1, 6.1, 'x')
G.boxes('white', [(Wx+.1, y-.015, 6.7, Wx+.14, y+.015, 7.75) for y in np.arange(-71.2, -58, .13)], 'xXyY'); G.box('white', Wx+.08, -71.3, 7.72, Wx+.17, -57.8, 7.78)
G.box('brick', Wx, -84.4, 0, Wx+Tk, -71.3, 7.7); G.box('concrete', Wx-.04, -84.44, 7.7, Wx+Tk+.04, -71.3, 7.95); [G.box('concrete', Wx-.02, -84.42, z-.3, Wx+Tk+.02, -71.3, z) for z in (3.3, 6.65)]; G.box('jali', Wx-.02, -80.6, 3.7, Wx+.1, -75.4, 6.1, 'x'); G.box('jali', Wx-.02, -76.7, .4, Wx+.1, -76.0, 2.6, 'x')
G.box('brick', Ex, -84.0, 0, Ex+Tk, -57.6, 7.6); G.box('concrete', Ex-.04, -84.04, 7.6, Ex+Tk+.04, -57.6, 7.85); [G.box('concrete', Ex-.02, -84.02, z-.3, Ex+Tk+.02, -57.6, z) for z in (3.3, 6.65)]
G.box('deck', Wx+Tk, -72.4, 6.2, Ex, -55.0, 6.35, 'Z'); G.box('inner', Wx+Tk, -72.4, 5.95, Ex, -55.0, 6.2, 'zyY'); G.box('concrete', Wx+Tk, -74.5, 5.15, Ex, -72.4, 6.5); G.boxes('steel', [(x-.018, -55.6, 6.35, x+.018, -55.56, 7.4) for x in np.arange(38, 44.2, .13)], 'xXyY'); G.box('steel', 37.8, -55.63, 7.38, 44.2, -55.53, 7.44)
leaves(sbox(Wx-.3, -75.6, Ex+.3, -72.0), 6.4, 9, (.7, 1.3), 1, 1.3); hang(Wx+.2, -74.6, Ex, -74.6, 6.5, 3.4, 14); hang(Wx-.1, -72.2, Wx-.1, -74.0, 7.6, 2.4, 14); TREES.extend([(41.6, -71.2, 6.35, 7.2, 2), (43.0, -69.4, 6.35, 4.4, 2)])
for x, y in ((42.9, -67.6), (43.6, -69.0), (38.6, -68.4)): G.box('brick', x-.3, y-.3, 0, x+.3, y+.3, 5.95, 'xXyY')
for k, (y0, y1) in enumerate(((-66.2, -64.0), (-64.0, -61.8), (-61.8, -59.6))): G.box('concrete', Wx+Tk, y0, 0, Ex, y1, .45+.45*k)
G.box('lawnbox', Wx+Tk, -83.6, .1, Ex, -74.6, .12, 'Z'); G.box('nameboard2', 31.35, -66.9, .1, 31.47, -66.1, 2.9); G.box('steel', 31.25, -66.95, 0, 31.57, -66.05, .1)
# sunken court on the pool, measured from the architect's photograph (camera solved with the floor plan, about 5 cm exact) and two newer photographs: a
# thin wall all round, a concrete bench 44 cm high along its inside, a round planter whose low ring is a second seat, three steps up to the brick plaza
PX_, PY_, CT_, CB_, CF_ = 25.6, -67.6, .12, -.015, -.455; O_ = sbox(21.72, -71.6, 29.45, -63.985); I_ = sbox(21.94, -71.38, 29.23, -64.205); GAP_ = sbox(29.0, -69.1, 32.0, -66.24)
w_ = shapely.union_all([O_.difference(I_), sbox(29.2, -66.24, 31.72, -65.72), sbox(29.2, -69.42, 31.72, -69.1)]).difference(GAP_); G.prism(w_, -1.0, CT_-.02, 'courtcon', 'courtcon'); G.prism(w_.buffer(-.02, join_style='mitre'), CT_-.02, CT_, 'courtcon', 'courtcon')
def ring_(a, b, c): return shapely.union_all([sbox(21.92, -71.4, 22.345-a, -64.185), sbox(21.92, -64.665+a, 29.25, -64.185), sbox(21.92, -71.4, 29.25, -70.93-a), sbox(28.74+a, -66.225+b, 29.25, -64.185), sbox(28.74+a, -71.4, 29.25, -69.115-b)])
b_ = ring_(0, 0, 0); G.prism(b_, CF_+.06, CB_-.015, 'courtcon', 'courtcon', 'courtcon'); G.prism(b_.buffer(-.015, join_style='mitre'), CB_-.015, CB_, 'courtcon', 'courtcon', None, .8); G.prism(ring_(.07, .06, 0), CF_-.1, CF_+.075, 'courtcon')
G.flat('courtfloor', I_.difference(ring_(.07, .06, 0)).difference(shapely.Point(PX_, PY_).buffer(1.45)), CF_, True, .45)
for x0, x1, z_ in ((29.22, 29.79, -.30), (29.79, 30.36, -.145), (30.36, 31.74, .012)): G.box('courtcon', x0, -69.12, -1.0, x1, -66.22, z_, 'xZ')
an = np.linspace(0, 2*np.pi, 49); C_ = lambda r, z: np.c_[PX_+r*np.cos(an), PY_+r*np.sin(an), np.full(49, z)]
G.cyl('courtcon', PX_, PY_, 1.524, CF_+.06, CB_-.02, 48); G.strip('courtcon', C_(1.524, CB_-.02), C_(1.50, CB_), False); G.strip('courtcon', C_(1.50, CB_), C_(1.04, CB_), False); G.strip('courtcon', C_(1.44, CF_+.06), C_(1.524, CF_+.06), False); G.cyl('courtcon', PX_, PY_, 1.45, CF_-.05, CF_+.08, 48)
G.cyl('courtcon', PX_, PY_, 1.074, CB_-.05, .42, 48); G.strip('courtcon', C_(1.074, .42), C_(1.05, .44), False); G.strip('courtcon', C_(1.05, .44), C_(.97, .44), False); G.strip('courtcon', C_(.97, .44), C_(.97, .34), False); G.cyl('garden', PX_, PY_, 1.0, .34, .37, 24, cap=True)
TREES.append((PX_, PY_, .36, 3.2, 5)); leaves(shapely.Point(PX_, PY_).buffer(.95), .34, 7, (.35, .6))

# ---------------------------------------------------------------- north-west service block with the green roof
def pb(P, h, m='brick'): q = pg(P); G.prism(q, 0, h, m, 'concrete'); return q
q = pg([(605,343),(656,343),(656,523),(605,523)]); G.prism(q.difference(WAY), 0, 3.3, 'brick'); G.prism(q, 3.3, 10.2, 'brick', 'concrete', 'inner'); xw, xe = q.bounds[0], q.bounds[2]; G.box('concrete', xw-.12, 68.4, 3.3, xw+.02, 73.6, 3.75); hang(xw-.05, 76, xw-.05, 60, 10.3, 5.5, 9); G.boxes('glass', [(xe-.3, y_, .2, xe-.24, y_+1.0, 2.9) for y_ in (68.8, 72.2)])
for i_ in range(4): G.box('conpath', xw-2.0+i_*.42, 68.5, -.3, xw+.1, 73.5, .12+.13*i_)
G.box('conpath', xw+.0, 68.7, -.2, xe, 73.3, .51); [G.box('conpath', xe+i_*.38-.02, 68.7, -.3, xe+(i_+1)*.38, 73.3, .51-.13*(i_+1)) for i_ in range(3)]; WAYLAMP = [(xw+1.6, 71.0), (xe-1.6, 71.0)]
q = pg([(605,343),(656,343),(656,523),(605,523)]); G.prism(q.buffer(.05, join_style='mitre').difference(q.buffer(-.35, join_style='mitre')), 10.2, 10.9, 'brick', 'concrete'); G.flat('lawnbox', q.buffer(-.34), 10.55, True, 1.5); leaves(q.buffer(-.5), 10.52, 7.5, (.24, .42), 1, .16); rx = (q.bounds[0]+q.bounds[2])/2; yy_ = np.linspace(q.bounds[3]-3.2, q.bounds[1]+9.5, 4); oval = lambda y_, a, b: Polygon([(rx+a*np.cos(q_), y_+b*np.sin(q_)) for q_ in np.linspace(0, 2*np.pi, 33)[:-1]])
for y_ in yy_: G.prism(oval(y_, 1.42, 1.86).difference(oval(y_, 1.14, 1.56)), 10.4, 10.68, 'precast', 'precast'); G.flat('bedpurple', oval(y_, 1.14, 1.56), 10.62); leaves(oval(y_, .95, 1.35), 10.6, 5, (.2, .34), 1, .16)
for i_, y_ in enumerate((q.bounds[1]+2.7, q.bounds[1]+5.0)): xt_ = rx-.35*(-1)**i_; G.cyl('tankblack', xt_, y_, 1.0, 10.5, 11.75, 28); G.cyl('tankblack', xt_, y_, 1.0, 11.75, 12.1, 28, r1=.42, cap=True); G.cyl('tankblack', xt_, y_, .28, 12.1, 12.24, 16, cap=True); [G.cyl('tankblack', xt_, y_, 1.045, z_, z_+.09, 28, cap=True) for z_ in (10.75, 11.1, 11.45)]
x_0, y_0, x_1, y_1 = q.bounds; hang(x_1+.04, y_0, x_1+.04, y_1, 10.95, 2.0, 26, size=(.34, .6)); hang(x_0, y_0-.04, x_1, y_0-.04, 10.95, 1.7, 24, size=(.34, .6)); leaves(q.buffer(.12).difference(q.buffer(-.6)), 10.80, 24, (.32, .55), 1, .22)
# chiller block: brick walls with pierced bands and a concrete coping round an open deck with four cooling towers, yellow water pipes and a
# red flue, from a photo taken straight down from the roof; fan positions from the overhead photo
def tube(m, P, r, n=12, rad=.45):
    """Round pipe along a line of points, bent at the corners."""
    P = [np.array(p, float) for p in P]; Q = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = b+(a-b)*min(rad, np.linalg.norm(a-b)*.48)/np.linalg.norm(a-b), b+(c-b)*min(rad, np.linalg.norm(c-b)*.48)/np.linalg.norm(c-b); Q += [(1-q)**2*u+2*q*(1-q)*b+q*q*v for q in np.linspace(0, 1, 6)]
    P = np.array(Q+[P[-1]]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); x = np.cross(d, [.13, .27, .95]); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x); an = np.linspace(0, 2*np.pi, n+1)
    nn = x[:, None]*np.cos(an)[None, :, None]+y[:, None]*np.sin(an)[None, :, None]; ring = P[:, None]+nn*r; g = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 4, 3); G.smooth(m, g(ring), g(nn))
CB = pg([(656,460),(745,460),(745,690),(675,690),(675,523),(656,523)]); DK, CT = 4.6, 7.6; ring_ = CB.difference(CB.buffer(-.32, join_style='mitre')); G.prism(ring_, 0, CT-.36, 'brick'); G.prism(CB.buffer(.09, join_style='mitre').difference(CB.buffer(-.46, join_style='mitre')), CT-.36, CT, 'concrete', 'concrete', 'concrete'); G.flat('wetdeck', CB.buffer(-.32, join_style='mitre'), DK, True, 1.5)
xa, ya, xb, yb_ = CB.bounds; xi = px([(675, 0)])[0][0]
for z0_, z1_ in ((5.35, 6.0), (6.35, 7.0)): G.box('jali', xb-.05, ya+.6, z0_, xb+.03, yb_-.6, z1_, 'X'); G.box('jali', xi+.6, ya-.03, z0_, xb-.6, ya+.05, z1_, 'y'); G.box('jali', xi-.03, ya+.6, z0_, xi+.05, 49.4, z1_, 'x')
for z_ in (4.45, 6.08): G.prism(CB.buffer(.035, join_style='mitre').difference(CB), z_, z_+.2, 'concrete', 'concrete', 'concrete')
for yc in (56.0, 51.5, 47.4, 35.0, 31.6): G.box('doorgrey', xb-.02, yc-1.15, .02, xb+.045, yc+1.15, 2.35); G.boxes('void', [(xb+.04, yc-.012, .05, xb+.052, yc+.012, 2.32)]); G.box('concrete', xb-.02, yc-1.35, 2.35, xb+.09, yc+1.35, 2.6)
G.boxes('concrete', [(xa+.36, 50.7+i*.36, DK, xa+1.5, 50.7+(i+1)*.36+.02, DK+(i+1)*.255) for i in range(20)])          # stair from the deck up to the green roof
UL, UW, UH, fx = 3.15, 1.92, 4.35, -75.95; zt = DK+UH                    # half length, half width, height of a unit
for iu, (yc, side) in enumerate(((54.3, 1), (48.6, -1), (39.4, 1), (32.9, -1))):
    x0, x1 = fx-UL, fx+UL; G.box('towergrey', x0+.06, yc-UW+.06, DK+.25, x1-.06, yc+UW-.06, zt-.12, 'yY'); G.boxes('towergrey', [(x, min(yc+k*UW, yc+k*(UW-.07)), DK+.25, x+.09, max(yc+k*UW, yc+k*(UW-.07)), zt-.12) for x in np.arange(x0+.05, x1-.1, .21) for k in (-1, 1)], 'xXyY')
    for x, k in ((x0, -1), (x1, 1)):                 # dark air intakes at both ends, braced
        xo_ = x-k*.10; G.quads('void', [[(xo_, yc-UW+.1, DK+.4), (xo_, yc+UW-.1, DK+.4), (xo_, yc+UW-.1, zt-.3), (xo_, yc-UW+.1, zt-.3)][::k]]); G.beam('frame', [(x-k*.05, yc-UW+.1, DK+.4), (x-k*.05, yc+UW-.1, DK+.4), (x-k*.05, yc, DK+.4)], [(x-k*.05, yc+UW-.1, zt-.3), (x-k*.05, yc-UW+.1, zt-.3), (x-k*.05, yc, zt-.3)], .07)
        G.boxes('towergrey', [(min(x, x-k*.12), y_-.08, DK, max(x, x-k*.12), y_+.08, zt-.12) for y_ in (yc-UW+.08, yc+UW-.08)]); G.box('towergrey', min(x, x-k*.12), yc-UW, DK+.1, max(x, x-k*.12), yc+UW, DK+.42); G.boxes('towergrey', [(min(x-k*.09, x-k*.02), yc-UW+.1, z_, max(x-k*.09, x-k*.02), yc+UW-.1, z_+.035) for z_ in np.arange(DK+.7, zt-.4, .30)])
    G.box('precast', x0-.05, yc-UW-.05, zt-.12, x1+.05, yc+UW+.05, zt)
    for z_ in (zt+.5, zt+1.0): c4 = [(x0, yc-UW, z_), (x1, yc-UW, z_), (x1, yc+UW, z_), (x0, yc+UW, z_)]; G.beam('frame', c4, c4[1:]+c4[:1], .035)
    G.boxes('frame', [(x-.018, y-.018, zt, x+.018, y+.018, zt+1.0) for x in np.linspace(x0, x1, 6) for y in (yc-UW, yc+UW)]+[(x-.018, y-.018, zt, x+.018, y+.018, zt+1.0) for y in (yc-.65, yc+.65) for x in (x0, x1)], 'xXyY')
    a = np.linspace(0, 2*np.pi, 37); rf = 1.66; cs, sn = np.cos(a), np.sin(a); rg = lambda r_, z_: np.c_[fx+r_*cs, yc+r_*sn, np.full(37, z_)]; G.strip('towergrey', rg(rf+.13, zt), rg(rf+.06, zt+.42)); G.strip('towergrey', rg(rf+.06, zt+.42), rg(rf-.03, zt+.42), False); G.strip('void', rg(rf-.03, zt+.02), rg(rf-.03, zt+.42), flip=True); G.cyl('void', fx, yc, rf-.02, zt+.004, zt+.02, 36, cap=True)
    for b in range(6): t = b*np.pi/3+iu*.7; u, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]); q0, q1 = [fx, yc]+u*.26, [fx, yc]+u*1.56; G.hexa('white', [[(*(p+w*k_*h_), zt+.22+k_*.055+dz) for dz in (0, .03) for p, k_, h_ in ((q0, -1, .15), (q1, -1, .27), (q1, 1, .27), (q0, 1, .15))]])
    G.cyl('towergrey', fx, yc, .27, zt+.10, zt+.36, 18, cap=True)
    for r_ in (.45, .72, .99, 1.26, 1.50): p = rg(r_, zt+.435)[::2]; G.beam('steelgrey', p[:-1], p[1:], .020)
    t = np.arange(12)*np.pi/6; G.beam('steelgrey', np.c_[fx+.3*np.cos(t), yc+.3*np.sin(t), np.full(12, zt+.445)], np.c_[fx+rf*np.cos(t), yc+rf*np.sin(t), np.full(12, zt+.445)], .022)
    t = -.95 if iu % 2 else -.55; u, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]); q0, q1 = [fx, yc]-u*.15, [fx, yc]+u*1.95; G.hexa('towergrey', [[(*(p+w*k_), zt+.47+dz) for dz in (0, .13) for p, k_ in ((q0, -.24), (q1, -.13), (q1, .13), (q0, .24))]]); G.cyl('towergrey', fx, yc, .33, zt+.47, zt+.66, 20, cap=True); G.cyl('steelgrey', *q1, .17, zt+.1, zt+.64, 14, cap=True)
    yp = yc+side*(UW+.16); zp = zt+1.12; tube('pipeyellow', [(xi+.75, yp, DK+1.9), (xi+.75, yp, zp), (x1-.35, yp, zp), (x1-.35, yp, zt+.52), (x1-.35, yc+side*.75, zt+.52), (x1-.35, yc+side*.75, zt)], .135)
    tube('pipeyellow', [(x0+.45, yp, zp), (x0+.45, yp, zt+.52), (x0+.45, yc+side*.75, zt+.52), (x0+.45, yc+side*.75, zt)], .12); G.cyl('steelgrey', x1-.35, yc+side*.75, .2, zt, zt+.10, 14, cap=True); G.cyl('steelgrey', x0+.45, yc+side*.75, .2, zt, zt+.10, 14, cap=True)
tube('pipeyellow', [(xi+.75, 31.0, DK+1.9), (xi+.75, 56.6, DK+1.9)], .19); tube('pipeyellow', [(xi+1.35, 31.0, DK+.6), (xi+1.35, 56.6, DK+.6)], .19); [tube('pipegreen', [(xi+1.2, y_, DK+.22), (xb-.9, y_, DK+.22)], .075, 8) for y_ in (45.4, 44.9, 36.2)]
fxr, fyr = xi+1.25, 46.4; tube('stackred', [(fxr, fyr, DK), (fxr, fyr, 12.6)], .26, 14); G.cyl('stackred', fxr, fyr, .30, 12.6, 12.95, 14, r1=.42); G.cyl('stackred', fxr, fyr, .42, 12.95, 13.25, 14, r1=.12, cap=True); c4 = [(fxr+a_*.62, fyr+b_*.62) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; G.beam('stackred', [(*c, DK) for c in c4], [(*c, 10.6) for c in c4], .09)
for k_ in range(5): z0_, z1_ = DK+k_*1.2, DK+(k_+1)*1.2; G.beam('stackred', [(*c, z1_) for c in c4]+[(*c, z0_) for c in c4], [(*c, z1_) for c in c4[1:]+c4[:1]]+[(*c, z1_) for c in c4[1:]+c4[:1]], .055)
# slab path of two rows over the grass pavers, from the passage to the promenade; inspection covers
l_ = shapely.LineString(annex.smooth([(-78.4, 66.4), (-74.6, 65.4), (-71.0, 63.8), (-68.2, 61.4), (-66.6, 58.3)])); s_ = np.arange(.3, l_.length, .60); p_ = shapely.get_coordinates(shapely.line_interpolate_point(l_, s_)); q_ = shapely.get_coordinates(shapely.line_interpolate_point(l_, s_-.05)); t_ = p_-q_; t_ /= np.linalg.norm(t_, axis=1)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]
G.hexa('slab', np.array([[(*(p_[i]+n_[i]*(k*.31+a*.275)+t_[i]*b*.275), z) for z in (-.06, .035) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i in range(len(s_)) for k in (-1, 1)]), 'xXyYZ'); [G.box('precast', x-.42, y-.42, -.05, x+.42, y+.42, .02, 'xXyYZ') for x, y in ((-70.4, 51.0), (-69.6, 45.2), (-73.6, 61.6))]
pb([(622,1040),(690,1033),(690,1195),(626,1207)], 4.4); pb([(1042,1280),(1130,1275),(1139,1310),(1045,1317)], 4.2); G.prism(pg([(1787,470),(1795,466),(1876,612),(1862,618)]), 0, 3.6, 'brick', 'concrete')
pb([(1403,1503),(1455,1503),(1455,1612),(1411,1632)], 4.3)

# ---------------------------------------------------------------- entrance gate on DIT Road and the covered walkway
GP = np.array([1.17, 6.66, 15.70, 21.0, 24.6])
def gate():
    a, b = np.array(px([(2118,1372)])[0]), np.array(px([(2092,1572)])[0]); d = b-a; L = np.hypot(*d); d /= L; o = np.array([-d[1], d[0]]); o = o if o[0] > 0 else -o          # o points to the road
    P = lambda t, w, z: (*(a+d*t+o*w), z)
    prof = [(-3.4, 9.0), (-1.2, 5.3), (1.6, 5.3), (4.6, 9.0)]                                    # trapezoid beam: wide on top, narrow below
    e0, e1 = -2.2, L+2.2
    G.hexa('concrete', [[P(e0, *prof[1]), P(e1, *prof[1]), P(e1, *prof[2]), P(e0, *prof[2]), P(e0, *prof[0]), P(e1, *prof[0]), P(e1, *prof[3]), P(e0, *prof[3])]])
    G.quads('garden', [[P(e0+.3, -3.1, 9.02), P(e1-.3, -3.1, 9.02), P(e1-.3, 4.3, 9.02), P(e0+.3, 4.3, 9.02)]])
    # posts as in the plan: cars out, the wide bus opening, cars in, pedestrians
    for t in GP: c = a+d*t; G.beam('precast', (*c, 0), (*c, 5.35), .55, .9, up=(*o, 0))
    gp = GP
    for i_ in range(4):
        for h_, e_ in ((gp[i_]+.42, 1), (gp[i_+1]-.42, -1)):
            wd_ = (gp[i_+1]-gp[i_])/2-.44; op = 1.42 if i_ < 3 else 0.; u_d = d*e_*np.cos(op)-o*np.sin(op); h0 = a+d*h_; n_ = int(wd_/.13); s_ = (np.arange(n_)+.5)*wd_/n_; q_ = h0+u_d*s_[:, None]
            G.beam('bronze', np.c_[q_, np.full(n_, .12)], np.c_[q_, np.full(n_, 3.1)], .045); [G.beam('bronze', (*h0, z_), (*(h0+u_d*wd_), z_), .07, .09) for z_ in (.12, 1.5, 3.1)]
    for t0, t1, sg in ((-3.4, .4, 1), (L-.4, L+3.4, -1)):                                      # brick piers, splayed
        q = [P(t0, -5.4, 0), P(t1, -3.2, 0), P(t1, 3.6, 0), P(t0, 5.4, 0)]; q = Polygon([p[:2] for p in q]); G.prism(shapely.geometry.polygon.orient(q, 1), 0, 7.6, 'brick', 'concrete')
    m = 700; t = rng.uniform(e0, e1, m); w = rng.uniform(-3.2, 4.4, m); LEAF.append(np.c_[(a+d*t[:, None]+o*w[:, None]), 9.05+rng.uniform(.1, .9, m), rng.normal(0, .5, m), rng.normal(0, .5, m), np.ones(m), rng.uniform(.6, 1.2, m), np.full(m, 1)])
    for t0, t1, dr in ((e0, e0+4.2, 3.8), (10.0, 11.5, 4.4), (e1-9.2, e1-6.2, 5.2), (e1-5.6, e1, 6.2)): p, r = P(t1, 4.65, 0), P(t0, 4.65, 0); hang(p[0], p[1], r[0], r[1], 9.3, dr, 17)
    c = a+d*L/2+o*4.62; np.save(R+'/data/gate_sign.npy', np.array([*c, *d, *o, L]))              # where the name goes
    TREES.extend([(*(a+d*(L*.08)+o*-1.0), 9.0, 3.4, 0), (*(a+d*(L*.3)+o*.5), 9.0, 2.4, 1)])
gate()
A = np.array(px([(1405,1515),(1778,1515),(2055,1545)]));
for a, b in zip(A[:-1], A[1:]):
    d = b-a; L = np.hypot(*d); d /= L; o = np.array([-d[1], d[0]]); q = Polygon([a+o*1.9, b+o*1.9, b-o*1.9, a-o*1.9]); G.prism(shapely.geometry.polygon.orient(q, 1), 3.35, 3.7, 'concrete', 'garden', 'concrete')
    if a[0] < 30: G.boxes('concrete', [(u-.19, a[1]+1.62, -1.0, u+.19, a[1]+1.90, 3.36) for u in np.arange(a[0]+.2, 31.4, 3.35)], 'xXYy'); G.box('concrete', a[0], a[1]+1.62, 3.02, 31.2, a[1]+1.88, 3.36)
    if a[0] < 30: hang(*(b+o*2.02), *(a+o*2.02), 3.8, 3.7, 34, size=(.26, .46)); hang(*(b+o*2.12), *(a+o*2.12), 3.9, 3.0, 16, size=(.3, .5)); G.box('concrete', a[0], a[1]+1.74, -1.05, 31.2, a[1]+1.98, .3)
    n = int(L/6.7); t = np.linspace(.4, L-.4, n+1)[:, None]; G.beam('concrete', np.c_[a+d*t+o*1.35, np.zeros(n+1)], np.c_[a+d*t+o*1.35, np.full(n+1, 3.4)], .28, 1.1, up=(*o, 0)); p = a+d*t-o*1.55; G.cyl('concrete', p[:, 0], p[:, 1], .15, 0, 3.4, 12)
    ss = np.arange(.8, L-.6, 1.05); G.hexa('slab', np.array([[(*(a+d*(u+i*.27)+o*(j*.36+(.12 if k % 2 else -.12))), zz) for zz in (3.70, 3.745) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, u in enumerate(ss)]), 'xXyYZ')
    G.beam('jali', (*(a+o*1.75), 1.75), (*(b+o*1.75), 1.75), .18, 3.2); hang(*(b-o*1.9), *(a-o*1.9), 3.75, 2.7, 20); hang(*(a+o*1.95), *(b+o*1.95), 3.75, 1.3, 9); m = int(L*6); t = rng.uniform(0, L, m); w = rng.uniform(-1.8, 1.8, m); LEAF.append(np.c_[a+d*t[:, None]+o*w[:, None], 3.75+rng.uniform(.05, .5, m), rng.normal(0, .5, m), rng.normal(0, .5, m), np.ones(m), rng.uniform(.5, 1.0, m), np.full(m, 1)])

# ---------------------------------------------------------------- planting
gd = Z['garden'].difference(shapely.union_all([pg([(605,340),(745,340),(745,690),(605,690)]), pg([(1405,1500),(1780,1500),(2060,1528),(2060,1560),(1778,1530),(1405,1530)])])); und = OUT.buffer(-2)
gd = gd.difference(shapely.union_all([annex.FIELD.buffer(.6)])); g1 = gd.difference(und).buffer(-.35); leaves(g1, .1, .62, (.8, 1.7), 1, .8); leaves(gd.intersection(und).buffer(-.3), .1, .5, (.7, 1.4), 1, .5); leaves(g1, .5, .05, (.5, .9), 2, .8)
edge = shapely.union_all([W1, W2, HM, BP]).buffer(1.1).difference(WATER).intersection(gd); leaves(edge.difference(sbox(16.4, -78, 32, -58)), .1, 1.6, (.8, 1.6), 1, .9)
for p, r0, r1, y0, y1, zl in ((W2, 1405, 1545, 1000, 1480, ZWS+.02), (W1, 820, 1260, 520, 1120, ZWS+.02), (BP, 1115, 1315, 220, 410, ZWB+.02), (HM, 830, 1055, 320, 445, ZWN+.02)):   # water lilies
    q = p.intersection(WATER).buffer(-.8); x0, y0_, x1, y1_ = q.bounds; m = int(q.area*(.010 if p is W2 else .028)); cx, cy = rng.uniform(x0, x1, m*4), rng.uniform(y0_, y1_, m*4); k = shapely.contains_xy(q, cx, cy); cx, cy = cx[k][:m], cy[k][:m]
    for a, b in zip(cx, cy):
        u = int(rng.integers(5, 13)); t, rr = rng.uniform(0, 6.28, u), rng.uniform(0, 1.0, u); lx, ly, lr = a+rr*np.cos(t), b+rr*np.sin(t), rng.uniform(.16, .34, u); an = np.linspace(.25, 6.03, 9)
        T = np.stack([np.stack([np.stack([lx, ly, np.full(u, zl)], -1), np.stack([lx+lr*np.cos(an[j]+t), ly+lr*np.sin(an[j]+t), np.full(u, zl)], -1), np.stack([lx+lr*np.cos(an[j+1]+t), ly+lr*np.sin(an[j+1]+t), np.full(u, zl)], -1)], 1) for j in range(8)], 1); G.tris('lily', T.reshape(-1, 3, 3))
        if rng.random() < .3: LEAF.append(np.array([[a, b, zl+.12, 0, 0, 1, .32, 4]]))
def T(P, lo, hi, kind=0):
    for x, y, r in P:
        X, Y = px([(x, y)])[0]
        if site.buffer(1.5).contains(shapely.Point(X, Y)) and not WATER.contains(shapely.Point(X, Y)): TREES.append((X+rng.uniform(-.3, .3), Y+rng.uniform(-.3, .3), .05, min(hi, max(lo, r*.42))*rng.uniform(.88, 1.12), kind if rng.random() < .85 else 2))
T([(772,250,30),(757,292,14),(808,285,22),(845,294,14),(824,340,15),(825,367,11),(812,400,15),(845,455,18),(1052,452,15),(1045,372,24),(725,355,22),(676,330,24),(645,330,15),(597,330,15),(565,323,14),(528,320,14),(1188,150,28),(1225,150,12),(1290,165,15),(1346,198,28),(1352,250,14),(1352,277,11),(1350,373,15),(1345,395,12),(1318,440,18),(1270,447,14),(1190,447,15),(1355,435,15),(1381,440,28),(572,437,20),(580,475,15),(590,519,15),(640,560,26),(645,610,20),(645,653,20),(650,698,20),(782,704,20),(800,727,15),(812,892,14),(815,925,14),(818,975,18),(832,1018,18),(783,1026,20),(748,1036,14),(772,1175,18),(812,1160,14),(862,1151,13),(895,1146,13),(921,1143,11),(945,1143,11),(992,1132,13),(1015,1128,11),(1047,1226,20),(1053,1263,15),(1103,1248,20),(1117,1215,15),(1143,1215,11),(1168,1188,18),(1178,1100,24),(1230,1092,20),(1278,1092,20),(1326,1090,20),(1352,1113,18),(1369,1160,14),(1382,1213,18),(1386,1260,18),(1392,1298,14)], 5, 11.5)
T([(1700,1400,15),(1700,1430,15),(1704,1455,11),(1772,1380,15),(1800,1382,11),(1790,1357,15)]+[(1850+i*28.6, 1305+i*6.8, 16) for i in range(8)]+[(1830,1266,22),(1803,555,14),(1797,588,14),(1816,607,14),(1795,770,16),(1800,825,18),(1821,923,20),(1892,912,20),(1839,976,18),(1884,959,16),(1829,1036,16),(1834,1087,16),(1836,1141,16),(1835,1187,16),(1828,1226,14)], 4, 9.5)
T([(1723,597,10),(1723,666,10),(1726,1012,10),(1726,1084,10),(1728,1154,10),(1726,1222,10),(1699,1545,10),(1722,1545,10),(1744,1545,10),(1766,1545,10),(1970,1556,10),(1994,1561,10),(2022,1566,13)], 3.2, 5.5)
for X, Y, h in ((-1.2, -40.5, 13), (4.6, -31.5, 12), (5.6, -36.5, 14), (-9, -24.5, 11), (55.6, -78, 9), (-98.5, 77.4, 9), (12, 60.5, 0), (47, 66, 12)):
    if h: TREES.append((X, Y, 0, h, 3))
bam = shapely.LineString(px([(1372,1040),(1392,1150),(1398,1300)])).buffer(1.2); m = 26; t = rng.random(m); L = shapely.LineString(px([(1366,1010),(1388,1130),(1392,1300)])); q = shapely.get_coordinates(shapely.line_interpolate_point(L, t*L.length)); TREES.extend([(a+rng.uniform(-.8, .8), b, 0, rng.uniform(3.6, 5.6), 4) for a, b in q])
for i, q in enumerate(TREES):
    if 12 < q[0] < 48 and -87 < q[1] < -76.5: TREES[i] = (*q[:3], 2.2+(q[3]*5.1 % 1)*.8, q[4]); continue
    if 4 < q[0] < 24 and -76.5 < q[1] < -12 and q[4] in (0, 1, 2) and q[3] > 4.4: TREES[i] = (*q[:3], 3.6+(q[3]*7.3 % 1)*1.7, q[4])
# ---------------------------------------------------------------- the plants people walk past, leaf by leaf
K = Garden(G); u_ = lambda a, b: (lambda: rng.uniform(a, b)); wat = WATER.buffer(-.35)
def edge_pts(P, n, d0, d1):                        # random places at a given distance from a pond's edge
    b = P.boundary; o = []
    for _ in range(n*60):
        if len(o) >= n: break
        p = b.interpolate(rng.uniform(0, b.length)); x, y = p.x+rng.uniform(-d1, d1), p.y+rng.uniform(-d1, d1); e = b.distance(shapely.Point(x, y))
        if d0 < e < d1 and shapely.contains_xy(P, x, y): o.append((x, y))
    return o
south = WATER.intersection(sbox(12, -75, 21, -36)); west = WATER.intersection(sbox(-64, -30, 5, 45))
for x, y, n_, h_ in ((19.6, -21.3, 15, 1.75), (16.9, -12.6, 20, 2.15), (16.5, -12.95, 14, 1.9), (18.4, -45.0, 12, 1.6), (18.9, -46.1, 9, 1.4), (20.2, -60.5, 11, 1.5), (21.4, -63.2, 12, 1.5), (30.4, -65.2, 12, 1.4), (17.2, -36.8, 10, 1.5), (18.9, -68.9, 9, 1.3)): K.thalia(x, y, ZWS, n_, h_, big=True)
for x, y in edge_pts(west, 30, .4, 2.0): K.thalia(x, y, ZWS, int(rng.integers(7, 13)), rng.uniform(1.4, 2.1))
for x, y in edge_pts(south, 34, .25, 1.0): K.papyrus(x, y, ZWS+.1, int(rng.integers(9, 16)), rng.uniform(1.0, 1.55))
for x in np.arange(13.3, 22.4, .56): K.papyrus(x, -9.45-rng.uniform(0, .75), ZWS+.05, int(rng.integers(11, 17)), rng.uniform(.75, 1.15), rays=20, fine=True)
K.fill('dwarf', sbox(18.5, -73.85, 25.0, -71.8), 13., -.12); K.fill('clump', sbox(29.4, -73.6, 31.3, -71.6), 3.2, -.1, n=20, h=u_(1.3, 1.8), spread=.5, m='leafdark', wide=.075); G.box('concrete', 18.35, -74.0, -1, 25.0, -71.7, -.14, 'xXyYZ')            # the bed of papyrus on the pool's south wall
for x, y in edge_pts(west, 22, .25, 1.0): K.papyrus(x, y, ZWS+.1, int(rng.integers(8, 14)), rng.uniform(1.0, 1.5))
strip = shapely.LineString([(9.0, -22), (9.0, -33), (12.6, -37), (13.1, -54), (12.0, -57), (12.0, -75)]); Lz = lambda y: -.55 if y > -55 else -.92
for d in np.arange(.6, strip.length, 1.05):
    p = strip.interpolate(d); x, y = p.x-rng.uniform(0, .9), p.y; k = rng.random(); z = Lz(y)
    if k < .40: K.clump(x, y, z, int(rng.integers(12, 20)), rng.uniform(1.0, 1.7), .5, 'leafdark' if rng.random() < .5 else 'leafbright', 'flowerorange', 2, wide=.20)
    elif k < .62: K.clump(x, y, z, 14, rng.uniform(.8, 1.2), .45, 'leafbright', 'flowerwhite', 3, wide=.12)
    elif k < .74: K.fan(x-.6, y, z, 9, rng.uniform(2.4, 3.6), rng.uniform(0, 3))
    else: leaves(shapely.Point(x-.3, y).buffer(.8), .0, 10, (.35, .6), 0, .55)
_n = shapely.union_all([annex.REDW, annex.LOOP, annex.WAYN, annex.APRON, Z['npath'], STEPN]).buffer(.38); ring = shapely.union_all([annex.LOOP.buffer(d_).boundary for d_ in (.75, 1.6, 2.6)]+[shapely.LineString(annex.REDL).offset_curve(-d_) for d_ in (2.4,)]).intersection(LOWN.buffer(1.5)).difference(shapely.union_all([_n, BP.buffer(.9), HM.buffer(.3)]))      # ginger and canna on both sides of the path round the pond (visitor's photo)
for l in shapely.get_parts(ring):
    for d in np.arange(.5, l.length, 1.15):
        p = l.interpolate(d)
        if shapely.contains_xy(_n, p.x, p.y): continue
        k = rng.random(); zg = float(Hn(p.x, p.y))+.05
        if k < .34: K.clump(p.x, p.y, zg, int(rng.integers(12, 18)), rng.uniform(1.1, 1.6), .5, 'leafbright', 'flowerwhite', 3, wide=.12)
        elif k < .62: K.clump(p.x, p.y, zg, int(rng.integers(11, 17)), rng.uniform(1.0, 1.5), .5, 'leafbright', 'flowerorange', 2, wide=.19)
        elif k < .74: K.clump(p.x, p.y, zg, 16, rng.uniform(1.7, 2.4), .7, 'leafdark', None, 0, wide=.24)
for i in range(3): K.along('clump', BP.buffer(.5+.82*i).boundary, 1.6, .25, -1.6+.36*i, n=lambda: int(rng.integers(8, 13)), h=u_(.5, 1.0), spread=.35, m='leafbright', wide=.16)
for a, b in (((-60, 60.7), (-34.6, 60.7)), ((-20, 60.6), (3, 60.6))): K.along('clump', shapely.LineString([a, b]), .95, .3, -.72, n=13, h=u_(.7, 1.3), spread=.42, m='leafbright', flower='flowerorange', fl=2, wide=.19)
def hedge(p, z, h):                                 # clipped bright green hedge
    p = p.buffer(0); G.prism(p.buffer(-.10), z, z+h-.08, 'hedge', 'hedge'); x0, y0, x1, y1 = p.bounds; n = int((x1-x0)*(y1-y0)*46); x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n); k = shapely.contains_xy(p, x, y); x, y = x[k], y[k]; n = len(x)
    LEAF.append(np.c_[x, y, z+h+rng.uniform(-.1, .04, n), rng.normal(0, .5, n), rng.normal(0, .5, n), np.ones(n), rng.uniform(.18, .32, n), np.zeros(n)]); b = p.exterior; n = int(b.length*h*40); d = rng.uniform(0, b.length, n); q = shapely.get_coordinates(shapely.line_interpolate_point(b, d)); q2 = shapely.get_coordinates(shapely.line_interpolate_point(b, (d+.05) % b.length)); t_ = q2-q; t_ /= np.linalg.norm(t_, axis=1)[:, None]+1e-9; o = np.c_[t_[:, 1], -t_[:, 0]]*(1 if b.is_ccw else -1); LEAF.append(np.c_[q, z+rng.uniform(.05, h, n), o, rng.normal(.1, .3, n), rng.uniform(.18, .32, n), np.zeros(n)])
fn = np.array(annex.FIELD.exterior.coords)[[5, 0]]; fd = (fn[1]-fn[0])/np.linalg.norm(fn[1]-fn[0]); fo = np.array([-fd[1], fd[0]]); f_ = lambda s, o: tuple(fn[0]+fd*s+fo*o)       # beds between the field and the building
for a, b in ((1, 9), (12.5, 22.5), (25.5, 33.5)): hedge(Polygon([f_(a, 1.7), f_(b, 1.7), f_(b, 3.0), f_(a, 3.0)]), .05, .42); K.along('clump', shapely.LineString([f_(a, .95), f_(b, .95)]), .62, .16, .05, n=12, h=u_(.75, 1.15), spread=.36, m='leafbright', flower='flowerorange', fl=2, wide=.19); TREES.extend([(*f_(s, 1.2), 0, rng.uniform(3.4, 4.6), 0) for s in np.arange(a+1.5, b, 4.2)])
for i in range(7): [G.box('slab', *np.minimum(f_(23.1+j*.62+(.3 if i % 2 else 0), .35+i*.42), f_(23.1+j*.62+.56+(.3 if i % 2 else 0), .35+i*.42+.36)), -.02, *np.maximum(f_(23.1+j*.62+(.3 if i % 2 else 0), .35+i*.42), f_(23.1+j*.62+.56+(.3 if i % 2 else 0), .35+i*.42+.36)), .05) for j in range(3)]
hedge(shapely.LineString(px([(1788, 1500), (1900, 1510), (2048, 1524.5)])).buffer(.36, cap_style='flat'), .0, 1.15)          # clipped hedge along the south lane
for line, w_ in (([(1840, 1401), (2046, 1419.5)], .95), ([(1846, 1470.5), (2040, 1487)], .85)): leaves(shapely.LineString(px(line)).buffer(w_, cap_style='flat'), .1, 5.5, (.5, 1.0), 1, 1.15); leaves(shapely.LineString(px(line)).buffer(w_*.8, cap_style='flat'), .6, .7, (.4, .7), 2, .9)
TREES.extend([(*px([(1858+i*47, 1403+i*4.1)])[0], .05, rng.uniform(2.3, 3.3), 0) for i in range(4)]+[(*px([(1880+i*52, 1473+i*4.4)])[0], .05, rng.uniform(2.2, 3.0), 0) for i in range(3)])
wd = px([(462,352),(520,365),(575,392),(600,410)])   # west drive from gate 3: purple border, clipped hedge, heliconia (visitors' photos)
W_ = shapely.LineString([(-108.4, 72.25), (-93.4, 71.1)]); wn = W_.offset_curve(-1); wn = 1 if wn.centroid.y < W_.centroid.y else -1;          # planting north of the drive, wall south of it
hedge(W_.offset_curve(wn*3.3).buffer(.75, cap_style='flat'), .05, .55); K.along('clump', W_.offset_curve(wn*5.6), .7, .3, .05, n=13, h=u_(.9, 1.5), spread=.42, m='leafbright', flower='flowerorange', fl=2, wide=.18); hedge(shapely.LineString([W_.offset_curve(wn*4.55).interpolate(q_, normalized=True) for q_ in (.02, .45)]).buffer(.62, cap_style='flat'), .05, .34); K.along('clump', shapely.LineString([W_.offset_curve(wn*4.55).interpolate(q_, normalized=True) for q_ in (.02, .45)]), .30, .30, .32, n=9, h=u_(.28, .4), spread=.30, m='purpleleaf', wide=.30); TREES.append((*W_.offset_curve(wn*4.9).interpolate(.3, normalized=True).coords[0], 0, 5.6, 3))
for q_ in np.arange(.06, .98, .085): p_ = W_.offset_curve(-wn*2.75).interpolate(q_, normalized=True); G.box('steelgrey' if False else 'concrete', p_.x-.17, p_.y-.17, 0, p_.x+.17, p_.y+.17, 2.25)
G.beam('brickred', np.c_[shapely.get_coordinates(W_.offset_curve(-wn*2.75))[:-1], np.full(len(shapely.get_coordinates(W_.offset_curve(-wn*2.75)))-1, 1.0)], np.c_[shapely.get_coordinates(W_.offset_curve(-wn*2.75))[1:], np.full(len(shapely.get_coordinates(W_.offset_curve(-wn*2.75)))-1, 1.0)], .22, 2.0)
for x, y in ((2.1, 110.6), (3.6, 111.5), (5.1, 110.9), (6.6, 111.8), (4.4, 112.6), (7.6, 110.4)): K.fan(x, y, 0, 9, rng.uniform(2.3, 3.0), rng.uniform(0, 3.1))       # banana plants by the slab stacks
K.fill('clump', annex.HUTS.buffer(6).difference(annex.HUTS.buffer(.6)).difference(annex.CLEAR).difference(annex.RED), .12, .0, n=12, h=u_(.8, 1.4), spread=.4, m='leafdark', wide=.2)
K.flush()
# ---------------------------------------------------------------- bubblers in the pools: x, y, water level, height, width
JET = []; wb = WATER.difference(WN).buffer(-.7)
for X0, Y0 in [(x, y) for x in (15.0, 18.6, 22.2, 25.6) for y in np.arange(-13.4, -71, -4.6)]+[(x, y) for x in np.arange(-60, 3, 5.2) for y in np.arange(-28, 42, 5.4)]:
    X, Y = X0+rng.uniform(-.7, .7), Y0+rng.uniform(-.7, .7)
    if shapely.contains_xy(wb, X, Y) and rng.random() < .72: JET.append((X, Y, ZWS, rng.uniform(.16, .30), rng.uniform(.28, .42)))
JET += [(24.3, -49.6, ZWS, 1.15, .5), (19.6, -62.5, ZWS, 1.7, .7), (30.4, -72.6, ZWS, .8, .45), (-3.4, -5.6 if False else -26.4, ZWS, 1.1, .5)]
np.save(R+'/data/jets.npy', np.array([j for j in JET if shapely.contains_xy(WATER, j[0], j[1])], np.float32))
# ---------------------------------------------------------------- light fittings, placed as in night photos. k < 0: cool white, k > 0: warm
LAMP, GLOW = [], []                                # GLOW: lit rooms, felt by the baked light but not drawn as lamps
def lamp(x, y, z, a, b, d=(0, 0, -1), k=1.): LAMP.append((x, y, z, a, b, *d, k))
def glow(x, y, z, a, b, d, k): GLOW.append((x, y, z, a, b, *d, k))
for x, y in col:                                   # uplights at the foot of every column: they light the shaft and the ceiling
    zf = 1.02 if any(abs(x-u)+abs(y-v) < .1 for u, v in PADS) else .06
    for q in (0.6, 0.6+np.pi): lamp(x+1.12*np.cos(q), y+1.12*np.sin(q), zf, .11, .11, (-.10*np.cos(q), -.10*np.sin(q), 1.), 1.5)
for cx, yb, s in st:                               # stair drums: one lamp on the core at every landing, shining up and down
    for z in (.28, 3.35, 6.42, 9.49):
        zl = z+2.25
        if zl < ZB-.3: lamp(cx, yb+s*5.30, zl+.10, .13, .10, (0, s*.35, 1), 1.5); lamp(cx, yb+s*5.30, zl-.10, .13, .10, (0, s*.35, -1), 1.2)
for x0, x1 in ((-45, -31.4), (-22.6, -4.5)):        # the lit halls behind their glass
    for y, s in ((49.2, 1), (4.7, -1)): glow((x0+x1)/2, y+s*.02, 4.7, (x1-x0)/2-.3, 4.3, (0, s, 0), -.020); glow((x0+x1)/2, y+s*.02, 10.9, (x1-x0)/2-.3, 1.2, (0, s, 0), -.022)
glow(13.7, 12.55, 3.0, 8.6, 2.6, (0, -1, 0), -.018); glow(28.45, -33.8, 9.4, 13.2, 2.6, (-1, 0, 0), -.012); glow(48.4, -50.1, 9.4, 3.9, 2.6, (0, -1, 0), -.010); glow(52.5, -20.4, 9.4, 29., 2.6, (1, 0, 0), -.008)
for y in np.arange(-54, 5, 6.): lamp(34.2, y, 2.92, .5, .07, k=.8); lamp(34.2, y, 5.97, .5, .07, k=.7); lamp(40.4, y, 12.2, .16, .16, k=.8)       # decks and tall void of the brick spine
for z in (2.86, 5.92, 9.0): lamp(34.3, -62.6, z, .6, .08, k=1.3)                                                     # portal decks
for y in (-60.0, -64.0, -68.6): lamp(41.0, y, 5.9, .5, .07, k=1.1)
lamp(24.95, -67.25, .41, .12, .12, (.25, -.12, 1.), 1.6); lamp(25.2, -51.72, 2.8, .30, .09, (0, .75, -.75), -2.4)            # frangipani spot; floodlight on the booth
for x in (20.4, 17.3, 14.2): lamp(x, -76.38, 2.0, .09, .14, (0, 1, .25), 1.1)                                             # three wall lamps at the end of the lake
for x, y, dx, dy, k in ((11.2, -39.5, .5, .2, 1.5), (10.4, -28.0, .5, .1, 1.1), (-20.7, 81.4, -.3, -.4, -1.7), (-38.0, 70.5, .3, .3, -1.2), (8.2, 71.5, -.4, .2, -1.1), (-66.0, 47.5, .4, -.3, -1.0)): lamp(x, y, .22+lev(x, y), .16, .16, (dx, dy, 1.), k)       # garden spots under trees
for x0_, x1_, ys_, yn_, ze_ in CR: [lamp((x0_+x1_)/2, yn_+d_, -.98, .07, .7, k=-1.) for d_ in (2.5, 7.5)]; [lamp(x1_-.02, ys_+(yn_-ys_)*u_, .2, .07, .20, (-1, 0, -.35), -.7) for u_ in (.35, .65, .92)]
for x in (36.5, 41.5, 46.5, 51.5): lamp(x, -67.5, -.84, .8, .07, k=-1.2)
for x in np.arange(57.5, 90, 6.5): zl = max(rz(x)+2.5, rz(x)*.45); lamp(x, ryn(x)-.03, min(zl, .3), .20, .07, (0, -1, -.35), -.8); lamp(x, rys(x)+.03, min(zl, .3), .20, .07, (0, 1, -.35), -.8)
for x, y in WAYLAMP: lamp(x, y, 3.24, .5, .07, k=1.0)
for x, y in ((-61.5, 44.5), (-63.5, 27.0)): lamp(x, y, 4.3, .6, .08, k=-1.0)
for a, b in zip(A[:-1], A[1:]):                    # covered walkway
    d = b-a; L = np.hypot(*d); d /= L
    for t in np.arange(3, L, 6.7): lamp(*(a+d*t), 3.33, .3, .06, k=.6)
annex.build(G, LEAF, TREES, LAMP, leaves, hang, rng)
sg = np.load(R+'/data/gate_sign.npy'); c, d, o, L = sg[:2], sg[2:4], sg[4:6], sg[6]
for t in (-.40, -.10, .10, .40): lamp(*(c+d*L*t-o*3.6), 5.25, .3, .3, k=.9)
g_ = c-o*.35; ends = [(-5.9, 1), (1.7, -1), (3.0, 1), (10.9, -1)]                                                        # cool floodlights at both ends of each name, washing letters and planting
for t, q in ends: lamp(*(g_+d*t+o*.9), 9.2, .16, .12, (d[0]*q*.8-o[0]*.5, d[1]*q*.8-o[1]*.5, .12), -2.6)
for t in GP-L/2: lamp(*(g_+d*(t+.36)-o*4.2), 2.7, .03, 2.3, (d[0], d[1], 0), -.7)          # upright light strips on the gate posts
lamp(*(c+d*(L/2+.6)-o*2.0), 3.2, .5, .06, k=1.1); lamp(*(c-d*(L/2+.6)-o*2.0), 3.2, .5, .06, k=1.1)
np.save(R+'/data/glow_ground.npy', np.array(GLOW, np.float32))
np.save(R+'/data/lamps_ground.npy', np.array(LAMP, np.float32))
_w = shapely.union_all([annex.REDW, annex.LOOP, annex.WAYN, annex.APRON, Z['npath'], STEPN, PROM]).buffer(.55); _k = []          # no tree stands on a walkway of the north garden: move it beside
for i_, q in enumerate(TREES):
    if q[1] > 57.5 and q[0] < 25 and shapely.contains_xy(_w, q[0], q[1]):
        e_ = _w.boundary; n_ = e_.interpolate(e_.project(shapely.Point(q[0], q[1]))); v_ = np.array([n_.x-q[0], n_.y-q[1]]); v_ /= max(np.hypot(*v_), 1e-6); X_, Y_ = n_.x+v_[0]*.5, n_.y+v_[1]*.5
        if shapely.contains_xy(_w, X_, Y_) or shapely.contains_xy(WATER.buffer(.3), X_, Y_): _k.append(i_)
        else: TREES[i_] = (X_, Y_, *q[2:])
TREES = [q for i_, q in enumerate(TREES) if i_ not in _k]
_r = shapely.union_all([Polygon([(x, ryn(x)) for x in np.linspace(54.0, 97.1, 30)]+[(x, rys(x)) for x in np.linspace(97.1, 54.0, 30)]), RA, RB])          # no leaf grows through the walls of the ramps
LEAF = [L_[~((L_[:, 2] < 1.45) & (shapely.distance(_r, shapely.points(L_[:, 0], L_[:, 1])) < .34+.46*L_[:, 6]))] for L_ in (np.atleast_2d(q) for q in LEAF)]
leaf = np.concatenate(LEAF).astype(np.float32); TR = np.array(TREES, np.float32)          # plants set down on the lower ground of the north garden
for A_, top_z in ((leaf, 3.2), (TR, .3)): k_ = (A_[:, 1] > 60) & (A_[:, 2] < top_z) & (A_[:, 2] > -.35) & shapely.contains_xy(NREG, A_[:, 0], A_[:, 1]); A_[k_, 2] += Hn(A_[k_, 0], A_[k_, 1]).astype(np.float32)
for A_, zmax in ((leaf, 1.3), (TR, .8)):
    done = np.zeros(len(A_), bool)
    for q, z in LEVEL: k = shapely.contains_xy(q, A_[:, 0], A_[:, 1]) & ~done & (A_[:, 2] > -.05) & (A_[:, 2] < zmax); A_[k, 2] += z; done |= k
np.savez_compressed(R+'/data/ground_leaf.npz', leaf=leaf, trees=TR)
json.dump({'water': shapely.to_wkt(WATER, rounding_precision=3)}, open(R+'/data/water.json', 'w'))
if __name__ == '__main__': out = G.build(3.0, dict(water=3, pond=3)); save(R+'/data/ground.npz', out); report(out); print('leaf clusters', len(leaf), 'trees', len(TREES), {k: round(v.area) for k, v in Z.items()}, '%.1fs' % (time.time()-T0))
