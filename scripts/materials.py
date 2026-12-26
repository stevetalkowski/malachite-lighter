"""materials.py - glazed malachite china, burnished gold and weathered bronze, matched to the photographs."""
import bpy, os, relief as R
from shade import *
TEX=R.TEX
GOLD=(.90,.565,.155); BRASS=(.87,.50,.130); PALE=(.86,.605,.265); TARN=(.135,.088,.044); DUST=(.36,.225,.110); COPPER=(.62,.205,.075); WHITE=(.84,.825,.775)
DISH=(.50,.60,.53)                                                     # the ashtray lies flat and faces the light; this keeps its greens as deep as in the photos
# ---------------------------------------------------------------- china
def malachite(t,img,flat=False):
    c=t.img(TEX+img,t.uv(),ext='EXTEND' if flat else 'REPEAT'); x,y,z=t.xyz(); p=t.p()
    if flat: s,w=x,y
    else: s=t.math('ARCTAN2',x,-y)*23.8; w=z
    mesh=(s*41.9).sin()*(w*41.9).sin()*t.ss(.26,.15,t.n('ShaderNodeCameraData',out=2)); c=t.mix(1.,c,t.mix(((mesh*.5+.5)).clamp(),(.93,.93,.93),(1.07,1.07,1.07)),'MULTIPLY')      # the 0.15 mm print screen
    if flat: c=t.mix(1.,c,DISH,'MULTIPLY')
    peel=t.noise(p,.30,2.,.5)*.022+t.noise(p,1.5,1.,.5)*.0016+(w*27.+t.noise(p,.35,1.)*9.).sin()*.00004                              # glaze: slow waves + faint horizontal ripple
    n=t.bump(peel,1.); film=t.noise(p,.12,5.,.62)
    t.out(t.bsdf(c,0.,t.rng(film,.35,.7,.035,.085),n,**{'IOR':1.52,'Coat Weight':.35,'Coat Roughness':.02,'Coat IOR':1.5,'Coat Normal':n}))
def china(t,stamp,extent,colour,foot):
    x,y,z=t.xyz(); p=t.p(); s=t.img(TEX+stamp,t.vec(x*(-1./extent)+.5,y*(1./extent)+.5,0.),data=True)*t.ss(-.6,-.9,t.onrm()[2])
    r=(x*x+y*y).sqrt(); bare=t.ss(.32,.18,z)*t.ss(foot[0],foot[0]+.3,r); grime=t.ss(.42,.78,t.noise(p,.16,3.,.55))*.48; speck=t.ss(.70,.77,t.noise(p,1.5,2.,.5))*.55; wear=t.noise(p,2.2,4.,.6,gain=2.)
    c=t.mix(t.noise(p,.10,3.),WHITE,(.80,.785,.73)); c=t.mix(bare,c,t.mix((grime+speck).clamp(),(.76,.705,.61),foot[1]))      # unglazed foot ring: smooth cream, soft patches, a few brown specks
    c=t.mix(s*t.rng(wear,.15,.5,.93,1.),c,colour)
    t.out(t.bsdf(c,0.,t.lerp(bare,t.lerp(s,.06,.24),.72),t.bump(t.noise(p,.30,2.)*.02+t.noise(p,8.,1.)*bare*.01,1.),**{'IOR':1.52}))
# ---------------------------------------------------------------- burnished gold on the glaze
def goldbase(t,seam=False,axis=True):
    x,y,z=t.xyz(); p=t.p(); lo=t.noise(p,.16,3.); fine=t.noise(p,6.,1.5,.60,gain=2.2); a=t.math('ARCTAN2',x,-y); r=(x*x+y*y).sqrt()
    streak=t.noise(t.vec(a*3.,(z if axis else r)*7.,0.),1.,1.5,.55); c=t.mix(lo,GOLD,(.80,.485,.13)); c=t.mix(t.ss(.62,.95,fine)*.30,c,(.30,.17,.065)); rough=t.rng(lo,.3,.7,.17,.27)+fine*.07+(streak-.5)*.10
    h=t.noise(p,.35,2.)*.016+t.noise(p,3.2,2.)*.0011+streak*.0006
    if seam: sm=t.ss(.10,.02,((a-2.3597)*23.8+t.noise(p,.6,2.)*.12-.06).abs()); c=t.mix(sm*.55,c,(.30,.18,.07)); h=h-sm*.006
    return c,rough,h,p
def gold(t,seam=False,axis=True):
    c,r,h,p=goldbase(t,seam,axis); g=1.-t.ss(.45,.95,t.ao(1.2)); c=t.mix(g*.55,c,(.24,.14,.06)); t.out(t.bsdf(c,1.,r+g*.2,t.bump(h,1.)),lite=((.80,.49,.14),1.,.24))
def goldline(t,axis=True,seam=False):
    c,r,h,p=goldbase(t,seam,axis); q=t.attr('raised'); rise=t.ss(.55,.92,q); side=t.ss(.02,.35,q)*(1.-t.ss(.62,.95,q)); grain=t.noise(p,9.,1.,.55,gain=1.25)
    c=t.mix(rise,c,t.mix(grain,(.66,.43,.170),(.52,.335,.130))); c=t.mix(side*.62,c,(.25,.145,.055)); g=1.-t.ss(.35,.9,t.ao(.45)); c=t.mix(g*.55,c,(.17,.095,.036))
    t.out(t.bsdf(c,1.,t.lerp(rise,r,.40)+side*.16+g*.15,t.bump(h+grain*rise*.0045,1.)),lite=((.62,.38,.12),1.,.32))
def goldfoot(t):
    """painted over the malachite and worn: fine green flecks show through"""
    c,r,h,p=goldbase(t); g=t.img(TEX+'/malachite_body.png',t.uv(),ext='REPEAT'); w=t.ss(.60,.70,t.noise(p,5.,2.,.62,gain=1.7)*.72+t.noise(p,.45,3.)*.36); grain=t.noise(p,7.,1.,.55)
    t.out(t.bsdf(t.mix(w,t.mix(grain,c,(.52,.33,.11)),g),1.-w,t.lerp(w,r+.12,.10),t.bump(h+grain*.006*(1.-w)-w*.004,1.)))
# ---------------------------------------------------------------- weathered bronze
def bronze(t,base=BRASS,tarn=TARN,amount=.44,speck=9.,patch=.55,dust=0.,edge=.8,rough=(.17,.46),bev=.16,copper=0.,scratch=.5,extra=None,crev=.6,spec=.72,flank=False,clump=.36,mids=.16,grain=1.55):
    """satin brass under a broken brown film: fine speckle + patches, dust on top and in corners, bright worn edges"""
    p=t.p(); lo=t.noise(p,.17,3.,.6,gain=1.6); mid=t.noise(p,1.15,3.,.60,gain=1.7); fine=t.noise(p,speck,1.5,.55,.2,gain=grain)*(1.-clump)+t.noise(p,speck*.36,2.,.58,gain=1.35)*clump; ao=t.ao(1.6); cr=1.-t.ss(.30,.92,ao)
    e=(t.ss(.004,.09,t.edge(bev))*t.ss(.55,.85,ao)*(mid*.9+.45)).clamp()*edge
    am=amount+(lo-.5)*patch+(mid-.5)*mids; keep=e; 
    if extra: k,am2=extra(t,p); keep=t.math('MAXIMUM',e,k); am=am+am2
    film=t.ss(.27,-.27,fine-am)*(1.-keep)
    b=t.mix(lo,base,tuple(q*w for q,w in zip(base,(.90,.80,.70))))
    if copper: side=1. if not flank else t.ss(.75,.35,t.onrm()[1].abs()*-1.+1.); b=t.mix((t.ss(.25,.70,t.noise(p,.55,4.,.6,gain=1.5))*side*copper).clamp(),b,COPPER)
    c=t.mix(film*spec,b,tarn); c=t.mix(cr*crev,c,(.085,.048,.022)); hair=t.noise(t.scale(p,(1.1,7.,10.)),1.,1.,.55); hair2=t.noise(t.scale(p,(8.,1.4,1.9)),1.,1.,.55)
    ro=t.lerp(film,rough[0]+(mid-.5)*.10+(hair-.5)*.16*scratch,rough[1])+cr*.18; met=1.-film*.22-cr*.25
    if dust:
        du=(t.ss(.80,.995,t.onrm()[2])*t.rng(mid*.6+lo*.4,.25,.75,.30,.85)*dust+cr*dust*.35).clamp()*(1.-keep*.8); c=t.mix(du,c,t.mix(fine,DUST,(.47,.31,.16))); ro=t.lerp(du,ro,.62); met=met*(1.-du*.62)
    h=film*-.0022+(hair+hair2)*.0016*scratch+t.noise(p,.5,2.)*.012
    return c,met.clamp(),ro.clamp(),h
def lite(base=BRASS,tarn=TARN,amount=.44,copper=0.,**k): f=amount*.8; b=[x*(1-copper*.6)+y*copper*.6 for x,y in zip(base,COPPER)]; return (tuple(x*(1-f)*.93+y*f for x,y in zip(b,tarn)),.9,.30)
def bz(t,normal=None,**k): c,m,r,h=bronze(t,**k); t.out(t.bsdf(c,m,r,t.bump(h,1.,normal=normal)),lite=lite(**k))
def halo(t,p): x,y,z=t.xyz(p); d=((x+1.93)**2.+(z-72.65)**2.).sqrt(); w=t.noise(p,1.2,3.)*.9; k=t.ss(3.05,2.0,d+w-.45); return k,t.ss(2.6,3.6,d)*.10
def plate(t,img,am0=.56,g0=2.0):
    x,y,z=t.xyz(); x0,x1,z0,z1=R.PLATE_BOX; q=t.img(TEX+img,t.vec((x-x0)/(x1-x0),(z-z0)/(z1-z0),0.),data=True,ext='EXTEND'); face=t.ss(4.80,4.84,y.abs()); mk=lambda t,p:(t.math('MAXIMUM',halo(t,p)[0],(t.ss(.56,.66,q)+t.ss(.36,.24,q)*.85)*face).clamp(),halo(t,p)[1]+t.ss(68.6,66.2,z)*-.12)
    c,m,r,h=bronze(t,amount=am0,speck=10.,patch=.18,edge=.9,extra=mk,bev=.13,dust=.0,tarn=(.070,.042,.018),rough=(.18,.34),spec=.86,clump=.22,mids=.10,grain=g0); g=t.ss(.36,.22,q)*face; c=t.mix(g*.75,c,(.95,.66,.24)); r=t.lerp(g,r,.33); t.out(t.bsdf(c,m,r,t.bump(h+(q-.5)*face*.32,1.)),lite=lite(amount=.55))
def dome(t):
    x,y,z=t.xyz(); u0,u1,v0,v1=R.ARROW_BOX; q=t.img(TEX+'/dome_arrows_height.png',t.vec((-y-u0)/(u1-u0),(z-60.4-v0)/(v1-v0),0.),data=True,ext='EXTEND'); on=t.ss(-15.,-16.,x); g=(1.-q)*on
    c,m,r,h=bronze(t,base=PALE,amount=.54,speck=9.,patch=.22,dust=.8,edge=.0,rough=(.13,.30),extra=lambda t,p:(t.ss(.35,.8,g),0.*z),crev=.7); t.out(t.bsdf(c,m,r,t.bump(h-g*.07,1.)),lite=lite())
def flintwheel(t):
    x,y,z=t.xyz(); p=t.p(); a=t.math('ARCTAN2',z,x)*4.2; r=(x*x+z*z).sqrt(); d1=t.noise(t.vec(a*1.0+y*1.25,(a-y*.8)*.16,0.),4.6,1.5,.6,gain=1.9); f=t.noise(p,7.,1.5,.6,gain=1.9); top=t.ss(4.02,4.2,r)
    c=t.mix(f,(.20,.188,.160),(.31,.275,.215)); c=t.mix(t.ss(.62,.80,d1)*.75,c,(.10,.095,.085)); c=t.mix(1.-top,c,(.055,.05,.045)); t.out(t.bsdf(c,.45,.55-top*.1,t.bump(d1*-.05+f*.02,1.)))
def rubber(t): x,y,z=t.xyz(); p=t.p(); r=(x*x+y*y).sqrt(); f=t.noise(p,4.,2.,.6,gain=1.7); c=t.mix(f,(.050,.062,.052),(.088,.096,.082)); soot=t.ss(.40,.62,r)*t.ss(1.15,.80,r); t.out(t.bsdf(t.mix(soot*.85,c,(.060,.032,.016)),0.,.72,t.bump(f*.02,1.)))
def flint(t): f=t.noise(t.p(),6.,1.5,gain=1.9); t.out(t.bsdf(t.mix(f,(.09,.085,.08),(.24,.22,.19)),.4,.6,t.bump(f*.05,1.)))
def plunger(t): p=t.p(); s=t.noise(t.scale(p,(1.3,1.3,.35)),1.,3.,.6,gain=2.); z=t.xyz()[2]; warm=t.ss(.42,.74,s); turn=(z*31.4+t.noise(p,1.4,1.)*1.6).sin(); c=t.mix(warm,(.115,.105,.098),(.42,.215,.100)); c=t.mix(t.ss(.1,-.9,turn)*.6,c,(.030,.025,.022)); t.out(t.bsdf(c,.95,t.lerp(warm,.27,.40),t.bump(turn*.016+t.noise(t.scale(p,(9.,9.,.4)),1.,2.)*.004,1.)))
def cyc(t,albedo=.2,tint=(1.,.965,.915),rough=.42): p=t.p(); t.out(t.bsdf(tuple(albedo*q for q in tint),0.,rough+(t.noise(p,.02,3.)-.5)*.10,None,**{'Specular IOR Level':.35}))
def library():
    M={}; B=lambda n,**k: M.__setitem__(n,mat(n,bz,**k))
    M['malachite']=mat('Malachite glaze',malachite,'/malachite_body.png'); M['malachite_ash']=mat('Malachite glaze (ashtray)',malachite,'/malachite_ashtray.png',True)
    M['china']=mat('White china',china,'/backstamp_lighter.png',38.,(.016,.021,.014),(20.0,(.42,.30,.18))); M['china_ash']=mat('White china (ashtray)',china,'/backstamp_ashtray.png',46.,(.050,.030,.019),(30.3,(.33,.21,.11)))
    M['gold']=mat('Burnished gold',gold,True); M['gold_ash']=mat('Burnished gold (ashtray)',gold,False,False); M['goldline']=mat('Gold relief',goldline,True,True); M['goldline_ash']=mat('Gold relief (ashtray)',goldline,False); M['goldfoot']=mat('Worn gold foot line',goldfoot)
    M['bronze_dome']=mat('Weathered bronze - dome',dome); M['plate_front']=mat('Weathered bronze - PENGUIN plate',plate,'/plate_penguin_height.png'); M['plate_back']=mat('Weathered bronze - JAPAN plate',plate,'/plate_japan_height.png',.30,1.5)
    B('bronze_dusty',base=(.86,.54,.17),amount=.50,dust=1.,edge=.7,patch=.5,rough=(.24,.5),speck=8.); B('bronze_cap',base=PALE,amount=.32,patch=.6,dust=.35,edge=.9,rough=(.15,.40)); B('bronze_lever',base=(.82,.49,.15),amount=.52,patch=.45,dust=.30,edge=1.,rough=(.18,.42),bev=.28)
    B('bronze_arm',base=(.74,.32,.105),amount=.48,patch=.35,dust=.35,copper=.80,edge=.9,rough=(.18,.40),tarn=(.17,.080,.040),flank=True); B('copper_dark',base=(.42,.150,.055),amount=.58,patch=.40,copper=.55,edge=.7,rough=(.24,.48),tarn=(.070,.028,.015),speck=8.); M['recess']=mat('Dirt in screw recess',lambda t: t.out(t.bsdf(t.mix(t.noise(t.p(),5.,2.),(.060,.032,.012),(.20,.11,.04)),1.,.45)))
    B('bronze_burner',base=(.60,.34,.18),amount=.62,patch=.5,dust=.95,copper=.7,edge=.4,rough=(.32,.6),speck=4.); B('brass_bright',amount=.16,patch=.5,edge=.8,rough=(.13,.38)); B('brass_satin',amount=.26,patch=.5,dust=.5,edge=.7,rough=(.20,.42)); B('copper',base=(.76,.42,.20),amount=.25,copper=.8,rough=(.16,.42),bev=.10)
    M['blacksteel']=mat('Dark steel',plunger); M['steel']=M['blacksteel']; M['flintwheel']=mat('Flint wheel',flintwheel); M['rubber']=mat('Rubber seal',rubber); M['flint']=mat('Flint',flint)
    return M
