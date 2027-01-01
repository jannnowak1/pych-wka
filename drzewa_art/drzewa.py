# Gałązki i kora do drzew, malowane od zera. Wynik: dane/drzewa.webp (liście), dane/drzewa_z.webp (zima), dane/drzewa_p.webp (pąki)
# Układ 1024x1024: 2x3 pola po 384x341 (gałązka rośnie od dołu pola), po prawej 4 paski kory po 64 px.
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
S=3; CW,CH=384,341
rng=np.random.default_rng(7)
def lisc(d,x,y,a,l,kind,c):
    ca,sa=np.cos(a),np.sin(a)
    if kind==0:   # dąb: falisty brzeg
        t=np.linspace(0,1,13); w=.30*np.sin(np.pi*t**.75)*(1+.28*np.sin(t*np.pi*7))
    elif kind==1: # lipa, klon: szeroki, zaostrzony
        t=np.linspace(0,1,11); w=.46*np.sin(np.pi*t**.62)*(1+.16*np.sin(t*np.pi*5))
    elif kind==2: # brzoza, topola: mały trójkątny
        t=np.linspace(0,1,9); w=.42*np.where(t<.3,t/.3,(1-t)/.7)**.9
    elif kind==3: # wierzba: wąski
        t=np.linspace(0,1,9); w=.105*np.sin(np.pi*t**.8)
    else:         # grab, olcha: owalny
        t=np.linspace(0,1,10); w=.33*np.sin(np.pi*t**.8)
    px=np.r_[t,t[::-1]]*l; py=np.r_[w,-w[::-1]]*l
    q=[(x+ca*u-sa*v,y+sa*u+ca*v) for u,v in zip(px,py)]
    d.polygon(q,fill=tuple(int(v) for v in c)+(255,))
    n=len(t); h=[(x+ca*u-sa*v,y+sa*u+ca*v) for u,v in zip(np.r_[t,t[::-1]]*l,np.r_[w,0*w]*l)]
    d.polygon(h,fill=tuple(int(v*.88) for v in c)+(255,))
    d.line([(x,y),(x+ca*l*.93,y+sa*l*.93)],fill=tuple(int(v*.72) for v in c)+(255,),width=2)
def galaz(kind,tryb):
    W,H=CW*S,CH*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); L=[]; T=[]
    def go(x,y,a,l,w,n):
        k=10; pts=[(x,y)]; an=a
        opad={3:.055,2:.03}.get(kind,0)
        for i in range(k):
            an+=rng.normal(0,.05); 
            if n<2 and opad: an+=opad*np.sign(np.cos(an) or 1)*(1 if np.sin(an)<.9 else 0)
            x+=np.cos(an)*l/k; y+=np.sin(an)*l/k; pts.append((x,y))
        T.append((pts,w,n))
        if n:
            m={2:6,1:5}[n]
            for i in range(m):
                t=.22+.74*(i+rng.random()*.5)/m; p=pts[int(t*k)]; go(*p,an+(1 if i%2 else -1)*rng.uniform(.45,.95),l*rng.uniform(.42,.62)*(1.15-t*.45),w*.55,n-1)
        if n<2: L.append((pts,n))
    if kind!=4: go(W/2,H*.985,-np.pi/2+rng.normal(0,.03),H*.70,11,2)
    else: go(W/2,H*.985,-np.pi/2,H*.66,14,2)
    drew=lambda jas:[d.line(p,fill=tuple(int(v*jas) for v in ((228,218,206) if tryb else (120,100,80)))+(255,),width=max(2,int(w*(1.15 if tryb else 1))),joint='curve') for p,w,n in T]
    if kind==4: # sosna: pęczki igieł
        drew(.8); Q=[]
        for p,n in L:
            for i in range(3,11,2): Q.append(p[min(i,10)])
            Q.append(p[-1]); 
        rng.shuffle(Q)
        for j,(x,y) in enumerate(Q):
            b=.55+.5*j/len(Q)
            for i in range(46):
                a=rng.uniform(0,2*np.pi); l=rng.uniform(.6,1)*58; v=b*rng.uniform(.85,1.12)
                d.line([(x,y),(x+np.cos(a)*l,y+np.sin(a)*l*.9-6)],fill=(int(158*v),int(178*v),int(136*v),255),width=3)
        return im
    if tryb==1: drew(1); return im
    sz={0:78,1:80,2:46,3:84,5:66}[kind]; dens={0:2.1,1:1.9,2:3.6,3:3.4,5:2.6}[kind]; A=[]
    drew(.9)
    if tryb==2: sz*=.34; dens*=.8
    for p,n in L:
        m=int(10*dens*(1 if n==0 else .8))
        for i in range(m):
            t=rng.uniform(.15,1)*10; k=min(9,int(t)); x=p[k][0]+(p[k+1][0]-p[k][0])*(t-k); y=p[k][1]+(p[k+1][1]-p[k][1])*(t-k)
            a=np.arctan2(p[k+1][1]-p[k][1],p[k+1][0]-p[k][0])+(1 if i%2 else -1)*rng.uniform(.35,1.1)
            if kind in(1,2,3): a=a*.72+np.pi/2*.28 if np.cos(a)>0 else a*.72+(np.pi/2 if a>0 else -3*np.pi/2)*.28
            A.append((x,y,a,sz*rng.uniform(.65,1.15)))
    rng.shuffle(A); N=len(A)
    for j,(x,y,a,l) in enumerate(A):
        b=(.60+.48*j/N)*rng.uniform(.9,1.1); hue=rng.normal(0,1)
        c=np.clip(np.array([214+9*hue,210+2*hue,180-9*hue])*b,0,255); lisc(d,x,y,a,l,kind,c)
    return im
def szum(w,h,sx,sy):
    a=rng.random((int(h/sy)+2,int(w/sx)+2)); return np.asarray(Image.fromarray((a*255).astype('uint8')).resize((w,h),3)).astype(float)/255
def kora():
    w,h=64,1024; o=[]
    # 0 dąb, topola: głębokie bruzdy
    f=szum(w,h,5,46)*.6+szum(w,h,3,20)*.4; z=np.clip((f-.42)*4,0,1); n=szum(w,h,1.5,3)
    o.append(np.stack([(62+70*z)*(.8+.4*n),(54+62*z)*(.8+.4*n),(44+52*z)*(.8+.4*n)],-1))
    # 1 grab, olcha: gładsza, szara
    f=szum(w,h,9,60); n=szum(w,h,2,2); g=np.stack([(104+40*f)*(.85+.3*n),(99+38*f)*(.85+.3*n),(88+34*f)*(.85+.3*n)],-1); o.append(g)
    # 2 brzoza: biała z czarnymi kreskami
    n=szum(w,h,2,2); g=np.stack([222-34*n,218-34*n,208-34*n],-1); im=Image.fromarray(g.astype('uint8')); d=ImageDraw.Draw(im)
    for i in range(190):
        y=rng.integers(0,h); x=rng.integers(-10,w); l=rng.integers(5,26); d.line([(x,y),(x+l,y)],fill=(74,66,60) if rng.random()<.6 else (150,138,124),width=int(rng.integers(1,4)))
    for i in range(16):
        y=rng.integers(0,h); x=rng.integers(0,w); d.polygon([(x,y-rng.integers(10,26)),(x+rng.integers(8,16),y),(x,y+8),(x-rng.integers(8,16),y)],fill=(48,42,38))
    o.append(np.asarray(im).astype(float))
    # 3 sosna: u dołu szara tafla, wyżej pomarańczowa łuska (v rośnie ku górze)
    f=szum(w,h,7,22); z=np.clip((f-.40)*5,0,1); n=szum(w,h,2,3); t=np.linspace(1,0,h)[:,None]; k=np.clip((t-.35)*3,0,1)
    a=np.stack([(70+60*z),(56+46*z),(46+36*z)],-1); b=np.stack([(150+50*z),(88+38*z),(50+26*z)],-1); o.append((a*(1-k[...,None])+b*k[...,None])*(.82+.36*n)[...,None])
    return np.concatenate(o,1).clip(0,255).astype('uint8')
def rozlej(im): # kolor pod przezroczystością, żeby nie było ciemnych obwódek
    a=np.asarray(im).astype(float); rgb=a[...,:3].copy(); al=a[...,3:]/255; B=Image.fromarray((rgb*al).astype('uint8')); M=Image.fromarray((al[...,0]*255).astype('uint8'))
    out=rgb*al; w=al.copy()
    for r in (3,8,24,70):
        b=np.asarray(B.filter(ImageFilter.GaussianBlur(r))).astype(float); m=np.asarray(M.filter(ImageFilter.GaussianBlur(r))).astype(float)[...,None]/255; k=(w<.5)&(m>.012); q=b/np.maximum(m,1e-3); out=np.where(k,q,out); w=np.where(k,1,w)
    out=np.where(al>.5,rgb,out); return Image.fromarray(np.concatenate([out.clip(0,255),a[...,3:]],-1).astype('uint8'))
K=kora(); st=rng.bit_generator.state
for tryb,nazwa in ((0,'drzewa'),(1,'drzewa_z'),(2,'drzewa_p')):
    A=Image.new('RGBA',(1024,1024),(0,0,0,0))
    for k in range(6):
        rng=np.random.default_rng(100+k); g=galaz(k,tryb).resize((CW,CH),Image.LANCZOS); m=Image.new('L',(CW,CH),0); m.paste(255,(3,3,CW-3,CH)); g.putalpha(Image.fromarray(np.minimum(np.asarray(g)[...,3],np.asarray(m)))); A.paste(g,(k%2*CW,k//2*CH))
    A=rozlej(A); A.paste(Image.fromarray(K),(768,0)); A.save(f'dane/{nazwa}.webp',quality=82,alpha_quality=88,method=6)
    x=np.asarray(A).astype(float)
    print(nazwa,[(x[k//2*CH:(k//2+1)*CH,k%2*CW:(k%2+1)*CW,3]>110).mean().round(2) for k in range(6)])
    b=Image.new('RGB',(1024,1024),(90,120,170)); b.paste(A,(0,0),A); b.save(f'/tmp/{nazwa}.png')
