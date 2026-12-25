# Finds where the architect's site plan sits on the real map: position + rotation, checked against two independent sources
# (1) the 2023 height raster (the campus is a 50 m tall L shape)  (2) OpenStreetMap outlines vs the neighbours drawn on the plan.
import numpy as np, json, math, sys, os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); H=np.fromfile(R+'/data/heights.bin',np.uint8).reshape(4000,4000).astype(np.float32)*.25
m=json.load(open(R+'/data/heights.json')); W0,N0=m['utmWest'],m['utmNorth']
def utm(la,lo,z=46):
    a=6378137.;f=1/298.257223563;k0=.9996;e2=f*(2-f);ep=e2/(1-e2);p=np.radians(la);l0=math.radians(z*6-183)
    N=a/np.sqrt(1-e2*np.sin(p)**2);T=np.tan(p)**2;C=ep*np.cos(p)**2;A=np.cos(p)*(np.radians(lo)-l0)
    M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p)-(35*e2**3/3072)*np.sin(6*p))
    return k0*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120)+500000,k0*(M+N*np.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))
E0,Nn0=utm(23.7731,90.4245)
# academic block outline in building metres (X east, Y north, origin = middle tower / row 0), from the 4th storey plan
L=[(-59,50.7),(59,50.7),(62,9),(62,-49),(59,-60),(22,-60),(20,-49),(20,-15),(-19,-15),(-19,-24),(-59,-24),(-62,8.5),(-62,40)]
def inside(px,py,poly):
    c=np.zeros(px.shape,bool);n=len(poly)
    for i in range(n):
        x1,y1=poly[i];x2,y2=poly[(i+1)%n]
        if y1==y2: continue
        c^=((y1>py)!=(y2>py))&(px<(x2-x1)*(py-y1)/(y2-y1)+x1)
    return c
gx,gy=np.meshgrid(np.arange(-90,91,2.),np.arange(-90,81,2.)); mask=np.where(inside(gx,gy,L),1.,-1.); mask-=mask.mean()
def score(th,tx,ty):
    c,s=math.cos(th),math.sin(th); e=E0+tx+c*gx-s*gy; n=Nn0+ty+s*gx+c*gy
    v=H[np.clip((N0-n).astype(int),0,3999),np.clip((e-W0).astype(int),0,3999)]; v=np.minimum(v,45); return float(((v-v.mean())*mask).sum()/(v.std()*mask.std()*v.size+1e-6))
best=max(((score(math.radians(d),tx,ty),d,tx,ty) for d in range(-12,13,3) for tx in range(-160,161,8) for ty in range(-160,161,8)))
for st,sd in((3,1.),(1,.5),(.5,.25)):
    _,d0,x0,y0=best; best=max(((score(math.radians(d0+a*sd),x0+i*st,y0+j*st),d0+a*sd,x0+i*st,y0+j*st) for a in range(-4,5) for i in range(-4,5) for j in range(-4,5)))
print('height raster fit: corr %.3f  rotation(vs UTM grid) %.2f deg  origin offset E %.1f N %.1f m'%best)
i,j=int(N0-Nn0-best[3]),int(E0+best[2]-W0); print('height at the campus: median %.1f m, 95%% %.1f m'%(np.median(H[i-10:i+40,j-40:j+10]),np.percentile(H[i-60:i+60,j-60:j+60],95)))
json.dump(dict(E0=E0,N0=Nn0,rot_deg=best[1],tx=best[2],ty=best[3],corr=best[0]),open(R+'/data/register_height.json','w'))
print('meridian convergence at the campus %.2f deg'%math.degrees(math.radians(90.4245-93)*math.sin(math.radians(23.7731))))
