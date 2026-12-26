"""stills.py - the still pictures of the page that come from finished renders: the two buttons for the models, the first pictures of both videos, the small icon.   python3 scripts/page/stills.py"""
import subprocess,sys,os,numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; O=R+'github_page/media/'; S=R+'making_of/src/page/'; rng=np.random.default_rng(2)
def rd(p,w,h,crop=''): r=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-vf',f'{crop}scale={w}:{h}:flags=lanczos,format=rgb48le','-frames:v','1','-f','rawvideo','-'],capture_output=True,check=True).stdout; return np.frombuffer(r,np.uint16).reshape(h,w,3).astype(np.float32)/257
def sv(x,n,q=86): Image.fromarray(np.clip(x+rng.random(x.shape)+.6*rng.standard_normal((*x.shape[:2],1)),0,255).astype(np.uint8)).save(O+n+'.jpg',quality=q,optimize=True,progressive=True)     # random rounding and fine grain: no bands in the dark
if 'poster' not in sys.argv:
    for n in ('set','lighter'): sv(rd(S+f'ar_{n}.png',900,900,'crop=1080:1080:60:90,'),'ar_'+n)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss','3','-i',R+'renders/vintage_lighter_film.mp4','-frames:v','1','-vf','scale=1600:900:flags=lanczos:in_color_matrix=bt709,format=rgb24','-q:v','3',O+'film_poster.jpg'],check=True)
    Image.open(O+'hero_phone.jpg').crop((130,150,530,550)).resize((180,180),Image.LANCZOS).save(O+'icon.png',optimize=True)
sys.path.insert(0,R+'making_of'); from cut5 import CUT; CUT[0].at(3.4).resize((1600,900),Image.LANCZOS).save(O+'making_of_poster.jpg',quality=86,optimize=True,progressive=True); print('first pictures done')
