# Ptaki: każde pióro lotki, sterówki i pokrywy malowane osobno w rzucie skrzydła (metry), kadłub z profilu. Wynik: dane/ptaki.webp (atlas 4x4) i dane/ptaki.json (siatki)
# układ: x w prawo, y w górę, dziób ku -z (jak łodzie). Pole 512: kadłub 0-384 x 0-192, ogon 384-512 x 0-192, skrzydło z wierzchu 192-320, od spodu 320-448, złożone w prawym dole? -> osobny pas 448-512
import numpy as np, json, base64, sys
from PIL import Image, ImageDraw, ImageFilter
T=512; S=3; rng=np.random.default_rng(3)
mix=lambda a,b,t:a+(b-a)*t
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def C(*h): return [np.array([int(x[i:i+2],16) for i in (1,3,5)],float) for x in h]
W,K,SZ,BR=C('#f2f0ea','#1b1a1c','#8f99a3','#6b5644')
def szum(w,h,sx,sy):
    a=rng.random((int(h/sy)+2,int(w/sx)+2)); return np.asarray(Image.fromarray((a*255).astype('u1')).resize((w,h),3)).astype(float)/255
# ---- pióro: wielokąt z osią, kolor liczony wzdłuż (0 nasada, 1 koniec) i w poprzek
def pioro(im,p,a,l,w,f,kon=.5,sk=.35,st=14,cien=1):
    """p nasada, a kierunek (rad), l długość, w szerokość, f(t,s)->kolor, kon ostrość końca, sk przesunięcie osi (wąska chorągiewka z przodu)"""
    d=ImageDraw.Draw(im,'RGBA'); ca,sa=np.cos(a),np.sin(a); t=np.linspace(0,1,st+1); pr=np.minimum(1,(t/.10)**.5)*np.where(t>1-kon*.5,np.sqrt(np.maximum(0,1-((t-(1-kon*.5))/(kon*.5))**2)),1)*w
    X=lambda u,v:(p[0]+ca*u-sa*v,p[1]+sa*u+ca*v)
    if cien:
        q=[X(ti*l+1.5*S,-pi*sk-1.2*S) for ti,pi in zip(t,pr)]+[X(ti*l+1.5*S,pi*(1-sk)+2.2*S) for ti,pi in zip(t[::-1],pr[::-1])]
        m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon(q,fill=70); al=np.minimum(np.asarray(m),np.asarray(im.split()[3])); im.paste((20,18,20),(0,0),Image.fromarray(al)); d=ImageDraw.Draw(im,'RGBA')
    for i in range(st):
        for s0,s1,k in ((-sk,0,1.05),(0,(1-sk)*.55,.97),((1-sk)*.55,1-sk,.88)):
            c=np.clip(np.asarray(f((t[i]+t[i+1])/2,(s0+s1)/2),float)*k*(1+.035*((i*7)%3-1)),0,255); d.polygon([X(t[i]*l,pr[i]*s0),X(t[i+1]*l+1,pr[i+1]*s0),X(t[i+1]*l+1,pr[i+1]*s1),X(t[i]*l,pr[i]*s1)],fill=tuple(int(v) for v in c)+(255,))
    c=np.clip(np.asarray(f(.5,0),float)*.72,0,255); d.line([X(0,0),X(l*.96,0)],fill=tuple(int(v) for v in c)+(200,),width=max(1,int(S*.55)))
# ---- skrzydło w rzucie: bark w (0,y0), do tyłu w dół obrazu
def skrzydlo(g,spod):
    """g: L1 ramię, L2 dłoń do nasady końca, ch cięciwa, lot długość najdłuższej lotki; zwraca obraz i zasięg w metrach"""
    WW,HH=T*S,128*S; L=g['roz']; V0,V1=g['v']; sx=WW/L; sy=HH/(V1-V0); k=min(sx,sy)
    # malujemy w skali jednorodnej, potem rozciągamy do pola
    im=Image.new('RGBA',(int(L*k*1.0)+2,int((V1-V0)*k)+2),(0,0,0,0)); M=lambda x,z:(x*k,(z-V0)*k)
    kol=g['kol']; n1,n2=g['nl']; lk,nad=g['lok'],g['nad']; r=lambda part,i,n:(lambda t,s:kol(part,i/max(1,n-1),t,s,spod))
    hp=np.array(M(*nad)); ep=np.array(M(*lk)); bp=np.array(M(0,g.get('bz',0.))); hd=np.array(M(*g['dl'])); wl=g['wl']*k
    # kolejność: z wierzchu lotki dalsze leżą pod bliższymi
    piora=[]
    for i in range(n1): # pierwszorzędowe, i=0 najbardziej zewnętrzna
        t=i/(n1-1); a=np.radians(mix(g['ka'][0],g['ka'][1],t**.85)); l=g['lot']*k*g['dlg'](t); p=mix(hd,hp,t**.9); piora.append((p,a,l,wl*mix(.72,1.05,t),r('P',i,n1),g['kon'],.26))
    for i in range(n2):
        t=i/(n2-1); p=mix(hp,mix(ep,bp,np.clip((t-.45)/.55,0,1)) if t>.45 else ep,min(1,t/.45) if t<=.45 else 1) if t<=.45 else mix(ep,bp,(t-.45)/.55); a=np.radians(mix(g['ka'][1]+4,g['ka'][2],t)); piora.append((p,a,g['sek']*k*mix(1,.92,t),wl*1.22,r('S',i,n2),.75,.38))
    for q in (piora if not spod else piora[::-1]): pioro(im,*q[:5],kon=q[5],sk=q[6])
    # pokrywy: trzy rzędy na ramieniu i dłoni
    for part,dl,sz,n in (('G',.52,1.0,26),('M',.34,.85,30),('L',.22,.7,36),('L',.14,.6,40)):
        for i in range(n):
            t=i/(n-1)
            if t<.42: u=t/.42; p=mix(hd,hp,u); a=mix(g['ka'][0]*.55+g['ka'][1]*.45,g['ka'][1],u); l=g['sek']*dl*mix(.55,1,u)
            else: u=(t-.42)/.58; p=mix(hp,ep,u/.45) if u<.45 else mix(ep,bp,(u-.45)/.55); a=mix(g['ka'][1]+4,g['ka'][2],u); l=g['sek']*dl
            pioro(im,p+rng.normal(0,.4*S,2),np.radians(a+rng.normal(0,2)),l*k,wl*sz*.95,r(part,i,n),kon=.95,sk=.45,st=6)
    d=ImageDraw.Draw(im); kr=[tuple(bp),tuple(ep),tuple(hp),tuple(hd),tuple(mix(hd,np.array(M(L*.72,g['nad'][1]+.3*(g['v'][1]-g['nad'][1])*.2)),.35))]
    for j in range(len(kr)-1):
        for q in np.linspace(0,1,12): c=kol('L',j/3,.5,0,spod)*.97; x,y=mix(np.array(kr[j]),np.array(kr[j+1]),q); rr=g['gr']*k*mix(1,.45,(j+q)/4); d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=tuple(int(v) for v in np.clip(c,0,255))+(255,))
    return im.resize((WW,HH),Image.LANCZOS)
def ogon(g):
    o=g['og']; WW,HH=128*S,192*S; im=Image.new('RGBA',(WW,HH),(0,0,0,0)); k=min(WW/(o['sz']*2.05),HH/(o['l']*1.04)); n=o.get('n',12)
    for i in sorted(range(n),key=lambda i:-abs(i-(n-1)/2)):
        u=(i-(n-1)/2)/((n-1)/2); a=np.pi/2-u*np.radians(o['kat']); l=o['l']*k*o['dlg'](abs(u)); pioro(im,(WW/2+u*o['nas']*k,2),a,l,o['wl']*k,(lambda uu:(lambda t,s:g['kol']('T',abs(uu),t,s,0)))(u),kon=o.get('kon',.6),sk=.5)
    for i in range(14):
        u=rng.uniform(-1,1); pioro(im,(WW/2+u*o['nas']*k*1.3,0),np.pi/2-u*.3,o['l']*k*rng.uniform(.22,.42),o['wl']*k,(lambda t,s:g['kol']('TC',0,t,s,0)),kon=.95,sk=.5,st=6)
    return im,k/S
# ---- zlozone skrzydło: z boku, przód po lewej; barkówki, pokrywy, lotki II i wystające końce I rzędu
def zlozone(g):
    WW,HH=T*S,64*S*2; im=Image.new('RGBA',(WW,HH),(0,0,0,0)); kol=g['kol']; L,H=WW,HH; n1,n2=g['nl']; r=lambda part,i,n:(lambda t,s:kol(part,i/max(1,n-1),t,s,0)); z=g['zl']
    for i in range(6): t=i/5; pioro(im,(L*.40,H*mix(.56,.44,t)),np.radians(mix(3,-1.5,t)),L*(.595-.045*i*z),H*.15,r('P',i,n1),kon=.55,sk=.3)
    for i in range(8): t=i/7; pioro(im,(L*mix(.20,.30,t),H*mix(.80,.34,t)),np.radians(mix(-9,2,t)),L*mix(.40,.44,t),H*.19,r('S',i/1.0,n2),kon=.8,sk=.4)
    for part,x,l,w,n in (('G',.13,.30,.17,10),('M',.08,.22,.15,11),('L',.045,.15,.13,12),('L',.01,.12,.12,12)):
        for i in range(n): t=i/(n-1); pioro(im,(L*(x+.05*np.sin(t*3.1)*0+.02*t),H*mix(.86,.20,t)),np.radians(mix(-13,7,t)),L*l,H*w,r(part,t*25,26),kon=.95,sk=.45,st=7)
    for i in range(16): t=rng.random(); pioro(im,(L*rng.uniform(.03,.26),H*rng.uniform(.10,.30)),np.radians(rng.uniform(2,11)),L*.17,H*.14,r('B',0,2),kon=.95,sk=.5,st=7)
    a=np.asarray(im).copy(); yy,xx=np.mgrid[0:HH,0:WW]; u=xx/WW; gora=.12+.22*sm(.0,.02,u)*0+.30*(1-sm(0,.10,u))+.20*sm(.55,1,u); dol=.93-.38*(1-sm(0,.12,u))-.40*sm(.38,1,u); a[...,3]=np.where((yy/HH<gora-.02)|(yy/HH>dol+.05),0,a[...,3]); return Image.fromarray(a)
def kadlub(g):
    w,h=384,192; u=np.tile(np.linspace(0,1,w),(h,1)); v=np.tile(np.linspace(0,1,h)[:,None],(1,w)) # u: od ogona do końca dzioba (ułamek długości), v: 0 grzbiet, 1 brzuch
    n1,n2=szum(w,h,20,14),szum(w,h,6,6); c=g['cia'](u,v,n1,n2).copy()
    # łuseczki piór okrywowych, większe na tułowiu, na głowie drobne
    for (px,py,a) in ((9,7,.085),(5,4,.05)):
        ry=v*h/py; o=(np.floor(ry)%2)*.5; fx=((1-u)*w/px+o)%1; fy=ry%1; e=np.hypot(fx-.0,(fy-.5)*.9); s=sm(.62,.98,fx+.35*(fy-.5)**2*4*.5); m=sm(g['gl'],g['gl']-.12,u) if px==9 else 1; c*=(1-a*s*m+a*.5*(1-fx)*m)[...,None]
    c*=(1+.07*(n2-.5))[...,None]; return Image.fromarray(np.clip(c,0,255).astype('u1')).convert('RGBA')
# ---- siatki
def splajn(P,n):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1]))+1e-6)]; d/=d[-1]; t=np.linspace(0,1,n); o=[]
    for j in range(P.shape[1]):
        m=np.gradient(P[:,j],d); i=np.clip(np.searchsorted(d,t,side='right')-1,0,len(d)-2); h=d[i+1]-d[i]; s=(t-d[i])/h; o.append((2*s**3-3*s**2+1)*P[i,j]+(s**3-2*s**2+s)*h*m[i]+(-2*s**3+3*s**2)*P[i+1,j]+(s**3-s**2)*h*m[i+1])
    return np.array(o).T,t
def bryla(P,uv,ring=14,n=30):
    """P: [z,y,pół szer, wys w górę, wys w dół]; uv prostokąt (u0,v0,u1,v1) w polu 512; u rośnie od pierwszego do ostatniego przekroju"""
    Q,t=splajn(P,n); V,U,I=[],[],[]
    for i,(z,y,w,hu,hd) in enumerate(Q[:,:5]):
        a,b=Q[max(0,i-1)],Q[min(n-1,i+1)]; dz,dy=b[0]-a[0],b[1]-a[1]; l=np.hypot(dz,dy)+1e-9; uz,uy=dy/l,-dz/l
        for k in range(ring+1):
            th=k/ring*2*np.pi; c=np.cos(th); s=np.sin(th); r=max(0.0004,hu) if c>0 else max(.0004,hd); V.append([s*max(.0004,w),y+uy*c*r,z+uz*c*r]); U.append([mix(uv[0],uv[2],Q[i][5] if Q.shape[1]>5 else t[i]),mix(uv[1],uv[3],1-abs(1-2*k/ring))])
            if i<n-1 and k<ring: q=i*(ring+1)+k; I+=[q,q+ring+1,q+1,q+1,q+ring+1,q+ring+2]
    return np.array(V),np.array(U),np.array(I)
def plat(f,uvf,nu,nv): # płat dwustronny nie jest potrzebny: osobno wierzch i spód
    V,U,I=[],[],[]
    for i in range(nu+1):
        for j in range(nv+1):
            V.append(f(i/nu,j/nv)); U.append(uvf(i/nu,j/nv))
            if i<nu and j<nv: q=i*(nv+1)+j; I+=[q,q+nv+1,q+1,q+1,q+nv+1,q+nv+2]
    return np.array(V,float),np.array(U,float),np.array(I)
def zlep(*L):
    V,U,I=[],[],[]; o=0
    for v,u,i in L: V.append(v); U.append(u); I.append(np.asarray(i)+o); o+=len(v)
    return np.concatenate(V),np.concatenate(U),np.concatenate(I)
def kula(x,y,z,r,uv,n=6): return bryla([[z+r,y,.0005,.0005,.0005],[z+r*.7,y,r*.71,r*.71,r*.71],[z,y,r,r,r],[z-r*.7,y,r*.71,r*.71,r*.71],[z-r,y,.0005,.0005,.0005]],uv,8,7) if x==0 else (lambda q:(q[0]+[x,0,0],q[1],q[2]))(kula(0,y,z,r,uv))
PX=lambda x,y:(x/512,y/512)
def patka(g,k): # mała plama koloru na pasie 448-512: k=0 noga, 1 tęczówka, 2 źrenica
    return (386+k*14)/512,(178)/512,(394+k*14)/512,(186)/512

def cialo(g,sit=0):
    L,bw,bh,nl,nr,hr,bl,bb=g['L'],g['bw'],g['bh'],g['nl_'],g['nr'],g['hr'],g['bl'],g['bb']; hk=g.get('hak',0)
    T_=[[.46*L,.10*bh,.16*bw,.14*bh,.14*bh,0],[.34*L,.06*bh,.45*bw,.40*bh,.42*bh,.08],[.18*L,.0,.82*bw,.78*bh,.85*bh,.20],[0,-.04*bh,1*bw,.98*bh,1.02*bh,.33],[-.17*L,-.02*bh,.97*bw,.94*bh,1.0*bh,.44],[-.32*L,.06*bh,.74*bw,.74*bh,.80*bh,.53]]
    if not sit:
        zb=-.40*L; y0=.16*bh; N=[[zb-nl*.25,y0,mix(nr,bw*.6,.35),mix(nr,bh*.6,.3),mix(nr,bh*.6,.3),.60],[zb-nl*.75,y0+g.get('ny',0)*.6,nr,nr,nr,.67]]; hz,hy=zb-nl-hr*.9,y0+g.get('ny',0)
        cz=0; dz,dy=-1.,0.
    else:
        a=np.radians(g['tl']); ca,sa=np.cos(a),np.sin(a); y_=g['noga']+bh*.55
        T_=[[z*ca+y*sa,y*ca-z*sa+y_,w,hu,hd,u] for z,y,w,hu,hd,u in T_]
        hz,hy=g['gl_s']; hy+=y_; e=T_[-1]; n=g['szy']; N=[[z,y+y_,w,w,w,u] for z,y,w,u in n]; dz,dy=-np.cos(g.get('dzt',.06)),-np.sin(g.get('dzt',.06))
    H_=[[hz+hr*.62,hy-hr*.05,hr*.80,hr*.84,hr*.80,.735],[hz,hy,hr*.90,hr,hr*.94,.785],[hz-hr*.62,hy-hr*.03,hr*.66,hr*.76,hr*.72,.835]]
    bz,by=hz-hr*.98,hy-hr*.10; D=[[bz,by,bb*.80,bb,bb*.9,.868],[bz+dz*bl*.35,by+dy*bl*.35,bb*.52,bb*.72,bb*.66,.91],[bz+dz*bl*.75,by+dy*bl*.75+hk*.2,bb*g.get('bsz',.34),bb*.52,bb*.42+hk*.3,.96],[bz+dz*bl*.97,by+dy*bl*.97-hk,bb*.16,bb*.30,bb*.24+hk,.99],[bz+dz*bl,by+dy*bl-hk*1.6,.0006,.0006,.0006,1]]
    B_=bryla(T_+N+H_+D,(1/512,2/512,383/512,190/512),g.get('ring',14),g.get('n',34)); ok=[]
    for q in (-1,1):
        x=q*hr*.74; r=hr*g.get('oko',.20); k1=patka(g,1); k2=patka(g,2); ok+= [kula(x,hy+hr*.20,hz-hr*.34,r,k1)]; v=kula(x+q*r*.42,hy+hr*.20,hz-hr*.34-r*.05,r*.72,k2); ok.append(v)
    return [B_]+ok,(hz,hy)
def skrz_siatki(g):
    Lw=g['nad'][0]; R=g['roz']; v0,v1=g['v']; o=[]; ch=g['sek']+abs(v0)*.6
    for x0,x1,org,nu in ((0,Lw,0,5),(Lw,R,Lw,8)):
        cz=[]
        for sp in (0,1):
            y0=(192+128*sp)/512
            def f(a,b,x0=x0,x1=x1,org=org,sp=sp):
                x=mix(x0,x1,a); z=mix(v0,v1,b); q=np.clip((z-v0*.6)/(ch*1.3),0,1); y=g['kam']*np.sin(np.pi*q**.7)*(1-.55*x/R)+ (.10*(max(0,x-Lw))**2/R if 0 else 0)-.003*sp-.25*g['kam']*q; return [x-org,y,z]
            uv=lambda a,b,x0=x0,x1=x1,y0=y0:(mix(x0,x1,a)/R*(511/512),y0+(1+126*b)/512)
            p=plat(f,uv,nu,6); cz.append((p[0],p[1],p[2] if sp==0 else p[2].reshape(-1,3)[:,::-1].ravel()))
        o.append(zlep(*cz))
    return o
def noga_(x,z,y,l,r,g,zg=0,blona=1,pal=.05):
    k=patka(g,0); p=[[0,y,r*1.5,r*1.5,r*1.5],[zg*.5,y-l*.45,r*.95,r*.95,r*.95],[zg,y-l*.5,r*1.15,r*1.15,r*1.15],[zg*.3,y-l*.97,r*.9,r*.9,r*.9],[-.002,y-l,r*.6,r*.6,r*.6]]
    # noga jest pionowa: budujemy jako rurę
    V,U,I=[],[],[]
    for i,(zz,yy,w,_,_) in enumerate(p):
        for j in range(7): th=j/6*6.2832; V.append([x+np.sin(th)*w,yy,z+zz+np.cos(th)*w]); U.append([mix(k[0],k[2],.5),mix(k[1],k[3],.5)])
        if i<4:
            for j in range(6): q=i*7+j; I+=[q,q+7,q+1,q+1,q+7,q+8]
    n=len(V); f=[(-.42,1),(0,1.12),(.42,1)]
    y1=.003; V.append([x,y1+.006,z]); U.append([k[0]+.006,k[1]+.006])
    pts=[]
    for a,s in f: pts.append([x+np.sin(a)*pal*s,y1,z-np.cos(a)*pal*s])
    if blona:
        for q in pts: V.append(q); U.append([k[0]+.006,k[1]+.006])
        I+=[n,n+1,n+2,n,n+2,n+1,n,n+2,n+3,n,n+3,n+2]
    else:
        for q in pts+[[x,y1,z+pal*.55]]:
            d=np.array(q)-[x,y1,z]; s=np.array([-d[2],0,d[0]])/np.hypot(d[0],d[2])*r*.9; m=len(V); V+= [[x+s[0],y1+.004,z+s[2]],[x-s[0],y1+.004,z-s[2]],q]; U+=[[k[0]+.006,k[1]+.006]]*3; I+=[m,m+1,m+2,m,m+2,m+1]
    return np.array(V,float),np.array(U,float),np.array(I)
def siedzi(g):
    L,bw,bh=g['L'],g['bw'],g['bh']; a=np.radians(g['tl']); ca,sa=np.cos(a),np.sin(a); y_=g['noga']+bh*.55; rot=lambda z,y:(z*ca+y*sa,y*ca-z*sa+y_); cz,_=cialo(g,1)
    zx=np.array([-.34,-.2,0,.2,.36,.48]); wx=np.array([.72,.96,1.,.86,.52,.16]); ex=g.get('wyst',.18)
    for s in (-1,1):
        def f(u,v):
            z=mix(-.30*L,(.46+ex)*L,u); k=np.interp(z/L,zx,wx); kk=max(k,.20*(1-sm(.75,1,u))+.03); th=np.radians(mix(mix(16,8,u),mix(122,96,u),v)); w=bw*kk*1.05+.0035; h=bh*kk*1.03+.003; y=h*np.cos(th)+bh*.10*sm(.5,1,u); zz,yy=rot(z,y); return [s*w*np.sin(th),yy,zz]
        p=plat(f,lambda u,v:((1+510*u)/512,(449+62*v)/512),12,5); cz.append((p[0],p[1],p[2] if s<0 else p[2].reshape(-1,3)[:,::-1].ravel()))
    o=g['og']; k=g['ogk']; hw=64/k*o.get('zl_',.34)
    for d in (0,1):
        def f(u,v): x=(u*2-1)*hw*mix(.7,1,v); zz,yy=rot(.36*L+192/k*v,.04*bh-.002*d-.3*abs(x)); return [x,yy,zz]
        p=plat(f,lambda u,v:((385+126*u)/512,(1+174*v)/512),4,3); cz.append((p[0],p[1],p[2] if d==0 else p[2].reshape(-1,3)[:,::-1].ravel()))
    nz,ny=rot(g.get('nz',.03)*L,-.55*bh)
    for s in (-1,1): cz.append(noga_(s*bw*.42,nz,ny,ny,g['nr_'],g,g.get('zg',.006),g.get('blona',1),g.get('pal',.05)))
    return zlep(*cz)
def leci(g):
    L,bh=g['L'],g['bh']; cz,_=cialo(g,0); o=g['og']; k=g['ogk']; hw=64/k
    for d in (0,1):
        def f(u,v): x=(u*2-1)*hw; return [x,.06*bh-.003*d-.25*x*x/hw-.02*v*L*.2,.34*L+192/k*v]
        p=plat(f,lambda u,v:((385+126*u)/512,(1+174*v)/512),6,3); cz.append((p[0],p[1],p[2] if d==0 else p[2].reshape(-1,3)[:,::-1].ravel()))
    if g.get('nogi_lot'):
        for s in (-1,1): kk=patka(g,0); cz.append(bryla([[.30*L,-.45*bh,g['nr_']*1.3]+[g['nr_']*1.3]*2,[.30*L+g['nogi_lot']*.5,-.40*bh]+[g['nr_']]*3,[.30*L+g['nogi_lot']*.8,-.38*bh]+[g['nr_']]*3,[.30*L+g['nogi_lot'],-.38*bh]+[g['nr_']*.8]*3],kk,6,6)); cz[-1][0][:,0]+=s*g['bw']*.25
    return zlep(*cz)
# ==================== gatunki ====================
def rozm(c,a,b,x,n=0): return c
def mk(*a): return a
w3=lambda m,A,B:(np.asarray(A,float)*(1-m[...,None])+np.asarray(B,float)*m[...,None])
def pole(u,c): return np.ones(u.shape+(3,))*np.asarray(c,float)
def skr_mewa(sz,czb,biel,spp,bp=0):
    def k(p,i,t,s,spod):
        if p=='P':
            if spod: return mix(C(spp)[0],W*.95,.6*(i<.3)) if t<.84 else K*1.5
            if i<.34+czb*.2: return K*1.3 if t>(.80 if not bp else .30+.25*i) and not (bp and t>.94 and i<.3) else (W if not bp else sz)
            return (K*1.3 if t>.88 and not bp else W if t>.9 else sz)
        if p=='S': return W*.97 if t>.90 or spod else sz
        if p in 'GM': return W*.96 if spod else sz*(1.02 if p=='G' else .99)
        if p=='L': return W*.97 if spod or i<.25 and biel else sz
        if p=='B': return sz
        return W
    return k
S1,S2,S3_=C('#a7b0ba','#9aa4ae','#b6bec6')
mp=lambda t:mix(1,.50,t**.8)
def gl_mewa(hood,bil,bil2):
    def c(u,v,n1,n2):
        o=pole(u,W); o=w3(.16*sm(.35,.75,n1)*(v>.55),o,C('#d9d6cc')[0]); o=w3(sm(.30,.12,v+.05*(n1-.5))*sm(.05,.14,u)*sm(.60,.52,u),o,S1)
        if hood: o=w3(sm(.690,.715,u+.02*(n1-.5)+.05*(v-.5))*(u<.868),o,C('#3d241b')[0]); o=w3(np.exp(-((u-.80)/.010)**2)*np.exp(-((v-.40)/.05)**2)*.0+ (np.exp(-((u-.775)/.012)**2)*(abs(v-.44)<.05)),o,W)
        else: o=w3(np.exp(-((u-.745)/.011)**2-((v-.46)/.065)**2)*.9,o,C('#35343a')[0]); o=w3(.35*np.exp(-((u-.80)/.02)**2-((v-.12)/.12)**2),o,C('#8f8e92')[0]); o=w3(.5*np.exp(-((u-.812)/.010)**2-((v-.42)/.05)**2),o,C('#4a484e')[0])
        b=sm(.862,.870,u); o=w3(b,o,C(bil)[0]); o=w3(b*sm(.955,.975,u),o,C(bil2)[0]); return o
    return c
def sm_tail(a,b): return lambda p,*q:None
G={}
mewa=dict(L=.235,bw=.056,bh=.058,nl_=.018,nr=.032,hr=.029,bl=.036,bb=.0075,tl=10,noga=.095,gl_s=(-.118,.088),szy=[(-.098,.040,.040,.60),(-.110,.064,.031,.67)],nr_=.0034,pal=.034,zg=.008,oko=.17,roz=.50,v=(-.075,.165),bz=.0,lok=(.10,.028),nad=(.205,-.032),dl=(.29,-.018),lot=.205,sek=.105,ka=(9,72,94),nl=(10,18),dlg=mp,kon=.75,wl=.0165,gr=.010,kam=.020,zl=1.,gl=.62,og=dict(l=.115,sz=.075,nas=.018,kat=20,dlg=lambda u:1-.03*u,wl=.024,kon=.35),n=34,wyst=.24)
G['smieszka']=dict(mewa,cia=gl_mewa(0,'#a5332a','#3a1512'),kol=skr_mewa(S1,0,1,'#85888e'),no='#a33a2e',te='#1b1512')
G['smieszka_l']=dict(G['smieszka'],cia=gl_mewa(1,'#7e1f1a','#4a1210'),no='#8e2a22')
def gl_bial(u,v,n1,n2): o=gl_mewa(0,'#e0a51f','#e9b93a')(u,v,n1,n2); o=w3(((u>.72)&(u<.86)).astype(float),o,W); o=w3(.30*sm(.55,.8,n2)*((u>.60)&(u<.85)&(v<.5)),o,C('#a79f92')[0]); return w3(np.exp(-((u-.955)/.010)**2)*(v>.62),o,C('#c43a22')[0])
G['bialoglowa']=dict(mewa,L=.36,bw=.086,bh=.090,nl_=.035,nr=.048,hr=.045,bl=.058,bb=.0125,hak=.0035,noga=.130,gl_s=(-.185,.155),szy=[(-.150,.070,.062,.60),(-.172,.112,.046,.67)],nr_=.0052,pal=.052,roz=.70,v=(-.10,.235),lok=(.15,.040),nad=(.30,-.045),dl=(.42,-.025),lot=.275,sek=.160,wl=.0235,gr=.015,kam=.030,og=dict(mewa['og'],l=.17,sz=.11,nas=.028,wl=.036),cia=gl_bial,kol=skr_mewa(S2,1,0,'#a9acb0',1),no='#c79a86',te='#d8b23c')
def gl_ryb(u,v,n1,n2): o=pole(u,C('#eceae6')[0]); o=w3(sm(.34,.16,v)*sm(.05,.14,u)*sm(.62,.54,u),o,S3_); o=w3((v<.47+.10*sm(.80,.72,u))*sm(.655,.67,u)*(u<.868),o,K); b=sm(.862,.870,u); o=w3(b,o,C('#cf3a1e')[0]); return w3(b*sm(.962,.975,u),o,K)
def kol_ryb(p,i,t,s,spod):
    if p=='P': return mix(W*.98 if spod else S3_,C('#4d5158')[0],(.75 if s<-.1 or t>.88 else .12)*(i<.55))
    if p=='T': return W if i<.8 or s>0 else C('#6b6f76')[0]
    return W*.98 if spod or p in('TC',) else S3_
G['rybitwa']=dict(mewa,L=.19,bw=.040,bh=.042,nl_=.016,nr=.026,hr=.0245,bl=.040,bb=.0060,tl=6,noga=.030,gl_s=(-.100,.050),szy=[(-.080,.022,.030,.60),(-.092,.036,.026,.67)],nr_=.0024,pal=.018,roz=.42,v=(-.060,.125),lok=(.07,.022),nad=(.145,-.028),dl=(.215,-.018),lot=.205,sek=.070,wl=.0130,gr=.0075,kam=.014,og=dict(l=.175,sz=.060,nas=.012,kat=17,dlg=lambda u:.50+.50*u**2.2,wl=.014,kon=.9,zl_=.5),cia=gl_ryb,kol=kol_ryb,no='#c23a20',te='#1b1512',wyst=.42)
BZ,CZ=C('#5d4f38','#17191b')
def kol_kor(mlo):
    def k(p,i,t,s,spod):
        if p in('GMLB'): return CZ*1.1 if t>.84 else (BZ if not mlo else C('#6b5a45')[0])*(.8 if spod else 1)
        return C('#22262a')[0] if s<.1 else CZ
    return k
def gl_kor(mlo):
    def c(u,v,n1,n2): o=pole(u,C('#14201f')[0] if not mlo else C('#3a3128')[0]); o=w3(.5*sm(.3,.7,n1),o,C('#101416')[0] if not mlo else C('#4c4034')[0]); o=w3(sm(.28,.1,v)*sm(.06,.14,u)*sm(.55,.48,u),o,BZ); o=o if not mlo else w3(sm(.45,.7,v+.1*(n1-.5))*(u<.72),o,C('#b9ab96')[0]); o=w3((v>.52)*sm(.79,.80,u)*(u<.868),o,C('#e6e2d6')[0]); o=w3((v>.40)*sm(.825,.835,u)*(u<.875),o,C('#d89a2a')[0]); b=sm(.866,.873,u); o=w3(b,o,C('#a59f90')[0]); return w3(b*(v<.35),o,C('#4b4740')[0])
    return c
korm=dict(L=.43,bw=.098,bh=.092,nl_=.20,nr=.030,hr=.036,bl=.072,bb=.0105,hak=.007,ny=.03,tl=58,noga=.070,gl_s=(-.150,.455),szy=[(-.165,.240,.058,.58),(-.175,.315,.036,.63),(-.125,.390,.030,.68)],dzt=-.10,nr_=.0085,pal=.075,zg=.004,nz=.10,oko=.16,roz=.70,v=(-.12,.26),bz=.0,lok=(.16,.050),nad=(.305,-.050),dl=(.41,-.030),lot=.285,sek=.175,ka=(12,76,96),nl=(10,18),dlg=lambda t:mix(.93,1,min(1,t*4)) if t<.25 else mix(1,.60,(t-.25)/.75),kon=.8,wl=.030,gr=.017,kam=.032,zl=.7,gl=.58,og=dict(l=.19,sz=.085,nas=.030,kat=20,dlg=lambda u:1-.35*u*u,wl=.032,kon=.7,zl_=.55),n=40,wyst=-.02)
G['kormoran']=dict(korm,cia=gl_kor(0),kol=kol_kor(0),no='#1c1c1c',te='#1f8f74')
G['kormoran_m']=dict(korm,cia=gl_kor(1),kol=kol_kor(1),no='#1c1c1c',te='#4a6a5a')
def kol_ost(p,i,t,s,spod):
    if p=='S': return W if t<.78 else K*1.3
    if p=='G': return W*.98 if i>.38 else K*1.3
    if p=='P': return W*.96 if .18<i and .25<t<.55+.2*i and s>-.1 else K*1.4
    if p=='T': return W if t<.62 else K*1.2
    if p=='TC': return W
    return W*.93 if spod else K*1.3
def gl_ost(u,v,n1,n2): o=pole(u,K*1.25); o=w3(sm(.56,.60,v+.03*(n1-.5))*sm(.545,.50,u+.02*(n1-.5)),o,W); o=w3((u<.10)*1.,o,W); b=sm(.862,.868,u); return w3(b,o,C('#e2561f')[0])
G['ostrygojad']=dict(mewa,L=.27,bw=.062,bh=.064,nl_=.020,nr=.031,hr=.029,bl=.080,bb=.0080,bsz=.20,tl=8,noga=.105,gl_s=(-.140,.090),szy=[(-.115,.040,.044,.60),(-.130,.066,.032,.67)],nr_=.0042,pal=.034,blona=0,roz=.42,v=(-.085,.165),lok=(.095,.030),nad=(.185,-.035),dl=(.255,-.020),lot=.165,sek=.110,wl=.0175,cia=gl_ost,kol=kol_ost,no='#d98b86',te='#c5301c',wyst=.10)
SC,CL=C('#9aa5af','#39424d')
def kol_cz(p,i,t,s,spod):
    if p in 'PS': return CL*(1.25 if s<0 else 1)
    if p=='L' and i<.45 and not spod: return W*.9
    if p=='B': return mix(SC,C('#c5ccd2')[0],.7*(t>.4))
    return SC*(.86 if spod else 1)
def gl_cz(u,v,n1,n2): o=pole(u,SC); o=w3(sm(.45,.62,v)*(u<.56),o,C('#d5d8da')[0]); o=w3(sm(.545,.58,u)*(u<.868),o,C('#e3e4e2')[0]); o=w3((v>.80)*sm(.50,.56,u)*(u<.72)*(n2>.42),o,C('#2b3138')[0]); o=w3((v<.30)*(v>.06)*sm(.745,.755,u)*(u<.835),o,C('#15181c')[0]); b=sm(.862,.870,u); o=w3(b,o,C('#d9a340')[0]); return w3(b*(v<.3)*.6,o,C('#8a7340')[0])
czap=dict(L=.42,bw=.082,bh=.098,nl_=.10,nr=.034,hr=.034,bl=.118,bb=.0125,bsz=.26,ny=.03,tl=38,noga=.42,gl_s=(-.235,.415),szy=[(-.215,.150,.050,.58),(-.285,.205,.028,.61),(-.225,.280,.023,.65),(-.195,.350,.023,.70)],dzt=.10,nr_=.0068,pal=.085,blona=0,zg=.012,nz=.05,oko=.15,roz=.92,v=(-.13,.36),bz=.0,lok=(.23,.085),nad=(.41,-.060),dl=(.53,-.030),lot=.37,sek=.255,ka=(17,78,95),nl=(10,20),dlg=lambda t:mix(.90,1,min(1,t*3.5)) if t<.28 else mix(1,.72,(t-.28)/.72),kon=.9,wl=.038,gr=.020,kam=.060,zl=.35,gl=.55,og=dict(l=.17,sz=.10,nas=.035,kat=16,dlg=lambda u:1-.08*u,wl=.040,kon=.5,zl_=.5),n=40,wyst=.02,nogi_lot=.36)
G['czapla']=dict(czap,cia=gl_cz,kol=kol_cz,no='#8c7c50',te='#e3c13c')
def gl_boc(u,v,n1,n2): o=pole(u,C('#171c1c')[0]); o=w3(.5*n1,o,C('#22302c')[0]); o=w3(sm(.50,.56,v)*(u<.50)*(u>.05),o,W*.96); b=sm(.858,.866,u); return w3(b,o,C('#c23320')[0])
G['bocian']=dict(czap,L=.46,bw=.095,bh=.10,nl_=.24,nr=.034,hr=.038,bl=.17,bb=.0140,ny=.0,roz=1.0,cia=gl_boc,kol=lambda p,i,t,s,spod:(C('#1a2322')[0]*(1.2 if s<0 else .9) if not(spod and p in 'ML' and i>.72) else W*.93),no='#c0392b',te='#3a1c14',nogi_lot=.42)
GR,GK=C('#8f8c86','#7c6a50')
def kol_krz(p,i,t,s,spod):
    if spod: return C('#dedbd2')[0] if p in 'GMLB' else C('#b3aca0')[0]
    if p=='S' and i<.72: return W if t>.93 else K*1.2 if t>.86 else C('#2d49a0')[0]*(1.1 if s<0 else .85) if t>.30 else GK
    if p=='G' and i>.4: return K*1.2 if t>.88 else W if t>.70 else C('#8b8377')[0]
    if p=='P': return C('#6f6558')[0]
    if p in('T','TC'): return C('#cfc8ba')[0]
    return C('#8b8377')[0]*(1.0 if t<.8 else 1.18)
def gl_krz(f):
    def c(u,v,n1,n2):
        if f: o=pole(u,C('#94795a')[0]); pl=((n2>.50)&(n1>.30)); o=w3(pl*.75,o,C('#3f3022')[0]); o=w3(sm(.72,.74,u)*.4*(v>.3),o,C('#c9ab80')[0]); o=w3(np.exp(-((v-.40)/.035)**2)*((u>.74)&(u<.868)),o,C('#33261c')[0]); b=sm(.862,.870,u); o=w3(b,o,C('#b57a35')[0]); return w3(b*(abs(v-.25)<.18),o,C('#4b3a28')[0])
        o=pole(u,C('#a9a69f')[0]); o=w3(.35*sm(.4,.6,n2),o,C('#8c8880')[0]); o=w3(sm(.30,.12,v)*(u<.5),o,C('#6e5d4c')[0]); o=w3((u<.12)*1.,o,K*1.2); o=w3(sm(.47,.50,u+.03*(n1-.5)),o,C('#5d3423')[0]); o=w3(sm(.630,.637,u),o,W); o=w3(sm(.652,.660,u),o,C('#1d5a3c')[0]*1.); o=w3(sm(.652,.660,u)*sm(.35,.65,n1)*.5,o,C('#2a7a58')[0]); b=sm(.862,.870,u); o=w3(b,o,C('#c4b23a')[0]); return w3(b*(u>.985),o,K)
    return c
kacz=dict(L=.33,bw=.088,bh=.080,nl_=.075,nr=.032,hr=.036,bl=.052,bb=.0110,bsz=.95,ny=.02,tl=4,noga=.045,gl_s=(-.185,.120),szy=[(-.165,.045,.055,.58),(-.178,.085,.034,.66)],dzt=.14,nr_=.0052,pal=.050,zg=.004,nz=.10,oko=.14,roz=.45,v=(-.09,.165),lok=(.105,.035),nad=(.20,-.035),dl=(.275,-.022),lot=.175,sek=.105,ka=(13,72,94),nl=(10,16),dlg=mp,kon=.75,wl=.0185,gr=.012,kam=.022,zl=.9,gl=.60,og=dict(l=.085,sz=.055,nas=.022,kat=24,dlg=lambda u:1-.25*u*u,wl=.022,kon=.9,zl_=.55),n=38,wyst=-.10,bok=1)
G['kaczor']=dict(kacz,cia=gl_krz(0),kol=kol_krz,no='#d9762a',te='#2a1a12'); G['kaczka']=dict(kacz,cia=gl_krz(1),kol=kol_krz,no='#cf7a34',te='#2a1a12')
BB,BJ=C('#5a4532','#a58c68')
def kol_bie(p,i,t,s,spod):
    if p=='T' or p=='TC' and t>.3: return W*.97
    if p=='TC': return BB
    if p in 'PS': return C('#33281f')[0]*(1.2 if s<0 else 1)
    return mix(BB*(.8 if spod else 1),BJ,.75*sm(.72,1,t)*(0 if spod else 1))
def gl_bie(u,v,n1,n2): o=pole(u,BB); o=w3(.55*sm(.45,.7,n2),o,BJ); o=w3(sm(.52,.70,u),o,C('#b89f78')[0]); o=w3(sm(.52,.70,u)*.4*sm(.5,.7,n2),o,C('#8a7150')[0]); b=sm(.855,.866,u); return w3(b,o,C('#e0b030')[0])
G['bielik']=dict(L=.62,bw=.145,bh=.140,nl_=.07,nr=.075,hr=.062,bl=.070,bb=.030,hak=.016,bsz=.40,ny=.0,tl=50,noga=.12,gl_s=(-.235,.415),szy=[(-.240,.250,.105,.58),(-.235,.335,.078,.67)],dzt=.25,nr_=.016,pal=.10,blona=0,zg=.01,nz=.02,oko=.15,roz=1.16,v=(-.17,.50),bz=.0,lok=(.26,.090),nad=(.50,-.070),dl=(.66,-.045),lot=.50,sek=.36,ka=(6,74,94),nl=(10,20),dlg=lambda t:mix(.80,1,min(1,t*3.3)) if t<.3 else mix(1,.72,(t-.3)/.7),kon=.8,wl=.052,gr=.028,kam=.060,zl=.35,gl=.55,og=dict(l=.28,sz=.21,nas=.06,kat=34,dlg=lambda u:1-.28*u*u,wl=.070,kon=.5,zl_=.42),n=40,wyst=.04,cia=gl_bie,kol=kol_bie,no='#dba72e',te='#e0c050')
NB_,NC,NR=C('#1f7f9a','#35c4e0','#d5762b')
def gl_zim(u,v,n1,n2): o=pole(u,NR); o=w3(sm(.50,.42,v)*(u<.70),o,NC); o=w3(sm(.48,.42,v)*(u>=.70)*(u<.866),o,NB_); o=w3((v<.42)*(u>.66)*(u<.866)*(n2>.60),o,C('#8fe3ee')[0]); o=w3(np.exp(-((u-.715)/.020)**2-((v-.55)/.10)**2)*1.,o,W); o=w3((v>.84)*((u>.72)&(u<.86)),o,W); b=sm(.858,.866,u); o=w3(b,o,K*1.2); return o
G['zimorodek']=dict(L=.088,bw=.025,bh=.026,nl_=.003,nr=.022,hr=.0205,bl=.040,bb=.0050,bsz=.40,tl=52,noga=.012,gl_s=(-.030,.056),szy=[(-.030,.030,.0245,.60),(-.032,.042,.0220,.67)],dzt=.05,nr_=.0020,pal=.012,blona=0,zg=.001,oko=.20,roz=.125,v=(-.022,.052),bz=.0,lok=(.030,.008),nad=(.055,-.009),dl=(.075,-.006),lot=.050,sek=.036,ka=(14,74,95),nl=(10,12),dlg=lambda t:mix(1,.66,t),kon=.9,wl=.0068,gr=.0036,kam=.006,zl=.6,gl=.60,og=dict(l=.036,sz=.020,nas=.007,kat=16,dlg=lambda u:1-.1*u,wl=.008,kon=.8,zl_=.5),n=30,ring=12,wyst=-.04,cia=gl_zim,kol=lambda p,i,t,s,spod:(NR*.95 if spod and p in 'GML' else C('#46535e')[0] if p in 'PS' and (s>.1 or spod) else C('#1d5f8c')[0] if p=='T' else NC if p in('TC','B') else mix(NB_,C('#7fdbe8')[0],.9*(t>.75)*(p in 'ML'))),no='#c8502a',te='#14100e')
def gl_pli(u,v,n1,n2): o=pole(u,C('#ece9e3')[0]); o=w3(sm(.48,.40,v)*(u<.70),o,C('#858b91')[0]); o=w3((v<.38)*((u>.64)&(u<.80)),o,K*1.2); o=w3((v>.58)*((u>.54)&(u<.66)),o,K*1.2); o=w3((v<.32)*((u>=.80)&(u<.868)),o,W); b=sm(.862,.870,u); return w3(b,o,K*1.3)
G['pliszka']=dict(L=.085,bw=.0185,bh=.0190,nl_=.006,nr=.0135,hr=.0125,bl=.0135,bb=.0024,tl=8,noga=.027,gl_s=(-.046,.022),szy=[(-.037,.011,.0150,.60),(-.042,.017,.0130,.67)],nr_=.0011,pal=.014,blona=0,zg=.003,oko=.19,roz=.135,v=(-.022,.050),bz=.0,lok=(.030,.008),nad=(.056,-.009),dl=(.078,-.006),lot=.057,sek=.034,ka=(14,73,94),nl=(9,12),dlg=lambda t:mix(1,.62,t),kon=.9,wl=.0066,gr=.0030,kam=.005,zl=.6,gl=.60,og=dict(l=.090,sz=.020,nas=.0045,kat=8,dlg=lambda u:1-.04*u,wl=.0072,kon=.7,zl_=.55),n=28,ring=12,wyst=-.02,cia=gl_pli,kol=lambda p,i,t,s,spod:(W*.9 if spod and p in 'GMLB' else (W if i>.8 else K*1.2) if p in('T','TC') else W if p in 'GM' and t>.72 else C('#5a5d61')[0] if p in 'PSGM' else C('#858b91')[0]),no='#1c1a1a',te='#120f0e')
def gl_bro(u,v,n1,n2): o=pole(u,W*.97); br=C('#7d6d58')[0]; o=w3(sm(.50,.42,v),o,br); o=w3(sm(.50,.42,v)*.5*(n2>.60),o,C('#55493a')[0]); o=w3((v>=.42)*(v<.78)*((u>.50)&(u<.66))*.8,o,C('#a0937f')[0]); o=w3(np.exp(-((v-.30)/.035)**2)*((u>.74)&(u<.866)),o,W*.95); o=w3(np.exp(-((v-.42)/.03)**2)*((u>.72)&(u<.866)),o,C('#4b4034')[0]); b=sm(.862,.870,u); return w3(b,o,C('#6f6552')[0])
G['brodziec']=dict(L=.112,bw=.0255,bh=.0265,nl_=.010,nr=.0165,hr=.0150,bl=.0255,bb=.0026,bsz=.5,tl=6,noga=.040,gl_s=(-.060,.034),szy=[(-.049,.016,.0200,.60),(-.056,.025,.0155,.67)],nr_=.0014,pal=.017,blona=0,zg=.005,oko=.17,roz=.175,v=(-.030,.068),bz=.0,lok=(.039,.011),nad=(.074,-.013),dl=(.104,-.008),lot=.072,sek=.044,ka=(12,73,94),nl=(10,14),dlg=mp,kon=.8,wl=.0080,gr=.0040,kam=.007,zl=.7,gl=.60,og=dict(l=.055,sz=.024,nas=.008,kat=16,dlg=lambda u:1-.22*u,wl=.0105,kon=.7,zl_=.6),n=28,ring=12,wyst=.02,cia=gl_bro,kol=lambda p,i,t,s,spod:(W*.93 if spod and p in 'GMLB' else W if p=='S' and t<.45 or p=='G' and t>.80 or p=='P' and i>.35 and t<.35 else (W if (int(t*9)%2 and i>.5) else C('#7d6d58')[0]) if p in('T','TC') else C('#5f5343')[0] if p in 'PS' else C('#7d6d58')[0]*(1-.25*(int(t*7)%3==0))),no='#8f8f70',te='#1d1712')

if __name__=='__main__':
    kto=sys.argv[1:] or list(G); NAZ=list(G); atl=Image.new('RGBA',(2048,2048),(0,0,0,0)); J={}
    for n,(naz,g) in enumerate(G.items()):
        P_=Image.new('RGBA',(T,T),(0,0,0,0)); P_.paste(kadlub(g),(0,0)); o,k=ogon(g); g['ogk']=k; P_.paste(o.resize((128,192),Image.LANCZOS),(384,0))
        P_.paste(skrzydlo(g,0),(0,192)) if 0 else None
        for sp in (0,1):
            w=skrzydlo(g,sp).resize((T,128),Image.LANCZOS); P_.paste(w,(0,192+128*sp))
        z=zlozone(g).resize((T,64),Image.LANCZOS); P_.paste(z,(0,448)); d=ImageDraw.Draw(P_)
        for i,c in enumerate((C(g['no'])[0],C(g['te'])[0],K*.5)): d.rectangle([386+i*14-2,176,394+i*14+2,189],fill=tuple(int(v) for v in np.clip(c,0,255))+(255,))
        # kolor pod przezroczystością
        a=np.asarray(P_).astype(float); al=a[...,3:]/255; B=Image.fromarray((a[...,:3]*al).astype('u1')).filter(ImageFilter.GaussianBlur(5)); m=np.asarray(Image.fromarray((al[...,0]*255).astype('u1')).filter(ImageFilter.GaussianBlur(5))).astype(float)[...,None]/255; f=np.asarray(B).astype(float)/np.maximum(m,.02); a[...,:3]=np.where(al>.6,a[...,:3],np.where(m>.03,f,110)); atl.paste(Image.fromarray(a.clip(0,255).astype('u1')),(n%4*T,n//4*T))
        M_={'b':leci(g),'s':siedzi(g)}; w1,w2=skrz_siatki(g); M_['w1']=w1; M_['w2']=w2; r={}
        for key,(v,u,i) in M_.items():
            uu=np.stack([(u[:,0]+n%4)/4,1-(u[:,1]+n//4)/4],1); sk=float(np.abs(v).max()); r[key]=dict(s=round(sk,5),p=base64.b64encode((v/sk*32767).round().astype('<i2').tobytes()).decode(),u=base64.b64encode((uu*65535).round().clip(0,65535).astype('<u2').tobytes()).decode(),i=base64.b64encode(np.asarray(i).astype('<u2').tobytes()).decode())
        r['L']=g['nad'][0]; r['a']=[round(g['bw']*.62,4),round(g['bh']*.42,4),round(-.16*g['L'],4)]; r['n']=sum(len(x[2])//3 for x in M_.values()); J[naz]=r
    atl.save('dane/ptaki.webp',quality=84,alpha_quality=90,method=6); json.dump(J,open('dane/ptaki.json','w')); atl.save('/tmp/ptaki.png'); print({k:v['n'] for k,v in J.items()})
