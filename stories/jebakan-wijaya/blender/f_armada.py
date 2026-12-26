from film import *
import laut as LT
N=100; s=bersih(); rr=random.Random(4); T0=3.0
langit('kloofendal_overcast_puresky',.2,2.4); NN=s.world.node_tree.nodes; L=s.world.node_tree.links
g=NN.new('ShaderNodeGamma'); g.inputs[1].default_value=2.6; e=[n for n in NN if n.type=='TEX_ENVIRONMENT'][0]; L.new(e.outputs[0],g.inputs[0]); h=NN.new('ShaderNodeMix'); h.data_type='RGBA'; h.blend_type='MULTIPLY'; h.inputs['Factor'].default_value=1; h.inputs['B'].default_value=(.62,.86,1.1,1); L.new(g.outputs[0],h.inputs['A']); L.new(h.outputs['Result'],NN['Background'].inputs[0])
matahari((.8,.75,.42),3.4,(1,.74,.44),.16); matahari((-.8,-.5,.9),.35,(.55,.75,1),.6)
k=LT.jung(); k.rotation_mode='XYZ'
o=LT.laut(T0,4.6,110,3,18,(.003,.02,.028),(.02,.13,.13),pusat=k); md=o.modifiers[0]
for f in (1,N+1): md.time=T0+(f-1)/FPS*.85; md.keyframe_insert('time',frame=f)
def linear(ob):
    ad=ob.animation_data
    for la in ad.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for q in fc.keyframe_points: q.interpolation='LINEAR'
linear(o)
# kru di geladak
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); kr=[]
lb=[x for x in bpy.data.objects if x.parent==k and 'hull' in x.name][0]
def dek(x,y):
    ok,p,n,_=lb.ray_cast(V((x,y,9.)),V((0,0,-1))); return p.z if ok else None
SG=Klip(C_('77_03'),.75,8.).hadap('x')
for i,(f,x,y,a) in enumerate((('m3',-1.6,2.2,-.9),('m4',.9,3.6,.3),('m5',-1.9,-1.6,-1.3),('m3',1.7,-.6,1.),('m4',-1.2,5.2,-.5),('m5',.4,-9.6,.2),('m3',-1.3,-10.2,-.8),('m4',-2.1,.4,-1.4),('m5',1.4,-10.6,.6))):
    z=dek(x,y); print('dek',x,y,z)
    if z is None: continue
    A=Aktor(f)
    for q in range(0,N+8,8):
        A.last={}; A.pose(SG,SG.di((i*.7+q/FPS*.9)%7),(0,0),0.,lambda *_:0.); A.akar.z-=.10; A.fk(); A.tekuk('L',.8); A.tekuk('R',.8); A.kunci(q+1)
    A.rig.rotation_mode='XYZ'; A.rig.parent=k; A.rig.location=(x,y,z); A.rig.rotation_euler=(0,0,a)
# panji di tiang utama, dikibarkan angin
bn=[];bf=[];nx=30
for i in range(nx+1):
    for j in range(5): bn.append((.05+i*.13,1.0,24.6-j*.28*(1-.35*i/nx)-.14*.35*4*i/nx/2))
bf=[(i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1) for i in range(nx) for j in range(4)]; pj=objek('panji',bn,bf,LT.kain((.5,.03,.02))); pj.parent=k
for kn in range(2): pass
w=pj.modifiers.new('w','WAVE'); w.use_x=True; w.use_y=False; w.height=.30; w.width=1.1; w.narrowness=1.6; w.speed=.16; w.time_offset=-200; w.use_normal=True
def salin(ind,p,r,sk=1.):
    e=bpy.data.objects.new('s',None); s.collection.objects.link(e)
    for q in [q for q in bpy.data.objects if q.parent==ind and q.type!='ARMATURE']: c=q.copy(); s.collection.objects.link(c); c.parent=e
    e.location=p; e.rotation_euler=r; e.scale=(sk,)*3; return e
K=[(k,(.6,2,-1.7),.62,1.)]
for p,z in (((-20,38,-1.),.8),((23,52,-1.),.5),((-3,78,-1.5),.7),((-38,92,-1.5),.6),((40,105,-1.5),.6),((14,130,-1.5),.7),((-22,150,-1.5),.6),((62,140,-1.5),.6),((-62,130,-1.5),.7)): K.append((salin(k,p,(0,0,z)),p,z,1.))
# apung: baca tinggi ombak di bawah tiap kapal
from mathutils.kdtree import KDTree
hs={i:[] for i in range(len(K))}; F=list(range(1,N+8,6)); off=[V((x,y,0)) for x in(-3,0,3) for y in(-12,-6,0,6,12)]
for f in F:
    s.frame_set(f); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.data; X=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',X); X=X.reshape(-1,3); X=X@np.array(o.matrix_world.to_3x3(),'f4').T+np.array(o.matrix_world.translation,'f4')
    if f==1: print('laut',len(X),X.min(0),X.max(0))
    for i,(e_,p,z,_) in enumerate(K):
        R3=Matrix.Rotation(z,3,'Z'); a=[]; near=X[(abs(X[:,0]-p[0])<20)&(abs(X[:,1]-p[1])<20)]
        for d in off:
            q=R3@d; D=(near[:,0]-p[0]-q.x)**2+(near[:,1]-p[1]-q.y)**2; a.append(near[np.argpartition(D,6)[:6],2].mean() if len(near)>10 else 0.)
        a=np.array(a); hs[i].append((a.mean(),(a[[4,9,14]].mean()-a[[0,5,10]].mean())/24,(a[10:].mean()-a[:5].mean())/6))
ps=[]
for i,(e_,p,z,_) in enumerate(K):
    H=np.array(hs[i]); H=np.stack([np.convolve(np.pad(H[:,c],1,'edge'),[.25,.5,.25],'valid') for c in range(3)],1)
    for j,f in enumerate(F):
        a=H[j]; e_.location=(p[0],p[1],p[2]+a[0]*.75); e_.rotation_euler=(math.atan(a[1])*1.15+.03,-math.atan(a[2])*.55-.05,z); e_.keyframe_insert('location',frame=f); e_.keyframe_insert('rotation_euler',frame=f)
    if i==0: ps=H; print('pitch',np.round(np.degrees(np.arctan(H[:,1])),1),'z',np.round(H[:,0],2))
# maju pelan: gerak relatif lewat kamera saja. Percikan haluan
air=bpy.data.materials.new('air'); air.use_nodes=True; b=air.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.78,.86,.9,1); b.inputs['Roughness'].default_value=.25; b.inputs['Alpha'].default_value=.6
def pecah(ind,t0,n,kuat,sisi=(-1,1),y=-13.6):
    s.frame_set(int(t0*FPS)+1); M=ind.matrix_world.copy(); P=[];W=[];U=[]
    for _ in range(n):
        sx=rr.choice(sisi); u=rr.random(); q=V((sx*(.7+2.6*u+rr.gauss(0,.25)),y+7.5*u+rr.gauss(0,.4),1.9+rr.uniform(-.5,.4))); P.append(M@q); h=rr.random()**.7; W.append(M.to_3x3()@V((sx*rr.uniform(1.2,5.5)*(.5+h),rr.uniform(-1.6,3.5),0))+V((0,0,kuat*h*(1-.55*u)*rr.uniform(.7,1.1)))); U.append(rr.choice((.008,.012,.02,.035,.05))*rr.uniform(.6,1.2))
    percik(P,W,U,air,t0,N,9.8,2.2,'tetes',.55)
for t0,n,kk in ((0.,9000,7.5),(.55,9000,8.5),(1.25,16000,12.5),(1.45,9000,10.),(2.3,14000,11.5),(2.5,7000,9.)): pecah(k,t0,n,kk)
for i in(1,2): pecah(K[i][0],.4,5000,9.); pecah(K[i][0],1.9,5000,10.)
P=[V((rr.uniform(-34,40),rr.uniform(-24,70),rr.uniform(0,3.5))) for _ in range(9000)]; percik(P,[V((rr.uniform(5,9),rr.uniform(-1,2),rr.uniform(-.4,1.2))) for _ in P],[rr.uniform(.006,.022) for _ in P],air,0,N,.6,9,'tetes',0)
# hujan: enam pola bergantian tiap frame, goresannya searah
mh=bpy.data.materials.new('hj'); mh.use_nodes=True; bb=mh.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value=(.8,.88,.95,1); bb.inputs['Alpha'].default_value=.15; HJ=[]
for v in range(6):
    c=bpy.data.curves.new('h','CURVE'); c.dimensions='3D'; c.bevel_depth=.004; c.bevel_resolution=0
    for _ in range(2300):
        y=rr.uniform(4,46); q=V((rr.uniform(-1,1)*(y+2)*.42,y,rr.uniform(-.9,.9)*(y+2)*.75)); l=V((.11,.02,-.78))*rr.uniform(.6,1.25); z=c.splines.new('POLY'); z.points.add(1); z.points[0].co=(*q,1); z.points[1].co=(*(q+l),1)
    c.materials.append(mh); ob=bpy.data.objects.new('h',c); s.collection.objects.link(ob); HJ.append(ob)
for f in range(1,N+2):
    for v,ob in enumerate(HJ): ob.hide_render=(f%6!=v); ob.keyframe_insert('hide_render',frame=f)
# kilat
MK=bpy.data.materials.new('kilat'); MK.use_nodes=True; bb=MK.node_tree.nodes['Principled BSDF']; bb.inputs['Emission Color'].default_value=(.72,.84,1,1); bb.inputs['Emission Strength'].default_value=60
def kilat(p,q,t,D,n=0):
    pts=[V(p)]; m_=22
    for i in range(1,m_): u=i/m_; pts.append(V(p).lerp(V(q),u)+V((rr.uniform(-1,1),0,rr.uniform(-.5,.5)))*(V(q)-V(p)).length*.035)
    pts.append(V(q)); c=bpy.data.curves.new('k','CURVE'); c.dimensions='3D'; c.bevel_depth=t; z=c.splines.new('POLY'); z.points.add(len(pts)-1)
    for a,b_ in zip(z.points,pts): a.co=(*b_,1)
    c.materials.append(MK); ob=bpy.data.objects.new('k',c); s.collection.objects.link(ob); D.append(ob)
    if n<2:
        for i in rr.sample(range(4,m_-2),4-n): kilat(pts[i],pts[i]+V((rr.uniform(-1,1)*32,0,-rr.uniform(14,40)))*(1-.45*n),t*.45,D,n+1)
ls=bpy.data.lights.new('kl','SUN'); ls.color=(.7,.83,1); ls.angle=.1; lo=bpy.data.objects.new('kl',ls); lo.rotation_euler=V((.25,.8,.75)).to_track_quat('Z','Y').to_euler(); s.collection.objects.link(lo)
nyala={}
for (p,q),fr in ((((-75,235,230),(-60,235,2)),(34,35,38,39,40)),(((-20,235,215),(-34,235,2)),(77,78,81,82))):
    D=[]; kilat(p,q,.40,D)
    for ob in D:
        for f in range(1,N+2): ob.hide_render=f not in fr; ob.keyframe_insert('hide_render',frame=f)
    for f in fr: nyala[f]=1.
bg=NN['Background'].inputs[1]
for f in range(1,N+2):
    v=nyala.get(f,0.); 
    if not v: v=.35*(nyala.get(f-1,0))+.12*nyala.get(f-2,0)
    ls.energy=7.*v; ls.keyframe_insert('energy',frame=f); bg.default_value=.2*(1+1.1*v); bg.keyframe_insert('default_value',frame=f)
kabut((.075,.105,.125),34,230,.9); s.view_settings.exposure=.62; s.cycles.sample_clamp_direct=8
# kamera: menyusur ombak lalu naik ke layar
km,_=kamera_gerak(N,[(0,(17.,-27.,2.7),.8),(.9,(13.,-28.5,2.7)),(1.9,(4.,-32.,5.2)),(3.3,(-5.,-33.5,10.4))],[(0,(5.8,-3,6.6)),(.9,(4.6,-2,7.6)),(1.9,(3.0,1,9.8)),(3.3,(1.6,3,11.4))],[(0,23),(1.9,24),(3.3,26)],[(0,27),(3.3,33)],8.,tangan=.05,miring=[(0,-5),(1.2,3.5),(2.2,-2.),(3.3,1.)],guncang=((1.28,.10,.18),))
for ob in HJ: ob.parent=km; ob.rotation_euler=(-math.pi/2,0,0)
siap(N,.4); simpan_atau_gambar('armada')
