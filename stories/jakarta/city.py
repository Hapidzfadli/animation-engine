"""Jakarta • studi latar saja. Satuan dunia relatif terhadap rig karakter engine."""
from math import pi, sin, cos
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from engine.camera import Shot
from engine.core import V, Mesh, rot, roll, tilt, up, eye3
from engine.export import _font
from engine.scene import Scene


@lru_cache(None)
def lettering(label, resolution=82):
    # One quad strip per ink run. All signs remain real objects in the scene.
    font = _font(resolution)
    l, t, r, b = font.getbbox(label)
    canvas = Image.new('L', (r-l, b-t))
    ImageDraw.Draw(canvas).text((-l,-t), label, font=font, fill=255)
    bits = np.pad(np.asarray(canvas) > 114, ((0,0),(1,1)))
    y, x = np.where(bits[:,:-1] != bits[:,1:])
    return [(a/(r-l)-.5, z/(r-l)-.5, .5-j/(b-t), .5-(j+1)/(b-t))
            for a,z,j in zip(x[::2], x[1::2], y[::2])]


def label(m, word, p, w, h, k=94, R=eye3, resolution=82):
    runs = np.array(lettering(word,resolution))
    l, r, t, b = runs.T
    q = np.zeros((len(l),4,3))
    q[:,:,0] = np.array([l,r,l,r]).T*w
    q[:,:,1] = np.array([b,b,t,t]).T*h
    q = q@R.T+p
    data = np.zeros((len(l)*4,11),'f4')
    data[:,:3] = q.reshape(-1,3)
    data[:,3:6] = R[:,2]
    data[:,9] = k
    m.v.append(data)
    m.i.append((m.count+4*np.arange(len(l),dtype='i4')[:,None]+
                np.array([0,1,2,1,3,2],dtype='i4')).ravel())
    m.count += len(data)


def taper(m, o, heights, widths, k):
    base=np.array([[-1,0,1],[1,0,1],[1,0,-1],[-1,0,-1],[-1,0,1]])
    for y1,y2,a,b in zip(heights, heights[1:], widths, widths[1:]):
        m.add(np.stack([o+base*a+up*y1,o+base*b+up*y2]),k)


def monas(m):
    p=V(0,0,-114)
    m.box(V(0,.05,-140),(92,.20,103),120)
    for i in range(5):
        m.box(p+up*(.21+i*.24),(32-i*1.24,.26,32-i*1.24),131)
    m.box(p+2.39*up,(24,2.46,24),82)
    for x in np.arange(-11.5,12.,1.24):
        m.box(p+V(x,2.39,12.03),(.29,2.41,.47),131)
    for s in [-1,1]:
        for j in range(7):
            q=p+V(s*(14.3+.67*j),0,17.15+.31*j)
            m.rod(q,q+up*6,.066,131)
            for y,k in [(5.712,85),(5.218,83)]:
                m.box(q+V(.949,y,.0),(1.915,.505,.061),k)
    for i in range(-12,13):
        w=7.1+2.7*cos(i*3.76)
        h=12.+6.5*sin(i*3.8)+8.7*sin(i*.8)**2
        base=V(i*8.1,0,-174-6*cos(i))
        m.box(base+up*h/2,(w,h,9),100+i%13)
        m.box(base+up*(h+.8),(w*.6,1.61,6),82)
        for j in range(3):
            m.ball(V(i*4+j,2.36,-138-j*2),(4.18,3.19,3.27),120,n=10)
    taper(m,p,[3.6,4.7,6.45,6.94],[7.6,5.1,9.3,9.3],121)
    m.box(p+up*6.97,(18.7,.18,18.7),131)
    taper(m,p,[7.,7.4,32.8,33.3,33.84],[2.35,1.94,1.22,1.52,3.05],121)
    m.box(p+34.17*up,(6.15,.73,6.15),121)
    m.box(p+34.63*up,(5.75,.23,5.75),90)
    m.box(p+35.06*up,(3.92,.7,3.92),84)
    m.box(p+35.52*up,(5.31,.24,5.31),121)
    m.shape(p,[1.73,1.42,1.3,.97,.82],[35.64,36.,36.41,36.63,37.],122)
    for i in range(11):
        a=i*2*pi/11
        y=np.linspace(0,1,16)[:,None]
        rad=(.59+.21*sin(a*4))*(1-y)**.66
        ang=a+y*2.86
        path=np.hstack((rad*np.sin(ang)+.37*y*y,37+y*(3.28+.86*sin(a*3)),rad*np.cos(ang)))
        q=np.linspace(0,2*pi,10)
        r=.49*(1-y)**.83+.015
        tube=np.stack([r*np.sin(q),r*0*q,r*np.cos(q)],2)
        m.add(p+tube+path[:,None,:],122 if i%3 else 90)


def tower(m,x,z,w,d,h,i):
    p=V(x,0,z)
    wall=100+i%17
    style=i%4
    # Curved glass, sloped crown, or offset sky gardens above a shared podium.
    def ring(y,scale=1.,slope=0.,twist=0.):
        a=np.linspace(0.,2*pi,37)
        power=(.93,.22,.43,.56)[style]
        dx=np.sin(a)
        dz=np.cos(a)
        return p+np.stack([w*.5*np.sign(dx)*abs(dx)**power*scale,
                           y+dx*slope,d*.5*np.sign(dz)*abs(dz)**power*scale],1)@rot(twist).T
    def band(a,b,k):
        m.add(np.stack([a,b]),k)
    if style==0:
        # Rounded balconies.
        band(ring(0),ring(h),wall)
        for y in np.arange(6,h-.1,4.65):
            band(ring(y,1.07),ring(y+.47,1.07),131)
            band(ring(y+.47,1.07),ring(y+.47),131)
        band(ring(h),ring(h+.92),131)
        band(ring(h+.92),ring(h+.92,.01),131)
        band(ring(h,.78),ring(h+3.34,.78),132)
        band(ring(h+3.34,.78),ring(h+3.34,.01),131)
    elif style==1:
        # Tapered spire, with the two sides of the roof at different heights.
        slope=6.5*np.sign(x)
        base=ring(0)
        shoulder=ring(h*.66)
        crown=ring(h,.78,slope)
        band(base,shoulder,wall)
        band(shoulder,crown,wall)
        for j in [1,4,6,10,13,16,20,23,26,28,31,34]:
            for u,v in [(base,shoulder),(shoulder,crown)]:
                m.rod(u[j],v[j],.144,131,n=6)
        band(crown,crown+up*.54,131)
        band(crown+up*.54,ring(h+.54,.02),132)
        tip=crown[np.argmax(crown[:,1])]
        m.rod(tip,tip+up*5.4,.105,131)
        m.ball(tip+up*5.46,.18,92)
    elif style==2:
        for level in range(4):
            y=h*level*.25
            scale=1.04-.078*level
            top=y+.25*h
            band(ring(y,scale),ring(top,scale),wall)
            band(ring(top-.82,scale*1.012),ring(top,scale*1.012),131)
            band(ring(top,scale*1.012),ring(top,.001),131)
            for pt in ring(top,scale*.938)[::3]:
                m.ball(pt,(.86,.71,.86),120,n=8,m=6)
    else:
        def swirl(f,scale=1.):
            return ring(h*f,(1-.18*sin(pi*f))*scale,twist=f*1.91)
        for j in range(18):
            a,b=swirl(j/18),swirl((j+1)/18)
            band(a,b,wall)
            for pt in range(0,36,4):
                m.rod(a[pt],b[pt],.118,131,n=6)
        band(swirl(1.),swirl(1.)+up*.83,131)
        band(swirl(1.)+up*.83,swirl(1.,.01)+up*.83,131)
    for y,thick,k in [(3.2,6.4,84),(.64,.42,132),(3.7,.37,131),(6.41,.58,131)]:
        m.box(p+up*y,(w+1.8,thick,d+1.8),k)
    for v in np.arange(-d*.5,d*.5,2.65):
        m.box(p+V(-np.sign(x)*(w/2+.89),3.17,v),(.33,6.4,.36),131)


def palm(m,p,h,seed):
    r=np.random.default_rng(seed)
    bend=V(r.uniform(-.82,.82),0,r.uniform(-.5,.5))
    for i in range(8):
        a,b=i/8,(i+1)/8
        m.rod(p+up*h*a+bend*a*a,p+up*h*b+bend*b*b,.19-.065*a,89,n=8)
    tip=p+up*h+bend
    for i in range(13):
        R=rot(i*2.4)
        t=np.linspace(0.,1.,15)
        drop=r.uniform(.5,2.55)
        length=r.uniform(2.4,4.)
        y=(1.29+.55*sin(i)) * np.sin(t*pi*.86) - drop*t*t
        w=.46*np.sin(pi*t)**.68
        w[::3]*=.53
        leaves=np.stack([np.stack([w*j,y-abs(j)*w*.48,t*length-w*abs(j)*.42],1)
                         for j in [-1,0,1]],1)
        m.add(tip+leaves[:,::-1,:]@R.T,135,closed=False)


def jalan(m, staging=False, bank=False):
    m.box(V(0,.031,-84),(27,.047,6),82)
    for s in [-1,1]:
        m.box(V(s*15,.1,-50),(10,.22,156),130)
        for i in range(-90,20):
            m.box(V(s*10,.135,i),(.33,.27,1.),83 if i%2 else 81)
        for i,z in enumerate(range(-88,24,14)):
            if bank and s<0 and z==-4:
                z=.48
            if not (staging and s<0 and z==10):
                palm(m,V(s*12.8,.15,z),7.4+1.33*sin(z),i+17*s+24)
            m.box(V(s*12.8,.44,z),(2.31,.55,2.31),82)
            m.box(V(s*12.8,.77,z),(2.16,.22,2.16),120)
        for z in range(-100,23,20):
            if staging and s<0 and z==0:
                continue
            a=V(s*10.42,0,z)
            m.rod(a,a+up*7.1,.094,81)
            m.rod(a,a+up*1.1,.167,82)
            b=a+V(-s*2.5,7.93,0)
            m.rod(a+up*7.03,b,.093,81)
            m.rod(a+up*6.33,b,.048,82)
            m.box(b,(1.26,.183,.43),81)
            m.box(b-up*.127,(1.13,.086,.38),90)
            m.ball(b-up*.145,(.44,.081,.19),90)
    m.box(V(0,.26,-91),(128,.53,10),82)
    m.box(V(0,.52,-90),(128,.64,8),120)
    for i,x in enumerate(range(-64,65,3)):
        h=3.25+sin(x*3.46)
        m.rod(V(x,0,-90),V(x,h,-90),.19,81)
        m.ball(V(x,h,-90),(2.64,1.5,2.09),120)
    for x in (-9.6,9.6):
        o=V(x,0,-12.2 if staging and x<0 else -1.8)
        s=np.sign(x)
        m.rod(o,o+up*5.5,.082,88)
        m.rod(o+up*5.5,o+V(-s*2,5.5,0),.069,88)
        q=o+V(-s*2,5.,0)
        m.box(q,(.58,1.44,.48),81)
        for i in range(3):
            m.ball(q+V(0,.424-i*.424,.236),(.184,.184,.065),92 if not i else 123)
    p=V(-6.7,6.55,-23)
    m.rod(p+V(-3.9,-6.55,0),p+V(-3.9,.19,0),.114,82)
    m.rod(p+V(-3.9,0,0),p+V(2.89,0,0),.123,82)
    m.box(p,(6.36,1.72,.22),83)
    m.box(p+V(0,0,.104),(6.19,1.55,.078),87)
    label(m,'Thamrin',p+V(.5,.025,.15),4.08,.79)
    for sign in [-1,1]:
        m.box(p+V(-2.22+sign*.17,.23,.16),(.114,.51,.04),94,R=roll(sign*.77))
    m.box(p+V(-2.22,-.05,.16),(.117,.88,.04),94)


def vehicle(m,o,yaw,color,bus=False,cabin=False,roadster=False):
    R=rot(yaw)
    def point(x,y,z):
        return o+R@V(x,y,z)
    def box(x,y,z,w,h,d,k):
        m.box(point(x,y,z),(w,h,d),k,R=R)
    w,h,d=(2.85,3.64,11.5) if bus else (2.18,1.77,4.72)
    a,b=w/2,d/2
    def shell(rows,k):
        # Elliptic corners and a tapered windscreen.
        theta = np.linspace(0.,2*pi,37)
        sx,sz = np.sin(theta),np.cos(theta)
        u=np.sign(sx)*abs(sx)**.34
        v=np.sign(sz)*abs(sz)**.34
        rings=[np.stack([rx*u,0*u+y,rz*v+z],1) for y,rx,rz,z in rows]
        m.add(np.array(rings)@R.T+o,k)
    m.ball(point(0,.006,0),(a*1.07,.005,b*1.03),136,R=R,n=34)
    if bus:
        box(0,.76,0,w,.92,d,color)
        box(0,.39,0,w+.047,.16,d+.065,81)
        box(0,2.32,0,w-.04,2.26,d-.1,83)
        box(0,2.36,0,w+.021,1.53,d-.049,84)
        box(0,3.32,0,w+.022,.32,d,81)
        box(0,3.57,0,w,.19,d,color)
        box(0,3.75,-1,w-.55,.23,4,82)
        for i in np.linspace(-b+.17,b-.17,9):
            box(0,2.33,i,w+.052,1.73,.118,81)
        box(0,2.32,b-.016,w-.16,1.85,.042,84)
        box(0,1.34,0,w+.069,.107,d+.035,91)
        label(m,'1   BLOK M',point(0,3.324,b+.021),2.1,.22,90,R)
    else:
        # Round compact with wraparound beltline and contrasting roof.
        shell([(.3,.93,2.16,0),(.37,1.04,2.3,0),(.52,1.09,2.34,0)],81)
        sides=[(.51,1.09,2.34,0),(.58,1.1,2.36,0),(.89,1.08,2.32,0),
               (1.04,1.04,2.23,0),(1.13,.93,1.86,-.11)]
        if cabin:
            # Keep a continuous painted rim around a real opening for the seats.
            shell(sides+[(1.13,.898,1.62,-.253)],color)
            box(0,1.076,1.533,1.56,.099,.357,color)
        else:
            shell(sides+[(1.13,.01,.01,0)],color)
        shell([(1.073,1.02,1.73,-.22),(1.11,1.01,1.71,-.22)],81)
        shell([(1.108,1.,1.71,-.22),(1.58,.872,1.16,-.29),(1.7,.81,.99,-.29)],134)
        if not roadster:
            shell([(1.653,.873,1.058,-.29),(1.686,.869,1.055,-.29)],81)
            shell([(1.68,.878,1.063,-.29),(1.77,.746,.944,-.29),(1.817,.018,.045,-.31)],
                  83 if color in [86,133] else color)
        for s in [-1,1]:
            if not roadster:
                m.rod(point(s*.913,1.11,1.13),point(s*.769,1.68,.57),.051,color)
                m.rod(point(s*1.004,1.11,-.34),point(s*.841,1.68,-.34),.062,81)
            m.rod(point(s*.91,1.09,-1.65),point(s*.766,1.68,-1.18),.108,color)
            for j in (-1,1):
                box(s*1.046,.99,.625*j-.27,.054,.048,.204,82)
                box(s*1.067,1.009,.625*j-.27,.02,.022,.171,83)
            for y,rx in [(.49,1.089),(.539,1.094),(.93,1.069)]:
                box(s*rx,y,0,.029,.026,2.42,132 if y<.5 else 128)
            m.rod(point(s*1.098,.511,-.32),point(s*1.055,1.055,-.32),.009,81)
            m.rod(point(s*.96,1.12,.75),point(s*1.234,1.22,.75),.04,81)
            m.ball(point(s*1.227,1.231,.75),(.154,.112,.094),color,R=R)
            m.ball(point(s*1.227,1.231,.677),(.129,.087,.034),81,R=R)
            m.ball(point(s*.753,.883,2.215),(.255,.162,.108),81,R=R@rot(s*.35))
            m.ball(point(s*.752,.89,2.247),(.207,.122,.102),129,R=R@rot(s*.35))
            m.ball(point(s*.715,.901,2.32),(.093,.087,.05),94,R=R)
            m.ball(point(s*.782,.842,-2.217),(.227,.157,.102),81,R=R@rot(-s*.37))
            m.ball(point(s*.782,.857,-2.258),(.196,.106,.089),92,R=R@rot(-s*.37))
            m.ball(point(s*.799,.875,-2.336),(.092,.034,.032),96,R=R)
            box(s*.734,.601,2.307,.235,.068,.061,81)
            box(s*.731,.605,2.345,.151,.029,.021,94)
            for end in [-1,1]:
                z0=end*d*.31
                ts=np.linspace(-pi/2,pi/2,15)
                for a1,a2 in zip(ts,ts[1:]):
                    def arch(t):
                        return point(s*(1.091-.048*cos(t)),.45+.484*cos(t),z0+.478*sin(t))
                    m.rod(arch(a1),arch(a2),.039,81,n=7)
        box(0,.863,2.319,.928,.266,.074,81)
        for y in [.782,.842,.902,.962]:
            box(0,y,2.36,.847,.018,.032,82)
        m.ball(point(0,.873,2.397),(.085,.069,.018),83,R=R)
        box(0,.867,-2.319,1.484,.065,.041,81)
        box(0,.877,-2.345,1.493,.029,.026,92)
        for end in [-1,1]:
            box(0,.561,end*2.353,.946,.157,.051,81)
            box(0,.551,end*2.39,.511,.119,.019,88 if color==86 else 83)
            box(0,.429,end*2.326,1.38,.033,.05,82)
        if color==86:
            box(0,1.904,-.19,.697,.219,.274,129)
            box(0,1.813,-.19,.733,.064,.291,81)
            label(m,'TAKSI',point(0,1.918,-.048),.562,.133,81,R)
            for s in (-1,1):
                box(s*1.111,.75,.04,.011,.14,1.93,83)
                for j in range(13):
                    box(s*1.12,.714+.067*(j%2),.88-.14*j,.012,.07,.073,132)
    axles=[]
    for s in [-1,1]:
        for end in [-1,1]:
            start=m.count
            x,y,z=a*s,.45,d*(.31 if not bus else .332)*end
            hub=point(x,y,z)
            axle=R@roll(-s*pi*.5)
            m.shape(hub,[.02,.388,.445,.445,.397,.02],[-.17,-.17,-.11,.086,.121,.122],
                    123,R=axle,n=27)
            m.shape(hub,[.315,.315,.269,.267,.005],[.121,.14,.143,.148,.148],82,R=axle,n=26)
            m.ball(point(x+s*.154,y,z),(.009,.222,.222),81,R=R)
            for j in range(6):
                angle=j*pi/3
                m.box(point(x+s*.17,y+.141*cos(angle),z+.141*sin(angle)),
                      (.026,.219,.058),83,R=R@tilt(angle))
            m.ball(point(x+s*.184,y,z),(.029,.111,.111),82,R=R)
            m.ball(point(x+s*.204,y,z),(.016,.063,.063),83,R=R)
            axles.append((slice(start,m.count),hub))
            if bus:
                box(.65*x,.91,end*(b+.02),w*.21,.181,.084,94 if end==1 else 92)
                box(.78*x,.76,end*(b+.02),w*.071,.092,.087,96 if end==1 else 92)
                box(0,.615,end*(b+.013),.61,.155,.035,88)
                box(s*(a+.09),h*.75,b*.94,.29,.19,.2,81)
    return axles


def warung(m,o):
    # Kereta dorong es jeruk & pecel lele, tenda terpal, bohlam gantung.
    R=rot(-.83)
    def at(x,y,z):
        return o+R@V(x,y,z)
    def box(x,y,z,w,h,d,k):
        m.box(at(x,y,z),(w,h,d),k,R=R)
    for s in [-1,1]:
        for z in (-1.41,1.41):
            m.rod(at(3.16*s,0,z),at(3.16*s,3.47,z),.053,82)
        m.box(at(0,3.8,s*.94),(6.93,.145,2.13),85,R=R@tilt(s*.31))
        box(0,3.19,s*1.88,6.9,.65,.083,85)
        for i in range(15):
            box(-3.22+i*.46,3.16,s*1.93,.225,.62,.045,129)
    box(0,2.59,1.85,6.,.72,.126,129)
    box(0,2.225,1.85,6.,.057,.134,87)
    label(m,"PECEL LELE",at(.11,2.588,1.92),4.21,.484,85,R)
    # Painted catfish and sambal on the canvas banner.
    for s in [-1,1]:
        fish=at(2.56*s,2.584,1.925)
        m.ball(fish,(.269,.121,.021),87,R=R@roll(-.16*s))
        for side in [-1,1]:
            m.ball(fish+R@V(.24*s,.063*side,.0),(.129,.046,.026),87,R=R@roll(.69*s*side))
        m.ball(fish+R@V(-.144*s,.025,.021),.026,129,R=R)
    box(0,1.47,-1.45,6.4,2.93,.12,89)
    for j in range(13):
        box(-3+j*.5,1.42,-1.363,.475,2.76,.08,124 if j%3==0 else 88)
    box(0,1.42,-1.291,6.4,.111,.124,89)
    for i in [-2.36,0,2.36]:
        m.rod(at(i,3.94,.72),at(i,2.115,.72),.017,81)
        m.shape(at(i,2.04,.72),[.248,.078,.065],[0,.134,.22],87)
        m.ball(at(i,2.01,.72),.103,90)
    box(-1.07,.74,.64,3.61,1.14,1.35,89)
    box(-1.07,1.37,.64,3.86,.12,1.54,129)
    box(-1.07,.818,1.333,3.29,.84,.055,88)
    label(m,"ES JERUK",at(-1.07,.835,1.37),2.72,.463,81,R)
    for i in range(6):
        for j in range(2):
            m.ball(at(-1.21+.242*i,1.563+j*.195,.92-j*.165),.141,133 if i!=2 else 120)
            m.ball(at(-1.21+.242*i,1.703+j*.195,.92-j*.165),(.056,.032,.088),120,R=R)
    for i in [-2.4,-1.76]:
        m.shape(at(i,1.42,.81),[.24,.29,.29,.31,.12,.045],[0,.039,.43,.47,.55,.578],82)
        m.shape(at(i,1.862,.81),[.32,.324,.133],[0,.022,.107],83)
        for s in [-1,1]:
            box(i+s*.285,1.74,.81,.118,.049,.11,81)
        m.ball(at(i,2.03,.81),.083,81)
    box(1.98,1.1,.16,1.69,.095,1.97,89)
    for x in [1.31,2.65]:
        for z in [-.54,.82]:
            box(x,.53,z,.092,1.06,.092,81)
    for x,z in [(1.38,1.63),(2.48,1.56),(.61,2.36)]:
        m.ball(at(x,.011,z),(.515,.009,.489),81)
        m.shape(at(x,0,z),[.41,.3,.4,.41,.01],[0,.59,.621,.72,.73],85)
    for x in [-1,0,1]:
        m.shape(at(1.97+.29*x,1.15,.54),[.09,.094,.045,.032],[0,.29,.32,.43],85 if x else 88)
        m.shape(at(1.97+.29*x,1.25,.54),[.097,.097],[0,.105],129)
    for j in range(4):
        m.shape(at(1.388,1.153+j*.057,.21),[.196,.269,.293],[0,.054,.058],83)


def world(m, stage=None, bank=False, traffic=False):
    rng=np.random.default_rng(78)
    monas(m)
    jalan(m, staging=stage is not None, bank=bank)
    for s in [-1,1]:
        for i in range(7):
            w=rng.uniform(12,19)
            z=10-17*i-3*s
            x=s*(18.8+w/2)
            height=([36,71,40,55,33,53,29] if s<0 else [44,37,56,36,75,26,38])[i]
            tower(m,x,z,w,14.8,height,i+(0 if s<0 else 2))
        for i in range(11):
            tower(m,s*rng.uniform(42,54),10-15*i,14.,13.,rng.uniform(34,92),i+3*s)
        for i in range(5):
            height=rng.uniform(15,49) if i else (42 if s<0 else 30)
            tower(m,s*(24+i*13),-144-i*2,11.,11.,height,i+(1 if s<0 else 3))
        for i,z in enumerate(range(-79,9,16)):
            pt=V(16.4*s,0,z)
            m.rod(pt,pt+up*5,.21,89)
            for j in range(5):
                m.ball(pt+V(rng.uniform(-1,1),rng.uniform(4.4,6),rng.uniform(-1.7,1.7)),
                       (2.15,1.43,2.17),120,n=9,m=7)
    warung(m,V(12.87,.23,-10))
    if not traffic:
        vehicle(m,V(7.21,0,-24),0,86,True)
        vehicle(m,V(-7.06,0,-12.8),pi,86)
    if stage is None:
        vehicle(m,V(2.26,0,-11.42),-.08,133)
    else:
        stage(m)
    if not traffic:
        vehicle(m,V(-2.31,0,-21.85),pi,85)
        for i in range(16):
            s=(-1,1)[i%2]
            x=s*(2.47 if i%4<2 else 7.21)
            vehicle(m,V(x,0,-26-3.62*i),0 if s==1 else pi,(83,85,82,86,81)[i%5])
    # A far enclosure fills the wet road wherever there is open sky.
    m.box(V(0,0,-30),(350,304,350),80)
    # Reflect the static geometry. Render pavement in the reflected fragments.
    vertices,indices=m.pack()
    vertices[:,1]*=-1
    vertices[:,4]*=-1
    vertices[:,10]=0
    vertices[:,9]+=300
    m.v.append(vertices)
    m.i.append(indices+m.count)
    m.count+=len(vertices)


def empty(m,t):
    pass


views=[
    ("koridor", (.36,2.25,10.),(.14,4.96,-13.5),62,0),
    ("udara", (-4.,16.7,8.),(0.,12.7,-35),57,0),
    ("warung", (2.84,1.71,-3.28),(12.87,2.57,-10),65,0),
    ("taksi", (-2.01,1.64,-18.72),(-7.06,1.75,-12.8),66,0),
    ("aspal", (-1.87,1.23,2.7),(-1.47,3.16,-12.5),67,-2),
    ("menara", (4.5,31.,-6.),(-4.8,25.,-56.),62,-3),
]
shots=[Shot(name,i,[(t,eye,aim,fov,bank) for t in [i,i+1]],light="noon",
            shadow=((0,0,-36),85)) for i,(name,eye,aim,fov,bank) in enumerate(views)]
scene=Scene(length=len(views),shots=shots,world=world,animate=empty,music=0,
            shader=Path(__file__).with_name("city.glsl").read_text(encoding="utf-8"))

