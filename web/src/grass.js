// The lawns. Near the camera every blade of grass is a shape of its own; farther away the ground carries a picture of the same blades seen from above, made here
// when the page opens, so both have the same colours and nothing has to be downloaded.
// The lawns are cut into squares of 3 m. All squares share one set of 8192 tufts (7 blades each), but each square shifts, turns and mixes them in its own way, so no two
// look alike. Blades gather around randomly strewn points (clump), as grass does; noise on a square net would let them stand in rows. A map drawn from the
// real lawn shapes says where grass grows, how high the ground is there and which kind of lawn it is, a second one how much light arrives.
import * as THREE from 'three'; import * as S from './shaders.js';
const SIDE = 3, TUFTS = 8192, BLADES = 7, POOL = 200, KIND = { turf: 0, grass: 1, rough: 2, field: 3 }, REGIONS = [['turf'], ['grass', 'rough'], ['field']];
const u = (v) => ({ value: v });

// ------------------------------------------------------------------ from above: where the lawns are, and their light
const mapVert = S.COMMON + S.BAKED + /* glsl */`
in vec4 position; in vec4 l0; in vec4 l1; in vec4 l2; uniform vec3 uOrg; uniform float uStep; uniform vec4 uReg; uniform vec2 uZ; out vec3 vP; out vec3 vA;
void main(){ vP=position.xyz*uStep+uOrg; vA=baked(l0,l1,l2); gl_Position=vec4((vP.xy-uReg.xy)*uReg.zw*2.-1.,1.-2.*(vP.z-uZ.x+.2)/(uZ.y+.65),1.); }          // only what lies within 45 cm above the lawn is drawn, the highest wins`;
const maskFrag = `precision highp float; in vec3 vP; uniform vec2 uZ; uniform float uKind; layout(location=0) out vec4 o; void main(){ o=uKind<0.?vec4(0.):vec4(1.,(vP.z-uZ.x)/uZ.y,uKind*.25,1.); }`;
const litFrag = S.COMMON + /* glsl */`
in vec3 vP; in vec3 vA; uniform sampler2D uGMap; uniform vec4 uGK; uniform float uKind; layout(location=0) out vec4 o;
void main(){ vec3 a=vA+(1.-uNight)*vec3(.030,.029,.027); if(uKind>.5){ vec3 m=texture(uGMap,(vP.xy-uGK.xy)/uGK.z+.5).rgb; a=max(m*m*uGK.w,(uZen*.6+uHor*.4)*.035); } o=vec4(a,1.); }`;

// ------------------------------------------------------------------ blades. position: side -1..1, way along the blade 0..1, number of the blade in its tuft
const bladeVert = S.COMMON + 'invariant gl_Position;\n' + S.SKY + S.LAWN + /* glsl */`
in vec3 position; in vec4 q0; uniform vec4 uTile, uReg, uShK; uniform vec2 uZ; uniform float uPx, uWind; uniform sampler2D tMask, tLit; uniform sampler2DShadow uShN; uniform mat4 uShNM;
out vec3 vP; out vec3 vN; out vec3 vL; out vec3 vC; out vec4 vB;
// the nearest of the points strewn over the lawn. xy: way to it, z and w: two random numbers of its own. wrap: after how many cells the net repeats, 0 never
vec4 clump(vec2 p,float size,float wrap){ vec2 q=p/size,i=floor(q),to=vec2(0.),id=vec2(0.); float d=99.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 c=i+vec2(float(x),float(y)),k=wrap>0.?mod(c,wrap):c; vec2 r=c+vec2(h21(k+3.1),h21(k+17.7))-q; float l=dot(r,r)*(.45+1.1*h21(k+41.3)); if(l<d){ d=l; to=r; id=k; } } return vec4(to*size,h21(id+5.9),h21(id+29.3)); }
vec4 h4(vec3 p){ vec4 q=fract(p.xyzx*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
void main(){
  float n=position.z,s=position.x,t=position.y,r=uTile.z;
#ifdef TOP
  vec2 sd=vec2(0.),q=q0.xy;
#else
  vec2 sd=vec2(h21(uTile.xy*.37+1.7),h21(uTile.yx*.41+9.2)),q=fract(q0.xy+sd);
#endif
  vec4 h=h4(vec3(q0.zw*913.7+sd*71.,n*1.7+1.)),g=h4(vec3(q0.wz*617.3+sd*53.,n*2.3+11.)); if(mod(r,2.)>.5) q.x=1.-q.x; if(mod(floor(r*.5),2.)>.5) q.y=1.-q.y; if(r>3.5) q=q.yx;
  float far_=fract(g.z*17.3); vec2 root=uTile.xy+q*3.+(h.xy-.5)*mix(.045,.32,far_*far_);          // some blades stand apart from their tuft
#ifdef TOP
  float inside=1.,z0=0.,kind=0.; vec4 C=clump(root,.125,24.),L=vec4(0.,.042,1.,0.); vec2 edge=vec2(0.);
#else
  vec4 C=clump(root,.125,0.); vec2 uv=(root-uReg.xy)*uReg.zw; vec4 m=textureLod(tMask,uv,0.); float inside=step(.5,m.r)*step(0.,uv.x)*step(uv.x,1.)*step(0.,uv.y)*step(uv.y,1.),z0=uZ.x+m.g/max(m.r,.01)*uZ.y,kind=floor(m.b/max(m.r,.01)*4.+.5);
  vec4 L=lawn(root,kind); vec2 e=vec2(.11,0.); vec2 edge=vec2(textureLod(tMask,uv+e.xy*uReg.zw,2.).r-textureLod(tMask,uv-e.xy*uReg.zw,2.).r,textureLod(tMask,uv+e.yx*uReg.zw,2.).r-textureLod(tMask,uv-e.yx*uReg.zw,2.).r);
#endif
  float mid=length(C.xy),c1=clamp(C.z*.80+.32-mid*2.6,0.,1.),f=uTile.w/8192.;
  float grow=clamp((uTile.w-float(gl_InstanceID))/(.22*uTile.w+1.),0.,1.)*inside*smoothstep(L.x-.10,L.x+.10,g.w+.06);          // the last tufts of a square are small, so none of them pops up; none on bare earth
  float len=L.y*1.30*mix(.58,1.32,h.z)*mix(.70,1.28,c1)*grow;
  // the blade bends over in an arc, away from the middle of its clump, at the edge of the lawn they hang outwards
  float a=(h.w-.5)*3.6+C.w*6.28319; vec2 dir=normalize(vec2(cos(a),sin(a))-C.xy/(mid+.03)*.75-edge*2.2); float sway=uWind*((vn(root*.33+uTime*vec2(.62,.41))-.5)*.55+.10*sin(uTime*2.7+h.x*6.28+root.x*1.9));
  float a0=mix(.10,1.05,g.x),a1=a0+mix(.35,1.50,g.y)+length(edge)*.35+sway,k=a1-a0,b=a0+k*t,x=len/k*(cos(a0)-cos(b)),z=len/k*(sin(b)-sin(a0));
  vec3 P=vec3(root+dir*x,z0+z),T=vec3(dir*sin(b),cos(b)),W=normalize(vec3(-dir.y,dir.x,(h.x-.5)*.9)); vN=normalize(cross(W,T));
  float w=mix(.0084,.0146,g.z)*(kind>2.5?.56:kind>.5?.66:1.),shape=min(1.,1.80*sqrt(max(1.-t,0.)))*(.62+.38*smoothstep(0.,.35,t));          // measured beside a shoe: 4 to 8 cm long, 1 to 1.4 cm broad
#ifndef TOP
  float d=length(uCam-P); w=max(w*clamp(pow(f,-.32),1.,3.2),uPx*d*.95)*step(.001,grow);          // never thinner than a pixel; where fewer are drawn they are broader
#endif
  P+=W*(s*.5*w*shape); vP=P;
  vec3 c=mix(vec3(.047,.138,.0085),vec3(.108,.250,.0145),h.x)*mix(.80,1.20,c1)*L.z; c=mix(c,c*vec3(1.22,1.05,.80),fract(C.w*7.13)*.45); c=mix(c,c*vec3(1.55,1.12,.95),L.w); if(g.x*g.y>.90) c=vec3(.26,.235,.080);          // a few dry ones
#ifndef TOP
  if(kind>2.5) c=mix(c,vec3(.50,.50,.46),fieldLines(root,vec2(.02))*.55);
#endif
  vC=c; vB=vec4(s,t,z/L.y,1.);
#ifdef TOP
  gl_Position=vec4(P.xy/3.*2.-1.,-P.z*4.,1.); vL=vec3(1.);
#else
  vL=textureLod(tLit,uv,0.).rgb; if(uNight<.99){ vec3 p=(uShNM*vec4(P.xy,z0+.05,1.)).xyz; float v=0.,a_=6.2831853*fract(h.y+uFrame*.61803399); for(float i=0.;i<4.;i++){ float r_=sqrt((i+.5)/4.),t_=i*2.3999632+a_; v+=texture(uShN,vec3(p.xy+r_*vec2(cos(t_),sin(t_))*uShK.z,p.z)); } vB.w=v*.25; } else vB.w=0.;
  gl_Position=grow<.02?vec4(0.,0.,-9.,1.):clip(P);
#endif
}`;
const bladeFrag = S.COMMON + S.SKYLIGHT + S.LAWN + /* glsl */`
in vec3 vP; in vec3 vN; in vec3 vL; in vec3 vC; in vec4 vB; layout(location=0) out vec4 o;
#ifdef TOP
layout(location=1) out vec4 o1;
#endif
void main(){ float t=vB.y,h=clamp(vB.z,0.,1.); vec3 N=normalize(vN),alb=vC*mix(.60,1.22,t); alb=mix(alb,alb*vec3(1.55,1.24,1.15),smoothstep(.50,1.,t)*.75); alb*=1.+.16*(1.-smoothstep(.0,.30,abs(vB.x))); float occ=mix(.15,1.,smoothstep(-.05,.95,h));
#ifdef TOP
  N*=N.z<0.?-1.:1.; o=vec4(alb*occ,clamp(vB.z*.7,0.,1.)); o1=vec4(N.xy*.5+.5,0.,1.);
#else
  vec3 V=normalize(uCam-vP); N*=dot(N,V)<0.?-1.:1.; float self=exp(-1.15*(1.-h)/max(uSunDir.z,.30)),vis=vB.w*self,nl=dot(N,uSunDir);
  vec3 c=alb*vL*uAmb*occ*(.80+.25*N.z)+uSunCol*vis*alb*(max(nl,0.)*1.05+vec3(1.25,1.40,.45)*max(-nl,0.)*.80); c+=uSunCol*vis*pow(max(dot(N,normalize(V+uSunDir)),0.),26.)*.045*t+alb*occ*roofLamps(vP);
  o=vec4(haze(c,vP),1.);
#endif
}`;
const downFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA,tB; layout(location=0) out vec4 o; layout(location=1) out vec4 o1; void main(){ o=texture(tA,vUv); vec4 n=texture(tB,vUv); o1=vec4(n.xy+(1.-n.a)*(.5-vec2(.012,.018)),0.,1.); }`;

// 2 triangles for every step along the blade and one for its tip
const tuft = (steps) => { const P = [], I = []; for (let b = 0; b < BLADES; b++) { const o = P.length / 3; for (const t of steps) P.push(-1, t, b, 1, t, b); P.push(0, 1, b); steps.forEach((_, i) => { const k = o + i * 2; if (i < steps.length - 1) I.push(k, k + 1, k + 3, k, k + 3, k + 2); else I.push(k, k + 1, k + 2); }); } return [new Float32Array(P), new Uint16Array(I)]; };

export class Grass {
  constructor(e, parts, man) { this.e = e; this.all = parts; this.parts = parts.filter((p) => p.mat in KIND); this.on = false; this.shift = { uOrg: u(new THREE.Vector3(...man.campus.org)), uStep: u(man.campus.step) }; }
  // called once, when the campus is already on the screen
  grow() {
    const e = this.e, half = e.floatOk ? THREE.HalfFloatType : THREE.UnsignedByteType, raw = (v, f, uni, def = {}, o = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: v, fragmentShader: f, defines: def, uniforms: { ...e.U, ...uni }, side: THREE.DoubleSide, ...o });
    const Q = new Uint16Array(TUFTS * 4); { let z = 7; const R = () => (z = z * 16807 % 2147483647) / 2147483647; for (let i = 0; i < TUFTS; i++) { const j = 1.7 / Math.sqrt(i + 1), at = (k) => (i * k + (R() - .5) * j + 9) % 1 * 65535; Q[i * 4] = at(.7548776662466927); Q[i * 4 + 1] = at(.5698402909980532); Q[i * 4 + 2] = R() * 65535; Q[i * 4 + 3] = R() * 65535; } }          // spread without big gaps, however few of them are drawn, but with so much chance in it that they never stand in rows
    const q0 = new THREE.InstancedBufferAttribute(Q, 4, true), geo = (steps) => { const [P, I] = tuft(steps), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('q0', q0); g.setIndex(new THREE.BufferAttribute(I, 1)); g.instanceCount = TUFTS; return g; }; this.fine = geo([0, .36, .80]); this.plain = geo([0, .62]);
    this.picture(raw, half); this.regions = []; this.tiles = [];
    for (const names of REGIONS) {
      const P = this.parts.filter((p) => names.includes(p.mat)); if (!P.length) continue; const st = this.shift.uStep.value, og = this.shift.uOrg.value; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (const p of P) { const a = p.g.attributes.position.array; for (let i = 0; i < a.length; i += 4) { const x = a[i] * st + og.x, y = a[i + 1] * st + og.y, z = a[i + 2] * st + og.z; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } }
      x0 -= .3; y0 -= .3; x1 += .3; y1 += .3; const w = x1 - x0, h = y1 - y0, px = Math.max(e.mobile ? .07 : .035, Math.max(w, h) / 4096), reg = new THREE.Vector4(x0, y0, 1 / w, 1 / h), zz = new THREE.Vector2(z0, Math.max(z1 - z0, .01));
      const rt = (k, type, mip) => new THREE.WebGLRenderTarget(Math.ceil(w / k), Math.ceil(h / k), { type, depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, generateMipmaps: mip }), R = { reg, zz, mask: rt(px, THREE.UnsignedByteType, true), lit: rt(.5, half, false), a: new THREE.Scene(), b: new THREE.Scene() };
      for (const p of P) for (const [sc, f] of [[R.a, maskFrag], [R.b, litFrag]]) { const o = new THREE.Mesh(p.g, raw(mapVert, f, { ...this.shift, uReg: u(reg), uZ: u(zz), uKind: u(KIND[p.mat]) }, {}, sc === R.b ? { depthTest: false, depthWrite: false } : {})); o.frustumCulled = false; sc.add(o); }
      { const m = raw(mapVert, maskFrag, { ...this.shift, uReg: u(reg), uZ: u(zz), uKind: u(-1) }); for (const p of this.all) if (!(p.mat in KIND)) { const o = new THREE.Mesh(p.g, m); o.frustumCulled = false; o.renderOrder = 1; R.a.add(o); } }          // no grass where slabs, kerbs or benches lie on the lawn
      const has = new Map(); for (const p of P) { const a = p.g.attributes.position.array, ix = p.g.index.array; for (let i = 0; i < ix.length; i += 3) { let ax = 1e9, bx = -1e9, ay = 1e9, by = -1e9, z = 0; for (let k = 0; k < 3; k++) { const j = ix[i + k] * 4, x = a[j] * st + og.x, y = a[j + 1] * st + og.y; ax = Math.min(ax, x); bx = Math.max(bx, x); ay = Math.min(ay, y); by = Math.max(by, y); z += (a[j + 2] * st + og.z) / 3; } for (let m = Math.floor(ax / SIDE); m <= Math.floor(bx / SIDE); m++) for (let n = Math.floor(ay / SIDE); n <= Math.floor(by / SIDE); n++) { const k = m + ',' + n; if (!has.has(k)) has.set(k, { x: m * SIDE, y: n * SIDE, z, R, turn: ((m * 7 + n * 13) % 8 + 8) % 8, d: 0 }); } } }
      this.tiles.push(...has.values()); this.regions.push(R); { const t = new THREE.WebGLRenderTarget(R.mask.width, R.mask.height, { depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.put(R.a, t); e.pass(e.P.copy, R.mask, { tA: t.texture }); t.dispose(); delete R.a; }
    }
    const uni = this.uni = { uTile: u(new THREE.Vector4()), uReg: u(new THREE.Vector4()), uZ: u(new THREE.Vector2()), tMask: u(null), tLit: u(null), uPx: u(.001) }, m = raw(bladeVert, bladeFrag, uni); this.pool = [];
    for (let i = 0; i < POOL; i++) { const o = e.add(this.plain, m, null, 'grass', 4); o.userData.off = true; o.visible = false; o.onBeforeRender = (r, s, c, g) => { const t = o.tile; uni.uTile.value.set(t.x, t.y, t.turn, t.n); uni.uReg.value.copy(t.R.reg); uni.uZ.value.copy(t.R.zz); uni.tMask.value = t.R.mask.texture; uni.tLit.value = t.R.lit.texture; g.instanceCount = Math.ceil(t.n); m.uniformsNeedUpdate = true; }; this.pool.push(o); }
    this.sphere = new THREE.Sphere(new THREE.Vector3(), SIDE * .75); this.frustum = new THREE.Frustum(); this.mat4 = new THREE.Matrix4(); this.on = true; this.light();
  }
  put(scene, rt) { const r = this.e.r; r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(scene, this.e.fsCam); r.setRenderTarget(null); }
  light() { if (this.on) for (const R of this.regions) this.put(R.b, R.lit); }
  // a square of 3 m seen from straight above, without seams: colour and height, and which way the blades face
  picture(raw, half) {
    const e = this.e, r = e.r, n = e.mobile ? 512 : 1024, big = new THREE.WebGLRenderTarget(n * 2, n * 2, { count: 2, type: half, depthBuffer: true, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), t = new THREE.Vector4(), m = raw(bladeVert, bladeFrag, { uTile: u(t), uReg: u(new THREE.Vector4()), uZ: u(new THREE.Vector2()), tMask: u(null), tLit: u(null), uPx: u(0) }, { TOP: 1 });
    this.fine.instanceCount = TUFTS; const o = new THREE.Mesh(this.fine, m), s = new THREE.Scene(); o.frustumCulled = false; s.add(o); const time = e.U.uTime.value; e.U.uTime.value = 0; r.setRenderTarget(big); r.setClearColor(new THREE.Color(.012, .018, .007), 0); r.clear(); for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++) { t.set(x * SIDE, y * SIDE, 0, TUFTS); m.uniformsNeedUpdate = true; r.render(s, e.fsCam); } e.U.uTime.value = time;
    const T = this.tex = new THREE.WebGLRenderTarget(n, n, { count: 2, type: half, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: e.maxAniso }); const d = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: S.fsVert, fragmentShader: downFrag, uniforms: { tA: u(big.textures[0]), tB: u(big.textures[1]) }, depthTest: false, depthWrite: false });
    e.fsMesh.material = d; r.setRenderTarget(T); r.render(e.fsScene, e.fsCam); r.setRenderTarget(null); big.dispose(); d.dispose(); m.dispose(); e.lawnTex.c.value = T.textures[0]; e.lawnTex.n.value = T.textures[1]; e.lawnTex.k.value = 1;
  }
  // which squares are near enough and in the picture, and how many of their tufts each one shows. q: how fast the computer is, about 1
  frame(q) {
    if (!this.pool) return; const e = this.e, c = e.cam.position, zoom = e.cam.projectionMatrix.elements[5], R = .0021 * zoom * e.h * q, far = R * 9, list = []; e.U.uGrassR.value.set(R, this.on ? 1 : 0); this.uni.uPx.value = 2 / (zoom * e.h);
    if (this.on) { this.frustum.setFromProjectionMatrix(this.mat4.multiplyMatrices(e.cam.projectionMatrix, e.cam.matrixWorldInverse)); for (const t of this.tiles) { const d = Math.max(.5, Math.hypot(t.x + SIDE / 2 - c.x, t.y + SIDE / 2 - c.y, t.z - c.z) - SIDE * .5); if (d > far) continue; this.sphere.center.set(t.x + SIDE / 2, t.y + SIDE / 2, t.z); if (!this.frustum.intersectsSphere(this.sphere)) continue; t.d = d; const f = Math.min(1, (R / d) ** 2) * Math.min(1, (far - d) / (far * .45)); t.n = TUFTS * f; if (t.n > 6) list.push(t); } if (list.length > POOL) list.sort((a, b) => a.d - b.d).length = POOL; }
    this.pool.forEach((o, i) => { const t = o.tile = list[i]; o.userData.off = !t; o.visible = !!t; if (t) o.geometry = t.d < R * 1.6 ? this.fine : this.plain; });
  }
}
