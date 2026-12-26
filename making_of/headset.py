"""headset.py - cuts moments out of recordings made inside an Apple Vision Pro for the five-minute video, the guide and the page.
  python3 making_of/headset.py [web] [shot ...]          web = only the clips for guide and page
A headset recording moves with the head and shows the whole room. So every shot here is followed and cropped:
 1. small patches of the picture around the lighter are found again in every next frame (phase correlation),
 2. shift, turn and size of the scene are fitted to them, stray patches are thrown out,
 3. a virtual camera then stands still on the table, or moves in slowly, and shows only the part around the lighter.
Dark rooms are lifted a little. Sound, place, time and device of the recording are left out.
Makes making_of/src/headset/<shot>/0000.png ... (24 pictures per second) and guide/build/media/<shot>.mp4 with a still picture."""
import sys,os,subprocess,shutil,json,numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC=R+'/visionPro_recordings/'; W,H=1920,1080
# ref = second whose picture gives the coordinates; area = part searched for patches; cam = (second, middle x, middle y, width), all in pixels of the ref picture; roll = degrees; film = part for the video, web = part for guide and page
SHOTS=dict(
 # all three at the same size, real lighter in the middle; the hand pinches, the set lights up
 same=dict(file='lighter_w_my_narration.mov',ref=21.5,area=(560,330,1400,800),roll=3.,cam=[(18.,1140,600,1240),(22.6,1140,600,1240),(24.6,925,520,800)],film=(19.55,5.7),web=(19.2,6.2),gamma=.56,marks=dict(left=(681,561),real=(851,594),right=(1075,603))),
 # the real lighter goes back on its ashtray, then one pinch for each model (the left one is enlarged here)
 three=dict(file='lighter_w_my_narration.mov',ref=112.4,area=(780,330,1720,860),roll=6.,cam=[(109.3,1190,640,1330),(111.9,1190,640,1330),(113.2,1165,598,1040),(116.,1200,598,1040)],film=(110.6,5.1),web=(109.4,6.4),gamma=.56),
 # close-up of the strike
 close=dict(file='ligher_closeup_no_audio.mov',ref=22.4,area=(200,200,1420,1060),roll=0.,cam=[(20.,800,424,1300),(24.4,820,418,1230)],film=(20.75,3.3),web=(20.75,3.3),gamma=.72))
def read(fp,a,d,w=W,h=H,fmt='rgb24'):
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d),'-i',REC+fp,'-an','-vf',f'fps=30,hqdn3d=1.2:1.2:3.5:3.5,scale={w}:{h}:in_range=full:out_range=full,format={fmt}','-f','rawvideo','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape((-1,h,w,3) if fmt=='rgb24' else (-1,h,w))
P=128; HANN=np.outer(np.hanning(P),np.hanning(P)).astype(np.float32); FY,FX=np.meshgrid(np.fft.fftfreq(P),np.fft.rfftfreq(P),indexing='ij'); LOW=np.exp(-(FX**2+FY**2)/(2*.12**2))
def patch(g,x,y):
    x,y=int(round(x))-P//2,int(round(y))-P//2; x0,y0=min(max(x,0),W-P),min(max(y,0),H-P); q=np.log(g[y0:y0+P,x0:x0+P].astype(np.float32)+6); return np.fft.rfft2((q-q.mean())*HANN),x0-x,y0-y
def shift(a,b):                                                          # how far patch b has moved against patch a, to a fraction of a pixel
    c=a.conj()*b; c=np.fft.irfft2(c/(np.abs(c)+1e-3)*LOW,s=(P,P)); j=int(c.argmax()); y,x=divmod(j,P); f=lambda l,m,r: (l-r)/(2*(l-2*m+r)+1e-9); dy=f(c[y-1,x],c[y,x],c[(y+1)%P,x]); dx=f(c[y,x-1],c[y,x],c[y,(x+1)%P]); return (x+P//2)%P-P//2+dx,(y+P//2)%P-P//2+dy,float(c.max())
def fit(p,q,w):                                                          # shift, turn and size that carry the points p to q (as complex numbers: q = a p + b), without stray points
    k=np.ones(len(p),bool)
    for _ in range(8):
        W_=w*k; s=W_.sum(); mp,mq=(W_*p).sum()/s,(W_*q).sum()/s; a=(W_*(q-mq)*(p-mp).conj()).sum()/(W_*abs(p-mp)**2).sum(); b=mq-a*mp; e=abs(a*p+b-q); k=e<max(1.2,2.2*np.median(e))
    return a,b,k.mean(),np.median(e)
def track(g,r,area):
    x0,y0,x1,y1=area; p=[]; w=[]
    for y in range(y0+P//2,y1-P//2+1,56):
        for x in range(x0+P//2,x1-P//2+1,56):
            q=np.log(g[r][y-P//2:y+P//2,x-P//2:x+P//2].astype(np.float32)+6); gy,gx=np.gradient(q); t=np.array([[(gx*gx).mean(),(gx*gy).mean()],[0,(gy*gy).mean()]]); t[1,0]=t[0,1]; m=np.linalg.eigvalsh(t)[0]; p.append(x+1j*y); w.append(m)
    p,w=np.array(p),np.array(w); o=np.argsort(-w)[:40]; p,w=p[o],np.sqrt(w[o]); T={r:(1+0j,0j)}; bad=[]
    for d in (1,-1):
        i=r
        while 0<=i+d<len(g):
            a,b=T[i]; Q=a*p+b; new=[]; ww=[]
            for z,wt in zip(Q,w):
                A,sx,sy=patch(g[i],z.real,z.imag); B,_,_=patch(g[i+d],z.real,z.imag); dx,dy,c=shift(A,B); new.append(z+dx+1j*dy); ww.append(wt*max(c,1e-3)*(1 if 0<=z.real<W and 0<=z.imag<H else 0))
            a,b,k,e=fit(p,np.array(new),np.array(ww)); T[i+d]=(a,b); bad.append((round(k,2),round(float(e),2))); i+=d
    return [T[i] for i in range(len(g))],bad
def make(n,film=True):
    s=SHOTS[n]; a=min(s['film'][0],s['web'][0]); d=max(sum(s['film']),sum(s['web']))-a+.1; v=read(s['file'],a,d); g=np.stack([np.asarray(Image.fromarray(q).convert('L')) for q in v]); r=min(int(round((s['ref']-a)*30)),len(g)-1); T,bad=track(g,r,s['area'])
    print(n,len(v),'frames; share of patches used, lowest:',min(b[0] for b in bad),'; misfit, highest:',max(b[1] for b in bad),'px')
    lut=(255*(np.arange(256)/255)**s['gamma']).clip(0,255); K=s['cam']; KT=[k[0] for k in K]
    def cam(t):
        j=max(0,min(len(K)-2,sum(t>=q for q in KT)-1)); u=min(max((t-KT[j])/(KT[j+1]-KT[j]),0),1); u=u*u*(3-2*u); return [K[j][m]*(1-u)+K[j+1][m]*u for m in (1,2,3)]
    out=[0.]
    def view(t,w,h):
        i=min(int(round((t-a)*30)),len(v)-1); A,B=T[i]; x,y,cw=cam(t); k=cw/w*np.exp(1j*np.radians(s['roll'])); c=A*k; o=A*(x+1j*y-k*(w/2+1j*h/2))+B       # picture point (u + iv) -> c (u + iv) + o in the recording
        for u in (0,w):
            for z in (0,h): q=c*(u+1j*z)+o; out[0]=max(out[0],-q.real,-q.imag,q.real-W,q.imag-H)
        im=Image.fromarray(v[i]).transform((w,h),Image.AFFINE,(c.real,-c.imag,o.real,c.imag,c.real,o.imag),Image.BICUBIC); return im.point([int(round(q)) for q in lut]*3)
    D=f'{R}/making_of/src/headset/{n}'; t0,l=s['film']
    if film: shutil.rmtree(D,ignore_errors=True); os.makedirs(D); [view(t0+k/24,1728,774).save(f'{D}/{k:04d}.png',compress_level=1) for k in range(int(round(l*24)))]
    if 'marks' in s:                                                     # where to put labels, for every picture
        J=[]
        for k in range(int(round(l*24))): x,y,cw=cam(t0+k/24); q=np.exp(-1j*np.radians(s['roll']))*1728/cw; J.append({m:[round(z.real,1),round(z.imag,1)] for m,z in ((m,(u+1j*w-x-1j*y)*q+864+387j) for m,(u,w) in s['marks'].items())})
        json.dump(J,open(f'{R}/making_of/src/headset/{n}.json','w'))
    t0,l=s['web']; O=f'{R}/guide/build/media/{n}.mp4'; p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x574','-r','30','-i','-','-vf','hqdn3d=1:1:7:7,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','23','-x264-params','aq-mode=3','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',O],stdin=subprocess.PIPE)
    [p.stdin.write(view(t0+k/30,1280,574).tobytes()) for k in range(int(round(l*30)))]; p.stdin.close(); p.wait(); print('  outside the recording by',round(out[0]),'px at most;',len(os.listdir(D)),'pictures;',os.path.getsize(O)//1024,'KB'); return T
if __name__=='__main__': [make(n,'web' not in sys.argv) for n in ([a for a in sys.argv[1:] if a!='web'] or SHOTS)]
