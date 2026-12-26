"""burst_steps.py - the strike burst of the practice file in four steps, for the guide:  Blender -b guide/spark_and_flame_demo.blend -P making_of/burst_steps.py"""
import bpy, os, numpy as np
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=R+'/making_of/src/burst/'; os.makedirs(O,exist_ok=True); S=bpy.context.scene; D=bpy.data
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.device='GPU'; S.cycles.samples=96
b=D.objects['Strike burst']; m=b.modifiers[0]; sock=lambda n: getattr(m.properties.inputs,[i for i in m.node_group.interface.items_tree if i.name==n][0].identifier); S.frame_set(12); D.objects['Flame'].hide_render=True; D.objects['Flame glow'].hide_render=True
c=w2c(S,S.camera,b.matrix_world.translation+Vector((-.0045,0,.0045))); hx=.255; hy=hx*(S.render.resolution_x/S.render.resolution_y)*.74; r=S.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=c.x-hx,c.x+hx,c.y-hy,c.y+hy
full={n:sock(n).value for n in ('Tips with a star','Ball (mm)')}; L=[D.objects[n] for n in ('Spark flash','Spark flash front')]
for k,(star,ball,flash) in enumerate(((0,0,0),(1,0,0),(1,1,0),(1,1,1)),1):
    if os.path.exists(O+f'step{k}.png'): continue
    sock('Tips with a star').value=full['Tips with a star']*star; sock('Ball (mm)').value=full['Ball (mm)']*ball; b.update_tag(); [setattr(l,'hide_render',not flash) for l in L]; D.objects['Flame'].hide_render=D.objects['Flame glow'].hide_render=not flash; r.filepath=O+f'_t{k}.png'; bpy.ops.render.render(write_still=True); os.rename(O+f'_t{k}.png',O+f'step{k}.png'); print('STEP',k,flush=True)
print('STEPS DONE',flush=True); os._exit(0)
