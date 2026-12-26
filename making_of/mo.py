"""mo.py - small toolkit for the making-of video: canvas, type, vector lines, captions, encoding."""
import numpy as np, os, sys, json, math, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
Image.MAX_IMAGE_PIXELS=None
W,H,FPS=1920,1080,24
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=R+'/making_of/src'; PREP=SRC+'/prep'; FILM=R+'/renders/frames'
BG=(21,19,17); INK=(241,234,219); DIM=(166,156,140); GOLD=(214,170,96); GREEN=(70,190,146); LINE=(70,63,54); PANEL=(33,30,27)
X0,X1,Y0,Y1=96,1824,72,846                                              # picture zone
DID='/System/Library/Fonts/Supplemental/Didot.ttc'; AV='/System/Library/Fonts/Avenir Next.ttc'
@lru_cache(None)
def font(kind,size): f,i={'title':(DID,0),'italic':(DID,1),'reg':(AV,7),'med':(AV,5),'demi':(AV,2)}[kind]; return ImageFont.truetype(f,size,index=i)
def ss(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def io(t,a,b,f=.35): return ss(a,a+f,t)*(1-ss(b-f,b,t))                  # fade in at a, out before b
@lru_cache(None)
def us(s):                                                              # one spelling in all texts
    for a,b in (('olour','olor'),('grey','gray'),('Grey','Gray'),('metre','meter'),('entre','enter'),('odelled','odeled'),('odelling','odeling')): s=s.replace(a,b)
    return s
@lru_cache(4096)
def glyphs(s,kind,size,track=0):
    f=font(kind,size); asc,desc=f.getmetrics(); w=int(f.getlength(s)+track*len(s))+8; m=Image.new('L',(max(w,1),asc+desc+6),0); d=ImageDraw.Draw(m)
    if track:
        x=2.
        for c in s: d.text((x,0),c,font=f,fill=255); x+=f.getlength(c)+track
    else: d.text((2,0),s,font=f,fill=255)
    return m
# --- smooth dark gradients -------------------------------------------------------------------------------------------
# One 8-bit level is a visible step in the dark. So nothing is simply rounded: a random number decides between the two neighbouring levels
# (their average is then exact), film pictures get a touch of fine grain on top, and the video is stored with 10 bits.
GRAIN=.7                                                                # strength of the grain in 8-bit levels
_U=np.random.default_rng(1).random((H+256,W+256,3),np.float32); _G=np.random.default_rng(2).standard_normal((H+256,W+256),np.float32)
def cut(z,k,h,w): y,x=(k*97+13)%256,(k*181+7)%256; return z[y:y+h,x:x+w] if h<=H and w<=W else np.random.default_rng(k).random((h,w)+z.shape[2:],np.float32) if z is _U else np.random.default_rng(k).standard_normal((h,w),np.float32)
def to8(a,k=0,g=0.):
    """float picture -> 8 bit with random rounding; k = number of the picture, so that the noise changes from one to the next"""
    h,w=a.shape[:2]; n=cut(_U,k,h,w)
    if g: n=n+g*cut(_G,k*3+1,h,w)[:,:,None]*np.clip(a.max(2,keepdims=True)/6,0,1)      # no grain in pure black
    a=a+n
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def mix(a,b,w,k=0): a=np.asarray(a,np.float32); return to8(a+(np.asarray(b,np.float32)-a)*w,k)      # cross-fade, w = share of b
def fine(im,size,k=0,g=0.,lut=None):
    """new size, own background color and grain, all calculated in float and rounded once"""
    if im.size==size and not g and lut is None: return im
    C=im.split(); C=[c.convert('F') for c in C] if lut is None else [Image.fromarray(l[np.asarray(c)]) for l,c in zip(lut,C)]
    return to8(np.dstack([np.asarray(c if c.size==size else c.resize(size,Image.LANCZOS)) for c in C]),k,g)
def onto_page(bg):
    """tables that turn the flat background bg of a picture into the page color; black stays black, 48 levels above the background nothing changes any more"""
    x=np.arange(256,dtype=np.float32); return tuple((x+(B-b)*np.where(x<=b,x/max(b,1),np.clip(1-(x-b)/48,0,1))).astype(np.float32) for b,B in zip(bg,BG))
@lru_cache(64)
def flat(size,v): return Image.new('L',size,v)
class Frame:
    def __init__(s,base=None,k=0): s.k=k; s.im=base.copy() if base else Image.new('RGB',(W,H),BG)
    def pic(s,im,x,y,a=1.):
        if a<=.004: return
        x,y=int(round(x)),int(round(y))
        if im.mode=='RGBA': m=im.getchannel('A'); m=m if a>=.996 else m.point(lambda v: int(v*a)); s.im.paste(im.convert('RGB'),(x,y),m)
        elif a>=.996: s.im.paste(im,(x,y))
        else: s.k+=7; s.im.paste(mix(s.im.crop((x,y,x+im.width,y+im.height)),im,a,s.k),(x,y))
    def text(s,t,x,y,kind='reg',size=28,col=INK,a=1.,al='l',track=0,shadow=False):
        if a<=.004 or not t: return 0
        t=us(t)
        m=glyphs(t,kind,size,track); x=x-(m.width if al=='r' else m.width/2 if al=='c' else 0); x,y=int(round(x)),int(round(y))
        if shadow: b=m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255,int(v*1.6*a))); s.im.paste((0,0,0),(x+1,y+1),b)
        s.im.paste(col,(x,y),m if a>=.996 else m.point(lambda v: int(v*a))); return m.width
    def rect(s,x0,y0,x1,y1,col,a=1.):
        x0,y0,x1,y1=[int(round(v)) for v in (x0,y0,x1,y1)]
        if x1<=x0 or y1<=y0 or a<=0: return
        s.im.paste(col,(x0,y0,x1,y1),None if a>=1 else flat((x1-x0,y1-y0),int(a*255)))
    def frame(s,x0,y0,x1,y1,col,w=2,a=1.): s.rect(x0,y0,x1,y0+w,col,a); s.rect(x0,y1-w,x1,y1,col,a); s.rect(x0,y0+w,x0+w,y1-w,col,a); s.rect(x1-w,y0+w,x1,y1-w,col,a)
class Vec:
    """anti-aliased line work: drawn at double size on its own layer, then reduced"""
    def __init__(s,x,y,w,h,k=2): s.x,s.y,s.w,s.h,s.k=int(x),int(y),int(w),int(h),k; s.im=Image.new('RGBA',(s.w*k,s.h*k),(0,0,0,0)); s.d=ImageDraw.Draw(s.im)
    def p(s,q): return [(round((x-s.x)*s.k,1),round((y-s.y)*s.k,1)) for x,y in q]
    def line(s,q,col,w=2,a=1.): 
        if a>0 and len(q)>1: s.d.line(s.p(q),fill=(*col,int(255*a)),width=max(1,int(round(w*s.k))),joint='curve')
    def poly(s,q,col,a=1.): s.d.polygon(s.p(q),fill=(*col,int(255*a)))
    def dot(s,x,y,r,col,a=1.): (x,y),=s.p([(x,y)]); r*=s.k; s.d.ellipse((x-r,y-r,x+r,y+r),fill=(*col,int(255*a)))
    def put(s,f,a=1.):
        m=s.im; al=m.getchannel('A')                                     # premultiply so that edges do not pick up black
        out=m.reduce(s.k) if s.k>1 else m
        A=np.asarray(out).astype(np.float32); al=np.asarray(al.reduce(s.k)).astype(np.float32); f.pic(Image.fromarray(np.dstack([A[...,:3],al]).astype(np.uint8),'RGBA'),s.x,s.y,a)
    def dim(s,x0,y0,x1,y1,col=GOLD,t=1.,cap=9,w=2):                     # dimension line growing from its middle
        mx,my=(x0+x1)/2,(y0+y1)/2; a,b,c,d=[lerp(m,v,t) for m,v in ((mx,x0),(my,y0),(mx,x1),(my,y1))]; s.line([(a,b),(c,d)],col,w); L=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/L*cap,(x1-x0)/L*cap
        for x,y in ((a,b),(c,d)): s.line([(x-nx,y-ny),(x+nx,y+ny)],col,w)
@lru_cache(256)
def load(path,size=None,crop=None,mode='RGB'):
    p=path if path[0]=='/' else SRC+'/'+path
    if not os.path.exists(p): print('MISSING',path,flush=True); return Image.new(mode,size or (800,600),PANEL if mode=='RGB' else (*PANEL,255))
    im=Image.open(p); im=ImageOps.exif_transpose(im); im=im.convert(mode)
    if crop: im=im.crop(crop)
    if size: im=fine(im,tuple(size)) if mode=='RGB' else im.resize(size,Image.LANCZOS)
    return im
def photo(n): c=f'{SRC}/clean/{n}.jpg'; return c if os.path.exists(c) else f'{R}/photo_reference/{n}.jpeg'      # clean = copies without the photographer's reflection in the table
_have={}
def have(d):                                                            # frames that exist (the film may still be rendering)
    if d not in _have: _have[d]=sorted(int(f[:-4]) for f in (os.listdir(d) if os.path.isdir(d) else []) if f[:-4].isdigit())
    return _have[d]
_lut={}
def page_lut(d,im):                                                     # Vision Pro pictures: flat background, a few levels darker than the page
    if d not in _lut:
        a=np.asarray(im); e=np.concatenate([a[:6].reshape(-1,3),a[:60,:6].reshape(-1,3),a[:60,-6:].reshape(-1,3)]); b=np.median(e,0).astype(int); same=float((np.abs(e.astype(int)-b).max(1)<=1).mean()); _lut[d]=onto_page(b) if same>.97 and 0<np.abs(b-np.array(BG)).max()<=9 else None
    return _lut[d]
@lru_cache(40)
def frame_file(d,i,size,crop=None):
    L=have(d); 
    if not L: return Image.new('RGB',size,PANEL)
    k=min(L,key=lambda q:abs(q-i)); im=Image.open(f'{d}/{k:04d}.png').convert('RGB'); lut=page_lut(d,im) if '/vp' in d else None; im=im.crop(crop) if crop else im; return fine(im,tuple(size),k,GRAIN if d==FILM or d.endswith(('/review','/second')) else 0.,lut)
@lru_cache(None)
def wrap(s,kind,size,w):
    f=font(kind,size); L=['']
    for q in s.split(' '):
        t=(L[-1]+' '+q).strip(); L.append(q) if f.getlength(t)>w and L[-1] else L.__setitem__(-1,t)
    return tuple(L)
def para(f,s,x,y,w,kind='reg',size=28,lh=40,col=INK,a=1.):
    for i,l in enumerate(wrap(s,kind,size,w)): f.text(l,x,y+i*lh,kind,size,col,a)
    return len(wrap(s,kind,size,w))*lh
CPS=18.                                                                 # reading speed, characters per second
class Chapter:
    """beats = [(caption, shortest time)]; every beat lasts long enough to be read. draw(f,t,B): B[i] = start of beat i, B[-1] = end"""
    def __init__(s,no,title,beats,draw,fin=.4,fout=.4):
        s.no,s.title,s.draw,s.fin,s.fout=no,title,draw,fin,fout; s.B=[0.]; s.caps=[]
        for i,(c,m) in enumerate(beats): d=max(m,len(c)/CPS+.9 if c else 0); s.caps.append((s.B[-1]+(.3 if i==0 else 0),s.B[-1]+d,c)); s.B.append(s.B[-1]+d)
        s.dur=round(s.B[-1]*FPS)/FPS; s.B[-1]=s.dur
    def at(s,t):
        no=int(round(t*FPS)); f=Frame(k=no); s.draw(f,t,s.B)
        if s.title:
            f.rect(X0,884,X1,885,LINE); f.text(f'{s.no:02d}',X0-2,908,'demi',22,GOLD,track=2)
            for i,l in enumerate(wrap(s.title,'title',42,540)): f.text(l,X0-2,936+i*50,'title',42,INK)
            for a,b,c in s.caps:
                k=io(t,a,b,.25) if b<s.dur else ss(a,a+.25,t)
                if k>0 and c: para(f,c,700,908,1112,'reg',28,41,INK,k)
        g=ss(0,s.fin,t)*(1-ss(s.dur-s.fout,s.dur-1/FPS,t)) if s.fout else ss(0,s.fin,t)
        return f.im if g>=.999 else mix(Image.new('RGB',(W,H),BG),f.im,g,no+50)
TV='scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv444p10le'; COL='-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v hvc1'.split()
def encode(ch,path,small=None,a=0,b=None,crf=15,crf_small=28):
    """pictures a..b of a chapter as HEVC with 10 bits; small = the same as a 1280 x 720 copy for the phone, encoded in the same run"""
    n=int(round(ch.dur*FPS)); b=n if b is None else min(b,n); x='log-level=none:open-gop=0:pools=4:frame-threads=2:aq-mode=3:'
    C=['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-filter_complex',f'[0:v]{TV}'+(',split=2[p][q];[q]scale=1280:720:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le[s];[p]' if small else ',')+'format=yuv420p10le[f]',
        '-map','[f]','-c:v','libx265',*FULL(crf,x),*COL,path]+(['-map','[s]','-c:v','libx265',*SMALL(crf_small,x),*COL,small] if small else [])
    p=subprocess.Popen(C,stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(ch.at(i/FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(f'ffmpeg failed: {path}')
    return b-a
FULL=lambda crf,x: ['-preset','medium','-crf',str(crf),'-x265-params',x+'keyint=96:sao=0:psy-rd=2:rskip=0:cbqpoffs=-4:crqpoffs=-4']
SMALL=lambda crf,x: ['-preset','slow','-crf',str(crf),'-x265-params',x+'keyint=240:cbqpoffs=-3:crqpoffs=-3']
