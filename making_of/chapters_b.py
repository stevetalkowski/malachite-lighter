"""chapters_b.py - making-of chapters 7 to 13: model, mechanism, checks, sparks, flame, light, review"""
from mo import *
from chapters_a import pill
VW,VH=1376,774; CX=X0+VW+36                                             # 16:9 picture on the left, a narrow column of facts on the right
def stat(f,y,big,small,a=1.):
    f.text(big,CX-2,y,'med',46,GOLD,a); h=para(f,small,CX,y+64,320,'reg',24,32,INK,a); return y+64+h+34
def fillpic(d,i,size=(VW,VH)): return frame_file(d,i,size)
# ------------------------------------------------------------------ 7 model
def model(f,t,B):
    i=min(int(t*FPS),227); a=B[1]-.35; b=B[2]-.35; W1=ss(a,a+.8,t); W2=ss(b,b+.8,t); im=None
    if W1<1: im=fillpic(SRC+'/wire',i).copy()
    if W1>0 and W2<1: c=fillpic(SRC+'/clay',i); im=c.copy() if im is None else im; W1<1 and im.paste(c.crop((0,0,int(VW*W1),VH)),(0,0))
    if W2>0: c=fillpic(FILM,127+i); im=c.copy() if im is None else im; W2<1 and im.paste(c.crop((0,0,int(VW*W2),VH)),(0,0))
    f.pic(im,X0,Y0); [f.rect(X0+VW*w-1,Y0,X0+VW*w+2,Y1,GOLD) for w in (W1,W2) if 0<w<1]
    y=Y0+6; y=stat(f,y,'1 : 1','real size, one Blender unit is one metre',ss(.3,.9,t)); y=stat(f,y,'35','separate parts in the lighter, 4 in the ashtray',ss(.7,1.3,t)); stat(f,y,'412,000','faces in both pieces together',ss(1.1,1.7,t))
# ------------------------------------------------------------------ 8 mechanism
@lru_cache(1)
def anchors(): p=SRC+'/mech/labels.json'; return json.load(open(p)) if os.path.exists(p) else {}
def labels(f,i,names,a0,t,out=False):
    A=anchors().get(str(i)); 
    if not A: return
    P={n:(X0+A[n][0]*VW,Y0+(1-A[n][1])*VH) for n in names if 0<A[n][0]<1 and 0.02<A[n][1]<1}; mid=np.median([p[0] for p in P.values()]) if P else 0; v=Vec(X0,Y0,VW,VH); k0=1-ss(out-.35,out,t) if out else 1.; T=[]
    for side in (0,1):
        L=sorted([n for n in P if (P[n][0]>=mid)==bool(side)],key=lambda n:P[n][1]); y=[]
        for n in L: y.append(max(P[n][1]-46,(y[-1]+58) if y else Y0+24))
        over=max(0,(y[-1]-(Y1-70)) if y else 0); y=[q-over for q in y]
        for n,yy in zip(L,y):
            k=ss(a0+.16*list(names).index(n),a0+.5+.16*list(names).index(n),t)*k0; x=X0+44 if not side else X0+VW-44; w=font('demi',25).getlength(names[n]); q=P[n]; s=x+w+14 if not side else x-w-14; v.line([(s,yy+20),(lerp(s,q[0],k),lerp(yy+20,q[1],k))],(255,244,220),1.6,.8*k); v.dot(*q,4.5,GOLD,k); T.append((names[n],x,yy,side,k))
    v.put(f); [f.text(n,x,y,'demi',25,INK,k,'r' if s else 'l',shadow=True) for n,x,y,s,k in T]
def mech(f,t,B):
    a=B[1]-.5
    if t<a: i=0
    elif t<B[2]+.6: i=min(int((t-a)*FPS),138)
    elif t<B[3]+.2: i=138
    elif t<B[4]-.3: i=min(138+int((t-B[3]-.2)*FPS),200)
    else: i=min(200+int((t-B[4]+.3)*FPS),287)
    f.pic(fillpic(SRC+'/mech',i),X0,Y0)
    if t<a+.1: labels(f,0,{'Thumb lever':'Thumb lever','Rack exploded':'Racks','Pinion':'Pinions','Flint wheel':'Flint wheel','Flint':'Flint','Snuffer cap':'Snuffer cap','Burner':'Burner','Return spring post':'Return post','Flame regulator':'Flame regulator'},.5,t,a)
    if B[2]+.6<t<B[3]+.3: labels(f,138,{'Thumb lever':'Thumb lever','Rack':'Rack','Pinion':'Pinion','Snuffer cap':'Snuffer cap','Flame regulator':'Flame regulator','Return spring post':'Return post'},B[2]+.7,t,B[3]+.2)
    y=Y0+6; y=stat(f,y,'29','parts make up the mechanism on top',ss(.4,1.,t)); y=stat(f,y,'5.3 mm','travel of the thumb lever',ss(B[3],B[3]+.6,t)); stat(f,y,'92°','opening angle of the snuffer arm',ss(B[3]+.7,B[3]+1.3,t))
# ------------------------------------------------------------------ 9 checks
VIEWS=[('IMG_0998',(500,600,1790,2977)),('IMG_0999',(555,640,1845,3017)),('IMG_1005',(420,380,1830,2979)),('IMG_0987',(40,0,2228,4032))]
CASES=[('IMG_1005',(890,480,1310,900)),('IMG_0998',(980,1880,1440,2340)),('IMG_0998',(1290,930,1620,1260)),('IMG_0999',(900,860,1500,1460)),('IMG_0987',(470,1180,1810,2520))]
def rend(k,n,size,c): return load(f'{k}/{n}.png',size,tuple(v//2 for v in c))
def checks(f,t,B):
    if t<B[1]:
        w,h=420,774; k=ss(1.3,3.2,t)-.5*ss(B[1]-2.6,B[1]-1.4,t); o=1-ss(B[1]-.35,B[1]-.02,t)
        for j,(n,c) in enumerate(VIEWS):
            x=X0+j*(w+16); f.pic(load(photo(n),(w,h),c),x,Y0,o); q=int(w*k)
            if q>0: f.pic(rend('after',n,(w,h),c).crop((0,0,q,h)),x,Y0,o)
            if 0<k<1: f.rect(x+q-1,Y0,x+q+2,Y1,GOLD,o)
            f.text('Photo',x+w-14,Y1-44,'demi',24,INK,o*(1-ss(.75,.95,k)),'r',shadow=True); f.text('Render',x+14,Y1-44,'demi',24,INK,o*ss(.25,.45,k),shadow=True)
        return
    j=min(sum(t>=b for b in B[2:-1]),len(CASES)-1); w=565
    for c_,a in ((j-1,1-ss(B[j+1],B[j+1]+.35,t)),(j,ss(B[j+1],B[j+1]+.35,t))):
        if c_<0 or a<=0: continue
        n,c=CASES[c_]
        for q,(k,l) in enumerate((('photo','Photo'),('before','First version'),('after','Corrected'))):
            x=X0+q*(w+16); y=Y0+92; f.pic(load(photo(n),(w,w),c) if k=='photo' else rend('pale' if k=='before' and n=='IMG_0987' else k,n,(w,w),c),x,y,a if c_==j else a*(1-ss(B[j+1],B[j+1]+.35,t)))
    for q,l in enumerate(('Photo','First version','Corrected')): x=X0+q*(w+16); f.text(l,x+2,Y0+48,'demi',26,(INK,DIM,GOLD)[q],ss(B[1],B[1]+.4,t))
    f.frame(X0+2*(w+16)-3,Y0+89,X0+3*w+32+3,Y0+92+w+3,GOLD,3,ss(B[1],B[1]+.4,t))
# ------------------------------------------------------------------ 10 sparks
@lru_cache(1)
def sparks_(): D={int(k):np.array(v) for k,v in json.load(open(PREP+'/sparks.json')).items()}; return D,min(D),max(D)
def heat(h): k=ss(.15,.95,h); return tuple(int(lerp(a,b,k)) for a,b in zip((235,70,8),(255,232,180)))
OLD=SRC+'/review'                                                         # ignition of the first version, in slow motion
@lru_cache(4)
def dimmed(i): return mix(Image.new('RGB',(VW,VH),(8,7,6)),fillpic(OLD,i),.34,i)
def sparkview(f,t,B):
    D,f0,f1=sparks_(); n=f1-f0+1; P=lambda q,z=None: (X0+q[0]*VW,Y0+q[1]*VH) if z is None else (X0+(q[0]-z[0])*z[2]*VW+VW/2,Y0+(q[1]-z[1])*z[2]*VH+VH/2); b=sum(t>=x for x in B[1:-1]); v=Vec(X0,Y0,VW,VH)
    if b<4: f.pic(dimmed(f0+22),X0,Y0)
    if b==0:                                                             # points in flight
        i=int((t-.5)*12)%(n+6); [v.dot(*P(q[2:4]),2.6,(255,240,214),.95) for q in D.get(f0+min(i,n-1),[]) if i<n]
    elif b==1:                                                           # their paths add up
        i=min(int((t-B[1])*12),n-1)
        for k in range(i+1): [v.line([P(q[:2]),P(q[2:4])],(255,226,180),1.3,.30 if k<i else 1.) for q in D[f0+k]]
    elif b==2:                                                           # close-up of the streaks
        i=f0+10; z=(.36,.52,2.7); L=D[i]; f.pic(load_zoom(i,z),X0,Y0); m=max(L,key=lambda q: np.hypot(q[2]-q[0],q[3]-q[1])*(-.15<q[2]-z[0]<-.02)*(abs(q[3]-z[1])<.10)*(q[0]>q[2])); g=ss(B[2]+.2,B[2]+1.2,t)
        for q in L: a,c=P(q[:2],z),P(q[2:4],z); hot=q is m; v.line([a,(lerp(a[0],c[0],g),lerp(a[1],c[1],g))],(255,206,120) if hot else (255,236,205),7 if hot else 3.4,1. if hot else .55)
        a,c=P(m[:2],z),P(m[2:4],z); k=ss(B[2]+1.4,B[2]+2.,t); up=-1; v.dot(*a,7,GOLD,k); v.dot(*c,7,GOLD,k); v.line([a,(a[0]+60,a[1]-84)],INK,1.5,.8*k); v.line([c,(c[0]-30,c[1]-84)],INK,1.5,.8*k); v.put(f); f.text('shutter opens',a[0]+66,a[1]-112,'demi',25,INK,k,shadow=True); f.text('shutter closes',c[0]-24,c[1]-122,'demi',25,INK,k,'r',shadow=True); v=Vec(X0,Y0,10,10)
    elif b==3:                                                           # colour by heat
        i=int((t-B[3])*12)%(n+4); [v.line([P(q[:2]),P(q[2:4])],heat(q[4]),1.4+2.6*q[4],min(1.,.35+q[4])) for q in D.get(f0+min(i,n-1),[]) if i<n]
        bar=np.zeros((22,420,3),np.uint8); [bar.__setitem__((slice(None),x),heat(1-x/420)) for x in range(420)]; f.pic(Image.fromarray(bar),X0+VW-460,Y1-70); f.text('just struck',X0+VW-460,Y1-108,'med',23,INK,1.,shadow=True); f.text('burnt out',X0+VW-40,Y1-108,'med',23,INK,1.,'r',shadow=True)
    else: i=int((t-B[4])*12)%70; f.pic(fillpic(OLD,900+i),X0,Y0); pill(f,'slow motion, first version',X0+VW-24-font('demi',24).getlength('slow motion, first version')-28,Y1-66,.9,24,INK,'l')
    v.put(f)
    y=Y0+2; S=[('190','sparks, 22 % of them burst into smaller ones'),('560 mm/s','typical speed at the start'),('0.05–0.2 s','life of one spark'),('0.06 mm','thickness of a streak')]
    for j,(x,s) in enumerate(S): y=stat(f,y,x,s,ss(.4+j*.5,1.+j*.5,t))-14
@lru_cache(2)
def load_zoom(i,z):
    w,h=VW/z[2],VH/z[2]; x,y=z[0]*VW-w/2,z[1]*VH-h/2; return to8(np.dstack([np.asarray(c.convert('F').transform((VW,VH),Image.EXTENT,(x,y,x+w,y+h),Image.BICUBIC)) for c in fillpic(OLD,i).split()])*.34+np.array([8,7,6],np.float32)*.66,i)
# ------------------------------------------------------------------ 11 flame
def loop(d,t,n=72,x=12):
    p=n-x; i=int(t*FPS)%p; a=frame_file(d,i,(336,704)); return mix(a,frame_file(d,p+i,(336,704)),1-i/x,i) if i<x else a
def flame(f,t,B):
    k=1-ss(B[5]-.35,B[5],t)
    if t<B[5]:
        for j,l in enumerate(('1  Outline','2  Turbulence','3  Gold body','4  Blue base','5  Added together')): a=ss(B[j]+.1,B[j]+.8,t)*k; x=X0+j*348; a>0 and f.pic(loop(f'{SRC}/flame{j+1}',t),x,Y0,a); f.text(l,x+2,Y0+716,'demi',26,GOLD if j==4 else INK,a)
    else: f.pic(fillpic(FILM,min(950,859+int((t-B[5])*FPS))),X0,Y0,ss(B[5],B[5]+.4,t)); stat(f,stat(f,Y0+6,'25 mm','height of the flame',ss(B[5]+.4,B[5]+1.,t)),'3','small lamps share its flicker and light the metal',ss(B[5]+.8,B[5]+1.4,t))
# ------------------------------------------------------------------ 12 light
def light(f,t,B):
    if t<B[1]+.3: im=load('prep/hdri.jpg',(2240,1120)); x=int(120+300*t/(B[1]+.3)); f.pic(im.crop((x,150,x+1728,924)),X0,Y0,1-ss(B[1]-.1,B[1]+.3,t))
    if B[1]<=t<B[2]+.3:
        w,h=565,318; o=1-ss(B[2]-.1,B[2]+.3,t); c=ss(B[1]+3.2,B[1]+3.8,t)
        for j,(l) in enumerate(('door right, 95°','door right, 80°','door 95°, higher','door behind, 108°','door left, −95°','door high, 30° tilt')): a=ss(B[1]+.2+j*.3,B[1]+.7+j*.3,t)*o; x,y=X0+(j%3)*(w+16),Y0+56+(j//3)*(h+16); f.pic(load(f'wip/lk_mech_{j}.png',(w,h)),x,y,a*(1-.55*c*(j!=0))); f.text(l,x+12,y+h-38,'med',22,INK,a*(1-.5*c*(j!=0)),shadow=True)
        f.frame(X0-3,Y0+53,X0+w+3,Y0+56+h+3,GOLD,3,c*o); f.text('closest to the final light',X0,Y0+10,'med',24,GOLD,c*o)
    if t>=B[2]: f.pic(load('set/0000.png',(VW,VH)),X0,Y0,ss(B[2],B[2]+.4,t)); y=stat(f,Y0+6,'9','camera moves, drawn in gold',ss(B[2]+.4,B[2]+1.,t)); stat(f,y,'1','light source: the hangar',ss(B[2]+.8,B[2]+1.4,t))
# ------------------------------------------------------------------ 13 the review
SECOND=R+'/renders/second_version/frames'                              # new timing, still the old sparks
OLD_T=dict(press=(0,2.17),sparks=(1.04,2.9),flame=(2.54,3.4)); NEW_T=dict(press=(0,.125),sparks=(.02,.25),flame=(.02,1.58))      # seconds after the thumb starts to press
def review(f,t,B):
    if t<B[1]+.3:                                                       # both versions, started together
        o=1-ss(B[1]-.1,B[1]+.3,t); s=((t-.9)%4.4); w,h=856,482; L=3.4; run=min(max(s-.3,0),L)
        for x,d,i0,name,c,T in ((X0,OLD,882,'First version',DIM,OLD_T),(X0+872,FILM,881,'After the review',GOLD,NEW_T)):
            f.text(name,x,Y0-6,'demi',26,c,o); f.pic(frame_file(d,min(max(i0-7+int(max(s,0)*FPS),855),950 if d==FILM else 1004),(w,h)),x,Y0+36,o); y=Y0+36+h+26
            for k,(a,b) in T.items():
                f.text(k,x,y-3,'med',22,INK,o); f.rect(x+92,y+10,x+w,y+12,LINE,o); q=min(run,b)
                if q>a: f.rect(x+92+(w-92)*a/L,y+2,x+92+(w-92)*q/L,y+20,dict(press=(150,140,124),sparks=(240,150,70),flame=GOLD)[k],o)
                if k=='press': e=min(run,T['flame'][1] if d==FILM else L); e>b and f.rect(x+92+(w-92)*b/L,y+8,x+92+(w-92)*e/L,y+14,(150,140,124),.6*o)
                y+=44
            f.rect(x+92+(w-92)*run/L-1,Y0+36+h+20,x+92+(w-92)*run/L+1,y-14,INK,.8*o); [f.text(f'{q} s',x+92+(w-92)*q/L,y-6,'reg',20,DIM,o,'c' if q else 'l') for q in (0,1,2,3)]
    if B[1]<=t<B[2]+.3:                                                 # the new ignition, frame by frame
        o=1-ss(B[2]-.1,B[2]+.3,t); w,h=423,352
        for j,(i,l) in enumerate(((881,'0.00 s   thumb down'),(882,'0.04 s   sparks and flame'),(883,'0.08 s'),(884,'0.13 s   open'),(917,'1.50 s   thumb up'),(918,'1.54 s'),(919,'1.58 s   cap comes down'),(920,'1.63 s   flame snuffed'))):
            a=ss(B[1]+.1+j*.28,B[1]+.5+j*.28,t)*o; x,y=X0+(j%4)*(w+12),Y0+(j//4)*(h+40); f.pic(frame_file(FILM,i,(w,h),(520,150,1400,882)),x,y,a); f.text(l,x+2,y+h+4,'med',22,INK if j in (0,1,4,7) else DIM,a)
    if B[2]<=t:                                                         # the reference movie: old sparks, the movie, new sparks, picture by picture
        o=ss(B[2],B[2]+.4,t); w=560; k=int(max(t-B[2]-.5,0)/.40)%8; c=(628,318,1082,772)
        for j,(l,im,n,col) in enumerate((('First sparks',frame_file(SECOND,881+k,(w,w),c),'thin streaks, up to 130 mm away',DIM),('Reference movie',frame_file(SRC+'/reference',k,(w,w)),'white ball and spikes, at most 20 mm',INK),('New sparks',frame_file(FILM,881+k,(w,w),c),'the same shapes, at most 23 mm',GOLD))):
            x=X0+j*(w+24); a=ss(B[2]+.1+j*.35,B[2]+.6+j*.35,t)*o; f.text(l,x,Y0+22,'demi',28,col,a); f.pic(im,x,Y0+70,a); f.text(n,x+2,Y0+70+w+14,'med',24,INK if j else DIM,a)
# ------------------------------------------------------------------ time (chapter 17, used by chapters_c.py)
def tm(s): h,m=divmod(int(round(s/60)),60); return f'{h} h {m:02d} min' if h else f'{m} min'
def clock(f,t,B):
    p=PREP+'/time.json'; T=json.load(open(p)) if os.path.exists(p) else dict(rows=[['Placeholder',3600,'']]); m=max(r[1] for r in T['rows']); y=Y0+30; n=len(T['rows']); dy=min(180,740//n)
    for j,(l,s,note) in enumerate(T['rows']):
        g=ss(.4+j*.55,1.6+j*.55,t); a=ss(.3+j*.55,.8+j*.55,t); f.text(l,X0,y,'demi',29,INK,a); f.text(note,X0,y+40,'reg',23,DIM,a); f.rect(X0+560,y+4,X0+560+max(3,880*s/m*g),y+58,(GOLD if j==0 else GREEN) if j<2 else (112,150,134),a); f.text(tm(s),X0+560+880*s/m*g+22,y+10,'demi',32,INK,a); y+=dy
C=[Chapter(7,'The model',[('Every part is modelled at real size.',3.7),('Plain gray first, to judge the shapes.',3.1),('Then the real materials.',2.7)],model),
 Chapter(8,'The spark mechanism',[('The spark mechanism, taken apart. Every part is modelled on its own.',5.),('Shapes and movement come from the close-ups and from the photos of the lever being pressed.',6.),('With the front plate off, the drive is visible: a rack on the lever meshes with a pinion on the arm.',6.5),('Pressing the lever turns the pinion. The arm swings open and the wheel scrapes the flint.',5.6),('On the way back a ratchet lets the wheel rest while the cap closes over the flame.',5.)],mech),
 Chapter(9,'Checked against the photos',[('The model is rendered through the solved cameras, then compared with the photos view by view.',7.4),('This caught mistakes. The J of JAPAN was mirrored.',4.),('A chip in the glaze had broken one of the malachite rings.',4.),('The post under the lever was smooth. In reality it is ribbed metal.',4.2),('The brass was too orange, and the cross in the screw too shallow.',4.4),('The ashtray lies flat, catches more light and looked too pale. Its greens are now deeper.',5.)],checks),
 Chapter(10,'Making sparks',[('Sparks leave the point where wheel and flint touch, each with its own direction, speed, size and life span.',7.),('Air slows them quickly, a little gravity bends their paths, and they bounce off the metal.',5.4),('Each spark is drawn as a short streak: the distance it flies while the shutter is open.',6.),('Heat fades with age. It sets the brightness and the colour, from pale yellow to deep orange.',5.8),('So the first version had one small mesh of streaks per frame, and a lamp that flashes at the flint.',5.9)],sparkview),
 Chapter(11,'Making fire',[('Outline: a width for every height. It swells above the nozzle and closes at the tip.',5.),('Turbulence: a noise pattern rises through the flame and bends it, most of all at the tip.',5.),('Gold body: glowing soot, yellow inside, orange at the edge, dark just above the nozzle.',5.),('Blue base: a thin, hollow shell in the lowest third.',4.),('Both are added in one volume material. No simulation is needed.',4.6),('In the film the flame also lights the lighter.',4.)],flame),
 Chapter(12,'Light',[('All studio light comes from one HDRI panorama: small_hangar_01.',4.4),('Turning and tilting it moves the bright hangar door, and with it every reflection. Six of the tests:',6.),('The stage from outside: a curved photo backdrop, and the camera moves of the film.',5.2)],light),
 Chapter(13,'The review',[('First version: the lever went down slowly, and the flame came 1.5 seconds after the sparks. Now all of it is one snap.',8.8),('The button stays down while the flame burns. When it is released, the cap snaps back and snuffs the flame.',6.4),('Then came a reference movie of the real thing. The first sparks flew much too far. The new ones are a compact ball with straight spikes and small stars at the tips.',10.4)],review)]
