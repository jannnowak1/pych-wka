# Dachówka i eternit jako prawdziwe modele, renderowane z góry w Cycles: kolor z cieniem i mapa normalnych; tynk liczony z szumu.
# Wynik: dane/wies/{dach,eternit,tynk}.webp i *_n.webp. Liczba dachówek i fal jak w tekstury.py (8x7 i 14x2), bo UV domów się nie zmienia.
import sys; sys.path.insert(0,'drzewa_art')
import bpy, numpy as np
from PIL import Image, ImageFilter
from galazki import Siatka, material, OUT
rng=np.random.default_rng(4)
def okres(w,h,sx,sy,seed): # szum okresowy
    r=np.random.default_rng(seed); a=r.normal(size=(h,w)); fy=np.fft.fftfreq(h)[:,None]; fx=np.fft.rfftfreq(w)[None]; f=np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sy)**2)),s=(h,w)); return f/f.std()
def scena(W):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=24; s.cycles.use_denoising=False; s.render.resolution_x=s.render.resolution_y=W; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='PNG'; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=1; c.clip_start=.01; o=bpy.data.objects.new('c',c); o.location=(.5,.5,4); s.collection.objects.link(o); s.camera=o; return s
def plat(S,x0,y0,w,h,prof,c,nx=26,ny=14,gr=.010,rot=0,dz=0):
    u=np.linspace(0,1,nx); v=np.linspace(0,1,ny)**1.6; X,Y=np.meshgrid(u,v); Z=prof(X)+dz+gr*(1-Y)*1.0; Z-=gr*.9*np.exp(-Y*26); k=(X-.5)*w; l=(Y-.5)*h; P=np.stack([x0+w/2+k-l*rot,y0+h/2+l+k*rot,Z],-1).reshape(-1,3); i=np.arange(nx*ny).reshape(ny,nx); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); S.add(P,np.zeros((len(P),2)),F,c)
def dach(S):
    w,h=1/8,1/7; pr=lambda u:.020*np.where(u<.62,np.sin(np.pi*u/.62)**1.1*.55-.15,-.15+1.0*np.sin(np.pi*(u-.62)/.38)**.9)
    K=rng.uniform(.88,1.08,(7,8)); H=rng.normal(0,.010,(7,8)); R=rng.normal(0,.006,(7,8)); D=rng.normal(0,.0012,(7,8))
    for r in range(8,-2,-1):
        for k in range(-1,9): a,b=r%7,k%8; plat(S,k*w,r*h-.012,w*1.06,h*1.13,pr,np.clip(np.array([.80+H[a,b],.79,.77-H[a,b]])*K[a,b],0,1),rot=R[a,b],dz=D[a,b])
def eternit(S):
    pr=lambda u:.011*np.sin(2*np.pi*u*14)
    for r in range(2,-2,-1): plat(S,-.5,r*.5-.01,2,.53,lambda u:.011*np.sin(2*np.pi*(u*28)),np.array([.80,.79,.755]),nx=620,ny=10,gr=.014)
def rend(n,f,W=1024):
    for ps in 'kn':
        s=scena(W); S=Siatka(); f(S); o=S.ob('a'); o.data.materials.append(material('igla',ps)); s.render.filepath=f'{OUT}/{n}_{ps}.png'; bpy.ops.render.render(write_still=True)
op=lambda n:np.asarray(Image.open(f'{OUT}/{n}.png').convert('RGB')).astype(float)/255
zap=lambda a,n,q:Image.fromarray((a.clip(0,1)*255+.5).astype('uint8')).save(f'dane/wies/{n}.webp',quality=q,method=6)
def zn(h,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([-gx,gy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def mix(n,h,k): a=n*2-1; b=zn(h,k); c=np.stack([a[...,0]+b[...,0],a[...,1]+b[...,1],a[...,2]],-1); c/=np.linalg.norm(c,axis=-1,keepdims=True); return c*.5+.5
W=1024; st=lambda n:np.asarray(Image.open(f'dane/wies/{n}.webp').convert('RGB')).astype(float).mean()/255 if 0 else None
SR={'dach':.645,'eternit':.56}
for n,f in (('dach',dach),('eternit',eternit)):
    rend(n,f); a=op(n+'_k'); d=okres(W,W,1.2,1.2,1); z=okres(W,W,30,46,2); m=okres(W,W,16,20,3); a=a*(1+.045*d+.045*z)[...,None]; mo=np.clip((m-1.75)*1.2,0,1)[...,None]*np.clip(okres(W,W,2,2,5)*.5+.6,0,1)[...,None]*.55; a=a*(1-mo)+np.array([.42,.45,.26])*mo; nz=op(n+'_n')[...,2]*2-1; q_=(.60+.40*np.clip(nz,0,1)**1.3) if n=='dach' else (.42+.58*np.clip(nz,0,1)**1.3); H_=7 if n=='dach' else 2; yy=(1-(np.arange(W)+.5)/W+.012)*H_%1; q_=q_*(1-(.5 if n=='dach' else .25)*np.exp(-(1-yy)/(.13 if n=='dach' else .03)))[:,None]*(1+.10*np.exp(-yy/.10))[:,None]; a*=q_[...,None]; a*=SR[n]/a.mean(); zap(a,n,84); zap(mix(op(n+'_n'),d,.06 if n=='dach' else .09),n+'_n',86)
# tynk: drobny baranek, prawie równy kolor, słabe zacieki
g=okres(W,W,1.5,1.5,7)+.8*okres(W,W,3,3,8); za=okres(W,W,2.2,90,9)*.5+okres(W,W,60,60,10)*.5; a=np.ones((W,W,3))*.845*(1+.018*okres(W,W,.7,.7,11)+.020*za+.03*np.clip(g,-2,2)/2)[...,None]*np.array([1.,.995,.98]); zap(a,'tynk',84); zap(zn(g,.16)*.5+.5,'tynk_n',84)
