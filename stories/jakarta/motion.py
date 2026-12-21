"""Road traffic, dynamic reflections and practical effects on the wet street."""
from functools import lru_cache
from math import pi,cos,sin,exp
import numpy as np
from scipy.interpolate import PchipInterpolator
from engine.camera import project
from engine.core import Mesh,V,up,rot,tilt,roll,ease,eye3
from . import city
from .derek import append

@lru_cache(None)
def traffic_mesh(color,bus):
    m=Mesh()
    axles=city.vehicle(m,V(0,0,0),0,color,bus=bus)
    v,i=m.pack()
    return v,i,axles


def reflect(m,v,i):
    r=v.copy()
    r[:,1]*=-1
    r[:,4]*=-1
    r[:,9]+=300
    append(m,r,i)


# The westbound signal releases groups, leaving a break in traffic at the bank.
WEST=PchipInterpolator([0.,9.55,25.,37.7,50.1,60.78,64.],[0.,98.,258.,418.,578.,738.,785.])

def fleet(t):
    # Two through lanes outside the roadblock. Wrap only beyond the far buildings.
    # Clearance in the bank-side lane during the sprint out of the bank.
    for s,d,offset,slots in [(-1,float(WEST(t)),29.5,(0,16,31,98,116,133,145)),
                              (1,13.6*t,28,(0,20,37,55,102,118,141))]:
        for j,gap in enumerate(slots):
            z=(offset+d*s+gap+101)%160-101
            bus=(j==3 and s>0)
            yield s,j,V(s*7.84,0,z),d,(86,83,85,86,86,83,87)[j],bus
    # Traffic on the centre lanes slows as it reaches the restricted section.
    for s in (-1,1):
        for j in range(6):
            z=-23.-j*9.-18.*exp(-.08*t)-max(0.,(7.4-t)*3.6)
            if s<0:
                z=-26.-j*10.-min(81.,t*4.2)
            yield s,j+12,V(2.48*s,0,z),z*s,(83,86,85,81,133,83)[j],False


def traffic(m,t,shot):
    eye,basis,lens,_,_=project(shot.spline(t))
    for s,j,p,d,color,bus in fleet(t):
        y=1.9 if bus else .91
        delta=p+up*y-eye
        x,h,back=delta@basis
        reach=6.6 if bus else 3.
        if back>reach or abs(x)>-back*lens*.5625+reach*1.3 or abs(h)>-back*lens+reach*1.6:
            continue
        # Keep the travelling camera outside the nearest lane on side inserts.
        if np.linalg.norm(delta[[0,2]])<2.05:
            continue
        v,i,axles=traffic_mesh(color,bus)
        v=v.copy()
        spin=tilt(d/.445)
        for span,o in axles:
            a=v[span]
            a[:,:3]=(a[:,:3]-o)@spin.T+o
            a[:,3:6]=a[:,3:6]@spin.T
        if s<0:
            v[:,[0,2,3,5]]*=-1
        v[:,:3]+=p
        append(m,v,i)
        reflect(m,v,i)


def spray(m,p,velocity,t,amount=1.):
    # Droplets have staggered birth times, a short ballistic arc and a fading tail.
    for j in range(17):
        life=(t*3.1+j*.618)%1.
        v=velocity*(.31+.54*(.5+.5*sin(j*54.1)))+V(.35*cos(j*6.8),0,.364*sin(j*7))
        pos=p+life*v+up*(.28+.47*abs(sin(j*13.21)))*4*life*(1-life)*amount
        r=(.012+.021*(1-life))*amount
        m.rod(pos,pos-v*.072+up*(.029-.058*life),r,94 if j%3==1 else 91,n=5)


def cone(m,p,R=eye3):
    m.box(p+R@V(0,.056,0),(.692,.112,.692),81,R=R)
    m.shape(p,[.297,.286,.063,.041],[.106,.21,.99,1.01],85,R=R,n=15)
    m.shape(p,[.222,.173],[.446,.62],94,R=R,n=15)


def roadside(m,t):
    for j,z in enumerate((7.1,10.7,14.3,17.9,21.5)):
        x=3.92 if j!=2 else 3.39
        p=V(x,0,z)
        if j==2 and t>37.155:
            age=t-37.155
            kick=ease(0,.59,age)
            p+=V(1.42*kick,.348*kick+.566*abs(sin(age*10.6))*exp(-age*2.63),-1.77*kick)
            R=rot(kick*.85)@tilt(-1.83*kick)@rot(2.4*kick)
            cone(m,p,R)
        else:
            cone(m,p)
        m.ball(V(p[0],.016,p[2]),(.428,.011,.445),136)


def banknotes(m,t,origin,count=12):
    for j in range(count):
        age=t-j*.061
        if not 0.<age<1.32:
            continue
        spread=sin(j*42.6)
        x=origin+V(spread*age*2.88,age*(2.1+1.4*cos(j))-3.2*age**2,age*(.8+1.86*sin(j*12.3)))
        x[1]=max(.207,x[1])
        R=rot(5*age+j)@roll(6*age+j)@tilt(11*age)
        m.box(x,(.338,.159,.009),128,R=R)
        m.box(x+R@V(0,0,.009),(.283,.116,.008),131,R=R)
        m.ball(x+R@V(.036,0,.017),(.048,.051,.008),87,R=R,n=8,m=5)


def taxi(m,t):
    p=V(2.57,0,-19.+14.8*(t-6.17))
    v,i,axles=traffic_mesh(86,False)
    v=v.copy()
    rotator=tilt(p[2]/.445)
    for span,hub in axles:
        a=v[span]
        a[:,:3]=(a[:,:3]-hub)@rotator.T+hub
        a[:,3:6]=a[:,3:6]@rotator.T
    v[:,:3]+=p
    append(m,v,i)
    reflect(m,v,i)
    for d in (-1,1):
        spray(m,p+V(1.11*d,.06,-1.33),V(d*1.17,0,-2.69),t)


def sparks(m,t,origin):
    age=t-11.38
    if not 0.<age<.454:
        return
    for j in range(19):
        angle=j*2.4
        v=V(cos(angle)*2.7,3.+2.24*sin(angle),-3.4+.79*cos(angle*3))
        pos=origin+age*v-up*12*age**2
        m.rod(pos,pos+v*.041,.018 if j%2 else .012,90 if j%3 else 96,n=6)


def tap_burst(m,t,p):
    for beat in [23.83,24.06,24.31]:
        a=(t-beat)/.161
        if 0.<a<1.:
            for j in range(7):
                w=j*2*pi/7
                d=V(0,cos(w),sin(w))
                m.rod(p+d*(.162+.209*a),p+d*(.352+.034*a),.019*(1.-a),90,n=5)


