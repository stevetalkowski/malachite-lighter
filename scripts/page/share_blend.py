"""share_blend.py - makes the Blender file for everybody: model, materials, mechanism, sparks, flame, light and all nine cameras in one file that needs nothing else.
  Blender -b vintage_lighter.blend -P scripts/page/share_blend.py -- <out.blend>       (the opened file is not changed)"""
import bpy,sys,os,tempfile
import numpy as np, OpenImageIO as oiio
OUT=os.path.abspath(sys.argv[-1]); s=bpy.context.scene; tmp=tempfile.mkdtemp()
READ='''THE LIGHTER - READ ME

This is the complete scene of the film "From 47 photos to fire",
at real size: the lighter is 79.3 mm high. Made with Blender 5.3.
Everything is packed into this one file.

PLAY
Press the space bar. A short part is repeated: lever down, sparks, flame, lever up.
To see the whole film (pictures 1 to 1100), switch off the preview range,
the small clock next to the start and end numbers of the timeline.
Each camera has a marker in the timeline.
The first time takes a moment, because Blender prepares the graphics card.
Too slow on your computer? Press Z and choose Solid.

RENDER
F12 renders the picture you are looking at, with Cycles.
Glowing parts look best there. The viewport shows a quick version.

MOVE THE PARTS BY HAND
The animation was written by a script, with a key on almost every picture.
Select an empty, then Object > Animation > Clear Keyframes, and it is yours:
  Lever slide      location Z, 0 to -5.3 mm      (the thumb lever goes down)
  Snuffer pivot    rotation Y, 0 to 92 degrees   (the arm with the cap opens)
  Flint wheel      rotation Y, 0 to 92 degrees   (a ratchet: the wheel stays still while the arm closes)
  LIGHTER, ASHTRAY the two pieces as a whole

LOOK INSIDE
  Collection "Spark and flame": the flame is a glowing volume inside one closed shape.
  Each burst of sparks is a mesh of its own, shown for one picture (1/24 s).
  World "Small hangar": all light, except the fire, comes from this one panorama.
  Turn it with the Mapping node: right-click Rotation, Clear Keyframes, then change Z.
  Material "Malachite glaze": the pattern was taken off five photos.

LICENSE
Model, materials and animation: CC BY 4.0, Steve Talkowski / Sketchbot Studios.
Light: Small Hangar 01 by Sergej Majboroda, Poly Haven, CC0 (saved smaller here).
An independent project for learning, not affiliated with or endorsed by Christian Dior.
The names, the monogram and the design of the original belong to their owners.

https://stevetalkowski.github.io/malachite-lighter/
'''
# --- light: the same panorama, same size, saved with a smaller kind of file (half floats, DWAA)
i=bpy.data.images['small_hangar_01_4k.exr']; src=bpy.path.abspath(i.filepath); new=os.path.join(tmp,'small_hangar_01_4k.exr')
b=oiio.ImageBuf(src); o=oiio.ImageSpec(b.spec()); o.set_format(oiio.HALF); o.attribute('compression','dwaa:30')
w=oiio.ImageOutput.create(new); assert w.open(new,o),w.geterror(); assert w.write_image(b.get_pixels(oiio.FLOAT)); w.close()
A=b.get_pixels(oiio.FLOAT)[...,:3]; B=oiio.ImageBuf(new).get_pixels(oiio.FLOAT)[...,:3]; print('LIGHT',round(os.path.getsize(src)/1e6,1),'->',round(os.path.getsize(new)/1e6,1),'MB, mean level',A.mean(),B.mean(),'mean error in %',round(100*float(np.abs(A-B).mean()/A.mean()),2),'brightest',A.max(),B.max())
i.filepath=new; i.reload(); i.pack(); assert i.packed_file and tuple(i.size)==(4096,2048)
for x in bpy.data.images:
    if x.source=='FILE' and not x.packed_file: x.pack()
# --- what one sees first: the burning lighter through the last camera; the space bar repeats one strike
s.use_preview_range=True; s.frame_preview_start,s.frame_preview_end=978,1056
for n,f in (('Lever down',990),('Lever up',1036)): s.timeline_markers.new(n,frame=f)
s.frame_set(1012); s.render.filepath='//render/'; s.sync_mode='NONE'
for c in bpy.data.screens:
    for a in c.areas:
        for sp in a.spaces:
            if sp.type=='VIEW_3D' and c.name in('Layout','Animation','Shading'):
                sp.shading.type='MATERIAL'; sp.shading.use_scene_world=True; sp.shading.use_scene_lights=True; sp.clip_start=.001; sp.region_3d.view_perspective='CAMERA'
# --- the quick view: without this the china mirrors the bright hangar window straight through the backdrop. Cycles does not use either of the two
e=s.eevee; e.use_raytracing=True; e.ray_tracing_method='SCREEN'
d=bpy.data.lightprobes.new('Reflections for the viewport','SPHERE'); d.influence_distance=4.; d.clip_start=.001; d.clip_end=30; p=bpy.data.objects.new(d.name,d); p.location=(0,-.02,.16); p.empty_display_size=.01; bpy.data.collections['Studio'].objects.link(p)
t=bpy.data.texts.new('READ ME'); t.write(READ); t.cursor_set(0)
for c in bpy.data.screens:
    for a in c.areas:
        for sp in a.spaces:
            if sp.type=='TEXT_EDITOR': sp.text=t; sp.show_syntax_highlight=False; sp.top=0
for o in bpy.data.objects: o.select_set(False)
bpy.context.view_layer.objects.active=bpy.data.objects['LIGHTER']
bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True,compress=True,relative_remap=False)
print('SAVED',OUT,round(os.path.getsize(OUT)/1e6,1),'MB','camera',s.camera.name,'frame',s.frame_current)
