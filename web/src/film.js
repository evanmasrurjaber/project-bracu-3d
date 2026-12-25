// The title film: its shots, the camera path inside each shot and the words that stand in the scene.
// Shared by the viewer (Play film) and by tools/record.mjs, so both always show the same film. Plan and reasons: docs/FILM.md
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), io = (t) => t * t * (3 - 2 * t);

// Words standing in the scene as real surfaces: columns, roofs and leaves cover them and the lakes mirror them.
//   c colour (white if left out), t text, at middle of the baseline, ux direction of reading, up direction of the letters, em letter size in metres, w weight, s width of the typeface in %, tr extra space between letters (em)
export const TITLES = {
  name: { t: 'BRAC UNIVERSITY', at: [2, 82, 57], ux: [1, 0, 0], up: [0, 0, 1], em: 25, w: 720, s: 100, tr: .03 },          // behind the solar roof, seen from the south
  place: { t: 'MERUL BADDA, DHAKA', at: [-162, -100, 51.5], ux: [-.495, .869, 0], up: [0, 0, 1], em: 17, w: 700, s: 100, tr: .08, c: [.17, .040, .026] },      // between the campus and the arch bridge
  bangla: { t: 'ব্র্যাক বিশ্ববিদ্যালয়', at: [2, 84, 60], ux: [.87, -.49, 0], up: [0, 0, 1], em: 34, w: 700, s: 100, tr: 0 },
  credit: { t: 'created by Evan Masrur Jaber', at: [-50, -100, 30], ux: [.87, -.49, 0], up: [0, 0, 1], em: 8.5, w: 560, s: 100, tr: .03 },
};

// p camera path (two or more points, taken at even speed), t what it looks at (same or another number of points), f picture angle [from, to], roll in degrees [from, to],
// hour 0 morning, 1 afternoon, 2 sunset, 3 night, or [from, to] for a time lapse, focus distance [from, to], ap lens opening, every move starts and ends softly; out: it comes in fast and slows down all the way (2 = strongly), x seconds over which it blends in (.8),
// ex exposure, as a factor on the automatic one [from, to]
// T words: [which, first second, last second, metres they rise]; fin, fout: fade from and to black in seconds (all other shots blend into each other)
export const FILM = [
  { sec: 5.2, hour: 0, fin: 1, p: [[-46, -560, 54], [-18, -540, 74]], t: [[2, 40, 50], [2, 40, 56]], f: [12.8, 12.2], ap: .004, T: [['name', .4, 9, 24]] },                                    // the title rises behind the roof
  { sec: 4.2, x: 1.1, p: [[6, 34, 356], [6, 34, 322]], t: [[6, 34.5, 0]], f: 42, roll: [96, 87], ap: .001 },                                                                                // the whole site as a plan: campus, annex, ponds, field
  { sec: 3.4, p: [[15.2, -46.4, 0], [15.2, -42.6, .3]], t: [[17.6, -44.4, 40], [17.6, -40.6, 40]], f: [68, 64], roll: [-7, 7], ap: .0005 },                                                   // up along the green wall
  { sec: 8.8, out: 2, p: [[-46, -190, 92], [-26, -118, 63], [-15.5, -58, 31], [-13.8, -30, 12], [-13, -14, 4.6], [-9, -6.4, 3], [-1, -4.6, 2.6], [8, -4.3, 2.4]], t: [[-13, -10, 18], [-13, 0, 10], [-13, 3, 6], [-12.6, 4, 4.2], [-8, 4, 3.4], [6, 0, 3], [22, -3.4, 3.1], [34, -5, 3.4]], f: [50, 64], roll: [0, -7, 0, 4, 0], ex: [1, 1.2, 1.9], ap: .0004 },          // one flight from the city to under the campus, slower and slower
  { sec: 4.8, hour: 1, p: [[13.6, -21, .8], [13.6, -31, 2.6]], t: [[31, -27, 3.8], [31, -32.5, 4.2]], f: [60, 62], ap: .0006 },                                                             // along the lake, rising
  { sec: 3.4, p: [[-13.5, -2.7, 6.6], [-13.5, -2.05, 10.2]], t: [[-13.5, -2, 0]], f: [58, 66], roll: [-12, 12], ex: 1.5, ap: .001 },                                                        // the painted circle
  { sec: 4, p: [[-13.45, -8.4, 1.6], [-13.45, -16.6, 2.5]], t: [[-13.45, 4.4, 5], [-13.45, 4.4, 5.2]], f: [80, 68], ex: 2, ap: .0006 },                                                    // back from the hall front
  { sec: 9.5, p: [[-20.4, 88, 2.2], [-22.6, 97, 8], [-26, 110, 17], [-31, 126, 27], [-37, 142, 33], [-39, 154, 32], [-33, 158, 25], [-23, 153, 17.5]], t: [[-12, 58, 9], [-9, 54, 13], [-4, 50, 17], [3, 54, 17], [12, 68, 13], [22, 84, 9], [29, 95, 7], [32, 100, 6]], f: [64, 60], ap: .0006 },          // one drone move: up from the pond walkway, the north side of the campus, round to the annex and down over its open ground
  { sec: 4.2, p: [[-34, 149, 1.6], [-28.5, 140, 1.8]], t: [[31, 116, 5], [32, 108, 5.2]], f: 60, ap: .0006 },                                                                               // the open ground of the annex at eye level
  { sec: 4.4, p: [[-90, -52, 100], [-68, -28, 84]], t: [[-6, 14, 48], [-7, 14, 49]], f: [46, 49], roll: [-3, 2], ap: .0014 },                                                                 // over the edge of the solar roof to the lawn
  { sec: 4.2, p: [[150, 276, 128], [106, 294, 116]], t: [[8, 44, 10], [6, 48, 10]], f: 42, ap: .0016 },                                                                                       // campus and annex together
  { sec: 5.6, x: 1.1, hour: 2, p: [[1108, 480, 146], [1088, 515, 146]], t: [[-31, -27, 47], [-32, -25, 47]], f: 5.3, ap: .0015, focus: [1900, 1205], haze: 1 / 20000, T: [['place', .8, 9, 14]] },     // the arch bridge behind the campus
  { sec: 5.6, x: 1.1, hour: [2, 3], p: [[-168, 180, 76], [-146, 194, 79]], t: [[-10, 34, 20], [-7, 36, 20]], f: [40, 39], ap: .002 },                                                           // sunset to night
  { sec: 3.4, hour: 3, p: [[18.9, -10.1, .7], [18.6, -12.4, 1.2]], t: [[20.6, -60, 4.6], [20.6, -60, 4.2]], f: 52, ap: .002, focus: [14, 46] },                                              // the lake at night
  { sec: 8, x: 1.1, fout: 1.4, p: [[-124, -206, 116], [-168, -284, 158], [-216, -368, 206]], t: [[2, -2, 36], [0, 6, 40], [-6, 0, 42]], f: [37, 32], ap: .004, T: [['bangla', .8, 12, 30], ['credit', 3.6, 12, 0]] },
];
/** Seconds over which shot i blends over the one before it: both run at the same time meanwhile */
export const fade = (i) => i > 0 && i < FILM.length ? FILM[i].x ?? .8 : 0;
/** When every shot begins, and the length of the whole film */
export const starts = () => { const at = []; let t = 0; FILM.forEach((f, i) => { t -= fade(i); at.push(t); t += f.sec; }); return { at, total: t }; };
/** How far the new shot covers the old one, 0..1, at its second q */
export const cover = (i, q) => { const x = fade(i); return x ? io(clamp(q / x, 0, 1)) : 1; };

const len = (a, b) => Math.hypot(...a.map((x, i) => x - b[i]));
function curve(P) {          // smooth line through all points, even speed: a table of its length
  if (P.length === 1) return () => P[0]; if (P.length === 2) return (u) => P[0].map((x, i) => lerp(x, P[1][i], u));
  const n = P.length - 1, at = (v) => { const k = Math.min(n - 1, Math.floor(v)), t = v - k, b = P[k], c = P[k + 1], a = P[k - 1] || b.map((x, i) => 2 * x - c[i]), d = P[k + 2] || c.map((x, i) => 2 * x - b[i]); return b.map((x, i) => .5 * (2 * x + (c[i] - a[i]) * t + (2 * a[i] - 5 * x + 4 * c[i] - d[i]) * t * t + (3 * x - a[i] - 3 * c[i] + d[i]) * t * t * t)); };
  const N = 160, L = [0]; for (let i = 1, q = at(0); i <= N; i++) { const r = at(i / N * n); L.push(L[i - 1] + len(q, r)); q = r; }
  const f = (u) => { const s = u * L[N]; let i = 1; while (i < N && L[i] < s) i++; return (i - 1 + (s - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1])) / N; }, g = (u) => at(Math.min(n - 1e-6, f(u) * n)); g.f = f; g.at = (v) => at(Math.min(n - 1e-6, v * n)); return g;
}
const steps = (A, u) => { if (!Array.isArray(A)) return A; const n = A.length - 1, k = Math.min(n - 1, Math.floor(u * n)); return lerp(A[k], A[k + 1], n > 1 ? io(u * n - k) : u); };
const shown = new Map();
/** Where the camera is at second q of a shot: { p, t, fov, roll, focus, hour, fade } */
export function pose(s, q) {
  let c = shown.get(s); if (!c) shown.set(s, c = { p: curve(s.p), t: curve(s.t) });
  const u0 = clamp(q / s.sec, 0, 1), u = s.out ? 1 - Math.pow(1 - lerp(u0, io(u0), .3), s.out) : lerp(u0, io(u0), .55), p = c.p(u), t = c.p.f && s.t.length === s.p.length ? c.t.at(c.p.f(u)) : c.t(u);
  return { p, t, fov: steps(s.f, u), roll: steps(s.roll || 0, u) * Math.PI / 180, ex: steps(s.ex || 1, u), focus: s.focus ? lerp(s.focus[0], s.focus[1], io(u0)) : len(p, t), hour: Array.isArray(s.hour) ? lerp(s.hour[0], s.hour[1], io(clamp((u0 - .12) / .7, 0, 1))) : s.hour, fade: Math.min(1, s.fin ? q / s.fin : 1, s.fout ? Math.max(0, (s.sec - q) / s.fout) : 1) };
}
/** Words of this shot: [[name, how far they are drawn 0..1, metres still to rise], ...] */
export const words = (s, q) => (s.T || []).map(([n, a, b, rise]) => { const k = clamp((q - a) / (rise ? 2.4 : 1.2), 0, 1), e = 1 - Math.pow(1 - k, 3); return [n, rise ? Math.min(1, k * 6) : e, rise ? -rise * (1 - e) : 0, q >= a && q < b]; }).filter((x) => x[3]);
