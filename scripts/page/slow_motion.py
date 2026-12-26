"""slow_motion.py - both strikes of the film, first at normal speed, then picture by picture. Same cut as review/strike_slow_motion.mp4, made again from the rendered pictures
with fine grain and random rounding, so that the dark background stays smooth.   python3 scripts/page/slow_motion.py
-> github_page/media/slow_motion_{hevc,av1,h264}.mp4 and .jpg, guide/build/media/slow_motion.mp4"""
import os,shutil,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; O=R+'github_page/media/slow_motion'; G=R+'guide/build/media/slow_motion.mp4'
F=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',30,index=5); W,H=1280,720; GOLD=np.array((214,170,96),np.float32)
C=['-an','-map_metadata','-1','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']; TEN=['-pix_fmt','yuv420p10le']
OUT=[['-c:v','libx265','-preset','slow','-crf','19','-x265-params','log-level=none:aq-mode=3:sao=0:psy-rd=2:rskip=0:pools=4','-tag:v','hvc1',*TEN,*C,O+'_hevc.mp4'],
     ['-c:v','libsvtav1','-preset','5','-crf','27','-svtav1-params','film-grain=6:film-grain-denoise=0:tune=0',*TEN,*C,O+'_av1.mp4'],
     ['-c:v','libx264','-preset','slow','-crf','19','-profile:v','high','-x264-params','aq-mode=3:aq-strength=1.0:deblock=-1,-1','-pix_fmt','yuv420p',*C,O+'_h264.mp4']]
def base(f,c):                                                          # the crop, enlarged in float
    im=np.asarray(Image.open(f'{R}renders/frames/{f:04d}.png').convert('RGB'),np.float32); return np.stack([np.asarray(Image.fromarray(im[...,k],'F').resize((W,H),Image.LANCZOS,box=c)) for k in range(3)],-1)
def word(t): m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((36,H-66),t,fill=255,font=F); return (np.asarray(m,np.float32)/255)[...,None]
rng=np.random.default_rng(7)
def out(x,t): m=word(t); x=np.clip(x,0,255)*(1-m)+GOLD*m; n=rng.random(x.shape,np.float32)+.7*rng.standard_normal((H,W,1),np.float32)*np.clip(x.max(2,keepdims=True)/6,0,1); return np.clip(x+n,0,255).astype(np.uint8)
def main():
    raw=['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv']; raw.remove('-nostdin'); P=[subprocess.Popen(raw+o,stdin=subprocess.PIPE,stderr=subprocess.DEVNULL) for o in OUT]; n=0
    for a,c in ((881,(330,140,1530,815)),(989,(520,60,1420,566))):
        todo=[(f,'normal speed') for f in range(a-14,a+30)]+[(f,f'picture by picture   {(f-a)/24:.2f} s') for f in range(a,a+9) for _ in range(7)]; last=None
        for f,t in todo:
            if f!=last: x=base(f,c); last=f
            y=out(x,t); b=y.tobytes(); [p.stdin.write(b) for p in P]; n+=1
            if f==883 and t[0]=='p' and not os.path.exists(O+'.tmp'): Image.fromarray(y).save(O+'.jpg',quality=86,optimize=True,progressive=True)
    for p in P: p.stdin.close()
    print(n,'pictures',round(n/24,2),'s',[p.wait() for p in P]); shutil.copy(O+'_h264.mp4',G); [print(os.path.basename(o[-1]),os.path.getsize(o[-1])//1024,'KB') for o in OUT]
if __name__=='__main__': main()
