from hutan import *
from sinar import *
from kostum import logam,polos,bubut,objek,pipa,rambut
s=bersih(); hutan(3); langit('mossy_forest',.9,2.2); matahari((.45,.9,1.05),5.,(1.,.76,.46),.03); matahari((-.6,-.7,.9),.55,(.6,.8,1.),.5)
W=polos((.07,.036,.02),.55); B=logam((.5,.5,.52),.3,karat=True); MR=polos((.36,.02,.015),.8)
def tombak(b,x,d,atas=1.35,bawah=1.0):
    p=b.tangan(x); d=V(d).normalized(); o=[bubut([(.016,-bawah),(.017,atas)],W,12),bubut([(.02,atas-.02),(.024,atas+.04),(.018,atas+.1),(.045,atas+.17),(.028,atas+.3),(.002,atas+.42)],B,4),]; o[1].scale=(1,.35,1)
    rr=random.Random(1); o.append(rambut([[V((0,0,atas+.04)),V((.03*math.cos(a),.03*math.sin(a),atas)),V((.04*math.cos(a),.04*math.sin(a),atas-.16-rr.random()*.06))] for a in np.linspace(0,6.28,90)],MR,.0012))
    for q in o: q.matrix_world=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@q.matrix_basis
def jalan(b,f,cond=8):
    a=math.sin(f); b.putar('spine03',x=cond*.6); b.putar('spine01',x=cond*.4)
    b.kaki('L',(.10,-.42*a,-1),(.06,.42*max(0,-a)+.05,-1),(0,-1,-.25)); b.kaki('R',(-.10,.42*a,-1),(-.06,.42*max(0,a)+.05,-1),(0,-1,-.25))
P=[('m3',(.12,2.1),.12,1.2,(-14,0,-16)),('m4',(-.85,4.2),0.,4.0,(0,0,22)),('m5',(1.0,4.9),-.05,2.0,(-4,0,-25)),('m4',(-.1,7.2),.05,.4,(0,0,10)),('m3',(-1.1,9.),0,3.,(0,0,-20)),('m5',(.7,10.2),0,5.,(0,0,20))]
for i,(f,p,a,fs,h) in enumerate(P):
    b=tokoh(f,i,p,a); jalan(b,fs); b.lengan('L',(.40,.25*math.sin(fs)-.1,-1),(.12,-.55+.2*math.sin(fs),-.8),.5); b.lengan('R',(-.42,-.15,-1),(-.12,-.9,.05),.75); b.putar('neck02',x=h[0]*.4,z=h[2]*.4); b.putar('head',x=h[0]*.6,z=h[2]*.6); b.napak(); tombak(b,'R',(-.18,-.12+.1*math.sin(i),1),1.2,.95)
# penyergap: dari belakang, di depan kamera
for i,(f,p,a) in enumerate((('j2',(-.98,-.35),math.pi-.55),('j4',(1.12,.05),math.pi+.5))):
    b=tokoh(f,9+i,p,a); b.putar('spine05',x=16); b.putar('spine03',x=14); b.kaki('L',(.2,-.8,-.7),(.1,.75,-.8),(0,-1,-.2)); b.kaki('R',(-.25,-.1,-1),(-.1,.9,-.6),(0,-1,-.4)); b.lengan('L',(.6,-.8,-.4),(-.1,-.9,.45),.8); b.lengan('R',(-.7,-.1,-.6),(-.1,-.5,.9),.8); b.putar('head',x=-18); b.napak(); tombak(b,'R',(.05,-.65,.55) if i==0 else (-.05,-.6,.6),.9,.8)
kabut((.40,.42,.29),4.5,38,.8)
berkas(random.Random(5),12,kuat=.24)
kamera((.05,-2.9,1.28),(.03,3,1.33),36,5.,2.2)
s.cycles.samples=int(os.environ.get('SP','40')); s.cycles.sample_clamp_indirect=3; s.view_settings.exposure=.45; render('hook')
