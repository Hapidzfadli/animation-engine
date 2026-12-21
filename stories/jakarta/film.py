"""Full Jakarta short. Times are in the uncut narration's clock."""
from dataclasses import replace
from math import pi, sin, cos, exp
from functools import lru_cache
import numpy as np

from engine.camera import Shot
from engine.scene import Scene
from engine.characters import pose
from engine.core import Mesh,V,rot,roll,tilt,up,ease,lerp,eye3
from . import scene as ramp, hook, action, city, motion, stunt
from .derek import append, compact, SCALE
from .hook import at
from .scene import UDIN, JALI, BENI, SFX, START


def take(name,idx,*keys,caption=.795):
    return Shot(name,at(idx),list(keys),light="noon",shadow=((0,0,-36),85),
                sd=.147,rim=.73,caption_y=caption)


def fish(t,x,y,z,bank=0):
    center=action.FISH+action.CART_R@V(x,0,0)
    return t,center+action.CART_R@V(-.36,y,z),center,53,bank


opening=hook.shots+[
    take("thamrin",11,
         (4.78,(-2,13,15),(-.1,14,-40),57,-4),
         (5.64,(-2.4,9.8,10),(-.1,11,-37),57,-2),
         (6.56,(-3,3.2,6),(-1,7,-30),62,2),
         (7.51,(-3.4,1.36,2),(-1,5,-27),67,4)),
    take("taksi",14,
         (6.08,(-.04,.34,-14.69),(2.57,1.25,-19.76),67,-9),
         (6.68,(-.36,.674,-8.24),(2.57,1.09,-11.17),69,-3),
         (7.16,(-.43,.624,-4.54),(2.57,1.06,-4.51),74,4),
         (7.58,(-.29,.377,-2.67),(2.57,1.,.77),80,7)),
    take("bank",16,
         (7.16,(-4,3.9,-2),(-16,3.49,-4),48,3),
         (7.94,(-5.6,2.35,-3),(-14.1,2.99,-4),57,1),
         (8.59,(-6.3,1.5,-4.58),(-12.72,2.26,-4),60,-2),
         (9.29,(-5.4,1.01,-5.74),(-11,1.94,-4),60,-4)),
    take("uang",21,
         (8.99,(-9.16,1.6,-.09),(-11.99,1.59,-2.89),48,-3),
         (9.59,(-8.36,1.45,-.33),(-10.,1.26,-2.75),52,3),
         (10.42,(-7.39,1.39,-.218),(-8.73,1.265,-2.6),52,7)),
    take("dor",24,
         (10.37,(-5.93,1.74,-1.23),(-8.78,2.47,-4.86),54,-5),
         (11.02,(-5.96,1.62,-1.58),(-8.78,2.57,-4.97),57,2),
         (11.86,(-6.23,1.48,-2.02),(-8.91,2.53,-5.),58,6)),
    take("percik",26,
         (11.02,(-4.06,.9,23.01),(-2.582,1.156,25.86),58,8),
         (11.36,(-3.59,.74,23.462),(-2.341,1.102,25.81),51,3),
         (11.88,(-3.124,.64,23.828),(-2.133,1.266,25.668),57,-4)),
    take("balas",26,
         (11.55,(-5.25,1.48,22.7),(-1.24,2.28,26.5),54,5),
         (12.47,(-4.77,1.95,24.07),(-1.52,2.45,26.44),51,0),
         (13.86,(-3.3,2.35,23.32),(-1.54,2.37,26.43),54,-5)),
    take("lele",29,fish(13.59,-.02,-.25,1.98,7),fish(14.15,-.06,-.185,1.79,5),
         fish(14.91,-1.99,-.63,9.74,-2),fish(15.56,-2.42,-.88,12.5,-1),fish(16.64,-2.65,-.96,13.28,0)),
    take("lompat",35,
         (15.28,(-2.3,5.91,8.87),(.48,2.11,-2.03),65,-7),
         (16.19,(-.72,4.18,7.68),(.54,2.21,-1.004),71,-2),
         (16.6,(.14,3.44,7.67),(.546,2.96,-.904),75,2),
         (17.04,(1.15,4.89,6.31),(.59,2.58,-.88),68,6),
         (17.43,(1.46,5.87,5.98),(.608,1.813,-.68),58,5)),
]
opening[-1]=replace(opening[-1],start=15.65)
opening[-4]=replace(opening[-4],start=11.226)

location=stunt.path


def interior(t,eye,aim,fov,bank=0):
    p=location(t)
    return (t,p+SCALE*V(*eye),p+SCALE*V(*aim),fov,bank)


def front(t,x,fov=58,bank=0):
    return interior(t,(x,2.14,3.35),(.03*x,1.482,0),fov,bank)


U=V(-2.08,0,19.63)
GUIDE=V(-2.71,0,6.44)
middle=[
    take("masuk",38,
         interior(17.1,(.38,3.01,2.804),(0,1.324,.04),66,4),
         interior(17.45,(.16,2.315,2.92),(0,1.344,.04),61,1),
         interior(17.81,(-.19,2.1,3.41),(0,1.354,.04),61,-2),
         interior(18.24,(-.26,1.93,3.6),(0,1.302,.04),64,-3)),
    take("gas",39,
         (17.91,(-4.16,.42,6.56),(1,1.146,.68),68,-6),
         (18.32,(-4.92,.75,8.92),(.91,1.402,5.47),75,-2),
         (18.66,(-5.44,1.21,12.25),(1.07,1.362,12.15),80,3),
         (18.98,(-4.21,1.67,14.15),(.93,1.334,17.048),74,7)),
    take("tutup",41,
         (18.65,(.41,2.45,17.54),(.01,1.46,25.79),67,-5),
         (19.21,(.12,2.48,20.94),(.03,1.47,25.81),63,1),
         (19.76,(.06,2.54,21.17),(0,1.48,25.81),62,0)),
    take("rem",42,
         (19.14,(4.39,.39,24.875),(.694,1.337,19.88),65,6),
         (19.49,(3.72,.576,24.651),(.622,1.442,19.74),67,-2),
         (20.22,(2.81,1.304,24.34),(.574,1.617,19.57),72,-5)),
    take("belakang",43,front(19.88,-.36,57),front(20.44,.143,54,-2),front(21.14,.31,50,-4)),
    take("koper",45,
         interior(20.85,(.004,1.985,.674),(0,1.934,-1.03),62,3),
         interior(21.62,(.002,1.985,.147),(0,1.951,-1.),60,0),
         interior(22.94,(.002,1.97,-.17),(0,1.919,-1.),59,-3)),
    take("ketuk",48,
         interior(22.54,(.432,1.998,1.218),(-.455,1.59,.106),66,0),
         interior(23.67,(.41,1.961,1.16),(-.73,1.62,.155),66,-1),
         interior(24.41,(.224,1.95,.997),(-1.24,1.68,.284),62,2),
         interior(25.54,(.11,1.99,.865),(-1.694,1.74,.219),58,0)),
    take("bantu",53,
         (25.21,(.47,2.56,20.59),(-2.12,2.52,19.68),55,-2),
         (26.44,(.12,2.59,20.21),(-2.16,2.57,19.62),61,1),
         (27.64,(.11,2.61,20.32),(-2.12,2.61,19.65),58,2)),
    take("udin",57,
         (27.27,(-1.282,1.73,23.23),(-2.14,2.06,19.72),60,4),
         (28.28,(-1.48,1.73,22.91),(-2.14,2.24,19.66),54,1),
         (29.74,(-1.245,1.97,22.44),(-2.09,2.59,19.63),45,-3)),
    take("curiga",61,
         interior(29.4,(-.16,2.,1.15),(.423,1.531,.01),67,-2),
         interior(30.6,(-.22,1.93,1.11),(.43,1.566,.028),61,1),
         interior(31.88,(-.26,1.88,1.077),(.44,1.586,.027),56,2)),
    take("langganan",66,
         interior(31.52,(.36,1.935,1.128),(-.423,1.508,.045),65,2),
         interior(32.77,(.21,1.871,1.112),(-.431,1.572,.047),59,0),
         interior(34.28,(.116,1.831,1.074),(-.43,1.59,.01),55,-2)),
    take("gigi",71,
         interior(32.91,(.317,1.626,1.068),(-.129,1.176,.299),63,5),
         interior(33.53,(.266,1.536,.911),(-.054,1.136,.307),56,-2),
         interior(34.26,(.23,1.524,.833),(-.027,1.116,.214),59,-7)),
    take("peluit",72,
         (33.98,(-3.22,2.29,9.12),(-2.701,2.592,6.44),51,-2),
         (34.64,(-2.829,2.561,8.653),(-2.696,2.711,6.47),43,0),
         (35.23,(-2.44,2.652,8.47),(-2.648,2.769,6.51),40,1),
         (35.96,(-2.15,2.657,8.91),(-2.599,2.547,6.52),46,1)),
    take("kiri",76,
         (35.59,(-1.49,2.67,10.47),(-2.706,2.185,6.44),58,3),
         (36.57,(-2.22,2.39,10.66),(-2.59,2.18,6.44),64,-3),
         (38.14,(-3.21,1.534,10.89),(-2.732,1.914,6.5),60,0)),
    take("mundur",78,
         (36.41,(-2.82,1.47,8.66),(.69,1.371,19.31),53,-5),
         (37.15,(-3.647,1.05,9.),(1.54,1.486,16.732),57,0),
         (37.98,(-4.32,.69,8.64),(1.73,1.587,12.8),69,5)),
    take("terus",79,
         (37.05,(9.69,7.35,13.37),(1.22,1.166,15.44),81,8),
         (37.78,(9.97,7.88,12.96),(1.09,1.22,13.677),77,2),
         (38.42,(9.563,7.25,12.913),(.93,1.294,12.271),79,-5),
         (39.23,(8.97,5.61,13.846),(.46,1.374,10.222),81,-8)),
    take("ban",80,
         (38.96,(-3.44,.71,12.84),(-1.36,.78,11.85),63,4),
         (39.71,(-3.784,.31,12.23),(-1.26,.747,10.39),57,-3),
         (40.48,(-3.292,.436,11.96),(-1.33,.833,8.901),62,2)),
]
middle[3]=replace(middle[3],start=19.49)
middle[-2]=replace(middle[-2],start=37.13,sd=.172)
middle[-3]=replace(middle[-3],start=36.44)
middle[-4]=replace(middle[-4],keys=[*middle[-4].keys[:2],(37.42,(-3.21,1.534,10.89),(-2.732,1.914,6.5),60,0)])


def acting(t,s):
    look_back=ease(20.,20.65,t)-ease(22.27,23.42,t)
    look_out=ease(23.57,24.376,t)-ease(28.875,30.08,t)
    talk=ease(29.25,29.92,t)-ease(33.23,34.08,t)
    guide=ease(34.1,35.38,t)-ease(38.68,40.18,t)
    turn=s*1.56*look_back-1.11*look_out-s*.79*talk-.62*guide
    jolt=stunt.driver_reaction(t,s)
    nod=jolt+.058*sin(5*t+s)-.099*look_back
    mood="surprised" if t<24.85 else ("neutral" if s<0 else "sad")
    if s<0 and 31.5<t<36:
        mood="smile"
    if (s>0 and 29.63<t<31.21) or (s<0 and 31.7<t<33.5):
        nod+=.094*sin(13*t)
        if sin(20*t)>.09:
            mood="surprised"
    if 37<t:
        mood="smile" if s<0 else "sad"
    if any(abs(t-center-.105*s)<.058 for center in (17.51,19.85,23.81,28.71,31.51,33.95,36.5,39.25)):
        mood="blink"
    recoil=stunt.driver_reaction(t,s)
    tap=stunt.bounce(t,23.836+.081*s,24)
    lean=.11*look_back+.068*talk+.117*sin(10*t)*talk+.81*recoil
    bank=-.142*look_out+s*.094*look_back+.137*tap+.065*sin(7*t)*talk
    return turn,nod+.291*tap,mood,lean,bank


def car(m,t):
    stunt.vehicle(m,t,lambda s:acting(t,s))


def guide(m,t):
    early=t<34
    p=U if early else GUIDE
    a=(1.214 if m.shot!="udin" else .424) if early else .156
    R=rot(a)
    tap=sum(exp(-((t-u)/.066)**2) for u in (23.83,24.06,24.31))
    wave=sin(6.3*t)
    if early:
        offer=ease(24.82,25.63,t)
        hand=lerp(p+V(.824+.212*tap,2.19+.146*tap,.383),
                  p+V(.515,2.39+.311*wave,-.39),offer)
        other=p+R@V(-.52,1.51+.113*wave,.19)
        other=lerp(other,p+R@V(-.33,2.61,.346),ease(27.42,27.87,t)-ease(28.51,29.07,t))
        motion.tap_burst(m,t,p+V(1.147,2.331,.398))
    else:
        whistle=ease(34.24,34.59,t)-ease(35.29,35.73,t)
        left=ease(35.75,36.12,t)-ease(36.56,36.95,t)
        direct=ease(35.38,35.89,t)
        hand=p+R@V(.68+.52*left,1.61+.968*direct+.236*wave,.42)
        other=p+R@V(-.61-.214*left,1.62+.72*direct-.27*wave,.395)
        hand=lerp(hand,p+R@V(.151,2.62,.65),whistle)
    head,H=pose(m,t,UDIN,p,yaw=a,hands=(other,hand),turn=.168*sin(t*4.3),
                nod=.081*wave,expression="blink" if abs(t-26.93)<.062 or abs(t-35.12)<.085 else "neutral")
    ramp.dress(m,head,H,p,a,a,whistle=not early)
    m.ball(p+up*.012,(.512,.009,.47),136)


def shift(sh):
    return replace(sh,start=sh.start+START,keys=[(t+START,*args) for t,*args in sh.keys])


hill=[shift(sh) for sh in ramp.shots]
hill.insert(1,take("tanjakan",82,
         (40.68,(3.51,.951,2.282),(1.61,1.01,3.416),61,-4),
         (41.31,(3.75,1.262,1.391),(1.586,1.377,2.13),58,2),
         (42.24,(3.97,1.85,-.263),(1.428,1.643,.579),66,6)))

def parked(t,eye,aim,fov,bank=0):
    p,R=ramp.base(ramp.END)
    return (t,p+SCALE*(R@V(*eye)),p+SCALE*(R@V(*aim)),fov,bank)


closing=[
    take("kaca",104,
         (51.53,(-6.68,2.48,-5.31),(-1.86,2.58,-6.78),50,-4),
         (52.37,(-5.684,2.68,-5.13),(-1.891,2.74,-6.78),51,-2),
         (53.4,(-4.38,2.919,-4.06),(-2.415,3.11,-6.69),48,0)),
    take("rupiah",108,
         (53.11,(-4.05,2.91,-3.34),(-2.604,3.161,-6.78),38,1),
         (54.09,(-3.97,2.96,-3.65),(-2.984,3.09,-6.74),38,0),
         (55.56,(-4.23,2.8,-2.14),(-3.145,2.95,-6.84),55,0)),
    take("empat",112,
         (55.17,(-3.58,2.516,-3.72),(-4.133,2.605,-7),51,-3),
         (56.19,(-3.123,2.53,-4.48),(-4.088,2.61,-7.06),46,1),
         (57.34,(-3.319,2.543,-4.21),(-4.276,2.584,-7.007),57,1),
         (59.,(-3.624,2.617,-4.15),(-4.272,2.57,-7.01),56,0)),
    take("lho",119,
         (58.59,(-4.25,3.019,-4.82),(-2.487,3.183,-6.52),47,-3),
         (59.54,(-4.013,3.06,-4.91),(-2.505,3.192,-6.535),44,0),
         (60.6,(-3.89,3.08,-4.946),(-2.5,3.205,-6.52),43,2)),
    take("atas",122,
         (60.29,(-11.73,4.34,-4.71),(-1.79,2.4,-4.716),74,-3),
         (60.79,(-12.53,5.32,-3.5),(-1.34,2.357,-3.66),81,-2),
         (61.36,(-13.14,6.32,-2.3),(-.87,2.356,-3.346),84,0)),
    take("diam",125,
         parked(61.07,(-.22,2.05,3.281),(0,1.55,0),55,-1),
         parked(61.64,(-.05,1.98,3.1),(0,1.586,0),54),
         parked(62.49,(.01,1.967,3.062),(0,1.59,0),54))
]


def payment(m,t):
    if m.shot=="diam":
        p,R=ramp.base(ramp.END)
        q=Mesh()
        q.eye=R.T@(m.eye-p)/SCALE
        q.materials=m.materials
        compact(q,0.)
        def reaction(s):
            look=ease(61.12,61.61,t)-ease(61.78,62.15,t)
            mood="blink" if abs(t-61.86)<.079 else ("surprised" if s>0 else "neutral")
            return -s*.834*look,.115*look+.135*stunt.bounce(t,61.903),mood,.104*look,s*.1*look
        ramp.occupants(q,ramp.END,acting=reaction)
        v,i=q.pack()
        v[:,:3]=p+SCALE*(v[:,:3]@R.T)
        v[:,3:6]=v[:,3:6]@R.T
        append(m,v,i)
        return
    clock=min(4.52,t-52.2)
    if m.shot=="kaca":
        f=ease(52.26,52.92,t)
        if f<.999:
            m.box(hook.CAB+V(-1.862,3.13-.457*f,-.28),(.057,.925*(1.-f),2.247),84)
        q=Mesh()
        q.materials=m.materials
        d=V(1.411,-.131,0)*(1.-ease(52.56,53.32,t))
        q.eye=m.eye-d
        hook.driver(q,clock)
        hook.banknote(q,clock)
        v,i=q.pack()
        v[:,:3]+=d
        append(m,v,i)
        return
    if m.shot!="empat":
        hook.driver(m,clock)
        hook.banknote(m,clock)
    if m.shot=="lho":
        return
    p=hook.STAND
    a=.4 if m.shot=="empat" else hook.UDIN_YAW
    R=rot(a)
    shake=sin((t-55.67)*14.2)*(ease(55.55,55.91,t)-ease(56.59,56.97,t))
    four=ease(56.91,57.26,t)-ease(58.46,58.8,t)
    point=ease(60.23,60.77,t)
    hand=p+R@V(-.48-.078*four+.049*four*sin(12*t),1.52+.843*four+.24*stunt.bounce(t,57.171),.21+.384*four)
    other=p+V(.43,1.65,0)+V(-.89,1.582,.976)*point
    head,H=pose(m,t,UDIN,p,yaw=a,hands=(hand,other),turn=.49*shake,
                nod=-.247*point+.071*sin(t*6),expression="smile" if t>57.03 else "neutral")
    ramp.dress(m,head,H,p,a,a,False)
    if four>.01:
        m.ball(hand,(.139,.122,.098),132,R=R)
        m.rod(hand-up*.115,hand-up*.075,.113,88)
        for j in range(4):
            k=j-1.5
            tip=hand+R@V(k*.091,(.365-.048*k*k)*four,.01)
            m.rod(hand+R@V(k*.057,.026,.0),tip,.033,132)
            m.ball(tip,.033,132)
    if point>0:
        m.rod(other,other+V(.032,.208,.15)*point,.045,81)
    m.ball(p+up*.01,(.587,.008,.51),136)
    if m.shot=="atas":
        ramp.robbers(m,ramp.END)


def animate(m,t):
    name=m.shot
    motion.traffic(m,t,by_name[name])
    if name=="bayar":
        append(m,*action.truck())
        hook.driver(m,t)
        hook.banknote(m,t)
        hook.udin(m,t)
    elif name in ("taksi","thamrin"):
        motion.taxi(m,t)
    elif name in ("bank","uang","dor"):
        action.escape(m,t)
        motion.banknotes(m,t-9.274,V(-10.89,1.55,-2.842),8)
    elif name in ("percik","balas"):
        action.patrol(m,t)
        motion.sparks(m,t,V(-2.39,1.16,25.687))
    elif name=="lele":
        action.impact(m,t)
    elif name=="lompat":
        car(m,t)
        motion.banknotes(m,t-15.48,V(-2.33,2.45,-3.7),11)
    elif name in {s.name for s in middle}:
        if name not in ("kiri","peluit"):
            car(m,t)
        if name in ("ketuk","bantu","udin","peluit","kiri"):
            guide(m,t)
        if name in ("gas","tutup","rem","mundur","terus","ban"):
            motion.roadside(m,t)
    elif name in {s.name for s in hill}:
        append(m,*action.truck())
        ramp.animate(m,t-START)
        if name=="tanjakan":
            p,R=ramp.base(t-START)
            motion.spray(m,p+R@V(1.096,.021,-1.463)*SCALE,V(.628,0,1.294),t,.58)
    elif name!="thamrin":
        append(m,*action.truck())
        payment(m,t)


def sample(t,name,gain,pan=0):
    return t,SFX/(name+'.wav'),gain,pan


samples=[
    sample(1.31,"kertas",.137),sample(3.57,"pukul",.115,-.21),
    sample(5.978,"mesin",.072,.18),sample(6.843,"cipratan_kecil",.125,.35),
    sample(7.19,"desir_cepat",.136),sample(9.29,"kertas",.125),
    sample(11.23,"melesat",.15),sample(11.38,"logam_bentur",.237,-.31),
    sample(11.404,"percikan_gesek",.038),sample(15.54,"kertas",.12),
    sample(15.67,"swoosh",.167,-.14),sample(16.219,"decit",.116,-.37),
    sample(16.415,"desir_cepat",.112,.34),sample(16.63,"gedebuk",.14),
    sample(17.08,"gedebuk",.21,-.35),sample(17.28,"gedebuk",.194,.31),
    sample(17.74,"mesin",.126),sample(18.35,"cipratan_kecil",.204),
    sample(18.794,"rem_decit",.139),sample(19.192,"pukul",.134),
    sample(33.573,"klik_kayu",.215),sample(33.718,"bip",.072),
    sample(36.284,"decit",.135),sample(36.56,"bip",.043),sample(37.151,"pukul",.238,.22),
    sample(37.43,"boing",.115),sample(38.16,"bip",.039),sample(38.79,"cipratan_kecil",.141),
    sample(39.69,"bip",.041),sample(40.864,"logam_bentur",.101),
    sample(4.73,"swoosh",.21),sample(5.92,"klakson",.048,.37),
    sample(7.36,"langkah",.174,-.28),sample(8.76,"langkah",.194,.21),
    sample(9.5,"denting",.107),sample(13.52,"melesat",.173,.39),
    sample(13.73,"kertas_robek",.14),sample(13.974,"logam_bentur",.092),
    sample(14.58,"boing",.081),sample(16.69,"desir_cepat",.146),
    sample(17.37,"pintu",.187,-.36),sample(17.53,"pintu",.126,.34),
    sample(18.78,"hentak_bass",.129),sample(20.99,"swoosh",.108),
    sample(21.87,"klik_kayu",.163),sample(23.81,"ketuk_kayu",.229,-.37),
    sample(27.51,"denting",.114),sample(31.44,"boing",.049),
    sample(36.51,"mesin",.052),
    sample(38.96,"kabel_putus",.037),
    sample(52.26,"logam_berderit",.058),sample(53.63,"kertas",.136),
    sample(56.06,"desir_cepat",.076),sample(57.19,"denting",.098),
    sample(58.81,"boing",.063),sample(60.67,"swoosh",.117),
    sample(61.46,"klik_kayu",.156),sample(61.892,"denting",.142)
]
for n,t in enumerate(action.GUN_TIMES):
    pan=.26 if n<2 else -.24
    samples.extend([sample(t,"ledakan",.139,pan),sample(t,"pukul",.162,pan)])
samples.extend((t+START,*rest) for t,*rest in ramp.scene.samples)
by_name={sh.name:sh for sh in opening+middle+hill+closing}
scene=Scene(length=62.32,shots=opening+middle+hill+closing,
            world=lambda m:city.world(m,action.stage,bank=True,traffic=True),animate=animate,
            cast=(UDIN,JALI,BENI,hook.SOPIR),music=.58,
            shader=ramp.scene.shader,samples=tuple(sorted(samples)),
            cues=((34.89,"whistle"),(44.51,"whistle")))



