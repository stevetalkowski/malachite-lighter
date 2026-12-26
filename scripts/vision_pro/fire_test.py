"""flame_usd.py <cards dir> <out dir>  - test file: film flame as (A) a picture sequence on cards, (B) a real 3D body with the film's colours; sparks as flying 3D streaks. Y up, metres."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import sys, os, math, numpy as np
from PIL import Image
from pxr import Usd, UsdGeom, UsdShade, UsdSkel, Sdf, Gf, Vt, UsdUtils
src,out=sys.argv[1:3]; os.makedirs(out+'/tex',exist_ok=True); L=48; F=12; COLS,ROWS=8,6; CW,CH=256,512
sys.path.insert(0,(HOME+'/scripts'))
lin=lambda x: np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x: np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def seq(k): return [np.asarray(Image.open(f'{src}/{k}/{i:03d}.png')).astype(np.float32)/(65535. if Image.open(f'{src}/{k}/{i:03d}.png').mode.startswith('I') else 255.) for i in range(L+F)]
def loop(q):                                                             # the end melts into the beginning
    q=[lin(x[...,:3]) for x in q]; return [q[i]*((i+.5)/F)+q[i+L]*(1-(i+.5)/F) if i<F else q[i] for i in range(L)]
def save(a,fp): Image.fromarray(np.clip(a*255+.5,0,255).astype('u1')).save(fp)
opac=lambda c: np.clip(c.max(-1)*1.15,0,1)**.8*.92                        # how much of the room behind the flame is covered
for k in ('front','side'):
    q=loop(seq(k)); A=np.zeros((ROWS*CH,COLS*CW,3),np.float32)
    for i,x in enumerate(q): A[(i//COLS)*CH:(i//COLS+1)*CH,(i%COLS)*CW:(i%COLS+1)*CW]=x
    save(srgb(A),f'{out}/tex/flame_{k}.png'); save(np.repeat(opac(A)[...,None],3,-1),f'{out}/tex/flame_{k}_opacity.png'); print(k,A.shape,'max',A.max())
# ---- colours of the 3D body: the film flame, straightened out, as a table  (across = centre..edge, up = foot..tip)
fr=[lin(x[...,:3]) for x in seq('front')+seq('side')]; NQ,NH=64,256; T=np.zeros((NH,NQ,3)); W=np.zeros(NH); HW=np.zeros(NH); mm=34./CH; rows=[CH-1-(2.+25.*(j+.5)/NH*1.04-.5)/mm for j in range(NH)]
for x in fr:
    for j,y in enumerate(rows):
        y0=int(np.clip(y,0,CH-2)); w=np.clip(y-y0,0,1); L_=x[y0]*(1-w)+x[y0+1]*w; m=np.where(L_.max(-1)>.004)[0]
        if len(m)<2: continue
        a,b=m[0]-.5,m[-1]+.5; c,h=(a+b)/2,(b-a)/2; q=np.linspace(0,1,NQ); s=np.arange(CW)
        T[j]+=np.stack([(np.interp(c+q*h,s,L_[:,k])+np.interp(c-q*h,s,L_[:,k]))/2 for k in range(3)],-1); W[j]+=1; HW[j]+=h*mm
T/=np.maximum(W,1)[:,None,None]; HW=np.where(W>0,HW/np.maximum(W,1),0); T[:,-1]=0; T=T*np.clip(W/len(fr),0,1)[:,None,None]
save(srgb(np.clip(T[::-1]/np.maximum(opac(T[::-1]),1e-3)[...,None],0,1)),out+'/tex/body.png'); save(np.repeat(opac(T[::-1])[...,None],3,-1),out+'/tex/body_opacity.png'); print('radius mm',np.round(HW[::32],2))
# ---- stage
V=Sdf.ValueTypeNames; TY=dict(f=V.Float,v2=V.Float2,v3=V.Float3,c3=V.Color3f,s=V.String,i=V.Int,b=V.Bool,a=V.Asset)
st=Usd.Stage.CreateNew(out+'/flame_test.usdc'); UsdGeom.SetStageUpAxis(st,'Y'); UsdGeom.SetStageMetersPerUnit(st,1.); FPS=60; st.SetTimeCodesPerSecond(FPS); st.SetFramesPerSecond(FPS); DUR=4.; st.SetStartTimeCode(0); st.SetEndTimeCode(DUR*FPS)
root=UsdGeom.Xform.Define(st,'/Test'); st.SetDefaultPrim(root.GetPrim())
class Mat:
    def __init__(s,name): s.m=UsdShade.Material.Define(st,f'/Test/Looks/{name}'); s.k=0
    def n(s,id_,o='f',outs=('out',),**I):
        s.k+=1; sh=UsdShade.Shader.Define(st,s.m.GetPath().AppendChild(f'n{s.k:02d}_'+id_.split('_')[1])); sh.CreateIdAttr('ND_'+id_)
        for k,(t,v) in I.items():
            i=sh.CreateInput(k,TY[t])
            if isinstance(v,UsdShade.Output): i.ConnectToSource(v)
            else:
                i.Set(Sdf.AssetPath(v) if t=='a' else v)
                if t in 'bsai': i.GetAttr().SetVariability(Sdf.VariabilityUniform)      # switches, file names and spaces are fixed values; Quick Look on Vision Pro insists on it
        r=[sh.CreateOutput(q,TY[o]) if o in TY else sh.CreateOutput(q,V.Token) for q in outs]; return r[0] if len(r)==1 else r
    def mul(s,a,b): return s.n('multiply_float',in1=('f',a),in2=('f',b))
    def add(s,a,b): return s.n('add_float',in1=('f',a),in2=('f',b))
    def sub(s,a,b): return s.n('subtract_float',in1=('f',a),in2=('f',b))
    def surf(s,col,op): s.m.CreateOutput('mtlx:surface',V.Token).ConnectToSource(s.n('realitykit_unlit_surfaceshader','token',color=('c3',col),opacity=('f',op)))
def facing2(m):                                                         # (normal . view)^2
    d=m.n('dotproduct_vector3',in1=('v3',m.n('normalize_vector3','v3',**{'in':('v3',m.n('normal_vector3','v3',space=('s','world')))})),in2=('v3',m.n('normalize_vector3','v3',**{'in':('v3',m.n('realitykit_viewdirection_vector3','v3',space=('s','world')))}))); return m.mul(d,d)
def facing2_body(m):                                                    # the same for the 3D flame, with the view flattened, so that it also stays solid from above
    v=m.n('normalize_vector3','v3',**{'in':('v3',m.n('multiply_vector3','v3',in1=('v3',m.n('normalize_vector3','v3',**{'in':('v3',m.n('realitykit_viewdirection_vector3','v3',space=('s','object')))})),in2=('v3',Gf.Vec3f(1,.22,1))))})
    d=m.n('dotproduct_vector3',in1=('v3',m.n('normalize_vector3','v3',**{'in':('v3',m.n('normal_vector3','v3',space=('s','object')))})),in2=('v3',v)); return m.mul(d,d)
def flip(name,k):                                                       # A: picture sequence, 8 x 6 pictures in one texture, chosen by the running clock
    m=Mat(name); f=m.n('floor_float',**{'in':('f',m.n('modulo_float',in1=('f',m.mul(m.n('time_float'),24.)),in2=('f',float(L))))}); u,v=m.n('separate2_vector2',outs=('outx','outy'),**{'in':('v2',m.n('texcoord_vector2','v2',index=('i',0)))})
    U=m.mul(m.add(u,m.n('modulo_float',in1=('f',f),in2=('f',float(COLS)))),1./COLS); row=m.n('floor_float',**{'in':('f',m.mul(f,1./COLS))}); Vv=m.mul(m.add(v,m.sub(float(ROWS-1),row)),1./ROWS); uv=m.n('combine2_vector2','v2',in1=('f',U),in2=('f',Vv)); w=facing2(m)
    c=m.n('image_color3','c3',file=('a',f'tex/flame_{k}.png'),texcoord=('v2',uv)); o=m.n('image_float',file=('a',f'tex/flame_{k}_opacity.png'),texcoord=('v2',uv)); m.surf(m.n('multiply_color3FA','c3',in1=('c3',c),in2=('f',GN)),m.mul(o,w)); return m.m
def body(name):                                                         # B: real 3D body; how squarely you look at the surface picks the colour between centre and edge
    m=Mat(name); u,h=m.n('separate2_vector2',outs=('outx','outy'),**{'in':('v2',m.n('texcoord_vector2','v2',index=('i',0)))}); q=m.n('sqrt_float',**{'in':('f',m.n('clamp_float',**{'in':('f',m.sub(1.,facing2_body(m))),'low':('f',0.),'high':('f',1.)}))}); uv=m.n('combine2_vector2','v2',in1=('f',q),in2=('f',h))
    t=m.n('time_float'); gl=m.n('noise2d_float',amplitude=('f',.09),pivot=('f',.97),texcoord=('v2',m.n('combine2_vector2','v2',in1=('f',m.mul(t,6.3)),in2=('f',.37))))
    c=m.n('image_color3','c3',file=('a','tex/body.png'),texcoord=('v2',uv),uaddressmode=('s','clamp'),vaddressmode=('s','clamp')); o=m.n('image_float',file=('a','tex/body_opacity.png'),texcoord=('v2',uv),uaddressmode=('s','clamp'),vaddressmode=('s','clamp')); m.surf(m.n('multiply_color3FA','c3',in1=('c3',c),in2=('f',m.mul(gl,GN))),o)
    ns=lambda sh,k,sp,sp2,amp: m.n('noise2d_float',amplitude=('f',amp),pivot=('f',0.),texcoord=('v2',m.n('combine2_vector2','v2',in1=('f',m.sub(m.mul(h,k),m.mul(t,sp))),in2=('f',m.add(m.mul(t,sp2),sh)))))
    up=m.n('power_float',in1=('f',h),in2=('f',1.35)); n3=ns(3.7,3.1,3.6,.5,.0009); dx=m.mul(up,m.add(ns(0.,1.15,1.55,.35,.0045),n3)); dz=m.mul(up,m.add(ns(7.3,1.15,1.55,.35,.0035),n3))
    g=m.n('realitykit_geometrymodifier_vertexshader','token',modelPositionOffset=('v3',m.n('combine3_vector3','v3',in1=('f',dx),in2=('f',0.),in3=('f',dz)))); m.m.CreateOutput('realitykit:vertex',V.Token).ConnectToSource(g); return m.m
def glow(name,col,lamps,power,lift=4e-5):
    m=Mat(name); P=m.n('position_vector3','v3',space=('s','object')); N=m.n('normalize_vector3','v3',**{'in':('v3',m.n('normal_vector3','v3',space=('s','object')))}); tot=None
    for L_,w in lamps:                                                       # diffuse part of a small lamp: cos / distance^2, wrapped a little because a flame is not a point
        d=m.n('subtract_vector3','v3',in1=('v3',Gf.Vec3f(*L_)),in2=('v3',P)); r=m.n('magnitude_vector3',**{'in':('v3',d)}); c=m.n('dotproduct_vector3',in1=('v3',N),in2=('v3',m.n('normalize_vector3','v3',**{'in':('v3',d)}))); c=m.n('max_float',in1=('f',m.mul(m.add(c,.25),.8)),in2=('f',0.)); r=m.add(m.mul(r,1000.),2.); x=m.n('divide_float',in1=('f',m.mul(c,w*power)),in2=('f',m.mul(r,r))); tot=x if tot is None else m.add(tot,x)
    fl=m.n('noise2d_float',amplitude=('f',.35),pivot=('f',1.),texcoord=('v2',m.n('combine2_vector2','v2',in1=('f',m.mul(m.n('time_float'),6.3)),in2=('f',.37)))); m.surf(m.n('multiply_color3FA','c3',in1=('c3',Gf.Vec3f(*col)),in2=('f',m.mul(tot,fl))),0.)
    g=m.n('realitykit_geometrymodifier_vertexshader','token',modelPositionOffset=('v3',m.n('multiply_vector3FA','v3',in1=('v3',N),in2=('f',lift)))); m.m.CreateOutput('realitykit:vertex',V.Token).ConnectToSource(g); return m.m
def plain(name,col,op=1.):
    m=Mat(name); m.surf(tuple(float(q*op) for q in col),float(op)); return m.m
def soft(name,tex,op,vscale=None,alpha=None):                                          # standard material that only glows: picture for the colour, picture for the opacity
    B=f'/Test/Looks/{name}'; M_=UsdShade.Material.Define(st,B); s=UsdShade.Shader.Define(st,B+'/s'); s.CreateIdAttr('UsdPreviewSurface'); s.CreateInput('diffuseColor',V.Color3f).Set((0,0,0)); s.CreateInput('roughness',V.Float).Set(1.); s.CreateInput('metallic',V.Float).Set(0.); SPEC=os.environ.get('SPEC',''); 'i' in SPEC and s.CreateInput('ior',V.Float).Set(1.); 'w' in SPEC and (s.CreateInput('useSpecularWorkflow',V.Int).Set(1),s.CreateInput('specularColor',V.Color3f).Set((0,0,0)))
    if tex is None: s.CreateInput('emissiveColor',V.Color3f).Set(op); M_.CreateSurfaceOutput().ConnectToSource(s.CreateOutput('surface',V.Token)); return M_
    if alpha is not None: s.CreateInput('opacity',V.Float).Set(alpha)
    r=UsdShade.Shader.Define(st,B+'/uv'); r.CreateIdAttr('UsdPrimvarReader_float2'); r.CreateInput('varname',V.String).Set('st'); ro=r.CreateOutput('result',V.Float2)
    for k,f,inp,o,ty,cs in (('c',tex,'emissiveColor','rgb',V.Color3f,'sRGB'),('o',op,'opacity','r',V.Float,'raw')):
        if f is None: continue
        t=UsdShade.Shader.Define(st,f'{B}/{k}'); t.CreateIdAttr('UsdUVTexture'); t.CreateInput('file',V.Asset).Set(Sdf.AssetPath(f)); t.CreateInput('st',V.Float2).ConnectToSource(ro); t.CreateInput('sourceColorSpace',V.Token).Set(cs); k=='c' and vscale and t.CreateInput('scale',V.Float4).Set(Gf.Vec4f(vscale,vscale,vscale,1)); [t.CreateInput(w,V.Token).Set('clamp') for w in ('wrapS','wrapT')]; s.CreateInput(inp,ty).ConnectToSource(t.CreateOutput(o,V.Float3 if o=='rgb' else V.Float))
    M_.CreateSurfaceOutput().ConnectToSource(s.CreateOutput('surface',V.Token)); return M_
def pbr(name,col,met,ro):
    M=UsdShade.Material.Define(st,f'/Test/Looks/{name}'); s=UsdShade.Shader.Define(st,f'/Test/Looks/{name}/s'); s.CreateIdAttr('UsdPreviewSurface'); s.CreateInput('diffuseColor',V.Color3f).Set(col); s.CreateInput('metallic',V.Float).Set(met); s.CreateInput('roughness',V.Float).Set(ro); M.CreateSurfaceOutput().ConnectToSource(s.CreateOutput('surface',V.Token)); return M
def mesh(path,P,F,N=None,uv=None,mat=None):
    P=np.asarray(P,np.float32); g=UsdGeom.Mesh.Define(st,path); g.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(P)); g.CreateFaceVertexCountsAttr([len(f) for f in F]); g.CreateFaceVertexIndicesAttr([int(i) for f in F for i in f]); g.CreateSubdivisionSchemeAttr('none'); g.CreateExtentAttr([Gf.Vec3f(*map(float,P.min(0)-.004)),Gf.Vec3f(*map(float,P.max(0)+.004))])
    if N is not None: g.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(np.asarray(N,np.float32))); g.SetNormalsInterpolation('vertex')
    if uv is not None: UsdGeom.PrimvarsAPI(g).CreatePrimvar('st',V.TexCoord2fArray,'vertex').Set(Vt.Vec2fArray.FromNumpy(np.asarray(uv,np.float32)))
    if mat: UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(mat)
    return g
# ---- timing: thumb down at .5 s, flame until 3.0 s
ON,OFF=.5,3.; ease=lambda x: (lambda x:x*x*x*(x*(6*x-15)+10))(min(max(x,0),1))
def size(t): g=min(max((t-ON-.018)/.07,0),1); return g*(1+.12*math.exp(-max(t-ON-.12,0)*9))*(1-ease((t-OFF-.045)/.075)) if t>ON else 0.
def flame_xf(path,x):
    X=UsdGeom.Xform.Define(st,path); X.AddTranslateOp().Set(Gf.Vec3d(x,.0032,0)); s=X.AddScaleOp()
    for f in range(int(DUR*FPS)+1): z=max(size(f/FPS),1e-4); s.Set(Gf.Vec3f(.35*z+.65 if z>.01 else 1e-4,z,.35*z+.65 if z>.01 else 1e-4),f)
    return X
def lit(name,prof,lamps,col,power,alpha=.14):                                     # lamps: (height above the nozzle, side offset, weight); picture runs along the profile
    pr=np.array(prof,float); n_=512; q=(np.arange(n_)+.5)/n_*(len(pr)-1); i=np.minimum(q.astype(int),len(pr)-2); f=(q-i)[:,None]; po=pr[i]*(1-f)+pr[i+1]*f; d=pr[i+1]-pr[i]; nn=np.stack([-d[:,1],d[:,0]],-1); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; nn=-nn; tot=np.zeros(n_)
    for h,o,w in lamps:
        for a in np.linspace(0,2*math.pi,24,endpoint=False):
            v=np.stack([o*math.cos(a)-po[:,0],np.full(n_,o*math.sin(a)),.0032+h-po[:,1]],-1); r=np.linalg.norm(v,axis=1); c=(v[:,0]*nn[:,0]+v[:,2]*nn[:,1])/r; tot+=w*power*np.maximum((c+.25)*.8,0)/(r*1000+2)**2/24
    G=np.clip(tot[:,None]*np.array(col),0,6)/alpha; mx=float(G.max()); save(srgb(np.repeat((G/mx)[None],8,0)),f'{out}/tex/{name}.png'); return soft(name,f'tex/{name}.png',None,mx,alpha)
def skin(P,NN,lift=5e-5): return np.asarray(P,float)+np.asarray(NN)*lift
br=pbr('Bronze',(.55,.36,.16),1.,.35); ONLY=bool(os.environ.get('ONLY')); DX=0. if ONLY else float(os.environ.get('DX','.014')); GLOW_=None
for name,x in ((('Shells',0.),) if ONLY else (('Cards',-2*DX),('Body',0.),('Shells',2*DX))):
    P=[];F=[]; prof=[(0,-.0070),(.0118,-.0070),(.0120,-.0068),(.0120,-.0042),(.0118,-.0040),(.0048,-.0040),(.0046,-.0038),(.0046,.0010),(.0044,.0012),(.0021,.0012),(.0013,.0013),(.0010,.0032),(.0004,.0032),(0,.0030)]; n=40
    for r,z in prof: P+=[(x+r*math.cos(2*math.pi*i/n),z,r*math.sin(2*math.pi*i/n)) for i in range(n)]
    for k in range(len(prof)-1): F+=[(k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n) for i in range(n)]
    A=np.asarray(P,float); NN=np.zeros_like(A)
    for f in F: q=A[list(f)]; k_=np.cross(q[2]-q[0],q[3]-q[1]); NN[list(f)]+=k_
    NN/=np.maximum(np.linalg.norm(NN,axis=1),1e-12)[:,None]; mesh(f'/Test/Burner_{name}',P,F,NN,mat=br); X=UsdGeom.Xform.Define(st,f'/Test/Glow_{name}'); X.AddTranslateOp().Set(Gf.Vec3d(x,-.003,0)); C=X.AddScaleOp()
    for f in range(int(DUR*FPS)+1): C.Set(Gf.Vec3f(*[1. if size(f/FPS)>.3 else 1e-5]*3),f)
    PUV=[(k/(len(prof)-1),.5) for k in range(len(prof)) for i in range(n)]; mesh(f'/Test/Glow_{name}/skin',skin(P,NN)-np.array([x,-.003,0]),F,NN,PUV,GLOW_ if GLOW_ else (GLOW_:=lit('Glow',prof,[(.008,0,.3),(.014,0,1.),(.020,0,.85)],(1.,.42,.12),95.)))
SK_P,SK_F,SK_N,SK_UV,SK_C=P,F,NN,PUV,np.array([x,-.003,0]); GN,GMA=float(os.environ.get('GAIN','1')),float(os.environ.get('GAMMA','1')); X_=X
if not ONLY:
    X=flame_xf('/Test/Cards',-2*DX); hw,y0,y1=.0085,-.002,.032
    def straight(k): A=lin(np.asarray(Image.open(f'{out}/tex/flame_{k}.png')).astype(float)/255.); o=lin(np.asarray(Image.open(f'{out}/tex/flame_{k}_opacity.png')).astype(float)/255.)*0+np.asarray(Image.open(f'{out}/tex/flame_{k}_opacity.png')).astype(float)/255.; save(srgb(np.clip(A/np.maximum(o,2e-3),0,1)**GMA),f'{out}/tex/flame_{k}.png'); return None
    for k,dirs,nrm in (('front',(1,0,0),(0,0,1)),('side',(0,0,-1),(1,0,0))):
        straight(k); m=flip('Flame_'+k,k); d=np.array(dirs,float); P=[-d*hw+[0,y0,0],d*hw+[0,y0,0],d*hw+[0,y1,0],-d*hw+[0,y1,0]]; uv=[(0,0),(1,0),(1,1),(0,1)]; nn=np.array(nrm,float)
        mesh(f'/Test/Cards/{k}',P+P,[(0,1,2,3),(7,6,5,4)],[nn]*4+[-nn]*4,uv+uv,m)
if not ONLY: X=flame_xf('/Test/Body',0.)
n=48; NR=72; hs=np.linspace(0,1,NR); rad=np.interp(hs,(np.arange(NH)+.5)/NH,HW)*1e-3; rad[-1]=0; yy=(hs*1.04*25.-.5)*1e-3; P=[];N_=[];UV=[];F=[]; dr=np.gradient(rad,yy)
for j in range(NR):
    for i in range(n+1): a=2*math.pi*i/n; q=np.array([math.cos(a),np.clip(-dr[j]*.5,-.6,.9),-math.sin(a)]); P.append((rad[j]*math.cos(a),yy[j],-rad[j]*math.sin(a))); N_.append(q/np.linalg.norm(q)); UV.append((i/n,hs[j]))
for j in range(NR-1): F+=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for i in range(n)]
if not ONLY: mesh('/Test/Body/flame',P,F,N_,UV,body('Flame_body'))
# ---- sparks: the burst of the film (scripts/burst.py), one ready-made mesh per picture. Each is switched on for 1/24 s by its scale
def sparks(path,x,seed=11,width=1.5):
    import burst as BU; NZ=np.array([-12.5,0.,70.12]); hs_=np.linspace(0,1.7,256); stops=((0,(.16,.02,0)),(.10,(.50,.10,.004)),(.30,(.93,.40,.045)),(.52,(1,.66,.18)),(.74,(1,.86,.50)),(.98,(1,.97,.90)),(1.7,(1,1,.97)))
    ramp=np.stack([np.interp(hs_,[q for q,_ in stops],[c[k] for _,c in stops]) for k in range(3)],-1); save(np.repeat(ramp[None],8,0),out+'/tex/spark.png'); M=soft('Spark','tex/spark.png',None,3.2); save(np.tile(np.array([[[1.,.60,.20]]]),(8,8,1)),out+'/tex/halo.png'); save(np.full((8,8,3),.040),out+'/tex/halo_opacity.png'); HM=soft('Spark_halo','tex/halo.png','tex/halo_opacity.png',2.)
    def hit(o,d,L):                                                        # the test burner: a disc 2 mm below the nozzle, the plate below it
        for z,r in ((68.15,4.5),(62.9,11.9)):
            if d[2]<0:
                q=(z-o[2])/d[2]; p=o+d*q
                if 0<q<L and math.hypot(p[0]+12.5,p[1])<r: return q,np.array([0,0,1.])
    UsdGeom.Xform.Define(st,path).AddTranslateOp().Set(Gf.Vec3d(x,.0032,0)); tris=0
    for g in BU.STAGES:
        B=BU.Burst(seed+g['k'],width,hit); P,F,h=BU.tubes(*B.stage(g),sides=4); q=(P-NZ)*1e-3; P=np.stack([q[:,0],q[:,2],-q[:,1]],-1); X=UsdGeom.Xform.Define(st,f"{path}/picture_{g['k']}"); pc=(np.array(g['c'])-NZ)*1e-3; pc=np.array([pc[0],pc[2],-pc[1]]); P=P-pc; switch(X,g['k'],g['k']+1,pc); tris+=sum(len(f)-2 for f in F)
        mesh(f"{path}/picture_{g['k']}/burst",P,F,None,np.stack([np.clip(h/1.7,0,1)*.996+.002,np.full(len(h),.5)],-1),M)
        if os.environ.get('HALO') and g['r']>1.:                                                      # soft glow: ten thin nested spheres, inner ones first
            c=(np.array(g['c'])-NZ)*1e-3; c=np.array([c[0],c[2],-c[1]]); m1,m2=14,24; P=[];F=[];UV=[]
            for k in range(10):
                R_=g['r']*(.9+1.9*((k+1)/10)**1.3)*1e-3; o0=len(P); P+=[c+R_*np.array([math.sin(math.pi*j/m1)*math.cos(2*math.pi*i/m2),-math.cos(math.pi*j/m1),-math.sin(math.pi*j/m1)*math.sin(2*math.pi*i/m2)]) for j in range(m1+1) for i in range(m2+1)]; F+=[(o0+j*(m2+1)+i,o0+j*(m2+1)+i+1,o0+(j+1)*(m2+1)+i+1,o0+(j+1)*(m2+1)+i) for j in range(m1) for i in range(m2)]
            mesh(f"{path}/picture_{g['k']}/glow",P,F,None,np.full((len(P),2),.5),HM)
    print('burst meshes',len(BU.STAGES),'triangles',tris)
def switch(X,a,b,piv=(0,0,0)):                                                          # visible from picture a to picture b after the strike
    X.AddTranslateOp().Set(Gf.Vec3d(*map(float,piv))); C=X.AddScaleOp(); e=.05; f0,f1=(ON+a/24)*FPS,(ON+b/24)*FPS; [C.Set(Gf.Vec3f(v,v,v),t) for t,v in ((0,1e-5),(f0-e,1e-5),(f0,1.),(f1-e,1.),(f1,1e-5),(DUR*FPS,1e-5))]
sparks('/Test/Sparks',2*DX)
for k,w in ((1,.35),(2,1.),(3,.45)):
    X=UsdGeom.Xform.Define(st,f'/Test/Flash_{k}'); switch(X,k,k+1,SK_C); mesh(f'/Test/Flash_{k}/skin',skin(SK_P,SK_N,9e-5)-SK_C,SK_F,SK_N,SK_UV,lit(f'Flash_{k}',prof,[(.0033,.0019,1.)],(1.,.62,.20),420.*w))
# ---- C: nested glowing shells with standard materials, bent by a skeleton. Each shell adds what is missing between its own edge and the next one outside
K=int(os.environ.get('K','9')); CMAX=float(os.environ.get('CMAX','1')); TT=np.stack([np.interp((np.arange(K)+.5)/K,np.linspace(0,1,NQ),T[j,:,c]) for j in range(NH) for c in range(3)]).reshape(NH,3,K).transpose(0,2,1); OO=opac(TT); C_=np.zeros((NH,3)); tr=np.ones(NH); atlas_c=np.zeros((NH,K*8,3)); atlas_o=np.zeros((NH,K*8))
for k in range(K-1,-1,-1):                                                  # outside in
    t2=np.minimum(1-OO[:,k],tr); al=1-t2/np.maximum(tr,1e-4); al=np.clip(np.maximum(al,(np.maximum(TT[:,k]-C_,0)/np.maximum(tr,1e-3)[:,None]).max(-1)*1.02),0,1); c=np.maximum(TT[:,k]-C_,0)/np.maximum(tr*al,1e-3)[:,None]; c=np.clip(c,0,CMAX); C_=C_+tr[:,None]*al[:,None]*c; tr=tr*(1-al); atlas_c[:,k*8:k*8+8]=c[:,None]; atlas_o[:,k*8:k*8+8]=al[:,None]
print('shell result, largest colour error',round(float(np.abs(C_-TT[:,0]).max()),3)); GM=float(os.environ.get('GAMMA','1')); atlas_c=np.clip(atlas_c,0,CMAX)**GM; CM=float(atlas_c.max()); atlas_c=atlas_c/CM; print('brightest shell colour',round(CM,2)); save(srgb(atlas_c[::-1]),out+'/tex/shells.png'); save(np.repeat(atlas_o[::-1][...,None],3,-1),out+'/tex/shells_opacity.png')
X=flame_xf('/Test/Shells',2*DX); SR=UsdSkel.Root.Define(st,'/Test/Shells/rig'); SK=UsdSkel.Skeleton.Define(st,'/Test/Shells/rig/skel'); AN=UsdSkel.Animation.Define(st,'/Test/Shells/rig/skel/sway'); J=9; jy=np.linspace(yy[0],yy[-1],J); names=['/'.join(f'j{a}' for a in range(k+1)) for k in range(J)]; tm=lambda v: Gf.Matrix4d(1.).SetTranslate(Gf.Vec3d(*map(float,v)))
SK.CreateJointsAttr(names); SK.CreateBindTransformsAttr([tm((0,y,0)) for y in jy]); SK.CreateRestTransformsAttr([tm((0,y-(jy[k-1] if k else 0),0)) for k,y in enumerate(jy)]); AN.CreateJointsAttr(names); AN.CreateRotationsAttr([Gf.Quatf(1,0,0,0)]*J); AN.CreateScalesAttr([Gf.Vec3h(1,1,1)]*J); UsdSkel.BindingAPI.Apply(SK.GetPrim()).CreateAnimationSourceRel().SetTargets([AN.GetPath()])
rn=np.random.default_rng(4); tab=rn.normal(0,1,(4,64)); per=lambda a,x: (lambda i,f:(lambda f:tab[a][i%64]*(1-f)+tab[a][(i+1)%64]*f)(f*f*(3-2*f)))(int(math.floor(x)),x-math.floor(x)); tr_=AN.CreateTranslationsAttr(); hj=(jy-jy[0])/(jy[-1]-jy[0])
for f in range(int(DUR*FPS)+1):
    t=f/FPS; off=np.array([[h**1.35*(per(0,h*1.9-t*4.6+40)*1.5+per(2,h*4.6-t*9.+40)*.35),0,h**1.35*(per(1,h*1.9-t*4.6+40)*1.2+per(3,h*4.6-t*9.+40)*.3)] for h in hj])*1e-3; pos_=off+np.stack([0*jy,jy,0*jy],-1); loc=pos_-np.vstack([[0,0,0],pos_[:-1]]); tr_.Set(Vt.Vec3fArray.FromNumpy(loc.astype(np.float32)),f)
sm=soft('Flame_shells','tex/shells.png','tex/shells_opacity.png',float(os.environ.get('GAIN','1'))*CM); n2=28; ji=np.clip(np.searchsorted(jy,yy,side='right')-1,0,J-2); jw=np.clip((yy-jy[ji])/(jy[1]-jy[0]),0,1)
P=[];N_=[];UV=[];F=[];I_=[];Wt=[]
for k in range(K):                                                          # one mesh, inner layers first: they are always drawn in the right order, from every side
    o0=len(P); ro_=rad*(k+.5)/K
    for j in range(NR):
        for i in range(n2+1): a=2*math.pi*i/n2; P.append((ro_[j]*math.cos(a),yy[j],-ro_[j]*math.sin(a))); N_.append((math.cos(a),0,-math.sin(a))); UV.append(((k+.5)/K,hs[j])); I_+=[int(ji[j]),int(ji[j])+1]; Wt+=[float(1-jw[j]),float(jw[j])]
    for j in range(NR-1): F+=[(o0+j*(n2+1)+i,o0+j*(n2+1)+i+1,o0+(j+1)*(n2+1)+i+1,o0+(j+1)*(n2+1)+i) for i in range(n2)]
g=mesh('/Test/Shells/rig/shells',P,F,N_,UV,sm); b=UsdSkel.BindingAPI.Apply(g.GetPrim()); b.CreateSkeletonRel().SetTargets([SK.GetPath()]); b.CreateJointIndicesPrimvar(False,2).Set(I_); b.CreateJointWeightsPrimvar(False,2).Set(Wt); b.CreateGeomBindTransformAttr(Gf.Matrix4d(1.))
st.GetRootLayer().Save(); fp=out+'/flame_test.usdz'; os.path.exists(fp) and os.remove(fp); cwd=os.getcwd(); os.chdir(out); print('package',UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath('flame_test.usdc'),'flame_test.usdz')); os.chdir(cwd); print(os.path.getsize(fp)/1e6,'MB')
