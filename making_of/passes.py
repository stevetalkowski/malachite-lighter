"""passes.py - extra 3D passes for the making-of (nothing is saved back into the .blend):
   Blender -b vintage_lighter.blend -P making_of/passes.py -- <wire|clay|mech|set> <percent> <samples> [frames a-b[/step]]"""
import bpy, sys, os, math, json, time, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/scripts')
import fx, stage, parts as P
from shade import *
a=sys.argv[sys.argv.index('--')+1:]; what,pct,spp=a[0],int(a[1]),int(a[2]); rng_=a[3] if len(a)>3 else None; OUT=f'{ROOT}/making_of/src/{what}'; os.makedirs(OUT,exist_ok=True); MM=.001
S=bpy.context.scene; O=bpy.data.objects; S.timeline_markers.clear(); p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.kernel_optimization_level='OFF'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]
S.cycles.device='GPU'; S.cycles.samples=spp; S.cycles.adaptive_threshold=.05; S.render.resolution_percentage=pct; S.render.use_persistent_data=True; S.render.use_motion_blur=False; ease=lambda x: float(fx.ease(x))
def frames(n):
    if not rng_: return range(n)
    q,_,s=rng_.partition('/'); x,_,y=q.partition('-'); return range(int(x),int(y or x)+1,int(s) if s else 1)
def shoot(i):
    fp=f'{OUT}/{i:04d}.png'
    if os.path.exists(fp): return
    t=time.time(); tmp=f'{OUT}/_tmp{os.getpid()}.png'; S.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.rename(tmp,fp); print('FRAME',what,i,f'{time.time()-t:.1f}s',flush=True)
kids=lambda o: [c for k in o.children for c in [k,*kids(k)]]
def repaint(m):
    for o in kids(O['LIGHTER'])+kids(O['ASHTRAY']):
        if o.type=='MESH':
            for s in o.material_slots: s.link='OBJECT'; s.material=m
if what in('clay','wire'):                                             # same camera and turn as the film's turntable shot, so the passes line up
    if what=='clay': repaint(mat('MO clay',lambda t: t.out(t.bsdf((.50,.475,.44),0.,.52))))
    else:
        for o in kids(O['LIGHTER']):                                  # quads get their own size as UV, so lines follow the modelling edges, not the triangles
            if o.type!='MESH': continue
            me=o.data; n=len(me.loops); u=np.full((n,2),50.); w=np.full((n,2),100.); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)/MM; vi=np.empty(n,np.int64); me.loops.foreach_get('vertex_index',vi); st=np.empty(len(me.polygons),np.int64); me.polygons.foreach_get('loop_start',st); ct=np.empty(len(me.polygons),np.int64); me.polygons.foreach_get('loop_total',ct)
            q=st[ct==4]; V=co[vi[q[:,None]+np.arange(4)]]; L=lambda i,j: np.linalg.norm(V[:,i]-V[:,j],axis=1); W_=(L(0,1)+L(2,3))/2; H_=(L(1,2)+L(3,0))/2
            for k,(x,y) in enumerate(((0,0),(1,0),(1,1),(0,1))): u[q+k]=np.stack([x*W_,y*H_],1)
            w[q[:,None]+np.arange(4)]=np.stack([W_,H_],1)[:,None]
            for nm,d in (('q',u),('qs',w)): l=me.uv_layers.new(name=nm); l.data.foreach_set('uv',d.astype(np.float32).ravel())
        def wire(t):
            x,y,_=t.xyz(t.n('ShaderNodeUVMap',uv_map='q')); a_,b_,_=t.xyz(t.n('ShaderNodeUVMap',uv_map='qs')); mn=lambda i,j: t.math('MINIMUM',i,j); d=mn(mn(x,a_-x),mn(y,b_-y)); lw=mn(.075,mn(a_,b_)*.16); e=t.ss(lw,lw*.45,d); f=t.n('ShaderNodeFresnel',{0:1.25})
            t.out(t.n('ShaderNodeMixShader',{0:e,1:t.bsdf((.020,.030,.026),0.,.45),2:t.n('ShaderNodeEmission',{0:(1.,.62,.24),1:.95})}))
        repaint(mat('MO wire',wire))
    for i in frames(228): S.frame_set(127+i); S.camera=O['Cam 2 Lighter turntable']; shoot(i)
if what=='mech':
    S.frame_set(790); R,V,LV,WH=O['LIGHTER'],O['Snuffer pivot'],O['Lever slide'],O['Flint wheel']; scr=O['Pivot screw']
    for o in (R,V,LV,WH,scr): o.animation_data_clear()
    R.location=(0,0,0); R.rotation_euler=(0,0,0); O['ASHTRAY'].animation_data_clear(); O['ASHTRAY'].location=(0,3,0); V.rotation_euler=(0,0,0); LV.location=(0,0,0); WH.rotation_euler=(0,0,0); scr.delta_rotation_euler=(0,math.radians(-14),0); rest=lambda o: o.matrix_parent_inverse
    PART=[(0,(0,0,11),['Return post']),(1,(-13,0,5),['Burner flange']),(2,(-13,0,12),['Burner knurl']),(3,(-13,0,20),['Burner top']),(4,(-30,0,12),['Regulator screw']),(2,(3,0,9),['Flint tube']),(3,(3,0,15),['Flint']),(4,(0,30,2),['Side plate JAPAN']),
      (5,(2,0,31),['Flint wheel','Wheel hub','Ratchet spring','Ratchet spring.001']),(6,(2,-15,31),['Pinion front']),(6,(2,15,31),['Pinion back']),(7,(-9,0,52),['Snuffer cheek back','Snuffer cheek front','Snuffer strap']),(7,(-15,0,45),['Snuffer cap']),(8,(-15,0,37),['Snuffer ring']),(8,(-15,0,29),['Rubber seal']),
      (9,(27,0,24),['Return plunger']),(9,(27,-3,31),['Rack front']),(9,(27,3,31),['Rack back']),(10,(27,0,38),['Lever carriage']),(11,(27,0,49),['Thumb lever']),(12,(0,36,4),['Pivot axle']),(13,(0,42,2),['Pivot rivet'])]
    ang0=0.; wh=0.; cam=bpy.data.cameras.new('MO'); co=O.new('MO',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_width=36; cam.lens=85; cam.clip_start=.01; cam.dof.use_dof=True; cam.dof.aperture_fstop=22
    ANCH={'Thumb lever':('Thumb lever',(12,-6,77.4)),'Rack':('Rack front',(2.6,-3.7,75.4)),'Rack exploded':('Rack front',(2.6,-3.7,74.4)),'Pinion':('Pinion front',(-1.93,-3.8,72.65)),'Flint wheel':('Flint wheel',(-1.93,-1.2,72.65)),'Flint':('Flint',(-1.9,-.8,67.6)),'Snuffer cap':('Snuffer cap',(-12.2,-3.2,74.8)),'Burner':('Burner top',(-12.5,0,70.0)),'Return spring post':('Return post',(9.2,-3.0,67.6)),'Side plate':('Side plate PENGUIN',(-2,-4.8,70)),'Flame regulator':('Burner knurl',(-12.5,-4.9,67.9)),'Regulator screw':('Regulator screw',(-19.6,-.6,67.6))}
    bpy.context.view_layer.update()                                    # the rest pose must be up to date before the anchors are tied to it
    N=288; TR={}; world={o.name:o.matrix_world.copy() for o in kids(R)}
    for i in range(N):
        e=lambda k: 1-ease((i-40-k*4.2)/34.); press=0.
        for k,d,names in PART:
            for nm in names: O[nm].delta_location=tuple(q*MM*e(k) for q in d)
        f=1-ease((i-236)/26.); f0=e(2); pl=(0,-(31*f+12*f0),-(13.5*f))                          # the front plate waits below so that the gearing stays visible
        O['Side plate PENGUIN'].delta_location=tuple(q*MM for q in pl); g=1-ease((i-246)/26.); scr.delta_location=tuple(q*MM for q in (0,-(43*g+12*f0),-(13.5*g)))
        t=(i-142)/24.*.42; press=float(fx.press_curve(t,1.45)) if i>=142 else 0.; ang=P.OPEN*press; V.rotation_euler.y=math.radians(ang); LV.location.z=-P.TRAVEL*press*MM; wh=max(wh,ang); WH.rotation_euler.y=math.radians(wh-ang)
        u=ease(i/130.); z=ease((i-70)/70.); az,el,dist=math.radians(-31+20*u+6*ease((i-228)/60.)),math.radians(17-6.5*u),424-218*z; tg=np.array([0+2.0*z,0,93-20.5*z]); lc=tg+dist*np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)]); stage.aim(co,lc,tg); cam.dof.focus_distance=dist*MM; bpy.context.view_layer.update()
        TR[i]={k:[round(c,4) for c in w2c(S,co,O[nm].matrix_world@(world[nm].inverted()@Vector(np.array(q)*MM)))[:2]] for k,(nm,q) in ANCH.items()}; TR[i]['press']=press
        if i in frames(N): shoot(i)
    json.dump(TR,open(OUT+'/labels.json','w'))
if what=='set':                                                        # the stage from outside, with every camera move drawn in
    S.frame_set(63); gold=mat('MO path',lambda t: t.out(t.n('ShaderNodeEmission',{0:(1.,.55,.16),1:1.6}))); frm=mat('MO frustum',lambda t: t.out(t.n('ShaderNodeEmission',{0:(.10,.62,.40),1:1.5})))
    def tube(name,pts,r,m):
        c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; s=c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(q,'co',(*w,1)) for q,w in zip(s.points,pts)]; c.materials.append(m); o=O.new(name,c); S.collection.objects.link(o)
    keep={o.name:o.matrix_world.copy() for o in (O['LIGHTER'],O['ASHTRAY'])}
    for name,f0,n in eval(S['shots']):
        cam=O[f'Cam {name}']; L=[]
        for f in range(f0,f0+n,3): S.frame_set(f); L.append(cam.matrix_world.copy())
        tube('path '+name,[m.translation for m in L],.0011,gold); m=L[-1]; w=.030; h=w*9/16; d=.052; K=[m@Vector(q) for q in ((-w/2,-h/2,-d),(w/2,-h/2,-d),(w/2,h/2,-d),(-w/2,h/2,-d))]; C=m.translation
        tube('rect '+name,K+[K[0]],.0008,frm); [tube(f'ray {name}{j}',[C,k],.0006,frm) for j,k in enumerate(K)]
    S.frame_set(63); cam=bpy.data.cameras.new('MO'); co=O.new('MO',cam); S.collection.objects.link(co); S.camera=co; cam.lens=30; stage.aim(co,np.array([650,-960,500.]),np.array([-50,-70,120.])); shoot(0)
print('DONE',what,flush=True)
