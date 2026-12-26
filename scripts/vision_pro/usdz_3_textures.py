"""Vision Pro model, step 3 - turns the bakes into texture files (JPEG).   python3 usdz_3_textures.py <workdir>
Quick Look on Vision Pro gives all pictures of a file together 150 MB of memory; whatever is above that it shrinks by itself, the biggest first. So the pixels are handed out here, once for the set
and once for the lighter alone. A colour picture costs 4 bytes per pixel, a gray one only 1: shading, roughness and metal are separate gray pictures (three values packed into one picture, as games do
it, come out wrong on Vision Pro: china turns black), and the white china is a gray picture with a tint."""
import numpy as np, sys, os, json
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]; T=D+'/tex'; os.makedirs(T,exist_ok=True); KB=lambda f: os.path.getsize(f'{T}/{f}')/1e6
def fill(x,w):
    """push-pull: spreads the colours of the parts into the empty space between them, so that small versions of the picture never pick up black"""
    if w.min()>0 or min(x.shape[:2])<2: return x
    q=lambda a:(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2]); h,b=x.shape[:2]; p=((0,h%2),(0,b%2),(0,0)); xx,ww=np.pad(x*w,p,mode='edge'),np.pad(w,p,mode='edge'); sw=q(ww); lo=fill(np.where(sw>0,q(xx)/np.maximum(sw,1e-6),0.),(sw>0).astype(np.float32)); return x*w+lo.repeat(2,0).repeat(2,1)[:h,:b]*(1-w)
def load(n): a=np.load(f'{D}/{n}.npy').astype(np.float32); return fill(a[...,:3],(a[...,3:]>.5).astype(np.float32))
def size(x,wh):                                                             # clean scaling, channel by channel
    if (x.shape[1],x.shape[0])==tuple(wh): return x
    return np.stack([np.asarray(Image.fromarray(x[...,k].astype(np.float32)).resize(wh,Image.LANCZOS if wh[0]<x.shape[1] else Image.BICUBIC)) for k in range(x.shape[2])],-1)
srgb=lambda x: np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-6,None)**(1/2.4)-.055)
def put(x,name,q=None,dither=0.):
    r=np.random.default_rng(1); d=(r.random(x.shape,np.float32)-.5)*dither; im=Image.fromarray(np.clip(np.round(x*255+d),0,255).astype(np.uint8)); im.save(f'{T}/{name}.jpg',quality=q,subsampling=0,optimize=True) if q else im.save(f'{T}/{name}.png',optimize=True); return f"{name} {im.size} {KB(name+('.jpg' if q else '.png')):.2f} MB"
P2=lambda w,h=0: (w,h or w)
SHARED=dict(gold=dict(color=P2(2048,256),normal=P2(4096,512),rough=P2(2048,256),ao=P2(2048,256)),under=dict(gray=P2(1024),rough=P2(512),ao=P2(512)))
PLAN=dict(
 set=dict(SHARED,bronze=dict(color=P2(2048),normal=P2(2048),rough=P2(2048),metal=P2(1024),ao=P2(2048)),body=dict(color=P2(3072,1260),rough=P2(1536,630),metal=P2(2048,840),ao=P2(1024,420)),
  ash_top=dict(color=P2(2048),rough=P2(1024),metal=P2(1536),ao=P2(1024)),ash_under=dict(gray=P2(1536),rough=P2(512),ao=P2(512)),ash_gold=SHARED['gold']),
 solo=dict(SHARED,bronze=dict(color=P2(3072),normal=P2(2048),rough=P2(2048),metal=P2(1024),ao=P2(2048)),body=dict(color=P2(4096,1680),rough=P2(2048,840),metal=P2(2048,840),ao=P2(2048,840))))
QU=dict(color=91,gray=92,normal=93,rough=91,metal=92,ao=91)
# the glaze needs no normal picture: its waves are 0.2 degrees, half a step of an 8-bit picture, and only gave grain in the reflections
CAV=dict(body=0.,under=0.,gold=.25,bronze=.45,ash_top=0.,ash_under=0.,ash_gold=.25)      # metal in corners reflects dark neighbours: part of the shading goes into the colour
def ao(s,solo=False):
    if s=='bronze': a,b=load('bronze_ao0')[...,:1],load('bronze_ao1')[...,:1]; return .30*a+.70*np.maximum(a,b)            # parts move: mostly the brighter of the two poses
    if s=='gold': return load('gold_ao0')[...,:1]
    return load(f"{s}_ao{'solo' if solo else 'set'}")[...,:1]
cost=lambda wh,ch: -(-(wh[0]*wh[1]*(4 if ch in('color','normal') else 1)*4/3)//16384)*16        # KB, as Quick Look counts it (with the smaller copies of each picture)
_c={}
def get(n):
    if n not in _c: _c[n]=load(n)
    return _c[n]
def make(job):
    s,ch,wh,solo=job; name=f"{s}_{ch}{('_solo' if solo else '_set') if ch=='ao' and s in('body','under') else ''}_{wh[0]}"; tint=None
    if ch in('color','gray'):
        x=size(get(s+'_color'),wh); k=CAV[s]
        if k: x=x*(1-k+k*size(np.clip(ao(s),0,1)**.8,wh))
        x=np.clip(x,0,1)
        if ch=='gray': m=x.reshape(-1,3).mean(0); tint=(m/m.max()).round(4).tolist(); x=x@(m/(m@m))[:,None]*m.max()
        x=srgb(np.clip(x,0,1))
    elif ch=='normal': x=size(get(s+'_normal')*2-1,wh); x=x/(np.linalg.norm(x,axis=2,keepdims=True)+1e-9)*.5+.5
    elif ch=='ao': x=np.clip(np.clip(size(ao(s,solo),wh),0,1)*1.06,0,1)**(.85 if s in('bronze','gold','ash_gold') else 1.)
    else: x=np.clip(size(get(s+'_rm')[...,1:2] if ch=='rough' else get(s+'_rm')[...,2:3],wh),.03 if ch=='rough' else 0.,1)
    im=Image.fromarray(np.clip(np.round((x if x.shape[2]==3 else x[...,0])*255),0,255).astype(np.uint8)); im.save(f'{T}/{name}.jpg',quality=QU[ch],subsampling=0,optimize=True); return job,name+'.jpg',tint
if __name__=='__main__':
    jobs=sorted({(s,ch,wh,v=='solo' if ch=='ao' and s in('body','under') else False) for v in PLAN for s in PLAN[v] for ch,wh in PLAN[v][s].items()}); [get(n) for n in sorted({s+x for s,*_ in jobs for x in('_color','_rm')})]
    with ThreadPoolExecutor(6) as e: done={j:(f,tint) for j,f,tint in e.map(make,jobs)}
    look={v:{s:{ch:done[(s,ch,wh,v=='solo' if ch=='ao' and s in('body','under') else False)] for ch,wh in PLAN[v][s].items()} for s in PLAN[v]} for v in PLAN}; json.dump(look,open(T+'/plan.json','w'),indent=1)
    for v in PLAN: print(v,'surfaces',round(sum(cost(wh,ch) for s in PLAN[v] for ch,wh in PLAN[v][s].items())/1024,1),'of 150 MB, files',round(sum(KB(f) for f in {f for s in look[v].values() for f,_ in s.values()}),1),'MB')
