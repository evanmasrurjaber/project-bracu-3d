"""Light after a small change: recalculated only for new or moved corners and for everything inside a box, all other light is kept.
Put copies of the files from before the change into data/bake/prev first (campus.npz, ground.npz, cards.npz, index.json, trapped.npy and, for each time
of day, <id>.npy and <id>_site.exr). The random plants must not have moved elsewhere, or use bake_all.sh for the whole campus instead.
blender -b --factory-startup -P rebake.py -- --box x0,y0,z0,x1,y1,z1 --only afternoon [--spp 96]   (one run for each time of day: a second one in the
same process comes out black)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bake import *
PREV = R+'/data/bake/prev/'; assert arg('--only') and ',' not in arg('--only'), 'name one time of day'; BOX = [float(v) for v in arg('--box').split(',')]

def keep(P, N, idx):
    """For every sample the number of the same sample before the change, or -1."""
    old = json.load(open(PREV+'index.json')); src = np.full(len(P), -1, np.int64)
    for tag, path in (('campus', 'campus.npz'), ('ground', 'ground.npz')):
        a, b = np.load(PREV+path), np.load(R+'/data/'+path)
        for k, (o, n) in idx.items():
            t, m = k.split('/')
            if t != tag or k not in old: continue
            oo, no = old[k]; pa, na, pb, nb = a['P_'+m], a['N_'+m], b['P_'+m], b['N_'+m]
            if n == no and np.array_equal(pa, pb) and np.array_equal(na, nb): src[o:o+n] = np.arange(oo, oo+no); continue
            key = lambda p, q: np.ascontiguousarray(np.c_[np.round(p*1000), np.round(q*50)].astype(np.int32)).view('V24').ravel(); ka, kb = key(pa, na), key(pb, nb)
            u, first = np.unique(ka, return_index=True); w = np.minimum(np.searchsorted(u, kb), len(u)-1); hit = u[w] == kb; src[o:o+n][hit] = oo+first[w[hit]]
    for k, (o, n) in idx.items():                             # the city is not touched here; leaves keep their number
        if k.startswith('city/'): assert old[k][1] == n, k; src[o:o+n] = np.arange(old[k][0], old[k][0]+n)
    a, b = np.load(PREV+'cards.npz'), np.load(R+'/data/cards.npz')
    for k in ('greens', 'crowns'):
        o, n = idx['cards/'+k]; assert len(a[k]) == n, 'the plants changed: use bake_all.sh'; s = np.isclose(a[k], b[k], atol=1e-5).all(1); src[o:o+n] = np.where(s, old['cards/'+k][0]+np.arange(n), -1)
    return src

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); flora_cards(); load(R+'/data/campus.npz'); load(R+'/data/ground.npz'); load(R+'/data/city_mesh.npz', True, 'c_')
    c = np.load(R+'/data/cards.npz'); w = mesh('bark', c['bP'], c['bF']); w.data.materials.append(principled('bark', COL['bark'], .9)); lm = principled('leafsolid', (.075, .15, .025), .8, spec=.1)
    for k in ('greens', 'crowns'): q = c[k].copy(); q[:, 3:9] *= .62; cardmesh(k, q, lm)
    P, N, idx = gather(); src = keep(P, N, idx); lo, hi = np.array(BOX[:3]), np.array(BOX[3:]); new = src < 0; todo = np.flatnonzero(new | ((P > lo) & (P < hi)).all(1)); out = P[new & ~((P > lo) & (P < hi)).all(1)]
    say(len(P), 'samples,', int(new.sum()), 'new,', len(todo), 'to calculate; new ones outside the box:', len(out), out[:3].round(1).tolist())
    nb = sum(n for k, (o, n) in idx.items() if k.split('/')[0] in ('campus', 'ground')); hid0 = np.load(PREV+'trapped.npy', allow_pickle=True)[1]; HID = np.zeros(len(P), bool); HID[~new] = hid0[src[~new]]; g = todo[todo < nb]; HID[g] = trapped(P[g], N[g])
    q = np.empty(2, object); q[0], q[1] = [len(P), float(np.abs(P[::97]).sum())], HID; np.save(R+'/data/bake/trapped.npy', q); json.dump(idx, open(R+'/data/bake/index.json', 'w')); say('hidden samples', int(HID[todo].sum()))
    setup(256, 256, SPP); s = bpy.context.scene; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 5; s.cycles.use_light_tree = True; s.cycles.sample_clamp_indirect = 6; s.render.bake.margin = 0; s.render.bake.use_clear = True; s.view_settings.view_transform = 'Raw'; s.render.use_persistent_data = True
    AL = np.concatenate([np.load(R+f'/data/{k}.npy')*np.r_[np.ones(8), w_] for k, w_ in (('lamps_campus', 1), ('lamps_ground', 1), ('lamps_city', .30), ('glow_ground', .36))]); lamps = [emit(AL[AL[:, 8] > 0], (1, .66, .34)), emit(AL[AL[:, 8] < 0], (.86, .93, 1.))]; nol = bpy.data.collections.new('no_direct_sun')
    rec = mesh('receiver', [(-470, -470, .03), (470, -470, .03), (470, 470, .03), (-470, 470, .03)], [(0, 1, 2, 3)]); rec.data.materials.append(principled('white', (1, 1, 1), 1, spec=0)); others = [o for o in s.collection.objects if o.type == 'MESH' and o != rec]; hide(rec, True)
    cd = bpy.data.cameras.new('top'); cd.type = 'ORTHO'; cd.ortho_scale = 330; cd.clip_end = 1000; cam = bpy.data.objects.new('top', cd); s.collection.objects.link(cam); s.camera = cam; cam.location = (-12, 25, 400)
    pr_, im = probes(P[todo], N[todo])
    for o in (rec, pr_): nol.objects.link(o)
    for co in nol.collection_objects: co.light_linking.link_state = 'EXCLUDE'
    for pr in LIGHT:
        if arg('--only') and pr['id'] not in arg('--only').split(','): continue
        night = pr['id'] == 'night'; [setattr(o, 'hide_render', not night) for o in lamps]; world(pr['sky'], 1., pr['horizon']); m = max(pr['sun']); so = sun(pr['az'], pr['el'], m*math.pi, [v/m for v in pr['sun']], .6)
        if not night: so.light_linking.receiver_collection = nol
        s.cycles.samples = SPP*(3 if night else 1); s.cycles.use_denoising = False; rec.hide_render = True; pr_.hide_render = False
        for q in bpy.context.selected_objects: q.select_set(False)
        pr_.select_set(True); bpy.context.view_layer.objects.active = pr_; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); pr_.hide_render = True
        E0 = np.load(PREV+pr['id']+'.npy'); E = np.zeros((len(P), 3), E0.dtype); E[~new] = E0[src[~new]]; was = E[todo][~new[todo]].astype(np.float32); E[todo] = a.reshape(-1, 4)[:len(todo), :3]; E[HID] = 0; np.save(R+f"/data/bake/{pr['id']}.npy", E)
        say(pr['id'], 'recalculated', len(todo), 'mean before', was.mean(0).round(3), 'after', E[todo][~new[todo]].astype(np.float32).mean(0).round(3))
        # the ground map: the same box, rendered with a margin and set into the old map
        n = 2048; px = lambda v, c: (v-(c-165))/330; mg = 6; b = [px(lo[0]-mg, -12), px(lo[1]-mg, 25), px(hi[0]+mg, -12), px(hi[1]+mg, 25)]; s.render.use_border = True; s.render.use_crop_to_border = False; s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = b
        rec.hide_render = False; s.cycles.use_denoising = True; s.cycles.samples = 40 if night else 16; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGB'
        for o in others: o.visible_camera = False
        s.render.resolution_x = s.render.resolution_y = n; f = R+f"/data/bake/prev/{pr['id']}_patch.exr"; s.render.filepath = f; bpy.ops.render.render(write_still=True); s.render.use_border = False; rec.hide_render = True
        for o in others: o.visible_camera = True
        A_, B_ = bpy.data.images.load(PREV+pr['id']+'_site.exr'), bpy.data.images.load(f); x, y = np.empty(n*n*4, np.float32), np.empty(n*n*4, np.float32); A_.pixels.foreach_get(x); B_.pixels.foreach_get(y); x, y = x.reshape(n, n, 4), y.reshape(n, n, 4); i0, i1, j0, j1 = (int(px(lo[0], -12)*n), int(px(hi[0], -12)*n), int(px(lo[1], 25)*n), int(px(hi[1], 25)*n))
        e_ = (x[j0-8:j0, i0:i1, :3].mean(), y[j0-8:j0, i0:i1, :3].mean()); x[j0:j1, i0:i1] = y[j0:j1, i0:i1]; A_.pixels.foreach_set(x.ravel()); A_.filepath_raw = R+f"/data/bake/{pr['id']}_site.exr"; A_.file_format = 'OPEN_EXR'; A_.save(); say(pr['id'], 'ground map patched; just outside the box the old map reads %.4f, the new one %.4f' % e_)
        bpy.data.images.remove(A_); bpy.data.images.remove(B_); bpy.data.objects.remove(so)
    say('finished')
