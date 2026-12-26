"""tex_body.py - the clean malachite of the body: gaps filled along the pattern, colors set, 8192 x 3072 pixels"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json, time
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
SP=(HOME+'/work'); T=(HOME+'/textures'); sys.path.insert(0,SP+'/solve'); t0=time.time()
from crisp import *
A=np.load(SP+'/solve/mal_A.npy'); NZ,NP=A.shape; PPM=24.; z=56-np.arange(NZ)/PPM; phi=np.arange(NP)/10-180
w=np.ones_like(A); bad=(z<2.2)|((z>36.6)&(z<45.05))|(z>48.45)
# exact outline of the gold: four cords plus the scalloped knots at 0/90/180/270 degrees, grown by 0.15 mm
ph,zz=np.meshgrid(phi,z); sk=((ph+45)%90-45)*np.radians(1)*23.8; zc=zz-40.62; dk=np.full(A.shape,9.)
for bx in (-2.595,-.865,.865,2.595): dk=np.minimum(dk,np.hypot(sk-bx,np.maximum(np.abs(zc)-2.88,0))-.40)
goldm=(np.minimum(np.abs(zc)-2.72,dk-.33)<.10)|(zz>48.86)|(zz<2.2); w[goldm]=0
# blemishes left in the photos: glaze chips, reflection residue
def box(p0,p1,z0,z1): w[np.ix_((z>z0)&(z<z1),(phi>p0)&(phi<p1))]=0
for b in [(-7.2,-3.4,5.8,16.6),(36,39.2,13.4,17.0),(-141,-136,12,14.2),(-176.2,-172.4,25.2,28.8),(-83.6,-77.6,14,27.5),(-130.6,-126.2,2.4,7.4),(-147.5,-141.5,29.5,36.4),(-154.2,-141.6,35.6,38.1)]: box(*b)
for e in [135.2]: pass
t=A.copy()
# glaze chip on the front teardrop (phi 12-17, z 24-28.2): continue the rings through it along their own path, using the intact rings just above and below
cz=np.array([22.6,23.2,24.0,25.0,26.0,27.0,28.0,28.6,29.3,30.0]); cp=np.array([10.05,10.95,12.0,13.0,13.75,14.12,14.18,13.98,13.45,12.72]); path=lambda q: np.interp(q,np.linspace(22.6,30,75),gaussian_filter(np.interp(np.linspace(22.6,30,75),cz,cp),3,mode='nearest'))
dl=np.arange(-3.4,6.,.1); prof=lambda a,b: np.median([np.interp(path(q)+dl,phi,gaussian_filter(A[np.argmin(abs(z-q))],1.5)) for q in np.arange(a,b,.05)],0); top,bot=prof(28.35,29.3),prof(23.1,23.95)
for q in range(len(z)):
    if 23.9<z[q]<28.4:
        s_=np.clip((z[q]-24.1)/4.1,0,1); s_=s_*s_*(3-2*s_); new=np.interp(phi-path(z[q]),dl,top*s_+bot*(1-s_)); d_=phi-path(z[q]); m=np.clip((d_+2.6)/.7,0,1)*np.clip((4.3-d_)/.7,0,1)*min(1,(28.4-z[q])/.25,(z[q]-23.9)/.25); t[q]=t[q]*(1-m)+new*m
q=np.quantile(A[~bad],[.004,.06,.27,.5,.74,.93,.997]); print('q',np.round(q,2))
v=fill(np.interp(t,q,STOPS),w); 
from scipy.ndimage import distance_transform_edt
dist,(iy,ix)=distance_transform_edt(w<.5,return_indices=True); near=gaussian_filter(np.interp(t,q,STOPS)[iy,ix],1.); k=np.exp(-(dist/27.)**4)*(dist>0); v=v*(1-k)+near*k; w=np.ones_like(w)      # seamless for the first 0.4 mm under the gold
seam=int((135.2+180)*10); L=lic(np.roll(v,-seam,1)[:,:],np.roll(w,-seam,1),n=11,h=1.7,it=2,wrap=False)   # do not smooth across the real decal seam
L=np.roll(L,seam,1); _,_,coh=flow(v); coh=np.clip(coh*1.6-.25,0,1); L=L*coh+gaussian_filter(L,3.2,mode=('nearest','wrap'))*(1-coh); det=gaussian_filter(v-gaussian_filter(v,3),.8); L=np.clip(L+.25*det*w,0,1)
W,Hh=8192,3072; Z=zoom(np.pad(L,((0,0),(8,8)),mode='wrap'),(Hh/NZ,W/NP),order=3); k=int(round(8*W/NP)); Z=Z[:,k:k+W]; 
if Z.shape[1]<W: Z=np.pad(Z,((0,0),(0,W-Z.shape[1])),mode='edge')
Z=np.clip(Z+1.1*(Z-gaussian_filter(Z,5,mode=('nearest','wrap'))),0,1); C=srgb(colour(Z)); Image.fromarray((C*255+.5).astype(np.uint8)).save(T+'/malachite_body.png'); np.save(SP+'/solve/body_v.npy',L.astype(np.float32)); json.dump(list(map(float,q)),open(SP+'/solve/body_q.json','w'))
Image.fromarray((C*255).astype(np.uint8)).resize((2400,900),Image.LANCZOS).save(SP+'/ref/tex_body.jpg',quality=90); Image.fromarray((C[300:1200,2900:5300]*255).astype(np.uint8)).save(SP+'/ref/tex_body_zoom2.jpg',quality=90); print(C.shape,f'{time.time()-t0:.0f}s')
