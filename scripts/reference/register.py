"""closed-loop registration of the un-projected photos (fast, decimated). phi = phi0 + a*theta + eps*tan(theta)"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json, time
from scipy.ndimage import gaussian_filter
from scipy.optimize import minimize
SP=(HOME+'/work'); t0=time.time()
S=np.load(SP+'/solve/sep.npz'); PPD,PPM=10.,24.; d=5
N=['IMG_0998','IMG_1003','IMG_1005','IMG_0999','IMG_1004']; NZ=1344; zmm=(56-np.arange(NZ)/PPM)[::d]; th=(np.arange(-80,80,1/PPD))[::d]; phi=np.arange(-180,180,.5)
G=((zmm>2.8)&(zmm<36.4))|((zmm>45.2)&(zmm<48.2))
V={};C={}
for n in N:
    g=gaussian_filter(np.log(S[n+'_g']),(6,3))[::d,::d]; w=(np.repeat(G[:,None],g.shape[1],1)*(S[n+'_c'][::d,::d]>.08)).astype(float)
    sg=(18,16); W=gaussian_filter(w,sg)+1e-6; m=gaussian_filter(g*w,sg)/W; v=np.sqrt(gaussian_filter((g-m)**2*w,sg)/W)+.06; V[n]=(g-m)/v*w; C[n]=np.clip((S[n+'_c'][::d,::d]-.08)/.35,0,1)*w
KN={'IMG_0998':[(-1.9,0)],'IMG_1004':[(10.3,0)],'IMG_1003':[(-45.35,90),(44.55,180)],'IMG_1005':[(-45.5,180),(43.3,270)],'IMG_0999':[(-19.6,270),(71.7,360)]}
def f(t,p): return p[0]+t*(1+p[1])+np.degrees(p[2]*np.tan(np.radians(t)))
def glob(A,p,dz,tl):
    tt=th; ph=f(tt,p); q=(phi[:,None]-ph[None]+180)%360-180
    ph0=p[0]; ploc=((phi-ph0+180)%360)-180; t=np.interp(ploc,ph-ph0,tt,left=np.nan,right=np.nan); c=(t+80)*2; ok=np.isfinite(c); c=np.where(ok,c,0); i=np.clip(c.astype(int),0,A.shape[1]-2); u=c-i
    B=A[:,i]*(1-u)+A[:,i+1]*u; B[:,~ok]=0
    return B
def pack(x): return {n:(x[4*i]*10+P0[n],x[4*i+1]*.01,x[4*i+2]*.01,x[4*i+3]) for i,n in enumerate(N)}
P0={'IMG_0998':1.9,'IMG_1004':-10.3,'IMG_1003':135.4,'IMG_1005':225.9,'IMG_0999':289.0}
from scipy.ndimage import shift
def sh(B,dz): 
    k=dz*PPM/d; i=int(np.floor(k)); u=k-i; r=np.roll(B,-i,0)*(1-u)+np.roll(B,-i-1,0)*u; return r
pairs=[('IMG_0998','IMG_1003'),('IMG_1003','IMG_1005'),('IMG_1005','IMG_0999'),('IMG_0999','IMG_0998'),('IMG_1004','IMG_0998')]
def loss(x,rep=False):
    p=pack(x); g={}; 
    for n in N: q=p[n]; g[n]=(sh(glob(V[n],q[:3],0,0),q[3]),glob(C[n],q[:3],0,0))
    L=0; out=[]
    for a,b in pairs:
        w=np.minimum(g[a][1],g[b][1]); A,B=g[a][0],g[b][0]; s=w.sum()
        if s<20: L+=1; out.append(0); continue
        A=A-(w*A).sum()/s; B=B-(w*B).sum()/s; r=(w*A*B).sum()/np.sqrt((w*A*A).sum()*(w*B*B).sum()+1e-9); L-=r; out.append(r)
    for n in N:
        for t,k in KN[n]: e=(f(t,p[n])-k+180)%360-180; L+=.03*(e/.8)**2
        L+=.004*x[4*N.index(n)+1]**2+.004*x[4*N.index(n)+2]**2+.05*p[n][3]**2
    return (L,out,p) if rep else L
x=np.zeros(4*len(N)); best=None
for e0 in (0.,1.,2.):
    x0=np.zeros(4*len(N)); x0[2::4]=e0; r=minimize(loss,x0,method='Powell',options=dict(maxiter=4,xtol=.01,ftol=1e-4),bounds=[(-.6,.6),(-4,4),(-4,4),(-.8,.8)]*len(N))
    if best is None or r.fun<best.fun: best=r
    print(e0,round(r.fun,3),[round(k,3) for k in loss(r.x,True)[1]],f'{time.time()-t0:.0f}s',flush=True)
L,o,p=loss(best.x,True)
for n in N: print(n,'phi0 %.2f a %.4f eps %.4f dz %.2f'%p[n],'knots',[round(((f(t,p[n])-k+180)%360-180),2) for t,k in KN[n]])
json.dump(p,open(SP+'/solve/reg2.json','w'))
