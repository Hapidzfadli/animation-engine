"""Flashback. A short run across the pavement, the exchange, then the catfish."""
from math import pi, cos, sin, exp
from functools import lru_cache
import numpy as np

from engine.animation import steps
from engine.characters import pose
from engine.core import Mesh,V,rot,roll,tilt,up,ease,eye3
from . import city, wardrobe, hook
from .scene import JALI,BENI
from .derek import append,suitcase,tow

FACADE=V(-16,.21,-4)
EAST=rot(pi/2)
CART=V(12.87,.23,-10)
CART_R=rot(-.83)
FISH=CART+CART_R@V(2.56,2.584,1.96)
PATROL=V(0,0,28.3)
COP=V(-1.35,0,26.55)
GUN_TIMES=(10.64,11.,12.44,12.86)
def bank(m):
    def block(x,y,z,w,h,d,k):
        m.box(FACADE+EAST@V(x,y,z),(w,h,d),k,R=EAST)
    block(0,5,-1.75,14,10,3.1,102)
    for s in (-1,1):
        for j in range(5):
            block(s*(3.18+.76*j),2.44,.012,.124,4.88,.384,88)
        block(s*2.39,2.35,.17,1.02,4.7,.27,84)
        block(s*1.9,2.27,.35,.079,4.46,.14,90)
        block(s*1.44,2.32,.085,.146,4.63,.127,82)
        block(s*1.636,1.78,.36,.058,1.52,.09,88)
        for i in range(5):
            block(s*(3.53+.55*i),4.67,.88,.27,.053,.92,90)
        block(s*6.9,3.31,0,.31,6.62,1.,83)
    block(0,2.35,-.03,3.64,4.7,.11,81)
    block(0,4.81,.92,14.06,.19,2.64,132)
    block(0,5.83,.28,13.75,1.88,1.13,132)
    block(0,6.71,.86,13.8,.068,.056,90)
    block(0,4.87,2.24,14.08,.072,.052,88)
    city.label(m,"BANK",FACADE+EAST@V(.61,5.81,.86),3.96,1.02,94,EAST)
    for j in range(3):
        m.box(FACADE+EAST@V(-2.41+.28*j,5.72+.14*j,.899),
              (.222,.65,.099),88,R=EAST@roll(-.31))
    for i in range(8):
        block(0,7.1+.28*i,.24,13.74,.055,.14,82)

def closure(m):
    city.vehicle(m,PATROL,pi/2,83)
    m.box(PATROL+V(-.21,1.82,0),(1.58,.094,.4),81)
    for s in (-1,1):
        m.box(PATROL+V(-.21+.391*s,1.97,0),(.74,.21,.38),91 if s>0 else 92)
        m.box(PATROL+V(0,.82,1.112*s),(2.41,.477,.043),132)
        city.label(m,'POLISI',PATROL+V(0,.82,1.14*s),1.81,.321,94,rot(pi if s<0 else 0))
    for x in (-5,0,5):
        p=V(x,0,25.81)
        for s in (-1,1):
            m.box(p+V(1.66*s,.64,0),(.18,1.28,.16),81)
            m.box(p+V(1.66*s,.068,0),(.54,.14,.74),82)
            m.ball(p+V(1.66*s,1.35,0),.115,96)
        m.box(p+up*.91,(4.52,.55,.177),129)
        for n in range(-5,6):
            m.box(p+V(n*.401,.91,-.098),(.211,.489,.026),85,R=roll(.427))
        if x==0:
            m.box(p+V(0,1.532,0),(2.94,.64,.153),85)
            city.label(m,"DITUTUP",p+V(0,1.54,-.084),2.51,.408,94,rot(pi))
    for i in range(9):
        city.tower(m,16.*(i-4),44+(i%3)*7,14.,11.,25.+4*(i%4),i)
    for s in (-1,1):
        for i in range(3):
            city.palm(m,V(12.8*s,.16,21+6*i),8.5,35+i)
            city.tower(m,24.*s,24+14*i,13.,13.,31.+7*i,i)

def stage(m):
    bank(m)
    closure(m)

@lru_cache(None)
def truck():
    m=Mesh()
    tow(m,open_window=-1)
    return m.pack()

def weapon(m,hand,R,t,times):
    dt=min((t-a for a in times if t>=a-.018),default=2.)
    kick=max(0.,1.-abs(dt)/.2)
    R=R@tilt(-.28*kick)
    def at(x,y,z):
        return hand+R@V(x,y,z)
    m.box(at(0,.035,.005),(.108,.324,.119),81,R=R@tilt(-.19))
    m.box(at(0,.184,.16),(.149,.153,.565),82,R=R)
    m.box(at(0,.145,.175),(.155,.055,.562),123,R=R)
    m.box(at(0,.28,.327),(.039,.052,.071),88,R=R)
    muzzle=at(0,.19,.477)
    m.rod(at(0,.19,.391),muzzle,.063,123)
    if dt<.092:
        k=.96-.68*abs(dt)/.092
        m.uniforms.update(flash=k*.53,burst=muzzle)
        for j in range(7):
            u=j*pi*2/7
            m.rod(muzzle,muzzle+R@V(.283*cos(u),.283*sin(u),.32+.16*sin(j*4))*k,.032,96)
        m.ball(muzzle+R@V(0,0,.18*k),V(.153,.158,.39)*k,90,R=R)
        m.rod(muzzle,muzzle+R@V(0,0,1.43*k),.02,90)

def escape(m,t):
    pace=4.86
    for s,spec in ((1,BENI),(-1,JALI)):
        phase=pace*(min(9.99,t)-7.04)
        stride=.473
        def place(u):
            x=-16.08+stride*u+(.23 if s<0 else 0.)
            return V(x,.214*(1.-ease(-10.42,-9.67,x)),-4.-s*.796)
        feet=steps(phase,lambda j,d:place(j+.43)+EAST@V(.171*d,0,0),
                   heading=lambda j:pi/2,contact=.71)
        swing=cos(phase*pi)
        p=place(phase)
        stopping=ease(9.8,10.24,t)
        a=pi/2-.73*stopping
        A=rot(a)
        dt=min((t-u for u in GUN_TIMES[:2] if u<=t),default=5.)
        recoil=sin(24*dt)*exp(-9*dt)
        lean=.235*(1.-stopping)-.162*recoil
        B=A@tilt(lean)
        hip=p+up*(1.36+.138*sin(phase*pi)**2-.29*stopping*(1 if s<0 else .45))
        lift=ease(10.17,10.58,t)
        hands=[p+A@V(d*.486,1.83+.16*swing**2,.05+d*swing*.57) for d in (-1,1)]
        if s<0:
            hands[0]=p+A@V(-.59,1.485+.096*swing,.14-.15*swing)
        else:
            hands[1]=p+A@V(.46,1.48+.89*lift+.26*recoil,.28+.64*lift-.19*recoil)
        head,H=pose(m,t,spec,p,yaw=a,turn=-.19+.22*swing,lean=lean,hip_anchor=hip,
                    expression='surprised' if s<0 else 'determined',hands=hands,feet=feet)
        wardrobe.crew(m,head,H,s<0,hip,B)
        for foot,_,S in feet:
            m.ball(foot+S@V(0,.084,.077),(.116,.093,.225),81,R=S)
        if s<0:
            r=rot(.84)@roll(.096*swing)@tilt(.28*swing)
            suitcase(m,hands[0]-r@V(0,.46,0),r)
        else:
            weapon(m,hands[1],A@tilt(1.06*(1-lift)),t,GUN_TIMES[:2])
        m.ball(V(p[0],p[1]+.011,p[2]),(.668,.01,.326),136)

def patrol(m,t):
    yaw=-2.34
    R=rot(yaw)
    rise=ease(11.67,12.294,t)
    duck=1.-rise
    age=min([t-u for u in GUN_TIMES[2:] if u<t]+[3.])
    recoil=sin(23*age)*exp(-9*age)
    hand=COP+R@V(.21,1.79+.44*rise-.613*duck+.224*recoil,.48+.412*rise-.13*recoil)
    hip=COP+R@V(.169*duck,1.36-.534*duck,.041)
    head,H=pose(m,t,hook.SOPIR,COP,yaw=yaw,hands=(hand+R@V(-.162,-.057,-.14),hand),
                hip_anchor=hip,lean=.071+.379*duck-.217*recoil,nod=.07+.132*recoil,
                expression='determined' if t>11.84 else 'surprised',id="patrol")
    hook.police_cap(m,head,H)
    B=R@tilt(.071+.379*duck-.217*recoil)
    m.ball(hip+B@V(-.149,.726,.308),(.079,.097,.03),88,R=B)
    m.shape(hip,[.395,.392],[.133,.281],81,R=B,depth=.89)
    weapon(m,hand,R@tilt(.56*(1.-rise)),t,GUN_TIMES[2:])

def impact(m,t):
    for j in (-1,1):
        age=t-(13.855+.127*j)
        if age<0:
            continue
        p=FISH+CART_R@V(.067*j,-.007*j,.014)
        m.ball(p,(.067,.059,.023),123,R=CART_R)
        for i in range(9):
            a=i*2*pi/9
            q=V(cos(a),sin(a),0)
            m.rod(p+CART_R@q*.055,p+CART_R@q*(.073+.032*sin(4*a)),.009,81)
            if age<.62:
                v=V(q[0]*1.85,q[1]*1.68+.5,1.62+.4*cos(a*3))
                c=p+CART_R@v*age-up*5*age**2
                m.box(c,(.047,.068,.019),129 if i%2 else 88,R=rot(6*age+i)@tilt(i+age*11))
        if age<.105:
            m.ball(p,.15*(1.-age/.105),90)
            m.uniforms.update(flash=.078,burst=p)

