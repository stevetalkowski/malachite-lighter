"""chapters_c.py - making-of chapters 14 to 18: model and fire for Vision Pro, how the work went back and forth, time, end"""
from mo import *
from chapters_a import pill, PH
from chapters_b import stat, fillpic, VW, VH, CX, OLD, SECOND, clock
V2=SRC+'/vp2'; FW=X1-X0; WARN=(214,112,72)
def pic(n,size=None,crop=None): return load(f'{V2}/{n}.png',size,crop)
# ------------------------------------------------------------------ 14 the model for Vision Pro
MAPS=(('color','Color'),('ao','Shading'),('rough','Roughness'),('metal','Metal'),('normal','Relief'))
FAULTS=(('collar','Collar missing','Faces turned outward'),('band','Gold band missing','Faces turned outward'),('streaks','Streaks in the metal','Texture laid out evenly'))
def vpmodel(f,t,B):
    if t<B[3]+.3:                                                       # film mesh, light mesh, materials: one camera path
        o=1-ss(B[3]-.1,B[3]+.3,t); i=int(t*FPS); a,b=B[1]-.35,B[2]-.35; W1,W2=ss(a,a+.9,t),ss(b,b+.9,t); im=None; P=lambda n: frame_file(f'{V2}/orbit_{n}',i,(VW,VH))
        if W1<1: im=P('film').copy()
        if W1>0 and W2<1: c=P('light'); im=c.copy() if im is None else im; W1<1 and im.paste(c.crop((0,0,int(VW*W1),VH)),(0,0))
        if W2>0: c=P('full'); im=c.copy() if im is None else im; W2<1 and im.paste(c.crop((0,0,int(VW*W2),VH)),(0,0))
        f.pic(im,X0,Y0,o); [f.rect(X0+VW*w-1,Y0,X0+VW*w+2,Y1,GOLD) for w in (W1,W2) if 0<w<1]
        k=1-ss(b-.1,b+.4,t); y=Y0+6; y=stat(f,y,'824,000','triangles in the film model',ss(.3,.9,t)*k); y=stat(f,y,'90','pictures per second in the headset',ss(2.6,3.2,t)*k); y=stat(f,y,'185,000','triangles in the new model',ss(B[1]+.5,B[1]+1.1,t)*k); stat(f,y,'0.02 mm','average change of the outline',ss(B[1]+3.,B[1]+3.6,t)*k)
        for j,(n,l) in enumerate(MAPS): k=ss(B[2]+.6+j*.45,B[2]+1.1+j*.45,t)*o; f.pic(pic('still/map_'+n,(138,138)),CX,Y0+j*159,k); f.text(l,CX+156,Y0+j*159+50,'demi',26,INK,k)
    if B[3]<=t<B[4]+.3:                                                 # faults and fixes, same camera
        o=1-ss(B[4]-.1,B[4]+.3,t)
        for j,(n,bad,good) in enumerate(FAULTS):
            x=X0+j*581; a=ss(B[3]+.2+j*.55,B[3]+.7+j*.55,t)*o; g=ss(B[3]+3.4+j*.75,B[3]+4.+j*.75,t)*o
            f.text(bad,x+2,Y0-6,'demi',26,WARN,a); f.pic(pic(f'still/{n}_0'),x,Y0+34,a); f.text(good,x+2,Y0+34+352+1,'demi',26,GOLD,g); f.pic(pic(f'still/{n}_1'),x,Y0+34+352+40,g)
    if B[4]<=t<B[5]+.3:                                                 # right on the Mac, black in the headset
        o=1-ss(B[5]-.1,B[5]+.3,t); a=ss(B[4],B[4]+.4,t)*o; b=ss(B[4]+1.7,B[4]+2.1,t)*o; f.pic(pic('mac_packed/0000',(856,774)),X0,Y0,a); f.pic(pic('still/sim_black'),X0+872,Y0,b); pill(f,'On the Mac',X0+18,Y1-60,a,24,INK,'l'); pill(f,'Same file, Vision Pro simulator',X0+890,Y1-60,b,24,INK,'l')
    if B[5]<=t<B[6]+.3:                                                 # eight copies, one setting changed on each
        o=1-ss(B[6]-.1,B[6]+.3,t); a=ss(B[5],B[5]+.4,t)*o; f.pic(pic('still/bodies'),X0,Y0,a); k,q=ss(B[5]+3.6,B[5]+4.1,t)*o,ss(B[5]+6.6,B[5]+7.1,t)*o; x=X0+1032+36
        [f.frame(X0+c[0],Y0+c[1],X0+c[2],Y0+c[3],col,4,z) for c,col,z in (((20,200,227,432),WARN,k),((20,502,227,750),WARN,k),((280,502,1012,750),GREEN,q))]
        f.text('Three maps in one picture',x,Y0-4,'demi',27,WARN,k); f.pic(pic('still/body_packed'),x,Y0+42,k); [f.text(l,x+320,Y0+66+j*52,'med',25,c,k) for j,(l,c) in enumerate((('red: shading',(236,130,120)),('green: roughness',(130,214,140)),('blue: metal',(140,170,246))))]; f.text('The viewer mixes them up.',x+320,Y0+66+3*52+20,'reg',24,INK,k)
        f.text('One gray picture for each',x,Y0+404,'demi',27,GREEN,q); [(f.pic(pic('still/body_'+n),x+j*224,Y0+450,q),f.text(l,x+j*224+2,Y0+666,'med',24,INK,q)) for j,(n,l) in enumerate((('ao','shading'),('rough','roughness'),('metal','metal')))]
    if t>=B[6]:                                                         # fixed, and within the memory the viewer allows
        a=ss(B[6],B[6]+.4,t); f.pic(pic('still/sim_right'),X0,Y0,a); pill(f,'Vision Pro simulator',X0+18,Y1-60,a,24,INK,'l'); x=X0+900; s=828/330; y=Y0+150; f.text('Memory for the pictures',x,y,'demi',30,INK,a); y+=74
        for j,(l,v) in enumerate((('First build',313),('Final',146))):
            g=ss(B[6]+.5+j*.7,B[6]+1.5+j*.7,t); f.text(l,x,y,'med',25,INK,a); f.rect(x,y+40,x+max(2,min(v*g,150)*s),y+92,GOLD if j else (150,140,124),a); v*g>150 and f.rect(x+150*s,y+40,x+v*s*g,y+92,WARN,a); (f.text(f'{v} MB',x+v*s*g+18,y+44,'demi',30,INK,ss(B[6]+1.2+j*.7,B[6]+1.6+j*.7,t)) if j else f.text(f'{v} MB',x+v*s-16,y+44,'demi',30,(28,18,14),ss(B[6]+1.2,B[6]+1.6,t),'r')); y+=150
        k=ss(B[6]+.3,B[6]+.9,t); f.rect(x+150*s-1,Y0+222,x+150*s+1,y-10,INK,k); f.text('The viewer allows 150 MB',x+150*s+16,y-44,'med',25,INK,k)
# ------------------------------------------------------------------ 15 the fire for Vision Pro
@lru_cache(1)
def fire_():
    D=json.load(open(V2+'/fire.json')); D['sway']=np.array(D['sway']); D['y']=np.array(D['y']); D['r']=np.array(D['r']); D['tab']=np.load(V2+'/shells.npy'); return D
def burn(t,a=26,n=100,x=18,v=30.):                                      # endless burning: position in the clip, a second one to fade over from, its weight
    p=n-x; k=(t*v)%p; return a+k,(a+p+k if k<x else a+k),1-k/x if k<x else 0.
def swayat(i): S=fire_()['sway']; q=min(max((i/60-.07)*24,0),len(S)-1.001); j=int(q); return S[j]*(1-q+j)+S[j+1]*(q-j)
PX=21.; FOOT=627                                                        # picture points per mm, height of the flame's foot in the panel
def shellpic(sw,n,wide=1.,lines=True,w=560,h=710):                      # the outer n of the 20 shells, each with the colour it adds up to
    D=fire_(); yy=(FOOT-30-np.arange(h))/PX; c=w/2+np.interp(yy,D['y'],sw)*PX*(1+(wide-1)*.3); r=np.interp(yy,D['y'],D['r'],0,0)*PX*wide; v=np.abs(np.arange(w)[None]-c[:,None])/np.maximum(r,1e-3)[:,None]*20-.5; k=np.maximum(np.clip(np.ceil(v),0,20),20-n).astype(int); row=np.clip((yy-D['y'][0])/(D['y'][-1]-D['y'][0])*255,0,255).astype(int)
    ok=(r>.6)&(yy>D['y'][0])&(yy<D['y'][-1]); al=np.clip((19.-v)*r[:,None]/20+.5,0,1)*ok[:,None]; col=D['tab'][row[:,None].repeat(w,1),np.minimum(k,19)]                                        # soft outer edge
    if lines: j=np.clip(np.round(v),20-n,19); s=r[:,None]/20; e=np.clip(1.15-np.abs(v-j)*s,0,1)*np.clip((s-2.2)/3,0,1)*.8; col=col*(1-e[...,None])+e[...,None]*np.where(col.mean(-1,keepdims=True)<95,col*1.9+26,col*.52)
    im=np.array(BG,float)*(1-al[...,None])+col*al[...,None]; return Image.fromarray(im.clip(0,255).astype(np.uint8))
HEAT=((0,(.16,.02,0)),(.10,(.50,.10,.004)),(.30,(.93,.40,.045)),(.52,(1,.66,.18)),(.74,(1,.86,.50)),(.98,(1,.97,.90)),(1.7,(1,1,.97)))
@lru_cache(8)
def sparkpic(k,w=236,h=214,s=4.9,c=(-10.6,74.)):                       # one of the seven spark meshes, drawn triangle by triangle
    K=3; im=Image.new('RGB',(w*K,h*K),(12,10,9)); d=ImageDraw.Draw(im)
    for q in sorted(fire_()['sparks'][k],key=lambda q:q[-1]): col=tuple(int(255*np.interp(q[-1],[a for a,_ in HEAT],[b[j] for _,b in HEAT])) for j in range(3)); d.polygon([((x-c[0])*s*K+w*K/2,h*K/2-(z-c[1])*s*K) for x,z in q[:-1]],fill=col,outline=col)
    im=im.resize((w,h),Image.LANCZOS); g=np.asarray(im,float)+.7*np.asarray(im.filter(ImageFilter.GaussianBlur(5)),float); return Image.fromarray(g.clip(0,255).astype(np.uint8))
def ring(f,t,t0,x,y,word='pinch'):
    k=(t-t0)/.75
    if 0<k<1: v=Vec(x-90,y-90,180,180); v.line([(x+(14+52*k)*math.cos(a),y+(14+52*k)*math.sin(a)) for a in np.linspace(0,2*np.pi,61)],INK,5*(1-k)+1,1-k); v.dot(x,y,9*(1-k)+3,GOLD,1-k); v.put(f)
    pill(f,word,x+86,y-22,io(t,t0-.15,t0+1.5,.2),26,INK,'l')
def vpfire(f,t,B):
    if t<B[1]+.3:                                                       # three flames side by side
        o=1-ss(B[1]-.1,B[1]+.3,t); f.pic(frame_file(SRC+'/vp',min(191,int(t*FPS)),(FW,VH)),X0,Y0,o); [f.text(l,X0+28,Y0+22+k*38,'med',24,INK,o*ss(.5+k*.3,1.+k*.3,t),shadow=True) for k,l in enumerate(('left: pictures on cards','middle: 3D body with its own shader','right: nested glowing shells'))]
    if B[1]<=t<B[2]+.3:                                                 # nested shells, joints, result: all three move together
        o=1-ss(B[2]-.1,B[2]+.3,t); s=t-B[1]; a,b,w=burn(s); sw=swayat(a)*(1-w)+swayat(b)*w; n=int(min(max((s-.5)*7,0),20)); D=fire_(); y0=Y0+30
        n=max(n,1); f.text(f'{n} shell{"s" if n>1 else ""}, one inside the other',X0,Y0-6,'demi',27,INK,ss(.1,.6,s)*o); f.pic(shellpic(sw,n,3.1),X0,y0,ss(.1,.6,s)*o); f.text('drawn 3 times wider',X0+280,Y0+FOOT+52,'med',23,DIM,ss(.6,1.1,s)*o,'c')
        k=ss(3.6,4.2,s)*o; x=X0+584; f.text('9 hidden joints bend them',x,Y0-6,'demi',27,INK,k)
        if k>0:
            f.pic(Image.blend(Image.new('RGB',(560,710),BG),shellpic(sw,20,1.,False),.26),x,y0,k); v=Vec(x,y0,560,710); J=[(x+280+np.interp(h,D['y'],sw)*PX,Y0+FOOT-h*PX) for h in np.linspace(D['y'][0],D['y'][-1],9)]; m=int(min(max((s-3.8)*7,1),9)); v.line(J[:m],GOLD,3.4); [v.dot(*p,8.5,GOLD) for p in J[:m]]; [v.dot(*p,4.2,BG) for p in J[:m]]; v.put(f,k)
        k=ss(6.2,6.8,s)*o; x=X0+1168
        if k>0: im=frame_file(V2+'/flame',int(a),(560,710)); im=mix(im,frame_file(V2+'/flame',int(b),(560,710)),w,int(t*FPS)) if w>.01 else im; f.text('In Apple’s 3D engine',x,Y0-6,'demi',27,GOLD,k); f.pic(im,x,y0,k)
    if B[2]<=t<B[3]+.3:                                                 # seven sparks, each for 1/24 s
        o=ss(B[2],B[2]+.4,t)*(1-ss(B[3]-.1,B[3]+.3,t)); s=max(t-B[2]-.7,0)%3.6; i=3+s*7.5; k=int((i-5.5)//2.5) if i>=5.5 else -1; f.pic(frame_file(V2+'/fire',int(i),(FW,510)),X0,Y0+264,o); pill(f,'10 times slower',X1-24-font('demi',24).getlength('10 times slower')-28,Y1-62,.9*o,24,INK,'l')
        for j in range(7): x=X0+j*(236+12.67); f.pic(sparkpic(j),x,Y0,o*(1. if j==k else .45)); f.frame(x,Y0,x+236,Y0+214,GOLD if j==k else LINE,4 if j==k else 2,o); f.text(f'{j/24:.2f} s',x+4,Y0+220,'med',23,INK if j==k else DIM,o)
    if B[3]<=t<B[4]+.3:                                                 # the light of the flame as a glowing skin
        o=ss(B[3],B[3]+.4,t)*(1-ss(B[4]-.1,B[4]+.3,t)); i=int((t-B[3])*32)%160; [(f.text(l,X0+j*872+2,Y0+26,'demi',28,c,o),f.pic(frame_file(V2+'/'+n,i,(856,640)),X0+j*872,Y0+76,o)) for j,(n,l,c) in enumerate((('light_off','Flame only',DIM),('light_on','With the glowing skin',GOLD)))]
    if B[4]<=t<B[5]+.3:                                                 # look and pinch
        o=ss(B[4],B[4]+.4,t)*(1-ss(B[5]-.1,B[5]+.3,t)); s=t-B[4]; f.pic(frame_file(V2+'/pinch',1+int(s*FPS),(FW,VH)),X0,Y0,o); pill(f,'Vision Pro simulator, enlarged 4 times',X0+18,Y1-60,o*ss(.4,.9,s),24,INK,'l'); [ring(f,s,q,X0+864,Y0+505) for q in (.84,5.02) if s<B[5]-B[4]-.1]
    if t>=B[5]: s=t-B[5]; a=ss(0,.4,s); f.pic(frame_file(V2+'/both',1+int(s*FPS),(FW,VH)),X0,Y0,a); pill(f,'The set, 13.2 MB, here 4 times its size',X0+1180,Y0+250,a*ss(.5,1.,s),25,INK,'l'); pill(f,'The lighter alone, 12.2 MB, real size',X0+1150,Y0+640,a*ss(1.3,1.8,s),25,INK,'l')
# ------------------------------------------------------------------ 16 more than one prompt
QUOTES=(('“make the button press on the mechanism much quicker”','2.17 s','0.125 s'),('“the spark needs to be instantaneous with the flame starting simultaneously”','1.5 s apart','same frame'),('“they are much more contained”','130 mm','23 mm'),('“a finger pinch will activate the animation”','film only','one pinch, one strike'))
TIPS=(('Bring references: photos, movies, real sizes.','tip_ref'),('Say what is wrong and how it should feel.','tip_direct'),('Ask for proof: measure, compare, test.','tip_proof'),('Change one thing at a time.','tip_one'),('Then go around again.','tip_again'))
TURNS=('turn_0','turn_1','turn_2','turn_3','turn_4')
@lru_cache(None)
def halves(s,kind,size,w):                                              # one line if it fits, otherwise two of similar length
    F=font(kind,size); q=s.split(' '); return (s,) if F.getlength(s)<=w else min(((' '.join(q[:i]),' '.join(q[i:])) for i in range(1,len(q))),key=lambda p: max(F.getlength(p[0]),F.getlength(p[1])))
def craft(f,t,B):
    if t<B[1]+.3:                                                       # where one prompt got to
        o=1-ss(B[1]-.1,B[1]+.3,t); f.pic(fillpic(OLD,855+int(t*FPS)),X0,Y0,o); y=Y0+6
        for j,(a,b) in enumerate((('2.2 s','for one press of the lever'),('1.5 s','from the sparks to the flame'),('130 mm','flight of the sparks'))): y=stat(f,y,a,b,ss(1.6+j*.8,2.2+j*.8,t)*o)
    if B[1]<=t<B[2]+.3:                                                 # references
        o=1-ss(B[2]-.1,B[2]+.3,t); s=t-B[1]; cw,ch,g=106,146,8
        for i,n in enumerate(PH):
            a=ss(.1+i*.03,.4+i*.03,s)*o
            if a>0: f.pic(thumb(n,(cw,ch)),X0+(i%10)*(cw+7.7),Y0+(i//10)*(ch+g+3),a)
        a=ss(1.9,2.5,s)*o; f.text('Spark reference movie',X0+1168,Y0+48,'demi',27,INK,a); f.pic(frame_file(SRC+'/reference',int(max(s-1.9,0)/.22)%8,(560,560)),X0+1168,Y0+96,a)
    if B[2]<=t<B[3]+.3:                                                 # words become numbers
        o=1-ss(B[3]-.1,B[3]+.3,t); s=t-B[2]; k=ss(.1,.6,s)*o; f.text('Direction',X0,Y0-4,'demi',26,GOLD,k); f.text('Before',X0+1010,Y0-4,'demi',26,DIM,k); f.text('After',X0+1330,Y0-4,'demi',26,GREEN,k); f.rect(X0,Y0+44,X1,Y0+46,LINE,k)
        for j,(q,b,c) in enumerate(QUOTES):
            y=Y0+82+j*178; L=halves(q,'italic',42,900); p=.5+j*2.5; a=ss(p,p+.5,s)*o; [f.text(l,X0,y+n*54+(27 if len(L)==1 else 0),'italic',42,INK,a) for n,l in enumerate(L)]; m=ss(p+1.,p+1.5,s)*o; f.text(b,X0+1010,y+32,'med',34,DIM,m); [f.text(l,X0+1330,y+32+n*42-(21 if len(wrap(c,'demi',36,380))>1 else 0),'demi',36,INK,ss(p+1.4,p+1.9,s)*o) for n,l in enumerate(wrap(c,'demi',36,380))]; j<3 and f.rect(X0,y+146,X1,y+147,LINE,a)
    if B[3]<=t<B[4]+.3:                                                 # the wall of tests, in the order they were made
        o=1-ss(B[4]-.1,B[4]+.3,t); s=t-B[3]; N=88; q=min(max((s-.2)/3.6,0),1); n=int(N*q**1.25)
        for i in range(n): a=ss(0,.35,s-(.2+3.6*(i/N)**.8)); f.pic(pic(f'wall/{i:03d}'),X0+(i%11)*157.8,Y0+(i//11)*97.7,a*o)
    if B[4]<=t<B[5]+.3:                                                 # what to take along
        o=1-ss(B[5]-.1,B[5]+.3,t); s=t-B[4]
        for j,(l,n) in enumerate(TIPS): a=ss(.3+j*1.9,.9+j*1.9,s)*o; y=Y0+j*157; f.pic(pic('still/'+n,(250,141)),X0,y,a); f.text(str(j+1),X0+296,y+38,'med',44,GOLD,a); f.text(l,X0+366,y+36,'title',50,INK,a)
    if t>=B[5]:                                                         # around and around: people on the left, the AI on the right
        s=t-B[5]; a=ss(0,.5,s); cx,cy,rx,ry=960,Y0+387,470,322; v=Vec(cx-500,Y0,1000,VH); P=lambda q: (cx+rx*math.sin(q),cy-ry*math.cos(q)); u=ss(.3,1.5,s); v.line([P(q) for q in np.linspace(0,np.pi*u,70)],GREEN,3.2); v.line([P(q) for q in np.linspace(np.pi,np.pi+np.pi*u,70)],GOLD,3.2)
        w=max(s-.6,0)/1.9; q=(w%1)*2*np.pi; [v.dot(*P(q-j*.045),11-j*1.1,GREEN if (q-j*.045)%(2*np.pi)<np.pi else GOLD,1-j*.1) for j in range(9)]; v.put(f,a); m=min(int(w),len(TURNS)-1); f.pic(pic('still/'+TURNS[m],(560,420)),cx-280,cy-210,a); z=ss(0,.18,w%1)
        if m>0 and z<1 and w<len(TURNS): f.pic(pic('still/'+TURNS[m-1],(560,420)),cx-280,cy-210,a*(1-z))
        for x,al,h,c,L in ((X0+300,'r','You',GOLD,('bring references','give direction','decide')),(X1-300,'l','AI',GREEN,('builds','measures and tests','shows the result'))): k=ss(.5,1.1,s); f.text(h,x,cy-126,'title',64,c,k,al); [f.text(l,x,cy-26+n*46,'med',28,INK,ss(.8+n*.3,1.3+n*.3,s),al) for n,l in enumerate(L)]
@lru_cache(60)
def thumb(n,size): return ImageOps.fit(load(f'prep/th_{n}.jpg'),size,Image.LANCZOS)
# ------------------------------------------------------------------ 18 end: the whole strike, and the picture fades while it still moves
STRIKE=(989-951)/FPS
def end(f,t,B):
    k=1-ss(4.25,5.85,t); f.im=Image.new('RGB',(W,H))
    if k>0: f.pic(frame_file(FILM,951+int(t*FPS),(W,H)),0,0,k)
    x=1300; o=1-ss(6.7,7.5,t); f.text('Christian Dior',x,404,'title',60,INK,ss(1.7,2.7,t)*o); f.text('Gaudron Malachite',x,474,'title',60,INK,ss(1.95,2.95,t)*o); f.text('Rebuilt in Blender 5.3 from 47 photos',x+2,566,'reg',27,INK,ss(2.4,3.4,t)*o)
C=[Chapter(14,'For Vision Pro: the model',[('A film picture may take seconds to render. A headset needs about 90 every second. This is the film model: 824,000 triangles.',7.8),('The AI, Claude, rebuilt every part with fewer faces. The outline changed by 0.02 mm on average.',6.5),('The film’s materials are formulas. The AI baked them into plain pictures the headset can show: color, shading, roughness, metal and relief.',8.6),('First look in Apple’s 3D engine: the collar was gone, a gold band was missing, the metal had streaks. Each fault was traced to its cause and fixed.',9.),('Then Apple’s Vision Pro simulator. The file that looked right on the Mac now had black china.',6.6),('The first guess was wrong. So the AI built eight copies with one setting changed on each. Three maps packed into one picture went black or dark. Separate gray maps stayed right.',10.6),('That fixed it. The pictures were also cut down to the memory the headset’s viewer allows.',6.4)],vpmodel),
 Chapter(15,'For Vision Pro: the fire',[('The viewer plays no glowing volumes. So the AI tested three other flames. Cards fade when you walk around them; 3D shapes hold.',7.95),('The choice: 20 glowing shells, one inside the other. Together they add up to the film’s flame, and hidden joints bend them so that it flickers.',10.4),('The sparks: seven small meshes taken from the film. Each one shows for 1/24 of a second, then the next takes over.',7.6),('The flame also has to light the metal. Its glow is a thin skin, 0.05 mm above the surface.',6.4),('The direction was: “a finger pinch will activate the animation.” So now you look at the lighter, pinch, and it strikes.',7.9),('Two files came out of it, the set and the lighter alone. They open on Vision Pro and on iPhone.',6.9)],vpfire),
 Chapter(16,'More than one prompt',[('One prompt gave a good start. But the lever was slow, the flame late, and the sparks flew too far.',6.2),('What helped were references: 47 photos for shape and material, then a short movie of real sparks to copy their shape.',7.4),('And direction: what is wrong, and how it should feel. The AI turns the words into numbers, changes the model and shows the result.',12.4),('And many rounds: build, render, compare, fix, repeat. More than 400 pictures were checked along the way.',7.2),('What you can use in your own projects.',11.6),('The AI builds, measures and tests, again and again. The references, the eye and the final word are yours.',10.4)],craft),
 Chapter(17,'Time',[('Measured on a MacBook Pro with M3 Max. Details are in the time sheet.',8.)],clock),
 Chapter(18,'',[('',8.)],end,.5,0)]
