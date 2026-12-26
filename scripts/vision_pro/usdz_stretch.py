"""usdz_stretch.py <workdir> - how many picture pixels every millimeter of a surface gets at the size of the bake, in the best and in the worst direction. Large differences show up as streaks."""
import pickle,sys,numpy as np
M=pickle.load(open(sys.argv[1]+'/model.pkl','rb'))['parts']; N=dict(bronze=(4096,4096),gold=(4096,512),ash_gold=(4096,512),body=(4096,1680),ash_top=(3072,3072),ash_under=(1536,1536),under=(1024,1024)); tot={}
print(f"{'part':22s} {'set':9s}  px/mm: worst direction 1 % / 10 % / middle   best direction middle   ratio middle / 99 %   area with ratio > 2.5")
for n,m in M.items():
    p=m['pos'].reshape(-1,3,3)*1000; uv=m['uv'].reshape(-1,3,2)
    for s in np.unique(m['set']):
        k=m['set']==s; P,U=p[k],uv[k]*np.array(N[s]); e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; g=np.cross(e1,e2); A=np.linalg.norm(g,axis=1); ok=A>1e-5; e1,e2,g,A,U=e1[ok],e2[ok],g[ok],A[ok],U[ok]; x=e1/np.linalg.norm(e1,axis=1)[:,None]; z=g/A[:,None]; y=np.cross(z,x)
        a=np.linalg.norm(e1,axis=1); b,c=(e2*x).sum(1),(e2*y).sum(1); u1,u2=U[:,1]-U[:,0],U[:,2]-U[:,0]; J=np.stack([u1/a[:,None],(u2-u1*(b/a)[:,None])/c[:,None]],-1); sv=np.linalg.svd(J,compute_uv=False); o=np.argsort(sv[:,1]); cw=np.cumsum(A[o])/A.sum(); q=lambda f: sv[o[np.searchsorted(cw,f)],1]; r=sv[:,0]/np.maximum(sv[:,1],1e-9); o2=np.argsort(r); c2=np.cumsum(A[o2])/A.sum(); R=lambda f: r[o2[min(np.searchsorted(c2,f),len(r)-1)]]
        print(f"{n:22s} {s:9s}  {q(.01):6.1f} {q(.1):6.1f} {q(.5):6.1f}      {np.median(sv[:,0]):6.1f}      {R(.5):5.2f} {R(.99):6.2f}      {A[r>2.5].sum()/A.sum()*100:5.1f} %",'  <<<' if A[r>2.5].sum()/A.sum()>.03 else '')
