"""Geometry + baked light -> compact typed arrays in data/pack (encode.mjs compresses them for the web)."""
import numpy as np, json, os, sys, time; T0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from geom import *
O = R+'/data/pack'; os.makedirs(O, exist_ok=True); PR = ['morning', 'afternoon', 'sunset', 'night']; idx = json.load(open(R+'/data/bake/index.json')); n_all = sum(v[1] for v in idx.values()); LW = np.array([.2126, .7152, .0722], np.float32)
E = []
for p in PR:
    f = R+f'/data/bake/{p}.npy'; e = np.load(f).astype(np.float32) if os.path.exists(f) else None
    if e is not None and len(e) != n_all: print('!! bake out of date for', p, len(e), n_all); e = None
    E.append(e)
have = [e is not None for e in E]; print('bakes present', dict(zip(PR, have)))
for i, e in enumerate(E):
    if e is None: E[i] = np.full((n_all, 3), .3 if i < 3 else .03, np.float32)
MAXL = [2.0, 2.0, 1.4, 2.5]                       # brightness that maps to 255 (square-root coded)
rng = np.random.default_rng(1)
def light(o, n, chroma=True):
    """-> uint8 (n,8): 4 x brightness, 4 x packed tint (red/green in high nibble, blue/green in low nibble)"""
    out = np.zeros((n, 12 if chroma else 4), np.uint8)
    for i in range(4):
        e = np.maximum(E[i][o:o+n], 0); y = e@LW; out[:, i] = np.clip(np.sqrt(y/MAXL[i])*255+.5, 0, 255)
        if chroma:
            g = np.maximum(e[:, 1], 1e-4); r, b = np.clip(e[:, 0]/g, .25, 4), np.clip(e[:, 2]/g, .25, 4); q = lambda v: np.clip((np.log2(v)+2)/4*255+.5, 0, 255).astype(np.uint8); out[:, 4+2*i] = q(r); out[:, 5+2*i] = q(b)
    return out
QP = (-150., -130., -13.)                         # campus box origin; step 5 mm
from calm import calm, IT, SOFT
def qpos(p, org, step): return np.clip(np.round((p-np.array(org, np.float32))/step), 0, 65535).astype(np.uint16)
def qn(n): return np.clip(np.round(n*127), -127, 127).astype(np.int8)
man = dict(maxl=MAXL, campus=dict(org=QP, step=.005, parts=[]), city=dict(org=[-500., -500., -14.], step=.016, parts=[]))
def turn(F, N, l):
    """A flat quad is two triangles (a,b,c) (a,c,d). The shared edge goes where the light differs less, otherwise pools of light and
    contact shadows get diagonal stripes."""
    F = F.astype(np.int64); M = F.max()+1; k1, k2 = F[:, 0]*M+F[:, 2], F[:, 0]*M+F[:, 1]; s = np.argsort(k2); w = np.minimum(np.searchsorted(k2, k1, sorter=s), len(s)-1); j = s[w]; i = np.flatnonzero(k2[j] == k1); j = j[i]
    a, b, c, d = F[i, 0], F[i, 1], F[i, 2], F[j, 2]; flat = (np.abs(N[a]-N[c]).max(1) < .01) & (np.abs(N[b]-N[d]).max(1) < .01) & (np.abs(N[a]-N[b]).max(1) < .01); l = l[:, :4].astype(np.int32); t = flat & (np.abs(l[b]-l[d]).sum(1) < np.abs(l[a]-l[c]).sum(1))
    F[i[t]] = np.stack([a[t], b[t], d[t]], 1); F[j[t]] = np.stack([b[t], c[t], d[t]], 1); return F, int(t.sum()), len(i)
def dump(name, a): a = np.ascontiguousarray(a); a.tofile(f'{O}/{name}.raw'); return dict(name=name, n=int(a.shape[0]), stride=int(a.nbytes//a.shape[0]))
# ---- campus + ground, merged by material
mats = {}
for tag, f in (('campus', 'campus.npz'), ('ground', 'ground.npz')):
    d = np.load(R+'/data/'+f)
    for k in d.files:
        if k in ('F_poolbed', 'F_pipe'): continue
        if k.startswith('F_'): calm(E, have, d['P_'+k[2:]], d['N_'+k[2:]], d[k], idx[tag+'/'+k[2:]][0], IT.get(k[2:], 1), SOFT.get(k[2:], 0))
        if k.startswith('F_'): mats.setdefault(k[2:], []).append((d['P_'+k[2:]], d['N_'+k[2:]], d[k], light(*idx[tag+'/'+k[2:]])))
c = np.load(R+'/data/cards.npz'); bl = np.zeros((len(c['bP']), 12), np.uint8); bl[:, :4] = [100, 95, 95, 40]; bl[:, 4:] = 127
_p, _l = [], []                                    # mean light of all samples in 2.5 m cells, then of the cells around each trunk vertex
for tag_, f_ in (('campus', 'campus.npz'), ('ground', 'ground.npz')):
    d_ = np.load(R+'/data/'+f_)
    for k_ in d_.files:
        if k_.startswith('P_') and k_[2:] not in ('void', 'inner', 'poolbed', 'pipe') and tag_+'/'+k_[2:] in idx: _p.append(d_[k_].astype(np.float32)); _l.append(light(*idx[tag_+'/'+k_[2:]], False)[:, :4].astype(np.float32))
_p.append(c['crowns'][:, :3].astype(np.float32)); _l.append(light(*idx['cards/crowns'], False)[:, :4].astype(np.float32))
_p, _l = np.concatenate(_p), np.concatenate(_l); _k = np.floor(_p/2.5).astype(np.int64)+400; _h = (_k[:, 0]*1000+_k[:, 1])*1000+_k[:, 2]; _u, _i = np.unique(_h, return_inverse=True); _n = np.bincount(_i); _m = np.stack([np.bincount(_i, _l[:, j]) for j in range(4)], 1)
_q = np.floor(c['bP']/2.5).astype(np.int64)+400; S_, N_ = np.zeros((len(_q), 4)), np.zeros(len(_q))
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        for dz in (-1, 0, 1): h_ = ((_q[:, 0]+dx)*1000+_q[:, 1]+dy)*1000+_q[:, 2]+dz; w_ = np.minimum(np.searchsorted(_u, h_), len(_u)-1); ok_ = _u[w_] == h_; S_[ok_] += _m[w_[ok_]]; N_[ok_] += _n[w_[ok_]]
g_ = N_ > 4; bl[g_, :4] = np.clip(S_[g_]/N_[g_, None]*1.12+6, 10, 150)
# ---- trees: many copies of a few models. The viewer puts the copies together itself (web/src/trees.js); stored are the models, the planting list and the
# light of every corner and leaf, in the order of flora_cards() in bake.py
import flora; TR = np.concatenate([np.load(R+f'/data/{k}_leaf.npz')['trees'] for k in ('campus', 'ground')]); pro, pl = flora.prototypes(), flora.place(TR); keys = sorted({k for k, _, _ in pl}); MD = []
for i, k in enumerate(keys):
    m = pro[k]; p, n, f = m['P'], m['N'], m['F']; s = float(max(np.abs(p).max(), np.abs(m['L']).max()/2)); V = np.zeros(len(p), dtype=[('p', '<i2', 4), ('n', '<i2', 4)]); V['p'][:, :3] = np.round(p/s*32767); V['p'][:, 3] = np.round(m['L']/s*16383); V['n'][:, :3] = np.round(n*32767); V['n'][:, 3] = m['K']; MD.append(dict(scale=s, v=dump(f'tree{i}_v', V), i=dump(f'tree{i}_i', f.astype(np.uint32).ravel()), c=dump(f'tree{i}_c', m['C'].astype(np.float32))))          # fourth numbers: length along the limb and kind of bark
assert sum(MD[keys.index(k)]['v']['n'] for k, _, _ in pl) == len(c['bP']) and sum(MD[keys.index(k)]['c']['n'] for k, _, _ in pl) == len(c['crowns']), 'cards.npz is older than the trees: run the light calculation'
man['trees'] = dict(models=MD, list=[[keys.index(k), round(a, 7), *(round(float(v), 4) for v in t)] for k, a, t in pl], light=dump('treelight', bl))
turned = [0, 0]
for m, L in sorted(mats.items(), key=lambda k: -sum(len(x[2]) for x in k[1])):
    o = 0; P, N, F, Q = [], [], [], []
    for p, n, f, l in L: P.append(p); N.append(n); F.append(f+o); Q.append(l); o += len(p)
    P, N, F, Q = map(np.concatenate, (P, N, F, Q)); F, t_, n_ = turn(F, N, Q); turned[0] += t_; turned[1] += n_; V = np.zeros(len(P), dtype=[('p', '<u2', 4), ('n', 'i1', 4), ('l', 'u1', 12)]); V['p'][:, :3] = qpos(P, QP, .005); V['n'][:, :3] = qn(N); V['l'] = Q
    man['campus']['parts'].append(dict(mat=m, v=dump(f'c_{m}_v', V), i=dump(f'c_{m}_i', F.astype(np.uint32).ravel())))
print('quads', turned[1], 'shared edge turned', turned[0])
# ---- near city: paper, tin roofs, walls (walls carry window coordinates)
d = np.load(R+'/data/city_mesh.npz'); co, cs = man['city']['org'], man['city']['step']
def city(name, p, n, f, l, uv=None):
    V = np.zeros(len(p), dtype=[('p', '<u2', 4), ('n', 'i1', 4), ('l', 'u1', 4), ('w', '<u2', 2)] if uv is not None else [('p', '<u2', 4), ('n', 'i1', 4), ('l', 'u1', 4)]); V['p'][:, :3] = qpos(p, co, cs); V['n'][:, :3] = qn(n); V['l'] = l
    if uv is not None: V['w'] = np.clip((uv+[10, 1])*1024, 0, 65535)
    man['city']['parts'].append(dict(mat=name, v=dump(f'n_{name}_v', V), i=dump(f'n_{name}_i', f.astype(np.uint32).ravel())))
for m in ('paper', 'tin'): calm(E, have, d['P_n_'+m], d['N_n_'+m], d['F_n_'+m], idx['city/n_'+m][0], 1)
calm(E, have, d['Pwn'], d['Nwn'], d['Fwn'], idx['city/walls'][0], 1)
for m in ('paper', 'tin'): city(m, d['P_n_'+m], d['N_n_'+m], d['F_n_'+m], light(*idx['city/n_'+m], False))
city('walls', d['Pwn'], d['Nwn'], d['Fwn'], light(*idx['city/walls'], False), d['Uwn'])
# ---- ground plane pieces of the city (lit by the light maps)
man['flat'] = dict(org=[-9100., -9100., -5.], step=.29, parts=[])
for m in ('board', 'road', 'mark', 'lake', 'court', 'paper', 'pole'):
    if 'P_g_'+m not in d.files: continue
    p, n, f = d['P_g_'+m], d['N_g_'+m], d['F_g_'+m]; V = np.zeros(len(p), dtype=[('p', '<f4', 3), ('n', 'i1', 4)]); V['p'] = p; V['n'][:, :3] = qn(n); man['flat']['parts'].append(dict(mat=m, v=dump(f'g_{m}_v', V), i=dump(f'g_{m}_i', f.astype(np.uint32).ravel())))
# ---- outlines for the rings beyond 460 m; the viewer extrudes these itself
D = np.load(R+'/data/city.npz'); bv, bo, H = D['bv'], D['bo'], D['h']; cen = np.array([bv[bo[i]:bo[i+1]].mean(0) for i in range(len(H))]); dist = np.hypot(cen[:, 0], cen[:, 1]+4); mid = np.flatnonzero((dist >= 460) & (dist < 1500)); far = np.flatnonzero(dist >= 1500)
pts = np.concatenate([bv[bo[i]:bo[i+1]] for i in mid]); man['mid'] = dict(pts=dump('mid_pts', np.round(pts*20).astype(np.int16)), cnt=dump('mid_cnt', np.array([bo[i+1]-bo[i] for i in mid], np.uint16)), h=dump('mid_h', np.round(H[mid]*100).astype(np.uint16)))
def obb(p):
    e = np.roll(p, -1, 0)-p; l = np.hypot(*e.T); u = e[l.argmax()]/l.max(); v = np.array([-u[1], u[0]]); a, b = p@u, p@v; hu, hv = np.ptp(a)/2, np.ptp(b)/2; c = u*(a.min()+hu)+v*(b.min()+hv); return [c[0]*8, c[1]*8, np.arctan2(u[1], u[0])*10000, hu*100, hv*100, 0]
bx = np.round(np.array([obb(bv[bo[i]:bo[i+1]]) for i in far])); bx[:, 5] = np.round(H[far]*100); man['far'] = dump('far_box', bx.astype(np.int16))
t = D['trees']; man['wtrees'] = dump('wtrees', np.round(np.c_[t[:, 0]*8, t[:, 1]*8, t[:, 2]*100]).astype(np.int16))
J = json.load(open(R+'/data/city_flat.json'))
from shapely import wkt as _w                                 # traffic stays on land: road lines are cut where they meet water
import shapely as _s
lk = _w.loads(J['water']).intersection(_s.Point(0, 0).buffer(1600)); wet, shore = lk.buffer(3.5), lk.buffer(45)          # only the wide main roads may pass near a lake, the rest of the shore is for walking
own = _w.loads(J['site']).buffer(0).buffer(2.5)                    # and none of it enters the campus: only its own cars and buses, on the driveways
def dry(P, w): return [[list(c) for c in q.coords] for q in _s.get_parts(_s.LineString(P).difference((wet if w >= 10 else shore).union(own))) if q.length > 12]
J['lines'] = [[q, w] for p, w in J['lines'] for q in dry(p, w)]; J['mlines'] = {k: [[q, w] for p, w in v for q in dry(p, w)] for k, v in J['mlines'].items() if k not in ('pedestrian', 'footway', 'path', 'steps', 'living_street')}
print('traffic lines on campus', round(sum(_s.LineString(p).intersection(own).length for p, w in J['lines']+[l for v in J['mlines'].values() for l in v])), 'lines', len(J['lines']), 'm near lakes', round(sum(_s.LineString(p).intersection(lk.buffer(25)).length for p, w in J['lines'])))
man['roads'] = [[np.round(p, 1).tolist(), w] for p, w in J['lines'] if min(np.hypot(x, y) for x, y in p) < 900]; man['lanes'] = [[np.round(p, 1).tolist(), w] for v in J['mlines'].values() for p, w in v if min(np.hypot(x, y) for x, y in p) < 300]
# ---- leaf cards
C = np.concatenate([c['greens'], c['crowns']]); lo, ln = idx['cards/greens'][0], len(C); r, u = C[:, 3:6], C[:, 6:9]; sr, su = np.linalg.norm(r, axis=1), np.linalg.norm(u, axis=1); code = C[:, 9].astype(int); nn = C[:, 11:14]/(np.linalg.norm(C[:, 11:14], axis=1, keepdims=True)+1e-9)
V = np.zeros(ln, dtype=[('p', '<u2', 3), ('sr', '<u2'), ('r', 'i1', 3), ('su', 'u1'), ('u', 'i1', 3), ('t', 'u1'), ('n', 'i1', 3), ('c', 'u1'), ('l', 'u1', 12)]); V['p'] = qpos(C[:, :3], QP, .005); V['r'] = qn(r/sr[:, None]); V['u'] = qn(u/su[:, None]); V['sr'] = np.clip(sr*10000, 0, 65535); V['su'] = np.clip(su*100, 1, 255); V['t'] = (code % 100) | ((code//100 % 10) << 4); V['n'] = qn(nn); V['c'] = C[:, 10]*255; V['l'] = light(lo, ln)
cell = np.floor(C[:, :3]/1.6).astype(np.int64); key = (cell[:, 0]*1000003+cell[:, 1])*1000003+cell[:, 2]; _, g_ = np.unique(key, return_inverse=True); g_ = g_.ravel(); ng = g_.max()+1
for i in range(4):
    b_ = V['l'][:, i].astype(float); ok_ = b_ > 6; s_ = np.bincount(g_[ok_], b_[ok_], ng); c_ = np.bincount(g_[ok_], minlength=ng); av = np.where(c_ > 0, s_/np.maximum(c_, 1), 0)[g_]; glob = np.median(b_[ok_]) if ok_.any() else 40; V['l'][:, i] = np.clip(np.where(b_ < .45*av, .45*b_+.55*av, np.where((b_ < 6) & (av < 6), glob*.35, b_)), 0, 255)
ng_ = len(c['greens']); man['cards'] = dump('cards', V[:ng_]); man['trees']['crowns'] = dump('crownlight', np.ascontiguousarray(V['l'][ng_:]))          # wall greens and shrubs; of the tree leaves only the light
L = np.concatenate([np.load(R+f'/data/lamps_{k}.npy') for k in ('campus', 'ground', 'city')]); man['lamps'] = dump('lamps', L.astype(np.float32)); man['sign'] = np.load(R+'/data/gate_sign.npy').round(4).tolist()
man['jets'] = np.load(R+'/data/jets.npy').round(3).tolist()
import shapely; from shapely import wkt                      # small map of the south pools: red = closeness to a bubbler, green = water
wt = wkt.loads(json.load(open(R+'/data/water.json'))['water']).intersection(shapely.box(-66, -78, 36, 48)); w_, h_ = 768, 948; gx, gy = np.meshgrid(-66+(np.arange(w_)+.5)*102/w_, 48-(np.arange(h_)+.5)*126/h_); J_ = np.array(man['jets']); dm = np.full(gx.shape, 99.)
for j in J_: dm = np.minimum(dm, np.hypot(gx-j[0], gy-j[1]))
WM = np.zeros((h_, w_, 3), np.uint8); WM[..., 0] = np.clip(1-dm/3., 0, 1)*255; WM[..., 1] = shapely.contains_xy(wt, gx, gy)*255; WM.tofile(O+'/watermap.rgb')
man['figs'] = json.load(open(R+'/data/pack_figs/figs.json')); json.dump(man, open(O+'/manifest.json', 'w')); tot = sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O) if f.endswith('.raw')); print('packed %.1f MB raw, %d cards, mid %d, far %d, %.1fs' % (tot/1e6, ln, len(mid), len(far), time.time()-T0))
