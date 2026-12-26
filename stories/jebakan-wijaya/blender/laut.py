from dasar import *
import random
def nodes(m):
    m.use_nodes=True; return m.node_tree.nodes,m.node_tree.links
def laut(t,skala=3.2,ukuran=90,n=3,res=18,gelap=(.004,.03,.045),keruh=(.02,.16,.17),pusat=None):
    bpy.ops.mesh.primitive_plane_add(); o=bpy.context.object; md=o.modifiers.new('o','OCEAN'); md.geometry_mode='GENERATE'; md.repeat_x=md.repeat_y=n; md.spatial_size=ukuran; md.resolution=md.viewport_resolution=res
    md.wave_scale=skala; md.choppiness=1.35; md.wind_velocity=17; md.wave_scale_min=.02; md.time=t; md.use_normals=False; md.use_foam=True; md.foam_layer_name='foam'; md.foam_coverage=.12; md.random_seed=4; md.wave_alignment=.35; md.wave_direction=.5
    o.location=(-ukuran*n/2*0,0,0); bpy.ops.object.shade_smooth()
    m=bpy.data.materials.new('laut'); N,L=nodes(m); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.07; b.inputs['IOR'].default_value=1.33
    a=N.new('ShaderNodeAttribute'); a.attribute_name='foam'; g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
    r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=-1.5; r.inputs[2].default_value=skala*1.0; L.new(s.outputs['Z'],r.inputs[0])
    c=N.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs['A'].default_value=(*gelap,1); c.inputs['B'].default_value=(*keruh,1); L.new(r.outputs[0],c.inputs['Factor'])
    z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.6; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.72; L.new(g.outputs['Position'],z.inputs['Vector'])
    k=N.new('ShaderNodeMath'); k.operation='MULTIPLY_ADD'; k.inputs[1].default_value=1.0; L.new(a.outputs['Fac'],k.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[1].default_value=.62; L.new(z.outputs['Fac'],q.inputs[0]); L.new(q.outputs[0],k.inputs[2])
    # buih di sekeliling lambung (elips mengikuti objek 'pusat')
    if pusat is not None:
        tc=N.new('ShaderNodeTexCoord'); tc.object=pusat; sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); Z=lambda op,p,q=0.:(lambda n:(setattr(n,'operation',op),[L.new(v,n.inputs[i]) if not isinstance(v,(int,float)) else setattr(n.inputs[i],'default_value',v) for i,v in enumerate((p,q))],n.outputs[0])[-1])(N.new('ShaderNodeMath'))
        yy=Z('MULTIPLY',Z('ADD',sp.outputs[1],-1.),1/18.); xx=Z('MULTIPLY',sp.outputs[0],1/5.6); rr=Z('SQRT',Z('ADD',Z('MULTIPLY',xx,xx),Z('MULTIPLY',yy,yy))); mk=Z('MAXIMUM',Z('SUBTRACT',1.22,rr),0.); mk=Z('MINIMUM',Z('MULTIPLY',mk,1.3),.36); kk=k.outputs[0]; k=N.new('ShaderNodeMath'); k.operation='ADD'; L.new(kk,k.inputs[0]); L.new(mk,k.inputs[1])
    f=N.new('ShaderNodeMapRange'); f.inputs[1].default_value=.12; f.inputs[2].default_value=.55; L.new(k.outputs[0],f.inputs[0])
    d=N.new('ShaderNodeMix'); d.data_type='RGBA'; d.inputs['B'].default_value=(.72,.78,.8,1); L.new(c.outputs['Result'],d.inputs['A']); L.new(f.outputs[0],d.inputs['Factor']); L.new(d.outputs['Result'],b.inputs['Base Color'])
    h=N.new('ShaderNodeMapRange'); h.inputs[3].default_value=.06; h.inputs[4].default_value=.8; L.new(f.outputs[0],h.inputs[0]); L.new(h.outputs[0],b.inputs['Roughness'])
    y=N.new('ShaderNodeTexNoise'); y.inputs['Scale'].default_value=2.2; y.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],y.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.22; u.inputs['Distance'].default_value=.25; L.new(y.outputs['Fac'],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    o.data.materials.append(m); return o
def kain(warna,teks=None):
    m=bpy.data.materials.new('layar'); N,L=nodes(m); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.9
    c=N.new('ShaderNodeTexCoord'); z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=3; z.inputs['Detail'].default_value=10; w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=30; w.inputs['Distortion'].default_value=.4
    L.new(c.outputs['UV'],z.inputs[0]); L.new(c.outputs['UV'],w.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(*[x*.32 for x in warna],1); r.color_ramp.elements[1].color=(*warna,1); L.new(z.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.25; u.inputs['Distance'].default_value=.02; L.new(w.outputs['Fac'],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    tr=N.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs[0],tr.inputs[0]); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.3; L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0]); return m
def kayu(w=(.12,.065,.035)):
    m=bpy.data.materials.new('kayu'); N,L=nodes(m); b=N['Principled BSDF']; c=N.new('ShaderNodeTexCoord'); p=N.new('ShaderNodeMapping'); p.inputs[3].default_value=(9,9,1); z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=4; z.inputs['Detail'].default_value=9
    L.new(c.outputs['Object'],p.inputs[0]); L.new(p.outputs[0],z.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[x*.3 for x in w],1); r.color_ramp.elements[1].color=(*[x*1.6 for x in w],1); L.new(z.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.4; L.new(z.outputs['Fac'],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal']); return m
def batang(a,b,r,m,ind,r2=None):
    a,b=V(a),V(b); bpy.ops.mesh.primitive_cone_add(vertices=14,radius1=r,radius2=r2 or r,depth=(b-a).length,location=(a+b)/2); o=bpy.context.object; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent=ind; return o
def jung(warna=(.42,.13,.07)):
    """Kapal jung: lambung kayu pindaian, tiga tiang, layar berbilah bambu."""
    ob=ambil('dutch_ship_large_01'); ind=bpy.data.objects.new('jung',None); bpy.context.scene.collection.objects.link(ind)
    for o in ob:
        if o.name.endswith(('sails','rigging')): bpy.data.objects.remove(o)
        else: o.parent=ind
    K,B=kayu(),kayu((.3,.2,.1)); M=kain(warna)
    for y,z0,H,W,ay in ((-8.5,3.5,15.5,7.0,-.12),(1.0,3.5,20.5,9.0,0.),(9.0,6.0,12.0,5.2,.14)):
        batang((0,y,z0-3),(0,y+ay*H*.5,z0+H),.27,K,ind,.13)
        n=8; vs=[];uv=[];Y=lambda zz:y+ay*.5*(zz-z0)
        nx,nz=20,n*6
        P=lambda u,v:V(((u-.36)*W*(1-.22*v**2.2)+(.5*v*W*.1),Y(z0+2+v*(H-3))-.32-.95*math.sin(math.pi*u)*(1-.2*v)-.22*abs(math.sin(math.pi*n*v)),z0+2+v*(H-3)+(u-.36)*W*.17*(.25+v*1.1)))
        me=bpy.data.meshes.new('l'); me.from_pydata([P(i/nx,j/nz) for j in range(nz+1) for i in range(nx+1)],[],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)])
        ul=me.uv_layers.new()
        for l in me.loops: ul.data[l.index].uv=((l.vertex_index%(nx+1))/nx,(l.vertex_index//(nx+1))/nz)
        s=bpy.data.objects.new('layar',me); bpy.context.scene.collection.objects.link(s); s.parent=ind; me.materials.append(M)
        for p in me.polygons: p.use_smooth=True
        for j in range(n+1):                                  # bilah bambu
            q=[P(i/8,j/n) for i in range(9)]
            for a,b in zip(q,q[1:]): batang(a-V((0,.05,0)),b-V((0,.05,0)),.065,B,ind)
            batang(q[8],(0.6,y+3.2,z0+.5),.018,B,ind)          # tali kendali
        for s_ in (-1,1):
            for d in (-1.2,0,1.2): batang((3.3*s_,y+d,z0+.3),(0,Y(z0+H*.93),z0+H*.93),.03,K,ind)
    return ind
