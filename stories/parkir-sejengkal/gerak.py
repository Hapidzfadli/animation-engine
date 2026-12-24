"""Parkir Sejengkal: tokoh, mobil, dan gerak. Semua fungsi murni terhadap detik narasi."""
from math import pi, sin, cos, exp, atan2

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec, pose
from engine.core import V, rot, roll, tilt, up, ease, lerp, align

import gang as G
from gang import PX, LM, SELA
from bahan import (mobil, rbox, label, fit, roda, KREM, HITAM, KROM, KAYU, KUNING, MERAH, BESI, EMAS, TULIS, BETON)
from busana import shell, ring, collar, apron, dress, veil

KULIT = '#fffefa'


def orang(n, gaya, baju, rambut='#1a1423', topi=None, ex='smile'):
    kw = dict(hair=rambut, cheek='#ffb1ad', expression=ex)
    if topi:
        kw['hat'] = topi
    return CharacterSpec(n, gaya, KULIT, baju, baju, **kw)


BAGAS = orang('Bagas', 'swept', '#35c98f')
KOPI = orang('PakKopi', 'plain', '#ffb52e')
RT = orang('PakRT', 'swept', '#7a3fb0', '#8a8590')
BUDE = orang('Bude', 'curl', '#ff5f8f', '#2b1830')
UDIN = orang('Udin', 'knit', '#2f8df0', topi='#ff5a2a')
BAKSO = orang('Bakso', 'plain', '#f4553d')
OJOL = orang('Ojol', 'plain', '#2fb457')
KURIR = orang('Kurir', 'plain', '#ff8a1f')
IBU = orang('IbuMotor', 'curl', '#8c5bff', '#3a2016')
MANTEN = orang('Manten', 'swept', '#15151c')
PENGANTIN = orang('Pengantin', 'curl', '#fbf8ff', '#2b1830')
BOCAH = orang('Bocah', 'swept', '#ffd23f', '#2a1a14')
ADIK = orang('Adik', 'curl', '#ff7a45', '#2b1830')
CAST = (BAGAS, KOPI, RT, BUDE, UDIN, BAKSO, OJOL, KURIR, IBU, MANTEN, PENGANTIN, BOCAH, ADIK)
BAJU = dict(Bagas=(241, 248), PakKopi=(242, 245), PakRT=(243, 248), Bude=(244, 244), Udin=(247, 248), Bakso=(173, 248),
            Ojol=(174, 248), Kurir=(176, 248), IbuMotor=(234, 234), Manten=(240, 240), Bocah=(184, 171), Adik=(176, 176))


def bump(t, a, b):
    return sin(pi * min(1., max(0., (t - a) / (b - a))))


def yaw_to(a, b):
    d = np.asarray(b, float) - np.asarray(a, float)
    return atan2(d[0], d[2])


def lerp_yaw(a, b, u):
    return a + ((b - a + pi) % (2 * pi) - pi) * u


def planted(o, yaw, pid, wide=.24):
    A = rot(yaw)
    return [(o + A @ V(-wide, 0, .04), pid, A), (o + A @ V(wide, 0, -.04), pid + 1, A)]


class Route:
    def __init__(self, keys):
        ks = np.array(keys, float)
        self.t0, self.t1 = ks[0, 0], ks[-1, 0]
        self.f = PchipInterpolator(ks[:, 0], np.column_stack([ks[:, 1], ks[:, 0] * 0, ks[:, 2]]), axis=0)
        self.ts = np.linspace(self.t0, self.t1, 400)
        pts = self.f(self.ts)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]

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


# ------------------------------------------------------------------ tokoh
def tokoh(m, t, spec, o, yaw, tangan=None, feet=None, pid=0, wide=.24, sc=1., naik=0., **kw):
    """Tokoh berdiri dengan pakaiannya. tangan = dua titik dunia; naik = tinggi lompatan."""
    o = np.asarray(o, float)
    A = rot(yaw)
    i = CAST.index(spec)
    w = t * 1.7 + i * 1.3
    if tangan is None:
        tangan = [o + A @ V(-.6, 1.35 + .05 * sin(w), .16 + .08 * sin(w * 1.3)) + up * naik,
                  o + A @ V(.6, 1.35 + .05 * sin(w + 1), .16 + .08 * cos(w * 1.1)) + up * naik]
    if feet is None:
        feet = planted(o, yaw, 1000 * (i + 1) + pid, wide)
        if naik > .01:
            feet = [(f[0] + up * naik, None, A) for f in feet]
    m.shade(o, .5 / (1 + naik), .32 / (1 + naik), .85 / (1 + naik))
    n0 = len(m.v)
    kw['bob'] = kw.get('bob', 0.) + naik
    kw.setdefault('lean', .02 * sin(w * .9))
    kw.setdefault('nod', .03 * sin(w * 1.4))
    hd, H = pose(m, t, spec, o, yaw=yaw, feet=feet, hands=tangan, **kw)
    B = A @ roll(kw.get('bank', 0.)) @ tilt(kw['lean'])
    hip = hd - B @ V(0, 1.49, .082)
    n = spec.name
    if n == 'Pengantin':
        dress(m, hip, B, 246)
        veil(m, hd, H, t)
    else:
        atas, bawah = BAJU[n]
        shell(m, hip, B, atas, .3, 1.02, 1.09, n=9)
        shell(m, hip, B, bawah, .0, .32, 1.1, n=7)
    if n in ('PakKopi', 'PakRT', 'Manten'):
        collar(m, hip, B, 159 if n == 'Manten' else BAJU[n][0], .09)
    if n == 'Bakso':
        apron(m, hip, B, 159)
        m.rod(hip + B @ V(-.34, 1.0, .1), hip + B @ V(.3, 1.02, .12), .07, 184)
    if n == 'PakKopi':
        m.shape(hd, [.47, .5, .47, .44, .01], [.2, .24, .56, .62, .63], HITAM, R=H, n=33)
    if n == 'Manten':                                          # blangkon
        m.shape(hd, [.49, .52, .5, .34, .01], [.18, .22, .42, .58, .62], 243, R=H, n=33)
        m.ball(hd + H @ V(0, .28, -.5), .13, 243)
    if n in ('Ojol', 'Kurir', 'IbuMotor'):                     # helm
        k = dict(Ojol=174, Kurir=176, IbuMotor=233)[n]
        m.shape(hd, [.53, .56, .55, .47, .3, .01], [.12, .16, .36, .55, .67, .71], k, R=H, n=33)
        m.shape(hd, [.565, .565], [.24, .32], KREM, R=H, n=33)
    if n in ('Ojol', 'Kurir'):
        ring(m, hip, B, KREM, .55, .66, 1.13, .91)
    if sc != 1.:                                               # anak kecil: seluruh badan mengecil dari titik pijak
        for a in m.v[n0:]:
            a[:, :3] = o + (a[:, :3] - o) * sc
    return hd, H


def jalan(m, t, spec, R, pid=0, muka=None, tangan=None, **kw):
    """Berjalan di rute R; sesudah sampai berputar ke arah muka."""
    if t < R.t1 - .02 and t > R.t0:
        yaw = R.heading(t)
        ph = float(np.interp(t, R.ts, R.s)) / .95
        s = cos(ph * pi)
        o = R.pos(t)
        A = rot(yaw)
        h = tangan or [o + A @ V(.5 * d, 1.5 + .13 * s * s, .1 + d * s * .5) for d in (-1, 1)]
        kw.setdefault('lean', .1)
        return tokoh(m, t, spec, o, yaw, h, feet=R.gait(t, idbase=100 + pid), bob=.08 * sin(ph * pi) ** 2, **kw)
    o = R.pos(t)
    y1 = R.heading(R.t1 - .1) if muka is None else muka
    u = ease(R.t1 - .02, R.t1 + .3, t) if t >= R.t1 - .02 else 0.
    kw.pop('lean', None)
    return tokoh(m, t, spec, o, lerp_yaw(R.heading(R.t1 - .1), y1, u) if t > R.t1 - .02 else R.heading(t), tangan,
                 feet=planted(o, y1 if t > R.t1 - .02 else R.heading(t), 1000 * (CAST.index(spec) + 1) + pid), **kw)


# ------------------------------------------------------------------ lompatan mobil: (lepas, mendarat, x0, x1, tinggi)
HOOK = [(-.22, .34, -.5, 0., .62), (.62, 1.08, 0., .5, .55), (1.32, 1.78, .5, 1.0, .55), (2.0, 2.46, 1.0, 1.5, .5), (2.7, 3.2, 1.5, 2.0, .5)]
AKSI = [(37.6, 38.0, -.35, -.2, .5), (38.15, 38.5, -.2, -.2, .3), (48.76, 49.42, -.2, .75, .85), (50.24, 50.94, .75, 1.7, .9),
        (51.72, 52.0, 1.7, 1.95, .35), (52.16, 52.44, 1.95, 2.2, .35), (52.66, 53.12, 2.2, PX, .75)]


def lompat(t, jadwal):
    """x, tinggi, miring, pantulan badan, nomor pijakan (None kalau di udara), lajur udara 0..1."""
    x, n = jadwal[0][2], 0
    for i, (a, b, x0, x1, h) in enumerate(jadwal):
        if t < a:
            break
        if t < b:
            u = (t - a) / (b - a)
            return x0 + (x1 - x0) * ease(0, 1, u), h * 4 * u * (1 - u), .17 * sin(pi * u) * (1 if i % 2 == 0 else .55), 0., None, u
        x, n = x1, i + 1
    d = t - jadwal[n - 1][1] if n else 9.
    k = exp(-7 * d) * sin(20 * d)
    return x, 0., -.055 * k, k, n, 1.


def debu(m, t, o, jadwal, s=1.):
    for i, (a, b, x0, x1, h) in enumerate(jadwal):
        u = (t - b) / .7
        if 0 <= u < 1:
            for sx in (-1, 1):
                for sz in (-1.96, 1.96):
                    for j in range(5):
                        q = V(x1 + sx * (1.4 + (.25 + .3 * j) * u), .15 + (.25 + .12 * (j % 3)) * u, sz + (j - 2) * .35 * (.4 + u))
                        m.air.emit(o + q, (.16 + .42 * u) * s, .5 * (1 - u) ** 1.4, 1, j + 7 * i)


def kemudi(t):
    """Babak mundur-maju: (x, z, yaw, roda)."""
    K = [(17.3, -.9, .9, -.1), (17.7, -.55, .7, -.2), (18.3, .85, -.42, -.46), (18.45, .82, -.34, -.45), (19.1, .82, -.34, -.45),
         (20.0, .95, .24, -.24), (20.12, .94, .17, -.25), (20.8, .94, .17, -.25)]
    if t < 20.8:
        a = np.array(K)
        x, z, y = PchipInterpolator(a[:, 0], a[:, 1:])(min(max(t, 17.3), 20.8))
    else:
        p = sin((t - 20.8) * 2 * pi / .62) * (1 - ease(23.3, 23.7, t))
        x, z, y = .94, .02 + .2 * p, -.33 + .08 * p
    return float(x), float(z), float(y)


def mobil_bagas(m, t):
    kw = dict(kecil=True, L=LM, plat='B 4 GAS')
    getar = .012 * sin(t * 61)
    if t < 3.02:
        x, h, b, k, *_ = lompat(t, HOOK)
        at = mobil(m, V(x, h, 0), 0, 'merah', bank=b, pitch=.02 * k, **kw)
        debu(m, t, V(0, 0, 0), HOOK)
    elif t < 17.3:
        at = mobil(m, V(-1.2, getar, .3), 0, 'merah', **kw)
    elif t < 25.0:
        x, z, y = kemudi(t)
        v = (kemudi(t + .03)[1] - kemudi(t - .03)[1]) / .06
        tab = .05 * (bump(t, 18.28, 18.6) - bump(t, 19.98, 20.3))
        at = mobil(m, V(x, getar, z), y, 'merah', spin=z / .66, steer=.35 * (1 if v > 0 else -1) * min(1, abs(v)), pitch=tab - .012 * v, **kw)
    elif t < 34.75:
        at = mobil(m, V(-.3, getar, .3), -.8, 'merah', **kw)
    elif t < 56.68:
        x, h, b, k, *_ = lompat(t, AKSI)
        jong = -.05 * ease(36.4, 37.4, t) * (1 - ease(37.5, 37.6, t))
        at = mobil(m, V(x, h + jong, 0), 0, 'merah', bank=b, pitch=.02 * k, **kw)
        debu(m, t, V(0, 0, 0), AKSI)
    else:
        k = .035 * sin(t * 15) * ease(64.05, 64.3, t) * (1 - ease(65.1, 65.3, t))
        at = mobil(m, V(PX, .03 * abs(k) * 10, 0), 0, 'merah', bank=k, **kw)
    return at


# ------------------------------------------------------------------ benda kecil
def pita(m, a, b, k, teks, w=.62, y=.03, ukur=1.):
    """Pita ukur di tanah, terbaca dari kamera yang melihat ke -Z."""
    d = b - a
    L = np.linalg.norm(d)
    if L < .1:
        return
    c = (a + b) / 2 + up * y
    m.box(c, (w, .03, L), k)
    for s in np.arange(-L / 2, L / 2 + .01, .4):
        m.box(c + V(-w * .36, .02, s), (w * .2, .01, .04), TULIS)
    if ukur > 0:
        fit(m, teks, c + V(.06, .024, 0), w * .72 * ukur, 2.4, TULIS, tilt(-pi / 2) @ rot(0))


def plang(m, p, R, teks, w, h, k=KREM, kt=TULIS, sc=1.):
    rbox(m, p, (w * sc, h * sc, .08), k, R=R, r=.05)
    fit(m, teks, p + R @ V(0, 0, .055), w * .84 * sc, h * .7 * sc, kt, R)


def gelas(m, p, s=1.):
    m.shape(p, [.12 * s, .14 * s, .16 * s, .14 * s, .01], [0, .05 * s, .36 * s, .36 * s, .3 * s], 159, n=17)
    m.shape(p, [.135 * s, .01], [.31 * s, .312 * s], 163, n=17)


def bangku(m):
    rbox(m, V(-2.9, .82, 7.6), (3.0, .16, 1.0), KAYU, r=.06)
    for x in (-4.2, -1.6):
        for z in (7.25, 7.95):
            m.rod(V(x, 0, z), V(x, .78, z), .07, KAYU)


def ayam(m, t, o, yaw):
    """Ayam kampung: mematuk, menoleh patah-patah."""
    m.shade(o, .3, .2)
    patuk = max(0., sin(t * 5.)) ** 3 * (1 if sin(t * .9) > -.2 else 0)
    A = rot(yaw)
    B = A @ tilt(.5 * patuk)
    c = o + up * .42
    m.ball(c, (.22, .22, .32), 172, R=A)
    for j in range(3):
        m.ball(c + A @ V(.05 * (j - 1), .16 + .05 * j, -.3), (.05, .2, .1), (163, 173, HITAM)[j], R=A @ tilt(-.6))
    h = c + B @ V(0, .3, .3)
    m.ball(h, (.13, .15, .13), 172, R=B)
    m.ball(h + B @ V(0, .15, .02), (.03, .08, .1), 173)
    m.shape(h + B @ V(0, 0, .12), [.05, .01], [0, .12], KUNING, R=B @ tilt(pi / 2), n=9)
    for s in (-1, 1):
        m.ball(h + B @ V(.09 * s, .03, .08), .025, HITAM, n=7, m=5)
        m.rod(c + A @ V(.08 * s, -.15, 0), o + A @ V(.08 * s, .02, .02), .025, KUNING, n=6)
        m.rod(o + A @ V(.08 * s, .02, -.04), o + A @ V(.08 * s, .02, .14), .02, KUNING, n=5)


def gerobak(m, o, t):
    def at(x, y, z):
        return o + V(x, y, z)
    rbox(m, at(0, 1.3, 0), (2.4, 1.15, 1.3), 171, r=.1)
    m.box(at(0, 1.35, .66), (2.0, .6, .03), KREM)
    fit(m, 'BAKSO', at(0, 1.35, .69), 1.8, .42, 161)
    for x in (-1.1, 1.1):
        for z in (-.55, .55):
            m.rod(at(x, 1.8, z), at(x, 3.7, z), .045, KROM)
        m.ball(at(x * .85, .5, .7), (.5, .5, .08), HITAM)
        m.ball(at(x * .85, .5, .76), (.2, .2, .05), KROM)
    for j in range(7):
        m.box(at(-1.35 + .45 * j, 3.8, .1), (.43, .08, 1.8), MERAH if j % 2 else KREM, R=tilt(.12))
        m.box(at(-1.35 + .45 * j, 3.58, 1.0), (.43, .3, .05), MERAH if j % 2 else KREM)
    m.shape(at(-.6, 1.88, 0), [.42, .44, .44, .38, .02], [0, .05, .6, .64, .66], KROM, n=21)
    m.ball(at(.5, 3.2, .3), .14, 196)
    m.rod(at(.5, 3.3, .3), at(.5, 3.75, .3), .015, HITAM, n=5)
    for j in range(4):
        m.shape(at(.35 + .22 * j, 1.88, .35), [.07, .07, .03, .03], [0, .3, .38, .48], (161, 184, 161, 174)[j], n=11)
    for j in range(5):
        u = (t * .4 + j / 5) % 1
        m.air.emit(at(-.6 + .1 * sin(j + t), 2.5 + 1.4 * u, 0), .15 + .4 * u, .26 * (1 - u), 3, j)


def motor(m, o, yaw, k, t, i=0):
    """Motor bebek menghadap +Z lokal."""
    A = rot(yaw)
    g = V(0, .008 * sin(t * 57 + i), 0)

    def at(x, y, z):
        return o + g + A @ V(x, y, z)
    m.shade(o, .5, 1.0)
    for z in (-.95, .95):
        m.shape(at(0, .46, z), [.3, .44, .46, .46, .44, .3], [-.1, -.1, -.05, .05, .1, .1], HITAM, R=A @ roll(pi / 2), n=25)
        for s in (-1, 1):
            m.shape(at(-.09 * s, .46, z), [.27, .2, .01], [0, .04, .05], KROM, R=A @ roll(pi / 2 * s), n=17)
    m.rod(at(0, .46, .95), at(0, 1.45, .62), .08, KROM)
    rbox(m, at(0, .98, .62), (.5, .85, .24), k, R=A @ tilt(-.3), r=.1)
    rbox(m, at(0, .62, 0), (.34, .3, 1.1), k, R=A, r=.1)
    rbox(m, at(0, .9, -.6), (.42, .42, 1.1), k, R=A @ tilt(.1), r=.15)
    rbox(m, at(0, 1.14, -.42), (.4, .16, 1.2), HITAM, R=A, r=.07)
    rbox(m, at(0, .93, .95), (.36, .1, .7), k, R=A @ tilt(.1), r=.05)
    rbox(m, at(0, 1.42, .68), (.42, .3, .26), k, R=A, r=.1)
    m.ball(at(0, 1.42, .82), (.15, .12, .06), 201, R=A)
    m.rod(at(-.55, 1.55, .5), at(.55, 1.55, .5), .035, HITAM)
    for s in (-1, 1):
        m.rod(at(.4 * s, 1.55, .5), at(.5 * s, 1.9, .5), .015, HITAM, n=5)
        m.ball(at(.52 * s, 1.95, .5), (.12, .09, .03), KROM, R=A)
    return at(-.52, 1.58, .5), at(.52, 1.58, .5)


def pengendara(m, t, spec, o, yaw, k, i, **kw):
    a, b = motor(m, o, yaw, k, t, i)
    tokoh(m, t, spec, o + rot(yaw) @ V(0, 0, -.3), yaw, [a + up * .08, b + up * .08], wide=.5, bob=-.1, pid=50 + i, **kw)


def tetangga(m):
    mobil(m, V(PX, 0, SELA), 0, 'toska', kecil=True, L=LM, plat='B 2 K')
    mobil(m, V(PX, 0, -SELA), 0, 'putih', kecil=True, L=LM, plat='B 7 T')


# ------------------------------------------------------------------ regu pendorong
def pendorong(m, t, jadwal, muka=False):
    """Bagas, Pak RT, tukang bakso di sisi kiri dan Udin di depan; ikut terangkat bersama mobil."""
    x, h, b, k, n, u = lompat(t, jadwal)
    semua = jadwal is AKSI
    jong = ease(36.4, 37.3, t) * (1 - ease(37.45, 37.6, t)) if semua else 0.
    reg = [(BAGAS, -1.95, 1.95, 'determined'), (RT, -2.05, .45, 'squint'), (UDIN, -1.95, -1.05, 'determined')]
    if semua:
        reg += [(BAKSO, -2.0, -2.55, 'squint')]
    for i, (s, dx, z, ex) in enumerate(reg):
        o = V(x + dx, 0, z)
        naik = h * (.42, .75, .3, .6)[i]
        if n is None:
            ex = 'surprised' if i else 'determined'
        hy = 1.35 + h + .45 * b
        tangan = [V(x - 1.42, hy, z + .45), V(x - 1.42, hy, z - .3)]
        yaw = pi / 2 - .12
        tokoh(m, t, s, o, yaw, tangan, naik=naik, pid=200 + 10 * (n or 0), lean=.2 + .1 * jong + .06 * k,
              bob=-.28 * jong - .1 * max(0., k), turn=(-.45 if m.shot == 'mantul2' else -.95) + .1 * sin(t * 3 + i), expression=ex)


# ------------------------------------------------------------------ penonton
TONTON = dict(Kopi=V(-4.0, 0, 5.9), Bude=V(-2.85, 0, 5.6), RT=V(-1.75, 0, 6.1), Udin=V(-.75, 0, 5.2))
R_RT = Route([(10.0, -3.5, .2), (11.0, -3.4, 2.9), (12.0, -2.9, 4.6), (12.6, *TONTON['RT'][[0, 2]])])
R_BUDE = Route([(10.2, -4.2, 2.2), (11.0, -3.7, 3.9), (11.8, *TONTON['Bude'][[0, 2]])])
R_UDIN = Route([(10.4, .75, -1.6), (11.4, .8, 2.0), (12.3, .3, 4.3), (12.8, *TONTON['Udin'][[0, 2]])])


def tawa(t, a, b, i):
    return ease(a, a + .2, t) * (1 - ease(b - .2, b, t)) * abs(sin(t * 9 + i))


def penonton(m, t):
    bangku(m)
    for j in range(3):
        a = 15.3 + .42 * j
        u = ease(a, a + .3, t)
        if u > 0:
            gelas(m, V(-3.7 + .7 * j, .9 + 1.0 * (1 - u) ** 2, 7.6 - .7 * (1 - u)), 1.15)
    siap = ease(14.9, 15.2, t)
    if siap > 0 and m.shot not in ('maju', 'magrib'):
        P = V(-1.15, 0, 8.6)
        A = rot(-.05) @ tilt(-.12)
        for s in (-1, 1):
            m.rod(P + V(.6 * s, 0, -.32), P + V(.45 * s, 2.0 * siap, -.36), .05, KAYU)
        c = P + up * (.35 + 1.05 * siap)
        rbox(m, c, (1.75 * siap, 1.35 * siap, .1), 160, R=A, r=.04)
        if siap > .95:
            fit(m, 'TARUHAN KOPI', c + A @ V(0, .42, .07), 1.5, .24, KUNING, A)
            fit(m, 'MASUK : 1', c + A @ V(0, .05, .07), 1.3, .27, KREM, A)
            fit(m, 'GAGAL : 9', c + A @ V(0, -.36, .07), 1.3, .27, 161, A)
    lelah = ease(20.7, 21.2, t)
    ke = 0.
    mx = V(-1.2, 1.4, .3) if t < 17.3 else V(*kemudi(t)[:1], 1.4, kemudi(t)[1])
    # Pak Kopi: menggoyang telunjuk, lalu kartu "2 CM"
    o = TONTON['Kopi']
    y = .35
    A = rot(y)
    ng = bump(t, 13.0, 15.0) ** .3 if 13.0 < t < 15.0 else 0.
    kartu = ease(23.8, 23.98, t)
    if kartu > 0:
        o = TONTON['Kopi']
        c = o + V(.45, 2.0, .95)
        plang(m, c, rot(.1) @ roll(.05 * sin(t * 6)), '2 CM', 1.5 * kartu, .85 * kartu, KREM, 161)
        tangan = [c + V(-.72, -.1, .02), c + V(.72, -.1, .02)]
    else:
        tangan = [o + A @ V(-.35, 1.75 + .5 * bump(t, 11.4, 12.9), .55),
                  o + A @ V(.62 + .2 * ng * sin(t * 13), 1.5 + 1.0 * ng, .55)]
        if t < 15.2:
            gelas(m, tangan[0] + V(0, .02, .1), 1.)
    h = .1 * tawa(t, 15., 17.4, 0)
    tokoh(m, t, KOPI, o, y, tangan, naik=0, bob=h, turn=(-.25 if t < 15 else .2 * sin(t * 2)) - .1, nod=-.08 - .1 * h * 5 + .1 * lelah,
          expression='determined' if ng else 'neutral' if kartu or lelah > .5 else 'smile')
    m1 = ease(14.8, 15.1, t)
    # Bude: datang, menutup mulut lalu tertawa menunjuk
    p = R_BUDE.pos(t)
    B = rot(.15)
    if t > R_BUDE.t1:
        g = tawa(t, 13.2, 17.3, 1)
        tangan = [p + B @ V(-.45, 1.6, .5), p + B @ V(.75 + .1 * sin(t * 5), 2.4 + .4 * sin(t * 6), .5)]
        if lelah > .5:
            tangan = [p + B @ V(-.35, 1.7, .5), p + B @ V(.38, 1.75 + .5 * bump(t, 21.6, 22.8), .55)]
    else:
        tangan, g = None, 0.
    jalan(m, t, BUDE, R_BUDE, muka=.15, tangan=tangan, turn=.25 * sin(t * 1.7), nod=-.12 * g,
          expression='smile' if lelah < .5 else 'blink' if 21.6 < t < 22.8 else 'neutral', **({'bob': .08 * g} if t > R_BUDE.t1 + .02 else {}))
    # Pak RT: terpingkal
    p = R_RT.pos(t)
    g = tawa(t, 13.6, 17.3, 2)
    tangan = None
    if t > R_RT.t1:
        C = rot(-.2)
        tangan = [p + C @ V(-.35, 1.55 + .06 * g, .48), p + C @ V(.35, 1.6 + .06 * g, .48)]
        if m1 > 0 and lelah < .5:
            tangan[1] = p + C @ V(.5, 1.5 + .75 * bump(t, 15.1, 16.0), .7)
    jalan(m, t, RT, R_RT, pid=1, muka=-.2, tangan=tangan, turn=-.2 + .15 * sin(t * 1.3), nod=.16 * g,
          expression='squint' if 13.6 < t < 17.3 else 'surprised' if t < 17.4 or 18.2 < t < 19.2 or 20 < t < 20.6 else 'sad', **({'bob': .06 * g} if t > R_RT.t1 + .02 else {}))
    if m.shot == 'maju':                                       # kamera lewat di tempatnya
        return
    p = R_UDIN.pos(t)
    tangan = None
    if t > R_UDIN.t1:
        C = rot(-.35)
        q = .35 * abs(sin(t * 7)) * (1 - lelah)
        tangan = [p + C @ V(-.6, 2.3 + q, .4), p + C @ V(.6, 2.3 + q, .4)] if t < 20.8 else None
    jalan(m, t, UDIN, R_UDIN, pid=1, muka=-.35, tangan=tangan, turn=-.15, expression='smile' if t < 20.8 else 'blink' if sin(t * 3) > .2 else 'neutral')


# ------------------------------------------------------------------ antrean malam
def antrean(m, t, dekat=True):
    if dekat:
        gerobak(m, V(-2.7, 0, -4.6), t)
        o = V(-1.1, 0, -3.9)
        k = abs(sin(t * 11))
        tangan = [o + V(-.35, 1.9, .55), o + V(.3, 2.1 + .3 * k, .55)]
        m.shape(tangan[0] + V(0, .06, .05), [.1, .2, .22], [0, .1, .2], KREM, n=15)
        m.rod(tangan[1], tangan[1] + V(-.35, -.05, .05), .025, KROM, n=6)
        tokoh(m, t, BAKSO, o, .1, tangan, turn=.2 * sin(t * 2), nod=.06 * k, expression='determined')
    for i, (s, x, z, k) in enumerate(((OJOL, -3.4, -8.0, 174), (KURIR, -1.7, -8.8, 176), (IBU, .1, -8.2, 234))):
        kl = max(0., sin(t * 8 + 2.1 * i))
        pengendara(m, t, s, V(x, 0, z), .06 * (1 - i), k, i, nod=.1 * kl, turn=.3 * sin(t * 1.6 + 2 * i), lean=.08 + .08 * kl,
                   expression=('determined', 'squint', 'surprised')[i])
    for i, (s, x, z) in enumerate(((MANTEN, -2.7, -13.2), (PENGANTIN, -1.2, -13.0))):
        o = V(x, 0, z)
        a = t * 5 + i * 2
        if s is PENGANTIN:
            tangan = [o + V(-.5, 3.3 + .06 * sin(a), .2), o + V(.45, 1.7, .5)]
            for j in range(9):
                m.ball(tangan[1] + V(.13 * cos(j * 2.4), .12 + .1 * (j % 3), .1 * sin(j * 2.4)), .09, (234, 172, 173)[j % 3], n=9, m=7)
        else:
            tangan = [o + V(-.6, 1.4, .3), o + V(.35, 2.0 + .1 * sin(a), .6)]
            m.box(tangan[1] + V(0, .05, .08), (.2, .22, .04), 158)          # jam yang dilihat terus
        tokoh(m, t, s, o, .1, tangan, turn=.25 * sin(t * 1.8 + i), nod=.12 if s is MANTEN else 0., expression='surprised' if s is PENGANTIN else 'sad')
    # payung dan hantaran rombongan di belakang mereka
    for i in range(3):
        c = V(-3.6 + 1.6 * i, 3.9 + .08 * sin(t * 3 + i), -15.0)
        m.rod(c - up * 3.2, c + up * .1, .035, 158, n=7)
        for j in range(8):
            a = j * pi / 4
            q = np.array([[c + up * .35, c + up * .35], [c + V(1.0 * cos(a), 0, 1.0 * sin(a)), c + V(1.0 * cos(a + pi / 4), 0, 1.0 * sin(a + pi / 4))]])
            m.add(q, (161, 184)[(i + j) % 2], closed=False)
            m.add(q[:, ::-1], (161, 184)[(i + j) % 2], closed=False)


def cahaya_malam(m, t):
    for p in G.LAMPU:
        for j in range(4):
            m.air.emit(p - up * (.4 + 1.1 * j), .5 + .35 * j, .055, 2, j)
        for j in range(4):                                     # laron
            a = t * (3 + j) + j * 2
            m.ball(p + V(.6 * cos(a), -.2 + .2 * sin(a * 1.7), .5 * sin(a)), .03, 196, n=6, m=4)


# ------------------------------------------------------------------ kasur bekas
KASUR = V(-2.35, 0, 11.9)


def pantul(t, i):
    a = (t - 30.0 - .27 * i) / .56
    u = a % 1
    return 1.0 * 4 * u * (1 - u), u, int(np.floor(a))


def kasur(m, t):
    tek = [max(0., 1 - pantul(t, i)[0] * 4) for i in (0, 1)]
    for i, dx in enumerate((-.75, .75)):
        rbox(m, KASUR + V(dx, .27 - .07 * tek[i], 0), (1.5, .5 - .14 * tek[i], 2.2), 171 if i else 171, r=.18)
        for j in range(3):
            m.box(KASUR + V(dx, .53 - .14 * tek[i], -.7 + .7 * j), (1.3, .02, .12), KREM)
    for i, (s, dx) in enumerate(((BOCAH, -.72), (ADIK, .72))):
        h, u, n = pantul(t, i)
        o = KASUR + V(dx, .5 - .14 * tek[i], 0)
        f = sin(pi * u)
        A = rot(pi * (i == 0) * 0 + .25 * (1 - 2 * i))
        q = o + up * h
        tangan = [q + A @ V(d * (.7 + .3 * f) / .72 * .8, 1.9 + 1.1 * f, .1) for d in (-1, 1)]
        kaki = [(o + A @ V(.22 * d, h / .72 + .25 * f, -.25 * f), None, A) for d in (-1, 1)]
        tokoh(m, t, s, o, .25 * (1 - 2 * i), [o + (p - o) for p in tangan], feet=kaki, sc=.72, bob=h / .72 - .15 * tek[i],
              turn=.3 * sin(t * 3 + i), expression='smile')


# ------------------------------------------------------------------ ban raksasa
TB = V(-2.0, 0, -28.)
ANGKAT, DORONG = 43.62, 47.9


def ban(m, t):
    r = 1.75
    h = ease(ANGKAT, ANGKAT + .4, t) * (1 - ease(48.15, 48.4, t))
    getar = .06 * sin(t * 5)
    x = 1.55 * ease(DORONG, DORONG + .34, t)
    o = TB + V(x, 0, 0)
    gepeng = 1 - .045 * (1 - h) * ease(39.3, 39.6, t)
    A = roll(pi / 2)
    n0 = len(m.v)
    m.shape(o + up * r, [.9, r * .94, r, r, r * .94, .95, .9], [-.62, -.62, -.45, .45, .62, .62, .5], HITAM, R=A, n=49)
    for s in (-1, 1):
        roda(m, o + up * r + V(-.38 * s, 0, 0), rot(0), 0., r * .8, KROM, side=-s)
    for j in range(26):
        a = j * 2 * pi / 26
        for q in (-.28, .28):
            m.box(o + up * r + V(q, r * cos(a), r * sin(a)), (.42, .1, .2), 156, R=tilt(a) @ rot(.4 * np.sign(q)))
    for a in m.v[n0:]:
        a[:, 1] *= gepeng
    m.shade(o, 1.0, .9)
    # beban: balok besi "BERAT MOBIL" di atas ban
    datang = ease(38.75, 39.35, t)
    y = 2 * r * gepeng + .06 + (1.15 + getar) * h + 5 * (1 - datang) ** 2
    c = o + up * (y + .62)
    R = roll(.05 * h * sin(t * 4))
    rbox(m, c, (2.7, 1.2, 1.9), 173 if h < .5 else 174, R=R, r=.16)
    m.box(c + R @ V(0, 0, .96), (2.3, .8, .03), KREM, R=R)
    fit(m, 'BERAT MOBIL' if h < .5 else 'RINGAN', c + R @ V(0, 0, .985), 2.05, .6, 161 if h < .5 else 174, R)
    rbox(m, c + R @ V(0, .72, 0), (1.0, .28, .4), BESI, R=R, r=.1)
    if h < .5 and t > 40.9:                                    # panah tindihan berdenyut
        s = ease(40.9, 41.2, t) * (1 + .1 * sin(t * 12))
        for q, z in ((0., 2.05), (1.12, .98)):
            panah(m, o + V(q, 3.35, z), o + V(q, 3.35 - 1.75 * s, z), 200)
    if 47.0 < t < 48.05:
        s = ease(47.0, 47.3, t)
        panah(m, o + V(.8, 2.3, 1.2), o + V(.8 + 1.25 * s, 2.3, 1.2), 200, .17)
    # Udin mendorong sekuat tenaga, tak bergeser sampai bebannya terangkat
    coba = ease(39.6, 39.9, t) * (1 - ease(42.3, 42.7, t))
    siap = ease(46.6, 46.9, t)
    p = TB + V(-1.85, 0, 1.0)
    kuat = coba * sin(t * 31) * .025
    geser = 1.2 * ease(DORONG, DORONG + .34, t)
    yaw = pi / 2
    if t < DORONG:
        feet, pp = planted(p, yaw, 3000, .3), p
    elif t < DORONG + .34:
        u = (t - DORONG) / .34
        pp = p + V(geser, 0, 0)
        feet = [(p + V(1.2 * ease(.0, .62, u), .3 * bump(u, 0, .62), .3), None, rot(yaw)), (p + V(1.2 * ease(.38, 1, u), .3 * bump(u, .38, 1), -.3), None, rot(yaw))]
    else:
        pp = p + V(1.2, 0, 0)
        feet = planted(pp, yaw, 3010, .3)
    pegang = max(coba, siap)
    kaget = bump(t, 43.6, 45.6)
    tangan = [lerp(pp + V(.1, 1.4, .6), V(TB[0] + x - .66, 1.75, TB[2] + 1.2), pegang) + V(kuat, 0, 0),
              lerp(pp + V(.15, 1.5 + 1.6 * kaget, -.4), V(TB[0] + x - .66, 1.35, TB[2] + .7), pegang)]
    tokoh(m, t, UDIN, pp, yaw, tangan, feet=feet, lean=.04 + .3 * pegang + kuat, bob=-.12 * pegang, turn=-1.0 + .25 * pegang, nod=-.25 * kaget,
          expression='squint' if coba > .5 or t > DORONG - .1 and t < 48.3 else 'surprised' if kaget > .1 else 'smile' if t > 44 else 'neutral')
    if coba > .4:
        for j in range(4):
            u = (t * 1.5 + j / 4) % 1
            m.ball(pp + V(-.1 - .6 * u, 3.0 + .5 * u - 1.0 * u * u, 1.0 + .3 * (j % 2)), V(.05, .08, .05) * (1 - .4 * u), 206, n=7, m=6)
    u = (t - DORONG) / .8
    if 0 < u < 1:
        for j in range(12):
            m.air.emit(o + V(-1.0 - .5 * u * (j % 3), .2 + .4 * u * (j % 2), -1 + .2 * j), .2 + .5 * u, .5 * (1 - u), 1, j)


def panah(m, a, b, k, r=.13):
    d = b - a
    n = np.linalg.norm(d)
    if n < .5:
        return
    d = d / n
    m.rod(a, a + d * (n - .4), r, k, n=13)
    m.shape(a + d * (n - .42), [r * 2.4, r * 2.4, .01], [0, .03, .44], k, R=align(d), n=17)


# ------------------------------------------------------------------ sorak dan pagi
def sorak(m, t):
    x = PX - 1.42
    reg = [(BAGAS, V(-1.35, 0, 3.6)), (RT, V(-2.6, 0, 1.6)), (UDIN, V(.1, 0, 4.0)), (BUDE, V(-.4, 0, .8)), (BAKSO, V(-3.4, 0, -.8)), (KOPI, V(-2.75, 0, 5.4))]
    for i, (s, o) in enumerate(reg):
        a = (t - 53.62 - .09 * i) / .5
        n = int(np.floor(a))
        u = a % 1
        aktif = a > 0 and t < 56.9
        if s is KOPI:
            o1 = o
            g = ease(54.9, 55.3, t)
            tangan = [o1 + V(-.5, 1.75, .6), o1 + V(.55, 1.75, .6)]
            rbox(m, o1 + V(0, 1.78, .75), (1.5, .08, .7), KAYU, r=.04)
            for j in range(3):
                gelas(m, o1 + V(-.45 + .45 * j, 1.83, .75), 1.)
            tokoh(m, t, s, o1, .05, tangan, nod=.12 * g, turn=.2 * sin(t * 2), bank=.04 * sin(t * 6), expression='sad' if t > 54.6 else 'surprised')
            continue
        h = .55 * 4 * u * (1 - u) if aktif and u < .8 else 0.
        h = .55 * sin(pi * min(1, u / .8)) if aktif and u < .8 else 0.
        w = .3 * sin(t * 10 + i)
        yaw = (-.1, .3, -.25, .5, .3)[i]
        A = rot(yaw)
        tangan = [o + A @ V(-.65 + .1 * w, 3.0 + w * .5 + h, .15), o + A @ V(.65 + .1 * w, 3.0 - w * .5 + h, .15)] if a > 0 else None
        tokoh(m, t, s, o, yaw, tangan, naik=h, pid=300 + 10 * n, turn=.2 * sin(t * 4 + i), nod=-.1, expression='smile')
    if t > 53.6:                                               # serpihan kertas
        for j in range(70):
            r = np.random.default_rng(j)
            a = 53.62 + .5 * r.uniform()
            d = t - a
            if d > 0:
                p = V(-4 + 7 * r.uniform(), 2.4, -1 + 7 * r.uniform())
                y = p[1] + 4.6 * (1 - exp(-3 * d)) - 1.5 * d
                if y > .05:
                    m.box(V(p[0] + .3 * sin(3 * d + j), y, p[2]), (.16, .02, .1), 230 + j % 5, R=rot(d * 5 + j) @ tilt(d * 7 + j))


R_KERJA = Route([(56.6, -4.0, -2.6), (57.4, -3.2, -1.2), (58.3, -1.6, .3), (59.0, -.35, 1.0)])


def pagi(m, t):
    o = R_KERJA.pos(t)
    toleh = -.0
    maju = ease(59.3, 59.65, t) * (1 - ease(60.2, 60.45, t))
    mundur = ease(60.3, 60.55, t) * (1 - ease(61.6, 62.0, t))
    goyang = ease(63.75, 64.05, t) * (1 - ease(65.1, 65.35, t))
    jatuh = ease(61.9, 62.25, t)
    y = 1.15
    A = rot(y)
    if t < R_KERJA.t1 - .02:
        hd = o + rot(R_KERJA.heading(t)) @ V(.55, 1.35, .1)
        jalan(m, t, BAGAS, R_KERJA, pid=7, muka=y, tangan=[o + rot(R_KERJA.heading(t)) @ V(-.5, 1.55, .1 + .3 * sin(t * 9)), hd], expression='smile')
        koper(m, hd, R_KERJA.heading(t))
        return
    sedih = 'smile' if t < 59.7 else 'surprised' if t < 61.5 else 'sad' if t < 63.8 or t > 65.2 else 'determined'
    kuat = goyang * .1 * sin(t * 15)
    hd = o + A @ V(.62, 1.35, .15)
    pgn = [V(PX - 1.45, 1.5 + kuat, 1.9), V(PX - 1.45, 1.5 + kuat, 1.0)]
    # maju satu langkah ke pintu mobil sebelum menggoyang sendirian
    R2 = Route([(63.1, *R_KERJA.pos(99)[[0, 2]]), (63.7, .05, 1.35)])
    q = R2.pos(t)
    if t > 63.1:
        o = q
        feet = R2.gait(t, idbase=900) if t < 63.68 else planted(o, y, 12800)
    else:
        feet = planted(o, y, 12700)
    bebas = [o + A @ V(-.6, 1.35 - .1 * jatuh, .2), o + A @ V(.6, 1.35 - .1 * jatuh, .2)]
    garuk = bump(t, 61.2, 62.0)
    bebas[0] = bebas[0] + V(.1, 1.7 * garuk, .1)
    tangan = [lerp(a, b, goyang) for a, b in zip(bebas, pgn)]
    tokoh(m, t, BAGAS, o, y, tangan, feet=feet, lean=.03 + .22 * goyang + .08 * ease(65.2, 65.5, t) + .3 * kuat,
          bob=-.08 * goyang - .06 * jatuh, turn=-.75 * (1 - maju) * (1 - mundur) - 1.15 * maju + 1.15 * mundur, nod=.03 + .16 * ease(65.2, 65.5, t), expression=sedih)
    if jatuh < .01:
        koper(m, hd, y)
    else:                                                      # koper merosot
        p0 = R_KERJA.pos(99) + A @ V(.62, 1.35, .15)
        koper(m, V(p0[0], lerp(p0[1], .66, min(1, jatuh * 1.2)), p0[2]) + V(-.05, 0, .1) * jatuh, y, .12 * jatuh)


def koper(m, h, yaw, miring=0.):
    A = rot(yaw) @ roll(miring)
    m.shade(V(h[0], 0, h[2]), .5, .2, .5)
    rbox(m, h - A @ V(0, .42, 0), (.28, .62, .95), KAYU, R=A, r=.08)
    m.rod(h + A @ V(0, -.02, -.18), h + A @ V(0, -.02, .18), .035, HITAM)
    for s in (-1, 1):
        m.rod(h + A @ V(0, -.02, .18 * s), h + A @ V(0, -.13, .2 * s), .03, HITAM, n=6)
        m.box(h - A @ V(-.145, .3, .25 * s), (.02, .1, .09), EMAS, R=A)


# ------------------------------------------------------------------ semua babak
R_REGU = {s.name: (s, Route(k)) for s, k in (
    (RT, [(34.7, -3.4, 7.5), (35.4, -3.1, 3.6), (35.95, -2.4, .45)]),
    (BAKSO, [(34.7, -2.9, -8.0), (35.4, -3.1, -4.6), (36.0, -2.35, -2.55)]),
    (UDIN, [(34.7, -.9, 9.6), (35.35, -2.6, 4.6), (36.05, -2.3, -1.05)]))}


def animate(m, t):
    tetangga(m)
    s = m.shot
    if s.startswith('ban'):
        cahaya_malam(m, t)
        ban(m, t)
        mobil_bagas(m, 40.)
        return
    mobil_bagas(m, t)
    if 24.9 < t < 56.7:
        cahaya_malam(m, t)
    if t < 3.02:                                               # hook
        pendorong(m, t, HOOK)
        o = V(-3.3, 0, -3.2)
        h = .3 * abs(sin(t * 7))
        tokoh(m, t, BUDE, o, .4, [o + V(-.6, 3.0 + h, .3), o + V(.6, 3.1 + h, .3)], naik=0., bob=.1 * h, turn=.1, expression='smile')
        o = V(-4.1, 0, -.6)
        tokoh(m, t, KOPI, o, .9, [o + V(.2, 1.7, .5), o + V(.7, 2.5 + .2 * sin(t * 9), .3)], turn=-.35, expression='surprised')
    elif t < 10.05:                                            # mengukur celah
        a = ease(3.55, 4.25, t)
        pita(m, V(.78, 0, -2.9), V(.78, 0, -2.9 + 6.4 * a), KUNING, '4 M', ukur=0.)
        b = ease(5.4, 6.2, t)
        pita(m, V(PX, 0, -3.4), V(PX, 0, -3.4 + 6.4 * b), KUNING, '4 M', ukur=0.)
        A = tilt(-.38)
        for tt, p, tx, w in ((3.5, V(-1.2, 4.25, -.2), 'MOBIL 4 M', 2.5), (5.3, V(PX + .1, 4.15, -5.0), 'CELAH 4 M', 2.5)):
            u = ease(tt, tt + .22, t) * (1 + .25 * bump(t, tt + .05, tt + .35)) * (1 - ease(7.9, 8.1, t))
            if u > .05:
                plang(m, p + up * .06 * sin(t * 3 + tt), A, tx, w, .8, KREM, 161, sc=u)
        u = ease(6.8, 7.0, t) * (1 + .25 * bump(t, 6.85, 7.15)) * (1 - ease(7.9, 8.1, t))
        if u > .05:
            plang(m, V(PX + .1, 3.3, -4.7) + up * .06 * sin(t * 3 + 5), A, '+ SEJENGKAL', 2.5, .62, KUNING, TULIS, sc=u)
        c = ease(6.85, 7.1, t)
        if c > 0:
            pita(m, V(PX, 0, 3.0), V(PX, 0, 3.0 + .42 * c), MERAH, '', w=1.0, y=.05, ukur=0)
        o = V(1.95, 0, 1.2)
        geleng = ease(6.8, 7.2, t)
        y = -.35
        A = rot(y)
        sp = .16 * sin(t * 7)
        tangan = [o + A @ V(-.6, 1.4 + .2 * sin(t * 3), .4), o + A @ V(.6, 1.4, .3)]
        if geleng > 0:                                         # menunjukkan ukuran sejengkal
            q = o + A @ V(0, 2.05, .85)
            tangan = [lerp(tangan[0], q + A @ V(-.3, 0, 0), geleng), lerp(tangan[1], q + A @ V(.3, 0, 0), geleng)]
        tokoh(m, t, BAGAS, o, y, tangan, turn=.5 * sin(t * 2.2) * (1 - geleng), nod=.25 * (1 - geleng) + .05, expression='surprised' if t > 6.8 else 'neutral')
        bangku(m)
        o = TONTON['Kopi']
        gelas(m, o + V(.05, 2.25 + .1 * sin(t * 3), .6), 1.)
        tokoh(m, t, KOPI, o, .8, [o + V(-.1, 2.2 + .1 * sin(t * 3), .6), o + V(.7, 1.4, .3)], pid=600, turn=.2, expression='smile')
        ayam(m, t, V(-2.2, 0, 8.9), 1.2 + .5 * sin(t * .7))
    elif t < 25.0:
        penonton(m, t)
        if t < 17.3:
            o = V(.95, 0, 2.6)
            g = ease(13.3, 13.6, t)
            tangan = [o + V(-.45, 1.4 + 1.95 * g, .15), o + V(.55, 1.4 + 1.95 * g, .15)]
            tokoh(m, t, BAGAS, o, -.25, tangan, turn=.4 * sin(t * 2), expression='sad' if t > 13.3 else 'surprised')
        else:                                                  # Bagas menengok dari jendela
            x, z, y = kemudi(t)
            A = rot(y)
            kag = bump(t, 18.28, 18.7) - bump(t, 19.98, 20.4)
            hip = V(x, 0, z) + A @ V(-1.05, 1.05, .15)
            blk = ease(17.3, 17.6, t) * (1 - ease(18.9, 19.15, t))
            pose_jendela(m, t, hip, y, blk, kag)
    elif t < 30.32:                                            # antrean
        antrean(m, t)
        o = V(-1.0, 0, 5.4)
        tokoh(m, t, BAGAS, o, .1, [o + V(-.5, 3.3, .15), o + V(.5, 3.3 + .05 * sin(t * 9), .15)], turn=.5 * sin(t * 3), expression='surprised')
    elif t < 34.78:                                            # kasur
        kasur(m, t)
        antrean(m, t)
        o = V(-.35, 0, 7.4)
        h = pantul(t, 0)[0]
        ide = ease(33.45, 33.75, t)
        y = -.55 + .5 * ide
        tangan = [o + V(-.5, 1.4, .3), o + V(.35, 1.4 + .95 * ease(32.2, 32.6, t), .52)]
        tangan[1] = lerp(tangan[1], o + V(.75, 3.2, .4), ide)
        tokoh(m, t, BAGAS, o, y, tangan, turn=-.15 * (1 - ide), nod=(.12 - .22 * h) * (1 - ide) - .04 * ide, bob=.06 * bump(t, 33.6, 34.),
              feet=planted(o, -.2, 1700), expression='smile' if ide > .5 else 'surprised' if t > 31.2 else 'sad')
    elif t < 38.25:                                            # pegang mobilnya
        if t < 36.1:
            x = lompat(t, AKSI)[0]
            for k, (sp, R) in R_REGU.items():
                if t < R.t1 - .02:
                    jalan(m, t, sp, R, pid=20, expression='determined')
                else:
                    o = R.pos(99)
                    muka = pi / 2 - .12
                    y = lerp_yaw(R.heading(R.t1 - .1), muka, ease(R.t1 - .02, R.t1 + .15, t))
                    tokoh(m, t, sp, o, y, feet=planted(o, muka, 1000 * (CAST.index(sp) + 1) + 40), expression='determined')
            o = V(x - 1.95, 0, 1.95)
            y = lerp_yaw(.2, pi / 2 - .12, ease(35.6, 35.95, t))
            A = rot(y)
            aj = 1 - ease(35.6, 35.95, t)
            tokoh(m, t, BAGAS, o, y, [lerp(V(x - 1.42, 1.35, 2.2), o + A @ V(-.75, 2.9 + .35 * sin(t * 12), .3), aj),
                                       lerp(V(x - 1.42, 1.35, 1.45), o + A @ V(.75, 2.9 - .35 * sin(t * 12), .3), aj)],
                  feet=planted(o, pi / 2 - .12, 1800), turn=-.3 - .65 * (1 - aj), expression='smile' if aj > .5 else 'determined')
        else:
            pendorong(m, t, AKSI)
        if t > 35:
            o = V(-3.7, 0, -4.4)
            tokoh(m, t, BUDE, o, .6, [o + V(-.5, 2.9 + .3 * abs(sin(t * 7)), .3), o + V(.6, 2.9 + .3 * abs(sin(t * 7)), .3)], turn=-.2, expression='smile')
        antrean(m, t, dekat=False)
    elif t < 53.6:
        pendorong(m, t, AKSI)
        o = V(-3.9, 0, 3.4 if m.shot != 'mantul2' else 6.)
        tokoh(m, t, BUDE, o, .6, [o + V(-.5, 2.9 + .3 * abs(sin(t * 7)), .3), o + V(.6, 2.9 + .3 * abs(sin(t * 7)), .3)], turn=-.2, expression='smile')
        antrean(m, t, dekat=False)
    elif t < 56.68:
        sorak(m, t)
        antrean(m, t, dekat=False)
    else:
        pagi(m, t)
        ayam(m, t, V(-2.6, 0, 4.4 + .3 * sin(t * .8)), 1.5 + sin(t * .9))
        ayam(m, t + 1.7, V(-1.9, 0, 6.0), -.4 + .6 * sin(t * .6))


def pose_jendela(m, t, hip, y, blk, kag):
    """Bagas duduk di mobil, kepala dan badan menjulur dari jendela kiri."""
    bank = .62
    B = rot(y) @ roll(bank)
    a, b = hip + B @ V(-.35, .95, .1), hip + B @ V(.3, .9, .1)
    pg = hip + rot(y) @ V(-.52, .72, .55)
    n = 'Bagas'
    hd, H = pose(m, t, BAGAS, hip - up * 1.36, yaw=y, bank=bank, lean=.1 * kag, hip_anchor=hip, draw_limbs=False,
                 turn=-.35 - 1.5 * blk, nod=.25 * kag, expression='squint' if abs(kag) > .3 else 'determined' if t < 21.5 else 'sad')
    B = rot(y) @ roll(bank) @ tilt(.1 * kag)
    h2 = hd - B @ V(0, 1.49, .082)
    shell(m, h2, B, 241, .3, 1.02, 1.09, n=9)
    m.leg(a, (a + pg) / 2 + V(-.12, -.05, 0), pg, -1, .032)
