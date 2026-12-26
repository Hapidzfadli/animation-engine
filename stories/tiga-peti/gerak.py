"""Tiga Peti Raja: tokoh, buaya, ayam, dan semua aksi. Fungsi murni terhadap detik narasi."""
from math import pi, sin, cos, exp, atan2

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec, pose
from engine.core import V, rot, roll, tilt, up, ease, eye3

import istana as G
from istana import (SC, PX, PY, PZ, GX, GZ, BALOK, OBOR, BALIK, BULU, plang, peti, buaya, ciprat, tebar, debu, cetak, pindah,
                    ayam_t, surat_t, koin_t, bulu_t, petikecil_t, tempat)
from bahan import rbox, fit, KREM, HITAM, KROM, KAYU, KUNING, MERAH, BESI, EMAS, TULIS
from busana import shell, ring, collar, suit, belt, mustache, body

KULIT = '#fffefa'
LENGTH = 65.0


def orang(n, gaya, baju, rambut='#1a1423', topi=None, ex='smile'):
    kw = dict(hair=rambut, cheek='#ffb1ad', expression=ex)
    if topi:
        kw['hat'] = topi
    return CharacterSpec(n, gaya, KULIT, baju, baju, **kw)


KEBUN = orang('Kebun', 'plain', '#f2f0db')
RAJA = orang('Raja', 'plain', '#c7122b')
KAWAL1 = orang('Kawal1', 'plain', '#1f5cdb')
KAWAL2 = orang('Kawal2', 'plain', '#1f5cdb')
BADUT = orang('Badut', 'plain', '#f5338c')
KOKI = orang('Koki', 'plain', '#f7faff')
DAYANG = orang('Dayang', 'curl', '#fa5c80', '#3a2016')
MENTERI = orang('Menteri', 'swept', '#1a805c', '#8a8590')
DOK1 = orang('Dok1', 'plain', '#382166')
DOK2 = orang('Dok2', 'swept', '#382166', '#8a8590')
DOK3 = orang('Dok3', 'curl', '#382166', '#2b1830')
CAST = (KEBUN, RAJA, KAWAL1, KAWAL2, BADUT, KOKI, DAYANG, MENTERI, DOK1, DOK2, DOK3)
NAMA = {s.name: s for s in CAST}
BAJU = dict(Kebun=(243, 249), Raja=(240, 240), Kawal1=(247, 248), Kawal2=(247, 248), Badut=(241, 241), Koki=(242, 248), Dayang=(244, 244),
            Menteri=(245, 248), Dok1=(250, 250), Dok2=(250, 250), Dok3=(250, 250))
UKURAN = dict(Kebun=1.05, Raja=1.36, Kawal1=1.16, Kawal2=1.2, Badut=.95, Koki=1.12, Dayang=.98, Menteri=1.08, Dok1=1.02, Dok2=1.12, Dok3=.96)

RJ = V(5.7, PY, -2.3)                                             # tempat raja di panggung
KIRI = dict(Menteri=(-1.9, 13.2), Koki=(-3.1, 12.7), Kawal1=(-4.3, 13.3))
KANAN = dict(Badut=(1.9, 13.0), Dayang=(3.0, 12.6), Kawal2=(4.3, 13.3))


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


# ------------------------------------------------------------------ penutup kepala dan pakaian
def mahkota(m, hd, H):
    m.shape(hd, [.44, .5, .5, .47], [.26, .27, .4, .42], EMAS, R=H, n=33)
    m.ball(hd + H @ V(0, .5, 0), (.4, .26, .4), MERAH, R=H, n=21, m=11)
    for j in range(8):
        a = j * pi / 4
        p = hd + H @ V(.47 * sin(a), .4, .47 * cos(a))
        q = hd + H @ V(.54 * sin(a), .72, .54 * cos(a))
        m.shape(p, [.13, .01], [0, .32], EMAS, R=H @ rot(a) @ tilt(.2), n=7, depth=.5)
        m.ball(q, .06, KREM, n=9, m=7)
        m.ball(hd + H @ V(.5 * sin(a), .335, .5 * cos(a)), .05, (205, 206)[j % 2], n=9, m=7)


def caping(m, hd, H):
    m.shape(hd, [.98, 1.0, .55, .2, .01], [.2, .23, .52, .78, .88], 251, R=H, n=41)
    m.shape(hd, [.96, .3], [.19, .4], 251, R=H, n=33)


def helm(m, hd, H, k=252):
    m.shape(hd, [.53, .55, .53, .42, .2, .01], [.06, .2, .4, .58, .68, .7], k, R=H, n=33)
    m.shape(hd, [.6, .62, .6], [.14, .18, .22], EMAS, R=H, n=33)
    m.rod(hd + H @ V(0, .66, 0), hd + H @ V(0, .86, 0), .06, EMAS, n=9)
    for j in range(5):
        m.ball(hd + H @ V(0, .98 - .05 * j * j * .5, -.06 - .15 * j), (.1, .17, .15), 230, R=H, n=11, m=7)


def kuncung(m, hd, H, t):
    """Topi badut tiga cabang berlonceng."""
    m.shape(hd, [.52, .54, .5, .3], [.12, .2, .42, .58], 241, R=H, n=31)
    for j, (x, z) in enumerate(((-1, 0), (1, 0), (0, -1))):
        q = hd + H @ V(.16 * x, .46, .16 * z)
        for i in range(1, 7):
            u = i / 6
            w = .05 * sin(t * 7 + j * 2 + u * 2)
            p = hd + H @ V((.16 + .66 * u) * x + w, .46 + .5 * sin(u * 2.7), (.16 + .66 * u) * z)
            m.rod(q, p, .2 * (1 - .7 * u), (230, 233, 232)[j], n=9)
            q = p
        m.ball(q, .09, EMAS, n=11, m=9)


def toque(m, hd, H):
    m.shape(hd, [.47, .48, .46], [.24, .28, .62], 242, R=H, n=31)
    for j in range(7):
        a = j * 2 * pi / 7
        m.ball(hd + H @ V(.3 * cos(a), .82, .3 * sin(a)), (.28, .26, .28), 242, R=H, n=13, m=9)
    m.ball(hd + H @ V(0, .95, 0), (.34, .22, .34), 242, R=H, n=13, m=9)


def toga(m, hd, H, t):
    m.shape(hd, [.5, .51, .46], [.2, .26, .46], 250, R=H, n=29)
    m.box(hd + H @ V(0, .52, 0), (1.25, .07, 1.25), 250, R=H @ rot(pi / 4))
    a = hd + H @ V(0, .57, 0)
    b = hd + H @ V(.62, .56, .3)
    c = b + V(.05 * sin(t * 6), -.42, 0)
    m.rod(a, b, .025, EMAS, n=5)
    m.rod(b, c, .025, EMAS, n=5)
    m.shape(c, [.02, .06, .08], [0, -.06, -.2], EMAS, n=9)
    m.ball(a, .05, EMAS, n=9, m=7)


def kacamata(m, hd, H, k=HITAM):
    for s in (-1, 1):
        pts = [hd + H @ V(.17 * s + .135 * cos(a), .0 + .125 * sin(a), .485) for a in np.linspace(0, 2 * pi, 13)]
        for p, q in zip(pts, pts[1:]):
            m.rod(p, q, .02, k, n=5)
    m.rod(hd + H @ V(-.04, 0, .5), hd + H @ V(.04, 0, .5), .018, k, n=5)


def keringat(m, t, hd, H, n=3):
    for j in range(n):
        u = (t * 1.5 + j / n) % 1
        d = -1 if j % 2 else 1
        p = hd + H @ V(d * (.5 + .26 * u), .3 + .1 * j + .25 * u - .75 * u * u, .2)
        m.ball(p, V(.06, .09, .06) * (1 - .5 * u), 231, n=9, m=7)


def tokoh(m, t, spec, o, yaw=0., tangan=None, feet=None, pid=0, wide=.24, naik=0., basah=0, sc=None, kaki=None, bayang=True, tombak=True, **kw):
    """Tokoh lengkap. tangan = dua titik di ruang tokoh sebelum skala (None = gerak biasa)."""
    o = np.asarray(o, float)
    A = rot(yaw)
    i = CAST.index(spec)
    n = spec.name
    sc = UKURAN[n] if sc is None else sc
    w = t * 1.9 + i * 1.3
    biasa = [(d * (.52 + .03 * sin(w)), 1.5 + .05 * sin(w * 1.3 + d), .2 + .06 * sin(w + d)) for d in (-1, 1)]
    if n.startswith('Kawal') and tombak:
        biasa[1] = (.72, 1.75, .3)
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
    atas, bawah = BAJU[n]
    if n == 'Raja':
        shell(m, hip, B, 240, .0, 1.0, 1.12, n=9)
        m.shape(hip, [.01, .38, .49, .52, .46, .3], [-.1, -.04, .12, .36, .62, .8], 240, R=B, depth=1.02)
        for h, r in ((1.0, .5), (.9, .56)):                      # kerah bulu putih
            for j in range(13):
                a = j * 2 * pi / 13
                m.ball(hip + B @ V(r * sin(a), h, r * .82 * cos(a)), (.13, .11, .13), KREM, n=9, m=7)
        belt(m, hip, B, EMAS, HITAM)
        g = []                                                   # jubah berkibar
        for u in np.linspace(0, 1, 7):
            g.append([hip + B @ V(x * (.42 + .42 * u), .95 - 2.05 * u, -.3 - .42 * u + .09 * u * sin(5 * x + t * 4) - .1 * (1 - x * x) * u) for x in np.linspace(-1, 1, 9)])
        g = np.array(g)
        m.add(g, MERAH, closed=False)
        m.add(g[:, ::-1], 240, closed=False)
        mahkota(m, hd, H)
        for s in (-1, 1):                                        # kumis dan alis putih
            m.ball(hd + H @ V(.13 * s, -.15, .46), (.17, .06, .06), 242, R=H @ roll(-.35 * s))
            m.ball(hd + H @ V(.17 * s, .21, .44), (.12, .035, .04), 147 + 13, R=H @ roll(.2 * s))
        m.ball(hd + H @ V(0, -.47, .3), (.24, .25, .15), 242, R=H)
    else:
        shell(m, hip, B, atas, .3, 1.02, 1.09, n=9)
        shell(m, hip, B, bawah, .0, .32, 1.1, n=7)
    if n == 'Kebun':
        caping(m, hd, H)
        m.box(body(hip, B, 0, .5, .015), (.42, .4, .04), 249, R=B)
        for s in (-1, 1):
            m.rod(body(hip, B, .17 * s, .68, .02), hip + B @ V(.2 * s, 1.04, .12), .04, 249, n=7)
            m.ball(body(hip, B, .17 * s, .67, .04), .035, EMAS, n=9, m=7)
        m.shape(hip, [.1, .1], [.25, .3], 249, R=B, n=5)
    elif n.startswith('Kawal'):
        helm(m, hd, H)
        belt(m, hip, B, EMAS)
        collar(m, hip, B, EMAS, .09)
        for s in (-1, 1):
            m.ball(hip + B @ V(.36 * s, .93, 0), (.19, .1, .19), EMAS, R=B, n=15, m=9)
        if tombak:
            h = hands[1]
            m.rod(h - up * 1.6, h + up * 2.2, .045, KAYU, n=8)
            m.shape(h + up * 2.2, [.05, .17, .01], [0, .18, .62], KROM, n=9, depth=.4)
            m.ball(h + up * 2.12, (.13, .12, .13), 230, n=9, m=7)
    elif n == 'Badut':
        kuncung(m, hd, H, t)
        for j in range(8):
            a = j * pi / 4
            m.shape(hip + B @ V(.3 * sin(a), 1.0, .27 * cos(a)), [.13, .01], [0, .26], (232, 230)[j % 2], R=B @ rot(a) @ tilt(1.9), n=5)
        m.ball(hd + H @ V(0, -.05, .5), .085, 205, n=13, m=9)
    elif n == 'Koki':
        toque(m, hd, H)
        for s in (-1, 1):
            for h in (.45, .62, .79):
                m.ball(body(hip, B, .1 * s, h, .02), .032, EMAS, n=9, m=7)
        ring(m, hip, B, MERAH, .9, 1.0, 1.16)
        mustache(m, hd, H)
    elif n == 'Dayang':
        m.shape(hip, [.62, .56, .46, .4], [-.62, -.3, .05, .34], 244, R=B, depth=.95)
        m.ball(hd + H @ V(0, .62, -.1), (.24, .22, .24), 189, R=H)
        m.shape(hd, [.52, .53, .5], [.3, .36, .42], EMAS, R=H, n=29)
        collar(m, hip, B, KREM, .08)
    elif n == 'Menteri':
        m.shape(hd, [.74, .76, .74], [.27, .3, .33], HITAM, R=H, n=33)
        m.shape(hd, [.46, .48, .52, .01], [.3, .5, 1.1, 1.11], HITAM, R=H, n=33)
        m.shape(hd, [.475, .485], [.34, .48], EMAS, R=H, n=33)
        collar(m, hip, B, KREM, .1)
        mustache(m, hd, H)
        for h in (.4, .6, .8):
            m.ball(body(hip, B, 0, h, .02), .035, EMAS, n=9, m=7)
    elif n.startswith('Dok'):
        toga(m, hd, H, t)
        kacamata(m, hd, H, MERAH if n == 'Dok3' else HITAM)
        m.shape(hip, [.52, .48, .42, .4], [-.7, -.3, .05, .34], 250, R=B, depth=.95)
        collar(m, hip, B, EMAS, .1)
        for s in (-1, 1):
            m.box(body(hip, B, .12 * s, .62, .02), (.09, .62, .03), EMAS, R=B @ roll(-.12 * s))
    if basah:
        keringat(m, t, hd, H, basah)
    if sc != 1.:
        for a in m.v[n0:]:
            a[:, :3] = o + (a[:, :3] - o) * sc
        m.contacts[c0:] = [(*c[:3], *(o + (np.asarray(q) - o) * sc for q in c[3:])) for c in m.contacts[c0:]]
        m.soles[s0:] = [tuple(o + (np.asarray(q) - o) * sc for q in c) for c in m.soles[s0:]]
        hd = o + (hd - o) * sc
    return hd, H


def gantung(m, t, h, yaw=0., ayun=(0., 0.), tangan=None, tendang=1., basah=3, at=None, **kw):
    """Tukang kebun digantung tali di pinggang; h = tinggi telapak kaki. ayun = (maju, samping) dalam radian."""
    n0, s0 = len(m.v), len(m.soles)
    o = V(GX, h, GZ) if at is None else np.asarray(at, float)
    A = rot(yaw)
    f = []
    for d in (-1, 1):
        k = sin(t * 11 + d * 1.5) * tendang
        f.append((o + A @ V(.22 * d, .12 + .16 * abs(k), .38 * k), None, A @ tilt(.5 * k)))
    if tangan is None:
        q = t * 13
        tangan = [(d * (.95 + .1 * sin(q)), 2.15 + .42 * sin(q + d * 1.2), .28 + .2 * cos(q)) for d in (-1, 1)]
    kw.setdefault('lean', .16)
    hd, H = tokoh(m, t, KEBUN, o, yaw, tangan, feet=f, bayang=False, basah=basah, **kw)
    s = UKURAN['Kebun']
    B = A @ roll(kw.get('bank', 0.)) @ tilt(kw['lean'])
    hip = o + V(0, (1.36 + kw.get('bob', 0.)) * s, 0)
    for j in range(3):
        m.shape(hip, [.41 * s, .45 * s, .41 * s], [(.2 + .09 * j) * s, (.245 + .09 * j) * s, (.29 + .09 * j) * s], 165, R=B, depth=.92, n=25)
    a = hip + B @ V(0, .34, -.44) * s
    b = hd + A @ V(0, .3, -1.02)
    m.rod(a, b, .075, 165, n=9)
    m.rod(b, V(o[0], BALOK, o[2]) + A @ V(0, 0, -.5), .075, 165, n=9)
    m.ball(a, .15, 165)
    ps = V(o[0], BALOK, o[2])
    R = roll(ayun[1]) @ tilt(ayun[0])
    pindah(m, n0, V(0, 0, 0), R, 1., ps)
    m.soles[s0:] = [tuple(ps + R @ (np.asarray(q) - ps) for q in c) for c in m.soles[s0:]]
    return ps + R @ (hd - ps), R @ H


# ------------------------------------------------------------------ benda bergerak yang selalu ada
def ayam(m, p, yaw=0., kepak=0, s=1., halus=True, R=None):
    cetak(m, ayam_t(int(kepak) % 4, halus), np.asarray(p, float), rot(yaw) if R is None else R, s)


def api(m, t):
    for i, p in enumerate(OBOR):
        for j in range(4):
            u = (t * 1.9 + j / 4 + i * .37) % 1
            c = V(*p) + V(.07 * sin(t * 9 + j * 2 + i), .05 + .85 * u, .07 * cos(t * 8 + j + i))
            m.ball(c, V(.27, .36, .27) * (1 - .8 * u), 178 if j % 2 else 195, n=9, m=7)


def buaya_santai(m, t, n=2, kec=()):
    """Buaya berenang: punggung dan mata di atas air."""
    for i in range(n):
        if i in kec:
            continue
        a = t * (.55 if i == 0 else -.45) + i * 2.6
        p = V(2.0 * cos(a), -.42 + .05 * sin(t * 2 + i), 4.8 + 1.7 * sin(a))
        y = atan2(-sin(a) * 2.0, cos(a) * 1.7) + (pi if i else 0)
        buaya(m, p, rot(y) @ tilt(-.05), .12 + .1 * max(0., sin(t * 3 + i)), t, s=.62)


def lompat(m, t, t0, x=0., z=5.4, yaw=0., puncak=.75, s=1., tahan=0.):
    """Buaya menerkam tegak dari air: mulut menganga lalu mengatup di puncak (t0+.34)."""
    d = t - t0
    if d < -.02 or d > .95 + tahan:
        return False
    u = min(d, .34) / .34 if d < .34 + tahan else 1 - (d - .34 - tahan) / .6
    y = -4.4 + (puncak + 4.4) * (1 - (1 - max(0., u)) ** 2.2)
    mulut = 1.5 * ease(0., .16, d) * (1 - ease(.3, .37, d))
    buaya(m, V(x, y, z), rot(yaw) @ tilt(-1.32 + .1 * sin(d * 9)), mulut + .04, t, s=s)
    ciprat(m, V(x, -.5, z), d + .02, 40, 1.05, seed=int(abs(t0) * 10))
    ciprat(m, V(x, -.5, z), d - .7 - tahan, 26, .8, seed=7)
    return True


def tiga(m, t, buka=(0, 0, 0), emas=0, geser=None, angkat=(0, 0, 0), getar=(0, 0, 0), no=True, tanpa=()):
    for i in range(3):
        if i in tanpa:
            continue
        p = V(PX[i], PY + angkat[i], PZ) if geser is None else V(geser[i][0], PY + angkat[i], geser[i][1])
        R = rot(0 if geser is None else geser[i][2]) @ roll(.05 * getar[i] * sin(t * 47 + i))
        peti(m, p, 0, buka[i], str(i + 1) if no else '', emas=(i == emas), t=t, R=R)


def raja(m, t, o=RJ, yaw=-.35, **kw):
    kw.setdefault('expression', 'smile')
    return tokoh(m, t, RAJA, o, yaw, wide=.32, **kw)


def pengawal(m, t, pid=0, kec=(), **kw):
    for sp, x, z, y in ((KAWAL1, -6.1, -3.6, .3), (KAWAL2, 3.2, -4.95, 0.)):
        if sp.name not in kec:
            k = dict(kw)
            tokoh(m, t, sp, V(x, PY, z), y, pid=pid, **k)


def penonton(m, t, pid, sorak=0., wajah='surprised', kec=()):
    """Penonton di sisi depan aula, menghadap panggung."""
    for d in (KIRI, KANAN):
        for n, (x, z) in d.items():
            if n in kec or n.startswith('Kawal'):
                continue
            i = CAST.index(NAMA[n])
            h = [(q * .7, 2.2 + .35 * sin(t * 12 + i + q), .4) for q in (-1, 1)] if sorak else None
            tokoh(m, t, NAMA[n], V(1.9 * x, 0, z - .5), yaw_to((1.9 * x, z), (0, 0)), h, pid=pid, expression=wajah, naik=.3 * sorak * abs(sin(t * 6 + i)), tombak=False)


def papan_turun(m, t, t0, p, teks, w, h, k, kt=199, tinggi=6., miring=0.):
    d = t - t0
    if d < 0:
        return
    y = tinggi * exp(-9 * d) * cos(15 * d)
    A = roll(miring + .14 * exp(-3 * d) * sin(11 * d))
    c = np.asarray(p, float) + up * y
    for s in (-1, 1):
        m.rod(c + A @ V(s * w * .38, h * .4, 0), c + V(s * w * .38, 14, 0), .035, HITAM, n=6)
    plang(m, c, A, teks, w, h, k, kt, KREM, r=.1)


def panah(m, p, t, s=1., k=207):
    """Panah besar menunjuk ke bawah, memantul."""
    y = .18 * abs(sin(t * 7))
    q = np.asarray(p, float) + up * y
    m.shape(q, [.01, .42 * s, .16 * s, .16 * s, .01], [0, .5 * s, .5 * s, 1.1 * s, 1.1 * s], k, n=4, depth=.5)


# ------------------------------------------------------------------ adegan
AWAL = ('hook', 'jatuh')


def tinggi_awal(q):
    """Tinggi gantungan sekitar detik nol (q bisa negatif: ekor video)."""
    h = 2.35 + .12 * sin(q * 5)
    if q < -.95:
        return h + 3.65 * (1 - ease(-1.6, -.95, q) ** 1.6)
    return h - .85 * exp(-4.2 * (q + .95)) * sin(10.5 * (q + .95))


def pembuka(m, q):
    t = q
    api(m, q + 65)
    tiga(m, q)
    lompat(m, q, -.16, .5, 6.1, -.95, puncak=.55, s=1.08)
    lompat(m, q, 1.0, -.6, 5.8, .95, puncak=.95, s=1.08)
    lompat(m, q, 1.95, .1, 5.5, 0., puncak=1., s=1.08)
    h = tinggi_awal(q)
    dekat = max(bump(q, -.05, .5), bump(q, 1.1, 1.7))
    gantung(m, q, h + .35 * dekat, .18 * sin(q * 3.1), (.03 * sin(q * 2.4), .05 * sin(q * 2.9)), tendang=1.4,
            expression='surprised', nod=.12, bob=-.12 * dekat, basah=4)
    raja(m, q, tangan=((-.5, 2.0 + .1 * sin(q * 14), .6), (.4, 1.6, .6)), pid=None, bob=.05 * abs(sin(q * 9)), nod=-.1)
    for sp, x, z, y in ((KAWAL1, -6.1, -3.6, .3), (KAWAL2, 3.2, -4.95, 0.)):
        tokoh(m, q, sp, V(x, PY, z), y, pid=None, expression='surprised')


SUMBU = V(0, 0, 0)


RNG = np.random.default_rng(21)
BARA = np.column_stack([RNG.uniform(-9, 9, 90), RNG.uniform(0, 9, 90), RNG.uniform(-6, 20, 90), RNG.uniform(.5, 1.4, 90), RNG.uniform(0, 6.28, 90), RNG.uniform(.022, .05, 90)])


def bara(m, t):
    """Bara api dan debu emas naik pelan; di gudang ikut pindah tempat."""
    o = SC if m.shot in GUDANG else V(0, 0, 0)
    for j, (x, y, z, v, f, r) in enumerate(BARA):
        p = V(x + .5 * sin(t * v + f), (y + t * v) % 9 + .2, z + .4 * cos(t * v * .8 + f))
        m.ball(o + p, V(1, 1.5, 1) * r * (.75 + .25 * sin(t * 9 * v + f)), 178 if j % 3 else 195, n=6, m=4)


def animate(m, t):
    s = m.shot
    bara(m, t if t < 32 or s not in AWAL else t - LENGTH)
    if s in AWAL:
        return pembuka(m, t if t < 32 else t - LENGTH)
    if s in GUDANG:
        return GUDANG[s](m, t)
    api(m, t)
    ADEGAN[s](m, t)


def a_mulut(m, t):
    """Dari dalam mulut buaya: gigi membingkai mangsa."""
    tiga(m, t)
    u = ease(1.85, 2.7, t)
    k = .5 + .5 * sin(t * 2 * pi * 1.4)
    tutup_ = ease(3.22, 3.46, t)
    e = np.array(MULUT)
    arah = V(0, 3.9, 4.6) - e
    d = arah / np.linalg.norm(arah)
    A = rot(atan2(d[0], d[2])) @ tilt(-np.arcsin(d[1]))
    r = 1.62 - .1 * k - .85 * tutup_ + .25 * (1 - u)
    for sg in (-1, 1):                                           # gusi dan gigi atas-bawah
        for j in range(-4, 5):
            a = j * .27
            z = 2.35 * cos(a) + .35
            x = 1.72 * sin(a) * 1.05
            g = e + A @ V(x, sg * r, z)
            m.ball(g, (.36, .3, .32), 192, R=A, n=13, m=9)
            m.shape(g - A @ V(0, sg * .12, 0), [.21, .18, .01], [0, .2, .62 + .1 * (j % 2)], 193, R=A if sg < 0 else A @ tilt(pi), n=13)
    g = np.array([[e + A @ V(x * (.55 - .1 * v), -.98 * r - .1 * (1 - x * x) + .12 * sin(t * 9 + v * 3) * v, .5 + 1.75 * v) for x in np.linspace(-1, 1, 11)] for v in np.linspace(0, 1, 9)])
    m.add(g, 192, .5, closed=False)
    m.add(g[:, ::-1], 192, .5, closed=False)
    for j in range(5):                                           # air liur
        x = -.8 + .4 * j
        L = .3 + .25 * abs(sin(t * 3 + j))
        m.rod(e + A @ V(x, r - .55, 2.2), e + A @ V(x, r - .55 - L, 2.2), .025, 231, n=5)
        m.ball(e + A @ V(x, r - .58 - L, 2.2), .05, 231, n=8, m=6)
    gantung(m, t, 2.45 - .25 * tutup_, .1 * sin(t * 5), (.03 * sin(t * 4), .05 * sin(t * 3.4)), tendang=1.6, expression='surprised', nod=.34, basah=4, bob=-.15 * k)


def putaran(t):
    """Sudut putar tali saat memilih sambil merem."""
    return float(np.interp(t, (3.5, 6.3), (0, 1))) ** .7 * 6 * pi


def a_merem(m, t):
    tiga(m, t)
    buaya_santai(m, t)
    raja(m, t, pid=10, tangan=((-.35, 1.9, .65), (.35, 1.9, .65)), bob=.06 * abs(sin(t * 9)))
    pengawal(m, t, 10, expression='smile')
    u = ease(3.5, 6.2, t)
    y = 5 * 2 * pi * (1 - (1 - u) ** 1.8)
    a = .045 * (1 - u) + .015
    b = .25 * sin(t * 14) * (1 - ease(5.6, 6.1, t))
    gantung(m, t, 2.6, y, (a * sin(t * 3), a * cos(t * 3)), ((-.75, 1.75, .3), (.45 + .1 * b, 2.2 + b, 1.0)), tendang=.5,
            expression='blink', nod=-.05, basah=2, bank=.12 * (1 - u))


JATUH = (8.12, 8.32, 8.56)


def a_aturan(m, t):
    buaya_santai(m, t)
    gantung(m, t, 2.6 + 4.4 * ease(6.6, 7.5, t), pi + .3 * sin(t * 2), (.03 * sin(t * 2.6), .05 * sin(t * 2)), tendang=.6, expression='surprised')
    ang = [mendarat(t, a, 11.) for a in JATUH]
    tiga(m, t, angkat=ang, buka=[.12 * bump(t, a, a + .3) for a in JATUH])
    for i, a in enumerate(JATUH):
        debu(m, V(PX[i], PY, PZ), t - a, 1.7, seed=i)
    loncat = [bump(t, a, a + .28) for a in JATUH]
    u = ease(7.78, 8.14, t)                                       # raja pidato di tengah, lalu melompat menghindari peti
    k = sin(t * 8)
    y = 1.5 * sin(pi * u) if u < 1 else .28 * max(loncat[1:])
    raja(m, t, V(.1 + 4.2 * u, PY, -1.9 - .2 * u), yaw=.12 * k if u <= 0 else -.35 * u, kaki=0. if u <= 0 else None, pid=20 if u <= 0 else 26, naik=y, bob=.06 * abs(k) * (u <= 0),
         tangan=((-.95, 2.1 + .35 * k, .45), (.95, 2.1 - .35 * k, .45)) if u <= 0 else ((-.85, 2.7, .3), (.85, 2.7, .3)), expression='smile' if t < 7.7 else 'surprised')
    pengawal(m, t, 20, naik=.22 * max(loncat), expression='surprised')


def a_isi(m, t):
    """Tutup dibanting terbuka bergiliran: emas, ayam, ayam."""
    b = [ease(a, a + .14, t) * (1 - ease(12.0, 12.12, t)) for a in (9.9, 10.72, 11.35)]
    tiga(m, t, buka=b, no=False, angkat=[.25 * bump(t, a, a + .3) for a in (9.9, 10.72, 11.35)], getar=[(a - .5 < t < a) * 1. for a in (9.9, 10.72, 11.35)])
    tebar(m, koin_t(), V(PX[0], PY + 1.3, PZ + .2), t - 9.95, 42, .95, 1, s=1.3, lantai=PY)
    for i, a in ((1, 10.76), (2, 11.39)):
        d = t - a
        if d > 0:
            y = 1.15 + 2.5 * d * 1.6 - 5.2 * d * d if d < .75 else .2
            y = max(y, .9) if t < 12.02 else .9 - 3 * (t - 12.02)
            if y > .6:
                ayam(m, V(PX[i], PY + y, PZ + .1), .3 * sin(t * 9), t * 14 if y > 1.1 else 0, 1.35)
            tebar(m, bulu_t(), V(PX[i], PY + 1.5, PZ + .2), d, 16, .75, i + 3, seret=1.5, s=1.4)
    raja(m, t, V(6.1, PY, -3.4), pid=30)
    tokoh(m, t, KAWAL1, V(-5.6, PY, -4.0), .5, pid=30, expression='surprised' if t > 9.9 else 'neutral', naik=.2 * bump(t, 9.95, 10.3))
    if t > 9:
        gantung(m, t, 6.6, pi, (.02 * sin(t * 3), .04 * sin(t * 2)), expression='surprised', tendang=.5)


def a_acak(m, t):
    """Dari atas: peti diputar-putar pengawal."""
    u = np.clip((t - 12.1) / .78, 0, 1)
    g = []
    a = 4 * pi * ease(0, 1, u)
    w = min(1., 2.4 * sin(pi * u))
    for i in range(3):
        b = a + pi - i * pi / 1.5 + (0, pi / 6, pi / 3)[i] * 0
        g.append((PX[i] * (1 - w) + 2.15 * cos(b) * w, PZ + 1.45 * sin(b) * w, w * a * .5))
    tiga(m, t, geser=g)
    for i in range(3):
        for j in range(6):
            q = (t * 5 + j / 6 + i * .3) % 1
            m.ball(V(g[i][0] - .4 + .3 * j - .6, PY + .1 + .3 * q, g[i][1] + 1.0), .002 + .22 * (1 - q) * bump(t, 12.1, 12.95), 159, n=8, m=6)
    for sp, d in ((KAWAL1, -1), (KAWAL2, 1)):
        w = V(5.4 * d, PY, PZ + .5)
        tokoh(m, t, sp, w, -d * pi / 2, ((-.45, 1.5 + .2 * sin(t * 20), 1.0), (.45, 1.5 - .2 * sin(t * 20), 1.0)), pid=40, lean=.35, tombak=False, expression='determined')


def a_pilih(m, t):
    k = ease(13.3, 13.46, t)
    tiga(m, t, angkat=(.22 * bump(t, 13.44, 13.75), 0, 0))
    buaya_santai(m, t)
    a = -.42 * k
    gantung(m, t, 2.45, pi - .36, (.05 * sin(t * 3), .05 * sin(t * 2.2)), ((-.8, 1.7, .3), (.35, 2.2 + .22 * (1 - k) * sin(t * 12), 1.05)), tendang=.8,
            expression='blink' if t < 13.44 else 'determined', nod=.18)
    if t > 13.42:
        panah(m, V(PX[0], PY + 1.65, PZ), t, .7 * ease(13.42, 13.55, t))
    penonton(m, t, 50, sorak=float(t > 13.45))


def a_senyum(m, t):
    tiga(m, t)
    gigi = ease(14.6, 14.8, t)
    hd, H = raja(m, t, pid=60, yaw=-.1, tangan=((-.5, 1.7, .6), (.3 + .08 * sin(t * 9), 2.32 + .06 * sin(t * 9), .62)), nod=.08 - .1 * gigi, turn=.22 * sin(t * 1.9), bank=.05 * gigi, expression='smile')
    if gigi > 0:                                                 # kilau gigi emas
        c = hd + H @ V(.24, -.2, .66)
        for j in range(4):
            r = .004 + .24 * bump(t, 14.65, 15.35) * (1 if j % 2 else .55)
            d = V(cos(j * pi / 4 + t), sin(j * pi / 4 + t), 0) * r
            m.rod(c - d, c + d, .025, 195, n=6)
    pengawal(m, t, 60, expression='squint', turn=.4)


def a_buka(m, t):
    """Raja membuka peti tiga pelan-pelan."""
    b = .1 * ease(15.8, 16.3, t) + .12 * ease(16.4, 16.9, t)
    tiga(m, t, buka=(0, 0, b), getar=(0, 0, ease(16.1, 16.9, t)))
    raja(m, t, V(5.35, PY, -2.75), -.75, pid=70, tangan=((-.35, 1.7 + b * 1.4, 1.02), (.5, 1.9, .5)), lean=.22, turn=-.3, expression='smile')
    tokoh(m, t, KAWAL2, V(3.5, PY, -4.75), -.1, ((-.5, 1.7, .5), None), pid=70, lean=.3 * ease(15.9, 16.7, t), nod=.25, expression='squint' if t < 16.6 else 'surprised')
    tokoh(m, t, KAWAL1, V(-6.1, PY, -3.6), .6, pid=70, turn=.3)
    gantung(m, t, 2.5, pi, (.03 * sin(t * 3), .04 * sin(t * 2)), expression='surprised', tendang=.5)


def a_ayam(m, t):
    d = t - 17.1
    b = .22 + .78 * ease(17.08, 17.18, t)
    tiga(m, t, buka=(0, 0, b), angkat=(0, 0, .3 * bump(t, 17.1, 17.4)))
    q = np.clip(d / .26, 0, 1)
    muka = V(3.35, PY + 3.55, -4.0)
    p = V(PX[2], PY + 1.2, PZ) * (1 - q) + muka * q + up * .7 * sin(pi * q)
    ayam(m, p, pi if d > .26 else pi * q, t * 16, 1.6, R=rot(.3 * sin(t * 25)) @ tilt(-.25))
    tebar(m, bulu_t(), V(PX[2], PY + 1.8, PZ), d, 34, 1.05, 5, seret=1.3, s=1.9)
    g = ease(17.34, 17.5, t)
    tokoh(m, t, KAWAL2, V(3.5, PY, -4.85), 0, ((-.75, 2.6 + .4 * sin(t * 24), .6 * g), (.75, 2.6 - .4 * sin(t * 24), .6 * g)), pid=None, lean=-.22 * g, bank=.16 * g * sin(t * 15),
          feet=[(V(3.5 + .25 * j, PY + .3 * g * max(0., j * sin(t * 13)), -4.85), None) for j in (-1, 1)], tombak=False, expression='surprised')
    raja(m, t, V(5.6, PY, -2.6), -.5, pid=80, bob=.09 * abs(sin(t * 12)), tangan=((-.3, 1.6, .62), (.35, 1.6, .62)), lean=-.12, expression='smile')
    gantung(m, t, 2.5, pi, expression='surprised', tendang=1.)


def ayam3(m, t, yaw=0.):
    """Ayam peti tiga duduk santai di tepi peti yang terbuka."""
    ayam(m, V(PX[2], PY + .92 + .05 * abs(sin(t * 5)), PZ + .12), yaw + .5 * np.round(sin(t * 1.7) * 1.4) / 1.4, 0, 1.35)


def a_tawar(m, t):
    u = ease(18.5, 19.4, t)
    tiga(m, t, buka=(0, 0, 1), angkat=(0, .16 * bump(t, 20.18, 20.5), 0))
    ayam3(m, t)
    buaya_santai(m, t)
    R = Route([(18.0, 5.6, -1.75), (19.75, 1.75, -1.55)], PY)
    if t < R.t1 - .02:
        ph = float(np.interp(t, R.ts, R.s)) / .95
        c = cos(ph * pi)
        tokoh(m, t, RAJA, R.pos(t), R.heading(t), [(.55 * d, 1.6, .1 + d * c * .5) for d in (-1, 1)], feet=R.gait(t, idbase=2300), lean=.08, bob=.08 * sin(ph * pi) ** 2, turn=.6, expression='smile')
    else:
        v = ease(19.75, 20.05, t)
        a = R.heading(R.t1 - .1)
        tokoh(m, t, RAJA, R.pos(99), a + (.12 - a) * v, ((-1.05, 1.9 + .1 * sin(t * 13), .1), (.45, 2.25, .8)), feet=planted(R.pos(99), .12, 2700, .32), turn=-.1, expression='smile', nod=.05)
    if t > 20.16:
        panah(m, V(PX[1], PY + 2.4, PZ), t, 1.15 * ease(20.16, 20.3, t), 206)
    pengawal(m, t, 90, turn=.3)
    gantung(m, t, 2.45, pi, (.03 * sin(t * 3), .05 * sin(t * 2)), tendang=.6, nod=.1, expression='surprised')


def a_duel(m, t):
    """Tatapan koboi: tukang kebun dan raja berhadapan, ayam lewat di tengah."""
    tiga(m, t, buka=(0, 0, 1))
    gantung(m, t, .95, pi - .55, (0, .012 * sin(t * 2)), at=V(0, .95, 2.55), tangan= ((-.6, 1.45, .2), (.6, 1.45, .2)), tendang=.12, turn=-.35, nod=0, lean=.05, basah=3, expression='squint')
    tokoh(m, t, RAJA, V(.0, PY, -1.05), .5, ((-.62, 1.5, .25), (.62, 1.5, .25)), pid=100, wide=.34, turn=.35, expression='squint')
    u = (t - 20.7) / 2.0
    ayam(m, V(5.9, .06 * abs(sin(t * 12)), -1.2 + 3.6 * u), 0, 0, 1.2)


def a_ribut(m, t):
    """Tarik tambang: kubu GANTI melawan kubu TETAP."""
    q = .55 * sin((t - 22.7) * 2 * pi * .72) + .1 * sin(t * 17)
    z = 14.
    tiga(m, t, buka=(0, 0, 1))
    m.rod(V(-7.4 + q, 1.75, z), V(7.4 + q, 1.75, z), .09, 165, n=9)
    m.box(V(q, 1.6, z), (.3, .8, .05), MERAH)
    for d, tim in ((-1, ('Menteri', 'Koki', 'Kawal1')), (1, ('Badut', 'Dayang', 'Kawal2'))):
        for j, n in enumerate(tim):
            x = d * (1.35 + 1.3 * j)
            i = CAST.index(NAMA[n])
            y = -d * pi / 2 * .72
            sc = UKURAN[n]
            A = rot(y)
            tarik = .5 + .5 * sin(t * 13 + i)
            hh = []
            for e in (-1, 1):
                w = V(x + q - d * (.55 + .42 * e * d * -1) * 1., 1.75, z) - V(x + q * .8, 0, z)
                hh.append(tuple(A.T @ w / sc))
            o = V(x + q * .8, 0, z)
            f = [(V(x + e * .5 + .3 * q, .12 * max(0., sin(t * 12 + i + e * 1.6)), z + .12 * e), None, rot(y)) for e in (-1, 1)]
            tokoh(m, t, NAMA[n], o, y, hh, feet=f, lean=-.34 - .12 * tarik, turn=.5 * d * (j != 0), nod=.1, bob=-.16, tombak=False, basah=2 * (j == 0),
                  expression='determined' if (i + int(t * 2)) % 3 else 'squint')
            debu(m, V(x + d * .6, 0, z), (t * 1.4 + j * .3) % 1 * .7, .5, 6, j)
        k, teks = (209, 'GANTI') if d < 0 else (205, 'TETAP')
        c = V(d * 1.95 + .3 * q, 5.35 + .12 * sin(t * 9 + d), z - .9)
        plang(m, c, roll(.06 * sin(t * 7 + d)), teks, 3.1, 1.15, k, 199, KREM, r=.1)
        for s in (-1, 1):
            m.rod(c + V(1.3 * s, -.5, -.1), V(d * 1.95 + 1.3 * s, 0, z - .9), .07, KAYU, n=8)
    raja(m, t, pid=110, bob=.05 * abs(sin(t * 10)), tangan=((-.7, 2.4, .4), (.7, 2.4, .4)))
    gantung(m, t, 2.7, .2 * sin(t * 4), (.03 * sin(t * 3), .06 * sin(t * 2)), expression='surprised')
    buaya_santai(m, t)


JEBRET = 27.58


def a_limapuluh(m, t):
    """Dua peti tersisa, badut menimbang 50:50; stempel raksasa menghantam."""
    jatuh = t > JEBRET
    d = t - JEBRET
    tiga(m, t, buka=(0, 0, 1), angkat=[.2 * bump(t, 24.85, 25.15), .2 * bump(t, 25.02, 25.35), 0] if t < 26 else [.3 * bump(t, JEBRET, JEBRET + .35)] * 2 + [0])
    ayam3(m, t)
    x = -1.1
    g = .22 * sin((t - 25.4) * 2 * pi * .9) * ease(25.4, 25.7, t) * (0 if jatuh else 1)
    gepeng = .62 * exp(-3.2 * d) * abs(cos(9 * d)) if jatuh else 0.
    tokoh(m, t, BADUT, V(x, PY, -1.45), 0, ((-.7, 2.55 - 1.0 * gepeng, .5), (.7, 2.55 - 1.0 * gepeng, .5)), pid=120, wide=.34, bob=-gepeng - .04, bank=-.3 * g,
          expression='smile' if not jatuh else 'surprised', basah=3 if jatuh else 0)
    if not jatuh:
        A = roll(g)
        c = V(x, PY + 2.62, -.95)
        m.rod(c + A @ V(-1.7, 0, 0), c + A @ V(1.7, 0, 0), .08, KAYU, n=9)
        for s, a in ((-1, 25.73), (1, 26.48)):
            u = ease(a, a + .14, t)
            if u > 0:
                e = c + A @ V(1.3 * s, 0, 0)
                m.rod(e, e - up * .5, .03, HITAM, n=5)
                plang(m, e - up * 1.0 * u, eye3, '50%', 1.5 * u, .9 * u, 232, TULIS, KREM, r=.1)
    else:
        p = V(x, PY + 3.55 - .6 * gepeng, -1.1)
        A = roll(-.07 + hentak(t, JEBRET, .12))
        plang(m, p, A, 'SALAH!', 3.7, 1.4, 205, 199, KREM, r=.12)
        m.rod(p + up * .8, p + up * 12, .32, KAYU, n=13)
        m.shape(p + up * .8, [.75, .8, .4], [0, .3, .55], EMAS, n=21)
        debu(m, V(x, PY, -1.0), d, 2.6, 20, 4)
        for s in (-1, 1):                                        # papan 50% terpental
            q = V(x + s * (1.6 + 5 * d), PY + 1.8 + 5 * d - 11 * d * d, -.6 + 2 * d)
            if q[1] > 0:
                plang(m, q, roll(-s * d * 9), '50%', 1.6, .9, 232, TULIS, KREM)
    raja(m, t, V(4.6, PY, -1.2), -.5, pid=120, tangan=((-.75, 2.1, .5), (.5, 1.6, .5)) if not jatuh else ((-.3, 1.7, .6), (.3, 1.7, .6)), expression='smile' if t < 27.4 else 'squint')
    tokoh(m, t, KAWAL1, V(-6.0, PY, -3.4), .4, pid=120, naik=.25 * bump(t, JEBRET, JEBRET + .35), expression='surprised' if jatuh else 'neutral')


def baris_doktor():
    out = []
    for r in range(3):
        for j in range(4):
            out.append((CAST[8 + (r + j) % 3], (j - 1.5) * 2.05 + .5 * (r % 2), -r * 1.9))
    return out


def surat_timbun(m, t, t0):
    """Gunung surat di panggung, naik dari lantai."""
    u = ease(t0 + .4, t0 + 3.2, t)
    rng = np.random.default_rng(12)
    for j in range(300):
        a, r = rng.uniform(0, 2 * pi), 5.6 * rng.uniform() ** .6
        h = 2.3 * u * max(0., 1 - (r / 5.8) ** 2) * rng.uniform(.55, 1.)
        if rng.uniform() < u * 1.3:
            cetak(m, surat_t(), V(1.9 + r * cos(a) * 1.25, PY + .06 + h, -2.4 + .62 * r * sin(a)), rot(rng.uniform(0, 6)) @ tilt(1.35 + rng.uniform(-.5, .5)), 1.05)


def a_surat(m, t):
    """Badai surat dari langit-langit menimbun raja."""
    t0 = 47.5
    u = ease(t0 + .4, t0 + 3.2, t)
    tiga(m, t, buka=(0, 0, 0), tanpa=(1, 2))
    rng = np.random.default_rng(9)
    for j in range(230):
        a = t0 - .5 + 3.9 * j / 230
        d = t - a
        T = rng.uniform(.95, 1.35)
        w = rng.uniform(-1, 1, 3)
        if 0 < d < T:
            q = d / T
            p0 = V(1.5 + 9 * w[0], 13.5 + w[1], 2.5 + 6 * w[2])
            p1 = V(1.9 + 5.5 * w[1], PY + 1.6 * u, -2.4 + 2.6 * w[0])
            p = p0 + (p1 - p0) * q + up * 2.2 * sin(pi * q)
            if abs(p[0] - 1.6) < 1.25 and p[2] > -1.6 and 2.4 < p[1] < 6.4:   # wajah raja tetap terlihat
                continue
            cetak(m, surat_t(), p, rot(j + 6 * d) @ tilt(7 * d + j), 1.15)
    surat_timbun(m, t, t0)
    y = PY + 1.15 * u
    k = sin(t * 15)
    tokoh(m, t, RAJA, V(1.9, y, -1.9), .1 * sin(t * 5), ((-.95, 2.4 + .4 * k, .4), (.95, 2.4 - .4 * k, .4)), pid=None, wide=.34, basah=4, bank=.08 * sin(t * 7), lean=-.05,
          expression='surprised', nod=-.05)
    tokoh(m, t, KAWAL2, V(6.0, PY, -2.6), -.6, ((-.7, 2.7 + .3 * k, .4), (.7, 2.7 - .3 * k, .4)), pid=130, tombak=False, expression='surprised', lean=-.1)
    tokoh(m, t, KAWAL1, V(-5.2, PY, -2.0), .7, ((-.4, 2.0 + .3 * k, .8), (.4, 2.0 - .3 * k, .8)), pid=130, tombak=False, expression='determined')


def a_doktor(m, t):
    """Barisan doktor berderap masuk sambil mengacungkan SALAH."""
    for i, (sp, x, z) in enumerate(baris_doktor()):
        R = Route([(50.0, x, 6.4 + z + 6), (54.2, x, 15.6 + z + 6)])
        ph = float(np.interp(t, R.ts, R.s)) / .95
        g = abs(sin(t * 8 + i))
        kiri = i % 2
        o = R.pos(t)
        hh = [(-.62, 1.8 + .2 * g, .5), (.62, 1.8 + .2 * g, .5)]
        hh[1 - kiri] = ((.7 if kiri == 0 else -.7), 2.45 + .35 * g, .4)
        tokoh(m, t, sp, o, 0., hh, feet=R.gait(t, idbase=40000 + 500 * i), bob=.08 * sin(ph * pi) ** 2, lean=.1, id='dr%d' % i,
              expression=('determined', 'squint')[i % 2], turn=.12 * sin(t * 3 + i))
        sc = UKURAN[sp.name]
        e = o + V(*hh[1 - kiri]) * sc
        if i % 3 != 2:
            m.rod(e - up * .3, e + up * 1.35, .05, KAYU, n=7)
            plang(m, e + up * 1.75, roll(.12 * sin(t * 8 + i)), ('SALAH!', '50:50!')[i % 2], 1.75, .72, (KREM, 232)[i % 2], MERAH if i % 2 == 0 else TULIS, HITAM)
        else:
            m.rod(e + V(-.42, .12, .1), e + V(.42, .3, .1), .11, KREM, n=11)       # gulungan ijazah
            m.shape(e + V(0, .21, .1), [.13, .13], [-.06, .06], MERAH, R=roll(-pi / 2 + .21), n=13)
    rng = np.random.default_rng(2)
    for j in range(60):
        p = V(rng.uniform(-9, 9), 0, rng.uniform(8, 21))
        d = (t * .8 + rng.uniform()) % 1
        cetak(m, surat_t(), p + up * (9 * (1 - d) + .1), rot(j + d * 6) @ tilt(j + d * 7), .95)
        cetak(m, surat_t(), p + V(.6, .04, .4), rot(j) @ tilt(pi / 2), .95)


def a_sama(m, t):
    s = m.shot
    b3 = ease(46.35, 46.5, t)
    tiga(m, t, buka=(0, 0, b3), angkat=(.25 * bump(t, 43.75, 44.05), .18 * bump(t, 46.75, 47.05), .2 * bump(t, 46.35, 46.65)))
    if b3 > 0:
        ayam3(m, t)
        tebar(m, bulu_t(), V(PX[2], PY + 1.6, PZ), t - 46.38, 18, .8, 8, seret=1.5, s=1.6)
    papan_turun(m, t, 44.7, V(PX[0], PY + 3.45, PZ + .1), '1/3', 1.9, 1.35, 205)
    if t > 46.05:                                                # 2/3 semula untuk dua peti, lalu pindah semua ke peti 2
        v = ease(46.55, 46.8, t)
        w = 5.4 - 2.9 * v
        c = V(1.55 * (1 - v), PY + 3.45 + .3 * bump(t, 46.55, 46.85) + 6 * exp(-11 * (t - 46.05)) * cos(12 * (t - 46.05)), PZ + .1)
        plang(m, c, roll(.05 * hentak(t, 46.8, 2.)), '2/3', w, 1.35 + .3 * v, 209, 199, KREM, r=.1)
        for sg in (-1, 1):
            x = sg * (w / 2 - .1)
            m.rod(c + V(x, -.6, 0), c + V(x, -1.2 + .3 * v, 0), .1, 209, n=9)
    if t < 43.6:
        for i in range(3):
            panah(m, V(PX[i], PY + 2.35, PZ), t + i * .15, 1. * ease(42.28 + .1 * i, 42.42 + .1 * i, t))
    k = sin(t * 8)
    x = -3.75
    kiri = False
    tokoh(m, t, BADUT, V(x, PY, -2.6), .2, ((-.95, 2.1 + .12 * k, .35), (.45, 1.6, .4)) if kiri else ((-.45, 1.6, .4), (.95, 2.1 + .12 * k, .35)), pid=140, turn=-.5 if kiri else .5,
          bob=.07 * abs(k), bank=.08 * (1 if kiri else -1), expression='smile')
    raja(m, t, pid=140, yaw=-.6, nod=.15 * sin(t * 5), tangan=((-.35, 2.0, .7), (.4, 1.6, .6)))
    pengawal(m, t, 140, kec=('Kawal2',))


def a_ganti(m, t):
    """Tekad: berayun di tali menuju peti dua."""
    tiga(m, t, buka=(0, 0, 1))
    ayam3(m, t)
    u = ease(53.4, 54.3, t)
    a = .055 * sin((t - 53.4) * 2 * pi * .55)
    v = ease(54.0, 54.14, t)
    gantung(m, t, 2.3, pi * (1 - ease(53.35, 53.6, t)) * 0 + .0 + .25 * sin(t * 1.5), (a, .05 * sin(t * 2.1)), ((-.85, 1.75, .25), (.45 + .35 * v, 2.0 + .75 * v, .7 - .5 * v)), tendang=.5,
            expression='determined', nod=.05, basah=0, lean=.05)
    raja(m, t, pid=150, turn=-.4, expression='squint')
    pengawal(m, t, 150)
    buaya_santai(m, t)
    if t > 54.05:
        panah(m, V(PX[1], PY + 2.4, PZ), t, 1.1, 209)


def a_dibuka(m, t):
    b = .06 * ease(55.7, 56.0, t) + .1 * ease(56.1, 56.5, t)
    tiga(m, t, buka=(0, b, 1), getar=(0, 1.2 * ease(55.6, 56.4, t), 0))
    ayam3(m, t)
    for j in range(9):                                           # cahaya emas menipu dari celah
        a = -.95 + 1.9 * j / 8 + .06 * sin(t * 3)
        L = 1.4 + 1.2 * ease(55.7, 56.4, t) + .2 * sin(t * 13 + j)
        c = V(.24 * (j - 4), PY + 1.16 + b, PZ + .78)
        if b > .02:
            m.rod(c, c + V(L * sin(a) * .8, .22 * L, L * .55), .035, 207, n=5)
    raja(m, t, V(2.05, PY, -4.7), -.35, pid=160, lean=.3, tangan=((-.85, 1.85 + b, .85), (.5, 1.6, .4)), nod=.12, expression='surprised')
    tokoh(m, t, KAWAL1, V(-1.9, PY, -4.8), .3, pid=160, lean=.25, nod=.15, tombak=False, expression='surprised')
    tokoh(m, t, BADUT, V(-3.7, PY, -4.9), .5, pid=160, lean=.2, expression='surprised')


def a_ayam2(m, t):
    """Kamera diam: ayam muncul, menatap datar."""
    b = .16 + .84 * ease(56.52, 56.68, t)
    tiga(m, t, buka=(0, b, 1))
    ayam3(m, t)
    y = -.4 + 1.5 * ease(56.58, 56.8, t) + .12 * hentak(t, 56.8, 1., 18, 6)
    ayam(m, V(0, PY + y, PZ + .1), .55 * ease(57.2, 57.28, t) - .55 * ease(57.5, 57.58, t), 0, 1.7)
    u = ease(56.85, 57.05, t)
    raja(m, t, V(2.05, PY, -4.7), -.25, pid=170, lean=.1, tangan=((-.35, 1.7, .6), (.35, 1.7, .6)), nod=.1, turn=-.2, expression='smile' if u > .5 else 'surprised')
    tokoh(m, t, KAWAL1, V(-1.9, PY, -4.8), .3, ((-.4, 1.8, .6), (.35, 2.2 * u + 1.5 * (1 - u), .65)), pid=170, nod=.2 * u, tombak=False, expression='sad' if u > .5 else 'surprised')
    tokoh(m, t, BADUT, V(-3.7, PY, -4.9), .5, pid=170, expression='sad' if u > .5 else 'surprised', nod=.2 * u)


def a_serbet(m, t):
    """Buaya memasang serbet, garpu dan pisau siap."""
    u = ease(57.95, 58.35, t)
    y = -1.6 + 2.2 * u + .06 * sin(t * 6)
    k = max(0., sin(t * 2 * pi * 1.6))
    buaya(m, V(-.85, y, 5.0), rot(.12) @ tilt(.06 - .08 * k), .08 + .3 * k, t, serbet=1., alat=True, s=.92)
    ciprat(m, V(-.85, -.5, 5.4), t - 57.98, 30, .7, 3)
    tiga(m, t, buka=(0, 1, 1))
    gantung(m, t, 3.3 - .8 * ease(58.9, 59.05, t) - .1 * hentak(t, 59.05), .35, (.02 * sin(t * 3), .03 * sin(t * 2)), at=V(1.25, 2.95 - .8 * ease(58.9, 59.05, t) - .1 * hentak(t, 59.05), 3.0),
            expression='sad' if t < 58.9 else 'surprised', tendang=.9, turn=-.35, nod=.25, basah=4)


def a_janji(m, t):
    """Raja mengintip peti satu: emasnya di situ."""
    b = .62 * ease(59.75, 59.95, t) * (1 - ease(60.62, 60.76, t))
    tiga(m, t, buka=(b, 1, 1), angkat=(.12 * bump(t, 60.74, 60.95), 0, 0))
    ayam(m, V(0, PY + .92, PZ + .1), -.9, 0, 1.5)
    v = ease(60.15, 60.35, t)
    raja(m, t, V(-5.05, PY, -2.75), .75, pid=180, tangan=((.0 - .1 * v, 1.55 + .72 * v, .72 - .1 * v), (.45, 1.75 + b * 1.1, .95)), lean=.2 - .1 * v, turn=.1 - .5 * v, nod=.05, expression='smile')
    tokoh(m, t, KAWAL1, V(-1.7, PY, -5.0), -.4, pid=180, turn=-.2, expression='surprised' if b > .3 else 'neutral', lean=.15)
    if b > .3:
        for j in range(6):
            u = (t * 1.6 + j / 6) % 1
            cetak(m, koin_t(), V(PX[0] - .8 + .3 * j, PY + 1.6 + 1.1 * sin(pi * u), PZ + .3 + .7 * u), tilt(t * 9 + j), 1.2)


def a_tanya(m, t):
    """Dua kubu mengangkat kartu, tukang kebun tergantung di tengah."""
    tiga(m, t, buka=(0, 1, 1))
    raja(m, t, pid=190, tangan=((-.7, 2.3 + .1 * sin(t * 9), .4), (.7, 2.3 - .1 * sin(t * 9), .4)))
    g = ease(61.9, 62.1, t), ease(62.99, 63.16, t)
    look = .5 * (g[0] - 2 * g[1]) * -1
    gantung(m, t, 6.0 + .1 * sin(t * 4), .1 * sin(t * 2), (.02 * sin(t * 3), .06 * sin(t * 2.4)), ((-1.0, 2.2 + .1 * sin(t * 9), .3), (1.0, 2.2 - .1 * sin(t * 9), .3)), tendang=.7,
            turn=-.5 * g[0] + 1.0 * g[1], nod=.2, expression='sad')
    buaya_santai(m, t)
    for d, tim, u, k, teks in ((-1, KIRI, g[0], 209, 'GANTI'), (1, KANAN, g[1], 205, 'TETAP')):
        loncat = .24 * abs(sin(t * 7 + d)) * u
        c = V(d * 1.42, 2.1 + 2.6 * u + loncat, 13.55)
        for j, n in enumerate(tim):
            x = d * (.68 + .98 * j)
            i = CAST.index(NAMA[n])
            sc = UKURAN[n]
            y = (c[1] - .45 - loncat) / sc
            h = ((-.36, min(2.95, y), .5), (.36, min(2.95, y), .5)) if u > .1 else ((-.42, 1.5, .5), (.42, 1.5, .5))
            tokoh(m, t, NAMA[n], V(x, 0, 13.0), -.05 * x, h, pid=200, naik=loncat if loncat > .02 else 0., tombak=False, expression='determined' if u > .5 and j % 2 else 'smile', turn=.06 * x + .12 * sin(t * 4 + i))
        if u > .05:
            plang(m, c, roll(.035 * sin(t * 7 + d)), teks, 2.6, 1.1, k, 199, KREM, r=.1)
            for e in (-1, 1):
                m.rod(c + V(1. * e, -.5, -.06), V(c[0] + 1. * e, 1.5 + loncat, 13.4), .06, KAYU, n=7)


ADEGAN = dict(mulut=a_mulut, merem=a_merem, aturan=a_aturan, isi=a_isi, acak=a_acak, pilih=a_pilih, senyum=a_senyum, buka=a_buka, ayam=a_ayam, tawar=a_tawar,
              duel=a_duel, ribut=a_ribut, limapuluh=a_limapuluh, salah=a_limapuluh, sama=a_sama, sepertiga=a_sama, duapertiga=a_sama, surat=a_surat, doktor=a_doktor,
              ganti=a_ganti, dibuka=a_dibuka, ayam2=a_ayam2, serbet=a_serbet, janji=a_janji, tanya=a_tanya)
MULUT = (.3, .1, 7.5)


# ------------------------------------------------------------------ gudang seratus peti
RI, CI = 5, 6                                                     # peti yang sengaja tidak dibuka
RP, CP = 0, 3                                                     # peti pilihan
DEPAN = SC + V(-1.2, 0, 4.4)                                      # sesudah ditarik ke depan


def jam_buka(r, c):
    """Gelombang buka 98 peti: mulai kata 'buka', selesai sebelum 'ayam'."""
    return 34.32 + .95 * ((9 - r) * .1 * .55 + abs(c - 4.5) / 4.5 * .3 + .15 * ((r * 7 + c * 3) % 10) / 10)


def seratus(m, t):
    for r in range(10):
        for c in range(10):
            if (r, c) == (RP, CP) and t > 31.55:
                continue
            p = tempat(r, c)
            a = jam_buka(r, c)
            tutup_ = (r, c) == (RI, CI)
            b = 0. if tutup_ else ease(a, a + .16, t)
            y = 0.
            if t < 31.3:                                          # peti berjatuhan mengisi rak
                y = mendarat(t, 29.6 + .045 * r + .06 * abs(c - 4.5) + .1 * ((c * 7 + r) % 5) / 5, 12., .35)
                if (r, c) == (0, 4):
                    y = 0.
            if tutup_ and t > 36:
                peti(m, p, 0, 0, '', s=1.12, cat=145)
            else:
                cetak(m, petikecil_t(int(round(b * 6))), p + up * y + up * .3 * bump(t, a, a + .25) * (not tutup_), s=1.05)
            d = t - a - .05
            if d > 0 and not tutup_:
                h = 1.1 + max(0., 6.2 * d - 9 * d * d) if d < .7 else 1.1 + .1 * abs(sin(t * 6 + c + r))
                ayam(m, p + V(0, h, .1), .8 * sin(r * 3 + c * 5 + t * (.7 + .1 * c)), (t * 13 + c) if h > 1.35 else 0, 1.15, halus=r < 2)
                if d < .8 and (r + c) % 3 == 0:
                    tebar(m, bulu_t(), p + up * 1.4, d, 5, .8, r * 10 + c, seret=1.4, s=2.)


def lautan(m, t, t0=35.2):
    """Ayam yang turun ke lantai depan."""
    rng = np.random.default_rng(21)
    for j in range(64):
        x, z = rng.uniform(-12, 12), rng.uniform(1.9, 9.6)
        a = t0 + .7 * rng.uniform()
        if t < a:
            continue
        if abs(x + 1.2) < 2.0 and 2.6 < z < 7.2:
            x += 4.2 * (1 if x > -1.2 else -1)
        d = t - a
        h = max(0., 3.2 - 5 * d) + .22 * abs(sin(t * (5 + j % 3) + j))
        ayam(m, SC + V(x + .4 * sin(t * .8 + j), h, z), rng.uniform(0, 6.28) + .7 * sin(t * 1.3 + j), t * 12 + j if h > .5 or j % 5 == 0 else 0, 1.12, halus=z > 5.5)


def lentera_api(m, t):
    pass


def bendera(m, p, t, teks='PETIMU'):
    m.rod(p, p + up * 1.9, .05, KAYU, n=7)
    plang(m, p + V(.0, 1.75, .05), roll(.08 * sin(t * 6)), teks, 1.75, .62, 209, 199, KREM)


def g_seratus(m, t):
    seratus(m, t)
    raja(m, t, SC + V(5.6, 0, 3.2), -.4, pid=300, tangan=((-.95, 2.3 + .15 * sin(t * 9), .2), (.95, 2.3 - .15 * sin(t * 9), .2)))
    tokoh(m, t, KEBUN, SC + V(-3.4, 0, 4.2), pi - .35, ((-.9, 2.5, .3), (.9, 2.5, .3)) if t > 29.9 else None, pid=300, nod=-.25 * ease(29.8, 30.2, t), expression='surprised', naik=.25 * bump(t, 29.75, 30.1))


def g_satu(m, t):
    """Lari, peluk satu peti, tarik ke depan."""
    seratus(m, t)
    asal = tempat(RP, CP)
    u = ease(31.55, 32.45, t)
    p = asal + (DEPAN - asal) * u
    peti(m, p, 0, 0, '', s=1.05)
    o = p + V(0, 0, -1.2)                                        # melompat ke belakang peti, lalu mendorong
    g = sin(t * 16)
    turun = 3.2 * (1 - ease(31.2, 31.55, t))
    f = [(o + up * turun + V(.22 * d, .14 * max(0., g * d), .12 * d * g), None, eye3) for d in (-1, 1)]
    tokoh(m, t, KEBUN, o + up * turun, 0., ((-.8, 1.2, .8), (.8, 1.2, .8)), feet=f, lean=.1 + .22 * bump(t, 31.55, 32.5), nod=-.05, basah=2, expression='determined' if t < 32.35 else 'smile')
    debu(m, p, (t * 2.2) % 1 * .7, 1.3, 8, 3)
    raja(m, t, SC + V(5.6, 0, 3.2), -.7, pid=310, turn=-.2)


def g_tahu(m, t):
    """Contekan raja: denah seratus kotak, satu emas."""
    seratus(m, t)
    peti(m, DEPAN, 0, 0, '', s=1.05)
    bendera(m, DEPAN + V(-.6, 1.1, -.5), t)
    o = SC + V(3.2, 0, 5.2)
    u = ease(32.7, 32.95, t)
    hd, H = raja(m, t, o, .25, pid=320, tangan=((-1.0, 1.95, .8), (1.0, 1.95, .8)), nod=.18, turn=-.3 * bump(t, 33.3, 34.1), expression='smile' if t > 33.2 else 'squint')
    A = rot(.25) @ tilt(-.12)
    c = o + rot(.25) @ V(0, 2.35, 1.35)
    w, h = 2.65, 2.45 * u + .05
    rbox(m, c, (w, h, .06), KREM, R=A, r=.03)
    for s in (-1, 1):
        m.rod(c + A @ V(-w / 2 - .2, s * h / 2, 0), c + A @ V(w / 2 + .2, s * h / 2, 0), .13, KAYU, n=11)
    if u > .95:
        for r in range(10):
            for q in range(10):
                e = c + A @ V((q - 4.5) * .235, (r - 4.5) * .205, .045)
                emas = (r, q) == (RI, CI)
                k = 1 + .35 * emas * abs(sin(t * 8))
                m.box(e, V(.17 * k, .15 * k, .03 + .02 * emas), 207 if emas else 156, R=A)
        e = c + A @ V((CI - 4.5) * .235, (RI - 4.5) * .205, .09)
        pts = [e + A @ V(.27 * cos(a), .25 * sin(a), 0) for a in np.linspace(0, 2 * pi * ease(33.25, 33.6, t), 21)]
        if t > 33.27:
            for a, b in zip(pts, pts[1:]):
                m.rod(a, b, .035, MERAH, n=5)
    tokoh(m, t, KEBUN, DEPAN + V(-1.75, 0, .6), 1.2, pid=320, turn=.3, lean=.12, expression='squint')


def g_98(m, t):
    seratus(m, t)
    lautan(m, t)
    peti(m, DEPAN, 0, 0, '', s=1.05)
    bendera(m, DEPAN + V(-.6, 1.1, -.5), t)
    raja(m, t, SC + V(5.6, 0, 3.2), pi - .35, pid=330, tangan=((-1.0, 2.7, .3), (1.0, 2.7, .3)), nod=-.2, expression='smile')
    tokoh(m, t, KEBUN, DEPAN + V(0, 0, 1.5), pi, ((-.9, 2.5 + .2 * sin(t * 15), .3), (.9, 2.5 - .2 * sin(t * 15), .3)), pid=330, naik=.4 * bump(t, 34.6, 35.0), expression='surprised')


def g_sisa(m, t):
    s = m.shot
    seratus(m, t)
    lautan(m, t)
    peti(m, DEPAN, 0, 0, '', s=1.05, )
    bendera(m, DEPAN + V(-.6, 1.1, -.5), t)
    q = tempat(RI, CI)
    if t > 38.0:                                                  # sorot ke peti yang sengaja dilewati
        for j in range(10):
            a = j * 2 * pi / 10 + t * .8
            r0, r1 = 1.55, 2.0 + .25 * sin(t * 8 + j)
            c = q + V(0, 1.0, -.2)
            m.rod(c + V(r0 * cos(a), r0 * sin(a) * .9, 0), c + V(r1 * cos(a), r1 * sin(a) * .9, 0), .05, 207, n=5)
        panah(m, q + up * 2.5, t, 1.5)
    dekat = s != 'jauh'
    o = q + V(1.95, 0, .35)
    k = sin(t * 7)
    tokoh(m, t, RAJA, o, -.5 if t > 39.2 else -1.0, ((-.95, 1.35, .3), (.35, 2.2 + .05 * k, .62)), pid=None, turn=.3 * sin(t * 2.2), nod=.05, bob=.03 * abs(k), expression='smile')
    if s == 'masih':
        ragu = np.sign(sin((t - 40.8) * 2 * pi / 1.1))
        hd, H = tokoh(m, t, KEBUN, DEPAN + V(1.7, 0, .35), -.25, ((-.95, 1.35, .35), (.4, 1.6, .5)), pid=340, turn=0, nod=.0, bank=0, lean=.0, expression='squint' if t > 41.3 else 'neutral')
        ayam(m, hd + V(0, .9, 0), .5 * ragu, 0, .85)
    else:
        g = sin(t * 5)
        tokoh(m, t, KEBUN, DEPAN + V(1.65, 0, .2), -1.1, ((-.5, 1.25, .95), (.5, 1.45, .9)), pid=350, lean=.32, turn=.35 + .2 * g, bank=.05 * g, expression='surprised')


GUDANG = dict(seratus=g_seratus, satu=g_satu, tahu=g_tahu, buka98=g_98, terbang=g_98, sisa=g_sisa, jauh=g_sisa, masih=g_sisa)
