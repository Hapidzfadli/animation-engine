import bpy,math,os,sys
from mathutils import Vector as V, Matrix, Euler
R=os.environ.get('BL_DIR',os.path.expanduser('~/bl'))+'/'
def bersih():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=40; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=24; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.04; s.cycles.sample_clamp_indirect=4
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'
    k_=float(os.environ.get('RES','.5')); s.render.resolution_x,s.render.resolution_y=int(1080*k_),int(1920*k_); s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('TH','4'))
    return s
def ambil(n):
    f=R+f'ph/{n}/{n}.blend'
    with bpy.data.libraries.load(f) as (a,b): b.objects=a.objects
    o=[x for x in b.objects if x]
    for x in o: bpy.context.scene.collection.objects.link(x)
    return o
def langit(hdr,kuat=1.,putar=0.):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links
    e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(R+f'ph/hdri/{hdr}.hdr'); m=n.new('ShaderNodeMapping'); c=n.new('ShaderNodeTexCoord'); m.inputs[2].default_value[2]=putar
    l.new(c.outputs['Generated'],m.inputs[0]); l.new(m.outputs[0],e.inputs[0]); l.new(e.outputs[0],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=kuat
def kamera(p,q,lens,fokus=None,f=4.):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); o.location=p; o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.clip_end=4000
    if fokus: c.dof.use_dof=True; c.dof.focus_distance=fokus; c.dof.aperture_fstop=f
    bpy.context.scene.camera=o; return o
def matahari(arah,kuat,warna=(1,1,1),sudut=.02):
    d=bpy.data.lights.new('s','SUN'); d.energy=kuat; d.color=warna; d.angle=sudut; o=bpy.data.objects.new('s',d); o.rotation_euler=V(arah).to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def render(n):
    s=bpy.context.scene; s.render.filepath=R+f'out/{n}.png'; bpy.ops.render.render(write_still=True)
