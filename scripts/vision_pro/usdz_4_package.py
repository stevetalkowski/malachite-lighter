"""Vision Pro model, step 4 - builds the animated USDZ files.   python3 usdz_4_package.py <workdir> <outdir> set|solo ...
set = lighter standing on the ashtray, solo = the lighter alone. Real size, y up, 60 pictures per second.
Look at the model and pinch: the thumb lever goes down, sparks, flame for two seconds, release, the cap snaps shut and puts the flame out. Then the model rests until the next pinch."""
import os, sys, math, pickle, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); os.environ['PXR_PLUGINPATH_NAME']=HERE+'/usd_plugin'      # teaches USD the two words Apple added: autoPlay and playbackMode
from PIL import Image
from pxr import Usd, UsdGeom, UsdShade, UsdSkel, UsdUtils, Sdf, Gf, Vt, Kind
import usdz_fire as FI, usdz_timing as TI
W,OUT=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); os.makedirs(OUT,exist_ok=True); BIG=float(os.environ.get('SCALE','1')); TEX=W+'/tex'
FILES=dict(set='Dior_Lighter_and_Ashtray',solo='Dior_Lighter'); V=Sdf.ValueTypeNames; M=pickle.load(open(W+'/model.pkl','rb')); PT=M['parts']; PLAN=json.load(open(TEX+'/plan.json')); f3=lambda a: Gf.Vec3f(*map(float,a)); d3=lambda a: Gf.Vec3d(*map(float,a))
FPS,ON,HOLD,END=60,.05,2.,2.6; NF=int(END*FPS); SEAT=6.42; OPEN,TRAVEL=92.,5.3; NOZ=np.array([-12.5,0.,70.12]); STRIKE=np.array([-10.6,-.3,73.2]); PV=np.array(M['pivot']); YAW=36.; yup=lambda p: np.stack([p[...,0],p[...,2],-p[...,1]],-1)
# ---------------- light of the flame and the sparks on the metal: thin glowing skins over the lit parts, coloured with the baked light
SKIN=[n for n in PT if n in ('Bronze dome','Bronze collar','Side plate PENGUIN','Side plate JAPAN','Burner knurl','Burner top','Burner flange','Flint tube','Snuffer strap','Snuffer cheek front','Snuffer cheek back','Snuffer cap','Snuffer ring','Rack front','Rack back','Thumb lever','Flint wheel')]
def sample(img,uv): h,w=img.shape[:2]; return img[np.clip(((1-uv[:,1])*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
def skins():
    n=1024; base=np.asarray(Image.open(f"{TEX}/{PLAN['set']['bronze']['color'][0]}").convert('RGB').resize((n,n),Image.LANCZOS)).astype(np.float32)/255.; lum=(FI.lin(base)@np.array([.2126,.7152,.0722])); tint=np.clip(lum/.30,.25,1.5)[...,None]; R={}
    pos=np.concatenate([PT[k]['pos'] for k in SKIN if PT[k]['group']=='static'])*1000; nr=np.concatenate([PT[k]['nrm'] for k in SKIN if PT[k]['group']=='static']); uv=np.concatenate([PT[k]['uv'] for k in SKIN if PT[k]['group']=='static'])
    for name,lamps,col,power in (('flame',[(NOZ+[0,0,8],.3),(NOZ+[0,0,14],1.),(NOZ+[0,0,20],.85)],(1.,.42,.12),95.),('flash',[(STRIKE,1.),(STRIKE+[-3,-9.5,2.5],.4)],(1.,.62,.20),420.)):
        L=np.load(f'{W}/bronze_{name}.npy').astype(np.float32); L=(L[...,:3].mean(-1)*(L[...,3]>.5))
        a=np.zeros(len(pos))                                                # a simple formula for the same lamps gives the scale (it was set by eye in the fire test)
        for q,w in lamps: d=np.array(q)-pos; r=np.linalg.norm(d,axis=1); a+=w*np.maximum((d*nr).sum(1)/r,0)/(r+2)**2
        l=sample(L,uv); ok=(l>np.percentile(l,60))&(a>np.percentile(a,60)); k=float(np.median(a[ok]/l[ok])); E=L*k*power; lit=np.clip(E[...,None]*tint*np.array(col),0,6); s=lit.max(-1); al=.14*np.clip(s/.10,0,1); G=lit/np.maximum(al,1e-4)[...,None]; G[s<1e-4]=0; mx=float(G.max())
        Image.fromarray(np.clip(FI.srgb(G.max(-1)/mx)*255+.5,0,255).astype('u1')).save(f'{TEX}/{name}_light.png'); Image.fromarray(np.clip(al*255+.5,0,255).astype('u1')).save(f'{TEX}/{name}_light_opacity.png'); R[name]=(s,mx*np.array(col)); print(name,'light: scale',round(k,2),'brightest',round(float(s.max()),2),'mean on lit parts',round(float(s[s>.02].mean()),3))
    return R
# ---------------- stage helpers
class Stage:
    def __init__(s,name,ver):
        s.fp=f'{W}/{name}.usdc'; os.path.exists(s.fp) and os.remove(s.fp); s.st=st=Usd.Stage.CreateNew(s.fp); UsdGeom.SetStageUpAxis(st,'Y'); UsdGeom.SetStageMetersPerUnit(st,1.); st.SetTimeCodesPerSecond(FPS); st.SetFramesPerSecond(FPS); st.SetStartTimeCode(0); st.SetEndTimeCode(NF)
        st.SetMetadata('autoPlay',False); st.SetMetadata('playbackMode','none'); s.R='/'+name; r=UsdGeom.Xform.Define(st,s.R); st.SetDefaultPrim(r.GetPrim()); Usd.ModelAPI(r).SetKind(Kind.Tokens.component); s.tris=0; s.ver=ver
        st.GetRootLayer().documentation='Christian Dior Gaudron Malachite table lighter'+(' and ashtray' if ver=='set' else '')+', real size, rebuilt from photographs. Pinch (tap) the model to strike the lighter.'
        if BIG!=1: r.AddScaleOp().Set(Gf.Vec3f(BIG))
    def xf(s,path,t=None): x=UsdGeom.Xform.Define(s.st,s.R+path); t is not None and x.AddTranslateOp().Set(d3(t)); return x
    def mesh(s,path,P,F,N=None,uv=None,mat=None,pad=0.):
        """P, N, uv per corner of F (n,3); equal corners are joined"""
        P=np.asarray(P,np.float64); g=UsdGeom.Mesh.Define(s.st,s.R+path); g.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(P.astype(np.float32))); g.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(F),3,np.int32))); g.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(np.asarray(F,np.int32).ravel())); g.CreateSubdivisionSchemeAttr('none'); g.CreateOrientationAttr('rightHanded'); g.CreateExtentAttr([f3(P.min(0)-pad),f3(P.max(0)+pad)])
        if N is not None: g.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(np.asarray(N,np.float32))); g.SetNormalsInterpolation('vertex')
        if uv is not None: UsdGeom.PrimvarsAPI(g).CreatePrimvar('st',V.TexCoord2fArray,'vertex').Set(Vt.Vec2fArray.FromNumpy(np.asarray(uv,np.float32)))
        if mat: UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(mat)
        s.tris+=len(F); return g
    def corners(s,path,pos,nrm,uv,mat):
        p,n=yup(pos),yup(nrm); key=np.c_[np.round(p*1e7),np.round(n*1e3),np.round(uv*4e4)].astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); t=inv.reshape(-1,3); q=p[ix]; ar=np.linalg.norm(np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]),axis=1); return s.mesh(path,q,t[ar>1e-14],n[ix],uv[ix],mat)
    def shader(s,path,idn): x=UsdShade.Shader.Define(s.st,path); x.CreateIdAttr(idn); return x
    def tex(s,B,ro,n,f,cs,outs,wrap,scale=None,bias=None):
        t=s.shader(f'{B}/{n}','UsdUVTexture'); t.CreateInput('file',V.Asset).Set(Sdf.AssetPath('tex/'+f)); t.CreateInput('st',V.Float2).ConnectToSource(ro); t.CreateInput('sourceColorSpace',V.Token).Set(cs); t.CreateInput('wrapS',V.Token).Set(wrap); t.CreateInput('wrapT',V.Token).Set('clamp')
        scale and t.CreateInput('scale',V.Float4).Set(Gf.Vec4f(*scale)); bias and t.CreateInput('bias',V.Float4).Set(Gf.Vec4f(*bias)); return {o:t.CreateOutput(o,V.Float3 if o=='rgb' else V.Float) for o in outs}
    def base(s,name): B=f'{s.R}/Looks/{name}'; m=UsdShade.Material.Define(s.st,B); p=s.shader(B+'/surface','UsdPreviewSurface'); m.CreateSurfaceOutput().ConnectToSource(p.CreateOutput('surface',V.Token)); r=s.shader(B+'/uv','UsdPrimvarReader_float2'); r.CreateInput('varname',V.String).Set('st'); return B,m,p,r.CreateOutput('result',V.Float2)
    def pbr(s,name,k,ior=1.5,wrap='clamp',metal=0.):
        """one picture for each property; shading, roughness and metal as separate gray pictures"""
        B,m,p,ro=s.base(name); L=PLAN[s.ver][k]; q=lambda ch: 'tex/'+L[ch][0]
        c='color' if 'color' in L else 'gray'; tint=L[c][1]; x=s.tex(B,ro,'color',L[c][0],'sRGB',('rgb',),wrap,(*tint,1) if tint else None); p.CreateInput('diffuseColor',V.Color3f).ConnectToSource(x['rgb'])
        for ch,n in (('ao','occlusion'),('rough','roughness'),('metal','metallic')):
            if ch in L: x=s.tex(B,ro,n+'_map',L[ch][0],'raw',('r',),wrap); p.CreateInput(n,V.Float).ConnectToSource(x['r'])
        if 'metal' not in L: p.CreateInput('metallic',V.Float).Set(metal)
        if 'normal' in L: x=s.tex(B,ro,'normal',L['normal'][0],'raw',('rgb',),wrap,(2,2,2,1),(-1,-1,-1,0)); p.CreateInput('normal',V.Normal3f).ConnectToSource(x['rgb'])
        p.CreateInput('ior',V.Float).Set(ior); return m
    def glow(s,name,f,mult,op=None):
        """only glows: black, rough, no reflections (ior 1)"""
        B,m,p,ro=s.base(name); p.CreateInput('diffuseColor',V.Color3f).Set((0,0,0)); p.CreateInput('roughness',V.Float).Set(1.); p.CreateInput('metallic',V.Float).Set(0.); p.CreateInput('ior',V.Float).Set(1.); c=s.tex(B,ro,'glow',f,'sRGB',('rgb',),'clamp',(*(np.ones(3)*mult).tolist(),1)); p.CreateInput('emissiveColor',V.Color3f).ConnectToSource(c['rgb'])
        if op: o=s.tex(B,ro,'cover',op,'raw',('r',),'clamp'); p.CreateInput('opacity',V.Float).ConnectToSource(o['r'])
        return m
def every(op,fn,rest):                                                      # one key per picture, and the rest position for viewers without a clock
    op.Set(rest); [op.Set(fn(f/FPS-ON),f) for f in range(NF+1)]
def switch(x,a,b,piv=(0,0,0),tr=True):                                      # visible from a to b (seconds after the press starts)
    tr and x.AddTranslateOp().Set(d3(piv)); C=x.AddScaleOp(); f0,f1=(ON+a)*FPS,(ON+b)*FPS; C.Set(Gf.Vec3f(1e-5)); [C.Set(Gf.Vec3f(v),t) for t,v in ((0,1e-5),(f0-.05,1e-5),(f0,1.),(f1-.05,1.),(f1,1e-5),(NF,1e-5))]
def build(ver,sk):
    s=Stage(FILES[ver],ver); st=s.st; g_=lambda *grp: [n for n in PT if PT[n]['group'] in grp]
    def merged(path,names,which,mat):
        q=[(PT[n]['pos'],PT[n]['nrm'],PT[n]['uv'],np.repeat(PT[n]['set']==which,3)) for n in names if (PT[n]['set']==which).any()]; s.corners(path,*[np.concatenate([a[i][a[3]] for a in q]) for i in range(3)],mat)
    china=s.pbr('Malachite_Glaze','body',ior=1.6,wrap='repeat'); gold=s.pbr('Gold_Relief','gold',wrap='repeat',metal=1.); br=s.pbr('Weathered_Bronze','bronze')
    # ---- ashtray and lighter
    if ver=='set':
        s.xf('/Ashtray').AddRotateYOp().Set(YAW+20.); merged('/Ashtray/Dish',g_('ash'),'ash_top',s.pbr('Ashtray_Glaze','ash_top',ior=1.6)); merged('/Ashtray/Underside',g_('ash'),'ash_under',s.pbr('Ashtray_White_China','ash_under')); merged('/Ashtray/Gold_Relief',g_('ash'),'ash_gold',s.pbr('Ashtray_Gold_Relief','ash_gold',metal=1.))
    LG='/Lighter'; s.xf(LG,(0,SEAT*1e-3 if ver=='set' else 0,0)).AddRotateYOp().Set(YAW); merged(LG+'/China_Body',g_('static'),'body',china); merged(LG+'/Gold_Relief',g_('static'),'gold',gold)
    merged(LG+'/Underside',g_('static'),'under',s.pbr('White_China','under'))
    merged(LG+'/Bronze_Insert',g_('static'),'bronze',br); pv=yup(PV)*1e-3
    x=s.xf(LG+'/Pivot_Screw',yup(PT['Pivot screw']['origin'])); every(x.AddRotateZOp(),lambda t: -16.*TI.ease((TI.press(t,HOLD)-.35)/.4),0.); merged(LG+'/Pivot_Screw/screw',g_('screw'),'bronze',br)
    arm=LG+'/Snuffer_Arm'; x=s.xf(arm,pv); every(x.AddRotateZOp(),lambda t: -OPEN*TI.press(t,HOLD),0.); merged(arm+'/arm',g_('arm'),'bronze',br)
    seen=[0.]
    def wheel(t):                                                           # the ratchet: the wheel turns with the arm on the way down and stays there; 16 teeth in all, so the end looks like the beginning
        a=OPEN*TI.press(t,HOLD); seen[0]=max(seen[0],a) if t>0 else 0.; extra=(16*360/62-OPEN)*TI.ease((t-HOLD)/TI.SNAP); return -(seen[0]+extra-a)
    x=s.xf(arm+'/Flint_Wheel',yup(PT['Flint wheel']['origin'])); every(x.AddRotateZOp(),wheel,0.); merged(arm+'/Flint_Wheel/wheel',g_('wheel'),'bronze',br)
    lev=LG+'/Thumb_Lever'; x=s.xf(lev); every(x.AddTranslateOp(),lambda t: Gf.Vec3d(0,-TRAVEL*1e-3*TI.press(t,HOLD),0),Gf.Vec3d(0)); merged(lev+'/lever',g_('lever'),'bronze',br)
    # ---- light on the metal
    a,b=next(t for t in np.arange(0,1,1/240) if TI.flame(t,HOLD)>.3),next(t for t in np.arange(HOLD,HOLD+1,1/240) if TI.flame(t,HOLD)<.3)
    for name,lift,t0,t1 in (('flame',5e-5,a,b),('flash',9e-5,2/24,4/24)):
        lum,mx=sk[name]; mt=s.glow(name.capitalize()+'_Light',name+'_light.png',mx,name+'_light_opacity.png')
        for grp,par in (('static',LG),('arm',arm),('lever',lev),('wheel',arm+'/Flint_Wheel')):
            nn=[n for n in SKIN if PT[n]['group']==grp]; pos,nr,uv=[np.concatenate([PT[n][k] for n in nn]) for k in ('pos','nrm','uv')]; l=sample(lum,uv).reshape(-1,3).max(1); on=np.repeat(l>(.02 if name=='flame' else .06),3)
            if on.sum()<30: continue
            switch(s.xf(f'{par}/{name.capitalize()}_Light'),t0,t1,tr=False); s.corners(f'{par}/{name.capitalize()}_Light/skin',(pos+nr*lift)[on],nr[on],uv[on],mt)
    # ---- flame
    Tq=np.load(W+'/flame_table.npz') if os.path.exists(W+'/flame_table.npz') else None; T,HW=(Tq['T'],Tq['HW']) if Tq else FI.film_flame(HERE+'/flame_pictures'); P,N,U,F,CM,y,_=FI.shells(T,HW,TEX); fm=s.glow('Flame','flame.png',3.2*CM,'flame_opacity.png'); nz=yup(NOZ)*1e-3; FL=LG+'/Flame'; x=s.xf(FL,nz); C=x.AddScaleOp(); z=lambda t: (lambda q: Gf.Vec3f(.35*q+.65,q,.35*q+.65) if q>.01 else Gf.Vec3f(1e-4))(TI.flame(t,HOLD)); every(C,z,Gf.Vec3f(1e-4))
    SR=UsdSkel.Root.Define(st,s.R+FL+'/rig'); SK=UsdSkel.Skeleton.Define(st,s.R+FL+'/rig/skeleton'); AN=UsdSkel.Animation.Define(st,s.R+FL+'/rig/skeleton/sway'); J=9; jy=np.linspace(y[0],y[-1],J); names=['/'.join(f'j{a}' for a in range(k+1)) for k in range(J)]; tm=lambda v: Gf.Matrix4d(1.).SetTranslate(d3(v))
    SK.CreateJointsAttr(names); SK.CreateBindTransformsAttr([tm((0,q,0)) for q in jy]); SK.CreateRestTransformsAttr([tm((0,q-(jy[k-1] if k else 0),0)) for k,q in enumerate(jy)]); AN.CreateJointsAttr(names); AN.CreateRotationsAttr([Gf.Quatf(1,0,0,0)]*J); AN.CreateScalesAttr([Gf.Vec3h(1,1,1)]*J); UsdSkel.BindingAPI.Apply(SK.GetPrim()).CreateAnimationSourceRel().SetTargets([AN.GetPath()]); tr=AN.CreateTranslationsAttr(); hj=(jy-jy[0])/(jy[-1]-jy[0])
    for f in range(NF+1): t=f/FPS-ON; q=np.array([FI.sway(max(t,0),h,TI.gust(t,HOLD)) for h in hj])+np.stack([0*jy,jy,0*jy],-1); tr.Set(Vt.Vec3fArray.FromNumpy((q-np.vstack([[0,0,0],q[:-1]])).astype(np.float32)),f)
    g=s.mesh(FL+'/rig/shells',P,F,N,U,fm,pad=.004); ji=np.clip(np.searchsorted(jy,P[:,1],side='right')-1,0,J-2); jw=np.clip((P[:,1]-jy[ji])/(jy[1]-jy[0]),0,1); b=UsdSkel.BindingAPI.Apply(g.GetPrim()); b.CreateSkeletonRel().SetTargets([SK.GetPath()]); b.CreateJointIndicesPrimvar(False,2).Set(Vt.IntArray.FromNumpy(np.stack([ji,ji+1],-1).ravel().astype(np.int32))); b.CreateJointWeightsPrimvar(False,2).Set(Vt.FloatArray.FromNumpy(np.stack([1-jw,jw],-1).ravel().astype(np.float32))); b.CreateGeomBindTransformAttr(Gf.Matrix4d(1.))
    # ---- sparks: one ready-made mesh per picture of the film
    FI.heat_picture(TEX); sm=s.glow('Sparks','spark.png',3.2); s.xf(LG+'/Sparks')
    for q in M['sparks']:
        c=yup(np.array(q['c'],float))*1e-3; P=yup(np.asarray(q['V'],float))*1e-3-c; F=np.array([(f[0],f[i],f[i+1]) for f in q['F'] for i in range(1,len(f)-1)]); u=np.stack([np.clip(np.asarray(q['H'])/1.7,0,1)*.996+.002,np.full(len(P),.5)],-1); k=q['k']; switch(s.xf(f'{LG}/Sparks/picture_{k}'),k/24,(k+1)/24,c); s.mesh(f'{LG}/Sparks/picture_{k}/burst',P,F,None,u,sm)
    # ---- the pinch
    B=s.R+'/Pinch_to_Light'; be=st.DefinePrim(B,'Preliminary_Behavior'); tp=st.DefinePrim(B+'/Pinch','Preliminary_Trigger'); ac=st.DefinePrim(B+'/Strike','Preliminary_Action'); U_=Sdf.VariabilityUniform
    be.CreateRelationship('triggers',False).SetTargets([tp.GetPath()]); be.CreateRelationship('actions',False).SetTargets([ac.GetPath()]); be.CreateAttribute('exclusive',V.Bool,False,U_).Set(False); tp.CreateAttribute('info:id',V.Token,False,U_).Set('TapGesture'); tp.CreateRelationship('affectedObjects',False).SetTargets([s.R]); ac.CreateAttribute('info:id',V.Token,False,U_).Set('StartAnimation'); ac.CreateAttribute('multiplePerformOperation',V.Token,False,U_).Set('ignore'); ac.CreateRelationship('affectedObjects',False).SetTargets([s.R])
    for k,ty,v in (('start',V.Double,0.),('duration',V.Double,0.),('reversed',V.Bool,False),('reverses',V.Bool,False),('animationSpeed',V.Double,1.)): ac.CreateAttribute(k,ty,False,U_).Set(v)
    st.GetRootLayer().Save(); fp=f"{OUT}/{FILES[ver]}{'' if BIG==1 else f'_x{BIG:g}'}.usdz"; os.path.exists(fp) and os.remove(fp); cwd=os.getcwd(); os.chdir(W); ok=UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(os.path.basename(s.fp)),fp); os.chdir(cwd); print(ver,'package',ok,os.path.basename(fp),f'{os.path.getsize(fp)/2**20:.1f} MiB',s.tris,'triangles',f'{END:g} s')
if __name__=='__main__':
    sk=skins(); [build(v,sk) for v in (sys.argv[3:] or ['set','solo'])]
