# How do satellite heights compare with buildings whose floor count is known? Picks the best percentile and scale.
import numpy as np, json, os, math
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');exec(open('register.py').read().split("E0,Nn0=")[0])
P=np.fromfile(R+'/data/presence.bin',np.uint8).reshape(4000,4000)
def ras(poly):
    a=np.array(poly);x0,y0=np.floor(a.min(0)).astype(int);x1,y1=np.ceil(a.max(0)).astype(int)
    if x1-x0>200 or y1-y0>200:return None
    gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);c=np.zeros(gx.shape,bool);n=len(a)
    for i in range(n):
        (xa,ya),(xb,yb)=a[i],a[(i+1)%n]
        if ya==yb:continue
        c^=((ya>gy)!=(yb>gy))&(gx<(xb-xa)*(gy-ya)/(yb-ya)+xa)
    r=(N0-gy[c]).astype(int);q=(gx[c]-W0).astype(int);ok=(r>=0)&(r<4000)&(q>=0)&(q<4000);return H[r[ok],q[ok]]
rows=[]
for e in json.load(open(R+'/data/raw/osm_buildings_near.json'))['elements']:
    t=e.get('tags',{});l=t.get('building:levels')
    if 'geometry' not in e or not l:continue
    try:l=float(l)
    except:continue
    if not 1<=l<=30:continue
    la=np.array([g['lat'] for g in e['geometry']]);lo=np.array([g['lon'] for g in e['geometry']]);x,y=utm(la,lo);v=ras(np.c_[x,y])
    if v is not None and len(v)>25:rows.append([l]+[np.percentile(v,p) for p in(50,75,90,97)])
A=np.array(rows);print(len(A),'buildings with known floors')
for lo,hi in((1,2),(3,4),(5,5),(6,6),(7,8),(9,11),(12,15),(16,30)):
    s=A[(A[:,0]>=lo)&(A[:,0]<=hi)]
    if len(s):print(f'{lo:2d}-{hi:2d} floors n={len(s):3d} true~{s[:,0].mean()*3.15+.6:5.1f} m  raster p50/75/90/97:',' '.join('%.1f'%m for m in np.median(s[:,1:],0)))
t=A[:,0]*3.15+.6
for k,p in enumerate((50,75,90,97)):
    v=A[:,k+1];a,b=np.polyfit(v,t,1);print('p%d: height = %.2f*raster + %.2f  corr %.2f  median error %.1f m'%(p,a,b,np.corrcoef(v,t)[0,1],np.median(abs(a*v+b-t))))
