"""Light bake with Cycles. For every vertex and every leaf card: sky light + all bounced light, without the direct sun
(the viewer adds the sun itself, with sharp shadows). At night everything is baked, lamps included.
blender -b --factory-startup -P bake.py -- [--spp 96] [--only afternoon] [--test] [--nomaps]     --nomaps: corners only, for a quick look"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
import time; T0 = time.time(); A = sys.argv[sys.argv.index('--')+1:]; arg = lambda k, d=None: A[A.index(k)+1] if k in A else d
SPP = int(arg('--spp', 96)); TEST = '--test' in A; say = lambda *a: print('BAKE %6.1fs' % (time.time()-T0), *a, flush=True)
LIGHT = json.load(open(HERE+'/light.json'))['presets']; os.makedirs(R+'/data/bake', exist_ok=True)

def inward(P, F):
    """Small step from each corner towards the middle of its faces, so corners touching other walls are not black."""
    c = P[F].mean(1); s = np.zeros_like(P); n = np.zeros(len(P), np.float32)
    for k in range(3): np.add.at(s, F[:, k], c); np.add.at(n, F[:, k], 1)
    d = s/np.maximum(n, 1)[:, None]-P; l = np.linalg.norm(d, axis=1, keepdims=True)+1e-9; return d/l*np.minimum(.09, l*.3)
def gather():
    PS, NS, idx = [], [], {}; o = 0
    for tag, path in (('campus', 'campus.npz'), ('ground', 'ground.npz'), ('city', 'city_mesh.npz')):
        d = np.load(R+'/data/'+path)
        for k in d.files:
            if not k.startswith('F_') or k in ('F_poolbed', 'F_pipe') or (tag == 'city' and not k.startswith('F_n_')): continue          # what lies under water is drawn by the water itself
            p, n, f = d['P_'+k[2:]], d['N_'+k[2:]], d[k]; PS.append(p+inward(p, f)+n*.02); NS.append(n); idx[tag+'/'+k[2:]] = (o, len(p)); o += len(p)
        if tag == 'city': p, n, f = d['Pwn'], d['Nwn'], d['Fwn']; PS.append(p+inward(p, f)+n*.02); NS.append(n); idx['city/walls'] = (o, len(p)); o += len(p)
    c = np.load(R+'/data/cards.npz')
    for k in ('greens', 'crowns'): q = c[k]; n = q[:, 11:14]; n = n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-9); PS.append(q[:, :3]+n*.12); NS.append(n); idx['cards/'+k] = (o, len(q)); o += len(q)
    return np.concatenate(PS).astype(np.float32), np.concatenate(NS).astype(np.float32), idx
def trapped(P, N, reach=.16):
    """True where something stands closer than `reach` in front of a sample. Those corners are filled from their neighbours later."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); V, F, o = [], [], 0
    for ob in bpy.context.scene.collection.objects:
        if ob.type != 'MESH' or ob.name.startswith(('c_', 'greens', 'crowns', 'bark', 'receiver', 'probes', 'lamps')): continue
        me = ob.data; v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); me.calc_loop_triangles(); f = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', f); V.append(v.reshape(-1, 3)); F.append(f.reshape(-1, 3)+o); o += len(V[-1])
    V, F = np.concatenate(V), np.concatenate(F); T = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); bad = np.zeros(len(P), bool)
    for i, (p, n) in enumerate(zip(P.tolist(), N.tolist())): bad[i] = T.ray_cast(p, n, reach)[0] is not None
    return bad
def probes(P, N, W=2048):
    """One tiny triangle per sample, each owning exactly one pixel of a float image."""
    n = len(P); H = int(np.ceil(n/W)); a = np.where(np.abs(N[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); t = np.cross(a, N); t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(N, t); e = .012
    V = np.stack([P-t*e*.5-b*e*.5, P+t*e*1.4-b*e*.5, P-t*e*.5+b*e*1.4], 1).reshape(-1, 3); x, y = np.arange(n) % W, np.arange(n)//W
    uv = np.stack([np.stack([x/W, y/H], -1), np.stack([(x+1.9)/W, y/H], -1), np.stack([x/W, (y+1.9)/H], -1)], 1).reshape(-1, 2); ob = mesh('probes', V, np.arange(3*n).reshape(-1, 3), uv=uv)
    im = bpy.data.images.new('probe', W, H, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; m = principled('probe', (1, 1, 1), 1, spec=0); nt = m.node_tree; t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = im; nt.nodes.active = t_; ob.data.materials.append(m)
    hide(ob); return ob, im
def hide(ob, cam=False): ob.visible_camera = cam; ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_shadow = False; ob.visible_volume_scatter = True   # one flag must stay on or Cycles drops the object
def emit(L, col=(1, .70, .40)):
    L = L.copy(); L[:, 8] = np.abs(L[:, 8])
    c, n = L[:, :3], L[:, 5:8]/np.linalg.norm(L[:, 5:8], axis=1, keepdims=True); a = np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); x = np.cross(a, n); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(n, x); x, y = x*L[:, 3:4], y*L[:, 4:5]; P = np.stack([c-x-y, c+x-y, c+x+y, c-x+y], 1).reshape(-1, 3)
    ob = mesh('lamps', P, np.arange(len(P)).reshape(-1, 4)); m = bpy.data.materials.new('emit'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'k'; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 130.; e.inputs[0].default_value = (*col, 1)
    bk = nt.nodes.new('ShaderNodeNewGeometry'); s2 = nt.nodes.new('ShaderNodeMath'); s2.operation = 'SUBTRACT'; s2.inputs[0].default_value = 1; m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; K = nt.links.new; K(at.outputs['Fac'], mu.inputs[0]); K(bk.outputs['Backfacing'], s2.inputs[1]); K(mu.outputs[0], m2.inputs[0]); K(s2.outputs[0], m2.inputs[1]); K(m2.outputs[0], e.inputs[1]); K(e.outputs[0], o.inputs[0])
    at_ = ob.data.attributes.new('k', 'FLOAT', 'FACE'); at_.data.foreach_set('value', L[:, 8].astype(np.float32)); ob.data.materials.append(m); return ob

def flora_cards():
    """All leaf cards (wall greens and tree crowns) and trunks, saved once so the bake and the viewer use the same list."""
    import flora
    L = np.concatenate([np.load(R+'/data/campus_leaf.npz')['leaf'], np.load(R+'/data/ground_leaf.npz')['leaf']]); gr = flora.cards_from_points(L); TR = np.concatenate([np.load(R+'/data/campus_leaf.npz')['trees'], np.load(R+'/data/ground_leaf.npz')['trees']]); pro = flora.prototypes(); cc, WP, WN, WF = [], [], [], []; o = 0
    for key, rot, (x, y, z, h) in flora.place(TR):
        ca, sa = math.cos(rot), math.sin(rot); M = np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]]); m = pro[key]; c = m['C'].copy()
        for a in (0, 3, 6): c[:, a:a+3] = c[:, a:a+3]@M*h
        c[:, 11:14] = c[:, 11:14]@M; c[:, :3] += (x, y, z); cc.append(c); p, n, f = m['P'], m['N'], m['F']; WP.append(p@M*h+[x, y, z]); WN.append(n@M); WF.append(f+o); o += len(p)
    np.savez(R+'/data/cards.npz', greens=gr, crowns=np.concatenate(cc).astype(np.float32), bP=np.concatenate(WP).astype(np.float32), bN=np.concatenate(WN).astype(np.float32), bF=np.concatenate(WF).astype(np.uint32))

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); flora_cards(); load(R+'/data/campus.npz'); load(R+'/data/ground.npz'); load(R+'/data/city_mesh.npz', True, 'c_')
    c = np.load(R+'/data/cards.npz'); w = mesh('bark', c['bP'], c['bF']); w.data.materials.append(principled('bark', COL['bark'], .9)); lm = leafy('leafsolid', (.15, .30, .05), (.17, .30, .04)); rl = np.random.default_rng(4)
    for k, part in (('greens', .7), ('crowns', .5)): q = c[k][rl.random(len(c[k])) < part].copy(); q[:, 3:9] *= .62; cardmesh(k, q, lm)          # as much leaf as a real crown has: with every card as a solid board the inside went black
    P, N, idx = gather(); json.dump(idx, open(R+'/data/bake/index.json', 'w')); say(len(P), 'samples')
    TR = R+'/data/bake/trapped.npy'; stamp = [len(P), float(np.abs(P[::97]).sum())]
    if not (os.path.exists(TR) and np.load(TR, allow_pickle=True)[0] == stamp): nb = sum(n for k, (o, n) in idx.items() if k.split('/')[0] in ('campus', 'ground')); b = np.zeros(len(P), bool); b[:nb] = trapped(P[:nb], N[:nb]); q = np.empty(2, object); q[0], q[1] = stamp, b; np.save(TR, q); say('samples hidden behind strips', int(b.sum()))
    HID = np.load(TR, allow_pickle=True)[1]
    if TEST: sel = np.random.default_rng(0).choice(len(P), 60000, replace=False); P, N = P[sel], N[sel]
    CH = 700000; setup(256, 256, SPP); s = bpy.context.scene; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 5; s.cycles.use_light_tree = True; s.cycles.sample_clamp_indirect = 6; s.render.bake.margin = 0; s.render.bake.use_clear = True; s.view_settings.view_transform = 'Raw'; s.render.use_persistent_data = True
    AL = np.concatenate([np.load(R+f'/data/{k}.npy')*np.r_[np.ones(8), w] for k, w in (('lamps_campus', 1), ('lamps_ground', 1), ('lamps_city', .30), ('glow_ground', .36))]); lamps = [emit(AL[AL[:, 8] > 0], (1, .66, .34)), emit(AL[AL[:, 8] < 0], (.86, .93, 1.))]; nol = bpy.data.collections.new('no_direct_sun')
    # ground receivers for the two light maps: seen only by the overhead camera
    rec = mesh('receiver', [(-470, -470, .03), (470, -470, .03), (470, 470, .03), (-470, 470, .03)], [(0, 1, 2, 3)]); rec.data.materials.append(principled('white', (1, 1, 1), 1, spec=0)); others = [o for o in s.collection.objects if o.type == 'MESH' and o != rec]; hide(rec, True)
    cd = bpy.data.cameras.new('top'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('top', cd); s.collection.objects.link(cam); s.camera = cam; cd.clip_end = 1000; cam.location = (0, 0, 400)
    sets = [probes(P[a:a+CH], N[a:a+CH]) for a in range(0, len(P), CH)]
    for o in [rec]+[q[0] for q in sets]: nol.objects.link(o)
    for co in nol.collection_objects: co.light_linking.link_state = 'EXCLUDE'
    only = arg('--only')
    for pr in LIGHT:
        if only and pr['id'] not in only.split(','): continue
        night = pr['id'] == 'night'; [setattr(o, 'hide_render', not night) for o in lamps]; world(pr['sky'], 1., pr['horizon']); m = max(pr['sun']); so = sun(pr['az'], pr['el'], m*math.pi, [v/m for v in pr['sun']], .6)
        if not night: so.light_linking.receiver_collection = nol
        s.cycles.samples = SPP*(4 if night else 1); s.cycles.use_denoising = False; res = []
        for o, _ in sets: o.hide_render = True
        rec.hide_render = True
        for o, im in sets:
            o.hide_render = False
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); res.append(a.reshape(-1, 4)[:len(o.data.polygons), :3].astype(np.float16)); o.hide_render = True
        E = np.concatenate(res); E[HID if not TEST else HID[sel]] = 0; say(pr['id'], 'points', E.shape, 'mean', E.mean(0).round(3), 'p5/50/95', np.percentile(E[:, 1].astype(np.float32), [5, 50, 95]).round(3)); np.save(R+f"/data/bake/{'test_' if TEST else ''}{pr['id']}.npy", E)
        if '--nomaps' in A: bpy.data.objects.remove(so); continue
        rec.hide_render = False; s.cycles.use_denoising = True; s.cycles.samples = 40 if night else 16; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGB'
        for o in others: o.visible_camera = False
        for tag, size, cx, cy, res_ in (('site', 330, -12, 25, 2560 if False else 2048), ('city', 940, 0, 0, 2048)):
            cd.ortho_scale = size; cam.location = (cx, cy, 400); s.render.resolution_x = s.render.resolution_y = 256 if TEST else res_; f = R+f"/data/bake/{'test_' if TEST else ''}{pr['id']}_{tag}.exr"; s.render.filepath = f; bpy.ops.render.render(write_still=True); say(pr['id'], tag, 'map done')
        rec.hide_render = True; bpy.data.objects.remove(so)
    say('finished')
