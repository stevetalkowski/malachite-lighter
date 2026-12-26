"""demo_loop.py - renders the practice file as a small loop for the guide.  python3 making_of/demo_loop.py   (restarts Blender when it crashes or hangs)"""
import subprocess, os, sys, select, time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=R+'/making_of/src/demo'
try: import bpy
except ImportError: bpy=None
if bpy:
    S=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.kernel_optimization_level='OFF'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]; S.cycles.samples=64; S.render.resolution_percentage=50; os.makedirs(OUT,exist_ok=True)
    for f in range(1,121):
        q=f'{OUT}/{f:04d}.png'
        if os.path.exists(q): continue
        S.frame_set(f); S.render.filepath=q[:-4]+'_tmp.png'; bpy.ops.render.render(write_still=True); os.replace(q[:-4]+'_tmp.png',q); print('FRAME',f,flush=True)
    print('DONE',flush=True)
else:
    t0=time.time()
    for k in range(10):
        p=subprocess.Popen(['/Applications/Blender.app/Contents/MacOS/Blender','-b','guide/spark_and_flame_demo.blend','-P','making_of/demo_loop.py'],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1); last=time.time(); done=False
        while p.poll() is None:
            if select.select([p.stdout],[],[],5)[0]: l=p.stdout.readline(); last=time.time(); done|=l.startswith('DONE')
            if time.time()-last>120: p.kill(); print('hangs, restarting',flush=True); break
        if done or any(l.startswith('DONE') for l in p.stdout): print(f'demo loop ready ({(time.time()-t0)/60:.1f} min)'); break
