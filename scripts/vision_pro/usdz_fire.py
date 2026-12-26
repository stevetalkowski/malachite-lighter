"""usdz_fire.py - flame and sparks for RealityKit / Quick Look on Vision Pro, only with standard materials (see fire_test.py for the experiments).
Flame: 20 glowing shells, one inside the other, in one mesh, inner ones first; bent by a skeleton. Their colours are worked out so that together they look like the flame of the film.
Sparks: the seven ready-made pictures of scripts/burst.py, each switched on for 1/24 s."""
import os, math, numpy as np
from PIL import Image
lin=lambda x: np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x: np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def save(a,fp): Image.fromarray(np.clip(a*255+.5,0,255).astype('u1')).save(fp)
opac=lambda c: np.clip(c.max(-1)*1.15,0,1)**.8*.92                        # how much of the room behind the flame is covered
def film_flame(src,n=60,CW=256,CH=512,NQ=64,NH=256):
    """average colours of the film flame: across = middle..edge, up = foot..tip; and its half width in mm"""
    def pic(k,i): im=Image.open(f'{src}/{k}/{i:03d}.png'); return lin((np.asarray(im).astype(np.float32)/(65535. if im.mode.startswith('I') else 255.))[...,:3])
    T=np.zeros((NH,NQ,3)); W=np.zeros(NH); HW=np.zeros(NH); mm=34./CH; rows=[CH-1-(2.+25.*(j+.5)/NH*1.04-.5)/mm for j in range(NH)]; s=np.arange(CW); q=np.linspace(0,1,NQ)
    for k in ('front','side'):
        for i in range(n):
            x=pic(k,i)
            for j,y in enumerate(rows):
                y0=int(np.clip(y,0,CH-2)); w=np.clip(y-y0,0,1); L_=x[y0]*(1-w)+x[y0+1]*w; m=np.where(L_.max(-1)>.004)[0]
                if len(m)<2: continue
                a,b=m[0]-.5,m[-1]+.5; c,h=(a+b)/2,(b-a)/2; T[j]+=np.stack([(np.interp(c+q*h,s,L_[:,v])+np.interp(c-q*h,s,L_[:,v]))/2 for v in range(3)],-1); W[j]+=1; HW[j]+=h*mm
    T/=np.maximum(W,1)[:,None,None]; HW=np.where(W>0,HW/np.maximum(W,1),0); T[:,-1]=0; return T*np.clip(W/(2*n),0,1)[:,None,None],HW
def shells(T,HW,tex,K=20,CMAX=4.,GAMMA=1.25,rows=44,seg=20):
    """returns the mesh (metres, y up, foot at the nozzle), the brightness factor for the material, and the height of every row"""
    NH,NQ=T.shape[:2]; TT=np.stack([np.interp((np.arange(K)+.5)/K,np.linspace(0,1,NQ),T[j,:,c]) for j in range(NH) for c in range(3)]).reshape(NH,3,K).transpose(0,2,1); OO=opac(TT); C=np.zeros((NH,3)); tr=np.ones(NH); ac=np.zeros((NH,K*8,3)); ao=np.zeros((NH,K*8))
    for k in range(K-1,-1,-1):                                              # from the outside in: each shell adds what is missing between its own edge and the next one
        t2=np.minimum(1-OO[:,k],tr); al=1-t2/np.maximum(tr,1e-4); al=np.clip(np.maximum(al,(np.maximum(TT[:,k]-C,0)/np.maximum(tr,1e-3)[:,None]).max(-1)*1.02),0,1); c=np.clip(np.maximum(TT[:,k]-C,0)/np.maximum(tr*al,1e-3)[:,None],0,CMAX); C=C+tr[:,None]*al[:,None]*c; tr=tr*(1-al); ac[:,k*8:k*8+8]=c[:,None]; ao[:,k*8:k*8+8]=al[:,None]
    err=float(np.abs(C-TT[:,0]).max()); ac=np.clip(ac,0,CMAX)**GAMMA; CM=float(ac.max()); save(srgb(ac[::-1]/CM),tex+'/flame.png'); save(np.repeat(ao[::-1][...,None],3,-1),tex+'/flame_opacity.png')
    h=np.linspace(0,1,rows); r=np.interp(h,(np.arange(NH)+.5)/NH,HW)*1e-3; r[-1]=0; y=(h*1.04*25.-.5)*1e-3; P=[];N=[];U=[];F=[]
    for k in range(K):
        o=len(P)
        for j in range(rows):
            for i in range(seg+1): a=2*math.pi*i/seg; q=r[j]*(k+.5)/K; P.append((q*math.cos(a),y[j],-q*math.sin(a))); N.append((math.cos(a),0,-math.sin(a))); U.append(((k+.5)/K,h[j]))
        F+=[t for j in range(rows-1) for i in range(seg) for t in ((o+j*(seg+1)+i,o+j*(seg+1)+i+1,o+(j+1)*(seg+1)+i+1),(o+j*(seg+1)+i,o+(j+1)*(seg+1)+i+1,o+(j+1)*(seg+1)+i))]
    return np.array(P),np.array(N),np.array(U),np.array(F),CM,y,err
_tab=np.random.default_rng(4).normal(0,1,(4,64))
def _n(a,x): i=int(math.floor(x)); f=x-i; f=f*f*(3-2*f); return _tab[a][i%64]*(1-f)+_tab[a][(i+1)%64]*f
def sway(t,h,gust): return np.array([h**1.35*(_n(0,h*1.9-t*4.6+40)*1.3+_n(2,h*4.6-t*9.+40)*.32+gust*3.2),0.,h**1.35*(_n(1,h*1.9-t*4.6+40)*1.1+_n(3,h*4.6-t*9.+40)*.28)])*1e-3      # sideways, in metres: more at the tip, waves run upwards
HEAT=((0,(.16,.02,0)),(.10,(.50,.10,.004)),(.30,(.93,.40,.045)),(.52,(1,.66,.18)),(.74,(1,.86,.50)),(.98,(1,.97,.90)),(1.7,(1,1,.97)))
def heat_picture(tex): x=np.linspace(0,1.7,256); save(np.repeat(np.stack([np.interp(x,[q for q,_ in HEAT],[c[k] for _,c in HEAT]) for k in range(3)],-1)[None],8,0),tex+'/spark.png')
