"""check_framing.py:  Blender -b vintage_lighter.blend -P scripts/check_framing.py
Projects the subject of every shot through its camera on every frame and reports how close it comes to the picture edge (0 = centre, 1 = edge)."""
import bpy, numpy as np, ast
from mathutils import Vector
S=bpy.context.scene; O=bpy.data.objects; size=bpy.data.materials['Flame'].node_tree.nodes['Flame size'].outputs[0]; asp=1920/1080
def ndc(cam,p): q=cam.matrix_world.inverted()@p; k=2*cam.data.lens/36.; return q.x/-q.z*k,q.y/-q.z*k*asp
def pts(o): return [o.matrix_world@Vector(c) for c in o.bound_box]
def ring(o,r,z): return [o.matrix_world@Vector((r*np.cos(a),r*np.sin(a),z)) for a in np.linspace(0,2*np.pi,48,endpoint=False)]
def subject(n):
    L,A=O['LIGHTER'],O['ASHTRAY']; lig=ring(L,.0238,0)+ring(L,.0238,.0546)+[p for m in ('Thumb lever','Snuffer cap','Snuffer strap','Regulator screw','Lever carriage') for p in pts(O[m])]; ash=ring(A,.0508,.015)+ring(A,.031,0.)
    mech=[p for m in ('Thumb lever','Snuffer cap','Snuffer strap','Regulator screw','Lever carriage','Side plate PENGUIN','Return post') for p in pts(O[m])]
    sz=S.path_resolve and size.default_value; tip=[L.matrix_world@Vector((-.0125,0,.07012+.0255*sz))] if not O['Flame'].hide_render else []
    return {1:lig+ash,2:lig,5:ash,7:mech,8:mech+tip,9:lig+ash+tip}.get(n)
for i,(name,f0,N) in enumerate(ast.literal_eval(S['shots'])):
    n=i+1; cam=O['Cam '+name]; W=[]
    for f in range(f0,f0+N,1 if n>=8 else 6):
        S.frame_set(f); P=subject(n)
        if P is None: break
        q=np.array([ndc(cam,p) for p in P]); W.append((f,*q.min(0),*q.max(0)))
    if W:
        W=np.array(W); g=lambda c,s: (lambda k:f'{W[k,c]:+.2f} @{int(W[k,0])}')(int((W[:,c]*s).argmax())); print(f'FRAMING {name:22s} left {g(1,-1)}  bottom {g(2,-1)}  right {g(3,1)}  top {g(4,1)}',flush=True)
