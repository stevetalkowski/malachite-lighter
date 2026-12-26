"""check_motion.py:  Blender -b vintage_lighter.blend -P scripts/check_motion.py
Looks for jumps or jerks: per shot, the largest frame-to-frame step and the largest change of that step (camera position, camera aim, lighter and ashtray turn)."""
import bpy, numpy as np, ast, math
S=bpy.context.scene; O=bpy.data.objects; wrap=lambda d:(d+180)%360-180
for name,f0,N in ast.literal_eval(S['shots']):
    c=O['Cam '+name]; L=[];Q=[];A=[];B=[];P=[]
    for f in range(f0,f0+N): S.frame_set(f); L.append(np.array(c.matrix_world.translation)*1000); Q.append(np.array(c.matrix_world.to_3x3())[:,2]); A.append(math.degrees(O['LIGHTER'].rotation_euler.z)); B.append(math.degrees(O['ASHTRAY'].rotation_euler.z)); P.append(math.degrees(O['Snuffer pivot'].rotation_euler.y))
    L=np.array(L); Q=np.degrees(np.array(Q)); v=np.linalg.norm(np.diff(L,axis=0),axis=1); a=np.linalg.norm(np.diff(L,2,axis=0),axis=1); q=np.linalg.norm(np.diff(Q,axis=0),axis=1); qa=np.linalg.norm(np.diff(Q,2,axis=0),axis=1); w=lambda x:(abs(np.diff(x)).max(),abs(np.diff(x,2)).max())
    print(f'MOTION {name:22s} camera mm/frame {v.max():.2f} (jerk {a.max():.3f})  aim deg/frame {q.max():.3f} (jerk {qa.max():.4f})  lighter {w(A)[0]:.2f} ({w(A)[1]:.4f})  ashtray {w(B)[0]:.2f} ({w(B)[1]:.4f})  arm {w(P)[0]:.2f} ({w(P)[1]:.2f})',flush=True)
