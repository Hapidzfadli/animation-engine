from tokoh import *
q,i=sys.argv[1],int(sys.argv[2]); s=bersih(); H,T,U=mpfb(); o=mongol(H,T,U,i) if q=='m' else jawa(H,T,U,i,q=='w')
o.rig.name=f'T_{q}{i}'; 
for x in bpy.data.objects: 
    if x.parent is None and x!=o.rig: print('YATIM',x.name)
os.makedirs(R+'tk',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=R+f'tk/{q}{i}.blend',compress=True)
