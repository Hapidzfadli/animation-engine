from film import *
N=104; s=bersih(); r=random.Random(9)
hutan(3,1.75,kosong=lambda x,y:abs(x+1.9)<.55 and abs(y-4.9)<.6 or abs(x)<1.45 and y<5.4 or abs(x-3.)<.6 and 5<y<7.2 or abs(x+3)<.6 and 6<y<9)
langit('mossy_forest',.95,2.2); matahari((.45,.9,1.05),5.2,(1.,.76,.46),.03); matahari((-.5,-.8,.8),1.1,(.75,.86,1.),.6)
SEMUA=[];TB=[]
JL=Klip(C_('35_01'),.0,2.95).hadap('jalan'); J2=Klip(C_('07_01'),.0,2.55).hadap('jalan'); SG=Klip(C_('77_03'),.75,8.).hadap('x'); LP=Klip(C_('49_04'),1.0,2.05).hadap('jalan'); RM=Klip(C_('127_05'),.05,1.75).hadap('jalan')
def prajurit(f,pos,klip,t0,kaget,arahkaget,liat,seed):
    A=Aktor(f); sk=A.kaki/klip.kaki; 
    def fn(A,t,turun):
        dz=turun or 0.; tw=min(t,kaget)+ (0 if t<kaget else .42*(1-math.exp(-(t-kaget)/.30)))
        A.pose(klip,klip.di(t0+tw),pos,0.); ak=A.akar.copy()
        if t>kaget:
            W0,a0=A.W,A.akar; A.pose(SG,SG.di(.25+(t-kaget)*1.6),(0,0),arahkaget); W1=A.W; z1=A.akar.z-tinggi(A.akar.x,A.akar.y); mundur=V((math.sin(arahkaget),math.cos(arahkaget),0))*.32*hal((t-kaget-.05)/.45); a1=V((a0.x+mundur.x,a0.y+mundur.y,z1+tinggi(a0.x,a0.y)))
            A.W=W0; A.akar=a0; A.fk(); pose_campur(A,(W1,a1),hal((t-kaget)/.42)*(.45+.12*math.sin(seed*2.1))); u=hal((t-kaget-.04)/.34)
            if u>0:                                             # kedua tangan terangkat kaget
                M=A.M['spine01']@A.rest['spine01'].inverted()
                for x,k in(('L',1),('R',-1)):
                    tuju=A.H['spine01']+M@V((k*(.30+.04*math.sin(t*9+k)),-.36,.13+.05*k*math.sin(seed)+.02*math.sin(t*11))); w=A.H[f'wrist.{x}'].lerp(tuju,u); jr=M@V((k*.12,-.28,1)).normalized(); ls=(A.kep[f'finger3-1.{x}']-A.kep[f'wrist.{x}']).normalized(); q=(A.M[f'wrist.{x}']@A.rest[f'wrist.{x}'].inverted()@ls).rotation_difference(jr); A.ik((f'upperarm01.{x}',f'upperarm02.{x}'),(f'lowerarm01.{x}',f'lowerarm02.{x}'),f'wrist.{x}',w,M@V((k*.8,.2,-.8)),Q().slerp(q,u)@A.M[f'wrist.{x}'])
        A.akar.z+=dz; A.fk(); T=lembut([(a,b) for a,b in liat],t); A.tatap(T,.9); g=.55 if t<kaget else .55-.4*hal((t-kaget)/.3); A.tekuk('L',g); A.tekuk('R',g*.9)
    SEMUA.append(A); mainkan(A,N,fn); wajah(A,dict(belalakL=[(0,0),(kaget,0),(kaget+.12,1)],belalakR=[(0,0),(kaget,0),(kaget+.12,1)],alisnaikL=[(kaget,0),(kaget+.15,.8)],alisnaikR=[(kaget,0),(kaget+.15,.8)],buka=[(kaget,0),(kaget+.18,.45),(kaget+.8,.25)],alisturun=[(0,.5),(kaget,.5),(kaget+.1,0)],alisturun2=[(0,.5),(kaget,.5),(kaget+.1,0)])); kedip(A,[.55+.3*seed%1.]); return A
D=1.62
prajurit('m3',(.06,7.2),JL,.0,D+.10,.0,[(0,(-3,1.,1.5)),(.45,(-2.6,1.,1.5)),(1.15,(2.8,1.4,1.5)),(1.62,(2.4,.8,1.5)),(1.9,(-.6,0.2,1.2)),(3.4,(-.3,1.2,1.4))],1)
prajurit('m4',(-.95,9.0),J2,.1,D+.18,-.45,[(0,(1,2,1.6)),(1.,(-3,4,1.5)),(1.9,(-3,5.,1.2)),(3.4,(-2,5,1.3))],2)
prajurit('m5',(1.05,9.3),JL,.35,D+.14,.5,[(0,(-1,2,1.6)),(1.,(2,3,1.6)),(1.9,(3,5.,1.2)),(3.4,(2,5,1.3))],3)
prajurit('m4',(-.34,11.2),J2,.3,D+.3,-.2,[(0,(0,2,1.7)),(1.9,(-2,6,1.4)),(3.4,(-2,6,1.4))],4)
prajurit('m3',(.62,12.1),JL,.5,D+.26,.3,[(0,(0,2,1.7)),(1.9,(2,7,1.4)),(3.4,(2,7,1.4))],5)
def penyergap(f,pos,hd,mulai,klip,ujungliat,kuda=.3,skala=1.,arahlari=None,angkat=0.):
    """Mengendap, lalu melompat/berlari dan menahan tombak ke arah musuh."""
    A=Aktor(f); T=tombak(2.15); al=hd if arahlari is None else arahlari
    def fn(A,t,turun):
        dz=turun or 0.; A.pose(SG,SG.di(3.+kuda+t*.9),pos,hd); W0,a0=A.W,A.akar; pa=V((pos[0]+(a0.x-pos[0]),a0.y,0))
        if t>mulai-.22:
            d=klip.di((t-mulai)*1.); A.pose(klip,d,(a0.x,a0.y),al); W1,a1=A.W,A.akar.copy(); A.W=W0;A.akar=a0; A.fk(); pose_campur(A,(W1,V((a0.x+(a1.x-a0.x)*skala,a0.y+(a1.y-a0.y)*skala,a1.z))),hal((t-mulai+.22)/.26)); 
            te=mulai+klip.dur-.35
            if t>te:                                            # mendarat ke kuda-kuda
                a2=A.akar.copy(); W2=A.W; A.pose(SG,SG.di(4.+(t-te)*.8),(0,0),al); W3=A.W; z3=A.akar.z-tinggi(A.akar.x,A.akar.y); A.W=W2; A.akar=a2; A.fk(); pose_campur(A,(W3,V((a2.x,a2.y,z3-.05+tinggi(a2.x,a2.y)))),hal((t-te)/.4))
        A.akar.z+=dz; A.fk(); L=V(lembut(ujungliat,t)); hd2=(L-A.H['spine01']); hd2.z=0; hd2.normalize(); A.dada(Q((0,0,1),-.55)@hd2,.35+.65*hal((t-mulai+.2)/.35),.55); A.tatap(L+V((0,0,.25)),.9)
        u=hal((t-mulai+.1)/.35); tus=math.sin(math.pi*max(0,min(1,(t-mulai-.55)/.5)))*.20; ds=A.H['spine01']; M=A.M['spine01']@A.rest['spine01'].inverted(); kd=M@V((-1,0,0)); hdp=(L-ds); hdp.normalize()
        dr=(hdp*(1.)+V((0,0,.16*(1-u)-.9*angkat*u))).normalized(); pg=ds+V((0,0,-.12+(.12+angkat)*u))+kd*.17+dr*(.12+.10*u+tus); taruh(T,pg+dr*.42,dr,round(t*FPS)+1) if turun is not None else None
        kn=M@V((-1,.7,-.5)); kr=M@V((.9,-.1,-1.)); A.genggam('R',pg-dr*.18,dr,kn); A.genggam('L',pg+dr*.33,dr,kr)
    TB.append((f,T)); mainkan(A,N,fn); wajah(A,dict(alisturun=[(0,1)],alisturun2=[(0,1)],buka=[(0,0),(mulai-.05,0),(mulai+.12,.8),(mulai+.7,.35)])); return A
depan=[(0,(.05,6.8,1.05)),(1.62,(.05,5.1,1.25)),(3.4,(.05,5.0,1.22))]
penyergap('j2',(-.72,1.05),math.pi+.16,D,LP,depan,.3,.44,None,.22)
penyergap('j4',(.92,1.30),math.pi-.20,D+.10,RM,depan,1.1,.36,None,-.06)
penyergap('j6',(-2.6,5.7),math.pi/2+.5,D+.04,LP,[(0,(-1.65,7.7,.75)),(1.6,(-1.55,7.6,1.0)),(3.4,(-.85,7.1,1.25))],2.,.15,math.pi/2+.95,.30)
penyergap('j2',(3.95,8.0),-math.pi/2-.3,D-.05,RM,[(0,(1.,8.2,1.2)),(3.4,(1.0,7.6,1.25))],.8,.42,None,.34)
penyergap('j4',(-3.6,9.4),math.pi/2+.1,D,RM,[(0,(-1.,8.2,1.2)),(3.4,(-.5,9.1,1.2))],1.6,.40,None,.15)
dm=[daun_mat(),daun_mat((.20,.15,.03)),daun_mat((.05,.10,.025))]
for (x,y),t0,n in (((-.85,1.2),D-.04,190),((.95,1.5),D+.05,170),((-1.9,4.9),D,90),((2.9,7.2),D,60),((-2.9,8.6),D,60)):
    for m in dm:
        P=[V((x+r.gauss(0,.28),y+r.gauss(0,.25),r.uniform(.05,1.0))) for _ in range(n//3)]; W=[V((r.gauss(0,1.5),r.gauss(1.0 if y<2 else -.3,1.4),r.uniform(1.,4.6))) for _ in P]; percik(P,W,[r.uniform(.012,.030) for _ in P],m,t0,N,6.,2.3,'daun',1.8)
P=[V((r.uniform(-4,4),r.uniform(-1.5,9),r.uniform(1.6,6.5))) for _ in range(150)]; percik(P,[V((r.gauss(.15,.2),r.gauss(-.1,.15),-r.uniform(.35,.8))) for _ in P],[r.uniform(.010,.022) for _ in P],dm[1],0,N,0.,9,'daun',0)
P=[V((r.uniform(-2.5,2.5),r.uniform(-1.5,7),r.uniform(.3,3.2))) for _ in range(420)]; percik(P,[V((r.gauss(.03,.05),r.gauss(0,.05),r.gauss(.02,.04))) for _ in P],[r.uniform(.0012,.0030) for _ in P],polos((.9,.85,.7),.9),0,N,0.,9,'tetes',0)
db=polos((.20,.13,.08),.95)                                             # tanah terlontar saat mendarat
for (x,y),t0 in (((-.5,2.75),D+.80),((.6,2.6),D+.72)):
    P=[V((x+r.gauss(0,.16),y+r.gauss(0,.16),tinggi(x,y)+.02)) for _ in range(170)]; percik(P,[V((r.gauss(0,1.),r.gauss(.3,1.),r.uniform(.6,2.8))) for _ in P],[r.uniform(.003,.012) for _ in P],db,t0,N,9.8,1.2,'tetes',.6)
berkas(random.Random(5),14,kuat=.28,area=((-5,6),(8.5,17)))
kabut((.27,.33,.22),5.5,46,1.); s.view_settings.exposure=.5
kamera_gerak(N,[(0,(.42,4.2,1.46),1.),(.75,(.30,2.5,1.25)),(1.62,(.10,-.95,.62)),(2.45,(-.05,-1.45,.52)),(3.45,(.12,-.95,.66))],[(0,(.02,7.15,1.50)),(.75,(0,6.2,1.42)),(1.62,(.02,4.6,1.30)),(2.4,(.0,4.5,1.36)),(3.45,(.02,4.7,1.34))],[(0,34),(1.62,35),(2.4,37),(3.45,43)],[(0,3.0),(.75,3.6),(1.62,5.8),(2.45,6.2),(3.45,5.8)],2.4,guncang=((D+.02,.05,.10),(D+.80,.09,.13)),miring=[(0,2.),(1.62,-3.),(2.3,2.5),(3.45,0)])
if len(sys.argv)<=1 or os.environ.get('CEK'):
    for f in range(1,N+1,4):                                            # tombak tidak boleh menembus tubuh
        s.frame_set(f)
        for j,A in enumerate(SEMUA):
            a=(A.rig.matrix_world@A.rig.pose.bones['root'].matrix).translation; b=(A.rig.matrix_world@A.rig.pose.bones['head'].matrix).translation
            for i,(nm,T) in enumerate(TB):
                m=min((m_.lerp(n_,k/30)-a.lerp(b,h/6)).length for k in range(31) for h in range(7) for m_,n_ in ((T.matrix_world@V((0,0,-1.07)),T.matrix_world@V((0,0,1.42))),))
                if m<.24: print('TEMBUS',round((f-1)/30,2),'tombak',i,nm,'prajurit',j,round(m,2))
siap(N); simpan_atau_gambar('hook')
