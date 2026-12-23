"""Pakaian 3D per tokoh, dipasang di ruang badan (hip, B) dan kepala (head, H). Warna di atap.glsl."""
from math import pi, sin, cos

import numpy as np

from engine.characters import pose
from engine.core import V, rot, roll, tilt

_W = .36
_P = np.array([0.009, 0.54, 0.78, 0.953, 1.056, 1.01, 0.934, 0.87, 0.61, 0.001])
_H = np.array([0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.9, 1.02, 1.1, 1.136])
DEPTH = .84

HITAM_JAS, EMAS_JAS, PUTIH_JAS, DASI, POLISI = 240, 241, 242, 243, 244
GAUN = (245, 246, 247, 248)
HOODIE, KEMEJA = 249, 250
LOGAM, HITAM, EMAS, MERAH, KROM = 156, 160, 158, 161, 157


def r_at(h):
    return float(np.interp(h, _H, _W * _P))


def front(h, grow=1.0, depth=DEPTH):
    return r_at(h) * grow * depth


def shell(m, hip, B, k, h0, h1, grow=1.08, depth=.88, n=6):
    hs = np.linspace(h0, h1, n)
    m.shape(hip, [r_at(h) * grow for h in hs], list(hs), k, R=B, depth=depth)


def ring(m, hip, B, k, h0, h1, grow=1.12, depth=.9):
    m.shape(hip, [r_at(h0) * grow, r_at(h1) * grow], [h0, h1], k, R=B, depth=depth)


def collar(m, hip, B, k, tall=.12):
    m.shape(hip, [.316, .37, .375, .3], [.92, .96, .96 + tall * .6, .96 + tall], k, R=B, depth=.9)


def body(hip, B, x, h, dz=0.):
    return hip + B @ V(x, h, front(h, 1.08, .88) + dz)


def suit(m, hip, B, k, shirt=KEMEJA, lapel=None, tie=None, bow=None):
    """Jas terbuka: kulit luar, kemeja di tengah, kerah lapel, dasi atau dasi kupu-kupu."""
    shell(m, hip, B, k, .3, 1.0)
    for h in np.linspace(.42, .93, 6):
        m.box(body(hip, B, 0, h, -.012), (.2, .1, .03), shirt, R=B)
    for s in (-1, 1):
        m.box(body(hip, B, .13 * s, .78, .02), (.09, .34, .025), lapel or k, R=B @ roll(-.42 * s))
        m.ball(body(hip, B, .15 * s, .5, .012), .025, LOGAM if k != EMAS_JAS else HITAM)
    if tie is not None:
        m.box(body(hip, B, 0, .72, .015), (.07, .34, .03), tie, R=B)
        m.box(body(hip, B, 0, .92, .02), (.09, .06, .035), tie, R=B)
    if bow is not None:
        c = body(hip, B, 0, .95, .03)
        for s in (-1, 1):
            m.ball(c + B @ V(.07 * s, 0, 0), (.075, .05, .03), bow, R=B @ roll(.3 * s))
        m.ball(c, (.03, .035, .035), bow, R=B)
    ring(m, hip, B, k, .28, .34, 1.1)


def belt(m, hip, B, buckle=EMAS, k=HITAM):
    ring(m, hip, B, k, .17, .25, 1.1)
    z = front(.21, 1.1, .9)
    m.box(hip + B @ V(0, .21, z + .01), (.15, .1, .035), buckle, R=B)


def chain(m, hip, B, k=EMAS, drop=.18):
    for j in range(15):
        a = -pi * .45 + pi * .9 * j / 14
        h = .95 - drop * cos(a) ** 2
        m.ball(hip + B @ V(sin(a) * .33, h, cos(a) * .33 * .9 + .02), .032, k)


def dress(m, hip, B, k):
    """Gaun pesta: badan pas, rok mengembang sampai lutut."""
    shell(m, hip, B, k, .35, .98, 1.07)
    m.shape(hip, [.5, .46, .4, .36], [-.55, -.3, .05, .36], k, R=B, depth=.95)
    for s in (-1, 1):
        m.rod(hip + B @ V(.15 * s, .98, .05), hip + B @ V(.13 * s, 1.1, 0), .025, k, n=6)
    for j in range(9):                                                   # kalung mutiara
        a = -pi * .4 + pi * .8 * j / 8
        m.ball(hip + B @ V(sin(a) * .27, 1.0 - .08 * cos(a) ** 2, cos(a) * .27 * .9 + .02), .025, 159)


def headphones(m, head, H):
    for s in (-1, 1):
        m.ball(head + H @ V(.5 * s, .0, -.02), (.08, .17, .17), HITAM, R=H)
        m.ball(head + H @ V(.54 * s, .0, -.02), (.03, .12, .12), 202, R=H)
    pts = [head + H @ V(.5 * cos(a), .5 * sin(a) + .05, -.05) for a in np.linspace(0, pi, 9)]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, .035, HITAM, n=6)


def cap(m, head, H, k, badge=None):
    m.shape(head + H @ V(0, .22, -.02), [.5, .49, .45, .001], [0, .16, .2, .21], k, R=H)
    m.box(head + H @ V(0, .24, .42), (.6, .04, .32), k, R=H @ tilt(-.15))
    if badge is not None:
        m.ball(head + H @ V(0, .34, .47), (.07, .07, .02), badge, R=H)


def earpiece(m, head, H):
    m.ball(head + H @ V(-.49, -.03, 0), (.06, .1, .09), HITAM, R=H)
    m.rod(head + H @ V(-.49, -.12, .02), head + H @ V(-.4, -.48, -.1), .014, HITAM, n=5)


def mustache(m, head, H):
    for s in (-1, 1):
        m.ball(head + H @ V(.08 * s, -.17, .45), (.11, .04, .05), HITAM, R=H @ roll(-.35 * s))


def outfit(m, name, hip, B, head, H, t, variant=0):
    if name == 'Bima':
        suit(m, hip, B, PUTIH_JAS, KEMEJA, lapel=HITAM, bow=DASI)
        collar(m, hip, B, PUTIH_JAS, .08)
        m.box(body(hip, B, -.22, .78, .02), (.1, .06, .03), DASI, R=B)          # sapu tangan saku
        belt(m, hip, B, buckle=KROM)
    elif name == 'Bos':
        suit(m, hip, B, EMAS_JAS, HITAM, lapel=HITAM, tie=EMAS)
        collar(m, hip, B, HITAM, .1)
        chain(m, hip, B)
        belt(m, hip, B, buckle=EMAS)
        mustache(m, head, H)
    elif name.startswith('Pengawal'):
        suit(m, hip, B, HITAM_JAS, KEMEJA, lapel=HITAM_JAS, tie=HITAM)
        belt(m, hip, B, buckle=KROM)
        earpiece(m, head, H)
    elif name.startswith('Tamu'):
        dress(m, hip, B, GAUN[variant % 4])
    elif name == 'DJ':
        shell(m, hip, B, HOODIE, .25, 1.0, 1.1)
        m.ball(hip + B @ V(0, 1.02, -.3), (.36, .2, .18), HOODIE, R=B)
        m.box(body(hip, B, 0, .45, .02), (.36, .18, .04), HOODIE, R=B)
        headphones(m, head, H)
        cap(m, head, H, 202)
    elif name == 'Bartender':
        shell(m, hip, B, HITAM, .3, .95, 1.09)
        for h in np.linspace(.45, .9, 5):
            m.box(body(hip, B, 0, h, -.005), (.22, .1, .03), KEMEJA, R=B)
        c = body(hip, B, 0, .95, .03)
        for s in (-1, 1):
            m.ball(c + B @ V(.07 * s, 0, 0), (.075, .05, .03), DASI, R=B @ roll(.3 * s))
    elif name == 'Polisi':
        shell(m, hip, B, POLISI, .3, 1.0)
        collar(m, hip, B, POLISI, .08)
        m.ball(body(hip, B, -.2, .78, .02), (.06, .07, .02), EMAS, R=B)          # lencana
        for s in (-1, 1):
            m.box(body(hip, B, .2 * s, .62, .015), (.13, .12, .03), POLISI, R=B)
        belt(m, hip, B, buckle=EMAS)
        cap(m, head, H, POLISI, EMAS)


def dress_pose(m, t, spec, o, yaw=0., lean=0., bank=0., variant=0, **kw):
    head, H = pose(m, t, spec, o, yaw=yaw, lean=lean, bank=bank, **kw)
    B = rot(yaw) @ roll(bank) @ tilt(lean)
    hip = head - B @ V(0, 1.49, .082)
    outfit(m, spec.name, hip, B, head, H, t, variant)
    return head, H
