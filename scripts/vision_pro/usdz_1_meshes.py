"""Vision Pro model, step 1 - light meshes, texture layout, sparks.
  Blender -b vintage_lighter.blend -P scripts/vision_pro/usdz_1_meshes.py -- <workdir>
Writes low.blend (for the bakes) and model.pkl (for the package). The film scene itself is only read."""
import bpy, bmesh, sys, os, math, pickle, time, numpy as np
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(HERE)); import parts as P, burst, fx, relief as R
OUT=sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT,exist_ok=True); S=bpy.context.scene; D=bpy.data; MM=.001; T0=time.time()
root,ash,piv,lv=[D.objects[n] for n in ('LIGHTER','ASHTRAY','Snuffer pivot','Lever slide')]
def say(*a): print(f'[{time.time()-T0:5.1f}s]',*a,flush=True)
def arr(c,attr,n=1,ty=np.float32): a=np.empty(len(c)*n,ty); c.foreach_get(attr,a); return a.reshape(-1,n) if n>1 else a
tris=lambda o: (o.data.calc_loop_triangles(),len(o.data.loop_triangles))[1]
# ---------------- sparks: the seven pictures of the strike, stopped by the metal exactly as in the film
SPK=[]
for g in burst.STAGES:
    B=burst.Burst(11+g['k'],1.5,fx.metal(root,881+g['k'])); V,F,H=burst.tubes(*B.stage(g),sides=4); SPK.append(dict(k=g['k'],c=g['c'],r=g['r'],V=V,F=F,H=H,light=g['light']))
say('sparks',[sum(len(f)-2 for f in s['F']) for s in SPK]); S.frame_set(1)
# ---------------- copies of all parts, same places and materials
for o in list(D.collections['Spark and flame'].all_objects)+list(D.collections['Studio'].all_objects):
    if o.type=='MESH': D.objects.remove(o)
LOW=D.collections.new('Low'); S.collection.children.link(LOW); L={}; HIGH={}
for c in ('Lighter','Ashtray'):
    for o in list(D.collections[c].all_objects):
        if o.type!='MESH': continue
        q=o.copy(); q.data=o.data.copy(); q.name='L '+o.name; LOW.objects.link(q); L[o.name]=q; HIGH[o.name]=o; o.hide_render=True
        mi=arr(q.data.polygons,'material_index',1,np.int32); bad=np.array([m is None for m in q.data.materials])[np.minimum(mi,len(q.data.materials)-1)]
        if bad.any(): say('faces without material',o.name,int(bad.sum())); mi[bad]=0; q.data.polygons.foreach_set('material_index',mi)
def swap(o,me): old=o.data; me.name=old.name+' low'; o.data=me; D.meshes.remove(old)
def relathe(name,seg0,seg1,tol=.005,flip=False):
    """turned part with fewer columns and rows; the normals of the fine profile are kept, so reflections stay the same"""
    o=L[name]; me=o.data; v=arr(me.vertices,'co',3)*1000; st=[]; i=0
    while i<len(v): st.append(i); i+=1 if math.hypot(v[i,0],v[i,1])<1e-4 else seg0
    n=len(st); assert len(me.polygons)==(n-1)*seg0,(name,len(me.polygons),n,seg0); Q=np.array([(math.hypot(*v[i,:2]),v[i,2]) for i in st]); mi=arr(me.polygons,'material_index',1,np.int32).reshape(n-1,seg0)[:,0]
    ls,lt=arr(me.polygons,'loop_start',1,np.int32),arr(me.polygons,'loop_total',1,np.int32); vi=arr(me.loops,'vertex_index',1,np.int32); cn=arr(me.corner_normals,'vector',3); uv=arr(me.uv_layers['UVMap'].data,'uv',2); N=np.zeros((n-1,2,2)); W=np.zeros((n-1,2))
    for b in range(n-1):
        for k in (0,1): l=next(q for q in range(ls[b*seg0],ls[b*seg0]+lt[b*seg0]) if vi[q]==st[b+k]); N[b,k]=(-cn[l,1],cn[l,2]); W[b,k]=uv[l,1]
    keep={0,n-1}|{b for b in range(1,n-1) if mi[b]!=mi[b-1] or np.hypot(*(N[b-1,1]-N[b,0]))>.05}
    def dp(a,b):
        if b-a<2: return
        d=Q[b]-Q[a]; w=Q[a+1:b]-Q[a]; u=np.clip((w@d)/max(d@d,1e-12),0,1); e=np.hypot(*(w-u[:,None]*d).T); k=int(e.argmax())
        if e[k]>tol: keep.add(a+1+k); dp(a,a+1+k); dp(a+1+k,b)
    K=sorted(keep); [dp(a,b) for a,b in zip(K[:-1],K[1:])]; K=sorted(keep); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; a=np.arange(seg1)/seg1*2*np.pi; V=[]; idx=[]
    for k in K:
        r,z=Q[k]
        if r<1e-4: idx.append([len(V)]*seg1); V.append((0,0,z))
        else: idx.append(list(range(len(V),len(V)+seg1))); V+=[(r*math.sin(t),-r*math.cos(t),z) for t in a]
    F=[];U=[];NN=[];M=[];ST=[]
    for i,(p,q) in enumerate(zip(K[:-1],K[1:])):
        na,nb=N[p,0],N[q-1,1]; va,vb=W[p,0],W[q-1,1]
        for j in range(seg1):
            j2=(j+1)%seg1; c=[(i,j,0),(i,j+1,0),(i+1,j+1,1),(i+1,j,1)]; f=[idx[i][j],idx[i][j2],idx[i+1][j2],idx[i+1][j]]
            if f[0]==f[1]: c,f=c[1:],f[1:]
            elif f[2]==f[3]: c,f=c[:3],f[:3]
            if flip: c,f=c[::-1],f[::-1]                                     # Blender shows both sides of a face, a headset only the front
            F.append(f); M.append(int(mi[p]))
            for (_,jj,e) in c: t=jj/seg1*2*np.pi; nr=(na,nb)[e]*(-1 if flip else 1); NN.append((nr[0]*math.sin(t),-nr[0]*math.cos(t),nr[1])); w=(jj/seg1+.5); w=w-1 if j/seg1+.5>=1. else w; U.append((w,(va,vb)[e])); ST.append((jj/seg1,(s[p],s[q])[e]))
    m2=D.meshes.new(name); m2.from_pydata((np.array(V)*MM).tolist(),[],F); [m2.materials.append(m) for m in me.materials]; m2.polygons.foreach_set('material_index',np.array(M,np.int32)); m2.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(U,np.float32).ravel()); m2.uv_layers.new(name='bake')
    m2.shade_smooth(); m2.normals_split_custom_set(NN); swap(o,m2); return o,np.array(ST),Q,s,np.array(M)
def loops(o): me=o.data; vi=arr(me.loops,'vertex_index',1,np.int32); return arr(me.vertices,'co',3)[vi]*1000,np.repeat(np.arange(len(me.polygons)),arr(me.polygons,'loop_total',1,np.int32))
def setuv(o,uv): me=o.data; l=me.uv_layers.get('bake') or me.uv_layers.new(name='bake'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel()); me.uv_layers.active=l
def decimate(name,n,sharp=None,seam=False,like=False,flip=False):
    o=L[name]
    if flip:
        for q in (o,HIGH[name]): bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(q.data); bm.free()
    if seam:                                                                 # cut along x = 0, so the strip can be opened there
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-7,plane_co=(0,0,0),plane_no=(1,0,0)); bm.to_mesh(o.data); bm.free()
    if o.data.has_custom_normals: o.data.attributes.remove(o.data.attributes['custom_normal']) if 'custom_normal' in o.data.attributes else None
    m=o.modifiers.new('d','DECIMATE'); m.ratio=n/tris(o); m.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); swap(o,me); me=o.data
    if seam:                                                                 # decimation may pull vertices off the cut: cut again
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-7,plane_co=(0,0,0),plane_no=(1,0,0)); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.shade_smooth(); 
    if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    if like:                                                                 # soft shapes: borrow the normals of the fine mesh
        h=HIGH[name].data; h.calc_loop_triangles(); vv=arr(h.vertices,'co',3); t=arr(h.loop_triangles,'vertices',3,np.int32); vn=arr(h.vertex_normals,'vector',3); tr=BVHTree.FromPolygons(vv.tolist(),t.tolist(),all_triangles=True); NV=[]
        for q in me.vertices:
            p,_,i,_=tr.find_nearest(q.co); a,b,c=vv[t[i]]; p=np.array(p); T=np.stack([b-a,c-a],1); w=np.linalg.lstsq(T,p-a,rcond=None)[0]; w=np.clip([1-w.sum(),*w],0,1); e=w@vn[t[i]]; NV.append(e/np.linalg.norm(e))
        me.normals_split_custom_set_from_vertices(NV)
    return o
# ---------------- china
SET={}                                                                       # which picture every material of a part is baked into
o,ST,Q,s,mi=relathe('China body',256,128); co,fi=loops(o); up=mi[fi]!=2; s0,s1=ST[up,1].min(),ST[up,1].max(); U=np.stack([ST[:,0],(ST[:,1]-s0)/(s1-s0)],-1); U[~up]=co[~up,:2]/47.4+.5; setuv(o,U); SET['China body']={'White china':'under','*':'body'}; BODY=(2*np.pi*23.8,float(s1-s0))
o,ST,Q,s,mi=relathe('Ashtray china',320,160,.006); co,fi=loops(o); U=co[:,:2]/103.+.5; o.data.uv_layers['UVMap'].data.foreach_set('uv',((co[:,:2]+52)/104).astype(np.float32).ravel()); setuv(o,U); SET['Ashtray china']={'White china (ashtray)':'ash_under','*':'ash_top'}
# ---------------- gold relief: real relief stays, the finest forms go into a normal map
def wrap(co,fi,ax=lambda c: np.arctan2(c[:,0],-c[:,1])):
    a=ax(co); n=fi.max()+1; cnt=np.bincount(fi,minlength=n)[:,None]; cen=np.stack([np.bincount(fi,co[:,k],n) for k in range(3)],-1)/cnt; m=ax(cen)[fi]; return m+(a-m+np.pi)%(2*np.pi)-np.pi,m
GW,GH=4096,512; px=lambda x,y: np.stack([np.asarray(x)/GW,np.asarray(y)/GH],-1)
o=decimate('Gold line band',26000,seam=True); co,fi=loops(o); a,_=wrap(co,fi); setuv(o,px((a/(2*np.pi)+.5)*GW,8+(co[:,2]-36.6)*27.4)); z=co[:,2]; say('band',z.min(),z.max(),'px',8+(z.max()-36.6)*27.4)
for i,ad in enumerate((45,225)): o=decimate(f'Dior monogram {i+1}',4500); co,fi=loops(o); a=(np.arctan2(co[:,0],-co[:,1])-math.radians(ad)+np.pi)%(2*np.pi)-np.pi; setuv(o,px(200+i*400+a*23.8*56,374+(co[:,2]-51.55)*56))
Qs=np.array(R.spline(P.ASH_IN,12))[::-1]; k=np.r_[True,np.diff(Qs[:,0])>1e-6]; Qs=Qs[k]; ss=np.r_[0,np.cumsum(np.hypot(*np.diff(Qs,axis=0).T))]; arc=lambda r: np.interp(r,Qs[:,0],ss)
o=decimate('Ashtray line band',30000,seam=True,flip=True); co,fi=loops(o); a,m=wrap(co,fi); t=arc(np.hypot(co[:,0],co[:,1]))-arc(38.1); half=(m>0); setuv(o,px(6+(a+np.pi-half*np.pi)*38.1*27.1,(128+half*256)+t*27.1)); say('ash band',t.min(),t.max(),'px up to',float((6+np.pi*38.1*27.1)))
for i,ad in enumerate((20.5,200.5)): o=decimate(f'Ashtray monogram {i+1}',4000); co,fi=loops(o); f=(np.arctan2(co[:,1],co[:,0])-math.radians(ad)+np.pi)%(2*np.pi)-np.pi; t=arc(np.hypot(co[:,0],co[:,1]))-arc(48.75); setuv(o,px(3680-f*48.75*56,(128+i*256)+t*56))
for n in L:
    if 'band' in n or 'monogram' in n: SET[n]={'*':'ash_gold' if n.startswith('Ash') else 'gold'}
# ---------------- metal parts: one common picture
relathe('Bronze collar',256,128,flip=True); relathe('Burner top',96,56,.004); relathe('Return post',80,48,.004); decimate('Bronze dome',16000,like=True); decimate('Burner flange',3500,sharp=35); decimate('Regulator screw',4500,sharp=38)
MET=[n for n in L if n not in SET]; [SET.__setitem__(n,{'*':'bronze'}) for n in MET]
def strip(name,k=1):
    """turned parts: opened to a strip in millimetres, long ones in k pieces"""
    o=L[name]; me=o.data; uv=arr(me.uv_layers['UVMap'].data,'uv',2); co,fi=loops(o); r=np.hypot(co[:,0],co[:,1]); z=co[:,2]; 
    q=np.unique(np.c_[np.round(uv[:,1],5),r,z],axis=0); ln=np.sum(np.hypot(np.diff(q[:,1]),np.diff(q[:,2]))) if len(q)<4000 else 0; pr={}
    for a,b,c in zip(np.round(uv[:,1],5),r,z): pr[a]=(b,c)
    y=np.array([pr[a] for a in sorted(pr)]); ln=float(np.hypot(*np.diff(y,axis=0).T).sum()); n=fi.max()+1; uc=np.bincount(fi,uv[:,0],n)/np.bincount(fi,minlength=n); p=np.clip((uc*k).astype(int),0,k-1)[fi]; C=2*np.pi*r.max(); setuv(o,np.stack([(uv[:,0]-p/k)*C,uv[:,1]*ln+p*(ln+1.)],-1)/200)
def cyl(name,ax,k=1):
    """toothed wheels: rim as a strip, the two faces flat"""
    o=L[name]; co,fi=loops(o); a_,b_=[i for i in range(3) if i!=ax]; nr=arr(o.data.polygons,'normal',3)[fi]; flat=np.abs(nr[:,ax])>.85; an=lambda c: np.arctan2(c[:,b_],c[:,a_]); a,m=wrap(co,fi,an); r=np.hypot(co[:,a_],co[:,b_]).max(); p=np.clip(((m/(2*np.pi)+.5)*k).astype(int),0,k-1); w=np.ptp(co[:,ax])+1
    U=np.stack([(a+np.pi-p*2*np.pi/k)*r,co[:,ax]+p*w],-1); U[flat]=co[flat][:,[a_,b_]]+np.array([0,-20.])+np.where(nr[flat][:,[ax]]>0,2.5*r,0)*np.array([1,0]); setuv(o,U/200)
STR={'Bronze collar':4,'Burner top':1,'Return post':1,'Flint tube':1,'Flint':1,'Snuffer cap':1,'Snuffer ring':1,'Rubber seal':1,'Wheel hub':1,'Pivot axle':1,'Return plunger':1}
[strip(n,k) for n,k in STR.items()]; cyl('Flint wheel',1,1); cyl('Burner knurl',2,1)
def edit(names):
    bpy.ops.object.select_all(action='DESELECT'); [L[n].select_set(True) for n in names]; bpy.context.view_layer.objects.active=L[names[0]]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
SM=[n for n in MET if n not in STR and n not in ('Flint wheel','Burner knurl')]
for n in SM: l=L[n].data.uv_layers; l.active=l.get('bake') or l.new(name='bake')
edit(SM); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0005,area_weight=.2,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); say('unwrapped')
def join(name,most=3):
    """single triangles that the unwrapping left over are unfolded next to their neighbour: tiny islands pick up colours that are not theirs"""
    o=L[name]; me=o.data; vi=arr(me.loops,'vertex_index',1,np.int32).reshape(-1,3); X=arr(me.vertices,'co',3).astype(float); lay=me.uv_layers['bake']; U=arr(lay.data,'uv',2).astype(float).reshape(-1,3,2); E={}
    for f,v in enumerate(vi.tolist()):
        for k in range(3): E.setdefault(frozenset((v[k],v[(k+1)%3])),[]).append((f,k))
    same=lambda f,k,g,l: all(np.abs(U[f,(k+a)%3]-U[g,(l+b)%3]).max()<1e-6 for a,b in ((0,1),(1,0)))
    def islands():
        P_=list(range(len(vi)))
        def find(a):
            while P_[a]!=a: P_[a]=P_[P_[a]]; a=P_[a]
            return a
        for q in E.values():
            if len(q)==2 and same(*q[0],*q[1]): P_[find(q[0][0])]=find(q[1][0])
        r=np.array([find(a) for a in range(len(vi))]); return r,np.bincount(r,minlength=len(vi))
    done=0
    for _ in range(4):
        r,n=islands(); tiny=[f for f in range(len(vi)) if n[r[f]]<=most]
        if not tiny: break
        for f in tiny:
            best=None
            for k in range(3):
                q=E[frozenset((vi[f,k],vi[f,(k+1)%3]))]
                if len(q)!=2: continue
                g,l=next(a for a in q if a[0]!=f); ln=np.linalg.norm(X[vi[f,k]]-X[vi[f,(k+1)%3]])
                if n[r[g]]>most and (best is None or ln>best[0]): best=(ln,k,g,l)
            if best is None: continue
            ln,k,g,l=best; a3,b3,c3=X[vi[f,k]],X[vi[f,(k+1)%3]],X[vi[f,(k+2)%3]]; ua,ub,uo=U[g,(l+1)%3],U[g,l],U[g,(l+2)%3]; e=(b3-a3)/ln; al=(c3-a3)@e; h=np.linalg.norm(c3-a3-al*e); eu=(ub-ua)/ln; pe=np.array([-eu[1],eu[0]]); pe*=-np.sign((uo-ua)@pe); uc=ua+eu*al+pe*h
            T=np.array([ua,ub,uc]); m=T.mean(0); near=np.flatnonzero((r==r[g])&(np.abs(U.mean(1)-m).max(1)<.05)); S_=np.array([m*.9+.1*p for p in T]+[m]+[(T[a]+T[b])/2*.9+m*.1 for a,b in ((0,1),(1,2),(2,0))]); hit=False
            for j in near:
                A_,B_,C_=U[j]; d=(B_[0]-A_[0])*(C_[1]-A_[1])-(B_[1]-A_[1])*(C_[0]-A_[0])
                if abs(d)<1e-16: continue
                w1=((S_[:,0]-A_[0])*(C_[1]-A_[1])-(S_[:,1]-A_[1])*(C_[0]-A_[0]))/d; w2=((B_[0]-A_[0])*(S_[:,1]-A_[1])-(B_[1]-A_[1])*(S_[:,0]-A_[0]))/d
                if ((w1>.01)&(w2>.01)&(w1+w2<.99)).any(): hit=True; break
            if hit: continue
            U[f,k],U[f,(k+1)%3],U[f,(k+2)%3]=ua,ub,uc; r[f]=r[g]; done+=1
    lay.data.foreach_set('uv',U.astype(np.float32).ravel()); r,n=islands(); say(name,'leftover triangles joined',done,'islands now',len(np.unique(r)),'tiny',int((n[np.unique(r)]<=most).sum()))
[join(n) for n in ('Bronze dome','Burner flange','Regulator screw')]
# the dome is curved both ways: a flat projection squeezes its picture up to twelve times in one direction, so its pieces are unfolded with the least stretch instead
edit(['Bronze dome']); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.seams_from_islands(mark_seams=True,mark_sharp=False); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',fill_holes=False,correct_aspect=False,margin=.002,iterations=60,no_flip=True); bpy.ops.object.mode_set(mode='OBJECT'); say('dome unfolded')
edit(MET); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
LESS={'Pivot axle':.25,'Wheel hub':.4,'Return plunger':.6,'Flint tube':.7,'Lever carriage':.75,'Ratchet spring':.6,'Ratchet spring.001':.6,'Flint':.8,'Rubber seal':1.2,'Regulator screw':1.2,'Side plate PENGUIN':1.25,'Side plate JAPAN':1.25,'Thumb lever':1.1}
for n,k in LESS.items(): u=L[n].data.uv_layers['bake'].data; u.foreach_set('uv',arr(u,'uv',1) if False else (np.array([c for q in u for c in q.uv],np.float32)*k))      # hidden parts get fewer pixels, the engraved plates more
plain=D.materials.new('Plain'); KEEP={n:list(L[n].data.materials) for n in MET}; [L[n].data.materials.__setitem__(i,plain) for n in MET for i in range(len(KEEP[n]))]      # Blender 5.3 squeezes every piece it rotates by the proportions of the picture in its material: pack without one
edit(MET); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=.0016,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); [L[n].data.materials.__setitem__(i,m) for n in MET for i,m in enumerate(KEEP[n])]; D.materials.remove(plain); say('packed')
# ---------------- report and save
A3=A2=0
for n in MET:
    me=L[n].data; me.calc_loop_triangles(); t=arr(me.loop_triangles,'loops',3,np.int32); co,_=loops(L[n]); uv=arr(me.uv_layers['bake'].data,'uv',2); p=co[t]; a3=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()/2; q=uv[t]; e,f=q[:,1]-q[:,0],q[:,2]-q[:,0]; a2=np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]).sum()/2; A3+=a3; A2+=a2
say(f'metal {A3:.0f} mm2, picture used {A2*100:.0f} %, {math.sqrt(A2/A3)*4096:.1f} px/mm at 4096')
S.frame_set(1); bpy.context.view_layer.update(); inv=lambda o: np.linalg.inv(np.array(o.matrix_world)); MO={}
wheel,screw=HIGH['Flint wheel'],HIGH['Pivot screw']; FR={'static':inv(root),'arm':inv(piv),'lever':inv(lv),'ash':inv(ash)}; tot={}
for n,o in L.items():
    g={root:'static',piv:'arm',lv:'lever',ash:'ash'}[o.parent]; X=FR[g]@np.array(o.matrix_world); org=None
    if n in ('Flint wheel','Pivot screw'): org=X[:3,3].copy(); g={'Flint wheel':'wheel','Pivot screw':'screw'}[n]; X[:3,3]=0
    me=o.data; me.calc_loop_triangles(); t=arr(me.loop_triangles,'loops',3,np.int32); tp=arr(me.loop_triangles,'polygon_index',1,np.int32); vi=arr(me.loops,'vertex_index',1,np.int32); co=arr(me.vertices,'co',3).astype(float); nr=arr(me.corner_normals,'vector',3).astype(float); uv=arr(me.uv_layers['bake'].data,'uv',2); mt=arr(me.polygons,'material_index',1,np.int32)[tp]; names=[m.name if m else '' for m in me.materials]
    st=np.array([SET[n].get(names[k],SET[n]['*']) for k in range(len(names))])[mt]; l=t.ravel(); MO[n]=dict(group=g,origin=org,pos=(co@X[:3,:3].T+X[:3,3])[vi[l]],nrm=(nr@np.linalg.inv(X[:3,:3]))[l],uv=uv[l],set=st); tot[g]=tot.get(g,0)+len(t)
say('triangles',tot,'sum',sum(tot.values())); D.objects['L Flint wheel']
pickle.dump(dict(parts=MO,sparks=SPK,sets=SET,body=BODY,pivot=(P.PV[0],0.,P.PV[1])),open(OUT+'/model.pkl','wb')); S['sets']=str(SET); bpy.ops.wm.save_as_mainfile(filepath=OUT+'/low.blend',copy=True,compress=False); say('saved')
