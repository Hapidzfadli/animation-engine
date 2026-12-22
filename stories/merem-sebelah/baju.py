"""Pakaian 3D dan atribut per tokoh, dipasang di ruang badan (hip, B) dan kepala (head, H).

Badan engine adalah bubutan dengan jari-jari w*profil (w=.36) setinggi 0..1,136 dari pinggul,
kedalaman .84. Pakaian dibuat sebagai kulit kedua sedikit lebih besar, lalu detail ditempel.
"""
from math import pi, sin, cos

import numpy as np

from engine.characters import pose
from engine.core import V, rot, roll, tilt

# Profil badan engine (lihat engine/characters/__init__.py).
_W = .36
_P = np.array([0.009, 0.54, 0.78, 0.953, 1.056, 1.01, 0.934, 0.87, 0.61, 0.001])
_H = np.array([0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.9, 1.02, 1.1, 1.136])
DEPTH = .84

# Material pakaian (warnanya di pasar.glsl, fungsi dasar()).
NAVY, KULIT, CELEMEK, HANDUK, TAKTIS, TOSKA, ABU, LIS, DENIM = 240, 241, 242, 243, 244, 245, 246, 247, 174
LOGAM, HITAM, EMAS, UNGU, PUTIH, MERAH, ORANYE, KACA = 156, 164, 165, 162, 163, 175, 160, 194


def r_at(h):
    return float(np.interp(h, _H, _W * _P))


def front(h, grow=1.0, depth=DEPTH):
    """Jarak permukaan depan badan pada tinggi h."""
    return r_at(h) * grow * depth


def shell(m, hip, B, k, h0, h1, grow=1.08, depth=.88, n=6):
    hs = np.linspace(h0, h1, n)
    rs = [r_at(h) * grow for h in hs]
    m.shape(hip, rs, list(hs), k, R=B, depth=depth)


def ring(m, hip, B, k, h0, h1, grow=1.12, depth=.9):
    m.shape(hip, [r_at(h0) * grow, r_at(h1) * grow], [h0, h1], k, R=B, depth=depth)


def collar(m, hip, B, k, inner=None, tall=.13):
    """Kerah berdiri seperti jaket Hop, dengan lipatan dalam berwarna lain."""
    m.shape(hip, [.316, .37, .375, .3], [.92, .96, .96 + tall * .6, .96 + tall], k, R=B, depth=.9)
    if inner is not None:
        m.shape(hip, [.378, .378], [.97, .99], inner, R=B, depth=.91)


def jacket(m, hip, B, k, panel, hem=None, open_w=.1):
    """Jaket terbuka di depan: kulit luar, panel baju di tengah, tepi ritsleting, lis bawah."""
    shell(m, hip, B, k, .3, 1.0)

    def body(x, y, z):
        return hip + B @ V(x, y, z)

    for h in np.linspace(.4, .92, 6):
        z = front(h, 1.08, .88)
        m.box(body(0, h, z - .012), (open_w * 2, .1, .03), panel, R=B)
    for s in (-1, 1):
        m.rod(body(open_w * s, .36, front(.36, 1.08, .88) + .005), body(open_w * s * .9, .95, front(.95, 1.08, .88) + .005),
              .022, LOGAM if hem is None else hem, n=6)
    ring(m, hip, B, hem if hem is not None else k, .28, .34, 1.1)


def belt(m, hip, B, buckle=EMAS, k=KULIT):
    ring(m, hip, B, k, .17, .25, 1.1)
    z = front(.21, 1.1, .9)
    m.box(hip + B @ V(0, .21, z + .01), (.16, .11, .035), buckle, R=B)
    m.box(hip + B @ V(0, .21, z + .03), (.09, .05, .02), k, R=B)


def pocket(m, hip, B, x, h, k, flap=None, w=.15, hh=.13):
    z = front(h, 1.08, .88) + .01
    A = B @ rot(x * 1.6)
    m.box(hip + B @ V(x, h, z - .01), (w, hh, .04), k, R=A)
    m.box(hip + B @ V(x, h + hh * .45, z + .008), (w * 1.05, .04, .045), flap or k, R=A)


def strap(m, hip, B, k, a, b, r=.03):
    """Tali selempang menempel di depan badan dari bahu ke pinggul."""
    pts = [lerp_pt(a, b, u) for u in np.linspace(0, 1, 7)]
    prev = None
    for x, h in pts:
        p = hip + B @ V(x, h, front(h, 1.1, .9) + .015)
        if prev is not None:
            m.rod(prev, p, r, k, n=6)
        prev = p


def lerp_pt(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def chain(m, hip, B, k=EMAS, drop=.16):
    for j in range(15):
        a = -pi * .45 + pi * .9 * j / 14
        h = .95 - drop * cos(a) ** 2
        p = hip + B @ V(sin(a) * .33, h, cos(a) * .33 * .9 + .02)
        m.ball(p, .03, k)


def head_at(head, H, x, y, z):
    return head + H @ V(x, y, z)


def earpiece(m, head, H):
    m.ball(head_at(head, H, -.49, -.03, .0), (.07, .12, .1), HITAM, R=H)
    m.rod(head_at(head, H, -.49, -.12, .02), head_at(head, H, -.4, -.48, -.1), .015, HITAM, n=5)


def goggles(m, head, H):
    for s in (-1, 1):
        m.ball(head_at(head, H, .15 * s, .34, .43), (.12, .09, .06), LOGAM, R=H @ tilt(-.5))
        m.ball(head_at(head, H, .15 * s, .345, .465), (.09, .066, .03), KACA, R=H @ tilt(-.5))
    m.shape(head, [.5, .5], [.3, .36], HITAM, R=H)


def peci(m, head, H):
    m.shape(head + H @ V(0, .22, -.02), [.47, .465, .44, .001], [0, .22, .24, .245], HITAM, R=H)
    m.shape(head + H @ V(0, .22, -.02), [.475, .475], [.02, .05], EMAS, R=H)


def apron(m, hip, B, k=CELEMEK, trim=MERAH):
    def body(x, y, z):
        return hip + B @ V(x, y, z)

    for h in np.linspace(.12, .86, 9):
        w = .27 if h > .5 else .33
        m.box(body(0, h, front(h, 1.06, .9) + .01), (w * 2, .1, .025), k, R=B)
    m.box(body(0, .9, front(.9, 1.06, .9) + .012), (.55, .04, .03), trim, R=B)
    m.box(body(0, .4, front(.4, 1.06, .9) + .03), (.28, .16, .03), trim, R=B)   # kantong depan
    ring(m, hip, B, k, .44, .49, 1.09)                                           # tali pinggang


def towel(m, hip, B, side=1):
    for j, h in enumerate(np.linspace(1.0, .55, 5)):
        z = front(h, 1.1, .9) * (1 - .15 * j / 4)
        m.box(hip + B @ V(.2 * side, h, z + .02), (.17, .11, .04), HANDUK, R=B @ roll(.1 * side))
    m.box(hip + B @ V(.2 * side, 1.06, 0), (.18, .06, .5), HANDUK, R=B)


def outfit(m, name, hip, B, head, H, t):
    if name == 'Raka':
        jacket(m, hip, B, NAVY, LIS, hem=LIS)
        collar(m, hip, B, NAVY, inner=LIS)
        pocket(m, hip, B, -.22, .72, NAVY, LIS)
        pocket(m, hip, B, .22, .72, NAVY, LIS)
        belt(m, hip, B)
        # Sarung pistol di pinggang kanan dan tali bahu.
        m.box(hip + B @ V(.36, .18, .08), (.1, .26, .16), KULIT, R=B)
        m.box(hip + B @ V(.37, .26, .08), (.11, .05, .17), EMAS, R=B)
        m.box(hip + B @ V(-.24, .93, .1), (.12, .05, .05), LIS, R=B)   # emblem bahu
    elif name == 'Sari':
        jacket(m, hip, B, DENIM, TOSKA, hem=NAVY, open_w=.12)
        collar(m, hip, B, DENIM, inner=MERAH, tall=.1)
        strap(m, hip, B, KULIT, (-.27, .95), (.26, .22))
        m.box(hip + B @ V(.33, .2, .14), (.12, .3, .34), KULIT, R=B @ rot(.4))      # tas selempang
        m.box(hip + B @ V(.36, .3, .14), (.13, .08, .35), EMAS, R=B @ rot(.4))
        goggles(m, head, H)
        belt(m, hip, B, buckle=LOGAM)
    elif name == 'Bos':
        jacket(m, hip, B, PUTIH, UNGU, hem=ABU, open_w=.13)
        for s in (-1, 1):                                                       # kerah jas (lapel)
            m.box(hip + B @ V(.15 * s, .8, front(.8, 1.1, .9) + .02), (.08, .3, .025), ABU, R=B @ roll(-.45 * s))
        m.box(hip + B @ V(0, .7, front(.7, 1.08, .88) + .015), (.07, .36, .03), EMAS, R=B)   # dasi emas
        m.box(hip + B @ V(-.24, .78, front(.78, 1.08, .88) + .02), (.1, .06, .03), EMAS, R=B)  # sapu tangan saku
        chain(m, hip, B)
        belt(m, hip, B, buckle=EMAS, k=HITAM)
        for s in (-1, 1):                                                       # kancing emas
            m.ball(hip + B @ V(.17 * s, .5, front(.5, 1.08, .88) + .01), .025, EMAS)
    elif name.startswith('Anak'):
        shell(m, hip, B, TAKTIS, .3, .98, 1.09)
        collar(m, hip, B, TAKTIS, tall=.09)
        for x in (-.16, 0., .16):
            pocket(m, hip, B, x, .5, TAKTIS, LOGAM, w=.12, hh=.16)
        m.box(hip + B @ V(0, .82, front(.82, 1.09, .88) + .01), (.36, .06, .03), LOGAM, R=B)
        belt(m, hip, B, buckle=LOGAM, k=HITAM)
        earpiece(m, head, H)
    elif name == 'PakSate':
        apron(m, hip, B)
        towel(m, hip, B, -1)
        peci(m, head, H)
    elif name == 'PakDurian':
        apron(m, hip, B, trim=EMAS)
        m.shape(hip, [.34, .38, .36], [.9, .96, 1.02], HANDUK, R=B, depth=.92)   # handuk di leher
    elif name == 'IbuMainan':
        apron(m, hip, B, trim=UNGU)
        m.box(hip + B @ V(0, .55, front(.55, 1.06, .9) + .04), (.08, .08, .02), EMAS, R=B)
    elif name == 'Penonton':
        collar(m, hip, B, ABU, tall=.08)
        m.ball(hip + B @ V(0, 1.02, -.3), (.36, .2, .18), ABU, R=B)              # tudung hoodie
        m.box(hip + B @ V(0, .45, front(.45, 1.06, .9) + .02), (.36, .18, .04), ABU, R=B)  # kantong kanguru


def dress_pose(m, t, spec, o, yaw=0., lean=0., bank=0., **kw):
    """pose() engine + pakaian 3D tokoh."""
    head, H = pose(m, t, spec, o, yaw=yaw, lean=lean, bank=bank, **kw)
    B = rot(yaw) @ roll(bank) @ tilt(lean)
    hip = head - B @ V(0, 1.49, .082)
    outfit(m, spec.name, hip, B, head, H, t)
    return head, H
