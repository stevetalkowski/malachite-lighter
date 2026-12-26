"""Sets how the scene file looks when it is opened: first film shot, real materials, close working distance. Also the render quality of the film.
   Blender -b vintage_lighter.blend -P scripts/open_view.py -- <output.blend>"""
import bpy, sys
from mathutils import Vector
s = bpy.context.scene; s.frame_set(1); bpy.context.view_layer.update()
def box(n):
    P = [o.matrix_world @ Vector(c) for o in bpy.data.collections[n].objects if o.type == 'MESH' for c in o.bound_box]; return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
a, b = box('Lighter'); mid = (a + b) / 2; print('UI lighter from', [round(x * 1000, 1) for x in a], 'to', [round(x * 1000, 1) for x in b], 'mm')
for w in bpy.data.workspaces:
    for sc in w.screens:
        for ar in sc.areas:
            if ar.type != 'VIEW_3D': continue
            v = ar.spaces.active; r = v.region_3d; v.clip_start = .001; v.clip_end = 30.; v.lens = 70.; r.view_location = mid; r.view_distance = .42
            if w.name in ('Layout', 'Animation'): r.view_perspective = 'CAMERA'; r.view_camera_zoom = 18.; v.shading.type = 'MATERIAL'; v.shading.use_scene_world = True; v.shading.use_scene_lights = True; v.overlay.show_extras = False; v.overlay.show_relationship_lines = False
s.cycles.samples = 160; s.cycles.adaptive_threshold = .03; s.cycles.device = 'GPU'; s.render.resolution_percentage = 100; s.render.filepath = '//renders/from_blender/'      # the film's quality, own folder
out = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True, relative_remap=False); print('UI saved', out)
