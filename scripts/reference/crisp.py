"""Shared clean-up: follow the malachite bands (structure tensor) and smooth along them, fill masked blemishes, upsample, map to pigment colours."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
def flow(t,s1=1.5,s2=7,wrap=True):
    m=('nearest','wrap') if wrap else ('nearest','nearest'); g=lambda a,s,o=(0,0): gaussian_filter(a,s,order=o,mode=m)
    gy=g(t,s1,(1,0)); gx=g(t,s1,(0,1)); a=g(gx*gx,s2); b=g(gx*gy,s2); c=g(gy*gy,s2); th=.5*np.arctan2(2*b,a-c)+np.pi/2; coh=np.sqrt((a-c)**2+4*b*b)/(a+c+1e-6); return np.cos(th),np.sin(th),coh
def lic(t,w,n=10,h=1.6,it=2,wrap=True,s2=7):
    H,W=t.shape; Y,X=np.mgrid[0:H,0:W].astype(np.float32); mode='wrap' if wrap else 'nearest'
    smp=lambda a,y,x: map_coordinates(a,[y,x],order=1,mode='grid-wrap' if wrap else 'nearest',prefilter=False)
    for _ in range(it):
        base=gaussian_filter(t*w,2.)/np.maximum(gaussian_filter(w,2.),1e-3); tt=np.where(w>.5,t,base); u,v,coh=flow(tt,s2=s2,wrap=wrap); num=t*w*1.; den=w*1.; 
        for sg in (1,-1):
            y=Y.copy(); x=X.copy(); du,dv=u*sg,v*sg
            for k in range(1,n+1):
                y=np.clip(y+dv*h,0,H-1); x=x+du*h
                if not wrap: x=np.clip(x,0,W-1)
                nu=smp(u,y,x); nv=smp(v,y,x); f=np.sign(nu*du+nv*dv); f[f==0]=1; du=nu*f; dv=nv*f; g=np.exp(-(k/n*1.6)**2); ww=smp(w,y,x)*g; num+=smp(t,y,x)*ww; den+=ww
        t=num/np.maximum(den,1e-4); w=np.clip(den/ (n*.5),0,1); w=np.where(w>.15,1.,w)
    return t
STOPS=np.array([0,.12,.30,.50,.70,.86,1.0]); LIN=np.array([[.0040,.064,.040],[.0060,.092,.057],[.0100,.155,.093],[.018,.250,.144],[.036,.360,.205],[.064,.470,.275],[.100,.570,.345]])   # linear sRGB pigment ramp measured from the photos; darks lifted so that they render as deep teal, not black
def colour(v): return np.stack([np.interp(v,STOPS,LIN[:,k]) for k in range(3)],-1)
def srgb(l): l=np.clip(l,0,1); return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)

def fill(t,w,reach=130,h=1.3,s2=14):
    """carry the bands across masked holes: direction from the surrounding structure tensor, value traced from both ends"""
    from scipy.ndimage import binary_erosion, binary_dilation, label, find_objects
    out=t.copy(); hole=w<.5; lab,k=label(binary_dilation(hole,iterations=6)); H,W=t.shape
    for sl in find_objects(lab):
        y0,y1=max(sl[0].start-90,0),min(sl[0].stop+90,H); x0,x1=max(sl[1].start-90,0),min(sl[1].stop+90,W); a=out[y0:y1,x0:x1]; m=~hole[y0:y1,x0:x1]; 
        nc=lambda q,s: gaussian_filter(q*m,s)/np.maximum(gaussian_filter(m*1.,s),1e-5)
        base=np.where(m,a,nc(a,10)); g=gaussian_filter(base,1.8); gy,gx=np.gradient(g); me=binary_erosion(m,iterations=6)*1.; N=lambda q: gaussian_filter(q*me,s2)/np.maximum(gaussian_filter(me,s2),1e-6)
        A,B,C=N(gx*gx),N(gx*gy),N(gy*gy); th=.5*np.arctan2(2*B,A-C)+np.pi/2; u,v=np.cos(th),np.sin(th)
        Y,X=np.nonzero(~m); val=[];dist=[]
        for sg in (1,-1):
            y=Y.astype(float); x=X.astype(float); du,dv=u[Y,X]*sg,v[Y,X]*sg; done=np.zeros(len(Y),bool); d=np.full(len(Y),1e3); q=base[Y,X].copy()
            for s in range(int(reach/h)):
                y=np.where(done,y,np.clip(y+dv*h,0,a.shape[0]-1)); x=np.where(done,x,np.clip(x+du*h,0,a.shape[1]-1)); iy,ix=np.round(y).astype(int),np.round(x).astype(int); hit=m[iy,ix]&~done; q[hit]=map_coordinates(gaussian_filter(base,.8),[y[hit],x[hit]],order=1); d[hit]=s+1; done|=hit
                nu,nv=u[iy,ix],v[iy,ix]; f=np.sign(nu*du+nv*dv); f[f==0]=1; du,dv=nu*f,nv*f
                if done.all(): break
            val.append(q); dist.append(d)
        wA,wB=1/dist[0],1/dist[1]; r=a.copy(); r[Y,X]=(val[0]*wA+val[1]*wB)/(wA+wB); soft=gaussian_filter(r,1.5); r=np.where(m,r,soft); out[y0:y1,x0:x1]=r
    return out
