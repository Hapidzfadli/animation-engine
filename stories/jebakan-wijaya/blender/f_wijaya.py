from film import *
N=90; s=bersih(); r=random.Random(2)
hutan(7,1.9,kosong=lambda x,y:abs(x)<1.4 and y<4.5 or y<-.2); langit('mossy_forest',.55,.4); matahari((-.75,.55,.55),6.5,(1.,.62,.3),.04); matahari((.8,-.5,.5),1.1,(.42,.68,1.),.6); matahari((-.35,-1,.38),2.3,(1.,.77,.54),.35)
ST=Klip(C_('77_02'),1.5,8.).hadap('x')
W=Aktor('w1'); KR=bpy.data.objects.new('keris',None); s.collection.objects.link(KR); KR.rotation_mode='QUATERNION'
em=logam((.95,.60,.20),.26,150); ky=polos((.09,.03,.014),.28)
for o in (bubut([(.004,-.30),(.020,-.29),(.024,-.02),(.021,0)],em,24,None,(1,.55)),bubut([(.021,0),(.075,.004),(.082,.018),(.03,.034),(.012,.04)],ky,32,None,(1,.26)),bubut([(.012,.04),(.020,.047),(.013,.056)],em,20),bubut([(.013,.055),(.0145,.09),(.017,.12),(.020,.145),(.017,.165),(.004,.175)],ky,20,lambda a,i:1+.05*math.sin(a*6+i))): o.parent=KR
mata=[(0,(-2.6,-3.0,1.05)),(1.0,(-2.4,-3.2,1.1)),(1.5,(.25,-2.6,1.66)),(3.,(.36,-2.6,1.66))]
def raja(A,t,turun):
    A.pose(ST,ST.di(t+.4),(0,0),.10); A.akar.z+=turun or 0.; A.fk(); A.dada(V((lembut([(0,(-.30,-1)),(1.7,(.05,-1)),(3,(.08,-1))],t).x,-1,0)).normalized(),1.,.7)
    na=math.sin(t*1.9)*.010; A.tambah('spine02',Q((1,0,0),-.03+na)); A.tatap(lembut(mata,t),1.); ang=-.10*math.sin(math.pi*max(0,min(1,(t-2.12)/.55)))**2; h=A.M['head']@A.rest['head'].inverted(); A.tambah('head',Q(h@V((1,0,0)),-ang+.02)); A.tambah('head',Q(h@V((0,-1,0)),.07*hal((t-1.1)/.6)))
    M=A.M['spine05']@A.rest['spine05'].inverted(); p=A.H['spine05']+M@V((.150,-.178,.055)); d=(M@V((.30,-.16,.93))).normalized()
    if turun is not None: taruh(KR,p,d,round(t*FPS)+1)
    A.genggam('L',p+d*.115,d,M@V((1,.35,-.25)),M@V((-.75,-.45,.1)))
    w=A.H['spine05']+M@V((-.30,-.06,-.12)); A.ik(('upperarm01.R','upperarm02.R'),('lowerarm01.R','lowerarm02.R'),'wrist.R',w,M@V((-.6,.75,0)),A.M['wrist.R']); A.tekuk('R',.42)
mainkan(W,N,raja)
wajah(W,dict(senyum=[(0,.0),(1.15,.02),(1.62,1.35),(2.2,1.5),(3,1.45)],belalakL=[(0,.25),(1.3,.3),(1.7,.5)],belalakR=[(0,.25),(1.3,.3),(1.7,.5)],buka=[(2.12,0),(2.24,.20),(2.36,.06),(2.50,.22),(2.70,.0),(2.9,0)])); kedip(W,[.55,1.22])
for i,(f,p,a,h) in enumerate((('j2',(-1.25,1.7),.25,(0,-4,1.5)),('j4',(1.25,1.9),-.25,(-1,-4,1.5)),('j6',(-2.15,3.3),.3,(1,-3,1.4)),('j2',(2.2,3.6),-.2,(-2,-3,1.5)),('j4',(-.55,4.2),0.,(2,-3,1.5)),('j6',(.75,5.2),0.1,(0,-3,1.5)))):
    A=Aktor(f); T=tombak(2.3)
    def jaga(A,t,turun,i=i,p=p,a=a,h=h,T=T):
        A.pose(ST,ST.di(1.+i*.55+t*.9),p,a); A.akar.z+=turun or 0.; A.fk(); A.tatap(V(h)+goyang(t*.6,i)*.12,.9); M=A.M['spine05']@A.rest['spine05'].inverted(); g=A.H['spine05']+M@V((-.36,-.24,.22)); d=(M@V((-.03,-.05,1))).normalized(); ps_=V((g.x,g.y,tinggi(*p)+1.16))
        if turun is not None: taruh(T,ps_,d,round(t*FPS)+1)
        A.genggam('R',g,d,M@V((-.8,.5,-.5))); A.tekuk('L',.5)
    mainkan(A,N,jaga)
dm=[daun_mat((.22,.17,.03)),daun_mat()]
for m in dm: P=[V((r.uniform(-3,3),r.uniform(-1.6,6),r.uniform(.8,4.5))) for _ in range(60)]; percik(P,[V((r.gauss(.3,.2),r.gauss(-.05,.15),-r.uniform(.3,.7))) for _ in P],[r.uniform(.010,.022) for _ in P],m,0,N,0.,9,'daun',0)
P=[V((r.uniform(-1.8,1.8),r.uniform(-1.9,4),r.uniform(.5,2.8))) for _ in range(500)]; percik(P,[V((r.gauss(.04,.05),r.gauss(0,.05),r.gauss(.02,.04))) for _ in P],[r.uniform(.0010,.0026) for _ in P],polos((.95,.85,.6),.9),0,N,0.,9,'tetes',0)
berkas(random.Random(2),10,(1.,.62,.3),(-.75,.55,.75),.22,((-1,6),(2,9)))
kabut((.19,.145,.095),4.2,42,.95); s.view_settings.exposure=.38
kamera_gerak(N,[(0,(-1.75,-2.15,1.22),1.),(1.35,(-.35,-2.45,1.40)),(2.45,(.36,-1.95,1.55)),(3.,(.38,-1.92,1.55))],[(0,(.0,.05,1.30)),(1.35,(.02,0,1.40)),(2.45,(.01,-.02,1.56)),(3.,(.01,-.02,1.56))],[(0,38),(1.35,44),(2.45,52),(3.,52)],lambda t,p:(p-(W_mata[min(N-1,int(t*FPS))])).length,1.6,tangan=.003,miring=[(0,-3.),(1.6,1.5),(2.6,0)]) if False else None
W_mata=[]
for f in range(1,N+1): s.frame_set(f); W_mata.append((W.rig.matrix_world@W.rig.pose.bones['head'].matrix).translation+V((0,-.11,.04)))
kamera_gerak(N,[(0,(-1.75,-2.15,1.22),1.),(1.35,(-.35,-2.45,1.40)),(2.45,(.36,-1.95,1.58)),(3.,(.38,-1.92,1.58))],[(0,(.0,.05,1.36)),(1.35,(.02,0,1.46)),(2.45,(.01,-.02,1.60)),(3.,(.01,-.02,1.60))],[(0,38),(1.35,44),(2.45,52),(3.,52)],lambda t,p:(p-W_mata[min(N-1,int(t*FPS))]).length,1.8,tangan=.003,miring=[(0,-3.),(1.6,1.5),(2.6,0)])
siap(N,.4); simpan_atau_gambar('wijaya')
