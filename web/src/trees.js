// The campus has a few hundred trees but only a dozen tree models. The files hold the models and a planting list; this puts the trunks and the leaf cards of
// all copies together, in the same compact form as everything else on campus. No graphics in here.
// models: {scale, P: Int16Array (x y z length, nx ny nz bark), I: indices, C: Float32Array, 14 numbers a leaf}   list: [model, turn, x, y, z, height] per tree
// length: metres along the limb, for the rings and scars of the bark; bark: which kind (flora.py, BARK). Every tree gets a slightly different green.
export function plant(models, list, org, step) {
  let nv = 0, ni = 0, nc = 0; for (const [k] of list) { const m = models[k]; nv += m.P.length / 8; ni += m.I.length; nc += m.C.length / 14; }
  const pos = new Uint16Array(nv * 4), nor = new Int8Array(nv * 4), idx = new Uint32Array(ni), rec = new Uint8Array(nc * 20), d = new DataView(rec.buffer), f = Math.fround, st = f(step), O = org.map(f);
  const q = (v, k) => Math.max(0, Math.min(65535, Math.round(f(f(f(v) - O[k]) / st)))), b = (v) => Math.max(-127, Math.min(127, Math.round(v * 127))); let v = 0, t = 0, l = 0;
  let no = 0; for (const [k, turn, x, y, z, h] of list) { const own = Math.sin(++no * 78.233 + x) * 43758.5453, tone = ((own - Math.floor(own)) - .5) * .26;
    const { P, I, C, scale } = models[k], c = Math.cos(turn), s = Math.sin(turn), u = scale / 32767 * h, w = 1 / 32767, v0 = v;
    for (let i = 0; i < P.length; i += 8, v++) { const a = P[i] * u, e = P[i + 1] * u, j = v * 4; pos[j] = q(a * c - e * s + x, 0); pos[j + 1] = q(a * s + e * c + y, 1); pos[j + 2] = q(P[i + 2] * u + z, 2); pos[j + 3] = Math.max(0, P[i + 3] * u * 1000); nor[j + 3] = P[i + 7] * 8; const m = P[i + 4] * w, n = P[i + 5] * w; nor[j] = b(m * c - n * s); nor[j + 1] = b(m * s + n * c); nor[j + 2] = b(P[i + 6] * w); }
    for (let i = 0; i < I.length; i++) idx[t++] = I[i] + v0;
    for (let i = 0; i < C.length; i += 14, l++) { const o = l * 20, g = (n) => [C[i + n] * c - C[i + n + 1] * s, C[i + n] * s + C[i + n + 1] * c, C[i + n + 2]], p = g(0), r = g(3), a = g(6), n = g(11), R = Math.hypot(...r), A = Math.hypot(...a), N = Math.hypot(...n) + 1e-9, code = C[i + 9] | 0;
      d.setUint16(o, q(p[0] * h + x, 0), true); d.setUint16(o + 2, q(p[1] * h + y, 1), true); d.setUint16(o + 4, q(p[2] * h + z, 2), true); d.setUint16(o + 6, Math.min(65535, R * h * 1e4), true);
      for (let j = 0; j < 3; j++) { d.setInt8(o + 8 + j, b(r[j] / R)); d.setInt8(o + 12 + j, b(a[j] / A)); d.setInt8(o + 16 + j, b(n[j] / N)); } rec[o + 11] = Math.max(1, Math.min(255, A * h * 100)); rec[o + 15] = code % 100 | (Math.floor(code / 100) % 10) << 4; rec[o + 19] = Math.max(0, Math.min(255, (C[i + 10] > .88 ? C[i + 10] : Math.min(.84, C[i + 10] + tone)) * 255)); } }
  return { n: nv, pos, nor, idx, nc, rec };
}
