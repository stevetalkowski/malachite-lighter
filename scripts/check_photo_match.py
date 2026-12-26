"""check_photo_match.py - renders the model through the solved iPhone camera of a reference photo, then sets photo and render side by side.
   Blender -b vintage_lighter.blend -P scripts/check_photo_match.py -- <tmp dir>      then      python3 scripts/check_photo_match.py <tmp dir>"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[1].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import sys, os, json, math
import numpy as np
ROOT=HOME; TMP=sys.argv[-1]; J=json.load(open(ROOT+'/scripts/reference/cams_6100.json')); A=json.load(open(ROOT+'/scripts/reference/ash.json')); F=6100.; W,H=2268,4032
# photo: (azimuth of the china facing the camera, azimuth of the brass insert) - the insert only rests in the body and was turned between photos
LIG={'IMG_0998':(2.25,0.),'IMG_0999':(289.3,270.),'IMG_1005':(226.1,180.)}; ASH={'IMG_0987':0.,'IMG_0986':65.}     # the ashtray was turned between the photos as well (degrees, from the pattern)
def cam_lighter(n):
    D,h,pi,ya,ro=J['cams'][n]; C=np.array([0,-D,h]); f0=np.array([math.sin(ya),math.cos(ya),0]); r=np.array([math.cos(ya),-math.sin(ya),0]); u=np.array([0,0,1.]); f=f0*math.cos(pi)-u*math.sin(pi); v=u*math.cos(pi)+f0*math.sin(pi); return C,r*math.cos(ro)+v*math.sin(ro),v*math.cos(ro)-r*math.sin(ro),f
def cam_ash(n):
    p=A['P'][n]; C=np.array(p[:3]); f=np.array([p[3],p[4],12.])-C; f/=np.linalg.norm(f); up=np.array([0,1.,0]) if abs(f[2])>.95 else np.array([0,0,1.]); r=np.cross(f,up); r/=np.linalg.norm(r); v=np.cross(r,f); return C,r*math.cos(p[5])+v*math.sin(p[5]),v*math.cos(p[5])-r*math.sin(p[5]),f
try: import bpy
except ImportError: bpy=None
if bpy:
    from mathutils import Matrix; import time
    S=bpy.context.scene; S.timeline_markers.clear(); S.frame_set(127); O=bpy.data.objects; L,T=O['LIGHTER'],O['ASHTRAY']; [o.animation_data_clear() for o in (L,T)]; L.location=(0,0,0); T.location=(0,3,0)
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.kernel_optimization_level='OFF'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.samples=48; S.cycles.adaptive_threshold=.05; S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=W,H,50
    body=[O[n] for n in ('China body','Gold line band','Dior monogram 1','Dior monogram 2')]; c=bpy.data.cameras.new('p'); c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=F/W*36; c.clip_start=.004; co=O.new('p',c); S.collection.objects.link(co); S.camera=co
    def shoot(n,cam):
        C,r,v,f=cam; M=Matrix([[*(float(q) for q in (r[i],v[i],-f[i])),float(C[i])*.001] for i in range(3)]+[[0,0,0,1]]); co.matrix_world=M; t=time.time(); S.render.filepath=f'{TMP}/{n}.png'; bpy.ops.render.render(write_still=True); print('MATCH',n,f'{time.time()-t:.1f}s',flush=True)
    ONLY=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else [*LIG,*ASH]
    for n,(b,i) in LIG.items():
        if n not in ONLY: continue
        L.rotation_euler=(0,0,math.radians(-i))
        for o in body: o.rotation_euler=(0,0,math.radians(i-b))
        shoot(n,cam_lighter(n))
    L.location=(0,3,0); T.location=(0,0,0)
    for n,q in ASH.items():
        if n in ONLY: T.rotation_euler=(0,0,math.radians(q)); shoot(n,cam_ash(n))
else:
    from PIL import Image, ImageOps
    def box(n):
        cam=cam_lighter(n) if n in LIG else cam_ash(n); C,r,v,f=cam; R,z1=(25.,81.) if n in LIG else (52.,15.); t=np.linspace(0,2*np.pi,60); X=np.concatenate([np.stack([R*np.cos(t),R*np.sin(t),0*t+z],-1) for z in (0,z1)]); d=X-C; z=d@f; x,y=W/2+F*(d@r)/z,H/2-F*(d@v)/z; m=90; return [int(max(0,x.min()-m)),int(max(0,y.min()-m)),int(min(W,x.max()+m)),int(min(H,y.max()+m))]
    rows=[]
    for n in [*LIG,*ASH]:
        a=ImageOps.exif_transpose(Image.open(f'{ROOT}/photo_reference/{n}.jpeg')).convert('RGB'); b=Image.open(f'{TMP}/{n}.png').convert('RGB').resize((W,H),Image.LANCZOS); q=box(n); a,b=a.crop(q),b.crop(q); h=1500 if n in LIG else 1000; a,b=[i.resize((i.width*h//i.height,h),Image.LANCZOS) for i in (a,b)]; o=Image.new('RGB',(a.width*2+12,h),(255,255,255)); o.paste(a,(0,0)); o.paste(b,(a.width+12,0)); o.save(f'{ROOT}/measurements/photo_vs_model_{n}.jpg',quality=92); print(n,o.size)
