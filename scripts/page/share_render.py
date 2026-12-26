"""share_render.py - the picture behind the title of links on social networks (1200 x 630, rendered at 2400 x 1260).
  Blender -b vintage_lighter.blend -P scripts/page/share_render.py -- <folder> <samples> <percent> [name ...]"""
import bpy,sys,mathutils,math; a=sys.argv[sys.argv.index('--')+1:]
S=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.device='GPU'; S.cycles.samples=int(a[1]); S.cycles.adaptive_threshold=.012; S.render.use_motion_blur=False; S.render.dither_intensity=1.
S.frame_set(900); [S.timeline_markers.remove(k) for k in list(S.timeline_markers)]; D=bpy.data.objects; c=D['Cam 9 Flame and finale'].copy(); c.data=c.data.copy(); c.animation_data_clear(); c.data.animation_data_clear(); c.constraints.clear(); S.collection.objects.link(c); S.camera=c; c.data.dof.use_dof=False; c.data.sensor_width=36; c.data.sensor_fit='HORIZONTAL'
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=2400,1260,int(a[2]); S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='16'; E0=S.view_settings.exposure
#      direction to the camera | distance | lens | point in the middle | shift | exposure
V=dict(set=((-.16,-1.,.44),.55,85,(0,0,.0475),(-.222,-.021),.85))
for n in a[3:] or V:
    v,dist,lens,t,sh,ex=V[n]; v=mathutils.Vector(v).normalized(); t=mathutils.Vector(t); c.location=t+v*dist; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(-v).to_track_quat('-Z','Y'); c.data.lens=lens; c.data.shift_x,c.data.shift_y=sh; S.view_settings.exposure=E0+ex; bpy.context.view_layer.update()
    S.render.filepath=f'{a[0]}/{n}.png'; bpy.ops.render.render(write_still=True); print('SHARE DONE',n,flush=True)
