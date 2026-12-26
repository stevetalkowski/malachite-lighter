"""solve2.py <F px>  - F held fixed (EXIF), better taper model, silhouettes + foot contact added. Fast (coarser sampling)."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, json, sys, time
from scipy.optimize import least_squares
t0=time.time(); SP=(HOME+'/work'); F=float(sys.argv[1])
E=json.load(open(f'{SP}/solve/edges.json')); N=list(E); K=['B','C','D','E']; R0=23.8; W,H=2268,4032
KN={'IMG_0998':[(1035,1225)],'IMG_0999':[(905,1090),(1695,1740)],'IMG_1003':[(460,625),(1690,1860)],'IMG_1005':[(495,655),(1565,1730)],'IMG_1004':[(1205,1450)]}
P={}
for n in N:
    for k in K:
        a=np.array(E[n][k])
        if k in 'CD':
            for lo,hi in KN[n]: a=a[(a[:,0]<lo)|(a[:,0]>hi)]
        P[n,k]=a[::7]
# silhouettes: (y, left x, right x)
SIL={'IMG_0998':[(1648,608,1686.5),(2083,612,1683),(2352,621.6,1678),(2486,630,1669.7),(2580,640,1656)],
     'IMG_0999':[(1692,636,1746),(1974,648,1753),(2186,654,1753),(2398,664.5,1751.5),(2539,669.4,1746),(2645,676.5,1733)],
     'IMG_1003':[(1560,357,1977),(2380,382,1945)],'IMG_1005':[(1360,405,1852),(2000,412,1838)],'IMG_1004':[(1560,422,1934),(2100,420,1922)]}
FOOT={'IMG_0998':[(1150,2700.5)],'IMG_0999':[(1213,2798.6)]}
th=np.linspace(-1.75,1.75,101); st,ct=np.sin(th),np.cos(th)
def axes(c):
    D,h,pi,ya,ro=c; C=np.array([0,-D,h]); cy,sy=np.cos(ya),np.sin(ya); f0=np.array([sy,cy,0]); r=np.array([cy,-sy,0]); u=np.array([0,0,1.])
    f=f0*np.cos(pi)-u*np.sin(pi); v=u*np.cos(pi)+f0*np.sin(pi); return C,r*np.cos(ro)+v*np.sin(ro),v*np.cos(ro)-r*np.sin(ro),f
def proj(X,ax):
    C,r,v,f=ax; d=X-C; z=d@f; return np.stack([W/2+F*(d@r)/z,H/2-F*(d@v)/z],-1)
def circ(R,z): return np.stack([R*st,-R*ct,np.full_like(th,z)],-1)
def yat(x,q):
    a,b=np.argmin(q[:,0]),np.argmax(q[:,0])
    return np.full(len(x),1e4) if b<=a else np.interp(x,q[a:b+1,0],q[a:b+1,1])
# geometry p: zB zC zD zE | R(zE) R(zE+3) R(zE+8) R(zE+18) | Rfoot   (R=R0 above zE+28)
def Rz(g,z): zE=g[3]; return np.interp(z,[zE,zE+3,zE+8,zE+18,zE+28],[g[4],g[5],g[6],g[7],R0])
zs=np.r_[np.linspace(0,8,7),np.linspace(11,58,9)]; S=np.array([100,10,.1,.1,.01])
def res(p,full=False):
    g=p[:9]; o=[]; per={}
    for i,n in enumerate(N):
        ax=axes(p[9+5*i:14+5*i]*S)
        for j,k in enumerate(K):
            a=P[n,k]; e=a[:,1]-yat(a[:,0],proj(circ(Rz(g,g[j]),g[j]),ax)); per[n,k]=e; o.append(e/np.sqrt(len(a))*(7 if k!='E' else 5))
        L=[];Q=[]
        for z in zs+g[3]-1.5: q=proj(circ(Rz(g,z),z),ax); L.append(q[np.argmin(q[:,0])]); Q.append(q[np.argmax(q[:,0])])
        L=np.array(L)[::-1];Q=np.array(Q)[::-1]
        for y,xl,xr in SIL[n]: e=np.array([xl-np.interp(y,L[:,1],L[:,0]),xr-np.interp(y,Q[:,1],Q[:,0])]); per.setdefault((n,'sil'),[]).extend(e); o.append(e*.9)
        for x,y in FOOT.get(n,[]): e=np.array([y-yat(np.array([x]),proj(circ(g[8],0.),ax))[0]]); per[n,'foot']=e; o.append(e)
    o.append([(g[8]-21.9)*4]); return per if full else np.concatenate(o)
c0={'IMG_0998':(272,58,.11,0,-.013),'IMG_0999':(260,74,.16,0,-.026),'IMG_1003':(178,80,.245,0,.006),'IMG_1005':(200,79,.24,0,.014),'IMG_1004':(195,68,.165,0,.006)}
p0=np.r_[50,44.4,38.8,2,22.7,23.2,23.5,23.75,21.9,np.concatenate([np.array(c0[n])/S for n in N])]
lo=np.r_[44,38,32,.5,21.5,22,22.5,23,20.5,np.tile([1.2,1,-1,-4,-25],len(N))]; hi=np.r_[56,50,46,5,24,24.2,24.2,24.2,23,np.tile([5,25,9,4,25],len(N))]
s=least_squares(res,p0,loss='soft_l1',f_scale=4,max_nfev=120,bounds=(lo,hi),x_scale='jac'); g=s.x[:9]; per=res(s.x,True)
print(f'F={F:.0f} cost={s.cost:.1f} [{time.time()-t0:.0f}s]  zB {g[0]:.2f} zC {g[1]:.2f} zD {g[2]:.2f} zE {g[3]:.2f} | R@E {g[4]:.2f} +3 {g[5]:.2f} +8 {g[6]:.2f} +18 {g[7]:.2f} foot {g[8]:.2f}')
for i,n in enumerate(N):
    c=s.x[9+5*i:14+5*i]*S; print(f'   {n} D {c[0]:.0f} h {c[1]:.0f} pitch {np.degrees(c[2]):.1f} yaw {np.degrees(c[3]):.2f} roll {np.degrees(c[4]):.2f} | med|err| px', {k:round(float(np.median(np.abs(per[n,k]))),2) for k in K+['sil']})
json.dump(dict(F=F,geo=g.tolist(),cost=s.cost,cams={n:(s.x[9+5*i:14+5*i]*S).tolist() for i,n in enumerate(N)}),open(f'{SP}/solve/cams_{int(F)}.json','w'))
