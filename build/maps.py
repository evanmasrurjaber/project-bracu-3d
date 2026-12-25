"""Ground light maps: EXR -> square-root coded 8 bit, with the black areas inside buildings filled from their surroundings."""
import bpy,numpy as np,os,json,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');MAXL=dict(morning=2.,afternoon=2.,sunset=1.4,night=2.5);only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(MAXL)
def fill(p,ok):
    lv=[(p*ok[...,None],ok.astype(np.float32))]
    while lv[-1][0].shape[0]>4:
        a,w=lv[-1];f=lambda t:t[0::2,0::2]+t[1::2,0::2]+t[0::2,1::2]+t[1::2,1::2];A,W=f(a),f(w);m=np.maximum(W,1);lv.append((A/m[...,None]if False else np.where(W[...,None]>0,A/np.maximum(W,1e-6)[...,None],0),(W>0).astype(np.float32)))
        lv[-1]=(lv[-1][0]*lv[-1][1][...,None],lv[-1][1])
    c=lv[-1][0]
    for a,w in reversed(lv[:-1]): u=np.repeat(np.repeat(c,2,0),2,1);c=np.where(w[...,None]>0,a,u)
    return c
for p in only:
    for t in ('site','city'):
        f=R+f'/data/bake/{p}_{t}.exr'
        if not os.path.exists(f):print('MAPS missing',p,t);continue
        im=bpy.data.images.load(f);n=im.size[0];a=np.empty(n*n*4,np.float32);im.pixels.foreach_get(a);a=np.maximum(a.reshape(n,n,4)[...,:3],0);y=a@np.array([.2126,.7152,.0722],np.float32);ok=y>(.0016 if p=='night' else .012);q=ok.copy()
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):q&=np.roll(ok,s,ax)
        c=fill(a,q)
        if p=='night' and t=='site':                 # four floodlight masts light the football field; the light calculation spreads them too thinly over 330 m
            u=(np.arange(n)+.5)/n*330-165;x,y=np.meshgrid(u-12,u+25);F=np.array([(-53.9,-32.6),(-49.6,-77.8),(-78.4,-79.8),(-80.7,-59.4),(-90.3,-59.4),(-88.8,-36.9)]);I=np.zeros_like(x);ins=np.zeros(x.shape,bool)
            for (x0,y0),(x1,y1) in zip(F,np.roll(F,-1,0)): k=(y0>y)!=(y1>y);ins^=k&(x<(x1-x0)*(y-y0)/(y1-y0+1e-12)+x0)
            for lx,ly in((-54.6,-36.),(-50.6,-74.5),(-79.,-76.6),(-88.2,-40.2)):
                m=np.array([-67.3-lx,-57.2-ly]);m/=np.hypot(*m);dx,dy=x-lx,y-ly;d=np.sqrt(dx*dx+dy*dy+9.45**2);s=np.maximum((dx*m[0]*.72+dy*m[1]*.72+9.45*.69)/d,0)**3;I+=135*s*9.45/d**3
            c=c+(I*ins)[...,None]*np.array([.93,.98,1.04],np.float32)
        rng=np.random.default_rng(0);(np.clip(np.sqrt(c/MAXL[p])*255+rng.uniform(0,1,c.shape),0,255)).astype(np.uint8).tofile(R+f'/data/bake/{p}_{t}.raw');print('MAPS',p,t,n,'valid %.2f'%q.mean(),flush=True)
