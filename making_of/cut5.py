"""cut5.py - the making-of in five minutes. Every chapter is a list of captions and a list of scenes; most scenes play a part of the long version (chapters_a, _b, _c), some have their own timing."""
from mo import *
import chapters_a as A, chapters_b as M, chapters_c as V
LONG=A.C+M.C+V.C; FW=X1-X0
def long(i,a,b,B=None):                                                 # part a..b of a long chapter, played in the time the scene has; a, b = (beat, seconds after it)
    c=LONG[i]; g=lambda q: c.B[q[0]]+q[1]; return lambda f,s,d: c.draw(f,g(a)+s*(g(b)-g(a))/d,c.B)
def timed(draw,B): return lambda f,s,d: draw(f,s,B)                     # normal speed with new beats
import json
class Short(Chapter):
    def __init__(s,no,title,caps,scenes,fin=.4,fout=.4):
        s.no,s.title,s.fin,s.fout=no,title,fin,fout; s.scenes=scenes; s.caps=[]; b=0.
        for i,(c,d) in enumerate(caps): s.caps.append((b+(.3 if i==0 else 0),b+d,c)); b+=d
        s.dur=round(b*FPS)/FPS; w=sum(q[0] for q in scenes); s.B=[0,s.dur]; assert abs(w-b)<.03,(title,'captions',round(b,2),'scenes',round(w,2)); s.draw=s.play
        for c,d in caps: d<len(c)/CPS+.6 and print(f'too short to read: {title}: {d:.1f} s for {len(c)} letters')
    def play(s,f,t,_):
        b=0.
        for j,(d,fn,*x) in enumerate(s.scenes):
            if t<b+d-1e-6 or j==len(s.scenes)-1:
                fn(f,t-b,d)
                if x and j and t-b<x[0]: p=s.scenes[j-1]; g=Frame(k=f.k+3); p[1](g,p[0]-1/FPS,p[0]); f.im=mix(g.im,f.im,ss(0,x[0],t-b+.02),f.k+9)      # dissolve from the last picture before
                return
            b+=d
# ------------------------------------------------------------------ 8 mechanism, own timing
def mech(f,t,d):
    i=0 if t<2.8 else min(int((t-2.8)*48),138) if t<8.4 else min(138+int((t-8.4)*FPS),200) if t<11.6 else min(200+int((t-11.6)*FPS),287); f.pic(M.fillpic(SRC+'/mech',i),X0,Y0)
    if t<2.85: M.labels(f,0,{'Thumb lever':'Thumb lever','Rack exploded':'Racks','Pinion':'Pinions','Flint wheel':'Flint wheel','Flint':'Flint','Snuffer cap':'Snuffer cap','Burner':'Burner','Return spring post':'Return post','Flame regulator':'Flame regulator'},.3,t,2.8)
    if 5.7<t<8.5: M.labels(f,138,{'Thumb lever':'Thumb lever','Rack':'Rack','Pinion':'Pinion','Snuffer cap':'Snuffer cap','Flame regulator':'Flame regulator','Return spring post':'Return post'},5.8,t,8.4)
    y=Y0+6; y=M.stat(f,y,'29','parts make up the mechanism on top',ss(.4,1.,t)); y=M.stat(f,y,'5.3 mm','travel of the thumb lever',ss(8.4,9.,t)); M.stat(f,y,'92°','opening angle of the snuffer arm',ss(9.1,9.7,t))
# ------------------------------------------------------------------ 14 black china: before and after
def fixed(f,s,d):
    a,b=ss(0,.4,s),ss(.5,1.,s); f.pic(V.pic('still/sim_black'),X0,Y0,a); f.pic(V.pic('still/sim_right'),X0+872,Y0,b); V.pill(f,'Three maps in one picture',X0+18,Y1-60,a,24,INK,'l'); V.pill(f,'One gray picture for each',X0+890,Y1-60,b,24,INK,'l')
# ------------------------------------------------------------------ 15 the pinch: first the simulator, then two recordings from a real Apple Vision Pro (cut by headset.py)
HEAD=SRC+'/headset'
def head(shot,f,s): n=len(os.listdir(f'{HEAD}/{shot}')); f.pic(frame_file(f'{HEAD}/{shot}',min(int(s*FPS+1e-6),n-1),(FW,774)),X0,Y0)
def same(f,s,d):                                                         # real lighter between the two models
    head('same',f,s); J=json.load(open(HEAD+'/same.json')); q=J[min(int(s*FPS+1e-6),len(J)-1)]; a=ss(.35,.8,s)
    for m,l,c in (('left','Model',GREEN),('real','Real',GOLD),('right','Model',GREEN)): f.text(l,X0+q[m][0],Y0+q[m][1]+8,'demi',28,c,a,'c')
    V.pill(f,'Recorded in Apple Vision Pro',X0+18,Y1-60,ss(.2,.6,s),24,INK,'l')
def close(f,s,d): head('close',f,s); V.pill(f,'Recorded in Apple Vision Pro',X0+18,Y1-60,1,24,INK,'l')
# ------------------------------------------------------------------ 17 what we learned: direction, rounds, decision
QUOTES=tuple(V.QUOTES)+(('“if we can get it to 5 minutes, that would be great”','8:14','5:00'),)
TIPS=(('Bring references: photos, movies, real sizes.','tip_ref'),('Direct: say what is wrong and how it should feel.','tip_direct'),('Ask for proof: measure, compare, test.','tip_proof'),('Go around again, one change at a time.','tip_one'),('Make the final decision yourself.',''))
def direction(f,s,d):
    k=ss(.1,.6,s); f.text('My direction',X0,Y0-4,'demi',26,GOLD,k); f.text('Before',X0+1010,Y0-4,'demi',26,DIM,k); f.text('After',X0+1330,Y0-4,'demi',26,GREEN,k); f.rect(X0,Y0+44,X1,Y0+46,LINE,k)
    for j,(q,b,c) in enumerate(QUOTES):
        y=Y0+64+j*145; Q=V.halves(q,'italic',38,900); p=.4+j*2.15; a=ss(p,p+.5,s); [f.text(l,X0,y+n*49+(24 if len(Q)==1 else 0),'italic',38,INK,a) for n,l in enumerate(Q)]; f.text(b,X0+1010,y+26,'med',33,DIM,ss(p+.8,p+1.3,s)); C=wrap(c,'demi',35,440); [f.text(l,X0+1330,y+26+n*40-(20 if len(C)>1 else 0),'demi',35,INK,ss(p+1.1,p+1.6,s)) for n,l in enumerate(C)]; j<len(QUOTES)-1 and f.rect(X0,y+121,X1,y+122,LINE,a)
def lessons(f,s,d):
    for j,(l,n) in enumerate(TIPS): a=ss(.2+j*1.9,.8+j*1.9,s); y=Y0+j*157; f.pic(V.pic('still/'+n,(250,141)) if n else frame_file(FILM,906,(250,141),(540,150,1380,624)),X0,y,a); f.text(str(j+1),X0+296,y+38,'med',44,GOLD,a); f.text(l,X0+366,y+36,'title',50,INK,a)
TURN,N=1.7,5
def rounds(f,s,d):                                                      # round after round, until the decision
    a=ss(0,.5,s); cx,cy,rx,ry=960,Y0+387,440,322; v=Vec(cx-500,Y0,1000,VH_:=774); P=lambda q: (cx+rx*math.sin(q),cy-ry*math.cos(q)); u=ss(.3,1.5,s); v.line([P(q) for q in np.linspace(0,np.pi*u,70)],GREEN,3.2); v.line([P(q) for q in np.linspace(np.pi,np.pi+np.pi*u,70)],GOLD,3.2)
    w=max(s-.6,0)/TURN; e=ss(N,N+.35,w); q=(w%1)*2*np.pi if w<N else 0.; [v.dot(*P(q-j*.045*(1-e)),11-j*1.1,GREEN if 0<(q-j*.045)%(2*np.pi)<np.pi else GOLD,1-j*.1) for j in range(9)]; v.put(f,a); m=min(int(w),N-1); f.pic(V.pic('still/'+V.TURNS[m],(560,420)),cx-280,cy-210,a); z=ss(0,.18,w%1) if w<N else 1.
    if 0<m and z<1: f.pic(V.pic('still/'+V.TURNS[m-1],(560,420)),cx-280,cy-210,a*(1-z))
    if e>0: f.rect(cx-280,cy+118,cx+280,cy+210,(14,12,10),.80*e); f.frame(cx-284,cy-214,cx+284,cy+214,GOLD,4,e); f.text('“Approved, build it”',cx,cy+134,'italic',44,GOLD,e,'c')
    for x,al,h,c,L in ((X0+345,'r','I direct',GOLD,('bring references','say what is wrong','make the final decision')),(X1-345,'l','Claude builds',GREEN,('measures and tests','shows the result','goes around again'))): k=ss(.5,1.1,s); f.text(h,x,cy-120,'title',54,c,k,al); [f.text(l,x,cy-26+n*46,'med',28,INK,ss(.8+n*.3,1.3+n*.3,s),al) for n,l in enumerate(L)]
# ------------------------------------------------------------------ 18 end
def end(f,s,d):
    k=1-ss(4.25,5.85,s); f.im=Image.new('RGB',(W,H)); o=1-ss(6.7,7.5,s)
    if k>0: f.pic(aside(frame_file(FILM,951+int(s*FPS),(W,H))),0,0,k)
    for t,y,kind,size,col,a in (('Christian Dior',392,'title',60,INK,1.7),('Gaudron Malachite',462,'title',60,INK,1.95),('Rebuilt in Blender 5.3 from 47 photos',560,'reg',27,INK,2.4),('Directed by Steve Talkowski',608,'reg',27,GOLD,2.8),('Built with Claude 5.6',646,'reg',27,GOLD,2.8),('A learning experiment,',704,'reg',27,INK,3.3),('shared with the community',742,'reg',27,INK,3.3)): rt(f,t,y,kind,size,col,ss(a,a+1,s)*o)
SH,RX=190,1624                                                         # title and end card: the lighter stands SH pixels left of the middle, the text ends at RX. The visible letters end there, not the space around them
def aside(im): o=Image.new('RGB',im.size); o.paste(im.crop((SH,0,W,H)),(0,0)); o.paste(ImageOps.mirror(im.convert('RGB').crop((W-SH,0,W,H))),(W-SH,0)); return o      # the strip that gets free on the right continues the plain backdrop, with its grain
def rt(f,t,y,kind,size,col,a,track=0): f.text(t,RX-glyphs(us(t),kind,size,track).getbbox()[2],y,kind,size,col,a,'l',track)
def title(f,s,d):
    f.pic(aside(frame_file(FILM,951+int(s*FPS),(W,H))),0,0,.78*ss(0,1.2,s))
    for t,y,rise,kind,size,col,a,b,track in (('THE MAKING OF',262,10,'demi',24,GOLD,.5,1.5,8),('Gaudron',304,12,'title',108,INK,.8,1.8,0),('Malachite',416,12,'title',108,INK,1.,2.,0),('How 47 photos became',566,0,'reg',30,INK,1.5,2.5,0),('a working lighter in Blender',608,0,'reg',30,INK,1.5,2.5,0),('A learning experiment',668,0,'reg',30,GOLD,1.9,2.8,0),('by Steve Talkowski',710,0,'reg',30,GOLD,1.9,2.8,0)):
        k=ss(a,b,s); rt(f,t,y-rise*(1-k),kind,size,col,k,track)
S=Short
CUT=[S(0,'',[('',5.)],[(5.,title)],.8,.5),
 S(1,'The photos',[('It starts with my 47 iPhone photos. Eight became measuring photos, the rest show details and moving parts.',7.2)],[(3.4,long(1,(0,0),(0,3.4))),(3.8,long(1,(1,-.1),(1,3.7)))]),
 S(2,'True size',[('Auction listings give the real size: 1 7/8 in wide. The height follows from the photos: 79.3 mm.',7.6)],[(3.6,long(2,(0,0),(0,3.6))),(4.,long(2,(1,0),(1,4.)))]),
 S(3,'Where was the camera?',[('Every photo stores its focal length: about 6,100 pixels here.',4.4),('So a lighter 1,072 pixels wide means the camera was 271 mm away.',4.8),('The gold bands are circles, the photo shows ellipses. Their shape gives height and tilt, for five photos at once.',7.3)],[(4.4,long(3,(0,0),(0,4.6))),(4.8,long(3,(1,0),(1,5.6))),(7.3,long(3,(2,-.6),(2,8.6)))]),
 S(4,'Orthographic views',[('Now every pixel can go back onto the surface and be seen from straight ahead.',5.4),('With a millimeter grid it reads like a technical drawing. The white outline is the finished model.',6.4)],[(5.4,long(4,(0,1.),(1,-.9))),(2.7,long(4,(1,0),(1,2.7))),(3.7,long(4,(2,0),(2,3.7)))]),
 S(5,'Taking the malachite off the lighter',[('The body is a cylinder, so the photo unrolls like a paper label.',4.6),('Five photos give five strips that have to agree.',4.),('Light changes slowly, the pattern quickly. Taking out the slow part leaves only the paint.',6.),('Then the bands are smoothed and get their measured colors.',4.),('The result is pure color, without light or shadow.',3.4)],
  [(4.6,long(5,(0,.6),(1,.1))),(3.,long(5,(1,.1),(1,4.5))),(1.,long(5,(2,-.8),(2,0))),(5.6,long(5,(2,.6),(3,-1.))),(.4,long(5,(3,-.4),(3,0))),(2.5,long(5,(3,0),(3,4.1))),(1.1,long(5,(4,0),(4,1.1))),(.4,long(5,(5,-.45),(5,0))),(3.4,long(5,(5,0),(5,3.4)))]),
 S(6,'Relief: height maps and normal maps',[('Raised details are traced as curves, each with its own width in millimeters.',5.2),('Height map: brightness is height.',3.),('Normal map: the slope of that height, stored as color.',3.9),('Monogram and gold band became real geometry.',3.7)],[(5.2,long(6,(0,.7),(1,0))),(3.,long(6,(1,0),(1,3.))),(3.9,long(6,(2,0),(2,3.9))),(3.7,long(6,(3,0),(3,3.7)))]),
 S(7,'The model',[('Every part is modeled at real size. Gray first, to judge the shapes. Then the real materials.',7.2)],[(7.2,timed(M.model,[0,2.8,5.,7.2]))]),
 S(8,'The spark mechanism',[('The mechanism has 29 parts. Shapes and movement come from my photos of the pressed lever.',6.),('A rack turns a pinion. The arm swings open, and the wheel scrapes the flint.',5.6),('On the way back, the cap closes over the flame.',4.)],[(15.6,mech)]),
 S(9,'Checked against the photos',[('The model is rendered through the same cameras and compared with my photos.',5.4),('This caught mistakes: the J of JAPAN was mirrored.',3.8),('The post under the lever was smooth instead of ribbed.',3.9),('The ashtray was too pale.',2.6)],
  [(2.4,long(9,(0,.7),(0,3.4))),(2.6,long(9,(1,-2.7),(1,-.45))),(.4,long(9,(1,-.4),(1,0))),(3.8,long(9,(1,0),(1,3.6))),(3.9,long(9,(3,.35),(3,4.2)),.35),(2.6,long(9,(5,.35),(5,2.9)),.35)]),
 S(10,'Making sparks',[('Sparks leave the point where wheel and flint touch. Air slows them, gravity bends their paths.',6.4),('Each one is a short streak: the distance it flies while the shutter is open.',5.2),('Heat sets the color, from pale yellow to deep orange.',3.9)],[(15.5,timed(M.sparkview,[0,3.6,6.4,11.6,99,99]))]),
 S(11,'Making fire',[('The flame is an outline, bent by a noise pattern that rises through it.',4.9),('Gold soot inside, a thin blue shell at the base, added up in one material. No simulation.',5.9),('In the film it also lights the metal.',3.8)],[(14.6,timed(M.flame,[0,2.1,4.7,6.4,8.,10.8,14.6]))]),
 S(12,'Light',[('All light comes from one HDRI panorama, my favorite: the small hangar.',4.8),('Turning it moves the bright hangar door, and with it every reflection.',4.8)],[(9.6,timed(M.light,[0,4.6,99,99]))]),
 S(13,'The review',[('My first review: the lever was too slow, and the flame came late. Now it is one snap.',5.6),('The button stays down while the flame burns. On the way back the cap snuffs it.',5.3),('Then I sent a movie of real sparks. The first ones flew too far, the new ones copy the real shape.',6.1)],[(17.,timed(M.review,[0,5.6,10.9,17.]))]),
 S(14,'For Vision Pro: the model',[('For Apple Vision Pro the model had to get lighter: from 824,000 to 185,000 triangles.',5.7),('The materials were baked into plain pictures the headset can show.',4.7),('On the Mac all looked right. In the Vision Pro simulator the china was black.',5.2),('So Claude tested eight copies, one change on each, and found it: three maps were packed into one picture.',6.8),('Separate gray maps fixed it.',3.2)],
  [(10.4,timed(V.vpmodel,[0,2.9,6.,10.8,99,99,99,99])),(5.2,long(14,(4,.35),(4,5.55)),.35),(6.8,long(14,(5,.35),(5,8.9)),.35),(3.2,fixed,.35)]),
 S(15,'For Vision Pro: the fire',[('The headset plays no glowing volumes. So the flame became 20 glowing shells, bent by hidden joints.',6.9),('The sparks are seven small meshes, each shown for 1/24 of a second.',4.6),
    ('I asked for a finger pinch. First in the simulator,',3.6),('then on my Vision Pro. The real lighter stands between the two models.',5.6),('One pinch, one spark, one flame.',3.2)],
   [(6.9,long(15,(1,.32),(1,9.32))),(4.6,long(15,(2,.35),(2,5.15)),.35),(3.6,long(15,(4,.35),(4,3.95)),.35),(5.6,same,.35),(3.2,close,.35)]),
 S(16,'Time',[('Measured on a MacBook Pro with M3 Max.',6.)],[(6.,timed(M.clock,None))]),
 S(17,'What we learned',[('One prompt gave a good start. Then I saw a slow lever, a late flame, and sparks that flew too far.',6.4),('So I brought references: 47 photos for shape and material, then a short movie of real sparks.',6.4),('And I directed: what is wrong, and how it should feel. Claude turned my words into numbers, changed the model and showed me the result.',12.8),('Then another round, and another: build, render, compare, fix. More than 400 pictures were checked on the way.',7.2),('Five things for your own projects.',11.1),('Claude builds and tests. I direct, ask for another round, and make the final decision.',11.55)],
  [(6.4,long(16,(0,0),(0,6.2))),(6.4,long(16,(1,.32),(1,6.72)),.3),(12.8,direction,.3),(7.2,long(16,(3,.32),(3,7.1)),.3),(11.1,lessons,.3),(11.55,rounds,.3)]),
 S(18,'',[('',8.)],[(8.,end)],.5,0)]
if __name__=='__main__':
    t=0.
    for c in CUT: print(f'{c.no:2d} {c.title:38s} {c.dur:5.1f} s   from {int(t//60)}:{t%60:04.1f}'); t+=c.dur
    print(f'{t:.3f} s = {round(t*FPS)} pictures; strike at {t-8+V.STRIKE:.4f} s')
