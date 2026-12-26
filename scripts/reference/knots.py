"""find knot azimuth in each unwrap: gold mask just above the line band (z 43.9..44.4) -> the 4 lobes"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve')
from unwrap import unwrap,PPD,PPM
from scipy.ndimage import gaussian_filter1d,label
for n in ['IMG_0998','IMG_1004','IMG_1003','IMG_1005','IMG_0999']:
    im,c=unwrap(n); im=im/255
    out=[]
    for za,zb in((44.05,44.45),(37.1,37.5)):
        r0=int((56-zb)*PPM); r1=int((56-za)*PPM); s=(im[r0:r1,:,0]-im[r0:r1,:,1]).mean(0); s=gaussian_filter1d(s,3); m=s>0.0; l,k=label(m); th=np.arange(m.size)/PPD-80
        seg=[(th[l==i].min(),th[l==i].max()) for i in range(1,k+1) if (l==i).sum()>12]; out.append([f'{(a+b)/2:.1f}({b-a:.1f})' for a,b in seg])
    print(n,'top lobes',out[0],'| bottom',out[1])
