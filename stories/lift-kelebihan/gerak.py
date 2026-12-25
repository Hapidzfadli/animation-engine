"""Lift Kelebihan Satu Orang: tokoh, benda bawaan, dan gerak. Semua fungsi murni terhadap detik narasi."""
from math import pi, sin, cos, exp, atan2

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec, pose
from engine.core import V, rot, roll, tilt, up, ease, eye3

import lobi as G
from lobi import SC, kabin, pintu, plang, penunjuk, jam, AIR, ABU, BALIK
from bahan import rbox, label, fit, KREM, HITAM, KROM, KAYU, KUNING, MERAH, BESI, EMAS, TULIS
from busana import shell, ring, collar, suit, dress, belt, cap, mustache, headphones, body, front

KULIT = '#fffefa'
LENGTH = 60.0


def orang(n, gaya, baju, rambut='#1a1423', topi=None, ex='smile'):
    kw = dict(hair=rambut, cheek='#ffb1ad', expression=ex)
    if topi:
        kw['hat'] = topi
    return CharacterSpec(n, gaya, KULIT, baju, baju, **kw)


IBU = orang('IbuHamil', 'curl', '#fb5280', '#3a2016')
BOS = orang('PakBos', 'swept', '#662b9e', '#8a8590')
GALON = orang('Galon', 'plain', '#1a80fa')
MAGANG = orang('Magang', 'swept', '#f7faff', '#2a1a14')
COWOK = orang('Cowok', 'knit', '#fabd1a', topi='#19b86a')
SATPAM = orang('Satpam', 'plain', '#1f3380')
MBAK = orang('Mbak', 'curl', '#ed333d', '#2b1830')
KAKEK = orang('Kakek', 'plain', '#1aad99')
KURIR = orang('Kurir', 'plain', '#ff781a')
CAST = (IBU, BOS, GALON, MAGANG, COWOK, SATPAM, MBAK, KAKEK, KURIR)
NAMA = {s.name: s for s in CAST}
BAJU = dict(Galon=(247, 248), Magang=(242, 248), Cowok=(245, 171), Satpam=(250, 250), Mbak=(243, 160), Kakek=(251, 155), Kurir=(252, 248))
UKURAN = dict(IbuHamil=.98, PakBos=1.3, Galon=1.08, Magang=.9, Cowok=.98, Satpam=1.24, Mbak=1.04, Kakek=.93, Kurir=1.13)

# Tempat berdiri di kabin: baris depan pendek, baris belakang tinggi, semua wajah terlihat
SLOT = dict(Magang=(-1.42, -.62), IbuHamil=(0., -.55), Cowok=(1.42, -.65), Galon=(-.72, -1.85), Mbak=(.82, -1.8), Kakek=(2.0, -1.6),
            Satpam=(-1.8, -2.95), PakBos=(.2, -3.0), Kurir=(1.72, -3.0))
PINGGIR = [(-1.62, -1.75), (1.62, -1.75), (-2.25, -.85), (2.25, -.85), (-2.1, -2.95), (2.1, -2.95), (-.72, -3.1), (.78, -3.1)]
# Tempat di lobi sesudah keluar
LUAR = dict(Magang=(-1.42, 9.0), IbuHamil=(0., 9.1), Cowok=(1.42, 9.0), Galon=(-.95, 10.6), PakBos=(1.0, 10.8), Kakek=(-2.45, 10.1),
            Satpam=(-2.1, 12.1), Mbak=(.05, 12.3), Kurir=(2.3, 12.1))
DEKAT = dict(PakBos=(-2.5, 4.4), Galon=(2.3, 4.2), Mbak=(-1.0, 5.6), IbuHamil=(.7, 5.2), Kakek=(-3.4, 6.2), Magang=(2.0, 6.6),
             Cowok=(3.4, 6.0), Satpam=(-1.9, 7.6), Kurir=(.7, 7.6))
TIT = (8.48, 58.3)                                               # alarm berbunyi


def bump(t, a, b):
    return sin(pi * min(1., max(0., (t - a) / (b - a))))


def yaw_to(a, b):
    d = np.asarray(b, float) - np.asarray(a, float)
    return atan2(d[0], d[-1])


def wrap(a):
    return (a + pi) % (2 * pi) - pi


def planted(o, yaw, pid, wide=.24):
    A = rot(yaw)
    return [(o + A @ V(-wide, 0, .04), pid, A), (o + A @ V(wide, 0, -.04), None if pid is None else pid + 1, A)]


class Route:
    def __init__(self, keys):
        ks = np.array(keys, float)
        self.t0, self.t1 = ks[0, 0], ks[-1, 0]
        self.f = PchipInterpolator(ks[:, 0], np.column_stack([ks[:, 1], ks[:, 0] * 0, ks[:, 2]]), axis=0)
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


# ------------------------------------------------------------------ benda bawaan
def galon(m, p, R, s=1.):
    m.shape(p, np.array([.01, .4, .44, .44, .41, .44, .44, .41, .34, .15, .14]) * s,
            np.array([0, 0, .06, .3, .35, .4, .64, .7, .8, .87, .95]) * s, AIR, R=R, n=27)
    m.shape(p, np.array([.17, .17, .01]) * s, np.array([.9, 1.0, 1.01]) * s, 171, R=R, n=19)
    m.box(p + R @ V(0, .36, .415) * s, V(.42, .3, .06) * s, KREM, R=R)


def keringat(m, t, hd, H, n=3, s=1.):
    for j in range(n):
        u = (t * 1.3 + j / n) % 1
        d = -1 if j % 2 else 1
        p = hd + H @ V(d * (.5 + .22 * u) * s, (.38 + .1 * j + .25 * u - .7 * u * u) * s, .18)
        m.ball(p, V(.055, .085, .055) * s * (1 - .5 * u), 231, n=9, m=7)


def bawaan(n, t, i):
    """Letak tangan bawaan (ruang tokoh, sebelum skala)."""
    w = .03 * sin(t * 2.1 + i)
    return dict(IbuHamil=((-.3, 1.55 + w, .78), (.3, 1.98 + w, .74)), PakBos=((-.4, 1.72 + w, .5), (.4, 1.72 - w, .5)),
                Galon=((-1.0, 2.45, .3), (.56, 1.45 + w, .2)), Magang=((-.3, 1.8 + w, .58), (.3, 1.9 + w, .58)),
                Cowok=((-.5, 1.45, .2), (.26, 1.98 + w, .6)), Satpam=((-.5, 1.55 + w, .22), (.5, 1.55 - w, .22)),
                Mbak=((-.55, 1.45, .15), (.42, 1.98 + w, .5)), Kakek=((-.55, 1.4, .15), (.56, 1.5, .42)),
                Kurir=((-.44, 1.6 + w, .62), (.44, 1.6 + w, .62)))[n]


def tokoh(m, t, spec, o, yaw, tangan=None, feet=None, pid=0, wide=.24, naik=0., alat=True, basah=0, sc=None, kaki=None, **kw):
    """Tokoh dengan pakaian dan bawaannya. tangan = dua titik di ruang tokoh (None = pegangan biasa)."""
    o = np.asarray(o, float)
    A = rot(yaw)
    i = CAST.index(spec)
    n = spec.name
    sc = UKURAN[n] if sc is None else sc
    w = t * 1.7 + i * 1.3
    biasa = bawaan(n, t, i)
    if tangan is None:
        tangan = (None, None)
    hands = [o + A @ V(*(b if h is None else h)) + up * naik / sc for h, b in zip(tangan, biasa)]
    if feet is None:
        feet = planted(o, yaw if kaki is None else kaki, None if pid is None else 1000 * (i + 1) + pid, wide)
        if naik > .01:
            feet = [(f[0] + up * naik / sc, None, A) for f in feet]
    else:                                                        # jejak dunia dikembalikan ke ruang sebelum skala
        feet = [(o + (f[0] - o) / sc, *f[1:]) for f in feet]
    m.shade(o, .5 * sc / (1 + naik), .32 * sc / (1 + naik), .8 / (1 + naik))
    n0, c0, s0 = len(m.v), len(m.contacts), len(m.soles)
    kw['bob'] = kw.get('bob', 0.) + naik / sc
    kw.setdefault('lean', .02 * sin(w * .9))
    kw.setdefault('nod', .03 * sin(w * 1.4))
    hd, H = pose(m, t, spec, o, yaw=yaw, feet=feet, hands=hands, **kw)
    B = A @ roll(kw.get('bank', 0.)) @ tilt(kw['lean'])
    hip = hd - B @ V(0, 1.49, .082)

    def at(x, y, z):
        return o + A @ V(x, y, z) + up * naik / sc
    if n == 'PakBos':
        suit(m, hip, B, 240, 242, tie=EMAS)
        m.shape(hip, [.01, .36, .47, .5, .44, .3], [-.1, -.04, .12, .36, .62, .8], 240, R=B, depth=1.02)      # perut buncit
        m.shape(hip, [.02, .16, .2, .17, .02], [.1, .16, .36, .56, .62], 242, R=B @ rot(0), depth=.1) if False else None
        for h in (.18, .36, .54):
            m.ball(hip + B @ V(0, h, .515 - .4 * abs(h - .33)), .035, EMAS)
        belt(m, hip, B)
        mustache(m, hd, H)
        for s in (-1, 1):                                        # alis tebal
            m.ball(hd + H @ V(.17 * s, .2, .45), (.1, .03, .03), ABU, R=H @ roll(.15 * s))
        m.ball(hands[0] + A @ V(0, .1, -.02), (.1, .06, .1), EMAS)
    elif n == 'IbuHamil':
        dress(m, hip, B, 244)
        m.ball(hip + B @ V(0, .34, .34), (.43, .43, .44), 244, R=B, n=29, m=19)
        m.ball(hd + H @ V(0, .05, -.13), (.61, .6, .58), 190, R=H, n=33, m=21)                 # kerudung toska
        m.shape(hip, [.5, .47, .42, .3], [.66, .74, .95, 1.12], 190, R=B, depth=.95, n=33)
    else:
        atas, bawah = BAJU[n]
        shell(m, hip, B, atas, .3, 1.02, 1.09, n=9)
        shell(m, hip, B, bawah, .0, .32, 1.1, n=7)
    if n == 'Galon':
        cap(m, hd, H, 171, EMAS)
        if alat:
            g = .05 * sin(t * 5.2)
            galon(m, hd + H @ V(0, .42, 0), H @ roll(g), .95)
            galon(m, at(-.86, 2.74, -.5), A @ roll(.6 * g) @ tilt(pi / 2), .95)
        m.rod(hip + B @ V(-.3, 1.02, .16), hip + B @ V(.28, 1.02, .2), .07, KREM)
    if n == 'Magang':
        collar(m, hip, B, 242, .09)
        m.box(body(hip, B, 0, .68, .02), (.08, .42, .03), MERAH, R=B)
        m.box(body(hip, B, .2, .5, .03), (.2, .26, .03), 176, R=B)
        if alat:
            c = (hands[0] + hands[1]) / 2
            rbox(m, c + A @ V(0, .1, -.06), (.66, .84, .1), 176, R=A @ tilt(-.08), r=.03)
            m.box(c + A @ V(0, .1, .0), (.4, .16, .02), KREM, R=A @ tilt(-.08))
    if n == 'Cowok':
        headphones(m, hd, H)
        if alat:
            q = hands[1] + A @ V(0, .1, .04)
            rbox(m, q, (.26, .5, .05), HITAM, R=A @ tilt(-.35), r=.02)
            m.box(q + A @ tilt(-.35) @ V(0, 0, -.03), (.21, .43, .01), 199, R=A @ tilt(-.35))
    if n == 'Satpam':
        cap(m, hd, H, 250, EMAS)
        belt(m, hip, B, KROM)
        m.ball(body(hip, B, -.2, .78, .02), (.06, .07, .03), EMAS, R=B)
        m.box(body(hip, B, .2, .78, .02), (.17, .06, .02), KREM, R=B)
    if n == 'Mbak':
        collar(m, hip, B, 242, .08)
        m.ball(hd + H @ V(0, .05, -.13), (.61, .59, .58), 189, R=H, n=33, m=21)                # rambut bob
        m.ball(hd + H @ V(0, -.2, -.2), (.6, .42, .42), 189, R=H, n=29, m=17)
        m.ball(hd + H @ V(.42, .42, .18), (.13, .09, .09), KUNING, R=H)
        if alat:
            m.shape(hands[1] - up * .12, [.1, .13, .15, .15, .01], [0, .02, .34, .36, .4], KREM, R=A, n=17)
            m.shape(hands[1] - up * .12, [.145, .155], [.12, .24], KAYU, R=A, n=17)
    if n == 'Kakek':
        m.shape(hd, [.47, .5, .47, .44, .01], [.2, .24, .56, .62, .63], HITAM, R=H, n=33)
        collar(m, hip, B, 251, .09)
        mustache(m, hd, H)
        if alat:
            m.rod(hands[1] + up * .06, V(hands[1][0], o[1] + .03 + naik / sc, hands[1][2]), .04, KAYU)
            m.ball(hands[1] + up * .07, (.09, .07, .14), KAYU, R=A)
    if n == 'Kurir':
        m.shape(hd, [.53, .56, .55, .47, .3, .01], [.12, .16, .36, .55, .67, .71], 252, R=H, n=33)
        m.shape(hd, [.565, .565], [.24, .32], KREM, R=H, n=33)
        ring(m, hip, B, KREM, .55, .66, 1.13, .91)
        if alat:
            c = (hands[0] + hands[1]) / 2 + A @ V(0, .1, .04)
            rbox(m, c, (.86, .72, .6), 253, R=A, r=.04)
            m.box(c, (.18, .74, .62), KREM, R=A)
    if basah:
        keringat(m, t, hd, H, basah)
    if sc != 1.:
        for a in m.v[n0:]:
            a[:, :3] = o + (a[:, :3] - o) * sc
        m.contacts[c0:] = [(*c[:3], *(o + (np.asarray(q) - o) * sc for q in c[3:])) for c in m.contacts[c0:]]
        m.soles[s0:] = [tuple(o + (np.asarray(q) - o) * sc for q in c) for c in m.soles[s0:]]
        hd = o + (hd - o) * sc
    return hd, H


def jalan(m, t, spec, R, pid=0, muka=0., tangan=None, sesudah=None, **kw):
    """Berjalan di rute R; sebelum mulai menunggu, sesudah sampai berputar ke arah muka."""
    n = spec.name
    dasar = 1000 * (CAST.index(spec) + 1) + pid
    if R.t0 < t < R.t1 - .02:
        yaw = R.heading(t)
        ph = float(np.interp(t, R.ts, R.s)) / .95
        s = cos(ph * pi)
        bebas = n in ('Satpam', 'PakBos')
        h = tangan or ([(.5 * d, 1.5 + .13 * s * s, .1 + d * s * .5) for d in (-1, 1)] if bebas else None)
        kw.setdefault('lean', .1)
        return tokoh(m, t, spec, R.pos(t), yaw, h, feet=R.gait(t, idbase=dasar + 100), bob=.08 * sin(ph * pi) ** 2, **kw)
    o = R.pos(R.t0 if t <= R.t0 else R.t1)
    kw.pop('lean', None)
    if t <= R.t0:
        return tokoh(m, t, spec, o, muka if sesudah is None else sesudah, tangan, pid=pid + 60, **kw)
    akhir = R.heading(R.t1 - .1)
    u = ease(R.t1 - .02, R.t1 + .3, t)
    return tokoh(m, t, spec, o, akhir + wrap(muka - akhir) * u, tangan, feet=planted(o, muka, dasar + 700), **kw)


# ------------------------------------------------------------------ adegan di kabin
def tanda(m, p, teks, k, s=.6, R=eye3):
    label(m, teks, p, None or s * .5, None, k, R)


def papan(m, t, t0, teks, k, dari=V(0, 5.2, .02)):
    """Papan nama turun dari plafon, berayun lalu diam."""
    d = t - t0
    if d < 0:
        return
    y = 4.74 + 1.6 * exp(-9 * d) * cos(16 * d)
    A = roll(.16 * exp(-3.2 * d) * sin(11 * d))
    c = V(0, y, dari[2])
    for s in (-1, 1):
        m.rod(c + A @ V(s, .2, 0), V(s, 5.6, dari[2]), .03, HITAM, n=6)
    plang(m, c, A, teks, 2.7, .74, k, 199, KREM, r=.08)


def desak(t, i, kuat=1.):
    """Goyangan berdesakan: geser kecil dan miring, kaki tetap."""
    return dict(bank=.045 * kuat * sin(t * 3.1 + i * 1.9), lean=.035 * kuat * sin(t * 2.3 + i * 2.7), bob=.03 * kuat * abs(sin(t * 3.4 + i)))


def isi(m, t, c=V(0, 0, 0), kecuali=(), gaya=None, pid=0, slot=SLOT, diam=True):
    """Semua penumpang di tempatnya. gaya(nama, indeks) -> kwargs tambahan untuk tokoh."""
    out = {}
    for i, s in enumerate(CAST):
        if s.name in kecuali or s.name not in slot:
            continue
        x, z = slot[s.name]
        kw = dict(yaw=-.1 * x, **desak(t, i))
        kw.update(gaya(s.name, i) if gaya else {})
        y = kw.pop('yaw')
        out[s.name] = tokoh(m, t, s, c + V(x, 0, z), y, pid=pid if diam else None, **kw)
    return out


def sorot(m, t, utama, pid, lain=None):
    """Tersangka di tengah depan, yang lain mepet dinding dan menatapnya."""
    nama = [n for n in ('Mbak', 'Kurir', 'Kakek', 'Cowok', 'Satpam', 'PakBos', 'Magang', 'Galon', 'IbuHamil') if n != utama]
    tinggi = sorted(nama, key=lambda n: UKURAN[n])
    urut = [tinggi[k] for k in (3, 2, 0, 1, 5, 4, 7, 6)]
    slot = {n: PINGGIR[k] for k, n in enumerate(urut)}

    def gaya(n, i):
        x, z = slot[n]
        arah = np.clip(yaw_to((x, z), (0, .9)), -1.2, 1.2)
        d = dict(yaw=.55 * arah, turn=.5 * arah, expression='neutral' if i % 2 else 'squint')
        if lain:
            d.update(lain(n, i))
        return d
    return isi(m, t, gaya=gaya, pid=pid, slot=slot)


def hentak(t, t0, kuat=1.):
    d = t - t0
    return kuat * exp(-7 * d) * sin(26 * d) if d > 0 else 0.


def buka_pintu(t):
    """Porsi pintu terbuka sepanjang cerita."""
    if t < 5.0 or t > 58.45:                                     # mencoba menutup, terpental
        q = t if t < 5. else t - 60.
        return .97 - .2 * max(0., sin(2 * pi * (q + .1) / 1.5)) ** 2
    if 50.15 < t < 53.1:
        return 1 - ease(50.3, 51.1, t)
    if 53.1 <= t < 56.05:
        return 0.
    if t >= 56.05:
        return ease(56.05, 56.45, t)
    return .985


def lantai(t):
    if t < 5. or t > 58.3 or 8.48 < t < 9.6:
        return '!!', True
    if 51.3 < t < 56.0:
        return str(int(np.interp(t, (51.3, 51.6, 53.2, 54.0, 56.0), (1, 2, 6, 6, 1.4)))), False
    return '1', False


def lobi_dinamis(m, t):
    pintu(m, buka_pintu(t), .02 * hentak(t, 8.48))
    a, merah = lantai(t)
    if not merah or sin(t * 9.4) > -.5:
        penunjuk(m, a, merah)
    else:
        rbox(m, V(0, 7.0, .8), (1.9, .92, .16), HITAM, r=.1)
    menit = t / 60 if t < 40.8 else np.interp(t, (40.8, 41.9, 43.3, 60.), (.7, 1.6, 12.5, 14.))
    jam(m, V(-3.62, 5.6, .72), menit, .82)


def pegas(m, a, b, r=.55, putar=7, k=KROM):
    n = putar * 14
    u = np.linspace(0, 1, n + 1)
    p = a + np.outer(u, b - a) + r * np.stack([np.cos(u * putar * 2 * pi), 0 * u, np.sin(u * putar * 2 * pi)], 1)
    for x, y in zip(p, p[1:]):
        m.rod(x, y, .1, k, n=7)


def animate(m, t):
    s = m.shot
    if s.startswith('sains'):
        return sains(m, t)
    if s == 'kosong':
        return kosong(m, t)
    lobi_dinamis(m, t)
    goyang = 0.
    if s == 'ogah':
        goyang = .3 * bump(t, 3.3, 3.62) + .36 * bump(t, 3.92, 4.2) + .06 * hentak(t, 3.62) + .06 * hentak(t, 4.2)
    c = V(0, goyang, 0)
    if s not in ('tutup',) or t < 51.2:
        lama = s in ('sepuluh', 'menit')
        kabin(m, c, hide=('atap',) if s == 'siapa' else (), papan=not lama)
        if lama:
            jam(m, V(1.15, 4.62, -3.72), np.interp(t, (40.8, 41.9, 43.3), (.7, 1.6, 12.5)), .56)
        if s == 'siapa':                                         # gelap di sekeliling lorong lift
            m.box(V(0, 5.2, -6.6), (12, .2, 5.6), HITAM)
            for d in (-1, 1):
                m.box(V(d * 5.5, 5.2, -2), (5, .2, 6), HITAM)
    ALARM = t < 4.95 or t > 58.3
    if s in ('hook', 'ogah') or (s == 'balik' and t > 58.3):
        q = t if t < 5 else t - 60.

        def gaya(n, i):
            geleng = .5 * sin(q * 2 * pi * 1.25 + i * 1.1)
            d = dict(turn=geleng * (.55 if n != 'Galon' else .25), expression=('determined', 'squint', 'surprised', 'sad')[(i + int((q + 60.) * .7 + i * .37)) % 4],
                     **desak(q, i, 1.7))
            if n == 'Magang':
                d['basah'] = 2
            if n in ('Satpam', 'PakBos'):                        # menyuruh yang lain keluar
                a = .22 * sin(q * 2 * pi * 1.25 + i)
                d['tangan'] = ((-.5, 1.9 + a, .75), (.55, 2.05 - a, .75))
            if s == 'ogah':
                d.update(turn=.35 * sin(i * 2.1), nod=-.12 if t > 4.2 else .05, expression='surprised' if 3.3 < t < 4.5 else 'neutral')
            return d
        kec = ()
        if s == 'balik':
            isi(m, t, gaya=gaya, pid=800)
        else:
            isi(m, t, c, gaya=gaya, diam=s == 'hook')
        return
    if s == 'delapan':
        dd = isi(m, t, kecuali=('IbuHamil',), pid=20, gaya=lambda n, i: dict(expression='smile', turn=.2 * sin(t + i)))
        for j, n in enumerate(('Magang', 'Cowok', 'Galon', 'Mbak', 'Kakek', 'Satpam', 'PakBos', 'Kurir')):
            t0 = 5.0 + .1 * j
            u = ease(t0, t0 + .12, t)
            if u > 0:
                hd = dd[n][0]
                p = V(hd[0] + .12 * (n == 'Kakek'), hd[1] + (.4 + .22 * (n == 'Kakek')) * UKURAN[n], hd[2] + .56 * UKURAN[n])
                m.ball(p, V(.25, .25, .05) * u * (1.25 - .25 * ease(t0 + .1, t0 + .25, t)), 205 if n == 'Kurir' else 209, n=21, m=11)
                label(m, str(j + 1), p + V(0, 0, .07), .19 * u, None, KREM)
        return
    if s == 'masuk':
        kaget = t > 8.48

        def gaya(n, i):
            return dict(expression='surprised' if kaget else ('neutral', 'smile')[i % 2], naik=(.32 + .06 * (i % 3)) * bump(t, 8.5 + .02 * i, 8.95),
                        turn=.05 * i if not kaget else 0.)
        isi(m, t, kecuali=('IbuHamil',), gaya=gaya, pid=30)
        R = Route([(6.3, .7, 7.2), (7.3, .5, 3.6), (8.4, 0., -.55)])
        jalan(m, t, IBU, R, pid=30, muka=pi, naik=.25 * bump(t, 8.5, 8.9) if t > 8.45 else 0., expression='smile')
        return
    if s == 'nengok':                                            # delapan pasang mata, kamera diam
        def gaya(n, i):
            x, z = SLOT[n]
            a = np.clip(yaw_to((x, z), (0, .5)), -1.25, 1.25)
            u = ease(9.5 + .03 * i, 9.85 + .03 * i, t)
            return dict(yaw=.3 * a * u, kaki=0., turn=.6 * a * u, nod=.13 * u, expression='squint' if i % 2 else 'determined', **desak(t, i, .4))
        isi(m, t, kecuali=('IbuHamil',), gaya=gaya, pid=40)
        tokoh(m, t, IBU, V(.0, 0, .62), pi + .25, pid=40, expression='smile', turn=.3 * sin(t * 2.))
        return
    if s == 'hamil':
        def gaya(n, i):
            x, z = SLOT[n]
            a = np.clip(yaw_to((x, z), (0, .5)), -1.25, 1.25)
            k = t > 12.95 + .04 * i
            return dict(yaw=.3 * a, turn=.55 * a, nod=.1, expression=('surprised' if t < 13.3 else 'smile') if k else 'squint',
                        naik=.12 * bump(t, 12.95 + .04 * i, 13.25 + .04 * i), basah=2 if k and i % 3 == 0 else 0, **desak(t, i, .4))
        isi(m, t, kecuali=('IbuHamil',), gaya=gaya, pid=50)
        u = ease(12.1, 12.75, t)
        y = pi + .25 - (pi + .25 - .62) * u
        o = V(0, 0, .55)
        k = 1 + .0 * t
        tokoh(m, t, IBU, o, y, feet=planted(o, .62 if t > 12.4 else pi + .25, (9100 if t > 12.75 else 9000) if not 12.1 < t < 12.75 else None),
              expression='smile', bank=.05 * sin(t * 5) * u, bob=.05 * bump(t, 12.7, 13.0))
        return
    if s == 'siapa':
        def gaya(n, i):
            return dict(turn=1.0 * sin(2 * pi * (t - 13.9) / .8 + i * 1.7), nod=-.25, expression='surprised' if i % 2 else 'neutral')
        dd = isi(m, t, gaya=gaya, pid=60)
        u = ease(14.2, 14.35, t)
        if u > 0:
            tanda(m, V(0, 4.6, -.95), '?', 207, 1.3 * u, tilt(-1.45))
        return
    if s == 'bos':
        sorot(m, t, 'PakBos', 70)
        k = abs(sin((t - 15.7) * 2 * pi * 1.1)) * ease(15.7, 15.9, t)
        tokoh(m, t, BOS, V(0, 0, -.62), .12 * sin(t * 2), tangan= ((-.62, 1.75 + .14 * k, .52), (.62, 1.75 + .14 * k, .52)), pid=70, kaki=0., wide=.34,
              bob=.09 * k, bank=.05 * sin(t * 6.9), nod=.12, expression='surprised' if t < 15.8 else 'sad')
        papan(m, t, 15.05, 'PAK BOS', 233)
        return
    if s in ('duluan', 'arloji'):                                            # kilas balik: kabin kosong, Pak Bos masuk pertama
        R = Route([(17.0, .5, 7.4), (18.2, .2, 1.2), (18.7, 0., -.7)])
        p = ease(18.85, 19.05, t)
        a = (-.25, 2.25 + .05 * sin(t * 22) * p, .72)
        jalan(m, t, BOS, R, pid=80, muka=0., tangan=None if t < 18.75 else (a, (.02, 2.3 + .09 * abs(sin(t * 13)), .8)), expression='smile', nod=.1 * p)
        return
    if s in ('galon', 'kerja'):
        diam = s == 'kerja'
        w = sin(t * 5.2)

        def lain(n, i):
            if diam:
                return dict(nod=.16 * max(0., sin((t - 21.7) * 7 + i * .4)), expression='smile' if i % 2 else 'sad')
            return dict(expression='surprised', naik=.0, turn=.3 * w)
        sorot(m, t, 'Galon', 90 if not diam else 100, lain)
        tokoh(m, t, GALON, V(.12, 0, -.6), .0 if diam else .1 * w, kaki=0., pid=90 if not diam else 100, wide=.32, bank=(.09 if not diam else .02) * w,
              bob=-.05 + .03 * abs(w), basah=4, expression='smile' if diam else 'determined')
        papan(m, t, 19.5, 'ABANG GALON', 231)
        if diam:
            papan2(m, t, 21.7, 'KERJA', 174, .88)
        return
    if s == 'magang':
        sorot(m, t, 'Magang', 110)
        tokoh(m, t, MAGANG, V(0, 0, -.45), .1 * sin(t * 2.4), kaki=0., pid=110, sc=.98, nod=.1, bob=-.08 * ease(23.9, 24.3, t), turn=.35 * sin(t * 3), basah=2, expression='surprised')
        papan(m, t, 23.2, 'ANAK MAGANG', 176)
        return
    if s == 'pecat':
        def lain(n, i):
            return dict(expression='sad' if i % 2 else 'surprised')
        slot = {n: p for n, p in zip(('Kakek', 'Mbak', 'Cowok', 'IbuHamil', 'Satpam', 'Kurir', 'Galon'), PINGGIR)}
        slot['Galon'] = (-2.1, -3.0)
        slot['Satpam'] = (2.1, -3.0)
        slot['Kurir'] = (-1.1, -3.15)
        isi(m, t, gaya=lambda n, i: dict(expression='surprised' if t > 26.6 else 'neutral', turn=-.3 * np.sign(slot[n][0])), pid=120, slot={k: v for k, v in slot.items()})
        u = ease(25.05, 25.5, t)
        v = ease(26.5, 26.62, t)
        tokoh(m, t, MAGANG, V(-.42, 0, -.35), .25, pid=120, sc=.98, nod=-.12 * u, bank=.05 * u + .02 * sin(t * 31) * u, bob=-.14 * u, basah=4, turn=.55 * u,
              expression='sad' if t > 26.55 else 'surprised')
        ketuk = .1 * abs(sin(t * 9))
        tokoh(m, t, BOS, V(.98, 0, -1.55), -.35, ((-.5, 1.95, .8) if t < 26.5 else (-.62, 1.75 + .1 * v, .85), (-.1, 2.0 + ketuk, .95) if t < 26.5 else (.62, 1.7, .5)),
              pid=120, wide=.34, lean=.16 * u, nod=.12, turn=-.25, expression='determined')
        if t > 26.5:
            plang(m, V(.72, 1.6 + .5 * v, -.42), roll(-.12 + .1 * hentak(t, 26.62)), 'DIPECAT', 1.55 * (.6 + .4 * v), .62 * (.6 + .4 * v), KREM, MERAH, MERAH)
        jam(m, V(-1.45, 4.35, -1.9), t * 1.0, .72)
        return
    if s in ('cowok', 'satu'):
        lirik = s == 'satu'

        def lain(n, i):
            if lirik:
                return dict(expression='squint' if i % 3 else 'neutral', nod=.1, turn=np.clip(yaw_to(TEMPAT(n, 'Cowok'), (0, .6)), -1.2, 1.2) * .55 * ease(29.6, 30.1, t), **desak(t, i, .3))
            return dict(expression='neutral')
        sorot(m, t, 'Cowok', 130 if not lirik else 140, lain)
        k = ease(30.35, 30.5, t)
        tokoh(m, t, COWOK, V(0, 0, -.5), 0., pid=130 if not lirik else 140, nod=.2 - .16 * k, turn=(.28 * sin(t * 5)) if not lirik else .55 * k * sin((t - 30.3) * 8),
              bob=.05 * abs(sin(t * 5)) if not lirik else 0., expression='smile' if t < 30.4 else 'surprised', basah=0 if t < 30.45 else 2)
        papan(m, t, 27.65, 'COWOK INI', 209)
        if t > 29.86:
            papan2(m, t, 29.86, '1 LANTAI!', MERAH)
        return
    if s == 'ngalah':                                            # saling tunjuk
        def gaya(n, i):
            x, z = SLOT[n]
            arah = -1 if (x > .1 or (n == 'IbuHamil')) else 1
            g = sin(2 * pi * (t - 38.9) / .9 + i * 1.3)
            d = dict(turn=.6 * arah * (1 if g > 0 else -.6), expression='determined' if i % 2 else 'surprised')
            if n not in ('Galon', 'Kurir', 'IbuHamil', 'Magang'):
                d['tangan'] = (((-.95, 2.15 + .1 * g, .55), None) if arah < 0 else (None, (.95, 2.15 + .1 * g, .55)))
            return d
        isi(m, t, gaya=gaya, pid=150)
        return
    if s in ('sepuluh', 'menit'):
        letih = ease(42.0, 42.6, t)

        def gaya(n, i):
            f = sin(2 * pi * (t - 40.9) / 1.6 + i * 2.2)
            d = dict(turn=.5 * np.sign(f) * min(1, abs(f) * 4), nod=.1 * letih, bob=-.1 * letih, expression='neutral' if letih < .5 else ('sad', 'squint', 'neutral')[i % 3],
                     bank=.09 * letih * sin(i * 2.), lean=.0)
            if letih > .4 and i % 2 == 0:
                d['basah'] = 2
            return d
        isi(m, t, gaya=gaya, pid=160)
        return
    if s == 'bospergi':
        def lain(n, i):
            return dict(expression='surprised' if t > 44.4 else 'neutral')
        sorot(m, t, 'PakBos', 170, lain)
        R = Route([(44.3, 0., -.62), (44.75, -.1, 1.0), (45.9, -.7, 4.6)])
        g = .1 * sin(t * 15)
        jalan(m, t, BOS, R, pid=170, muka=.0, tangan=((-.35, 2.0, .62), (.35, 2.0, .62)) if t < 44.3 else ((-.3, 2.1, .6), (.75, 2.25 + g, .6)),
              expression='sad' if t < 44.3 else 'smile', nod=.28 * bump(t, 43.45, 44.2) + .05)
        return
    if s == 'galonpergi':
        slot = {n: PINGGIR[k] for k, n in enumerate(('Mbak', 'IbuHamil', 'Magang', 'Kakek', 'Satpam', 'Kurir', 'Cowok'))}
        isi(m, t, slot=slot, pid=180, gaya=lambda n, i: dict(expression='surprised' if t > 46.9 else 'neutral', turn=-.35 * np.sign(slot[n][0])))
        R = Route([(46.1, .1, -.6), (46.7, .2, 1.2), (47.9, 1.0, 4.4)])
        jalan(m, t, GALON, R, pid=180, muka=0., expression='sad' if t < 46.9 else 'smile', basah=3, nod=.2 * bump(t, 45.4, 46.0), lean=.06)
        tokoh(m, t, BOS, V(-2.75, 0, 2.0), .9, ((-.45, 1.8, .5), (.6 + .2 * sin(t * 9), 2.3, .6)), pid=180, wide=.3, turn=.5, expression='smile')
        return
    if s in ('semua', 'tutup', 'balik'):
        return kerumunan(m, t, s)
    if s in ('melongo', 'tanya'):
        return melongo(m, t)
    raise ValueError(s)


def TEMPAT(n, utama):
    nama = [x for x in UKURAN if x != utama]
    urut = sorted(('Mbak', 'Kurir', 'Kakek', 'Cowok', 'Satpam', 'PakBos', 'Magang', 'Galon', 'IbuHamil'), key=lambda x: UKURAN[x])
    urut = [x for x in urut if x in nama]
    return PINGGIR[(3, 2, 0, 1, 5, 4, 7, 6).index(urut.index(n))]


def papan2(m, t, t0, teks, k, x=.55):
    """Papan kecil menempel di bawah papan nama."""
    u = ease(t0, t0 + .1, t)
    if u > 0:
        plang(m, V(x, 4.05, .02), roll(-.08 - .1 * hentak(t, t0 + .1)), teks, 1.7 * u, .5 * u, KREM, k, k)


KELUAR = {}
for _i, _n in enumerate(('IbuHamil', 'Magang', 'Cowok', 'Mbak', 'Kakek', 'Kurir', 'Satpam')):
    _x, _z = SLOT[_n]
    _t0 = 47.75 + .16 * _i
    _tx, _tz = DEKAT[_n]
    _lewat = float(np.clip(_x, -1.5, 1.5)) * .85
    KELUAR[_n] = Route([(_t0, _x, _z), (_t0 + .3 + .12 * abs(_z), _lewat, .7), (_t0 + 1.05 + .13 * abs(_z), _tx, _tz)])
MASUK = {}
for _i, _n in enumerate(('PakBos', 'Satpam', 'Kurir', 'Galon', 'Mbak', 'Kakek', 'Magang', 'Cowok', 'IbuHamil')):
    _x, _z = SLOT[_n]
    _t0 = 56.12 + .085 * _i
    _tx, _tz = DEKAT[_n]
    _lewat = float(np.clip(_x, -1.5, 1.5)) * .8
    MASUK[_n] = Route([(_t0, _tx, _tz), (_t0 + .95, _lewat, .9), (_t0 + 1.45, _x, _z)])


def kerumunan(m, t, s):
    if s == 'semua':
        for n, R in KELUAR.items():
            i = CAST.index(NAMA[n])
            sil = .25 * bump(t, R.t0 - .3, R.t0 + .15)
            jalan(m, t, NAMA[n], R, pid=200, muka=pi if R.t1 < 99 else 0, sesudah=0., expression='smile', nod=sil + .03)
        for n in ('PakBos', 'Galon'):                            # mempersilakan yang lain
            x, z = DEKAT[n]
            d = 1 if x < 0 else -1
            g = .16 * sin(t * 8)
            tokoh(m, t, NAMA[n], V(x, 0, z), .75 * d, None if n == 'Galon' else ((-.3, 2.0, .5), (.8 + g, 2.0, .65)), pid=200, expression='smile', nod=.1, turn=.4 * d)
        return
    if s == 'tutup':                                             # punggung sembilan orang, pintu menutup di depan mereka
        for i, sp in enumerate(CAST):
            x, z = DEKAT[sp.name]
            a = yaw_to((x, z), (0, 0))
            k = t > 50.75 + .02 * i
            tokoh(m, t, sp, V(x, 0, z), a, pid=210, turn=.0 if k else .5 * sin(i * 2.), expression='surprised' if k else 'smile',
                  naik=.14 * bump(t, 50.75 + .02 * i, 51.05 + .02 * i))
        return
    for n, R in MASUK.items():                                   # balik: semua berebut masuk lagi
        i = CAST.index(NAMA[n])
        jalan(m, t, NAMA[n], R, pid=220, muka=-.1 * SLOT[n][0], sesudah=yaw_to(DEKAT[n], (0, 0)), expression='determined' if i % 2 else 'surprised', lean=.2)


NOMOR = dict(IbuHamil=('1', 'IBU HAMIL', 230), PakBos=('2', 'PAK BOS', 234), Galon=('3', 'ABANG GALON', 231), Magang=('4', 'ANAK MAGANG', 176),
             Cowok=('5', 'COWOK INI', 209))


def melongo(m, t):
    tanya = t > 53.1
    for i, sp in enumerate(CAST):
        n = sp.name
        x, z = LUAR[n]
        kw = dict(expression='surprised', nod=-.1, turn=.0)
        o = V(x, 0, z)
        if tanya and n in NOMOR:
            j = int(NOMOR[n][0])
            u = ease(53.35 + .22 * j, 53.55 + .22 * j, t)
            tinggi = n in ('PakBos', 'Galon')
            y = (3.5 if n == 'PakBos' else 1.2) if tinggi else 1.25
            kw['expression'] = 'surprised' if u < .5 else ('smile', 'sad')[j % 2]
            kw['nod'] = -.1 + .1 * u
            if u > 0:
                kartu(m, t, n, o, u)
                kw['tangan'] = tangan_kartu(n, u)
                kw['alat'] = n in ('Galon', 'Cowok') and False or n == 'Galon'
        elif tanya:
            kw.update(expression='neutral', turn=.35 * sin(t * 2 + i))
        tokoh(m, t, sp, o, pi + .08 * x, pid=230, **kw)


def _letak(n):
    return dict(IbuHamil=1.32, Magang=1.45, Cowok=1.4, Galon=4.75, PakBos=4.95)[n]


def kartu(m, t, n, o, u):
    no, nama, k = NOMOR[n]
    h = _letak(n)
    A = BALIK @ roll(.05 * sin(t * 3 + int(no)))
    c = o + V(0, h - .5 * (1 - u), -(.98 if n == 'IbuHamil' else .78) if h < 3 else -.45)
    rbox(m, c - A @ V(0, 0, .03), V(1.26, 1.0, .08) * u, KREM, R=A, r=.06)
    rbox(m, c, V(1.17, .91, .09) * u, k, R=A, r=.05)
    if u > .8:
        fit(m, no, c + A @ V(0, .13, .07), .9, .52, 199, A)
        fit(m, nama, c + A @ V(0, -.29, .07), 1.06, .24, 199, A)
    if h > 3:                                                    # tongkat papan
        m.rod(c - up * .4, o + V(.55, 2.1, -.5), .045, KAYU)


def tangan_kartu(n, u):
    s = UKURAN[n]
    if n == 'Galon':
        return ((-.96, 2.5, .3), (-.5, 2.0, .5))
    if n == 'PakBos':
        return ((-.45, 1.75, .5), (-.42, 1.65, .42))
    y = _letak(n) / s
    z = (.98 if n == 'IbuHamil' else .78) / s
    return ((-.6, y - .1, z), (.6, y - .1, z))


# ------------------------------------------------------------------ ruang sains
JATUH = 35.42                                                    # Pak Bos mendarat, beban lewat batas


def turun(t):
    """Seberapa jauh lantai kabin tertekan."""
    if t < 33.9:
        return .42 + .015 * sin(t * 3)
    a = .42 + .06 * sin((t - 33.9) * 9) * exp(-2 * (t - 33.9))
    if t < JATUH:
        return a - .1 * bump(t, 35.08, JATUH + .1)
    d = t - JATUH
    return .9 - .48 * exp(-9 * d) * cos(20 * d) + .02 * sin(t * 30) * bump(t, 37.2, 38.6)


def sains(m, t):
    y = -turn_y(t)
    c = SC + V(0, y, 0)
    kabin(m, c, hide=('atap', 'kiri', 'kanan'), sains=True)
    # rangka luar, pegas, sensor
    for d in (-1, 1):
        for z in (-.7, -3.0):
            pegas(m, SC + V(d * 2.15, -3.95, z), c + V(d * 2.15, -.5, z), k=KROM if z < -1 else MERAH)
    nyala = t > 36.05
    m.rod(c + V(0, -.45, -.5), c + V(0, -1.2, -.5), .2, HITAM, n=15)
    m.ball(c + V(0, -1.22, -.5), (.3, .1, .3), KROM)
    tekan = min(0., y - .75 + 0.)
    rbox(m, SC + V(0, -3.25, -.5), (1.9, 1.5, 1.2), KUNING, r=.12)
    rbox(m, SC + V(0, -2.42, -.5), (.62, .24, .62), HITAM, r=.06)
    m.rod(SC + V(0, -2.4, -.5), SC + V(0, min(-2.02, y - 1.3), -.5), .15, MERAH, n=15)
    m.ball(SC + V(0, -3.1, .12), (.4, .4, .3), 198 if nyala and sin(t * 19) > -.6 else 161)
    if nyala:
        m.ball(SC + V(0, -3.1, .3), (.24, .24, .2), 195)
    plang(m, SC + V(0, -3.76, .13), eye3, 'SENSOR', 1.3, .32, HITAM, KUNING)
    if nyala:                                                    # sinar alarm
        for j in range(8):
            a = j * pi / 4 + t * 1.5
            r = .62 + .1 * sin(t * 12 + j)
            m.rod(SC + V(r * cos(a), -3.1 + r * sin(a), .2), SC + V((r + .32) * cos(a), -3.1 + (r + .32) * sin(a), .2), .05, 198, n=6)
    # jarum timbangan
    b = float(np.interp(turun(t), (.3, .42, .66, .95), (.9, .3, -.42, -1.2))) if t > 33.6 else 1.15 - .85 * ease(33.0, 33.6, t)
    p = SC + V(0, -5.75, .8)
    m.shape(p, [.01, 1.62, 1.66, 1.55, 1.5], [0, 0, .12, .2, .14], EMAS, R=tilt(pi / 2), n=41)
    m.shape(p, [1.5, .01], [.13, .135], KREM, R=tilt(pi / 2), n=41)
    for j in range(23):
        a = 1.45 - j * 2.9 / 22
        k = 209 if a > .2 else 207 if a > -.42 else 205
        m.box(p + V(-1.15 * sin(a), 1.15 * cos(a), .17), (.17, .34, .04), k, R=roll(a))
    label(m, 'BATAS', p + roll(-.42) @ V(0, .72, .19), .5, None, MERAH, roll(-.42))
    fit(m, 'BERAT', p + V(0, -.62, .17), 1.2, .4, TULIS)
    A = roll(b + .02 * sin(t * 23))
    m.box(p + A @ V(0, .5, .24), (.1, 1.1, .05), MERAH if t > JATUH else HITAM, R=A)
    m.ball(p + V(0, 0, .24), .15, HITAM)
    # kabel dan tarikan
    tarik = bump(t, 37.15, 38.7)
    for x in (-.5, 0, .5):
        m.rod(SC + V(x + .05 * sin(t * 60 + x) * tarik, 5.35, -1.9), SC + V(x, 22, -1.9), .06, HITAM, n=7)
    rbox(m, SC + V(0, 5.45, -1.9), (2.6, .35, 1.6), KUNING, r=.1)
    # penumpang: nomor kepala dihitung, lalu dicoret
    def gaya(n, i):
        if n == 'PakBos':
            return dict(naik=.95 * bump(t, 35.05, JATUH), expression='surprised' if t > 35.05 else 'smile', turn=0.)
        d = dict(turn=.25 * sin(t * 1.7 + i), expression='smile' if t < 33.9 else 'neutral')
        if t > JATUH:
            d.update(expression='surprised', naik=.16 * bump(t, JATUH, JATUH + .35), nod=.14 if t > 36.1 else 0.)
        if t > 37.2:
            d.update(bank=.06 * sin(t * 24 + i) * tarik)
        return d
    dd = isi(m, t, c, gaya=gaya, diam=False)
    if 32.1 < t < 34.0:
        for j, n in enumerate(('Magang', 'IbuHamil', 'Cowok', 'Galon', 'Mbak', 'Kakek', 'Satpam', 'PakBos', 'Kurir')):
            u = ease(32.1 + .06 * j, 32.22 + .06 * j, t) * (1 - ease(33.75, 33.95, t))
            hd = dd[n][0]
            q = V(hd[0] + .12 * (n == 'Kakek'), hd[1] + (.4 + .22 * (n == 'Kakek')) * UKURAN[n], hd[2] + .56 * UKURAN[n])
            if u > 0:
                m.ball(q, V(.27, .27, .05) * u, 206, n=19, m=9)
                label(m, str(j + 1), q + V(0, 0, .07), .2 * u, None, KREM)
        v = ease(33.02, 33.18, t) * (1 - ease(33.75, 33.95, t))
        if v > 0:
            for d in (-1, 1):
                m.box(SC + V(0, 1.75 + y, 1.6), (5.4 * v, .3, .06), 205, R=roll(d * .7))


def turn_y(t):
    return turun(t)


def kosong(m, t):
    """Kabin kosong naik sendirian di lorong malam."""
    y = 3.5 * ease(51.2, 53.4, t) + 1.1 * (t - 51.25)
    c = SC + V(0, y, 0)
    kabin(m, c, hide=('kiri', 'kanan'), sains=True)
    for x in (-.5, 0, .5):
        m.rod(c + V(x, 5.4, -1.9), SC + V(x, 34, -1.9), .06, HITAM, n=7)
    for j in range(8):                                           # nomor lantai lewat di dinding
        yy = -1 + 3.4 * j
        plang(m, SC + V(-4.6, yy, -4.7), eye3, 'LT %d' % (j + 1), 1.3, .6, KUNING, HITAM, HITAM)
        plang(m, SC + V(4.6, yy, -4.7), eye3, 'LT %d' % (j + 1), 1.3, .6, KUNING, HITAM, HITAM)
