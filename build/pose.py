"""Camera poses of the roof reference frames and a small helper that turns picture points into plan positions.
pose.fit_cam(name, W, H, pts, q0) -> pose;  pose.on_plane(q, W, H, px, z) -> X, Y on a level;  pose.on_x / on_y for upright planes."""
import numpy as np
def rot(a):
    y,p,r=a;cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    f=np.array([sy*cp,cy*cp,sp]);x=np.array([cy,-sy,0.]);u=np.cross(x,f);return np.array([x*cr+u*sr,-x*sr+u*cr,f])
def proj(q,P,W,H):
    P=np.atleast_2d(P);M=rot(q[3:6]);c=(P-q[:3])@M.T;z=c[:,2:];return np.c_[W/2+q[6]*W*c[:,:1]/z,H/2-q[6]*W*c[:,1:2]/z]
def fit(P,I,W,H,q0,it=300,wt=None,fixf=False):
    P,I=np.array(P,float),np.array(I,float);q=np.array(q0,float);lam=1e-2;w=np.ones(len(P)) if wt is None else np.array(wt,float);e=lambda q:((proj(q,P,W,H)-I)*w[:,None]).ravel();r=e(q);D=np.eye(7)*1e-5
    for _ in range(it):
        J=np.stack([(e(q+d)-r)/1e-5 for d in D],1)
        if fixf: J[:,6]=0
        A=J.T@J;s=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-J.T@r);n=e(q+s)
        if n@n<r@r:q=q+s;r=n;lam*=.4
        else:lam*=4
    return q,np.linalg.norm(proj(q,P,W,H)-I,axis=1)
def ray(q,W,H,px):
    px=np.atleast_2d(px).astype(float);M=rot(q[3:6]);d=np.c_[(px[:,0]-W/2)/(q[6]*W),(H/2-px[:,1])/(q[6]*W),np.ones(len(px))]@M;return d/np.linalg.norm(d,axis=1)[:,None]
def on_plane(q,W,H,px,z): d=ray(q,W,H,px);t=(z-q[2])/d[:,2];return (q[:3]+d*t[:,None])[:,:2]
def on_y(q,W,H,px,y): d=ray(q,W,H,px);t=(y-q[1])/d[:,1];return (q[:3]+d*t[:,None])[:,[0,2]]
def on_x(q,W,H,px,x): d=ray(q,W,H,px);t=(x-q[0])/d[:,0];return (q[:3]+d*t[:,None])[:,[1,2]]
def show(name,q,d): print(f'{name}: at X {q[0]:.1f} Y {q[1]:.1f} Z {q[2]:.1f}  yaw {np.degrees(q[3]):.1f} pitch {np.degrees(q[4]):.1f} roll {np.degrees(q[5]):.1f}  f/W {q[6]:.3f}  err mean {d.mean():.1f} max {d.max():.1f} px'); print('   ',d.round(1).tolist())
def fit2(pts, ups, W, H, q0, it=400):
    """pts: [((X,Y,Z),(px,py))...]; ups: upright lines [((X,Y),(px,py),(px,py))...] such as columns: picture points anywhere on the line."""
    P=np.array([p for p,_ in pts],float); I=np.array([i for _,i in pts],float); q=np.array(q0,float); lam=1e-2
    A=np.array([[*u[0],49.] for u in ups],float); B=np.array([[*u[0],56.] for u in ups],float); L=[np.array(u[1:],float) for u in ups]
    def e(q):
        r=[(proj(q,P,W,H)-I).ravel()] if len(P) else []
        a,b=proj(q,A,W,H),proj(q,B,W,H); d=(b-a)/np.linalg.norm(b-a,axis=1)[:,None]
        for i,l in enumerate(L): v=l-a[i]; r.append(v[:,0]*d[i,1]-v[:,1]*d[i,0])
        return np.concatenate(r)
    r=e(q)
    for _ in range(it):
        J=np.stack([(e(q+d)-r)/1e-5 for d in np.eye(7)*1e-5],1); M=J.T@J; s=np.linalg.solve(M+lam*np.diag(np.diag(M)+1e-9),-J.T@r); n=e(q+s)
        if n@n<r@r: q=q+s;r=n;lam*=.4
        else: lam*=4
    return q,np.abs(r)
# ---- the same with a free picture centre and one lens-bend term, for cropped or perspective-corrected photos: q = 7 + (cx, cy, k)
def proj3(q,P,W,H):
    P=np.atleast_2d(P);M=rot(q[3:6]);c=(P-q[:3])@M.T;x,y=c[:,0]/c[:,2],c[:,1]/c[:,2];s=1+q[9]*(x*x+y*y);return np.c_[W/2+q[7]*W+q[6]*W*x*s,H/2+q[8]*W-q[6]*W*y*s]
def fit3(pts,ups,W,H,q0,it=600,free=(1,)*10):
    P=np.array([p for p,_ in pts],float).reshape(-1,3);I=np.array([i for _,i in pts],float).reshape(-1,2);q=np.array(list(q0)+[0]*(10-len(q0)),float);lam=1e-2
    A=np.array([[*u[0],49.] for u in ups],float).reshape(-1,3);B=np.array([[*u[0],56.] for u in ups],float).reshape(-1,3);L=[np.array(u[1:],float) for u in ups]
    def e(q):
        r=[(proj3(q,P,W,H)-I).ravel()]
        if len(A):
            a,b=proj3(q,A,W,H),proj3(q,B,W,H);d=(b-a)/np.linalg.norm(b-a,axis=1)[:,None]
            for i,l in enumerate(L):v=l-a[i];r.append(v[:,0]*d[i,1]-v[:,1]*d[i,0])
        return np.concatenate(r)
    r=e(q);D=np.diag([1e-5*f for f in free])
    for _ in range(it):
        J=np.stack([(e(q+d)-r)/1e-5 for d in D],1);M=J.T@J;s=np.linalg.solve(M+lam*np.diag(np.diag(M)+1e-9),-J.T@r)*np.array(free);n=e(q+s)
        if n@n<r@r:q=q+s;r=n;lam*=.4
        else:lam=min(lam*4,1e12)
    return q,np.abs(r)
def ray3(q,W,H,px):
    px=np.atleast_2d(px).astype(float);u=(px[:,0]-W/2-q[7]*W)/(q[6]*W);v=-(px[:,1]-H/2-q[8]*W)/(q[6]*W);x,y=u.copy(),v.copy()
    for _ in range(40):s=1+q[9]*(x*x+y*y);x,y=u/s,v/s
    d=np.c_[x,y,np.ones(len(x))]@rot(q[3:6]);return d/np.linalg.norm(d,axis=1)[:,None]
def plane3(q,W,H,px,axis,val):
    """Point where the picture ray meets the plane X/Y/Z = val."""
    d=ray3(q,W,H,px);t=(val-q[axis])/d[:,axis];return q[:3]+d*t[:,None]
