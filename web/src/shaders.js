// All GLSL. World is Z-up, metres, campus frame. "amb" is the baked light (sky + every bounce), the sun is added here.
export const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DShadow;
uniform mat4 projectionMatrix, viewMatrix; uniform vec3 cameraPosition; uniform vec2 uMirror;
#define uCam vec3(cameraPosition.xy,mix(cameraPosition.z,2.*uMirror.y-cameraPosition.z,uMirror.x))
vec4 clip(vec3 P){ P.z=mix(P.z,2.*uMirror.y-P.z,uMirror.x); return projectionMatrix*viewMatrix*vec4(P,1.); }
uniform vec3 uSunDir, uSunCol, uZen, uHor, uGlow; uniform vec4 uMix, uMaxL; uniform float uNight, uTime, uFrame, uHaze, uSkyB;
// by day the ramps run down into darkness: light fades towards each opening and is gone a few metres inside (at night the tunnel lamps are on)
float tunnel(vec3 P){ float k=1.; if(P.z<-.62){ if(P.y>-71.9&&P.y<-63.2&&P.x>32.&&P.x<68.){ k=1.-.72*smoothstep(67.,54.6,P.x)*smoothstep(-1.2,-5.2,P.z); if(P.x<54.32) k=mix(.17,.004,smoothstep(54.3,48.,P.x)); }
  else { float e=P.x>54.7&&P.x<59.1?P.y-26.99:P.x>61.9&&P.x<66.4?P.y+9.14:-99.; if(e>-12.&&e<12.){ k=1.-.70*smoothstep(-11.,-.2,e)*smoothstep(-.7,-3.0,P.z); if(e>.04) k=mix(.17,.004,smoothstep(0.,4.5,e)); } } } return mix(k,1.,uNight); }
`;
const INV = 'invariant gl_Position;\n';
const SKY = /* glsl */`
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
uniform sampler2D uNoise;
float vn(vec2 p){ return clamp(texture(uNoise,p*.0625+.31).r*1.7-.33,0.,1.); }
float fbm(vec2 p){ return texture(uNoise,p*.0625).r; }
vec3 skyBase(vec3 d){ float h=max(d.z,0.); vec3 c=mix(uHor,uZen,pow(clamp(h*1.25,0.,1.),.52)); float s=max(dot(d,uSunDir),0.); float s2=s*s,s8=s2*s2*s2*s2; return (c+uGlow*(s8*.30+pow(s,90.)*.55))*uSkyB; }
`;
const LIGHT = /* glsl */`
uniform sampler2DShadow uShN, uShF; uniform mat4 uShNM, uShFM; uniform vec4 uShK; uniform samplerCube uEnv; uniform float uEnvLod, uClipZ, uTaps, uAmb;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
vec2 vogel(float i,float n,float a){ float r=sqrt((i+.5)/n),t=i*2.3999632+a; return r*vec2(cos(t),sin(t)); }
float sunVis(vec3 P,vec3 N,float taps){
  vec3 q=(uShNM*vec4(P+N*uShK.x,1.)).xyz; float a=6.2831853*fract(ign(gl_FragCoord.xy)+uFrame*.61803399),s=0.;
  if(all(lessThan(abs(q-.5),vec3(.494)))){ taps=min(taps,uTaps); for(float i=0.;i<taps;i++) s+=texture(uShN,vec3(q.xy+vogel(i,taps,a)*uShK.z,q.z)); return s/taps; }
  q=(uShFM*vec4(P+N*uShK.y,1.)).xyz; if(any(greaterThan(abs(q-.5),vec3(.496)))) return 1.;
  for(float i=0.;i<4.;i++) s+=texture(uShF,vec3(q.xy+vogel(i,4.,a)*uShK.w,q.z)); return s*.25; }
vec3 envAt(vec3 d,float rough){ return textureLod(uEnv,d,rough*uEnvLod).rgb; }
float D_(float a,float nh){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(3.14159*d*d); }
float G_(float a,float nv,float nl){ float k=a*.5; return .25/((nv*(1.-k)+k)*(nl*(1.-k)+k)); }
vec3 surf(vec3 alb,float rough,float metal,float f0,vec3 N,vec3 V,vec3 amb,float vis,float occ){
  amb*=uAmb; float nv=clamp(dot(N,V),.02,1.),nl=max(dot(N,uSunDir),0.); vec3 F0=mix(vec3(f0),alb,metal),dif=alb*(1.-metal);
  vec3 H=normalize(V+uSunDir); float a=max(rough*rough,.004),fr=pow(1.-max(dot(V,H),0.),5.); vec3 F=F0+(1.-F0)*fr;
  vec3 c=dif*amb+uSunCol*nl*vis*(dif+min(F*D_(a,max(dot(N,H),0.))*G_(a,nv,nl)*3.14159,vec3(24.)));
  vec3 R=reflect(-V,N); vec3 Fe=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.); return c+Fe*envAt(R,rough)*occ; }
vec3 haze(vec3 c,vec3 P){ vec3 d=P-uCam; float l=length(d); d/=l; float k=uHaze*(1.+.8*exp(-max(uCam.z,0.)/160.)); float f=1.-exp(-pow(l*k,1.35)); vec3 h=skyBase(normalize(vec3(d.xy,max(d.z,.015)))); return mix(c,h,f); }
`;
export const SKYLIGHT = SKY + LIGHT;
const BAKED = /* glsl */`
vec3 tint(vec2 c){ vec3 t=vec3(exp2(c.x*4.-2.),1.,exp2(c.y*4.-2.)); return t/dot(t,vec3(.2126,.7152,.0722)); }
vec3 baked(vec4 y,vec4 c,vec4 d){ vec4 L=y*y*uMaxL*uMix; return tint(c.xy)*L.x+tint(c.zw)*L.y+tint(d.xy)*L.z+tint(d.zw)*L.w; }
`;
// ------------------------------------------------------------------ campus surfaces
export const campusVert = COMMON + INV + BAKED + /* glsl */`
in vec4 position; in vec4 normal; in vec4 l0; in vec4 l1; in vec4 l2; uniform vec3 uOrg; uniform float uStep; out vec3 vP; out vec3 vN; out vec3 vA;
void main(){ vec3 P=position.xyz*uStep+uOrg; vP=P; vN=normal.xyz; vA=baked(l0,l1,l2); gl_Position=clip(P); }`;
export const campusFrag = COMMON + SKY + LIGHT + /* glsl */`
in vec3 vP; in vec3 vN; in vec3 vA; layout(location=0) out vec4 o; uniform sampler2D tC, tN, tL; uniform float uTex; uniform vec3 uTexMean; uniform vec4 uBase; uniform vec4 uPBR; uniform sampler2D uGMap,uWMap; uniform vec4 uGK;
vec3 wmap(vec2 p){ vec2 q=(p-vec2(-66.,-78.))/vec2(102.,126.); return any(greaterThan(abs(q-.5),vec2(.499)))?vec3(0.):texture(uWMap,q).rgb; }
float line1(float x,float w){ float f=fwidth(x); float d=abs(fract(x-.5)-.5); return (1.-smoothstep(w,w+f,d))*clamp(1.4-f*1.6,0.,1.); }
vec2 wall(vec3 P,vec3 N){ vec3 a=abs(N); return a.z>.75?P.xy:a.x>a.y?vec2(P.y,P.z):vec2(P.x,P.z); }
void frame(vec3 N,out vec3 T,out vec3 B){ vec3 a=abs(N); T=a.z>.75?vec3(1,0,0):a.x>a.y?vec3(0,1,0):vec3(1,0,0); T=normalize(T-N*dot(T,N)); B=a.z>.75?vec3(0,1,0):vec3(0,0,1); B=normalize(B-N*dot(B,N)); }
vec3 bump(vec3 N,vec2 s,float k){ vec3 T,B; frame(N,T,B); return normalize(N+(T*s.x+B*s.y)*k); }
void main(){
  if(vP.z<uClipZ) discard; vec3 N=normalize(vN),V=normalize(uCam-vP),P=vP; float dist=length(uCam-vP); vec3 amb=(vA+(1.-uNight)*vec3(.030,.029,.027))*tunnel(vP); vec2 uv=wall(P,N);
  vec3 alb=uBase.rgb; float rough=uPBR.x,metal=uPBR.y,f0=uPBR.z,occ=clamp(dot(amb,vec3(.33))/max(dot(uZen+uHor,vec3(.1667)),.004),0.,1.)*.9; vec3 emi=vec3(0.); float taps=TAPS;
#ifdef GROUND
  if(vP.z<.6)
  { vec2 g=(P.xy-uGK.xy)/uGK.z+.5; vec3 m=texture(uGMap,g).rgb; amb=m*m*uGK.w; if(any(greaterThan(abs(g-.5),vec2(.498)))) amb=(uZen*.6+uHor*.4)*.62; amb=max(amb,(uZen*.6+uHor*.4)*.035); occ=clamp(dot(amb,vec3(.33))/max(dot(uZen+uHor,vec3(.1667)),.004),0.,1.); }
#endif
#ifdef TEX
  { vec2 t=uv/uTex; vec3 c=texture(tC,t).rgb; vec3 s=texture(tN,t).rgb; float big=fbm(uv*.11+3.)+.5*fbm(uv*.021); alb=uBase.rgb*c/uTexMean; alb*=.86+.24*big; N=bump(N,(s.rg-.5)*2.,uPBR.w); rough+=.08*(1.-s.b); }
#endif
#if MAT==0
  if(abs(N.z)<.5){ // weathered fair-faced concrete, as in the photos: rain streaks, darkest under the copings, pours that differ a little, algae on the damp side
    float st=fbm(vec2(uv.x*2.3,uv.y*.10)),fine=fbm(vec2(uv.x*6.5+3.,uv.y*.055)),up=smoothstep(10.,50.,P.z); alb*=1.-.26*smoothstep(.50,.80,st)*up;
    float run=exp(-max(49.4-P.z,0.)*.16)*step(12.3,P.z); alb*=1.-.42*smoothstep(.42,.72,fine)*run; float pour=h21(floor(vec2(uv.x/5.05,(P.z-14.)/3.6))); alb*=.955+.09*pour; float jn=1.-smoothstep(.0,.030,abs(fract((P.z-14.)/3.6+.5)-.5)*3.6); alb*=1.-.13*jn*step(13.,P.z);
    float damp=smoothstep(.46,.78,fbm(uv*.42+7.))*(.35+.65*smoothstep(-.1,.8,N.y))*(.35+.65*run); alb=mix(alb,alb*vec3(.62,.68,.55),damp*.75); float foot=smoothstep(.75,.0,P.z+.45*fbm(uv*1.3))*step(-.6,P.z); alb*=1.-.34*foot; }
  else if(N.z>.5) alb*=.90+.18*fbm(P.xy*.8);
#elif MAT==1
  { float g=max(line1(P.x/2.4,.004),line1(P.y/1.2,.008)); alb*=(1.-.42*g)*(.95+.08*h21(floor(vec2(P.x/2.4+.5,P.y/1.2+.5)))); if(uSunDir.z>.05&&uNight<.5){ vec2 w=P.xy+uSunDir.xy/uSunDir.z*(P.z+.2); vec3 k=wmap(w); if(k.g>.4){ float v=sunVis(vec3(w,-.18),vec3(0.,0.,1.),2.); vec2 c=w*.55+uTime*vec2(.10,.07); float a=vn(c*2.1+vn(c*1.3-uTime*.12)*2.4),b=vn(c.yx*2.6-uTime*.16+a*1.7); float cau=pow(clamp(1.-abs(a-b)*2.6,0.,1.),3.); emi+=uBase.rgb*uSunCol*uSunDir.z*v*k.g*(.02+.13*cau); } } }
#elif MAT==2
  { float z=P.z; float cb=smoothstep(.19,.16,abs(z-3.12))+smoothstep(.19,.16,abs(z-6.2))+smoothstep(.17,.14,abs(z-9.32)); float st=fbm(vec2(uv.x*3.1,uv.y*.14)),bl=0.; for(int k=0;k<3;k++){ float b=k==0?2.93:k==1?6.01:9.15; bl+=step(z,b)*exp(-max(b-z,0.)*1.9); }
    if(abs(N.z)<.5){ alb*=.90+.20*fbm(uv*.33+2.); alb*=1.-.34*bl*smoothstep(.40,.74,st); alb=mix(alb,alb*vec3(.56,.60,.50),smoothstep(1.05,.05,z+.7*fbm(uv*.9+4.))*.8*step(-.5,z)); alb=mix(alb,vec3(.40,.37,.32)*(1.-.24*smoothstep(.45,.75,st)),clamp(cb,0.,1.)); } }
#elif MAT==3
  { vec2 q=vec2(uv.x/.225,uv.y/.37); vec2 f=fract(q); float w=fwidth(q.x)+fwidth(q.y); float s=smoothstep(.26-w,.26+w,abs(f.x-.5))+smoothstep(.39-w,.39+w,abs(f.y-.5)); s=mix(clamp(s,0.,1.),.58,clamp(w*1.3,0.,1.)); alb*=.88+.22*fbm(uv*.4+2.); alb=mix(alb,alb*vec3(.58,.62,.50),smoothstep(.95,.05,P.z+.6*fbm(uv*.9+4.))*.75*step(-.5,P.z)); emi+=uNight*(1.-s)*vec3(1.,.62,.30)*.035; alb*=mix(.10,1.,s); occ*=s; }
#elif MAT==4||MAT==5
  { // glass: dark rooms behind, blinds here and there, lit rooms at night
    vec2 c=vec2(uv.x/1.49,(P.z-13.92)/3.62); vec2 id=floor(c); float r=h21(id+floor(P.yx*.02)*7.); float r2=h21(id*1.7+3.1); vec3 T,B; frame(N,T,B); vec2 pv=vec2(dot(V,T),dot(V,B))/max(dot(V,N),.12);
    float room=.35+.65*fbm((uv-pv*1.6)*.9); alb=mix(vec3(.020,.026,.027),vec3(.10,.115,.11),smoothstep(.55,1.,r)*room); alb=mix(alb,vec3(.33,.32,.29),step(.90,r2)*step(fract(c.y),.55)*.8); rough=.05; f0=.055;
    #if MAT==5
      alb=mix(vec3(.018,.026,.027),vec3(.05,.085,.085),smoothstep(.3,.8,fbm((uv-pv*2.2)*.6)));
    #endif
    N=normalize(N+(vec3(h21(id),h21(id+9.),h21(id+5.))-.5)*.018); occ=max(occ,.55);
    float on=0.; vec3 lc=mix(vec3(1.,.66,.34),vec3(1.,.78,.52),r); float st=id.y,ax=abs(N.x),ty=min(min(abs(P.x+54.),abs(P.x+27.)),min(min(abs(P.x),abs(P.x-27.)),abs(P.x-54.)));
    if(P.z<12.35){ if(P.y>62.){ on=step(.52,h21(floor(vec2(uv.x/4.2,P.z/3.62))+3.))*.75; lc=vec3(.86,.94,1.); room=1.; } else { // the lit halls: galleries, columns, ceiling lights and a warm back wall seen through the glass
      vec2 q=vec2(uv.x-pv.x*5.5,P.z-pv.y*5.5); float fz=q.y<3.3?q.y/3.3:q.y<6.35?(q.y-3.3)/3.05:q.y<9.5?(q.y-6.35)/3.15:(q.y-9.5)/2.85; float sl=smoothstep(.90,.96,fz)+(q.y>3.3?(1.-smoothstep(.02,.05,fz)):0.); float col_=smoothstep(.46,.475,abs(fract(q.x/5.4)-.5)); float bal=(q.y>3.3&&fz<.34)?.55*step(.5,fract(q.x*5.5)):0.; float lights=smoothstep(.12,.04,length(vec2(fract(q.x/1.8)-.5,(fz-.86)*3.)))*2.2; float wl=.45+.55*fbm(q*.55+3.); on=.62; room=(1.-.80*clamp(sl,0.,1.))*(1.-.65*col_)*(1.-bal)*wl*(.55+.6*fz)+lights*.6; lc=mix(vec3(1.,.93,.80),vec3(1.,.80,.58),smoothstep(.45,.75,fbm(q*.21))); } }              // annex rooms, lit halls
    else if(ty<4.6&&ax<.5){ float s=h21(vec2(st,floor(P.x/27.+.5)*3.+step(0.,P.y)*7.)); on=step(.46,s)*step(.14,h21(id*2.1+4.))*(.70+1.05*s)*smoothstep(.98,.55,fract(c.y)); }                             // rooms behind the concrete grilles: some storeys glow
    else if(ax>.5&&abs(P.x)>58.8){ float q=h21(vec2(st,floor(uv.x/3.2)*5.)); bool slit=P.y>47.||P.y<-52.||(P.x<0.&&P.y<-14.); if(slit){ on=mod(floor(uv.x/1.33),4.)<1.?1.:step(.72,q)*.9; lc=vec3(1.,.90,.72); } else if(P.x<0.) on=abs(st-2.)<.5?1.:step(.93,q)*.4; else on=step(.86,q)*.55; }   // stairwells shine on every storey, one storey of the green wall is lit
    else { on=step(.30,h21(vec2(floor(uv.x/3.),st*2.+3.)))*(.55+.45*h21(id+2.)); lc=mix(vec3(1.,.93,.80),vec3(.80,.92,1.),step(.62,h21(id*1.3+6.))); }
    #if MAT==5
      if(P.z>12.35){ on=.085; lc=vec3(.55,.95,.88); }
    #endif
    float dots=0.; if(P.z>12.35&&on>.3){ vec2 g=vec2(uv.x/1.5-pv.x*.9,fract(c.y)*3.62-pv.y*.9); vec2 e=vec2(fract(g.x)-.5,g.y-2.55); dots=smoothstep(.10,.03,length(e*vec2(1.5,1.)))*1.6; }                      // round ceiling lights seen through the glass
    float ceilg=.35+.9*smoothstep(0.,.9,fract(c.y-pv.y*.12)); emi=uNight*on*(ceilg*room*.42+dots*.8)*lc; }
#elif MAT==6
  { float j=line1(uv.x/.746+.5,.012); float r=h21(floor(vec2(uv.x/.746+.5,P.z/2.2))); alb*=(.90+.20*r)*(1.-.5*j); }
#elif MAT==7
  { float x=uv.x/.17,f=fwidth(x); float k=clamp(1.3-f*1.5,0.,1.); float s=sin(x*6.2831853); vec3 T,B; frame(N,T,B); N=normalize(N+T*cos(x*6.2831853)*.75*k); alb*=mix(.84,.66+.36*smoothstep(-.6,.6,s),k); }
#elif MAT==8
  { // solar panels: cells, busbars, a slightly different tone per panel
    float xr=mod(P.x+58.4+4.5,9.)-4.5; vec2 p=vec2(abs(xr)/1.06,P.y/1.95); vec2 id=vec2(floor(p.x)+sign(xr)*5.+floor((P.x+62.9)/9.)*20.,floor(p.y)); vec2 c=vec2(fract(p.x)*6.,P.y/.1625); vec2 fw=fwidth(c); float far=clamp(1.6-max(fw.x,fw.y)*2.,0.,1.);
    vec2 d=abs(fract(c)-.5); float gap=max(smoothstep(.455-fw.x,.455+fw.x,d.x),smoothstep(.465-fw.y,.465+fw.y,d.y)); float bus=1.-smoothstep(.0,.035+fwidth(c.x)*3.,abs(fract(c.x*3.)-.5)); float r=h21(id); alb=mix(vec3(.010,.017,.044),vec3(.013,.024,.062),r); alb=mix(alb,vec3(.10,.115,.14),(gap*.55+bus*.10)*far+.045*(1.-far)); rough=.10+.05*r; f0=.045; N=normalize(N+(vec3(h21(id+3.),h21(id+7.),0.)-vec3(.5,.5,0.))*.012); occ=1.; }
#elif MAT==35
  { // steelwork and undersides of the solar roof: uplights stand on every roof column, so at night all of it shines warm
    if(uNight>.01&&P.z>52.6){ float x1=abs(mod(P.x+4.5+148.5,27.)-13.5),x2=abs(mod(P.x-4.5+148.5,27.)-13.5),dx=min(x1,x2),dy=abs(mod(P.y+2.4+94.5,9.)-4.5),h=max(P.z-53.2,1.2); float g=h*h/(dx*dx+dy*dy+h*h)+h*h/(dx*dx+(9.-dy)*(9.-dy)+h*h); float br=fbm(P.xy*vec2(.9,.35))*.5+.75; emi=uNight*mix(vec3(1.,.43,.08),vec3(1.,.62,.23),clamp(g*g,0.,1.))*(.005+.155*g*g*g+.020*g)*br*clamp(.58-.45*N.z,.05,1.); } }
#elif MAT==9
  { if(uNight>.01&&P.z>40.){ float s=0.; for(int k=0;k<6;k++){ float lx=float(k/2)*27.-54.+(k%2==0?-4.5:4.5); for(int j=0;j<2;j++){ vec2 d=P.xy-vec2(lx,j==0?-2.4:33.6); s+=3./pow(dot(d,d)*.45+9.,1.5); } } emi+=alb*uNight*vec3(1.,.90,.72)*(.030+s*3.2); } alb*=.80+.30*fbm(P.xy*.45)+.14*fbm(P.yx*2.1); alb=mix(alb,alb*vec3(1.22,1.06,.72),smoothstep(.55,.80,fbm(P.xy*.16+4.))*.5); }
#elif MAT==10
  { // the hand-painted alpana path: white scrollwork, paisleys in red, blue and yellow
    float w=(fwidth(uv.x)+fwidth(uv.y))*.75,k=clamp(1.25-w*9.,0.,1.),wn=.74+.26*fbm(uv*3.); vec3 g0=alb*.92; float L=0.; vec3 fill=vec3(0.); float fk=0.;
    for(int j=0;j<2;j++){ vec2 q=uv/1.55+vec2(float(j)*.5); vec2 i=floor(q),f=(q-i-.5)*1.55; float r=h21(i+float(j)*17.),a=r*6.28,c=cos(a),s=sin(a); vec2 g=mat2(c,-s,s,c)*f*(h21(i+3.)>.5?vec2(1.,1.):vec2(-1.,1.));
      float th=clamp((g.y+.17)/.60,0.,1.); vec2 b=vec2(g.x-.30*th*th+.05,g.y); float R=mix(.235,.012,pow(th,.72)); float d=length(vec2(b.x,min(g.y+.17,0.)+max(g.y-.43,0.)))-R; float cd=h21(i+9.+float(j)); vec3 pc=cd<.36?vec3(.46,.045,.06):cd<.70?vec3(.04,.15,.30):vec3(.64,.38,.04);
      float in_=1.-smoothstep(-w,w,d+.030); fill=mix(fill,pc,in_); fk=max(fk,in_); L=max(L,(1.-smoothstep(.012,.012+w,abs(d)))*step(g.y,.45)); L=max(L,(1.-smoothstep(.009,.009+w,abs(length(b-vec2(0.,-.17))-.105)))*in_); L=max(L,(1.-smoothstep(.034,.034+w,length(b-vec2(0.,-.17))))*in_);
      vec2 e=f-vec2(.52,.10); float rr=length(e),an=atan(e.y,e.x); float sp=abs(fract((rr/.115)-an/6.2831853)-.5)*.115; L=max(L,smoothstep(.0575-.020-w,.0575-.006,sp+.0)*step(rr,.24)*step(.03,rr)*(1.-fk)); vec2 e2=f+vec2(.50,.46); float r2=length(e2); L=max(L,(1.-smoothstep(.012,.012+w,abs(r2-.15)))*step(-e2.x,.08)); L=max(L,1.-smoothstep(.026,.026+w,length(f-vec2(-.42,.36)))); }
    alb=mix(g0,fill*wn*1.05,fk*k); alb=mix(alb,vec3(.66,.65,.61)*wn,clamp(L,0.,1.)*k); alb=mix(alb,g0*vec3(1.06,.94,.92)*1.08,(1.-k)*.7); }
#elif MAT==36
  { // painted floor of the sunken court (photo from the roof): rows of petals in red, yellow and dark blue with white outlines, curls and a row of scales towards the benches
    vec2 p=P.xy-vec2(25.54,-67.8),b=vec2(3.2,3.13)-abs(p); float e=min(b.x,b.y),w=(fwidth(p.x)+fwidth(p.y))*.45,k=clamp(1.35-w*5.5,0.,1.),wn=.72+.30*fbm(uv*2.6),L=0.,fk=0.; vec3 fill=vec3(0.),g0=alb*(.80+.34*fbm(uv*.8+2.));
    float in0=smoothstep(.60,.66,e); for(int j=0;j<2;j++){ vec2 s=vec2(.60,.40),q=p/s+vec2(float(j)*.5,float(j)*.25); vec2 i=floor(q),f=(q-i-.5)*s; float h=h21(i+float(j)*31.),sd=mod(i.y+i.x,2.)*2.-1.,a=sd*(.62+.35*h),c=cos(a),n=sin(a); vec2 g=mat2(c,-n,n,c)*f; const float l=.232,m=.085,R=(l*l+m*m)/(2.*m); float d=length(vec2(abs(g.x)+R-m,g.y))-R;
      float t=h21(i*1.7+float(j)*5.+3.); vec3 pc=t<.40?vec3(.40,.030,.045):t<.76?vec3(.58,.37,.045):t<.92?vec3(.035,.12,.20):vec3(.12,.24,.16); float a_=(1.-smoothstep(-w,w,d+.012))*in0; fill=mix(fill,pc,a_); fk=max(fk*step(.5,1.-a_)+a_,a_); L=max(L*(1.-a_),(1.-smoothstep(.0105,.0105+w,abs(d)))*in0);
      vec2 o=f-vec2(sd*-.17,.10); float r=length(o),an=atan(o.y,o.x*sd),sp=abs(fract(r/.052-an/6.2831853)-.5)*.052; L=max(L,smoothstep(.026-.013-w,.026-.004,sp)*step(r,.088)*step(.012,r)*(1.-fk)*in0*step(.35,h)); }
    float u=(b.x<b.y?p.y:p.x)/.30,v=fract(u)-.5; vec2 z=vec2(v*.30/.125,(e-.36)/.215); float ds=(length(z)-1.)*.125,row=step(.33,e)*step(e,.66); L=max(L,(1.-smoothstep(.010,.010+w,abs(ds)))*row); float y=(1.-smoothstep(-w,w,ds+.035))*row,h=h21(vec2(floor(u),b.x<b.y?1.:2.)); fill=mix(fill,h<.5?vec3(.07,.21,.24):vec3(.30,.33,.33),y); fk=max(fk,y);
    alb=mix(g0,fill*wn*1.05,fk*k*.94); alb=mix(alb,vec3(.68,.67,.63)*wn,clamp(L,0.,1.)*k); alb=mix(alb,g0*vec3(1.02,.90,.84),(1.-k)*.6*in0); }
#elif MAT==11
  { alb*=.82+.36*fbm(uv*.6); }
#elif MAT==12
  { // running track: seven lanes round two half circles
    float rr=length(vec2(P.x-40.8,(max(P.y-21.4,0.)-max(-35.1-P.y,0.))/.86)),q=(rr-9.9)/1.22,fw=fwidth(q); float l=(1.-smoothstep(.028,.028+fw,abs(fract(q-.5)-.5)))*step(-.2,q)*step(q,7.2); alb*=.92+.12*fbm(uv*2.); alb=mix(alb,vec3(.60,.58,.54),l*.75*clamp(1.4-fw*2.,0.,1.)); }
#elif MAT==14
  { vec2 q=uv/.6; float g=max(line1(q.x,.008),line1(q.y,.008)); alb*=(1.-.35*g)*(.9+.2*h21(floor(q-.5))); }
#elif MAT==15
  { vec2 q=uv*vec2(12.,12.); float g=max(smoothstep(.25,.4,abs(fract(q.x)-.5)),smoothstep(.25,.4,abs(fract(q.y)-.5))); float w=clamp(1.2-fwidth(q.x),0.,1.); alb*=mix(.72,mix(.25,1.,g),w); }
#elif MAT==16
  { emi=vec3(1.,.70,.40)*7.*uNight; }
#elif MAT==17
  { // big garden leaves: a ribbed blade with a paler midrib
    float r=sin(dot(P,vec3(71.,63.,37.))); alb*=.86+.22*vn(P.xy*7.+P.z*5.)+.06*r*clamp(1.4-dist*.12,0.,1.); }
#elif MAT==18
  { // wire mesh and nets: real wires close by, a fine even veil further away
    vec2 q=mat2(.7071,-.7071,.7071,.7071)*uv/uPBR.w; float w=fwidth(q.x)+fwidth(q.y); vec2 f=abs(fract(q)-.5); float lin=max(smoothstep(.43-w,.45,f.x),smoothstep(.43-w,.45,f.y)); float cov=mix(lin,uBase.a,clamp(w*2.2-.2,0.,1.)); if(cov<fract(ign(gl_FragCoord.xy)+uFrame*.61803399)*.96+.02) discard; }
#elif MAT==19
  { // the painted circle in front of the hall: rings of scrollwork, a red rosette in the middle, bright rays outside
    vec2 d=P.xy-vec2(-13.5,-2.); float rr=length(d),an=atan(d.y,d.x),w=fwidth(rr)*1.2; vec3 pv=alb; vec3 red=vec3(.44,.07,.05),blu=vec3(.10,.27,.36),yel=vec3(.56,.40,.09),grn=vec3(.17,.31,.09),wht=vec3(.70,.67,.58); vec3 c=pv;
    #define RING(a,b) (smoothstep(a-w,a+w,rr)*(1.-smoothstep(b-w,b+w,rr)))
    c=mix(c,red,RING(0.,1.55)); c=mix(c,blu,RING(1.68,2.9)); c=mix(c,yel,RING(2.9,3.9)); c=mix(c,grn,RING(3.9,5.0)); c=mix(c,red,RING(5.0,5.35));
    float L=0.; { float p=fract(an/6.2831853*10.)-.5; float pet=length(vec2(p*rr*.62,rr-.86))-.23; L=max(L,1.-smoothstep(.045,.045+w,abs(pet))); L=max(L,(1.-smoothstep(.30,.30+w,rr))*.9); L=max(L,1.-smoothstep(.03,.03+w,abs(rr-1.36))); }
    for(int i=0;i<3;i++){ float r0=i==0?2.29:i==1?3.40:4.45,n=i==0?9.:i==1?13.:17.,h=i==0?.42:.34; float s=an/6.2831853*n; vec2 e=vec2((fract(s)-.5)*6.2831853*r0/n,rr-r0); e.x*=mod(floor(s),2.)<.5?1.:-1.; float l=length(e),q=atan(e.y,e.x); float sp=abs(fract(l/.21-q/6.2831853)-.5)*.21; L=max(L,smoothstep(.105-.045-w,.105-.02,sp)*step(l,h)); L=max(L,1.-smoothstep(.035,.035+w,abs(length(e-vec2(.62*r0*3.1416/n,0.))-.12))); }
    for(int i=0;i<5;i++){ float r0=i==0?1.61:i==1?2.9:i==2?3.9:i==3?5.0:5.35; L=max(L,1.-smoothstep(.035,.035+w,abs(rr-r0))); }
    c=mix(c,wht,L); if(rr>5.38&&rr<6.62){ float s=an/6.2831853*44.,k=mod(floor(s),4.),p=abs(fract(s)-.5); vec3 rc=k<1.?wht:k<2.?red:k<3.?yel:blu; float tip=.46-.36*(rr-5.38)/1.24; c=mix(pv,rc,1.-smoothstep(tip-w,tip+w,p)); }
    float wear=.72+.34*fbm(uv*1.3); vec2 b=uv*vec2(4.,8.); alb=mix(pv,c,clamp(wear,0.,1.)*.92)*(1.-.12*max(line1(b.x,.02),line1(b.y,.02))); }
#elif MAT==20
  { // stone cages, half overgrown
    vec2 q=uv*5.5,i=floor(q),f=fract(q); float m=9.,m2=9.; vec2 id=i; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y),o=vec2(h21(i+g),h21(i+g+7.)); float d=length(g+o-f); if(d<m){ m2=m; m=d; id=i+g; } else m2=min(m2,d); } alb=mix(vec3(.10,.095,.08),vec3(.235,.22,.185)*(.6+.7*h21(id+3.)),smoothstep(.02,.16,m2-m)); alb=mix(alb,vec3(.07,.14,.03),smoothstep(.45,.75,fbm(uv*1.1))*.75); }
#elif MAT==34
  { // concrete grid pavers with grass growing in the holes
    vec2 q=P.xy/.25; q.x+=.5*mod(floor(q.y),2.); vec2 id=floor(q),f=fract(q)-.5; float fw=max(fwidth(q.x),fwidth(q.y)),d=length(f*vec2(1.,1.08)),n=h21(id),h=1.-smoothstep(.27+.05*n-fw*.5,.33+.05*n+fw*.5,d); h=mix(h,.40,clamp(fw*1.8-.55,0.,1.)); float worn=fbm(P.xy*.33+4.); vec3 gr=vec3(.085,.135,.030)*(.65+.7*fbm(P.xy*2.7)),co=alb*(.80+.30*n)*(.80+.35*fbm(P.xy*.9)); alb=mix(co,gr,h*smoothstep(.08,.45,worn+.25)); alb=mix(alb,gr*1.1,smoothstep(.62,.80,worn)*.65); }
#elif MAT==33
  { // driveways and ramps: plain cast concrete, cloudy and a little worn, without any pattern (photos of the gate and the entrance)
    vec2 p=uv; alb*=.79+.27*fbm(p*.16+3.)+.13*fbm(p*.9+11.); alb*=.95+.10*fbm(p*4.7); alb=mix(alb,alb*vec3(.80,.79,.77),smoothstep(.55,.85,fbm(p*.37+21.))*.6); float fw=max(fwidth(p.x),fwidth(p.y)); alb*=mix(1.,.90+.20*h21(floor(p*150.)),clamp(1.2-fw*110.,0.,1.)*.55); }
#elif MAT==31
  { // washed-pebble concrete poured in large panels: joints, uneven panels, damp stains, pebbles close up
    vec2 p=P.xy,q=vec2(p.x/3.6,p.y/2.9+.13),id=floor(q); float g=max(line1(q.x,.0042),line1(q.y,.0052)),r=h21(id),fw=max(fwidth(p.x),fwidth(p.y)); alb*=.93+.14*r; alb*=.72+.50*fbm(p*.21+r*1.2);
    alb=mix(alb,alb*vec3(.66,.65,.62),smoothstep(.52,.80,fbm(p*.62+5.))*.8); alb*=1.-.10*smoothstep(.62,.3,abs(fract(q.y)-.5))*fbm(p*1.9); alb*=1.-.26*g; float dk=smoothstep(.030,.0,min(abs(fract(q.x+.5)-.5)*3.6,abs(fract(q.y+.5)-.5)*2.9)-.03); alb*=1.-.06*dk;
    float k=clamp(1.3-fw*34.,0.,1.); if(k>0.){ vec2 c=p*40.,ci=floor(c); float d=9.,e=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 o=vec2(x,y),h=vec2(h21(ci+o),h21(ci+o+19.)); float l=length(o+h-fract(c)); if(l<d){ d=l; e=h21(ci+o+7.); } } alb*=mix(1.,(.62+.85*e)*(1.-.35*smoothstep(.30,.62,d)),k*.75); } }
#elif MAT==32
  { // weathered red paving bricks in a herringbone, dusty along the middle
    vec2 q=P.xy*mat2(.7071,.7071,-.7071,.7071)/.105; vec2 c=floor(q); float m=mod(c.x+c.y*3.,4.); vec2 b=m<2.?vec2(c.x-m,c.y+40.):vec2(c.x+60.,c.y-(mod(m,2.)>0.?1.:0.)); vec2 f=fract(q); float e1=m<2.?(m<1.?f.x:1.-f.x):min(f.x,1.-f.x),e2=m<2.?min(f.y,1.-f.y):(m<3.?f.y:1.-f.y); float fw=max(fwidth(q.x),fwidth(q.y)); float g=1.-smoothstep(.035,.035+fw+.03,min(e1,e2)); g*=clamp(1.4-fw*1.6,0.,1.);
    alb*=(.72+.56*h21(b))*(1.-.5*g); alb=mix(alb,vec3(.27,.225,.175),smoothstep(.45,.85,fbm(P.xy*.55))*.55); alb*=.82+.34*fbm(P.xy*1.8); }
#elif MAT==21
  { // interlocking zigzag pavers, grey throughout
    vec2 q=uv*vec2(4.55,9.1); q.x+=.18*(abs(fract(q.y*.5)-.5)*4.-1.); float row=floor(q.y); vec2 b=vec2(q.x+.5*mod(row,2.),q.y); float g=max(line1(b.x,.035),line1(b.y,.05)); float r=h21(floor(b)),ms=smoothstep(.52,.78,fbm(P.xy*.42+9.)); alb*=(.80+.34*r)*(1.-.42*g); alb*=.84+.30*fbm(uv*.35); alb=mix(alb,vec3(.055,.085,.022),g*ms*.65); alb*=1.-.14*smoothstep(.55,.85,fbm(P.xy*.8+3.)); }
#elif MAT==22
  { alb*=.80+.28*fbm(P.xy*.55)+.12*fbm(P.yx*2.6); alb=mix(alb,vec3(.23,.20,.12),smoothstep(.66,.86,fbm(P.xy*.23+9.))*.5); }
#elif MAT==23
  { // young lawn: grass with a few thin, trodden places
    float n=fbm(P.xy*.20+2.),m=fbm(P.xy*1.3),k=fbm(P.xy*5.1); alb=mix(vec3(.20,.165,.105)*(.75+.5*m),vec3(.075,.150,.030)*(.62+.55*m+.35*k),smoothstep(.27,.43,n+.30*(m-.5))); alb*=.86+.24*fbm(P.xy*.07+4.); }
#elif MAT==24
  { // the football field: worn earth in the middle and at the goals, faded white lines
    vec2 a=vec2(sin(-.096),cos(-.096)),d=P.xy-vec2(-67.3,-57.2); vec2 l=vec2(dot(d,vec2(a.y,-a.x)),dot(d,vec2(a.x,a.y))); float m=fbm(P.xy*1.2),n=fbm(P.xy*.24+5.); float wear=exp(-dot(l*vec2(.12,.055),l*vec2(.12,.055)))*.75+exp(-pow(length(vec2(l.x*.5,abs(l.y)-17.)),2.)*.10)*.9; alb=mix(vec3(.105,.175,.045)*(.7+.6*m),vec3(.30,.235,.15)*(.8+.4*m),clamp(smoothstep(.45,.95,wear+n*.45),0.,1.)); vec2 fw=fwidth(l)*.8; float L=0.; vec2 q=abs(l); L=max(L,(1.-smoothstep(.05,.05+fw.x,abs(q.x-11.5)))*step(q.y,18.6)); L=max(L,(1.-smoothstep(.05,.05+fw.y,abs(q.y-18.6)))*step(q.x,11.5)); L=max(L,(1.-smoothstep(.05,.05+fw.y,q.y))*step(q.x,11.5)); L=max(L,1.-smoothstep(.05,.05+fw.x,abs(length(l)-3.))); alb=mix(alb,vec3(.60,.60,.55),L*.45*smoothstep(.25,.6,m+.2)); }
#elif MAT==25
  { // unpainted cement plaster with shallow grooves and rain marks
    if(abs(N.z)<.5){ float g=line1(P.z/.905+.1,.012); alb*=1.-.22*g; float st=fbm(vec2(uv.x*1.9,uv.y*.12)); alb*=1.-.20*smoothstep(.5,.82,st); } }
#elif MAT==26
  { // corrugated metal sheet: ribs run down the slope
    vec2 q=abs(N.x)>abs(N.y)?P.yx:P.xy; float x=q.x/.20,f=fwidth(x),k=clamp(1.3-f*1.5,0.,1.); N=normalize(N+vec3(abs(N.x)>abs(N.y)?vec2(0.,1.):vec2(1.,0.),0.)*cos(x*6.2831853)*.42*k); alb*=mix(.92,.84+.16*sin(x*6.2831853),k)*(.86+.24*fbm(uv*.6)); alb*=.94+.10*h21(vec2(floor(q.x/.98),3.)); }
#elif MAT==30
  { // blue tinted, lightly mirrored glass: rooms show through where the sky does not outshine them
    vec3 T,B; frame(N,T,B); vec2 pv=vec2(dot(V,T),dot(V,B))/max(dot(V,N),.12); float zz=P.z; vec2 c=vec2(uv.x/1.25,zz/1.8); vec2 id=floor(c); float r=h21(id); float room=.4+.6*fbm((uv-pv*1.8)*.55); alb=mix(vec3(.004,.016,.021),vec3(.016,.056,.068),room*.8+.2*r); alb=mix(alb,vec3(.30,.31,.29),step(.93,h21(id*1.7+2.))*.35); N=normalize(N+(vec3(h21(id),h21(id+9.),h21(id+5.))-.5)*.022); occ=max(occ,.75);
    float st=floor((zz-13.9)/3.66); float side=step(0.,P.x)*13.,busy=step(.48,h21(vec2(st*3.+1.,side+2.))),seg=h21(vec2(floor(uv.x/5.4),st*2.+7.+side)); float on=mix(step(.90,seg)*.35,step(.18,seg)*(.62+.38*h21(vec2(floor(uv.x/1.8),st))),busy); vec2 g=vec2(uv.x/1.5-pv.x*.9,mod(zz-13.9,3.66)-pv.y*.9); float dots=smoothstep(.10,.03,length(vec2(fract(g.x)-.5,(g.y-2.7))*vec2(1.5,1.)))*1.5; emi=uNight*on*(room*.125+dots*.55)*mix(vec3(1.,.80,.54),vec3(1.,.93,.80),seg); }
#elif MAT==28
  { // brushed concrete slabs, two across the drive, with cut joints
    float g=max(line1(P.x/3.6,.004),line1((P.y+P.x*.02)/2.35+.5,.006)); vec2 id=floor(vec2(P.x/3.6+.5,P.y/2.35)); alb*=(1.-.26*g)*(.95+.09*h21(id)); alb*=.95+.05*sin(P.x*62.)*clamp(1.3-fwidth(P.x*10.),0.,1.); alb*=.88+.24*fbm(uv*.7); }
#elif MAT==27
  { // pressed-tile roofing
    vec2 q=vec2(uv.x/.22,uv.y/.36); float f=fwidth(q.x),k=clamp(1.3-f*1.5,0.,1.); N=normalize(N+vec3(cos(q.x*6.2831853)*.5,0.,0.)*k); alb*=mix(.9,(.80+.2*sin(q.x*6.2831853))*(1.-.35*line1(q.y,.05)),k)*(.88+.2*fbm(uv)); }
#endif
#if MAT==17
  vec3 G=normalize(vN); if(dot(G,V)<0.) G=-G; float sd=dot(G,uSunDir); float vis=uNight<.99?sunVis(P,G*sign(sd+1e-4),taps):0.; vec3 c=surf(alb,.52,0.,.045,G,V,amb,vis,occ*.6)+alb*vec3(1.35,1.45,.45)*uSunCol*max(-sd,0.)*vis*.95+alb*vec3(1.2,1.3,.5)*amb*uAmb*.18;
#else
  if(dot(N,V)<0.) N=normalize(N-V*dot(N,V)*1.05);
  float vis=dot(vN,uSunDir)>0.&&uNight<.99?sunVis(P,normalize(vN),taps):0.;
  vec3 c=surf(alb,clamp(rough,.04,1.),metal,f0,N,V,amb,vis,occ)+emi;
#ifdef FACES
  if(dot(normalize(vN),V)<-.02) c=vec3(30.,0.,0.);
#endif
#if MAT==30
  { vec3 R_=reflect(-V,N); float fr=.13+.87*pow(1.-clamp(dot(N,V),0.,1.),5.); c+=envAt(R_,.05)*occ*(vec3(.17,.33,.36)*(.55+.45*fr)-fr*vec3(.30,.06,-.02)); c=max(c,vec3(0.)); }
#endif
#endif
  o=vec4(haze(c,P),1.); }`;
// ------------------------------------------------------------------ water: mirror picture + depth colour + ripples
export const waterFrag = COMMON + SKY + LIGHT + /* glsl */`
in vec3 vP; in vec3 vN; in vec3 vA; layout(location=0) out vec4 o; uniform sampler2D tN, uMir; uniform float uMirOn; uniform vec2 uRes; uniform sampler2D uGMap,uWMap; uniform vec4 uGK;
float jet(vec2 p){ return texture(uWMap,(p-vec2(-66.,-78.))/vec2(102.,126.)).r; }
void main(){ if(uClipZ>-50.) discard; vec3 P=vP,V=normalize(uCam-P); vec2 a=texture(tN,P.xy*.19+uTime*vec2(.012,.007)).rg-.5,b=texture(tN,P.yx*.43-uTime*vec2(.016,.011)).rg-.5; float cal=.35+.65*vn(P.xy*.13+2.); vec2 s=(a+b*.7)*cal; float d=length(uCam-P);
#ifdef CLEAR
  { float j=jet(P.xy); if(j>.02){ vec2 e=vec2(.42,0.),g=vec2(jet(P.xy+e)-jet(P.xy-e),jet(P.xy+e.yx)-jet(P.xy-e.yx)); float l=length(g); if(l>1e-3) s-=g/l*sin((1.-j)*30.-uTime*7.5)*pow(j,1.6)*1.5*clamp(24./d,0.,1.); } vec2 c=texture(tN,P.xy*1.05+uTime*vec2(-.03,.045)).rg-.5; s+=c*.55*clamp(14./d,0.,1.); }
#endif
  vec3 N=normalize(vec3(-s*.13,1.)); vec2 g=(P.xy-uGK.xy)/uGK.z+.5; vec3 m=texture(uGMap,g).rgb; vec3 amb=m*m*uGK.w; float vis=sunVis(P,vec3(0,0,1),TAPS);
  float F=.02+.98*pow(1.-max(dot(N,V),0.),5.);
#ifdef CLEAR
  // the pools: 0.7 m of milky green water over a pale floor with pipes laid across it, light from the sun rippling over both
  vec3 T=refract(-V,N,.752); float dep=.74,l=dep/max(-T.z,.25); vec2 f=P.xy+T.xy*l; float w=fwidth(f.x)+fwidth(f.y); vec3 fl=vec3(.52,.49,.31)*(.70+.45*fbm(f*.55))*(.88+.2*fbm(f*3.1)); fl=mix(fl,vec3(.16,.22,.08),smoothstep(.52,.80,fbm(f*.17+7.))*.55);
  float p=min(min(abs(f.y+17.5),abs(f.y+31.4)),min(abs(f.x-16.8),abs(f.x-20.6)+step(f.y,-46.)*9.)); p=min(p,min(abs(f.y-22.5),abs(f.x+33.))); fl=mix(fl,vec3(.80,.74,.40),(1.-smoothstep(.055,.055+w,p))*.75); fl=mix(fl,fl*.72,(1.-smoothstep(.0,.16+w,abs(p-.13)))*.5);
  vec2 q=f*.8+uTime*vec2(.13,.09); float ca=vn(q*2.3+vn(q*1.4-uTime*.2)*2.2),cb=vn(q.yx*2.9-uTime*.21+ca*1.5),cau=pow(clamp(1.-abs(ca-cb)*2.4,0.,1.),3.); vec3 sunw=uSunCol*max(uSunDir.z,0.)*vis;
  vec3 ex=exp(-vec3(1.35,.62,.80)*(l+dep*.8)); vec3 milk=vec3(.150,.255,.170)*(amb*1.05+sunw*.62); vec3 body=fl*ex*(amb*1.15+sunw*(.55+1.1*cau))+milk*(1.-exp(-1.25*l));
#else
  amb=max(amb,(uZen*.6+uHor*.4)*.12); vec3 bed=mix(vec3(.012,.036,.014),vec3(.022,.050,.018),fbm(P.xy*.35)); vec3 body=bed*(amb*1.3+uSunCol*max(uSunDir.z,0.)*vis*.8);
#endif
  vec3 R=reflect(-V,N); R.z=abs(R.z);
  vec3 r=envAt(R,.04)*clamp(dot(amb,vec3(.8)),.12,1.); if(uMirOn>.5&&abs(P.z-uMirror.y)<.9){ vec2 q2=gl_FragCoord.xy/uRes+s*.055*clamp(30./d,.25,1.); r=texture(uMir,q2).rgb; }
  vec3 H=normalize(V+uSunDir); float sp=pow(max(dot(N,H),0.),900.)*60.*vis; o=vec4(haze(body*(1.-F)+r*F*1.05+uSunCol*sp*F,P),1.); }`;
// ------------------------------------------------------------------ white city
export const cityVert = COMMON + INV + /* glsl */`
in vec4 position; in vec4 normal;
#ifdef BAKE
in vec4 l0;
#endif
#ifdef WIN
out vec2 vW;
#ifdef RAWUV
in vec3 w;
#elif !defined(BOX)
in vec2 w;
#endif
#endif
#ifdef TREE
in vec3 t0;
#ifdef AO
in float ao; out float vAO;
#endif
#endif
#ifdef BOX
in vec4 b0; in vec2 b1;
#endif
uniform vec3 uOrg; uniform float uStep; out vec3 vP; out vec3 vN; out float vL; out float vH;
void main(){ vec3 P=position.xyz*uStep+uOrg; vec3 N=normal.xyz; vH=1.;
#ifdef BOX
  float a=b0.z*1e-4,c=cos(a),s=sin(a); vec2 h=vec2(b0.w,b1.x)*.01; float H=b1.y*.01; vec2 q=position.xy*h; P=vec3(b0.xy*.125+vec2(c*q.x-s*q.y,s*q.x+c*q.y),position.z*H); vec2 wl=abs(N.x)>.5?vec2(q.y,h.y):vec2(q.x,h.x); N=vec3(c*N.x-s*N.y,s*N.x+c*N.y,N.z); vH=H;
  #ifdef WIN
    float n=floor((wl.y*2.-.7)/2.9); vW=vec2(n<1.||abs(N.z)>.5?-9.:(wl.x/wl.y*.5+.5)*n,P.z/3.15);
  #endif
#elif defined(TREE)
  { float a=dot(t0.xy,vec2(.37,.71)),c=cos(a),s=sin(a),h=t0.z*.01; vec3 q=position.xyz*h*vec3(.9+.2*fract(a),.9+.2*fract(a),1.); 
#ifdef AO
  vAO=ao;
#endif
  P=vec3(t0.xy*.125+vec2(c*q.x-s*q.y,s*q.x+c*q.y),q.z); N=vec3(c*N.x-s*N.y,s*N.x+c*N.y,N.z); vH=h; }
#elif defined(WIN)
  #ifdef RAWUV
    vW=w.xy; vH=w.z;
  #else
    vW=w/1024.-vec2(10.,1.);
  #endif
#endif
#ifdef BAKE
  vec4 L=l0*l0*uMaxL*uMix; vL=L.x+L.y+L.z+L.w;
#else
  vL=-1.;
#endif
  vP=P; vN=N; gl_Position=clip(P); }`;
export const cityFrag = COMMON + SKY + LIGHT + /* glsl */`
in vec3 vP; in vec3 vN; in float vL; in float vH; layout(location=0) out vec4 o; uniform float uAlb, uKind; uniform vec3 uCool, uWarm; uniform sampler2D uGMap, uCMap; uniform vec4 uGK, uCK;
#ifdef WIN
in vec2 vW;
#endif
#ifdef AO
in float vAO;
#endif
vec3 gl2(vec2 p){ vec2 g=(p-uGK.xy)/uGK.z+.5,c=(p-uCK.xy)/uCK.z+.5; vec3 m; float k; if(all(lessThan(abs(g-.5),vec2(.49)))){ m=texture(uGMap,g).rgb; k=uGK.w; } else { vec2 e=clamp(c,.004,.996); m=texture(uCMap,e).rgb; k=uCK.w; float f=smoothstep(.43,.49,max(abs(c.x-.5),abs(c.y-.5))); vec3 far=(uZen*.6+uHor*.4)*.62; return mix(max(m*m*k,far*.05),far,f); } return max(m*m*k,(uZen*.6+uHor*.4)*.03); }
void main(){ if(vP.z<uClipZ) discard; vec3 P=vP,N=normalize(vN),V=normalize(uCam-P); float alb=uAlb,occ=1.,sunK=1.,rough=.82; vec3 emi=vec3(0.); vec3 amb; float skyL=dot(uZen*.6+uHor*.4,vec3(.2126,.7152,.0722));
  float L=vL;
#ifdef FLAT
  amb=gl2(P.xy); L=dot(amb,vec3(.2126,.7152,.0722));
#else
  if(L<0.){ float t=clamp(P.z/max(vH,3.),0.,1.); L=skyL*(abs(N.z)>.5?.96:mix(.16,.62,sqrt(t))+.05*dot(N.xy,uSunDir.xy));
  #ifdef TREE
    L=skyL*mix(.22,.85,clamp(N.z*.5+.5,0.,1.))*mix(.6,1.,t);
    #ifdef AO
      L=skyL*mix(.34,.92,clamp(N.z*.5+.5,0.,1.))*vAO; sunK=smoothstep(.25,.75,vAO);
    #endif
  #endif
  }
#endif
  float g=.93+.10*vn(P.xy*.9+P.z*1.3)+.05*vn((P.xy+P.zz)*9.);
#ifdef WIN
  if(vW.x>-1.&&vW.y>.12&&P.z<vH*50.){ vec2 fw=fwidth(vW); float fade=clamp(1.5-max(fw.x*2.6,fw.y*2.2),0.,1.); vec2 id=floor(vW),f=fract(vW); float sc=3.1; vec2 lo=vec2(.27,.30),hi=vec2(.73,.75); if(id.y<1.){ lo=vec2(.14,.06); hi=vec2(.86,.80); }
    vec3 T=normalize(vec3(-N.y,N.x,0.)); vec2 e=smoothstep(lo-fw*.6,lo+fw*.6,f)*(1.-smoothstep(hi-fw*.6,hi+fw*.6,f)); float in_=e.x*e.y; float dep=.24; vec2 v=vec2(dot(V,T)/3.1,V.z/3.15)/max(dot(V,N),.08); vec2 h=f-v*dep; // point on the recessed pane
    bool side=any(lessThan(h,lo))||any(greaterThan(h,hi)); vec2 s=vec2(dot(uSunDir,T)/3.1,uSunDir.z/3.15)/max(dot(uSunDir,N),.05); vec2 x=h+s*dep; float lit=side?.9:(all(greaterThan(x,lo))&&all(lessThan(x,hi))?1.:0.); float r=h21(id+floor(P.xy*.13));
    float bar=side?0.:max(1.-smoothstep(.012,.012+fw.x,abs(h.x-.5)),1.-smoothstep(.010,.010+fw.y,abs(h.y-.60))); float pane=side?.80:mix(.34+.22*r,.86,bar*.8); float k=in_*fade; alb*=mix(1.,pane,k)*mix(1.,.90,in_*(1.-fade)*0.); L*=mix(1.,side?.75:.62,k); sunK=mix(1.,lit,k); alb*=1.-.11*(1.-fade);
    float slab=1.-smoothstep(.018,.018+fw.y,abs(f.y-.02)); alb*=1.-.13*slab*clamp(1.4-fw.y*5.,0.,1.); if(!side) emi=uNight*k*step(.80,h21(id*1.3+floor(P.xy*.09)))*vec3(1.,.63,.32)*.42*(1.-bar); }
#endif
  alb*=g;
#ifndef FLAT
  amb=L*mix(uWarm,uCool,smoothstep(.02,.62,L/max(skyL,1e-3)));
#endif
  float vis=dot(N,uSunDir)>0.&&uNight<.99?sunVis(P,N,TAPS)*sunK:0.; vec3 A=alb*vec3(1.,.975,.935);
  if(uKind>.5&&uKind<1.5){ float wd=length(uCam-P),rk=clamp(260./wd,.12,1.),pt=vn(P.xy*.011+uTime*.01)*.6+vn(P.yx*.034-uTime*.02)*.4; N=normalize(vec3((vn(P.xy*.6+uTime*.12)-.5)*.05*rk+(vn(P.xy*2.1-uTime*.3)-.5)*.05*rk*rk,(vn(P.yx*.6-uTime*.1)-.5)*.05*rk+(vn(P.yx*2.3+uTime*.27)-.5)*.05*rk*rk,1.)); float F=.03+.97*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); R.z=abs(R.z); vec3 c=vec3(.095,.112,.115)*(.80+.45*pt)*(amb+uSunCol*uSunDir.z*vis*.6)+envAt(R,.05+.18*pt)*F; o=vec4(haze(c,P),1.); return; }
  float nl=max(dot(N,uSunDir),0.); vec3 c=A*(amb*uAmb+uSunCol*nl*vis)+emi; float nv=max(dot(N,V),0.); c+=.03*pow(1.-nv,4.)*envAt(reflect(-V,N),.8)*clamp(L/skyL,0.,1.);
  if(uKind>1.5) c+=vec3(1.,.72,.42)*uNight*step(N.z,-.5)*3.*step(4.,P.z);
  o=vec4(haze(c,P),1.); }`;
// ------------------------------------------------------------------ leaves
export const leafLight = COMMON + BAKED + /* glsl */`
in vec4 a0; in vec4 a3; in vec4 l0; in vec4 l1; in vec4 l2; uniform vec3 uOrg; uniform float uStep; uniform sampler2DShadow uShN,uShF; uniform mat4 uShNM,uShFM; uniform vec4 uShK; uniform vec2 uSz; flat out vec4 vL;
float visAt(vec3 P){ if(uNight>.99) return 0.; vec3 q=(uShNM*vec4(P,1.)).xyz; if(any(greaterThan(abs(q-.5),vec3(.494)))) return texture(uShF,(uShFM*vec4(P,1.)).xyz); float k=uShK.z*2.4,s=0.; for(int i=0;i<8;i++){ float t=float(i)*2.3999632,r=sqrt((float(i)+.5)/8.); s+=texture(uShN,q+vec3(cos(t)*r*k,sin(t)*r*k,0.)); } return s*.125; }
void main(){ vec3 c=a0.xyz*uStep+uOrg; vL=vec4(baked(l0,l1,l2),visAt(c+normalize(a3.xyz)*.16)); float x=mod(float(gl_VertexID),uSz.x),y=floor(float(gl_VertexID)/uSz.x); gl_Position=vec4((vec2(x,y)+.5)/uSz*2.-1.,0.,1.); gl_PointSize=1.; }`;
export const leafLightFrag = `precision highp float; flat in vec4 vL; layout(location=0) out vec4 o; void main(){ o=vL; }`;
export const leafVert = COMMON + INV + SKY + /* glsl */`
in vec2 q; in vec4 a0; in vec4 a1; in vec4 a2; in vec4 a3; uniform vec3 uOrg; uniform float uStep,uWind,uGrow; uniform int uFirst; uniform highp sampler2D uCL; out vec3 vP; out vec3 vN; out vec3 vC; out vec2 vU; out float vT; flat out vec4 vL; out vec4 vHz;
void main(){ vec3 c=a0.xyz*uStep+uOrg; vec3 r=normalize(a1.xyz)*a0.w*1e-4*uGrow,u=normalize(a2.xyz)*a1.w*.01*uGrow; float it=a2.w,seg=floor(it/16.),t=it-seg*16.; vec3 P=c+r*q.x+u*q.y; float w=uWind*(.5+.5*q.y); float ph=dot(c,vec3(.31,.23,.17)); P+=w*vec3(sin(uTime*1.3+ph)+.5*sin(uTime*3.1+ph*2.7),cos(uTime*1.1+ph*1.3),0.)*.022;
  vec2 a=q*.5+.5; if(t>13.5&&t<14.5) a.y=(seg+a.y)/5.; a=clamp(a,.012,.988); vU=(vec2(mod(t,4.),3.-floor(t*.25+.001))+a)*.25; vP=P; vC=a3.xyz; vT=a3.w;
#ifndef DEPTH
  vN=normalize(cross(r,u)); int id=gl_InstanceID+uFirst; vL=texelFetch(uCL,ivec2(id&511,id>>9),0); vec3 d=c-uCam; float l=length(d); d/=l; float k=uHaze*(1.+.8*exp(-max(uCam.z,0.)/160.)); vHz=vec4(skyBase(normalize(vec3(d.xy,max(d.z,.015)))),1.-exp(-pow(l*k,1.35)));
#endif
  gl_Position=clip(P); }`;
export const leafFrag = COMMON + /* glsl */`
in vec3 vP; in vec3 vN; in vec3 vC; in vec2 vU; in float vT; flat in vec4 vL; in vec4 vHz; layout(location=0) out vec4 o; uniform sampler2D tC, tN; uniform float uCut, uAmb, uClipZ, uFine;
void main(){ if(vP.z<uClipZ) discard; vec4 t=texture(tC,vU); vec2 dx=dFdx(vU*2048.),dy=dFdy(vU*2048.); float mip=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy)))); float a=t.a*(1.+mip*.28); a=(a-.5)/max(fwidth(t.a),.08)+.5; if(uCut>.5){ if(a<.5) discard; a=1.; } else if(a<.04) discard;
  vec3 V=normalize(uCam-vP),N=normalize(vN); N*=sign(dot(N,V)+1e-4); vec3 n=uFine>.5?texture(tN,vU).rgb*2.-1.:vec3((t.g-.2)*.9,.1,.8); vec3 C=normalize(vC); vec3 G=normalize(N*.55+C*.75+vec3(n.xy*.5,0.)); vec3 alb=t.rgb*mix(vec3(.60,.70,.55),vec3(1.02,1.0,.86),vT); alb=mix(alb,alb*vec3(1.45,.92,.50),smoothstep(.86,.98,vT)*.6);
  float vis=vL.a; float nl=dot(G,uSunDir); float front=clamp(nl*.8+.2,0.,1.),back=pow(clamp(dot(-V,uSunDir)*.5+.5,0.,1.),2.)*.55+.18*clamp(-nl,0.,1.); vec3 tr=alb*vec3(1.25,1.45,.45);
  vec3 c=alb*vL.rgb*1.12*uAmb+uSunCol*vis*(alb*front+tr*back); float sp=pow(max(dot(normalize(N+n*.4),normalize(V+uSunDir)),0.),22.)*.10*vis; c+=uSunCol*sp; o=vec4(mix(c,vHz.rgb,vHz.a),clamp(a,0.,1.)); }`;
// ------------------------------------------------------------------ depth only (sun shadows)
export const depthFrag = `precision highp float; void main(){}`;
export const depthLeafFrag = COMMON + `in vec2 vU; uniform sampler2D tC; void main(){ if(texture(tC,vU).a<.42) discard; }`;
// ------------------------------------------------------------------ sky
export const fsVert = `precision highp float; in vec3 position; out vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,1.,1.); }`;
export const skyFrag = COMMON + SKY + /* glsl */`
in vec2 vUv; layout(location=0) out vec4 o; uniform mat4 uInv; uniform float uCloud;
void main(){ vec4 p=uInv*vec4(vUv*2.-1.,1.,1.); vec3 d=normalize(p.xyz/p.w-cameraPosition); if(uMirror.x>.5) d.z=-d.z; vec3 c=skyBase(vec3(d.xy,max(d.z,0.))); if(d.z>.004){ vec2 q=d.xy/(d.z+.16)*1.15; float f=fbm(q+vec2(2.3,.7)),g=fbm(q*2.7+f*1.6); float m=smoothstep(.50,.86,f*.72+g*.36); float hz=smoothstep(.01,.22,d.z); vec3 lit=uSkyB*mix(uHor*1.10+uSunCol*.12,uZen*.8+uHor*.38,smoothstep(.35,.8,g)); c=mix(c,lit,m*hz*uCloud); }
  float s=dot(d,uSunDir); c+=uSunCol*smoothstep(.99990,.99997,s)*9.*(1.-uNight)+uSunCol*smoothstep(.99985,.99992,s)*22.*uNight; if(uNight>.01&&d.z>0.){ vec2 q=d.xy/(1.+d.z)*190.; vec2 i=floor(q); float r=h21(i); c+=uNight*.55*step(.9972,r)*smoothstep(.35,.0,length(fract(q)-.5))*vec3(.8,.9,1.)*.30*smoothstep(.02,.3,d.z)*fract(r*917.); }
  o=vec4(c,1.); }`;
// ------------------------------------------------------------------ picture finishing
export const copyFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA; layout(location=0) out vec4 o; void main(){ o=texture(tA,vUv); }`;
export const accFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA,tB; uniform float uK; layout(location=0) out vec4 o; void main(){ vec3 c=min(texture(tA,vUv).rgb,vec3(40.)); if(any(isnan(c))) c=vec3(0.); o=vec4(mix(texture(tB,vUv).rgb,c,uK),1.); }`;
export const cocFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA; uniform highp sampler2D tD; uniform vec4 uCamK; uniform vec2 uFoc; uniform vec2 uPx; layout(location=0) out vec4 o;
float lin(float d){ return uCamK.x*uCamK.y/(uCamK.y-d*(uCamK.y-uCamK.x)); }
void main(){ float d=lin(texture(tD,vUv).r); float c=clamp((1.-uFoc.x/d)*uFoc.y,-1.,1.); vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 u=vUv+(vec2(i&1,i>>1)-.5)*uPx; s+=min(texture(tA,u).rgb,vec3(12.)); } o=vec4(s*.25,c); }`;
export const dofFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA; uniform vec2 uPx; uniform float uR, uFrame; layout(location=0) out vec4 o;
void main(){ vec4 c=texture(tA,vUv); float a=6.2831853*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); vec4 s=vec4(c.rgb,1.); float m=abs(c.a); for(float i=1.;i<30.;i++){ float r=sqrt(i/30.),t=i*2.3999632+a; vec4 q=texture(tA,vUv+vec2(cos(t),sin(t))*r*uR*uPx); float k=abs(q.a); k=q.a>c.a?min(k,max(abs(c.a),.0)*1.15):k; float w=smoothstep(r-.10,r+.06,k); s+=vec4(q.rgb,1.)*w; m=max(m,(q.a<0.?-q.a:0.)*w); } o=vec4(s.rgb/s.a,clamp(m,0.,1.)); }`;
export const downFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA; uniform vec2 uPx; uniform float uTh; layout(location=0) out vec4 o; void main(){ vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 u=vec2(i&1,i>>1)*2.-1.; s+=min(texture(tA,vUv+u*uPx).rgb,vec3(30.)); } s*=.25; if(uTh>0.){ float l=max(s.r,max(s.g,s.b)); s*=max(0.,l-uTh)/max(l,1e-4); } o=vec4(s,1.); }`;
export const upFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA; uniform vec2 uPx; uniform float uK; layout(location=0) out vec4 o; void main(){ vec3 s=texture(tA,vUv).rgb*4.; for(int i=0;i<4;i++){ vec2 u=vec2(i&1,i>>1)*2.-1.; s+=texture(tA,vUv+u*uPx).rgb*2.; s+=texture(tA,vUv+vec2(u.x*float(i<2),u.y*float(i>=2))*uPx*2.).rgb; } o=vec4(s/16.*uK,1.); }`;
export const finalFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA,tD2,tB; uniform sampler2D tE; uniform float uDof,uBloom,uExp,uVig,uGrain,uSeed,uSat,uFade; uniform vec3 uLift,uGain; layout(location=0) out vec4 o;
vec3 agx(vec3 c){ const mat3 I=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859),E=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405); c=I*max(c,1e-10); c=clamp((log2(c)+12.47393)/16.5,0.,1.); vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232; c=pow(max(c,0.),vec3(1.32)); float l=dot(c,vec3(.2126,.7152,.0722)); c=l+uSat*(c-l); c=E*c; return clamp(pow(max(c,0.),vec3(2.2)),0.,1.); }
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 c=texture(tA,vUv).rgb; if(uDof>.001){ vec4 d=texture(tD2,vUv); c=mix(c,d.rgb,smoothstep(.02,.16,d.a)*uDof); } c+=texture(tB,vUv).rgb*uBloom; vec2 q=vUv-.5; float v=1.-uVig*smoothstep(.12,.85,dot(q,q)*2.1); c=agx(c*uExp*v*texelFetch(tE,ivec2(0),0).g); c=c*uGain+uLift*(1.-c)*(1.-c); c=mix(12.92*c,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c)); float g=h(gl_FragCoord.xy+uSeed)+h(gl_FragCoord.xy*1.37+uSeed+17.)-1.; float l=dot(c,vec3(.3,.6,.1)); c+=g*uGrain*(1.-.6*l); o=vec4(c*uFade,1.); }`;
// ------------------------------------------------------------------ automatic exposure: like an eye, opens up in the shade under the building
export const adaptFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA,tB; uniform float uK,uKey,uHi; layout(location=0) out vec4 o; void main(){ float s=0.,w=0.; for(int y=0;y<7;y++) for(int x=0;x<11;x++){ vec2 u=(vec2(x,y)+.5)/vec2(11.,7.); float k=1.3-length((u-vec2(.5,.45))*vec2(1.,1.2)); s+=log2(clamp(dot(textureLod(tA,u,0.).rgb,vec3(.25,.6,.15)),1e-3,32.))*k; w+=k; } float l=s/w; float p=texelFetch(tB,ivec2(0),0).r; l=mix(clamp(p,-10.,5.),l,clamp(uK,0.,1.)); float g=clamp(pow(uKey/exp2(l),.80),.96,uHi); o=vec4(l,g,0.,1.); }`;
// ------------------------------------------------------------------ temporal smoothing: reuses the previous frames, moved to where things are now
export const taaFrag = `precision highp float; in vec2 vUv; uniform sampler2D tA,tB; uniform highp sampler2D tD; uniform mat4 uRe; uniform vec2 uPx,uJit; uniform float uK; layout(location=0) out vec4 o;
vec3 T(vec3 c){ return c/(1.+max(c.r,max(c.g,c.b))); } vec3 iT(vec3 c){ return c/max(1.-max(c.r,max(c.g,c.b)),.003); }
vec3 hist(vec2 u){ vec2 s=u/uPx,c=floor(s-.5)+.5,f=s-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2; vec2 a=(c-1.)*uPx,b=(c+w2/w)*uPx,d=(c+2.)*uPx; vec3 r=texture(tB,vec2(b.x,a.y)).rgb*(w.x*w0.y)+texture(tB,vec2(a.x,b.y)).rgb*(w0.x*w.y)+texture(tB,b).rgb*(w.x*w.y)+texture(tB,vec2(d.x,b.y)).rgb*(w3.x*w.y)+texture(tB,vec2(b.x,d.y)).rgb*(w.x*w3.y); float k=w.x*w0.y+w0.x*w.y+w.x*w.y+w3.x*w.y+w.x*w3.y; return max(r/k,0.); }
void main(){ vec3 lo=vec3(9.),hi=vec3(0.),m=vec3(0.),c0=vec3(0.); float w=0.,z=1.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ ivec2 p=ivec2(gl_FragCoord.xy)+ivec2(x,y); vec3 c=T(texelFetch(tA,p,0).rgb); z=min(z,texelFetch(tD,p,0).r); lo=min(lo,c); hi=max(hi,c); vec2 d=vec2(x,y)-uJit; float g=exp(-2.2*dot(d,d)); m+=c*g; w+=g; } c0=m/w;
 vec4 q=uRe*vec4(vec3(vUv,z)*2.-1.,1.); vec2 u=q.xy/q.w*.5+.5; float k=uK; if(any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.)))) k=1.; vec3 h=clamp(T(hist(u)),lo,hi); float mv=length((u-vUv)/uPx); k=max(k,min(.22,mv*.012)); o=vec4(iT(mix(h,c0,k)),1.); }`;
