"""Pakaian 3D per tokoh, dipasang di ruang badan (hip, B) dan kepala (head, H). Warna di parkir.glsl."""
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


def patch(m, hip, B, x, h, k, w=.17):
    """Tambalan jahitan di jas."""
    A = B @ rot(x * 1.7) @ roll(.2)
    p = body(hip, B, x, h, .004)
    m.box(p, (w, w, .02), k, R=A)
    for s in (-1, 1):
        for y in (-.05, .0, .05):
            m.box(p + A @ V(s * w * .5, y, .012), (.05, .012, .012), HITAM, R=A)


def tag(m, hip, B, t):
    """Label harga yang lupa dicabut, berayun di lengan jas."""
    a = hip + B @ V(-.4, .62, .12)
    A = B @ roll(.25 * sin(t * 6)) @ rot(-.5)
    b = a + A @ V(-.03, -.2, .05)
    m.rod(a, b, .01, HITAM, n=4)
    m.box(b + A @ V(0, -.12, 0), (.18, .25, .02), 184, R=A)


def sunglasses(m, head, H):
    for d in (-1, 1):
        m.ball(head + H @ V(.155 * d, -.035, .468), (.135, .095, .045), 166, R=H)
        m.rod(head + H @ V(.27 * d, -.01, .42), head + H @ V(.47 * d, .0, .05), .018, 166, n=6)
    m.rod(head + H @ V(-.04, -.01, .5), head + H @ V(.04, -.01, .5), .02, 166, n=6)


def apron(m, hip, B, k=242, trim=161):
    for h in np.linspace(.12, .86, 9):
        w = .27 if h > .5 else .33
        m.box(hip + B @ V(0, h, front(h, 1.06, .9) + .01), (w * 2, .1, .025), k, R=B)
    m.box(hip + B @ V(0, .9, front(.9, 1.06, .9) + .012), (.55, .04, .03), trim, R=B)
    m.box(hip + B @ V(0, .4, front(.4, 1.06, .9) + .03), (.3, .17, .03), trim, R=B)
    ring(m, hip, B, k, .44, .49, 1.09)


def veil(m, head, H, t):
    m.shape(head + H @ V(0, .3, -.08), [.52, .5, .4, .01], [0, .12, .24, .28], 246, R=H, depth=.9)
    rows = []
    for i in range(9):
        u = i / 8
        rows.append([head + H @ V(x * (.42 + .2 * u), .42 - 1.5 * u, -.44 - .25 * u + .06 * sin(6 * x + t * 4)) for x in np.linspace(-1, 1, 9)])
    g = np.array(rows)
    m.add(g, 246, closed=False)
    m.add(g[:, ::-1], 246, closed=False)
    for j in range(5):
        m.ball(head + H @ V(-.3 + .15 * j, .5 + .05 * sin(j * 1.6), .33), .075, (245, 232)[j % 2], n=9, m=7)


def outfit(m, name, hip, B, head, H, t, variant=0):
    if name == 'Kas':
        suit(m, hip, B, PUTIH_JAS, KEMEJA, lapel=HITAM, bow=DASI)
        collar(m, hip, B, PUTIH_JAS, .08)
        m.box(body(hip, B, -.22, .78, .02), (.1, .06, .03), DASI, R=B)
        patch(m, hip, B, .23, .47, 249)
        tag(m, hip, B, t)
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
    elif name == 'Mang':                                       # rompi jingga tukang parkir
        shell(m, hip, B, 244, .3, 1.0, 1.1)
        for h in (.45, .72):
            ring(m, hip, B, 184, h, h + .08, 1.13, .91)
        cap(m, head, H, 244, EMAS)
        m.rod(body(hip, B, -.1, .95, .02), body(hip, B, 0, .7, .04), .012, HITAM, n=4)
        m.ball(body(hip, B, 0, .67, .05), (.05, .04, .04), KROM)
    elif name == 'BuEm':
        apron(m, hip, B)
        m.rod(head + H @ V(.3, .1, .36), head + H @ V(.62, .28, .1), .025, 184, n=6)      # pensil di telinga
        for s in (-1, 1):                                       # kacamata baca
            pts = [head + H @ V(.16 * s + .12 * cos(a), -.03 + .1 * sin(a), .49) for a in np.linspace(0, 2 * pi, 13)]
            for p, q in zip(pts, pts[1:]):
                m.rod(p, q, .015, MERAH, n=5)
    elif name == 'MangKyu':
        apron(m, hip, B, trim=251)
    elif name == 'Mempelai':
        suit(m, hip, B, HITAM_JAS, KEMEJA, lapel=HITAM, bow=DASI)
        m.ball(body(hip, B, -.2, .8, .04), .06, 245)
    elif name == 'Pengantin':
        dress(m, hip, B, 246)
        veil(m, head, H, t)


def dress_pose(m, t, spec, o, yaw=0., lean=0., bank=0., variant=0, kacamata=False, **kw):
    head, H = pose(m, t, spec, o, yaw=yaw, lean=lean, bank=bank, **kw)
    B = rot(yaw) @ roll(bank) @ tilt(lean)
    hip = head - B @ V(0, 1.49, .082)
    outfit(m, spec.name, hip, B, head, H, t, variant)
    if kacamata:
        sunglasses(m, head, H)
    return head, H
