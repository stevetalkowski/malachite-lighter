"""ortho.py <view>: un-project a photo to a true orthographic elevation with a mm grid, using the solved camera."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, json, sys
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
sys.path.insert(0,(HOME+'/work/solve')); from edges import load
SP=(HOME+'/work'); OUT=(HOME+'/measurements')
J=json.load(open(f'{SP}/solve/cams_6100.json')); F=J['F']; g=J['geo']; W,H=2268,4032; R0=23.8
def axes(c):
    D,h,pi,ya,ro=c; C=np.array([0,-D,h]); cy,sy=np.cos(ya),np.sin(ya); f0=np.array([sy,cy,0]); r=np.array([cy,-sy,0]); u=np.array([0,0,1.])
    f=f0*np.cos(pi)-u*np.sin(pi); v=u*np.cos(pi)+f0*np.sin(pi); return C,r*np.cos(ro)+v*np.sin(ro),v*np.cos(ro)-r*np.sin(ro),f
def project(X,n):
    C,r,v,f=axes(J['cams'][n]); d=X-C; z=d@f; return W/2+F*(d@r)/z, H/2-F*(d@v)/z
def Rz(z): zE=g[3]; return np.interp(z,[0,zE,zE+3,zE+8,zE+18,zE+28],[g[8],g[4],g[5],g[6],g[7],R0])
def sample(a,x,y): return np.stack([map_coordinates(a[...,c],[y,x],order=1,mode='constant') for c in range(3)],-1)
def elevation(n,name,x=(-27,27),z=(-2,86),ppm=36,rim=54.6,depth=0.0,crop=None):
    a=np.asarray(load(n)).astype(np.float32); X,Z=np.meshgrid(np.arange(x[0],x[1],1/ppm),np.arange(z[1],z[0],-1/ppm)); R=Rz(Z)
    Y=np.where((Z<rim)&(np.abs(X)<R*.996),-np.sqrt(np.clip(R*R-X*X,0,None)),depth); u,v=project(np.stack([X,Y,Z],-1),n)
    im=Image.fromarray(np.clip(sample(a,u,v),0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    for i in range(int(np.ceil(x[0])),int(x[1])+1):
        m=i%5==0; d.line(((i-x[0])*ppm,0,(i-x[0])*ppm,im.height),fill=(255,0,255,170 if m else 60)); 
        if m: d.text(((i-x[0])*ppm+3,2),str(i),fill=(255,255,0),font_size=20)
    for i in range(int(np.ceil(z[0])),int(z[1])+1):
        m=i%5==0; yy=(z[1]-i)*ppm; d.line((0,yy,im.width,yy),fill=(0,255,255,170 if m else 60)); 
        if m: d.text((3,yy+1),str(i),fill=(255,255,0),font_size=20)
    im.save(f'{OUT}/ortho_{name}.jpg',quality=93); print(name,im.size)
if __name__=='__main__':
    v=sys.argv[1]
    if v=='front': elevation('IMG_0998','front')
    if v=='side': elevation('IMG_0999','side_burner')
    if v=='back': elevation('IMG_1005','back')
    if v=='mech': elevation('IMG_0998','front_mechanism',x=(-24,24),z=(52,85),ppm=38)
    if v=='mechside': elevation('IMG_0999','side_mechanism',x=(-24,24),z=(52,85),ppm=38)
