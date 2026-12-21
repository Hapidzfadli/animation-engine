"""Costume attachments in head space and body space."""
from functools import lru_cache
from math import pi, sin, cos
import numpy as np
from engine.core import Mesh, V, up, rot, tilt, roll
from stories.jakarta.city import label
from stories.jakarta.derek import append


@lru_cache(None)
def patch(text,width,height):
    m=Mesh()
    label(m,text,V(0,0,0),width,height,94)
    return m.pack()


def embroidery(m,text,p,R,w,h):
    data,i=patch(text,w,h)
    v=data.copy()
    v[:,:3]=v[:,:3]@R.T+p
    v[:,3:6]=v[:,3:6]@R.T
    append(m,v,i)


def crew(m,head,H,driver,hip,B):
    def at(x,y,z):
        return head+H@V(x,y,z)
    if driver:
        # Folded knit cuff with a dark woven badge and two brass studs.
        m.shape(head,[.512,.512],[.191,.204],81,R=H)
        normal=H@rot(-.35)
        p=head+normal@V(0,.264,.507)
        m.box(p,(.217,.122,.029),81,R=normal)
        for side in (-1,1):
            m.ball(p+normal@V(.085*side,0,.018),.012,88,n=7,m=5)
            m.box(p+normal@V(.014*side,0,.018),(.024,.082,.012),129,R=normal@roll(.38*side))
    else:
        # Teal folded bandana, knotted ends, a pair of studio headphones.
        m.shape(head,[.503,.502,.484,.46],[.14,.19,.237,.267],137,R=H)
        m.shape(head,[.507,.505],[.153,.166],88,R=H)
        for side in (-1,1):
            m.ball(at(.493*side,-.006,.014),(.094,.176,.146),81,R=H)
            m.ball(at(.542*side,-.006,.014),(.075,.141,.124),138,R=H)
            m.ball(at(.582*side,-.006,.014),(.047,.097,.095),137,R=H)
            m.ball(at(.621*side,-.006,.014),(.013,.049,.049),88,R=H)
        for i in range(14):
            def link(j):
                return at(.531*cos(j*pi/14),.531*sin(j*pi/14),-.015)
            m.rod(link(i),link(i+1),.027,81,n=7)
        m.ball(at(.431,.217,-.147),(.122,.054,.053),137,R=H@roll(.41))
    # Neck warmer, zip, two bright pull tabs. Follow body sway independently.
    m.shape(hip,[.316,.371,.375,.283],[.895,.944,1.01,1.08],81,R=B,depth=.9)
    m.shape(hip,[.377,.377],[.952,.978],138 if driver else 137,R=B,depth=.91)
    m.box(hip+B@V(0,.709,.324),(.038,.381,.035),81,R=B)
    m.box(hip+B@V(0,.809,.351),(.052,.101,.036),138,R=B)


def uniform(m,head,H,stand,yaw):
    def cap(x,y,z):
        return head+H@V(x,y,z)
    # P emblem, stitched peak and radio earpiece.
    m.ball(cap(0,.193,.456),(.479,.037,.338),138,R=H)
    m.ball(cap(0,.206,.456),(.476,.043,.331),132,R=H)
    badge=H@tilt(-.33)
    m.ball(cap(0,.343,.476),(.118,.117,.031),138,R=badge)
    m.ball(cap(0,.349,.495),(.093,.098,.024),81,R=badge)
    embroidery(m,"P",cap(0,.358,.52),badge,.083,.122)
    for i in [-1,1]:
        m.ball(cap(i*.312,.175,.393),(.033,.036,.03),138,R=H)
        m.ball(cap(i*.467,.019,-.082),(.059,.126,.098),81,R=H)
    m.rod(cap(-.49,-.05,-.059),cap(-.452,-.16,.227),.017,81)
    m.rod(cap(-.452,-.16,.227),cap(-.27,-.183,.403),.017,81)
    m.ball(cap(-.27,-.183,.403),(.067,.031,.028),81,R=H)
    A=rot(yaw)
    def chest(x,y,z):
        return stand+A@V(x,y,z)
    m.box(chest(0,1.957,.342),(.034,.83,.033),81,R=A)
    m.box(chest(0,2.257,.369),(.048,.103,.019),138,R=A)
    m.box(chest(.182,2.091,.322),(.289,.138,.04),81,R=A)
    embroidery(m,"UDIN",chest(.182,2.091,.345),A,.233,.074)
    m.box(chest(-.211,2.063,.321),(.188,.308,.09),81,R=A)
    m.rod(chest(-.27,2.209,.33),chest(-.27,2.382,.33),.017,81)
    m.box(chest(-.212,2.139,.371),(.142,.062,.015),137,R=A)
    for j in range(4):
        m.box(chest(-.211,2.057-j*.03,.37),(.139,.013,.019),82,R=A)
    m.shape(stand,[.401,.403],[1.459,1.601],81,R=A,depth=.89)
    m.box(chest(0,1.538,.359),(.178,.119,.036),138,R=A)
    m.box(chest(0,1.538,.385),(.124,.076,.019),81,R=A)

