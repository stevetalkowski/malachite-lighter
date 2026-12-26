"""stitch3.py - takes the light out of the malachite: a smooth brightness per photo is solved against the other photos, then the five strips are blended"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json, time
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
SP=(HOME+'/work'); t0=time.time()
from tone import srgb
S=np.load(SP+'/solve/sep.npz'); P=json.load(open(SP+'/solve/reg2.json')); N=list(P); PPD,PPM=10.,24.; NZ=1344; NP=3600
zmm=56-np.arange(NZ)/PPM; th=np.arange(-80,80,1/PPD); phi=np.arange(NP)/PPD-180
GREEN=((zmm>2.4)&(zmm<36.7))|((zmm>44.9)&(zmm<48.5))
def f(t,p): return p[0]+t*(1+p[1])+np.degrees(p[2]*np.tan(np.radians(t)))
def cols(p):
    ph=f(th,p)-p[0]; q=((phi-p[0]+180)%360)-180; return (np.interp(q,ph,th,left=np.nan,right=np.nan)+80)*PPD
CO={n:cols(P[n]) for n in N}
def warp(a,n,cval=np.nan):
    c=CO[n]; ok=np.isfinite(c); c=np.where(ok,c,0); i=np.clip(c.astype(int),0,a.shape[1]-2); u=(c-i)[None].astype(np.float32); B=a[:,i]*(1-u)+a[:,i+1]*u
    k=P[n][3]*PPM; j=int(np.floor(k)); v=k-j; B=np.roll(B,-j,0)*(1-v)+np.roll(B,-j-1,0)*v; B[:,~ok]=cval; return B
g={n:np.log(S[n+'_g']) for n in N}; s={n:S[n+'_s']/S[n+'_g'] for n in N}
def poly(T,Z): return [T**i*Z**j for i in range(9) for j in range(3) if i+2*j<=8]
T=((phi[None]*0)); st=(16,10); sel=(slice(None,None,st[0]),slice(None,None,st[1])); Zc=((zmm[::st[0]]-28)/28)[:,None]
W={};G={};B={};K={}
for n in N:
    a=warp(gaussian_filter(g[n],4),n)[sel]; c=warp(S[n+'_c'],n,0)[sel]; q=warp(gaussian_filter(s[n],3),n,0)[sel]; ok=np.isfinite(a)
    t=(np.nan_to_num(CO[n][::st[1]],nan=800)/PPD-80)/80; w=np.clip((c-.12)/.35,0,1)*np.exp(-(q/.08)**2)*GREEN[::st[0]][:,None]*ok
    G[n]=np.nan_to_num(a); W[n]=w; B[n]=np.stack([np.broadcast_to(b,w.shape) for b in poly(t[None],Zc)],-1); K[n]=np.zeros(B[n].shape[-1])
A=None
for it in range(300):
    num=sum(W[n]*(G[n]-B[n]@K[n]) for n in N); den=sum(W[n] for n in N)+1e-4; A=num/den; mean=np.mean([K[n] for n in N],0)
    for n in N:
        X=B[n].reshape(-1,B[n].shape[-1]); w=W[n].ravel()[:,None]; y=(G[n]-A).ravel(); lam=np.diag([.2]+[1.2]*(X.shape[1]-1)); K[n]=np.linalg.solve(X.T@(w*X)+lam,X.T@(w[:,0]*y)+lam@mean)
print('illum fit',f'{time.time()-t0:.1f}s')
Zf=((zmm-28)/28)[:,None]; num=np.zeros((NZ,NP),np.float32); den=np.zeros((NZ,NP),np.float32); FL={}; WW={}
zc=np.linspace(0,NZ-1,57).astype(int); xc=np.linspace(0,NP-1,361).astype(int)
for n in N:
    t=(np.nan_to_num(CO[n],nan=800)/PPD-80)/80
    L=sum(k*b for k,b in zip(K[n],poly(t[None],Zf[zc]))); L=np.stack([np.interp(np.arange(NZ),zc,L[:,i]) for i in range(0,NP,4)],1); L=np.repeat(L,4,1)
    a=warp(g[n],n)-L; c=warp(S[n+'_c'],n,0); q=warp(gaussian_filter(s[n],2),n,0); w=(np.clip((c-.10)/.9,0,1)**4*np.exp(-(q/.16)**2)+1e-7*(c>.1))*np.isfinite(a); FL[n]=np.nan_to_num(a).astype(np.float32); WW[n]=w.astype(np.float32)
# two-band blend: broad cross-fade for the low band, sharp (winner takes most) for detail
lo={n:gaussian_filter(FL[n]*(WW[n]>0),30)/np.maximum(gaussian_filter((WW[n]>0).astype(np.float32),30),1e-3) for n in N}
wl={n:gaussian_filter(WW[n],25)*(WW[n]>0)+1e-12*(WW[n]>0) for n in N}; wh={n:WW[n]**3 for n in N}
Alo=sum(lo[n]*wl[n] for n in N)/np.maximum(sum(wl.values()),1e-15); Ahi=sum((FL[n]-lo[n])*wh[n] for n in N)/np.maximum(sum(wh.values()),1e-30); A=Alo+Ahi
np.save(SP+'/solve/mal_A.npy',A.astype(np.float32)); q=np.quantile(A[GREEN],[.005,.05,.25,.5,.75,.95,.995]); print('quant',np.round(q,2),f'{time.time()-t0:.1f}s')
v=np.clip((A-q[0])/(q[-1]-q[0]),0,1); I=Image.fromarray((v*255).astype(np.uint8)); I.resize((2400,896)).save(SP+'/ref/mal_raw.jpg',quality=88)
