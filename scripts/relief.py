"""relief.py  -  every raised / engraved detail as numbers (mm), traced from the orthographic reconstructions.
Used by build.py (real geometry) and to write the engraving / backstamp maps:  python3 relief.py"""
import numpy as np, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX=ROOT+'/textures'
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def seg_dist(X,Y,P):                       # distance to a polyline
    d=np.full(X.shape,1e9)
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]):
        dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy+1e-12; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/L,0,1); d=np.minimum(d,np.hypot(X-x0-t*dx,Y-y0-t*dy))
    return d
def spline(P,n=9):                         # Catmull-Rom through the traced points
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return np.vstack(o+[P[-1:]])
# ---------------- woven line band: s along the band, z across it (0 = centre) ----------------
def band(s,z,pitch=1.40,margin=.62,bar_pitch=1.73,bar_end=3.28,cord=.225,barw=.40,H=.145):
    """returns height above the china (negative = hidden under the glaze) and a 0..1 'raised cord' mask"""
    cords=[(i-1.5)*pitch for i in range(4)]; bars=[(i-1.5)*bar_pitch for i in range(4)]
    d=np.full(np.broadcast(s,z).shape,1e9)
    for c in cords: d=np.minimum(d,np.abs(z-c)-cord)
    dk=np.full(d.shape,1e9)
    for b in bars:
        zz=np.maximum(np.abs(z)-(bar_end-barw),0); dk=np.minimum(dk,np.hypot(s-b,zz)-barw)
    k=.09; h=np.clip(.5+.5*(dk-d)/k,0,1); u=dk*(1-h)+d*h-k*h*(1-h)      # smooth union, soft inner corners like the casting
    raised=1-sm(-.065,.055,u); crown=.012*(1-sm(-.35,0,u))+.010*(dk<0)*(1-sm(-.25,0,dk))
    halo=np.minimum(np.abs(z)-(1.5*pitch+margin),dk-.33); edge=1-sm(-.07,.07,halo)
    return -.06+.10*edge+raised*(H+crown),raised
# ---------------- Dior monogram, traced from IMG_1023 (1730 px = 5.0 mm wide) ----------------
ST=[(66,[(470,455),(330,505),(190,575),(115,700),(92,850),(115,975),(185,1058),(330,1112),(420,1118)]),
    (78,[(462,250),(478,330),(455,420),(405,560),(380,700),(368,880),(388,1030),(352,1160),(332,1262)]),
    (78,[(480,470),(590,520),(660,610),(690,730),(680,850),(630,950),(560,1035),(440,1085),(380,1075)]),
    (40,[(420,820),(480,850),(530,930),(590,985)]),
    (80,[(500,345),(620,290),(760,205),(860,175),(960,205),(1015,235),(1075,190),(1180,205),(1290,285),(1385,395),(1470,335)]),
    (74,[(540,410),(680,440),(820,420),(930,370),(1005,330),(1090,340),(1190,395),(1250,480),(1330,490)]),
    (96,[(775,520),(752,700),(738,880),(722,1090)]),(106,[(985,400),(968,640),(955,880),(950,1180)]),
    (74,[(420,1130),(560,1118),(700,1140),(850,1215),(950,1235),(1090,1215),(1230,1165),(1300,1090),(1370,1040)]),
    (86,[(470,1190),(560,1262),(690,1335),(810,1415),(930,1385),(1035,1435),(1130,1345),(1260,1305),(1345,1275),(1365,1225)]),
    (80,[(1385,420),(1410,540),(1425,650),(1440,760),(1425,900),(1460,1050),(1525,1000),(1500,900)]),
    (80,[(1440,470),(1540,425),(1660,430),(1750,500),(1768,610),(1715,710),(1665,800),(1662,930),(1660,1060),(1668,1130),(1712,1165)]),
    (70,[(1205,620),(1290,610),(1375,650),(1440,720),(1540,700),(1640,760)]),
    (70,[(1240,850),(1300,900),(1370,850),(1430,790)]),(66,[(1250,880),(1340,960),(1420,1020),(1490,1070)])]
def emblem(x,y,width=5.0,height=3.85,H=.13):
    """x right, y up, centred, mm"""
    kx=1730/width; ky=1370/height; X=x*kx+935; Y=815-y*ky; d=np.full(np.broadcast(x,y).shape,1e9)
    for w,P in ST: d=np.minimum(d,seg_dist(X,Y,spline(P,6))-w/2)
    d=d/kx; return -.05+(H+.05)*(1-sm(-.10,.07,d))
# ---------------- PENGUIN / JAPAN plates (x, z relative to the pivot) ----------------
PX,PZ=-1.93,72.65
PEN=[[(-4.88,69.86),(-4.88,67.34),(.56,67.24)],spline([(-4.88,69.86),(-4.52,69.70),(-4.24,69.30),(-4.24,68.82),(-4.48,68.42),(-4.86,68.20)]),
     [(-3.36,68.95),(-3.96,68.95),(-3.96,67.66),(-3.30,67.70)],[(-3.93,68.34),(-3.46,68.34)],[(-3.12,67.62),(-3.12,68.95),(-2.52,67.62),(-2.52,68.97)],
     spline([(-1.74,68.74),(-1.92,68.93),(-2.14,68.80),(-2.28,68.45),(-2.27,68.08),(-2.12,67.76),(-1.90,67.68),(-1.74,67.90),(-1.72,68.22)]),[(-1.72,68.22),(-1.98,68.22)],
     spline([(-1.44,68.92),(-1.44,68.40),(-1.43,68.02),(-1.32,67.76),(-1.15,67.68),(-.98,67.78),(-.89,68.02),(-.88,68.40),(-.88,68.92)]),[(-.60,68.92),(-.60,67.66)],[(-.32,67.64),(-.32,68.92),(.22,67.62),(.22,68.92)]]
JAP=[spline([(.10,69.0),(.10,68.4),(.12,68.02),(.24,67.76),(.44,67.70),(.62,67.86)]),[(-.24,67.70),(-.62,69.0),(-1.0,67.70)],[(-.38,68.12),(-.86,68.12)],[(-1.34,67.70),(-1.34,69.0)],spline([(-1.34,69.0),(-1.68,68.98),(-1.92,68.78),(-1.88,68.48),(-1.64,68.34),(-1.34,68.32)]),
     [(-2.18,67.70),(-2.56,69.0),(-2.94,67.70)],[(-2.32,68.12),(-2.80,68.12)],[(-3.24,67.70),(-3.24,69.0),(-3.84,67.70),(-3.84,69.0)]]
BL=[(-4.72,77.3),(-4.95,74.6),(-5.22,72.1),(-5.44,70.0),(-5.60,68.9),(-5.98,68.0),(-6.60,67.35),(-7.6,67.02),(-8.3,66.98)]
BR=[(.93,77.3),(1.05,74.6),(1.20,72.1),(1.32,69.8),(1.50,68.5),(1.95,67.6),(2.65,67.0),(3.45,66.74),(4.2,66.68)]
PLATE_BOX=(-8.4,4.2,65.6,79.0)             # x0,x1,z0,z1 covered by the plate map
def plate_height(X,Z,letters,hw):         # hw: half stroke width; flat-bottomed cuts with short flanks
    h=np.zeros(X.shape)
    for P in letters: h=np.minimum(h,-.8*(1-sm(hw,hw+.055,seg_dist(X,Z,P))))
    for P in (BL,BR): d=seg_dist(X,Z,spline(P,10)); h+=.55*np.exp(-(d/.10)**2)-.30*np.exp(-((d-.20)/.10)**2)
    return h
# ---------------- regulator arrows on the dome, seen from the burner end (u right, v up) ----------------
ARW=[[(-4.7,.10),(3.9,-.12)],[(-1.45,.85),(-2.45,.02),(-1.40,-.75)],[(.55,.72),(1.85,-.05),(.60,-.72)],[(2.65,.98),(2.62,-1.05)]]
ARROW_BOX=(-5.4,4.6,-1.6,1.6)
def write16(a,path):
    from PIL import Image
    Image.fromarray(np.clip(a*65535+.5,0,65535).astype(np.uint16)).save(path)
def stamp(path,w,h,iw,ih,extent,sc,line=.16):
    from PIL import Image, ImageDraw, ImageFont
    N=3072; k=N/extent; im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); c=N/2; oy=c-2.6*sc*k      # oval sits a little above centre
    for a,b,t in ((w,h,line),(iw,ih,line)): d.ellipse((c-a/2*k,oy-b/2*k,c+a/2*k,oy+b/2*k),outline=255,width=int(t*sc*k))
    F=lambda n,s,i=0: ImageFont.truetype(f'/System/Library/Fonts/Supplemental/{n}',int(s*k),index=i)
    def word(cx,by,parts,sp=0):
        W=sum(f.getlength(t) for t,f in parts); x=cx-W/2
        for t,f in parts: d.text((x,by),t,font=f,fill=255,anchor='ls',stroke_width=max(1,int(.018*sc*k)),stroke_fill=255); x+=f.getlength(t)
    big,small=F('Cochin.ttc',3.8*sc,1),F('Cochin.ttc',2.76*sc,1); word(c,oy-.9*sc*k,[('C',big),('hristian',small)]); word(c+.4*sc*k,oy+2.35*sc*k,[('D',big),('ior',small)])
    def sans(t,by,s,sp):
        f=F('GillSans.ttc',s*sc); W=sum(f.getlength(q)+sp*s*sc*k for q in t)-sp*s*sc*k; x=c-W/2
        for q in t: d.text((x,by),q,font=f,fill=255,anchor='ls',stroke_width=max(1,int(.025*sc*k)),stroke_fill=255); x+=f.getlength(q)+sp*s*sc*k
        return x
    sans('FINE CHINA',oy+6.1*sc*k,1.35,.12); b=oy+(h/2+2.6*sc)*k; x=sans('GAUDRON',b,1.75,.16); f=F('GillSans.ttc',1.9*sc); d.text((x+.05*sc*k,b-1.0*sc*k),'©',font=f,fill=255,anchor='ls'); sans('MALACHITE',b+2.35*sc*k,1.75,.16); sans('JAPAN',b+4.5*sc*k,1.35,.14)
    im.resize((1536,1536),Image.LANCZOS).save(path)
if __name__=='__main__':
    os.makedirs(TEX,exist_ok=True)
    x0,x1,z0,z1=PLATE_BOX; W=2048; Hh=int(W*(z1-z0)/(x1-x0)); X,Z=np.meshgrid(np.linspace(x0,x1,W),np.linspace(z1,z0,Hh))
    write16(plate_height(X,Z,PEN,.045)*.4+.5,TEX+'/plate_penguin_height.png'); write16(plate_height(X,Z,JAP,.080)*.4+.5,TEX+'/plate_japan_height.png')
    u0,u1,v0,v1=ARROW_BOX; U,V=np.meshgrid(np.linspace(u0,u1,1536),np.linspace(v1,v0,int(1536*(v1-v0)/(u1-u0)))); h=np.zeros(U.shape)
    for P in ARW: h=np.maximum(h,np.exp(-(seg_dist(U,V,P)/.085)**2))
    write16(1-h,TEX+'/dome_arrows_height.png'); stamp(TEX+'/backstamp_ashtray.png',18.0,25.4,12.8,19.9,46.,1.0); stamp(TEX+'/backstamp_lighter.png',16.6,22.6,11.7,17.6,38.,.89,.24); print('relief maps written')
