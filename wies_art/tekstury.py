"""Faktury wsi liczone kodem (kafelkowalne): python3 wies_art/tekstury.py -> dane/wies/<n>.webp i <n>_w.webp"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf
N=512; yy,xx=np.mgrid[0:N,0:N]/N
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def szum(s,c,seed,asp=1.):
    r=np.random.default_rng(seed).random((N,N)); z=gf(r,(c,c*asp),mode='wrap'); z=(z-z.mean())/z.std(); return z*s
def fb(seed,a=1.): return szum(.5,40,seed)+szum(.3,14,seed+1)+szum(.2,4,seed+2)
def rnd(n,m,seed): return np.random.default_rng(seed).random((n,m))
def zapis(n,C,B):
    os.makedirs('dane/wies',exist_ok=True); C=np.clip(C,0,1); C=C if C.ndim==3 else np.repeat(C[...,None],3,2)
    Image.fromarray((C*255).astype(np.uint8)).save(f'dane/wies/{n}.webp',quality=82,method=6); Image.fromarray((np.clip(B,0,1)*255).astype(np.uint8)).resize((N,N)).save(f'dane/wies/{n}_w.webp',quality=70,method=6)
def mech(C,g,seed,il=.5,c=(.33,.36,.18)):
    m=sm(.5,1.5,fb(seed))*il*g; return C*(1-m[...,None])+np.array(c)*m[...,None]
def rgb(v,c): return v[...,None]*np.array(c)
# dachówka zakładkowa: 8 x 7
def dach():
    nx,ny=8,7; r=yy*ny; j=np.floor(r).astype(int)%ny; f=r-np.floor(r); u=xx*nx; i=np.floor(u).astype(int)%nx; g=u-np.floor(u); fala=.5+.5*np.cos((g-.35)*6.283); fala=fala**.8; R=rnd(ny,nx,3)[j,i]; R2=rnd(ny,nx,4)[j,i]
    B=.25+.45*fala+.28*(1-f)**.5*0+.28*f; B-=.35*np.exp(-((g-.97)/.03)**2); V=.74*(.80+.26*fala)*(.84+.30*R)*(1+.05*szum(1,1.2,5)+.07*fb(6)); cien=np.exp(-f/.10)*.55; V*=1-cien; V*=1-.35*np.exp(-((g-.97)/.035)**2); V+=.10*np.exp(-((f-.93)/.05)**2)*fala
    C=rgb(V,(1,1,1))*(1+(R2[...,None]-.5)*np.array([.06,.0,-.10])); C=mech(C,sm(.1,.4,1-f),8,.38); zapis('dach',C,B)
def blacha():   # blachodachówka: fale i przetłoczenia
    nx,ny=10,6; g=(xx*nx)%1; f=(yy*ny)%1; fala=.5+.5*np.cos(g*6.283); B=.2+.5*fala+.25*f; V=.74*(.84+.20*fala)*(1-.42*np.exp(-f/.07))*(1+.03*szum(1,1,11)+.05*fb(12)); V+=.16*np.exp(-((g-.06)/.07)**2)+.08*np.exp(-((f-.9)/.07)**2); zapis('blacha',rgb(V,(1,1,1)),B)
def eternit():
    nx=14; g=(xx*nx)%1; ny=2; f=(yy*ny)%1; j=np.floor(yy*ny).astype(int); R=rnd(2,3,21)[j,np.floor((xx*3+.33*j)%3).astype(int)]; fala=.5+.5*np.cos(g*6.283); B=.1+.75*fala+.12*f; z=fb(22); pl=sm(.4,1.3,szum(1,9,23)); V=.66*(.66+.40*fala)*(.90+.16*R)*(1+.09*z+.05*szum(1,1,24)); V*=1-.4*np.exp(-f/.02)
    C=rgb(V,(1,.985,.95)); m=(pl*.34*(.4+.6*(1-fala)))[...,None]; C=C*(1-m)+np.array([.20,.21,.16])*m; C=mech(C,1,26,.40,(.40,.41,.22)); zapis('eternit',C,B)
def romby():    # srebrna blacha w arkusze z kopertą
    nx,ny=3,3; u=(xx*nx)%1; f=(yy*ny)%1; i=np.floor(xx*nx).astype(int)%3; j=np.floor(yy*ny).astype(int)%3; a=np.abs(u-.5); b=np.abs(f-.5); kop=np.where(a>b,a,b); R=rnd(3,3,31)[j,i]; st=np.where(a>b,np.where(u>.5,.05,-.06),np.where(f>.5,.03,-.03)); sz=np.exp(-((np.minimum(u,1-u))/.014)**2); sz2=np.exp(-((np.minimum(f,1-f))/.012)**2); dg=np.exp(-((a-b)/.012)**2)
    V=.72*(.92+.12*R)*(1+st*1.5)*(1+.06*fb(32)+.02*szum(1,1,33)); V=V*(1-.34*np.roll(sz,4,1))+.22*sz; V=V*(1-.3*np.roll(sz2,3,0))+.12*sz2; V+=.05*dg; C=rgb(V,(.97,.99,1.0)); m=(sm(.9,1.8,szum(1,10,34))*.30)[...,None]; C=C*(1-m)+np.array([.50,.36,.25])*m; zapis('romby',C,.45-.25*kop+.5*sz+.3*sz2)
def gont():
    ny,nx=8,12; j=np.floor(yy*ny).astype(int)%ny; f=(yy*ny)%1; u=(xx*nx+.5*(j%2)+rnd(ny,1,41)[j,0]*.3)%nx; i=np.floor(u).astype(int); g=u-i; R=rnd(ny,nx,42)[j,i]; sl=szum(1,7,43,.12)
    V=.62*(.66+.46*R)*(1+.10*sl+.05*szum(1,1,44)); V*=1-.60*np.exp(-f/.07); sp=np.exp(-((np.minimum(g,1-g))/.045)**2); V*=1-.62*sp; C=rgb(V,(1,.97,.93)); C=mech(C,1,45,.28); zapis('gont',C,.2+.5*f+.1*R-.4*sp)
def tynk():
    z=fb(51); k=szum(1,1.1,52); pl=sm(.7,1.9,szum(1,16,53,.5)); V=.86*(1+.035*z+.045*k); za=sm(.5,1.8,szum(1,20,54,.12))*.10; C=rgb(V*(1-za),(1,1,1)); C=C*(1-(pl*.07)[...,None]*np.array([.4,.8,1.3])); zapis('tynk',C,.5+.16*k+.05*z)
def cegla():
    ny,nx=20,6; j=np.floor(yy*ny).astype(int); f=(yy*ny)%1; u=(xx*nx+.5*(j%2))%nx; i=np.floor(u).astype(int); g=u-i; R=rnd(ny,nx,61)[j,i]; R2=rnd(ny,nx,62)[j,i]; n=szum(.012,2,63); fu=np.minimum(np.minimum(g,1-g)*3.1,np.minimum(f,1-f)*1.0)+n*3; c=sm(.07,.16,fu)
    V=(.62+.36*R)*(1+.09*szum(1,1.3,64)+.08*fb(65)); C=rgb(V,(.70,.50,.42))*(1+(R2[...,None]-.5)*np.array([.06,-.04,-.10])); cz=(R2>.86)[...,None]; C=np.where(cz,C*.62,C); F=rgb(.60*(1+.07*szum(1,1,66)),(1,.96,.88)); C=C*c[...,None]+F*(1-c[...,None]); zapis('cegla',C,.2+.55*c+.1*szum(1,1.5,67)*c)
def silikat():
    ny,nx=10,10; j=np.floor(yy*ny).astype(int); i=np.floor(xx*nx).astype(int); f=(yy*ny)%1; g=(xx*nx)%1; R=rnd(ny,nx,71)[j,i]; fu=np.minimum(np.minimum(g,1-g),np.minimum(f,1-f)); c=sm(.03,.09,fu); V=.83*(.94+.08*R)*(1+.03*szum(1,1.5,72)+.04*fb(73)); C=rgb(V,(1,.99,.96)); F=rgb(np.full((N,N),.55),(1,.97,.9)); C=C*c[...,None]+F*(1-c[...,None]); zapis('silikat',C,.2+.5*c)
def deski():    # pionowe: 7 desek
    nx=7; i=np.floor(xx*nx).astype(int); g=(xx*nx)%1; R=rnd(1,nx,81)[0,i]; sl=np.zeros((N,N))
    for k in range(nx):
        m=i==k; q=szum(1,3,82+k,.35*1); w=np.sin((xx*nx*9+2.2*szum(1,46,92+k,.25)+q*.5)*3.1+k*5); sl=np.where(m,w,sl)
    fi=szum(1,16,101,.06); V=.66*(.72+.36*R)*(1+.09*sl+.10*fi+.03*szum(1,1,102)); sp=np.exp(-((np.minimum(g,1-g))/.035)**2); V*=1-.78*sp; rng=np.random.default_rng(9)
    for _ in range(16):
        k=rng.integers(nx); cx=(k+.25+.5*rng.random())/nx; cy=rng.random(); d=np.hypot((xx-cx)*1.9,(((yy-cy+.5)%1)-.5))*N; V*=1-.55*np.exp(-(d/6.5)**2); V*=1+.14*np.exp(-((d-12)/4)**2)
    for k in range(nx):
        for cy in (.08,.58): d=np.hypot((xx-(k+.5)/nx),(yy-cy))*N; V*=1-.7*np.exp(-(d/2.2)**2)
    zapis('deski',rgb(V,(1,.97,.93)),.5+.08*sl+.05*fi-.45*sp)
def beton():
    z=fb(111); k=szum(1,1,112); po=sm(1.9,2.6,szum(1,2.2,113)); V=.74*(1+.07*z+.04*k)*(1-.35*po); za=sm(.6,1.9,szum(1,18,114,.15))*.22; C=rgb(V*(1-za),(1,.985,.95)); C=mech(C,1,116,.30,(.36,.38,.24)); zapis('beton',C,.5+.08*k-.3*po+.04*z)
def asfalt():
    k=szum(1,.9,121); z=fb(122); V=.55*(1+.13*k+.06*z); r=np.abs(szum(1,26,123)+.25*szum(1,5,124)); pk=np.exp(-(r/.022)**2)*sm(-.2,.6,szum(1,34,125)); V*=1-.45*pk; zapis('asfalt',rgb(V,(1,.985,.96)),.5+.16*k-.3*pk)
# okna i drzwi: atlas 4 x 2, pole 256 x 256 (0,0 u góry)
def okna():
    S=2; im=Image.new('RGB',(1024*S,512*S),'#777'); d=ImageDraw.Draw(im); rng=np.random.default_rng(5); W=256*S
    def R(k,x0,y0,x1,y1,c): X=(k%4)*W; Y=(k//4)*W; d.rectangle([X+x0*W,Y+y0*W,X+x1*W,Y+y1*W],fill=c)
    def szyba(k,x0,y0,x1,y1,fir=1):
        X=(k%4)*W; Y=(k//4)*W; n=40
        for i in range(n): t=i/n; c=tuple(int(a*(1-t)+b*t) for a,b in zip((96,116,130),(30,38,44))); d.rectangle([X+x0*W,Y+(y0+(y1-y0)*t)*W,X+x1*W,Y+(y0+(y1-y0)*(t+1/n))*W],fill=c)
        if fir:   # firanka w fałdach
            m=34
            for i in range(m):
                t=i/m; q=.5+.5*np.sin(i*1.9+np.sin(i*.7)*1.5); v=int(150+62*q); top=y0+.0; bot=y0+(y1-y0)*(.97 if fir==1 else .42+.05*np.sin(i*.9)); d.rectangle([X+(x0+(x1-x0)*t)*W,Y+top*W,X+(x0+(x1-x0)*(t+1/m))*W,Y+bot*W],fill=(v,v,int(v*.95)))
    def rama(k,c,cd,px,py,fir,szp=.0):
        R(k,0,0,1,1,c); R(k,.03,.03,.97,.97,cd); R(k,.045,.045,.955,.955,c)
        for i in range(px):
            for j in range(py):
                a=.085+i*(.83/px)+.022; b=.085+(i+1)*(.83/px)-.022; e=.085+j*(.83/py)+(.018 if j else 0); f=.085+(j+1)*(.83/py)-(.018 if j<py-1 else 0); R(k,a-.012,e-.012,b+.012,f+.012,cd); szyba(k,a,e,b,f,fir if j==py-1 or py==1 else 1)
        if px==2 and py==1: R(k,.475,.45,.50,.55,'#c9c9c4')
    rama(0,'#f2f1ec','#bdbcb4',2,1,1); rama(1,'#ece5d4','#a99f88',2,3,2); rama(2,'#3b3e41','#222426',2,1,0); rama(3,'#6a4128','#3e2415',2,2,1)
    k=4; R(k,0,0,1,1,'#4f2f1c'); R(k,.06,.03,.94,.98,'#7a4b2c')     # drzwi z szybką
    for a,b in((.16,.46),(.54,.84)): R(k,a-.02,.58,b+.02,.92,'#55331d'); R(k,a,.60,b,.90,'#85542f'); R(k,a-.02,.10,b+.02,.52,'#55331d'); szyba(k,a,.12,b,.50,1)
    R(k,.475,.53,.525,.60,'#c8b26a'); k=5; R(k,0,0,1,1,'#55534e')      # brama garażowa
    for i in range(9): R(k,.02,.02+i*.107,.98,.02+(i+1)*.107,'#8a867c' if i%2 else '#918d83'); R(k,.02,.02+i*.107,.98,.02+i*.107+.012,'#5a574f')
    k=6; R(k,0,0,1,1,'#3a281b')     # wrota z desek z zastrzałami
    for i in range(10): v=rng.integers(-12,14); R(k,.02+i*.096,.02,.02+(i+.93)*.096,.99,(96+v,66+v,44+v))
    for y in(.12,.50,.86): R(k,.02,y,.98,y+.05,'#4b3322')
    X=(k%4)*W; Y=(k//4)*W
    for a,b in((.03,.49),(.97,.51)): d.line([(X+a*W,Y+.86*W),(X+b*W,Y+.16*W)],fill='#4b3322',width=int(.04*W))
    R(k,.492,.02,.508,.99,'#1c130c'); k=7; R(k,0,0,1,1,'#d9d7d0'); R(k,.05,.03,.95,.98,'#f0eee8'); szyba(k,.2,.10,.8,.55,1); R(k,.18,.62,.82,.92,'#c9c7bf'); R(k,.2,.64,.8,.90,'#eeece6'); R(k,.86,.52,.92,.58,'#9a9a95')
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)).resize((1024,512),Image.LANCZOS)).astype(float)/255; n=np.random.default_rng(3).random((512,1024)); A*=(1+.04*(gf(n,1)-.5)*6)[...,None]; A=np.clip(A,0,1); os.makedirs('dane/wies',exist_ok=True); Image.fromarray((A*255).astype(np.uint8)).save('dane/wies/okna.webp',quality=86,method=6)
for f in (dach,blacha,eternit,romby,gont,tynk,cegla,silikat,deski,beton,asfalt,okna): f()
print(sum(os.path.getsize('dane/wies/'+f) for f in os.listdir('dane/wies'))//1024,'KB')
n=['dach','blacha','eternit','romby','gont','tynk','cegla','silikat','deski','beton','asfalt']; o=Image.new('RGB',(4*400,3*400)); 
for i,a in enumerate(n): o.paste(Image.open(f'dane/wies/{a}.webp').resize((400,400)),((i%4)*400,(i//4)*400))
o.paste(Image.open('dane/wies/okna.webp').resize((400,200)),(1200,800)); o.save('/tmp/tx.png')
