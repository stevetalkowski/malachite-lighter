"""flame_stages.py - the flame shader taken apart, for the making-of and the guide:  Blender -b guide/spark_and_flame_demo.blend -P making_of/flame_stages.py -- <stage 1-5> <frames> [device]"""
import bpy, sys, os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; st,n=int(a[0]),int(a[1]); OUT=os.path.dirname(os.path.abspath(__file__))+f'/src/flame{st}'; os.makedirs(OUT,exist_ok=True)
S=bpy.context.scene; f=bpy.data.objects['Flame']; T=bpy.data.materials['Butane flame'].node_tree; L={x.label:x for x in T.nodes if x.label}; N=T.nodes
f.animation_data_clear(); f['size']=1.; f['playback']=.55; f['turbulence']=0. if st==1 else 1.; bpy.data.objects['Sparks'].hide_render=True
if st in(1,2):                                                         # only the outline: even, neutral glow wherever q < 1
    k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=190.; T.links.new(L['soft edge'].outputs[0],k.inputs[0]); T.links.new(k.outputs[0],L['gold body'].inputs[1]); [T.links.remove(q) for q in list(L['gold body'].inputs[0].links)]; L['gold body'].inputs[0].default_value=(.62,.70,.66,1)
if st in(1,2,3): N['Blue strength'].outputs[0].default_value=0.
if st==4: N['Gold strength'].outputs[0].default_value=0.
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.name!='Flame glow': o.hide_render=True
bpy.data.lights['Flame glow'].animation_data_clear(); bpy.data.lights['Flame glow'].energy=.03 if st>2 else .012
for n_ in('Flint wheel','Base'): bpy.data.objects[n_].hide_render=True
S.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); S.render.film_transparent=False; S.render.resolution_x,S.render.resolution_y=336,704; S.render.resolution_percentage=100; c=S.camera; c.data.lens=85; c.data.sensor_fit='VERTICAL'; c.data.sensor_height=36; c.location=(0,-.0975,.0125); c.rotation_euler=(Vector((0,0,.0125))-c.location).to_track_quat('-Z','Y').to_euler()
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.kernel_optimization_level='OFF'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.device='GPU'; S.cycles.samples=48; S.cycles.volume_bounces=0; S.cycles.max_bounces=3; S.render.use_persistent_data=True
for i in range(n):
    fp=f'{OUT}/{i:04d}.png'
    if os.path.exists(fp): continue
    S.frame_set(40+i); S.render.filepath=fp; bpy.ops.render.render(write_still=True)
print('DONE stage',st,flush=True)
