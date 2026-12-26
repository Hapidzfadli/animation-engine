from laut import *
from hutan import kabut
s=bersih(); langit('kloofendal_overcast_puresky',.2,2.4); N=s.world.node_tree.nodes; L=s.world.node_tree.links
g=N.new('ShaderNodeGamma'); g.inputs[1].default_value=2.6; e=[n for n in N if n.type=='TEX_ENVIRONMENT'][0]; L.new(e.outputs[0],g.inputs[0]); h=N.new('ShaderNodeMix'); h.data_type='RGBA'; h.blend_type='MULTIPLY'; h.inputs['Factor'].default_value=1; h.inputs['B'].default_value=(.62,.86,1.1,1); L.new(g.outputs[0],h.inputs['A']); L.new(h.outputs['Result'],N['Background'].inputs[0])
matahari((.8,.75,.42),4.6,(1,.74,.44),.04); matahari((-.8,-.5,.9),.35,(.55,.75,1),.6)
laut(3.4,4.6,110,3,18,(.003,.02,.028),(.02,.13,.13)); 
k=jung(); k.rotation_euler=(.10,-.11,.62); k.location=(.6,2,-1.7)
def salin(ind,p,r,sk=1.):
    e=bpy.data.objects.new('s',None); bpy.context.scene.collection.objects.link(e)
    for o in [o for o in bpy.data.objects if o.parent==ind]: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.parent=e
    e.location=p; e.rotation_euler=r; e.scale=(sk,)*3
rr=random.Random(4)
for p,z in (((-20,38,-.5),.8),((23,52,0),.5),((-3,78,-1),.7),((-38,92,-1),.6),((40,105,-1),.6),((14,130,-1),.7),((-22,150,-1),.6)): salin(k,p,(rr.uniform(-.08,.08),rr.uniform(-.1,.1),z))
# cipratan ombak pecah di haluan + hujan
m=bpy.data.materials.new('air'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.75,.83,.86,1); b.inputs['Roughness'].default_value=.25; b.inputs['Alpha'].default_value=.55
def titik(P,R):
    v=[];f=[]
    for p,q in zip(P,R):
        i=len(v); v+=[p+V(d)*q for d in ((1,0,0),(-.5,.8,0),(-.5,-.8,0),(0,0,1.4),(0,0,-1.1))]; f+=[(i+a,i+c,i+d) for a,c,d in ((0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4))]
    me=bpy.data.meshes.new('c'); me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(o)
P=[];Q=[]; D=k.matrix_basis.to_3x3()
for _ in range(26000):
    sx=rr.choice((-1,-1,-1,1)); u=rr.random()**1.6; y=rr.uniform(-1,1); h=rr.random()**1.7; t=rr.random(); q=V((sx*(1.2+4.2*h**.5*(.4+t)+u*1.2),14.2-7*u*rr.random()-2*h,0.2+5.2*h*(1-u)*rr.random()**.4)); P.append(k.matrix_basis@q); Q.append(rr.uniform(.006,.038)*(1.2-h))
titik(P,Q)
hj=[]; 
for _ in range(2600):
    y=rr.uniform(-28,14); q=V((rr.uniform(-1,1)*(y+34)*.42,y,rr.uniform(0,30))); hj.append((q,q+V((.10,.02,-.75))*rr.uniform(.6,1.2)))
# kilat bercabang di balik armada
def kilat(p,q,t,n=0):
    pts=[V(p)]; m_=14
    for i in range(1,m_): u=i/m_; pts.append(V(p).lerp(V(q),u)+V((rr.uniform(-1,1),0,rr.uniform(-.5,.5)))*(V(q)-V(p)).length*.05)
    pts.append(V(q)); c=bpy.data.curves.new('k','CURVE'); c.dimensions='3D'; c.bevel_depth=t; z=c.splines.new('POLY'); z.points.add(len(pts)-1)
    for a,b_ in zip(z.points,pts): a.co=(*b_,1)
    c.materials.append(MK); o=bpy.data.objects.new('k',c); bpy.context.scene.collection.objects.link(o)
    if n<2:
        for i in rr.sample(range(3,m_-1),3): kilat(pts[i],pts[i]+V((rr.uniform(-1,1)*34,0,-rr.uniform(16,40)))*(1-.45*n),t*.45,n+1)
MK=bpy.data.materials.new('kilat'); MK.use_nodes=True; bb=MK.node_tree.nodes['Principled BSDF']; bb.inputs['Emission Color'].default_value=(.72,.84,1,1); bb.inputs['Emission Strength'].default_value=60
kilat((30,190,150),(38,190,3),.38)
c=bpy.data.curves.new('h','CURVE'); c.dimensions='3D'; c.bevel_depth=.0045; c.bevel_resolution=0
for a,b_ in hj: z=c.splines.new('POLY'); z.points.add(1); z.points[0].co=(*a,1); z.points[1].co=(*b_,1)
mh=bpy.data.materials.new('hj'); mh.use_nodes=True; bb=mh.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value=(.8,.88,.95,1); bb.inputs['Alpha'].default_value=.28; c.materials.append(mh); o=bpy.data.objects.new('h',c); bpy.context.scene.collection.objects.link(o)
kabut((.075,.105,.125),30,210,.9)
kamera((-10,-31,3.4),(.6,2,9.4),25); s.view_settings.exposure=.6; render('badai')
