"""shade.py - a tiny expression layer over Blender's shader nodes, so materials read like formulas. Positions are in millimetres (object space, so patina travels with moving parts)."""
import bpy
class V:
    def __init__(s,t,o): s.t=t; s.o=o
    def __add__(a,b): return a.t.math('ADD',a,b)
    __radd__=__add__
    def __mul__(a,b): return a.t.math('MULTIPLY',a,b)
    __rmul__=__mul__
    def __sub__(a,b): return a.t.math('SUBTRACT',a,b)
    def __rsub__(a,b): return a.t.math('SUBTRACT',b,a)
    def __truediv__(a,b): return a.t.math('DIVIDE',a,b)
    def __pow__(a,b): return a.t.math('POWER',a,b)
    def __neg__(a): return a*-1.
    def clamp(a): return a.t.math('ADD',a,0.,clamp=True)
    def abs(a): return a.t.math('ABSOLUTE',a)
    def sin(a): return a.t.math('SINE',a)
    def sqrt(a): return a.t.math('SQRT',a)
class Tree:
    def __init__(s,idb):
        if idb.node_tree is None: idb.use_nodes=True
        s.nt=idb.node_tree; s.nt.nodes.clear(); s._c={}
    def put(s,sock,v):
        if v is None: return
        if isinstance(v,V): s.nt.links.new(v.o,sock)
        elif isinstance(v,(tuple,list)): sock.default_value=(*v,1.) if (sock.type=='RGBA' and len(v)==3) else v
        else: sock.default_value=v
    def n(s,typ,ins=None,out=0,**k):
        n=s.nt.nodes.new(typ); [setattr(n,a,b) for a,b in k.items()]
        for i,v in (ins or {}).items(): s.put(n.inputs[i],v)
        return V(s,n.outputs[out])
    def math(s,op,a,b=None,c=None,clamp=False): return s.n('ShaderNodeMath',{0:a,1:b,2:c},operation=op,use_clamp=clamp)
    def vmath(s,op,a,b=None,out=0,**k): return s.n('ShaderNodeVectorMath',{0:a,1:b,**k},out,operation=op)
    def scale(s,v,k): return s.vmath('MULTIPLY',v,(k,)*3 if not isinstance(k,(tuple,list)) else tuple(k))
    def mix(s,f,a,b,blend='MIX'): return s.n('ShaderNodeMix',{0:f,6:a,7:b},2,data_type='RGBA',blend_type=blend)
    def lerp(s,f,a,b): return s.n('ShaderNodeMix',{0:f,2:a,3:b},0,data_type='FLOAT')
    def ss(s,lo,hi,x): return s.n('ShaderNodeMapRange',{0:x,1:lo,2:hi,3:0.,4:1.},interpolation_type='SMOOTHSTEP')
    def rng(s,x,a,b,c,d): return s.n('ShaderNodeMapRange',{0:x,1:a,2:b,3:c,4:d})
    def once(s,k,f):
        if k not in s._c: s._c[k]=f()
        return s._c[k]
    def p(s): return s.once('p',lambda: s.scale(s.n('ShaderNodeTexCoord',out=3),1000.))
    def xyz(s,v=None):
        v=v or s.p(); n=s.nt.nodes.new('ShaderNodeSeparateXYZ'); s.nt.links.new(v.o,n.inputs[0]); return [V(s,o) for o in n.outputs]
    def vec(s,x,y,z=0.): return s.n('ShaderNodeCombineXYZ',{0:x,1:y,2:z})
    def noise(s,v,scale=1.,detail=3.,rough=.55,dist=0.,gain=1.):
        f=s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}); return f if gain==1. else ((f-.5)*gain+.5).clamp()
    def vor(s,v,scale=1.,feature='F1',out=0): return s.n('ShaderNodeTexVoronoi',{'Vector':v,'Scale':scale},out,feature=feature)
    def img(s,path,v,data=False,ext='CLIP',interp='Cubic',out=0): 
        im=bpy.data.images.load(path,check_existing=True); im.colorspace_settings.name='Non-Color' if data else 'sRGB'; return s.n('ShaderNodeTexImage',{0:v},out,image=im,extension=ext,interpolation=interp)
    def uv(s): return s.once('uv',lambda: s.n('ShaderNodeUVMap',uv_map='UVMap'))
    def attr(s,name): return s.n('ShaderNodeAttribute',out=2,attribute_name=name)
    def nrm(s): return s.once('nr',lambda: s.n('ShaderNodeNewGeometry',out=1))
    def onrm(s): return s.once('on',lambda: s.xyz(s.n('ShaderNodeVectorTransform',{'Vector':s.nrm()},vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT')))
    def edge(s,r=.16,n=3): return s.once(('e',r),lambda: 1.-s.vmath('DOT_PRODUCT',s.n('ShaderNodeBevel',{0:r*.001},samples=n),s.nrm(),1))
    def ao(s,d=1.5,n=3): return s.once(('ao',d),lambda: s.n('ShaderNodeAmbientOcclusion',{'Distance':d*.001},1,samples=n,only_local=True))
    def bump(s,h,mm,strength=1.,normal=None): return s.n('ShaderNodeBump',{'Strength':strength,'Distance':mm*.001,'Height':h,'Normal':normal})
    def lp(s,out=0): return s.n('ShaderNodeLightPath',out=out)
    def out(s,surf=None,vol=None,lite=None):
        if lite: surf=s.n('ShaderNodeMixShader',{0:s.lp(0),1:s.bsdf(*lite),2:surf})
        o=s.nt.nodes.new('ShaderNodeOutputMaterial'); surf and s.nt.links.new(surf.o,o.inputs[0]); vol and s.nt.links.new(vol.o,o.inputs[1])
    def bsdf(s,color,metal=0.,rough=.4,normal=None,**k):
        return s.n('ShaderNodeBsdfPrincipled',{'Base Color':color,'Metallic':metal,'Roughness':rough,'Normal':normal,**{a.replace('_',' '):b for a,b in k.items()}})
def mat(name,f,*a,**k):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); t=Tree(m); f(t,*a,**k); return m
