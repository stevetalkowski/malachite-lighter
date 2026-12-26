"""pictures for the page: photo and render through the same camera, faults and fixes, stills. No metadata in any of them."""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import sys,os; sys.path.insert(0,(HOME+'/making_of')); from cut5 import *; from mo import *
O=(HOME+'/github_page/media/'); M=(HOME+'/guide/build/media/'); os.makedirs(O,exist_ok=True)
def save(im,n,q=84): im=im.convert('RGB'); c=Image.new('RGB',im.size); c.paste(im); c.save(O+n+'.jpg',quality=q,optimize=True,progressive=True); return n
V_=[('front','IMG_0998',(500,600,1790,2977)),('side','IMG_0999',(555,640,1845,3017)),('close','IMG_1005',(420,380,1830,2979)),('ashtray','IMG_0987',(40,0,2228,4032))]
for n,i,c in V_:
    w,h=760,1401; P=Image.open(photo(i)); P=ImageOps.exif_transpose(P).convert('RGB').crop(c).resize((w,h),Image.LANCZOS); R_=Image.open(f'{SRC}/after/{i}.png').convert('RGB').crop(tuple(v//2 for v in c)).resize((w,h),Image.LANCZOS); save(P,f'match_{n}_photo'); save(R_,f'match_{n}_render')
C_=[('japan','IMG_1005',(890,480,1310,900)),('post','IMG_0998',(1290,930,1620,1260)),('pale','IMG_0987',(470,1180,1810,2520))]
for n,i,c in C_:
    P=ImageOps.exif_transpose(Image.open(photo(i))).convert('RGB').crop(c).resize((640,640),Image.LANCZOS); save(P,f'found_{n}_photo')
    for k in ('before','after'): d='pale' if k=='before' and i=='IMG_0987' else k; save(Image.open(f'{SRC}/{d}/{i}.png').convert('RGB').crop(tuple(v//2 for v in c)).resize((640,640),Image.LANCZOS),f'found_{n}_{k}')
import shutil
for n in 'fx_front_a fx_front_b fx_collar_a fx_collar_b fx_dish_a fx_dish_b fx_specks_a fx_specks_b fx_grain_a fx_grain_b fx_streak_a fx_streak_b fx_test1 fx_test2 fx_test3 fx_gray vp_black vp_right lights spark_compare vp_wire_film vp_wire_light'.split():
    save(Image.open(M+n+'.jpg'),n,88)
print(len(os.listdir(O)),'files',sum(os.path.getsize(O+f) for f in os.listdir(O))/1e6,'MB')
