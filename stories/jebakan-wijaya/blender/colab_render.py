import bpy,sys,time,os
n=sys.argv[-1]; s=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences
if not os.environ.get('UJI'):
    p.compute_device_type='OPTIX'; p.get_devices(); ada=False
    for d in p.devices: d.use=d.type=='OPTIX'; ada|=d.use; print('ALAT',d.type,d.name,d.use,flush=True)
    if not ada: print('BATAL_TANPA_GPU',flush=True); os._exit(3)
    s.cycles.device='GPU'
s.render.threads_mode='AUTO'; s.cycles.samples=int(os.environ.get('SPP','64')); s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02
s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
try: s.cycles.denoising_use_gpu=True
except Exception as e: print(e)
s.render.use_persistent_data=True; s.render.resolution_percentage=int(os.environ.get('PCT','100')); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='8'; s.render.image_settings.compression=15
F=eval(os.environ['F']) if os.environ.get('F') else range(s.frame_start,s.frame_end+1); os.makedirs(f'f/{n}',exist_ok=True)
for f in F:
    q=f'f/{n}/{f:04d}.png'
    if os.path.exists(q): continue
    t=time.time(); s.frame_set(f); s.render.filepath=os.path.abspath(q); bpy.ops.render.render(write_still=True); print('FRAME',n,f,round(time.time()-t,1),flush=True)
print('SELESAI',n,flush=True)
