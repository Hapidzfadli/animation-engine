from hutan import *
def berkas(r,n=9,warna=(1.,.78,.48),arah=(.45,.9,1.05),kuat=.5,area=((-4,5),(4,14)),lebar=(.12,.5)):
    """Berkas cahaya lembut menembus kanopi (bidang pendar bertepi halus)."""
    m=bpy.data.materials.new('sinar'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeBsdfTransparent'); a=N.new('ShaderNodeAddShader'); e.inputs[0].default_value=(*warna,1)
    c=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['UV'],s.inputs[0]); M=lambda op,x,y:(lambda q:(q.__setattr__('operation',op),[L.new(v,q.inputs[i]) if not isinstance(v,(int,float)) else q.inputs[i].__setattr__('default_value',v) for i,v in enumerate((x,y))],q.outputs[0])[-1])(N.new('ShaderNodeMath'))
    u=M('SINE',M('MULTIPLY',s.outputs[0],math.pi),0); u=M('POWER',u,2.5); v=M('MULTIPLY',M('SUBTRACT',1.,s.outputs[1]),1.); v=M('SINE',M('MULTIPLY',M('POWER',s.outputs[1],.6),math.pi),0); L.new(M('MULTIPLY',M('MULTIPLY',u,v),kuat),e.inputs[1]); L.new(e.outputs[0],a.inputs[0]); L.new(t.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0])
    d=V(arah).normalized(); sisi=d.cross(V((0,1,0))).normalized()
    for _ in range(n):
        p=V((r.uniform(*area[0]),r.uniform(*area[1]),0)); w=r.uniform(*lebar); a_,b_=p-d*.5,p+d*12; me=bpy.data.meshes.new('s'); me.from_pydata([a_-sisi*w*1.5,a_+sisi*w*1.5,b_+sisi*w,b_-sisi*w],[],[(0,1,2,3)]); ul=me.uv_layers.new(); [setattr(ul.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); ob=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(ob); ob.visible_shadow=False; ob.visible_diffuse=False; ob.visible_glossy=False
