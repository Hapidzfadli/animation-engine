"""Terus, Terus… Hop! — hook 0–4,88 dtk. "Polisi ini baru saja membayar orang yang membantu dua perampok kabur."

Kronologinya sesudah babak 7: mobil perampok sudah di atas bak. Mobil itu tetap digambar,
tetapi kamera tidak boleh memperlihatkannya (lihat brief-hook.md dan test_hook.py).

Tata letak: sopir derek bersandar keluar jendela kiri kabin (-X), menghadap Pak Udin.
Kamera berdiri di sisi kiri truk dan menghadap ke depan (-Z), jadi bak dan mobil di
belakangnya. Sisi kiri juga sisi yang kena cahaya kunci potret.
"""
import json
from math import pi, sin
from pathlib import Path

from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, rot, roll, tilt, ease, lerp
from engine.scene import Scene
from stories.jakarta import city
from stories.jakarta.city import label
from stories.jakarta.derek import CAB, WINDOW, tow
from stories.jakarta.scene import UDIN, END as PARKED, dress, robbers

WORDS=json.loads(Path(__file__).with_name('words.json').read_text(encoding='utf-8'))
def at(i):
    return WORDS[i]['s']

PAY=at(4)        # membayar
PERSON=at(5)     # orang
HELP=at(7)       # membantu
ROBBER=at(9)     # perampok
LENGTH=at(11)    # Lima: potong ke bank

SIDE=-1
SOPIR=CharacterSpec("Sopir","plain","#fffaf4","#24386a","#121c38",cheek="#ffb0a8",expression="smile")

# Driver: seated, leaning out of the open window, turned a little toward the camera.
# Hip low inside the cab, torso over the sill, the whole head clear of the window frame
# so its shaded cheek edge is not hidden by the rear pillar.
SEAT=CAB+V(SIDE*1.35,2.2,(WINDOW[0]+WINDOW[1])/2)
LEAN=.75
DRIVER_YAW=-pi/2+.3
STAND=V(-4.12,0,-7.05)      # Pak Udin, facing the cab
UDIN_YAW=pi/2-.3


def driver_hand(t):
    reach=ease(PAY-.18,PAY+.38,t)
    back=ease(ROBBER-.05,ROBBER+.32,t)
    return V(-2.5-.5*reach+.2*back, 2.85+.08*reach+.012*sin(3.1*t), SEAT[2]+.3+.05*reach)


def note_pose(t):
    """The note faces the camera (+Z). Its long side runs from the glove toward Udin (-X)."""
    hand=driver_hand(t)
    sway=.057*sin(7.3*t)*ease(PAY,PAY+.5,t)+.178*sin(18*t)*(ease(3.14,3.52,t)-ease(3.77,4.35,t))
    R=roll(.1+sway)
    return hand+R@V(-.33,-.03,.03),R


def banknote(m,t):
    c,R=note_pose(t)
    m.box(c,(.62,.29,.008),128,R=R)
    m.box(c+R@V(0,0,.005),(.56,.23,.002),131,R=R)
    m.box(c+R@V(-.17,0,.0075),(.16,.18,.002),128,R=R)
    for z,Q in ((.009,R),(-.009,R@rot(pi))):
        label(m,"2000",c+R@V(.07,.012,z),.27,.12,81,Q)
        label(m,"RUPIAH",c+R@V(.07,-.07,z),.2,.042,81,Q)


def police_cap(m,head,H):
    def cap(x,y,z):
        return head+H@V(x,y,z)
    m.shape(head,[.516,.528,.6,.63,.6,.012],[.15,.24,.4,.47,.52,.535],81,R=H)
    m.shape(head,[.53,.53],[.2,.29],88,R=H)
    m.ball(cap(0,.2,.43),(.44,.045,.3),123,R=H@tilt(.12))
    badge=H@tilt(-.3)
    m.ball(cap(0,.36,.52),(.085,.1,.03),88,R=badge)
    m.ball(cap(0,.365,.545),(.05,.06,.02),81,R=badge)


def driver(m,t):
    back=ease(ROBBER+.1,ROBBER+.5,t)
    blink=abs(t-.9)<.06 or abs(t-4.66)<.06
    mood="blink" if blink else ("surprised" if t>ROBBER+.3 else "smile")
    lean=LEAN-.101*back+.034*sin(4.2*t)
    hip=SEAT+V(0,.008*sin(3.3*t),0)
    head,H=pose(m,t,SOPIR,V(SEAT[0],0,SEAT[2]),yaw=DRIVER_YAW,lean=lean,
                turn=-.1*ease(PAY,PAY+.5,t),nod=.05+.08*ease(PAY-.2,PAY+.3,t)-.12*back,
                expression=mood,hip_anchor=hip,draw_limbs=False,id="sopir")
    police_cap(m,head,H)
    B=rot(DRIVER_YAW)@tilt(lean)
    # Camera-side arm out of the window: navy sleeve, white glove pinching the note.
    shoulder=hip+B@V(.33,.872,.034)
    hand=driver_hand(t)
    elbow=(shoulder+hand)/2+V(.04,-.2,.08)
    m.rod(shoulder,elbow,.075,81)
    m.ball(elbow,.075,81)
    m.rod(elbow,hand+V(.1,0,0),.068,81)
    m.ball(hand+V(.1,0,0),(.07,.085,.085),131)
    m.ball(hand,(.09,.075,.08),131)
    c,R=note_pose(t)
    for dz in (.035,-.035):
        tip=c+R@V(.25,.02,dz)
        m.rod(hand,tip,.032,131)
        m.ball(tip,.034,131)
    # The other arm rests on the wheel inside.
    m.rod(hip+B@V(-.33,.872,.034),hip+B@V(-.3,.5,.45),.075,81)


def udin_hand(t):
    raised=ease(ROBBER-.42,ROBBER-.02,t)
    if raised<=0:
        return None
    c,R=note_pose(t)
    palm=c+R@V(-.18,0,0)+V(0,0,.09)
    low=STAND+V(.3,1.45,.32)
    return lerp(low,palm,raised)


def udin(m,t):
    glance=ease(HELP-.06,HELP+.3,t)-ease(ROBBER-.4,ROBBER-.05,t)
    blink=abs(t-1.95)<.06 or abs(t-4.2)<.06
    head,H=pose(m,t,UDIN,STAND,yaw=UDIN_YAW,turn=-.1-.35*glance,
                nod=.04-.3*glance+.05*ease(ROBBER,ROBBER+.3,t),
                expression="blink" if blink else "neutral",
                hands=(udin_hand(t),None),id="udin")
    dress(m,head,H,STAND,UDIN_YAW,shoe_yaw=UDIN_YAW,whistle=False)


def animate(m,t):
    robbers(m,PARKED)
    driver(m,t)
    banknote(m,t)
    udin(m,t)


def shot(name,start,keys):
    return Shot(name,start,keys,light="noon",shadow=((0,0,-36),85),sd=.16,rim=.73,caption_y=.79)


shots=[
    shot("bayar",0,[
        (-.3,(-3.9,2.95,-3.25),(-2.42,3.25,-6.75),38,1),
        (0,(-3.9,2.95,-3.3),(-2.43,3.25,-6.75),38,1),
        (PAY,(-3.98,2.88,-3.45),(-2.9,3.08,-6.75),38,0),
        (PERSON+.15,(-4.3,2.78,-2.05),(-3.05,3.02,-6.85),60,-1),
        (ROBBER,(-4.26,2.78,-2.2),(-3.07,3.0,-6.85),60,-1),
        # Ease back and down so Udin's planted shoes enter under the caption.
        (LENGTH-.2,(-4.38,2.82,-1.75),(-3.15,2.52,-6.9),60,0),
        (LENGTH+.3,(-4.39,2.82,-1.7),(-3.15,2.5,-6.9),60,0)]),
]


def world(m):
    city.world(m,lambda q:tow(q,open_window=SIDE))


scene=Scene(length=LENGTH,shots=shots,world=world,animate=animate,
            cast=(UDIN,SOPIR),audio_start=0,music=.58,
            shader=city.scene.shader+Path(__file__).with_name('portrait.glsl').read_text(encoding='utf-8'))
