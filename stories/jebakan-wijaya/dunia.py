"""Dunia Jebakan Wijaya: enam tempat berjajar di sumbu x. Satuan = lebar kepala tokoh; benda yang berulang memakai cetakan."""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path

import numpy as np

from engine.core import V, Mesh, rot, roll, tilt, up, eye3
from bahan import KAYU, BESI, KROM, EMAS, KREM, HITAM, MERAH, TULIS, fit, rbox, loft

TANAH, RUMPUT, KULIT, DAUN, BATA, LAUT, PASIR, LAYAR, LAMBUNG, BATIK = range(100, 110)
ZIRAH, MANTELM, MANTELB, BULU, KAINJ, LURIK, ZAMRUD, UNGU, FELT, CANDI = range(110, 120)
EMASB, BENTENG, LANTAI, KUDA, SURAI, PERANG, GUNUNG, WAJAH, API, BARA = range(120, 130)
MANTELH, CAHAYA, ATAP, PUTIHK = 130, 131, 132, 133
H, L, I, B, K, D = (V(300. * j, 0, 0) for j in range(6))          # hutan, laut, istana, bukit, kemah, Daha
BALIK = rot(pi)
GERBANG = 24.


# ------------------------------------------------------------------ alat cetak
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


def pindah(m, n0, p, A, s=1., pusat=None):
    c = V(0, 0, 0) if pusat is None else pusat
    for a in m.v[n0:]:
        a[:, :3] = ((a[:, :3] - c) * s) @ A.T + p + c
        a[:, 3:6] = a[:, 3:6] @ A.T


def dua_sisi(m, g, k, c=0., k2=None):
    g = np.asarray(g, float)                                     # dua lembar direnggangkan supaya tidak berebut piksel
    n = np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))
    n *= .014 / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    m.add(g + n, k, c, closed=False)
    m.add((g - n)[:, ::-1], k if k2 is None else k2, c, closed=False)


def plang(m, p, R, teks, w, h, k=KREM, kt=TULIS, bingkai=None, r=.06):
    if bingkai is not None:
        rbox(m, p - R @ V(0, 0, .03), (w + .18, h + .18, .08), bingkai, R=R, r=r)
    rbox(m, p, (w, h, .1), k, R=R, r=r)
    fit(m, teks, p + R @ V(0, 0, .065), w * .84, h * .7, kt, R)


# ------------------------------------------------------------------ prajurit massal
WARNA = dict(M=(ZIRAH, MANTELM), N=(ZIRAH, MANTELB), W=(KAINJ, BATIK), K=(UNGU, UNGU))


@templat
def prajurit_t(m, kubu, aksi, f, senjata, wajah):
    """Prajurit sederhana menghadap +Z, 2.9 satuan. f = fase 0..7; wajah 0 datar, 1 kaget, 2 galak."""
    a = 2 * pi * f / 8
    lari = aksi in ('lari', 'panik')
    lean = {'lari': .28, 'panik': .12, 'jalan': .04, 'intai': .3}.get(aksi, 0.)
    bob = .1 * abs(sin(a)) if lari else .04 * abs(sin(a))
    hip = V(0, 1.36 + bob - (.45 if aksi == 'intai' else 0.) + (.0 if aksi != 'angkat' else .12 * abs(sin(a))), 0)
    R = tilt(lean)
    atas, bawah = WARNA[kubu]

    def b(x, y, z):
        return hip + R @ V(x, y, z)
    m.shape(hip, [.3, .4, .38, .3, .05], [-.08, .1, .6, 1.0, 1.1], atas, R=R, n=13, depth=.85)
    m.shape(hip, [.46, .42, .37], [-.42, -.1, .3], bawah, R=R, n=13, depth=.9)
    m.shape(hip, [.41, .42, .41], [.24, .3, .36], MERAH if kubu != 'M' else EMAS, R=R, n=13, depth=.9)
    hd = b(0, 1.5, .05)
    m.ball(hd, (.49, .48, .47), WAJAH, n=15, m=11)
    for s in (-1, 1):
        r = (.055, .085, .05)[wajah]
        m.ball(hd + V(.17 * s, .02, .44), (r, r * 1.35, .03), HITAM, n=9, m=5)
        m.rod(hd + V(.08 * s, (.17, .25, .13)[wajah], .47), hd + V(.28 * s, (.19, .22, .24)[wajah], .42), .02, HITAM, n=4)
    if wajah == 1:
        m.ball(hd + V(0, -.2, .43), (.08, .11, .04), HITAM, n=9, m=5)
    else:
        m.rod(hd + V(-.09, -.19 + .02 * wajah, .45), hd + V(.09, -.19, .45), .017, HITAM, n=4)
    if kubu in 'MN':                                             # helm runcing berjambul, tepi bulu
        m.shape(hd, [.53, .54, .46, .3, .1, .03, .01], [.12, .22, .42, .58, .7, .86, 1.0], 157, n=15)
        m.shape(hd, [.5, .59, .59, .5], [.08, .12, .24, .28], BULU, n=15)
        m.ball(hd + V(0, 1.0, -.08), (.09, .16, .12), 230 if kubu == 'M' else 231, n=7, m=5)
    else:                                                        # ikat kepala bersimpul
        m.shape(hd, [.5, .52, .45, .2, .01], [.1, .24, .42, .55, .57], KAINJ if kubu == 'W' else UNGU, n=15)
        m.shape(hd, [.52, .54, .52], [.14, .2, .26], EMAS, n=15)
        for s in (-1, 1):
            m.ball(hd + V(.12 * s, .32, -.5), (.13, .07, .06), MERAH, R=roll(.5 * s), n=7, m=5)
    bahu = [b(.36 * s, .88, 0) for s in (-1, 1)]
    g = sin(a)
    if aksi == 'angkat':
        t = [hd + V(.72 * s, .55 + .15 * g * s, .1) for s in (-1, 1)]
    elif aksi == 'panik':
        t = [hd + V(.62 * s, .62 + .2 * g * s, .15) for s in (-1, 1)]
    elif aksi == 'lari':
        t = [b(-.6, .55, .35 - .4 * g), b(.62, .75, .5)]
    elif aksi == 'panah':
        t = [b(-.25, .95, .95), b(.15, .95, .25)]
    elif aksi == 'kosong':                                       # telapak kosong diperlihatkan
        t = [b(.78 * s, .95 + .06 * g * s, .3) for s in (-1, 1)]
    elif aksi == 'tunggang':
        t = [b(-.3, .5, .6), b(.62, .8, .4)]
    else:
        t = [b(-.55, .3, .12 - .22 * g), b(.6, .55, .35)]
    for s, p, q in zip((-1, 1), bahu, t):
        mid = (p + q) / 2 + V(.1 * s, -.06, -.04)
        m.rod(p, mid, .045, HITAM, n=6)
        m.rod(mid, q, .045, HITAM, n=6)
        m.ball(q, .09, HITAM, n=7, m=5)
    for s in (-1, 1):
        ph = g * s
        if aksi == 'tunggang':
            kn, ft = hip + V(.55 * s, -.3, .2), hip + V(.6 * s, -1.0, .05)
        elif aksi == 'intai':
            kn, ft = V(.3 * s, .75, .35 * s), V(.28 * s, .05, .25 * s - .2)
        else:
            w = .75 if lari else .36 if aksi in ('jalan', 'kosong') else 0.
            lif = max(0., cos(a) * s) * (.5 if lari else .22) * (w > 0)
            ft = V(.2 * s, .06 + lif, w * ph)
            kn = (hip + ft) / 2 + V(.05 * s, .05, .22 * (1 if w else .2))
        m.rod(hip + V(.16 * s, .02, 0), kn, .05, HITAM, n=6)
        m.rod(kn, ft, .05, HITAM, n=6)
        m.ball(ft + V(0, .02, .08), (.11, .08, .19), 113 if kubu in 'MN' else HITAM, n=8, m=5)
    if senjata == 1:                                             # tombak
        d = R @ (V(0, .35, .94) if lari or aksi == 'tunggang' else V(0, 1, .05))
        d /= np.linalg.norm(d)
        m.rod(t[1] - d * 1.2, t[1] + d * 1.9, .035, KAYU, n=6)
        m.rod(t[1] + d * 1.9, t[1] + d * 2.1, .1, KROM, n=6)
        m.rod(t[1] + d * 2.05, t[1] + d * 2.4, .045, KROM, n=5)
        m.ball(t[1] + d * 1.8, .1, 230, n=6, m=4)
    elif senjata == 2:                                           # pedang lengkung dan perisai
        m.rod(t[1], t[1] + V(.05, .5, .3), .04, KROM, n=5)
        m.rod(t[1] + V(.05, .5, .3), t[1] + V(.02, 1.0, .35), .035, KROM, n=5)
        m.shape(t[0] + V(0, 0, .1), [.42, .4, .2, .01], [0, .06, .14, .17], (112 if kubu == 'N' else 111) if kubu in 'MN' else KAYU, R=tilt(pi / 2), n=15)
        m.ball(t[0] + V(0, 0, .26), .1, EMAS, n=8, m=5)
    elif senjata == 3:                                           # busur
        q = [t[0] + V(0, .75 * sin(u), .28 * cos(u) - .1) for u in np.linspace(-1.3, 1.3, 8)]
        for x, y in zip(q, q[1:]):
            m.rod(x, y, .03, KAYU, n=5)
        m.rod(q[0], t[1], .008, KREM, n=3)
        m.rod(q[-1], t[1], .008, KREM, n=3)


def prajurit(m, p, yaw=0., kubu='M', aksi='jalan', fase=0., senjata=0, wajah=0, s=1., R=None):
    cetak(m, prajurit_t(kubu, aksi, int(fase) % 8, senjata, wajah), np.asarray(p, float), rot(yaw) if R is None else R, s)


@templat
def kuda_t(m, f, warna):
    """Kuda berderap menghadap +Z, punggung di 1.75."""
    a = 2 * pi * f / 8
    y = 1.62 + .16 * sin(a)
    k = (KUDA, 189, 159)[warna]
    P = tilt(.12 * cos(a))
    loft(m, [(-1.15, .3, -.42, .3), (-.8, .46, -.5, .42), (0, .44, -.46, .34), (.7, .46, -.5, .42), (1.1, .3, -.3, .4)], k, V(0, y, 0), P, e=2.3, n=17)
    leher = V(0, y, 0) + P @ V(0, .3, .85)
    kep = leher + V(0, 1.05, .75)
    m.rod(leher - V(0, .1, .1), (leher + kep) / 2 + V(0, .12, 0), .33, k, n=11)
    m.rod((leher + kep) / 2 + V(0, .05, 0), kep, .24, k, n=11)
    m.ball(kep + V(0, -.02, .1), (.25, .27, .32), k, n=13, m=9)
    m.rod(kep + V(0, -.05, .2), kep + V(0, -.38, .72), .19, k, n=11)
    m.ball(kep + V(0, -.4, .75), (.18, .17, .17), 113, n=11, m=7)
    for s in (-1, 1):
        m.ball(kep + V(.2 * s, .06, .26), (.06, .09, .09), KREM, n=8, m=6)
        m.ball(kep + V(.235 * s, .06, .29), (.035, .055, .05), HITAM, n=7, m=5)
        m.shape(kep + V(.12 * s, .2, -.02), [.08, .06, .01], [0, .15, .32], k, n=7)
        for z, q in ((.75, 0.), (-.85, 2.2)):
            w = a + q + .5 * s
            t = V(.27 * s, y - .3, z)
            kn = t + V(0, -.62, .42 * sin(w))
            ft = kn + V(0, -.55 + .25 * max(0., cos(w)), .38 * sin(w - .9))
            ft[1] = max(ft[1], .1)
            m.rod(t, kn, .15, k, n=8)
            m.rod(kn, ft, .09, k, n=8)
            m.shape(ft, [.14, .11], [-.1, .1], HITAM, n=9)
    for j in range(6):
        u = j / 5
        m.ball(leher + (kep - leher) * u + V(0, .28 - .05 * u, -.24), (.1, .26, .22), SURAI, n=7, m=5)
    q = V(0, y + .25, -1.15)
    for j in range(4):
        r = q + V(.08 * sin(a + j), .08 - .1 * j, -.32)
        m.rod(q, r, .15 - .03 * j, SURAI, n=7)
        q = r
    rbox(m, V(0, y + .36, -.05), (.82, .1, .9), MERAH, R=P, r=.04)
    rbox(m, V(0, y + .02, -.05), (.98, .62, .7), MANTELB, R=P, r=.05)


# ------------------------------------------------------------------ kapal
def layar(m, p, w, h, seed, robek=0., angin=1., teks=None):
    """Layar jung berbilah bambu."""
    n = 7
    g = []
    for v in np.linspace(0, 1, n):
        x0, x1 = -w * (.5 - .08 * v), w * (.5 + .1 * v)
        g.append([p + V(x, h * v + .12 * w * v * (x > 0), angin * .17 * w * (1 - (2 * u - 1) ** 2) * (.6 + .4 * sin(pi * v))) for u, x in ((u, x0 + (x1 - x0) * u) for u in np.linspace(0, 1, 9))])
    g = np.array(g)
    if robek:
        rng = np.random.default_rng(int(seed * 100))
        for i in range(n - 1):
            for j in range(8):
                if rng.uniform() > robek:
                    dua_sisi(m, g[i:i + 2, j:j + 2], LAYAR, seed)
    else:
        dua_sisi(m, g, LAYAR, seed)
    for i in range(n):
        for j in range(0, 8, 2):
            m.rod(g[i, j], g[i, j + 2], .035 * w / 3, KAYU, n=4)
    if teks:
        fit(m, teks, p + V(.05 * w, h * .5, angin * .2 * w + .05), w * .74, h * .42, 230)


@templat
def kapal_t(m, detail, seed, robek):
    """Jung menghadap +Z, panjang 14, garis air di y=0."""
    loft(m, [(-7.2, 1.6, .9, 3.9), (-6., 2.0, .1, 3.5), (-3., 2.35, -.8, 2.3), (1, 2.35, -1., 1.9), (4.5, 1.8, -.7, 2.4), (6.6, .9, .4, 3.3), (7.4, .5, 1.3, 3.8)], LAMBUNG, V(0, 0, 0), eye3, e=3., n=25 if detail else 13, c=seed)
    rbox(m, V(0, 1.98, -.3), (3.9, .1, 8.6), KAYU, r=.03)
    for s in (-1, 1):
        q = [V(s * w, y, z) for z, w, y in ((-7.1, 1.6, 4.0), (-5, 2.15, 3.2), (-2, 2.36, 2.35), (1.5, 2.3, 2.15), (4.6, 1.75, 2.65), (7.3, .5, 3.95))]
        for a, b in zip(q, q[1:]):
            m.rod(a, b, .13, MERAH, n=6)
        m.ball(V(1.12 * s, 1.75, 6.05), (.2, .5, .5), KREM, R=rot(.62 * s), n=13, m=9)
        m.ball(V(1.27 * s, 1.75, 6.2), (.14, .26, .26), HITAM, R=rot(.62 * s), n=11, m=7)
        if detail:
            for j in range(7):
                z = -4.6 + 1.25 * j
                m.shape(V(s * 2.4, 1.7, z), [.45, .42, .2, .01], [0, .08, .16, .2], 230 + (j + int(seed * 9)) % 3, R=rot(pi / 2 * s) @ tilt(pi / 2), n=17)
                m.ball(V(s * 2.62, 1.7, z), .1, EMAS, n=7, m=5)
    rbox(m, V(0, 3.6, -5.6), (3.0, 1.5, 2.3), LAMBUNG, r=.1)
    rbox(m, V(0, 4.5, -5.6), (3.5, .24, 2.8), MERAH, r=.08)
    for z, w, h, y in (((-3.6, 3.6, 5.2, 3.2), (.6, 4.8, 7.4, 2.9), (4.4, 3.2, 4.6, 3.3)) if detail != 2 else ((-3.6, 3.6, 5.2, 3.2), (.6, 4.8, 7.4, 2.9))):
        m.rod(V(0, 1.9, z), V(0, y + h + 1.2, z), .14, KAYU, n=8)
        layar(m, V(0, y, z + .2), w, h, (seed + z * .13) % 1, robek)
        g = np.array([[V(.0, y + h + 1.15 - .28 * j, z + .12) + V(1.5 * u, .1 * sin(u * 5 + z), 0) * (1 - .0 * j) for u in np.linspace(0, 1, 6)] for j in (0, 1)])
        dua_sisi(m, g, 230 if seed < .5 else 231)


def tinggi_ombak(x, z, t, kuat=1.):
    return kuat * (.95 * np.sin(.115 * x + .09 * z + 1.3 * t) + .62 * np.sin(-.17 * x + .15 * z + 1.7 * t + 1.) + .3 * np.sin(.36 * x + .29 * z - 2.3 * t))


def laut(m, t, o, kuat=1., r=150, z0=-215, n=88, zp=0.):
    """Permukaan laut: kisi rapat dekat titik (o, zp), jarang di kejauhan."""
    u = np.linspace(-1, 1, n)
    x = o[0] + r * np.sign(u) * np.abs(u) ** 1.7
    w = np.linspace(0, 1, n)
    z = o[2] + zp + 48 + (z0 - 48) * w ** 1.6
    X, Z = np.meshgrid(x, z)
    Y = o[1] + tinggi_ombak(X - o[0], Z - o[2], t, kuat)
    m.add(np.stack([X, Y, Z], -1), LAUT, kuat * .3, closed=False)


def kapal(m, t, p, yaw=0., s=1., detail=False, seed=0., robek=0., kuat=1., o=L):
    """Kapal ikut ombak; mengembalikan titik geladak dan putarannya."""
    x, z = p[0] - o[0], p[2] - o[2]
    h = tinggi_ombak(x, z, t, kuat)
    d = rot(yaw) @ V(0, 0, 4.) * s
    a = (tinggi_ombak(x + d[0], z + d[2], t, kuat) - tinggi_ombak(x - d[0], z - d[2], t, kuat)) / (8 * s)
    b = (tinggi_ombak(x + d[2] * .4, z - d[0] * .4, t, kuat) - tinggi_ombak(x - d[2] * .4, z + d[0] * .4, t, kuat)) / (3.2 * s)
    R = rot(yaw) @ tilt(-np.arctan(a) * .8) @ roll(np.arctan(b) * .5)
    q = V(p[0], o[1] + h + .15, p[2])
    cetak(m, kapal_t(detail, round(seed, 1), robek), q, R, s)
    return q, R


@templat
def ayam_t(m, sayap, halus):
    """Ayam menghadap +Z, kaki di titik asal. sayap 0..3 = sudut kepak."""
    n, k = (21, 13) if halus else (11, 7)

    def b(p, s, kk, R=eye3, a=n, c=k):
        m.ball(V(*p), V(*s), kk, 0, R, a, c)
    b((0, .55, -.04), (.33, .32, .42), 133)
    b((0, .82, .2), (.2, .32, .2), 133, tilt(.25))
    b((0, 1.1, .27), (.22, .22, .22), 133)
    for j, (y, z) in enumerate(((1.33, .36), (1.37, .24), (1.31, .12))):
        b((0, y, z), (.05, .1, .08), MERAH, a=9, c=7)
    m.shape(V(0, 1.08, .44), [.085, .06, .01], [0, .1, .2], 176, R=tilt(pi / 2), n=9)
    b((0, .97, .46), (.05, .09, .04), MERAH, a=9, c=7)
    for s in (-1, 1):
        b((.13 * s, 1.15, .4), (.075, .085, .05), KREM, a=11, c=7)
        b((.135 * s, 1.15, .445), (.034, .04, .02), HITAM, a=9, c=5)
        A = rot(0) @ roll(s * (.25 + .6 * sayap))
        b(V(.3 * s, .62, -.05) + A @ V(.12 * s * sayap, -.05, 0), (.09 + .1 * sayap, .2 - .03 * sayap, .3), 133, A, 11, 7)
        m.rod(V(.13 * s, .3, 0), V(.13 * s, .02, .03), .03, 176, n=6)
        m.box(V(.13 * s, .02, .1), (.14, .035, .2), 176)
    for j in (-1, 0, 1):
        b((.1 * j, .85 - .04 * abs(j), -.46), (.08, .27, .1), 133, tilt(-.55) @ roll(-.35 * j), 9, 7)


# ------------------------------------------------------------------ tumbuhan
@templat
def pohon_t(m, j):
    """Beringin raksasa: akar papan, batang berliku, sulur, tajuk bergumpal."""
    rng = np.random.default_rng(j + 4)
    q, h = V(0, 0, 0), 15 + 3 * rng.uniform()
    w = rng.uniform(-.7, .7, 4)
    pts = [V(w[0] * sin(u * 2.5), h * u, w[1] * sin(u * 3)) for u in np.linspace(0, 1, 7)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m.rod(a, b, 1.15 - .1 * i, KULIT, rng.uniform(), n=13)
    for i in range(7):
        a = i * 2 * pi / 7 + rng.uniform(-.3, .3)
        d = V(cos(a), 0, sin(a))
        r = rng.uniform(1.9, 2.9)
        m.rod(V(0, 1.7, 0) + d * .65, d * r * .62 + up * .45, .42, KULIT, .3, n=9)
        m.rod(d * r * .62 + up * .45, d * r + up * -.1, .3, KULIT, .3, n=9)
    for i in range(5):
        a = rng.uniform(0, 2 * pi)
        c = pts[-2] + V(4.6 * cos(a), 2.2 * rng.uniform(), 4.6 * sin(a))
        m.rod(pts[-3 + i % 2], c, .34, KULIT, .6, n=8)
        for _ in range(3):
            m.ball(c + rng.uniform(-1.6, 1.6, 3), V(2.7, 1.7, 2.7) * rng.uniform(.75, 1.15), DAUN, rng.uniform(), n=13, m=9)
        for _ in range(2):
            s = c + V(rng.uniform(-1.5, 1.5), -.6, rng.uniform(-1.5, 1.5))
            m.rod(s, s - up * rng.uniform(3, 7), .05, DAUN, .2, n=5)
    for i in range(5):                                           # jamur dan lumut
        a = rng.uniform(0, 2 * pi)
        p = V(1.1 * cos(a), rng.uniform(.8, 3.5), 1.1 * sin(a))
        m.shape(p, [.36, .3, .01], [0, .1, .14], (KREM, 176)[i % 2], n=11)


@templat
def pakis_t(m, j):
    rng = np.random.default_rng(j)
    for i in range(9):
        a = i * .7 + rng.uniform(0, .4)
        d, r = V(cos(a), 0, sin(a)), rng.uniform(.9, 1.5)
        s = V(-d[2], 0, d[0])
        g = []
        for u in np.linspace(0, 1, 7):
            c = d * r * u + up * (1.15 * sin(u * 2.3) * r * .75)
            w = .26 * sin(pi * min(1, u + .08)) ** .7 * (1 - .4 * u)
            g.append([c - s * w - up * .07, c, c + s * w - up * .07])
        dua_sisi(m, np.array(g), DAUN, .3 + .5 * rng.uniform())


@templat
def kelapa_t(m, j):
    q = V(0, 0, 0)
    for i in range(9):
        r = V(.05 * i * i * (.5 + .1 * j), 1.15 * (i + 1), 0)
        m.rod(q, r, .3 - .014 * i, KULIT, .8, n=9)
        q = r
    for i in range(9):
        a = i * 2 * pi / 9 + j
        d = V(cos(a), 0, sin(a))
        s = V(-d[2], 0, d[0])
        g = []
        for u in np.linspace(0, 1, 8):
            c = q + d * 3.7 * u + up * (1.1 * sin(u * 2.6) - 1.5 * u * u)
            w = .55 * sin(pi * min(1, u + .1)) ** .6
            g.append([c - s * w - up * .22 * w, c, c + s * w - up * .22 * w])
        dua_sisi(m, np.array(g), DAUN, .75)
    for i in range(4):
        m.ball(q + V(.35 * cos(i * 1.6), -.2, .35 * sin(i * 1.6)), .26, 176 if i % 2 else DAUN, .4, n=9, m=7)


@templat
def batu_t(m, j):
    rng = np.random.default_rng(j + 90)
    for _ in range(3):
        m.ball(rng.uniform(-.6, .6, 3) * V(1, .3, 1) + up * .25, V(1, .7, .9) * rng.uniform(.5, 1.), CANDI, rng.uniform(), n=9, m=7)


def gunung(m, p, h, r, c, api=False):
    m.shape(p, [r, r * .72, r * .45, r * .24, r * .1, r * .085], [0, h * .16, h * .4, h * .7, h, h * .98], GUNUNG, c, n=29)


# ------------------------------------------------------------------ candi dan gerbang
def separuh(m, s, tinggi=1., k=BATA, emas=EMAS):
    """Separuh gapura candi bentar; s = sisi. Permukaan dalam rata."""
    y = 0.
    for i, (w, h) in enumerate(((3.9, 1.1), (3.3, .5), (3.0, 3.4), (3.3, .4), (2.7, 1.0), (2.9, .35), (2.2, 1.0), (2.4, .3), (1.7, .95), (1.9, .28), (1.2, .9), (1.35, .25), (.7, 1.1), (.3, .9))):
        dz = w * .72
        rbox(m, V(s * (1.9 + w / 2), y + h / 2, 0), (w, h, dz), k if i not in (1, 3, 5, 7, 9, 11, 13) else emas if i > 2 else CANDI, i * .07, r=.07)
        y += h
    for z in (-1, 1):
        m.shape(V(s * 3.4, 3.0, z * 1.1), [.5, .46, .2, .01], [0, .1, .2, .24], emas, R=(eye3 if z > 0 else BALIK) @ tilt(pi / 2), n=21)
        m.ball(V(s * 3.4, 3.0, z * 1.32), (.2, .2, .1), MERAH, n=11, m=7)


@templat
def gerbang_t(m, emas):
    for s in (-1, 1):
        separuh(m, s, 1., EMASB if emas else BATA)
        for j in range(5):                                       # pagar bata
            x = s * (7.0 + 2.6 * j)
            rbox(m, V(x, 1.3, 0), (2.5, 2.6, .9), EMASB if emas else BATA, r=.06)
            rbox(m, V(x, 2.72, 0), (2.7, .28, 1.2), CANDI, r=.06)
            if j % 2 == 0:
                m.shape(V(x + 1.2 * s, 2.8, 0), [.5, .42, .5, .2, .05, .01], [0, .3, .5, .8, 1.2, 1.4], EMAS, n=9)
    for s in (-1, 1):                                            # arca penjaga
        p = V(s * 2.3, 0, -3.1)
        rbox(m, p + up * .4, (1.5, .8, 1.5), CANDI, r=.08)
        m.ball(p + up * 1.5, (.68, .75, .62), CANDI, n=15, m=11)
        m.ball(p + up * 2.55, (.55, .52, .5), CANDI, n=15, m=11)
        m.shape(p + up * 2.8, [.5, .42, .2, .02], [0, .3, .5, .8], EMAS, n=11)
        for d in (-1, 1):
            m.ball(p + V(.2 * d, 2.62, -.46), (.13, .13, .07), KREM, n=9, m=7)
            m.ball(p + V(.2 * d, 2.62, -.52), (.06, .06, .04), HITAM, n=7, m=5)
        m.rod(p + V(.75 * s, .8, -.5), p + V(.75 * s, 2.7, -.5), .16, CANDI, n=9)


@templat
def candi_t(m, emas):
    """Menara candi bertingkat dengan relung bercahaya."""
    y, k = 0., EMASB if emas else BATA
    for i in range(7):
        w = 7.4 * .8 ** i
        h = 2.9 * .87 ** i
        rbox(m, V(0, y + h * .1, 0), (w * 1.12, h * .2, w * 1.12), CANDI if not emas else EMAS, r=.08)
        rbox(m, V(0, y + h * .52, 0), (w * .9, h * .72, w * .9), k, i * .1, r=.08)
        rbox(m, V(0, y + h * .92, 0), (w * 1.08, h * .16, w * 1.08), EMAS, r=.06)
        for q in range(4):
            A = rot(q * pi / 2)
            rbox(m, V(0, y + h * .5, 0) + A @ V(0, 0, w * .46), (w * .3, h * .52, .12), CAHAYA, R=A, r=.04)
            m.shape(V(0, y + h, 0) + A @ V(w * .46, 0, w * .46), [.13 * w, .1 * w, .02], [0, .1 * w, .24 * w], EMAS, n=7)
        y += h
    m.shape(V(0, y, 0), [.8, .9, .5, .2, .02], [0, .4, 1., 1.8, 3.], EMAS, n=17)


@templat
def pendopo_t(m, emas):
    for x in (-3, 3):
        for z in (-2.4, 2.4):
            m.rod(V(x, .4, z), V(x, 4.2, z), .2, MERAH, n=9)
            rbox(m, V(x, .5, z), (.7, .5, .7), EMAS, r=.05)
    rbox(m, V(0, .2, 0), (8, .4, 6.6), CANDI, r=.08)
    for i, (r, y) in enumerate(((5.8, 4.1), (3.6, 5.9), (1.9, 7.3))):
        m.shape(V(0, y, 0), [r, r * .97, r * .52, r * .5], [0, .16, 1.5 - .1 * i, 1.55 - .1 * i], ATAP, .2 * i, R=rot(pi / 4), n=5, depth=.85)
        m.shape(V(0, y - .06, 0), [r * 1.02, r * 1.02], [0, .12], EMAS, R=rot(pi / 4), n=5, depth=.85)
    m.shape(V(0, 8.6, 0), [.3, .4, .1, .01], [0, .3, .8, 1.5], EMAS, n=11)


# ------------------------------------------------------------------ hutan
def jalur(z):
    return 1.1 * sin(z * .045)


def hutan(m):
    g = np.array([[V(x, .06 * sin(x * 1.3 + z * .7) + .9 * max(0., (abs(x - jalur(z)) - 5.5) / 14) ** 1.5 - .02, z) for x in np.linspace(-46, 46, 47)] for z in np.linspace(64, -92, 60)])
    m.add(g, TANAH, closed=False)
    rng = np.random.default_rng(8)
    for z in np.arange(-84, 21, 5.4):
        for s in (-1, 1):
            for j, r in enumerate((7.4, 13.5, 21., 30.)):
                if z > 14 and j == 0:
                    continue
                p = V(jalur(z) + s * (r + rng.uniform(-1.2, 1.6)), 0, z + rng.uniform(-1.6, 1.6))
                p[1] = .9 * max(0., (abs(p[0] - jalur(z)) - 5.5) / 14) ** 1.5 - .1
                cetak(m, pohon_t((j * 5 + int(z)) % 6), p, rot(rng.uniform(0, 6)), rng.uniform(.8, 1.05))
    for i in range(230):
        z, s = rng.uniform(-70, 22), rng.choice((-1, 1))
        x = jalur(z) + s * (4.4 + 9 * rng.uniform() ** 1.6)
        y = .9 * max(0., (abs(x - jalur(z)) - 5.5) / 14) ** 1.5
        cetak(m, pakis_t(i % 5) if i % 6 else batu_t(i % 4), V(x, y, z), rot(rng.uniform(0, 6)), rng.uniform(.7, 1.35), None)
    cetak(m, gerbang_t(False), V(0, 0, GERBANG))
    for x, z, h, r in ((-60, 150, 46, 60), (35, 190, 64, 80), (110, 160, 40, 60)):
        gunung(m, V(x, -2, z), h, r, .5)


# ------------------------------------------------------------------ istana
def istana(m):
    m.box(I + V(0, -.1, 2), (34, .2, 40), LANTAI)
    rbox(m, I + V(0, .3, -8), (12, .6, 7), KAYU, r=.08)
    rbox(m, I + V(0, .75, -8.6), (7, .4, 4.6), MERAH, r=.08)
    m.box(I + V(0, .012, 4), (3.6, .03, 17), 141)
    # singgasana ukir dengan sayap garuda
    rbox(m, I + V(0, 1.6, -8.9), (2.5, 1.3, 1.6), EMAS, r=.14)
    rbox(m, I + V(0, 2.32, -8.8), (2.2, .2, 1.4), MERAH, r=.08)
    rbox(m, I + V(0, 3.9, -9.6), (2.5, 3.3, .4), EMAS, r=.18)
    rbox(m, I + V(0, 3.8, -9.36), (1.8, 2.5, .16), MERAH, r=.1)
    for s in (-1, 1):
        rbox(m, I + V(1.35 * s, 2.75, -8.7), (.35, .3, 1.6), EMAS, r=.1)
        for j in range(6):
            a = .25 + .28 * j
            m.rod(I + V(1.1 * s, 4.4, -9.6), I + V(s * (1.1 + 2.5 * cos(a)), 4.4 + 2.5 * sin(a), -9.7), .22 - .015 * j, EMAS if j % 2 else MERAH, n=9)
    m.shape(I + V(0, 5.4, -9.6), [.7, .8, .4, .02], [0, .3, .9, 1.8], EMAS, n=13)
    m.box(I + V(0, 7, -13), (34, 14.4, .5), 142)
    for s in (-1, 1):
        m.box(I + V(13 * s, 7, 2), (.5, 14.4, 34), 142)
        for z in (-9., -2., 5., 12.):
            p = I + V(7.4 * s, 0, z)
            m.rod(p, p + up * 13, .42, MERAH, n=15)
            rbox(m, p + up * .5, (1.4, 1., 1.4), EMAS, r=.1)
            for y in (2.2, 6.2, 11.5):
                m.shape(p + up * y, [.46, .56, .46], [0, .15, .3], EMAS, n=15)
            m.shape(p + V(-s * .95, 4.3, 0), [.1, .3, .34], [0, .25, .4], BESI, n=11)
            m.rod(p + up * 4., p + V(-s * .95, 4.4, 0), .06, BESI, n=6)
        for j in range(4):                                       # tirai
            m.rod(I + V(s * (4.6 + .8 * j), 0, -12.2), I + V(s * (4.2 + .8 * j), 13, -12.2), .5, 234, n=11)
        for z in (-5.5, 1.5, 8.5):                               # panji
            m.box(I + V(12.6 * s, 7.4, z), (.08, 6, 1.8), 234)
            m.ball(I + V(12.5 * s, 8.2, z), (.08, .6, .6), EMAS, n=13, m=9)
        cetak(m, guci_t(), I + V(5.4 * s, .6, -6.4))
        # dinding pintu
        m.box(I + V(9.2 * s, 7, 15), (11.6, 14, .6), 142)
        m.rod(I + V(3.6 * s, 0, 14.8), I + V(3.6 * s, 8.6, 14.8), .4, EMAS, n=13)
    m.box(I + V(0, 11.2, 15), (8, 5.4, .6), 142)
    rbox(m, I + V(0, 8.6, 14.8), (8.4, .6, .9), EMAS, r=.1)
    for z in (-6, 3, 12):
        rbox(m, I + V(0, 13, z), (28, .6, .7), KAYU, r=.08)
    m.box(I + V(0, -.12, 60), (160, .2, 88), RUMPUT)


@templat
def guci_t(m):
    m.shape(V(0, 0, 0), [.5, .8, .95, .7, .45, .6], [0, .3, 1., 1.7, 2.1, 2.3], 231, n=21)
    for j in range(9):
        a = j * 2.4
        q = V(.8 * cos(a), 3.4 + .4 * sin(j * 1.7), .8 * sin(a))
        m.rod(V(0, 2.1, 0), q, .04, DAUN, n=5)
        m.ball(q, (.5, .12, .24), DAUN, j / 9, R=rot(-a) @ roll(.4), n=11, m=7)


# ------------------------------------------------------------------ bukit
def tinggi_bukit(x, z):
    return 6. * np.exp(-(x * x + (z * .8) ** 2) / 150.) + .5 * np.sin(x * .3) * np.cos(z * .25)


BK = float(tinggi_bukit(0., 0.))


def bukit(m):
    x, z = np.meshgrid(np.linspace(-90, 90, 90), np.linspace(50, -130, 90))
    m.add(np.stack([B[0] + x, tinggi_bukit(x, z) - BK, z], -1), RUMPUT, closed=False)
    rng = np.random.default_rng(3)
    for i in range(150):
        a, r = rng.uniform(0, 6.28), rng.uniform(3.4, 30)
        p = V(r * cos(a), 0, r * sin(a))
        if abs(p[0]) < 3.4 and p[2] > -9:
            continue
        cetak(m, pakis_t(i % 5) if i % 4 else batu_t(i % 4), B + V(p[0], tinggi_bukit(p[0], p[2]) - BK, p[2]), rot(a), rng.uniform(.45, .9))
    for i in range(26):
        a, r = rng.uniform(0, 6.28), rng.uniform(24, 60)
        x, z = r * cos(a), r * sin(a) - 20
        if z > 6:
            continue
        cetak(m, kelapa_t(i % 3), B + V(x, tinggi_bukit(x, z) - BK, z), rot(a), rng.uniform(.8, 1.3))
    for x, z, h, r in ((-70, -120, 40, 52), (10, -170, 66, 84), (95, -130, 46, 60)):
        gunung(m, B + V(x, -8, z), h, r, .3)


# ------------------------------------------------------------------ kemah Mongol di pantai
@templat
def yurt_t(m, j):
    m.shape(V(0, 0, 0), [2.9, 3.0, 3.0], [0, .2, 2.3], FELT, .1, n=33)
    m.shape(V(0, 2.3, 0), [3.2, 2.2, .8, .5, .01], [0, .9, 1.7, 1.85, 1.86], FELT, .6, n=33)
    for y in (.5, 1.9):
        m.shape(V(0, y, 0), [3.05, 3.05], [0, .16], 230 + j, n=33)
    rbox(m, V(0, 1.05, 2.98), (1.3, 2.1, .2), MERAH, r=.06)
    rbox(m, V(0, 1.05, 3.06), (.9, 1.7, .16), EMAS, r=.05)
    rbox(m, V(0, 1.05, 3.12), (.7, 1.5, .14), 231, r=.05)
    m.rod(V(0, 4, 0), V(0, 5.6, 0), .06, KAYU, n=6)


def panji(m, p, t, k=230, h=6.5, seed=0., teks=None, R=eye3):
    m.rod(p, p + up * h, .08, KAYU, n=8)
    m.ball(p + up * (h + .1), .16, EMAS, n=9, m=7)
    g = np.array([[p + R @ V(.06 + 2.3 * u, h - .15 - 1.5 * v * (1 - .35 * u) + .1 * sin(u * 5 - t * 6 + seed), .3 * u * sin(u * 6 - t * 7 + seed)) for u in np.linspace(0, 1, 10)] for v in np.linspace(0, 1, 4)])
    dua_sisi(m, g, k)
    return g


def kemah(m):
    x, z = np.meshgrid(np.linspace(-70, 70, 60), np.linspace(40, -30, 50))
    y = -.06 + .1 * np.sin(x * .5) * np.cos(z * .6) * np.clip((np.abs(x) - 5) / 6, 0, 1) - 3.2 * np.clip((-z - 17) / 12, 0, 1) ** 1.5
    m.add(np.stack([K[0] + x, y, z], -1), PASIR, closed=False)
    for i, (x, z) in enumerate(((-10.5, -6), (10.8, -7), (-17.5, 1), (18, 0), (-13, 12), (14, 12), (-22, -12), (22, -13))):
        cetak(m, yurt_t(i % 3), K + V(x, 0, z), rot(-np.arctan2(x, 9 - z * .3)), .95 + .12 * (i % 2))
    rng = np.random.default_rng(6)
    for i in range(22):
        s = (-1, 1)[i % 2]
        x, z = s * rng.uniform(24, 52), rng.uniform(-14, 30)
        cetak(m, kelapa_t(i % 3), K + V(x, 0, z), rot(rng.uniform(0, 6)), rng.uniform(.9, 1.4))
    for i in range(26):
        x, z = rng.choice((-1, 1)) * rng.uniform(6.5, 20), rng.uniform(-13, 22)
        if i % 3 == 0:
            rbox(m, K + V(x, .5, z), (1.1, 1., 1.1), KAYU, R=rot(rng.uniform(0, 3)), r=.06)
        elif i % 3 == 1:
            m.shape(K + V(x, 0, z), [.5, .62, .62, .5], [0, .4, .9, 1.3], 155, n=15)
            m.shape(K + V(x, .3, z), [.6, .62], [0, .12], BESI, n=15)
        else:
            cetak(m, batu_t(i % 4), K + V(x, 0, z), eye3, .8)
    for s in (-1, 1):                                            # perapian
        p = K + V(5.4 * s, 0, -2.6)
        for a in (0, 2.1, 4.2):
            m.rod(p + V(.7 * cos(a), 0, .7 * sin(a)), p + up * 1.25, .06, BESI, n=6)
        m.shape(p + up * 1.05, [.2, .6, .75, .72], [0, .15, .45, .5], BESI, n=17)


# ------------------------------------------------------------------ kota Daha
ZT = -20.


def benteng(m):
    m.box(D + V(0, -.1, 0), (260, .2, 220), PERANG)
    for s in (-1, 1):
        rbox(m, D + V(s * 21, 4.2, ZT), (34, 8.4, 3), BENTENG, r=.15)
        rbox(m, D + V(s * 21, 8.6, ZT + 1.2), (34, .4, 1.0), CANDI, r=.08)
        for j in range(12):
            rbox(m, D + V(s * (5.2 + 2.9 * j), 9.4, ZT + 1.1), (1.5, 1.5, .8), BENTENG, .3, r=.08)
        for x in (5.6, 24.):
            p = D + V(s * x, 0, ZT + .3)
            rbox(m, p + up * 6, (4.4, 12, 4.4), BENTENG, .5, r=.15)
            rbox(m, p + up * 12.1, (5.2, .5, 5.2), CANDI, r=.08)
            for i, (r, y) in enumerate(((4.3, 13.8), (2.6, 15.4))):
                m.shape(p + up * y, [r, r * .97, r * .45, .1], [0, .15, 1.5, 1.7 + i], ATAP, .3 * i, R=rot(pi / 4), n=5)
            for a in (-1.7, 1.7):
                for b in (-1.7, 1.7):
                    m.rod(p + V(a, 12.2, b), p + V(a, 14, b), .16, MERAH, n=7)
            rbox(m, p + V(0, 8, 2.25), (1.7, 4.4, .1), UNGU, r=.03)
            m.ball(p + V(0, 8.6, 2.3), (.5, .5, .08), EMAS, n=13, m=7)
    rbox(m, D + V(0, 9.4, ZT), (8, 2.6, 3), BENTENG, .2, r=.12)
    rbox(m, D + V(0, 8.0, ZT + 1.6), (7.4, .5, .5), EMAS, r=.08)
    rng = np.random.default_rng(12)
    for i in range(16):                                          # atap kota di balik tembok
        x, z = -48 + 6.4 * i, ZT - rng.uniform(9, 34)
        cetak(m, pendopo_t(False), D + V(x, rng.uniform(1, 4), z), rot(rng.uniform(-.2, .2)), rng.uniform(1.1, 1.7))
    for x in (-16, 13):
        cetak(m, candi_t(False), D + V(x, 0, ZT - 26), eye3, 1.35)
    for i in range(70):
        x, z = rng.uniform(-50, 50), rng.uniform(-15, 40)
        if abs(x) < 7:
            continue
        if i % 3:
            cetak(m, batu_t(i % 4), D + V(x, 0, z), rot(i), rng.uniform(.4, 1.))
        else:
            p, a = D + V(x, 0, z), rng.uniform(-.5, .5)
            m.rod(p, p + V(a, 1.9, .5), .035, KAYU, n=5)
    for x, z, h, r in ((-90, -130, 52, 70), (30, -170, 74, 95), (120, -120, 44, 60)):
        gunung(m, D + V(x, -2, z), h, r, .7)


def world(m):
    hutan(m)
    istana(m)
    bukit(m)
    kemah(m)
    benteng(m)


def shader(suasana):
    here = Path(__file__).parent
    import drama
    s = 'int suasana(){\n' + ''.join('    if(sec<%.3f) return %d;\n' % x for x in suasana) + '    return 0;\n}\n'
    g = (here / 'jebakan.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')
    return g.replace('@SUASANA@', s).replace('@DRAMA@', drama.glsl()).replace('@LAMPU@', drama.lampu())
