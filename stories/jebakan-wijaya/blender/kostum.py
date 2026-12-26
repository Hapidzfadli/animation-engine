from orang import *
import bmesh,random
import numpy as np
# ---------------------------------------------------------------- material
def mat(n): 
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def M_(N,L,op,a,b=None,c=None):
    x=N.new('ShaderNodeMath'); x.operation=op
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        else: L.new(v,x.inputs[i])
    return x.outputs[0]
def silinder(N,L,r):
    """Koordinat (keliling, tinggi) dari posisi sebelum pose, dalam meter."""
    a=N.new('ShaderNodeAttribute'); a.attribute_name='asal'; s=N.new('ShaderNodeSeparateXYZ'); L.new(a.outputs['Vector'],s.inputs[0])
    return M_(N,L,'MULTIPLY',M_(N,L,'ARCTAN2',s.outputs[0],M_(N,L,'MULTIPLY',s.outputs[1],-1.)),r),s.outputs[2],a.outputs['Vector'],s
def ramp(N,L,f,*k):
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(k): e.new(.5)
    for q,(p,c) in zip(e,k): q.position=p; q.color=(*c,1) if len(c)==3 else c
    L.new(f,r.inputs[0]); return r.outputs[0]
def bump(N,L,b,h,k=.5,d=.005,n=None):
    u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=k; u.inputs['Distance'].default_value=d; L.new(h,u.inputs['Height'])
    if n: L.new(n,u.inputs['Normal'])
    L.new(u.outputs[0],b.inputs['Normal']); return u.outputs[0]
def noise(N,L,v,s,d=8,r=.6):
    z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=s; z.inputs['Detail'].default_value=d; z.inputs['Roughness'].default_value=r; L.new(v,z.inputs['Vector']); return z.outputs['Fac']
def zirah(warna=(.23,.22,.21)):
    """Zirah lamelar: bilah besi bertumpuk, diikat tali kulit merah."""
    m,N,L,b=mat('zirah'); u,v,q,_=silinder(N,L,.16); W,H=.021,.036
    row=M_(N,L,'FLOOR',M_(N,L,'DIVIDE',v,H)); fu=M_(N,L,'FRACT',M_(N,L,'ADD',M_(N,L,'DIVIDE',u,W),M_(N,L,'MULTIPLY',row,.5))); fv=M_(N,L,'FRACT',M_(N,L,'DIVIDE',v,H))
    x=M_(N,L,'ABSOLUTE',M_(N,L,'SUBTRACT',fu,.5)); lengkung=M_(N,L,'ADD',M_(N,L,'MULTIPLY',M_(N,L,'POWER',M_(N,L,'MULTIPLY',x,2),2.4),.14),0.)
    tepi=M_(N,L,'SUBTRACT',fv,lengkung)                                  # ujung bawah membulat
    h=M_(N,L,'MULTIPLY',M_(N,L,'SMOOTH_MIN',M_(N,L,'MULTIPLY',tepi,8.),1.,.3),M_(N,L,'SUBTRACT',1.,M_(N,L,'MULTIPLY',fv,.55)))
    h=M_(N,L,'MULTIPLY',h,M_(N,L,'SUBTRACT',1.,M_(N,L,'MULTIPLY',M_(N,L,'POWER',M_(N,L,'MULTIPLY',x,2),8.),.8)))
    tali=M_(N,L,'MULTIPLY',M_(N,L,'LESS_THAN',M_(N,L,'ABSOLUTE',M_(N,L,'SUBTRACT',fv,.62)),.05),M_(N,L,'LESS_THAN',x,.12))
    z=noise(N,L,q,34); besi=ramp(N,L,z,(.3,(.10,.055,.03)),(.5,warna),(.75,tuple(c*1.5 for c in warna)))
    gelap=N.new('ShaderNodeMix'); gelap.data_type='RGBA'; gelap.inputs['A'].default_value=(.03,.022,.018,1); L.new(besi,gelap.inputs['B']); L.new(M_(N,L,'MINIMUM',M_(N,L,'MAXIMUM',M_(N,L,'MULTIPLY',tepi,9.),0.),1.),gelap.inputs['Factor'])
    c=N.new('ShaderNodeMix'); c.data_type='RGBA'; L.new(gelap.outputs['Result'],c.inputs['A']); c.inputs['B'].default_value=(.16,.022,.015,1); c.inputs['Factor'].default_value=0; L.new(c.outputs['Result'],b.inputs['Base Color'])
    L.new(M_(N,L,'MULTIPLY',M_(N,L,'SUBTRACT',1.,M_(N,L,'MULTIPLY',tali,.6)),.92),b.inputs['Metallic']); L.new(M_(N,L,'ADD',M_(N,L,'MULTIPLY',z,.4),.18),b.inputs['Roughness']); bump(N,L,b,h,1.,.012); return m
def kain(warna,tepi=None,zt=0.,motif=False,kasar=.85):
    m,N,L,b=mat('kain'); u,v,q,_=silinder(N,L,.18); z=noise(N,L,q,9); c=ramp(N,L,z,(.25,tuple(x*.55 for x in warna)),(.7,tuple(x*1.15 for x in warna)))
    if motif:                                                            # batik kawung: empat kelopak
        s=.075; a,d=[M_(N,L,'SUBTRACT',M_(N,L,'FRACT',M_(N,L,'DIVIDE',o,s)),.5) for o in (M_(N,L,'ADD',u,v),M_(N,L,'SUBTRACT',u,v))]
        aa,dd=M_(N,L,'ABSOLUTE',a),M_(N,L,'ABSOLUTE',d); e=lambda p,q_:M_(N,L,'ADD',M_(N,L,'POWER',M_(N,L,'DIVIDE',M_(N,L,'SUBTRACT',p,.25),.2),2.),M_(N,L,'POWER',M_(N,L,'DIVIDE',q_,.125),2.))
        k=M_(N,L,'MINIMUM',e(aa,dd),e(dd,aa)); pet=M_(N,L,'LESS_THAN',k,1.); isi=M_(N,L,'LESS_THAN',k,.1)
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(c,x.inputs['A']); x.inputs['B'].default_value=(.55,.36,.16,1); L.new(M_(N,L,'SUBTRACT',pet,isi),x.inputs['Factor']); c=x.outputs['Result']
    if tepi:
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(c,x.inputs['A']); x.inputs['B'].default_value=(*tepi,1); L.new(M_(N,L,'MULTIPLY',M_(N,L,'LESS_THAN',v,zt),M_(N,L,'GREATER_THAN',v,zt-.035)),x.inputs['Factor']); c=x.outputs['Result']
    L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=kasar; b.inputs['Sheen Weight'].default_value=.06
    ln=N.new('ShaderNodeTexNoise'); ln.inputs['Scale'].default_value=420; L.new(q,ln.inputs['Vector']); mp=N.new('ShaderNodeMapping'); mp.inputs[3].default_value=(14,14,2.2); L.new(q,mp.inputs[0]); lip=noise(N,L,mp.outputs[0],1.,4,.5)
    n=bump(N,L,b,lip,.7,.03); bump(N,L,b,ln.outputs['Fac'],.25,.002,n); return m
def logam(warna,kasar=.28,ukir=0.,karat=False):
    m,N,L,b=mat('logam'); c=N.new('ShaderNodeTexCoord'); z=noise(N,L,c.outputs['Object'],24); L.new(ramp(N,L,z,(.3,tuple(x*(.25 if karat else .55) for x in warna)),(.62,warna)),b.inputs['Base Color']); b.inputs['Metallic'].default_value=1
    L.new(M_(N,L,'ADD',M_(N,L,'MULTIPLY',z,.35),kasar-.12),b.inputs['Roughness'])
    if ukir:
        v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=ukir; v.feature='SMOOTH_F1'; L.new(c.outputs['Object'],v.inputs['Vector']); w=N.new('ShaderNodeTexWave'); w.wave_type='RINGS'; w.inputs['Scale'].default_value=ukir*.35; w.inputs['Distortion'].default_value=2.5; L.new(c.outputs['Object'],w.inputs['Vector'])
        bump(N,L,b,M_(N,L,'ADD',v.outputs['Distance'],M_(N,L,'MULTIPLY',w.outputs['Fac'],.5)),.45,.0025)
    else: bump(N,L,b,z,.12,.004)
    return m
def polos(w,r=.5,met=0.,trans=0.,emis=0.):
    m,N,L,b=mat('polos'); b.inputs['Base Color'].default_value=(*w,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met; b.inputs['Transmission Weight'].default_value=trans; return m
# ---------------------------------------------------------------- bentuk
def objek(n,v,f,m,halus=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(x) for x in v],[],f); me.materials.append(m); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    if halus:
        for p in me.polygons: p.use_smooth=True
    return o
def bubut(prof,m,n=48,gelombang=None,skala=(1,1)):
    v=[];f=[]
    for i,(r,z) in enumerate(prof):
        for j in range(n):
            a=j*2*math.pi/n; k=gelombang(a,i) if gelombang else 1.; v.append((r*k*math.sin(a)*skala[0],-r*k*math.cos(a)*skala[1],z))
    for i in range(len(prof)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    return objek('b',v,f,m)
def bulat(p,r,m,s=(1,1,1),n=20):
    return_=bubut([(r*math.sin(math.pi*i/(n//2)),-r*math.cos(math.pi*i/(n//2))) for i in range(n//2+1)],m,n); return_.scale=s; return_.location=p; return return_
def pipa(t,r,m,ruas=6,ujung=None):
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; c.resolution_u=ruas; s=c.splines.new('BEZIER'); s.bezier_points.add(len(t)-1)
    for i,q in enumerate(t): s.bezier_points[i].co=q; s.bezier_points[i].handle_left_type=s.bezier_points[i].handle_right_type='AUTO'; s.bezier_points[i].radius=1 if ujung is None else 1+(ujung-1)*i/(len(t)-1)
    c.use_fill_caps=True; c.materials.append(m); o=bpy.data.objects.new('p',c); bpy.context.scene.collection.objects.link(o); return o
def rambut(akar,m,r=.00045):
    """Banyak helai rambut tipis: daftar (titik...)."""
    c=bpy.data.curves.new('r','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=0
    for t in akar:
        s=c.splines.new('POLY'); s.points.add(len(t)-1)
        for i,q in enumerate(t): s.points[i].co=(*q,1); s.points[i].radius=1-.75*i/(len(t)-1)
    c.materials.append(m); o=bpy.data.objects.new('r',c); bpy.context.scene.collection.objects.link(o); return o
# ---------------------------------------------------------------- tokoh
def kulit_mat(berkas,warna):
    m,N,L,b=mat('kulit'); i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(berkas,check_existing=True); k=N.new('ShaderNodeMix'); k.data_type='RGBA'; k.blend_type='MULTIPLY'; k.inputs['Factor'].default_value=1; k.inputs['B'].default_value=(*warna,1); L.new(i.outputs[0],k.inputs['A'])
    c=N.new('ShaderNodeTexCoord'); a=noise(N,L,c.outputs['Object'],11,6); bel=N.new('ShaderNodeMix'); bel.data_type='RGBA'; bel.blend_type='MULTIPLY'; bel.inputs['Factor'].default_value=1; L.new(k.outputs['Result'],bel.inputs['A']); L.new(ramp(N,L,a,(.3,(.78,.74,.72)),(.7,(1.1,1.08,1.06))),bel.inputs['B']); L.new(bel.outputs['Result'],b.inputs['Base Color'])
    b.subsurface_method='RANDOM_WALK'; b.inputs['Subsurface Weight'].default_value=.10; b.inputs['Subsurface Radius'].default_value=(1.,.4,.22); b.inputs['Subsurface Scale'].default_value=.006
    z=noise(N,L,c.outputs['Object'],55,5); L.new(M_(N,L,'ADD',M_(N,L,'MULTIPLY',z,.26),.32),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.42
    v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=520; L.new(c.outputs['Object'],v.inputs['Vector']); bump(N,L,b,M_(N,L,'ADD',v.outputs['Distance'],M_(N,L,'MULTIPLY',z,1.2)),.28,.0016); return m
class Orang:
    def __init__(s,H,T,U,macro,kulit,gelap=(1,1,1),rambut_='short04',alis='eyebrow002',target=(),sepatu=False):
        mac=T.get_default_macro_info_dict(); mac.update(macro); mac['race']=dict(asian=1.,caucasian=0.,african=0.); s.b=b=H.create_human(macro_detail_dict=mac); s.U=U
        for n,w in target: T.load_target(b,s.cari(n),weight=w)
        s.rig=H.add_builtin_rig(b,'default'); H.set_character_skin(U+f'/skins/{kulit}/{kulit}.mhmat',b,skin_type='ENHANCED_SSS'); s.bagian=[]
        for sub,f in (('eyes','eyes/high-poly/high-poly'),('eyelashes','eyelashes/eyelashes01/eyelashes01'),('teeth','teeth/teeth_base/teeth_base'))+((('hair',f'hair/{rambut_}/{rambut_}'),) if rambut_ else ()): s.bagian.append(H.add_mhclo_asset(U+'/'+f+'.mhclo',b,asset_type=sub))
        import glob
        kl=[f for f in glob.glob(U+f'/skins/{kulit}/*.png')]; b.data.materials.clear(); b.data.materials.append(kulit_mat(kl[0],gelap))
        for p in b.data.polygons: p.material_index=0
        for h in s.bagian:
            if h and '.long' in h.name or h and '.short' in h.name:
                for ms in h.material_slots:
                    nt=ms.material.node_tree
                    for n in nt.nodes:
                        if n.type=='BSDF_PRINCIPLED':
                            for l in list(n.inputs['Base Color'].links): nt.links.remove(l)
                            n.inputs['Base Color'].default_value=(.012,.009,.008,1); n.inputs['Roughness'].default_value=.42; n.inputs['Specular IOR Level'].default_value=.35
        bpy.context.view_layer.update(); d=bpy.context.evaluated_depsgraph_get(); s.grup={g.name:g.index for g in b.vertex_groups}
        kunci=[(k,k.value) for k in b.data.shape_keys.key_blocks] if b.data.shape_keys else []
        P=np.array([v.co for v in b.data.vertices])
        if kunci:
            basis=np.array([q.co for q in kunci[0][0].data]); P=basis.copy()
            for k,w in kunci[1:]:
                if w: P+=w*(np.array([q.co for q in k.data])-np.array([q.co for q in k.relative_key.data]))
        s.P=P; s.mask=[m for m in b.modifiers if m.type=='MASK']; s.tulang={x.name:(x.head_local.copy(),x.tail_local.copy()) for x in s.rig.data.bones}
        print('tinggi',P[[v.index for v in b.data.vertices if any(g.group==s.grup['body'] for g in v.groups)]].max(0))
    def cari(s,n):
        import glob; r=glob.glob(bpy.utils.user_resource('EXTENSIONS',path='user_default/mpfb')+'/data/targets/**/'+n+'.target.gz',recursive=True); assert r,n; return r[0]
    def baju(s,grup,syarat,tebal,m,solid=.006,sub=1,bentuk=None):
        """Pakaian dari permukaan tubuh; bobot tulang ikut sehingga lentur bersama badan."""
        b=s.b; gi=s.grup[grup]; di=np.zeros(len(b.data.vertices),bool)
        for v in b.data.vertices: di[v.index]=any(g.group==gi for g in v.groups)
        F=[p.vertices[:] for p in b.data.polygons if all(di[i] for i in p.vertices) and all(syarat(s.P[i]) for i in p.vertices)]
        pakai=sorted({i for f in F for i in f}); no={i:k for k,i in enumerate(pakai)}; P=s.P[pakai].copy(); f=[[no[i] for i in q] for q in F]
        o=objek('baju',P,f,m); me=o.data; me.update(); n=np.array([v.normal for v in me.vertices]); Q=P+n*(np.array([tebal(p) for p in P])[:,None] if callable(tebal) else tebal)
        if bentuk: Q=np.array([bentuk(p) for p in Q])
        for v,q in zip(me.vertices,Q): v.co=q
        a=me.attributes.new('asal','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',Q.astype('f4').ravel())
        for g in b.vertex_groups:
            if g.name.startswith(('helper','joint')) or g.name in('body','Mid','Left','Right'): continue
        G={}
        for i in pakai:
            for g in b.data.vertices[i].groups: G.setdefault(g.group,[]).append((no[i],g.weight))
        bn={x.name for x in s.rig.data.bones}
        for g,l in G.items():
            nm=b.vertex_groups[g].name
            if nm in bn:
                x=o.vertex_groups.new(name=nm)
                for i,w in l: x.add([i],w,'REPLACE')
        o.parent=s.rig; md=o.modifiers.new('a','ARMATURE'); md.object=s.rig
        if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
        q=o.modifiers.new('t','SOLIDIFY'); q.thickness=solid; q.offset=1; return o
    def tempel(s,o,tulang):
        """Benda kaku menempel ke tulang, ditulis dalam posisi sebelum pose."""
        bpy.context.view_layer.update(); w=o.matrix_world.copy(); o.parent=s.rig; o.parent_type='BONE'; o.parent_bone=tulang; pb=s.rig.data.bones[tulang]; o.matrix_parent_inverse=(s.rig.matrix_world@pb.matrix_local@Matrix.Translation((0,pb.length,0))).inverted(); o.matrix_basis=w; return o
    def arah(s,n,d):
        bpy.context.view_layer.update(); p=s.rig.pose.bones[n]; q=(p.tail-p.head).normalized().rotation_difference(V(d).normalized()); M=p.matrix.copy(); t=M.translation.copy(); p.matrix=Matrix.Translation(t)@q.to_matrix().to_4x4()@Matrix.Translation(-t)@M
    def putar(s,n,e):
        bpy.context.view_layer.update(); p=s.rig.pose.bones[n]; M=p.matrix.copy(); t=M.translation.copy(); p.matrix=Matrix.Translation(t)@Euler([math.radians(x) for x in e]).to_matrix().to_4x4()@Matrix.Translation(-t)@M
    def lengan(s,x,atas,bawah,genggam=.0):
        s.arah(f'upperarm01.{x}',atas); s.arah(f'upperarm02.{x}',atas); s.arah(f'lowerarm01.{x}',bawah); s.arah(f'lowerarm02.{x}',bawah); s.arah(f'wrist.{x}',bawah)
        if genggam:
            for f in range(2,6):
                for k in range(1,4):
                    p=s.rig.pose.bones[f'finger{f}-{k}.{x}']; p.rotation_mode='XYZ'; p.rotation_euler[0]=genggam*(1.25 if k>1 else .9)
    def titik_wajah(s,x,z):
        """Titik permukaan wajah pada (x, z) dari depan."""
        if not hasattr(s,'_muka'):
            from mathutils.bvhtree import BVHTree
            gb=s.grup['body']; s._muka=np.array([v.index for v in s.b.data.vertices if any(g.group==gb for g in v.groups)]); di=set(s._muka.tolist())
            s._bvh=BVHTree.FromPolygons([tuple(p) for p in s.P],[tuple(p.vertices) for p in s.b.data.polygons if all(k in di for k in p.vertices)])
        h=s._bvh.ray_cast(V((x,-1.,z)),V((0,1,0)))[0]; return h if h else V((x,-.13,z))
    def kumis(s,m,kumis=True,janggut=0.,bawah=None,n=900,seed=1,panjang=1.):
        rng=random.Random(seed); j=s.tulang['jaw']; mu=s.mulut; A=[]
        if kumis:
            for i in range(n):
                sx=rng.choice((-1,1)); u=rng.random()**.8; x=sx*(.003+.021*u); z=mu+.0125-.005*u**2+rng.uniform(-.0035,.0035); p=s.titik_wajah(x,z); l=rng.uniform(.6,1.)*(.006+.017*u)*panjang; d=V((sx*(.5+.5*u),-.32,-.62-.2*u)).normalized(); A.append([p+V((0,.0015,0)),p+d*l*.5+V((0,-.002,0)),p+d*l+V((0,0,-l*.25))])
        for i in range(int(n*janggut*1.6)):
            u=rng.uniform(-1,1); x=.02*u; z=mu-.024-rng.random()*.022; p=s.titik_wajah(x,z); l=rng.uniform(.5,1.)*(.03+.055*janggut)*(1-.5*abs(u)); A.append([p+V((0,.001,0)),p+V((x*.15,-.012,-l*.45)),p+V((-x*.35,-.008,-l))])
        o=rambut(A,m); s.tempel(o,'head'); return o
    def alis(s,m,tebal=1.,turun=0.,n=420,seed=2):
        rng=random.Random(seed); e=s.tulang['eye.L'][1]; A=[]
        for sx in (-1,1):
            for i in range(n):
                u=rng.random(); x=sx*(.011+.040*u); z=e.z+.0165+.0075*math.sin(min(1,u*1.35)*1.9)-turun*(1-u)*.006+rng.uniform(-1,1)*.0032*tebal*(1-.65*u); p=s.titik_wajah(x,z); l=rng.uniform(.006,.010); A.append([p+V((0,.0004,0)),p+V((sx*l*.55,-.0014,l*(.35-.45*u))),p+V((sx*l,-.0006,l*(.2-.6*u)))])
        o=rambut(A,m,.00035); s.tempel(o,'head'); return o
    @property
    def mulut(s): return s.tulang['oris05'][1].z*.5+s.tulang['oris01'][1].z*.5 if 'oris05' in s.tulang else s.tulang['jaw'][1].z
