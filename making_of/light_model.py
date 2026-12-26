"""light_model.py - pictures for the chapter 'For Vision Pro: the model': film mesh and light mesh as wireframes, seen by Apple's 3D engine along the same path
   Blender -b vintage_lighter.blend -P making_of/light_model.py -- film <workdir>     takes the film mesh out of the scene
   python3 making_of/light_model.py wire <workdir> <usdz workdir>                      writes film.usdc and light.usdc: thin golden lines, equally thin on small and large triangles"""
import sys, os, math, numpy as np
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; what,D=a[0],a[1]
if what=='film':
    import bpy
    S=bpy.context.scene; O=bpy.data.objects; S.frame_set(127); dg=bpy.context.evaluated_depsgraph_get(); kids=lambda o: [c for k in o.children for c in [k,*kids(k)]]; R={}
    for root in ('LIGHTER','ASHTRAY'):
        M0=np.array(O[root].matrix_world.inverted()); T=[]
        for o in kids(O[root])+[O[root]]:
            if o.type!='MESH' or o.hide_render: continue
            e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); m=M0@np.array(o.matrix_world); T.append((co.reshape(-1,3)@m[:3,:3].T+m[:3,3])[t].reshape(-1,3,3)); e.to_mesh_clear()
        R[root]=np.concatenate(T).astype(np.float32); print(root,len(R[root]),'triangles',R[root].reshape(-1,3).min(0).round(4),R[root].reshape(-1,3).max(0).round(4))
    np.savez(D+'/film.npz',**R); print('DONE')
else:
    import pickle; from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf, Vt
    V=Sdf.ValueTypeNames; YAW,SEAT=36.,6.42e-3; yup=lambda p: np.stack([p[...,0],p[...,2],-p[...,1]],-1)
    Z=np.load(D+'/film.npz'); M=pickle.load(open(a[2]+'/model.pkl','rb')); PT=M['parts']; pv=np.array(M['pivot'])*1e-3; off=dict(static=0*pv,lever=0*pv,arm=pv,wheel=pv,screw=0*pv)
    light=dict(LIGHTER=np.concatenate([(p['pos']+off[p['group']]+(np.array(p['origin']) if n in('Pivot screw','Flint wheel') else 0)).reshape(-1,3,3) for n,p in PT.items() if p['group']!='ash']),ASHTRAY=np.concatenate([p['pos'].reshape(-1,3,3) for p in PT.values() if p['group']=='ash']))
    for name,src in (('film',Z),('light',light)):
        P=[]
        for k,yaw,h in (('LIGHTER',YAW,SEAT),('ASHTRAY',YAW+20,0.)): q=yup(np.asarray(src[k],np.float64)); c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); P.append(q@np.array([[c,0,-s],[0,1,0],[s,0,c]])+[0,h,0])
        P=np.concatenate(P); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1); P=P[A>1e-14]; n=(n[A>1e-14].T/A[A>1e-14]).T; A=A[A>1e-14]
        l=np.stack([np.linalg.norm(P[:,2]-P[:,1],axis=1),np.linalg.norm(P[:,0]-P[:,2],axis=1),np.linalg.norm(P[:,1]-P[:,0],axis=1)],1); C=(P*l[...,None]).sum(1)/l.sum(1)[:,None]; r=A/l.sum(1); w=np.minimum(4.2e-5,.18*r)                    # every triangle gets a golden border as real geometry: shrinking it towards the centre of its inscribed circle gives an even width
        N=len(P); I=C[:,None]+(P-C[:,None])*(1-w/r)[:,None,None]; b=np.arange(N)[:,None]*6; meshes=dict(gold=(np.concatenate([P,I],1).reshape(-1,3),np.concatenate([b+[0,1,4],b+[0,4,3],b+[1,2,5],b+[1,5,4],b+[2,0,3],b+[2,3,5]],1).reshape(-1,3),np.repeat(n,6,0)),dark=(I.reshape(-1,3),np.arange(N*3).reshape(-1,3),np.repeat(n,3,0)))
        fp=f'{D}/{name}.usdc'; os.path.exists(fp) and os.remove(fp); st=Usd.Stage.CreateNew(fp); UsdGeom.SetStageUpAxis(st,'Y'); UsdGeom.SetStageMetersPerUnit(st,1.); root=UsdGeom.Xform.Define(st,'/R'); st.SetDefaultPrim(root.GetPrim());
        for k,(X,F,nn) in meshes.items():
            g=UsdGeom.Mesh.Define(st,'/R/'+k); g.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(X.astype(np.float32))); g.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(F),3,np.int32))); g.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(F.astype(np.int32).ravel())); g.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(nn.astype(np.float32))); g.SetNormalsInterpolation('vertex'); g.CreateSubdivisionSchemeAttr('none'); g.CreateExtentAttr([Gf.Vec3f(*map(float,X.min(0))),Gf.Vec3f(*map(float,X.max(0)))])
            m=UsdShade.Material.Define(st,'/R/L_'+k); p=UsdShade.Shader.Define(st,f'/R/L_{k}/s'); p.CreateIdAttr('UsdPreviewSurface'); p.CreateInput('diffuseColor',V.Color3f).Set((.95,.60,.24) if k=='gold' else (.012,.018,.016)); p.CreateInput('emissiveColor',V.Color3f).Set((.62,.36,.12) if k=='gold' else (0,0,0)); p.CreateInput('roughness',V.Float).Set(.9); p.CreateInput('ior',V.Float).Set(1.); m.CreateSurfaceOutput().ConnectToSource(p.CreateOutput('surface',V.Token)); UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(m)
        st.GetRootLayer().Save(); print(name,N,'triangles, median edge',round(float(np.median(l))*1000,3),'mm')
