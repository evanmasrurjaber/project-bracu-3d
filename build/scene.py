"""Loads the generated geometry into Blender. Used for test renders, light baking and final stills.
Test render:  blender -b --factory-startup -P scene.py -- --cam front --w 1000 --spp 24 --out file.jpg [--light day|low] [--nocity]"""
import bpy, sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..'); sys.path.insert(0, HERE); sys.path.insert(0, R+'/.tools/pylib')
import numpy as np
COL = dict(doorred=(.22, .036, .028), findark=(.075, .034, .027), hallred=(.13, .024, .020), doordark=(.075, .038, .028), railing=(.30, .29, .28), signblue=(.02, .10, .42), hallfloor=(.31, .30, .29), hallceil=(.24, .22, .195), hallwall=(.42, .40, .38), plaster=(.56, .545, .52), slats=(.40, .365, .33), stairband=(.46, .43, .40), chairs=(.80, .42, .04), courtcon=(.46, .445, .415), courtfloor=(.43, .38, .33), wetdeck=(.055, .058, .06), pipeyellow=(.62, .36, .03), stackred=(.30, .05, .035), towergrey=(.30, .295, .28), tankblack=(.02, .02, .022), turfstone=(.17, .185, .09), bedpurple=(.10, .04, .045), pipegreen=(.02, .14, .10), promen=(.36, .345, .315), redway=(.30, .165, .13), redband=(.36, .13, .095), blindgrey=(.33, .325, .32), blueglass=(.035, .10, .135), shade=(.27, .28, .30), rampcar=(.40, .385, .35), rampdrive=(.40, .385, .35), slabdrive=(.44, .425, .39), mandala=(.36, .26, .16), tinred=(.17, .035, .028), conpath=(.40, .39, .365), mullion=(.17, .055, .042), pond=(.022, .050, .020), pipe=(.55, .52, .30), annexwall=(.545, .55, .56), bluesheet=(.16, .36, .52), fascia=(.46, .50, .54), acunit=(.55, .55, .54), nameboard=(.03, .05, .22), nameboard2=(.03, .05, .28), steelgrey=(.30, .30, .34), doorgrey=(.36, .37, .39), meshgrey=(.32, .32, .33), meshgreen=(.02, .14, .06), netgreen=(.02, .20, .09), net=(.46, .42, .34), redpaint=(.50, .025, .02), bamboo=(.42, .30, .15), shedwall=(.60, .59, .55), sheetgrey=(.38, .39, .40), sheetwhite=(.70, .71, .72), tinrust=(.24, .115, .07), brickred=(.33, .115, .065), redtile=(.42, .10, .075), log=(.30, .12, .045), greenpost=(.015, .13, .06), signgreen=(.01, .22, .10), slab=(.42, .39, .36), gabion=(.27, .25, .22), poolbed=(.16, .30, .20), zig=(.26, .255, .25), courtred=(.30, .12, .08), grass=(.075, .16, .03), rough=(.11, .125, .045), field=(.10, .15, .045), sand=(.42, .33, .22), leafbright=(.13, .27, .035), leafdark=(.045, .13, .025), stalk=(.10, .16, .04), flowerorange=(.80, .22, .02), flowerwhite=(.80, .80, .74), purpleleaf=(.085, .025, .06), rail=(.42, .36, .32), bench=(.68, .67, .65), louvre=(.36, .29, .27), fin=(.44, .40, .37), finpale=(.52, .50, .51), hedge=(.05, .11, .02), binb=(.03, .12, .45), binr=(.45, .04, .04), wood=(.33, .19, .09), concrete=(.37, .34, .287), soffit=(.60, .585, .53), brick=(.36, .125, .066), jali=(.27, .09, .048), glass=(.03, .04, .045), panel=(.30, .30, .33), frame=(.44, .43, .44), bronze=(.085, .05, .032), steel=(.085, .105, .14), pv=(.012, .022, .055), pvback=(.16, .18, .21), turf=(.055, .17, .018), garden=(.055, .06, .022), paver=(.27, .125, .08), alpana=(.46, .44, .41), plaza=(.36, .345, .32), drive=(.40, .385, .35), chev=(.40, .385, .35), water=(.085, .170, .110), vinefin=(.085, .072, .06), precast=(.52, .49, .47), inner=(.27, .245, .215), ribs=(.40, .37, .37), deck=(.33, .32, .30), track=(.30, .10, .07), pool=(.03, .22, .30), stepy=(.75, .55, .04), stepo=(.70, .22, .03), rust=(.33, .09, .05), lily=(.10, .22, .04), lawnbox=(.08, .23, .03), grate=(.42, .42, .43), void=(.045, .042, .04), white=(.62, .61, .62), hallglass=(.03, .055, .055), pane=(.2, .25, .25), bark=(.16, .125, .09), lamp=(1, .8, .5))
PAPER = dict(pole=.6, paper=.74, tin=.70, far=.74, board=.66, road=.50, mark=.8, lake=.10, court=.56, wall=.74)

def mesh(name, P, F, N=None, uv=None, smooth=False):
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); F = np.asarray(F, np.int32); k = F.shape[1]
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True)
    if uv is not None: u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel())
    if smooth: me.shade_smooth()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def principled(name, col, rough=.75, metal=0., spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; return m
def sheer(name, col, through=.72):
    """Wire mesh and netting: lets most of the light through."""
    m = principled(name, col, .7); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tp = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = through; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tp.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def leafy(name, front, back):
    """Leaves as the light sees them: half of what they do not swallow is thrown back, the other half shines through."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o, d, t, x = (nt.nodes.new('ShaderNode'+k) for k in ('OutputMaterial', 'BsdfDiffuse', 'BsdfTranslucent', 'MixShader'))
    x.inputs[0].default_value = .5; d.inputs[0].default_value = (*front, 1); t.inputs[0].default_value = (*back, 1); K = nt.links.new; K(d.outputs[0], x.inputs[1]); K(t.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def leafmat(sheet='leaf_color.png'):
    m = bpy.data.materials.new('leaf'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(R+'/data/tex/'+sheet); t.extension = 'EXTEND'
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; tp = nt.nodes.new('ShaderNodeBsdfTransparent'); m2 = nt.nodes.new('ShaderNodeMixShader'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .4; b.inputs['Roughness'].default_value = .55
    L = nt.links.new; L(t.outputs[0], b.inputs['Base Color']); L(t.outputs[0], tr.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(t.outputs[1], gt.inputs[0]); L(gt.outputs[0], m2.inputs[0]); L(tp.outputs[0], m2.inputs[1]); L(mx.outputs[0], m2.inputs[2]); L(m2.outputs[0], out.inputs[0]); return m
ROUGH = dict(blueglass=.06, pond=.04, glass=.08, hallglass=.05, water=.04, pool=.03, pv=.16, steel=.45, frame=.4, pane=.05); METAL = dict(frame=.4, steel=.3); OPEN = dict(slats=.35)          # OPEN: how much light a screen of slats lets through

def load(path, white=False, pre=''):
    d = np.load(path); obs = []
    for k in d.files:
        if not k.startswith('F_'): continue
        m = k[2:]; ob = mesh(pre+m, d['P_'+m], d[k], smooth=False); key = m.split('_')[-1]
        if white: v = PAPER.get(key, .72); c = (v, v*.985, v*.955); mat = bpy.data.materials.get('p_'+key) or principled('p_'+key, c, .06 if key == 'lake' else .85, spec=.5 if key == 'lake' else .2)
        elif m.startswith(('mesh', 'net')) or m in OPEN: mat = bpy.data.materials.get(m) or sheer(m, COL.get(m, (.5, .5, .5)), OPEN.get(m, .72))
        else: mat = bpy.data.materials.get(m) or principled(m, COL.get(m, (.5, 0, .5)), ROUGH.get(m, .8), METAL.get(m, 0.))
        ob.data.materials.append(mat); obs.append(ob)
    if white:
        for s in ('wn', 'wf'): ob = mesh(pre+'walls'+s, d['P'+s], d['F'+s]); v = PAPER['wall']; ob.data.materials.append(bpy.data.materials.get('p_wall') or principled('p_wall', (v, v*.985, v*.955), .85, spec=.2)); obs.append(ob)
    return obs
def leafcards():
    import flora
    L = np.concatenate([np.load(R+'/data/campus_leaf.npz')['leaf'], np.load(R+'/data/ground_leaf.npz')['leaf']]); C = flora.cards_from_points(L); m = leafmat(); obs = [cardmesh('greens', C, m)]
    TR = np.concatenate([np.load(R+'/data/campus_leaf.npz')['trees'], np.load(R+'/data/ground_leaf.npz')['trees']]); pro = flora.prototypes(); cc = []; WP, WN, WF = [], [], []; o = 0
    for key, rot, (x, y, z, h) in flora.place(TR):
        ca, sa = math.cos(rot), math.sin(rot); M = np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]])*h; m_ = pro[key]; c = m_['C'].copy()
        for a in (0, 3, 6, 11): c[:, a:a+3] = c[:, a:a+3]@M
        c[:, 11:14] /= h; c[:, :3] += (x, y, z); cc.append(c); p, f = m_['P'], m_['F']; WP.append(p@M+[x, y, z]); WF.append(f+o); o += len(p)
    obs.append(cardmesh('crowns', np.concatenate(cc), leafmat('tree_color.png'))); w = mesh('bark', np.concatenate(WP), np.concatenate(WF)); w.data.materials.append(principled('bark', COL['bark'], .9)); obs.append(w); print('cards', len(C), 'tree cards', sum(map(len, cc)), 'trees', len(TR), flush=True); return obs
def cardmesh(name, C, m):
    c, r, u = C[:, :3], C[:, 3:6], C[:, 6:9]; t = (C[:, 9] % 100).astype(int); n = len(C); P = np.stack([c-r-u, c+r-u, c+r+u, c-r+u], 1).reshape(-1, 3)
    x, y = (t % 4)/4, (3-t//4)/4; e = .004; uv = np.stack([np.c_[x+e, y+e], np.c_[x+.25-e, y+e], np.c_[x+.25-e, y+.25-e], np.c_[x+e, y+.25-e]], 1).reshape(-1, 2)
    ob = mesh(name, P, np.arange(n*4).reshape(-1, 4), uv=uv); ob.data.materials.append(m); return ob

def world(sky=(.55, .68, .95), strength=1., low=(.62, .60, .56)):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == 'BACKGROUND'); tc = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .47; r.color_ramp.elements[0].color = (*low, 1); r.color_ramp.elements[1].position = .75; r.color_ramp.elements[1].color = (*sky, 1)
    m = nt.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; L = nt.links.new; L(tc.outputs['Generated'], s.inputs[0]); L(s.outputs[2], m.inputs[0]); L(m.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength; return w
def sun(az, el, strength=4., col=(1, .93, .82), angle=.6):
    """az: compass degrees in the building frame (0 = +Y, 90 = +X) the light comes FROM."""
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = strength; d.color = col; d.angle = math.radians(angle); o = bpy.data.objects.new('sun', d); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (math.radians(90-el), 0, math.radians(180-az)); return o
def camera(q, W, H):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; y, p, r = q[3:6]; from mathutils import Matrix, Vector
    f = Vector((math.sin(y)*math.cos(p), math.cos(y)*math.cos(p), math.sin(p))); x = Vector((math.cos(y), -math.sin(y), 0)); u = x.cross(f); a = x*math.cos(r)+u*math.sin(r); b = -x*math.sin(r)+u*math.cos(r); M = Matrix((a, b, -f)).transposed().to_4x4(); M.translation = Vector(q[:3]); o.matrix_world = M
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36*q[6]; c.clip_end = 12000
    if len(q) > 8: c.shift_x, c.shift_y = -q[7], q[8]          # cropped photos: the picture centre is off the lens axis
    return o
def look(pos, at, fw): d = np.array(at, float)-pos; return [*pos, math.atan2(d[0], d[1]), math.asin(d[2]/np.linalg.norm(d)), 0, fw]
def device(s):
    """Renders on the graphics card when Cycles finds one, otherwise on the processor. CYCLES_CPU=1 forces the processor."""
    s.cycles.device = 'CPU'; p = bpy.context.preferences.addons['cycles'].preferences
    for t in () if os.environ.get('CYCLES_CPU') else ('OPTIX', 'HIP', 'METAL', 'ONEAPI', 'CUDA'):
        try: p.compute_device_type = t; p.get_devices()
        except Exception: continue
        if not any(d.type == t for d in p.devices): continue
        for d in p.devices: d.use = d.type == t
        s.cycles.device = 'GPU'; break
    print('renders on', s.cycles.device, p.compute_device_type if s.cycles.device == 'GPU' else '', flush=True)
def setup(W, H, spp, view='AgX', lookname='AgX - Medium High Contrast', exposure=0.):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; device(s); s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 10; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = view; s.view_settings.exposure = exposure
    try: s.view_settings.look = lookname
    except Exception: pass
    s.render.use_persistent_data = True

if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:]; arg = lambda k, d=None: A[A.index(k)+1] if k in A else d
    bpy.ops.wm.read_factory_settings(use_empty=True); load(R+'/data/campus.npz'); load(R+'/data/ground.npz')
    if '--nocity' not in A: load(R+'/data/city_mesh.npz', True, 'c_')
    if '--noleaf' not in A: leafcards()
    rc = json.load(open(R+'/data/refcams.json')); rc.update({k: dict(q=v[0], W=v[1], H=v[2]) for k, v in json.load(open(arg('--poses'))).items()} if arg('--poses') else {}); W = int(arg('--w', 1000)); jobs = arg('--cam', 'front').split(','); outs = arg('--out').split(',')
    V = dict(aerial=look((-150, -230, 150), (4, -4, 22), 1.05), aerial2=look((205, -185, 135), (6, -4, 24), 1.05), plaza=look((13.5, -92, 3.2), (24, -30, 24), .62), garden=look((-20, 128, 34), (4, 30, 22), .75), gate=look((132, -74, 5.0), (70, -66, 11), .7), top=look((0, -4, 420), (0.01, -3.9, 0), 1.2), under=look((-46, -3, 1.7), (10, -6, 4.5), .6), roof=look((-75, -10, 82), (20, 12, 50), .8))
    light = arg('--light', 'low')
    if light == 'day': world(); sun(float(arg('--az', 235)), float(arg('--el', 38)), 4.2)
    else: world((.42, .52, .66), .62, (.60, .57, .52)); sun(float(arg('--az', 248)), float(arg('--el', 24)), 5.2, (1, .84, .64), .8)
    for j, o in zip(jobs, outs):
        if j in rc: q = rc[j]['q']; H = round(W*rc[j]['H']/rc[j]['W'])
        else: q = V[j]; H = round(W*(9/16 if j != 'plaza' else 1))
        setup(W, H, int(arg('--spp', 24)), exposure=float(arg('--ev', 0))); camera(q, W, H); s = bpy.context.scene; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.render.filepath = o; bpy.ops.render.render(write_still=True); print('RENDERED', j, o, flush=True)
