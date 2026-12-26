"""film.py - renders the whole film unattended:   python3 scripts/film.py [out dir] [shot names, to render only these]
Restarts Blender when it crashes or stalls (Blender 5.3's Metal renderer does both now and then) and resumes at the first missing frame.
Fast snuffer frames are rendered as four sub-frame exposures and averaged in linear light = true motion blur."""
import subprocess, sys, os, time, select, re
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=sys.argv[1] if len(sys.argv)>1 else ROOT+'/renders/frames'; BL='/Applications/Blender.app/Contents/MacOS/Blender'; STALL=150
FAST=[f for f in open(ROOT+'/scripts/fast_frames.txt').read().split(',') if f.strip()]; FAST=[int(f) for f in FAST]
def span(a,n): return [f for f in range(a,a+n)]
JOBS=[('Ignition',span(855,96),.03),('Flame and finale',span(951,150),.05),('Mechanism',span(735,120),.03),('The set',span(1,126),.05),('Lighter turntable',span(127,228),.05),('Woven knot',span(355,100),.03),('Dior monogram',span(455,84),.03),('Ashtray',span(539,114),.05),('Ashtray rim',span(653,82),.03)]
if sys.argv[2:]: JOBS=[j for j in JOBS if j[0] in sys.argv[2:]]
def say(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
def power():                                                            # (on the adapter?, battery %)
    o=subprocess.run(['pmset','-g','batt'],capture_output=True,text=True).stdout; m=re.search(r'(\d+)%',o); return 'AC Power' in o or not m, int(m.group(1)) if m else 100
def wait_for_power(low=20,enough=8):                                    # never run a laptop flat: pause on a low battery, go on once the adapter is back
    ac,b=power()
    if ac and b>=enough or not ac and b>low: return
    say(f'PAUSED: battery at {b} %'+('' if ac else ', no power adapter')); 
    while not (power()[0] and power()[1]>=enough): time.sleep(20)
    say(f'power is back ({power()[1]} %), going on')
def blender(frames,thr,sub):
    for attempt in range(40):
        todo=[f for f in frames if not os.path.exists(f'{OUT}/{f:04d}.png') and (sub==1 or not all(os.path.exists(f'{OUT}/sub/{f:04d}_{k}.png') for k in range(sub)))]
        if not todo: return
        wait_for_power()
        if attempt: say(f'restart {attempt}, {len(todo)} frames left')
        p=subprocess.Popen([BL,'-b',ROOT+'/vintage_lighter.blend','-P',ROOT+'/scripts/render.py','--',OUT,'100','160' if sub==1 else '56',','.join(map(str,todo)),f'thr={thr}',f'sub={sub}'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1); last=tick=time.time()
        while p.poll() is None:
            if select.select([p.stdout],[],[],5)[0]:
                l=p.stdout.readline()
                if l.startswith('FRAME'): last=time.time(); print(l.strip(),file=LOG,flush=True)
            if time.time()-tick>45:
                tick=time.time(); ac,b=power()
                if not ac and b<=20: say('battery low, stopping my Blender'); p.kill(); break
            if time.time()-last>STALL: say('stalled, stopping my Blender'); p.kill(); break
        p.wait()
    sys.exit('gave up after 40 restarts')
def merge(f,sub):
    fp=f'{OUT}/{f:04d}.png'
    if os.path.exists(fp): return
    a=[np.asarray(Image.open(f'{OUT}/sub/{f:04d}_{k}.png').convert('RGB')).astype(np.float32)/255 for k in range(sub)]; m=np.mean([np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4) for x in a],0); m=np.where(m<=.0031308,m*12.92,1.055*m**(1/2.4)-.055)*255
    Image.fromarray(np.clip(m+np.random.default_rng(f).random(m.shape),0,255).astype('u1')).save(fp)      # +noise then floor = dithered rounding
os.makedirs(OUT,exist_ok=True); LOG=open(OUT+'/../render_log.txt','a'); T=time.time()
for name,fr,thr in JOBS:
    t=time.time(); fast=[f for f in fr if f in FAST]; blender([f for f in fr if f not in FAST],thr,1); fast and blender(fast,.05,4); [merge(f,4) for f in fast]; say(f'{name}: {len(fr)} frames ready ({(time.time()-t)/60:.1f} min)')
say(f'ALL DONE in {(time.time()-T)/60:.1f} min')
