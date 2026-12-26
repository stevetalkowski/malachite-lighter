"""render.py:  Blender -b vintage_lighter.blend -P scripts/render.py -- <outdir> <percent> <samples> <frames: 1-40,55,60-80/4> [thr=.03] [sub=4]    (skips frames that already exist; sub = real motion blur by averaging sub-frame exposures, see film.py)"""
import bpy, sys, os, time
a=sys.argv[sys.argv.index('--')+1:]; out,pct,spp=a[0],int(a[1]),int(a[2]); F=[]
for q in a[3].split(','):
    st=1; q,_,s=q.partition('/'); st=int(s) if s else 1; b,_,e=q.partition('-'); F+=range(int(b),int(e or b)+1,st)
S=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.device='GPU'; S.cycles.samples=spp; S.render.resolution_percentage=pct; S.render.use_persistent_data=True
[setattr(S.cycles,'adaptive_threshold',float(q[4:])) for q in a[4:] if q.startswith('thr=')]
SUB=max([int(q[4:]) for q in a[4:] if q.startswith('sub=')]+[1]); SHUT=.5; S.render.dither_intensity=1.; S.render.use_motion_blur=False
os.makedirs(out+'/sub',exist_ok=True); t0=time.time(); n=0; tmp=f'{out}/_tmp{os.getpid()}.png'
for f in F:
    for k in range(SUB):
        fp=f'{out}/{f:04d}.png' if SUB==1 else f'{out}/sub/{f:04d}_{k}.png'
        if os.path.exists(fp) or os.path.exists(f'{out}/{f:04d}.png'): continue
        t=time.time(); S.frame_set(f,subframe=k/SUB*SHUT); mk=[m for m in S.timeline_markers if m.frame<=f and m.camera]; S.camera=max(mk,key=lambda m:m.frame).camera; S.cycles.seed=f*8+k; S.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.rename(tmp,fp); n+=1; print('FRAME',f,k,f'{time.time()-t:.1f}s',flush=True)
print('DONE',n,f'{time.time()-t0:.0f}s',flush=True)
