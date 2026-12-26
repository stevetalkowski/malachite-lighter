"""ash.py: joint camera solve for the ashtray (3 photos), EXIF focal length, scale from the published 4 inch diameter."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json, time
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from scipy.spatial.transform import Rotation as Ro
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve'); t0=time.time()
from edges import load
from concurrent.futures import ThreadPoolExecutor
F=6100.; W,H=2268,4032; R0=50.8
N=['IMG_0987','IMG_0986','IMG_1030']
with ThreadPoolExecutor(3) as ex: IM=dict(zip(N,ex.map(lambda n: np.asarray(load(n)).astype(np.float32)/255,N)))
def view(C,tgt,roll):          # camera at C looking at tgt
    f=np.array(tgt)-C; f/=np.linalg.norm(f); up=np.array([0,1.,0]) if abs(f[2])>.95 else np.array([0,0,1.]); r=np.cross(f,up); r/=np.linalg.norm(r); v=np.cross(r,f); return r*np.cos(roll)+v*np.sin(roll),v*np.cos(roll)-r*np.sin(roll),f
def proj(X,p):                 # p: Cx,Cy,Cz, tx,ty (look target on z=12), roll
    C=np.array(p[:3]); r,v,f=view(C,(p[3],p[4],12.),p[5]); d=X-C; z=d@f; return np.stack([W/2+F*(d@r)/z,H/2-F*(d@v)/z],-1)
def circ(R,z,ph): return np.stack([R*np.cos(ph),R*np.sin(ph),np.full_like(ph,z)],-1)
P0={'IMG_0987':[0,0,337,-.0,0,0],'IMG_0986':[0,-293,107,0,0,0],'IMG_1030':[0,-273,137,0,0,0]}
CE={'IMG_0987':(1153,1888),'IMG_0986':(1130,2015),'IMG_1030':(1143,1953)}
for n in N:                    # centre the rim roughly
    for _ in range(8):
        q=proj(circ(R0,15.,np.linspace(0,2*np.pi,60)),P0[n]); c=(q.max(0)+q.min(0))/2; e=np.array(CE[n])-c; p=P0[n]; r,v,f=view(np.array(p[:3]),(p[3],p[4],12.),p[5]); D=np.linalg.norm(np.array(p[:3])-[0,0,12]); s=D/F
        dw=-(e[0]*s*r-e[1]*s*v); 
        if n=='IMG_0987': p[3]+=dw[0]; p[4]+=dw[1]
        else: p[3]+=dw[0]; p[4]+=dw[1]+ (dw[2]/ (abs(p[2]-12)/abs(p[1])) if True else 0)
zs=lambda r,g: np.interp(r,[0,30,g[5],g[3],g[1],R0],[g[4]-.4,g[4]-.1,g[4],g[2],g[0],15.])   # assumed inner surface through the solved edges
G0=[13.2,46.3,8.6,40.1,6.6,34.1]     # z,R of: gold inner edge | line ring outer | line ring inner
ph=np.linspace(0,2*np.pi,360,endpoint=False); rr=np.arange(30,53.5,.04)
def detect(P,g):
    out={}
    for n in N:
        a=IM[n]; X=np.stack([np.outer(np.cos(ph),rr),np.outer(np.sin(ph),rr),np.broadcast_to(np.where(rr<=R0,zs(rr,g),15.),(360,rr.size))],-1); q=proj(X.reshape(-1,3),P[n]).reshape(360,rr.size,2)
        S=[map_coordinates(a[...,k],[q[...,1],q[...,0]],order=1) for k in range(3)]; d=gaussian_filter(S[0]-S[1],(1,5)); lum=gaussian_filter(sum(S)/3,(1,4)); dg=np.gradient(d,axis=1); dl=np.gradient(lum,axis=1); sat=gaussian_filter(np.max(S,0)-np.min(S,0),(1,4)); ds=np.gradient(sat,axis=1)
        E={}
        for k,(rc,h,sg) in dict(gi=(g[1],2.2,1),ro=(g[3],1.6,-1),ri=(g[5],1.6,1)).items():
            i0,i1=np.searchsorted(rr,[rc-h,rc+h]); s=dg[:,i0:i1]*sg; j=s.argmax(1); ok=s.max(1)>.35*np.median(s.max(1)); E[k]=[(ph[i],*q[i,i0+j[i]]) for i in range(360) if ok[i]]
        out[n]=E
    return out
def res(x,D,full=False):
    g=x[:6]; o=[]; per={}
    t=np.linspace(0,2*np.pi,721)
    for i,n in enumerate(N):
        p=x[6+6*i:12+6*i]*SC
        for k,(R,z) in dict(gi=(g[1],g[0]),ro=(g[3],g[2]),ri=(g[5],g[4])).items():
            e=np.array(D[n][k]); c=proj(circ(R,z,t),p); m=c.mean(0); ac=np.arctan2(c[:,1]-m[1],c[:,0]-m[0]); rc=np.hypot(*(c-m).T); s=np.argsort(ac); ae=np.arctan2(e[:,2]-m[1],e[:,1]-m[0]); re=np.hypot(e[:,1]-m[0],e[:,2]-m[1]); d=re-np.interp(ae,ac[s],rc[s],period=2*np.pi); per[n,k]=d; o.append(d/np.sqrt(len(d))*6)
        for k in RIM.get(n,[]): pass
    # rim silhouettes (outer edge) from hand/auto boxes
    for n,e in RIMP.items():
        i=N.index(n); p=x[6+6*i:12+6*i]*SC; c=proj(circ(R0,15.,t),p); m=c.mean(0); ac=np.arctan2(c[:,1]-m[1],c[:,0]-m[0]); rc=np.hypot(*(c-m).T); s=np.argsort(ac); ae=np.arctan2(e[:,1]-m[1],e[:,0]-m[0]); re=np.hypot(e[:,0]-m[0],e[:,1]-m[1]); d=re-np.interp(ae,ac[s],rc[s],period=2*np.pi); per[n,'rim']=d; o.append(d/np.sqrt(len(d))*8)
    o.append((x[:6]-np.array(G0))*np.array([.3,.3,.3,.3,.3,.3])); return per if full else np.concatenate(o)
SC=np.array([10,100,100,1,1,.01]); RIM={}
def rimpts(P):
    out={}
    for n in N:
        a=IM[n]; r2=np.arange(47.5,54,.03); X=np.stack([np.outer(np.cos(ph),r2),np.outer(np.sin(ph),r2),np.full((360,r2.size),15.)],-1); q=proj(X.reshape(-1,3),P[n]).reshape(360,r2.size,2); S=np.stack([map_coordinates(a[...,k],[q[...,1],q[...,0]],order=1) for k in range(3)],-1); lum=gaussian_filter1d(S.max(-1),4,axis=1); rg=gaussian_filter1d(S[...,0]-S[...,2],4,axis=1)
        d=-np.gradient(rg,axis=1); j=d.argmax(1); e=[]; 
        for i in range(360):
            if n!='IMG_0987' and np.sin(ph[i])<-.15: continue     # near side: the white wall hides behind the gold edge
            if d[i].max()>.004: e.append(q[i,j[i]])
        out[n]=np.array(e)
    return out
if __name__=='__main__':
    P={n:np.array(P0[n],float) for n in N}; g=np.array(G0,float)
    for it in range(4):
        D=detect(P,g); RIMP=rimpts(P); x0=np.r_[g,np.concatenate([P[n]/SC for n in N])]
        s=least_squares(res,x0,args=(D,),loss='soft_l1',f_scale=6,max_nfev=60,x_scale='jac'); x=s.x; g=x[:6]; P={n:x[6+6*i:12+6*i]*SC for i,n in enumerate(N)}
        per=res(x,D,True); print(it,'cost %.1f'%s.cost,'gold z %.2f R %.2f | ring outer z %.2f R %.2f | ring inner z %.2f R %.2f'%tuple(g),f'{time.time()-t0:.0f}s',flush=True)
    for n in N: print(n,np.round(P[n],2),{k[1]:round(float(np.median(np.abs(v))),2) for k,v in per.items() if k[0]==n})
    json.dump(dict(F=F,g=list(g),P={n:list(P[n]) for n in N}),open(SP+'/solve/ash.json','w'))
