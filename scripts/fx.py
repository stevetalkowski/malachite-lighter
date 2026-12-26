"""fx.py - press timing, spark shower and butane flame. Times in seconds from the moment the thumb starts to press."""
import bpy, math, numpy as np, parts as P, burst
from geo import *
from shade import *
NOZ=np.array([-12.5,0.,70.12]); STRIKE=np.array([-10.6,-.3,73.2])           # nozzle tip; middle of the spark ball (measured in the reference movie)
def ease(x): x=np.clip(x,0,1); return x*x*x*(x*(6*x-15)+10)
STROKE=.125; SNAP=.115                                                      # a real flick of the thumb: 3 frames at 24 fps; the spring closes it just as fast
def press_curve(t,hold=4.2):
    """0..1 lever travel: one quick stroke, held while the flame burns, then released: snaps shut with a tiny rebound"""
    t=np.asarray(t,float); a=np.maximum(t-STROKE,0); b=np.maximum(t-hold-SNAP,0)
    down=ease(t/STROKE)-.03*np.exp(-a*26)*np.abs(np.sin(a*50)); up=1-ease((t-hold)/SNAP)+.035*np.exp(-b*24)*np.abs(np.sin(b*34)); return np.where(t<hold,np.clip(down,0,1),np.clip(up,0,1))
def flame_size(t,hold):
    """starts under the rising cap, full height 2 frames after the thumb; stays until the cap comes down on it"""
    g=np.clip((t-T_IGNITE)/.07,0,1); return float(g*(1+.12*math.exp(-max(t-.12,0)*9))*(1-ease((t-hold-.045)/.075)))*(t>T_IGNITE)
def gust(t,hold):
    """sideways lean of the flame: dragged along by the opening arm, then restless, pushed aside when the arm comes back"""
    return float(-.75*math.exp(-t*5.5)*math.cos(t*15.)+.20*math.sin(t*8.3+.6)+.13*math.sin(t*13.7+2.)+.07*math.sin(t*22.9))-.9*float(ease((t-hold)/.08))
T_IGNITE=.018                                                               # sparks and flame start together, in the first picture after the lever moves
# ------------------------------------------------------------------ sparks: the shapes come from burst.py, drawn after the reference movie
def metal(par,frame,above=58.):
    """the upper parts of the lighter in the pose of this frame as a ray-cast tree (mm, lighter coordinates): sparks stop at the metal"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    S=bpy.context.scene; S.frame_set(int(frame),subframe=.2); dg=bpy.context.evaluated_depsgraph_get(); inv=np.array(par.matrix_world.inverted()); V=[];F=[]; n=0
    for o in par.children_recursive:
        if o.type!='MESH' or o.name.startswith(('Flame','Sparks','Spark halo')): continue
        e=o.evaluated_get(dg); T=inv@np.array(e.matrix_world); box=np.array([list(q)+[1.] for q in e.bound_box])@T.T
        if box[:,2].max()/MM<above: continue
        me=e.to_mesh(); me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t)
        V.append((np.c_[v.reshape(-1,3),np.ones(len(v)//3)]@T.T)[:,:3]/MM); F.append(t.reshape(-1,3)+n); n+=len(v)//3; e.to_mesh_clear()
    tree=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist(),all_triangles=True)
    def hit(o,d,L): p,nr,_,dist=tree.ray_cast(Vector(o),Vector(d),float(L)); return None if p is None else (dist,np.array(nr)*(1. if nr.dot(Vector(d))<0 else -1.))
    return hit
def sparks(c,par,frames,seed=11,width=1.):
    """one ready-made mesh per picture, switched on for exactly this picture. frames = [(frame, pictures after the strike)]. Returns {frame: light in watts}"""
    out={}; m=bpy.data.materials.get('Spark') or mat('Spark',spark); hm=bpy.data.materials.get('Spark halo') or mat('Spark halo',halo)
    def show(o,f):
        o.visible_shadow=False; o.visible_diffuse=False
        for fr,hid in ((f-1,True),(f,False),(f+1,True)): o.hide_render=o.hide_viewport=hid; o.keyframe_insert('hide_render',frame=fr); o.keyframe_insert('hide_viewport',frame=fr)
    for g in burst.STAGES:
        for f in [f for f,k in frames if k==g['k']]:
            B=burst.Burst(seed+g['k'],width,metal(par,f)); V,F,H=burst.tubes(*B.stage(g)); out[f]=g['light']
            if not len(V): continue
            me=mesh(f'Sparks {f:04d}',V,F,sharp=None); me.attributes.new('heat','FLOAT','POINT').data.foreach_set('value',H); show(obj(f'Sparks {f:04d}',me,c,[m],par),f)
            if g['r']>1.: R=g['r']*3.; h=obj(f'Spark halo {f:04d}',lathe(f'Spark halo {f:04d}',[(0,-1.)]+[(math.sin(q),-math.cos(q)) for q in np.linspace(0,math.pi,14)[1:-1]]+[(0,1.)],seg=24,sharp=None),c,[hm],par); h.location=np.array(g['c'])*MM; h.scale=(R,)*3; show(h,f)
    return out
def spark(t):                                                               # heat 1 = white, .6 = gold, .1 = dark red
    h=t.attr('heat')*(1.-t.ss(.30,1.,t.n('ShaderNodeLayerWeight',{0:.5},1))*.42)      # the edge of every line is cooler: white inside, gold outside
    c=t.mix(t.ss(.70,.98,h),t.mix(t.ss(.04,.40,h),(1.,.16,.008),(1.,.60,.10)),(1.,.86,.52)); t.out(t.n('ShaderNodeEmission',{0:c,1:(h**4.4)*130.+1.5}))
def halo(t):                                                                # soft glow of the hot smoke around the ball (unit sphere, scaled)
    x,y,z=t.xyz(); q=(1.-(x*x+y*y+z*z).sqrt()).clamp(); t.out(None,t.n('ShaderNodeEmission',{0:(1.,.58,.17),1:(q**3.2)*380.}))
# ------------------------------------------------------------------ flame: an emissive volume, blue at the nozzle, hollow above it, gold in the body
FH=25.
def flame_mat(t,edge=(1.,.42,.02),hot=(1.,.75,.13),power=1350.,blue_=(.03,.24,1.),bluep=95.):
    x,y,z=t.xyz(); clock=t.n('ShaderNodeValue'); clock.o.node.name='Flame clock'; grow=t.n('ShaderNodeValue'); grow.o.node.name='Flame size'; grow.o.default_value=1.; gust=t.n('ShaderNodeValue'); gust.o.node.name='Flame gust'
    H=grow*FH+.01; h=(z/H).clamp(); up=h**1.35
    n1=t.noise(t.vec(h*1.15-clock*1.55,clock*.35,0.),1.,2.,.5)-.5; n2=t.noise(t.vec(h*1.15-clock*1.55,clock*.35+7.3,0.),1.,2.,.5)-.5; n3=t.noise(t.vec(h*3.1-clock*3.6,3.7,clock*.5),1.,2.,.5)-.5
    dx=x-up*(n1*7.5+n3*1.6+gust*4.); dy=y-up*(n2*5.5+n3*1.2); r=(dx*dx+dy*dy).sqrt()
    # radius profile of a laminar butane flame
    prof=t.ss(-.10,.24,h)*t.math('POWER',(1.-h).clamp(),.62)*(1.+n3*.22); R_=prof*(grow*.35+.65)*3.35+.02; q=r/R_
    body=t.ss(1.02,.50,q); shell=t.ss(1.06,.86,q)*t.ss(.42,.84,q); lum=t.ss(.08,.36,h)*t.ss(1.0,.86,h); core=t.ss(.75,.05,q)
    gold=t.mix(core*t.ss(.95,.30,h),edge,hot); warm=body*lum*(core*t.rng(h,.10,.45,.10,.95)+.42); blue=shell*t.ss(.34,.02,h)*t.ss(-.02,.03,h)+body*t.ss(.13,.0,h)*.30
    e1=t.n('ShaderNodeEmission',{0:gold,1:warm*power*(grow*.4+.6)}); e2=t.n('ShaderNodeEmission',{0:blue_,1:blue*bluep}); t.out(None,t.n('ShaderNodeAddShader',{0:e1,1:e2}))
def flame(c,par):
    P_=[(0,-.4),(3.2,-.4),(5.2,3),(6.6,9),(7.2,17),(7.,25),(5.,30),(0,31)]; o=obj('Flame',lathe('Flame',P_,seg=24,sharp=None),c,[mat('Flame',flame_mat)],par); o.location=NOZ*MM; o.visible_shadow=False; o.visible_diffuse=False; return o
