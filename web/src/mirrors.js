// What the glass of the campus reflects. Each entry is a picture of the surroundings taken from just in front of one group of panes
// (tools/mirrors.mjs, made with this viewer), 180 degrees wide and from 50 degrees below to 70 degrees above the horizon.
// p: where it was taken, f: the way the panes face, b: the room around it (x0 y0 z0 x1 y1 z1), so that the reflection shifts correctly along a wall.
const UNDER = [-58, -46, 0, 31.2, 5.6, 12.35], BAY = (c) => [-40.5 + 27 * c - 8.6, -60, 12.35, -40.5 + 27 * c + 8.6, 60, 90];
export const BIG = 9;          // the first ones get four times the pixels
export const MIRRORS = [
  { p: [-38.2, 4.0, 3.0], f: [0, -1], b: UNDER }, { p: [-13.4, 4.0, 3.0], f: [0, -1], b: UNDER },          // halls, south
  { p: [-20, 49.9, 3.5], f: [0, 1], b: [-90, 48.3, -.4, 90, 80, 60] },                                      // halls, north
  { p: [28.1, -31.5, 8.5], f: [-1, 0], b: [-58, -62, -.2, 28.5, 5, 12.35] },                                  // glass room over the pond
  { p: [52.9, -22.5, 8.5], f: [1, 0], b: [52.4, -90, 0, 97, 65, 90] },                                        // glass room over the drive
  { p: [15.5, -32, 29], f: [-1, 0], b: [-80, -90, 0, 20, -23, 300] }, { p: [-13.5, -30, 29], f: [0, -1], b: [-80, -95, 0, 20, -24, 300] },          // both sides of the south court
  { p: [40.5, -67.5, 28], f: [0, -1], b: [-80, -150, 0, 130, -62, 300] }, { p: [0, 59, 28], f: [0, 1], b: [-95, 53, 0, 95, 175, 300] },          // south and north front
  { p: [68, -10, 30], f: [1, 0], b: [60, -95, 0, 140, 75, 300] }, { p: [-63, 15, 28], f: [-1, 0], b: [-140, -95, 0, -60, 75, 300] },          // east and west side
  ...[0, 1, 2, 3].flatMap((c) => [{ p: [-40.5 + 27 * c - 7.4, c > 2 ? -5 : 18, 31], f: [1, 0], b: BAY(c) }, { p: [-40.5 + 27 * c + 7.4, c > 2 ? -5 : 18, 31], f: [-1, 0], b: BAY(c) }]),          // across the gardens between the towers
  { p: [25, 62.5, 4], f: [0, -1], b: [-80, 51, 0, 95, 66, 60] },                                            // annex, south
];
export const MIRROR_MAX = { morning: 3, afternoon: 3, sunset: 2, night: .8 };          // brightest value a picture holds
const v = (a) => `vec${a.length}(${a.map((x) => x.toFixed(3)).join()})`, n = MIRRORS.length;
// tile of number k in the sheet: x, y, width, height, all from 0 to 1
export const tile = (k) => { if (k < BIG) return [(k % 4) / 4, Math.floor(k / 4) * 680 / 2048, 1 / 4, 680 / 2048]; const j = k - BIG, s = BIG + (j >> 2), q = j & 3; return [(s % 4) / 4 + (q & 1) / 8, (Math.floor(s / 4) * 680 + (q >> 1) * 340) / 2048, 1 / 8, 340 / 2048]; };
export const MIRROR_GLSL = `
uniform sampler2D uMi; uniform vec2 uMiK;
const vec3 miP[${n}]=vec3[${n}](${MIRRORS.map((m) => v(m.p))}); const vec2 miF[${n}]=vec2[${n}](${MIRRORS.map((m) => v(m.f))}); const vec3 miA[${n}]=vec3[${n}](${MIRRORS.map((m) => v(m.b.slice(0, 3)))}); const vec3 miB[${n}]=vec3[${n}](${MIRRORS.map((m) => v(m.b.slice(3)))}); const vec4 miT[${n}]=vec4[${n}](${MIRRORS.map((m, k) => `vec4(${tile(k).map((x) => x.toFixed(6))})`)});
// which picture belongs to a pane at P that faces N; -1: none, the open sky and the city
int mirrorOf(vec3 P,vec3 N){ vec3 q=P+N*.7; bool e=N.x>.5,w=N.x<-.5,s=N.y<-.5,n=N.y>.5;
  if(q.y>58.5) return s?${n - 1}:-1;
  if(q.z<12.4){ if(s) return q.y<-40.?7:q.y<-10.?6:q.x<-27.?0:1; if(n) return q.y>40.?2:q.x>40.?4:3; return e?(q.x>40.?4:-1):(q.x<30.?3:-1); }
  float c=floor((q.x+54.)/27.); if(abs(q.x+40.5-27.*c)<8.7&&c>-.5&&c<3.5&&q.y<53.&&q.y>(c>2.5?-60.:-15.)&&(e||w)) return 11+int(c)*2+(w?1:0);
  if(w) return q.x<-45.?10:q.y<-14.?5:-1; if(e) return q.x>50.?9:-1; if(s) return q.x>19.&&q.y<-45.?7:6; return q.y>40.?8:-1; }
vec3 mirrorAt(vec3 P,vec3 N,vec3 R,float rough){ int k=uMiK.x>.5?mirrorOf(P,N):-1; if(k<0) return envAt(R,rough);
  vec3 iv=1./(R+vec3(lessThan(abs(R),vec3(1e-4)))*2e-4),t=max((miA[k]-P)*iv,(miB[k]-P)*iv); vec3 d=P+R*max(min(t.x,min(t.y,t.z)),.5)-miP[k]; d=normalize(d); vec2 f=miF[k]; vec4 T=miT[k];
  vec2 u=vec2(atan(dot(d.xy,vec2(-f.y,f.x)),dot(d.xy,f))/3.14159265+.5,(asin(clamp(d.z,-1.,1.))+.872665)/2.094395); vec2 m=vec2(1.5/4096.,1.5/2048.)/T.zw; vec3 c=textureLod(uMi,T.xy+clamp(u,m,1.-m)*T.zw,min(rough*6.,1.2)).rgb; return c*c*uMiK.y; }
`;
