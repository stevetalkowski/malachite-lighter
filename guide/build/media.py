"""media.py - prepares all pictures and loops of the guide in guide/build/media"""
import os, subprocess, sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H)); O=H+'/media'; P=R+'/making_of/src/prep/'; T=sys.argv[1] if len(sys.argv)>1 else H+'/steps'; os.makedirs(O,exist_ok=True)
def save(im,n,w=None,q=84): im=im.convert('RGB'); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if w and w<im.width else im; im.save(f'{O}/{n}.jpg',quality=q,optimize=True,progressive=True)
def x264(n,fr,size,crf=24,fps=24):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart',f'{O}/{n}.mp4'],stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.convert('RGB').resize(size,Image.LANCZOS).tobytes() if f.size!=size else f.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
def cut(n,src,t0,t1,crop,w,crf=24): h=round(w*crop[3]/crop[2]/2)*2; subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t0),'-to',str(t1),'-i',src,'-an','-vf',f'crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},scale={w}:{h}:flags=lanczos','-c:v','libx264','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-movflags','+faststart',f'{O}/{n}.mp4'],check=True)
def flame(k):
    F=[Image.open(f'{R}/making_of/src/flame{k}/{f}').convert('RGB') for f in sorted(os.listdir(f'{R}/making_of/src/flame{k}')) if f.endswith('.png')]; n,x=len(F),12; p=n-x; x264(f'flame{k}',[Image.blend(F[i],F[p+i],1-i/x) if i<x else F[i] for i in range(p)],(336,704),22)
job=os.environ.get('JOB','all'); 
if job in('all','pics'):
    im=Image.open(R+'/renders/frames/1028.png'); save(im,'hero',1920,88)
    for a,b,w in (('height',T+'/4_height.png',900),('normal',T+'/5_normal.png',900),('compare',T+'/6_compare.png',1800)):
        q=Image.open(b)
        if q.mode.startswith('I'): v=np.asarray(q).astype(float); q=Image.fromarray((v/v.max()*255).astype(np.uint8))
        save(q,a,w,86)
    f=Image.open(T+'/1_flat.png').convert('RGB'); a=np.asarray(f).astype(float); ang=np.abs(np.arange(3600)/10-180); k=np.clip((58-ang)/4,0,1)[None,:,None]; a=a*k+(a.mean(2,keepdims=True)*.18+196)*(1-k); save(Image.fromarray(a.astype(np.uint8)),'unroll',1500,86); save(f.crop((900,0,2700,1344)),'light_before',900); save(Image.open(T+'/3_nolight.png').convert('RGB').crop((900,0,2700,1344)),'light_after',900)
    a=Image.open(H+'/strip_a.png'); b=Image.open(H+'/strip_b.png'); k=1.135; save(a,'stripe_a'); save(b.point(lambda v:min(255,int(v*k))),'stripe_b'); save(Image.open(T+'/2_stripes.png'),'stripe_c')
    q=Image.open(R+'/textures/malachite_body.png').convert('RGB'); save(q.crop((0,int(q.height*(56-48.6)/56),q.width,int(q.height*(56-2.2)/56))),'texture',2000,86); save(Image.open(P+'zoom_photo.jpg'),'zoom_a',800); save(Image.open(P+'zoom_colour.jpg'),'zoom_b',800); save(Image.open(H+'/wire.jpg'),'wire',810)
    e=Image.open(P+'emb_photo.jpg').convert('RGB'); save(e,'emb_photo',900); d=Image.open(P+'emb_photo.jpg').convert('RGB'); L=ImageDraw.Draw(d)
    for w,Q in json.load(open(P+'emb_strokes.json')):
        L.line([tuple(q) for q in Q],fill=(22,110,80),width=int(w*.92),joint='curve'); [L.ellipse((x-w*.45,y-w*.45,x+w*.45,y+w*.45),fill=(22,110,80)) for x,y in Q]
    save(Image.blend(e,d,.88),'emb_lines',900); save(Image.open(P+'emb_height.png'),'emb_height',900); save(Image.open(P+'emb_normal.png'),'emb_normal',900); save(Image.open(P+'emb_render.png'),'emb_render',900)
    for n in ('photo','height','normal','render'): save(Image.open(P+f'pen_{n}'+('.jpg' if n=='photo' else '.png')),'pen_'+n,760)
    I=[Image.open(f'{R}/making_of/src/wip/lk_mech_{j}.png').convert('RGB') for j in range(6)]; w,h=I[0].size; w2=640; h2=round(h*w2/w); o=Image.new('RGB',(3*w2+16,2*h2+8),(255,255,255)); [o.paste(i.resize((w2,h2),Image.LANCZOS),((j%3)*(w2+8),(j//3)*(h2+8))) for j,i in enumerate(I)]; save(o,'lights',1600); save(Image.open(R+'/making_of/src/set/0000.png'),'set',1500)
if job in('all','pics','dish'):                                          # the ashtray: photo, first render, corrected render
    from PIL import ImageOps
    I=[ImageOps.exif_transpose(Image.open(R+'/photo_reference/IMG_0987.jpeg')).convert('RGB')]; I+=[Image.open(f'{R}/making_of/src/{k}/IMG_0987.png').convert('RGB').resize(I[0].size,Image.LANCZOS) for k in ('pale','after')]; o=Image.new('RGB',(3*640+24,640),(248,250,247)); [o.paste(i.crop((130,880,2170,2920)).resize((640,640),Image.LANCZOS),(j*652,0)) for j,i in enumerate(I)]; save(o,'dish',1944,86)
if job in('all','loops'):
    M=[Image.open(P+f'morph_{k:02d}.jpg').convert('RGB') for k in range(37)]; s=M[0].size; w=720; h=round(s[1]*w/s[0]/2)*2; x264('morph',[M[0]]*22+M+[M[-1]]*34+M[::-1],(w,h),23)
    p=R+'/making_of/parts/10.mp4'; C=(96,72,1376,774); cut('sp_paths',p,7.1,12.6,C,960); cut('sp_streak',p,14.,18.6,C,960)
if job in('all','burst'):                                                # your movie next to the film; the burst of the practice file in four steps
    save(Image.open(R+'/review/spark_comparison.jpg').crop((0,64,1594,834)),'spark_compare',1594,88)
    I=[Image.open(f'{R}/making_of/src/burst/step{k}.png').convert('RGB') for k in range(1,5)]; w,h=I[0].size; o=Image.new('RGB',(2*w+12,2*h+12),(16,20,18)); [o.paste(q,((k%2)*(w+12),(k//2)*(h+12))) for k,q in enumerate(I)]; save(o,'burst_steps',1500,88)
if job in('all','flames'): [flame(k) for k in range(1,6)]
if job in('all','demo'):
    F=[Image.open(f'{R}/making_of/src/demo/{f:04d}.png') for f in range(1,121)]; x264('demo',F,(960,540),21)
if job in('all','vision'):
    x264('vision',[Image.open(f'{R}/making_of/src/vp/{f:04d}.png') for f in range(192)],(960,430),22); x264('visionsim',[Image.open(f'{R}/making_of/src/vpsim/{f:04d}.png') for f in range(96)],(960,430),22)
print(job,sorted(os.listdir(O)))
