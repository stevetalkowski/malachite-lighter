"""stage.py - photo cyc, small_hangar HDRI, cameras and render settings (metres; helper arguments in mm)."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[1].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Euler
from geo import *
from shade import *
HDR=(HOME+'/small_hangar_01_4k.exr')
DOOR=(-71.3,8.)                                                     # where the bright hangar door sits in the panorama (azimuth from +X, elevation)
def dirv(az,el): a,e=math.radians(az),math.radians(el); return Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))
def aim_sky(side,tilt):
    az=side-90.; turn=Matrix.Rotation(math.radians(az-DOOR[0]),3,'Z'); ax=Vector((0,0,1)).cross(dirv(az,0)); return (Matrix.Rotation(math.radians(-tilt),3,ax)@turn).inverted()
def world(side=-58.,tilt=14.,strength=1.,sat=1.):
    """side: door azimuth as seen from the camera (0 = behind camera, - = left). tilt: how far the room is tipped to lift the door."""
    S=bpy.context.scene; W=bpy.data.worlds.get('Small hangar') or bpy.data.worlds.new('Small hangar'); S.world=W; t=Tree(W); M=aim_sky(side,tilt)
    v=t.n('ShaderNodeMapping',{0:t.n('ShaderNodeTexCoord',out=0),2:tuple(M.to_euler('XYZ'))},vector_type='POINT'); im=bpy.data.images.load(HDR,check_existing=True); e=t.n('ShaderNodeTexEnvironment',{0:v},image=im,interpolation='Linear')
    e=t.n('ShaderNodeHueSaturation',{1:sat,4:e}) if sat!=1 else e
    dim=t.n('ShaderNodeValue'); dim.o.node.name='HDRI level'; dim.o.default_value=strength; bg=t.n('ShaderNodeBackground',{0:e,1:dim}); o=t.nt.nodes.new('ShaderNodeOutputWorld'); t.nt.links.new(bg.o,o.inputs[0])
    W.cycles.sampling_method='MANUAL'; W.cycles.sample_map_resolution=2048; return W,M
def cyc(M,c,w=1500.,front=1500.,back=420.,r=420.,h=1500.):
    n=40; P=[(-front,0)]+[(-front+(back+front)*k/12,0) for k in range(1,13)]+[(back+r*math.sin(a),r-r*math.cos(a)) for a in np.linspace(0,math.pi/2,n)[1:]]+[(back+r,r+(h-r)*k/4) for k in range(1,5)]
    X=np.array([-w,w]); Yy=np.array(P); me=grid('Photo cyc',np.tile(X,(len(Yy),1)),np.tile(Yy[:,:1],(1,2)),np.tile(Yy[:,1:],(1,2))); return obj('Photo cyc',me,c,[M])
def camera(name,loc,tgt,lens=85.,fstop=None,focus=None,c=None,roll=0.):
    d=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,d); (c or bpy.context.scene.collection).objects.link(o); aim(o,loc,tgt,roll); d.lens=lens; d.sensor_width=36; d.clip_start=.004; d.clip_end=20
    if fstop: d.dof.use_dof=True; d.dof.aperture_fstop=fstop; d.dof.aperture_blades=0; d.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length*MM
    return o
def aim(o,loc,tgt,roll=0.): o.location=Vector(loc)*MM; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Euler((0,0,math.radians(roll))).to_quaternion()
def render(samples=128,pct=100,res=(1920,1080),exposure=0.,look='AgX - Medium High Contrast'):
    S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; p=bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; C.device='GPU'
    except Exception as e: print('GPU',e)
    C.samples=samples; C.use_adaptive_sampling=True; C.adaptive_threshold=.012; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_use_gpu=True; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='ACCURATE'
    C.max_bounces=8; C.diffuse_bounces=3; C.glossy_bounces=5; C.transmission_bounces=4; C.transparent_max_bounces=12; C.volume_bounces=0; C.sample_clamp_indirect=6; C.sample_clamp_direct=0; C.caustics_reflective=False; C.caustics_refractive=False; C.blur_glossy=.6; C.use_light_tree=True; S.render.use_persistent_data=True
    S.render.resolution_x,S.render.resolution_y=res; S.render.resolution_percentage=pct; S.render.film_transparent=False; S.render.image_settings.file_format='PNG'; S.view_settings.view_transform='AgX'; S.view_settings.exposure=exposure
    try: S.view_settings.look=look
    except Exception as e: print('look',e)
