"""Jebakan Wijaya: tokoh, kostum, dan semua aksi. Fungsi murni terhadap detik narasi."""
from math import pi, sin, cos, exp, atan2

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec, pose
from engine.core import V, rot, roll, tilt, up, ease, eye3, align

import dunia as G
from dunia import (H as HT, L as LT, I as IT, B as BT, K as KT, D as DT, ZT, GERBANG, BALIK, prajurit, kuda_t, kapal, laut, layar, tinggi_ombak, cetak, pindah, dua_sisi,
                   plang, panji, gerbang_t, candi_t, pendopo_t, pakis_t, BK)
from bahan import rbox, fit, KREM, HITAM, KROM, KAYU, MERAH, BESI, EMAS, TULIS
from busana import shell, ring, collar, belt, body, front

LENGTH = 65.6
KULIT = '#fffefa'


def orang(n, gaya, baju, rambut='#1a1423', ex='neutral'):
    return CharacterSpec(n, gaya, KULIT, baju, baju, hair=rambut, cheek='#ffb1ad', expression=ex)


WIJAYA = orang('Wijaya', 'plain', '#087f61')
BI = orang('Bi', 'plain', '#d92b23')
MIS = orang('Mis', 'plain', '#2657c2')
XING = orang('Xing', 'plain', '#338042')
KHAN = orang('Khan', 'plain', '#f0b03a')
JAYA = orang('Jaya', 'plain', '#572180')
AYU = orang('Ayu', 'plain', '#e23a7c')
SARI = orang('Sari', 'plain', '#7a3ad0')
SORA = orang('Sora', 'plain', '#9e2126')
NAMBI = orang('Nambi', 'plain', '#9e2126')
MO1 = orang('Mo1', 'plain', '#8a94ad')
MO2 = orang('Mo2', 'plain', '#8a94ad')
MO3 = orang('Mo3', 'plain', '#8a94ad')
CAST = (WIJAYA, BI, MIS, XING, KHAN, JAYA, AYU, SARI, SORA, NAMBI, MO1, MO2, MO3)
UKURAN = dict(Wijaya=1.1, Bi=1.2, Mis=1.04, Xing=1.1, Khan=1., Jaya=1.15, Ayu=.98, Sari=.98, Sora=1.06, Nambi=1., Mo1=1.05, Mo2=1.0, Mo3=1.08)
GERAK_LAUT = dict()


def bump(t, a, b):
    return sin(pi * min(1., max(0., (t - a) / (b - a))))


def yaw_to(a, b):
    d = np.asarray(b, float) - np.asarray(a, float)
    return atan2(d[0], d[-1])


def hentak(t, t0, kuat=1., f=26., r=7.):
    d = t - t0
    return kuat * exp(-r * d) * sin(f * d) if d > 0 else 0.


def mendarat(t, t0, tinggi=9., jatuh=.32):
    """Tinggi benda yang jatuh, menyentuh lantai tepat di t0, lalu memantul kecil."""
    if t < t0:
        u = max(0., 1 - (t0 - t) / jatuh)
        return tinggi * (1 - u * u)
    d = t - t0
    return .38 * abs(sin(d * 12)) * exp(-6 * d)


def planted(o, yaw, pid, wide=.24):
    A = rot(yaw)
    return [(o + A @ V(-wide, 0, .04), pid, A), (o + A @ V(wide, 0, -.04), None if pid is None else pid + 1, A)]


class Route:
    def __init__(self, keys, y=0.):
        ks = np.array(keys, float)
        self.t0, self.t1 = ks[0, 0], ks[-1, 0]
        self.f = PchipInterpolator(ks[:, 0], np.column_stack([ks[:, 1], ks[:, 0] * 0 + y, ks[:, 2]]), axis=0)
        self.ts = np.linspace(self.t0, self.t1, 400)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.f(self.ts), axis=0), axis=1))]

    def pos(self, t):
        return self.f(min(max(t, self.t0), self.t1))

    def heading(self, t):
        t = min(max(t, self.t0 + .08), self.t1 - .08)
        d = self.f(t + .06) - self.f(t - .06)
        return atan2(d[0], d[2])

    def gait(self, t, stride=.95, idbase=0, contact=.6):
        def t_of(j):
            return float(np.interp((j + .5) * stride, self.s, self.ts))

        def at(j, d):
            return self.pos(t_of(j)) + rot(self.heading(t_of(j))) @ V(.17 * d, 0, 0)
        feet = steps(float(np.interp(t, self.ts, self.s)) / stride, at, heading=lambda j: self.heading(t_of(j)), contact=contact)
        return [(f[0], None if f[1] is None else f[1] + idbase, *f[2:]) for f in feet]


# ------------------------------------------------------------------ mahkota, helm, senjata
def tutup_kepala(m, hd, H, warna, t, tinggi=1., bulu=G.BULU):
    """Helm Mongol: kubah baja runcing, tepi bulu, penutup telinga, jambul ekor kuda."""
    m.shape(hd, [.54, .56, .52, .4, .2, .06, .03], [.12, .2, .42, .62, .76, .88, 1.1], KROM, R=H, n=33)
    for j in range(7):
        m.ball(hd + H @ V(.56 * sin(j * .9), .2, .56 * cos(j * .9)), .05, EMAS, n=8, m=6)
    for j in range(17):
        a = j * 2 * pi / 17
        m.ball(hd + H @ V(.55 * sin(a), .17, .55 * cos(a)), (.15, .13, .15), bulu, R=H, n=9, m=7)
    for s in (-1, 1):
        m.ball(hd + H @ V(.53 * s, -.12, -.06), (.09, .28, .2), bulu, R=H, n=11, m=9)
    q = hd + H @ V(0, 1.1, 0)
    m.ball(q, .08, EMAS, n=9, m=7)
    for j in range(5):
        r = q + H @ V(.05 * sin(t * 7 + j), .1 - .09 * j - .03 * j, -.13 - .03 * j)
        m.rod(q, r, .1 - .012 * j, warna, n=9)
        q = r


def topi_ming(m, hd, H, warna):
    """Topi laken pejabat bertepi bulu."""
    m.shape(hd, [.5, .52, .47, .3, .05], [.18, .3, .62, .92, 1.0], warna, R=H, n=33)
    m.shape(hd, [.55, .67, .66, .54], [.1, .16, .32, .36], G.BULU, R=H, n=33)
    m.ball(hd + H @ V(0, 1.02, 0), .1, MERAH, n=11, m=9)
    m.ball(hd + H @ V(0, .45, .47), (.11, .13, .06), EMAS, R=H, n=13, m=9)


def mahkota_jawa(m, hd, H, t, putri=False, k=EMAS, permata=205):
    """Jamang bersusun, sumping telinga, gelung supit urang; putri memakai kembang goyang."""
    m.shape(hd, [.5, .525, .48, .34, .1, .01], [.12, .2, .42, .57, .63, .635], HITAM, R=H, n=31)
    m.shape(hd, [.52, .565, .55, .5], [.13, .18, .34, .37], k, R=H, n=33)
    for j in range(-3, 4):
        a = j * .36
        h = (.5, .4, .3, .22)[abs(j)] * (1.1 if not putri else .85)
        p = hd + H @ V(.545 * sin(a), .32, .53 * cos(a))
        m.shape(p, [.13, .15, .01], [0, .1, h], k, R=H @ rot(a) @ tilt(.14), n=9, depth=.4)
        m.ball(p + H @ rot(a) @ V(0, .12, .06), .045 if j else .07, permata if j % 2 == 0 else 209, n=9, m=7)
    for s in (-1, 1):
        for i in range(4):
            m.ball(hd + H @ V(s * (.53 + .05 * i), .1 + .13 * i, -.08 - .06 * i), (.05, .12, .1), k, R=H @ roll(-.5 * s), n=9, m=7)
    if putri:
        m.ball(hd + H @ V(0, .55, -.3), (.32, .26, .26), HITAM, R=H, n=17, m=11)
        for j in range(7):
            a = -1.1 + .37 * j
            b = hd + H @ V(.25 * sin(a), .72, -.2)
            c = hd + H @ V(.66 * sin(a) + .03 * sin(t * 11 + j), .72 + .52 * cos(a * .8) + .03 * sin(t * 13 + j), -.2)
            m.rod(b, c, .016, k, n=5)
            for i in range(5):
                m.ball(c + H @ V(.06 * cos(i * 1.257), .06 * sin(i * 1.257), 0), .04, (k, 205)[j % 2], n=7, m=5)
        for j in range(7):                                       # untaian melati
            m.ball(hd + H @ V(.5, .05 - .11 * j + .0, -.02 + .03 * sin(t * 5 + j)), .05, 133, n=7, m=5)
    else:
        for i in range(9):                                       # gelung melengkung ke atas belakang
            a = .4 + i * .42
            m.ball(hd + H @ V(0, .42 + .34 * sin(a) * .95, -.42 - .3 * cos(a) * .6 - .1), (.2 - .008 * i, .17, .17), HITAM if i % 3 else k, R=H, n=11, m=9)


def ikat(m, hd, H, k=G.KAINJ):
    m.shape(hd, [.51, .535, .5, .36, .12, .01], [.08, .2, .42, .56, .62, .63], k, R=H, n=31)
    m.shape(hd, [.53, .56, .53], [.14, .2, .27], EMAS, R=H, n=31)
    m.shape(hd + H @ V(0, .3, .5), [.16, .12, .01], [0, .12, .36], k, R=H @ tilt(.15), n=5, depth=.4)
    for s in (-1, 1):
        m.ball(hd + H @ V(.17 * s, .28, -.55), (.19, .09, .07), MERAH, R=H @ roll(.55 * s), n=9, m=7)


def kumis(m, hd, H, k=HITAM, panjang=1., janggut=0., putih=False):
    k = 242 if putih else k
    for s in (-1, 1):
        q = hd + H @ V(.05 * s, -.15, .47)
        for i in range(1, 6):
            u = i / 5
            r = hd + H @ V(s * (.05 + .3 * u * panjang), -.15 - .05 * sin(u * 3) - .26 * u * u * panjang, .47 - .1 * u * u)
            m.rod(q, r, .042 * (1.15 - .8 * u), k, n=6)
            q = r
    if janggut:
        m.shape(hd + H @ V(0, -.33, .37), [.01, .13, .2, .14], [-.62 * janggut, -.25 * janggut, -.05, .1], k, R=H @ tilt(-.1), n=13, depth=.7)


def pedang(m, p, d, L=1.7):
    """Pedang lengkung; p = genggaman, d = arah bilah."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    A = align(d)
    q = p - d * .16
    m.rod(q - d * .12, p + d * .14, .055, MERAH, n=8)
    m.ball(p + d * .16, (.16, .16, .16) * V(1, 1, 1) * .9, EMAS, R=A, n=11, m=7)
    s = V(0, 0, 1.) if abs(d[2]) < .9 else V(1., 0, 0)
    s = s - d * (s @ d)
    s /= np.linalg.norm(s)
    n = np.cross(d, s)
    g = []
    for u in np.linspace(0, 1, 9):
        c = p + d * (.2 + L * u) + s * .26 * u * u
        w = .11 * (1 - u ** 5) + .004
        g.append([c - s * w, c + n * .028 * (1 - u), c + s * w * 1.1, c - n * .028 * (1 - u), c - s * w])
    m.add(np.array(g), KROM)


def keris(m, p, d, s=1.):
    d = np.asarray(d, float) / np.linalg.norm(d)
    x = np.cross(d, V(0, 0, 1.) if abs(d[2]) < .9 else V(1., 0, 0))
    x /= np.linalg.norm(x)
    n = np.cross(d, x)
    m.rod(p - d * .22 * s, p + d * .12 * s, .06 * s, KAYU, n=8)
    m.ball(p - d * .26 * s + x * .05, .09 * s, KAYU, n=9, m=7)
    m.ball(p + d * .16 * s, .14 * s, EMAS, R=align(d), n=11, m=7)
    g = []
    for u in np.linspace(0, 1, 27):
        c = p + d * (.2 + 1.15 * u) * s + x * .075 * sin(u * 17) * s * (1 - .5 * u)
        w = (.12 * (1 - u) + .015) * s * (1 - u ** 9)
        g.append([c - x * w, c + n * .03 * s, c + x * w, c - n * .03 * s, c - x * w])
    m.add(np.array(g), KROM)


def tombak(m, p, d=up, L=1.9, k=230):
    d = np.asarray(d, float) / np.linalg.norm(d)
    m.rod(p - d * 1.5, p + d * L, .045, KAYU, n=8)
    m.shape(p + d * L, [.05, .17, .01], [0, .18, .7], KROM, R=align(d), n=9, depth=.4)
    m.ball(p + d * (L - .08), (.14, .14, .14), k, n=9, m=7)


def sampur(m, hip, B, t, k, seed=0., x=.3, L=1.1):
    """Ujung selendang berayun dari pinggang."""
    g = []
    for u in np.linspace(0, 1, 7):
        c = hip + B @ V(x + .06 * sin(u * 4 + t * 5 + seed) * u, .3 - L * u, .36 + .1 * u + .08 * u * sin(t * 4.3 + seed + u * 3))
        g.append([c + B @ V(d * (.1 + .05 * u), 0, 0) for d in (-1, 0, 1)])
    dua_sisi(m, np.array(g), k)


def jubah(m, hip, B, t, k, dalam, kibar=1., L=2.0):
    g = []
    for u in np.linspace(0, 1, 9):
        g.append([hip + B @ V(x * (.4 + .5 * u), 1.0 - L * u * (1 - .28 * kibar), -.33 - (.35 + 1.05 * kibar) * u ** 1.3 + .16 * u * sin(4 * x + t * 6 - u * 4) * (.4 + kibar) - .1 * (1 - x * x) * u) for x in np.linspace(-1, 1, 11)])
    dua_sisi(m, np.array(g), k, 0., dalam)


def kakikain(m, hip, B, k, L=.66, r=.5):
    m.shape(hip, [r, r * .97, r * .88, .4], [-L, -L * .5, .02, .34], k, R=B, depth=.93)


def tokoh(m, t, spec, o, yaw=0., tangan=None, feet=None, pid=0, wide=.24, naik=0., keringat_=0, sc=None, kaki=None, bayang=True, alat=None, kibar=.35, **kw):
    """Tokoh lengkap. tangan = dua titik di ruang tokoh sebelum skala; alat = (jenis kiri, jenis kanan) berupa (nama, arah)."""
    o = np.asarray(o, float)
    A = rot(yaw)
    i = CAST.index(spec)
    n = spec.name
    sc = UKURAN[n] if sc is None else sc
    w = t * 1.9 + i * 1.3
    biasa = [(d * (.52 + .03 * sin(w)), 1.5 + .05 * sin(w * 1.3 + d), .2 + .06 * sin(w + d)) for d in (-1, 1)]
    if tangan is None:
        tangan = (None, None)
    hands = [o + A @ V(*(b if h is None else h)) + up * naik / sc for h, b in zip(tangan, biasa)]
    if feet is None:
        feet = planted(o, yaw if kaki is None else kaki, None if pid is None else 1000 * (i + 1) + pid, wide)
        if naik > .01:
            feet = [(f[0] + up * naik / sc, None, A) for f in feet]
    else:
        feet = [(o + (f[0] - o) / sc, *f[1:]) for f in feet]
    if bayang:
        m.shade(o, .5 * sc / (1 + naik), .32 * sc / (1 + naik), .8 / (1 + naik))
    n0, c0, s0 = len(m.v), len(m.contacts), len(m.soles)
    kw['bob'] = kw.get('bob', 0.) + naik / sc
    kw.setdefault('lean', .02 * sin(w * .9))
    kw.setdefault('nod', .04 * sin(w * 1.4))
    hd, H = pose(m, t, spec, o, yaw=yaw, feet=feet, hands=hands, **kw)
    B = A @ roll(kw.get('bank', 0.)) @ tilt(kw['lean'])
    hip = hd - B @ V(0, 1.49, .082)
    if n in ('Wijaya', 'Jaya'):
        w_, k_ = (G.ZAMRUD, MERAH) if n == 'Wijaya' else (G.UNGU, G.UNGU)
        shell(m, hip, B, w_, .24, 1.02, 1.09, n=9)
        kakikain(m, hip, B, G.BATIK, .72, .5)
        m.shape(hip, [.41, .47, .45, .41], [.12, .2, .32, .4], k_, R=B, depth=.93)
        ring(m, hip, B, EMAS, .22, .29, 1.22)
        rbox(m, hip + B @ V(0, .26, front(.26, 1.25, .92) + .02), (.24, .2, .08), EMAS, R=B, r=.04)
        m.ball(hip + B @ V(0, .26, front(.26, 1.25, .92) + .07), .06, 205 if n == 'Wijaya' else 209, n=9, m=7)
        for x, sd in ((-.17, 0.), (.17, 1.7)):
            sampur(m, hip, B, t, k_ if n == 'Wijaya' else MERAH, sd, x, 1.0)
        for h, r in ((.98, .36), (.9, .41), (.82, .43)):          # kalung susun
            m.shape(hip, [r, r + .02, r], [h - .04, h, h + .03], EMAS, R=B, n=29, depth=.88)
        m.shape(hip + B @ V(0, .74, .33), [.01, .17, .2, .16, .01], [0, 0, .03, .06, .06], EMAS, R=B @ tilt(pi / 2), n=21)
        m.ball(hip + B @ V(0, .74, .4), .08, 205 if n == 'Wijaya' else 209, n=11, m=9)
        for s in (-1, 1):                                        # bahu emas
            m.ball(hip + B @ V(.36 * s, .93, 0), (.18, .11, .19), EMAS, R=B @ roll(-.3 * s), n=13, m=9)
        jubah(m, hip, B, t, MERAH if n == 'Wijaya' else HITAM, G.KAINJ if n == 'Wijaya' else G.UNGU, kibar)
        mahkota_jawa(m, hd, H, t, permata=205 if n == 'Wijaya' else 209)
        if n == 'Jaya':
            kumis(m, hd, H, panjang=1.15, janggut=.8)
            for s in (-1, 1):
                q = hd + H @ V(.34 * s, .55, .1)
                for j in range(5):
                    r = q + H @ V(s * (.16 - .05 * j), .13 + .02 * j, 0)
                    m.rod(q, r, .1 - .018 * j, EMAS, n=8)
                    q = r
        else:
            keris(m, hip + B @ V(.3, .78, -.44), B @ V(-.55, -.8, .05), .8) if alat is None or 'keris' not in str(alat) else None
    elif n in ('Ayu', 'Sari'):
        a_ = 114 if n == 'Ayu' else G.UNGU
        shell(m, hip, B, 244 if n == 'Ayu' else 231, .3, .84, 1.09, n=8)
        shell(m, hip, B, KREM, .84, 1.02, 1.03, n=4)
        kakikain(m, hip, B, G.BATIK, 1.0, .58)
        m.shape(hip, [.42, .47, .43], [.2, .28, .4], EMAS, R=B, depth=.93)
        for x, sd in ((-.2, 0.), (.2, 1.4)):
            sampur(m, hip, B, t, a_, sd, x, 1.15)
        m.shape(hip, [.36, .41, .36], [.86, .92, .98], EMAS, R=B, n=29, depth=.88)
        mahkota_jawa(m, hd, H, t, putri=True, permata=205 if n == 'Ayu' else 206)
    elif n in ('Sora', 'Nambi'):
        shell(m, hip, B, G.KAINJ, .3, 1.02, 1.09, n=9)
        kakikain(m, hip, B, G.BATIK, .55, .48)
        belt(m, hip, B, EMAS, MERAH)
        m.rod(hip + B @ V(-.36, .95, .16), hip + B @ V(.36, .3, .3), .06, EMAS, n=8)
        ikat(m, hd, H)
        sampur(m, hip, B, t, MERAH, i, .1, .8)
        if n == 'Sora':
            kumis(m, hd, H, panjang=.8)
    elif n == 'Khan':
        shell(m, hip, B, 158, .0, 1.02, 1.14, n=9)
        kakikain(m, hip, B, G.MANTELM, 1.0, .62)
        for h, r in ((1.0, .46), (.92, .52)):
            for j in range(15):
                a = j * 2 * pi / 15
                m.ball(hip + B @ V(r * sin(a), h, r * .85 * cos(a)), (.13, .11, .13), 133, n=9, m=7)
        belt(m, hip, B, EMAS, MERAH)
        m.shape(hd, [.52, .54, .5, .3, .02], [.2, .4, .72, .9, .95], G.MANTELM, R=H, n=31)
        for j in range(17):
            a = j * 2 * pi / 17
            m.ball(hd + H @ V(.57 * sin(a), .22, .57 * cos(a)), (.17, .17, .17), 133, n=9, m=7)
        m.ball(hd + H @ V(0, 1.0, 0), .12, 205, n=11, m=9)
        kumis(m, hd, H, panjang=1.3, janggut=1.2, putih=True)
        jubah(m, hip, B, t, MERAH, 158, kibar)
    else:                                                        # Mongol
        mantel = {'Bi': G.MANTELM, 'Mis': G.MANTELB, 'Xing': G.MANTELH}.get(n, G.MANTELM if n != 'Mo2' else G.MANTELB)
        shell(m, hip, B, G.ZIRAH, .28, 1.02, 1.1, n=9)
        kakikain(m, hip, B, mantel, .6, .63)
        for s in (-1, 1):
            m.ball(hip + B @ V(.37 * s, .9, 0), (.2, .15, .22), G.ZIRAH if n[0] == 'M' and n != 'Mis' else EMAS, R=B @ roll(-.35 * s), n=13, m=9)
        for j in range(11):
            a = j * 2 * pi / 11
            m.ball(hip + B @ V(.35 * sin(a), 1.02, .31 * cos(a)), (.12, .09, .12), G.BULU, n=8, m=6)
        belt(m, hip, B, EMAS, MERAH)
        if n in ('Bi', 'Mis', 'Xing'):
            m.shape(hip + B @ V(0, .68, .3), [.01, .2, .23, .18, .01], [0, 0, .04, .08, .08], EMAS, R=B @ tilt(pi / 2), n=23)
            jubah(m, hip, B, t, mantel, MERAH, kibar * .7, 1.7)
        if n == 'Mis':
            topi_ming(m, hd, H, G.MANTELB)
        else:
            tutup_kepala(m, hd, H, {'Xing': 233, 'Mo2': 231}.get(n, 230), t)
        if n == 'Bi':
            kumis(m, hd, H, panjang=1.1, janggut=.9)
        elif n in ('Mis', 'Mo3'):
            kumis(m, hd, H, panjang=.75)
        elif n == 'Xing':
            kumis(m, hd, H, panjang=1.25)
    if alat:
        for h, x in zip(hands, alat):
            if x:
                nm, d = x[0], A @ V(*x[1])
                q = h + unit_(d) * .02
                if nm == 'pedang':
                    pedang(m, q, d)
                elif nm == 'keris':
                    keris(m, q, d, 1.05)
                elif nm == 'tombak':
                    tombak(m, q, d)
                elif nm == 'putih':
                    bendera_putih(m, q, d, t)
    if keringat_:
        keringat(m, t, hd, H, keringat_)
    if sc != 1.:
        for a in m.v[n0:]:
            a[:, :3] = o + (a[:, :3] - o) * sc
        m.contacts[c0:] = [(*c[:3], *(o + (np.asarray(q) - o) * sc for q in c[3:])) for c in m.contacts[c0:]]
        m.soles[s0:] = [tuple(o + (np.asarray(q) - o) * sc for q in c) for c in m.soles[s0:]]
        hd = o + (hd - o) * sc
    return hd, H


def unit_(d):
    return d / np.linalg.norm(d)


def bendera_putih(m, p, d, t):
    d = unit_(d)
    m.rod(p - d * .5, p + d * 2.2, .04, KAYU, n=7)
    q = p + d * 2.15
    g = np.array([[q + V(1.15 * u, -.95 * v + .07 * sin(u * 6 - t * 8), .2 * u * sin(u * 5 - t * 7)) for u in np.linspace(0, 1, 8)] for v in np.linspace(0, 1, 4)])
    dua_sisi(m, g, 133)


def keringat(m, t, hd, H, n=3):
    for j in range(n):
        u = (t * 1.5 + j / n) % 1
        d = -1 if j % 2 else 1
        p = hd + H @ V(d * (.5 + .26 * u), .3 + .1 * j + .25 * u - .75 * u * u, .2)
        m.ball(p, V(.06, .09, .06) * (1 - .5 * u), 231, n=9, m=7)


def ledak(m, p, umur, r=4., n=26, seed=0):
    """Bola api, asap, dan puing."""
    if not 0 < umur < 1.8:
        return
    rng = np.random.default_rng(seed)
    n = int(2.2 * n)
    for j in range(n):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        d[1] = abs(d[1])
        q = p + d * r * (1 - exp(-4.5 * umur)) * rng.uniform(.4, 1.) + up * 1.6 * umur
        s = r * .19 * rng.uniform(.6, 1.2) * min(1., umur * 9)
        if j % 3:
            z = s * max(0., 1 - umur / .62)
            if z > .01:
                m.ball(q, z, 128 if j % 2 else 129, n=15, m=10)
        else:
            z = s * 1.2 * max(0., 1 - umur / 1.7)
            m.ball(q + up * .8, z, 159 if j % 2 else 253, n=16, m=11)
    for j in range(18):
        a, v, w = rng.uniform(0, 2 * pi), rng.uniform(4, 13), rng.uniform(5, 13)
        q = p + V(cos(a) * v * umur, w * umur - 9 * umur * umur, sin(a) * v * umur)
        if q[1] > -.5:
            m.box(q, V(.5, .3, .9) * rng.uniform(.5, 1.6), KAYU if j % 2 else G.BENTENG, 0, rot(umur * 7 + j) @ tilt(umur * 9))


def api(m, t, p, s=1., seed=0):
    for j in range(6):
        u = (t * 1.7 + j / 6 + seed * .37) % 1
        c = np.asarray(p, float) + V(.16 * sin(t * 9 + j * 2 + seed), 1.25 * u, .16 * cos(t * 8 + j + seed)) * s
        m.ball(c, V(.38, .5, .38) * s * (1 - .85 * u), 128 if j % 2 else 129, n=9, m=7)


def asap(m, t, p, s=1., n=9, seed=0):
    for j in range(n):
        u = (t * .22 + j / n + seed * .31) % 1
        c = np.asarray(p, float) + V(2.6 * u + .5 * sin(j * 3 + t), 8. * u, .4 * cos(j * 2 + t)) * s
        m.ball(c, s * (.4 + 1.5 * u) * min(1., (1 - u) * 4), 159 if j % 3 else 253, n=15, m=10)


RNG = np.random.default_rng(5)
DAUN = np.column_stack([RNG.uniform(-10, 10, 70), RNG.uniform(0, 9, 70), RNG.uniform(-10, 10, 70), RNG.uniform(.4, 1., 70), RNG.uniform(0, 6.28, 70)])


def partikel(m, t, o, k=(178, 195), r=.045, naik=1., s=1., n=70):
    """Bara, debu emas, atau daun melayang di sekitar titik o."""
    for j, (x, y, z, v, f) in enumerate(DAUN[:n]):
        p = np.asarray(o, float) + V(x * s + .5 * sin(t * v + f), (y + naik * t * v) % 9, z * s + .5 * cos(t * v * .8 + f))
        if np.linalg.norm(p - m.eye) < 4.5:                      # jangan melintas besar di depan lensa
            continue
        m.ball(p, V(1, 1.4, 1) * r * (.75 + .25 * sin(9 * t * v + f)), k[j % len(k)], n=6, m=4)


def hujan(m, t, n=110, miring=.35):
    rng = np.random.default_rng(3)
    P = rng.uniform(-1, 1, (n, 3)) * V(9, 8, 9)
    for j, p in enumerate(P):
        y = (p[1] - t * 26 + 8) % 16 - 8
        q = m.eye + V(p[0] + miring * y, y, p[2])
        if np.linalg.norm(q - m.eye) > 2.2:
            m.rod(q, q + V(miring, 1, 0) * .75, .011, 231, n=3)


def mata_gelap(m, t, daftar, buka=1.):
    """Pasang mata menyala di balik pohon."""
    for j, (x, y, z) in enumerate(daftar):
        k = 1. if (t * .7 + j * .37) % 1 > .07 else .12
        e = V(x, y, z)
        d = unit_(m.eye - e)
        r = unit_(np.cross(up, d))
        for s in (-1, 1):
            m.ball(e + r * .2 * s, V(.12, .17 * k * buka + .008, .06), 195, R=np.column_stack([r, np.cross(d, r), d]), n=11, m=7)
            m.ball(e + r * .2 * s + d * .06, V(.045, .09 * k * buka + .004, .03), HITAM, R=np.column_stack([r, np.cross(d, r), d]), n=8, m=5)


MATA = [(s * x, y, z) for s in (-1, 1) for x, y, z in ((5.6, 2.2, 1.0), (7.0, 3.6, -3.), (5.4, 1.4, -6), (8.8, 5.6, -8), (6.2, 2.6, -11), (9.8, 2.4, 2.4), (7.6, 6.8, -13), (5.6, 4.4, -17))]


# ------------------------------------------------------------------ hutan
LAJU = 1.7


def muka_hook(q):
    return 3.0 + LAJU * q


RUTE = {n: Route([(a, x, muka_hook(a) + dz) for a in np.linspace(-1.6, 4.2, 12)]) for n, x, dz in (('Mo1', -.05, 0.), ('Mo2', -1.6, -1.7), ('Mo3', 1.55, -1.5))}


def barisan(m, t, z0, arah=1, n=12, x=(-1.9, 0., 1.9), kubu='M', aksi='kosong', wajah=0, senjata=0, v=LAJU, jarak=2.0, lebar=.0):
    """Barisan panjang di jalan setapak; z0 = baris pertama."""
    for r in range(n):
        for j, xx in enumerate(x):
            z = z0 - arah * (r * jarak + .5 * ((j + r) % 2))
            f = (t * v * 8 / 2.4 + r * 3 + j * 5) % 8
            prajurit(m, V(G.jalur(z) + xx + .15 * sin(r * 3 + j), 0, z), 0. if arah > 0 else pi, 'MN'[(r + j) % 3 == 0] if kubu == 'M' else kubu, aksi, f, senjata, wajah)


def pengintai(m, t, daftar, senjata=1):
    for j, (x, y, z, yw) in enumerate(daftar):
        prajurit(m, V(x, y + .04 * sin(t * 3 + j), z), yw, 'W', 'intai', j, senjata, 2)


INTAI = [(-5.4, .1, -2, 1.2), (5.5, .1, -4.5, -1.1), (-5.6, .1, -9, 1.0), (5.7, .1, -11, -1.0), (-5.4, .1, 6.5, 1.8), (5.4, .1, 8.5, -1.9), (-5.7, .1, 12, 2.0), (5.7, .1, 13.5, -2.1)]


def s_hook(m, t):
    q = t if t < 32 else t - LENGTH
    z = muka_hook(q)
    lirik = .5 * sin(q * 2.6)
    for n, sp, ex in (('Mo1', MO1, 'neutral'), ('Mo2', MO2, 'neutral'), ('Mo3', MO3, 'determined')):
        r = RUTE[n]
        g = sin(q * LAJU * 2 * pi / 1.9 + CAST.index(sp))
        h = ((-.95, 1.95 + .05 * g, .42), (.95, 1.95 - .05 * g, .42)) if n == 'Mo1' else ((-.8, 1.7 + .05 * g, .35), (.8, 1.7 - .05 * g, .35))
        tokoh(m, q, sp, r.pos(q), 0., h, feet=r.gait(q, idbase=100 * CAST.index(sp)), expression=ex, turn=(lirik if n == 'Mo1' else .4 * sin(q * 2 + 1 + CAST.index(sp))), bob=.05 * abs(g), keringat_=2 if n == 'Mo1' else 0)
    barisan(m, q, z - 3.6, n=13)
    pengintai(m, q, INTAI)
    mata_gelap(m, q, MATA)
    partikel(m, q, V(0, 0, z), (195, 233), .035, .4)
    for z0, y0, dx in ((-2.6, 6.5, 0.),):   # pengintai Jawa di dahan melintang
        m.rod(V(-9, y0 - .5, z0), V(9, y0 + .1, z0 - .4), .3, KAYU, n=11)
        for j, x in enumerate((-2.35, -.85, .85, 2.3)):
            prajurit(m, V(x + dx, y0 - .02 + .03 * x + .03 * sin(q * 3 + j), z0 - .1), -.12 * x, 'W', 'intai', j, 1 + j % 2, 2, .74)
        mata_gelap(m, q, [(x + dx, y0 + 1.74 + .03 * x + .03 * sin(q * 3 + j), z0 + .66) for j, x in enumerate((-2.35, -.85, .85, 2.3))])


def kipas(m, c, R, k=205, r=.62):
    g = np.array([[c + R @ V(r * u * sin(a), r * u * cos(a), .05 * (j % 2)) for u in (.12, .55, 1.)] for j, a in enumerate(np.linspace(-1.25, 1.25, 15))])
    dua_sisi(m, g, k)
    for a in np.linspace(-1.25, 1.25, 8):
        m.rod(c, c + R @ V(r * 1.02 * sin(a), r * 1.02 * cos(a), .04), .014, EMAS, n=4)


def s_putri(m, t):
    """Kipas menutup mulut, keris di balik punggung."""
    u = ease(5.15, 5.6, t)
    for sp, x, s in ((AYU, -1.0, -1), (SARI, 1.0, 1)):
        o = V(x, 0, 17.0)
        k = sin(t * 26 + s) * .03 * (1 - u)
        hd, H = tokoh(m, t, sp, o, pi + .12 * s, ((-.34, 2.2 + k, .62), (.46, 1.25, -.72)), pid=1, turn=(-.75 if s > 0 else -.6) * u, bank=.05 * sin(t * 24) * (1 - u), nod=.06 * (1 - u),
                      alat=(None, ('keris', (.05, 1., -.12))), expression='surprised' if t < 5.3 else 'smile')
        kipas(m, hd + H @ V(-.12, -.62, .62), H, 205 if s < 0 else 206)
    if t < 5.1:
        mata_gelap(m, t, [(-3.6, 5.2, 23.4), (3.9, 6.4, 23.6), (-7.5, 3.4, 24.9)])
    partikel(m, t, V(0, 0, 18), (195, 178), .035, .4)


def s_mundur(m, t):
    q = 10 - 4.2 * (t - 6.5)
    barisan(m, -t * 2.4, 10 - 7 * (t - 6.5), n=16)
    pengintai(m, t, INTAI)
    partikel(m, -t * 6, m.eye + V(0, -5, -6), (195, 233), .05, 1.)


# ------------------------------------------------------------------ laut
RNGK = np.random.default_rng(17)
ARMADA = []
for _i in range(9):
    for _j in range(9):
        ARMADA.append((-64 + 16 * _j + RNGK.uniform(-4, 4) + 8 * (_i % 2), 20 - 21 * _i + RNGK.uniform(-4, 4), RNGK.uniform(-.12, .12), float(RNGK.uniform())))


def armada(m, t, v=2.4, kecuali=0., robek=0., kuat=1., arah=0.):
    for x, z, y, sd in ARMADA:
        zz = z + v * (t % 40) * .5
        if abs(x) < kecuali and zz > -26:
            continue
        kapal(m, t, LT + V(x, 0, zz), y + arah, 1., False, sd, robek, kuat)


def s_tahun(m, t):
    laut(m, t, LT)
    q, R = kapal(m, t, LT + V(0, 0, 1.6 * (t - 7.55)), .32, 1.15, 2, .1)
    fit(m, '1293', q + R @ V(.28, 6.9, 2.15) * 1.15, 4.0 * 1.15, 2.1 * 1.15, G.MANTELM, R)
    armada(m, t, kecuali=13)
    hujan(m, t)
    for j in range(4):
        prajurit(m, q + R @ V(-1.2 + .8 * j, 2.0, 5.0 - .4 * (j % 2)) * 1.15, 0, 'M', 'diam', j, 1, 0, 1., R)
    for s in (-1, 1):                                            # cipratan haluan
        for j in range(16):
            u = (t * 1.3 + j / 16) % 1
            p = q + R @ V(s * (1.2 + 3.2 * u), -.4 + 3.4 * u - 4.4 * u * u, 7.4 - 1.5 * u + .5 * sin(j * 5)) * 1.15
            m.ball(p, .3 * (1 - u) + .06, 133, n=7, m=5)


def raksasa(m, t, spec, p, s, yaw=0., **kw):
    n0, c0, s0 = len(m.v), len(m.contacts), len(m.soles)
    hd, H = tokoh(m, t, spec, V(0, 0, 0), 0., pid=None, bayang=False, sc=1., **kw)
    pindah(m, n0, np.asarray(p, float), rot(yaw), s)
    del m.contacts[c0:], m.soles[s0:]


def s_khan(m, t):
    laut(m, t, LT)
    armada(m, t, kecuali=5)
    u = ease(10.45, 10.75, t)
    raksasa(m, t, KHAN, LT + V(0, -15, -78), 15., tangan=((-.9, 1.5, .3), (.7 - .25 * u, 2.1 + .55 * u, .5 + .75 * u)), expression='determined', kibar=1., lean=.1 * u, nod=.12)
    hujan(m, t)


def s_armada(m, t):
    laut(m, t, LT)
    armada(m, t, v=5)
    raksasa(m, t, KHAN, LT + V(6, -15, -150), 17., tangan=((-.9, 1.5, .3), (.45, 2.65, 1.25)), expression='determined', kibar=1., lean=.1, nod=.12)
    hujan(m, t)


def poster(m, c, R, s=1.):
    """Selebaran buronan bergambar raja."""
    rbox(m, c, (1.9 * s, 2.5 * s, .05), KREM, R=R, r=.02)
    f = R @ V(0, 0, 1)
    fit(m, 'DICARI', c + R @ V(0, .98 * s, .04), 1.6 * s, .36 * s, MERAH, R)
    fit(m, 'RAJA JAWA', c + R @ V(0, -1.02 * s, .04), 1.6 * s, .3 * s, TULIS, R)
    h = c + R @ V(0, -.1 * s, .03)
    m.ball(h, V(.5, .5, .05) * s, 133, R=R, n=21, m=9)
    for j in range(5):
        m.shape(h + R @ V((-.36 + .18 * j) * s, .4 * s, .03), [.1 * s, .01], [0, (.3 + .1 * (j == 2)) * s], EMAS, R=R, n=5, depth=.3)
    for d in (-1, 1):
        m.ball(h + R @ V(.17 * d * s, .04 * s, .055), V(.05, .07, .02) * s, HITAM, R=R, n=9, m=5)
        m.rod(h + R @ V(.07 * d * s, .16 * s, .06), h + R @ V(.28 * d * s, .24 * s, .05), .022 * s, HITAM, n=4)
    m.rod(h + R @ V(-.13 * s, -.2 * s, .055), h + R @ V(.13 * s, -.2 * s, .055), .022 * s, HITAM, n=4)


def s_hukum(m, t):
    laut(m, t, LT, .5)
    armada(m, t, kecuali=9, kuat=.5)
    q, R = kapal(m, t, LT, 0., 1.15, 2, .1, 0., .5)
    n0, s0 = len(m.v), len(m.soles)
    b = bump(t, 14.5, 14.8)
    y = 2.35
    a = ease(13.45, 13.7, t)
    hd, H = tokoh(m, t, BI, V(0, y, 4.3), 0, ((-.75, 1.55, .95), (.75, 1.55, .95)), pid=None, expression='determined', nod=.05, bob=.05 * b)
    poster(m, V(.0, y + 1.95 + .18 * b, 5.7), roll(.05 * sin(t * 7)) @ tilt(-.08), .72 * a + .01)
    g = sin(t * 15)
    tokoh(m, t, MIS, V(-1.45, y, 3.1), .25, (None, (.75, 2.7 + .15 * g, .2)), pid=None, alat=(None, ('pedang', (.1, 1., .1))), expression='determined')
    tokoh(m, t, XING, V(1.5, y, 3.0), -.25, ((-.35, 2.15, .6), None), pid=None, expression='determined', nod=.1)
    for j in range(6):
        prajurit(m, V(-1.6 + .8 * (j % 5), y, 1.4 - 1.1 * (j // 3)), 0, 'M', 'angkat' if t > 14.45 else 'diam', t * 14 + j * 3, 1, 2)
    for a_ in m.v[n0:]:
        a_[:, :3] = a_[:, :3] @ R.T + q
        a_[:, 3:6] = a_[:, 3:6] @ R.T
    m.soles[s0:] = []
    hujan(m, t, 80)


# ------------------------------------------------------------------ istana
RP = {n: Route([(15.5, x * .55, 19.), (15.75, x * .7, 15.5), (16.75, x, 5.4 + dz), (17.0, x, 4.9 + dz)]) for n, x, dz in (('Bi', 0., 0.), ('Mis', -2.0, 1.4), ('Xing', 2.0, 1.2))}


def di_istana(rute, t):
    return IT + rute.pos(t)


def daun_pintu(m, a):
    for s in (-1, 1):
        e = IT + V(3.3 * s, 0, 14.8)
        A = rot(-s * a)
        for j in range(4):
            rbox(m, e + A @ V(-s * (.42 + .8 * j), 4.2, 0), (.8, 8.4, .28), KAYU, R=A, r=.05)
        for y in (1.2, 4.2, 7.2):
            rbox(m, e + A @ V(-s * 1.62, y, 0), (3.2, .35, .4), EMAS, R=A, r=.06)
        m.ball(e + A @ V(-s * 2.9, 4., -.3), .24, EMAS, n=13, m=9)


def obor_istana(m, t):
    for s in (-1, 1):
        for j, z in enumerate((-9., -2., 5., 12.)):
            api(m, t, IT + V(6.45 * s, 4.7, z), .62, j + s)


def s_pintu(m, t):
    obor_istana(m, t)
    d = t - 15.66
    daun_pintu(m, 0. if d < 0 else 1.62 + .22 * exp(-5 * d) * sin(22 * d) - 1.62 * exp(-16 * d))
    kaget = ease(16.62, 16.75, t)
    for sp, ex in ((BI, 'determined'), (MIS, 'determined'), (XING, 'determined')):
        r = RP[sp.name]
        f = [(IT + g[0], None if g[1] is None else g[1] + 5000, *g[2:]) for g in r.gait(t, 1.5, idbase=100 * CAST.index(sp))]
        w = sin(t * 13 + CAST.index(sp))
        tokoh(m, t, sp, di_istana(r, t), pi, ((-.6, 1.5 - .25 * w * (1 - kaget), .4), (.75, 2.5 + .1 * w - .5 * kaget, .35)), feet=f, alat=(None, ('pedang', (.1, 1., .25))), lean=.2 * (1 - kaget) - .06 * kaget,
              bob=.09 * abs(w) * (1 - kaget), expression=ex if kaget < .5 else 'surprised', kibar=.9 * (1 - kaget) + .2)
    for j in range(12):
        z = max(20 + 1.6 * (j // 3) - 9 * max(0., t - 15.8), 8.5 + 1.6 * (j // 3))
        prajurit(m, IT + V(-2.4 + 2.4 * (j % 3), 0, z), pi, 'MN'[j % 2], 'lari' if z > 9 + 1.6 * (j // 3) else 'diam', t * 14 + j * 3, 1, 2)
    if 0 < d < 1.2:
        for j in range(22):
            a = j * 2.4
            q = IT + V(3.4 * cos(a) * (.4 + d), 4 + 3.4 * sin(a) - 4.5 * d * d, 14 - 8 * d * (.4 + .6 * ((j * .618) % 1)))
            m.box(q, V(.3, .16, .5) * (.5 + (j % 4) * .3), KAYU, 0, rot(t * 7 + j) @ tilt(t * 9))
    partikel(m, t, IT + V(0, 0, 4), (195, 178), .035, .5)


def potret(m, c, R, s=1.):
    rbox(m, c, (1.7 * s, 2.0 * s, .14), EMAS, R=R, r=.05)
    rbox(m, c + R @ V(0, 0, .06), (1.4 * s, 1.7 * s, .06), 231, R=R, r=.03)
    h = c + R @ V(0, -.12 * s, .1)
    m.ball(h, V(.46, .46, .06) * s, 133, R=R, n=21, m=9)
    for j in range(5):
        m.shape(h + R @ V((-.32 + .16 * j) * s, .36 * s, .02), [.09 * s, .01], [0, (.26 + .08 * (j == 2)) * s], EMAS, R=R, n=5, depth=.3)
    for d in (-1, 1):
        m.rod(h + R @ V(.08 * d * s, .02 * s, .07), h + R @ V(.24 * d * s, .0, .06), .024 * s, HITAM, n=4)
    m.rod(h + R @ V(-.1 * s, -.18 * s, .07), h + R @ V(.1 * s, -.18 * s, .07), .02 * s, HITAM, n=4)
    for j in range(23):                                          # kalungan melati
        a = -.15 - (pi - .3) * j / 22
        m.ball(c + R @ V(.92 * s * cos(a), .55 * s + 1.45 * s * sin(a), .16), .1 * s, (133, 232)[j % 4 == 0], n=8, m=6)


def s_takhta(m, t):
    obor_istana(m, t)
    potret(m, IT + V(0, 3.35, -8.95), tilt(-.08), .92)
    cetak(m, G.ayam_t(0, True), IT + V(0, 4.32 + .04 * abs(sin(t * 4)), -8.95), rot(.7 * np.sign(sin((t - 17.4) * 4.6))), .95)
    for sp, x, z in ((BI, -1.75, -1.6), (XING, 1.75, -1.8)):
        k = ease(17.85, 18.3, t)
        tokoh(m, t, sp, IT + V(x, 0, z), pi, (None, (.7, 2.3 - .9 * k, .4)), pid=4, alat=(None, ('pedang', (.15, 1. - 1.7 * k, .35))), turn=.55 * k * np.sign(x), expression='surprised')
    partikel(m, t, IT + V(0, 0, -5), (195, 133), .03, .3)


def s_berontak(m, t):
    obor_istana(m, t)
    k = abs(sin(t * 11))
    r = ease(19.3, 19.62, t)
    tokoh(m, t, JAYA, IT + V(0, .95, -6.75), 0, ((-1.0, 2.0 + .5 * r + .06 * k, .25), (1.0, 2.0 + .5 * r + .06 * k, .25)), pid=5, alat=(None, ('pedang', (.35, 1., .1))), nod=-.14 * r, bob=.05 * k, expression='smile', kibar=.8, wide=.32)
    for s in (-1, 1):
        for j in range(4):
            prajurit(m, IT + V(s * (2.3 + 1.15 * (j % 2)), .6, -6.6 - 1.2 * (j // 2)), 0, 'K', 'angkat', t * 13 + j * 3, 1, 2)
        for j in range(3):
            prajurit(m, IT + V(s * (2.8 + .1 * j), 0, -3.4 + 2.2 * j), -s * .9, 'K', 'angkat', t * 13 + j * 2, 1, 2)
    partikel(m, t, IT + V(0, 0, -4), (178, 195), .045, 1.2)


# ------------------------------------------------------------------ bukit
def di_bukit(x, z):
    return BT + V(x, float(G.tinggi_bukit(x, z)) - BK, z)


def s_bukit(m, t):
    u = ease(22.95, 23.2, t)
    tokoh(m, t, WIJAYA, di_bukit(0, 0), .0, ((-.72 - .1 * u, 1.35, .15), (.55 + .1 * u, 1.45 + 1.35 * u, .3)), pid=6, alat=(None, ('keris', (.08, 1., .05))) if u > 0 else None, turn=.35 * (1 - ease(22.4, 22.8, t)), nod=-.07 * u, expression='determined', kibar=1., wide=.3)
    partikel(m, t, BT + V(0, 0, 1), (178, 195, 129), .05, 1.2)
    hujan(m, t, 40, .6)


def sapu(m, p, d):
    d = unit_(np.asarray(d, float))
    m.rod(p - d * 1.3, p + d * 1.2, .05, KAYU, n=7)
    for j in range(12):
        a = j * 2 * pi / 12
        m.rod(p + d * 1.15, p + d * 2.1 + align(d) @ V(.32 * cos(a), 0, .32 * sin(a)), .025, 253, n=4)


def s_sedikit(m, t):
    tokoh(m, t, WIJAYA, di_bukit(0, 0), 0, ((-.72, 1.35, .15), (.62, 1.4, .2)), pid=7, turn=-.8 * ease(24.45, 24.7, t) + .9 * ease(25.1, 25.35, t), expression='smile', kibar=.8)
    p = di_bukit(-1.75, -1.6)
    tokoh(m, t, SORA, p, .15, (None, (.75, 1.75, .3)), pid=7, alat=(None, ('tombak', (0, 1, 0))), expression='determined')
    p = di_bukit(1.75, -1.4)
    w = sin(t * 20) * .04
    tokoh(m, t, NAMBI, p, -.2, ((-.35, 1.75, .85), (.75, 1.9 + w, .35)), pid=7, expression='surprised', bank=w)
    A = rot(-.2) @ tilt(pi / 2)
    m.shape(p + rot(-.2) @ V(-.35, 1.7, 1.0), [.01, .4, .62, .66, .62, .38, .01], [.3, .28, .1, .0, .06, .23, .25], BESI, R=A, n=27)      # wajan sebagai perisai
    sapu(m, p + rot(-.2) @ V(.75, 1.9 + w, .35), (.1, 1, .05))
    for j, (x, z) in enumerate(((-3.0, -3.4), (0.1, -3.2), (3.0, -3.4))):
        prajurit(m, di_bukit(x, z), 0, 'W', 'diam', t * 3 + j, 1, 0)
    cetak(m, G.ayam_t(0, True), di_bukit(1.0, 1.0), rot(.4 + .5 * np.sign(sin(t * 5))), .9)
    partikel(m, t, BT + V(0, 0, 0), (178, 195), .045, 1.)


def s_gila(m, t):
    """Peta siasat: bidak merah menghantam benteng ungu, lalu dikepung bidak hijau."""
    o = di_bukit(0, 0)
    c = o + V(0, 1.12, 2.1)
    rbox(m, c - up * .55, (3.7, .9, 2.7), KAYU, r=.08)
    rbox(m, c, (3.9, .16, 2.9), KREM, r=.05)
    for a in (-1.35, -.45, .45, 1.35):
        m.rod(c + V(a, .09, -1.35), c + V(a + .2, .09, 1.35), .012, 165, n=4)
    m.ball(c + V(-1.4, .06, .8), (.5, .05, .55), 206, n=15, m=7)
    u, v, w = ease(25.95, 26.35, t), ease(26.3, 26.55, t), ease(26.6, 27.0, t)
    b = c + V(1.0, .08, -.35)                                    # benteng
    R = roll(-1.35 * v)
    for x in (-.28, .28):
        rbox(m, b + R @ V(x, .3, 0), (.26, .6, .3), G.UNGU, R=R, r=.04)
        m.shape(b + R @ V(x, .6, 0), [.2, .02], [0, .28], EMAS, R=R, n=9)
    rbox(m, b + R @ V(0, .2, 0), (.42, .4, .22), G.UNGU, R=R, r=.04)
    r = c + V(-1.35 + 1.75 * u, .08, .55 - .8 * u)               # bidak Mongol
    m.shape(r, [.3, .3, .16, .14, .24, .18, .02], [0, .1, .2, .5, .6, .85, 1.0], 230, n=19)
    m.ball(r + up * .72, .2, G.WAJAH, n=13, m=9)
    for j in range(7):
        a = j * 2 * pi / 7
        q = r + V(.62 * cos(a), 1.0 * (1 - w), .55 * sin(a))
        if w > .02:
            m.shape(q, [.17, .17, .09, .08, .14, .1, .02], [0, .06, .12, .3, .36, .5, .6], 209, n=13)
    g = r + V(-.3, .55, -.35) if t < 26.4 else c + V(-.9, .3, -.7)
    hd, H = tokoh(m, t, WIJAYA, o, 0, (tuple((g - o) / 1.1), (.85, 1.5 + .9 * ease(26.6, 26.8, t), .5)), pid=8, lean=.28, nod=.12 - .3 * ease(26.7, 26.95, t), expression='neutral' if t < 26.6 else 'smile', kibar=.8)
    partikel(m, t, o, (178, 195), .045, 1.)


# ------------------------------------------------------------------ kemah
def suasana_kemah(m, t, tengah=True):
    for i, (x, z, k) in enumerate(((-6.5, -9, 230), (6.8, -9.5, 231), (-9, 4, 230), (9, 4.5, 233), (0, -12, 230))[:5 if tengah else 4]):
        panji(m, KT + V(x, 0, z), t, k, 6.8, i)
    for s in (-1, 1):
        api(m, t, KT + V(5.4 * s, 1.35, -2.6), .8, s)
    for i, (x, z, s) in enumerate(((-16, -48, 1.1), (2, -58, 1.2), (18, -50, 1.1), (34, -66, 1.2), (-36, -66, 1.2))):
        q = KT + V(x, -1.2 + .25 * sin(t + i), z)
        cetak(m, G.kapal_t(False, round(i * .2, 1), 0.), q, rot(.5 - .3 * i) @ roll(.04 * sin(t * 1.3 + i)), s)


def penjaga_kemah(m, t, aksi='diam', wajah=0, senjata=1):
    for j, (x, z) in enumerate(((-4.6, -5), (4.6, -5), (-2.4, -6.4), (2.4, -6.4), (0, -7.2), (-7.4, -1), (7.4, -1))):
        prajurit(m, KT + V(x, 0, z), -.12 * x, 'MN'[j % 2], aksi, t * 13 + j * 3, senjata, wajah)


def berlutut(m, t, spec, o, yaw, tangan, tunduk=0., **kw):
    A = rot(yaw)
    f = [(o + A @ V(-.26, .02, .55), None, A), (o + A @ V(.28, .1, -.85), None, A @ tilt(.9))]
    return tokoh(m, t, spec, o, yaw, tangan, feet=f, hip_anchor=o + V(0, .92, 0), lean=.08 + .3 * tunduk, nod=.1 + .3 * tunduk, **kw)


def s_nyerah(m, t):
    suasana_kemah(m, t)
    penjaga_kemah(m, t)
    u = bump(t, 28.7, 29.5)
    w = .1 * sin(t * 6)
    berlutut(m, t, WIJAYA, KT + V(1.25, 0, 2.2), -1.05, ((-.3, 1.2, .75), (.55, 1.55 + w, .75)), u, alat=(None, ('putih', (.1, 1., .25))), expression='sad' if t < 28.95 else 'neutral', kibar=.3)
    tokoh(m, t, BI, KT + V(-1.5, 0, .1), .75, ((-.75, 1.3, .1), (.35, 2.1, .62)), pid=9, turn=.2, nod=.16, expression='smile', bob=.03 * abs(sin(t * 9)))
    tokoh(m, t, MIS, KT + V(-.25, 0, -1.9), .45, ((-.45, 1.5, .7), (.45, 1.5, .7)), pid=9, expression='surprised', nod=.08)
    tokoh(m, t, XING, KT + V(-3.0, 0, -1.7), .7, ((-.35, 1.65, .62), (.35, 1.6, .66)), pid=9, expression='determined')


def s_bantu(m, t):
    suasana_kemah(m, t)
    penjaga_kemah(m, t)
    u = ease(29.6, 29.9, t)
    k = bump(t, 30.55, 30.95)
    tokoh(m, t, WIJAYA, KT + V(.3, 0, 3.4), -.25 * (1 - u), ((-.75, 1.35, .2), (.42, 2.32, .62)), kaki=0., pid=10, turn=.25 * (1 - u), bank=.1 * u, lean=.1 * u, nod=-.03, expression='smile' if k < .35 else 'blink', kibar=.3)
    tokoh(m, t, BI, KT + V(-1.6, 0, -1.2), .7, ((-.4, 1.8, .7), (.7, 2.2 + .2 * sin(t * 9), .5)), pid=10, turn=.35, expression='smile')
    tokoh(m, t, MIS, KT + V(1.9, 0, -1.5), -.7, ((-.7, 2.0 - .2 * sin(t * 9), .5), (.4, 1.6, .6)), pid=10, turn=-.35, expression='smile')


def s_setuju(m, t):
    suasana_kemah(m, t)
    u = ease(31.55, 31.75, t)
    k = abs(sin(t * 10))
    for sp, x, z in ((BI, 0, 1.2), (MIS, -1.75, -.1), (XING, 1.75, -.1)):
        tokoh(m, t, sp, KT + V(x, 0, z), -.1 * x, ((-.8, 1.4 + .5 * u, .3), (.55, 1.5 + 1.35 * u + .08 * k, .35)), pid=11, alat=(None, ('pedang', (.12, 1., .1))), expression='smile' if sp is not XING else 'determined', nod=-.1 * u, bob=.05 * k * u, kibar=.7)
    for j in range(21):
        prajurit(m, KT + V(-4.5 + 1.5 * (j % 7), 0, -2.6 - 1.7 * (j // 7)), 0, 'MN'[j % 2], 'angkat' if t > 31.6 + .02 * j else 'diam', t * 14 + j * 3, 1 + j % 2, 2)


# ------------------------------------------------------------------ perang
def bela(m, t, aksi='panah'):
    for j in range(16):
        x = (6.6 + 2.9 * (j // 2)) * (1 if j % 2 else -1)
        prajurit(m, DT + V(x, 8.8, ZT + .3), 0, 'K', aksi, t * 8 + j * 3, 3 if aksi == 'panah' else 0, 2 if aksi == 'panah' else 1)


def panah_api(m, t, n=26, arah=1, seed=2):
    rng = np.random.default_rng(seed)
    for j in range(n):
        u = (t * .85 + rng.uniform()) % 1
        a, b = DT + V(rng.uniform(-16, 16), 9.5, ZT), DT + V(rng.uniform(-16, 16), .3, rng.uniform(-8, 16))
        if arah < 0:
            a, b = b, a
        h = rng.uniform(5, 10)
        p = a + (b - a) * u + up * 4 * h * u * (1 - u)
        d = unit_((b - a) + up * 4 * h * (1 - 2 * u))
        m.rod(p - d * 1.5, p, .035, KAYU, n=5)
        m.ball(p, .2, 128, n=7, m=5)
        m.ball(p - d * .3, .15, 129, n=7, m=5)
        m.ball(p - d * .75, .09, 128, n=6, m=4)


def api_kota(m, t):
    for i, (x, y, z, s) in enumerate(((-7, 0, 5, .9), (7, 0, 5, .9), (-20, 9, 1, 1.5), (20, 9, 1, 1.5))):
        api(m, t, DT + V(x, y + .2, ZT + z), s * 1.2, i)
    for i, (x, z) in enumerate(((-13, -12), (15, -14), (32, -10), (-34, -12))):
        asap(m, t, DT + V(x, 7, ZT + z), 2.2, 9, i)


def gerbang_kota(m, d):
    """Daun gerbang; d = umur ledakan."""
    for s in (-1, 1):
        if d < 0:
            p, R = DT + V(1.75 * s, 3.9, ZT + 1.2), eye3
        else:
            p = DT + V(s * (1.75 + 4.5 * d), 3.9 + 5 * d - 8.5 * d * d, ZT + 1.2 + 11 * d)
            R = rot(s * 4 * d) @ tilt(5 * d)
            if p[1] < .3:
                continue
        rbox(m, p, (3.4, 7.8, .5), KAYU, R=R, r=.06)
        for y in (-2.6, 0, 2.6):
            rbox(m, p + R @ V(0, y, .12), (3.4, .4, .5), BESI, R=R, r=.05)
        m.ball(p + R @ V(-1.1 * s, 0, .4), .3, EMAS, n=13, m=9)


PASUKAN = [(x, z) for z in range(7) for x in range(-5, 6)]


def s_serbu(m, t):
    api_kota(m, t)
    gerbang_kota(m, -1)
    bela(m, t)
    panah_api(m, t)
    z0 = 15 - 13 * (t - 32.38)
    for j, (x, dz, w, kb) in enumerate(((0, 0, 0, 'M'), (-2.6, 2.6, 1, 'N'), (2.7, 2.2, 2, 'M'), (-5.4, 4.8, 0, 'M'), (5.5, 5.4, 1, 'N'), (.2, 6.2, 1, 'N'), (-2.9, 8.8, 2, 'M'), (3.0, 9.2, 0, 'M'), (6.8, 11, 0, 'M'), (-6.6, 11.5, 2, 'N'))):
        f = (t * 15 + j * 3) % 8
        p = DT + V(x, 0, z0 + dz)
        cetak(m, kuda_t(int(f), w), p, BALIK)
        y = 1.62 + .16 * sin(2 * pi * int(f) / 8)
        prajurit(m, p + V(0, y - .86, .05), pi, kb, 'tunggang', f, 1, 2)
        for i in range(5):
            u = (t * 3 + i / 5 + j * .3) % 1
            m.ball(p + V(.5 * sin(i * 4 + j), .2 + 1.0 * u, 1.2 + 3.4 * u), .15 + .55 * u * (1 - u) * 2, 253, n=8, m=6)
    for j, (x, z) in enumerate(PASUKAN):
        prajurit(m, DT + V(1.9 * x + .5 * sin(z * 3), 0, z0 + 15 + 2.1 * z - .6 * (x % 2)), pi, 'MNMW'[(x + z) % 4], 'lari', t * 13 + j * 3, 1 + j % 2, 2)


TL = 34.48


def s_tembok(m, t):
    api_kota(m, t)
    d = t - TL
    gerbang_kota(m, d)
    bela(m, t, 'panah' if d < 0 else 'panik')
    ledak(m, DT + V(0, 3.2, ZT + 2), d, 6.5, 34, 1)
    ledak(m, DT + V(-9, 8, ZT + 2), d - .45, 4., 22, 2)
    ledak(m, DT + V(10, 8, ZT + 2), d - .75, 4., 22, 3)
    panah_api(m, t, 22, -1, 7)
    for j, (x, z) in enumerate(PASUKAN[:55]):
        zz = max(-4 + 2.1 * z - 6.5 * (t - 34.3), ZT - 6)
        xx = (1.9 * x + .5 * sin(z * 3)) * (1 if zz > ZT + 9 else .22 + .78 * max(0., (zz - ZT - 2) / 7))
        prajurit(m, DT + V(xx, 0, zz), pi, 'MNMW'[(x + z) % 4], 'lari', t * 13 + j * 3, 1 + j % 2, 2)
    partikel(m, t, m.eye + V(0, -3, -6), (128, 129), .06, 2.5)


def s_jam(m, t):
    """Wasit jam: papan berganti 1 sampai 8 selagi perang bergulung di belakang."""
    api_kota(m, t)
    u = np.clip((t - 35.78) / .98, 0, .999)
    n = 1 + int(8 * u)
    e = (u * 8) % 1
    a = pi * (.12 + .76 * u)                                     # matahari melesat melewati kota
    m.ball(DT + V(-46 * cos(a), 9 + 34 * sin(a), ZT - 45), 5.2, 129, n=25, m=15)
    k = bump(e, 0, .5)
    tokoh(m, t, NAMBI, DT + V(0, 0, 2), 0, ((-.9, 2.35 + .06 * k, .4), (.9, 2.35 + .06 * k, .4)), pid=12, expression='surprised' if n < 7 else 'squint', turn=.3 * sin(t * 9), keringat_=3)
    plang(m, DT + V(0, 4.45 + .1 * k, 2.35), roll(.05 * sin(t * 13)), 'JAM %d' % n, 2.9, 1.25, KREM, MERAH, KAYU)
    c = DT + V(.3, 1.5, -5.)                                     # gumpalan debu perkelahian
    for j in range(34):
        w = j * 2.4
        q = c + V(4.6 * cos(w + t * 5) * ((j * .37) % 1) ** .5, 1.6 * sin(j * 1.7 + t * 6), 2.2 * sin(w))
        m.ball(q, 1.1 + .35 * sin(t * 12 + j), 253 if j % 3 else 159, n=11, m=8)
    for j in range(12):
        w = j * 2 * pi / 12 + t * 4
        R = rot(w) @ roll(.9 * sin(j * 2 + t * 5))
        prajurit(m, c + V(4.2 * cos(w), -.9 + 1.4 * abs(sin(t * 7 + j)), 1.4 + 1.6 * sin(w)), 0, 'MKNKW'[j % 5], 'panik', t * 14 + j, 0, 1 + j % 2, 1., R)
    panah_api(m, t, 12)


def ring_tali(m, c, r):
    q = [c + V(r * sin(a), .03 * sin(3 * a), r * .9 * cos(a)) for a in np.linspace(0, 2 * pi, 17)]
    for a, b in zip(q, q[1:]):
        m.rod(a, b, .06, KREM, n=6)


def s_menang(m, t):
    o = DT + V(.25, 10.7, ZT + .95)                             # si pemberontak diikat
    hd, H = berlutut(m, t, JAYA, o, .1 * sin(t * 14), ((-.3, 1.0, -.45), (.3, 1.0, -.45)), .15, expression='sad', kibar=.2)
    for j in range(4):
        ring_tali(m, hd - up * (1.0 + .17 * j), .62)
    api_kota(m, t)
    k = abs(sin(t * 9))
    y = 10.7
    u = ease(36.95, 37.12, t)
    p = DT + V(-.95, y, ZT + .5)
    g = panji(m, DT + V(0, y - .8 * (1 - u) * 0, ZT - .1), t, 230, 7.2)
    tokoh(m, t, BI, p, .1, ((-.8, 2.6 + .1 * k, .2), (.62, 1.75, .1)), pid=None, naik=.22 * k, expression='smile', kibar=.9)
    tokoh(m, t, WIJAYA, DT + V(1.35, y, ZT + .5), -.15, ((-.75, 2.6 + .1 * k, .2), (.8, 2.7 + .1 * k, .2)), pid=13, alat=(None, ('keris', (.1, 1, 0))), bob=.04 * k, expression='smile', kibar=.9)
    for j in range(16):
        x = (4.7 + 1.45 * (j // 2)) * (1 if j % 2 else -1)
        prajurit(m, DT + V(x, 8.8 if abs(x) > 3.9 else y, ZT + .3), 0, 'MWNW'[j % 4], 'angkat', t * 13 + j * 3, 1, 2)
    for j in range(40):                                          # sorak di bawah
        prajurit(m, DT + V(-13.5 + 3 * (j % 10) + (j // 10) * .8, 0, ZT + 5 + 2 * (j // 10)), pi, 'MNMW'[j % 4], 'angkat', t * 13 + j * 3, 1, 2)
    partikel(m, t, m.eye + V(0, -4, -6), (178, 230, 232), .06, 2.)


# ------------------------------------------------------------------ tagihan
@G.templat
def koin_t(m):
    m.shape(V(0, -.03, 0), [.01, .17, .17, .01], [0, 0, .06, .06], 232, n=13)


def peti_upeti(m, p, yaw=0., s=1.):
    R = rot(yaw)
    rbox(m, p + up * .5 * s, V(1.9, 1.0, 1.2) * s, KAYU, R=R, r=.06)
    for x in (-.8, 0, .8):
        rbox(m, p + up * .5 * s + R @ V(x * s, 0, 0), V(.16, 1.06, 1.28) * s, EMAS, R=R, r=.03)
    m.ball(p + up * 1.0 * s, V(.86, .42, .5) * s, 232, R=R, n=17, m=11)
    rng = np.random.default_rng(int(abs(p[2]) * 10))
    for j in range(22):
        a, r = rng.uniform(0, 2 * pi), rng.uniform() ** .5
        cetak(m, koin_t(), p + R @ V(.8 * r * cos(a), 1.02 + .4 * (1 - r * r) ** .5, .46 * r * sin(a)) * s, rot(a) @ tilt(rng.uniform(-.8, .8)), s)


def gulungan(m, t, p, u):
    """Tagihan yang terbentang dari tangan sampai ke tanah dan menggelinding ke kamera."""
    g = []
    L = 1.6 + 5.2 * u
    for j in range(15):
        a = L * j / 14
        c = p + (V(0, -a, .12 * a) if a < p[1] - .06 else V(0, -p[1] + .05, .12 * p[1] + a - p[1]))
        g.append([c + V(x, 0, 0) for x in (-.72, .72)])
    g = np.array(g)
    dua_sisi(m, g, KREM)
    for s in (0, -1):
        m.rod(g[s, 0] - V(.12, 0, 0), g[s, 1] + V(.12, 0, 0), .1 + .1 * (s == -1), KAYU, n=9)
    return g


def s_nagih(m, t):
    suasana_kemah(m, t)
    penjaga_kemah(m, t, wajah=2)
    k = bump(t % .55, 0, .3)
    o = KT + V(-.75, 0, .4)
    u = ease(39.3, 39.95, t)
    tokoh(m, t, BI, o, .15, ((-.05, 2.35, .85), (.95, 1.75 + .12 * k, .85)), pid=14, expression='determined', nod=.06, lean=.06, bob=.03 * k)
    p = o + V(-.02, 2.75, 1.2)
    gulungan(m, t, p, u)
    fit(m, 'JANJI', p + V(0, -.42, .1), 1.2, .46, MERAH, tilt(-.12))
    for j in range(6):
        if .85 + .24 * j > 1.6 + 5.2 * u - .25:
            break
        m.box(p + V(-.1 * (j % 2), -.85 - .24 * j, .2 + .03 * j), (1.0 - .2 * (j % 2), .05, .02), TULIS, R=tilt(-.12))
    tokoh(m, t, WIJAYA, KT + V(1.35, 0, 1.4), -.75, ((-.5, 1.7, .6), (.5, 1.7, .6)), pid=14, lean=-.08, turn=.55, expression='surprised', keringat_=3)
    tokoh(m, t, XING, KT + V(-2.4, 0, -1.3), .3, ((-.35, 1.65, .62), (.35, 1.6, .66)), pid=14, expression='determined')
    tokoh(m, t, MIS, KT + V(1.0, 0, -1.8), -.1, ((-.5, 1.6, .5), (.5, 1.9 + .1 * k, .6)), pid=14, expression='determined')


def s_upeti(m, t):
    suasana_kemah(m, t)
    penjaga_kemah(m, t)
    for j, (x, z, y) in enumerate(((-4.4, .6, .2), (-2.6, 1.0, -.1), (-3.5, -.8, .1))):
        d = max(0., 1 - max(0., t - 40.86 - .13 * j) / .16)
        peti_upeti(m, KT + V(x, 5 * d * (t < 41.4), z), y, .95)
    tokoh(m, t, MIS, KT + V(-3.6, 0, -2.6), .1, ((-.7, 2.4, .3), (.7, 2.4, .3)), pid=15, expression='smile', bob=.05 * abs(sin(t * 10)))
    u = ease(42.05, 42.2, t)
    for sp, x, s in ((AYU, 2.4, -1), (SARI, 4.2, 1)):
        k = sin(t * 30) * .02 * u
        tokoh(m, t, sp, KT + V(x + k, 0, .4), -.2 * s, ((-.42 + .1 * u, 1.62, .62), (.42 - .1 * u, 1.55, .66)), pid=None, turn=-.35 * (1 - u) + .1 * s, nod=.08 * u, expression='surprised' if t < 42.1 else 'determined')
    tokoh(m, t, BI, KT + V(.7, 0, -1.6), .5, ((-.7, 1.4, .2), (.85, 2.1, .7)), pid=15, expression='smile', turn=.2)


# ------------------------------------------------------------------ pilihan
def obor_hutan(m, t):
    for s in (-1, 1):
        p = HT + V(5 * s, 0, 2)
        m.rod(p, p + up * 2.1, .09, KAYU, n=8)
        m.shape(p + up * 2.0, [.12, .3, .34], [0, .25, .4], BESI, n=13)
        api(m, t, p + up * 2.4, .75, s)


def s_kamu(m, t):
    obor_hutan(m, t)
    u = ease(42.85, 43.1, t)
    tokoh(m, t, WIJAYA, V(0, 0, 4.2), 0, ((-.75, 1.35, .2), (.45 - .25 * u, 1.6 + .5 * u, .5 + .75 * u)), pid=16, lean=.12 * u, nod=-.02, expression='determined', kibar=.5)
    mata_gelap(m, t, MATA)
    pengintai(m, t, INTAI)
    partikel(m, t, V(0, 0, 3), (178, 195), .045, 1.)


def papan_pilih(m, t, t0, p, teks, k, s):
    d = t - t0
    if d < 0:
        return
    a = 1 - exp(-13 * d) * cos(19 * d)
    c = p + up * (.12 * sin(t * 2.2 + s))
    R = rot(-.16 * s) @ roll(.05 * sin(t * 2.6 + s))
    plang(m, c, R, teks, 2.75 * a + .01, 1.0 * a + .01, k, 199, EMAS, r=.1)
    for q in (-1, 1):
        m.rod(c + R @ V(q * 1.0, .4, 0), c + V(q * 1.0, 9, 0), .03, HITAM, n=5)


def s_pilih(m, t):
    obor_hutan(m, t)
    v = float(np.interp(t, (43.95, 44.25, 44.7, 45.35, 45.7, 46.2, 46.35, 46.75, 46.9), (0, .75, .75, -.75, -.75, .5, .5, -.35, 0)))
    tokoh(m, t, WIJAYA, V(0, 0, 3.0), pi, ((-.8, 1.4, .25), (.8, 1.4, .25)), pid=17, turn=v, expression='neutral', kibar=.5)
    for s, a in ((-1, 44.0), (1, 45.3)):                         # dua jalan menyala
        u = ease(a, a + .25, t)
        for j in range(15):
            z = 1.2 - 1.05 * j
            x = s * (.75 + .22 * j)
            m.ball(V(x, .05, z), V(.42, .06, .36) * u + .002, 129 if s < 0 else 197, n=11, m=5)
    papan_pilih(m, t, 44.0, V(-1.75, 5.75, -2.2), 'TEPATI', 209, -1)
    papan_pilih(m, t, 45.3, V(1.75, 5.75, -2.2), 'KHIANATI', 205, 1)
    if t > 43.9:                                                 # kiri: jenderal menunggu upeti; kanan: pasukan mengintai
        tokoh(m, t, BI, V(-2.5, 0, -5.4), .3, ((-.4, 1.6, .7), (.95, 1.8, .8)), pid=17, expression='smile')
        peti_upeti(m, V(-3.6, 0, -4.2), .3, .8)
        for j, (x, z) in enumerate(((2.2, -5.2), (3.4, -4.2), (3.2, -6.6), (4.6, -5.4))):
            prajurit(m, V(x, .05 * sin(t * 4 + j), z), -.4, 'W', 'intai', j, 1, 2)
    mata_gelap(m, t, [q for q in MATA if q[0] > 0])
    partikel(m, t, V(0, 0, 0), (178, 195), .045, 1.)


# ------------------------------------------------------------------ jebakan
def s_senyum(m, t):
    suasana_kemah(m, t)
    penjaga_kemah(m, t)
    u = ease(48.15, 48.32, t)
    tokoh(m, t, WIJAYA, KT + V(.1, 0, 3.0), 0, ((-.75, 1.35, .2), (.6, 1.5 + .75 * u, .35 + .4 * u)), pid=18, nod=.1 * bump(t, 48.15, 48.55), bank=.06 * ease(47.4, 47.7, t), expression='neutral' if t < 47.5 else 'smile', kibar=.4)
    tokoh(m, t, BI, KT + V(-1.9, 0, -.9), .55, ((-.75, 1.3, .1), (.45, 1.6, .6)), pid=18, turn=.3, expression='determined' if t < 48.3 else 'smile')
    tokoh(m, t, XING, KT + V(1.9, 0, -1.1), -.5, ((-.35, 1.65, .62), (.35, 1.6, .66)), pid=18, turn=-.2, expression='determined')


def s_senjata(m, t):
    suasana_kemah(m, t)
    c = KT + V(0, 0, 2.0)
    rng = np.random.default_rng(11)
    for j in range(30):                                          # pedang, tombak, perisai dilempar ke tumpukan
        a = 48.75 + .062 * j
        d = t - a
        if d < 0:
            continue
        x, z, h, w, e = rng.uniform(-1.3, 1.3), rng.uniform(-.8, .8), .12 + .035 * j * rng.uniform(.4, 1), rng.uniform(0, 6.28), rng.uniform(-.35, .5)
        u = min(1., d / .3)
        p = c + V(x * (1 + 2.6 * (1 - u)), h * u + 2.4 * (1 - u) + 1.6 * sin(pi * u), z - 2.4 * (1 - u))
        v = V(cos(w + 9 * (1 - u)), e + 3 * (1 - u) * sin(9 * u), sin(w + 9 * (1 - u)))
        if j % 5 == 3:
            A = rot(w) @ tilt(.4 * u + 7 * (1 - u))
            m.shape(p, [.01, .62, .66, .5, .2, .01], [0, 0, .06, .14, .24, .26], G.MANTELM if j % 2 else G.MANTELB, R=A, n=21)
            m.ball(p + A @ V(0, .25, 0), .13, EMAS, n=9, m=7)
        elif j % 3 == 0:
            v = unit_(v)
            m.rod(p - v * 1.2, p + v * 1.2, .04, KAYU, n=6)
            m.shape(p + v * 1.2, [.05, .13, .01], [0, .14, .5], KROM, R=align(v), n=7, depth=.4)
        else:
            pedang(m, p - unit_(v) * .7, v, 1.45)
    g = sin(t * 12)
    tokoh(m, t, MO1, KT + V(-1.7, 0, -.4), .35, ((-1.0, 2.0 + .06 * g, .4), (1.0, 2.0 - .06 * g, .4)), pid=19, expression='smile')
    tokoh(m, t, MO2, KT + V(1.55, 0, -.6), -.35, ((-1.0, 2.0 - .06 * g, .4), (1.0, 2.0 + .06 * g, .4)), pid=19, expression='smile')
    s = np.sign(sin((t - 49.3) * 3.4))
    tokoh(m, t, XING, KT + V(0, 0, -1.7), 0, ((-.35, 1.65, .62), (.3, 2.28, .58)), pid=19, turn=.4 * s, nod=.08, expression='determined')
    for j in range(8):
        prajurit(m, KT + V((-4.4, -3.1, 3.1, 4.4)[j % 4], 0, -2.6 - 2 * (j // 4)), -.05 * j, 'MN'[j % 2], 'kosong', t * 9 + j * 3, 0, 0)


RS = {n: Route([(a, x, 8.2 + 1.45 * (a - 53.1) + dz) for a in np.linspace(50.6, 53.1, 8)]) for n, x, dz in (('Mo1', 0., 0.), ('Mo2', -1.6, -1.7), ('Mo3', 1.55, -1.5))}


def rombongan(m, t, kaget=0., wajah=None):
    for n, sp in (('Mo1', MO1), ('Mo2', MO2), ('Mo3', MO3)):
        r = RS[n]
        jalan = t < 53.0
        g = sin(t * 9 + CAST.index(sp))
        h = ((-.8, 1.7, .35), (.8, 1.7, .35)) if kaget < .5 else ((-.75, 2.75 + .2 * g, .25), (.75, 2.75 - .2 * g, .25))
        ex = 'neutral' if kaget < .5 else 'surprised'
        tokoh(m, t, sp, r.pos(t), 0., h, feet=r.gait(min(t, 53.0), idbase=100 * CAST.index(sp) + 7000), expression=ex, turn=.5 * sin(t * (2.2 if jalan else 3.2) + CAST.index(sp)) * (kaget < .5), bob=.04 * abs(g) * jalan,
              keringat_=2 if not jalan else 0, naik=0.)


def s_sampai(m, t):
    rombongan(m, t)
    barisan(m, t, RS['Mo1'].pos(t)[2] - 3.6, n=12, v=1.45)
    pengintai(m, t, INTAI)
    for j, (x, y, z, w) in enumerate(((-3.5, .3, 13.3, 2.4), (-4.9, .7, 13.6, 2.3), (-3.9, .2, 11.2, 2.1))):
        prajurit(m, V(x, y, z), w, 'W', 'intai', j, 1, 2)
        rbox(m, V(x, y - .55, z), (1.5, 1.1, 1.5), G.CANDI, r=.3)
    mata_gelap(m, t, [q for q in MATA if q[0] > 0])
    partikel(m, t, V(0, 0, 8), (195, 233), .035, .4)


def daun_jatuh(m, t):
    u = (t - 53.05) / 1.1
    if 0 < u < 1.1:
        p = V(.45 * sin(u * 9), 4.9 - 3.3 * u, 9.0)
        m.ball(p, (.26, .03, .13), 232, R=rot(t * 3) @ roll(.7 * sin(u * 9)), n=11, m=6)


def s_hening(m, t):
    rombongan(m, t, kaget=float(t > 54.05))
    barisan(m, 53., RS['Mo1'].pos(53.)[2] - 3.6, n=9, aksi='diam', wajah=int(t > 54.0), v=0.)
    if t > 53.62:
        mata_gelap(m, t * 0 + .3, [(s * x, y, z) for s in (-1, 1) for x, y, z in ((2.5, 3.9, 1.), (3.3, 5.2, -2.), (3.1, 2.4, 1.5), (4.4, 6.6, -5), (2.6, 6.2, -4), (4.2, 3.6, -3), (3.4, 7.7, -5))], ease(53.62, 53.8, t))
    pengintai(m, t, INTAI[:4])
    daun_jatuh(m, t)


def s_serang(m, t):
    d = t - 54.3
    rombongan(m, t, kaget=1.)
    barisan(m, t * 5, RS['Mo1'].pos(53.)[2] - 3.4, n=9, aksi='panik', wajah=1, v=LAJU, x=(-1.8, 0, 1.8))
    rng = np.random.default_rng(31)
    for j in range(34):                                          # melompat dari semak dan pohon
        s = 1 if j % 2 else -1
        z = 13.5 - 1.25 * (j // 2) + rng.uniform(-.4, .4)
        a = .02 + .3 * rng.uniform()
        u = np.clip((d - a) / .6, 0, 1)
        x = s * (7.4 - 4.6 * u - .9 * max(0., d - a - .6))
        y = 2.2 * (1 - u) + 3.0 * sin(pi * u) * (1 + (j % 3) * .35)
        if z > 11.5:
            x = s * max(abs(x), 2.9)
        prajurit(m, V(x, y, z), -s * pi / 2 + .5 * s, 'W', 'lari' if u > .1 else 'intai', t * 14 + j * 3, 1 + j % 2, 2)
    for j in range(6):                                           # meluncur dengan sulur
        s = 1 if j % 2 else -1
        a = -1.05 + 1.9 * ease(.02 + .06 * j, 1.0 + .06 * j, d)
        P = V(s * 3.2, 13.5, 11 - 3.1 * j)
        q = P + V(-s * 9.3 * sin(a), -9.3 * cos(a), 0)
        m.rod(P, q + up * 3.4, .06, G.DAUN, .3, n=6)
        prajurit(m, q, -s * pi / 2 + .6 * s, 'W', 'angkat', t * 10 + j, 2, 2, 1.05)
    for j in range(60):                                          # daun terlontar
        u = d * (1.2 + rng.uniform())
        a = rng.uniform(0, 6.28)
        p = V((3 + 5 * rng.uniform()) * (1 if j % 2 else -1) * (1 - .25 * u), 1.5 + 6 * u * rng.uniform(.3, 1) - 3 * u * u, 14 - 17 * rng.uniform())
        m.ball(p, (.22, .03, .11), (G.DAUN, 232, 233)[j % 3], .5, R=rot(a + t * 5) @ tilt(t * 7 + j), n=7, m=4)


def s_kejar(m, t):
    suasana_kemah(m, t, False)
    q = t - 55.6
    z0 = -1.5 - 6.2 * q
    for n, sp, x, dz in (('Mo1', MO1, -.6, 0.), ('Mo3', MO3, 1.3, 1.6)):
        r = RK[n]
        g = sin(t * 17 + CAST.index(sp))
        f = [(KT + a[0], None if a[1] is None else a[1] + 9000, *a[2:]) for a in r.gait(t, 1.7, idbase=100 * CAST.index(sp))]
        tokoh(m, t, sp, KT + r.pos(t), pi, ((-.75, 2.75 + .25 * g, .1), (.75, 2.75 - .25 * g, .1)), feet=f, lean=.14, bob=.1 * abs(g), expression='surprised', keringat_=4)
    for j in range(24):
        prajurit(m, KT + V((2.4 + 1.5 * (j // 2 % 3) + .3 * sin(j)) * (1 if j % 2 else -1), 0, z0 + 1.2 + 1.9 * (j // 6)), pi, 'MN'[j % 2], 'panik', t * 15 + j * 3, 0, 1)
    for sp, x in ((AYU, -1.7), (SARI, 1.9)):
        o = KT + V(x * .8, 0, z0 + 5.2)
        g = sin(t * 17 + x)
        f = [(o + rot(pi) @ V(.2 * s, .1 + .25 * max(0., g * s), .55 * g * s), None, BALIK) for s in (-1, 1)]
        tokoh(m, t, sp, o, pi, ((-.7, 1.8, .4), (.65, 2.65, .3)), feet=f, alat=(None, ('keris', (.1, 1., .3))), lean=.2, bob=.08 * abs(g), expression='determined')
    for j in range(30):
        prajurit(m, KT + V(-7 + 2.0 * (j % 8), 0, z0 + 8.2 + 1.9 * (j // 8)), pi, 'W', 'lari', t * 15 + j * 3, 1 + j % 2, 2)
    for j in range(20):
        u = (t * 2.5 + j / 20) % 1
        m.ball(KT + V(-5 + .55 * j, .15 + .9 * u, z0 + 2 + 8 * ((j * .618) % 1)), .5 * (1 - u) + .05, 253, n=8, m=6)


RK = {n: Route([(a, x, -1.5 - 6.2 * (a - 55.6) + dz) for a in np.linspace(55.3, 57.0, 8)]) for n, x, dz in (('Mo1', -.6, 0.), ('Mo3', 1.3, 1.6))}


def s_kalah(m, t):
    laut(m, t, LT, .7)
    for i, (x, z, sd) in enumerate(((-17, -24, .7), (15, -30, .3), (-6, -48, .9), (28, -56, .5), (-34, -52, .2), (8, -76, .1))):
        kapal(m, t, LT + V(x, 0, z - 2.5 * (t - 56.7)), pi + .15 * sin(i * 3), 1.05, False, sd, .3, .7)
    q, R = kapal(m, t, LT + V(0, 0, -3.5 - 1.6 * (t - 56.7)), pi, 1.2, True, .1, .3, .7)
    n0, s0 = len(m.v), len(m.soles)
    y, k = 4.62 * 1.2, sin(t * 9)
    tokoh(m, t, BI, V(0, y, -6.6), pi, ((-.42, 2.4 + .05 * k, .5), (.42, 2.4 - .05 * k, .5)), pid=None, expression='sad', nod=.12, bob=.04 * abs(k), kibar=.8)
    tokoh(m, t, MIS, V(1.3, y, -6.4), pi, ((-.7, 2.7 + .2 * k, .2), (.7, 2.7 - .2 * k, .2)), pid=None, expression='surprised', keringat_=3)
    tokoh(m, t, XING, V(-1.35, y, -6.4), pi, ((-.35, 1.65, .62), (.35, 1.6, .66)), pid=None, expression='squint', turn=.5)
    for a_ in m.v[n0:]:
        a_[:, :3] = a_[:, :3] @ R.T + q
        a_[:, 3:6] = a_[:, 3:6] @ R.T
    m.soles[s0:] = []
    rng = np.random.default_rng(4)
    for j in range(13):                                          # perenang panik
        x, z = rng.uniform(-6, 6), rng.uniform(5.5, 15) - 1.2 * (t - 56.7)
        if abs(x) < 1.0:
            x += 2. * (1 if x > 0 else -1)
        h = float(tinggi_ombak(x, z, t, .7))
        prajurit(m, LT + V(x, h - 2.0 + .15 * sin(t * 8 + j), z), pi + rng.uniform(-.4, .4), 'MN'[j % 2], 'panik', t * 13 + j * 3, 0, 1, 1., rot(pi) @ tilt(.3))
        for i in range(4):
            u = (t * 2 + i / 4 + j * .3) % 1
            m.ball(LT + V(x + .7 * cos(i * 1.6 + j) * (.5 + u), h + .1 + .9 * u - 1.2 * u * u, z + .7 * sin(i * 1.6 + j)), .14 * (1 - u) + .03, 133, n=6, m=4)


# ------------------------------------------------------------------ Majapahit
def kota_emas(m, t, naik):
    """Candi dan pendopo tumbuh dari tanah di balik gerbang."""
    for i, (x, z, s, a, jenis) in enumerate(((0, 50, 2.3, 0., 0), (-17, 42, 1.35, .12, 0), (17, 42, 1.35, .12, 0), (-9.5, 35, 1.15, .22, 1), (9.5, 35, 1.15, .22, 1), (-27, 52, 1.7, .3, 0), (27, 52, 1.7, .3, 0), (-20, 32, 1.1, .34, 1), (20, 32, 1.1, .34, 1))):
        u = np.clip((naik - a) / .6, 0, 1)
        w = 1 - (1 - u) ** 3
        y = -(40 if jenis == 0 else 12) * s * .45 * (1 - w) + .12 * sin(t * 50 + i) * (0 < u < 1)
        cetak(m, (candi_t if jenis == 0 else pendopo_t)(True), V(x, y, z), eye3, s)
    for j in range(14):                                          # burung
        a = j * 1.7
        p = V(-14 + 2.1 * j + 3 * (t - 59), 17 + 3 * sin(a) + .8 * (t - 59), 40 - 6 * cos(a))
        w = .5 * sin(t * 13 + j)
        for s in (-1, 1):
            m.rod(p, p + V(.8 * s, w, .1), .07, 133, n=4)


def rakyat(m, t, n=26, z0=17., k=0):
    for j in range(n):
        s = 1 if j % 2 else -1
        prajurit(m, V(s * (3.3 + 1.3 * ((j // 2) % 3)), 0, z0 - 1.55 * (j // 2) * .62), pi - s * .5 if k == 0 else -s * .4, 'W', 'angkat', t * 12 + j * 3, 1 if j % 3 else 0, 0)


def obor_gerbang(m, t):
    for s in (-1, 1):
        api(m, t, V(2.9 * s, 4.1, 20.6), .55, s)
        m.rod(V(2.9 * s, 0, 20.6), V(2.9 * s, 4.0, 20.6), .09, KAYU, n=8)
        m.shape(V(2.9 * s, 3.8, 20.6), [.12, .26, .3], [0, .2, .32], BESI, n=13)


def s_lahir(m, t):
    kota_emas(m, t, (t - 58.95) / 1.25)
    obor_gerbang(m, t)
    partikel(m, t, m.eye + V(0, -3, 7), (178, 195), .05, 1.5)
    for j in range(24):
        u = (t * 1.6 + j / 24) % 1
        m.ball(V(-14 + 1.2 * j, .3 + 2.2 * u, 27 + 3 * sin(j)), 1.2 * (1 - u) + .1, 253, n=9, m=7)


def s_majapahit(m, t):
    kota_emas(m, t, 2)
    obor_gerbang(m, t)
    k = abs(sin(t * 8))
    tokoh(m, t, WIJAYA, V(0, 0, 19.0), pi, ((-.8, 1.4, .2), (.55, 2.85, .3)), pid=20, alat=(None, ('keris', (.05, 1, 0))), nod=-.08, expression='determined', kibar=1.)
    for sp, x in ((AYU, -1.75), (SARI, 1.75)):
        tokoh(m, t, sp, V(x * 1.03, 0, 19.7), pi - x * .1, ((-.7, 2.5 + .1 * k, .3), (.7, 2.5 + .1 * k, .3)), pid=20, expression='smile', bob=.03 * k)
    rakyat(m, t)
    rng = np.random.default_rng(8)
    for j in range(80):                                          # kelopak bunga
        y = (rng.uniform(0, 11) - 1.6 * t) % 11
        m.ball(V(rng.uniform(-7, 7) + .4 * sin(t * 2 + j), y, rng.uniform(6, 22)), (.12, .02, .08), (230, 232, 133)[j % 3], R=rot(t * 3 + j) @ tilt(t * 4 + j), n=6, m=4)


def s_tanya(m, t):
    kota_emas(m, t, 2)
    obor_gerbang(m, t)
    v = float(np.interp(t, (62.05, 63.15, 63.35, 64.0, 64.2, 64.45, 64.6), (0, 0, -.55, -.55, .55, .55, .1)))
    b = ease(62.95, 63.1, t)
    tokoh(m, t, WIJAYA, V(0, 0, 17.6), pi, ((-.75 - .15 * b, 1.4 + .35 * b, .3), (.75 + .15 * b, 1.4 + .35 * b, .3)), pid=21, turn=v, bank=.05 * v, nod=-.03, expression='smile', kibar=.6)
    for sp, x, a, teks, k in ((AYU, 1.55, 63.2, 'CERDIK', 209), (SARI, -1.55, 64.05, 'LICIK', 205)):
        u = ease(a - .08, a + .12, t)
        g = .06 * sin(t * 9 + x)
        hd, H = tokoh(m, t, sp, V(x * 1.06, 0, 18.7), pi, ((-.62, 1.5 + 1.75 * u, .35), (.62, 1.5 + 1.75 * u, .35)), pid=21, expression='smile')
        if u > .02:
            plang(m, V(x * .96, 1.5 + 3.2 * u + g, 18.25), rot(pi) @ roll(g), teks, 1.95, .9, k, 199, EMAS, r=.08)
    rakyat(m, t, 14, 23.)
    rng = np.random.default_rng(8)
    for j in range(50):
        y = (rng.uniform(0, 9) - 1.4 * t) % 9
        m.ball(V(rng.uniform(-6, 6) + .4 * sin(t * 2 + j), y, rng.uniform(17.5, 24)), (.12, .02, .08), (230, 232, 133)[j % 3], R=rot(t * 3 + j) @ tilt(t * 4 + j), n=6, m=4)


ADEGAN = dict(hook=s_hook, loop=s_hook, putri=s_putri, putri2=s_putri, mundur=s_mundur, tahun=s_tahun, khan=s_khan, armada=s_armada, hukum=s_hukum, pintu=s_pintu, takhta=s_takhta, berontak=s_berontak,
              bukit=s_bukit, sedikit=s_sedikit, gila=s_gila, nyerah=s_nyerah, bantu=s_bantu, setuju=s_setuju, serbu=s_serbu, tembok=s_tembok, jam=s_jam, menang=s_menang, nagih=s_nagih, upeti=s_upeti,
              kamu=s_kamu, pilih=s_pilih, tunggu=s_pilih, senyum=s_senyum, senjata=s_senjata, sampai=s_sampai, hening=s_hening, serang=s_serang, kejar=s_kejar, kalah=s_kalah, lahir=s_lahir,
              majapahit=s_majapahit, tanya=s_tanya)


def animate(m, t):
    ADEGAN[m.shot](m, t)
