"""mechortho.py - straight views of the mechanism with a fine millimeter grid"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve')
import ortho as O; from edges import load
from PIL import Image, ImageDraw
def mk(n,name,x,z,ppm,depth,tilt,x0=0.,piv=55.):
    a=np.asarray(load(n)).astype(np.float32); X,Z=np.meshgrid(np.arange(x[0],x[1],1/ppm),np.arange(z[1],z[0],-1/ppm)); t=np.radians(tilt); Xs=(X)*np.cos(t)-(Z-piv)*np.sin(t)+x0; Zs=X*np.sin(t)+(Z-piv)*np.cos(t)+piv
    u,v=O.project(np.stack([Xs,np.full_like(X,depth),Zs],-1),n); im=Image.fromarray(np.clip(O.sample(a,u,v),0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    for i in range(int(np.ceil(x[0])),int(x[1])+1):
        m=i%5==0; d.line(((i-x[0])*ppm,0,(i-x[0])*ppm,im.height),fill=(255,0,255,200 if m else 90)); d.text(((i-x[0])*ppm+2,1),str(i),fill=(255,255,0),font_size=20 if m else 15)
    for i in range(int(np.ceil(z[0])),int(z[1])+1):
        m=i%5==0; yy=(z[1]-i)*ppm; d.line((0,yy,im.width,yy),fill=(0,255,255,200 if m else 90)); d.text((2,yy+1),str(i),fill=(255,255,0),font_size=20 if m else 15)
    im.save(f'{SP}/ref/{name}.jpg',quality=92); return im.size
# insert axis offset in body frame: measured so that the collar/dome lip is centred
print(mk('IMG_0998','m_front0',(-21,21),(54,81),44,0.,-1.25,.3)); print(mk('IMG_0998','m_plate',(-9,6),(65,80),100,-5.,-1.25,.3)); print(mk('IMG_0999','m_side',(-13,13),(64,81),70,-12.,.3,.35)); print(mk('IMG_0999','m_sidedome',(-24,24),(53,70),40,0.,.4,.2))
