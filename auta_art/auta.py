"""Auta do gry: nadwozie z gładkich przekrojów, lakier, szyby, lampy i szczeliny malowane w fakturze (bok, góra, przód, tył).
   python auta_art/auta.py   ->  dane/auta.json, dane/auta.webp, dane/auta_r.webp. Kształty własne, bez znaków firmowych."""
import numpy as np, json, base64, sys
from PIL import Image, ImageDraw, ImageFilter
R=1024; SS=3
def ip(P,x): P=np.array(P,float); return np.interp(x,P[:,0],P[:,1])
def sm(P,x,k=.05):
    o=0; g=np.linspace(-2,2,9); w=np.exp(-g*g); 
    for a,b in zip(g,w): o=o+ip(P,x+a*k)*b
    return o/w.sum()
# x: 0 przód, L tył; wysokości w metrach
CARS={
 'bus':dict(L=4.66,w=.92,sill=.27,col=(44,92,160),kola=(.87,3.42),rk=.335,rn=.40,
   top=[(0,.98),(.10,1.04),(.55,1.14),(.62,1.17),(1.28,1.86),(1.5,1.935),(2.2,1.965),(4.35,1.95),(4.58,1.87),(4.66,1.70)],
   belt=[(0,.80),(.3,.97),(.62,1.10),(1.0,1.13),(4.66,1.13)], tum=.80,
   W=[(0,.80),(.10,.92),(.3,.975),(.7,1),(4.3,1),(4.55,.97),(4.66,.90)]),
 'kombi':dict(L=4.36,w=.865,sill=.24,col=(52,57,62),kola=(.86,3.40),rk=.315,rn=.375,
   top=[(0,.60),(.05,.68),(.16,.75),(.5,.84),(1.05,.915),(1.16,.935),(1.78,1.345),(2.05,1.415),(2.6,1.43),(3.55,1.395),(3.92,1.30),(4.25,.99),(4.33,.90),(4.36,.72)],
   belt=[(0,.56),(.2,.70),(.6,.80),(1.1,.875),(4.0,.93),(4.25,.90),(4.36,.70)], tum=.74,
   W=[(0,.80),(.08,.91),(.25,.965),(.7,1),(3.7,1),(4.15,.965),(4.3,.92),(4.36,.86)])}
def sekcja(c,x,n=30):
    T=sm(c['top'],x,.03); B=min(sm(c['belt'],x,.03),T-.012); W=c['w']*sm(c['W'],x,.03); s=c['sill']; H=T-B; tu=1-(1-c['tum'])*np.clip(H/.5,0,1)
    K=[(0,s-.02),(W*.80,s-.02),(W*.93,s+.01),(W*.968,s+.10),(W*.99,.46),(W,.58),(W*.992,B-.14),(W*.972,B-.03)]
    if H>.06: K+=[(W*.945,B+.02),(W*mix(.945,tu,.55),B+H*.55),(W*tu,T-.085*min(1,H/.3)),(W*(tu-.085),T-.022*min(1,H/.3)),(W*.45,T+.006),(0,T+.012)]
    else: K+=[(W*.93,B+.006),(W*.86,T-.008),(W*.7,T),(W*.5,T+.008),(W*.3,T+.014),(0,T+.018)]
    K=np.array(K); 
    # gładzenie narożników (Chaikin), potem równe odstępy w ramach odcinków
    for _ in range(3): 
        Q=[K[0]]; 
        for a,b in zip(K[:-1],K[1:]): Q+=[a*.78+b*.22,a*.22+b*.78]
        K=np.array(Q+[K[-1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))]; u=np.linspace(0,1,n); return np.c_[np.interp(u*d[-1],d,K[:,0]),np.interp(u*d[-1],d,K[:,1])]
mix=lambda a,b,t:a+(b-a)*t
def siatka(c):
    L=c['L']; xs=np.unique(np.r_[np.linspace(0,.25,8),np.linspace(.25,L-.25,46),np.linspace(L-.25,L,8)]); n=30; S=[sekcja(c,x,n) for x in xs]; st=[]
    def cap(S0,x0,dx):
        o=[]; c0=np.array([0,(S0[:,1].min()+S0[:,1].max())/2])
        for k,e in ((.97,.018),(.90,.034),(.72,.046),(.4,.052),(0,.055)): q=c0+(S0-c0)*[k,mix(1,k,1)]; o.append(np.c_[np.full(n,x0+dx*e),q])
        return o
    st=cap(S[0],0,-1)[::-1]+[np.c_[np.full(n,x),s] for x,s in zip(xs,S)]+cap(S[-1],L,1)
    P=[];I=[]; m=len(st)
    for sgn in (1,-1):
        b=len(P)
        for q in st: P+=[(a,y,z*sgn) for a,z,y in q]
        for i in range(m-1):
            for j in range(n-1):
                a=b+i*n+j; f=[a,a+1,a+n+1,a,a+n+1,a+n]; I+= f if sgn<0 else f[::-1]
    return np.array(P,float),np.array(I).reshape(-1,3)
# faktura: 4 pola w atlasie 2x2 na auto: bok | góra / przód | tył
SKX,SKY=R*.98,R*.98
def maluj(k,c):
    L=c['L']+.14; W2=c['w']*2+.1; H=2.02 if k=='bus' else 1.5; cw,ch=R,R//2; col=np.array(c['col']); pola={}
    def nowe(): 
        im=Image.new('RGB',(cw*SS,ch*SS),tuple(col)); ro=Image.new('L',im.size,78); return im,ro,ImageDraw.Draw(im),ImageDraw.Draw(ro)
    def szum(im,sk,am,seed):
        r=np.random.default_rng(seed).normal(size=(ch//sk,cw//sk)); return np.array(Image.fromarray(r.astype('f4')).resize((cw,ch),3))*am
    cz=(21,22,23); gu=(14,14,15)
    sz=dict(okr=lambda d,P,f:d.polygon(P,fill=f))
    def poly(D,RO,P,f,ro,T,rim=None,rr=.03):
        Q=[T(*p) for p in zaok(P,rr)]
        if rim: D.polygon(Q,fill=f,outline=rim[0],width=int(rim[1]*SS)); D.line(Q+[Q[0],Q[1]],fill=rim[0],width=int(rim[1]*SS),joint='curve'); RO.polygon(Q,fill=ro); RO.line(Q+[Q[0]],fill=190,width=int(rim[1]*SS))
        else: D.polygon(Q,fill=f); RO.polygon(Q,fill=ro)
        return Q
    def zaok(P,r):
        o=[];n=len(P)
        for i in range(n):
            a,b,c_=map(np.array,(P[i-1],P[i],P[(i+1)%n])); u=(a-b)/np.hypot(*(a-b)); v=(c_-b)/np.hypot(*(c_-b)); rr=min(r,np.hypot(*(a-b))*.45,np.hypot(*(c_-b))*.45)
            for t in np.linspace(0,1,6): o.append(tuple((b+u*rr)*(1-t)**2+2*b*t*(1-t)+(b+v*rr)*t*t))
        return o
    def gap(D,P,T,w=2.2): Q=[T(*p) for p in P]; D.line(Q,fill=tuple((col*.18).astype(int)),width=int(w*SS),joint='curve'); D.line([(a+2.0*SS,b+.6*SS) for a,b in Q],fill=tuple(np.minimum(255,col*1.22).astype(int)),width=int(.8*SS))
    # ---- bok
    im,ro,D,RO=nowe(); T=lambda x,y:((x+.07)/L*cw*SS,(1-y/H)*ch*SS); bus=k=='bus'
    D.rectangle([*T(-.1,.40),*T(9,0)],fill=cz); RO.rectangle([*T(-.1,.40),*T(9,0)],fill=200)
    if bus: D.rectangle([*T(.9,.70),*T(4.6,.62)],fill=(30,31,32)); RO.rectangle([*T(.9,.70),*T(4.6,.62)],fill=190); D.rectangle([*T(-.1,.62),*T(.42,0)],fill=cz); D.rectangle([*T(4.42,.66),*T(9,0)],fill=cz)
    else: D.rectangle([*T(.4,.585),*T(3.95,.535)],fill=(26,27,28)); RO.rectangle([*T(.4,.585),*T(3.95,.535)],fill=180); D.rectangle([*T(-.1,.56),*T(.33,0)],fill=cz); D.rectangle([*T(3.98,.60),*T(9,0)],fill=cz)
    wn=(28,36,40); rim=(gu,5)
    if bus: okna=[[(.98,1.19),(1.90,1.19),(1.90,1.76),(1.44,1.76)],[(2.02,1.19),(3.12,1.19),(3.12,1.76),(2.02,1.76)],[(3.24,1.19),(4.38,1.19),(4.32,1.76),(3.24,1.76)]]; drz=[[(1.0,.45),(.99,1.15),(1.43,1.83),(1.96,1.84),(1.96,.45),(1.0,.45)],[(1.99,.45),(1.99,1.84),(3.18,1.84),(3.18,.45),(1.99,.45)]]; kl=[(1.72,1.03),(2.10,1.03)]
    else: okna=[[(1.36,.935),(2.28,.95),(2.28,1.345),(1.93,1.325)],[(2.38,.95),(3.16,.965),(3.16,1.325),(2.38,1.345)],[(3.25,.97),(3.88,.985),(3.66,1.29),(3.25,1.32)]]; drz=[[(1.28,.40),(1.26,.90),(1.86,1.37),(2.33,1.385),(2.33,.40),(1.28,.40)],[(2.34,.40),(2.34,1.385),(3.21,1.36),(3.21,.80),(3.02,.55),(3.0,.40),(2.34,.40)]]; kl=[(2.10,.80),(3.0,.815)]
    for q in okna: poly(D,RO,q,wn,16,T,rim,.05)
    for q in drz: gap(D,q,T)
    for a,b in kl: D.rounded_rectangle([*T(a-.085,b+.018),*T(a+.085,b-.018)],radius=5*SS,fill=(24,25,26)); D.line([T(a-.07,b+.012),T(a+.07,b+.012)],fill=(80,84,86),width=2*SS)
    gap(D,[(.02,c['top'][2][1]-.10),(.6,c['top'][3][1]-.10 if not bus else 1.04),(.98,.92 if not bus else 1.1)],T,1.8)
    poly(D,RO,[(-.05,.86),(.30,.90),(.26,.70),(-.05,.68)] if bus else [(-.05,.70),(.24,.735),(.20,.60),(-.05,.585)],(214,222,224),20,T,(gu,2.5),.03); poly(D,RO,[(.27,.90),(.38,.91),(.35,.71),(.26,.70)] if bus else [(.235,.735),(.34,.745),(.31,.605),(.20,.60)],(214,120,30),30,T,(gu,2),.02)
    poly(D,RO,[(4.50,1.22),(4.9,1.22),(4.9,.74),(4.50,.74)] if bus else [(4.10,.90),(4.9,.90),(4.9,.68),(4.14,.68)],(128,16,14),24,T,(gu,2.5),.03)
    D.ellipse([*T(c['L']*.78-.06,.86),*T(c['L']*.78+.06,.74)],outline=tuple((col*.3).astype(int)),width=2*SS)
    im=im.resize((cw,ch),1); ro=ro.resize((cw,ch),1); A=np.array(im,float); Y=(1-np.arange(ch)/ch)*H; X=np.arange(cw)/cw*L-.07; Yg,Xg=np.meshgrid(Y,X,indexing='ij'); ra=np.array(ro,float)
    gl=(ra<40)&(A.sum(2)<140); A[gl]*=(.7+.9*np.clip((Yg[gl]-.9)/.9,0,1))[:,None]; refl=np.exp(-((Xg*1.0+Yg*.9)%1.35-.6)**2/.012); A+=(gl*refl*16)[...,None]
    br=np.clip(1-(Yg-.2)/.55,0,1)**1.6*(.52+.10*szum(0,16,1,3)+.05*szum(0,4,1,4)); 
    for kx in c['kola']: br+=.5*np.exp(-((Xg-kx-.28)/.30)**2-((Yg-.5)/.28)**2)
    br=np.clip(br,0,.8)[...,None]; A=A*(1-br)+np.array([112,98,76])*br; ra=ra*(1-br[...,0])+215*br[...,0]; A*=1+.02*szum(0,8,1,5)[...,None]
    al=np.full((ch,cw),255.)
    for kx in c['kola']: al[((Xg-kx)**2+(Yg-c['rk'])**2<c['rn']**2)|((abs(Xg-kx)<c['rn'])&(Yg<c['rk']))]=0
    for kx in c['kola']: q=np.hypot(Xg-kx,Yg-c['rk']); m=(q>=c['rn'])&(q<c['rn']+.028)&(Yg>.24); A[m]=A[m]*.55+np.array(cz)*.3
    pola['bok']=(A,ra,al)
    # ---- góra
    im,ro,D,RO=nowe(); T=lambda x,y:((x+.07)/L*cw*SS,(.5+y/W2)*ch*SS)
    if bus: poly(D,RO,[(.64,-.78),(1.30,-.66),(1.30,.66),(.64,.78)],wn,16,T,(gu,7),.07); poly(D,RO,[(4.40,-.60),(4.66,-.68),(4.66,.68),(4.40,.60)],wn,16,T,(gu,5),.05); gap(D,[(.06,-.72),(.60,-.80),(.60,.80),(.06,.72),(.06,-.72)],T); D.rectangle([*T(.54,-.7),*T(.635,.7)],fill=cz)
    else: poly(D,RO,[(1.16,-.72),(1.86,-.56),(1.86,.56),(1.16,.72)],wn,16,T,(gu,7),.07); poly(D,RO,[(3.82,-.54),(4.19,-.62),(4.19,.62),(3.82,.54)],wn,16,T,(gu,6),.05); gap(D,[(.10,-.64),(1.06,-.76),(1.06,.76),(.10,.64),(.10,-.64)],T); D.rectangle([*T(1.05,-.7),*T(1.15,.7)],fill=cz)
    y0=.64 if bus else 1.16
    for a in (-.55,.06): D.line([T(y0+.03,a),T(y0+.20,a+.52)],fill=(8,8,8),width=6*SS)
    for s in (-1,1): D.line([T(1.5 if bus else 2.0,s*.60),T(4.3 if bus else 3.7,s*.60)],fill=tuple((col*.35).astype(int)),width=4*SS)
    im=im.resize((cw,ch),1); A=np.array(im,float); ra=np.array(ro.resize((cw,ch),1),float); gl=(ra<40); A+=(gl*np.exp(-((Xg*3+np.linspace(-1,1,ch)[:,None]*.8)%1.9-.9)**2/.05)*12)[...,None]; br=np.clip(.09+.03*szum(0,16,1,8)+.02*szum(0,4,1,9),0,.4)[...,None]; A=A*(1-br)+np.array([120,108,86])*br; ra=ra+br[...,0]*150; pola['gora']=(A,ra,np.full((ch,cw),255.))
    # ---- przód i tył
    for n in ('przod','tyl'):
        im,ro,D,RO=nowe(); T=lambda y,z:((.5+y/W2)*cw*SS,(1-z/H)*ch*SS); hb=.62 if bus else .56
        D.rectangle([*T(-2,hb),*T(2,0)],fill=cz); RO.rectangle([*T(-2,hb),*T(2,0)],fill=190); D.line([T(-.8,hb-.03),T(.8,hb-.03)],fill=(50,52,53),width=3*SS)
        if n=='przod':
            z0,z1=(.70,.89) if bus else (.60,.725)
            poly(D,RO,[(-.46,z0),(.46,z0),(.48,z1),(-.48,z1)],(12,12,13),150,T,(gu,3),.02)
            for i in range(1,6): D.line([T(-.45,mix(z0,z1,i/6)),T(.45,mix(z0,z1,i/6))],fill=(58,61,63),width=3*SS)
            for s in (-1,1):
                poly(D,RO,[(s*.50,z0-.005),(s*.86,z0),(s*.88,z1),(s*.50,z1+.01)],(196,206,210),14,T,(gu,4),.035); cx,cy=T(s*.66,(z0+z1)/2); r=(z1-z0)*.40/H*ch*SS
                for q,f in ((1,(120,130,136)),(.82,(232,238,240)),(.5,(168,178,184)),(.25,(250,252,252))): D.ellipse([cx-r*q,cy-r*q,cx+r*q,cy+r*q],fill=f)
                D.rounded_rectangle([*sorted((T(s*.52,0)[0],T(s*.72,0)[0]))[:1],T(0,hb-.10)[1],sorted((T(s*.52,0)[0],T(s*.72,0)[0]))[1],T(0,hb-.18)[1]],radius=6*SS,fill=(206,120,34))
        else:
            z0,z1=(.74,1.22) if bus else (.68,.90); a0=.70 if bus else .52
            for s in (-1,1):
                poly(D,RO,[(s*a0,z0),(s*.90,z0),(s*.90,z1),(s*a0,z1)],(138,18,15),16,T,(gu,4),.03); zz=mix(z0,z1,.62); poly(D,RO,[(s*a0,zz),(s*.90,zz),(s*.90,mix(z0,z1,.80)),(s*a0,mix(z0,z1,.80))],(214,124,34),18,T); poly(D,RO,[(s*a0,mix(z0,z1,.22)),(s*.90,mix(z0,z1,.22)),(s*.90,mix(z0,z1,.38)),(s*a0,mix(z0,z1,.38))],(224,226,222),18,T)
            if bus: poly(D,RO,[(-.66,1.26),(.66,1.26),(.60,1.78),(-.60,1.78)],wn,16,T,(gu,6),.07); gap(D,[(-.74,.64),(-.70,1.84),(.70,1.84),(.74,.64),(-.74,.64)],T)
            else: gap(D,[(-.50,.60),(-.50,.92),(.50,.92),(.50,.60)],T)
        zt=.47 if n=='przod' or not bus else .86; zt=.42 if n=='przod' else (.80 if not bus else .98); D.rounded_rectangle([*T(-.26,zt+.06),*T(.26,zt-.055)],radius=4*SS,fill=(226,227,220),outline=(20,20,20),width=3*SS); D.rectangle([*T(-.255,zt+.05),*T(-.215,zt-.045)],fill=(30,60,140))
        im=im.resize((cw,ch),1); A=np.array(im,float); ra=np.array(ro.resize((cw,ch),1),float); br=np.clip((1-(Yg-.2)/.7),0,1)**1.5*(.5+.10*szum(0,16,1,12)); br=np.clip(br,0,.65)[...,None]; A=A*(1-br)+np.array([112,98,76])*br; ra=ra*(1-br[...,0])+215*br[...,0]; pola[n]=(A,ra,np.full((ch,cw),255.))
    return pola,L,W2,H
def b(a): return base64.b64encode(a.tobytes()).decode()
def main(out):
    AT=np.zeros((2*R,2*R,4)); RA=np.zeros((2*R,2*R)); J={}
    for ci,(k,c) in enumerate(CARS.items()):
        P,I=siatka(c); pola,L,W2,H=maluj(k,c); 
        for i,n in enumerate(('bok','gora','przod','tyl')):
            A,ra,al=pola[n]; y=ci*R+(i//2)*(R//2); x=(i%2)*R; AT[y:y+R//2,x:x+R,:3]=A; AT[y:y+R//2,x:x+R,3]=al; RA[y:y+R//2,x:x+R]=ra
        # normalne gładkie, potem podział na pola według kierunku ściany
        fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); key=np.round(P*2e4).astype(int); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); N=np.zeros((inv.max()+1,3)); 
        for j in range(3): np.add.at(N,inv[I[:,j]],fn)
        N=N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True)); N=N[inv]; ok=np.linalg.norm(fn,axis=1)>1e-10; I=I[ok]; fn=fn[ok]; f=fn/np.linalg.norm(fn,axis=1,keepdims=True); xc=P[I].mean(1)[:,0]
        dol=f[:,1]<-.75; I=I[~dol]; f=f[~dol]; xc=xc[~dol]
        kl=np.where((xc<.30)&(f[:,0]<-.60),2,np.where((xc>c['L']-.16)&(f[:,0]>.52),3,np.where(f[:,1]>.50,1,np.where(abs(f[:,2])>.42,0,np.where(f[:,1]>0,1,np.where(f[:,0]<0,2,3))))))
        V={};vp=[];vn=[];vu=[];ix=[]
        for t,q in zip(I,kl):
            for v in t:
                h=(v,q)
                if h not in V:
                    V[h]=len(vp); p=P[v]; vp.append(p); vn.append(N[v]); 
                    u,w={0:((p[0]+.07)/L,1-p[1]/H),1:((p[0]+.07)/L,.5+p[2]/W2),2:(.5+p[2]/W2,1-p[1]/H),3:(.5+p[2]/W2,1-p[1]/H)}[q]; u=np.clip(u,.002,.998); w=np.clip(w,.004,.996); vu.append(((q%2+u)/2,1-(ci+(q//2+w)/2)/2))
                ix.append(V[h])
        vp=np.array(vp); J[k]=dict(L=c['L'],w=c['w'],k=c['kola'],r=c['rk'],rn=c['rn'],s=5.,p=b((vp/5*32767).round().astype('<i2')),n=b((np.array(vn)*127).round().astype('i1')),u=b((np.array(vu)*65535).round().clip(0,65535).astype('<u2')),i=b(np.array(ix,'<u2'))); print(k,len(vp),len(ix)//3)
    Image.fromarray(AT.clip(0,255).astype('u1'),'RGBA').save(out+'auta.webp',quality=86,method=6); Image.fromarray(np.dstack([0*RA,RA,0*RA]).clip(0,255).astype('u1')).resize((R,R),1).save(out+'auta_r.webp',quality=80); json.dump(J,open(out+'auta.json','w'))
main(sys.argv[1] if len(sys.argv)>1 else 'dane/')
