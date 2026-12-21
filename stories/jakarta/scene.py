"""Terus, Terus… Hop! — uji adegan bukit. Tanda waktu bersumber dari rekaman."""
import json
import os
from math import sin, cos, atan, exp, pi
from pathlib import Path

import numpy as np

from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import Mesh, V, up, rot, tilt, roll, ease, eye3
from engine.scene import Scene
from stories.jakarta import city, wardrobe, cabin
from stories.jakarta.derek import SCALE, append, bed_height, compact, suitcase, tow

WORDS=json.loads(Path(__file__).with_name('words.json').read_text(encoding='utf-8'))
START=WORDS[81]['s']
def mark(i):
    return WORDS[i]['s']-START

END=mark(104)
STOP=mark(90)
FALL=mark(93)
UDIN=CharacterSpec("Udin","plain","#fffdf9","#ff7418","#152342",cheek="#ffb1ad")
JALI=CharacterSpec("Jali","knit","#fffefa","#751d35","#211b35",hat="#bc2440",cheek="#ffb4b0",expression="smile")
BENI=CharacterSpec("Beni","curl","#fffefa","#016b75","#ffbf3d",hair="#211e35",cheek="#ffb2aa",expression="neutral")
PARK=V(-2.74,0,2.31)


def on_ramp(z):
    """Solve both axle contacts, including the end of the approach shot."""
    half=1.4632*SCALE
    pitch=0.
    for _ in range(4):
        front=bed_height(z+half*cos(pitch))
        rear=bed_height(z-half*cos(pitch))
        pitch=atan((rear-front)/(2*half*cos(pitch)))
    return V(0,(front+rear)*.5,z),pitch


def base(t):
    pos,pitch=on_ramp(7.12-8.05*ease(-.98,STOP+.21,t))
    # One short, damped suspension rebound on the wheel stop.
    dt=max(0.,t-STOP)
    bounce=sin(20*dt)*exp(-6*dt)
    return pos,tilt(pitch-.009*bounce)


def steering_angle(t):
    return .11*sin(t*2.37)*(1.-ease(2.8,STOP,t))

def posture(s,t):
    dt=max(0.,t-STOP)
    recoil=-.18*sin(11*dt)*exp(-3.4*dt)
    startled=ease(FALL-.18,FALL+.13,t)-ease(FALL+.4,FALL+1.61,t)
    look=ease(.63,1.44,t)-ease(1.62,2.14,t)
    talk=ease(1.69,2.27,t)-ease(STOP-.01,STOP+.28,t)
    lean=(.016 if s<0 else -.057)+recoil+.058*look-.05*startled
    bank=.048*look*s+.062*talk*s
    return lean,bank,roll(bank)@tilt(lean)

def rider(m,t,s,actor,angle,acting=None,belted=True,gesture=None):
    bump=sin(max(0.,t-STOP)*16)*exp(-4*max(0.,t-STOP))
    startled=ease(FALL-.18,FALL+.13,t)-ease(FALL+.4,FALL+1.61,t)
    look=ease(.63,1.44,t)-ease(1.62,2.14,t)
    talk=ease(1.69,2.27,t)-ease(STOP-.01,STOP+.28,t)
    reaction=ease(FALL+.53,FALL+1.03,t)-ease(FALL+1.7,FALL+2.25,t)
    if s==1:
        turn=.83*look-.83*talk+reaction*.59
        mood="surprised" if t>.81 else "sad"
        if 1.85<t<4.31 and sin(15*t)>.39:
            mood="sad"
    else:
        turn=.24*look+.51*ease(2.4,3.66,t)-.54*ease(4.24,4.69,t)-reaction*.58
        mood="surprised" if t>FALL-.08 else ("neutral" if t>2.98 else "smile")
    if abs(t-(1.53 if s<0 else 2.83))<.067 or abs(t-5.11-.12*s)<.054:
        mood="blink"
    actor_mesh=Mesh()
    actor_mesh.materials=m.materials
    origin=cabin.anchor(s)
    lean,bank,B=posture(s,t)
    nod=-.076*look+.095*talk+.161*bump-.11*startled
    if acting:
        values=acting(s)
        turn,nod,mood=values[:3]
        if len(values)>3:
            lean+=values[3]
            bank+=values[4]
            B=roll(bank)@tilt(lean)
    actor_mesh.eye=(m.eye-origin)/cabin.SCALE
    zero=V(0,0,0)
    head,H=pose(actor_mesh,t,actor,zero,turn=turn,bank=bank,
         nod=nod,lean=lean,
         expression=mood,hip_anchor=zero,draw_limbs=False)
    wardrobe.crew(actor_mesh,head,H,s<0,zero,B)
    v,i=actor_mesh.pack()
    v[:,:3]=v[:,:3]*cabin.SCALE+origin
    append(m,v,i)
    brace=ease(STOP-.16,STOP+.2,t)-ease(STOP+.31,STOP+1.14,t)
    cabin.limbs(m,s,B,angle,brace,cabin.joints(s,B,angle,brace,gesture))
    if belted:
        cabin.restraint(m,s,B)


def occupants(m,t,open_side=0,acting=None,wheel=None,gesture=None,shift=0.):
    angle=steering_angle(t) if wheel is None else wheel
    cabin.cockpit(m,angle,open_side,shift)
    for s,actor in [(-1,JALI),(1,BENI)]:
        rider(m,t,s,actor,angle,acting,gesture=gesture)
    drop=ease(FALL-.163,FALL+.217,t)
    dt=max(0.,t-FALL-.158)
    lift=.129*abs(sin(14*dt))*exp(-4*dt)
    suitcase(m,V(.012,1.837-.424*drop+lift,-.994-.139*drop),
             roll(.11*sin(t*4)-drop*.36)@tilt(-drop*1.39))


def dress(m,head,H,stand,yaw,shoe_yaw=0.,whistle=True):
    """Cap brim, embroidered badge, reflective vest and brass whistle."""
    def cap(x,y,z):
        return head+H@V(x,y,z)
    m.shape(head,[.512,.522,.47,.296,.017],[.159,.239,.38,.484,.547],132,R=H)
    m.ball(cap(0,.181,.456),(.471,.051,.329),132,R=H)
    m.ball(cap(0,.549,0),.049,88)
    wardrobe.uniform(m,head,H,stand,yaw)
    if whistle:
        m.rod(cap(0,-.186,.426),cap(0,-.214,.72),.039,88)
        m.ball(cap(0,-.214,.706),(.098,.085,.108),88,R=H)
        m.box(cap(0,-.146,.707),(.063,.025,.066),81,R=H)
    else:
        A=rot(yaw)
        tip=stand+A@V(.042,1.822,.434)
        for d in (-1,1):
            m.rod(stand+A@V(d*.216,2.373,.277),tip,.016,81)
        m.ball(tip,(.079,.099,.068),88,R=A)
    for y in [1.677,1.875]:
        m.shape(stand,[.402,.402],[y,y+.077],129,R=rot(yaw),depth=.857)
    for s in (-1,1):
        m.box(stand+rot(yaw)@V(.164*s,2.116,.293),(.076,.432,.044),129,R=rot(yaw)@tilt(-.11))
        m.ball(stand+rot(shoe_yaw)@V(.196*s,.077,.118),(.151,.094,.238),81,R=rot(shoe_yaw))


def marshal(m,t):
    f=ease(STOP-.31,STOP+.061,t)
    arm=sin(5*t)
    right=PARK+V(.79,2.13+.17*arm+f*(.91-.17*arm),.48)
    left=PARK+V(-.43,1.49+.72*f,.32+.21*f)
    yaw=-.147+.34*(1.-ease(6.53,9.,t))
    feet=[(PARK+V(.196*s,0,.056*s),0,eye3) for s in (-1,1)]
    head,H=pose(m,t,UDIN,PARK,yaw=yaw,feet=feet,turn=.18-.45*ease(6.48,9.,t),
                nod=.076*sin(t*4),expression="blink" if abs(t-4.96)<.069 else "neutral",
                hands=(left,right))
    dress(m,head,H,PARK,yaw)
    # A red stop paddle turns to camera on the whistle.
    m.rod(right,right+up*.372,.041,81)
    top=right+up*.506
    A=rot(-.26)@tilt(pi/2)
    m.shape(top,[.001,.321,.321,.001],[-.046,-.045,.044,.045],83,R=A,n=9)
    m.shape(top,[.001,.275,.275,.001],[-.054,-.053,.056,.058],85,R=A,n=9)
    m.box(top+rot(-.26)@V(0,0,.062),(.379,.111,.035),94,R=rot(-.26))
    m.ball(PARK+V(.013,.012,.058),(.557,.008,.397),136)


def animate(m,t):
    robbers(m,t)
    marshal(m,t)


def robbers(m,t):
    """The compact, both occupants and the suitcase, plus the road reflection."""
    pos,R=base(t)
    interior=Mesh()
    interior.eye=R.T@(m.eye-pos)/SCALE
    interior.materials=m.materials
    compact(interior,(pos[2]-7.12)/SCALE)
    occupants(interior,t)
    v,i=interior.pack()
    v[:,:3]=pos+SCALE*(v[:,:3]@R.T)
    v[:,3:6]=v[:,3:6]@R.T
    append(m,v,i)
    # Mirror only the vehicle shell below the road. Skip hidden cabin geometry.
    reflected=v.copy()
    reflected[:,1]*=-1
    reflected[:,4]*=-1
    reflected[:,9]+=300
    faces=i.reshape(-1,3)
    append(m,reflected,faces[v[faces[:,0],9]>=80].ravel())


def camera(t,offset,aim,fov,bank=0):
    pos,R=base(t)
    return (t,pos+SCALE*(R@V(*offset)),pos+SCALE*(R@V(*aim)),fov,bank)


def shot(name,start,keys):
    return Shot(name,start,keys,light="noon",shadow=((0,0,-36),85),sd=.147,rim=.73,
                caption_y=.825 if name in ("beni","jali") else .685)


def two(t,x,bank):
    height=.114*cos(t*1.83)
    return camera(t,(x*1.48,2.19+height,3.31),(x*.48,1.409,.051),58,bank)


shots=[
    shot("bukit",0,[two(t,x,b) for t,x,b in [(-.22,-.102,-1),(0,-.103,-1),(.51,-.054,-.4),
         (1.11,.024,1.1),(1.62,.125,5.3),(2.08,.204,6.8),(2.99,.279,4.2),
         (3.83,.327,1.8),(4.54,.38,1.6)]]),
    shot("beni",mark(84),[
        camera(1.59,(-.198,2.057,1.139),(.423,1.377,.047),80,-1),
        camera(2.14,(-.133,2.063,1.143),(.432,1.377,.036),79,0),
        camera(2.77,(-.054,2.072,1.137),(.445,1.367,.054),78,1),
        camera(3.67,(.016,2.057,1.096),(.44,1.382,.024),76,2)]),
    shot("jali",mark(88),[
        camera(3.25,(.493,1.91,1.175),(-.402,1.368,.183),77,0),
        camera(3.82,(.388,1.92,1.204),(-.409,1.375,.164),76,1),
        camera(4.52,(.328,1.941,1.22),(-.422,1.399,.142),75,1)]),
    shot("hop",STOP-.21,[
        (STOP-.41,(-3.55,2.46,6.9),(-2.5,2.55,2.31),46,-3),
        (STOP+.06,(-3.08,2.62,6.21),(-2.396,2.51,2.31),51,-1),
        (STOP+.97,(-2.99,2.68,6.21),(-2.396,2.48,2.31),51,0)]),
    shot("derek",mark(91),[
        camera(5.,(.05,2.16,3.46),(0,1.492,0),55,-2),
        camera(5.68,(.014,2.11,3.38),(0,1.513,0),55,0),
        camera(6.24,(0,2.08,3.285),(0,1.532,0),55,1),
        camera(6.82,(-.135,2.04,3.521),(0,1.555,0),54,0),
        (7.35,(-1.,2.95,6.32),(0,3.27,.24),55,-1),
        (8.16,(-4.25,4.8,8.78),(0,2.463,-.54),62,-3),
        (9.22,(-9.,7.11,10.88),(0,1.78,-1.53),72,-3),
        (10.42,(-13.13,6.67,9.84),(0,1.32,-1.88),73,0),
        (11.94,(-14.86,5.98,7.11),(0,1.41,-1.94),74,1)]),
]
SFX=Path(__file__).parent/'sfx'
scene=Scene(length=END,shots=shots,world=lambda m:city.world(m,tow),animate=animate,
            cast=(UDIN,JALI,BENI),audio_start=START,music=.58,
            shader=city.scene.shader+Path(__file__).with_name('portrait.glsl').read_text(encoding='utf-8'),
            samples=((mark(82), SFX/'logam_berderit.wav', .087, .22),
                     (STOP-.28, SFX/'rem_decit.wav', .103, .1),
                     (FALL+.11, SFX/'gedebuk.wav', .29, 0),
                     (mark(95)+.49, SFX/'swoosh.wav', .13, -.28),
                     (mark(101), SFX/'denting.wav', .135, -.32)))

# Keep imports of the original tow sequence usable for its rig tests.
if __name__!='stories.jakarta.scene':
    part=os.environ.get('JAKARTA_PART','full')
    if part=='full':
        from stories.jakarta.film import scene
    else:
        from stories.jakarta import hook
        scene={part:{'kabin':scene,'hook':hook.scene}[part]}

