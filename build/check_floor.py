"""Looks for places on the campus where no surface at all lies below eye level. Run after site_ground.py; it should print 0.0 m2."""
import numpy as np, sys; sys.path.insert(0,'../.tools/pylib'); sys.path.insert(0,'.')
import shapely, json
from shapely import wkt
F=json.load(open('../data/city_flat.json')); site=wkt.loads(F['site']).buffer(-.1)
st=.2; X0,Y0,X1,Y1=site.bounds; nx,ny=int((X1-X0)/st)+1,int((Y1-Y0)/st)+1; top=np.full((ny,nx),-99.); gx=X0+(np.arange(nx)+.5)*st; gy=Y0+(np.arange(ny)+.5)*st
for f in ('../data/ground.npz','../data/campus.npz'):
    d=np.load(f)
    for k in d.files:
        if not k.startswith('P_'): continue
        T=d[k][d['F_'+k[2:]]].astype(float); T=T[(T[...,2].max(1)<1.6)]
        if not len(T): continue
        n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); T=T[np.abs(n[:,2])>1e-9]
        for t in T:
            a,b,c=t; i0,i1=np.searchsorted(gx,[t[:,0].min(),t[:,0].max()]); j0,j1=np.searchsorted(gy,[t[:,1].min(),t[:,1].max()])
            if i1<=i0 or j1<=j0: continue
            xx,yy=np.meshgrid(gx[i0:i1],gy[j0:j1]); D=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]); u=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/D; v=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/D; w=1-u-v
            g=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6); z=u*a[2]+v*b[2]+w*c[2]; s=top[j0:j1,i0:i1]; g&=z>s; s[g]=z[g]
xx,yy=np.meshgrid(gx,gy); inside=shapely.contains_xy(site,xx,yy); h=inside&(top<-50); print('no surface at all: %.1f m2'%(h.sum()*st*st))
# clusters
lab=np.zeros(h.shape,int); n=0
for j,i in zip(*np.nonzero(h)):
    if lab[j,i]: continue
    n+=1; st_=[(j,i)]; lab[j,i]=n; c=[]
    while st_:
        q=st_.pop(); c.append(q)
        for dj,di in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            a,b=q[0]+dj,q[1]+di
            if 0<=a<h.shape[0] and 0<=b<h.shape[1] and h[a,b] and not lab[a,b]: lab[a,b]=n; st_.append((a,b))
    c=np.array(c)
    if len(c)*st*st>=.12: print('  %.2f m2  x %.1f..%.1f  y %.1f..%.1f'%(len(c)*st*st,gx[c[:,1].min()],gx[c[:,1].max()],gy[c[:,0].min()],gy[c[:,0].max()]))
