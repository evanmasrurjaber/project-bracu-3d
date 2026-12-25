"""Real neighbourhood -> data/city.npz, everything in the campus frame (X east, Y north, metres).
Outlines: OpenStreetMap. Heights: Google Open Buildings 2023, corrected with 720 buildings of known floor count.
The ring next to the campus is hand-traced from the straight-down aerial photo because the map is out of date there."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..'); sys.path.insert(0, R + '/.tools/pylib')
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, MultiPolygon, Point, box
from shapely.ops import unary_union

H = np.fromfile(R + '/data/heights.bin', np.uint8).reshape(4000, 4000).astype(np.float32) * .25
hm = json.load(open(R + '/data/heights.json')); W0, N0 = hm['utmWest'], hm['utmNorth']
g = json.load(open(R + '/data/register_height.json'))

def utm(la, lo, z=46):
    a = 6378137.; f = 1/298.257223563; k0 = .9996; e2 = f*(2-f); ep = e2/(1-e2); p = np.radians(la); l0 = math.radians(z*6-183)
    N = a/np.sqrt(1-e2*np.sin(p)**2); T = np.tan(p)**2; C = ep*np.cos(p)**2; A = np.cos(p)*(np.radians(lo)-l0)
    M = a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p)-(35*e2**3/3072)*np.sin(6*p))
    return (k0*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120)+500000,
            k0*(M+N*np.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720)))

th = math.radians(g['rot_deg']); c, s = math.cos(th), math.sin(th); OX, OY = g['E0']+g['tx'], g['N0']+g['ty']
def ll2xy(la, lo):
    E, N = utm(np.asarray(la, float), np.asarray(lo, float)); e, n = E-OX, N-OY
    return np.c_[c*e+s*n, -s*e+c*n]

def hsample(P, q=90):
    """Outline in campus frame -> satellite height at percentile q."""
    x0, y0 = np.floor(P.min(0)); x1, y1 = np.ceil(P.max(0)); st = 1. if max(x1-x0, y1-y0) < 60 else 2.
    gx, gy = np.meshgrid(np.arange(x0, x1, st)+.5, np.arange(y0, y1, st)+.5); m = np.zeros(gx.shape, bool); n = len(P)
    for i in range(n):
        (xa, ya), (xb, yb) = P[i], P[(i+1) % n]
        if ya != yb: m ^= ((ya > gy) != (yb > gy)) & (gx < (xb-xa)*(gy-ya)/(yb-ya)+xa)
    if m.any(): X, Y = gx[m], gy[m]
    else: X, Y = P.mean(0)[None].T
    E = OX+c*X-s*Y; N = OY+s*X+c*Y; r = (N0-N).astype(int); k = (E-W0).astype(int); ok = (r >= 0) & (r < 4000) & (k >= 0) & (k < 4000)
    return float(np.percentile(H[r[ok], k[ok]], q)) if ok.any() else -1.

CX = [0, 6, 8, 9.9, 11.5, 14.5, 18.4, 23, 35, 45, 57, 92]; CY = [3.2, 4.8, 8, 12, 16.2, 19.5, 24.1, 30.1, 38, 45, 62, 96]  # satellite -> true
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- campus site boundary (site plan pixels)
SITE = np.array([(462,300),(560,318),(738,322),(745,209),(780,212),(803,240),(950,300),(1050,330),(1100,260),(1140,190),(1162,128),(1290,145),(1372,162),(1378,300),(1390,430),(1480,448),(1730,462),(1785,466),(1876,615),(1785,630),(1809,838),(1826,836),(1834,906),(1948,889),(1956,943),(1857,1011),(1815,1019),(1815,1251),(1840,1285),(2078,1347),(2161,1368),(2133,1597),(2050,1582),(1778,1531),(1778,1567),(1608,1580),(1538,1589),(1411,1635),(1400,1506),(1391,1314),(1370,1155),(1342,1093),(1323,1070),(1178,1115),(1189,1221),(1121,1234),(1139,1310),(1042,1317),(1025,1138),(691,1195),(626,1207),(622,1038),(820,1011),(809,940),(788,861),(775,717),(632,717),(627,566),(572,555),(544,425),(487,422),(430,374)], float)
SITE = np.c_[(SITE[:, 0]-1300)/7.722, (910.4-SITE[:, 1])/7.722]; site = Polygon(SITE).buffer(0)
# land the drawings do not show: the owner's own outline (Dec 2026) placed on the straight-down photo, metres in the campus frame
EXTRA = dict(north=[(-34, 60), (-34, 92), (-35.5, 120), (-37, 150), (-38, 174), (49.5, 174), (51, 150), (52.4, 139.5), (55.4, 91.6), (61.4, 70.6), (62, 54), (0, 54)],
             northwest=[(-71.7, 99.5), (-45.4, 94.4), (-33, 92), (-31, 74), (-45, 78), (-64, 85), (-72, 89)],
             field=[(-53.7, -29), (-49.3, -78), (-78.7, -80.2), (-81, -59), (-90.7, -59), (-89.1, -34)],
             south=[(13.5, -83), (13.5, -106.1), (12.8, -118.2), (22.3, -115.3), (29.6, -110.1), (37.3, -105.8), (45.4, -105.8), (49.4, -107.6), (52, -105), (54.8, -99.9), (59.3, -99.9), (60.7, -91.4), (62.6, -83)],
             )          # the plot north of the entrance drive belongs to a neighbour and stays white
site = unary_union([site]+[Polygon(p).buffer(0) for p in EXTRA.values()]).buffer(.4, join_style='mitre').buffer(-.4, join_style='mitre'); site = max(getattr(site, 'geoms', [site]), key=lambda g: g.area); site = Polygon(site.exterior)

# ---------------------------------------------------------------- hand-traced ring: roof corners in the 4000 px photo, height, kind
# kinds: b block, s shed, u under construction, t glass tower, y the block with the yellow stair room, h hipped roof
def ph(pts, h):
    k = 1358./(323-h); dy = 31*(1-h/57.); return [((x/2-998.5)/k-1.8, -(y/2-562-dy)/k-2.7) for x, y in pts]          # dy: the photo leans 7 degrees, so low things sit further north than they look
def rc(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
T = [
 # west
 ([(1002,925),(1080,924),(1100,1080),(936,1079),(981,982)],20,'b'), ([(1127,935),(1213,925),(1233,1095),(1135,1115)],19,'b'), ([(1216,930),(1305,922),(1330,1085),(1240,1098)],19,'b'), ([(1318,925),(1392,918),(1405,1080),(1338,1090)],19,'b'),
 ([(1145,1120),(1235,1108),(1262,1265),(1165,1283)],19,'b'), ([(1245,1113),(1330,1100),(1358,1258),(1262,1270)],19,'b'), ([(1342,1100),(1408,1092),(1422,1250),(1370,1262)],19,'b'),
 (rc(1137,795,1265,860),4.5,'s'), (rc(1140,864,1268,925),7,'b'), ([(1010,610),(1050,600),(1085,745),(1045,752)],4,'s'), ([(1060,600),(1130,592),(1142,700),(1110,705),(1082,640)],4,'s'), (rc(1110,706,1144,758),4,'s'), ([(1055,758),(1110,752),(1115,870),(1055,875)],4,'s'),
 ([(808,590),(830,540),(895,540),(905,650),(838,655)],23,'b'), (rc(805,710,868,815),4,'s'), (rc(876,705,918,820),4,'s'), (rc(922,700,962,768),5,'b'), (rc(964,700,1008,752),4,'s'), (rc(825,817,932,846),7,'s'), ([(845,851),(934,850),(930,925),(845,920)],23,'b'), (rc(967,825,1010,868),13,'b'), ([(840,930),(925,935),(925,1000),(845,1000)],20,'b'),
 ([(800,1003),(945,1035),(940,1065),(800,1035)],5,'s'), ([(795,1040),(938,1070),(930,1105),(790,1075)],5,'s'), ([(790,1080),(928,1110),(918,1148),(785,1118)],5,'s'), (rc(985,1250,1100,1295),5,'s'), (rc(1050,1205,1100,1240),6,'b'),
 ([(500,1310),(600,1224),(690,1250),(716,1280),(790,1324),(800,1400),(744,1480),(660,1450)],46,'b'), ([(560,1590),(680,1620),(690,1690),(840,1700),(830,1820),(700,1800),(545,1730)],36,'b'),
 # south
 ([(968,1322),(1130,1310),(1135,1350),(975,1375)],4.5,'s'), (rc(1118,1352,1153,1446),4.5,'s'), ([(1158,1335),(1205,1330),(1200,1460),(1155,1465)],4.5,'s'), ([(1210,1340),(1240,1338),(1235,1500),(1200,1500)],4.5,'s'), (rc(1243,1354,1275,1466),5,'s'), ([(1000,1385),(1080,1370),(1078,1470),(1000,1478)],4.5,'s'), (rc(1080,1470,1153,1540),4.5,'s'), (rc(1010,1508,1066,1542),4,'s'), (rc(978,1565,1075,1615),10,'b'),
 ([(1238,1680),(1322,1665),(1345,1890),(1245,1905)],17,'b'), ([(1155,1690),(1235,1684),(1237,1788),(1158,1792)],14,'b'), ([(1075,1692),(1150,1690),(1152,1800),(1078,1804)],14,'u'), ([(905,1705),(1040,1700),(1045,1790),(905,1795)],21,'b'), ([(1205,1925),(1315,1905),(1325,1985),(1220,2010)],5,'s'), ([(1168,2052),(1283,2018),(1325,2165),(1205,2195)],24,'b'), ([(880,1995),(1005,1990),(1045,2040),(885,2060)],22,'b'), ([(1010,2110),(1075,2100),(1080,2240),(1012,2245)],20,'b'), ([(1095,2170),(1140,2165),(1150,2245),(1095,2248)],23,'b'),
 ([(1712,1640),(2045,1612),(2047,1718),(1715,1725)],27,'y'), ([(1808,1512),(1918,1508),(1925,1600),(1822,1604)],10,'b'), ([(1930,1508),(2040,1505),(2045,1590),(1932,1598)],12,'b'), ([(1715,1735),(1893,1728),(1898,1835),(1722,1830)],21,'b'), ([(1907,1730),(2050,1720),(2062,1860),(2060,1935),(1955,1945),(1952,1810),(1912,1825)],19,'b'), ([(1803,1850),(1940,1842),(1948,1958),(1812,1965)],16,'u'), ([(1600,1655),(1692,1645),(1715,1820),(1605,1830)],12,'b'), (rc(1682,1845,1795,1898),4,'u'), (rc(1684,1910,1796,1975),6,'b'), ([(1642,2020),(1795,1998),(1800,2050),(1650,2080)],17,'b'), ([(1818,1970),(1940,1960),(1945,2050),(1840,2058)],16,'b'), ([(1952,1955),(2065,1948),(2070,2030),(1957,2035)],15,'b'), ([(1962,2052),(2070,2045),(2075,2155),(1980,2165)],15,'b'),
 # north-east, along DIT Road
 ([(2958,50),(3065,42),(3120,30),(3218,55),(3232,165),(2960,180)],57,'t'), ([(2580,262),(2760,240),(2785,340),(2580,365)],6,'s'), ([(2615,370),(2726,360),(2726,455),(2620,460)],6,'s'), ([(2732,345),(2782,340),(2790,545),(2742,550)],5,'s'), ([(2640,30),(2735,28),(2745,245),(2650,245)],8,'b'), ([(2885,390),(2986,385),(2982,508),(2880,500)],6,'s'), ([(2990,395),(3060,385),(3054,480),(2990,485)],8,'b'), ([(2985,490),(3054,488),(3049,595),(2980,595)],7,'s'), ([(2890,520),(2960,515),(2965,600),(2900,598)],5,'s'), (rc(2855,640,2900,700),5,'b'), ([(2905,652),(2972,652),(2962,785),(2915,780)],5,'s'), (rc(2978,602,3052,648),9,'b'), ([(2976,653),(3049,653),(3030,850),(2962,855)],7,'s'), (rc(2732,764,2862,808),4,'s'), ([(2745,822),(2955,815),(2960,955),(2760,960)],14,'b'),
 # south-east
 ([(2855,975),(2925,962),(3090,955),(3097,1080),(2865,1090),(2850,1030)],33,'b'), ([(2868,1102),(2995,1098),(3045,1110),(3045,1180),(2872,1185)],24,'b'), ([(2893,1190),(3082,1205),(3115,1225),(3110,1380),(2905,1340)],41,'b'), ([(2705,1275),(2812,1285),(2825,1365),(2805,1440),(2690,1400)],17,'b'), ([(2825,1385),(3035,1420),(3015,1525),(2890,1510),(2815,1480)],20,'b'), (rc(2662,1062,2745,1135),4,'s'), ([(2632,1940),(2840,1955),(2965,1990),(2935,2115),(2760,2075),(2610,2045)],32,'b'), ([(2645,2070),(2790,2095),(2780,2180),(2625,2170)],9,'b'),
 # north
 ([(1755,398),(1808,412),(1778,500),(1725,485)],4,'s'), ([(1490,225),(1610,215),(1600,300),(1545,300)],5,'s'), ([(1620,235),(1755,260),(1740,360),(1690,360)],4,'s'), ([(1330,30),(1420,20),(1450,60),(1435,180),(1340,120)],26,'b'), ([(1120,20),(1240,20),(1275,60),(1240,140),(1120,90)],24,'b'), ([(1420,275),(1500,265),(1498,380),(1418,370)],21,'b'), ([(1228,342),(1308,340),(1300,478),(1220,470)],20,'b')]
# given in metres because its foot is what the photos show: the unfinished block beside the north lawn
M = [([(-53, 115.6), (-40.6, 114.9), (-40.4, 140), (-53, 141)], 22.5, 'u')]
tr = []
for p, h, k in [(ph(p, h), h, k) for p, h, k in T]+M:
    P = Polygon(p).buffer(0)
    if k == 'b' and P.bounds[2] > -67.5 and P.centroid.x < -60 and -40 < P.centroid.y < 30: P = P.intersection(box(-400, -400, -67.5, 400))
    if P.intersection(site).area > .45*P.area: continue                    # stood on land that is campus now
    P = P.difference(site.buffer(.3))
    if P.area > 6: tr.append((P, h, k))
turf = Polygon(EXTRA['field'])
zone = unary_union([box(*z) for z in ((-143,-64,-66,68), (-133,-117,12,-29), (66,-112,132,130), (-72,66,72,133))])  # map outlines dropped here

# ---------------------------------------------------------------- mapped buildings
seen = set(); B = []
for e in json.load(open(R + '/data/raw/osm_buildings_near.json', encoding='utf8'))['elements']:
    if e['type'] == 'relation':
        for m in e.get('members', []):
            if m.get('role') == 'outer' and m.get('geometry') and len(m['geometry']) > 3:
                B.append((-e['id'], 0, 0, ll2xy([q['lat'] for q in m['geometry']], [q['lon'] for q in m['geometry']])))
for k in ('ne', 'nw', 'se', 'sw'):
    for i, l, h, co in json.load(open(R + f'/data/raw/far_{k}.json')):
        if i in seen or len(co) < 8: continue
        seen.add(i); l = l or 0; h = h or 0; a = np.array(co).reshape(-1, 2); B.append((i, l, h, ll2xy(a[:, 0], a[:, 1])))
print(len(B), 'mapped outlines', flush=True)
polys = []; hts = []; kind = []; dr = 0; clear = site.buffer(-1.0); shapely.prepare(clear); shapely.prepare(zone)
for i, l, h, P in B:
    q = Polygon(P)
    if not q.is_valid: q = q.buffer(0)
    if q.is_empty: continue
    if isinstance(q, MultiPolygon): q = max(q.geoms, key=lambda t: t.area)
    d = math.hypot(*q.centroid.coords[0]); q = q.simplify(.35 if d < 900 else .9)
    if q.area < 9 or q.area > 60000 or d > 3400: continue
    if zone.contains(q.centroid) or clear.intersects(q): dr += 1; continue
    if h > 2: z = h
    elif 0 < l < 45: z = l*3.15+.8
    else:
        r = hsample(np.array(q.exterior.coords)[:-1]); z = float(np.interp(r, CX, CY)) if r >= 0 else float(np.clip(rng.gamma(5.5, 2.9), 4, 48))
        z = max(3.4, round((z-.8)/3.15)*3.15+.8)+rng.uniform(-.25, .25)
    polys.append(q); hts.append(z); kind.append(ord('b' if z > 5.2 else 's'))
for q, h, k in tr:
    if isinstance(q, MultiPolygon): q = max(q.geoms, key=lambda t: t.area)
    polys.append(q); hts.append(h); kind.append(ord(k))
A = np.array(hts); print('kept', len(polys), '| dropped near campus', dr, '| traced', len(tr), '| height percentiles 5/25/50/75/95/max', np.percentile(A, [5, 25, 50, 75, 95, 100]).round(1), flush=True)

# ---------------------------------------------------------------- roads, water, green
WID = dict(motorway=11, trunk=11, primary=10.5, secondary=8.5, tertiary=7, unclassified=5.5, residential=4.8, living_street=3.8, pedestrian=4, service=3.4, footway=1.6, path=1.2, steps=1.6, primary_link=6, secondary_link=6, tertiary_link=5, motorway_link=6)
road = {'major': [], 'minor': [], 'foot': []}; up = []; mlines = {}; lines = []; water = []; green = []; trees = []
def ring(e): return ll2xy([q['lat'] for q in e['geometry']], [q['lon'] for q in e['geometry']])
for e in json.load(open(R + '/data/raw/osm_ways.json', encoding='utf8'))['elements']:
    t = e.get('tags', {})
    if e['type'] == 'node':
        if t.get('natural') == 'tree': trees.append(ll2xy([e['lat']], [e['lon']])[0])
        continue
    if e['type'] == 'relation':
        if t.get('natural') == 'water':
            def rings(role): return list(shapely.ops.polygonize(unary_union([LineString(ring(m)) for m in e['members'] if m.get('role') == role and m.get('geometry') and len(m['geometry']) > 1])))
            w = unary_union(rings('outer')); n = rings('inner'); water.append(w.difference(unary_union(n)) if n else w)
        continue
    if 'geometry' not in e: continue
    P = ring(e)
    if 'highway' in t:
        k = t['highway']; w = WID.get(k)
        if not w or len(P) < 2: continue
        if t.get('lanes', '').isdigit() and k in ('primary', 'secondary', 'trunk', 'tertiary'): w = max(w, int(t['lanes'])*3.4+.6)
        if t.get('bridge') not in (None, 'no'): up.append((P, 3. if k in ('footway', 'path', 'steps') else w)); continue
        road['major' if w >= 8 else 'foot' if w < 2 else 'minor'].append(LineString(P).buffer(w/2, cap_style='round', join_style='round', quad_segs=4))
        if w >= 8: lines.append((P, w))
        elif w > 2.5 and np.hypot(P[:, 0], P[:, 1]).min() < 480: mlines.setdefault(k, []).append((P, w))
    elif len(P) > 3 and np.allclose(P[0], P[-1]):
        q = Polygon(P).buffer(0)
        if t.get('natural') == 'water': water.append(q)
        elif t.get('leisure') in ('park', 'garden', 'recreation_ground') or t.get('natural') in ('wood', 'scrub') or t.get('landuse') in ('forest', 'grass', 'cemetery', 'recreation_ground'): green.append(q)
    elif t.get('waterway') in ('canal', 'river'): water.append(LineString(P).buffer(9 if t['waterway'] == 'river' else 6))
W = unary_union([w for w in water if not w.is_empty]).difference(site); G = unary_union(green).difference(site) if green else Polygon()
keep = site.buffer(.4); RD = {k: unary_union(v).difference(keep) for k, v in road.items()}
RD['minor'] = RD['minor'].difference(RD['major']); RD['foot'] = RD['foot'].difference(unary_union([RD['major'], RD['minor']]))
print('roads km2', {k: round(v.area/1e6, 3) for k, v in RD.items()}, '| water km2', round(W.area/1e6, 2), '| bridges', len(up), flush=True)

# ---------------------------------------------------------------- trees: from the photo near the campus, scattered by land use further out
V = np.fromfile(sys.argv[sys.argv.index('--photo')+1], np.uint8).reshape(1125, 2000, 3).astype(np.float32)
m = ((2*V[..., 1]-V[..., 0]-V[..., 2]) > 16) & (V.mean(-1) < 120)
near = []
for y in range(8, 1116, 14):
    for x in range(8, 1990, 14):
        if m[y-7:y+7, x-7:x+7].mean() > .55:
            k = 1358./(323-8); near.append(((x+rng.uniform(-4, 4)-998.5)/k-1.8, -(y+rng.uniform(-4, 4)-562-26)/k-2.7))
near = np.array(near); idx = shapely.STRtree(polys); pn = shapely.points(near); bad = set(idx.query(pn, predicate='within')[0].tolist()); s2 = site.buffer(2)
ok = [(p[0], p[1], rng.uniform(5, 10)) for i, p in enumerate(near) if i not in bad and not s2.contains(pn[i]) and not turf.contains(pn[i])]
RA = unary_union([RD['major'], RD['minor'], W]); shapely.prepare(RA); shapely.prepare(G)
def scatter(n, r0, r1, dens):
    r = np.sqrt(rng.uniform(r0**2, r1**2, n)); a = rng.uniform(0, 2*np.pi, n); X = np.c_[r*np.cos(a), r*np.sin(a)]; pts = shapely.points(X)
    no = shapely.contains(RA, pts) | ((abs(X[:, 0]) < 238) & (abs(X[:, 1]) < 134)); no[idx.query(pts, predicate='within')[0]] = True
    yes = ~no & (shapely.contains(G, pts) | (rng.random(n) < dens)); return [(*p, rng.uniform(4.5, 10.5)) for p in X[yes]]
far = scatter(9000, 130, 900, .34)+scatter(16000, 900, 2300, .22)
TR = np.array(ok+[(t[0], t[1], 7.) for t in trees if not site.contains(Point(t))]+far, np.float32); _own = site.buffer(1.6); TR = TR[[not _own.contains(Point(t[0], t[1])) for t in TR]]; print('trees', len(ok), 'near +', len(far), flush=True)

def pack(P):
    v = []; o = [0]
    for p in P:
        r = np.array(shapely.geometry.polygon.orient(p, 1).exterior.coords)[:-1]; v.append(r); o.append(o[-1]+len(r))
    return np.concatenate(v).astype(np.float32), np.array(o, np.int32)
bv, bo = pack(polys); wkt = lambda q: shapely.to_wkt(q, rounding_precision=2)
np.savez_compressed(R + '/data/city.npz', bv=bv, bo=bo, h=np.array(hts, np.float32), kind=np.array(kind, np.uint8), trees=TR, site=SITE.astype(np.float32))
json.dump({**{k: wkt(v) for k, v in RD.items()}, 'water': wkt(W), 'green': wkt(G), 'site': wkt(site), 'turf': wkt(turf),
           'lines': [[p.round(2).tolist(), w] for p, w in lines], 'up': [[p.round(2).tolist(), w] for p, w in up], 'mlines': {k: [[p.round(2).tolist(), w] for p, w in v] for k, v in mlines.items()}}, open(R + '/data/city_flat.json', 'w'))
print('saved city.npz', os.path.getsize(R + '/data/city.npz')//1024, 'KB')
