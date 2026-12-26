"""Istana Tiga Peti: aula merah-emas dengan kolam buaya, dan gudang seratus peti. Satuan = lebar kepala tokoh.

Aula: singgasana di z<-7, panggung peti z -5.6..-.9 (tinggi .6), kolam z .8..8.8, penonton z 10..18. Gudang di x=100.
"""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path

import numpy as np

from engine.core import V, Mesh, rot, roll, tilt, up, eye3
from bahan import BETON, KAYU, BESI, KROM, EMAS, KREM, HITAM, MERAH, DAUN, TULIS, KUNING, fit, rbox, loft

LANTAI, DINDING, KARPET, BATA, TEGEL, AIR, PETI, PETIK, KACAW, UBIN = 150, 142, 141, 144, 143, 140, 145, 146, 147, 151
BULU, JINGGA, BUAYA, PERUT, LIDAH, GIGI, MALAMK, KAINM = 246, 176, 190, 191, 192, 193, 194, 230
SC = V(100, 0, 0)
PX = (-2.2, 0., 2.2)
PY, PZ = .6, -3.1
GX, GZ = 0., 4.6                                                  # titik gantung di atas kolam
BALOK = 15.
OBOR = [(-11.2, 5.2, z) for z in (-5., 5., 15.)] + [(11.2, 5.2, z) for z in (-5., 5., 15.)]
BALIK = rot(pi)


def plang(m, p, R, teks, w, h, k=KREM, kt=TULIS, bingkai=None, r=.06):
    if bingkai is not None:
        rbox(m, p - R @ V(0, 0, .03), (w + .16, h + .16, .08), bingkai, R=R, r=r)
    rbox(m, p, (w, h, .1), k, R=R, r=r)
    fit(m, teks, p + R @ V(0, 0, .065), w * .84, h * .7, kt, R)


# ------------------------------------------------------------------ cetakan: benda yang muncul puluhan kali
def cetak(m, templ, p, R=eye3, s=1., c=None):
    v0, i0 = templ
    v = v0.copy()
    v[:, :3] = (v0[:, :3] * s) @ R.T + p
    v[:, 3:6] = v0[:, 3:6] @ R.T
    if c is not None:
        v[:, 10] = c
    m.v.append(v)
    m.i.append(i0 + m.count)
    m.count += len(v)


def templat(f):
    @lru_cache(None)
    def buat(*a):
        q = Mesh()
        f(q, *a)
        return q.pack()
    return buat


@templat
def ayam_t(m, sayap, halus):
    """Ayam menghadap +Z, kaki di titik asal. sayap 0..3 = sudut kepak."""
    n, k = (21, 13) if halus else (11, 7)

    def b(p, s, kk, R=eye3, a=n, c=k):
        m.ball(V(*p), V(*s), kk, 0, R, a, c)
    b((0, .55, -.04), (.33, .32, .42), BULU)
    b((0, .82, .2), (.2, .32, .2), BULU, tilt(.25))
    b((0, 1.1, .27), (.22, .22, .22), BULU)
    for j, (y, z) in enumerate(((1.33, .36), (1.37, .24), (1.31, .12))):
        b((0, y, z), (.05, .1, .08), MERAH, a=9, c=7)
    m.shape(V(0, 1.08, .44), [.085, .06, .01], [0, .1, .2], JINGGA, R=tilt(pi / 2), n=9)
    b((0, .97, .46), (.05, .09, .04), MERAH, a=9, c=7)
    for s in (-1, 1):
        b((.13 * s, 1.15, .4), (.075, .085, .05), KREM, a=11, c=7)
        b((.135 * s, 1.15, .445), (.034, .04, .02), HITAM, a=9, c=5)
        A = rot(0) @ roll(s * (.25 + .6 * sayap))
        b(V(.3 * s, .62, -.05) + A @ V(.12 * s * sayap, -.05, 0), (.09 + .1 * sayap, .2 - .03 * sayap, .3), BULU, A, 11, 7)
        m.rod(V(.13 * s, .3, 0), V(.13 * s, .02, .03), .03, JINGGA, n=6)
        m.box(V(.13 * s, .02, .1), (.14, .035, .2), JINGGA)
    for j in (-1, 0, 1):
        b((.1 * j, .85 - .04 * abs(j), -.46), (.08, .27, .1), BULU, tilt(-.55) @ roll(-.35 * j), 9, 7)


@templat
def surat_t(m):
    m.box(V(0, 0, 0), (.95, .62, .035), KREM)
    for s in (-1, 1):
        for z in (.02, -.02):
            m.box(V(.22 * s, .13, z), (.56, .025, .01), 165, R=roll(.52 * s))
            m.ball(V(0, 0, z * 1.2), (.09, .09, .02), MERAH, n=9, m=5)


@templat
def koin_t(m):
    m.shape(V(0, -.03, 0), [.01, .17, .17, .01], [0, 0, .06, .06], 232, n=13)


@templat
def petikecil_t(m, buka):
    """Peti ringan untuk gudang: buka 0..6."""
    badan(m, 0, buka / 6 * 1.9, False)


# ------------------------------------------------------------------ peti
def tutup(m, R0, p, sudut, halus=True, k=PETI):
    """Tutup setengah tabung, engsel di tepi belakang."""
    A = R0 @ tilt(-sudut)
    e = p + R0 @ V(0, 1.12, -.72)
    n = 17 if halus else 9
    a = np.linspace(0, pi, n)

    def lengkung(x, r):
        return np.stack([np.full(n, x), .62 * np.sin(a) * r / .74, .72 - r * np.cos(a)], 1)
    for x0, x1, r, kk in [(-1.12, 1.12, .74, k)] + [(x - .1, x + .1, .79, EMAS) for x in ((-1.02, -.4, .4, 1.02) if halus else (-1.02, 1.02))]:
        g = np.stack([lengkung(x0, 0), lengkung(x0, r), lengkung(x1, r), lengkung(x1, 0)])
        g[0] = g[0, :, :] * 0 + V(x0, 0, .72)
        g[3] = V(x1, 0, .72)
        for i in range(3):
            q = g[i:i + 2]
            if i == 1:
                nn = np.stack([np.zeros(n), np.sin(a), -np.cos(a)], 1)
            else:
                nn = np.tile(V(-1. if i == 0 else 1., 0, 0), (n, 1))
            m.add(q @ A.T + e, kk, n=np.broadcast_to(nn, q.shape) @ A.T, uv=q, closed=False)
    m.box(e + A @ V(0, .01, .72), (2.1, .04, 1.36), MALAMK, R=A)
    m.box(e + A @ V(0, .03, 1.5), (.42, .3, .1), EMAS, R=A)


def badan(m, no, sudut, halus=True, p=V(0, 0, 0), R=eye3, k=PETI):
    def at(x, y, z):
        return p + R @ V(x, y, z)
    if halus:
        rbox(m, at(0, .56, 0), (2.2, 1.12, 1.44), k, R=R, r=.06)
        for x in (-1.02, 1.02):
            rbox(m, at(x, .56, 0), (.22, 1.17, 1.54), EMAS, R=R, r=.04)
        rbox(m, at(0, .08, 0), (2.32, .2, 1.56), EMAS, R=R, r=.05)
        rbox(m, at(0, 1.06, 0), (2.3, .14, 1.54), EMAS, R=R, r=.04)
        for x in (-1.02, 1.02):
            for y in (.3, .82):
                m.ball(at(x, y, .78), (.05, .05, .04), KROM, R=R, n=9, m=7)
        for s in (-1, 1):                                       # gagang samping
            m.rod(at(s * 1.18, .62, -.25), at(s * 1.18, .62, .25), .05, BESI, n=8)
    else:
        m.box(at(0, .56, 0), (2.2, 1.12, 1.44), k, R=R)
        for x in (-1.02, 1.02):
            m.box(at(x, .56, 0), (.2, 1.16, 1.5), EMAS, R=R)
        m.box(at(0, 1.06, 0), (2.26, .14, 1.5), EMAS, R=R)
    if sudut > .02:
        m.box(at(0, 1.135, 0), (2.0, .02, 1.26), MALAMK, R=R)
    tutup(m, R, p, sudut, halus, k)


def isi_emas(m, p, R, t):
    m.ball(p + R @ V(0, 1.1, 0), (.95, .36, .58), 232, R=R)
    rng = np.random.default_rng(3)
    for j in range(46):
        a, r = rng.uniform(0, 2 * pi), rng.uniform() ** .5
        x, z = .9 * r * cos(a), .55 * r * sin(a)
        y = 1.12 + .35 * max(0., 1 - r * r) ** .5
        cetak(m, koin_t(), p + R @ V(x, y, z), R @ rot(a) @ tilt(rng.uniform(-.7, .7)), 1.)
    for j, (x, k) in enumerate(((-.5, 205), (.1, 206), (.55, 209))):
        m.ball(p + R @ V(x, 1.43 - .1 * abs(x), .2), (.13, .13, .13), k, n=7, m=5)
    for j in range(9):                                           # kilau
        a = j * 2 * pi / 9 + t * .7
        r0, r1 = 1.15, 1.6 + .25 * sin(t * 7 + j * 2)
        c = p + R @ V(0, 1.75, -.55)
        m.rod(c + R @ V(r0 * cos(a), r0 * sin(a) * .8, 0), c + R @ V(r1 * cos(a), r1 * sin(a) * .8, 0), .035, 207, n=5)


def peti(m, p, yaw=0., buka=0., no='1', emas=False, t=0., R=None, s=.86, cat=PETI):
    """Peti besar bernomor di depan dan belakang. buka 0..1."""
    A = rot(yaw) if R is None else R
    n0 = len(m.v)
    badan(m, no, 1.95 * buka, True, V(0, 0, 0), eye3, cat)
    if no:
        m.shape(V(0, .56, .73), [.01, .42, .42, .36, .01], [0, 0, .06, .09, .09], EMAS, R=tilt(pi / 2), n=29)
        m.ball(V(0, .56, .79), (.34, .34, .05), KREM, n=25, m=9)
        fit(m, no, V(0, .56, .85), .4, .42, MERAH)
        m.ball(V(0, .56, -.75), (.36, .36, .05), KREM, n=25, m=9)
        fit(m, no, V(0, .56, -.81), .4, .42, MERAH, BALIK)
    if emas and buka > .05:
        isi_emas(m, V(0, 0, 0), eye3, t)
    pindah(m, n0, p, A, s)
    m.shade(V(p[0], p[1], p[2]), 1.5 * s, 1.0 * s, .8)


def pindah(m, n0, p, A, s=1., pusat=None):
    """Putar, perbesar, dan geser semua bentuk sejak n0 (pusat = titik putar)."""
    c = V(0, 0, 0) if pusat is None else pusat
    for a in m.v[n0:]:
        a[:, :3] = ((a[:, :3] - c) * s) @ A.T + p + c
        a[:, 3:6] = a[:, 3:6] @ A.T


# ------------------------------------------------------------------ buaya
def buaya(m, p, R, mulut=.2, t=0., serbet=0., alat=False, s=1., kedip=False, dalam=False):
    """Kepala menghadap +Z, titik asal di pangkal leher. mulut = sudut buka rahang."""
    n0 = len(m.v)
    O = V(0, 0, 0)
    loft(m, [(-6.6, .06, .0, .14), (-5.0, .3, -.22, .28), (-3.2, .75, -.55, .5), (-1.4, .98, -.72, .62), (0, .8, -.5, .56), (.5, .66, -.36, .5)],
         BUAYA, O, eye3, e=2.6, n=25)
    loft(m, [(-3.4, .5, -.62, -.2), (-1.4, .8, -.8, -.2), (0, .66, -.58, -.1), (.4, .5, -.42, -.1)], PERUT, O, eye3, e=2.6, n=19)
    for j in range(13):                                          # sirip punggung
        z = -5.6 + .46 * j
        y = float(np.interp(z, (-6.6, -5, -3.2, -1.4, 0, .5), (.14, .28, .5, .62, .56, .5)))
        for d in ((-1, 1) if z > -4 else (0,)):
            m.shape(V(.26 * d, y - .05, z), [.16, .01], [0, .28], 190, R=tilt(-.3), n=6, c=.6)
    atas, bawah = tilt(-mulut * .55), tilt(mulut * .45)
    e = V(0, .06, .3)
    loft(m, [(-.2, .62, -.05, .5), (.5, .68, -.02, .52), (1.2, .5, .0, .36), (2.1, .4, .02, .3), (2.7, .38, .03, .36), (2.95, .2, .06, .26)],
         BUAYA, e, atas, e=3, n=25)
    loft(m, [(-.2, .56, -.42, -.02), (.5, .62, -.42, -.03), (1.2, .46, -.34, -.04), (2.2, .36, -.26, -.04), (2.75, .22, -.2, -.05)], PERUT, e, bawah, e=3, n=25)
    if mulut > .08:
        loft(m, [(.0, .5, -.07, .0), (1.2, .4, -.05, .02), (2.6, .28, -.02, .05)], LIDAH, e, atas, e=3, n=13)
        loft(m, [(.0, .5, -.06, .0), (1.2, .38, -.06, -.02), (2.5, .26, -.07, -.03)], LIDAH, e, bawah, e=3, n=13)
        m.ball(e + bawah @ V(0, .02, 1.25), (.24, .08, .85), 192, R=bawah, c=.5)
    for d in (-1, 1):
        for j in range(8):                                       # gigi atas dan bawah berselang
            z = .7 + .28 * j
            w = float(np.interp(z, (.5, 1.2, 2.1, 2.75), (.6, .44, .34, .3)))
            m.shape(e + atas @ V(d * w, .06, z), [.075, .06, .005], [0, .1, .3], GIGI, R=atas @ tilt(pi), n=7)
            w = float(np.interp(z + .13, (.5, 1.2, 2.2, 2.85), (.55, .4, .3, .2)))
            m.shape(e + bawah @ V(d * w, -.08, z + .13), [.07, .055, .005], [0, .1, .27], GIGI, R=bawah, n=7)
        q = e + atas @ V(.33 * d, .55, .35)
        m.ball(q, (.25, .27, .27), BUAYA, R=atas)
        m.ball(q + atas @ V(.05 * d, .05, .1), (.19, .2, .2), KREM if not kedip else BUAYA, R=atas)
        if not kedip:
            m.ball(q + atas @ V(.07 * d, .05, .245), (.075, .13, .06), HITAM, R=atas)
        rbox(m, q + atas @ V(0, .24, .1), (.46, .09, .34), BUAYA, R=atas @ roll(.35 * d), r=.04)      # alis galak
        m.ball(e + atas @ V(.16 * d, .34, 2.72), (.1, .08, .1), BUAYA, R=atas)
        m.ball(e + atas @ V(.17 * d, .39, 2.78), (.045, .03, .045), HITAM, R=atas)
    if serbet > 0:
        c = V(0, -.42, .55)
        m.shape(V(0, -.1, .28), [.74, .7], [-.1, .1], KREM, R=tilt(pi / 2), n=29)
        rbox(m, c + V(0, -.45, .16), (1.15, 1.0, .07), 244, R=tilt(.15), r=.03)
        for d in (-1, 1):
            m.ball(V(.72 * d, .3, .15), (.34, .16, .1), KREM, R=roll(.5 * d))
    if alat:                                                     # garpu dan pisau
        for d in (-1, 1):
            g = .16 * sin(t * 9 + d)
            b, h = V(.75 * d, -.5, -.1), V(1.35 * d, .15 + g, .75)
            m.rod(b, h, .17, BUAYA, n=11)
            m.ball(h, (.25, .22, .25), BUAYA)
            m.rod(h - up * .25, h + up * .75, .055, KROM, n=8)
            if d < 0:
                m.box(h + up * .85, (.36, .1, .07), KROM)
                for x in (-.14, 0, .14):
                    m.box(h + V(x, 1.1, 0), (.06, .5, .06), KROM)
            else:
                rbox(m, h + V(.05, 1.15, 0), (.24, .9, .05), KROM, r=.02)
    pindah(m, n0, p, R, s)


def ciprat(m, p, umur, n=34, kuat=1., seed=0):
    if not 0 < umur < 1.3:
        return
    rng = np.random.default_rng(seed)
    a, v, w, r = rng.uniform(0, 2 * pi, n), rng.uniform(1.2, 4.2, n) * kuat, rng.uniform(4.5, 10., n) * kuat, rng.uniform(.05, .13, n)
    for j in range(n):
        q = V(cos(a[j]) * v[j] * umur, w[j] * umur - 11 * umur * umur, sin(a[j]) * v[j] * umur)
        if q[1] > -.2:
            m.ball(p + q, V(1, 1.5, 1) * r[j] * (1 - .5 * umur), 231, n=8, m=6)
    u = umur / .8
    if u < 1:
        m.shape(p + up * .03, [1.2 + 2.4 * u, 1.35 + 2.4 * u, 1.5 + 2.4 * u], [0, .3 * (1 - u), 0], 231, n=33)


def tebar(m, templ, p, umur, n, kuat=1., seed=0, g=9., s=1., seret=0., lantai=None):
    """Koin, bulu, atau surat terlontar lalu jatuh."""
    if umur <= 0:
        return
    rng = np.random.default_rng(seed)
    tt = (1 - np.exp(-seret * umur)) / seret if seret else umur
    for j in range(n):
        a, v, w = rng.uniform(0, 2 * pi), rng.uniform(.5, 3.) * kuat, rng.uniform(3., 8.) * kuat
        q = p + V(cos(a) * v * tt, w * tt - .5 * g * umur * umur * (1 if not seret else .35), sin(a) * v * tt)
        if lantai is not None and q[1] < lantai:
            continue
        cetak(m, templ, q, rot(a + umur * 5) @ tilt(umur * rng.uniform(4, 9) + j), s * rng.uniform(.7, 1.2))


@templat
def bulu_t(m):
    m.ball(V(0, 0, 0), (.045, .015, .13), 242, n=9, m=5)


def debu(m, p, umur, r=1.6, n=14, seed=0):
    u = umur / .7
    if not 0 < u < 1:
        return
    rng = np.random.default_rng(seed)
    for j in range(n):
        a = j * 2 * pi / n + rng.uniform(-.2, .2)
        d = r * (.5 + .9 * u ** .5)
        z = (.34 * (1 - u) + .02) * rng.uniform(.7, 1.3)
        m.ball(p + V(d * cos(a), .15 + .5 * u * rng.uniform(.4, 1.), d * sin(a) * .8), z, 159, n=9, m=7)


# ------------------------------------------------------------------ aula
def aula(m):
    for x0, x1, z0, z1 in ((-14, -4.8, -13, 24), (4.8, 14, -13, 24), (-4.8, 4.8, -13, .6), (-4.8, 4.8, 9.0, 24)):
        m.box(V((x0 + x1) / 2, -.1, (z0 + z1) / 2), (x1 - x0, .2, z1 - z0), LANTAI)
    # kolam
    for x, z, w, d in ((0, .6, 9.6, .5), (0, 9.0, 9.6, .5)):
        rbox(m, V(x, .16, z), (w + .5, .5, d), EMAS, r=.1)
        m.box(V(0, -1.6, z), (9.6, 3.2, .3), TEGEL)
    for x in (-4.8, 4.8):
        rbox(m, V(x, .16, 4.8), (.5, .5, 8.8), EMAS, r=.1)
        m.box(V(x, -1.6, 4.8), (.3, 3.2, 8.4), TEGEL)
    m.box(V(0, -.55, 4.8), (9.4, .1, 8.2), AIR)
    for x, z, a in ((-3.7, 1.6, 0), (3.6, 7.9, 1), (-3.8, 7.6, 2), (3.8, 2.2, 3)):      # teratai
        m.shape(V(x, -.49, z), [.55, .5, .01], [0, .05, .05], DAUN, n=17)
        for j in range(6):
            m.ball(V(x + .16 * cos(j), -.3, z + .16 * sin(j)), (.08, .2, .08), 234 if a % 2 else 244, R=roll(.5 * cos(j)) @ tilt(.5 * sin(j)), n=9, m=7)
    # panggung peti dan singgasana
    rbox(m, V(0, .3, -3.25), (15.0, .6, 4.9), KARPET, r=.08)
    rbox(m, V(0, .5, -.82), (15.1, .22, .2), EMAS, r=.06)
    rbox(m, V(0, .15, -.45), (6.4, .3, .9), KARPET, r=.06)
    rbox(m, V(0, .75, -9.2), (9.0, 1.5, 6.6), KARPET, r=.08)
    rbox(m, V(0, 1.42, -5.95), (9.1, .2, .2), EMAS, r=.06)
    rbox(m, V(0, 2.1, -9.6), (2.5, 1.2, 1.7), MERAH, r=.12)
    rbox(m, V(0, 4.2, -10.5), (2.9, 5.0, .5), EMAS, r=.2)
    rbox(m, V(0, 4.1, -10.2), (2.2, 4.0, .2), MERAH, r=.1)
    for d in (-1, 1):
        rbox(m, V(1.45 * d, 2.9, -9.5), (.42, .35, 1.9), EMAS, r=.12)
        m.ball(V(1.45 * d, 6.9, -10.5), .38, EMAS)
    m.ball(V(0, 7.0, -10.4), (.6, .5, .3), EMAS)
    # dinding, jendela lengkung, pilar, tirai
    m.box(V(0, 7, -13), (28, 14.4, .5), DINDING)
    for d in (-1, 1):
        m.box(V(12.6 * d, 7, 3.5), (.5, 14.4, 34), DINDING)
        for z in (-10., 0., 10., 20.):
            m.rod(V(11.6 * d, 0, z), V(11.6 * d, 13.6, z), .62, KREM, n=17)
            for y in (.35, 13.2):
                rbox(m, V(11.6 * d, y, z), (1.7, .7, 1.7), EMAS, r=.12)
        for z in (-5., 5., 15.):
            A = rot(-pi / 2 * d)
            m.box(V(12.32 * d, 8.0, z), (3.6, 5.4, .1), KACAW, R=A)
            m.shape(V(12.32 * d, 10.6, z), [1.8, 1.8, .01], [0, .1, .1], KACAW, R=A @ tilt(pi / 2), n=33)
            for y in (5.2, 8.):
                rbox(m, V(12.2 * d, y, z), (4.0, .28, .3), EMAS, R=A, r=.06)
            for q in (-1.9, 0, 1.9):
                m.box(V(12.22 * d, 8.0, z + q), (.16, 5.6, .24), EMAS, R=A)
            # panji dan obor
            for q in (-2.9,):
                m.box(V(12.2 * d, 8.6, z + q), (1.5, 5.6, .08), KAINM, R=A)
                m.ball(V(12.1 * d, 9.2, z + q), (.06, .5, .5), EMAS)
                m.rod(V(12.1 * d, 11.5, z + q - .95), V(12.1 * d, 11.5, z + q + .95), .08, EMAS, n=8)
    for x, y, z in OBOR:
        s = np.sign(x)
        m.rod(V(x + s * .9, y - 1.1, z), V(x, y - .3, z), .09, BESI, n=8)
        m.shape(V(x, y - .5, z), [.12, .3, .36], [0, .3, .5], BESI, n=13)
    for d in (-1, 1):                                            # tirai besar di belakang singgasana
        for j in range(6):
            x = d * (3.2 + .72 * j)
            m.rod(V(x, 0, -12.4), V(x - d * .2, 13, -12.4), .48, KAINM, n=13)
        rbox(m, V(5.2 * d, 4.6, -12.0), (4.6, .35, .5), EMAS, r=.1)
        # pilar panggung, harta, tanaman
        m.rod(V(8.4 * d, 0, -7.4), V(8.4 * d, 14, -7.4), .75, KREM, n=21)
        rbox(m, V(8.4 * d, .5, -7.4), (2.1, 1.0, 2.1), EMAS, r=.12)
        rbox(m, V(8.4 * d, 11.8, -7.4), (2.1, .8, 2.1), EMAS, r=.12)
        for j in range(3):
            y = 3.2 + 3 * j
            m.shape(V(8.4 * d, y, -7.4), [.8, .84, .8], [0, .1, .2], EMAS, n=21)
        m.shape(V(9.6 * d, 0, -4.4), [.5, .8, .95, .7, .5, .62], [0, .3, 1., 1.7, 2.1, 2.3], 233, n=23)
        for j in range(9):
            a = j * 2.4
            q = V(9.6 * d + .8 * cos(a), 3.6 + .5 * sin(j * 1.7), -4.4 + .8 * sin(a))
            m.rod(V(9.6 * d, 2.1, -4.4), q, .04, DAUN, n=5)
            m.ball(q, (.5, .12, .24), DAUN, j / 9, R=rot(-a) @ roll(.4), n=11, m=7)
        for j, (x, z) in enumerate(((10.2, 11.6), (10., 7.), (10.3, 17.))):     # meja hidangan
            rbox(m, V(d * x, .95, z), (1.8, .16, 2.6), KAINM, r=.05)
            rbox(m, V(d * x, .45, z), (1.6, .9, 2.4), KAINM, r=.05)
            for q in range(4):
                m.ball(V(d * x + .3 * cos(q * 2), 1.2, z - .8 + .5 * q), .2, 230 + q, n=11, m=7)
    # balok emas tempat tali, rangka kubah terbuka
    for z in (-9., GZ, 17.):
        rbox(m, V(0, BALOK, z), (26, .5, .6), EMAS, r=.1)
    for x in (-7, 7):
        rbox(m, V(x, BALOK + .3, 4), (.5, .5, 34), EMAS, r=.1)
    m.box(V(0, .012, 14.6), (4.6, .03, 10.6), KARPET)
    for d in (-1, 1):
        m.box(V(d * 2.36, .02, 14.6), (.14, .04, 10.6), EMAS)
        m.box(V(d * 9., 4.5, 24), (10, 9, .5), DINDING)
        m.rod(V(3.6 * d, 0, 24), V(3.6 * d, 9, 24), .5, KREM, n=15)
    rbox(m, V(0, 9.2, 24), (28, .7, .9), EMAS, r=.1)
    # taman dan kota di luar gerbang
    m.box(V(0, -.2, 80), (220, .2, 111), 162)
    rng = np.random.default_rng(5)
    for j in range(18):
        x = -70 + j * 8.2
        h = rng.uniform(8, 20)
        m.rod(V(x, 0, 70 + rng.uniform(0, 20)), V(x, h, 80), 3, 168, rng.uniform(), n=13)


# ------------------------------------------------------------------ gudang seratus peti
def tempat(r, c):
    return SC + V((c - 4.5) * 2.95, .9 * r, -2.75 * r)


def gudang(m):
    m.box(SC + V(0, -.1, 9), (46, .2, 22), UBIN)
    for r in range(1, 10):
        p = SC + V(0, .45 * r - .02, -2.75 * r)
        m.box(p + V(0, 0, 0), (30.4, .9 * r, 2.75), KAYU, .3)
        m.box(p + V(0, .45 * r - .08, 1.36), (30.4, .16, .1), EMAS)
    m.box(SC + V(0, 11, -27.2), (50, 26, .5), BATA)
    for d in (-1, 1):
        m.box(SC + V(19 * d, 11, -4), (.5, 26, 48), BATA)
        for z in (-20., -10., 0., 10.):
            m.rod(SC + V(17.4 * d, 0, z), SC + V(17.4 * d, 20, z), .7, KAYU, n=13)
            rbox(m, SC + V(17.4 * d, .6, z), (2, 1.2, 2), BESI, r=.1)
    for x, z in LENTERA:
        p = SC + V(x, 11.5 + .28 * max(0, -z), z)
        m.rod(p + up * .5, p + up * 14, .05, BESI, n=5)
        m.shape(p, [.4, .85, .95, .85, .3, .05], [-.7, -.5, 0, .5, .75, .95], 196, n=15)
        for y in (-.62, .6):
            m.shape(p, [.88, .92, .88], [y - .08, y, y + .08], BESI, n=15)
    for j in range(9):                                           # tumpukan karung di tepi
        for d in (-1, 1):
            m.ball(SC + V(d * (14.6 + .5 * (j % 3)), .45 + .7 * (j // 3), 3 + 1.4 * (j % 3)), (.85, .48, .7), 165, n=15, m=9)


LENTERA = [(-9., 3.), (9., 3.), (0., -9.), (-11., -15.), (11., -15.)]


def world(m):
    aula(m)
    gudang(m)


def shader(mood):
    here = Path(__file__).parent
    g = (here / 'peti.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')
    w = ''.join('    float %s = %s;\n' % (n, '+'.join('kotak(%.3f,%.3f,%.3f)' % x for x in v) or '0.') for n, v in zip('smp', mood))
    import drama
    return g.replace('@WAKTU@', w.rstrip()).replace('@DRAMA@', drama.glsl())
