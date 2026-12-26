"""Avenue Montaigne - the jazz trio of the five-minute video, as notes.   python3 avenue_montaigne.py
Composed in Python by Claude, chosen and directed by Steve Talkowski. Writes two MIDI files that GarageBand, Logic Pro and every other music program can open:
  Avenue_Montaigne.mid            on the grid, 89 beats per minute: to read, learn and change
  Avenue_Montaigne_for_video.mid  as played, with small differences in time and touch, at 120 beats per minute: every note at its exact second, last chord on the spark at 4:53.6
Tracks: vibraphone (melody), piano (chords), upright bass, and two notes of glockenspiel at the end. Needs only Python and numpy."""
import math, os, struct, numpy as np
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def N(s): return [12*(int(q[-1])+1)+PC[q[0]]+q.count('#')-q[1:].count('b') for q in s.split()]
one=lambda s: N(s)[0]
class Score:
    """collects notes in beats; the tempo breathes: every phrase slows down a little at its end"""
    def __init__(s,beat,bar,seed=1,soft=True): s.soft=soft; s.beat,s.bar=beat,bar; s.E=[]; s.rng=np.random.default_rng(seed); s.warp=[(0.,1.)]
    def add(s,n,p,b,d,v,**x):
        for q in (p if isinstance(p,(list,tuple)) else [p]): s.E.append([n,q,b,d,v,x])
    def chord(s,n,P,b,d,v,roll=.018,top=3,**x):
        """notes from low to high, slightly spread as fingers do; the highest one a little stronger"""
        for i,q in enumerate(sorted(P)): s.E.append([n,q,b,d,v+(top if i==len(P)-1 else 0),dict(x,late=i*roll)])
    def lay(s,bars,length,strike,phrase=8,tail=0.):
        """beats -> seconds: phrase breathing, then stretched so that bar number `bars` falls on the strike"""
        n=int(bars*s.bar)+64; f=np.ones(n)
        for i in range(n): q=(i//s.bar)%phrase; f[i]=1.+(.05 if q==phrase-1 else .02 if q==phrase-2 else -.012 if q in(2,3) else 0.)
        f[int(bars*s.bar)-s.bar:int(bars*s.bar)]*=1.16; T=np.r_[0,np.cumsum(f)]*s.beat; k=(strike)/T[int(bars*s.bar)]; T=T*k; s.k=k; at=lambda b: float(np.interp(b,np.arange(n+1),T)); out=[]
        for n_,p,b,d,v,x in s.E:
            t=at(b); e=at(b+d); hum=0. if x.get('tight') else float(s.rng.normal(0,.007)); out.append((n_,p,max(0.,t+x.get('late',0.)+hum),max(.08,e-t),float(np.clip(v+s.rng.normal(0,2.2),6,120)),x))
        for i,(n_,p,t,d,v,x) in enumerate(out):                             # everything lets go a moment before the spark
            if t<strike-.33 and t+d>strike-.30: out[i]=(n_,p,t,max(.08,strike-.30-t),v,dict(x,release=min(x.get('release',.4),.4)))
        out=[e for e in out if not strike-.33<=e[2]<strike-.08]
        if s.soft:                                                        # a ringing note lets go when its half-step neighbour enters
            out.sort(key=lambda e:e[2]); ring=('piano','harp','glock')
            for i,(n_,p,t,d,v,x) in enumerate(out):
                if n_ not in ring: continue
                for m,r,u,e,w,y in out[i+1:]:
                    if u>=t+d: break
                    if abs(r-p) in (1,13) and u-t>.3 and m in ring+('flute','clarinet','horns'): out[i]=(n_,p,t,u-t+.03,v,dict(x,release=min(x.get('release',.45),.35))); break
        return out,at
def rue(form,seed=13):
    s=Score(.64,4,seed,soft=False); b=0; sw=lambda x: x+(.10 if abs(x%1-.5)<1e-6 else 0.)
    V={'F':'A3 C4 E4 G4','Eh':'G3 Bb3 D4 E4','A7':'G3 Bb3 C#4 E4','Dm':'F3 A3 C4 E4','Cm':'Eb3 G3 Bb3 D4','F13':'Eb3 G3 A3 D4','Bb':'D3 F3 A3 C4','Bbm':'Db3 F3 G3 C4','Am':'G3 B3 C4 E4','D7':'F#3 A3 C4 Eb4','Gm':'F3 A3 Bb3 D4','C13':'E3 A3 Bb3 D4','C7':'E3 G3 Bb3 Db4','G13':'F3 A3 B3 E4','F6':'A3 C4 D4 G4'}; R=dict(F='F1',Eh='E2',A7='A1',Dm='D2',Cm='C2',F13='F1',Bb='Bb1',Bbm='Bb1',Am='A1',D7='D2',Gm='G1',C13='C2',C7='C2',G13='G1',F6='F1'); FIF=dict(F='C2',Eh='Bb1',A7='E2',Dm='A1',Cm='G1',F13='C2',Bb='F2',Bbm='F2',Am='E2',D7='A1',Gm='D2',C13='G1',C7='G1',G13='D2',F6='C2')
    A1=['F','Eh A7','Dm','Cm F13','Bb','Bbm','Am D7','Gm C13']; A2=A1[:6]+['Gm C7','F6']; B=['Cm','F13','Bb','Bb','Dm','G13','Gm','C13 C7']
    MA=['C5:1:1 E5:2:2','D5:0:1.5 Bb4:1.5:.5 C#5:2:2','A4:0:1 F5:1:3','Eb5:0:1.5 D5:1.5:2.5','C5:0:1 A4:1:1 D5:2:2','Db5:0:3 G4:3:1','A4:0:1.5 G4:1.5:.5 F#4:2:2','A4:0:1 Bb4:1:1 D5:2:1 A4:3:1']; ME=MA[:6]+['Bb4:0:1.5 A4:1.5:.5 Db5:2:1 Bb4:3:1','G4:0:4']; MB=['G4:.5:.5 Bb4:1:1 D5:2:2','D5:0:2 C5:2:1 A4:3:1','F4:.5:.5 A4:1:1 C5:2:2','D5:0:4','E4:.5:.5 A4:1:1 F5:2:2','E5:0:3 B4:3:1','D5:0:1 Bb4:1:1 A4:2:2','D5:0:2 Db5:2:2']
    SEC=dict(A=(A1,MA),a=(A2,ME),B=(B,MB)); mel=lambda q: [(one(a),float(t),float(d)) for a,t,d in (w.split(':') for w in q.split())]
    for k,st in form:
        if k=='I': H,Q=['Gm C13','Am D7','Gm C7','F6'],['']*4
        elif k=='V': H,Q=['Bb','Bbm','Gm','C13 C7'],['D5:0:4','Db5:0:4','Bb4:0:4','A4:0:2 Bb4:2:2']
        else: H,Q=[q[:st.get('bars',8)] for q in SEC[k]]
        for j,(h,m) in enumerate(zip(H,Q)):
            t=b+j*4; C=h.split(); nx=H[(j+1)%len(H)].split()[0]; tgt=one(R[nx])
            # bass
            if st.get('walk') and k!='V':
                r=one(R[C[0]]); f=one(FIF[C[0]]); L=[r,f,one(R[C[-1]]) if len(C)>1 else r+12 if r<36 else r,tgt+(1 if s.rng.random()<.5 else -1)]; [s.add('bass',p,t+i,.94,[58,52,55,52][i],tight=False) for i,p in enumerate(L)]
            elif len(C)>1: s.add('bass',one(R[C[0]]),t,1.9,57); s.add('bass',one(R[C[1]]),t+2,1.85,54)
            else: s.add('bass',one(R[C[0]]),t,2.4 if j%2 else 1.9,57); s.add('bass',one(FIF[C[0]]),t+2,1.45,50); (j%2 or st.get('busy')) and s.add('bass',tgt+(-1 if tgt>28 else 1),t+sw(3.5),.42,44)
            # piano chords, sparse
            for c,o,d in ([(C[0],0,1.9),(C[1],2,1.9)] if len(C)>1 else [(C[0],[0,.5,1][j%3] if not st.get('soft') else 0,3.4)]): s.chord('piano',N(V[c]),t+sw(o),d,32 if st.get('soft') else 35,roll=.012,top=2,gain=-3.5)
            if len(C)==1 and not st.get('soft') and j%2: s.chord('piano',N(V[C[0]])[1:],t+sw(2.5),1.3,27,roll=.01,gain=-3.5)
            w=st.get('mel','vibes')
            for p,o,d in mel(m) if m and w else []:
                v=50+4*math.sin(math.pi*(j+.5)/8); late=s.rng.uniform(.0,.03); s.add(w,p+(12 if w=='piano' and st.get('up',0) else 0),t+sw(o),d*(1.02 if w!='clarinet' else .97),v if w!='clarinet' else 60,late=late); w=='piano' and st.get('oct') and s.add('piano',p,t+sw(o),d,v-10,late=late)
            if st.get('fill') and m and mel(m)[-1][2]>=2 and len(C)==1:      # short answers of the other instrument in the long notes
                q=[p+12 for p in N(V[C[0]])]; o='vibes' if w=='piano' else 'piano'; [s.add(o,q[i],t+sw(x),.9,33) for i,x in ((1,2.5),(2,3.),(3,3.5))]
        b+=len(H)*4
    s.chord('piano',N('F2 C3 A3 E4 G4'),b,9,42,roll=.035,release=3.); s.add('bass',one('F1'),b,5,56); [s.add('vibes',q,b,9,40+i*2,late=.06*i,tight=True) for i,q in enumerate(N('C5 E5 G5 A5 C6'))]; [s.add('glock',q,b+.2+.14*i,6,24) for i,q in enumerate(N('E6 G6'))]; s.add('vibes',one('D6'),b+4.5,5,32); s.add('piano',N('F1 F2'),b+7.,4,30,release=3.); s.end=b//4; return s
o=dict; FORM=[('I',o(soft=1)),('A',o()),('a',o()),('B',o()),('a',o(fill=1)),('A',o(mel='piano',up=1)),('a',o(mel='piano',up=1,fill=1)),('B',o(walk=1,fill=1)),('a',o(walk=1)),('A',o(walk=1,mel='piano',up=1,oct=1)),('a',o(walk=1,fill=1)),('B',o(soft=1)),('A',o(mel='piano',up=1,soft=1)),('a',o(fill=1,bars=4)),('V',o(soft=1))]      # I opening, A first part, a first part with another ending, B middle part, V closing. mel = who has the melody, walk = walking bass, fill = short answers, soft = very quiet
LENGTH,STRIKE=300.,293.5833                                              # the video and the moment of its last spark, in seconds
TRACKS=(('vibes','Vibraphone',11),('piano','Piano',0),('bass','Upright bass',32),('glock','Glockenspiel',9)); TPB=480
def var(n):                                                               # a number the way MIDI writes it: seven bits per byte
    q=[n&127]; n>>=7
    while n: q.insert(0,n&127|128); n>>=7
    return bytes(q)
def chunk(kind,b): return kind+struct.pack('>I',len(b))+b
def write(fp,notes,bpm):
    """notes = (track, pitch, start, length, touch), start and length in beats of this file"""
    head=[(0,b'\xff\x03'+var(16)+b'Avenue Montaigne'),(0,b'\xff\x51\x03'+struct.pack('>I',round(6e7/bpm))[1:]),(0,b'\xff\x58\x04\x04\x02\x18\x08'),(0,b'\xff\x59\x02\xff\x00')]; T=[head]
    for c,(k,name,prog) in enumerate(TRACKS):
        E=[(0,b'\xff\x03'+var(len(name))+name.encode()),(0,bytes([0xC0|c,prog]))]; N_=sorted((round(b*TPB),round(max(d,.05)*TPB),p,int(min(max(round(v),1),127))) for n,p,b,d,v in notes if n==k); last={}
        for i,(t,d,p,v) in enumerate(N_):                                 # a key that is struck again has to be let go first
            nx=next((u for u,_,q,_ in N_[i+1:] if q==p),None); d=min(d,max(1,nx-t-1)) if nx is not None and nx>t else d; E+=[(t,bytes([0x90|c,p,v])),(t+d,bytes([0x80|c,p,0]))]
        T.append(sorted(E,key=lambda e:(e[0],e[1][0]&0xF0!=0x80)))
    out=chunk(b'MThd',struct.pack('>3H',1,len(T),TPB))
    for E in T:
        b,t=b'',0
        for u,m in E: b+=var(u-t)+m; t=u
        out+=chunk(b'MTrk',b+b'\x00\xff\x2f\x00')
    open(fp,'wb').write(out)
if __name__=='__main__':
    H=os.path.dirname(os.path.abspath(__file__)); s=rue(FORM); beat=s.beat
    write(H+'/Avenue_Montaigne.mid',[(n,p,b+x.get('late',0.)/beat,d,v) for n,p,b,d,v,x in s.E],89)
    ev,at=s.lay(s.end,LENGTH,STRIKE); write(H+'/Avenue_Montaigne_for_video.mid',[(n,p,t*2,d*2,v) for n,p,t,d,v,x in ev],120); print(len(ev),'notes,',s.end,'bars, last chord at',round(at(s.end*4),2),'s')
