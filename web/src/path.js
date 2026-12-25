// Flights between places run through open air: a route is searched on a coarse map of everything solid on and around the campus
// (build/fly.py), pulled straight where the view is clear, and rounded at the corners as far as the walls allow.
export class Air {
  constructor(buf, m) {
    const [nx, ny, nz] = m.n, N = nx * ny * nz, b = new Uint8Array(buf), occ = new Uint8Array(N); for (let i = 0; i < N; i++) occ[i] = b[i >> 3] >> (7 - (i & 7)) & 1;
    let a = occ; for (const [st, n, at] of [[1, nx, (i) => i % nx], [nx, ny, (i) => ((i / nx) | 0) % ny], [nx * ny, nz, (i) => (i / (nx * ny)) | 0]]) { const c = a.slice(); for (let i = 0; i < N; i++) if (a[i]) { const k = at(i); if (k) c[i - st] = 1; if (k < n - 1) c[i + st] = 1; } a = c; }
    Object.assign(this, { nx, ny, nz, N, o: m.o, s: m.s, occ, near: a, g: new Float32Array(N), from: new Int32Array(N), seen: new Uint16Array(N), done: new Uint16Array(N), run: 0 });
  }
  cell(p) { const c = (i, n) => Math.min(n - 1, Math.max(0, Math.floor((p[i] - this.o[i]) / this.s))); return c(0, this.nx) + this.nx * (c(1, this.ny) + this.ny * c(2, this.nz)); }
  out(p) { return p[2] >= this.o[2] + this.nz * this.s || p[0] < this.o[0] || p[1] < this.o[1] || p[0] >= this.o[0] + this.nx * this.s || p[1] >= this.o[1] + this.ny * this.s; }
  solid(p) { return this.out(p) ? p[2] < 48 : this.occ[this.cell(p)] > 0; }
  tight(p) { return !this.out(p) && this.near[this.cell(p)] > 0; }
  // straight from a to b? free: how much closeness to walls is acceptable, in metres. The first and last few metres may start beside a plant.
  open(a, b, free) { const L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(1, Math.ceil(L / .45)); let t = 0; for (let i = 0; i <= n; i++) { const k = i / n, p = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; if (this.solid(p) && !this.ends.some((e) => Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < 4.5)) return false; if (this.tight(p) && (t += L / n) > free) return false; } return true; }
  search(p, q) {
    const { nx, ny, nz, occ, near, g, from, seen, s, o } = this, A = this.cell(p), B = this.cell(q), xy = nx * ny; if (++this.run > 65000) { seen.fill(0); this.done.fill(0); this.run = 1; } const run = this.run;
    const bx = B % nx, by = ((B / nx) | 0) % ny, bz = (B / xy) | 0, ax = A % nx, ay = ((A / nx) | 0) % ny, az = (A / xy) | 0, H = (x, y, z) => Math.hypot(x - bx, y - by, z - bz) * 1.7, K = [], I = [], done = this.done; 
    const push = (k, i) => { let n = K.length; K.push(k); I.push(i); while (n) { const u = (n - 1) >> 1; if (K[u] <= k) break; K[n] = K[u]; I[n] = I[u]; n = u; } K[n] = k; I[n] = i; };
    const pop = () => { const r = I[0], k = K.pop(), i = I.pop(), n = K.length; if (n) { let c = 0; for (;;) { let d = 2 * c + 1; if (d >= n) break; if (d + 1 < n && K[d + 1] < K[d]) d++; if (K[d] >= k) break; K[c] = K[d]; I[c] = I[d]; c = d; } K[c] = k; I[c] = i; } return r; };
    seen[A] = run; g[A] = 0; from[A] = -1; push(0, A); let count = 0;
    while (K.length && count++ < 420000) { const i = pop(); if (done[i] === run) { count--; continue; } done[i] = run; if (i === B) { const P = []; for (let c = i; c >= 0; c = from[c]) P.push([o[0] + (c % nx + .5) * s, o[1] + (((c / nx) | 0) % ny + .5) * s, o[2] + (((c / xy) | 0) + .5) * s]); return P.reverse(); }
      const x = i % nx, y = ((i / nx) | 0) % ny, z = (i / xy) | 0, gi = g[i];
      for (let dz = -1; dz < 2; dz++) { const Z = z + dz; if (Z < 0 || Z >= nz) continue; for (let dy = -1; dy < 2; dy++) { const Y = y + dy; if (Y < 0 || Y >= ny) continue; for (let dx = -1; dx < 2; dx++) { const X = x + dx; if (X < 0 || X >= nx || !(dx || dy || dz)) continue; const j = X + nx * (Y + ny * Z);
        const beside = Math.max(Math.abs(X - ax), Math.abs(Y - ay), Math.abs(Z - az)) < 2 || Math.max(Math.abs(X - bx), Math.abs(Y - by), Math.abs(Z - bz)) < 2; if (occ[j] && !beside || done[j] === run) continue;
        const c = gi + Math.sqrt(dx * dx + dy * dy + dz * dz) * (near[j] ? 4 : 1); if (seen[j] === run && g[j] <= c) continue; seen[j] = run; g[j] = c; from[j] = i; push(c + H(X, Y, Z), j); } } } }
    return [[p[0], p[1], 104], [q[0], q[1], 104]];          // nothing found: up, across and down
  }
  route(p, q) {
    this.ends = [p, q]; let P = [p, q];
    if (!this.open(p, q, 6)) { const C = [p, ...this.search(p, q).slice(1, -1), q], T = [0]; for (let i = 1; i < C.length; i++) T.push(T[i - 1] + (this.tight(C[i]) ? Math.hypot(...C[i].map((v, k) => v - C[i - 1][k])) : 0));
      P = [p]; for (let i = 0; i < C.length - 1;) { let j = C.length - 1; while (j > i + 1 && !this.open(C[i], C[j], T[j] - T[i] + 3)) j--; P.push(C[j]); i = j; } }
    // round every corner as widely as the space allows
    const O = [P[0]], mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), len = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
    for (let i = 1; i < P.length - 1; i++) { const a = P[i - 1], c = P[i], b = P[i + 1], la = len(a, c), lb = len(c, b); let best = [c]; for (const w of [46, 32, 22, 15, 10, 6, 3]) { const u = mix(c, a, Math.min(w, la * .48) / la), v = mix(c, b, Math.min(w, lb * .48) / lb), q = []; for (let k = 0; k <= 14; k++) { const t = k / 14; q.push(mix(mix(u, c, t), mix(c, v, t), t)); } if (q.every((x, k) => !k || this.open(q[k - 1], x, 99)) && q.filter((x) => this.tight(x)).length <= (this.tight(c) ? 15 : 3)) { best = q; break; } } O.push(...best); }
    O.push(P.at(-1)); const S = [0]; for (let i = 1; i < O.length; i++) S.push(S[i - 1] + len(O[i], O[i - 1])); const L = S.at(-1) || 1e-6;
    return { L, pts: O, at: (k) => { const d = k * L; let i = 1; while (i < O.length - 1 && S[i] < d) i++; return mix(O[i - 1], O[i], Math.min(1, Math.max(0, (d - S[i - 1]) / (S[i] - S[i - 1] || 1)))); } };
  }
}
