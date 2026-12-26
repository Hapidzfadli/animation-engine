from tokoh import *
q,i=sys.argv[1],int(sys.argv[2]); s=bersih(); H,T,U=mpfb(); o=mongol(H,T,U,i) if q=='m' else jawa(H,T,U,i,q=='w')
o.rig.name=f'T_{q}{i}'
import glob
for n,b in (('senyum','mouth-corner-puller'),('alisturun','eyebrows-left-down'),('alisturun2','eyebrows-right-down'),('pejamL','eye-left-closure'),('pejamR','eye-right-closure'),('buka','mouth-open'),('belalakL','eye-left-opened-up'),('belalakR','eye-right-opened-up'),('alisnaikL','eyebrows-left-up'),('alisnaikR','eyebrows-right-up')):
    f=[x for x in glob.glob(R+'mpfb_src/data/targets/expression/units/asian/*.gz') if '/'+b+'.target' in x][0]; T.load_target(o.b,f,weight=0.,name=n)
print('KUNCI',[k.name for k in o.b.data.shape_keys.key_blocks if k.value==0])
o.b.name=f'B_{q}{i}'
for x in bpy.data.objects: 
    if x.parent is None and x!=o.rig: print('YATIM',x.name)
os.makedirs(R+'tk',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=R+f'tk/{q}{i}.blend',compress=True)
