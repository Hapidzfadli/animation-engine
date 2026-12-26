"""Alat adegan: menjalankan tokoh (kaki terkunci), kamera halus, percikan, daun, tombak."""
from gerak3d import *
from sinar import berkas
from kostum import logam,polos,bubut,objek,pipa,rambut,kain
FPS=30
def C_(n): return R+f'cmu/bvh/{n}.bvh'
def lembut(ks,t):
    """Spline kubik Hermite lewat kunci (t, vektor): kecepatan sinambung, ujung diam."""
    n=len(ks)
    if t<=ks[0][0]: return V(ks[0][1])
    if t>=ks[-1][0]: return V(ks[-1][1])
    i=max(k for k in range(n-1) if ks[k][0]<=t); a,b=ks[i],ks[i+1]; h=b[0]-a[0]; u=(t-a[0])/h
    def m(k):
        if k==0: return (V(ks[1][1])-V(ks[0][1]))/(ks[1][0]-ks[0][0])*(ks[0][2] if len(ks[0])>2 else 0.)
        if k==n-1: return V((0,)*len(ks[0][1]))
        x,y,z=ks[k-1],ks[k],ks[k+1]; d1=(V(y[1])-V(x[1]))/(y[0]-x[0]); d2=(V(z[1])-V(y[1]))/(z[0]-y[0])
        return V([0. if p*q<=0 else 2*p*q/(p+q) for p,q in zip(d1,d2)])
    return (2*u**3-3*u*u+1)*V(a[1])+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*V(b[1])+(u**3-u*u)*h*m(i+1)
def goyang(t,s=0.): return V((math.sin(t*1.9+s)+.5*math.sin(t*3.7+1+s),math.sin(t*1.6+2+s)+.5*math.sin(t*3.1+s),math.sin(t*2.3+4+s)+.5*math.sin(t*4.3+3+s)))
def kamera_gerak(N,pos,liat,lensa,fokus,f=2.8,guncang=(),tangan=.006,miring=None,mulai=0):
    c=bpy.data.cameras.new('kam'); o=bpy.data.objects.new('kam',c); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; c.clip_end=5000; c.dof.use_dof=True; c.dof.aperture_fstop=f; o.rotation_mode='QUATERNION'; last=None; jl=[]
    for i in range(N):
        t=i/FPS; p=lembut(pos,t)+goyang(t)*tangan; q=lembut(liat,t)+goyang(t,7)*tangan*1.3; g=V()
        for t0,k,d in guncang:
            if t>=t0: e=k*math.exp(-(t-t0)/d); g+=V((math.sin((t-t0)*47),math.sin((t-t0)*39+1),math.sin((t-t0)*53+2)))*e
        q=q+g; w=(q-p).to_track_quat('-Z','Y'); 
        if miring: w=w@Q((0,0,1),math.radians(lembut([(a,(b,0.)) for a,b in miring],t)[0]))
        if last and last.dot(w)<0: w=-w
        last=w; o.location=p; o.rotation_quaternion=w; o.keyframe_insert('location',frame=i+1); o.keyframe_insert('rotation_quaternion',frame=i+1)
        c.lens=lembut([(a,(b,0.)) for a,b in lensa],t)[0]; c.keyframe_insert('lens',frame=i+1)
        c.dof.focus_distance=lembut([(a,(b,0.)) for a,b in fokus],t)[0] if not callable(fokus) else fokus(t,p); c.dof.keyframe_insert('focus_distance',frame=i+1); jl.append(p.copy())
    return o,jl
def mainkan(A,N,fn,kunci_=True,tanah=tinggi):
    """Dua putaran: baca posisi telapak, hitung kunci telapak, lalu bakar."""
    raw={'L':[],'R':[]}; 
    for i in range(N):
        A.last={}; fn(A,i/FPS,None)
        for x in 'LR': p=A.ujung(f'foot.{x}'); raw[x].append(V((p.x,p.y,p.z-tanah(p.x,p.y))))
    zs=sorted(min(a.z,b.z) for a,b in zip(raw['L'],raw['R'])); turun=.040-zs[max(0,N//25)]
    g={x:kunci_kaki(A,raw[x]) for x in 'LR'}; sis=[]
    for i in range(N):
        A.last={}; fn(A,i/FPS,turun)
        if kunci_:
            for x in 'LR':
                h=A.H[f'foot.{x}'].copy()+g[x][i]; e=A.ujung(f'foot.{x}'); mn=tanah(e.x,e.y)+.036-e.z
                if mn>0: h.z+=mn
                qf=A.M[f'foot.{x}']; lt=A.H[f'lowerleg01.{x}']-(A.H[f'upperleg01.{x}']+A.H[f'foot.{x}'])/2; mj=A.M['root']@A.rest['root'].inverted()@V((0,-1,0)); A.ik((f'upperleg01.{x}',f'upperleg02.{x}'),(f'lowerleg01.{x}',f'lowerleg02.{x}'),f'foot.{x}',h,lt+mj*.06,qf)
        A.kunci(i+1)
    return A
def pose_campur(A,B,u):
    """B(dict W, akar) dicampur ke pose A sekarang."""
    W,ak=B
    for b in A.W: A.W[b]=(A.W[b] if A.W[b].dot(W[b])>=0 else -A.W[b]).slerp(W[b],u)
    A.akar=A.akar.lerp(ak,u); A.fk()
def tombak(panjang=2.3,umbai=True):
    W=polos((.10,.052,.028),.5); B=logam((.52,.52,.54),.28,karat=True); MR=polos((.36,.02,.015),.8); e=bpy.data.objects.new('tombak',None); bpy.context.scene.collection.objects.link(e); h=panjang/2
    L=[bubut([(.0135,-h),(.015,-h*.5),(.0155,0),(.015,h*.6),(.013,h)],W,14),bubut([(.017,h-.05),(.020,h),(.017,h+.05)],logam((.8,.52,.2),.3),16)]
    m=bubut([(.013,h+.04),(.024,h+.08),(.034,h+.13),(.030,h+.20),(.018,h+.27),(.0015,h+.34)],B,4); m.scale=(1,.30,1); [setattr(p,'use_smooth',False) for p in m.data.polygons]; L.append(m)
    if umbai:
        r=random.Random(3); L.append(rambut([[V((0,0,h-.02)),V((.025*math.cos(a),.025*math.sin(a),h-.05)),V((.04*math.cos(a),.04*math.sin(a),h-.13-r.random()*.05))] for a in np.linspace(0,6.28,120)],MR,.0011))
    for o in L: o.parent=e
    e.rotation_mode='QUATERNION'; e['L']=0; return e
def taruh(e,p,d,f,roll=0.):
    q=V(d).normalized().to_track_quat('Z','Y')
    if 'q' in e and Q(e['q']).dot(q)<0: q=-q
    e['q']=q[:]; e.location=p; e.rotation_quaternion=q; e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_quaternion',frame=f)
def percik(P,VV,ukur,m,t0,N,g=9.8,hidup=2.,bentuk='tetes',seret=1.,nama='percik'):
    """Partikel balistik lewat dua shape key: kecepatan (nilai t) dan gravitasi (nilai t^2)."""
    v=[];f=[];d1=[];r=random.Random(len(P))
    for p,w,q in zip(P,VV,ukur):
        i=len(v)
        if bentuk=='tetes': T=[V(d)*q for d in ((1,0,0),(-.5,.8,0),(-.5,-.8,0),(0,0,1.4),(0,0,-1.1))]; F=[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)]
        else:
            E=Euler([r.uniform(0,6.28) for _ in range(3)]).to_matrix(); T=[E@(V(d)*q) for d in ((0,-1.6,0),(.45,-.5,.12),(.42,.6,.1),(0,1.6,-.1),(-.42,.6,.1),(-.45,-.5,.12),(0,0,-.05))]; F=[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)]
        v+=[p+x for x in T]; d1+=[w]*len(T); f+=[tuple(i+a for a in x) for x in F]
    me=bpy.data.meshes.new(nama); me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new(nama,me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); ka=o.shape_key_add(name='v'); kb=o.shape_key_add(name='g'); X=np.array(v,'f4')
    ka.data.foreach_set('co',(X+np.array(d1,'f4')).ravel()); G=np.zeros_like(X); G[:,2]=-.5*g; kb.data.foreach_set('co',(X+G).ravel())
    for k in(ka,kb): k.slider_max=10; k.slider_min=-10
    for i in range(N+1):
        t=max(0,i/FPS-t0); 
        if t>hidup+.1: break
        tt=(1-math.exp(-seret*t))/seret if seret else t; ka.value=tt; kb.value=t*t if not seret else 2*(t-tt)/seret
        ka.keyframe_insert('value',frame=i+1); kb.keyframe_insert('value',frame=i+1)
    a=max(1,int(t0*FPS)+1); o.hide_render=True; o.keyframe_insert('hide_render',frame=0); o.hide_render=a>1 and True; 
    if a>1: o.keyframe_insert('hide_render',frame=1)
    o.hide_render=False; o.keyframe_insert('hide_render',frame=a); o.hide_render=True; o.keyframe_insert('hide_render',frame=int((t0+hidup)*FPS)+1); return o
def daun_mat(w=(.10,.16,.03)):
    m,N,L,b=__import__('kostum').mat('daun'); b.inputs['Base Color'].default_value=(*w,1); b.inputs['Roughness'].default_value=.5; tr=N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(w[0]*2.2,w[1]*2.2,w[2]*1.5,1); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.4; L.new(b.outputs[0],x.inputs[1]); L.new(tr.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs[0]); return m
def wajah(A,kunci):
    """kunci: {nama: [(t,nilai),...]} untuk shape key muka."""
    b=next(o for o in A.ob if o.name.startswith('B_')); K=b.data.shape_keys.key_blocks
    for n,ks in kunci.items():
        K[n].slider_max=2.
        for t,v in ks: K[n].value=v; K[n].keyframe_insert('value',frame=t*FPS+1)
def kedip(A,ts):
    k=[(0,0)]
    for t in ts: k+=[(t-.07,0),(t,1.),(t+.03,1.),(t+.14,0)]
    wajah(A,dict(pejamL=k,pejamR=k))
def siap(N,blur=.45,sp=40):
    s=bpy.context.scene; s.frame_start,s.frame_end=1,N; s.render.fps=30; s.render.use_motion_blur=blur>0; s.render.motion_blur_shutter=blur; s.render.motion_blur_position='START'; s.cycles.samples=sp; s.render.use_persistent_data=True; s.cycles.seed=0; s.cycles.use_animated_seed=True if hasattr(s.cycles,'use_animated_seed') else False
def simpan_atau_gambar(nama):
    """Tanpa argumen: simpan .blend siap render. Dengan argumen: gambar diam pada detik itu."""
    s=bpy.context.scene
    if len(sys.argv)>1:
        s.cycles.samples=int(os.environ.get('SP','14')); s.render.use_persistent_data=True
        for a in sys.argv[1:]: s.frame_set(int(round(float(a)*FPS))+1); s.render.filepath=R+f'out/{nama}_{float(a):.2f}.png'; bpy.ops.render.render(write_still=True)
    else:
        s.render.resolution_x,s.render.resolution_y=1080,1920; bpy.ops.file.pack_all(); os.makedirs(R+'siap',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=R+f'siap/{nama}.blend',compress=True); print('SIMPAN',nama,os.path.getsize(R+f'siap/{nama}.blend')/1e6)
