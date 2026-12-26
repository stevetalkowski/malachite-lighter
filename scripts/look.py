"""look.py - look-development stills:  Blender -b --factory-startup -P look.py -- <out prefix> <view,view,...> [samples] [pct] [cfg cfg ...]   cfg: side=-58,tilt=14,str=2,alb=.2,press=0,exp=0,turn=0"""
import bpy, sys, os, math, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, parts as P, materials, stage; from geo import *; from shade import mat
a=sys.argv[sys.argv.index('--')+1:]; out,views=a[0],a[1].split(','); g=lambda i,d: float(a[i]) if len(a)>i else d; spp,pct=int(g(2,48)),int(g(3,50)); cfgs=a[4:] or ['look=0']
bpy.ops.wm.read_factory_settings(use_empty=True); M=materials.library(); L=coll('Lighter'); A=coll('Ashtray'); E=coll('Studio')
def emp(n,loc,par=None,c=L): e=bpy.data.objects.new(n,None); c.objects.link(e); e.location=np.array(loc)*MM; e.parent=par; return e
root=emp('Lighter',(0,0,0)); piv=emp('Snuffer pivot',(P.PV[0],0,P.PV[1]),root); lv=emp('Lever slide',(0,0,0),root); ash=emp('Ashtray',(0,0,0),None,A)
for f in (P.body,P.bodyband,P.bodymonograms,P.collar,P.dome,P.plates,P.flint,P.valve,P.post): f(L,M,root)
for f in (P.snuffer,P.pinions,P.flintwheel,P.ratchet): f(L,M,piv)
P.lever(L,M,lv); P.ashtray(A,M,ash); stage.cyc(mat('Cyc paint',materials.cyc),E); stage.render(spp,pct)
ash.location=(.088,-.030,0); ash.rotation_euler.z=math.radians(20)
V=dict(set=((-60,-430,150),(38,-8,36),70,11,(0,-24,45)),lighter=((-70,-260,120),(0,0,42),75,9,(-6,-24,45)),mech=((-62,-150,112),(-1,0,69),95,16,(-2,-5,71)),mech2=((-150,-40,118),(-6,0,67),100,16,(-10,0,68)),plate=((-16,-120,84),(-2,-5,71.5),120,18,(-2,-5,71)),knot=((16,-105,58),(0,-23.8,42),100,14,(0,-23.8,41)),mono=((74,-74,70),(16.8,-16.8,50.5),110,14,(16.8,-16.8,51)),ash=((60,-190,130),(88,-30,6),80,11,(88,-45,8)),ashm=((150,-120,80),(118,-5,10),100,12,(118,-5,12)),tips=((34,-74,112),(1.5,-1,77),130,16,(1,-3,78)),top=((10,-70,190),(3,0,74),110,14,(3,0,77)),collar=((40,-90,78),(12,-19,55),130,14,(12,-19.5,55)),open=((-88,-140,112),(-4,0,73),95,16,(-4,-4,72)),openend=((-120,-14,112),(-6,0,71),100,16,(-9,0,71)))
for ci,cfg in enumerate(cfgs):
    k=dict(side=100.,tilt=22.,str=2.8,alb=.12,press=0.,exp=0.,turn=0.,ry=0.); k.update({q.split('=')[0]:float(q.split('=')[1]) for q in cfg.split(',')}); stage.world(k['side'],k['tilt'],k['str']); mat('Cyc paint',materials.cyc,k['alb']); bpy.context.scene.view_settings.exposure=k['exp']; bpy.context.scene.view_settings.look=['AgX - Medium High Contrast','AgX - High Contrast','AgX - Punchy','AgX - Very High Contrast'][int(k.get('look',0))]
    piv.rotation_euler.y=math.radians(P.OPEN*k['press']); lv.location.z=-P.TRAVEL*MM*k['press']; root.rotation_euler.z=math.radians(k['turn'])
    for v in views:
        l,t,f,fs,fo=V[v]; o=stage.camera('c',l,t,f,fs,fo,E); bpy.context.scene.camera=o; t0=time.time(); bpy.context.scene.render.filepath=f'{out}_{v}_{ci}.png' if len(cfgs)>1 else f'{out}_{v}.png'; bpy.ops.render.render(write_still=True); print('VIEW',v,cfg,f'{time.time()-t0:.1f}s',flush=True)
