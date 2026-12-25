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
VINE = ((.085, .20, .022), (.26, .40, .055)); SHR = ((.030, .095, .016), (.11, .23, .035)); TRE = ((.035, .10, .015), (.13, .25, .035))
def vine(cx, cy):
    """A hanging strand: dense in the middle, ragged at the sides, thinning out at the tip, so cards never read as squares."""
    for k in range(6):
        x = float(np.clip(rng.normal(0, .115), -.24, .24)); e = rng.uniform(-.45, -.05) if k else -.46; y = np.linspace(.47-abs(x)*.5, e, int(26*(.47-e)/.93)+4); p = np.c_[cx+x+np.cumsum(rng.normal(0, .010, len(y))), cy+y, np.full(len(y), -.05)]; stem(p, .005, (.10, .085, .04))
        for m, q in enumerate(p):
            f = 1-.45*(m/len(p))
            for s in (-1, 1):
                if rng.random() < .80: leaf(q[:2], rng.uniform(-1.0, 1.0)+(0 if s > 0 else math.pi)-s*.75, rng.uniform(.085, .150)*f, rng.uniform(.72, .9), g(*VINE), rng.uniform(-.75, .3), rng.normal(0, .5), 'heart', z=rng.uniform(0, .13))
def shrub(cx, cy):
    for _ in range(24):
        r, a = .335*math.sqrt(rng.random()), rng.uniform(0, 6.28); o = (cx+r*math.cos(a), cy+r*math.sin(a)); m = rng.integers(6, 10); z = rng.uniform(0, .25); base = g(*SHR)
        for j in range(m): leaf(o, j*2*math.pi/m+rng.uniform(-.3, .3), rng.uniform(.085, .155), rng.uniform(.3, .46), base*rng.uniform(.75, 1.3), rng.uniform(-.75, -.05), rng.normal(0, .3), 'ellip', z=z)
def flower(cx, cy):
    for _ in range(46):
        r, a = .42*math.sqrt(rng.random()), rng.uniform(0, 6.28); leaf((cx+r*math.cos(a), cy+r*math.sin(a)), rng.uniform(0, 6.28), rng.uniform(.09, .15), .62, g(*SHR), rng.uniform(-.7, .2), 0, 'ovate')
    pal = [(.62, .035, .06), (.78, .16, .02), (.72, .07, .22), (.80, .33, .03)]; pc = pal[rng.integers(4)]
    for _ in range(40):
        r, a = .38*math.sqrt(rng.random()), rng.uniform(0, 6.28); o = (cx+r*math.cos(a), cy+r*math.sin(a)); c = np.array(pal[rng.integers(4)] if rng.random() < .3 else pc)*rng.uniform(.8, 1.15)
        for j in range(4): leaf(o, j*math.pi/2+rng.uniform(-.3, .3), rng.uniform(.045, .07), .85, c, -.5, 0, 'petal', z=.2+rng.uniform(0, .08))
def hang(cx, cy):
    for k in range(9):
        x = -.42+k*.105+rng.uniform(-.03, .03); e = rng.uniform(-.44, .08); y = np.linspace(.47, e, 22); p = np.c_[cx+x+.02*np.sin(y*9+k), cy+y, np.full(22, rng.uniform(0, .1))]; stem(p, .0042, (.16, .13, .05))
        for q in p[1:]:
            for s in (0, math.pi):
                if rng.random() < .72: leaf(q[:2], s-.55*(1 if s == 0 else -1)+rng.normal(0, .35), rng.uniform(.05, .095), .6, g((.11, .20, .025), (.36, .44, .06)), rng.uniform(-.6, .2), 0, 'ovate', z=.02)
def tree(cx, cy):
    for k in range(9):
        a = k*2*math.pi/9+rng.uniform(-.25, .25); m = 8; p = np.array([(cx+math.cos(a)*r+rng.normal(0, .006), cy+math.sin(a)*r+rng.normal(0, .006), .03) for r in np.linspace(.02, .37*rng.uniform(.75, 1.05), m)]); stem(p, .006, (.09, .065, .04)); b = g(*TRE)
        for q in p[1:]:
            for s in (-1, 1):
                for _ in range(2): leaf(q[:2], a+s*rng.uniform(.35, 1.2), rng.uniform(.085, .14), rng.uniform(.42, .58), b*rng.uniform(.7, 1.35), rng.uniform(-.7, .2), rng.normal(0, .4), 'ellip', z=rng.uniform(.0, .22))
def lily(cx, cy):
    for ring, (m, L, z) in enumerate(((9, .40, 0), (8, .32, .1), (6, .22, .2))):
        for j in range(m): leaf((cx, cy), j*2*math.pi/m+ring*.4, L, .36, mix((.92, .80, .86), (.96, .93, .95), rng.random()), .15+ring*.3, 0, 'petal', z=z)
    for j in range(14): leaf((cx, cy), j*.45, .09, .3, (.85, .62, .08), .6, 0, 'lance', z=.3)
def feather(cx, cy):
    for k in range(8):
        a = k*2*math.pi/8+rng.uniform(-.2, .2); Lr = rng.uniform(.36, .44); r = np.linspace(.03, Lr, 18); p = np.c_[cx+np.cos(a)*r, cy+np.sin(a)*r, .04-.1*(r/Lr)**2]; stem(p, .003, (.12, .16, .04)); b = g((.05, .14, .015), (.17, .32, .04))
        for i, q in enumerate(p):
            for s in (-1, 1): leaf(q[:2], a+s*1.15, .115*math.sin(math.pi*(.12+.8*i/18)), .30, b*rng.uniform(.85, 1.2), -.12, 0, 'ellip', z=float(q[2]))
def palm(cx, cy):
    y = np.linspace(-.49, .49, 46); p = np.c_[np.full(46, cx), cy+y, np.zeros(46)]; stem(p, .011, (.24, .26, .08)); b = np.array((.075, .16, .025))
    for i, q in enumerate(p[2:]):
        u = i/44; L = .47*math.sin(math.pi*min(1, .22+.80*u))**.7+.03
        for s in (-1, 1): leaf(q[:2], math.pi/2-s*(1.18-.62*u)+rng.normal(0, .04), L*rng.uniform(.9, 1.05), .085, b*rng.uniform(.75, 1.5), -.1, rng.normal(0, .3), 'lance', droop=.18, z=0)
def bamboo(cx, cy):
    for k in range(7):
        a = rng.uniform(0, 6.28); m = 9; p = np.array([(cx+math.cos(a)*r, cy+math.sin(a)*r, .02) for r in np.linspace(.0, .36, m)]); stem(p, .0045, (.22, .27, .07))
        for q in p[1:]:
            for s in (-1, 1): leaf(q[:2], a+s*rng.uniform(.25, .8), rng.uniform(.14, .24), .17, g((.08, .19, .025), (.27, .40, .07)), rng.uniform(-.5, .1), rng.normal(0, .3), 'lance', z=rng.uniform(0, .12))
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
