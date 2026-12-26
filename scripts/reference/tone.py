"""tone.py - tone curves, and how red and blue follow green in the photographed malachite"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
import numpy as np, sys
SP=(HOME+'/work'); sys.path.insert(0,SP+'/solve')
from unwrap import unwrap,PPD,PPM
def lin(c): c=np.clip(c/255,0,1); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(l): l=np.clip(l,0,1); return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)
if __name__=='__main__':
    for n in ['IMG_0998','IMG_1004','IMG_1003','IMG_1005','IMG_0999']:
        im,c=unwrap(n); L=lin(im); th=np.arange(L.shape[1])/PPD-80; z=56-np.arange(L.shape[0])/PPM
        zz=((z>4)&(z<36))[:,None]&(np.abs(th)<65)[None]
        R,G,B=[L[...,k][zz] for k in range(3)]
        q=np.quantile(G,[.02,.1,.25,.5,.75,.9,.98])
        print(n,'G quant',np.round(q,3))
        for a,b in zip(q[:-1],q[1:]):
            m=(G>=a)&(G<b); print(f'   G {a:.3f}-{b:.3f}  R/G p5 {np.quantile(R[m]/G[m],.05):.3f} p25 {np.quantile(R[m]/G[m],.25):.3f} med {np.median(R[m]/G[m]):.3f} p95 {np.quantile(R[m]/G[m],.95):.3f} | B/G p5 {np.quantile(B[m]/G[m],.05):.3f} med {np.median(B[m]/G[m]):.3f} p95 {np.quantile(B[m]/G[m],.95):.3f}')
