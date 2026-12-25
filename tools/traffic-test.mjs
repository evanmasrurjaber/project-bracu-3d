// Drives the campus vehicles for some hours of campus time and reports whether two of them ever touch. Usage: node tools/traffic-test.mjs [hours]
import { FLEET, DRIVES, at, drive, line, chain, flow } from '../web/src/traffic.js';
const H = +(process.argv[2] || 3), dt = 1 / 20, W = { 0: 1.75, 1: 2.5 }, name = Object.fromEntries(Object.entries(DRIVES).map(([k, l]) => [k, l]));
const id = (l) => Object.keys(name).find((k) => name[k] === l);
const corners = (c) => { const [x, y, a] = at(c.l, c.s), k = Math.cos(a), s = Math.sin(a), h = c.body / 2, w = W[c.bus ? 1 : 0] / 2; return [[h, w], [h, -w], [-h, -w], [-h, w]].map(([u, v]) => [x + k * u - s * v, y + s * u + k * v]); };
const apart = (A, B) => { for (const P of [A, B]) for (let i = 0; i < 2; i++) { const e = [P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]], n = [-e[1], e[0]], q = (Z) => Z.map((p) => p[0] * n[0] + p[1] * n[1]), a = q(A), b = q(B); if (Math.max(...a) < Math.min(...b) || Math.max(...b) < Math.min(...a)) return true; } return false; };
const under = (c) => { const [x, y] = at(c.l, c.s); return c.bus ? x < 90 : (c.l === DRIVES.down && y > 3) || (c.l === DRIVES.up && c.s < 40); };          // on a ramp: not on the level of the others
let hits = 0, worst = 1e9, still = new Map(), longest = 0, laps = 0; const seen = new Set();
for (let i = 0; i < H * 3600 / dt; i++) {
  const s0 = FLEET.map((c) => c.s); drive(FLEET, dt); FLEET.forEach((c, k) => { if (c.s < s0[k] - 5) laps++; const t = c.s === s0[k] ? (still.get(c) || 0) + dt : 0; still.set(c, t); if (!c.off) longest = Math.max(longest, t); });
  if (i % 4) continue; const B = FLEET.map((c) => c.off ? null : corners(c));
  for (let a = 0; a < B.length; a++) for (let b = a + 1; b < B.length; b++) { if (!B[a] || !B[b] || under(FLEET[a]) !== under(FLEET[b])) continue; const [x0, y0] = at(FLEET[a].l, FLEET[a].s), [x1, y1] = at(FLEET[b].l, FLEET[b].s), d = Math.hypot(x0 - x1, y0 - y1); if (FLEET[a].l === FLEET[b].l || d < 14) worst = Math.min(worst, d); if (d < 14 && !apart(B[a], B[b])) { hits++; seen.add(`${id(FLEET[a].l)} ${FLEET[a].s.toFixed(0)} m / ${id(FLEET[b].l)} ${FLEET[b].s.toFixed(0)} m`); } }
}
console.log(`campus: ${H} hours, ${laps} trips, touching ${hits} times, closest centres ${worst.toFixed(1)} m, longest stop ${longest.toFixed(0)} s`); [...seen].slice(0, 8).forEach((x) => console.log('  ', x));
// a street with a mix of vehicles at their own speeds
let r = 7; const rnd = () => (r = r * 16807 % 2147483647) / 2147483647, l = line([[0, 0], [400, 0]], 7), C = []; for (const o of [-1.7, 1.7]) for (let s = 0; s < 380; s += 8 + rnd() * 9) { const t = Math.floor(rnd() * 5); C.push({ l, s, o, t, v: t === 3 ? 1.6 : 3 + rnd() * 2.2 }); if (t === 1) s += 6; }
chain(C); let m = 1e9; const BL = [4.4, 9.9, 2.8, 2.4, 5.7]; for (let i = 0; i < 3600 / dt; i++) { for (const c of C) { c.s += flow(c) * dt; if (c.s > l.L) c.s -= l.L; } if (i % 10 === 0) for (const c of C) { let d = c.next.s - c.s; if (d < 0) d += l.L; m = Math.min(m, d - (BL[c.t] + BL[c.next.t]) / 2); } }
console.log(`street: ${C.length} vehicles for one hour, smallest gap ${m.toFixed(2)} m`); process.exit(hits || m < 0 ? 1 : 0);
