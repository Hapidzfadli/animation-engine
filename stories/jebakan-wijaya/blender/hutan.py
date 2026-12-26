from dasar import *
import random,numpy as np
TX=lambda n,k:next(R+f'ph/{n}/textures/'+f for f in sorted(os.listdir(R+f'ph/{n}/textures')) if k in f)
def pbr(n,skala,warna=(1,1,1),disp=.0,koor='Object',basah=0.,tri=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; c=N.new('ShaderNodeTexCoord'); p=N.new('ShaderNodeMapping'); p.inputs[3].default_value=(skala,)*3; L.new(c.outputs[koor],p.inputs[0])
    def t(k,cs):
        i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX(n,k),check_existing=True); i.image.colorspace_settings.name=cs
        if tri: i.projection='BOX'; i.projection_blend=.3
        L.new(p.outputs[0],i.inputs[0]); return i.outputs[0]
    k=N.new('ShaderNodeMix'); k.data_type='RGBA'; k.blend_type='MULTIPLY'; k.inputs['Factor'].default_value=1; k.inputs['B'].default_value=(*warna,1); L.new(t('diff','sRGB'),k.inputs['A']); L.new(k.outputs['Result'],b.inputs['Base Color'])
    r=N.new('ShaderNodeMath'); r.operation='MULTIPLY'; r.inputs[1].default_value=1-basah; L.new(t('rough','Non-Color'),r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
    u=N.new('ShaderNodeBump'); u.inputs['Distance'].default_value=.05; L.new(t('disp','Non-Color'),u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal']); return m
def tinggi(x,y): return .16*math.sin(x*.55+1.)*math.cos(y*.43)+.07*math.sin(x*1.7+y*1.1)+.05*max(0,abs(x)-1.6)**1.5
def tanah():
    n=170; w=46; v=[];f=[]
    for j in range(n+1):
        for i in range(n+1): x=(i/n-.5)*w; y=(j/n)*w*1.3-12; v.append((x,y,tinggi(x,y)))
    f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    me=bpy.data.meshes.new('t'); me.from_pydata(v,[],f); me.materials.append(pbr('brown_mud_leaves_01',.42,(.8,.75,.7),basah=.35)); [setattr(p,'use_smooth',True) for p in me.polygons]
    o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); return o
def batang_mesh(seed):
    r=random.Random(seed); n=72; H=15; m=60; v=[]; ban=[(r.uniform(0,6.28),r.uniform(.5,1.2)) for _ in range(6)]; ph=[r.uniform(0,6.28) for _ in range(8)]
    for j in range(m+1):
        z=H*(j/m)**1.7; 
        for i in range(n):
            a=i*2*math.pi/n; q=.40*(1-.28*z/H); q+=sum(k*.62*math.exp(-z/.75)*max(0,math.cos(a-b))**14 for b,k in ban); q+=.03*math.sin(a*5+ph[0]+z*.6)+.02*math.sin(a*11+ph[1]+z*1.4)+.018*math.sin(a*3+z*2.1+ph[2])
            v.append((q*math.cos(a)+.12*math.sin(z*.4+ph[3]),q*math.sin(a)+.12*math.sin(z*.33+ph[4]),z-.5))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]; me=bpy.data.meshes.new('b'); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; return me
def tebar(ob,titik,r,sk=(1,1.6),miring=.12):
    for x,y in titik:
        o=bpy.data.objects.new('d',r.choice(ob).data); bpy.context.scene.collection.objects.link(o); s=r.uniform(*sk); o.scale=(s,)*3; o.location=(x,y,tinggi(x,y)-.02); o.rotation_euler=(r.uniform(-miring,miring),r.uniform(-miring,miring),r.uniform(0,6.28))
def ambil_pilih(n,cocok):
    o=ambil(n); p=[]
    for x in o:
        if x.type=='MESH' and cocok(x.name): p.append(x)
        else: bpy.data.objects.remove(x)
    for x in p: bpy.context.scene.collection.objects.unlink(x)
    return p
def sulur(r,x,y,z,m):
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='3D'; c.bevel_depth=r.uniform(.007,.02); s=c.splines.new('BEZIER'); s.bezier_points.add(3); x2,y2=x+r.uniform(-3,3),y+r.uniform(-1,2)
    for i,b in enumerate(s.bezier_points): u=i/3; b.co=(x+(x2-x)*u,y+(y2-y)*u,z-4*u*(1-u)*r.uniform(.8,2.2)+r.uniform(-.1,.1)); b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(m); o=bpy.data.objects.new('s',c); bpy.context.scene.collection.objects.link(o)
def hutan(seed=1,jalur=1.7,kosong=lambda x,y:False):
    r=random.Random(seed); tanah(); kb=pbr('bark_brown_02',.55,(.62,.62,.52),tri=True,basah=.2); kw=pbr('bark_willow_02',.5,(.55,.6,.45),tri=True,basah=.2); bt=[batang_mesh(i) for i in range(5)]
    for i,b in enumerate(bt): b.materials.append(kb if i%2 else kw)
    ps=[]
    for _ in range(2500):
        x,y=r.uniform(-17,17),r.uniform(-2,40)
        if abs(x)<jalur+.7+y*.02 or kosong(x,y) or any((x-a)**2+(y-b)**2<(1.7+.04*y)**2 for a,b in ps): continue
        ps.append((x,y))
        if len(ps)>85: break
    for x,y in ps:
        o=bpy.data.objects.new('p',r.choice(bt)); bpy.context.scene.collection.objects.link(o); s=r.uniform(.45,1.15); o.scale=(s,s,1.); o.location=(x,y,tinggi(x,y)); o.rotation_euler=(r.uniform(-.07,.07),r.uniform(-.07,.07),r.uniform(0,6.28))
    tt=lambda n,x0,x1,y0,y1:[(sx*r.uniform(x0,x1),r.uniform(y0,y1)) for sx in (-1,1) for _ in range(n)]
    pakis=ambil_pilih('fern_02',lambda n:True); s2=ambil_pilih('shrub_02',lambda n:n.endswith('LOD2') or 'LOD' not in n); s4=ambil_pilih('shrub_04',lambda n:n.endswith('LOD2') or 'LOD' not in n); rm=ambil_pilih('grass_medium_01',lambda n:n.endswith('LOD1')); ak=ambil_pilih('root_cluster_01',lambda n:True); bl=ambil_pilih('rock_moss_set_01',lambda n:'_rock0' in n); jt=ambil_pilih('tree_small_02',lambda n:n.endswith('LOD1') or 'LOD' not in n)
    print({k:[(o.name,len(o.data.polygons),[round(q,1) for q in o.dimensions]) for o in v][:4] for k,v in dict(s2=s2,s4=s4,rm=rm,ak=ak,bl=bl,jt=jt).items()})
    K=lambda l:[q for q in l if not kosong(*q)]
    tebar(pakis,K(tt(130,jalur*.75,7,-3,22)),r,(1.,2.3)); tebar(s2,K(tt(34,jalur+.2,9,-1,28)),r,(.9,1.9)); tebar(s4,K(tt(30,jalur+.1,9,-1,28)),r,(.9,1.9)); tebar(rm,K(tt(160,.5,6,-3,16)),r,(.8,1.8)); tebar(ak,[(x*.96,y-.3) for x,y in ps[:14]],r,(.8,1.3)); tebar(bl,K(tt(7,jalur+1.9,7,1,16)),r,(.6,1.2))
    for _ in range(150):                                              # kanopi daun menggantung
        x,y=r.uniform(-9,9),r.uniform(1.2,22); o=bpy.data.objects.new('d',r.choice(s2).data); bpy.context.scene.collection.objects.link(o); q=r.uniform(1.3,2.9); o.scale=(q,)*3; o.location=(x,y,r.uniform(3.4,7.5)+.12*y+max(0,1.2-abs(x))*1.0); o.rotation_euler=(r.uniform(2.2,4.0),r.uniform(-.6,.6),r.uniform(0,6.28))
    # serasah daun kering di tanah
    from kostum import mat
    for w in ((.16,.085,.03),(.10,.045,.02),(.13,.12,.035)):
        m,N_,L_,b_=mat('serasah'); b_.inputs['Base Color'].default_value=(*w,1); b_.inputs['Roughness'].default_value=.6; v=[];f=[]
        for _ in range(1500):
            x,y=r.gauss(0,2.6),r.uniform(-2.5,15); E_=Euler((r.gauss(0,.35),r.gauss(0,.35),r.uniform(0,6.28))).to_matrix(); q=r.uniform(.018,.045); i=len(v); v+=[V((x,y,tinggi(x,y)+.012))+E_@(V(d)*q) for d in ((0,-1.5,.1),(.45,-.5,.16),(.42,.6,.12),(0,1.5,.2),(-.42,.6,.12),(-.45,-.5,.16),(0,0,0))]; f+=[(i+a,i+c,i+6) for a,c in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,0))]
        me=bpy.data.meshes.new('serasah'); me.from_pydata([tuple(q) for q in v],[],f); me.materials.append(m); o=bpy.data.objects.new('serasah',me); bpy.context.scene.collection.objects.link(o)
    for _ in range(12): sulur(r,r.uniform(-7,7),r.uniform(1,18),r.uniform(3.2,6.5),kb)
def kabut(warna,mulai,panjang,pow_=1.,cahaya=None):
    """Kabut jarak + pendar cahaya di komposit."""
    s=bpy.context.scene; vl=s.view_layers[0]; vl.use_pass_mist=True; w=s.world.mist_settings; w.start=mulai; w.depth=panjang; w.falloff='LINEAR'
    t=bpy.data.node_groups.new('k','CompositorNodeTree'); s.compositing_node_group=t; t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); N,L=t.nodes,t.links; rl=N.new('CompositorNodeRLayers'); g=N.new('NodeGroupOutput')
    p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=pow_; L.new(rl.outputs['Mist'],p.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.93; L.new(p.outputs[0],q.inputs[0])
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; L.new(q.outputs[0],m.inputs['Factor']); L.new(rl.outputs['Image'],m.inputs['A']); m.inputs['B'].default_value=(*warna,1)
    gl=N.new('CompositorNodeGlare'); 
    try: gl.inputs['Type'].default_value='Bloom'; gl.inputs['Threshold'].default_value=1.6; gl.inputs['Strength'].default_value=.35; gl.inputs['Size'].default_value=.6
    except Exception as e: print('glare',e)
    L.new(m.outputs['Result'],gl.inputs['Image']); L.new(gl.outputs[0],g.inputs[0])
def tokoh(f,n,pos,arah=0.):
    with bpy.data.libraries.load(R+f'tk/{f}.blend') as (a,b): b.objects=a.objects
    rig=None
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o)
        if o.type=='ARMATURE': rig=o
    rig.location=(pos[0],pos[1],tinggi(*pos)); rig.rotation_euler=(0,0,arah); bpy.context.view_layer.update(); return Boneka(rig,arah)
class Boneka:
    """Pose tokoh dalam kerangka tubuhnya sendiri (depan = -y)."""
    def __init__(s,rig,arah): s.rig=rig
    def _g(s,n,Rm):
        bpy.context.view_layer.update(); p=s.rig.pose.bones[n]; M=p.matrix.copy(); t=M.translation.copy(); p.matrix=Matrix.Translation(t)@Rm.to_4x4()@Matrix.Translation(-t)@M
    def arah(s,n,d):
        bpy.context.view_layer.update(); p=s.rig.pose.bones[n]; s._g(n,(p.tail-p.head).normalized().rotation_difference(V(d).normalized()).to_matrix())
    def putar(s,n,x=0,y=0,z=0): s._g(n,Euler([math.radians(q) for q in (x,y,z)]).to_matrix())
    def lengan(s,x,atas,bawah,g=0.):
        for n in ('upperarm01','upperarm02'): s.arah(f'{n}.{x}',atas)
        for n in ('lowerarm01','lowerarm02','wrist'): s.arah(f'{n}.{x}',bawah)
        for f in range(2,6):
            for k in range(1,4): p=s.rig.pose.bones[f'finger{f}-{k}.{x}']; p.rotation_mode='XYZ'; p.rotation_euler[0]=g*(1.25 if k>1 else .9)
    def kaki(s,x,atas,bawah,telapak=None):
        for n in ('upperleg01','upperleg02'): s.arah(f'{n}.{x}',atas)
        for n in ('lowerleg01','lowerleg02'): s.arah(f'{n}.{x}',bawah)
        if telapak: s.arah(f'foot.{x}',telapak)
    def tangan(s,x):
        bpy.context.view_layer.update(); b=s.rig.pose.bones; return s.rig.matrix_world@((b[f'finger3-1.{x}'].tail+b[f'finger2-1.{x}'].head+b[f'finger1-3.{x}'].tail)/3)
    def napak(s):
        bpy.context.view_layer.update(); b=s.rig.pose.bones; z=min((s.rig.matrix_world@b[f'{n}.{x}'].tail).z for x in 'LR' for n in ('foot','toe2-3')); p=s.rig.location; s.rig.location.z+=tinggi(p.x,p.y)+.02-z; bpy.context.view_layer.update()
