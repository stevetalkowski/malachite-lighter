"""stitch.py: 360 degree malachite albedo from 5 un-projected photos (specular separated, light evened out, blended)."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, gaussian_filter1d
from scipy.optimize import minimize
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve')
from unwrap import unwrap,PPD,PPM
from tone import lin,srgb
PH={'IMG_0998':1.9,'IMG_1004':-10.3,'IMG_1003':135.4,'IMG_1005':225.9,'IMG_0999':289.0}
Z0,Z1=0.,56.; NZ=int((Z1-Z0)*PPM); NP=int(360*PPD)
def separate(L):
    R,G,B=L[...,0],L[...,1],L[...,2]
    clean=(R<.10*G)&(G>.03); beta=np.median((B/np.maximum(G,1e-4))[clean]); beta=np.clip(beta,.40,.52)
    rho=np.interp(G,[.1,.3,.45,.6],[.02,.07,.13,.17])
    s=np.minimum((R-rho*G)/(1-rho),(B-(beta+.03)*G)/(1-beta-.03)*1.15); s=gaussian_filter(np.clip(s,0,None),1.2)
    return np.clip(G-s,.002,None),s
def build():
    D={}
    for n,p0 in PH.items():
        im,c=unwrap(n,span=80,z0=Z0,z1=Z1); L=lin(im)[:NZ]; g,s=separate(L); D[n]=dict(g=g,s=s,c=c[:NZ],L=L)
    return D
def place(a,p0,dz=0,sc=1,tilt=0,order=1):
    """local (theta) map -> global (phi) map"""
    phi=np.arange(NP)/PPD-180; th=((phi-p0+180)%360-180)/sc; col=(th+80)*PPD; rows=np.arange(NZ)[:,None]+dz*PPM+tilt*PPM*th[None]/80; cc=np.broadcast_to(col[None],(NZ,NP))
    return map_coordinates(a,[np.broadcast_to(rows,(NZ,NP)),cc],order=order,mode='constant',cval=np.nan)
if __name__=='__main__':
    D=build(); np.savez_compressed(SP+'/solve/sep.npz',**{f'{n}_{k}':D[n][k].astype(np.float32) for n in D for k in ('g','s','c')})
    # preview: separated tone per photo
    ims=[]
    for n in ['IMG_0998','IMG_1003','IMG_1005','IMG_0999']:
        ims.append(Image.fromarray((srgb(D[n]['g'])*255).astype(np.uint8)).resize((1000,840))); ims.append(Image.fromarray((srgb(D[n]['s'])*255).astype(np.uint8)).resize((1000,840)))
    o=Image.new('L',(2000,840*4)); [o.paste(im,((i%2)*1000,(i//2)*840)) for i,im in enumerate(ims)]; o.resize((1200,2016)).save(SP+'/ref/sep.jpg',quality=88)
