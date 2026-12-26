"""chapters_a.py - making-of chapters 1 to 6: from photos to measurements, textures and relief"""
from mo import *
PH=sorted(f[3:-4] for f in os.listdir(PREP) if f.startswith('th_')); USED=['IMG_0998','IMG_0999','IMG_1003','IMG_1005','IMG_1004','IMG_0987','IMG_0986','IMG_1030']
def tag(f,s,x,y,a=1.,col=INK,size=23,kind='med',al='l'): f.text(s,x,y,kind,size,col,a,al)
def pill(f,s,x,y,a=1.,size=24,col=INK,al='c'):
    w=font('demi',size).getlength(s)+28; x0=x-w/2 if al=='c' else x; f.rect(x0,y,x0+w,y+size+18,(16,14,12),.82*a); f.text(s,x0+14,y+6,'demi',size,col,a)
# ------------------------------------------------------------------ 0 title
def title(f,t,B):
    im=frame_file(FILM,951+int(t*FPS),(W,H)); f.pic(im,0,0,.78*ss(0,1.2,t)); x=1290
    k=ss(.5,1.5,t); f.text('THE MAKING OF',x+4,262-10*(1-k),'demi',24,GOLD,k,'l',8); k=ss(.8,1.8,t); f.text('Gaudron',x,304-12*(1-k),'title',108,INK,k); k=ss(1.0,2.0,t); f.text('Malachite',x,416-12*(1-k),'title',108,INK,k)
    k=ss(1.5,2.5,t); f.text('How 47 photos became',x+4,566,'reg',30,INK,k); f.text('a working lighter in Blender',x+4,608,'reg',30,INK,k)
# ------------------------------------------------------------------ 1 photos
def photos(f,t,B):
    cw,ch,g=137,187,8; ox=X0+(1728-12*cw-11*g)//2
    for i,n in enumerate(PH):
        a=ss(.15+i*.045,.45+i*.045,t); c,r=i%12,i//12; x,y=ox+c*(cw+g),Y0+r*(ch+g)
        if a<=0: continue
        im=ImageOps.fit(load(f'prep/th_{n}.jpg'),(cw,ch),Image.LANCZOS) if n not in _th else _th[n]; _th[n]=im; u=n in USED; d=ss(B[1]-.1,B[1]+.6,t); f.pic(im,x,y,a*(1-(0 if u else .76)*d))
        if u and d>0: f.frame(x-3,y-3,x+cw+3,y+ch+3,GOLD,3,d)
_th={}
# ------------------------------------------------------------------ 2 size
def size(f,t,B):
    s=6.6; li=load('prep/morph_36.jpg',(round(68*s),round(90*s))); lx,ly=360,Y1-li.height; f.pic(li,lx,ly,ss(.1,.6,t)); k=2268/120.95; px=s/18.741; cr=(0,800,2268,2990); a=load(photo('IMG_0987'),(round(2268*px),round(2190*px)),cr); ax,ay=X1-a.width,Y1-a.height; f.pic(a,ax,ay,ss(.3,.8,t))
    v=Vec(X0,Y0-30,1728,820); z0=ly+86*s; g=ss(B[1]+.2,B[1]+1.3,t); cx=lx+34*s
    if g>0: v.dim(lx-34,z0-79.3*s,lx-34,z0,GOLD,g)
    h=ss(.9,1.9,t); 
    if h>0: v.dim(cx-23.8*s,ly-26,cx+23.8*s,ly-26,GOLD,h)
    q=ss(2.,3.2,t); yy=ay+(1886-800)*px
    if q>0: v.dim(ax+200.5*px,yy,ax+2104.6*px,yy,(255,240,205),q,14,3)
    v.put(f); k=ss(B[1]+.9,B[1]+1.4,t); f.text('79.3 mm',lx-52,z0-52*s,'demi',34,INK,k,'r'); f.text('3 1/8 in',lx-52,z0-52*s+44,'reg',25,DIM,k,'r'); k=ss(1.4,1.9,t); f.text('47.6 mm',cx,ly-112,'demi',34,INK,k,'c'); f.text('1 7/8 in',cx,ly-70,'reg',25,DIM,k,'c')
    k=ss(2.7,3.3,t); pill(f,'101.6 mm  ·  4 in',ax+1152*px,yy-66,k,30)
# ------------------------------------------------------------------ 3 cameras
CAM=json.load(open(R+'/scripts/reference/cams_6100.json')); REG=json.load(open(R+'/scripts/reference/reg2.json')); GEO=CAM['geo']
def Rz(z): zE=GEO[3]; return float(np.interp(z,[0,zE,zE+3,zE+8,zE+18,zE+28],[GEO[8],GEO[4],GEO[5],GEO[6],GEO[7],23.8])) if z<55 else float(np.interp(z,[55,57,60,64,66.5],[23.8,20.5,19.5,17.8,16.]))
def persp(im,q,size):                                                   # picture onto a quad (corner order: tl, tr, br, bl)
    w,h=im.size; A=[];B=[]
    for (X,Y),(u,v) in zip(q,((0,0),(w,0),(w,h),(0,h))): A+=[[X,Y,1,0,0,0,-u*X,-u*Y],[0,0,0,X,Y,1,-v*X,-v*Y]]; B+=[u,v]
    try: c=np.linalg.solve(np.array(A,float),np.array(B,float))
    except np.linalg.LinAlgError: return None
    return im.convert('RGBA').transform(size,Image.PERSPECTIVE,c.tolist(),Image.BICUBIC)
EDG=json.load(open(PREP+'/edges.json'))['IMG_0998']
def ellipse(z,n='IMG_0998'):                                            # a circle on the body, seen by the solved camera (photo pixels)
    d,h,pi,ya,ro=CAM['cams'][n]; C=np.array([0,-d,h]); f0=np.array([math.sin(ya),math.cos(ya),0]); r=np.array([math.cos(ya),-math.sin(ya),0]); u=np.array([0,0,1.]); fw=f0*math.cos(pi)-u*math.sin(pi); v=u*math.cos(pi)+f0*math.sin(pi); rr=r*math.cos(ro)+v*math.sin(ro); vv=v*math.cos(ro)-r*math.sin(ro); th=np.linspace(-1.62,1.62,80); X=np.stack([Rz(z)*np.sin(th),-Rz(z)*np.cos(th),np.full_like(th,z)],-1)-C; D=X@fw; return np.stack([1134+6100*(X@rr)/D,2016-6100*(X@vv)/D],-1)
def lens(f,t,B):                                                          # seen from above, true proportions: camera, photo and lighter of IMG_0998
    b=B[1]; o=1-ss(B[2]-.45,B[2]-.05,t); bx,by,bw,bh=X0+455,Y0,1728-455,774; m=3.45; F=300.; cx,cy=bx+74,by+262; lx=cx+271.4*m; R_=23.8*m; v=Vec(bx,by,bw,bh); g=ss(.3,1.5,t); hw=F*1134/6100; hp=F*536/6100; far=1100.
    for q in (-1,1): v.line([(cx,cy),(cx+far*g,cy+q*far*g*1134/6100)],DIM,1.5,.75)
    c0=ss(.5,1.3,t); th=np.linspace(0,2*np.pi,97)
    for r_ in (23.8,20.5,19.5,17.8,16.): v.line([(lx+r_*m*math.cos(a),cy+r_*m*math.sin(a)) for a in th],GREEN if r_==23.8 else GOLD,2.6 if r_==23.8 else 1.4,c0)
    e=ss(1.5,2.1,t); v.line([(cx+F,cy-hw*e),(cx+F,cy+hw*e)],INK,3,e); v.dot(cx,cy,6,INK,g)
    k=ss(b+1.1,b+2.,t); a_=math.asin(23.8/271.4); L=271.4*m*math.cos(a_)
    for q in (-1,1): v.line([(cx,cy),(cx+L*k*math.cos(a_),cy+q*L*k*math.sin(a_))],GOLD,2,k)
    if k>0: v.line([(cx+F,cy-hp*k),(cx+F,cy+hp*k)],GOLD,6,k)
    d=ss(2.4,3.2,t); y1=cy+128; y2=cy+262
    if d>0: v.line([(cx,cy+12),(cx,y1+9)],LINE,1.5,d); v.line([(cx+F,cy+hw+10),(cx+F,y1+9)],LINE,1.5,d); v.dim(cx,y1,cx+F,y1,GOLD,d)
    w=ss(b+2.,b+2.7,t); z=ss(b+3.,b+3.9,t)
    if w>0: v.dim(lx+R_+34,cy-R_,lx+R_+34,cy+R_,GREEN,w)
    if z>0: v.line([(cx,y1+9),(cx,y2+9)],LINE,1.5,z); v.line([(lx,cy+R_+10),(lx,y2+9)],LINE,1.5,z); v.dim(cx,y2,lx,y2,GREEN,z)
    v.put(f,o); T=lambda s,x,y,kind,size,col,a,al='c': f.text(s,x,y,kind,size,col,a*o,al)
    T('Seen from above',bx+bw,by-4,'med',23,DIM,g,'r'); T('Lens',cx,cy-46,'med',23,INK,g); T('Photo',cx+F,cy-hw-40,'med',23,INK,e); T('Lighter',lx,cy-R_-42,'med',23,INK,c0)
    T('6,100 px',cx+F/2,y1+16,'demi',30,INK,d); T('focal length, from the EXIF data',cx+14,y1+54,'reg',23,DIM,d,'l'); T('1,072 px',cx+F+16,cy-17,'demi',26,INK,k,'l')
    T('47.6 mm',lx+R_+52,cy-24,'demi',30,INK,w,'l'); T('real width',lx+R_+52,cy+14,'reg',23,DIM,w,'l'); T('271 mm',(cx+lx)/2,y2+16,'demi',30,INK,z)
    q=ss(b+4.2,b+4.9,t); y=by+bh-104
    if q>0:
        P=[('1,072 px',INK),('÷',DIM),('6,100 px',INK),('=',GOLD),('47.6 mm',INK),('÷',DIM),('271 mm',INK)]; S_=40; gap=20; ws=[font('med',S_).getlength(a) for a,_ in P]; x=bx+bw/2-(sum(ws)+gap*6)/2
        for (a,c),w_ in zip(P,ws): T(a,x,y,'med',S_,c,q,'l'); x+=w_+gap
    k2=ss(b+.3,b+1.1,t)                                                   # the same width, measured in the photo
    if k2>0: v=Vec(X0,Y0,435,774); kk=435/1290; yy=Y0+(1900-560)*kk; v.dim(X0+(611-500)*kk,yy,X0+(1683-500)*kk,yy,(255,244,220),k2,13,3); v.put(f,o); f.text('1,072 px',X0+(1147-500)*kk,yy-46,'demi',30,INK,k2*o,'c',shadow=True)
def cameras(f,t,B):
    b2=B[2]
    q0,q1,q2,q3=500,560,1790,2855; k_=435/(q2-q0); f.pic(load(photo('IMG_0998'),(435,774),(q0,q1,q2,q3)),X0,Y0); m=lambda P: [(X0+(x-q0)*k_,Y0+(y-q1)*k_) for x,y in P]; v=Vec(X0,Y0,435,774); n0=b2+.4
    for j,k in enumerate('BCDE'):
        P=EDG[k]; g=ss(n0+j*.3,n0+1.+j*.3,t); e=ss(n0+2.+j*.3,n0+3.+j*.3,t); L=[p for p in P[::9]]; [v.dot(x,y,2.6,INK,1.) for x,y in m(L[:int(len(L)*g)])]
        if e>0: v.line(m(cut(ellipse(GEO[j]),e)),(255,176,64),3.2)
    v.put(f); tag(f,'IMG_0998',X0+14,Y1-42,.9); k=io(t,n0,n0+3.,.3); f.text('detected edges',X0+421,Y1-42,'med',23,INK,k,'r',shadow=True); f.text('fitted circles',X0+421,Y1-42,'med',23,(255,196,110),ss(n0+3.,n0+3.4,t),'r',shadow=True)
    if t<b2: lens(f,t,B)
    if t<b2-.15: return
    bx,by,bw,bh=X0+455,Y0,1728-455,774; az=math.radians(-34+46*(t-b2)/(B[-1]-b2)); el=math.radians(27); D=1010.; C=np.array([D*math.sin(az)*math.cos(el),-D*math.cos(az)*math.cos(el),D*math.sin(el)+30]); T=np.array([0,0,34.]); fw=(T-C)/np.linalg.norm(T-C); r=np.cross(fw,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,fw); F_=2120.; mx,my=bx+bw/2,by+bh/2+10
    def P(q): d=np.asarray(q,float)-C; z=d@fw; return mx+F_*(d@r)/z,my-F_*(d@u)/z
    v=Vec(bx,by,bw,bh); th=np.linspace(0,2*np.pi,73); g0=ss(b2-.1,b2+.7,t)
    for rad in (100,200,300): v.line([P((rad*math.cos(a),rad*math.sin(a),0)) for a in th],LINE,1.5,g0)
    for z in list(np.arange(0,37,4))+[37.9,43.3]+[44.5,48.9]+[51,54.9]+[57,60,64,66.5]:
        gold=37<z<44 or z>48; v.line([P((Rz(z)*math.cos(a),Rz(z)*math.sin(a),z)) for a in th],GOLD if gold else GREEN,2 if gold else 1.4,g0)
    for a in np.linspace(0,2*np.pi,25)[:-1]: v.line([P((Rz(z)*math.cos(a),Rz(z)*math.sin(a),z)) for z in np.arange(0,56,5)],GREEN,.8,.5*g0)
    pics=[]
    for i,n in enumerate(('IMG_0998','IMG_0999','IMG_1003','IMG_1005','IMG_1004')):
        k=ss(b2+3.6+i*.75,b2+4.4+i*.75,t)
        if k<=0: continue
        d,h,pi,ya,ro=CAM['cams'][n]; ph=math.radians(REG[n][0]); c=np.array([d*math.sin(ph),-d*math.cos(ph),h]); f0=np.array([-math.sin(ph),math.cos(ph),0]); rr=np.array([math.cos(ph),math.sin(ph),0]); fd=f0*math.cos(pi)-np.array([0,0,1.])*math.sin(pi); uu=np.array([0,0,1.])*math.cos(pi)+f0*math.sin(pi); dep=105*k; hw,hh=dep*1134/6100,dep*2016/6100; m=c+fd*dep; K=[m-rr*hw+uu*hh,m+rr*hw+uu*hh,m+rr*hw-uu*hh,m-rr*hw-uu*hh]
        ax=np.array([0,0,h-math.tan(pi)*d]); v.line([P(c+(ax-c)*q) for q in (0,k)],GOLD,1.6,.75); pics.append((-(np.linalg.norm(m-C)),n,[P(q) for q in K],P(c),d,k))
    v.put(f)
    for _,n,q,c,d,k in sorted(pics,key=lambda q:q[0]):
        xs=[p[0] for p in q]; ys=[p[1] for p in q]; x0,y0=int(min(xs))-2,int(min(ys))-2; w,h=int(max(xs))-x0+4,int(max(ys))-y0+4
        im=persp(load(f'prep/th_{n}.jpg',(227,403)),[(a-x0,b-y0) for a,b in q],(max(w,2),max(h,2)))
        if im: f.pic(im,x0,y0,.94*k)
        v=Vec(bx,by,bw,bh); [v.line([c,p],INK,1.5,.85*k) for p in q]; v.line(q+q[:1],INK,2,k); v.dot(*c,4,GOLD,k); v.put(f); lx,ly=c; ly-=62 if ly<my-70 else 0; f.text(n,lx,ly+10,'demi',20,INK,k,'c',shadow=True); f.text(f'{d:.0f} mm',lx,ly+34,'reg',20,GOLD,k,'c',shadow=True)
# ------------------------------------------------------------------ 4 orthographic
def ortho(f,t,B):
    i=int(round(36*ss(2.2,B[1]-1.2,t))); sc=774/1620; m=load(f'prep/morph_{i:02d}.jpg'); w=round(1224*sc); f.pic(load(f'prep/morph_{i:02d}.jpg',(w,774)),X0,Y0); s=18*sc; o=load('prep/outline_front.png',mode='RGBA'); ka=ss(B[2]+.2,B[2]+1.,t); g=ss(B[1]+.1,B[1]+1.1,t); ox=X0+34*s; oz=Y0+86*s
    if ka>0: f.pic(load('prep/outline_front.png',(round(54*s),round(88*s)),mode='RGBA'),ox-27*s,Y0,ka)
    v=Vec(X0,Y0,w,774)
    for q in range(-34,35,2 if s<12 else 1):
        if q%10==0: v.line([(ox+q*s,Y0),(ox+q*s,Y1)],INK,1,.42*g*(1-.4*ka))
    for q in range(0,90,10): v.line([(X0,oz-q*s),(X0+w,oz-q*s)],INK,1,.42*g*(1-.4*ka))
    v.put(f)
    for q in (0,20,40,60,80): f.text(str(q),X0+6,oz-q*s-27,'med',19,INK,g,shadow=True)
    f.text('Photo',X0+w-14,Y0+10,'med',23,INK,1-ss(2.2,2.8,t),'r',shadow=True); f.text('Orthographic',X0+w-14,Y0+10,'med',23,INK,ss(B[1]-1.4,B[1]-.8,t),'r',shadow=True)
    x=X0+w+34; k=(X1-x)/972; 
    for (z1,z0),y,name in (((58,37.4),Y0,'Gold band and collar'),((14.6,-1),Y0+774-round(15.6*18*k),'Foot')):
        c=load(f'prep/morph_{i:02d}.jpg',(round(972*k),round((z1-z0)*18*k)),(126,round((86-z1)*18),1098,round((86-z0)*18))); f.pic(c,x,y); e=18*k
        if ka>0: f.pic(load('prep/outline_front.png',c.size,(0,round((86-z1)*36),1944,round((86-z0)*36)),'RGBA'),x,y,ka)
        v=Vec(x,y,c.width,c.height); gg=max(g,.0)
        for q in range(-27,28): v.line([(x+(q+27)*e,y),(x+(q+27)*e,y+c.height)],INK,1,(.42 if q%5==0 else .16)*gg*(1-.4*ka))
        for q in range(math.ceil(z0),int(z1)+1): v.line([(x,y+(z1-q)*e),(x+c.width,y+(z1-q)*e)],INK,1,(.42 if q%5==0 else .16)*gg*(1-.4*ka))
        r=ss(1.2,1.8,t)*(1-ss(B[1]-.4,B[1]+.2,t)); ref=(48.95,37.88) if z1==58 else (1.38,)                      # straight reference lines: the curved bands settle onto them
        for q in ref: v.line([(x,y+(z1-q)*e),(x+c.width,y+(z1-q)*e)],(255,250,235),2,.9*r)
        v.put(f); f.text(name,x+12,y+c.height-36,'med',22,INK,1.,shadow=True)
# ------------------------------------------------------------------ 5 malachite
ORDER=[('IMG_0998','front'),('IMG_1003','135°'),('IMG_1005','226°'),('IMG_0999','289°'),('IMG_1004','−10°')]
def tint_gold(im):                                                      # areas hidden under the raised gold: toned down
    a=np.asarray(im.convert('RGB')).astype(np.float32); h=a.shape[0]; z=56-np.arange(h)/h*56; k=(((z>37.7)&(z<43.6))|(z>48.8)).astype(np.float32)[:,None,None]; return Image.fromarray((a*(1-k)+(np.array([96,74,40])*.75+a*.10)*k).astype(np.uint8))
@lru_cache(8)
def tex(n): return tint_gold(load(f'prep/{n}.png',(1728,645)))
_strip={}
def malachite(f,t,B):
    y=Y0+60; ppm=645/56; s0=B[1]
    if t<B[2]:
        if t<s0+.5:
            if not _strip: _strip['a']=np.asarray(load('prep/strip_IMG_0998.png',(1600,645))).astype(np.float32)
            s=max(1-ss(1.1,B[1]-.5,t),.002); Rm=23.8*ppm; lim=math.sin(math.radians(79.5)*s)/s*Rm; xs=np.arange(-int(lim),int(lim)+1); th=np.degrees(np.arcsin(np.clip(xs*s/Rm,-1,1))/s); c=(th+80)*10; i=np.clip(c.astype(int),0,1598); u=(c-i)[None,:,None]; im=_strip['a'][:,i]*(1-u)+_strip['a'][:,i+1]*u; f.pic(Image.fromarray(im.astype(np.uint8)),960+xs[0]+10.8*(1-s),y,(1-ss(s0,s0+.5,t))*ss(0,.3,t))
        for j,(n,l) in enumerate(ORDER):
            a=ss(s0+j*.85,s0+.7+j*.85,t)
            if a>0: f.pic(load(f'prep/placed_{n}.png',(1728,645),mode='RGBA'),X0,y-46*(1-a) if j else y,a)
        for j,(n,l) in enumerate(ORDER): a=io(t,s0+.2+j*.85,B[2]-.1,.4); f.text(n,X0+((REG[n][0]+180)%360)*4.8,y-38 if j!=4 else y+652,'demi',20,INK,a,'c')
        if t>B[2]-.7: f.pic(load('prep/merged_light.png',(1728,645)),X0,y,ss(B[2]-.7,B[2]-.05,t))
    elif t<B[3]:
        a,b=load('prep/merged_light.png',(1728,645)),load('prep/nolight.png',(1728,645)); k=ss(B[2]+1.2,B[3]-1.8,t); f.pic(a,X0,y); x=int(1728*k)
        if x>0: f.pic(b.crop((0,0,x,645)),X0,y)
        if 0<k<1: f.rect(X0+x-1,y,X0+x+2,y+645,GOLD)
        tag(f,'As photographed',X1,y-38,1-ss(B[3]-2.4,B[3]-1.8,t),al='r'); tag(f,'Light removed',X0,y-38,ss(B[2]+1.6,B[2]+2.2,t))
        if t>B[3]-.3: f.rect(X0,Y0,X1,Y1,BG,ss(B[3]-.3,B[3]-.02,t))
    elif t<B[5]:
        w,h=420,580; yy=Y0+70; T0=(B[3],B[3]+1.2,B[3]+3.2,B[4]+.1)
        for j,(n,l) in enumerate((('zoom_photo.jpg','1  Photo'),('zoom_nolight.jpg','2  Light removed'),('zoom_value.jpg','3  Smoothed along the bands'),('zoom_colour.jpg','4  Pigment colours'))):
            a=ss(T0[j],T0[j]+.7,t)*(1-ss(B[5]-.4,B[5]-.02,t)); x=X0+j*(w+16); f.pic(load('prep/'+n,(w,h)),x,yy,a); f.text(l,x+2,yy+h+16,'med',25,INK,a)
    else: f.pic(tex('colour'),X0,y,ss(B[5],B[5]+.6,t)); f.text('The finished texture: 8,192 × 3,072 pixels, once around the body',X0,y-40,'med',24,INK,ss(B[5]+.4,B[5]+1.,t)); f.text('covered by the raised gold',X0+864,y+int((56-42.4)*ppm),'med',21,(250,226,180),ss(B[5]+.6,B[5]+1.2,t),'c')
# ------------------------------------------------------------------ 6 relief
EMB=json.load(open(PREP+'/emb_strokes.json')); PEN=json.load(open(PREP+'/pen_strokes.json'))
def cut(P,k):                                                           # first part of a polyline, k = 0..1 of its length
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]*k; i=int(np.searchsorted(d,L)); i=min(max(i,1),len(P)-1); q=(L-d[i-1])/max(d[i]-d[i-1],1e-9); return [tuple(p) for p in P[:i]]+[tuple(P[i-1]+(P[i]-P[i-1])*q)]
def relief(f,t,B):
    aw,ah=846,705; bw=round(1638*774/1743); bh=774; ax=X0+30; ay=Y0+34; bx=X1-30-bw; by=Y0; S=[('photo.jpg',0),('height.png',B[1]),('normal.png',B[2]),('render.png',B[3])]
    for k,(x,y,w,h) in (('emb',(ax,ay,aw,ah)),('pen',(bx,by,bw,bh))):
        for n,t0 in S:
            g=ss(t0,t0+1.5,t) if t0 else 1.
            if g<=0: continue
            im=load(f'prep/{k}_{n}',(w,h)); q=int(w*g)
            if q>0: f.pic(im if g>=1 else im.crop((0,0,q,h)),x,y)
            if 0<g<1: f.rect(x+q-1,y,x+q+2,y+h,GOLD)
    if t<B[1]+1.6:
        g=ss(B[1],B[1]+1.5,t); v=Vec(X0,Y0,1728,774); s=aw/1920; col=(18,120,88); kx=bw/12.6
        for i,(w,P) in enumerate(EMB):
            a=ss(1.2+i*.31,1.9+i*.31,t)
            if a>0: q=[(ax+x*s,ay+y*s) for x,y in cut(P,a)]; v.line(q,col,w*s*.92,.80); [v.dot(*p,w*s*.455,col,.80) for p in q]
        L=[(P,.12) for P in PEN['lines']]+[(P,.15) for P in PEN['letters']]
        for i,(P,w) in enumerate(L):
            a=ss(1.2+i*.42,2.+i*.42,t)
            if a>0: q=[(bx+(x+8.4)*kx,by+(79-z)*kx) for x,z in cut(P,a)]; v.line(q,col,w*kx*1.25,.92); [v.dot(*p,w*kx*.62,col,.92) for p in q]
        im=v.im; 
        if g>0: d=ImageDraw.Draw(im); [d.rectangle(((x-X0)*2,(y-Y0)*2,(x-X0+w*g)*2,(y-Y0+h)*2),fill=(0,0,0,0)) for x,y,w,h in ((ax,ay,aw,ah),(bx,by,bw,bh))]
        v.put(f)
    for s,a,b in (('Photo',0,1.6),('Traced lines',1.6,B[1]+.2),('Height map',B[1]+1.,B[2]+.2),('Normal map',B[2]+1.,B[3]+.2),('In Blender',B[3]+1.,99)): k=io(t,a,b,.3) if b<99 else ss(a,a+.3,t); f.text(s,ax+aw-14,ay+ah-48,'demi',26,INK,k,'r',shadow=True); f.text(s,bx+bw-14,by+bh-48,'demi',26,INK,k,'r',shadow=True)
C=[Chapter(0,'',[('',5.6)],title,.8,.5),
 Chapter(1,'The photos',[('The only source: 47 iPhone photos of the set. Every file also carries its lens data (EXIF).',5.),('Eight of them became measuring photos. The others show the details, and the mechanism while it is pressed.',5.)],photos),
 Chapter(2,'True size',[('Auction and dealer listings give the real size: the lighter is 1 7/8 in wide, the ashtray 4 in across.',5.),('The width sets the scale, and the height follows from the photos: 79.3 mm, which agrees with the listed 3 1/8 in.',5.)],size),
 Chapter(3,'Where was the camera?',[('The EXIF data describes the lens: 52 mm equivalent on a 4032-pixel frame. That makes a focal length of about 6,100 pixels.',5.),('This number turns pixels into millimetres. The lighter is 47.6 mm wide and fills 1,072 pixels, so the camera was about 271 mm away.',7.6),('The gold bands are circles, but a photo shows them as ellipses. Their exact shape reveals the camera: distance, height and tilt.',8.4),('Solved for five photos at once, the edges of the gold band typically match to within about two pixels.',5.)],cameras),
 Chapter(4,'Orthographic views',[('With the camera known, every pixel can be put back on the surface it shows and viewed from straight ahead. Curved edges become straight.',7.),('With a millimetre grid on top, the photo reads like a technical drawing.',4.4),('The check at the end: outlines of the finished model, in white, on the same view.',5.)],ortho),
 Chapter(5,'Taking the malachite off the lighter',[('The body is a cylinder, so the photo can be unrolled like a paper label.',4.8),('Five photos give five strips. Where they overlap the pattern must agree, and that fixes the angle of each strip.',6.6),('Reflections and shading change slowly, the pattern changes quickly. Fitting the slow part and dividing it out leaves only the paint.',7.),('Grain is smoothed along the direction of the bands, never across them, so the edges stay sharp. A chip in the glaze is bridged the same way.',7.),('Then every grey value is replaced by the pigment colour measured in the photos.',4.5),('The result contains no light or shadow, so Blender can add its own.',4.8)],malachite),
 Chapter(6,'Relief: height maps and normal maps',[('Raised and engraved details are traced over the photo as curves, each with its own width in millimetres.',7.2),('Height map: brightness is height. The distance to the traced curve gives a softly rounded profile.',5.4),('Normal map: the slope of the height map, stored as colour. Red leans left or right, green up or down.',5.4),('The monogram and the gold band became real geometry. The small PENGUIN and JAPAN plates get their relief from the map.',6.4)],relief)]
