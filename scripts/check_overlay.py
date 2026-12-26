"""check_overlay.py - lays the outlines of the finished model over the orthographic photo elevations.
   Blender -b vintage_lighter.blend -P scripts/check_overlay.py -- <tmp dir>      then      python3 scripts/check_overlay.py <tmp dir>"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[1].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import sys, os
ROOT=HOME; TMP=sys.argv[-1]
#        photo elevation                      x range   z range   px/mm  seen from
V={'front':('ortho_front.jpg',(-27,27),(-2,86),36,'front'),'back':('ortho_back.jpg',(-27,27),(-2,86),36,'back'),'side_burner':('ortho_side_burner.jpg',(-27,27),(-2,86),36,'side'),'front_mechanism':('mechanism/m_front0.jpg',(-21,21),(54,81),44,'front'),'side_mechanism':('mechanism/m_side.jpg',(-13,13),(64,81),70,'side')}
try: import bpy
except ImportError: bpy=None
if bpy:
    import colorsys, time
    from mathutils import Vector
    S=bpy.context.scene; S.timeline_markers.clear(); S.frame_set(127); O=bpy.data.objects; R=O['LIGHTER']; R.animation_data_clear(); R.location=(0,0,0); R.rotation_euler=(0,0,0)
    S.cycles.device='CPU'; S.cycles.samples=1; S.cycles.use_denoising=False; S.cycles.use_adaptive_sampling=False; S.cycles.pixel_filter_type='BOX'; S.cycles.filter_width=.01; S.view_settings.view_transform='Raw'; S.view_settings.look='None'; S.render.threads_mode='FIXED'; S.render.threads=6; S.render.dither_intensity=0; S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'; S.render.resolution_percentage=100
    L=[o for o in S.objects if o.type=='MESH' and (o.parent and o.parent.name in ('LIGHTER','Snuffer pivot','Lever slide')) and not o.name.startswith(('Sparks','Flame'))]
    for o in S.objects:
        if o.type in ('MESH','LIGHT') and o not in L: o.animation_data_clear(); o.hide_render=True
    for i,o in enumerate(sorted(L,key=lambda o:o.name)):
        m=bpy.data.materials.new('id'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*colorsys.hsv_to_rgb((i*.381966)%1,.55+.45*(i%3)/2,.35+.65*(i%5)/4),1); q=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(e.outputs[0],q.inputs[0]); o.data.materials.clear(); o.data.materials.append(m)
        for pl in o.data.polygons: pl.material_index=0
    c=bpy.data.cameras.new('o'); c.type='ORTHO'; c.clip_start=.001; co=O.new('o',c); S.collection.objects.link(co); S.camera=co
    for k,(f,x,z,ppm,fr) in V.items():
        cz=(z[0]+z[1])/2; d={'front':(0,-300),'back':(0,300),'side':(-300,0)}[fr]; co.location=Vector((d[0],d[1],cz))*.001; co.rotation_euler=(Vector((0,0,cz))*.001-co.location).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x=int((x[1]-x[0])*ppm); S.render.resolution_y=int((z[1]-z[0])*ppm); c.ortho_scale=max(x[1]-x[0],z[1]-z[0])*.001
        t=time.time(); S.render.filepath=f'{TMP}/id_{k}.png'; bpy.ops.render.render(write_still=True); print('ID',k,f'{time.time()-t:.1f}s',flush=True)
else:
    import numpy as np
    from PIL import Image
    from scipy.ndimage import binary_dilation as D
    for k,(f,x,z,ppm,fr) in V.items():
        p=Image.open(f'{ROOT}/measurements/{f}').convert('RGB'); i=Image.open(f'{TMP}/id_{k}.png').convert('RGBA'); i=i.resize(p.size,Image.NEAREST) if i.size!=p.size else i; a=np.asarray(i).astype(int); d=np.zeros(a.shape[:2],bool); d[:,1:]|=abs(np.diff(a,axis=1)).sum(-1)>12; d[1:]|=abs(np.diff(a,axis=0)).sum(-1)>12
        s=a[...,3]>127; o=np.zeros_like(d); o[:,1:]|=s[:,1:]!=s[:,:-1]; o[1:]|=s[1:]!=s[:-1]; g=np.asarray(p).astype(float); g=g*.8+g.mean(-1,keepdims=True)*.2; g[D(d,iterations=1)]=(255,255,255); g[D(o,iterations=2)]=(255,40,30); Image.fromarray(g.astype('u1')).save(f'{ROOT}/measurements/overlay_{k}.jpg',quality=90); print('overlay',k,p.size)
