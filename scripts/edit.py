"""edit.py - joins the nine shots into the finished film:   python3 scripts/edit.py <frames dir> <out.mp4> [crf] [hevc|h264]
Shots overlap by 12 frames (cross-dissolve); the film fades up from black and out to black. Shot list = scripts/build.py.
hevc = 10 bit, keeps soft dark gradients free of steps (Mac, iPhone, Vision Pro); h264 = 8 bit, plays everywhere.
Both get a touch of fine grain (0.7 of one 8-bit level): it hides the steps in players and uploads that only keep 8 bits.
The blending happens here and not in ffmpeg: chaining nine xfade filters makes ffmpeg 8.1 hang."""
import subprocess, sys, os, numpy as np
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
FPS=24; GRAIN=.7; OVER=12; IN,OUT=19,24; SHOTS=[('The set',1,126),('Lighter turntable',127,228),('Woven knot',355,100),('Dior monogram',455,84),('Ashtray',539,114),('Ashtray rim',653,82),('Mechanism',735,120),('Ignition',855,96),('Flame and finale',951,150)]
def timeline():
    """one entry per film frame: [(picture number, weight), ...] and the fade from/to black"""
    T=[]; start=0
    for i,(_,a,n) in enumerate(SHOTS):
        for k in range(n):
            t=start+k; w=1. if i==0 or k>=OVER else (k+.5)/OVER                 # the new shot fades in over the end of the old one
            if t==len(T): T.append([(a+k,1.)])
            else: T[t]=[(T[t][0][0],1-w),(a+k,w)]
        start+=n-OVER
    N=len(T); return [(P,min(1.,(t+.5)/IN,(N-t-.5)/OUT)) for t,P in enumerate(T)]
def frame(src,P,g,t):
    L=[np.asarray(Image.open(f'{src}/{f:04d}.png').convert('RGB')) for f,_ in P]
    im=sum(l.astype(np.float32)*w for l,(_,w) in zip(L,P))*(g*g*(3-2*g)); r=np.random.default_rng(t); n=r.random(im.shape,np.float32)+GRAIN*r.standard_normal((*im.shape[:2],1),np.float32)*np.clip(im.max(2,keepdims=True)/6,0,1)      # random rounding + grain, none in pure black
    return np.clip(im+n,0,255).astype(np.uint8).tobytes()
def main(src,out,crf='14',codec='hevc'):
    T=timeline(); missing=sorted({f for P,_ in T for f,_ in P if not os.path.exists(f'{src}/{f:04d}.png')})
    if missing: sys.exit(f'{len(missing)} frames missing, first {missing[0]}')
    w,h=Image.open(f'{src}/{T[0][0][0][0]:04d}.png').size
    ff=subprocess.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-color_range','pc','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format='+('yuv420p10le' if codec=='hevc' else 'yuv420p')+',setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        *(['-c:v','libx265','-preset','medium','-crf',crf,'-x265-params','log-level=none:aq-mode=3:sao=0:psy-rd=2:rskip=0:keyint=96:cbqpoffs=-4:crqpoffs=-4','-tag:v','hvc1'] if codec=='hevc' else ['-c:v','libx264','-preset','slow','-crf',crf,'-profile:v','high','-tune','grain','-x264-params','aq-mode=3:aq-strength=0.8']),
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(6) as ex:                                              # read ahead a little, write in order
        Q=deque(); it=iter(enumerate(T))
        while True:
            while len(Q)<18 and (n:=next(it,None)): Q.append(ex.submit(frame,src,*n[1],n[0]))
            if not Q: break
            ff.stdin.write(Q.popleft().result())
    ff.stdin.close()
    if ff.wait(): sys.exit('ffmpeg failed')
    print(f'{out}  {len(T)} frames = {len(T)/FPS:.1f} s  {os.path.getsize(out)/1e6:.1f} MB')
if __name__=='__main__': main(*sys.argv[1:])
