"""preview_render.py - the two pictures that open the models on an iPhone or Vision Pro.  Blender -b vintage_lighter.blend -P scripts/page/preview_render.py -- <folder> <samples> <percent>"""
import bpy,sys,mathutils; a=sys.argv[sys.argv.index('--')+1:]
S=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.device='GPU'; S.cycles.samples=int(a[1]); S.cycles.adaptive_threshold=.015; S.render.use_motion_blur=False; S.render.dither_intensity=1.
S.frame_set(900); [S.timeline_markers.remove(k) for k in list(S.timeline_markers)]; D=bpy.data.objects; c=D['Cam 9 Flame and finale'].copy(); c.data=c.data.copy(); c.animation_data_clear(); c.data.animation_data_clear(); c.constraints.clear(); S.collection.objects.link(c); S.camera=c; c.data.dof.use_dof=False; c.data.lens=85; c.data.sensor_width=36; c.data.shift_x=c.data.shift_y=0
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1200,1200,int(a[2]); S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='16'; S.view_settings.exposure+=.55
for n,dist,z in (('set',.415,.047),('lighter',.335,.050)):
    if n=='lighter':
        L=D['LIGHTER']; L.animation_data_clear(); L.location.z-=.006
        for o in (D['ASHTRAY'],*D['ASHTRAY'].children_recursive): o.hide_render=True
    v=mathutils.Vector((-.16,-1.,.36)).normalized(); t=mathutils.Vector((0,0,z)); c.location=t+v*dist; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(-v).to_track_quat('-Z','Y'); bpy.context.view_layer.update()
    S.render.filepath=f'{a[0]}/ar_{n}.png'; bpy.ops.render.render(write_still=True); print('AR DONE',n)
