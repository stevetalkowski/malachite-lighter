"""Vision Pro model, step 2 - bakes the film materials into pictures.
  Blender -b <workdir>/low.blend -P scripts/vision_pro/usdz_2_bake.py -- <workdir> [pass ...]
Every picture is saved as <set>_<pass>.npy; finished ones are skipped, so the script can simply be started again after a crash.
No margin here: it would run over the neighbouring pieces. Step 3 fills the space between them."""
import bpy, sys, os, math, time, ast, numpy as np
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; WANT=A[1:]; S=bpy.context.scene; D=bpy.data; T0=time.time(); SET=ast.literal_eval(S['sets'])
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type=='METAL'
S.render.engine='CYCLES'; S.cycles.device='GPU'; S.cycles.use_denoising=False; S.cycles.use_adaptive_sampling=False; S.render.use_persistent_data=True; S.render.use_motion_blur=False
B=S.render.bake; B.use_clear=False; B.margin=0; B.normal_space='TANGENT'
low={o.name[2:]:o for o in D.collections['Low'].all_objects}; high={n:D.objects[n] for n in low}
SIZE=dict(body=(4096,1680),under=(1024,1024),gold=(4096,512),bronze=(4096,4096),ash_top=(3072,3072),ash_under=(2048,2048),ash_gold=(4096,512))
K=lambda **k: k
RES=dict(color=K(),rm=K(body=(2048,840),under=(512,512),bronze=(2048,2048),ash_top=(2048,2048),ash_under=(1024,1024)),normal=K(body=None,under=None,bronze=(4096,4096),ash_top=None,ash_under=None))
SMALL=dict(body=(1024,420),under=(512,512),gold=(2048,256),bronze=(2048,2048),ash_top=(1024,1024),ash_under=(512,512),ash_gold=(2048,256)); LIT=dict(body=(1024,420),under=None,gold=(1024,128),bronze=(1024,1024),ash_top=(512,512),ash_under=None,ash_gold=(1024,128))
# ---------------- materials: the output is rewired for every pass
used={m for o in list(low.values())+list(high.values()) for m in o.data.materials if m}; MAIN={}
for m in used:
    nt=m.node_tree; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); n=out.inputs[0].links[0].from_node; n=n.inputs[2].links[0].from_node if n.type=='MIX_SHADER' else n; assert n.type=='BSDF_PRINCIPLED',m.name; MAIN[m]=(out,n)
    for c in [c for c in nt.nodes if c.type=='CAMERA']:                       # the fine print screen is left out: a texture cannot hold it, it would only shimmer
        for l in list(c.outputs[2].links): s=l.to_socket; nt.links.remove(l); s.default_value=1.
    t=nt.nodes.new('ShaderNodeTexImage'); t.name='_T'; nt.nodes.active=t; e=nt.nodes.new('ShaderNodeEmission'); e.name='_E'; c=nt.nodes.new('ShaderNodeCombineColor'); c.name='_C'; w=nt.nodes.new('ShaderNodeBsdfDiffuse'); w.name='_W'; w.inputs[0].default_value=(.4,.4,.4,1)
def feed(nt,src,dst):
    [nt.links.remove(l) for l in list(dst.links)]
    if src.is_linked: nt.links.new(src.links[0].from_socket,dst)
    else: x=src.default_value; dst.default_value=tuple(x) if hasattr(x,'__len__') else ((x,x,x,1) if dst.type=='RGBA' else x)
def wire(mode):
    for m,(out,p_) in MAIN.items():
        nt=m.node_tree; N=nt.nodes; e,c=N['_E'],N['_C']
        if mode=='color': feed(nt,p_.inputs['Base Color'],e.inputs[0]); nt.links.new(e.outputs[0],out.inputs[0])
        elif mode=='rm': feed(nt,p_.inputs['Roughness'],c.inputs[1]); feed(nt,p_.inputs['Metallic'],c.inputs[2]); [nt.links.remove(l) for l in list(e.inputs[0].links)]; nt.links.new(c.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],out.inputs[0])
        else: nt.links.new((N['_W'] if mode=='light' else p_).outputs[0],out.inputs[0])
tm=D.materials.new('Bake target'); tm.use_nodes=True; tn=tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active=tn; dummy=D.images.new('dummy',16,16,alpha=True,float_buffer=True)
W0=S.world; dark=D.worlds.new('dark'); dark.use_nodes=True; [n.inputs[0].__setattr__('default_value',(0,0,0,1)) for n in dark.node_tree.nodes if n.type=='BACKGROUND']
lamps=[o for o in D.collections['Spark and flame'].all_objects if o.type=='LIGHT']; [o.data.animation_data_clear() for o in lamps]
def run(name,mode,typ,res,spp,objs,frame=1,show=None,ext=.08,flt=None):
    """one pass over all parts that belong to the missing pictures"""
    need={s:r for s,r in res.items() if r and not os.path.exists(f'{OUT}/{s}_{name}.npy')}
    if not need or (WANT and name not in WANT): return
    t0=time.time(); S.frame_set(frame); wire(mode); S.cycles.samples=spp; img={s:D.images.new(f'{s}_{name}',*r,alpha=True,float_buffer=True,is_data=True) for s,r in need.items()}
    for i in img.values(): i.generated_color=(0,0,0,0)
    for o in high.values(): o.hide_render=True
    for n,o in low.items():
        if not any(s in need for s in SET[n].values()): continue
        relief='gold' in str(SET[n]) and mode in ('color','rm','normal'); [q.__setattr__('hide_render',not(q is o or (show and show(k)))) for k,q in low.items()]
        bpy.ops.object.select_all(action='DESELECT'); keep=list(o.data.materials)
        if relief:                                                          # the fine relief is projected onto the light mesh
            for i in range(len(o.data.materials)): o.data.materials[i]=tm
            tn.image=img[SET[n]['*']]; h=high[n]; h.hide_render=False; h.select_set(True)
        else:
            for m in {m for m in o.data.materials if m}: m.node_tree.nodes['_T'].image=img.get(SET[n].get(m.name,SET[n]['*']),dummy)
        o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.uv_layers.active=o.data.uv_layers['bake']; B.use_selected_to_active=relief; B.cage_extrusion=ext*.001; B.max_ray_distance=ext*.0025
        bpy.ops.object.bake(type=typ,uv_layer='bake',**({'pass_filter':flt} if flt else {}))
        if relief: [o.data.materials.__setitem__(i,m) for i,m in enumerate(keep)]; h.hide_render=True
    for s,i in img.items():
        w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); np.save(f'{OUT}/{s}_{name}.npy',a.reshape(h,w,4)[::-1].astype(np.float16)); print(f'  {s}_{name}',i.size[:],'filled',round(float((a[3::4]>0).mean()),2),'mean',np.round(a.reshape(-1,4)[a[3::4]>0].mean(0),3).tolist(),flush=True); D.images.remove(i)
    print(f'[{time.time()-T0:5.0f}s] pass {name}: {time.time()-t0:.0f} s',flush=True)
CLOSED,OPEN=870,900; lig=lambda n: not n.startswith('Ash'); every=lambda n: True
run('color','color','EMIT',{**SIZE,**RES['color']},24,low); run('rm','rm','EMIT',{**SIZE,**RES['rm']},24,low); run('normal','normal','NORMAL',{**SIZE,**RES['normal']},24,low)
# ---- how much of the room every point sees: thumb up and thumb down, on the ashtray and alone
bronze={k:SMALL[k] for k in ('bronze','gold')}; china={k:SMALL[k] for k in ('body','under')}; tray={k:SMALL[k] for k in ('ash_top','ash_under','ash_gold')}; S.world.light_settings.distance=.014
run('ao0','ao','AO',bronze,192,low,CLOSED,every); run('ao1','ao','AO',{'bronze':SMALL['bronze']},192,low,OPEN,every); S.world.light_settings.distance=.060; run('aoset','ao','AO',{**china,**tray},192,low,CLOSED,every); run('aosolo','ao','AO',china,192,low,CLOSED,lig)
# ---- light of the flame and of the sparks alone, on white
S.world=dark; GWT=dict(low=.30,mid=1.,high=.85)
for name,on in (('flame',lambda n: GWT.get(n.split()[-1],0) if 'glow' in n else 0),('flash',lambda n: 1. if n=='Spark flash' else .4 if n=='Spark flash front' else 0)):
    for l in lamps: l.data.energy=.05*on(l.name); l.hide_render=not on(l.name)
    run(name,'light','DIFFUSE',{**SIZE,**LIT},96,low,OPEN,every,flt={'DIRECT','INDIRECT'})
print('ALL DONE',f'{time.time()-T0:.0f} s',flush=True)
