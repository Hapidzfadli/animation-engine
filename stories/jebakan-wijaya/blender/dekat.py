import sys
src,t,ekor=sys.argv[1],float(sys.argv[2]),sys.argv[3:]
import re
c=open(src).read().replace("simpan_atau_gambar(","_nm=("); sys.argv=['x','1']; exec(c)
s.frame_set(int(t*30)+1); bpy.context.view_layer.update()
n,b,dx,dy,dz,lens=ekor[0],ekor[1],*map(float,ekor[2:6]); rg=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name.startswith(n)][0]
p=(rg.matrix_world@rg.pose.bones[b].matrix).translation; s.render.resolution_x,s.render.resolution_y=600,600; s.cycles.samples=24; s.compositing_node_group=None; k=kamera(p+V((dx,dy,dz)),p,lens); s.render.use_motion_blur=False; render(ekor[6])
