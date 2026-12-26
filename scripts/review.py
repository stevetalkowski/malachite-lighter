"""review.py [--watch] - combines the rendered image sequences into movies in review/ . With --watch it keeps going and adds every film shot when its last frame is there."""
import os, sys, time, subprocess, re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=R+'/review'; os.makedirs(OUT,exist_ok=True); FR=R+'/renders/frames'; MO=R+'/making_of/src'
SHOTS=[('1 The set',1,126),('2 Lighter turntable',127,228),('3 Woven knot',355,100),('4 Dior monogram',455,84),('5 Ashtray',539,114),('6 Ashtray rim',653,82),('7 Mechanism',735,120),('8 Ignition',855,96),('9 Flame and finale',951,150)]
FLAME=[f'{MO}/flame{k}' for k in range(1,6)]; done={}
def run(d,first,n,name,extra=None):                                     # n frames without a gap, starting at first; written under a temporary name and swapped in when complete
    if done.get(name)==n: return
    inp=['-framerate','24','-start_number',str(first),'-i',f'{d}/%04d.png'] if not extra else sum([['-framerate','24','-start_number',str(first),'-i',f'{q}/%04d.png'] for q in extra],[]); fx=['-filter_complex',f'hstack=inputs={len(extra)}'] if extra else []
    tmp=f'{OUT}/.{name}.tmp.mp4'; r=subprocess.run(['ffmpeg','-y','-v','error',*inp,*fx,'-frames:v',str(n),'-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-threads','4',tmp],capture_output=True,text=True)
    if r.returncode: print('ERROR',name,r.stderr[:300],flush=True); return
    os.replace(tmp,f'{OUT}/{name}.mp4'); done[name]=n; print(f'{name}.mp4  {n} frames  {n/24:.1f} s',flush=True)
def ready(d,first,n):                                                   # length of the unbroken run of finished files
    k=0; now=time.time()
    while k<n and os.path.exists(f'{d}/{first+k:04d}.png') and now-os.path.getmtime(f'{d}/{first+k:04d}.png')>3: k+=1
    return k
def sweep(partial):
    for nm,a,n in SHOTS:
        k=ready(FR,a,n); nm='film_shot_'+re.sub(r'\W+','_',nm).lower(); p2=f'{OUT}/{nm}_part_2.mp4'
        if k==n: run(FR,a,k,nm); os.path.exists(p2) and os.remove(p2)
        elif partial:
            if k>=24: run(FR,a,k,nm)
            b=next((i for i in range(k,n) if os.path.exists(f'{FR}/{a+i:04d}.png')),None); q=ready(FR,a+b,n-b) if b else 0      # the fast frames in the middle are rendered last
            if q>=24: run(FR,a+b,q,nm+'_part_2')
    for d,n,nm in (('wire',94,'making_of_wireframe'),('mech',288,'making_of_mechanism_assembly')):
        k=ready(f'{MO}/{d}',0,n)
        if k==n or (partial and k>=24): run(f'{MO}/{d}',0,k,nm)
    k=ready(f'{MO}/clay',60,109)
    if k==109 or (partial and k>=24): run(f'{MO}/clay',60,k,'making_of_clay')
    k=min(ready(q,0,72) for q in FLAME)
    if k==72 or (partial and k>=24): run(None,0,k,'making_of_flame_build_up',FLAME)
sweep(True)
if '--watch' in sys.argv:
    names=['film_shot_'+re.sub(r'\W+','_',q).lower() for q,_,_ in SHOTS]; T=time.time()
    while any(done.get(n)!=s[2] for n,s in zip(names,SHOTS)) and time.time()-T<5*3600: time.sleep(60); sweep(False)
    print('ALL SHOTS IN REVIEW' if all(done.get(n)==s[2] for n,s in zip(names,SHOTS)) else 'WATCH ENDED BEFORE THE FILM WAS COMPLETE',flush=True)
