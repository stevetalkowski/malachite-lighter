"""build.py - assembles everything into vintage_lighter.blend:   Blender -b --factory-startup -P scripts/build.py
Real scale (1 unit = 1 m). Lighter and ashtray are separate hierarchies; nine shots, each with its own camera bound to a timeline marker."""
import bpy, sys, os, math, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); T0=time.time()
import numpy as np, parts as P, materials, stage, fx; from geo import *; from shade import mat
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS=24; KEY=2.8; LOW=.42
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=FPS; S.unit_settings.system='METRIC'; S.unit_settings.length_unit='MILLIMETERS'; S.unit_settings.scale_length=1.
M=materials.library(); L=coll('Lighter'); A=coll('Ashtray'); E=coll('Studio'); X=coll('Spark and flame'); C=coll('Cameras')
def emp(n,loc,par=None,c=L): e=bpy.data.objects.new(n,None); c.objects.link(e); e.location=np.array(loc)*MM; e.parent=par; e.empty_display_size=.01; return e
root=emp('LIGHTER',(0,0,0)); piv=emp('Snuffer pivot',(P.PV[0],0,P.PV[1]),root); lv=emp('Lever slide',(0,0,0),root); ash=emp('ASHTRAY',(0,0,0),None,A)
for f in (P.body,P.bodyband,P.bodymonograms,P.collar,P.dome,P.plates,P.flint,P.valve,P.post): f(L,M,root)
for f in (P.snuffer,P.pinions,P.ratchet): f(L,M,piv)
wheel=P.flintwheel(L,M,piv); P.lever(L,M,lv); P.ashtray(A,M,ash); cy=stage.cyc(mat('Cyc paint',materials.cyc,.10),E,h=1000.); W,_=stage.world(100.,22.,KEY); stage.render(112,100); screw=bpy.data.objects['Pivot screw']
flame=fx.flame(X,root); D=bpy.data
def lamp(n,loc,col,rad,par=root): l=D.lights.new(n,'POINT'); o=D.objects.new(n,l); X.objects.link(o); o.parent=par; o.location=np.array(loc)*MM; l.color=col; l.shadow_soft_size=rad*MM; o.visible_glossy=False; o.visible_camera=False; l.energy=0; return o
glow=[lamp('Flame glow low',fx.NOZ+[0,0,8],(1.,.40,.09),2.8),lamp('Flame glow mid',fx.NOZ+[0,0,14],(1.,.45,.12),3.2),lamp('Flame glow high',fx.NOZ+[0,0,20],(1.,.45,.12),2.6)]; GW=(.30,1.,.85); flash=lamp('Spark flash',fx.STRIKE,(1.,.70,.22),2.6); front=lamp('Spark flash front',fx.STRIKE+np.array([-3.,-9.5,2.5]),(1.,.68,.20),3.)      # the sparks on the viewer's side
# ------------------------------------------------------------------ shots
def mixl(a,b,u): return a+(b-a)*u
def soft(u): return .45*u+.55*(u*u*(3-2*u))
def cam(az,el,dist,tgt,lens,fs,focus=None): a,e=math.radians(az),math.radians(el); t=np.array(tgt,float); return dict(loc=t+dist*np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]),tgt=t,lens=lens,fs=fs,focus=np.array(focus if focus is not None else tgt,float))
def local(p,x,y,rot): a=math.radians(rot); return np.array([x+p[0]*math.cos(a)-p[1]*math.sin(a),y+p[0]*math.sin(a)+p[1]*math.cos(a),p[2]])      # point on the lighter -> world
def blend(c0,c1,u): return {k:mixl(c0[k],c1[k],u) for k in c0}
R_=lambda u,a,b: mixl(a,b,u)
def s_set(u,f): v=soft(u); return dict(lig=(-34,8,R_(u,-20,6)),ash=(46,-18,R_(u,10,30)),cam=blend(cam(-9,23,500,(12,-6,33),75,9,(-34,-16,45)),cam(3,14,418,(13,-6,35.5),75,9,(-34,-16,45)),v))
def s_turn(u,f): v=soft(u); return dict(lig=(0,0,R_(u,-24,336)),ash=None,cam=blend(cam(0,25,452,(0,0,38.5),85,10,(0,-20,45)),cam(0,8,418,(0,0,39.5),85,10,(0,-20,45)),v))
def s_knot(u,f): v=soft(u); return dict(lig=(0,0,R_(v,40,-7)),ash=None,cam=blend(cam(-14,16,128,(0,-20,40.2),100,13,(0,-23.6,40.6)),cam(4,9,104,(0,-20,40.9),100,13,(0,-23.8,40.6)),v),side=R_(v,122,96))
def s_mono(u,f): v=soft(u); return dict(lig=(0,0,R_(v,-60,-42)),ash=None,cam=blend(cam(-4,20,116,(0,-20,49.6),110,13,(0,-23.6,51.2)),cam(5,13,92,(0,-20,50.6),110,13,(0,-23.8,51.4)),v),side=R_(v,120,98))
def s_ash(u,f): v=soft(u); return dict(lig=(0,4000,24),ash=(0,0,R_(u,-24,20)),cam=blend(cam(-8,12,330,(0,0,9),80,10,(0,-44,10)),cam(6,57,408,(0,3,5),80,10,(0,-6,8)),v))
def s_rim(u,f): v=soft(u); return dict(lig=(0,4000,-20),ash=(0,0,R_(v,79,66)),cam=blend(cam(-7,30,172,(0,37,9.5),100,13,(0,46,12)),cam(5,38,120,(0,45,11.5),100,13,(0,48.7,13)),v),side=R_(v,104,128))
def s_mech(u,f): v=soft(u); r=R_(v,66,-12); return dict(lig=(0,0,r),ash=None,cam=blend(cam(0,31,214,(0,0,69),95,15,local((-9,-1,69),0,0,66)),cam(0,14,172,(0,0,70.5),95,15,local((-2,-5,71.5),0,0,-12)),v))
SEAT=6.42                                                                   # floor of the dish: the lighter stands on the glaze
IG8,REL8,IG9,REL9=26,62,38,84                                               # thumb down / thumb up, in the close and in the wide shot (the flame burns for 1.5 and 1.9 s)
def path(p,q,w): L=[mixl(np.array(a,float),np.array(b,float),w) for a,b in zip(p,q)]; L[2]=math.exp(mixl(math.log(p[2]),math.log(q[2]),w)); return tuple(L)      # az, el, distance (constant zoom speed), target, lens, f-stop, focus
def s_fire(u,f):
    r=R_(u,44,34); on=lambda x,y,z: local((x,y,z+SEAT),0,0,r); a=(-7,36,352,on(-1,0,68),80,16,on(-10,0,70)); b=(2,29,262,on(-3,0,72),80,16,on(-10,0,71))
    return dict(lig=(0,0,r,SEAT),ash=(0,0,r+20),cam=cam(*path(a,b,soft(u))),lvl=LOW)
def s_hero(u,f):
    r=R_(u,58,36); a=(-10,23,690,(0,0,47.5),85,10,(-6,-14,62)); b=(3,13,522,(0,0,49.5),85,10,(-6,-14,68))
    return dict(lig=(0,0,r,SEAT),ash=(0,0,r+20),cam=cam(*path(a,b,soft(u))),lvl=LOW)
SHOTS=[('1 The set',s_set,126),('2 Lighter turntable',s_turn,228),('3 Woven knot',s_knot,100),('4 Dior monogram',s_mono,84),('5 Ashtray',s_ash,114),('6 Ashtray rim',s_rim,82),('7 Mechanism',s_mech,120),('8 Ignition',s_fire,96),('9 Flame and finale',s_hero,150)]
OVERLAP=12
# ------------------------------------------------------------------ bake every frame
key=lambda o,p,f,i=-1: o.keyframe_insert(p,index=i,frame=f)
nodes=lambda m: D.materials[m].node_tree.nodes; clock,size,gust=[nodes('Flame')[n].outputs[0] for n in ('Flame clock','Flame size','Flame gust')]; level=W.node_tree.nodes['HDRI level'].outputs[0]; spin=[n for n in W.node_tree.nodes if n.type=='MAPPING'][0].inputs[2]; eul=None
f0=1; spark_t=([],[]); FAST=[]; rng=np.random.default_rng(5); PLAN=[]
flick=lambda t: .10*math.sin(t*23.1)+.07*math.sin(t*37.7+1.3)+.05*math.sin(t*61.+.4)
for name,fn,N in SHOTS:
    o=stage.camera(f'Cam {name}',(0,-300,60),(0,0,40),85,8,None,C); mk=S.timeline_markers.new(name,frame=f0); mk.camera=o; PLAN.append((name,f0,N)); tau=0.; wh=0.; prev=None; scr=-14.
    for f in range(N):
        fr=f0+f; s=fn(f/(N-1),f); press=0.; fire=None
        if fn in (s_fire,s_hero):
            ig,hold=(IG8,(REL8-IG8)/FPS) if fn is s_fire else (IG9,(REL9-IG9)/FPS); tau=(f-ig)/FPS; press=float(fx.press_curve(tau,hold)); fire=(tau,hold)
            if 0<f-ig<8: spark_t[fn is s_hero].append((fr,f-ig))
            if abs(float(fx.press_curve(tau+.5/FPS,hold))-press)>.004: FAST.append(fr)
        x,y,r,z=(*s['lig'],0.)[:4]; root.location=(x*MM,y*MM,z*MM); root.rotation_euler.z=math.radians(r); key(root,'location',fr); key(root,'rotation_euler',fr,2)
        on=s['ash'] is not None; x,y,r=s['ash'] or (0,3000,0); ash.location=(x*MM,y*MM,0); ash.rotation_euler.z=math.radians(r); key(ash,'location',fr); key(ash,'rotation_euler',fr,2)
        ang=P.OPEN*press; piv.rotation_euler.y=math.radians(ang); lv.location.z=-P.TRAVEL*press*MM; wh=max(wh,ang); wheel.rotation_euler.y=math.radians(wh-ang); key(piv,'rotation_euler',fr,1); key(lv,'location',fr,2); key(wheel,'rotation_euler',fr,1)
        screw.delta_rotation_euler.y=math.radians(-14+16*float(fx.ease((press-.35)/.4))); screw.keyframe_insert('delta_rotation_euler',index=1,frame=fr)       # the loose pivot screw is dragged along a little
        c=s['cam']; stage.aim(o,c['loc'],c['tgt']); q=o.rotation_quaternion.copy(); 
        if prev and q.dot(prev)<0: q.negate()
        prev=q; o.rotation_quaternion=q; o.data.lens=c['lens']; o.data.dof.aperture_fstop=c['fs']; fwd=(c['tgt']-c['loc'])/np.linalg.norm(c['tgt']-c['loc']); o.data.dof.focus_distance=float((c['focus']-c['loc'])@fwd)*MM
        key(o,'location',fr); key(o,'rotation_quaternion',fr); o.data.keyframe_insert('lens',frame=fr); o.data.dof.keyframe_insert('focus_distance',frame=fr)
        eul=stage.aim_sky(s.get('side',100.),s.get('tilt',22.)).to_euler('XYZ',eul) if eul else stage.aim_sky(100.,22.).to_euler('XYZ'); spin.default_value=tuple(eul); spin.keyframe_insert('default_value',frame=fr)
        level.default_value=s.get('lvl',KEY); level.keyframe_insert('default_value',frame=fr)
        sz=0.
        if fire: t,h=fire; sz=fx.flame_size(t,h)*(1+.09*4*flick(t)*min(max(t,0)*3,1)*.8); gust.default_value=fx.gust(max(t,0),h); gust.keyframe_insert('default_value',frame=fr); clock.default_value=t; clock.keyframe_insert('default_value',frame=fr)
        size.default_value=max(sz,.001); size.keyframe_insert('default_value',frame=fr); flame.hide_render=flame.hide_viewport=sz<.02; key(flame,'hide_render',fr); key(flame,'hide_viewport',fr)
        for k,l in enumerate(glow): l.data.energy=.042*GW[k]*sz*(1+flick(tau+k*.31)*.8); l.data.keyframe_insert('energy',frame=fr)
    f0+=N
en=fx.sparks(X,root,spark_t[0]); en.update(fx.sparks(X,root,spark_t[1],seed=23,width=1.25)); fl=sorted(en)
for fr in fl:
    for q in (fr-1,fr,fr+1):
        for l,k in ((flash,1.),(front,.40)): l.data.energy=en.get(q,0.)*k; l.data.keyframe_insert('energy',frame=q)
for l in (flash,front):                                                     # a flash is on or off, nothing in between
    for b in l.data.animation_data.action.layers[0].strips[0].channelbags:
        for u in b.fcurves:
            for p_ in u.keyframe_points: p_.interpolation='CONSTANT'
S.frame_start=1; S.frame_end=f0-1; S.camera=D.objects['Cam 1 The set']; S['shots']=str(PLAN); S['overlap']=OVERLAP
print('SHOTS',PLAN,'| spark frames',sum(v>0 for v in en.values()),'max',round(max(en.values()),2)); print('film',(f0-1-OVERLAP*(len(SHOTS)-1))/FPS,'s')
S.frame_set(1); bpy.ops.file.make_paths_relative() if False else None; out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else ROOT+'/vintage_lighter.blend'; open(os.path.splitext(out)[0]+'_fast.txt' if '--' in sys.argv else ROOT+'/scripts/fast_frames.txt','w').write(','.join(map(str,FAST))); print('FAST',FAST); bpy.ops.wm.save_as_mainfile(filepath=out,compress=True); print('saved',f'{time.time()-T0:.1f}s')
