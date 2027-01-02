# Wypala w Cycles światło nieba (z odbiciami) na wieś: dane/wies/swiatlo.webp i układ dane/wies/swiatlo.bin
# Kolejność: bash spr.sh; python wies_art/eksport.py; node eksport.mjs; python wies_art/swiatlo.py   (ok. 10 minut)
# Po każdej zmianie w domach, płotach i drogach trzeba to powtórzyć; gra sprawdza liczbę wierzchołków i przy niezgodzie pomija światło.
import bpy, json, base64, numpy as np, sys, struct
from PIL import Image, ImageFilter
W=2048; PX=float(sys.argv[1]) if len(sys.argv)>1 else 22; SPP=int(sys.argv[2]) if len(sys.argv)>2 else 96
d=json.load(open('/tmp/wies.json')); M=[(k,np.frombuffer(base64.b64decode(p),'f4').reshape(-1,6,3)) for k,p,_ in d['o']]
Q=np.concatenate([q for _,q in M]); n=len(Q); c=Q[:,[0,1,2,5]]  # cztery rogi
e=c[:,1]-c[:,0]; e2=c[:,2]-c[:,1]; L1=np.linalg.norm(e,axis=1); u=np.where(L1[:,None]>1e-5,e/np.maximum(L1,1e-9)[:,None],e2/np.maximum(np.linalg.norm(e2,axis=1),1e-9)[:,None])
nr=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0])+np.cross(c[:,2]-c[:,0],c[:,3]-c[:,0]); nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-12)[:,None]; v=np.cross(nr,u)
r=c-c[:,:1]; U=(r*u[:,None]).sum(-1); V=(r*v[:,None]).sum(-1); U-=U.min(1,keepdims=True); V-=V.min(1,keepdims=True); w=U.max(1); h=V.max(1); ob=h>w; U[ob],V[ob]=V[ob].copy(),U[ob].copy(); w,h=np.maximum(w,h),np.minimum(w,h)
while 1:
    tw=np.maximum(2,np.ceil(w*PX)).astype(int); th=np.maximum(2,np.ceil(h*PX)).astype(int); tw=np.minimum(tw,W-6); o=np.lexsort((-tw,-th)); x=y=sh=0; X=np.zeros(n,int);Y=np.zeros(n,int); ok=1
    for i in o:
        a,b=tw[i]+3,th[i]+3
        if x+a>W: x=0;y+=sh;sh=0
        if y+b>W: ok=0;break
        X[i],Y[i]=x+1.,y+1.; x+=a; sh=max(sh,b)
    if ok: break
    PX*=.94
print('pikseli na metr',round(PX,1),'zajęte',round((y+sh)/W,2),'ścianek',n,flush=True)
uv=np.stack([X[:,None]+.5+U/np.maximum(w,1e-6)[:,None]*(tw-1)[:,None],Y[:,None]+.5+V/np.maximum(h,1e-6)[:,None]*(th-1)[:,None]],-1)/W
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=SPP; s.cycles.max_bounces=3; s.cycles.diffuse_bounces=2; s.cycles.use_denoising=False
wo=bpy.data.worlds.new('w'); s.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=1
z2=lambda P:np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def siatka(na,P,F,al):
    m=bpy.data.meshes.new(na); m.vertices.add(len(P)); m.vertices.foreach_set('co',P.astype('f').ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.astype('i').ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],dtype='i')); m.update(calc_edges=True); b=bpy.data.objects.new(na,m); s.collection.objects.link(b); mt=bpy.data.materials.new(na); mt.use_nodes=True; p=mt.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*al,1); p.inputs['Roughness'].default_value=1; p.inputs['Specular IOR Level'].default_value=0; m.materials.append(mt); return b,m,mt
ids=np.arange(n*4).reshape(-1,4); O,me,mt=siatka('wies',z2(c).reshape(-1,3),ids,(.55,.52,.48)); l=me.uv_layers.new(name='L'); l.data.foreach_set('uv',np.stack([uv[...,0],1-uv[...,1]],-1).astype('f').reshape(-1,2)[ids.ravel()].ravel())
T=np.frombuffer(base64.b64decode(d['T']),'f4'); xs=np.arange(-375,-139.9,2.5); zs=np.arange(-205,380.1,2.5); T=T.reshape(len(zs),len(xs)); gx,gz=np.meshgrid(xs,zs); P=np.stack([gx,-gz,T-.35],-1).reshape(-1,3); nx=len(xs); i=np.arange(len(P)).reshape(len(zs),nx); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); siatka('ziemia',P,F,(.16,.18,.08))
im=bpy.data.images.new('L',W,W,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; nt=mt.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; bpy.context.view_layer.objects.active=O; O.select_set(True)
b=s.render.bake; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_pass_color=False; b.margin=2; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=2)
A=np.array(im.pixels[:],'f4').reshape(W,W,-1)[::-1,:,:3]; G=A.mean(-1); print('światło',np.percentile(G[G>0],[2,25,50,75,98]).round(2)); np.save('/tmp/swiatlo.npy',G); ny=nr[:,1]; EX=(1+ny)/2+.17*(1-ny)/2  # tyle dostaje ścianka na otwartym polu
DR=np.concatenate([np.full(len(q),k=='asfalt') for k,q in M])
for i in range(n): y,x=Y[i],X[i]; G[max(0,y-1):y+th[i]+1,max(0,x-1):x+tw[i]+1]/=EX[i]
for i in np.where(DR)[0]: y,x=Y[i],X[i]; G[max(0,y-1):y+th[i]+1,max(0,x-1):x+tw[i]+1]=1
K=Image.fromarray((np.clip(G,0,1)*255).astype('uint8'))
# odszumianie tylko wewnątrz ścianek większych niż kilka pikseli
B=np.asarray(K.filter(ImageFilter.MedianFilter(3))).astype(float); R=np.asarray(K).astype(float)
for i in np.where((tw>5)&(th>5))[0]: y,x=Y[i],X[i]; R[y:y+th[i],x:x+tw[i]]=B[y:y+th[i],x:x+tw[i]]
Image.fromarray(R.astype('uint8')).convert('RGB').save('dane/wies/swiatlo.webp',quality=82,method=6)
open('dane/wies/swiatlo.bin','wb').write(struct.pack('<I',n*6)+(uv*65535+.5).clip(0,65535).astype('<u2').tobytes()); print('gotowe')
