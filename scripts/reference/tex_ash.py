"""tex_ash.py - the clean malachite of the ashtray, from two photos"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json, time
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
SP=(HOME+'/work'); T=(HOME+'/textures'); sys.path.insert(0,SP+'/solve'); t0=time.time()
from crisp import *; from edges import load; from ash import proj; from ash_unwrap import surf,J; from tone import lin
from stitch import separate
PPM=22.; n=int(2*52*PPM); x=(np.arange(n)+.5)/PPM-52; X,Y=np.meshgrid(x,-x); R=np.hypot(X,Y); PH=np.arctan2(Y,X)
def view(name,spin):
    a=np.asarray(load(name)).astype(np.float32); p=PH+np.radians(spin); P=np.stack([R*np.cos(p),R*np.sin(p),surf(R)],-1).reshape(-1,3); q=proj(P,J['P'][name]).reshape(n,n,2); L=lin(np.stack([map_coordinates(a[...,k],[q[...,1],q[...,0]],order=1) for k in range(3)],-1)); g,s=separate(L); return np.log(g),s/g,L
A,sa,La=view('IMG_0987',0.); B,sb,Lb=view('IMG_1030',4.3)
G=((R<34.2)|((R>41.9)&(R<46.4)))&(R<50)
deg=np.degrees(PH)%360; hl=(gaussian_filter(sa,3)>.05)&(R>41.3)&((deg<62)|(deg>342)); okB=((deg<200)|(deg>345))
wa=np.where(hl,0,1.); wa=gaussian_filter(wa,3)*(wa>0); wb=okB*G*1.
# smooth light in each view, solved against each other + kept low order
def poly(o): return [ (X/50)**i*(Y/50)**j for i in range(o+1) for j in range(o+1) if 0<i+j<=o]
s=(slice(None,None,14),)*2; Ba=np.stack([b[s] for b in poly(3)],-1); m=G[s]
def fitp(y,w,lam):
    XX=np.concatenate([np.ones(m.shape+(1,)),Ba],-1)[m]; W=w[s][m]; yy=gaussian_filter(y,6)[s][m]; D=np.diag([1e-6]+[lam]*Ba.shape[-1]); return np.linalg.solve(XX.T@(W[:,None]*XX)+D,XX.T@(W*yy))
ka=fitp(A,wa*G,60.); full=lambda k: k[0]+sum(c*b for c,b in zip(k[1:],poly(3))); FA=A-full(ka)
both=(wa>.5)&(wb>.5)&G; kb=fitp(B-FA,both*1.,20.); FB=B-full(kb)
ww=np.where(hl|(wa<.05),0,1.); ww=gaussian_filter(ww,8)*(ww>0); t=(FA*ww+FB*wb*.0+FB*(1-ww)*wb)/np.maximum(ww+(1-ww)*wb,1e-3); cov=(ww+(1-ww)*wb)>.05
# rows under the gold ring/rim: radial fill
pol_r=np.arange(0,52,.05); pol_p=np.radians(np.arange(0,360,.1)); PR,PP=np.meshgrid(pol_r,pol_p,indexing='ij'); C_=lambda a,o=1: map_coordinates(a,[(52-PR*np.sin(PP))*PPM-.5,(PR*np.cos(PP)+52)*PPM-.5],order=o,mode='nearest')
Tp=C_(np.where(cov,t,0)); i0,i1=int(34.0/.05),int(42.1/.05); u=np.linspace(0,1,i1-i0)[:,None]; Tp[i0:i1]=(1-u)*gaussian_filter(Tp[i0-1],3)[None]+u*gaussian_filter(Tp[i1],3)[None]; k=int(46.3/.05); Tp[k:]=Tp[k][None]
back=map_coordinates(Tp,[R/.05,(np.degrees(PH)%360)/.1],order=1,mode='nearest'); t=np.where(G&(R<33.9)|(G&(R>42.2)&(R<46.2)),t,back)
q=np.quantile(t[G&cov],[.004,.06,.27,.5,.74,.93,.997]); print('q',np.round(q,2)); v=np.interp(t,q,STOPS)
v=fill(v,np.where(cov|~G,1.,0.)); L=lic(v,np.ones_like(v),n=9,h=1.6,it=2,wrap=False,s2=6); _,_,coh=flow(v,wrap=False); coh=np.clip(coh*1.6-.25,0,1); L=L*coh+gaussian_filter(L,3.)*(1-coh); det=gaussian_filter(v-gaussian_filter(v,3),.8); L=np.clip(L+.25*det,0,1); N=4096; Z=zoom(L,N/n,order=3)[:N,:N]; Z=np.clip(Z+1.0*(Z-gaussian_filter(Z,4)),0,1); C=srgb(colour(Z)); Image.fromarray((C*255+.5).astype(np.uint8)).save(T+'/malachite_ashtray.png'); Image.fromarray((C*255).astype(np.uint8)).resize((1400,1400),Image.LANCZOS).save(SP+'/ref/tex_ash.jpg',quality=90); print(C.shape,f'{time.time()-t0:.0f}s')
