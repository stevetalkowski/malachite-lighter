"""assets.py <part> - turns the measuring data into clean pictures for the making-of video (no grid lines burnt in). Output: making_of/src/prep"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[1].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys, os, json
from PIL import Image, ImageOps, ImageDraw
Image.MAX_IMAGE_PIXELS=None
ROOT=HOME; SP=(HOME+'/work'); OUT=ROOT+'/making_of/src/prep'; os.makedirs(OUT,exist_ok=True)
sys.path[:0]=[ROOT+'/scripts/reference',ROOT+'/scripts',SP+'/solve']
def save(a,name,q=94): im=a if isinstance(a,Image.Image) else Image.fromarray(np.clip(a,0,255).astype(np.uint8)); im.save(f'{OUT}/{name}',**({'quality':q} if name.endswith('jpg') else {})); print(name,im.size,flush=True)
part=sys.argv[1]
if part=='thumbs':
    import glob
    for f in sorted(glob.glob(ROOT+'/photo_reference/*.jpeg')):
        im=Image.open(f); im.draft('RGB',(1200,1200)); im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((640,480),Image.LANCZOS); n=os.path.basename(f)[:-5]; im.save(f'{OUT}/th_{n}.jpg',quality=90)
    print('thumbs done')
if part=='morph':                                                       # photo -> orthographic: the look-up slides from the plain photo to the un-projected position
    import ortho as O; from edges import load
    n='IMG_0998'; a=np.asarray(load(n)).astype(np.float32); ppm=18.; x=(-34,34); z=(-4,86); X,Z=np.meshgrid(np.arange(x[0],x[1],1/ppm),np.arange(z[1],z[0],-1/ppm)); R=O.Rz(np.clip(Z,0,90)); body=(Z<54.6)&(np.abs(X)<R*.996)&(Z>=0)
    # the hidden sides beyond the outline follow the same depth as the outline, so that nothing tears
    Y=np.where(body,-np.sqrt(np.clip(R*R-X*X,0,None)),0.); u1,v1=O.project(np.stack([X,Y,Z],-1),n); uc,vc=O.project(np.array([0.,0.,41.]),n); k=O.F/O.J['cams'][n][0]; u0,v0=uc+k*X,vc-k*(Z-41.)
    for i in range(37):
        t=i/36.; t=t*t*(3-2*t); save(O.sample(a,u0*(1-t)+u1*t,v0*(1-t)+v1*t),f'morph_{i:02d}.jpg')
if part=='unwrap':
    import unwrap as U
    for n in ['IMG_0998','IMG_0999','IMG_1003','IMG_1005','IMG_1004']: im,c=U.unwrap(n); save(im[:1344],f'strip_{n}.png'); np.save(f'{OUT}/strip_{n}_c.npy',c[:1344].astype(np.float32))
if part=='merge':                                                       # the strips at their registered angle, merged with the light still in, then without
    P=json.load(open(ROOT+'/scripts/reference/reg2.json')); th=np.arange(-80,80,.1); W=1800; NP=3600; phi=np.arange(NP)/10-180; tot=0; wt=0
    for n,p in P.items():
        im=np.asarray(Image.open(f'{OUT}/strip_{n}.png')).astype(np.float32); c=np.load(f'{OUT}/strip_{n}_c.npy'); ph=th*(1+p[1])+np.degrees(p[2]*np.tan(np.radians(th))); q=((phi-p[0]+180)%360)-180; cc=np.interp(q,ph,(th+80)*10,left=np.nan,right=np.nan); ok=np.isfinite(cc); cc=np.clip(np.where(ok,cc,0),0,1598); i=cc.astype(int); u=(cc-i)[None,:,None]; k=int(round(p[3]*24)); im=np.roll(im,-k,0); c=np.roll(c,-k,0)
        B=im[:,i]*(1-u)+im[:,i+1]*u; w=(c[:,i]*ok)**3+1e-9*ok; tot=tot+B*w[...,None]; wt=wt+w
        A=np.dstack([B,255.*np.broadcast_to(ok,w.shape)*np.clip((c[:,i]-.10)/.12,0,1)]); save(Image.fromarray(A.astype(np.uint8)).resize((W,672),Image.LANCZOS),f'placed_{n}.png')
    save(Image.fromarray(np.clip(tot/np.maximum(wt,1e-12)[...,None],0,255).astype(np.uint8)).resize((W,672),Image.LANCZOS),'merged_light.png')
    A=np.load(ROOT+'/making_of/src/wip/mal_A.npy'); z=56-np.arange(1344)/24; g=((z>2.4)&(z<36.7))|((z>44.9)&(z<48.5)); q=np.quantile(A[g],[.005,.995]); save(Image.fromarray((np.clip((A-q[0])/(q[1]-q[0]),0,1)*255).astype(np.uint8)).resize((W,672),Image.LANCZOS),'nolight.png')
    save(Image.fromarray((np.clip(np.load(ROOT+'/making_of/src/wip/body_v.npy'),0,1)*255).astype(np.uint8)).resize((W,672),Image.LANCZOS),'value.png'); save(Image.open(ROOT+'/textures/malachite_body.png').convert('RGB').resize((W,672),Image.LANCZOS),'colour.png')
    # close-ups of one place in every state: angle -24..24 deg, height 9..36 mm
    a0,a1,z0,z1=-24,24,9,36.5; bx=lambda W_,H_: (int((a0+180)/360*W_),int((56-z1)/56*H_),int((a1+180)/360*W_),int((56-z0)/56*H_)); f=lambda im: im.convert('RGB').crop(bx(*im.size)).resize((1000,1380),Image.LANCZOS)
    save(f(Image.fromarray(np.clip(tot/np.maximum(wt,1e-12)[...,None],0,255).astype(np.uint8))),'zoom_photo.jpg'); save(f(Image.fromarray((np.clip((A-q[0])/(q[1]-q[0]),0,1)*255).astype(np.uint8))),'zoom_nolight.jpg'); save(f(Image.fromarray((np.clip(np.load(ROOT+'/making_of/src/wip/body_v.npy'),0,1)*255).astype(np.uint8))),'zoom_value.jpg'); save(f(Image.open(ROOT+'/textures/malachite_body.png')),'zoom_colour.jpg'); save(f(Image.open(ROOT+'/making_of/src/before/malachite_body.png')),'zoom_before.jpg')
def normal(h,ppm,k=1.):                                                 # height in mm -> tangent-space normal map
    gy,gx=np.gradient(h*ppm*k); n=np.stack([-gx,gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return (n*.5+.5)*255
if part=='relief':
    import relief as R
    im=Image.open(SP+'/ref/IMG_1023_emblem.jpg').convert('RGB').crop((220,330,1180,1130)).resize((1920,1600),Image.LANCZOS); save(im,'emb_photo.jpg')
    kx=1730/5.; ky=1370/3.85; X,Y=np.meshgrid(np.arange(1920),np.arange(1600)); h=R.emblem((X-935)/kx,(815-Y)/ky); h=np.maximum(h,0); save(h/h.max()*255,'emb_height.png'); save(normal(h,kx),'emb_normal.png')
    json.dump([[w,R.spline(P,8).tolist()] for w,P in R.ST],open(OUT+'/emb_strokes.json','w'))
    x0,x1,z0,z1=R.PLATE_BOX; ppm=130; X,Z=np.meshgrid(np.arange(-8.4,4.2,1/ppm),np.arange(79.,65.6,-1/ppm)); hp=R.plate_height(X,Z,R.PEN,.045); save((hp*.4+.5)*255,'pen_height.png'); save(normal(hp*.10,ppm),'pen_normal.png')
    json.dump(dict(box=[-8.4,4.2,65.6,79.],letters=[np.array(P).tolist() for P in R.PEN],lines=[R.spline(P,10).tolist() for P in (R.BL,R.BR)]),open(OUT+'/pen_strokes.json','w'))
    s=np.meshgrid(np.arange(-9,9,1/60),np.arange(4.4,-4.4,-1/60)); hb,_=R.band(*s); hb=np.maximum(hb,0); save(hb/hb.max()*255,'band_height.png'); save(normal(hb,60),'band_normal.png')
if part=='plate':                                                       # orthographic photo of the side plate, without the grid
    import ortho as O; from edges import load
    a=np.asarray(load('IMG_0998')).astype(np.float32); ppm=130; X,Z=np.meshgrid(np.arange(-8.4,4.2,1/ppm),np.arange(79.,65.6,-1/ppm)); t=np.radians(-1.25); piv=55.; Xs=X*np.cos(t)-(Z-piv)*np.sin(t)+.3; Zs=X*np.sin(t)+(Z-piv)*np.cos(t)+piv; u,v=O.project(np.stack([Xs,np.full_like(X,-5.),Zs],-1),'IMG_0998'); save(O.sample(a,u,v),'pen_photo.jpg')
if part=='hdri':
    import subprocess
    for f,wh in (((HOME+'/small_hangar_01_2k.hdr'),(2048,1024)),):
        r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','gbrpf32le','-'],capture_output=True); 
        if r.stderr: print(r.stderr.decode()[:300])
        a=np.frombuffer(r.stdout,np.float32); w,h=wh; print(a.size,w*h*3); g,b,r_=a.reshape(3,h,w); im=np.stack([r_,g,b],-1); print('range',np.quantile(im,[0,.5,.99,1])); e=im*1.1; t=(e*(2.51*e+.03))/(e*(2.43*e+.59)+.14); save(np.clip(t,0,1)**(1/2.2)*255,'hdri.jpg')
