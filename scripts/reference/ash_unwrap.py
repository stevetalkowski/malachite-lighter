"""ash_unwrap.py - unrolls the three photos of the ashtray: angle from left to right, distance from the middle from bottom to top"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve')
from edges import load
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
from ash import proj,view
J=json.load(open(SP+'/solve/ash.json')); g=J['g']; PPD=10
def surf(r): return np.interp(r,[0,33,g[5],g[3],g[1],50.8,53],[g[4]-.35,g[4]-.25,g[4],g[2],g[0],15.,15.])
def unwrap(n,r0=0,r1=52.,ppm=24.,ppd=PPD):
    a=np.asarray(load(n)).astype(np.float32); ph=np.radians(np.arange(0,360,1/ppd)); r=np.arange(r1,r0,-1/ppm); P,R=np.meshgrid(ph,r); X=np.stack([R*np.cos(P),R*np.sin(P),surf(R)],-1); q=proj(X.reshape(-1,3),J['P'][n]).reshape(*P.shape,2)
    return np.stack([map_coordinates(a[...,k],[q[...,1],q[...,0]],order=1) for k in range(3)],-1),r
if __name__=='__main__':
    ims=[]
    for n in ['IMG_0987','IMG_1030','IMG_0986']:
        im,r=unwrap(n,r0=20); I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); d=ImageDraw.Draw(I)
        for k in range(0,360,30): d.line((k*PPD,0,k*PPD,I.height),fill=(255,0,255)); d.text((k*PPD+4,4),str(k),fill=(255,255,0),font_size=40)
        for k in range(20,52,5): y=(52-k)*24; d.line((0,y,I.width,y),fill=(0,255,255)); d.text((4,y),str(k),fill=(255,255,0),font_size=36)
        ims.append(I.resize((1900,406)))
    o=Image.new('RGB',(1900,406*3)); [o.paste(i,(0,406*k)) for k,i in enumerate(ims)]; o.save(SP+'/ref/ash_unwrap.jpg',quality=90)
