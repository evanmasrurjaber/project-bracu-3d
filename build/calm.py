import numpy as np
IT = dict(courtcon=2, courtfloor=2, soffit=14, deck=6, inner=3, brick=3, doorred=3, hallred=3, concrete=5, turf=2, ribs=2, void=3, panel=2, jali=2, garden=2, precast=6, steel=1, track=2, hallwall=2, hallfloor=3, hallceil=3, plaster=2, slats=2, stairband=1)
SOFT = dict(hallwall=3, hallfloor=2, hallceil=6, plaster=3, slats=3, soffit=6, doorred=2, hallred=2, brick=2, ribs=1, concrete=3, precast=4)          # corridors at night: many small lamps leave single dark and bright corners, blend them first
def calm(E, have, p, n, f, o, it, soft=0):
    """Takes the grain out of the baked light. Corners hidden inside other parts read exactly zero: they count as missing and are
    filled from their neighbours. Corners that share a place and direction share their light, then neighbours are blended a little."""
    key = np.c_[np.round(p*50), np.round(n*6)].astype(np.int32); _, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); m = g.max()+1
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); a, b = g[e[:, 0]], g[e[:, 1]]; k = a != b; a, b = a[k], b[k]; a, b = np.r_[a, b], np.r_[b, a]
    S = lambda i, v: np.stack([np.bincount(i, v[:, j], m) for j in range(3)], 1)
    for i in range(4):
        if not have[i]: continue
        s = np.minimum(E[i][o:o+len(p)], 6.); ok = s.mean(1) > 1e-5; c = np.bincount(g[ok], minlength=m); w = S(g[ok], s[ok])/np.maximum(c, 1)[:, None]; good = c > 0
        for _ in range(12):                                  # grow known light into the missing corners
            q = good[b] & ~good[a]
            if not q.any(): break
            t = np.bincount(a[q], minlength=m); new = t > 0; w[new] = (S(a[q], w[b[q]])/np.maximum(t, 1)[:, None])[new]; good = good | new
        w[~good] = .004
        q = good[a] & good[b]; A, B = a[q], b[q]; cn = np.bincount(A, minlength=m)[:, None]; ln = np.maximum(cn, 1)
        if it > 3:                                          # single corners far brighter than all their neighbours are errors of the calculation
            for _ in range(2): w = np.where(cn > 1, np.minimum(w, S(A, w[B])/ln*2.2+.002), w)
        if i == 3:
            for _ in range(soft): w = np.where(cn > 0, .4*w+.6*S(A, w[B])/ln, w)
        for _ in range(it): d = w[B]-w[A]; l = np.log((w[B].mean(1)+4e-3)/(w[A].mean(1)+4e-3)); w = np.maximum(w+S(A, d*np.exp(-(l/1.1)**2)[:, None])/ln*.62, 0)
        E[i][o:o+len(p)] = w[g]
