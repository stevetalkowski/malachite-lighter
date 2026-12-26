"""parts.py - every part of the lighter and the ashtray, dimensions in mm from the photo orthos. z=0 is the table, front (PENGUIN) = -Y, lever = +X."""
import bpy, bmesh, math, numpy as np, relief as R
from geo import *
PV=np.array([-1.93,72.65]); TRAVEL=5.3; RP=3.3; OPEN=92.                      # snuffer pivot (x,z), lever travel, pinion pitch radius -> 90 degrees
def arc(cx,cz,r,a0,a1,n): return [(cx+r*math.cos(math.radians(a)),cz+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def attr(me,name,v): a=me.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32).ravel())
# ------------------------------------------------------------------ china
WALL=[(23.25,1.65),(23.34,3.),(23.42,5.),(23.52,7.),(23.62,9.4),(23.70,14.),(23.75,19.4),(23.79,25.),(23.8,30.),(23.8,48.98),(23.8,50.5),(23.8,52.),(23.8,53.45)]
def Rbody(z): P=np.array(WALL); return np.interp(z,P[:,1],P[:,0])
def body(c,M,root):
    base=fillet([(0,1.7),(19.3,1.7,.8),(19.9,0,.45),(21.8,0,.6),(22.85,.38,.25),(23.05,.9)],5)+[(23.17,1.3)]
    i=[k for k,p in enumerate(base) if p[1]>=.38 and p[0]>22][0]; base=base[:i]+[(22.78,.38)]+[p for p in base[i:] if p[1]>.45]
    top=fillet([(23.8,53.45),(23.8,54.6,1.0),(22.1,54.6,.45),(22.0,50.)],7)[1:]
    P=base+WALL+top; nb,nw=len(base),len(WALL)
    def slot(k):
        z=(P[k][1]+P[k+1][1])/2; r=(P[k][0]+P[k+1][0])/2
        if k<nb: return 3 if (r>22.75 and z>.38) else 2
        return 0 if z<48.98 else 1
    o=obj('China body',lathe('China body',P,seg=256,mat=slot,vscale=56.,sharp=None),c,[M['malachite'],M['gold'],M['china'],M['goldfoot']],root); return o
def linesheet(name,P0,N0,T,quad,kw,c,M,root,knots,L,m='goldline'):
    """woven gold band laid on a surface. P0(z)->(r,z) point, N0(z)->(nr,nz) normal; L = circumference/4 in mm"""
    half=L/2; d=np.arange(-3.75,3.751,.06); s=np.r_[np.linspace(-half,-4.6,15)[:-1],-4.4,-4.1,-3.9,d,3.9,4.1,4.4,np.linspace(4.6,half,15)[1:]][:-1]; z=np.arange(-T,T+.001,.05)
    S_,Z_=np.meshgrid(s,z); h,ra=R.band(S_,Z_,**kw); r0,z0=P0(z); nr,nz=N0(z); X=[];Y=[];ZZ=[];U=[];RA=[]
    for k in knots:
        a=k+s/half*(math.pi/4); rr=(r0[:,None]+nr[:,None]*h); X.append(rr*np.sin(a)); Y.append(-rr*np.cos(a)); ZZ.append(z0[:,None]+nz[:,None]*h); U.append(np.broadcast_to((a/(2*np.pi)+.5)%1.0,h.shape)); RA.append(ra)
    X,Y,ZZ,U,RA=[np.concatenate(q,1) for q in (X,Y,ZZ,U,RA)]; V=np.broadcast_to(np.linspace(0,1,len(z))[:,None],X.shape); me=grid(name,X,Y,ZZ,U,V,wrap=True); attr(me,'raised',RA); return obj(name,me,c,[M[m]],root)
def bodyband(c,M,root):
    zc=40.62; return linesheet('Gold line band',lambda z:(Rbody(zc+z),zc+z),lambda z:(np.ones_like(z),np.zeros_like(z)),3.95,None,{},c,M,root,[0,math.pi/2,math.pi,3*math.pi/2],2*np.pi*23.8/4,'goldline')
def monogram(name,c,M,root,frame,w,h):
    x=np.arange(-w/2-.35,w/2+.36,.042); y=np.arange(-h/2-.35,h/2+.36,.042); X,Y=np.meshgrid(x,y); H=R.emblem(X,Y,w,h); A=frame(X,Y,H); me=grid(name,*A); attr(me,'raised',np.clip((H+.05)/.17,0,1)); return obj(name,me,c,[M['goldline']],root)
def bodymonograms(c,M,root):
    for k,a in enumerate((45,225)):
        a=math.radians(a); monogram(f'Dior monogram {k+1}',c,M,root,lambda X,Y,H,a=a:((23.8+H)*np.sin(a+X/23.8),-(23.8+H)*np.cos(a+X/23.8),51.55+Y),5.0,3.8)
# ------------------------------------------------------------------ ashtray
ASH_IN=[(50.62,15.02),(50.25,14.95),(49.6,14.35),(48.4,13.22),(46.94,11.95),(45.5,10.82),(44.,9.80),(42.6,9.0),(41.2,8.35),(39.6,7.80),(38.,7.40),(36.5,7.10),(35.,6.87),(33.,6.66),(30.,6.52),(25.,6.44),(18.,6.40),(9.,6.40),(0,6.40)]
def ashtray(c,M,root):
    foot=fillet([(0,2.9),(29.6,2.9,1.0),(30.7,0,.6),(32.75,0,.5),(33.5,1.1)],5); out=R.spline([(33.5,1.1),(34.7,2.55),(36.2,3.38),(39.,4.28),(42.1,5.55),(45.1,7.7),(48.1,10.6),(50.2,13.5)],4)
    rim=[(50.62,14.3),(50.80,14.72),(50.76,14.93)]; inn=R.spline(ASH_IN,3); P=[tuple(p) for p in foot[:-1]]+[tuple(p) for p in out]+rim+[tuple(p) for p in inn]; P[-1]=(0,6.40); n0=len(foot)-1+len(out)
    def slot(k):
        r=(P[k][0]+P[k+1][0])/2
        if k<n0-1: return 2
        return 1 if r>46.94 else 0
    me=lathe('Ashtray',P,seg=320,mat=slot,sharp=None); l=me.uv_layers['UVMap']; vi=np.empty(len(me.loops),np.int64); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)/MM; l.data.foreach_set('uv',((co[vi][:,:2]+52)/104).astype(np.float32).ravel())
    o=obj('Ashtray china',me,c,[M['malachite_ash'],M['gold_ash'],M['china_ash']],root)
    Q=np.array(R.spline(ASH_IN,12))[::-1]; r=Q[:,0]; z=Q[:,1]; k=np.r_[True,np.diff(r)>1e-6]; r,z=r[k],z[k]; s=np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(z)))]; sc=np.interp(38.1,r,s)
    pos=lambda t:(np.interp(sc+t,s,r),np.interp(sc+t,s,z)); 
    def nrm(t): a,b=pos(t-.4),pos(t+.4); dr,dz=b[0]-a[0],b[1]-a[1]; q=np.hypot(dr,dz); return -dz/q,dr/q
    kn=[math.radians(90+a) for a in (65.6,155.6,245.6,335.6)]                          # CCW from +X -> lathe angle (0 = -Y)
    linesheet('Ashtray line band',pos,nrm,4.3,None,dict(pitch=1.56,margin=.80,bar_end=3.62),c,M,root,kn,2*np.pi*38.1/4,'goldline_ash')
    sm=np.interp(48.75,r,s)
    for i,a in enumerate((20.5,200.5)):
        def fr(X,Y,H,a=math.radians(a)):
            t=sm-sc+Y; p=pos(t); n=nrm(t); rr=p[0]+n[0]*H; zz=p[1]+n[1]*H; f=a-X/48.75; return rr*np.cos(f),rr*np.sin(f),zz
        monogram(f'Ashtray monogram {i+1}',c,M,root,fr,4.5,3.3)
    return o
# ------------------------------------------------------------------ brass insert
def collar(c,M,root):
    P=fillet([(18.2,55.2),(18.2,56.1),(19.75,56.12,.35),(22.25,55.02,.25),(22.62,54.86,.12),(22.62,54.58,.1),(22.2,54.55),(18.2,54.7)],5); return obj('Bronze collar',lathe('Bronze collar',P,seg=256),c,[M['bronze_dusty']],root)
def dome(c,M,root):
    Wz=np.array([56.02,56.2,56.6,57.2,57.8,58.3,58.8,59.2,59.6,60.1,60.8,62.,63.5,64.4]); Wr=np.array([18.75,18.92,19.08,19.26,19.34,19.28,19.02,18.72,18.45,18.28,18.2,18.13,18.04,17.98])
    Yy=np.array([2.0,3.6,5.0,6.2,7.0,7.8,8.9,10.0,11.3,12.5,14.0,15.5,17.0,18.3,19.0,19.6,20.4]); Yz=np.array([66.0,65.98,65.93,65.76,65.42,64.82,63.80,62.85,61.92,61.18,60.36,59.62,58.95,58.40,58.02,57.2,56.])
    from numpy import interp
    zz=np.r_[np.linspace(56.02,57.6,9)[:-1],np.linspace(57.6,60.4,44)[:-1],np.linspace(60.4,65.0,46)[:-1],66.0-1.0*(np.linspace(1,0,26))**1.7]
    def smooth(xk,yk,x):                                        # gently rounded interpolation of the traced profile
        f=np.linspace(xk[0],xk[-1],1200); g=np.interp(f,xk,yk); w=np.exp(-np.linspace(-2.5,2.5,121)**2); w/=w.sum(); g2=np.convolve(np.pad(g,60,mode='reflect',reflect_type='odd'),w,'valid'); return np.interp(x,f,g2)
    rw=np.where(zz<=64.4,smooth(Wz,Wr,np.minimum(zz,64.4)),17.98-(1.6-np.sqrt(np.clip(1.6**2-np.clip(zz-64.4,0,1.6)**2,0,None)))); Y0=smooth(Yz[::-1],Yy[::-1],zz); k=np.interp(zz,[57.6,60.,66.],[.445,.42,.36])
    nt=432; th=np.arange(nt)/nt*2*np.pi; st,ct=np.abs(np.sin(th)),np.cos(th); V=np.zeros((len(zz),nt,3))
    for i,z in enumerate(zz):
        a=Y0[i]*k[i]*ct**2/18.2**2; rs=np.where(a>1e-9,(-st+np.sqrt(st**2+4*a*Y0[i]))/(2*np.maximum(a,1e-9)),1e3); rs=np.where(a<=1e-9,Y0[i]/np.maximum(st,1e-6),rs); r=smin(np.minimum(rs,60),np.full(nt,rw[i]),interp(z,[57.6,59.5,65.],[.35,1.3,1.5])); V[i]=np.stack([r*np.cos(th),r*np.sin(th),np.full(nt,z)],-1)
    L=[V[-1]*np.array([f,f,1])+np.array([0,0,.02*(1-f)]) for f in (.8,.55,.3,.1)]; V=np.concatenate([V,np.stack(L)],0)
    # relax only where the plateau rolls over, so the highlights sweep
    for _ in range(6): V[80:122]=.5*V[80:122]+.25*(V[79:121]+V[81:123])
    X,Y,Z=[np.concatenate([V[...,q]],0) for q in range(3)]; U=np.broadcast_to(np.arange(nt)/nt,X.shape); s=np.linspace(0,1,X.shape[0]); me=grid('Bronze dome',X,Y,Z,U,np.broadcast_to(s[:,None],X.shape),wrap=True)
    bm=bmesh.new(); bm.from_mesh(me); e=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>.060]; bmesh.ops.contextual_create(bm,geom=e); [setattr(f,'smooth',True) for f in bm.faces]; bm.to_mesh(me); bm.free()
    return obj('Bronze dome',me,c,[M['bronze_dome']],root)
def plates(c,M,root):
    px,pz=PV; A=fillet([(-7.98,65.85),(3.74,65.85),(3.58,66.3,.4),(3.52,68.62,.12),(2.46,69.62,.35),(2.30,70.3,.5),(1.52,76.98,.10),(.78,76.98,.05)],3); arch=[p for p in arc(-1.98,74.56,3.62,42,138,15)]
    B=fillet([(-4.68,76.98,0),(-5.50,76.98,.10),(-6.45,70.2,.5),(-6.72,69.62,.35),(-7.95,68.80,.12),(-7.98,65.85)],3); A=A[:-1] if False else A; O=A+arch+B[0:-1]
    S_=[]
    for n,y0,y1,m in (('Side plate PENGUIN',-4.85,-4.35,'plate_front'),('Side plate JAPAN',4.35,4.85,'plate_back')):
        o=obj(n,extrude(n,O,y0,y1),c,[M[m]],root); bevel(o,.07,3); S_.append(o)
    # pivot screw (front, slotted) and rivet head (back), axle between the plates
    H=[(0,.86),(.5,.83),(.9,.72),(1.2,.52),(1.38,.27),(1.45,.06),(1.45,0),(0,0)][::-1]
    for n,side in (('Pivot screw',-1),('Pivot rivet',1)):
        o=obj(n,lathe(n,H,seg=64,sharp=50),c,[M['brass_bright']],root); 
        k=obj('cut',box('cut',(-.19,.19),(-2,2),(.38,2)),c); boolean(o,k); bevel(o,.035,2,40)                                   # both ends are slotted
        o.rotation_euler=(math.radians(90*(-side)*-1),0,0); o.rotation_euler=(math.radians(90),0,0) if side<0 else (math.radians(-90),0,0); o.location=np.array([px,side*4.84,pz])*MM
        o.rotation_mode='XYZ'; o.delta_rotation_euler=(0,math.radians(-14 if side<0 else 45),0)
    ax=obj('Pivot axle',lathe('Pivot axle',[(0,-4.6),(.85,-4.6),(.85,4.6),(0,4.6)],seg=32),c,[M['steel']],root); ax.rotation_euler=(math.radians(90),0,0); ax.location=np.array([px,0,pz])*MM; return S_
def snuffer(c,M,piv):
    """arm + cap, modelled around the pivot (0,0,0)"""
    zt,zb=77.35-PV[1],71.65-PV[1]; cx=-12.2-PV[0]; Ro=6.6; t=.45; a1=math.degrees(math.asin(zt/Ro)); s_=[]
    path=[(cx,zt)]+[(x,zt) for x in np.linspace(cx,-6.9,8)[1:]]; f=fillet([(-7.4,zt),(-.22-Ro*math.cos(math.radians(a1)),zt,2.8),tuple(arc(-.22,0,Ro,180-a1-14,0,2)[0])],8); H=arc(-.22,0,Ro,180-a1-14,24,40); path=path[:-1]+f[1:-1]+H; path=np.array(path)
    d=np.gradient(path,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.stack([-d[:,1],d[:,0]],-1); w=2.85
    pr=fillet([(-w,1.35),(-w,0,.62),(w,0,.62),(w,1.35)],6)+fillet([(w-t,1.35),(w-t,t,.17),(-w+t,t,.17),(-w+t,1.35)],3); pr=np.array(pr); m=len(pr); V=[];F=[]
    for p,n in zip(path,N): V+=[(p[0]-n[0]*q[1],q[0],p[1]-n[1]*q[1]) for q in pr]
    k=len(path)
    for i in range(k-1):
        for j in range(m): q=(j+1)%m; F.append((i*m+j,i*m+q,(i+1)*m+q,(i+1)*m+j))
    F+=[tuple(range(m))[::-1],tuple((k-1)*m+j for j in range(m))]; me=mesh('Snuffer strap',V,F,sharp=45); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(45)); s_.append(obj('Snuffer strap',me,c,[M['bronze_arm']],piv))
    Rd=4.9; ab=math.degrees(math.asin(-zb/Rd)); up=[(p[0]-n[0]*1.05,p[1]-n[1]*1.05) for p,n in zip(path,N)]
    rad=lambda a: 4.68-.50*float(np.clip((a-292)/42,0,1)**2*(3-2*np.clip((a-292)/42,0,1))); ab=math.degrees(math.asin(-zb/4.68)); O=[(cx+1.2,zb)]+[(rad(a)*math.cos(math.radians(a)),rad(a)*math.sin(math.radians(a))) for a in np.linspace(180+ab,374,52)]+[p for p in up[::-1] if p[0]>cx+1.3]+[(cx+1.2,zt-1.05)]
    for y0,y1,n in ((-w,-w+t,'Snuffer cheek front'),(w-t,w,'Snuffer cheek back')): o=obj(n,extrude(n,O,y0+(.004 if y0<0 else 0),y1-(.004 if y1>0 else 0)),c,[M['bronze_arm']],piv); bevel(o,.06,2); s_.append(o)
    z1=69.02-PV[1]; seam=71.85-PV[1]; cap=obj('Snuffer cap',lathe('Snuffer cap',fillet([(0,seam+.03),(3.05,seam+.03,0),(3.175,seam+.12,0),(3.175,zt+.02,.62),(0,zt+.02)],7),seg=96),c,[M['bronze_cap']],piv); cap.location=np.array([cx,0,0])*MM
    ring=obj('Snuffer ring',lathe('Snuffer ring',fillet([(0,z1+1.05),(1.72,z1+1.05,0),(1.72,z1+.12,0),(1.84,z1,0),(2.86,z1,.18),(3.175,z1+.42,.2),(3.175,seam-.10,0),(3.05,seam-.02,0),(0,seam-.02)],4),seg=96),c,[M['bronze_cap']],piv); ring.location=cap.location
    pad=obj('Rubber seal',lathe('Rubber seal',[(0,z1+.62),(.18,z1+.60),(.30,z1+.46),(.62,z1+.44),(.80,z1+.58),(1.2,z1+.55),(1.74,z1+.50),(1.74,z1+1.0),(0,z1+1.0)][::-1],seg=64,sharp=60),c,[M['rubber']],piv); pad.location=cap.location
    return s_+[cap,ring,pad]
def gear(name,n,ri,ro,y0,y1,duty=.42,ph=0.):
    O=[]; p=2*np.pi/n
    for i in range(n):
        for f,r in ((-.5+.06,ri),(-duty/2-.10,ri),(-duty/2+.02,ro),(duty/2-.02,ro),(duty/2+.10,ri)): a=(i+f)*p+ph; O.append((r*math.cos(a),r*math.sin(a)))
    return extrude(name,O,y0,y1)
def pinions(c,M,piv):
    for n,y0,y1 in (('Pinion front',-3.82,-3.08),('Pinion back',3.08,3.82)): o=obj(n,gear(n,16,2.86,3.68,y0,y1,ph=math.pi/16),c,[M['copper']],piv); bevel(o,.05,2)
def flintwheel(c,M,piv):
    n=62; a=np.arange(n*4)/(n*4)*2*np.pi; prof=np.tile([4.24,4.24,4.0,4.0],n); yy=[-1.66,-1.60,1.60,1.66]; f=[.955,1,1,.955]; V=[];F=[]; m=len(a)
    ys=np.r_[-1.68,-1.58,np.linspace(-1.5,1.5,9),1.58,1.68]; sc=np.r_[.95,.985,np.ones(9),.985,.95]
    for y,s in zip(ys,sc): V+=[(r*s*math.cos(t),y,r*s*math.sin(t)) for r,t in zip(prof,a)]
    k=len(ys)
    for i in range(k-1):
        for j in range(m): q=(j+1)%m; F.append((i*m+j,i*m+q,(i+1)*m+q,(i+1)*m+j))
    F+=[tuple(range(m))[::-1],tuple((k-1)*m+j for j in range(m))]; me=mesh('Flint wheel',V,F,sharp=30); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(30)); o=obj('Flint wheel',me,c,[M['flintwheel']],piv); o.location=(0,.48*MM,0); return o
def ratchet(c,M,piv):
    """black spring washer with two lifted blades between wheel and front cheek"""
    s_=[]
    for b in range(2):
        th=np.radians(np.linspace(0,158,40)+180*b+20); r=np.linspace(1.1,3.85,9); T,Q=np.meshgrid(th,r); f=np.linspace(0,1,40)[None]; Y=-1.28-.92*f**1.6*(.35+.65*(Q-1.1)/2.75); me=grid('Ratchet spring',Q*np.cos(T),Y,Q*np.sin(T)); o=obj('Ratchet spring',me,c,[M['blacksteel']],piv); m=o.modifiers.new('S','SOLIDIFY'); m.thickness=.16*MM; m.offset=0; apply(o); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40)); s_.append(o)
    hub=obj('Wheel hub',lathe('Wheel hub',[(0,-2.38),(1.7,-2.38),(1.7,2.38),(0,2.38)],seg=40),c,[M['blacksteel']],piv); hub.rotation_euler=(math.radians(90),0,0); return s_
def flint(c,M,root):
    o=obj('Flint tube',lathe('Flint tube',fillet([(2.15,65.8),(2.15,66.5,.2),(1.92,66.7,.1),(1.92,67.72,.12),(1.35,67.72,.1),(1.35,66.9)],3),seg=56),c,[M['bronze_burner']],root); o.location=np.array([PV[0],.48,0])*MM
    g=obj('Flint',lathe('Flint',[(1.30,66.9),(1.28,68.0),(1.1,68.26),(.5,68.33),(0,68.33)],seg=40),c,[M['flint']],root); g.location=o.location
def valve(c,M,root):
    bx=-12.5; n=46; k=n*3; a=np.array([(i+q)/n for i in range(n) for q in (0,.60,.80)])*2*np.pi; r=np.tile([4.86,4.86,4.44],n); V=[];F=[]; lev=[(66.88,r-.14),(66.96,r),(68.34,r),(68.94,np.tile([4.42,4.42,4.30],n))]       # flat ridges, narrow grooves
    for z,rr in lev: V+=[(q*math.cos(t),q*math.sin(t),z) for q,t in zip(rr,a)]
    for i in range(3):
        for j in range(k): q=(j+1)%k; F.append((i*k+j,i*k+q,(i+1)*k+q,(i+1)*k+j))
    F.append(tuple(range(k))[::-1]); o=obj('Burner knurl',mesh('Burner knurl',V,F,sharp=22),c,[M['brass_bright']],root); o.location=np.array([bx,0,0])*MM; s_=[o]
    P=fillet([(4.365,68.93),(4.2,68.98,.05),(1.68,68.98,.08),(1.60,68.45,.05),(.98,68.42,.1),(.86,69.5,.3),(.74,70.12,.09),(.27,70.12,.05),(.22,69.4)],4); t=obj('Burner top',lathe('Burner top',P,seg=96),c,[M['bronze_burner']],root); t.location=o.location
    f=obj('Burner flange',lathe('Burner flange',fillet([(4.2,65.9),(4.62,66.12,.06),(4.72,66.2,.06),(4.72,66.72,.06),(4.45,66.82,.05),(4.3,66.95)],4),seg=276),c,[M['brass_bright']],root); f.location=o.location
    for v in f.data.vertices:                                                         # the knurl runs out in shallow notches on the flange
        x,y=v.co.x/MM,v.co.y/MM; q=math.hypot(x,y)
        if q>4.6 and round(math.atan2(x,-y)/(2*math.pi)*276)%6==5: v.co.x*=(q-.13)/q; v.co.y*=(q-.13)/q
    # regulator screw, turned a few degrees towards the JAPAN side
    sh=[(0,0)]; z=0
    while z<2.9: sh+=[(.52,z+.02),(.64,z+.12),(.64,z+.17),(.52,z+.27)]; z+=.31
    sh+=[(.56,3.0),(.9,3.02),(1.34,3.06),(1.46,3.16),(1.47,3.42),(1.38,3.66),(1.12,3.86),(.7,3.98),(0,4.02)]; h=obj('Regulator screw',lathe('Regulator screw',sh,seg=64,sharp=38),c,[M['brass_bright']],root)
    k1=obj('c1',box('c1',(-.25,.25),(-.94,.94),(3.22,5)),c); k2=obj('c2',box('c2',(-.94,.94),(-.25,.25),(3.22,5)),c); boolean(h,[k1,k2]); bevel(h,.03,2,45); h.data.materials.append(M['recess'])
    for q in h.data.polygons:
        u=np.abs(np.array(q.center)/MM); q.material_index=(len(h.data.materials)-1)*int(min(u[0],u[1])<.255 and max(u[0],u[1])<.945 and 3.2<u[2]<3.80)
    aa=math.radians(180-6.5); h.rotation_euler=(0,math.radians(90),0); h.rotation_mode='QUATERNION'
    from mathutils import Matrix, Euler; h.rotation_quaternion=(Matrix.Rotation(aa,4,'Z')@Matrix.Rotation(math.radians(90),4,'Y')@Matrix.Rotation(math.radians(20),4,'Z')).to_quaternion(); h.location=np.array([bx+3.95*math.cos(aa),3.95*math.sin(aa),67.66])*MM; return s_
def lever(c,M,lv):
    """thumb pad, carriage with the two toothed racks; coordinates in the closed position, origin = lever empty"""
    X0,XC,Rr=2.72,10.55,7.9
    def outline(ins,n=48):                                       # D-shape, inset by ins
        r=Rr-ins; x0=X0+ins; rc=max(2.3-ins,.25); return arc(XC,0,r,-90,90,n)+arc(x0+rc,r-rc,rc,90,180,12)+arc(x0+rc,-(r-rc),rc,180,270,12)
    zt,zb,rr=78.0,75.12,1.75; lv_=[(0,zb),(0,zt-rr)]+[(rr*(1-math.cos(a)),zt-rr+rr*math.sin(a)) for a in np.linspace(0,math.pi/2,9)[1:]]; V=[];F=[]; m=len(outline(0))
    rings=[(.55,zb),(.18,zb+.02)]+[(0,zb+.16)]+lv_[1:]; inner=[(.62,zb+.10)]+[(.62+(rr-.55)*(1-math.cos(a))*.9,zt-rr+(rr-.62)*math.sin(a)) for a in np.linspace(0,math.pi/2,6)]
    seqs=[(i,z) for i,z in rings]; k=len(seqs)
    for i,z in seqs: V+=[(x,y,z) for x,y in outline(i)]
    for i in range(k-1):
        for j in range(m): q=(j+1)%m; F.append((i*m+j,i*m+q,(i+1)*m+q,(i+1)*m+j))
    F.append(tuple((k-1)*m+j for j in range(m))); b=len(V)
    for i,z in inner: V+=[(x,y,z) for x,y in outline(i)]
    ki=len(inner)
    for i in range(ki-1):
        for j in range(m): q=(j+1)%m; F.append((b+i*m+q,b+i*m+j,b+(i+1)*m+j,b+(i+1)*m+q))
    F.append(tuple(b+(ki-1)*m+j for j in range(m))[::-1])
    for j in range(m): q=(j+1)%m; F.append((q,j,b+j,b+q))
    o=obj('Thumb lever',mesh('Thumb lever',V,F,sharp=40),c,[M['bronze_lever']],lv)
    notch=obj('n',extrude('n',fillet([(0,-3.62),(4.68,-3.62,.35),(4.68,3.62,.35),(0,3.62)],4),70,84,axis='z'),c); boolean(o,notch); bevel(o,.09,3,50)
    cut=[]; g=18; pitch=.70
    for i in range(g):                                           # burnished grooves along the pad
        y=(i-(g-1)/2)*pitch; q=Rr-2.05; xe=XC+math.sqrt(max(q*q-y*y,0)); xs=5.05 if abs(y)<4.2 else 5.05+.9*max(abs(y)-5.1,0)/.8; w=.115; dp=.13; Vv=[(xs,y,zt-dp),(xs+.12,y-w,zt+.02),(xs+.12,y+w,zt+.02),(xe,y,zt-dp),(xe-.12,y-w,zt+.02),(xe-.12,y+w,zt+.02),(xs-.02,y,zt+.02),(xe+.02,y,zt+.02)]
        Vv=[(xs+.15,y,zt-dp),(xe-.15,y,zt-dp),(xs,y-w,zt+.03),(xs,y+w,zt+.03),(xe,y+w,zt+.03),(xe,y-w,zt+.03)]; Ff=[(0,2,5,1),(0,1,4,3),(0,3,2),(1,5,4),(2,3,4,5)]; cut.append(obj('g',mesh('g',Vv,Ff,smooth=False),c))
    j=join('g',cut); bm=bmesh.new(); bm.from_mesh(j.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(j.data); bm.free(); boolean(o,j)
    # carriage: folded channel, two racks that ride between plates and snuffer cheeks
    w=3.78; t=.66; zb2,zt2=71.85,75.9; xe=15.8; Oo=[(3.0,-w),(xe-2.6,-w)]+arc(xe-2.6,-(w-2.6),2.6,-90,0,9)+arc(xe-2.6,(w-2.6),2.6,0,90,9)+[(3.0,w),(3.0,w-t)]+arc(xe-2.6,(w-2.6),2.6-t,90,0,9)+arc(xe-2.6,-(w-2.6),2.6-t,0,-90,9)+[(3.0,-w+t)]
    ch=obj('Lever carriage',extrude('Lever carriage',Oo,zb2,zt2,axis='z'),c,[M['copper_dark']],lv); bevel(ch,.10,3,50)
    p=2*math.pi*RP/16; xp=PV[0]+RP; n0=int((78.6-71.6)/p); 
    # toothed wall: its top is a tab that follows the arm's hump and ends in a small rounded bulb; the last tooth space curls round
    pol=lambda r,a:(PV[0]+r*math.sin(math.radians(a)),PV[1]+r*math.cos(math.radians(a))); tip=pol(6.18,14.5); teeth=[]
    T=[(3.05,71.85),(3.05,75.5),(4.62,75.5),(4.62,77.78),(3.35,77.78),(3.02,77.52)]+[pol(6.42,a) for a in np.linspace(43.5,14.5,14)]+arc(*tip,.24,75.5,255.5,10)[1:]+[pol(5.94,a) for a in np.linspace(17,25,4)]+arc(1.42,77.52,.36,128,-128,14)
    for i in range(6): zc=PV[1]+(4-i)*p-p/2; teeth+=[(xp-.38,zc+.24),(xp-.38,zc-.24),(xp+.36,zc-.42),(xp+.36,zc-p+.42)]
    teeth=[q for q in teeth if 71.9<q[1]<77.12]; Orack=T+teeth+[(xp+.36,71.85)]
    for n,y0,y1 in (('Rack front',-3.74,-3.12),('Rack back',3.12,3.74)): r=obj(n,extrude(n,Orack,y0,y1),c,[M['bronze_arm']],lv); bevel(r,.05,2,40)
    pl=obj('Return plunger',lathe('Return plunger',fillet([(0,64.5),(1.87,64.5),(1.87,72.2),(0,72.2)],1),seg=56),c,[M['blacksteel']],lv); pl.location=np.array([9.22,0,0])*MM
    return o
def post(c,M,root):
    o=obj('Return post',lathe('Return post',[(3.4,65.7)]+[tuple(q) for q in R.spline([(3.1,65.86),(2.88,66.08),(2.66,66.45),(2.50,66.95),(2.43,67.5),(2.42,68.1)],5)]+fillet([(2.42,68.4),(2.42,69.18,.14),(1.95,69.18,.08),(1.95,66.5)],5),seg=80),c,[M['bronze_burner'] if False else M['brass_satin']],root); o.location=np.array([9.22,0,0])*MM
