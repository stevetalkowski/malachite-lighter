"""build.py <five|long> [quality of the small copy] [chapter ...] - draws the chapters and stores each one twice as HEVC with 10 bits:
five = the five-minute cut (cut5.py) in making_of/parts5 and parts5_phone; long = the first version of 8:14 in parts and parts_phone.
Six chapters at a time, the longest first; about five minutes for the short cut on an M3 Max. Then: zsh scripts/join_making_of.sh five 3"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make import *; from concurrent.futures import ProcessPoolExecutor
WHICH=sys.argv[1] if len(sys.argv)>1 else 'five'; D='parts5' if WHICH=='five' else 'parts'
if WHICH=='five': from cut5 import CUT
else: CUT=[chapter(i) for i in range(19)]
def one(q): i,crf=q; t0=time.time(); n=encode(CUT[i],f'{R}/making_of/{D}/{i:02d}.mp4',f'{R}/making_of/{D}_phone/{i:02d}.mp4',crf_small=crf); return f'chapter {i:2d}: {n} pictures, {time.time()-t0:.0f} s'
if __name__=='__main__':
    [os.makedirs(f'{R}/making_of/{d}',exist_ok=True) for d in (D,D+'_phone')]; crf=float(sys.argv[2]) if len(sys.argv)>2 else 21.; L=[int(x) for x in sys.argv[3:]] or list(range(len(CUT))); L.sort(key=lambda i:-CUT[i].dur)
    with ProcessPoolExecutor(6) as e: [print(s,flush=True) for s in e.map(one,[(i,crf) for i in L])]
