from kostum import *
C=lambda P,g:lambda p:True
def pipi(t,a,b): return max(0,min(1,(t-a)/(b-a)))
def tombak(o,x,panjang=2.3):
    K=logam((.55,.55,.56),.3); W=polos((.09,.05,.028),.6); a=(o.rig.pose.bones[f'finger3-1.{x}'].head+o.rig.pose.bones[f'finger1-3.{x}'].tail)/2; return K,W,a
def mongol(H,T,U,seed=0,helm=True,baju=(.03,.045,.10)):
    r=random.Random(seed); o=Orang(H,T,U,dict(gender=1.,age=r.uniform(.55,.68),muscle=r.uniform(.6,.8),weight=r.uniform(.5,.72),height=r.uniform(.5,.62)),r.choice(('young_asian_male','middleage_asian_male')),(1.,.86,.74),rambut_='short02',alis='eyebrow006',target=(('head-square',.5),('nose-scale-horiz-incr',.35),('mouth-scale-horiz-incr',.2)))
    kn=kain(baju,(.5,.33,.1),.40); Z=zirah(); kl=kain((.10,.05,.03),kasar=.55); 
    lebar=lambda p:V((p[0]*1.0,p[1],p[2]))
    ba,bb=o.tulang['lowerarm02.L']; bd=(bb-ba).normalized(); perg=lambda p:(V((abs(p[0]),p[1],p[2]))-bb).dot(bd) if abs(p[0])>.2 else -1.
    # jubah dalam (lengan panjang + rok), zirah di atasnya
    o.baju('helper-tights',lambda p:.93<p[2]<1.455 and perg(p)<-.02,lambda p:.016+.012*pipi(abs(p[0]),.2,.4),kn,.004,2)
    o.baju('helper-skirt',lambda p:.36<p[2]<1.08,lambda p:.02+.03*pipi(1.-p[2],0,.6),kn,.005,2)
    o.baju('helper-tights',lambda p:p[2]<.62 and p[2]>.06,.012,kl,.004,2)
    o.baju('helper-tights',lambda p:p[2]<.36,lambda p:.024+.01*pipi(p[2],.2,.36),kain((.07,.04,.025),kasar=.45),.008,2)
    o.baju('helper-tights',lambda p:.93<p[2]<1.425 and abs(p[0])<.195,.034,Z,.009,2)
    o.baju('helper-skirt',lambda p:.55<p[2]<1.05,lambda p:.05+.045*pipi(1.-p[2],0,.4),Z,.009,2)
    o.baju('helper-tights',lambda p:abs(p[0])>.155 and abs(p[0])<.30 and p[2]>1.2,lambda p:.045+.02*pipi(abs(p[0]),.17,.27),Z,.009,2)
    kul=polos((.05,.025,.014),.42); besi=logam((.42,.41,.40),.34,karat=True); emas=logam((.75,.48,.16),.3,60)
    s=bubut([(.158,.985),(.170,.99),(.172,1.03),(.160,1.035)],kul,skala=(1.03,.93)); s.location=(0,-.008,0); o.tempel(s,'spine05'); g=bulat((0,-.172,1.01),.035,emas,(1,.35,1)); o.tempel(g,'spine05')
    h=o.tulang['head'][1]; zt=o.P[o_badan(o)][:,2].max(); hy=float(np.mean([q[1] for q in o.P[o_badan(o)] if q[2]>zt-.06]))+.005
    if helm:
        b=[(.112,-.085),(.114,-.055),(.112,-.01),(.098,.035),(.07,.075),(.036,.105),(.014,.125),(.010,.17),(.004,.2)]
        f=bubut([(q*1.0,z+zt+.012) for q,z in b],besi,64,lambda a,i:1+.018*abs(math.cos(a*4))**6*(i<6),(.92,1.05)); f.location=(0,hy,0); o.tempel(f,'head')
        t=bubut([(.1135,zt-.076),(.119,zt-.073),(.119,zt-.052),(.1135,zt-.049)],emas,64,None,(.92,1.05)); t.location=(0,hy,0); o.tempel(t,'head')
        v=[];F=[];n=18                                                      # pelindung leher bersisik
        for i in range(9):
            for j in range(n+1):
                a=math.radians(62+(360-124)*j/n); q=.112+.0075*i; v.append((q*math.sin(a)*.92,hy-q*math.cos(a)*1.02,zt-.072-.0235*i))
        for i in range(8):
            for j in range(n): F.append((i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j))
        lh=objek('leher',v,F,Z); a=lh.data.attributes.new('asal','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(v,'f4').ravel()); q=lh.modifiers.new('t','SOLIDIFY'); q.thickness=.008; o.tempel(lh,'head')
        mr=polos((.35,.02,.015),.8); A=[]
        for i in range(500):
            a=r.uniform(0,6.28); l=r.uniform(.6,1); p=V((0,hy,zt+.207)); A.append([p,p+V((math.sin(a)*.03*l,math.cos(a)*.03*l,.02)),p+V((math.sin(a)*.055*l,math.cos(a)*.055*l+.02,-.07*l))])
        o.tempel(rambut(A,mr,.0011),'head')
    o.kumis(polos((.012,.009,.008),.55),True,r.choice((.3,.5,.2)),n=420,seed=seed); o.alis(polos((.010,.007,.006),.5),1.15,1.,seed=seed); return o
def o_badan(o):
    o.titik_wajah(0,o.mulut); return o._muka
def jawa(H,T,U,seed=0,raja=False):
    r=random.Random(seed+50); o=Orang(H,T,U,dict(gender=1.,age=.6 if raja else r.uniform(.5,.62),muscle=.86 if raja else r.uniform(.7,.95),weight=.46,height=.56 if raja else r.uniform(.46,.58)),'young_asian_male',(.66,.49,.35) if raja else tuple(k*r.uniform(.85,1.05) for k in (.72,.53,.39)),rambut_=r.choice(('long01',)) if raja else 'short02',alis='eyebrow006',target=(('nose-scale-horiz-incr',.25),('head-square',.6),('chin-width-incr',.5),('chin-prominent-incr',.35),('chin-jaw-drop-incr',.3)))
    emas=logam((.95,.60,.20),.26,150); emash=logam((1.,.66,.24),.18); bt=kain((.13,.045,.022),(.75,.46,.14),.42 if raja else .52,motif=True); mer=kain((.38,.025,.02),(.8,.5,.15),.62)
    o.baju('helper-skirt',lambda p:(.33 if raja else .47)<p[2]<1.02,lambda p:.012+.03*pipi(1.-p[2],0,.6),bt,.005,2)
    o.baju('helper-skirt',lambda p:.60<p[2]<1.03 and p[0]>-.03,lambda p:.032+.04*pipi(1.-p[2],0,.45),mer,.005,2)
    s=bubut([(.150,.965),(.166,.97),(.172,1.0),(.166,1.035),(.150,1.04),(.112,1.030)],emas if raja else mer_(mer),64,None,(1.02,.92)); s.location=(0,-.01,0); o.tempel(s,'spine05')
    if raja: o.tempel(bulat((0,-.172,1.0),.042,emas,(1.2,.4,1)),'spine05'); o.tempel(bulat((0,-.189,1.0),.016,polos((.5,.0,.02),.06),(1,.6,1)),'spine05')
    zt=o.P[o_badan(o)][:,2].max(); hy=float(np.mean([q[1] for q in o.P[o_badan(o)] if q[2]>zt-.06]))+.005
    def gelang(tl,t,rad,m,w=.02,batu=False):
        a,b=o.tulang[tl]; p=a.lerp(b,t); d=(b-a).normalized(); g=bubut([(rad,-w),(rad+.007,-w*.7),(rad+.009,0),(rad+.007,w*.7),(rad,w)],m,40); g.rotation_euler=d.to_track_quat('Z','Y').to_euler(); g.location=p; o.tempel(g,tl)
        if batu:
            q=bulat(p+V((0,-rad-.012,0)),.022,m,(1,.5,1.7)); o.tempel(q,tl)
    for x in 'LR':
        gelang(f'upperarm02.{x}',.1,.056,emas if raja else logam((.5,.3,.12),.35),.017,raja); 
        if raja: gelang(f'lowerarm02.{x}',.75,.036,emas,.022); gelang(f'lowerarm02.{x}',.4,.041,emash,.006)
    if raja:
        # mahkota bertingkat + jamang bergerigi
        def geri(a,i): return 1.
        P=[(.108,-.075),(.113,-.072),(.114,-.04),(.106,-.032),(.108,-.01),(.092,.03),(.096,.034),(.09,.05),(.07,.075),(.074,.079),(.066,.098),(.047,.118),(.05,.122),(.042,.142),(.026,.16),(.028,.165),(.016,.19),(.004,.225)]
        m=bubut([(q*.99,z+zt+.012) for q,z in P],emas,64,None,(.93,1.05)); m.location=(0,hy,0); o.tempel(m,'head')
        for rz,rr,nn in ((.114,-.056,46),(.1075,.006,42),(.097,.048,38),(.075,.092,30),(.052,.135,22),(.03,.178,14)):
            for k in range(nn):
                a=6.2832*k/nn; o.tempel(bulat((math.sin(a)*rz*.94,hy-math.cos(a)*rz*1.06,zt+rr),.0062,emash,n=8),'head')
        for k in range(15):                                                 # daun jamang
            a=math.radians(-98+196*k/14); t=.06 if k==7 else .036+.008*math.cos(a); q=bulat((math.sin(a)*.110,hy-math.cos(a)*.123,zt-.020+t*.3),.018,emas,(1,.3,t/.022),12); q.rotation_euler=(-.22,0,a); o.tempel(q,'head')
        o.tempel(bulat((0,hy-.136,zt-.018),.012,polos((.45,0,.015),.05),(1,.6,1.3)),'head')
        for x in (-1,1):
            q=bulat((x*.088,hy-.005,zt-.155),.017,emash,(.6,1,1)); o.tempel(q,'head'); q=bulat((x*.088,hy-.005,zt-.185),.010,emas,(.7,.7,2.2)); o.tempel(q,'head')
        # kalung dada berlapis mengikuti permukaan dada
        bd=o.P[o_badan(o)]
        def dada(x,z):
            d=(bd[:,0]-x)**2+(bd[:,2]-z)**2+(bd[:,1]>.02)*9; k=np.argsort(d)[:3]; return float(bd[k,1].mean())
        for w,(l,dz,rr) in enumerate(((.082,.10,.006),(.094,.135,.008),(.108,.17,.005))):
            t=[]
            for k in range(19):
                a=math.radians(-90+180*k/18); x=l*math.sin(a); z=1.44-dz*math.cos(a)**.8; t.append((x,dada(x,z)-rr*.7,z))
            q=t[0]; t=[(-.030,.062,1.492),(-.066,.030,1.488),(-l*.93,-.012+.0*w,1.468)]+t[1:-1]+[(l*.93,-.012,1.468),(.066,.030,1.488),(.030,.062,1.492)]
            o.tempel(pipa(t,rr,emas),'spine01')
        z=1.235; y=dada(0,z); o.tempel(bulat((0,y-.008,z),.04,emas,(1.15,.3,1.)),'spine01'); o.tempel(bulat((0,y-.021,z),.014,polos((.4,0,.01),.05),(1,.5,1)),'spine01')
    else:
        ik=kain(r.choice(((.33,.03,.02),(.06,.05,.05),(.30,.16,.04)))); m=bubut([(.106,zt-.10),(.114,zt-.095),(.116,zt-.075),(.112,zt-.05),(.1,zt-.045)],ik,48,lambda a,i:1+.02*math.sin(a*9+i),(.92,1.05)); m.location=(0,hy,0); o.tempel(m,'head')
    o.kumis(polos((.012,.008,.006),.5),True,0. if raja else r.choice((0,.25,0)),n=260 if raja else 380,seed=seed,panjang=.62 if raja else 1.); o.alis(polos((.010,.007,.006),.5),1.2,.8 if raja else .5,seed=seed); return o
def mer_(m): return m
