"""Finds faces that look into solid matter: steps off each face and asks whether a short ray immediately hits the back of another face of the same part."""
import bpy,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from scene import *
from mathutils.bvhtree import BVHTree;from mathutils import Vector
for f in ('campus','ground'):
    d=np.load(R+f'/data/{f}.npz')
    for k in d.files:
        if not k.startswith('F_') or k[2:] in('garden','water','lily','inner','ribs','precast'):continue
        P,F=d['P_'+k[2:]],d[k];b=BVHTree.FromPolygons(P.tolist(),F.tolist());r=np.random.default_rng(1).choice(len(F),min(len(F),1500),replace=False);bad=0
        for t in r:
            a,c,e=P[F[t]];n=np.cross(c-a,e-a);l=np.linalg.norm(n)
            if l<1e-8:continue
            n/=l;q=(a+c+e)/3;h=b.ray_cast(Vector(q+n*.002),Vector(n),.45)
            if h[0] is not None and h[1].dot(Vector(n))>.2:bad+=1
        if bad>len(r)*.04:print('CHECK',f,k[2:],'%.0f%% of sampled faces look inwards'%(100*bad/len(r)))
print('CHECK done')
