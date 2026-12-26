"""spark_data.py - writes the 2D position and heat of every spark streak in the ignition shot, seen by the film camera (no rendering).  Blender -b vintage_lighter.blend -P making_of/spark_data.py"""
import bpy, json, os, numpy as np
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
S=bpy.context.scene; O=bpy.data.objects; out={}; S.timeline_markers.clear(); cam=O['Cam 8 Ignition']; S.camera=cam
for o in O:
    if not o.name.startswith('Sparks '): continue
    f=int(o.name.split()[1]); S.frame_set(f); me=o.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,16,3); h=np.empty(len(me.vertices),np.float32); me.attributes['heat'].data.foreach_get('value',h); h=h.reshape(-1,16); M=o.matrix_world
    L=[]
    for k in range(len(co)): a=w2c(S,cam,M@Vector(co[k,:4].mean(0))); b=w2c(S,cam,M@Vector(co[k,-4:].mean(0))); L.append([round(a.x,4),round(1-a.y,4),round(b.x,4),round(1-b.y,4),round(float(h[k,8]),3)])
    out[f]=L
json.dump(dict(sorted(out.items())),open(os.path.dirname(os.path.abspath(__file__))+'/src/prep/sparks.json','w')); print('SPARKDATA',len(out),'frames',min(out),max(out),'streaks',sum(map(len,out.values())))
print('MESH',sum(1 for o in O if o.type=='MESH' and not o.name.startswith('Sparks') and o.name!='Flame'),'faces',sum(len(o.data.polygons) for o in O if o.type=='MESH' and not o.name.startswith('Sparks') and o.name!='Flame'))
for r in('LIGHTER','ASHTRAY'):
    n=[];
    def w(o):
        for c in o.children: n.append(c) if c.type=='MESH' else None; w(c)
    w(O[r]); print('PARTS',r,len(n),sum(len(o.data.polygons) for o in n))
