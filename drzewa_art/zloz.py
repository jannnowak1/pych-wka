# Składa atlas z gałązek (galazki.py) i kory. Kora: fotografie z ambientCG, CC0 1.0 (przez ez-tree, MIT, © 2024 Daniel Greenheck)
import numpy as np
from PIL import Image, ImageFilter
K='drzewa_art/kora/'; G='/tmp/galazki/'; W=2048; CW,CH=768,682
op=lambda n:np.asarray(Image.open(K+n+'.webp').convert('RGB')).astype(float)/255
def pas(kol,ao,f,px=180): # pas 128 x 2048: 1 m kory to px pikseli; faktura sama się powtarza bez szwu
    a=op(kol)*op(ao)**.7; a=f(a); n=op(kol[:-3]+'n'); o=[]
    for t in (a,n):
        im=Image.fromarray((t.clip(0,1)*255).astype('uint8')).resize((px,px),Image.LANCZOS); q=np.asarray(im); k=W//px+2; rows=[q]*k
        s=np.concatenate(rows,0)[:W]; s=np.tile(s,(1,2,1))[:,:128]; o.append(s.astype(float)/255)
    return o
sz=lambda a:a.mean(-1,keepdims=True)
dab=lambda a:(sz(a)*.55+a*.45)*np.array([1.30,1.22,1.12])*1.05
szary=lambda a:(sz(a)*.8+a*.2)*np.array([1.18,1.14,1.05])*1.15
brz=lambda a:(a*.5+.5*sz(a))*np.array([1.34,1.30,1.22])
k=[pas('dab_kol','dab_ao',dab),pas('wierzba_kol','wierzba_ao',szary,150),pas('brzoza_kol','brzoza_ao',brz,210)]
d,nd=pas('sosna_kol','sosna_ao',lambda a:(sz(a)*.6+a*.4)*np.array([1.7,1.5,1.35])); g,_=pas('sosna_kol','sosna_ao',lambda a:(sz(a)*.5+a*.5)**.8*np.array([1.75,1.22,.92]),110)
t=np.linspace(1,0,W)[:,None,None]; q=np.clip((t-.35)*3,0,1); k.append([d*(1-q)+g*q,nd])
KOL=np.concatenate([a[0] for a in k],1).clip(0,1); NOR=np.concatenate([a[1] for a in k],1)
def rozlej(a):
    rgb,al=a[...,:3],a[...,3:]; out=rgb*al; w=al.copy(); f=lambda z,r:np.asarray(Image.fromarray((z.clip(0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255; B=rgb*al
    for r in (4,12,40,120):
        b=f(B,r); m=f(al[...,0],r)[...,None]; c=(w<.5)&(m>.01); out=np.where(c,b/np.maximum(m,1e-3),out); w=np.where(c,1,w)
    return np.concatenate([np.where(al>.5,rgb,out),al],-1)
def atlas(tryb,ps):
    A=np.zeros((W,W,4))
    for c in range(6):
        t=0 if c==4 else tryb; a=np.asarray(Image.open(f'{G}{c}_{t}_{ps}.png').convert('RGBA')).astype(float)/255; a[:4,:,3]=0; a[:,:5,3]=0; a[:,-5:,3]=0; y,x=c//2*CH,c%2*CW; A[y:y+CH,x:x+CW]=a
    return A
zap=lambda a,n,q=82,**k:Image.fromarray((a.clip(0,1)*255+.5).astype('uint8')).save('dane/'+n+'.webp',quality=q,method=6,**k)
for tryb,n in ((0,'drzewa'),(1,'drzewa_z'),(2,'drzewa_p')):
    A=rozlej(atlas(tryb,'k')); A[:,1536:,:3]=KOL; A[:,1536:,3]=1; zap(A,n,80,alpha_quality=86); m=Image.fromarray((A.clip(0,1)*255).astype('uint8')).resize((1024,1024),Image.LANCZOS); m.save('dane/tel_'+n+'.webp',quality=78,method=6,alpha_quality=84)
N=rozlej(atlas(0,'n')); N=np.where(N[...,:3].sum(-1,keepdims=True)<.2,np.array([.5,.5,1.]),N[...,:3]); N[:,1536:]=NOR; im=Image.fromarray((N.clip(0,1)*255).astype('uint8')).resize((1024,1024),Image.LANCZOS); im.save('dane/drzewa_n.webp',quality=84,method=6)
S=rozlej(np.asarray(Image.open(G+'sw_k.png').convert('RGBA')).astype(float)/255); zap(S,'swierk',82,alpha_quality=86); s=rozlej(np.asarray(Image.open(G+'sw_n.png').convert('RGBA')).astype(float)/255)[...,:3]; s=np.where(s.sum(-1,keepdims=True)<.2,np.array([.5,.5,1.]),s); Image.fromarray((s*255).astype('uint8')).resize((512,512),3).save('dane/swierk_n.webp',quality=84,method=6)
