"""relief_stills.py - the monogram and the PENGUIN plate straight from the front, framed exactly like the traced photos.  Blender -b vintage_lighter.blend -P making_of/relief_stills.py"""
import bpy, os, sys, math
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))+'/src/prep'; S=bpy.context.scene; O=bpy.data.objects; S.timeline_markers.clear(); S.frame_set(790); p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.kernel_optimization_level='OFF'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]
S.cycles.device='GPU'; S.cycles.samples=160; R=O['LIGHTER']; c=bpy.data.cameras.new('o'); c.type='ORTHO'; c.clip_start=.001; co=O.new('o',c); S.collection.objects.link(co); S.camera=co; S.render.resolution_percentage=100
print('objects',[(o.name,[round(v*1000,1) for v in o.matrix_world.translation],round(math.degrees(o.rotation_euler.z),1)) for o in (R,O['Dior monogram 1'],O['Dior monogram 2'],O['Side plate PENGUIN'])])
def world(o):                                                          # centre of an object's own mesh, in lighter coordinates
    P=[R.matrix_world.inverted()@o.matrix_world@v.co for v in o.data.vertices]; lo=Vector([min(q[i] for q in P) for i in range(3)]); hi=Vector([max(q[i] for q in P) for i in range(3)]); return lo,hi
for name,W,H,size in (('emb',1200,1000,None),('pen',1134,1206,None)):
    if name=='pen': cx,cz,w=(-8.4+4.2)/2,(65.6+79)/2,12.6; ctr=Vector((cx,-4.9,cz))*.001; n=Vector((0,-1,0))
    else:
        lo,hi=world(O['Dior monogram 1']); m=(lo+hi)/2; print('monogram box mm',[round(v*1000,2) for v in lo],[round(v*1000,2) for v in hi]); n=Vector((m.x,m.y,0)).normalized(); kx=1730/5.; ky=1370/3.85; w=1920/kx; t=Vector((0,0,1)).cross(n); ctr=Vector((n.x*.0238,n.y*.0238,m.z))+t*((960-935)/kx*.001)+Vector((0,0,(815-800)/ky*.001))
    ctr=R.matrix_world@ctr; n=(R.matrix_world.to_3x3()@n).normalized(); co.location=ctr+n*.25; co.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler(); c.ortho_scale=(w if W>=H else w*H/W)*.001; S.render.resolution_x,S.render.resolution_y=W,H; S.render.filepath=f'{OUT}/{name}_render.png'; bpy.ops.render.render(write_still=True); print('STILL',name,flush=True)
