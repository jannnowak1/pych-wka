# Skóra rąk: wypalana w rozwinięciu UV modelu MakeHuman (CC0), szczegóły liczone z położenia kości.
# Paznokcie, fałdy na stawach, ścięgna, żyły, linie dłoni, włoski na przedramieniu. Użycie z katalogu ramie/: python skora.py <makehuman/data> <faktura skóry CC0>
import sys, io, contextlib
src=open('ramie.py').read(); src=src[:src.index("# rękaw:")]
exec(src)
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
rng=np.random.default_rng(5); n=M1.shape[0]
# UV narożników po podziale
F0u=VT[FT]; n0=len(P0); cor=[]
for i in range(len(F0u)):
    q=F0u[i]; c=q.mean(0)
    for k in range(4): cor.append([q[k],(q[k]+q[(k+1)%4])/2,c,(q[k]+q[k-1])/2])
cor=A(cor)
# dwie wyspy: ręka i dłoń, każda rozciągnięta na swoją część obrazu (dłoń dostaje więcej miejsca)
lo2=cor.reshape(-1,2).min(0); hi2=cor.reshape(-1,2).max(0); g0=(cor-lo2)/(hi2-lo2); gor=g0.reshape(len(g0),-1,2)[...,1].mean(1)>.6
for m,(x0,y0,x1,y1) in ((gor,(.005,.672,.995,.995)),(~gor,(.005,.005,.995,.660))):
    q=cor[m]; a_=q.reshape(-1,2).min(0); b_=q.reshape(-1,2).max(0); cor[m]=(q-a_)/(b_-a_)*A([x1-x0,y1-y0])+A([x0,y0])
mp={}; rows=[]; uvs=[]; I4=np.zeros_like(F1)
for i in range(len(F1)):
    for k in range(4):
        key=(int(F1[i,k]),int(round(cor[i,k,0]*20000)),int(round(cor[i,k,1]*20000)))
        if key not in mp: mp[key]=len(rows); rows.append(F1[i,k]); uvs.append(cor[i,k])
        I4[i,k]=mp[key]
rows=A(rows); uvs=A(uvs); print('wierzchołki',n,'->',len(rows))
c0=[]; 
for i in range(len(F)): c0.append([I4[i*4+k,0] for k in range(4)])
c0=A(c0)
# wypalanie położeń
T_=1024; Pr=M1@P0; tri=np.concatenate([F1[:,[0,1,2]],F1[:,[0,2,3]]]); tU=np.concatenate([cor[:,[0,1,2]],cor[:,[0,2,3]]])
Nv=np.zeros_like(Pr); fn=np.cross(Pr[tri[:,1]]-Pr[tri[:,0]],Pr[tri[:,2]]-Pr[tri[:,0]])
for k in range(3): np.add.at(Nv,tri[:,k],fn)
Nv/=np.linalg.norm(Nv,axis=1,keepdims=True)+1e-12
Wb=M1@W; at=np.concatenate([Pr,Nv,M1@col,Wb],1); B=np.zeros((T_,T_,at.shape[1]),'f4'); ms=np.zeros((T_,T_),bool)
for t,u in zip(tri,tU):
    x=u[:,0]*T_-.5; y=(1-u[:,1])*T_-.5; a,b=int(max(0,np.floor(x.min()))),int(min(T_-1,np.ceil(x.max()))); c_,d_=int(max(0,np.floor(y.min()))),int(min(T_-1,np.ceil(y.max())))
    gx,gy=np.meshgrid(np.arange(a,b+1),np.arange(c_,d_+1)); D_=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
    if abs(D_)<1e-9: continue
    w1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/D_; w2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/D_; w0=1-w1-w2; m=(w0>=-.02)&(w1>=-.02)&(w2>=-.02)
    B[gy[m],gx[m]]=w0[m][:,None]*at[t[0]]+w1[m][:,None]*at[t[1]]+w2[m][:,None]*at[t[2]]; ms[gy[m],gx[m]]=1
_,ix_=distance_transform_edt(~ms,return_indices=True); B=B[ix_[0],ix_[1]]
X,Nn,Cb,Wt=B[...,:3],B[...,3:6],B[...,6:9],B[...,9:]; Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)+1e-9
def vn(p,f,sd):  # szum wartości 3D
    q=p*f+sd*17.3; i=np.floor(q).astype(int); g=q-i; g=g*g*(3-2*g); h=lambda a,b,c:(np.sin(a*127.1+b*311.7+c*74.7)*43758.5453)%1; o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+h(i[...,0]+a,i[...,1]+b,i[...,2]+c)*(g[...,0] if a else 1-g[...,0])*(g[...,1] if b else 1-g[...,1])*(g[...,2] if c else 1-g[...,2])
    return o
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); gs=lambda x,s: np.exp(-(x/s)**2)
Hh=np.zeros((T_,T_)); R_=np.full((T_,T_),.58); z_=X[...,2]; y_=X[...,1]; pal_=sm(-.25,.45,Nn[...,0]); # 1 wewnętrzna strona dłoni
arm=sm(.0,-.05,z_); col_=np.stack([.80*np.ones((T_,T_)),.585*np.ones((T_,T_)),.465*np.ones((T_,T_))],-1)
lum=Cb.mean(-1,keepdims=True)/Cb.mean(); col_*=.55+.45*np.clip(lum,.7,1.2)
plam=vn(X,55,1)*.5+vn(X,140,2)*.3+vn(X,420,3)*.2-.5
col_*=1+np.stack([.10*plam,.20*plam,.22*plam],-1); col_[...,0]*=1+.03*(vn(X,24,5)-.5)
dl=pal_*sm(-.03,.01,z_); col_=col_*(1-dl[...,None])+col_*A([1.10,1.06,1.05])*dl[...,None]; op=(1-pal_)*(1-.3*arm); col_*=1-op[...,None]*A([.06,.10,.13])
czer=np.zeros((T_,T_)); cie=np.zeros((T_,T_)); zyl=np.zeros((T_,T_)); paz=np.zeros((T_,T_))
drg=(vn(X,160,8)-.5)
for i in range(1,6):
    wf=sum(Wt[...,BN.index(b)] for b in pal[i]); segs=[J[b] for b in pal[i]]; o=os_z(i); best=np.full((T_,T_),1e9); S_=np.zeros((T_,T_)); Dd=np.zeros((T_,T_)); La_=np.zeros((T_,T_)); Lm=np.zeros((T_,T_))
    for k,(h,t) in enumerate(segs):
        a=nrm(t-h); L=np.linalg.norm(t-h); oo=nrm(o-a*(o@a)); pp=np.cross(oo,a); r=X-h; u=r@a; uc=np.clip(u,-.3*L if k==0 else 0,L*(1.35 if k==2 else 1)); dd=np.linalg.norm(r-uc[...,None]*a,axis=-1); m=dd<best
        best=np.where(m,dd,best); S_=np.where(m,k+u/L,S_); rr=r-u[...,None]*a; rn=np.linalg.norm(rr,axis=-1)+1e-9; Dd=np.where(m,-(rr@pp)/rn,Dd); La_=np.where(m,(rr@oo),La_); Lm=np.where(m,L,Lm)
    mk=sm(.35,.75,wf); dor=sm(-.1,.45,Dd)*mk; pa=sm(-.1,.45,-Dd)*mk; mm=lambda s0:(S_-s0)*Lm*1000
    for s0,am in ((1,1),(2,.8)) if i>1 else ((1,.6),(2,1)):
        d=mm(s0)+1.1*drg+.22*(La_*1000)**2*.1*np.sign(mm(s0))
        for off,g in ((0,1),(-2.3,.75),(2.2,.75),(-4.3,.45),(4.2,.45),(-1.1,.4),(1.2,.4),(6.1,.25),(-6.2,.25)):
            Hh-=dor*am*g*.32*gs(d-off,.42); cie+=dor*am*g*.34*gs(d-off,.5)
        Hh+=dor*am*.5*gs(d,5.5); czer+=dor*am*.55*gs(d,6.5)
    for s0,g in ((.28,.9),(.42,.45),(1,1),(1.09,.55),(2.02,.9)) if i>1 else ((1,1),(1.1,.6),(2,1)):
        d=mm(s0)+.8*drg; Hh-=pa*g*.55*gs(d,.55); cie+=pa*g*.55*gs(d,.7)
    czer+=mk*.45*sm(2.3,2.95,S_)+pa*.15
    # paznokieć
    hw=np.percentile(np.abs(La_[(mk>.9)&(S_>2.3)&(S_<2.8)&ms]),97)*(.86 if i>1 else .88); u=La_/hw; t=(S_-(2.36 if i>1 else 2.34))/(.70 if i>1 else .74)
    q=np.maximum(np.abs(u)**2.6+np.clip(.5-t,0,9)**2*3.4*(t<.5), (t-.97)*12+np.abs(u)**4*.25); kr=sm(1.07,.93,q)*(t>-.1)*sm(-.15,.1,Dd)*mk*(t<1.15); rim=np.exp(-((q-1.02)/.16)**2)*sm(-.15,.1,Dd)*mk*(t>-.15)*(t<1.05)
    Hh+=kr*(.30-.25*np.abs(u)**2)-rim*.42+mk*sm(0,.3,Dd)*.35*np.exp(-((q-1.5)/.30)**2)*(t<.9)*(t>-.35); cie+=rim*.5; paz=np.maximum(paz,kr)
    lun=sm(.24,.14,t+.10*u*u*2)*kr; wol=sm(.89,.93,t-.04*u*u)*kr
    pc=A([.86,.63,.56])*(1+.03*np.sin(u*46+3*drg))[...,None]; pc=pc*(1-lun[...,None]*.55)+A([.93,.82,.77])*lun[...,None]*.55; pc=pc*(1-wol[...,None])+A([.90,.86,.78])*wol[...,None]; col_=col_*(1-kr[...,None])+pc*kr[...,None]
    R_=R_*(1-kr)+.26*kr
bok=1-pal_
def lin(P_,sz,am,ty,side,zakl=1):
    global Hh,cie,zyl,czer
    P_=A(P_)/1000.; d=np.full((T_,T_),1e9); s=np.zeros((T_,T_)); L=0; LL=np.linalg.norm(np.diff(P_,axis=0),axis=1).sum(); yy=y_*1000+1.6*(vn(X,70,11)-.5)*2; zz=z_*1000
    for a,b in zip(P_[:-1]*1000,P_[1:]*1000):
        v=b-a; l=np.linalg.norm(v); t=np.clip(((yy-a[0])*v[0]+(zz-a[1])*v[1])/l/l,0,1); e=np.hypot(yy-a[0]-t*v[0],zz-a[1]-t*v[1]); m=e<d; d=np.where(m,e,d); s=np.where(m,L+t*l,s); L+=l
    f=sm(0,.12*LL*1000,s)*sm(LL*1000,LL*1000*.88,s)*side if zakl else side
    if ty=='s': Hh+=am*gs(d,sz)*f
    if ty=='z': Hh+=am*gs(d,sz)*f; zyl+=.8*gs(d,sz*1.25)*f
    if ty=='l': Hh-=am*gs(d,sz)*f; cie+=.62*gs(d,sz*1.2)*f*min(1,am*2)
noF=1-sm(.3,.7,sum(Wt[...,BN.index(b)] for i in range(2,6) for b in pal[i])); g_=bok*noF
# ścięgna prostowników od nadgarstka do kostek
kn=[loc(H(f'finger{i}-1.R')) for i in (2,3,4,5)]
for (q,x0) in zip(kn,(6,2,-3,-8)): lin([(x0,8),(x0+(q[1]*1000-x0)*.45,34),(q[1]*1000,q[2]*1000-3)],2.1,.85,'s',g_)
for q in kn: d=np.hypot((y_-q[1]),(z_-q[2]))*1000; Hh+=g_*1.0*gs(d,8); czer+=(1-pal_)*.6*gs(d,9); Hh-=(1-pal_)*.14*(np.sin(z_*1000*2.6+4*drg))**4*gs(d,7)
t1,t2=loc(H('finger1-1.R')),loc(H('finger1-2.R')); lin([(14,-4),(t1[1]*1000,t1[2]*1000),(t2[1]*1000,t2[2]*1000)],2.2,.9,'s',bok)
# żyły na grzbiecie i przedramieniu
for P_ in ([(-22,-6),(-20,24),(-12,46),(-15,70),(-22,86)],[(-12,46),(0,58),(2,82)],[(0,58),(14,52),(24,66),(27,88)],[(14,52),(22,28),(20,0),(14,-40),(18,-85),(10,-140),(14,-190)],[(-22,-6),(-20,-50),(-10,-100),(-14,-150)],[(20,0),(6,-26),(-20,-50)]): lin(P_,1.5,.62,'z',g_)
for P_ in ([(4,-4),(2,-50),(8,-110),(2,-170)],[(8,-110),(-10,-150),(-8,-200)],[(-12,-10),(-14,-70),(2,-120)]): lin(P_,1.5,.34,'z',pal_*sm(-.0,-.02,z_))
# linie dłoni i nadgarstka
p=pal_*noF
lin([(-38,84),(-20,86),(0,92),(14,104)],.75,.75,'l',p); lin([(-34,66),(-12,74),(12,82),(36,84)],.75,.7,'l',p); lin([(37,86),(22,76),(10,58),(6,36),(10,16)],.85,.85,'l',p); lin([(-4,24),(-3,50),(-1,80)],.6,.3,'l',p)
for z0,am in ((1,.7),(-5,.6),(-12,.35)): d=z_*1000-z0-1.3*np.sin(y_*90)+1.2*drg; f=pal_*(np.abs(y_)<.034); Hh-=am*f*gs(d,.55); cie+=.5*am*f*gs(d,.7)
fi=vn(X,260,21); Hh-=p*.16*sm(.52,.62,fi)*sm(.72,.62,fi)
# drobna siateczka skóry
sk1=vn(X,900,31); sk2=vn(X,1500,32); Hh+=(.085*(sk1-.5)+.05*(sk2-.5))*(1-paz)
# włoski: cienkie, wzdłuż przedramienia i trochę na grzbiecie dłoni
ang=np.arctan2(Nn[...,1],-Nn[...,0]); hw=np.zeros((T_,T_))
for j in range(3):
    q=np.stack([(z_+.05*ang*(.3+.2*j))*95+j*9,ang*85+18*z_*(j-1)*9,np.zeros_like(z_)+j],-1); hw=np.maximum(hw,sm(.80,.93,vn(q,1.,40+j)))
hm=hw*(1-pal_)*(sm(.0,-.05,z_)*.34+.28*sm(.075,.03,z_)*sm(-.06,.0,z_)*noF); Hh+=.10*hm
pieg=.28*sm(.80,.86,vn(X,230,51))*arm*(1-pal_)
col_*=1-np.clip(czer,0,1)[...,None]*A([-.02,.15,.16]); col_*=1-np.clip(zyl,0,1)[...,None]*A([.17,.06,-.01])*1.0; col_*=1-np.clip(cie,0,1)[...,None]*A([.30,.42,.44]); col_*=1-hm[...,None]*A([.50,.55,.55])*.8; col_*=1-pieg[...,None]*A([.12,.22,.28])
R_=np.clip(R_+.10*pal_-.06*czer+.05*(sk1-.5),.2,.9)
Hh=np.clip(.5+Hh/5.,0,1)
Image.fromarray((np.clip(col_,0,1)*255).astype('u1')).save('../dane/skora.webp',quality=86,method=6)
Image.fromarray((np.stack([Hh,R_,zyl.clip(0,1)*0+paz],-1)*255).astype('u1')).save('../dane/skora_w.webp',quality=92,method=6)
# plik ramie.json z rozdzielonymi wierzchołkami i UV
j=json.load(open('../dane/ramie.json')); dec=lambda s,t,k: np.frombuffer(base64.b64decode(s),t).reshape(-1,k); en=lambda a: base64.b64encode(a.tobytes()).decode()
if 'u' not in j:
    assert j['n']==n
    for key,t,k in (('w','u1',4),('m','<i2',3),('c','u1',3)): j[key]=en(dec(j[key],t,k)[rows])
    for p_ in j['pozy'].values(): p_['p']=en(dec(p_['p'],'<i2',3)[rows])
    ixx=lambda F_: en(np.concatenate([F_[:,[0,1,2]],F_[:,[0,2,3]]]).astype('<u2')); j['i']=ixx(I4); j['i0']=ixx(c0); j['n']=j['n0']=len(rows); j['g']=en(rows.astype('<u2')); j['ng']=n
j['u']=en((uvs*65535).round().astype('<u2')); json.dump(j,open('../dane/ramie.json','w')); print(j['n'],os.path.getsize('../dane/ramie.json')//1024,'KB')
