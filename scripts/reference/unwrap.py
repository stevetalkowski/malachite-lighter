"""unwrap.py: un-project each photo onto the lathe surface -> (azimuth, height) maps, registered on the knots."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys
from PIL import Image, ImageDraw
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve')
import ortho as O
from edges import load
PPD=10.0   # px per degree
PPM=24.0   # px per mm (height)
def unwrap(n,span=80,z0=-1,z1=56):
    a=np.asarray(load(n)).astype(np.float32); th=np.radians(np.arange(-span,span,1/PPD)); z=np.arange(z1,z0,-1/PPM)
    T,Z=np.meshgrid(th,z); R=O.Rz(Z); X=np.stack([R*np.sin(T),-R*np.cos(T),Z],-1); u,v=O.project(X,n)
    C,r,vv,f=O.axes(O.J['cams'][n]); N=np.stack([np.sin(T),-np.cos(T),0*T],-1); d=C-X; d/=np.linalg.norm(d,axis=-1,keepdims=True); cosv=(N*d).sum(-1)
    return O.sample(a,u,v),np.clip(cosv,0,1)
if __name__=='__main__':
    for n in ['IMG_0998','IMG_0999','IMG_1003','IMG_1005','IMG_1004']:
        im,c=unwrap(n); I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); d=ImageDraw.Draw(I)
        for deg in range(-80,80,10): x=(deg+80)*PPD; d.line((x,0,x,I.height),fill=(255,0,255) if deg%30==0 else (160,60,160)); d.text((x+3,3),str(deg),fill=(255,255,0),font_size=26)
        for zz in range(0,56,5): y=(56-zz)*PPM; d.line((0,y,I.width,y),fill=(0,200,200)); d.text((3,y),str(zz),fill=(255,255,0),font_size=24)
        I.save(f'{SP}/ref/unwrap_{n}.jpg',quality=90); print(n,I.size)
