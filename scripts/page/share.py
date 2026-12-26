"""share.py - title on the picture for links on social networks, 1200 x 630.   python3 scripts/page/share.py <render.png> [out.jpg]"""
import os,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; W,H=1200,630; K=3
def main(src,dst=R+'github_page/media/share.jpg'):
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',src,'-vf',f'scale={W}:{H}:flags=lanczos,format=rgb48le','-frames:v','1','-f','rawvideo','-'],capture_output=True,check=True).stdout; x=np.frombuffer(b,np.uint16).reshape(H,W,3).astype(np.float32)/257
    X=np.linspace(0,1,W)[None,:,None]; Y=np.linspace(0,1,H)[:,None,None]; s=np.clip(X/.62,0,1); s=s*s*(3-2*s); x=x*(.62+.38*s)*(1-.16*np.clip((.35-Y)/.35,0,1)**2)      # quieter behind the title
    m={}                                                                                                        # letters three times as large, then reduced: exact spacing, clean hairlines
    def text(xy,t,font,size,col,index=0,track=0):
        f=ImageFont.truetype(font,size*K,index=index); l=m.setdefault(col,Image.new('L',(W*K,H*K))); d=ImageDraw.Draw(l); d.text((xy[0]*K,xy[1]*K),t,font=f,fill=255,anchor='ls',stroke_width=1 if 'Didot' in font else 0); return f.getlength(t)/K
    D='/System/Library/Fonts/Supplemental/Didot.ttc'; A='/System/Library/Fonts/Avenir Next.ttc'; INK,GOLD=(244,237,223),(222,178,104)
    w=[text((64,262),'From 47 photos',D,80,INK),text((64,354),'to fire',D,80,INK),text((67,424),'A learning experiment',A,29,GOLD,5),text((67,463),'with Blender and Claude 5.6',A,29,GOLD,5)]
    for c,l in m.items(): a=(np.asarray(l.resize((W,H),Image.LANCZOS),np.float32)/255)[...,None]; x=x*(1-a)+np.array(c,np.float32)*a
    r=np.random.default_rng(3); Image.fromarray(np.clip(x+r.random(x.shape)+.6*r.standard_normal((H,W,1)),0,255).astype(np.uint8)).save(dst,quality=90,subsampling=0,optimize=True); print('title widths',[round(v) for v in w],os.path.getsize(dst)//1024,'KB')
if __name__=='__main__': main(*sys.argv[1:])
