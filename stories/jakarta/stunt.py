"""The jump, acceleration, emergency stop and reverse use a common vehicle frame."""
from functools import lru_cache
from math import pi,cos,sin,exp,atan2
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from engine.core import Mesh,V,rot,tilt,roll,ease,lerp,up,eye3,unit
from engine.characters import pose
from . import cabin, wardrobe, motion, scene as ramp
from .derek import compact, append, suitcase, SCALE

# World distance along the street. The last key matches the ramp's rear-wheel approach.
STOP=19.45
LAND={-1:17.094,1:17.285}
TAKE={-1:16.215,1:16.417}
ENTRY=17.78
REVERSE=36.2
HILL=ramp.START
END_Z=ramp.base(0)[0][2]
END_V=(ramp.base(.001)[0][2]-ramp.base(-.001)[0][2])/.002
back=CubicHermiteSpline([REVERSE,37.42,38.95,HILL],[STOP,15.32,9.68,END_Z],[0,-5.45,-2.12,END_V])
go=CubicHermiteSpline([ENTRY,18.57,19.26],[-1.,10.75,STOP],[0.,22.8,0.])


def path(t):
    if t<ENTRY:
        return V(.58,0,-1.)
    if t<19.26:
        return V(.58+.55*sin(pi*ease(ENTRY,19.26,t)),0,float(go(t)))
    if t<REVERSE:
        return V(.58,0,STOP)
    if t>=HILL:
        return ramp.base(t-HILL)[0]
    z=float(back(t))
    pos,_=ramp.on_ramp(z)
    if pos[1]>0:
        return pos
    return V(.58+1.13*ease(19.45,15.95,z)-1.71*ease(15.95,9.38,z),0,z)


def heading(t):
    d=path(t+.004)-path(t-.004)
    return atan2(d[0],d[2]) if t<19.26 and d[2]>.001 else (
        atan2(-d[0],-d[2]) if REVERSE<t<HILL else 0.)


def bounce(t,when,rate=21):
    a=max(0,t-when)
    return sin(rate*a)*exp(-5.8*a)


def chassis(t):
    pitch=-.042*bounce(t,ENTRY,13)+.075*bounce(t,19.15,16)+.037*bounce(t,REVERSE,14)
    bank=.036*(bounce(t,LAND[-1])-bounce(t,LAND[1]))-.095*heading(t)
    if t>=REVERSE:
        pitch+=ramp.on_ramp(path(t)[2])[1]
    return rot(heading(t))@roll(bank)@tilt(pitch)


def steering(t):
    return (-.59*(ease(35.81,36.37,t)-ease(36.79,37.32,t))+
            .68*(ease(36.89,37.48,t)-ease(37.92,38.54,t))+
            .17*sin((t-ENTRY)*5.1)*ease(17.14,17.74,t)*(1.-ease(18.76,19.39,t))+
            .065*sin(t*6)*ease(33.4,34.,t)*(1.-ease(39.62,40.22,t)))


def driver_reaction(t,s):
    return (.29*bounce(t,19.14-.04*s,16)-.139*bounce(t,ENTRY,14)+
            .128*bounce(t,LAND[s],17)+.139*bounce(t,REVERSE,16))


def jump(t,s):
    # Each runner pushes off a different foot, clears the door, unfolds into the seat.
    u=max(0.,min(1.,(t-TAKE[s])/(LAND[s]-TAKE[s])))
    airborne=4*u*(1.-u)
    gather=ease(TAKE[s]-.216,TAKE[s]-.055,t)-ease(TAKE[s]-.055,TAKE[s]+.022,t)
    run=max(0.,TAKE[s]-t)
    phase=run*5.64
    stride=min(1.,run*8.)
    x=s*(1.463+.724*run)
    z=-.149-3.616*run
    footfall=.074*stride*sin(phase*pi)**2
    start=V(x,.907+footfall-.211*gather,z)
    p=lerp(start,cabin.anchor(s),ease(.12,.89,u))
    p[1]+=1.636*airborne
    return p,u,phase,stride,gather


def figure(m,t,s,actor,angle):
    p,u,phase,stride,gather=jump(t,s)
    arc=4*u*(1.-u)
    tuck=ease(.015,.305,u)-ease(.657,.972,u)
    B=rot(-s*.438*(1.-u))@roll(-s*.287*arc)@tilt(.28*stride+.391*gather+.229*arc)
    r=Mesh()
    r.eye=(m.eye-p)/cabin.SCALE
    r.materials=m.materials
    z=V(0,0,0)
    head,H=pose(r,t,actor,z,yaw=-s*.438*(1.-u),turn=s*.34*arc,nod=.18*arc,
                lean=.28*stride+.391*gather+.229*arc,bank=-s*.287*arc,
                expression='determined' if s<0 else 'surprised',hip_anchor=z,draw_limbs=False)
    wardrobe.crew(r,head,H,s<0,z,B)
    v,i=r.pack()
    v[:,:3]=v[:,:3]*cabin.SCALE+p
    append(m,v,i)
    joints=[]
    for d,_,_,foot,_,_,grip in cabin.joints(s,eye3,angle,0.):
        hip=p+B@V(.158*d,.088,.014)*cabin.SCALE
        shoulder=p+B@V(.331*d,.877,.033)*cabin.SCALE
        swing=d*cos(pi*phase)*stride
        ground=V(p[0]+d*.112,.083+.254*max(0.,d*sin(pi*phase))*stride,p[2]+.298*swing)
        raised=p+V(.139*d,-.253-.087*d*s,.408-.064*d*s)
        ankle=lerp(lerp(ground,raised,ease(0,.281,u)),foot,ease(.693,1.,u))
        if np.linalg.norm(ankle-hip)>1.009:
            ankle=hip+unit(ankle-hip)*1.009
        knee=cabin.joint(hip,ankle,V(.07*d,.25,1.),.505)
        fist=shoulder+B@V(.186*d,-.374,.241-.331*swing)
        hand=lerp(fist,shoulder+V(.608*d,.332-.253*s*d,.223),tuck)
        hand=lerp(hand,grip,ease(.64,.99,u))
        if np.linalg.norm(hand-shoulder)>.79:
            hand=shoulder+unit(hand-shoulder)*.79
        elbow=cabin.joint(shoulder,hand,V(.54*d,-.89,-.65),.396)
        joints.append((d,hip,knee,ankle,shoulder,elbow,hand))
    cabin.limbs(m,s,B,angle,0.,joints)
    m.ball(V(p[0],.013,p[2]),(.283+.15*arc,.009,.26+.26*arc),136)


def canopy(m,t):
    f=ease(17.31,17.74,t)
    # A telescoping hardtop slides forward after both heads clear the opening.
    for j in range(5):
        center=V(0,1.34+1.031*ease(17.21,17.41,t)-.026*j*(1.-f),-1.573+(.485+j*.417)*f)
        m.box(center,(1.675,.071,.456),83)
        m.box(center-up*.051,(1.679,.034,.452),81)
    for s in (-1,1):
        m.rod(V(s*.91,1.12,1.23),V(s*.814,2.354,.723),.057,133)
        if f>.001:
            m.rod(V(s*.966,1.102,-.415),V(s*(.966-.151*f),1.103+1.233*f,-.415),.045,81)


def flying_bag(m,t):
    u=ease(15.49,16.666,t)
    c=lerp(V(-2.35,1.29,-2.72),V(.012,1.837,-.994),u)
    c+=up*(1.82*4*u*(1-u)+.207*abs(bounce(t,16.666,23)))
    suitcase(m,c,roll(.11*sin((t-HILL)*4)-.884*(1-u))@tilt(2*pi*u))


def entry(m,t):
    angle=steering(t)
    compact(m,0.,roadster=True)
    canopy(m,t)
    append(m,*cabin.furniture(roof=False))
    cabin.lever(m,0.)
    data,i=cabin.steering()
    v=data.copy()
    R=cabin.WHEEL_AXIS@roll(angle)
    v[:,:3]=v[:,:3]@R.T+cabin.STEERING
    v[:,3:6]=v[:,3:6]@R.T
    append(m,v,i)
    for s,actor in ((-1,ramp.JALI),(1,ramp.BENI)):
        if t<LAND[s]:
            figure(m,t,s,actor,angle)
        else:
            ramp.rider(m,t-HILL,s,actor,angle,lambda side:(0.,.21*bounce(t,LAND[s]),"surprised"),
                       belted=t>17.54)
    flying_bag(m,t)


def hand_pose(t,s,d,default):
    def reach(a,b,c,e,target):
        return lerp(default,target,ease(a,b,t)-ease(c,e,t))
    if s==1 and d==-1:
        if t<23.:
            return reach(18.36,18.91,19.56,20.22,V(.26,1.39,.624))
        return reach(29.38,29.874,30.89,31.42,V(.094,1.433+.092*sin(t*14),.248))
    if s<0 and d==1:
        if t<32.95:
            return reach(31.573,31.932,32.446,32.949,V(-.123,1.41+.063*sin(17*t),.213))
        return reach(32.95,33.31,33.838,34.284,cabin.gear_position(ease(33.389,33.7,t)))
    return default


def vehicle(m,t,acting):
    p=path(t)
    R=chassis(t)
    local=Mesh()
    local.eye=R.T@(m.eye-p)/SCALE
    local.materials=m.materials
    if t<ENTRY:
        entry(local,t)
    else:
        angle=steering(t)
        compact(local,(p[2]+1.)/SCALE,steer=.39*angle)
        ramp.occupants(local,t-HILL,acting=acting,wheel=angle,
                       gesture=lambda s,d,g:hand_pose(t,s,d,g),shift=ease(33.389,33.7,t))
    v,i=local.pack()
    v[:,:3]=p+SCALE*(v[:,:3]@R.T)
    v[:,3:6]=v[:,3:6]@R.T
    append(m,v,i)
    m.ball(p+.015*up,(1.684,.009,3.39),136,R=rot(heading(t)))
    if t<19.41 or t>36.:
        motion.reflect(m,v,i)
        for side in (-1,1):
            for axle in (-1,1):
                hub=p+rot(heading(t))@V(side*1.09,.012,axle*1.4632)*SCALE
                m.ball(hub,(.33,.014,.439),136,R=rot(heading(t)),n=12,m=7)
    velocity=(path(t+.01)[2]-path(t-.01)[2])*50
    if abs(velocity)>.86:
        for side in (-1,1):
            wheel=V(side*1.099,.027,-1.463 if velocity>0 else 1.463)
            contact=p+rot(heading(t))@wheel*SCALE
            motion.spray(m,contact,V(.57*side,0,-1.97 if velocity>0 else 1.49),t,min(1,abs(velocity)/7))
    if REVERSE<t<HILL:
        for s in (-1,1):
            m.ball(p+R@V(s*.566,.866,-2.342)*SCALE,(.143,.068,.069),94,R=R)

