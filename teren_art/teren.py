"""Podłoże z bliska: trawa z opadłymi liśćmi, piasek z ziarnem i drobnymi kamykami. Płytka 2,4 m, bez szwów.
   python teren_art/teren.py -> dane/teren.webp (RGB trawa, A piasek, oba jako mnożnik wokół 0,5)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N=1024; SS=2; M=N*SS; r=np.random.default_rng(5); PX=M/2.4
im=Image.new('RGB',(M,M),(58,50,36)); d=ImageDraw.Draw(im)
def owin(f,x,y,z):
    for a in (-M,0,M):
        for b in (-M,0,M):
            if -z<x+a<M+z and -z<y+b<M+z: f(x+a,y+b)
for i in range(5200): # martwa trawa i ziemia pod spodem
    x,y=r.uniform(0,M,2); a=r.uniform(0,6.28); L=r.uniform(.02,.06)*PX; c=r.integers(70,120); k=(int(c*1.0),int(c*.88),int(c*.6)); owin(lambda X,Y:d.line([(X,Y),(X+np.cos(a)*L,Y+np.sin(a)*L)],fill=k,width=2),x,y,60)
nz=lambda sk,s:np.array(Image.fromarray(np.tile(np.random.default_rng(s).random((sk,sk)).astype('f4'),(3,3))).resize((3*256,3*256),3))[256:512,256:512]
den=nz(7,1)
for i in range(70000):
    x,y=r.uniform(0,M,2); q=den[int(y/M*256)%256,int(x/M*256)%256]
    if r.random()>.35+.9*q: continue
    g=i/70000; a=r.uniform(0,6.28); L=r.uniform(.025,.075)*PX; b=r.normal(0,.5); h=r.random(); j=(.55+.55*g)*r.uniform(.8,1.15)
    k=np.array((92,116,46) if h<.5 else (112,124,58) if h<.72 else (150,138,74) if h<.9 else (74,98,48))*j; k=tuple(int(v) for v in np.clip(k,0,255)); P=[(np.cos(a+b*t)*L*t,np.sin(a+b*t)*L*t) for t in (0,.35,.7,1)]
    def f(X,Y):
        d.line([(X+1.5+p,Y+2+s) for p,s in P],fill=(34,34,20),width=3); d.line([(X+p,Y+s) for p,s in P[:3]],fill=k,width=4); d.line([(X+p,Y+s) for p,s in P[2:]],fill=k,width=2)
    owin(f,x,y,90)
for i in range(150): # liście
    x,y=r.uniform(0,M,2); a=r.uniform(0,6.28); L=r.uniform(.018,.034)*PX; W=L*r.uniform(.42,.7); k=[(176,126,44),(142,84,36),(120,70,40),(186,150,62),(98,66,42)][r.integers(5)]; s=r.uniform(.7,1.05); k=tuple(int(v*s) for v in k); t=np.linspace(0,6.28,26); rr=1+.13*np.sin(t*7+r.uniform(0,6)); px=np.cos(t)*L*rr; py=np.sin(t)*W*rr*(1-.25*np.cos(t)); X_=px*np.cos(a)-py*np.sin(a); Y_=px*np.sin(a)+py*np.cos(a)
    def f(X,Y):
        d.polygon([(X+5+p,Y+6+q) for p,q in zip(X_,Y_)],fill=(32,28,18)); d.polygon([(X+p,Y+q) for p,q in zip(X_,Y_)],fill=k); d.line([(X-np.cos(a)*L,Y-np.sin(a)*L),(X+np.cos(a)*L*1.3,Y+np.sin(a)*L*1.3)],fill=tuple(int(v*.62) for v in k),width=3)
        for e in (-.4,0,.4):
            for z in (-1,1): d.line([(X+np.cos(a)*L*e,Y+np.sin(a)*L*e),(X+np.cos(a+z*.9)*W*.8+np.cos(a)*L*e,Y+np.sin(a+z*.9)*W*.8+np.sin(a)*L*e)],fill=tuple(int(v*.74) for v in k),width=2)
    owin(f,x,y,120)
T=np.array(im.resize((N,N),1),float)/255; T=T/T.mean((0,1))*.5; T=.5+(T-.5)*.9
# piasek
def okr(s,am,seed): z=np.random.default_rng(seed).normal(size=(N,N)); F=np.fft.fft2(z); fy=np.fft.fftfreq(N)[:,None]; fx=np.fft.fftfreq(N)[None]; f=np.hypot(fx,fy); G=F*np.exp(-(f*s)**2); z=np.fft.ifft2(G).real; return z/z.std()*am
y,x=np.mgrid[0:N,0:N]/N; w=okr(90,.10,3); P=.5+okr(1.0,.050,1)+okr(5,.030,2)+okr(60,.035,4)+.035*np.sin((y*17+x*2+w*6)*6.2832)*(.5+.5*np.sin((x+w)*6.2832))
s=Image.fromarray((np.clip(P,0,1)*255).astype('u1')).resize((M,M),3); d=ImageDraw.Draw(s)
for i in range(620):
    a_,b_=r.uniform(0,M,2); q=r.gamma(2.,2.1)+2; e=r.uniform(.6,1); k=int(r.choice([70,92,150,175,120])); 
    def f(X,Y): d.ellipse([X-q+2,Y-q*e+3,X+q+2,Y+q*e+3],fill=70); d.ellipse([X-q,Y-q*e,X+q,Y+q*e],fill=k); d.ellipse([X-q*.5,Y-q*e*.6,X+q*.2,Y],fill=min(255,k+28))
    owin(f,a_,b_,40)
for i in range(46):
    a_,b_=r.uniform(0,M,2); a=r.uniform(0,6.28); L=r.uniform(20,90); owin(lambda X,Y:(d.line([(X+2,Y+3),(X+2+np.cos(a)*L,Y+3+np.sin(a)*L)],fill=78,width=4),d.line([(X,Y),(X+np.cos(a)*L,Y+np.sin(a)*L)],fill=96,width=3)),a_,b_,110)
P=np.array(s.filter(ImageFilter.GaussianBlur(.8)).resize((N,N),1),float)/255; P=P/P.mean()*.5
Image.fromarray((np.dstack([T,P]).clip(0.02,1)*255).astype('u1'),'RGBA').save('dane/teren.webp',quality=82,alpha_quality=70,method=6,exact=True)
v=np.hstack([T,np.dstack([P]*3)]); Image.fromarray((v.clip(0,1)*255).astype('u1')).save('/tmp/w.png')
