"""Find the gold/green boundaries on the china body automatically, column by column."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, json
from PIL import Image, ImageOps, ImageCms, ImageDraw
import io
from scipy.ndimage import gaussian_filter
SP=(HOME+'/work'); SRC=(HOME+'/photo_reference')
def load(n):
    im=ImageOps.exif_transpose(Image.open(f'{SRC}/{n}.jpeg')); p=im.info.get('icc_profile')
    if p: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(p)),ImageCms.createProfile('sRGB'),outputMode='RGB')
    return im.convert('RGB')
# rough search windows (original px): x range, then approx y at centre for each boundary, half-search
JOBS={
 'IMG_0998':dict(x=(620,1676),B=(1522,30),C=(1652,30),D=(1788,32),E=(2640,75)),
 'IMG_0999':dict(x=(640,1735),B=(1590,50),C=(1730,45),D=(1865,50),E=(2745,80)),
 'IMG_1003':dict(x=(372,1955),B=(1565,85),C=(1760,95),D=(1970,95),E=(3190,140)),
 'IMG_1005':dict(x=(420,1840),B=(1400,65),C=(1575,85),D=(1755,85),E=(2850,120)),
 'IMG_1004':dict(x=(435,1920),B=(1550,60),C=(1740,75),D=(1930,75),E=(3100,140)),
}
def run():
    out={}
    for n,j in JOBS.items():
        im=load(n); a=np.asarray(im).astype(np.float32)/255; g=gaussian_filter(a[...,0]-a[...,1],(1.6,2.5))   # >0 gold, <0 green
        d=ImageDraw.Draw(im); res={}
        for k,sgn in (('B',-1),('C',1),('D',-1),('E',1)):       # gold->green, green->gold, ...
            yc,h=j[k]; pts=[]
            # follow the curve: ellipse-like sag, so search relative to a parabola guess refined iteratively
            xs=np.arange(j['x'][0],j['x'][1],6); xm=(j['x'][0]+j['x'][1])/2; hw=(j['x'][1]-j['x'][0])/2
            col=[]
            for x in xs:
                y0=yc-h; y1=yc+h; seg=g[y0:y1,x]*sgn; dg=np.gradient(seg); 
                cr=np.nonzero((seg[:-1]<0)&(seg[1:]>=0))[0]
                if len(cr)==0: continue
                c=cr[np.argmax(dg[cr])]; t=-seg[c]/(seg[c+1]-seg[c]+1e-9); 
                if dg[c]<0.012: continue
                col.append((x,y0+c+t))
            col=np.array(col)
            # robust quadratic-ish fit to throw away highlight outliers
            u=(col[:,0]-xm)/hw; keep=np.ones(len(u),bool)
            A=np.stack([np.ones_like(u),u,np.sqrt(np.clip(1.0004-u*u*0.985,0,None))],1)
            for _ in range(12):
                c,*_=np.linalg.lstsq(A[keep],col[keep,1],rcond=None); r=col[:,1]-A@c; s=1.4826*np.median(np.abs(r[keep]))+.3; keep=np.abs(r)<3*s
            res[k]=col[keep].tolist(); print(n,k,'pts',keep.sum(),'/',len(keep),'rms',round(float(np.sqrt(np.mean(r[keep]**2))),2),'coef',np.round(c,1))
            for x,y in col[keep]: d.ellipse((x-3,y-3,x+3,y+3),fill=(255,0,255))
        out[n]=res; im.thumbnail((900,1600)); im.save(f'{SP}/solve/{n}_edges.jpg',quality=88)
    json.dump(out,open(f'{SP}/solve/edges.json','w'))
if __name__=='__main__': run()
