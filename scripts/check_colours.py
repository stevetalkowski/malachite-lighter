"""check_colours.py - samples photo and render at the same surface points (through the solved cameras) and compares colours.   python3 scripts/check_colours.py <render dir>"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[1].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import sys, numpy as np
from PIL import Image, ImageOps
ROOT=HOME; src=open(ROOT+'/scripts/check_photo_match.py').read(); exec(compile(src[:src.index('try: import bpy')],'cams','exec'),globals()); TMP=sys.argv[-1]
def px(cam,X): C,r,v,f=cam; d=X-C; z=d@f; return np.stack([W/2+F*(d@r)/z,H/2-F*(d@v)/z],-1)
def cyl(r,z0,z1,a0,a1,n=90): a,z=np.meshgrid(np.radians(np.linspace(a0,a1,n)),np.linspace(z0,z1,14)); return np.stack([r*np.sin(a),-r*np.cos(a),z],-1).reshape(-1,3)          # angle 0 = towards the camera
def ring(r0,r1,z,n=240): a,r=np.meshgrid(np.linspace(0,2*np.pi,n),np.linspace(r0,r1,6)); return np.stack([r*np.cos(a),r*np.sin(a),0*a+z],-1).reshape(-1,3)
LI=['IMG_0998','IMG_0999','IMG_1005']; AS=['IMG_0987','IMG_0986']; Q=[('gold band',LI,cyl(23.8,50.2,53.6,-50,50)),('gold cords',LI,cyl(23.9,39.2,42.0,-50,50)),('malachite',LI,cyl(23.8,6,34,-55,55)),('dome skirt',LI,cyl(18.5,56.6,57.6,-35,35)),('ashtray cords',AS,ring(35.4,38.8,4.2)),('ashtray rim',AS,ring(47.4,49.8,13.5)),('ashtray malachite',AS,ring(8,30,2.6))]
im={n:(np.asarray(ImageOps.exif_transpose(Image.open(f'{ROOT}/photo_reference/{n}.jpeg')).convert('RGB')).astype(float),np.asarray(Image.open(f'{TMP}/{n}.png').convert('RGB').resize((W,H),Image.LANCZOS)).astype(float)) for n in LI+AS}
for name,ns,X in Q:
    for n in ns:
        p=px(cam_lighter(n) if n in LI else cam_ash(n),X).round().astype(int); ok=(p[:,0]>=0)&(p[:,0]<W)&(p[:,1]>=0)&(p[:,1]<H); p=p[ok]; o=[]
        for i in im[n]:
            c=i[p[:,1],p[:,0]]; m=np.median(c,0); o.append(f"{' '.join('%3d'%v for v in m)}  G/R {m[1]/m[0]:.2f} B/R {m[2]/m[0]:.2f}  dark-light {np.percentile(c.mean(1),10):3.0f}-{np.percentile(c.mean(1),90):3.0f}")
        print(f'{name:18s}{n}  photo {o[0]}  |  model {o[1]}')
REG=[('PENGUIN plate','IMG_0998',(1015,978,1065,1035)),('PENGUIN halo','IMG_0998',(1130,905,1165,950)),('arm','IMG_0998',(920,890,985,962)),('copper block','IMG_0998',(1240,925,1480,970)),('thumb pad','IMG_0998',(1290,855,1540,890)),('cap','IMG_0998',(820,875,895,960)),('dome front','IMG_0998',(820,1150,1500,1250)),('flange','IMG_0998',(760,1370,1500,1395)),('collar of post','IMG_0998',(1320,1060,1400,1110)),
 ('JAPAN plate','IMG_1005',(1065,640,1220,685)),('JAPAN halo','IMG_1005',(1062,550,1100,598)),('copper block','IMG_1005',(875,520,955,580)),('dome back','IMG_1005',(560,850,1500,1000)),('dome burner side','IMG_0999',(1000,1290,1330,1380))]
for name,n,(x0,y0,x1,y1) in REG:
    o=[]
    for i in im[n]: c=i[y0:y1,x0:x1].reshape(-1,3); m=c.mean(0); o.append(f"{' '.join('%3d'%v for v in m)}  G/R {m[1]/m[0]:.2f} B/R {m[2]/m[0]:.2f}  dark-light {np.percentile(c.mean(1),10):3.0f}-{np.percentile(c.mean(1),90):3.0f}")
    print(f'{name:18s}{n}  photo {o[0]}  |  model {o[1]}')
