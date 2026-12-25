"""Leaf texture sheet (4x4 tiles), modelled leaf by leaf and rendered straight down: colour+alpha and surface direction.
Run: blender -b --factory-startup -P leaf_atlas.py -- outdir"""
import bpy, numpy as np, sys, os, math
out = sys.argv[sys.argv.index('--')+1]; rng = np.random.default_rng(21); V, Fc, C = [], [], []; n0 = 0
def leaf(o, ang, L, w, col, tilt=0., roll=0., shape='ovate', fold=.25, droop=.25, z=0.):
    """A folded, drooping leaf made of a small grid."""
    global n0
    t = np.linspace(0, 1, 9); prof = dict(ovate=np.sin(np.pi*t**.62)**.9, ellip=np.sin(np.pi*t)**.75, lance=np.sin(np.pi*t**.75)**1.1, heart=np.where(t < .12, .72+t*2.3, np.cos((t-.12)/.88*np.pi/2)**.8), petal=np.sin(np.pi*t**1.4)**.6)[shape]*w*L/2
    P = []
    for s in (-1, -.5, 0, .5, 1): P.append(np.stack([t*L, s*prof, -droop*L*t**2+abs(s)*prof*fold+.012*np.sin(t*17+s*3)*L], -1))
    P = np.stack(P, 1).reshape(-1, 3); ca, sa = math.cos(tilt), math.sin(tilt); cr, sr = math.cos(roll), math.sin(roll)
    P = P@np.array([[1, 0, 0], [0, cr, sr], [0, -sr, cr]])@np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); c, s = math.cos(ang), math.sin(ang); P = P@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+[o[0], o[1], z]
    k = len(P); i = np.array([(r*5+q, r*5+q+1, r*5+q+6, r*5+q+5) for r in range(8) for q in range(4)]); shade = np.repeat(np.linspace(.82, 1.12, 9), 5)*np.tile([1.05, 1, .86, 1, 1.05], 9)
    V.append(P); Fc.append(i+n0); C.append(np.clip(np.asarray(col)[None]*shade[:, None], 0, 1)); n0 += k
def stem(pts, r, col):
    global n0
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9; s = np.c_[-d[:, 1], d[:, 0], np.zeros(len(p))]*r; q = np.stack([p-s, p+[0, 0, r*.6], p+s], 1).reshape(-1, 3); m = len(p)
    V.append(q); Fc.append(np.array([(a*3+b, a*3+b+1, a*3+b+4, a*3+b+3) for a in range(m-1) for b in range(2)])+n0); C.append(np.tile(col, (len(q), 1))); n0 += len(q)
mix = lambda a, b, t: np.array(a)*(1-t)+np.array(b)*t
def g(a, b, dark=.0): c = mix(a, b, rng.random()); return c*rng.uniform(.78-dark, 1.18)
inside = lambda x, y, m=.44: x*x+y*y < m*m
def tile(i, f): cx, cy = i % 4+.5, 3-i//4+.5; f(cx, cy)
VINE = ((.040, .115, .016), (.125, .245, .034)); FRESH = (.27, .40, .055); SHR = ((.030, .095, .016), (.11, .23, .035)); TRE = ((.030, .080, .014), (.105, .195, .032))
def vine(cx, cy):
    """A patch of creeper from the front: heart-shaped leaves that lap over each other like shingles, darker ones behind, a few fresh
    yellow-green ones on top, thin shoots trailing at the foot. Round at the corners, so cards never read as squares."""
    for n, z, k in ((62, 0., .42), (58, .09, .74), (46, .18, 1.)):
        for _ in range(n):
            u, v = rng.uniform(-1, 1, 2)
            if abs(u)**2.6+abs(v)**2.6 > rng.uniform(.62, 1.): continue
            c = np.array(FRESH)*rng.uniform(.8, 1.1) if k == 1. and rng.random() < .16 else g(*VINE)*k
            leaf((cx+u*.37, cy+.11+v*.35), -math.pi/2+rng.normal(0, .55), rng.uniform(.13, .215)*(1-.25*(v < -.6)), rng.uniform(.78, .98), c, rng.uniform(-.55, .10), rng.normal(0, .42), 'heart', z=z+rng.uniform(0, .07))
    for x in rng.uniform(-.26, .26, 4):
        y = np.linspace(-.22, rng.uniform(-.47, -.36), 6); p = np.c_[cx+x+np.cumsum(rng.normal(0, .008, 6)), cy+y, np.full(6, .02)]; stem(p, .004, (.10, .085, .04)); [leaf(q[:2], -math.pi/2+s*rng.uniform(.4, 1.1), rng.uniform(.05, .085), .85, g(*VINE), -.2, 0, 'heart', z=.05) for q in p[1:-1] for s in (-1, 1)]
def shrub(cx, cy):
    """Garden shrub from above: many small rosettes in layers, the lower ones in shade, a few fresh ones on top."""
    for n, z0, k in ((30, 0., .50), (28, .12, .78), (22, .24, 1.)):
        for _ in range(n):
            r, a = .365*math.sqrt(rng.random()), rng.uniform(0, 6.28); o = (cx+r*math.cos(a), cy+r*math.sin(a)); m = rng.integers(5, 9); z = z0+rng.uniform(0, .08); base = np.array(FRESH)*.8 if k == 1. and rng.random() < .15 else g(*SHR)*k; s_ = rng.uniform(.75, 1.2)
            for j in range(m): leaf(o, j*2*math.pi/m+rng.uniform(-.4, .4), rng.uniform(.060, .100)*s_, rng.uniform(.34, .50), base*rng.uniform(.75, 1.3), rng.uniform(-.8, .05), rng.normal(0, .35), 'ellip', z=z)
def flower(cx, cy):
    """Leaves with heads of small blossoms standing on them; the heads sit apart, most of the bush stays green."""
    for n, z, k in ((120, 0., .55), (110, .10, 1.)):
        for _ in range(n): r, a = .40*math.sqrt(rng.random()), rng.uniform(0, 6.28); leaf((cx+r*math.cos(a), cy+r*math.sin(a)), rng.uniform(0, 6.28), rng.uniform(.070, .110), .56, g(*SHR)*k, rng.uniform(-.7, .2), rng.normal(0, .3), 'ovate', z=z+rng.uniform(0, .05))
    pal = [(.60, .035, .05), (.70, .17, .03), (.62, .06, .18), (.74, .32, .04)]; pc = np.array(pal[rng.integers(4)])
    for _ in range(9):
        r, a = .34*math.sqrt(rng.random()), rng.uniform(0, 6.28); h = (cx+r*math.cos(a), cy+r*math.sin(a)); R = rng.uniform(.030, .055); c0 = pc*rng.uniform(.8, 1.15)
        for _ in range(rng.integers(7, 14)):
            r, a = R*math.sqrt(rng.random()), rng.uniform(0, 6.28); o = (h[0]+r*math.cos(a), h[1]+r*math.sin(a)); c = c0*rng.uniform(.75, 1.2); t0 = rng.uniform(0, 1.5)
            for j in range(4): leaf(o, t0+j*math.pi/2, rng.uniform(.020, .030), .85, c, -.4, 0, 'petal', z=.26+.05*(1-r/R))
def hang(cx, cy):
    for k in range(9):
        x = -.42+k*.105+rng.uniform(-.03, .03); e = rng.uniform(-.44, .08); y = np.linspace(.47, e, 22); p = np.c_[cx+x+.02*np.sin(y*9+k), cy+y, np.full(22, rng.uniform(0, .1))]; stem(p, .0042, (.16, .13, .05))
        for q in p[1:]:
            for s in (0, math.pi):
                if rng.random() < .72: leaf(q[:2], s-.55*(1 if s == 0 else -1)+rng.normal(0, .35), rng.uniform(.05, .095), .6, g((.11, .20, .025), (.36, .44, .06)), rng.uniform(-.6, .2), 0, 'ovate', z=.02)
def spray(cx, cy, L, w, cols, reach=(.24, .36), spread=(.45, 1.05), out=(.5, 1.25), shape='ellip', step=.030, side=9, back=70, drop=(-.8, .25)):
    """The end of a branch: a crooked twig with side twigs left and right, leaves along all of them, darker leaves behind, fresh ones at the tips.
    Every spray grows in another direction and has a ragged outline, so no star or clover shows when many of them make a crown."""
    fits = lambda q, a, l: abs(q[0]+math.cos(a)*l-cx) < .482 and abs(q[1]+math.sin(a)*l-cy) < .482 and abs(q[0]-cx) < .47 and abs(q[1]-cy) < .47
    def put(q, a, l, c, z):
        if fits(q, a, l): leaf(q[:2], a, l, rng.uniform(*w), c, rng.uniform(*drop), rng.normal(0, .45), shape, z=z)
    def twig(o, a, l, r, z):
        n = max(4, int(l/step)); an = a+np.cumsum(rng.normal(0, .085, n)); p = np.c_[o[0]+np.cumsum(np.cos(an))*l/n, o[1]+np.cumsum(np.sin(an))*l/n, np.full(n, z)]; p = np.r_[[[o[0], o[1], z]], p]; stem(p, r, (.085, .062, .038)); return p, np.r_[a, an]
    for _ in range(back): r, a = .31*math.sqrt(rng.random()), rng.uniform(0, 6.28); put((cx+r*math.cos(a), cy+r*math.sin(a)), rng.uniform(0, 6.28), rng.uniform(*L), g(*cols)*.50, rng.uniform(0, .05))
    a0 = rng.uniform(0, 6.28); p, an = twig((cx-.41*math.cos(a0), cy-.41*math.sin(a0)), a0, .74, .0065, .10); todo = [(p, an, 1.)]; ks = np.linspace(1, len(p)-3, side).astype(int)
    for i, k in enumerate(ks):
        s = 1 if i % 2 else -1; t = i/max(1, side-1); q, qa = twig(p[k], an[k]+s*rng.uniform(*spread), rng.uniform(*reach)*(1-.50*t), .0038, rng.uniform(.08, .20)); todo.append((q, qa, 1.))
        if len(q) > 6 and rng.random() < .7: todo.append((*twig(q[len(q)//2], qa[len(q)//2]-s*rng.uniform(.5, 1.), .10, .003, rng.uniform(.10, .22)), 1.))
    for q, qa, _ in todo:
        b = g(*cols)
        for i in range(1, len(q)):
            tip = i >= len(q)-2 and rng.random() < .30
            for s in (-1, 1):
                c = np.array(FRESH)*rng.uniform(.65, .95) if tip else b*rng.uniform(.68, 1.30); put(q[i], qa[i]+s*rng.uniform(*out), rng.uniform(*L), c, q[i][2]+rng.uniform(0, .10))
        put(q[-1], qa[-1], L[1], b, q[-1][2]+.05)
def tree(cx, cy): spray(cx, cy, (.058, .096), (.42, .58), TRE, reach=(.27, .40), step=.026, side=12, back=130)
def lily(cx, cy):
    for ring, (m, L, z) in enumerate(((9, .40, 0), (8, .32, .1), (6, .22, .2))):
        for j in range(m): leaf((cx, cy), j*2*math.pi/m+ring*.4, L, .36, mix((.92, .80, .86), (.96, .93, .95), rng.random()), .15+ring*.3, 0, 'petal', z=z)
    for j in range(14): leaf((cx, cy), j*.45, .09, .3, (.85, .62, .08), .6, 0, 'lance', z=.3)
def feather(cx, cy):
    """Twig with double-feathered leaves, as on flame trees and rain trees: fronds of different length, bent, some half hidden."""
    a0 = rng.uniform(0, 6.28); u = np.array([math.cos(a0), math.sin(a0)]); o = np.array([cx, cy])-u*.40; ax = np.array([o+u*t for t in np.linspace(0, .66, 9)]); stem(np.c_[ax, np.full(9, .02)], .006, (.09, .075, .04))
    for k in range(24):
        f_ = k/23; s = 1 if k % 2 else -1; at = o+u*(.64*f_**.9); a = a0+s*rng.uniform(.40, 1.45)*(1-.45*f_); Lr = rng.uniform(.30, .46)*(1-.25*f_); m = 20; an = a+np.linspace(0, rng.uniform(-.55, .55), m); p = np.c_[at[0]+np.cumsum(np.cos(an))*Lr/m, at[1]+np.cumsum(np.sin(an))*Lr/m, np.full(m, rng.uniform(.03, .22))]; stem(p, .0026, (.11, .15, .04)); b = g((.040, .105, .013), (.125, .235, .032))*(.55 if k % 4 == 0 else 1.)
        for i, q in enumerate(p):
            l = .066*math.sin(math.pi*(.14+.80*i/m))
            for s_ in (-1, 1):
                w_ = an[i]+s_*1.12
                if abs(q[0]+math.cos(w_)*l-cx) < .482 and abs(q[1]+math.sin(w_)*l-cy) < .482: leaf(q[:2], w_, l, .34, b*rng.uniform(.82, 1.2), rng.uniform(-.35, .1), rng.normal(0, .25), 'ellip', z=float(q[2]))
def palm(cx, cy):
    y = np.linspace(-.49, .49, 46); p = np.c_[np.full(46, cx), cy+y, np.zeros(46)]; stem(p, .011, (.24, .26, .08)); b = np.array((.075, .16, .025))
    for i, q in enumerate(p[2:]):
        u = i/44; L = .47*math.sin(math.pi*min(1, .22+.80*u))**.7+.03
        for s in (-1, 1): leaf(q[:2], math.pi/2-s*(1.18-.62*u)+rng.normal(0, .04), L*rng.uniform(.9, 1.05), .085, b*rng.uniform(.75, 1.5), -.1, rng.normal(0, .3), 'lance', droop=.18, z=0)
def bamboo(cx, cy): spray(cx, cy, (.105, .180), (.13, .18), ((.065, .150, .022), (.20, .31, .055)), reach=(.18, .30), spread=(.35, .85), out=(.15, .65), shape='lance', step=.036, side=11, back=60, drop=(-.5, .1))
for i, f in enumerate((vine, vine, vine, shrub, shrub, shrub, tree, tree, tree, flower, flower, hang, hang, feather, palm, bamboo)): tile(i, f)   # lily petals are drawn as flower-white in the viewer
V, Fc, C = np.concatenate(V), np.concatenate(Fc), np.concatenate(C); print('leaf faces', len(Fc))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('l'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.ravel().astype(np.int32)); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 4, dtype=np.int32)); me.update()
a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].ravel().astype(np.float32)); me.shade_smooth(); ob = bpy.data.objects.new('l', me); sc.collection.objects.link(ob)
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o_ = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .16; ao.samples = 8
mul = N('ShaderNodeVectorMath'); mul.operation = 'SCALE'; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = .8; ge = N('ShaderNodeNewGeometry'); no = N('ShaderNodeVectorMath'); no.operation = 'MULTIPLY_ADD'; no.inputs[1].default_value = (.5, .5, .5); no.inputs[2].default_value = (.5, .5, .5)
nt.links.new(ao.outputs['AO'], pw.inputs[0]); nt.links.new(vc.outputs[0], mul.inputs[0]); nt.links.new(pw.outputs[0], mul.inputs['Scale']); nt.links.new(ge.outputs['Normal'], no.inputs[0]); nt.links.new(em.outputs[0], o_.inputs[0]); me.materials.append(m)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 4; co = bpy.data.objects.new('c', cd); co.location = (2, 2, 5); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 0; sc.render.resolution_x = sc.render.resolution_y = 2048; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'
nt.links.new(mul.outputs[0], em.inputs[0]); sc.render.filepath = os.path.join(out, 'leaf_color.png'); bpy.ops.render.render(write_still=True)
sc.view_settings.view_transform = 'Raw'; nt.links.new(no.outputs[0], em.inputs[0]); sc.cycles.samples = 8; sc.render.filepath = os.path.join(out, 'leaf_normal.png'); bpy.ops.render.render(write_still=True)
