"""make.py still <chapter> <t,t,...> <out.jpg>   |   make.py movie <chapter> ..."""
import sys, os, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mo import *
def chapter(i):
    import chapters_a as A
    if i<len(A.C): return A.C[i]
    import chapters_b as B, chapters_c as V
    return (B.C+V.C)[i-len(A.C)]
if __name__=='__main__':
    if sys.argv[1]=='still':
        c=chapter(int(sys.argv[2])); T=[float(x) for x in sys.argv[3].split(',')]; t0=time.time(); I=[c.at(t).resize((960,540),Image.LANCZOS) for t in T]; k=2 if len(I)<5 else 3; o=Image.new('RGB',(964*k,544*((len(I)+k-1)//k)),(90,90,90)); [o.paste(im,((i%k)*964,(i//k)*544)) for i,im in enumerate(I)]; o.save(sys.argv[4],quality=90); print(f'chapter {sys.argv[2]}: {(time.time()-t0)/len(T):.2f} s per still, {c.dur} s')
    else:
        os.makedirs(R+'/making_of/parts',exist_ok=True)
        for q in sys.argv[2:]: t0=time.time(); c=chapter(int(q)); n=encode(c,f'{R}/making_of/parts/{int(q):02d}.mp4'); print(f'PART {q}: {n} frames in {time.time()-t0:.0f} s',flush=True)
