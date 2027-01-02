# Gałązki do drzew: prawdziwe modele 3D (liście z wygięciem i nerwami, igły) renderowane w Cycles do atlasu.
# Wynik: dane/drzewa*.webp (kolor z cieniem między liśćmi), dane/drzewa_n.webp (mapa normalnych), dane/swierk.webp, dane/swierk_n.webp
# Układ jak w drzewa.py (2x3 pola, kora po prawej), tylko dwa razy gęstszy. Kora: python drzewa_art/kora.py
# Użycie: python drzewa_art/galazki.py [pole...]   (bez argumentów wszystko, ok. 10 minut na 2 rdzeniach)
import bpy, numpy as np, sys, os, math
from mathutils import Vector, Matrix
from PIL import Image
OUT='/tmp/galazki'; os.makedirs(OUT,exist_ok=True)
CW,CH=768,682
def scena(w,h):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=20; s.cycles.use_denoising=False; s.cycles.max_bounces=2
    s.render.film_transparent=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.cycles.pixel_filter_type='BLACKMAN_HARRIS'; s.cycles.filter_width=1.2
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=w/h if w>=h else 1; c.clip_start=.01; o=bpy.data.objects.new('c',c); o.location=(0,.5,4); s.collection.objects.link(o); s.camera=o; return s
def material(n,tryb):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); L.new(em.outputs[0],out.inputs[0])
    def M(op,a,b=None,c=None):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    if tryb=='n':
        g=N.new('ShaderNodeNewGeometry'); d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(g.outputs['Normal'],d.inputs[0]); d.inputs[1].default_value=(0,0,1); s=M('SIGN',d.outputs['Value']); v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(g.outputs['Normal'],v.inputs[0]); L.new(s,v.inputs['Scale']); w=N.new('ShaderNodeVectorMath'); w.operation='MULTIPLY_ADD'; L.new(v.outputs[0],w.inputs[0]); w.inputs[1].default_value=(.5,.5,.5); w.inputs[2].default_value=(.5,.5,.5); L.new(w.outputs[0],em.inputs[0]); return m
    c=N.new('ShaderNodeVertexColor'); c.layer_name='Kol'; uv=N.new('ShaderNodeUVMap'); uv.uv_map='UV'; x=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],x.inputs[0]); u,t=x.outputs[0],x.outputs[1]  # u: -1..1 w poprzek liścia, t: wzdłuż
    a=M('ABSOLUTE',u); mid=M('SMOOTH_MIN',M('DIVIDE',a,.10),1.,.1); nv=M('ABSOLUTE',M('SINE',M('MULTIPLY',M('SUBTRACT',t,M('MULTIPLY',a,.16)),25.))); vein=M('SMOOTH_MIN',M('DIVIDE',nv,.30),1.,.1)
    zyl=M('MULTIPLY',M('ADD',M('MULTIPLY',mid,.20),.80),M('ADD',M('MULTIPLY',vein,.09),.91)); pol=M('ADD',M('MULTIPLY',M('GREATER_THAN',u,0),.05),.96)
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.16; ao.samples=6; k=M('ADD',M('MULTIPLY',M('POWER',ao.outputs['AO'],.9),.62),.44)
    f=M('MULTIPLY',M('MULTIPLY',zyl,pol),k) if n=='lisc' else k
    mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(c.outputs[0],mx.inputs[0]); L.new(f,mx.inputs['Scale']); L.new(mx.outputs[0],em.inputs[0]); return m
ZAR={0:lambda t:.30*np.sin(np.pi*t**.72)*(1+.30*np.sin(t*np.pi*7.2)),1:lambda t:.47*np.sin(np.pi*t**.60)*(1+.15*np.sin(t*np.pi*5)),2:lambda t:.43*np.where(t<.28,(t/.28)**.7,((1-t)/.72)**.95),3:lambda t:.10*np.sin(np.pi*t**.8),5:lambda t:.33*np.sin(np.pi*t**.82)}
def lisc(kind):
    n={0:17,1:13,2:10,3:9,5:12}[kind]; t=np.linspace(0,1,n); w=np.maximum(ZAR[kind](t),.004); V=[];U=[];F=[]; u=(-1,-.5,0,.5,1)
    for i in range(n):
        for j,q in enumerate(u):
            x=q*w[i]; V.append((x, t[i], .55*abs(x)-.30*t[i]**2+(.035*math.sin(t[i]*19+q*2) if abs(q)==1 else 0))); U.append((q,t[i]))
    for i in range(n-1):
        for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
    return np.array(V),np.array(U),np.array(F)
class Siatka:
    def __init__(s): s.V=[];s.U=[];s.F=[];s.C=[];s.n=0
    def add(s,V,U,F,c): s.V.append(V);s.U.append(U);s.F.append(F+s.n);s.C.append(np.tile(np.r_[c,1.],(len(V),1)));s.n+=len(V)
    def ob(s,n):
        if not s.n: return None
        V=np.concatenate(s.V);U=np.concatenate(s.U);F=np.concatenate(s.F);C=np.concatenate(s.C); m=bpy.data.meshes.new(n); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.astype('f').ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.astype('i').ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype='i')); m.update(calc_edges=True)
        l=m.uv_layers.new(name='UV'); l.data.foreach_set('uv',U[F.ravel()].astype('f').ravel()); a=m.color_attributes.new('Kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',C.astype('f').ravel()); m.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(n,m); bpy.context.scene.collection.objects.link(o); return o
def rura(S,P,r0,r1,c,k=7):
    P=np.array(P);n=len(P);V=[];U=[];F=[]
    for i in range(n):
        d=P[min(n-1,i+1)]-P[max(0,i-1)]; d/=np.linalg.norm(d)+1e-9; x=np.cross(d,(0,0,1.)); x/=np.linalg.norm(x)+1e-9; y=np.cross(d,x); r=r0+(r1-r0)*i/(n-1)
        for j in range(k): a=2*np.pi*j/k; V.append(P[i]+r*(np.cos(a)*x+np.sin(a)*y)); U.append((0,0))
    for i in range(n-1):
        for j in range(k): a=i*k+j;b=i*k+(j+1)%k; F.append((a,b,b+k,a+k))
    S.add(np.array(V),np.array(U),np.array(F),c)
def osad(V,p,d,nr,l):
    d=d/np.linalg.norm(d); x=np.cross(d,nr); x/=np.linalg.norm(x)+1e-9; z=np.cross(x,d); return p+l*(V[:,:1]*x+V[:,1:2]*d+V[:,2:3]*z)
def galaz(kind,tryb,rng,S,D):
    T=[];L=[]; opad={3:.034,2:.025}.get(kind,0)
    def go(p,a,l,w,n,zk):
        k=10; P=[p.copy()]; an=a; p=p.copy()
        for i in range(k):
            an+=rng.normal(0,.05)
            if n<2 and opad: an-=opad*np.sign(np.cos(an) or 1)
            zk+=rng.normal(0,.05); p=p+np.array([np.cos(an),np.sin(an),zk*.6])*l/k; P.append(p.copy())
        T.append((P,w,n))
        if n:
            m={2:7,1:5}[n]
            for i in range(m):
                t=.20+.77*(i+rng.random()*.5)/m; go(P[int(t*k)],an+(1 if i%2 else -1)*rng.uniform(.45,.98),l*rng.uniform(.44,.64)*(1.15-t*.45),w*.55,n-1,rng.uniform(-.5,.5))
        if n<2: L.append((P,n))
    go(np.array([0,.012,0.]),np.pi/2+rng.normal(0,.03),.66,.0085,2,0)
    br=np.array((228,218,206) if tryb else (122,102,82))/255
    for P,w,n in T: rura(S,P,w*(1.15 if tryb else 1),w*.45,br)
    if kind==4:
        Q=[P[i] for P,n in L for i in (3,5,7,9,10)]
        for p in Q:
            c=np.array([158,178,136])/255*rng.uniform(.82,1.12)
            for i in range(70):
                v=rng.normal(size=3); v[1]+=.35; v/=np.linalg.norm(v); l=rng.uniform(.6,1)*.085; x=np.cross(v,(0,0,1)); x/=np.linalg.norm(x)+1e-9; w=.0017; b=v*.5+np.array([0,-.10,0]); e=p+b*l; f=p+v*l+np.array([0,-.14*l,0]); D.add(np.array([p-x*w,p+x*w,e+x*w,e-x*w,f+x*w*.4,f-x*w*.4]),np.zeros((6,2)),np.array([[0,1,2,3],[3,2,4,5]]),c*rng.uniform(.88,1.1))
        return
    if tryb==1: return
    V,U,F=lisc(kind); sz={0:.115,1:.118,2:.068,3:.122,5:.096}[kind]; dens={0:2.0,1:1.8,2:3.6,3:3.3,5:2.5}[kind]
    if tryb==2: sz*=.34; dens*=.8
    for P,n in L:
        m=int(11*dens*(1 if n==0 else .8))
        for i in range(m):
            t=rng.uniform(.15,1)*10; k=min(9,int(t)); p=P[k]+(P[k+1]-P[k])*(t-k); d=P[k+1]-P[k]; a=np.arctan2(d[1],d[0])+(1 if i%2 else -1)*rng.uniform(.35,1.15)
            if kind in(1,2,3): a=a*.72-np.pi/2*.28 if np.cos(a)>0 else a*.72+(1.5*np.pi if a>0 else -np.pi/2)*.28
            dd=np.array([np.cos(a),np.sin(a),rng.normal(.1,.32)]); nr=np.array([rng.normal(0,.5),rng.normal(.25,.45),1.]); hue=rng.normal(0,1); c=np.clip(np.array([226+9*hue,223+2*hue,190-9*hue])/255*rng.uniform(.88,1.08),0,1); D.add(osad(V,p+np.array([0,0,rng.uniform(-.03,.05)]),dd,nr,sz*rng.uniform(.65,1.15)),U,F,c)
def swierk(rng,S,D): # płaski, zwisający wachlarz świerka widziany z góry: igły dookoła pędów, ku końcowi jaśniejsze
    br=np.array((112,88,66))/255; T=[]
    def go(p,a,l,w,n,t0):
        k=12; P=[p.copy()]; an=a; p=p.copy()
        for i in range(k): an+=rng.normal(0,.025); p=p+np.array([np.cos(an),np.sin(an),rng.normal(0,.05)])*l/k; P.append(p.copy())
        T.append((P,w,n,t0))
        if n:
            m={2:15,1:7}[n]
            for i in range(m):
                t=.13+.84*i/m; go(P[int(t*k)],an+(1 if i%2 else -1)*rng.uniform(.62,.86),l*(.60 if n==2 else .42)*(1.06-t)**.8*rng.uniform(.85,1.1),w*.5,n-1,t)
    go(np.array([0,.01,0.]),np.pi/2,.90,.008,2,0)
    for P,w,n,t0 in T:
        rura(S,P,w,w*.4,br); P=np.array(P); Lg=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); m=int(Lg/.0016)
        for i in range(m):
            t=i/m; q=t*(len(P)-1); k=min(len(P)-2,int(q)); p=P[k]+(P[k+1]-P[k])*(q-k); d=P[k+1]-P[k]; d/=np.linalg.norm(d); f=rng.uniform(0,2*np.pi); x=np.cross(d,(0,0,1.)); x/=np.linalg.norm(x); z=np.cross(x,d); v=d*.85+(np.cos(f)*x+np.sin(f)*z*.8); v/=np.linalg.norm(v); l=rng.uniform(.75,1)*.040; mlo=max(0,t-.72)*1.5*(1 if n<2 else .5); c=np.array([150+60*mlo,172+52*mlo,138+26*mlo])/255*rng.uniform(.80,1.10); y=np.cross(v,(0,0,1.)); y/=np.linalg.norm(y)+1e-9; w_=.0021; e=p+v*l; D.add(np.array([p-y*w_,p+y*w_,e+y*w_*.5,e-y*w_*.5]),np.zeros((4,2)),np.array([[0,1,2,3]]),c)
def rend(nazwa,f,w,h,passy):
    for ps in passy:
        s=scena(w,h); S,D=Siatka(),Siatka(); f(S,D); a=S.ob('drewno'); b=D.ob('liscie')
        if a: a.data.materials.append(material('drewno',ps))
        if b: b.data.materials.append(material('lisc' if 'sw' not in nazwa and '4_' not in nazwa else 'igla',ps))
        s.render.filepath=f'{OUT}/{nazwa}_{ps}.png'; bpy.ops.render.render(write_still=True); print(nazwa,ps,flush=True)
if __name__=='__main__':
    co=sys.argv[1:] or ['0','1','2','3','4','5','sw']
    for k in co:
        if k=='sw': rend('sw',lambda S,D:swierk(np.random.default_rng(5),S,D),1024,1024,'kn'); continue
        for tryb in (0,1,2):
            if k=='4' and tryb: continue
            rend(f'{k}_{tryb}',lambda S,D:galaz(int(k),tryb,np.random.default_rng(100+int(k)),S,D),CW,CH,'kn' if tryb==0 else 'k')
