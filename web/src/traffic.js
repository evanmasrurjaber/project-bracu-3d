// Vehicles: lanes, and the rule that nobody drives into the one ahead. No graphics in here, so tools/traffic-test.mjs can run it for hours.
export const line = (p, w) => { const s = [0]; let L = 0; for (let i = 1; i < p.length; i++) { L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); s.push(L); } return { p, s, L, w, mid: Math.hypot(...p[p.length >> 1]) }; };
export const at = (l, s, o = 0) => { let i = 1; while (i < l.s.length - 1 && l.s[i] < s) i++; const a = l.p[i - 1], b = l.p[i], d = l.s[i] - l.s[i - 1] || 1, t = (s - l.s[i - 1]) / d, ux = (b[0] - a[0]) / d, uy = (b[1] - a[1]) / d; return [a[0] + (b[0] - a[0]) * t - uy * o, a[1] + (b[1] - a[1]) * t + ux * o, Math.atan2(uy, ux)]; };

// ---- campus drives: in beside the covered walkway, round the building's east side, out by the other lane; cars use the two car ramps, buses the big
// one. X, Y of the lanes come from the ground-floor plan
const px = (P) => P.map(([x, y]) => [(x - 1300) / 7.722, (910.4 - y) / 7.722]), IN = [[2150, 1523], [2100, 1514], [2050, 1505], [1900, 1491], [1800, 1486], [1712, 1486], [1692, 1480], [1681, 1464], [1679, 1440]], OUT = [[1768, 1262], [1772, 1286], [1788, 1312], [1830, 1330], [1900, 1346], [2060, 1390], [2110, 1402], [2155, 1408]];
export const DRIVES = {
  loop: line(px([...IN, [1679, 900], [1679, 530], [1684, 500], [1698, 487], [1718, 483], [1742, 487], [1758, 500], [1763, 530], [1761, 600], [1766, 680], [1768, 900], ...OUT]), 4),
  down: line(px([...IN, [1679, 985], [1681, 965], [1692, 948], [1712, 936], [1730, 927], [1738.5, 915], [1739.5, 900], [1739.5, 640]]), 4),
  up: line(px([[1795.5, 915], [1795.5, 1240], [1795, 1262], [1797, 1290], [1812, 1318], [1850, 1332], [1900, 1346], [2060, 1390], [2110, 1402], [2155, 1408]]), 4),
  bin: line(px([[2150, 1478], [2095, 1475], [2060, 1470], [1860, 1448], [1720, 1446.5], [1590, 1446.5]]), 4), bout: line(px([[1590, 1417.5], [1720, 1417.5], [1860, 1419.5], [2060, 1441.5], [2100, 1446], [2150, 1449]]), 4) };
// line, start in metres, bus?   len: distance between the axles, body: bumper to bumper
export const FLEET = [['loop', 14, 0], ['loop', 106, 0], ['loop', 166, 0], ['loop', 233, 0], ['loop', 318, 0], ['down', 60, 0], ['down', 135, 0], ['up', 22, 0], ['up', 79, 0], ['bin', 40, 1], ['bout', 14.5, 1]]
  .map(([k, s, bus]) => ({ l: DRIVES[k], s, o: 0, v: bus ? 2.2 : 3.4, u: bus ? 2.2 : 3.4, bus, drive: 1, len: bus ? 7 : 2.7, body: bus ? 10 : 4.45 }));
// the way in is one lane for the loop and the ramp down until they part at 130 m; the way out is one lane for the loop and the ramp up over the last
// 51 m. Cars from both sort themselves into one row 30 m before they meet
const { loop, down, up } = DRIVES, SPLIT = 134, MERGE = 81;
const ahead = (c, o) => { if (o.l === c.l) return o.s - c.s; if (c.l === up || o.l === up) { if (c.l !== loop && o.l !== loop) return -1; const a = c.l.L - c.s, b = o.l.L - o.s; return a < MERGE && b < MERGE ? a - b : -1; } return (c.l === loop || c.l === down) && (o.l === loop || o.l === down) && c.s < SPLIT && o.s < SPLIT ? o.s - c.s : -1; };
const entry = (l) => l === down ? loop : l;                 // lanes that start at the same place
export function drive(F, dt) {
  F.forEach((c, i) => {
    if (c.s >= c.l.L) { c.off = F.some((o) => o !== c && !o.off && entry(o.l) === entry(c.l) && o.s < (c.body + o.body) / 2 + 6); if (c.off) return; c.s = 0; c.u = c.v; }          // wait out of sight until the start of the lane is free
    let g = 1e9; F.forEach((o, j) => { if (j === i || o.off) return; const d = ahead(c, o); if (d > 0 || (d === 0 && j < i)) g = Math.min(g, d - (c.body + o.body) / 2); });
    const want = Math.min(c.v, Math.max(0, (g - 1.8) * .55)); c.u += Math.max(-6 * dt, Math.min(1.6 * dt, want - c.u)); c.u = Math.max(0, c.u); c.s = Math.min(c.l.L, c.s + Math.min(c.u * dt, Math.max(0, g - .6)));
  });
}

// ---- the city's streets: every vehicle knows the next one in its lane and slows down behind it
const BODY = [4.4, 9.9, 2.8, 2.4, 5.7];                     // car, bus, three-wheeler, rickshaw, van
export function chain(C) { const M = new Map(); C.forEach((c) => { const k = c.o < 0 ? -1 - Math.round(-c.o * 10) : Math.round(c.o * 10), q = M.get(c.l) || M.set(c.l, new Map()).get(c.l); (q.get(k) || q.set(k, []).get(k)).push(c); }); for (const q of M.values()) for (const A of q.values()) { A.sort((a, b) => a.s - b.s); A.forEach((c, i) => { c.next = A.length > 1 ? A[(i + 1) % A.length] : null; }); } }
export const flow = (c) => { if (!c.next) return c.v; let d = c.next.s - c.s; if (d < 0) d += c.l.L; return Math.min(c.v, Math.max(0, (d - (BODY[c.t] + BODY[c.next.t]) / 2 - 1.2) * .7)); };
