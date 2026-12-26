"""burst.py - the shape of a flint strike, drawn after the reference movie Spark_Reference/IMG_1057.mov (11 strikes, 24 pictures per second).
What the movie shows, and what is rebuilt here:
  - a white-hot ball of 4 to 6 mm radius, 1 to 2 mm behind the nozzle and 4 to 5 mm above the burner; it is gone after one or two pictures
  - straight spikes in all directions, most of them up and to the left; white, then gold, then red at the tip; 10 to 20 mm from the middle of the ball at most
  - about half of the long spikes burst at their end: into a Y of two or three branches, or into a little star of fine hairs
  - a few loose pieces with a star of their own, then one or two orange embers
Pure numpy, millimetres, lighter coordinates (nozzle at x = -12.5, burner top at z = 69). The result is a list of lines [(points, widths, heat)] and balls [(points, faces)] per picture."""
import math, numpy as np
TOP=69.; NOZZLE=-12.5
STAGES=[                                                                    # picture after the strike | middle of the ball | radius | thorns on the ball | long spikes | reach: middle value, longest | share that bursts | loose pieces | embers | light in watts
    dict(k=1,c=(-8.9,-.2,72.0),r=1.9,thorns=54,spikes=12,reach=(5.0,8.5),burst=.35,loose=0,embers=0,light=.16),
    dict(k=2,c=(-10.9,-.2,73.4),r=4.3,thorns=150,spikes=54,reach=(11.2,19.5),burst=.58,loose=2,embers=0,light=.50),
    dict(k=3,c=(-10.2,-.3,72.2),r=2.7,thorns=90,spikes=30,reach=(9.0,17.5),burst=.62,loose=5,embers=1,light=.20),
    dict(k=4,c=(-7.6,-.9,72.6),r=.55,thorns=16,spikes=6,reach=(2.6,4.4),burst=.30,loose=4,embers=2,light=.025),
    dict(k=5,c=(-7.6,-.9,72.2),r=0.,thorns=0,spikes=0,reach=(0,0),burst=0,loose=1,embers=3,light=.0),
    dict(k=6,c=(-7.6,-.9,72.0),r=0.,thorns=0,spikes=0,reach=(0,0),burst=0,loose=0,embers=2,light=.0),
    dict(k=7,c=(-7.6,-.9,71.8),r=0.,thorns=0,spikes=0,reach=(0,0),burst=0,loose=0,embers=1,light=.0)]
unit=lambda v: v/max(float(np.linalg.norm(v)),1e-9)
def around(r,d,deg): return unit(d+math.tan(math.radians(min(deg,80)))*np.cross(d,unit(r.normal(0,1,3))))      # direction d, turned by deg to a random side
class Burst:
    """hit(o, d, L) tells whether a line from o along d meets metal within L: returns (distance, normal) or None"""
    def __init__(s,seed,width=1.,hit=None): s.r=np.random.default_rng(seed); s.w=width; s.hit=hit or (lambda o,d,L: None); s.lines=[]; s.balls=[]
    def line(s,P,W,H): s.lines.append((np.asarray(P,float),np.maximum(np.asarray(W,float)*s.w,.012),np.asarray(H,float)))
    def hair(s,p,d,L,w,h=.75):                                               # one fine branch: gold at the root, red at the tip
        q=s.hit(p+d*.15,d,L); L=min(L,q[0]) if q else L
        if L>.15: b=around(s.r,d,s.r.uniform(0,7)); m=p+d*L*.5; s.line([p,m,m+b*L*.28,m+b*L*.5],[w,w*.75,w*.45,.012],[h,h*.68,h*.36,.06])
    def star(s,p,d,size,w,n=None):                                           # little star: fine hairs, most of them forward
        for _ in range(n or s.r.integers(4,9)): s.hair(p,unit(s.r.normal(0,1,3)+d*.75),size*s.r.lognormal(0,.45),w*s.r.uniform(.7,1.2),s.r.uniform(.5,.85))
    def fork(s,p,d,size,w):                                                  # Y: two or three strong branches
        for _ in range(s.r.integers(2,4)): s.hair(p,around(s.r,d,s.r.uniform(14,58)),size*s.r.uniform(.7,1.35),w,s.r.uniform(.75,.95))
    def spike(s,o,d,L,w,burst):
        """one long spark: straight, now and then a slight kink with a few hairs, then either a fine tip or a burst"""
        r=s.r; q=s.hit(o+d*.2,d,L); splash=q is not None; L=min(L,q[0]) if q else L
        if L<.8: return
        cuts=np.sort(r.uniform(.42,.82,r.choice([0,1,2],p=[.58,.32,.10]))); P=[o]; W=[w]; H=[1.35]; p=o; u=0.; ww=w; cool=r.uniform(.70,.92)      # cool: heat at the end of the straight part
        for c in cuts:
            p=p+d*L*(c-u); u=c; P.append(p); W.append(ww*1.12); H.append(1.-(1.-cool)*u); s.star(p,d,.55+.05*L,.034,r.integers(2,6)); ww*=.80; d=around(r,d,r.uniform(1.5,6.5))
        kind=r.random(); size=np.clip(.17*L*r.lognormal(0,.30),.7,4.2); rest=L*(1-u); fine=not splash and kind>burst
        if fine: P+=[p+d*rest*.36,p+d*rest*.66,p+d*rest*.87,p+d*rest]; W+=[ww*.90,ww*.58,ww*.30,.012]; H+=[cool,.60,.38,.10]      # ends in a needle: white, gold, red
        else:
            e=p+d*rest; P+=[p+d*rest*.7,e-d*min(.25,rest*.1),e]; W+=[ww*.78,ww*.62,ww*1.05]; H+=[cool,cool*.9,.96]
            if splash: s.star(e-d*.1,unit(q[1]*1.6-d*.2),.9,.045,r.integers(3,7))
            elif kind<burst*.45: s.fork(e,d,size,max(.10,.50*w)); r.random()<.5 and s.star(e,d,size*.45,.036)
            elif kind<burst*.80: s.star(e,d,size*.80,.052,r.integers(5,11))
            else: s.hair(e,around(r,d,r.uniform(2,12)),size*2.1,max(.09,.55*w),.95); s.star(e,d,size*.55,.040,r.integers(3,7))      # goes on as a thin line behind a little star
        s.line(P,W,H)
    def ball(s,c,R):
        n,m=16,28; th=np.linspace(0,math.pi,n); ph=np.arange(m)/m*2*math.pi; D=np.stack([np.outer(np.sin(th),np.cos(ph)),np.outer(np.sin(th),np.sin(ph)),np.outer(np.cos(th),np.ones(m))],-1).reshape(-1,3); k=s.r.normal(0,2.4,(7,3)); a=s.r.uniform(0,6.28,7)
        rr=R*(.80+.085*np.cos(D@k.T+a).sum(1)/1.6); P=c+D*rr[:,None]; P[:,2]=np.maximum(P[:,2],TOP+.05); P[:,0]=np.minimum(P[:,0],-6.35)      # stays on top of the burner and in front of the flint wheel
        s.balls.append((P,[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n-1) for j in range(m)]))
    def stage(s,g):
        r=s.r; c=np.array(g['c'],float); R=g['r']; s.lines=[]; s.balls=[]
        if R>.3: s.ball(c,R)
        lean=np.array([-.46,-.06,.40])                                       # up and towards the nozzle, away from the wheel
        for _ in range(g['thorns']):                                         # thick short thorns: they make the ragged edge of the ball
            d=unit(r.normal(0,.62,3)+lean*.45); L=R*(.55+r.lognormal(-.35,.42)); o=c+d*R*.35; q=s.hit(o,d,L); L=min(L,q[0]) if q else L; w=min(.30+.075*R,.62)*r.uniform(.45,1.)
            if L>.4: s.line([o,o+d*L*.45,o+d*L*.78,o+d*L],[w,w*.80,w*.36,.014],[1.4,1.2,.82,.34])
        for _ in range(g['spikes']):
            d=unit(r.normal(0,.60,3)+lean); L=float(np.clip(g['reach'][0]*r.lognormal(0,.33),R*1.25+.6,g['reach'][1])); w=float(np.clip(r.lognormal(math.log(.165),.40),.085,.36)); s.spike(c+d*R*.30+r.normal(0,.12*R+.05,3),d,L-R*.30,w,g['burst'])
        for _ in range(g['loose']):                                          # pieces that got away: a short streak with a star of its own
            d=unit(r.normal(0,.5,3)+lean*1.25); a=c+d*r.uniform(8.,14.5)
            if s.hit(c,d,16.): continue
            v=around(r,d,r.uniform(0,38)); L=r.uniform(1.4,3.6); w=r.uniform(.09,.17); hot=.92 if g['k']<4 else .62; s.line([a,a+v*L*.3,a+v*L],[.03,w,w*1.1],[.35,hot*.85,hot]); r.random()<.75 and s.star(a+v*L,v,r.uniform(.7,1.7),.042)
        for _ in range(g['embers']): a=np.array([r.uniform(-15.,-7.2),r.uniform(-3.5,2.),r.uniform(69.6,73.5)]); d=unit(r.normal(0,1,3)*[1,.6,.8]+[-.4,0,-.5]); L=r.uniform(.5,1.5); s.line([a,a+d*L*.5,a+d*L],[.03,.13,.11],[.12,.42,.50])
        return s.lines,s.balls
def tubes(lines,balls,sides=5):
    """turns lines and balls into one mesh: points, faces, heat per point"""
    V=[];F=[];H=[]; k=0
    for P,W,h in lines:
        n=len(P); T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]; u=unit(np.cross(T[0],[.31,.95,.07] if abs(T[0][1])<.9 else [1.,0,0]))
        for i in range(n): u=unit(u-T[i]*(u@T[i])); q=np.cross(T[i],u); V+=[P[i]+(u*math.cos(g)+q*math.sin(g))*W[i]*.5 for g in np.arange(sides)*2*math.pi/sides]; H+=[h[i]]*sides
        F+=[(k+i*sides+j,k+i*sides+(j+1)%sides,k+(i+1)*sides+(j+1)%sides,k+(i+1)*sides+j) for i in range(n-1) for j in range(sides)]; F+=[tuple(range(k+sides-1,k-1,-1)),tuple(range(k+(n-1)*sides,k+n*sides))]; k+=n*sides
    for P,f in balls: V+=list(P); H+=[1.7]*len(P); F+=[tuple(k+i for i in q) for q in f]; k+=len(P)
    return np.asarray(V),F,np.asarray(H,np.float32)
