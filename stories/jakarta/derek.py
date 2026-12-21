"""Properti adegan. +Z arah depan mobil. Bak derek menanjak ke -Z."""
from functools import lru_cache
from math import pi, sin, cos, atan
import numpy as np

from engine.core import Mesh, V, up, rot, tilt, roll, eye3
from stories.jakarta.city import vehicle, label

SCALE = 1.48
SLOPE = .205
TIP = 4.5
ANGLE = atan(SLOPE)
BED = V(0, SLOPE*TIP, 0)
TILT = tilt(ANGLE)


def bed_height(z):
    return max(0., (TIP-z)*SLOPE)


CAB = V(0, 0, -6.51)
# Side window in cab coordinates: z range, sill and head heights.
WINDOW = (-1.42, .86, 2.667, 3.58)
INNER = .94


def tow(m, open_window=0):
    def deck(x,y,z,w,h,d,k):
        m.box(BED + TILT@V(x,y,z),(w,h,d),k,R=TILT)
    deck(0,-.125,0,4.25,.25,9.21,82)
    deck(0,-.25,-1.,4.24,.11,7.2,81)
    for i in range(-14,15):
        deck(0,.004,i*.31,3.91,.009,.055,81)
    for s in (-1,1):
        deck(s*2.077,.036,0,.159,.234,9.21,88)
        for i in range(-8,9):
            deck(s*2.159,.041,i*.53,.018,.181,.286,81)
        deck(s*1.6,.141,-3.97,.59,.34,.46,81)
        deck(s*1.6,.3,-3.97,.59,.04,.46,88)
        m.box(V(s*1.84,1.113,-3.38),(.25,.457,3.64),81)
        for j in range(8):
            m.box(V(s*1.973,1.139,-4.87+.42*j),(.031,.15,.22),88)
        for z in (-2.89,-4.27,-6.88):
            q=V(s*1.643,.67,z)
            r=roll(-pi*.5*s)
            m.shape(q,[.01,.594,.67,.67,.589,.01],[-.293,-.292,-.211,.21,.295,.3],123,R=r)
            m.shape(q,[.44,.442,.401,.362,.001],[.297,.323,.36,.383,.389],82,R=r)
            m.ball(q+V(.39*s,0,0),(.071,.198,.198),81)
            for j in range(8):
                m.ball(q+V(s*.386,.289*sin(j*pi/4),.289*cos(j*pi/4)),.045,83,n=8,m=6)
        m.rod(V(s*1.22,.74,-2.9),V(s*1.22,1.46,-4.22),.14,88)
    o=CAB
    def part(x,y,z,w,h,d,k):
        m.box(o+V(x,y,z),(w,h,d),k)
    part(0,.96,.87,3.47,.57,4.69,81)
    if open_window:
        # Wind one side glass down (open_window = -1 or +1 picks the side): the cab
        # block stops short of that side, leaving a dark recess to lean through.
        s=open_window
        z0,z1,y0,y1=WINDOW
        inner=INNER
        part(0,1.957,0,3.77,1.42,3.45,83)
        part(-s*(1.84-inner)/2,2.975,0,inner+1.84,1.27,3.29,84)
        # Dark cab interior behind the opening.
        part(s*(inner+.02),2.975,0,.04,1.27,3.29,81)
        ring=s*(inner+1.84)/2,1.84-inner
        part(ring[0],2.975,(z0-1.645)/2,ring[1],1.27,z0+1.645,84)
        part(ring[0],2.975,(z1+1.645)/2,ring[1],1.27,1.645-z1,84)
        part(ring[0],(y1+3.61)/2,0,ring[1],3.61-y1,3.29,84)
        # Rubber sill and the top edge of the lowered glass.
        part(s*1.86,y0+.02,(z0+z1)/2,.09,.05,z1-z0,123)
        part(s*1.62,y0+.03,(z0+z1)/2,.03,.05,z1-z0-.06,84)
    else:
        part(0,1.957,0,3.77,1.42,3.45,83)
        part(0,2.975,0,3.68,1.27,3.29,84)
    part(0,3.696,0,3.84,.24,3.51,83)
    part(0,1.919,0,3.82,.736,3.52,132)
    part(0,2.32,0,3.83,.092,3.54,91)
    part(0,1.245,-1.71,3.85,.32,.39,81)
    part(0,1.751,-1.793,2.28,.671,.13,81)
    for j in range(4):
        part(0,1.521+j*.139,-1.871,2.159,.039,.031,82)
    for s in (-1,1):
        part(s*1.77,3.,1.56,.2,1.433,.2,83)
        part(s*1.77,3.,-1.56,.2,1.433,.2,83)
        part(s*1.81,2.98,.98,.139,1.349,.11,83)
        part(s*1.53,1.773,-1.786,.511,.294,.096,94)
        part(s*1.97,2.93,-1.43,.32,.777,.284,81)
        part(s*1.92,2.48,.99,.042,.108,.31,81)
        label(m,'POLISI',o+V(s*1.93,1.921,0),2.923,.527,94,rot(s*pi/2))
    part(0,3.92,0,2.66,.22,.67,81)
    part(0,2.89,1.663,2.687,1.4,.16,83)
    label(m,'DEREK',o+V(0,3.05,1.766),2.463,.487,132)
    for s in [-1,1]:
        part(s*.72,4.163,0,1.253,.29,.627,92 if s<0 else 91)
    # Chassis shadow, kept above the reflected street surface.
    m.ball(V(0,.009,-4.71),(2.151,.007,4.07),136,n=28)


@lru_cache(None)
def shell(roadster=False):
    temp=Mesh()
    axles=vehicle(temp,V(0,0,0),0,133,cabin=True,roadster=roadster)
    v,i=temp.pack()
    # Raise the cabin to fit the bean heads. Open the glazing for the actors.
    y=v[:,1]
    v[:,1]+=np.clip((y-1.10)*1.18,0,.67)
    i=i.reshape(-1,3)
    i=i[~np.isin(v[i[:,0],9],[134,136])].ravel()
    wheel=np.zeros(len(v),dtype=bool)
    for span,_ in axles:
        wheel[span]=True
    return v,i,wheel


def append(m,v,i):
    m.v.append(v)
    m.i.append(i+m.count)
    m.count+=len(v)


def compact(m,travel,roadster=False,steer=0.):
    v,i,wheel=shell(roadster)
    v=v.copy()
    ctr=np.array([0,.45,0])+np.column_stack((np.zeros((wheel.sum(),2)),np.sign(v[wheel,2])*1.4632))
    r=tilt(travel/.445)
    v[wheel,:3]=(v[wheel,:3]-ctr)@r.T+ctr
    v[wheel,3:6]=v[wheel,3:6]@r.T
    if steer:
        for side in (-1,1):
            front=wheel&(v[:,2]>0)&(side*v[:,0]>0)
            pivot=V(side*1.09,.45,1.4632)
            T=rot(steer)
            v[front,:3]=(v[front,:3]-pivot)@T.T+pivot
            v[front,3:6]=v[front,3:6]@T.T
    append(m,v,i)
    if roadster:
        return
    for s in [-1,1]:
        for z in [-1.34,.81]:
            m.rod(V(s*.95,1.09,z*1.39),V(s*.781,2.35,z*.841),.066,133)
        m.rod(V(s*.99,1.114,-.41),V(s*.831,2.36,-.41),.048,81)


def suitcase(m,o,r=eye3):
    def piece(x,y,z,w,h,d,k):
        m.box(o+r@V(x,y,z),(w,h,d),k,R=r)
    piece(0,0,0,.844,.708,.257,89)
    piece(0,0,.136,.763,.621,.032,125)
    for s in [-1,1]:
        piece(s*.273,0,.041,.061,.727,.261,88)
        piece(s*.118,.398,0,.042,.109,.058,88)
        for e in (-1,1):
            piece(s*.382,.313*e,.014,.096,.104,.285,88)
    piece(0,.46,0,.279,.04,.061,88)
    piece(0,.12,.17,.119,.102,.049,88)
    piece(0,.121,.196,.032,.057,.014,81)

