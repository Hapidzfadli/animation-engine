import bpy,sys,numpy as np
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s=bpy.context.scene; n=s.frame_end
rg=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.parent is None]; TL=['head','wrist.L','wrist.R','foot.L','foot.R','spine03']; D={}; kam=[]; arah=[]
for o in bpy.data.objects:                                   # percepat: bagian berat dimatikan
    if o.type in('MESH','CURVE'): o.hide_viewport=True
for f in range(1,n+1):
    s.frame_set(f); k=s.camera.matrix_world; kam.append(k.translation[:]); arah.append((k.to_3x3()@V((0,0,-1)))[:])
    for o in rg:
        for b in TL: D.setdefault((o.name,b),[]).append((o.matrix_world@(o.pose.bones[b].tail if 'foot' in b else o.pose.bones[b].head))[:])
def lompat(X,nm,batas):
    X=np.array(X); a=np.linalg.norm(X[2:]-2*X[1:-1]+X[:-2],axis=1); i=int(a.argmax()); print(f'{nm:24s} percepatan maks {a.max()*100:6.1f} cm/f2 di {(i+1)/30:.2f}s, median {np.median(a)*100:.2f}', '<<<' if a.max()>batas else '')
lompat(kam,'KAMERA',.25); an=np.degrees(np.arccos(np.clip((np.array(arah[1:])*np.array(arah[:-1])).sum(1),-1,1))); print('putar kamera maks/frame',an.max().round(2),'lompatan putar',abs(np.diff(an)).max().round(2)); v=np.linalg.norm(np.diff(np.array(kam),axis=0),axis=1); print('kecepatan kamera maks cm/f',(v.max()*100).round(1),'frame diam (<0,4 cm/f)',int((v<.004).sum()),'/',n)
for (o,b),X in D.items():
    if b in('head','spine03','wrist.L','wrist.R'): 
        Y=np.array(X); a=np.linalg.norm(Y[2:]-2*Y[1:-1]+Y[:-2],axis=1).max()
        if a>.07: lompat(X,o+' '+b,.09)
sl=[]
for o in rg:
    for x in'LR':
        Y=np.array(D[(o.name,f'foot.{x}')]); w=np.linalg.norm(np.diff(Y[:,:2],axis=0),axis=1); z=np.minimum(Y[1:,2],Y[:-1,2]); r=np.array([abs(Y[max(0,i-3):i+4,2].min()-Y[i,2])<.004 for i in range(1,len(Y))]); u=w[(w<.03)&r]
        sl.append((o.name+x,round(float(np.median(u))*100,2) if len(u) else None,int(((w>.006)&(w<.03)&r).sum())))
print('selip telapak (cm/f median, jumlah frame selip 0,6-3cm):',sl)
