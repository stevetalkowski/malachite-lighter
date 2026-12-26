"""usdz_front_sides.py - which way do the parts face? Rays from both sides of every piece: the side that sees more of the open room is the outside. A headset draws only the front of a face.
blender -b -P usdz_front_sides.py -- <workdir>     (workdir: the folder with model.pkl from usdz_1_meshes.py)"""
import pickle, sys, math, numpy as np, time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
T0=time.time(); M=pickle.load(open(sys.argv[sys.argv.index('--')+1]+'/model.pkl','rb')); PT=M['parts']; PV=np.array(M['pivot']); rng=np.random.default_rng(3); W={}
for n,m in PT.items(): W[n]=m['pos']*1000+(PV if m['group'] in('arm','wheel') else 0)+(np.array(m['origin'])*1000 if m['origin'] is not None else 0)
def tree(names): P=np.concatenate([W[n] for n in names]); return BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist(),all_triangles=True)
lig=[n for n in PT if PT[n]['group']!='ash']; TR={'l':tree(lig),'a':tree([n for n in PT if PT[n]['group']=='ash'])}
d=rng.normal(size=(40,3)); d/=np.linalg.norm(d,axis=1)[:,None]
for n in PT:
    p=W[n].reshape(-1,3,3); k=np.round(W[n]*2e4).astype(np.int64); _,i=np.unique(k,axis=0,return_inverse=True); t=i.reshape(-1,3)
    # connected pieces
    lab=np.arange(i.max()+1)
    while True:
        m_=lab[t].min(1); new=lab.copy(); np.minimum.at(new,t.ravel(),np.repeat(m_,3)); new=new[new]
        if (new==lab).all(): break
        lab=new
    fl=lab[t[:,0]]; g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ar=np.linalg.norm(g,axis=1)/2; tr=TR['a' if PT[n]['group']=='ash' else 'l']; out=[]
    for c in np.unique(fl):
        q=np.flatnonzero((fl==c)&(ar>1e-6)); 
        if not len(q): continue
        s=rng.choice(q,min(120,len(q)*3),p=ar[q]/ar[q].sum()); r=[0,0]
        for f in s:
            nn=g[f]/np.linalg.norm(g[f]); w=rng.dirichlet((1,1,1)); x=w@p[f]
            for side in (0,1):
                e=nn if side==0 else -nn
                for v in d[:24]:
                    v=v if v@e>0 else -v
                    if tr.ray_cast(Vector(x+e*.004),Vector(v),400)[0] is None: r[side]+=1
        out.append((len(q),r[0]/len(s)/24,r[1]/len(s)/24))
    bad=[o for o in out if o[2]>o[1]+.002]; print(f"{n:22s} pieces {len(out):3d}  front sees {np.average([o[1] for o in out],weights=[o[0] for o in out]):.3f} back sees {np.average([o[2] for o in out],weights=[o[0] for o in out]):.3f}",'  <<<< wrong: '+str([(b[0],round(b[1],3),round(b[2],3)) for b in bad][:6]) if bad else '',flush=True)
print(f'{time.time()-T0:.0f} s')
