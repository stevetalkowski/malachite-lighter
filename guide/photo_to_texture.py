"""photo_to_texture.py - builds photo_to_texture_demo.blend: five small scenes that show how a photo becomes a texture, a height map and a normal map.
   Blender -b --factory-startup -P photo_to_texture.py        (add  -- test <folder>  to run every step once and save the results)

   1 Photo to flat texture     photo camera from EXIF data, photo projected onto a cylinder, bake to the unrolled map
   2 Remove shiny stripes      compositor: two photos from slightly different angles, keep the darker one
   3 Remove the soft light     compositor: divide the picture by a very soft copy of its brightness
   4 Lines to height map       traced curves seen straight from above, brightness = height
   5 Use the height map        the same relief as Bump map, as Normal map and as real geometry"""
import bpy, json, math, os, sys, time
from mathutils import Matrix, Vector
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); mm=.001; D=bpy.data
TEST=sys.argv[sys.argv.index('test')+1] if '--' in sys.argv and 'test' in sys.argv else None
def scene(name,w,h,view='Standard'):
    S=D.scenes.new(name); S.render.resolution_x,S.render.resolution_y=w,h; S.render.engine='CYCLES'; S.cycles.samples=64; S.unit_settings.length_unit='MILLIMETERS'; S.view_settings.view_transform=view; S.view_settings.look='None'; S.world=D.worlds.new(name); return S
def link(S,o): S.collection.objects.link(o); return o
def plain(b):                                                           # a photo without place, date and hidden preview pictures; the image itself stays bit for bit the same
    if b[:3]==b'\xff\xd8\xff':
        o=b'\xff\xd8'; p=2
        while b[p+1]!=0xDA:
            n=2+int.from_bytes(b[p+2:p+4],'big'); k=b[p+1]
            if k not in (0xE1,0xED) and not (k==0xE2 and b[p+4:p+15]!=b'ICC_PROFILE'): o+=b[p:p+n]
            p+=n
        e=b.index(b'\xff\xd9',p); return o+b[p:e+2]
    if b[:8]==b'\x89PNG\r\n\x1a\n':
        o=b[:8]; p=8
        while p<len(b):
            n=12+int.from_bytes(b[p:p+4],'big')
            if b[p+4:p+8] not in (b'eXIf',b'tEXt',b'iTXt',b'zTXt',b'tIME'): o+=b[p:p+n]
            p+=n
        return o
    return b
def image(name,path=None,size=None,data=False,floating=False):
    im=D.images.load(path) if path else D.images.new(name,*size,float_buffer=floating); im.name=name
    if data: im.colorspace_settings.name='Non-Color'
    return im
class Nodes:
    """small helper: nodes with labels, laid out from left to right"""
    def __init__(s,tree): s.t=tree; tree.nodes.clear(); s.x=0; s.y=0
    def add(s,kind,label='',ins=None,out=0,col=None,row=0,**k):
        n=s.t.nodes.new(kind); n.label=label; n.width=190; [setattr(n,a,b) for a,b in k.items()]; s.x=s.x if col is None else col*230; n.location=(s.x,-row*330); s.x+=230
        for i,v in (ins or {}).items(): s.t.links.new(v,n.inputs[i]) if isinstance(v,bpy.types.NodeSocket) else setattr(n.inputs[i],'default_value',v)
        return n.outputs[out] if len(n.outputs) else n
def material(name): m=D.materials.new(name); m.node_tree or setattr(m,'use_nodes',True); return m,Nodes(m.node_tree)
def show(name,im,w,h,data=False):                                         # a plane that simply shows a picture
    m,N=material(name); uv=N.add('ShaderNodeUVMap'); t=N.add('ShaderNodeTexImage','the picture',{0:uv},image=im); N.add('ShaderNodeOutputMaterial','',{0:N.add('ShaderNodeEmission','shown without light',{0:t})}); return plane(name,w,h,m)
def plane(name,w,h,m):
    me=D.meshes.new(name); me.from_pydata([(-w/2*mm,-h/2*mm,0),(w/2*mm,-h/2*mm,0),(w/2*mm,h/2*mm,0),(-w/2*mm,h/2*mm,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap'); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); return D.objects.new(name,me)
def camera(S,name,**k): c=D.cameras.new(name); o=link(S,D.objects.new(name,c)); c.clip_start=.001; [setattr(c,a,b) for a,b in k.items()]; S.camera=o; return o,c
# ------------------------------------------------------------------ 1: the photo camera, and the cylinder it looks at
PHOTO,LONG,SHORT,F='IMG_0998',4032,2268,6100.                            # focal length in pixels, from the EXIF data
J=json.load(open(ROOT+'/scripts/reference/cams_6100.json'))['cams'][PHOTO]
S1=scene('1 Photo to flat texture',SHORT,LONG); o,c=camera(S1,'Photo camera',sensor_fit='VERTICAL',sensor_height=36,lens=36*F/LONG); d,h,pitch,yaw,roll=J
fwd=Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch))); right=Vector((math.cos(yaw),-math.sin(yaw),0)); up=right.cross(fwd); R=right*math.cos(roll)+up*math.sin(roll); U=up*math.cos(roll)-right*math.sin(roll)
o.matrix_world=Matrix(((R.x,U.x,-fwd.x,0),(R.y,U.y,-fwd.y,-d*mm),(R.z,U.z,-fwd.z,h*mm),(0,0,0,1)))
photo=image('Photo '+PHOTO,f'{ROOT}/photo_reference/{PHOTO}.jpeg'); b=c.background_images.new(); b.image=photo; b.alpha=1.; b.display_depth='BACK'; c.show_background_images=True
rad,hgt,seg,rows=23.8,56.,360,60; V=[(rad*mm*math.sin(2*math.pi*(j/seg-.5)),-rad*mm*math.cos(2*math.pi*(j/seg-.5)),hgt*mm*k/rows) for k in range(rows+1) for j in range(seg)]; me=D.meshes.new('China body')
me.from_pydata(V,[],[(k*seg+j,k*seg+(j+1)%seg,(k+1)*seg+(j+1)%seg,(k+1)*seg+j) for k in range(rows) for j in range(seg)]); uv=me.uv_layers.new(name='Unrolled'); i=0
for k in range(rows):
    for j in range(seg):
        for a,e in ((0,0),(1,0),(1,1),(0,1)): uv.data[i].uv=((j+a)/seg,(k+e)/rows); i+=1
me.uv_layers.new(name='From photo camera'); body=link(S1,D.objects.new('China body',me)); body.show_wire=True; m=body.modifiers.new('UV Project','UV_PROJECT'); m.uv_layer='From photo camera'; m.projector_count=1; m.projectors[0].object=o; m.aspect_x,m.aspect_y=SHORT,LONG
flat=image('Unrolled photo',size=(3600,1344)); mt,N=material('Photo projected - bake type Emit'); t=N.add('ShaderNodeTexImage','the photo',{0:N.add('ShaderNodeUVMap','UVs made by the UV Project modifier',uv_map='From photo camera')},image=photo); N.add('ShaderNodeOutputMaterial','',{0:N.add('ShaderNodeEmission','no light, only the colour of the photo',{0:t})})
n=mt.node_tree.nodes.new('ShaderNodeTexImage'); n.image=flat; n.label='BAKE TARGET (keep this node selected)'; n.width=260; n.location=(460,-330); mt.node_tree.nodes.active=n; [setattr(q,'select',q==n) for q in mt.node_tree.nodes]; me.materials.append(mt); me.uv_layers.active=me.uv_layers['Unrolled']
r=link(S1,show('Result - unrolled photo',flat,2*math.pi*rad,hgt)); r.rotation_euler=(math.pi/2,0,0); r.location=(.13,.04,.028); S1.cycles.samples=1
try: S1.cycles.bake_type='EMIT'
except Exception as e: print('bake type',e)
S1.render.bake.margin=0
def comp(S,name): camera(S,'Not used'); g=D.node_groups.new(name,'CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); S.compositing_node_group=g; return Nodes(g)
# ------------------------------------------------------------------ 2: reflections move when the camera moves, the pattern does not
SA=scene('2 Remove shiny stripes',714,672); N=comp(SA,'Darker of two'); A=N.add('CompositorNodeImage','unrolled photo A',col=0,image=image('Strip A','%s/build/strip_a.png'%HERE)); B=N.add('CompositorNodeImage','unrolled photo B, 12 degrees further',col=0,row=1,image=image('Strip B','%s/build/strip_b.png'%HERE))
B=N.add('CompositorNodeExposure','same brightness as A',{'Image':B,'Exposure':.4},col=1,row=1); N.add('NodeGroupOutput','result',{0:N.add('ShaderNodeMix','Darken: keep the darker pixel',{0:1.,6:A,7:B},2,col=2,data_type='RGBA',blend_type='DARKEN')},col=3)
# ------------------------------------------------------------------ 3: remove the soft light
S2=scene('3 Remove the soft light',3600,1344); N=comp(S2,'Remove the soft light')
src=N.add('CompositorNodeImage','unrolled photo',col=0,image=flat); bl=N.add('CompositorNodeBlur','light: a very soft copy',{'Image':src},col=1,row=1); q=bl.node
for k,v in (('Size',(420.,420.)),('Extend Bounds',False)): 
    if k in q.inputs: q.inputs[k].default_value=v
grey=N.add('CompositorNodeRGBToBW','only its brightness, so colours stay',{0:bl},col=2,row=1); dv=N.add('ShaderNodeMix','photo / light',{0:1.,6:src,7:grey},2,col=3,data_type='RGBA',blend_type='DIVIDE'); mean=N.add('ShaderNodeMix','x average brightness',{0:1.,6:dv,7:(.165,.165,.165,1.)},2,col=4,data_type='RGBA',blend_type='MULTIPLY'); N.add('NodeGroupOutput','result',{0:mean},col=5)
# ------------------------------------------------------------------ 4: trace the lines, render the height
kx,ky,cx,cy=1730/5.,1370/3.85,935,815; WID,HEI,TOP=1920/kx,1600/ky,.16; sys.path.insert(0,ROOT+'/scripts'); import relief
S3=scene('4 Lines to height map',1920,int(1920*HEI/WID),'Raw'); S3.cycles.samples=16; S3.render.image_settings.color_mode='BW'; S3.render.image_settings.color_depth='16'
def trace(name):
    cu=D.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=.1*mm; cu.bevel_resolution=30; cu.use_fill_caps=True; cu.resolution_u=10
    for w,P in relief.ST:
        s=cu.splines.new('BEZIER'); s.bezier_points.add(len(P)-1)
        for p,(x,y) in zip(s.bezier_points,P): p.co=((x-cx)/kx*mm,(cy-y)/ky*mm,0); p.handle_left_type=p.handle_right_type='AUTO'; p.radius=w/2/kx/.1
    return cu
ref=image('Monogram photo',ROOT+'/making_of/src/prep/emb_photo.jpg'); e=link(S3,D.objects.new('Reference photo (viewport only)',None)); e.empty_display_type='IMAGE'; e.data=ref; e.empty_display_size=WID*mm; e.scale=(1,(HEI/WID)/(1600/1920),1); e.location=((960-cx)/kx*mm,(cy-800)/ky*mm,.4*mm); e.use_empty_image_alpha=True; e.color[3]=.45
mh,N=material('Height as brightness'); z=N.add('ShaderNodeSeparateXYZ','height above the ground',{0:N.add('ShaderNodeNewGeometry','position')},2); u=N.add('ShaderNodeMapRange',f'0 to {TOP} mm -> 0 to 1',{0:z,1:0.,2:TOP*mm,3:0.,4:1.}); N.add('ShaderNodeOutputMaterial','',{0:N.add('ShaderNodeEmission','brightness = height',{0:u})})
def ends(name):                                                           # small balls make the line ends round
    import bmesh; b=bmesh.new()
    for w,P in relief.ST:
        for x,y in (P[0],P[-1]): bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=24,radius=w/2/kx*mm,matrix=Matrix.Translation(((x-cx)/kx*mm,(cy-y)/ky*mm,0)))
    [setattr(f,'smooth',True) for f in b.faces]; me=D.meshes.new(name); b.to_mesh(me); b.free(); return me
lines=link(S3,D.objects.new('Monogram lines',trace('Monogram lines'))); lines.data.materials.append(mh); q=link(S3,D.objects.new('Round ends',ends('Round ends'))); q.data.materials.append(mh); gr=link(S3,plane('Ground',WID+2,HEI+2,mh)); o3,c3=camera(S3,'From straight above',type='ORTHO',ortho_scale=WID*mm); o3.location=((960-cx)/kx*mm,(cy-800)/ky*mm,.05)
# ------------------------------------------------------------------ 5: use it
S4=scene('5 Use the height map',1920,1080,'AgX'); S4.view_settings.look='AgX - Medium High Contrast'; hm=image('Monogram height',size=(S3.render.resolution_x,S3.render.resolution_y),data=True,floating=True); nm=image('Monogram normal',size=(1920,1556),data=True)
def goldmat(name,mode):
    m,N=material(name); nrm=None
    if mode!='real': uv=N.add('ShaderNodeUVMap'); t=N.add('ShaderNodeTexImage','Colour space: Non-Color',{0:uv},image=hm if mode=='bump' else nm)
    if mode=='bump': nrm=N.add('ShaderNodeBump',f'Distance = real height, {TOP} mm',{'Strength':1.,'Distance':TOP*mm,'Height':t})
    if mode=='normal': nrm=N.add('ShaderNodeNormalMap','Tangent space',{'Strength':1.,'Color':t})
    b=N.add('ShaderNodeBsdfPrincipled','burnished gold',{'Base Color':(.90,.565,.155,1),'Metallic':1.,'Roughness':.24,**({'Normal':nrm} if nrm else {})}); N.add('ShaderNodeOutputMaterial','',{0:b}); return m
gap=WID+.5; P4=[]
for i,(mode,name) in enumerate((('bump','1 Height map with Bump'),('normal','2 Normal map'),('real','3 Real geometry'))):
    p=link(S4,plane(name,WID,HEI,goldmat(name,mode))); p.location=((i-1)*gap*mm,0,0); P4.append(p)
g3=link(S4,D.objects.new('3 Real geometry, lines',trace('Lines in gold'))); g3.data.materials.append(P4[2].data.materials[0]); g3.location=(gap*mm-(960-cx)/kx*mm,-(cy-800)/ky*mm,0); q=link(S4,D.objects.new('3 Real geometry, ends',ends('Ends in gold'))); q.data.materials.append(P4[2].data.materials[0]); q.location=g3.location
nt=P4[0].data.materials[0].node_tree; n=nt.nodes.new('ShaderNodeTexImage'); n.image=nm; n.label='BAKE TARGET for the normal map (bake type Normal)'; n.width=260; n.location=(230,-330); nt.nodes.active=n; [setattr(q,'select',q==n) for q in nt.nodes]
S4.render.resolution_x,S4.render.resolution_y=1920,640; o4,c4=camera(S4,'Camera',type='ORTHO',ortho_scale=(3*gap+.3)*mm); o4.location=(0,-.050,.090); o4.rotation_euler=(Vector((0,0,0))-o4.location).to_track_quat('-Z','Y').to_euler(); S4.world.node_tree or setattr(S4.world,'use_nodes',True); S4.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.055,1)
for nme,loc,en,sz in (('Window left, far away so that all three get the same light',(-.9,.55,.75),7.,.55),('Window right',(1.1,.1,.45),2.6,.30),('Ceiling',(0,1.0,1.3),2.4,.9)): l=D.lights.new(nme,'AREA'); q=link(S4,D.objects.new(nme,l)); q.location=loc; l.energy=en; l.size=sz; q.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
for s in [s for s in D.scenes if s not in (S1,SA,S2,S3,S4)]: D.scenes.remove(s)
# ------------------------------------------------------------------ run every step once, exactly as in the guide
bpy.context.window.scene=S1; T=TEST or '/tmp'; t0=time.time()
def run(S,obj,**k): bpy.context.window.scene=S; bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active=obj; bpy.ops.object.bake(**k)
def still(S,path): bpy.context.window.scene=S; S.render.filepath=path; bpy.ops.render.render(write_still=True)
if TEST:
    os.makedirs(T,exist_ok=True)
    for S in (S1,SA,S2,S3,S4): S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=6
    run(S1,body,type='EMIT'); flat.filepath_raw=T+'/1_flat.png'; flat.file_format='PNG'; flat.save(); print('STEP 1 baked',round(time.time()-t0,1),flush=True)
    still(SA,T+'/2_stripes.png'); still(S2,T+'/3_nolight.png'); print('STEP 2+3 light removed',round(time.time()-t0,1),flush=True)
    still(S3,T+'/4_height.png'); print('STEP 4 height',round(time.time()-t0,1),flush=True); x=D.images.load(T+'/4_height.png'); x.colorspace_settings.name='Non-Color'; hm.scale(*x.size); import numpy as np; a=np.empty(len(x.pixels),np.float32); x.pixels.foreach_get(a); hm.pixels.foreach_set(a); hm.update(); D.images.remove(x)
    S4.cycles.samples=8; run(S4,P4[0],type='NORMAL',normal_space='TANGENT'); S4.cycles.samples=64; nm.filepath_raw=T+'/5_normal.png'; nm.file_format='PNG'; nm.save(); print('STEP 5 normal map baked',round(time.time()-t0,1),flush=True); still(S4,T+'/6_compare.png'); print('STEP 6 compared',round(time.time()-t0,1),flush=True)
    for S in (S1,SA,S2,S3,S4): S.cycles.device='GPU'; S.render.threads_mode='AUTO'; S.render.filepath='//'
[im.pack() for im in D.images if im.name in ('Photo '+PHOTO,'Unrolled photo','Strip A','Strip B','Monogram photo','Monogram height','Monogram normal')]; b0=bytes(photo.packed_file.data); b1=plain(b0); photo.pack(data=b1,data_len=len(b1)); bpy.context.window.scene=S1
for a in [a for sc in D.screens for a in sc.areas if a.type=='VIEW_3D']: v=a.spaces.active; v.region_3d.view_perspective='CAMERA'; v.region_3d.view_location=(0,0,.028); v.region_3d.view_distance=.28; v.overlay.wireframe_opacity=.12; v.clip_start=.001; v.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/photo_to_texture_demo.blend',compress=True); print('SAVED',os.path.getsize(HERE+'/photo_to_texture_demo.blend')//1024,'kB',round(time.time()-t0,1))
