"""loops for the page: the plain pictures of the five-minute video, without titles and captions.   python3 loops.py [name ...]"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import sys,os,subprocess; sys.path.insert(0,(HOME+'/making_of')); from cut5 import *; from concurrent.futures import ProcessPoolExecutor
OUT=(HOME+'/github_page/media/'); os.makedirs(OUT,exist_ok=True)
L=dict(photos=(1,.1,7.1),camera=(3,.1,16.4),straight=(4,.1,11.7),texture=(5,.1,21.9),relief=(6,.1,15.7),mechanism=(8,0,15.5),timing=(13,0,6.6),flame=(11,.1,9.),headset_model=(14,.1,10.1),headset_fire=(15,.1,10.7))
def make(n):
    i,a,b=L[n]; c=CUT[i]; N=int(round((b-a)*FPS)); p=subprocess.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{X1-X0}x{Y1-Y0}','-r',str(FPS),'-i','-','-vf','scale=1280:574:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','slow','-crf','23','-profile:v','high','-x264-params','aq-mode=3','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-map_metadata','-1',OUT+n+'.mp4'],stdin=subprocess.PIPE)
    mid=None
    for k in range(N):
        f=Frame(k=k+1); c.draw(f,a+k/FPS,None); im=f.im.crop((X0,Y0,X1,Y1)); p.stdin.write(im.tobytes())
        if k==int(N*POST.get(n,.6)): im.resize((1280,574),Image.LANCZOS).save(OUT+n+'.jpg',quality=80,optimize=True,progressive=True)
    p.stdin.close(); p.wait(); return n,N/FPS,os.path.getsize(OUT+n+'.mp4')//1024,os.path.getsize(OUT+n+'.jpg')//1024
POST=dict(photos=.42,camera=.97,texture=.36,relief=.95,mechanism=.97,timing=.5,flame=.97,headset_model=.95,headset_fire=.756,straight=.97)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as e:
        for r in e.map(make,sys.argv[1:] or list(L)): print(*r,flush=True)
