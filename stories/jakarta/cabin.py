"""Cabin-local dimensions. +Z points toward the front bumper, +Y toward the roof."""
from functools import lru_cache
from math import cos, sin, pi, sqrt
import numpy as np

from engine.core import Mesh, V, up, tilt, roll, rot, unit, eye3, align
from .derek import append

SEAT_X = .438
CUSHION_Y = .762
FLOOR = .322
SCALE = .644
STEERING = V(-SEAT_X,1.215,.58)
RADIUS = .224
WHEEL_AXIS = tilt(.32)
PEDAL_ANGLE = .411
PEDAL_Z = .773
# Shoe sole runs from 0.065 behind the ankle to 0.193 ahead of it.
HEEL = V(0,-.081,-.065)
DRIVER_FOOT = tilt(-PEDAL_ANGLE)
SIDES = (-1,1)


def rounded(m, p, radii, k, R=eye3, power=.48):
    """Upholstery with rounded edges and straight stitching runs."""
    def curve(x):
        return np.sign(x)*np.abs(x)**power
    a=np.linspace(0,2*pi,29)
    b=np.linspace(-pi/2,pi/2,15)[:,None]
    ring=curve(np.cos(b))
    q=np.stack([ring*curve(np.sin(a)),curve(np.sin(b))+0*a,ring*curve(np.cos(a))],2)
    m.add((q*V(*radii))@R.T+p,k)


def pipe(m,pts,r,k):
    for a,b in zip(pts,pts[1:]):
        m.rod(a,b,r,k,n=9)


def seat(m,s):
    x=SEAT_X*s
    # Rails, flat cushion, shaped bolsters and an inclined backrest.
    for d in SIDES:
        m.box(V(x+d*.236,.425,.04),(.103,.211,.781),81)
    rounded(m,V(x,.611,.053),(.381,.102,.399),81)
    rounded(m,V(x,CUSHION_Y-.091,.084),(.355,.091,.367),140)
    R=tilt(-.135)
    center=V(x,1.127,-.403)
    rounded(m,center,(.375,.477,.103),81,R)
    rounded(m,center+R@V(0,0,.065),(.311,.42,.075),140,R)
    for d in SIDES:
        rounded(m,V(x+d*.329,.747,.052),(.057,.087,.343),139,tilt(.053))
        pos=center+R@V(d*.318,.013,.084)
        rounded(m,pos,(.084,.467,.126),139,R)
        pipe(m,[pos+R@V(-d*.03,y,z) for y,z in
                [(-.421,.078),(-.352,.107),(-.162,.122),(.16,.122),(.352,.107),(.418,.08)]],.008,141)
        m.rod(V(x+d*.146,1.514,-.47),V(x+d*.146,1.731,-.505),.022,82)
    # Headrest sits behind the skull, with contrast piping around its face.
    head=V(x,1.871,-.574)
    rounded(m,head,(.367,.251,.113),81,R)
    rounded(m,head+R@V(0,0,.024),(.351,.242,.107),141,R)
    rounded(m,head+R@V(0,0,.039),(.337,.231,.105),139,R)
    rounded(m,head+R@V(0,0,.108),(.253,.155,.047),140,R)
    for y in [-.229,-.116,0,.116,.231]:
        m.rod(center+R@V(-.228,y,.14),center+R@V(.228,y,.14),.007,139,n=7)
    # The inboard receiver is fixed to the seat frame.
    buckle=V(x-.277*s,.861,.06)
    rounded(m,buckle,(.053,.082,.05),81)
    m.box(buckle+up*.078,(.086,.026,.085),85)


@lru_cache(None)
def furniture(open_side=0,roof=True):
    m=Mesh()
    m.box(V(0,FLOOR-.047,-.138),(1.924,.094,3.316),81)
    m.box(V(0,.752,-1.602),(1.813,.407,.313),81)
    rounded(m,V(0,1.126,-1.341),(.821,.149,.362),81)
    rounded(m,V(0,1.372,-1.672),(.808,.36,.122),140)
    if not open_side and roof:
        m.box(V(0,2.299,-.269),(1.649,.046,2.01),81)
    for s in SIDES:
        seat(m,s)
        if s!=open_side:
            m.box(V(.951*s,.805,-.142),(.061,.586,2.745),81)
            rounded(m,V(.892*s,1.102,-.036),(.051,.058,.468),139)
        if s==open_side and s<0:
            continue
        pipe(m,[V(s*.897,1.025,.037),V(s*.803,1.055,.167),
                V(s*.803,1.055,.392),V(s*.897,1.025,.434)],.026,82)
    rounded(m,V(0,.635,.235),(.068,.241,.543),81)
    rounded(m,V(0,.911,.047),(.078,.054,.288),139)
    # Shift lever is animated separately, with its own moving grip.
    # Dashboard, trim and steering column.
    rounded(m,V(0,1.029,1.116),(.904,.129,.273),81)
    rounded(m,V(0,1.147,1.154),(.895,.057,.255),132)
    m.box(V(0,1.168,.899),(1.689,.019,.022),82)
    m.rod(V(-SEAT_X,1.052,.945),STEERING,.066,81)
    heel_z=.618+(DRIVER_FOOT@HEEL)[2]
    pedal_y=FLOOR+((PEDAL_Z-heel_z)*sin(PEDAL_ANGLE)-.0175)/cos(PEDAL_ANGLE)
    for side in SIDES:
        m.box(V(-SEAT_X+side*.111,pedal_y,PEDAL_Z),(.124,.035,.154),82,R=DRIVER_FOOT)
    return m.pack()


def wheel_point(d,angle):
    return STEERING+WHEEL_AXIS@roll(angle)@V(d*RADIUS,0,0)


@lru_cache(None)
def steering():
    m=Mesh()
    pts=[V(RADIUS*cos(a),RADIUS*sin(a),0) for a in np.linspace(0,2*pi,49)]
    pipe(m,pts,.026,81)
    for j in (1,23,35,36,47):
        m.rod(pts[j],pts[j+1],.027,138 if j>=35 and j<37 else 82)
    for a in [0,pi,-pi*.5]:
        r=roll(a)
        m.box(r@V(.128,0,0),(.192,.042,.029),82,R=r)
        m.box(r@V(.142,0,-.017),(.104,.031,.008),81,R=r)
    rounded(m,V(0,0,0),(.091,.077,.041),81)
    m.ball(V(0,0,.039),(.032,.032,.009),138)
    return m.pack()


def gear_position(shift):
    return V(0,1.04+.025*sin(pi*shift),.405-.187*shift)


def lever(m,shift):
    grip=gear_position(shift)
    m.rod(V(0,.83,.445),grip,.029,82)
    m.ball(grip,(.059,.064,.059),81)
    m.ball(grip+up*.049,(.045,.019,.044),138)


def cockpit(m,angle,open_side=0,shift=0.):
    append(m,*furniture(open_side))
    lever(m,shift)
    data,i=steering()
    v=data.copy()
    R=WHEEL_AXIS@roll(angle)
    v[:,:3]=v[:,:3]@R.T+STEERING
    v[:,3:6]=v[:,3:6]@R.T
    append(m,v,i)


def joint(a,b,axis,length):
    """Intersection of two equal-radius spheres in the requested bend plane."""
    line=b-a
    along=unit(line)
    out=unit(axis-along*np.dot(along,axis))
    return (a+b)*.5+out*sqrt(max(0.,length**2-np.dot(line,line)/4))


def anchor(s):
    return V(s*SEAT_X,CUSHION_Y,-.091 if s<0 else -.115)


def passenger_hand(d,brace):
    if d==1:
        return V(.804,1.065,.267)
    return V(.307,.985+.144*brace,.321+.109*brace)


def joints(s,B,angle,brace,gesture=None):
    hip=anchor(s)
    for d in SIDES:
        seat=hip+B@V(.158*d,.088,.014)*SCALE
        foot=DRIVER_FOOT if s<0 else eye3
        ankle=V(hip[0]+d*.111,FLOOR-(foot@HEEL)[1],.618 if s<0 else .577)
        knee=joint(seat,ankle,V(d*.062,.43,1.),.505)
        shoulder=hip+B@V(.331*d,.877,.033)*SCALE
        hand=wheel_point(d,angle) if s<0 else passenger_hand(d,brace)
        if gesture is not None:
            hand=gesture(s,d,hand)
        elbow=joint(shoulder,hand,V(.56*d,-1.,-.19),.396)
        yield d,seat,knee,ankle,shoulder,elbow,hand


def limbs(m,s,B,angle,brace,pose_joints=None):
    for d,seat,knee,ankle,shoulder,elbow,hand in (joints(s,B,angle,brace) if pose_joints is None else pose_joints):
        m.rod(seat,knee,.069,81)
        m.ball(knee,.0695,81)
        m.rod(knee,ankle,.054,81)
        foot=DRIVER_FOOT if s<0 else eye3
        toe=ankle+foot@V(.006*d,-.014,.064)
        rounded(m,toe,(.077,.057,.129),123,R=foot,power=.64)
        rounded(m,toe-foot@up*.049,(.078,.018,.129),82,R=foot)
        # Let shoulders move with the torso while the hands stay on their grips.
        m.rod(shoulder,elbow,.046,81)
        m.ball(shoulder,.049,81)
        m.ball(elbow,.045,81)
        m.rod(elbow,hand,.04,81)
        u=unit(elbow-hand)
        m.rod(hand+u*.065,hand+u*.084,.049,138 if s<0 else 137)
        m.ball(hand,(.069,.072,.065),123)
        m.ball(hand+V(-d*.043,.032,.032),.037,81)
        for j in [-1,0,1]:
            m.ball(hand+V(d*.017,.027*j,.046),(.046,.017,.02),81,n=9,m=6)


def restraint(m,s,B):
    # A shoulder belt runs from the outboard guide across the chest to the
    # inboard receiver. The lap section stays put through the braking motion.
    hip=anchor(s)
    def local(x,y,z):
        return hip+B@V(s*x,y,z)
    buckle=V(s*.168,.898,.091)
    points=[V(s*.812,1.456,-.281),local(.234,.547,.112),local(.14,.46,.19),
            local(.042,.377,.239),local(-.09,.272,.222),local(-.198,.188,.189),buckle]
    def ribbon(pts):
        for a,b in zip(pts,pts[1:]):
            axis=align(b-a)
            # Keep the face of the belt towards the windshield.
            m.box((a+b)*.5,(.066,np.linalg.norm(b-a)+.022,.018),81,R=axis)
            m.rod(a+axis[:,0]*.024+axis[:,2]*.01,b+axis[:,0]*.024+axis[:,2]*.01,.003,82,n=6)
    ribbon(points)
    ribbon([buckle,local(-.155,.135,.188),local(0,.126,.222),local(.161,.122,.184),
            local(.25,.098,.001)])
    m.box(buckle+V(0,0,.024),(.086,.093,.041),82)
    m.box(buckle+V(0,0,.049),(.053,.055,.012),85)

