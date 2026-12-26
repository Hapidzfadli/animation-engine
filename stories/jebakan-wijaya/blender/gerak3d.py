"""Pindahkan rekaman gerak (BVH) ke rangka MPFB, plus IK tangan/kaki. Semua dibakar jadi keyframe."""
from hutan import *
from mathutils import Quaternion as Q
KE=Matrix(((1,0,0),(0,0,-1),(0,1,0)))                        # BVH (Y atas, hadap +Z) -> Blender (Z atas, hadap -Y)
def bvh(f):
    t=open(f).read().split('MOTION'); J=[]; tum=[]
    for l in t[0].splitlines():
        k=l.split()
        if not k: continue
        if k[0] in('ROOT','JOINT'): J.append(dict(n=k[1],p=tum[-1] if tum else -1,o=None,c=[])); cur=len(J)-1
        elif k[0]=='End': cur=-9
        elif k[0]=='{': tum.append(cur)
        elif k[0]=='}': tum.pop()
        elif k[0]=='OFFSET' and tum[-1]!=-9: J[tum[-1]]['o']=V([float(x) for x in k[1:4]])
        elif k[0]=='CHANNELS': J[tum[-1]]['c']=k[2:]
    L=t[1].strip().splitlines(); dt=float(L[1].split()[-1]); return J,dt,[ [float(x) for x in l.split()] for l in L[2:] ]
def dunia(J,fr):
    i=0; Rr=[];P=[]
    for j in J:
        R=Q(); off=j['o'].copy()
        for c in j['c']:
            v=fr[i]; i+=1
            if c.endswith('position'): off['XYZ'.index(c[0])]=v
            else: R=R@Q(('XYZ'.index(c[0])==0,'XYZ'.index(c[0])==1,'XYZ'.index(c[0])==2),math.radians(v))
        if j['p']<0: Rr.append(R);P.append(off)
        else: q=Rr[j['p']]; P.append(P[j['p']]+q@off); Rr.append(q@R)
    return Rr,P
PETA={'root':'Hips','spine05':'LowerBack','spine04':'LowerBack','spine03':'Spine','spine02':'Spine','spine01':'Spine1','neck01':'Neck','neck02':'Neck1','neck03':'Neck1','head':'Head'}
for a,b in(('L','Left'),('R','Right')):
    PETA.update({f'upperleg01.{a}':b+'UpLeg',f'upperleg02.{a}':b+'UpLeg',f'lowerleg01.{a}':b+'Leg',f'lowerleg02.{a}':b+'Leg',f'foot.{a}':b+'Foot',f'clavicle.{a}':b+'Shoulder',f'shoulder01.{a}':b+'Shoulder',f'upperarm01.{a}':b+'Arm',f'upperarm02.{a}':b+'Arm',f'lowerarm01.{a}':b+'ForeArm',f'lowerarm02.{a}':b+'ForeArm',f'wrist.{a}':b+'Hand'})
ANAK={'UpLeg':'Leg','Leg':'Foot','Foot':'ToeBase','Arm':'ForeArm','ForeArm':'Hand'}
class Klip:
    """Klip gerak: rotasi dunia (Blender) relatif pose T, contoh per frame 30 fps."""
    def __init__(s,f,a=0.,b=None,cermin=False):
        J,dt,F=bvh(f); s.n=[j['n'] for j in J]; R0,P0=dunia(J,F[0]); s.R0=R0; T=lambda v:KE@v
        s.arah0={}
        for sd in('Left','Right'):
            for x,y in ANAK.items(): s.arah0[sd+x]=T(P0[s.n.index(sd+y)]-P0[s.n.index(sd+x)]).normalized()
        k=KE.to_quaternion(); s.kaki=(P0[s.n.index('LeftUpLeg')]-P0[s.n.index('LeftLeg')]).length+(P0[s.n.index('LeftLeg')]-P0[s.n.index('LeftFoot')]).length
        i0=max(1,int(a/dt)); i1=min(len(F)-1,int(b/dt)) if b else len(F)-1; s.fr=[]; st=1/30/dt; i=i0
        while i<=i1:
            R,P=dunia(J,F[int(round(i))]); s.fr.append(({n:k@(R[m]@R0[m].inverted())@k.inverted() for m,n in enumerate(s.n)},T(P[0]))); i+=st
        s.dur=len(s.fr)/30
    def hadap(s,u):
        """Putar klip supaya arah maju awal = -y, titik awal di (0,0)."""
        n=len(s.fr); d=s.fr[-1][1]-s.fr[0][1]
        if u=='jalan': a=math.atan2(d.x,-d.y)
        else: f=s.fr[0][0]['Hips']@V((0,-1,0)); a=math.atan2(f.x,-f.y)
        q=Q((0,0,1),-a); p0=s.fr[0][1].copy(); s.fr=[({k:q@v for k,v in R.items()},q@(P-V((p0.x,p0.y,0)))) for R,P in s.fr]; return s
    def di(s,t):
        x=max(0,min(len(s.fr)-1.001,t*30)); i=int(x); u=x-i; a,b=s.fr[i],s.fr[min(i+1,len(s.fr)-1)]; return {k:a[0][k].slerp(b[0][k],u) for k in a[0]},a[1].lerp(b[1],u)
def campur(A,B,u):
    if u<=0: return A
    if u>=1: return B
    return {k:A[0][k].slerp(B[0][k],u) for k in A[0]},A[1].lerp(B[1],u)
def hal(u): u=max(0,min(1,u)); return u*u*u*(u*(6*u-15)+10)
def antara(t,*k):
    """Kunci (waktu, nilai) dengan ayunan halus Catmull-Rom monoton per komponen."""
    if t<=k[0][0]: return k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b:
            u=hal((t-a)/(b-a)); return x+(y-x)*u if isinstance(x,(int,float)) else V(x).lerp(V(y),u)
    return k[-1][1]
class Aktor:
    def __init__(s,f,klip=None):
        with bpy.data.libraries.load(R+f'tk/{f}.blend') as (a,b): b.objects=a.objects
        s.ob=[o for o in b.objects if o]; [bpy.context.scene.collection.objects.link(o) for o in s.ob]; s.rig=next(o for o in s.ob if o.type=='ARMATURE'); s.rig.rotation_mode='QUATERNION'; s.rig.location=(0,0,0)
        B=s.rig.data.bones; s.rest={b.name:b.matrix_local.to_quaternion() for b in B}; s.kep={b.name:b.head_local.copy() for b in B}; s.ek={b.name:b.tail_local.copy() for b in B}; s.ind={b.name:b.parent.name if b.parent else None for b in B}; s.urut=[b.name for b in B]
        for p in s.rig.pose.bones: p.rotation_mode='QUATERNION'
        s.kaki=sum((s.ek[f'{a}02.L']-s.kep[f'{a}01.L']).length for a in('upperleg','lowerleg')); s.pinggul=(s.kep['upperleg01.L']+s.kep['upperleg01.R'])/2; s.kaku=set(); s.last={}
        s.putar0={}; s.tapak={}
    def selaras(s,klip,b):
        kn=PETA[b]
        if kn in klip.arah0:
            bs=b.replace('01','').replace('02',''); u=[x for x in s.urut if x.replace('01','').replace('02','')==bs]; d=(s.ek[u[-1]]-s.kep[u[0]]).normalized()
            if 'foot' in b: return Q()
            return d.rotation_difference(klip.arah0[kn])
        return s.selaras(klip,b.replace('wrist','lowerarm02')) if 'wrist' in b else Q()
    def pose(s,klip,data,pos=(0,0),arah=0.,tanah=tinggi):
        """Hitung pose dunia. arah = putaran z; pos = pergeseran titik awal."""
        if id(klip) not in s.putar0: s.putar0[id(klip)]={b:s.selaras(klip,b) for b in PETA}
        A=s.putar0[id(klip)]; RR,P=data; z=Q((0,0,1),arah); sk=s.kaki/klip.kaki; p=z@(P*sk); s.W={}; s.W_=lambda:0
        for b in s.urut:
            if b in PETA: s.W[b]=z@RR[PETA[b]]@A[b]@s.rest[b]
        x,y=pos[0]+p.x,pos[1]+p.y; s.akar=V((x,y,p.z+tanah(x,y))); s.fk()
    def fk(s,mulai=None):
        """Lengkapi rotasi tulang tanpa rekaman dan posisi semua kepala tulang."""
        s.H={}; s.M={}
        for b in s.urut:
            i=s.ind[b]
            if i is None: s.M[b]=s.W.get(b,s.rest[b]); s.H[b]=s.akar+s.M[b]@s.rest[b].inverted()@(s.kep[b]-s.pinggul); continue
            q=s.M[i]@s.rest[i].inverted(); s.M[b]=s.W[b] if b in s.W else q@s.rest[b]; s.H[b]=s.H[i]+q@(s.kep[b]-s.kep[i])
    def ujung(s,b): return s.H[b]+s.M[b]@s.rest[b].inverted()@(s.ek[b]-s.kep[b])
    def tambah(s,b,q):
        """Putar tulang beserta turunannya (rotasi dunia)."""
        for n in s.urut:
            m=n
            while m and m!=b: m=s.ind[m]
            if m==b and (n in s.W or n==b): s.W[n]=q@s.M[n]
        s.fk()
    def ik(s,atas,bawah,akhir,tuju,kutub,qakhir=None):
        """IK dua ruas: atas=(..01,..02), bawah=(..01,..02), akhir=tulang ujung."""
        a=s.H[atas[0]]; l1=(s.kep[bawah[0]]-s.kep[atas[0]]).length; l2=(s.kep[akhir]-s.kep[bawah[0]]).length; d=V(tuju)-a; L=min(d.length,(l1+l2)*.997); d.normalize(); L=max(L,abs(l1-l2)+.02)
        c=(l1*l1+L*L-l2*l2)/(2*l1*L); k=V(kutub); k=(k-d*k.dot(d)).normalized(); e=a+d*(l1*c)+k*(l1*math.sqrt(max(0,1-c*c))); T=a+d*L
        for kel,dr,ak in((atas,(e-a),bawah[0]),(bawah,(T-e),akhir)):
            ls=(s.M[kel[0]]@s.rest[kel[0]].inverted()@(s.kep[ak]-s.kep[kel[0]])).normalized(); q=ls.rotation_difference(dr.normalized())
            for b in kel: s.W[b]=q@s.M[b]
            s.fk()
        if qakhir: s.W[akhir]=qakhir; s.fk()
    def genggam(s,x,titik,poros,kutub,muka=None):
        """Tangan x menggenggam batang di titik dunia; poros = arah batang."""
        w=f'wrist.{x}'; p=V(poros).normalized()
        rj=((s.kep[f'finger2-1.{x}']-s.kep[f'finger5-1.{x}'])).normalized(); pj=(s.kep[f'finger3-1.{x}']-s.kep[w]).normalized(); rj=(rj-pj*rj.dot(pj)).normalized(); tp=pj.cross(rj)
        pal=(s.kep[f'finger3-1.{x}']+s.kep[f'finger3-2.{x}'])/2; r2=s.rest[f'finger3-2.{x}']; m=r2@Euler((.8,0,0)).to_quaternion()@V((0,1,0))-r2@V((0,1,0)); tl=tp if m.dot(tp)>0 else -tp; pal=s.kep[f'finger3-1.{x}']+pj*.001+tl*.025-s.kep[w]
        # arah jari: tegak lurus batang, sedekat mungkin arah lengan bawah
        ls=(V(titik)-s.H[f'upperarm01.{x}']).normalized() if muka is None else V(muka); ls=(ls-p*ls.dot(p)).normalized()
        dari=Matrix((pj,rj,tp)).transposed(); 
        ke=Matrix((ls,p,ls.cross(p))).transposed(); q=(ke@dari.transposed()).to_quaternion(); t=V(titik)-q@pal
        s.ik((f'upperarm01.{x}',f'upperarm02.{x}'),(f'lowerarm01.{x}',f'lowerarm02.{x}'),w,t,kutub,q@s.rest[w])
        for f in range(2,6):
            for k in range(1,4): s.lokal(f'finger{f}-{k}.{x}',(0,.72,1.32,.95)[k]*(.94+.02*f))
        s.lokal(f'finger1-2.{x}',.35); s.lokal(f'finger1-3.{x}',.45)
    def dada(s,arah,u=1.,tegak=.5):
        """Putar tulang punggung supaya dada menghadap arah (mendatar) dan lebih tegak."""
        ch=('spine04','spine03','spine02','spine01')
        for i,b in enumerate(ch):
            M=s.M['spine01']@s.rest['spine01'].inverted(); f=M@V((0,-1,0)); d=V(arah); y=math.atan2(f.x*d.y-f.y*d.x,f.x*d.x+f.y*d.y); up=M@V((0,0,1)); q=up.rotation_difference(V((d.x*.18,d.y*.18,1)).normalized()); s.tambah(b,Q().slerp(q,u*tegak/(len(ch)-i))@Q((0,0,1),y*u/(len(ch)-i)))
    def lokal(s,b,rx): s.last[b]=rx
    def tekuk(s,x,g):
        for f in range(2,6):
            for k in range(1,4): s.lokal(f'finger{f}-{k}.{x}',g*(1.2 if k>1 else .8)*(.85+.05*f))
    def tatap(s,titik,bobot=1.,mata=True,maks=1.1):
        """Kepala dan mata menoleh ke titik dunia."""
        h=s.H['head']; d=(V(titik)-h-V((0,0,.05))).normalized(); f=s.M['head']@s.rest['head'].inverted()@V((0,-1,0)); q=f.rotation_difference(d); 
        if q.angle>maks: q=Q(q.axis,maks)
        for b,w in(('neck01',.2),('neck02',.25),('neck03',.25),('head',.6)):
            f=s.M['head']@s.rest['head'].inverted()@V((0,-1,0)); s.tambah(b,Q().slerp(q,w*bobot*.77))
    def kunci(s,f):
        """Bakar pose ke keyframe f."""
        PB=s.rig.pose.bones
        for b in s.urut:
            i=s.ind[b]; pb=PB[b]
            if i is None: pb.location=s.rest[b].inverted()@(s.H[b]-s.kep[b]); pb.keyframe_insert('location',frame=f); q=s.rest[b].inverted()@s.M[b]
            elif b in s.W: q=(s.M[i]@s.rest[i].inverted()@s.rest[b]).inverted()@s.M[b]
            elif b in s.last: q=Euler((s.last[b],0,0)).to_quaternion() if isinstance(s.last[b],(int,float)) else s.last[b]
            else: continue
            k=s.putar0.setdefault('_',{}); 
            if b in k and k[b].dot(q)<0: q=-q
            k[b]=q; pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=f)
def kunci_kaki(aktor,simpan,ambang=.012):
    """Diisi dari daftar posisi tumit/jari mentah: kembalikan sasaran terkunci per frame."""
    n=len(simpan); out=[None]*n; zs=sorted(p.z for p in simpan); dasar=zs[max(0,n//12)]
    diam=[False]*n
    for i in range(n):
        a,b=simpan[max(0,i-1)],simpan[min(n-1,i+1)]; v=((b-a).xy.length)/2; diam[i]=v<ambang and simpan[i].z<dasar+.05
    i=0
    while i<n:
        if diam[i]:
            j=i
            while j+1<n and diam[j+1]: j+=1
            if j-i>=2:
                m=sum((simpan[k] for k in range(i,j+1)),V())/(j-i+1)
                for k in range(i,j+1): out[k]=m
            i=j+1
        else: i+=1
    # lebur di tepi kunci
    geser=[ (o-p) if o else None for o,p in zip(out,simpan)]; idx=[i for i in range(n) if geser[i] is not None]; r=[]
    for i in range(n):
        if geser[i] is not None: r.append(geser[i]); continue
        k=[x for x in idx if x<i]; l=[x for x in idx if x>i]; g=V()
        if k: g+=geser[k[-1]]*max(0,1-(i-k[-1])/5)
        if l: g+=geser[l[0]]*max(0,1-(l[0]-i)/5)
        r.append(g)
    return [V((g.x,g.y,0)) for g in r]
