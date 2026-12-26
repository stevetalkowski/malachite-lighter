"""geo.py - small modelling helpers. Everything is given in millimetres and stored at real scale (1 Blender unit = 1 m)."""
import bpy, bmesh, math, numpy as np
MM=.001
def coll(name,parent=None):
    c=bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if name not in [x.name for x in bpy.context.scene.collection.children_recursive]: (parent or bpy.context.scene.collection).children.link(c)
    return c
def obj(name,me,c,mats=(),parent=None):
    o=bpy.data.objects.new(name,me); c.objects.link(o)
    for m in mats: me.materials.append(m)
    if parent: o.parent=parent
    return o
def mesh(name,V,F,uv=None,sharp=40,smooth=True,mat=None):
    me=bpy.data.meshes.new(name); me.from_pydata((np.asarray(V,float)*MM).tolist(),[],[list(map(int,f)) for f in F]); 
    if mat is not None: me.polygons.foreach_set('material_index',np.asarray(mat,dtype=np.int32))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),dtype=np.int64); me.loops.foreach_get('vertex_index',vi); u=uv(vi,me) if callable(uv) else np.asarray(uv)[vi]; l.data.foreach_set('uv',np.asarray(u,dtype=np.float32).ravel())
    me.validate(); 
    if smooth: me.shade_smooth(); (sharp is not None) and me.set_sharp_from_angle(angle=math.radians(sharp))
    me.update(); return me
def fillet(P,n=6,closed=False):
    """P: [(x,y,r)...]; rounds every corner with radius r"""
    P=[(p[0],p[1],p[2] if len(p)>2 else 0) for p in P]; o=[]; N=len(P)
    for i,(x,y,r) in enumerate(P):
        if r<=0 or (not closed and i in(0,N-1)): o.append((x,y)); continue
        a=np.array(P[i-1][:2]); b=np.array((x,y)); c=np.array(P[(i+1)%N][:2]); u=a-b; v=c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); u/=lu; v/=lv; ang=math.acos(np.clip(u@v,-1,1))
        if ang>math.pi-1e-3: o.append((x,y)); continue
        t=min(r/math.tan(ang/2),lu*.499,lv*.499); r=t*math.tan(ang/2); m=(u+v)/np.linalg.norm(u+v); ce=b+m*r/math.sin(ang/2); p0,p1=b+u*t-ce,b+v*t-ce; a0=math.atan2(p0[1],p0[0]); da=(math.atan2(p1[1],p1[0])-a0+math.pi)%(2*math.pi)-math.pi
        o+=[tuple(ce+r*np.array([math.cos(a0+da*k/n),math.sin(a0+da*k/n)])) for k in range(n+1)]
    return o
def lathe(name,prof,seg=192,mat=None,vscale=None,phase=0.,sharp=40):
    """prof: [(r,z)] from bottom/inside to top. u = angle (0 = -Y, + towards +X), v = z/vscale or arc length. mat: fn(i)->slot for band i"""
    P=np.array(prof,float); n=len(P); V=[]; idx=[]
    a=np.arange(seg)/seg*2*np.pi+phase
    for r,z in P:
        if r<1e-6: idx.append([len(V)]*seg); V.append((0,0,z))
        else: k=len(V); idx.append(list(range(k,k+seg))); V+=[(r*math.sin(t),-r*math.cos(t),z) for t in a]
    F=[];M=[];UV=[]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s/=max(s[-1],1e-9); vv=P[:,1]/vscale if vscale else s
    for i in range(n-1):
        for j in range(seg):
            q=(j+1)%seg; u0,u1=(j/seg+.5)%1.0,((j+1)/seg+.5)%1.0; u1=1.0 if u1<u0 else u1
            f=[idx[i][j],idx[i][q],idx[i+1][q],idx[i+1][j]]; t=[(u0,vv[i]),(u1,vv[i]),(u1,vv[i+1]),(u0,vv[i+1])]
            if f[0]==f[1]: f=f[1:]; t=t[1:]
            elif f[2]==f[3]: f=f[:3]; t=t[:3]
            F.append(f); UV+=t; M.append(mat(i) if mat else 0)
    return mesh(name,V,F,uv=lambda vi,me: np.array(UV),mat=M,sharp=sharp)
def grid(name,X,Y,Z,U=None,Vv=None,wrap=False,sharp=None,flip=False,mat=None):
    """quad grid from 2-D coordinate arrays"""
    n,m=X.shape; V=np.stack([X,Y,Z],-1).reshape(-1,3); I=np.arange(n*m).reshape(n,m); J=np.roll(I,-1,1) if wrap else I[:,1:]; A=I if wrap else I[:,:-1]
    F=np.stack([A[:-1],J[:-1],J[1:],A[1:]],-1).reshape(-1,4); F=F[:,::-1] if flip else F
    if U is None: U,Vv=np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,n))
    uv=np.stack([U,Vv],-1).reshape(-1,2)
    if wrap:
        def f(vi,me): t=uv[vi].reshape(-1,4,2).copy(); w=(t[...,0].max(1)-t[...,0].min(1))>.5; t[w,:,0]=np.where(t[w,:,0]<.5,t[w,:,0]+1,t[w,:,0]); return t.reshape(-1,2)
        return mesh(name,V,F,uv=f,sharp=sharp,mat=mat)
    return mesh(name,V,F,uv=uv,sharp=sharp,mat=mat)
def extrude(name,outline,y0,y1,axis='y'):
    """outline in (x,z) (counter-clockwise seen from -Y), solid between y0<y1. axis='z': outline in (x,y), solid between z0<z1"""
    P=np.array(outline,float); P=P[np.hypot(*(P-np.roll(P,1,0)).T)>1e-3]; n=len(P); A=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); P=P if A>0 else P[::-1]
    if axis=='y': V=[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P]; F=[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]
    else: V=[(x,y,y0) for x,y in P]+[(x,y,y1) for x,y in P]; F=[list(range(n-1,-1,-1)),list(range(n,2*n))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
    return mesh(name,V,F,sharp=35)
def box(name,x,y,z): return extrude(name,[(x[0],y[0]),(x[1],y[0]),(x[1],y[1]),(x[0],y[1])],z[0],z[1],axis='z')
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); old=o.data; n=old.name; o.modifiers.clear(); o.data=me; bpy.data.meshes.remove(old); me.name=n; return o
def bevel(o,w=.08,seg=3,angle=32,do=True):
    m=o.modifiers.new('Bevel','BEVEL'); m.width=w*MM; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(angle); m.harden_normals=True; m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
    return apply(o) if do else o
def boolean(o,cutters,op='DIFFERENCE',solver='EXACT',do=True):
    for c in cutters if isinstance(cutters,(list,tuple)) else [cutters]:
        m=o.modifiers.new('Bool','BOOLEAN'); m.operation=op; m.object=c; m.solver=solver
    if do:
        apply(o)
        for c in cutters if isinstance(cutters,(list,tuple)) else [cutters]: me=c.data; bpy.data.objects.remove(c); (me.users==0) and bpy.data.meshes.remove(me)
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(35))
    return o
def join(name,objs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=objs[0]; o.name=name; o.data.name=name; return o
def boxuv(o,scale=20.):
    """box projection UVs (mm/scale) - a fallback, all metal shading is done in object space"""
    me=o.data; l=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); 
    for p in me.polygons:
        a=max(range(3),key=lambda k:abs(p.normal[k])); i,j=[(1,2),(0,2),(0,1)][a]
        for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; l.data[li].uv=(c[i]/MM/scale,c[j]/MM/scale)
