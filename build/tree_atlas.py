"""Leaf pictures of the trees (4x4 tiles), modelled leaf by leaf and rendered straight down: colour with outline, and surface direction.
Every tile is one twig, one feathered leaf or one row of palm leaflets that starts in the middle of the lower edge and grows upwards, because flora.py
sets the lower edge of each card on the wood. What the tiles show and how large they are in reality: SHEET in flora.py.
Run: blender -b --factory-startup -P tree_atlas.py -- outdir [size]"""
import bpy, numpy as np, sys, os, math
A_ = sys.argv[sys.argv.index('--')+1:]; out = A_[0]; SIZE = int(A_[1]) if len(A_) > 1 else 2048; V, Fc, C = [], [], []; n0 = 0; rng = np.random.default_rng(3); CELL = (0, 0); FIT = True
S_ = np.array([-1, -.62, -.09, 0, .09, .62, 1]); T_ = np.linspace(0, 1, 9)
def prof(shape, t):
    if shape == 'ovate': return np.sin(np.pi*t**.72)**.85
    if shape == 'mango': return np.sin(np.pi*t**.86)**.72*(1-.30*t**3)
    if shape == 'lance': return np.sin(np.pi*np.clip(t*.94+.05, 0, 1)**.62)**.95
    if shape == 'frangi': return np.sin(np.pi*np.clip(t, 0, 1)**1.28)**.80
    if shape == 'petal': return np.sin(np.pi*np.clip(t*.90+.02, 0, 1)**1.25)**.62
    if shape == 'strap': return np.minimum(1, t*9)**.5*(1-t**2.4)**.8
    return np.sin(np.pi*t)**.72
def leaf(o, ang, L, w, col, tilt=0., roll=0., shape='ovate', fold=.22, droop=.22, z=0., rib=1.45, wave=.012, back=.0):
    """One leaf lying from o in direction ang: folded along the midrib, bent down towards the tip, a paler rib. back: how pale its underside colour is mixed in."""
    global n0
    p = prof(shape, T_)*w*L/2; P = np.stack([np.stack([T_*L, s*p, -droop*L*T_**2+abs(s)*p*fold+wave*np.sin(T_*15+s*3+o[0]*40)*L*abs(s)], -1) for s in S_], 1).reshape(-1, 3)
    ca, sa, cr, sr, c, s = math.cos(tilt), math.sin(tilt), math.cos(roll), math.sin(roll), math.cos(ang), math.sin(ang)
    P = P@np.array([[1, 0, 0], [0, cr, sr], [0, -sr, cr]])@np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+[o[0], o[1], z]
    if FIT and (P[:, 0].min() < .012 or P[:, 0].max() > .988 or P[:, 1].min() < -.004 or P[:, 1].max() > .988): return False
    m = len(S_); i = np.array([(r*m+q, r*m+q+1, r*m+q+m+1, r*m+q+m) for r in range(8) for q in range(m-1)]); col = np.asarray(col, float); col = col*(1-back)+(col*.6+col.mean()*.55+[.02, .03, .015])*back
    shade = np.repeat(np.linspace(.88, 1.10, 9), m)*np.tile([1.04, 1., .93, rib, .93, 1., 1.04], 9); V.append(P+[CELL[0], CELL[1], 0]); Fc.append(i+n0); C.append(np.clip(col[None]*shade[:, None], 0, 1)); n0 += len(P); return True
def stem(pts, r0, r1, col):
    global n0
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9; r = np.linspace(r0, r1, len(p))[:, None]; s = np.c_[-d[:, 1], d[:, 0], np.zeros(len(p))]*r; q = np.stack([p-s, p-s*.5+[0, 0, 1]*r*.8, p+s*.5+[0, 0, 1]*r*.8, p+s], 1).reshape(-1, 3); m = len(p)
    V.append(q+[CELL[0], CELL[1], 0]); Fc.append(np.array([(a*4+b, a*4+b+1, a*4+b+5, a*4+b+4) for a in range(m-1) for b in range(3)])+n0); C.append(np.tile(col, (len(q), 1))*np.tile([.8, 1.1, 1.1, .8], m)[:, None]); n0 += len(q)
mix = lambda a, b, t: np.array(a)*(1-t)+np.array(b)*t
def g(c, dark=.0): return mix(c[0], c[1], rng.beta(1.3, 1.5))*rng.uniform(.82-dark, 1.15)*np.array([1+rng.normal(0, .05), 1, 1+rng.normal(0, .06)])
def path(o, a, L, n, bend=0., jig=.05, z=0., dz=0.):
    an = a+np.linspace(0, bend, n)+np.cumsum(rng.normal(0, jig, n)); p = np.c_[o[0]+np.r_[0, np.cumsum(np.cos(an[1:]))]*L/(n-1), o[1]+np.r_[0, np.cumsum(np.sin(an[1:]))]*L/(n-1), z+np.linspace(0, dz, n)]; return p, an
UP = math.pi/2; BROWN = (.105, .080, .050); GTWIG = (.12, .16, .05)
def branchlet(sides, step, L, w, cols, shape, out=(.55, 1.15), reach=.38, spread=(.55, 1.0), fresh=((.20, .31, .045), .3), whorl=0, droop=.22, tilt=(-.55, .12), main=.80, twig=(.0085, .0032), bare=.10, roll=.42, x0=.5):
    """A woody twig from the lower edge upwards with side twigs left and right. Leaves alternate along the twigs and crowd at their ends; whorl > 0: only
    a star of that many leaves at every end, as on mango trees."""
    p, an = path((x0, -.002), UP+rng.normal(0, .06), main, 15, rng.normal(0, .25), .035, .05, .05); stem(p, *twig, BROWN); todo = [(p, an, 1., 1.)]
    for i in range(sides):
        t = .16+.74*(i+.5*rng.random())/sides; k = int(t*14); s = 1 if i % 2 else -1; l = reach*(1-.45*t)*rng.uniform(.8, 1.15); q, qa = path(p[k], an[k]+s*rng.uniform(*spread), l, 9, -s*rng.uniform(.0, .45), .05, .04+rng.uniform(0, .10), rng.uniform(-.02, .08)); stem(q, twig[0]*.55, twig[1]*.8, BROWN); todo.append((q, qa, .92, l))
    rng.shuffle(todo)
    for q, qa, k_, l in todo:
        tone = g(cols); end = q[-1]
        if not whorl:
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; at = np.arange(d[-1]*bare+(0 if len(q) < 12 else .12), d[-1]+1e-6, step)
            for j, u in enumerate(at):
                pos = np.array([np.interp(u, d, q[:, c]) for c in range(3)]); a = np.interp(u, d, qa); s = 1 if j % 2 else -1; new = u > d[-1]-step*2.5 and rng.random() < fresh[1]; ln = rng.uniform(*L)*(1-.30*max(0, u/d[-1]-.75)/.25)
                leaf(pos[:2], a+s*rng.uniform(*out), ln, rng.uniform(*w), np.array(fresh[0])*rng.uniform(.7, 1.05) if new else tone*rng.uniform(.62, 1.34), rng.uniform(*tilt), rng.normal(0, roll), shape, z=pos[2]+rng.uniform(.0, .09), droop=droop*rng.uniform(.5, 1.6), back=.75 if rng.random() < .10 else 0)
        n = whorl if whorl else 3
        for j in range(n):
            a = qa[-1]+(j-(n-1)/2)*(2*math.pi*.86/n if whorl else .55)+rng.normal(0, .14); lay = j % 2; leaf(end[:2], a, rng.uniform(*L)*(1. if not whorl else 1-.12*lay), rng.uniform(*w), np.array(fresh[0])*rng.uniform(.6, .95) if rng.random() < fresh[1]*(.5 if whorl else 1) else tone*rng.uniform(.74, 1.24), rng.uniform(*tilt), rng.normal(0, roll), shape, z=end[2]+.03+.05*lay+rng.uniform(0, .03), droop=droop*rng.uniform(.6, 1.6), back=.7 if rng.random() < .10 else 0)
def bakul(new=.30, n=7): branchlet(n, .070, (.140, .200), (.42, .54), ((.026, .072, .012), (.088, .168, .028)), 'ovate', fresh=((.19, .30, .045), new), reach=.40)
def mango(): branchlet(int(rng.integers(6, 8)), .05, (.185, .285), (.21, .29), ((.022, .060, .012), (.074, .142, .024)), 'mango', whorl=int(rng.integers(8, 11)), reach=.36, spread=(.6, 1.15), fresh=((.21, .23, .055), .22), droop=.40, main=.70)
def ficus(): branchlet(10, .036, (.075, .118), (.46, .60), ((.030, .085, .013), (.11, .21, .032)), 'ellip', fresh=((.24, .37, .05), .55), reach=.40, spread=(.5, 1.05), out=(.6, 1.2))
def feather(pairs=13, seed=0):
    """A twice feathered leaf, as on flame trees: a thin axis, pairs of side axes, each with two rows of leaflets a few millimetres long. Drawn twice as wide as it is."""
    cols = ((.040, .112, .013), (.112, .225, .030)); p, an = path((.5, -.002), UP, .93, 26, rng.normal(0, .10), .012, .03, .03); stem(p, .006, .0022, (.13, .17, .055)); base = g(cols)
    for i in range(pairs):
        t = .13+.85*(i+.5)/pairs; k = int(t*25)
        for s in (-1, 1):
            l = .238*math.sin(math.pi*min(1, .20+.74*t))**.75*rng.uniform(.88, 1.08); a = an[k]-s*(1.18-.55*t)+rng.normal(0, .05); m = max(7, int(l/.0125)); q, qa = path(p[k], a, l, m, s*rng.uniform(-.10, .28), .008, .03, rng.uniform(-.02, .04)); q[:, 0] = p[k][0]+(q[:, 0]-p[k][0])*1.9; stem(q, .0030, .0014, (.12, .17, .05)); b = base*rng.uniform(.82, 1.18)
            for j in range(1, m):
                f = j/m
                for s_ in (-1, 1): ll = .0300*math.sin(math.pi*min(1, .22+.70*f))**.6; aa = math.atan2(math.sin(qa[j]), 1.9*math.cos(qa[j])); leaf(q[j][:2], aa+s_*rng.uniform(1.0, 1.32), ll*1.18, .50, b*rng.uniform(.78, 1.25), rng.uniform(-.35, .15), rng.normal(0, .35), 'ellip', z=q[j][2]+.004, rib=1.12, droop=.1)
def bamboo(n=11):
    """End of a bamboo branch: thin green side twigs, each with a fan of long pointed leaves."""
    cols = ((.050, .125, .016), (.155, .260, .042)); p, an = path((.5, -.002), UP+rng.normal(0, .05), .76, 14, rng.normal(0, .3), .03, .04, .04); stem(p, .0060, .0022, GTWIG); ends = [(p[-1], an[-1], 1.)]
    for i in range(n):
        t = .08+.86*(i+.4*rng.random())/n; k = int(t*13); s = 1 if i % 2 else -1; q, qa = path(p[k], an[k]+s*rng.uniform(.45, .95), rng.uniform(.12, .30)*(1-.35*t), 6, -s*rng.uniform(0, .4), .05, .03+rng.uniform(0, .10), .02); stem(q, .0028, .0015, GTWIG); ends.append((q[-1], qa[-1], .95)); ends.append((q[3], qa[3]+s*.5, .8))
    rng.shuffle(ends)
    for e, a, k in ends:
        m = int(rng.integers(5, 9)); b = g(cols)
        for j in range(m): leaf(e[:2], a+(j-(m-1)/2)*rng.uniform(.24, .36)+rng.normal(0, .07), rng.uniform(.17, .275)*k*(1-.25*abs(j-(m-1)/2)/m), rng.uniform(.105, .135), b*rng.uniform(.70, 1.32) if rng.random() > .04 else (.33, .29, .11), rng.uniform(-.5, .15), rng.normal(0, .55), 'lance', z=e[2]+rng.uniform(.0, .09), droop=rng.uniform(.05, .45), rib=1.2)
def palmrow():
    """One side of a palm leaf: the axis runs along the lower edge, leaflets stand side by side and lean towards the tip (to the right). Repeats left to right."""
    global FIT
    FIT = False; m = 18; cols = ((.036, .092, .014), (.110, .185, .030))
    for j in range(m):
        x = (j+.5)/m+rng.normal(0, .005); a = UP-rng.uniform(.34, .52); L = rng.uniform(.90, 1.0)*.98/math.sin(a); c = g(cols); z = rng.uniform(0, .08); r = rng.normal(0, .55); w = rng.uniform(.044, .060); dr = rng.uniform(.0, .12)
        for k in (-1, 0, 1):
            if -.9 < x+k < 1.06: leaf((x+k, .0), a, L, w, c, 0, r, 'strap', z=z, droop=dr, rib=1.35, fold=.5, wave=.0)
    FIT = True
def palmtip():
    """The end of a palm leaf with leaflets on both sides that grow shorter towards the point. Drawn twice as wide as it is."""
    cols = ((.040, .100, .015), (.115, .195, .031)); p, an = path((.5, -.002), UP, .80, 24, 0, .006, .02, 0); stem(p, .011, .003, (.24, .25, .09)); m = 17
    for i in range(m):
        t = (i+.5)/m; k = int(t*23)
        for s in (-1, 1):
            a = UP-s*(1.02-.62*t)+rng.normal(0, .04); L = min(.47/max(.2, math.cos(a)*s), (.985-p[k][1])/max(.12, math.sin(a)), .62)*rng.uniform(.88, .97); leaf(p[k][:2], a, L, .062*(.55/max(L, .3))**.4, g(cols), 0, rng.normal(0, .5), 'strap', z=.02+rng.uniform(0, .06), rib=1.35, fold=.5, droop=.06, wave=0.)
    leaf(p[-1][:2], UP, .16, .16, g(cols), 0, 0, 'strap', z=.05)
def frangi():
    """Half a rosette of frangipani: long leaves with a clear rib that start close together."""
    cols = ((.040, .110, .018), (.120, .220, .036)); n = 9; o = np.arange(n); rng.shuffle(o)
    for q, j in enumerate(o):
        a = UP+(j-(n-1)/2)*.30+rng.normal(0, .04); L = min(rng.uniform(.82, .94), .455/max(.12, abs(math.cos(a))+.14*math.sin(a)), .93/max(.2, math.sin(a)+.14*abs(math.cos(a)))); leaf((.5+.02*math.cos(a), .05+.010*max(0, math.sin(a))), a, L, .30, g(cols), rng.uniform(-.16, .05), rng.normal(0, .30), 'frangi', z=.03+.022*q, rib=2.0, droop=.16, fold=.30, back=.6 if rng.random() < .12 else 0)
def blossom():
    """Frangipani flowers: white, yellow in the middle, five petals, a few buds, on a short green stalk."""
    p, an = path((.5, -.002), UP, .45, 8, .1, .03); stem(p, .012, .009, (.16, .20, .07))
    for i in range(15):
        a = UP+rng.uniform(-1.5, 1.5); r = .40*math.sqrt(rng.random()); c = np.array([.5+r*math.cos(a)*.95, .52+r*math.sin(a)*.95]); R = rng.uniform(.125, .165); t0 = rng.uniform(0, 6.28); z = .05+rng.uniform(0, .2)
        stem(np.array([[*p[-1][:2], .02], [*(p[-1][:2]*.5+c*.5), z*.5], [*c, z]]), .006, .005, (.17, .22, .08))
        for j in range(5): leaf(c, t0+j*1.2566, R, .72, (.80, .78, .70), -.35, .35, 'petal', z=z, rib=1.0, droop=.1); leaf(c, t0+j*1.2566, R*.42, .72, (.78, .50, .035), -.35, .35, 'petal', z=z+.006, rib=1.0, droop=.1)
def cell(i, f, seed, *a, **k):
    global CELL, rng
    CELL = (2*(i % 4), 2*(3-i//4)); rng = np.random.default_rng(seed); f(*a, **k)
cell(0, bakul, 11); cell(1, bakul, 23, n=8); cell(2, bakul, 35, n=6); cell(3, mango, 41); cell(4, mango, 57); cell(5, mango, 63); cell(6, feather, 71); cell(7, feather, 83, pairs=11); cell(8, bamboo, 97); cell(9, bamboo, 101, n=9); cell(10, palmrow, 113); cell(11, palmtip, 127); cell(12, frangi, 131); cell(13, blossom, 149); cell(14, ficus, 151); cell(15, bakul, 163, new=.85)
V, Fc, C = np.concatenate(V), np.concatenate(Fc), np.concatenate(C); print('leaf faces', len(Fc))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def build(name, V, Fc, C):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.ravel().astype(np.int32)); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 4, dtype=np.int32)); me.update()
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].ravel().astype(np.float32)); me.shade_smooth(); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); me.materials.append(m); return ob
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o_ = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .10; ao.samples = 8
mul = N('ShaderNodeVectorMath'); mul.operation = 'SCALE'; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = .9; ge = N('ShaderNodeNewGeometry'); no = N('ShaderNodeVectorMath'); no.operation = 'MULTIPLY_ADD'; no.inputs[1].default_value = (.5, .5, .5); no.inputs[2].default_value = (.5, .5, .5)
nt.links.new(ao.outputs['AO'], pw.inputs[0]); nt.links.new(vc.outputs[0], mul.inputs[0]); nt.links.new(pw.outputs[0], mul.inputs['Scale']); nt.links.new(ge.outputs['Normal'], no.inputs[0]); nt.links.new(em.outputs[0], o_.inputs[0])
build('l', V, Fc, C)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 1; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 0; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
q_ = SIZE//4; sc.render.resolution_x = sc.render.resolution_y = q_; sc.render.use_persistent_data = True
def shot(name, link, view, spp):
    """Tile by tile, because palm leaflets reach over the edge of theirs."""
    sc.view_settings.view_transform = view; nt.links.new(link, em.inputs[0]); sc.cycles.samples = spp; A = np.zeros((SIZE, SIZE, 4), np.float32); t = os.path.join(out, '_tile.png')
    for i in range(16):
        co.location = (2*(i % 4)+.5, 2*(3-i//4)+.5, 5); sc.render.filepath = t; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(t); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; b = np.empty(q_*q_*4, np.float32); im.pixels.foreach_get(b); bpy.data.images.remove(im); x, y = (i % 4)*q_, (3-i//4)*q_; A[y:y+q_, x:x+q_] = b.reshape(q_, q_, 4)
    im = bpy.data.images.new(name, SIZE, SIZE, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(A.ravel()); im.filepath_raw = os.path.join(out, name); im.file_format = 'PNG'; im.save(); os.remove(t)
shot('tree_color.png', mul.outputs[0], 'Standard', 24); shot('tree_normal.png', no.outputs[0], 'Raw', 8)
