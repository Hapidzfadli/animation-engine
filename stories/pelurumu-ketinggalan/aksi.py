"""Pelurumu Ketinggalan: tokoh, senjata, peluru di air dan properti bergerak.

Semua fungsi menerima jam cerita tc (lihat waktu.py), murni terhadap waktu sehingga bisa di-seek.
"""
from functools import lru_cache
from math import pi, sin, cos, atan2, exp

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec
from engine.core import V, rot, roll, tilt, up, ease, lerp, unit, eye3

import atap
from atap import (M, PX, WY, DEEP, LIFT, SIGN, SLIDE_TOP, STREET, CAKE, TABLE_X, TABLE_Y, POLICE, STUDIO,
                  helix, label, floor_y)
from busana import dress_pose

# ------------------------------------------------------------------ tokoh
BIMA = CharacterSpec("Bima", "swept", "#fffdf9", "#fbfaf6", "#14182c", hair="#1a1423",
                     cheek="#ffb1ad", expression="determined")
BOS = CharacterSpec("Bos", "swept", "#fffaf2", "#ffbd33", "#1a1420", hair="#120d19",
                    cheek="#ffb2aa", expression="smile")
PENGAWAL = (CharacterSpec("PengawalA", "plain", "#fffdf9", "#15151c", "#101016", hair="#141018",
                          cheek="#ffb1ad", expression="determined"),
            CharacterSpec("PengawalB", "swept", "#fffaf4", "#15151c", "#101016", hair="#2a1a14",
                          cheek="#ffb0a8", expression="determined"))
TAMU = (CharacterSpec("TamuA", "curl", "#fffefa", "#ff5c9a", "#ff5c9a", hair="#2b1830",
                      cheek="#ffb4b0", expression="smile"),
        CharacterSpec("TamuB", "knit", "#fffefa", "#00b8b0", "#00b8b0", hat="#ffcf2a",
                      cheek="#ffb4b0", expression="smile"))
DJ = CharacterSpec("DJ", "plain", "#fffaf4", "#262634", "#1c1c28", hair="#141018",
                   cheek="#ffb0a8", expression="smile")
BARTENDER = CharacterSpec("Bartender", "curl", "#fffdf9", "#fbfaf6", "#101016", hair="#211e35",
                          cheek="#ffb0a8", expression="smile")
POLISI = CharacterSpec("Polisi", "plain", "#fffaf4", "#14285e", "#14285e", hair="#141018",
                       cheek="#ffb0a8", expression="smile")
CAST = (BIMA, BOS, *PENGAWAL, *TAMU, POLISI)      # DJ & bartender figuran jauh: di luar cek rim

# ------------------------------------------------------------------ waktu cerita (detik narasi)
DOR = 21.35
KUE = 24.56
PINTU = (30.96, 31.8)
REVEAL = 32.3
LOMPAT = (37.85, 38.45)
CLICKS = (72.51, 73.39, 74.19)
JATUH_PELURU = 78.6        # peluru masuk gelas
NOLEH = (81.0, 82.0)
CERUTU_JATUH = 82.0
SELUNCUR = (83.15, 85.35)
LEMPAR = (86.05, 86.55)


# ------------------------------------------------------------------ bantuan umum
def face_R(d, roll_=0.):
    z = unit(np.asarray(d, float))
    x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-4:
        x = V(1, 0, 0)
    x = unit(x)
    y = np.cross(z, x)
    return np.column_stack([x, y, z]) @ roll(roll_)


def yaw_to(a, b):
    d = np.asarray(b) - np.asarray(a)
    return atan2(d[0], d[2])


def wrap(a):
    return (a + pi) % (2 * pi) - pi


def lerp_yaw(a, b, u):
    return a + wrap(b - a) * u


class Route:
    """Jalur di lantai (t, x, z) dengan panjang lintasan untuk menapakkan kaki."""

    def __init__(self, keys):
        ks = np.array(keys, float)
        self.t0, self.t1 = ks[0, 0], ks[-1, 0]
        P = np.column_stack([ks[:, 1], ks[:, 0] * 0, ks[:, 2]])
        self.f = PchipInterpolator(ks[:, 0], P, axis=0) if len(ks) > 2 else None
        self.ks = ks
        ts = np.linspace(self.t0, self.t1, 500)
        pts = np.array([self.pos(x) for x in ts])
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        self.ts, self.s = ts, np.r_[0, np.cumsum(seg)]

    def pos(self, t):
        t = min(max(t, self.t0), self.t1)
        if self.f is None:
            a, b = self.ks
            u = (t - a[0]) / (b[0] - a[0])
            return V(lerp(a[1], b[1], u), 0, lerp(a[2], b[2], u))
        return self.f(t)

    def dist(self, t):
        return float(np.interp(t, self.ts, self.s))

    def at_s(self, s):
        return self.pos(float(np.interp(s, self.s, self.ts)))

    def heading(self, t, fallback=0.):
        e = .06
        d = self.pos(t + e) - self.pos(t - e)
        if np.linalg.norm(d) < 1e-3:
            for k in (.2, .5, 1., 2.):
                d = self.pos(t) - self.pos(t - k)
                if np.linalg.norm(d) > 1e-2:
                    return atan2(d[0], d[2])
            return fallback
        return atan2(d[0], d[2])


def gait(t, route, stride=.75, contact=.69, fallback=0., face=None, idbase=0):
    s = route.dist(t)
    phase = s / stride

    def t_of(j):
        return float(np.interp((j + .5) * stride, route.s, route.ts))

    def head(j):
        return face(t_of(j)) if face is not None else route.heading(t_of(j), fallback)

    def at(j, d):
        return route.at_s((j + .5) * stride) + rot(head(j)) @ V(.17 * d, 0, 0)

    feet = steps(phase, at, heading=head, contact=contact)
    feet = [(f[0], None if f[1] is None else f[1] + idbase, *f[2:]) for f in feet]
    yaw = face(t) if face is not None else route.heading(t, fallback)
    return feet, route.pos(t), yaw, phase


def planted(o, yaw, pid, wide=.24, y=0.):
    A = rot(yaw)
    return [(o + A @ V(-wide, y, .04), pid, A), (o + A @ V(wide, y, -.04), pid + 1, A)]


def kick(t, times, decay=.09):
    k = 0.
    for a in times:
        d = t - a
        if 0 <= d < .5:
            k = max(k, exp(-d / decay) * min(1., d / .02 + .3))
    return k


def shadow(m, p, r=(.62, .3), y=.012):
    m.ball(V(p[0], y, p[2]), (r[0], .006, r[1]), 193)


def sunglasses(m, head, H):
    for d in (-1, 1):
        m.ball(head + H @ V(.155 * d, -.035, .468), (.135, .095, .045), 166, R=H)
        m.rod(head + H @ V(.27 * d, -.01, .42), head + H @ V(.47 * d, .0, .05), .018, 166, n=6)
    m.rod(head + H @ V(-.04, -.01, .5), head + H @ V(.04, -.01, .5), .02, 166, n=6)


def mouth_o(m, head, H, k=1.):
    m.ball(head + H @ V(0, -.2, .47), (.07 * k, .09 * k, .03), 186, R=H)


# ------------------------------------------------------------------ senjata
def pistol(m, hand, R, t, times, flash_ok=True, empty=()):
    """Pistol, sumbu Z lokal = laras. times = tembakan berapi, empty = klik tanpa api."""
    dt = min((t - a for a in times if t >= a - .018), default=2.)
    de = min((t - a for a in empty if t >= a - .018), default=2.)
    kk = max(0., 1. - abs(dt) / .2)
    R = R @ tilt(-.3 * kk)

    def at(x, y, z):
        return hand + R @ V(x, y, z)

    m.box(at(0, -.02, .0), (.1, .3, .12), 156, R=R @ tilt(-.2))
    slide = -.08 * max(0., 1. - abs(dt) / .06) - .1 * (1 if 0 <= de < .25 else 0)
    m.box(at(0, .13, .17), (.14, .15, .56), 156, R=R)
    m.box(at(0, .2, .18 + slide), (.15, .05, .55), 157, R=R)
    muzzle = at(0, .14, .47)
    if 0 <= dt < .1 and flash_ok:
        k = 1.25 - .85 * dt / .1
        m.uniforms.update(flash=max(m.uniforms.get('flash', 0.), k * .3), burst=muzzle)
        for j in range(9):
            u = j * pi * 2 / 9
            m.rod(muzzle, muzzle + R @ V(.36 * cos(u), .36 * sin(u), .35 + .25 * sin(j * 4)) * k, .035, 195)
        m.ball(muzzle + R @ V(0, 0, .28 * k), V(.2, .2, .55) * k, 178, R=R)
    for a in times:
        e = t - a
        if 0 <= e < .7:
            c = hand + R @ V(.1, .25, .12) + R @ V(1.5, .4, -.5) * e + up * (2.2 * e - 4.9 * e * e)
            m.rod(c, c + R @ (rot(e * 40) @ V(0, 0, .09)), .022, 165, n=5)
            m.air.emit(muzzle + R @ V(0, 0, .2 + .5 * e) + up * (.35 * e), .1 + .55 * e, .42 * (1 - e / .7), 3, a * 13)
    return muzzle


def rifle(m, hand, R, t, times, flash_ok=True, empty=()):
    """Senapan besar Bos: popor, magasin, laras panjang. Tangan kanan di pegangan."""
    dt = min((t - a for a in times if t >= a - .018), default=2.)
    kk = max(0., 1. - abs(dt) / .14)
    R = R @ tilt(-.12 * kk)

    def at(x, y, z):
        return hand + R @ V(x, y, z)

    m.box(at(0, .12, -.55), (.14, .26, .6), 155, R=R @ tilt(.12))            # popor kayu
    m.box(at(0, .16, .25), (.17, .22, 1.05), 156, R=R)                       # badan
    m.box(at(0, -.08, .02), (.1, .3, .12), 156, R=R @ tilt(-.25))            # pegangan
    m.box(at(0, -.12, .36), (.11, .36, .16), 158, R=R @ tilt(.2))            # magasin emas
    m.rod(at(0, .2, .75), at(0, .2, 1.45), .045, 157, n=8)                   # laras
    m.box(at(0, .33, .2), (.08, .1, .4), 166, R=R)                           # teropong
    muzzle = at(0, .2, 1.5)
    if 0 <= dt < .08 and flash_ok:
        k = 1.4 - .9 * dt / .08
        m.uniforms.update(flash=max(m.uniforms.get('flash', 0.), k * .4), burst=muzzle)
        for j in range(10):
            u = j * pi * 2 / 10
            m.rod(muzzle, muzzle + R @ V(.5 * cos(u), .5 * sin(u), .5 + .3 * sin(j * 4)) * k, .045, 195)
        m.ball(muzzle + R @ V(0, 0, .4 * k), V(.28, .28, .8) * k, 178, R=R)
    for a in times:
        e = t - a
        if 0 <= e < .6:
            c = at(.15, .25, .3) + R @ V(1.8, .5, -.3) * e + up * (2.4 * e - 4.9 * e * e)
            m.rod(c, c + R @ (rot(e * 40) @ V(0, 0, .12)), .03, 165, n=5)
        if 0 <= e < .8:
            m.air.emit(muzzle + R @ V(0, 0, .3 + .6 * e) + up * (.4 * e), .14 + .6 * e, .45 * (1 - e / .8), 3, a * 17)
    return muzzle, at(0, .14, .78)          # moncong dan titik tangan kiri


def tracer(m, a0, b0, t, ts, dur=.07):
    dt = t - ts
    if 0 <= dt < dur:
        a = lerp(a0, b0, max(0., dt / dur - .35))
        b = lerp(a0, b0, min(1., dt / dur + .2))
        m.rod(a, b, .022, 195, n=5)


# ------------------------------------------------------------------ Bima: jalur
PARTY_IN = Route([(10.9, 4.0, 10.4), (11.8, 3.5, 8.0), (12.8, 2.6, 5.4), (13.85, 1.85, 4.0)])
PARTY_OUT = Route([(15.75, 1.85, 4.0), (16.4, 2.4, 4.9), (17.3, 3.1, 6.1)])
SHIELD = Route([(22.35, 3.1, 6.1), (23.0, 3.2, 6.9), (23.45, 3.3, 7.4)])
TO_TABLE = Route([(23.45, 3.3, 7.4), (24.1, 3.9, 8.6), (24.9, 4.7, 9.2)])
TO_LIFT = Route([(29.05, 4.4, -3.3), (29.7, 2.2, -4.5), (30.4, -1.2, -5.0), (31.15, -5.4, -4.6), (31.3, -5.7, -4.55)])
TO_EDGE = Route([(32.95, -5.7, -4.55), (33.5, -4.9, -6.6), (34.3, -4.1, -10.2), (35.15, -3.55, -13.6),
                 (35.55, -3.4, -14.75)])
UP_OUT = Route([(76.0, -2.4, -6.35), (76.6, -3.6, -6.9), (77.3, -4.9, -8.6), (77.9, -5.45, -10.05)])
TO_SLIDE = Route([(82.35, -5.45, -10.05), (82.75, -6.6, -11.2), (83.15, -8.0, -12.3)])
EDGE = V(-3.4, 0, -14.75)               # tumit di bibir kolam (barat), punggung ke air
SEAT = V(-.6, 0, -17.6)                 # duduk di dasar 3 m
SURFACE = V(-2.4, 0, -7.45)             # muncul di ujung dangkal
BEHIND = V(-5.45, 0, -10.05)            # di belakang Bos
LAND = V(-19.6, STREET, -18.6)          # keluar seluncuran
TABLE_SLIDE = (25.5, 28.7, 7.9, -2.0)   # t0, t1, z0, z1 di atas meja


def slide_u(t):
    """Posisi sepanjang seluncuran: lambat di awal, makin cepat."""
    u = ease(SELUNCUR[0], SELUNCUR[1], t)
    return min(1., .55 * u + .45 * u * u)


def bima_pos(t):
    """Posisi titik pijak Bima (y = lantai di bawahnya, untuk kamera ikut)."""
    if t < 10.9:
        if t < LOMPAT[0]:
            return EDGE
    if t < 13.85:
        return PARTY_IN.pos(t)
    if t < 15.75:
        return PARTY_IN.pos(13.85)
    if t < 22.35:
        return PARTY_OUT.pos(t)
    if t < 23.45:
        return SHIELD.pos(t)
    if t < 24.9:
        return TO_TABLE.pos(t)
    if t < 25.5:
        u = ease(24.9, 25.5, t)
        return lerp(V(4.7, 0, 9.2), V(TABLE_X, TABLE_Y, 7.9), u)
    if t < 28.7:
        t0, t1, z0, z1 = TABLE_SLIDE
        u = (t - t0) / (t1 - t0)
        u = u * (1.25 - .25 * u)
        return V(TABLE_X - .1 * sin(u * 3), TABLE_Y, lerp(z0, z1, u))
    if t < 29.05:
        u = ease(28.7, 29.05, t)
        return lerp(V(TABLE_X, TABLE_Y, -2.0), V(4.4, 0, -3.3), u) * V(1, 0, 1) + up * TABLE_Y * (1 - u) * (1 - u)
    if t < 31.3:
        return TO_LIFT.pos(t)
    if t < 32.95:
        return TO_LIFT.pos(31.3)
    if t < LOMPAT[0]:
        return TO_EDGE.pos(t)
    if t < LOMPAT[1]:
        u = (t - LOMPAT[0]) / (LOMPAT[1] - LOMPAT[0])
        p = lerp(EDGE, V(-.9, 0, -16.0), u)
        return p + up * (WY + 2.4 * sin(pi * u) * (1 - u) + (1 - u) * (1 - u) * (-WY))
    if t < 40.6:
        e = t - LOMPAT[1]
        u = .8 * (1 - exp(-e / .4)) + .2 * ease(38.9, 40.6, t)
        u = u / (.8 * (1 - exp(-(40.6 - LOMPAT[1]) / .4)) + .2)
        return lerp(V(-.9, WY - .6, -16.0), V(SEAT[0], DEEP, SEAT[2]), u)
    if t < 72.4:
        return V(SEAT[0], DEEP, SEAT[2])
    if t < 74.86:
        u = ease(72.4, 74.86, t)
        p = lerp(V(SEAT[0], DEEP, SEAT[2]), V(SURFACE[0], WY - 1.2, SURFACE[2]), u)
        return p + V(0, -.6 * sin(pi * u), 0)
    if t < 76.0:
        u = ease(74.86, 76.0, t)
        return lerp(V(SURFACE[0], WY - 1.2, SURFACE[2]), V(-2.4, 0, -6.35), u)
    if t < 77.9:
        return UP_OUT.pos(t)
    if t < 82.35:
        return BEHIND
    if t < SELUNCUR[0]:
        return TO_SLIDE.pos(t)
    if t < SELUNCUR[1]:
        return helix(slide_u(t)) - up * .2
    u = ease(SELUNCUR[1], SELUNCUR[1] + .45, t)
    return lerp(helix(1.) - up * .2, LAND, u)


# ------------------------------------------------------------------ jadwal tembakan
# (detik, penembak, jenis, titik sasaran). Jenis: nampan, gelas, kue, piring, lantai, kaca, udara, air, papan.
GOONS = 9
PARTY_SPOT = [V(-1.4, 0, 1.4), V(3.6, 0, .2), V(-2.2, 0, 6.6), V(-2.8, 0, 3.8), V(1.0, 0, -1.4),
              V(-3.4, 0, -.4), V(-1.8, 0, -2.4), V(-4.4, 0, 6.6), V(.2, 0, 7.2)]
FIGHT_SPOT = [V(-.4, 0, 3.0), V(1.4, 0, -.6), V(.6, 0, 6.2), V(-1.8, 0, 4.4), V(2.2, 0, 1.6),
              V(-2.4, 0, .6), V(-.8, 0, -1.8), V(-1.0, 0, 7.8), V(1.8, 0, 4.8)]
POOL_SPOT = [V(4.75, 0, -9.6), V(4.75, 0, -13.0), V(4.75, 0, -16.5), V(4.75, 0, -20.0), V(4.75, 0, -22.4),
             V(.4, 0, -5.55), V(2.4, 0, -5.55), V(-5.1, 0, -19.4), V(-5.1, 0, -22.0)]


def _rng(seed):
    return np.random.default_rng(seed)


def _water_point(r, near=None):
    if near is not None:
        return V(near[0] + r.uniform(-1.2, 1.2), WY, near[2] + r.uniform(-1.2, 1.2))
    return V(r.uniform(-2.6, 2.6), WY, r.uniform(-22.4, -8.0))


@lru_cache(None)
def shots_all():
    S = []
    r = _rng(11)
    # Bima menembak balik dari meja.
    for t in (25.9, 26.45, 27.0, 27.55, 28.1):
        g = int(r.integers(0, GOONS))
        S.append((t, 'Bima', 'lantai', goon_pos(g, t) + V(r.uniform(-.8, .8), r.uniform(.2, 2.), r.uniform(-.8, .8))))
    # Dor pertama: gelas di nampan.
    S.append((DOR, 'G0', 'gelas', None))
    # Nampan jadi tameng.
    for i, t in enumerate((22.42, 22.68, 22.95, 23.2, 23.38)):
        S.append((t, f'G{(i * 2 + 1) % GOONS}', 'nampan', None))
    # Kue cokelat meledak: tiga tembakan beruntun.
    for i, t in enumerate((24.25, 24.42, KUE)):
        S.append((t, f'G{(3 + i * 2) % GOONS}', 'kue', CAKE + V(r.uniform(-.2, .2), .6 + .4 * i, r.uniform(-.2, .2))))
    # Piring beterbangan saat meluncur.
    for i, t in enumerate(np.arange(25.65, 28.6, .27)):
        S.append((float(t), f'G{i % GOONS}', 'piring', i))
    # Lari ke lift: lantai dan kaca.
    for i, t in enumerate(np.arange(29.1, 30.9, .3)):
        S.append((float(t), f'G{(i + 4) % GOONS}', 'lantai', None))
    S.append((31.05, 'G2', 'kaca', LIFT + V(1.6, 2.2, .9)))
    # Lompat: tembakan ke Bima di udara meleset ke langit dan air.
    for i, t in enumerate(np.linspace(37.95, 38.6, 14)):
        who = 'Bos' if i % 4 == 0 else f'G{i % GOONS}'
        S.append((float(t), who, 'air' if t > 38.3 else 'udara', None))
    # Hujan peluru ke kolam.
    for i, t in enumerate(np.arange(43.1, 50.5, .085)):
        who = 'Bos' if i % 5 == 0 else f'G{int(r.integers(0, GOONS))}'
        S.append((float(t), who, 'air', None))
    for i, t in enumerate(np.arange(50.7, 66.0, .9)):
        S.append((float(t), f'G{i % GOONS}', 'air', None))
    # Penampang: peluru senapan Bos (pecah di 1 m) dan pistol (berhenti di 2 m).
    S.append((63.0, 'Bos', 'air', 'senapan'))
    for t in (65.5, 65.62, 65.78):
        S.append((t, f'G{int(t * 10) % GOONS}', 'air', 'pistol'))
    S.append((50.25, 'G3', 'air', 'muka'))
    S.sort(key=lambda s: s[0])
    out = []
    for i, (t, who, kind, p) in enumerate(S):
        out.append((t, who, kind, _aim(t, who, kind, p, i)))
    return tuple(out)


def _aim(t, who, kind, p, i):
    r = _rng(1000 + i)
    if kind == 'gelas':
        return tray_glass(t)
    if kind == 'nampan':
        return tray_center(t) + V(r.uniform(-.2, .2), r.uniform(-.15, .15), 0)
    if kind == 'piring':
        return plate_home(p) + up * .1
    if kind == 'lantai':
        if p is not None:
            return p
        b = bima_pos(t)
        return V(b[0] + r.uniform(-1.5, 1.5), .02, b[2] + r.uniform(-1.5, 1.5))
    if kind == 'udara':
        b = bima_pos(t)
        return b + V(r.uniform(-2, 2), r.uniform(2.5, 5), r.uniform(-2, 2))
    if kind == 'air':
        if p == 'senapan':
            return V(-1.4, WY, -20.6)
        if p == 'muka':
            return V(SEAT[0] + .55 * sin(.35), WY, SEAT[2] + .55 * cos(.35))
        if p == 'pistol':
            return V(-1.4 + .6 * (i % 3), WY, -20.2 + .35 * (i % 2))
        near = V(SEAT[0], 0, SEAT[2]) if r.uniform() < .55 else None
        return _water_point(r, near)
    return p


def shots_by(who):
    return [s for s in shots_all() if s[1] == who]


def water_hits():
    """(x, z, t) untuk riak di shader."""
    return [(p[0], p[2], t) for t, who, kind, p in shots_all() if kind == 'air'][::2]


def aim_of(who, t, default):
    best, bt = None, 9.
    for s in shots_all():
        if s[1] != who:
            continue
        d = s[0] - t
        if -.3 < d < .45 and abs(d) < bt:
            best, bt = s, abs(d)
    if best is None:
        return default, None
    return best[3], best


# ------------------------------------------------------------------ nampan, gelas, piring
def tray_center(t):
    st = bima_state(t)
    return st['tray']


def tray_glass(t):
    return tray_center(t) + V(.1, .14, .05)


def plate_home(i):
    z = 7.4 - .45 * i
    return V(TABLE_X + (.45 if i % 2 else -.45), TABLE_Y + .02, z)


def plate_time(i):
    """Kapan piring ke-i tersenggol Bima yang meluncur."""
    t0, t1, z0, z1 = TABLE_SLIDE
    z = plate_home(i)[2]
    for t in np.linspace(t0, t1, 200):
        if bima_pos(t)[2] <= z + .4:
            return float(t)
    return t1


NPLATES = 22


def plates(m, t):
    for i in range(NPLATES):
        home = plate_home(i)
        t0 = plate_time(i)
        r = _rng(50 + i)
        if t < t0:
            p, R = home, eye3
        else:
            e = t - t0
            v = V(r.uniform(-3.4, 3.4), r.uniform(3.2, 5.4), r.uniform(-2.8, .4))
            p = home + v * e * .62 + up * (-4.9 * (e * .62) ** 2)
            R = rot(e * r.uniform(4, 9)) @ tilt(e * r.uniform(5, 12))
            if p[1] < .03:
                land = home + v * 1. * 0
                tl = (v[1] + (v[1] ** 2 + 4 * 4.9 * (home[1] - .03)) ** .5) / (2 * 4.9) / .62
                p = home + v * tl * .62 + up * (-4.9 * (tl * .62) ** 2)
                p = V(p[0], .03, p[2])
                if i % 3 == 0:                       # pecah jadi kepingan
                    for j in range(5):
                        a = j * 1.3 + i
                        m.box(p + V(.18 * cos(a), 0, .18 * sin(a)), (.12, .015, .08), 154, R=rot(a))
                    continue
                R = eye3
        m.shape(p, [.001, .22, .26, .26], [0, .01, .03, .04], 154, R=R)
        food = (161, 177, 191, 164)[i % 4]
        m.ball(p + R @ V(0, .07, 0), (.12, .06, .1), food, R=R)          # udang/kue di piring
        if i % 2 == 0:
            m.ball(p + R @ V(.08, .1, .04), (.05, .05, .07), 177, R=R)


def cake_live(m, t):
    if t < KUE:
        atap.cake(m, CAKE)
        return
    e = t - KUE
    # sisa: dua tingkat bawah, krim berantakan
    m.shape(CAKE, [.62, .62, .6], [0, .26, .28], 164)
    m.shape(CAKE + up * .26, [.5, .45, .2], [0, .12, .2], 164)
    m.shape(CAKE - up * .02, [.75, .75, .001], [0, .03, .04], 157)
    r = _rng(77)
    for j in range(46):
        v = V(r.uniform(-1, 1), r.uniform(.3, 1.2), r.uniform(-1, 1)) * r.uniform(3, 7)
        p = CAKE + up * 1.0 + v * e + up * (-4.9 * e * e)
        if p[1] < 0.03:
            # menempel di lantai jadi noda cokelat
            tl = (v[1] + (v[1] ** 2 + 4 * 4.9 * 1.0 + 4 * 4.9 * CAKE[1]) ** .5) / 9.8
            p = CAKE + up * 1.0 + v * tl + up * (-4.9 * tl * tl)
            m.ball(V(p[0], .02, p[2]), (.22, .02, .18), 164 if j % 3 else 181)
            continue
        s = .08 + .1 * r.uniform() * (1 - min(e, 1.) * .3)
        m.ball(p, (s, s * .8, s), 164 if j % 3 else 181)
    if e < .25:
        m.uniforms.update(flash=max(m.uniforms.get('flash', 0.), .5 * (1 - e / .25)), burst=CAKE + up)


def lift_doors(m, t):
    o = LIFT
    op = ease(PINTU[0], PINTU[1], t) * (1 - ease(PINTU[1] + 40, PINTU[1] + 41, t))
    for s in (-1, 1):
        z = s * (.38 + .74 * op)
        m.box(o + V(1.53, 2.25, z), (.06, 4.3, .74), 176)
        m.box(o + V(1.57, 2.25, z), (.03, 4.3, .06), 158)
    if PINTU[0] < t < PINTU[0] + .6:        # lampu "ting" menyala
        m.ball(o + V(1.6, 4.9, 0), .12, 211)


def sign(m, t):
    """Papan DILARANG LOMPAT: berdiri, lalu ikut jatuh ke kolam dan mengapung."""
    if t < LOMPAT[1]:
        atap.no_jump(m, SIGN)
        return
    e = t - LOMPAT[1]
    u = ease(0, .7, e)
    tip = u * pi / 2
    base = SIGN + V(1.1 * u, 0, 0)
    R = roll(-tip)
    if u < 1:
        p = base + R @ V(0, 2.75, 0)
    else:
        drift = V(1.4 + .35 * min(e, 20.), 0, .15 * min(e, 20.))
        p = V(SIGN[0] + 1.8, WY + .06 + .03 * sin(e * 2), SIGN[2]) + drift * .3
        R = roll(-pi / 2) @ tilt(.05 * sin(e * 1.3))
        if e < 2.2:
            ring_splash(m, p, e - .7)
    m.box(p, (.08, .95, 1.9), 184, R=R)
    m.rod(p - R @ V(0, .5, 0), p - R @ V(0, 2.4, 0), .06, 157)
    for s in (-1, 1):
        label(m, 'DILARANG', p + R @ V(.05 * s, .2, 0), 1.6, .4, 183, R @ rot(pi / 2 * s), 0.)
        label(m, 'LOMPAT', p + R @ V(.05 * s, -.22, 0), 1.3, .4, 161, R @ rot(pi / 2 * s), 0.)


def ring_splash(m, o, age, big=1.):
    if age < 0:
        return
    if age < 1.1:
        for j in range(18):
            a = j * 2.4
            rr = (.6 + .5 * sin(j * 1.7)) * age * 2.0 * big
            y = WY + 3.0 * big * age * (1 + .4 * cos(j)) - 6 * age * age
            if y > WY - .1:
                m.ball(V(o[0] + rr * cos(a), y, o[2] + rr * sin(a)), .08 * (1.2 - age) * big, 194)
    ra = age * 1.8
    if ra < 2.6:
        for j in range(14):
            a = j * 2 * pi / 14
            m.ball(V(o[0] + ra * cos(a), WY + .03, o[2] + ra * sin(a)), (.08, .012, .08), 194)


# ------------------------------------------------------------------ peluru di air
SINK = .32           # laju tenggelam (unit/detik)


def bullet_path(t, ts, p, kind_tag, shooter):
    """Posisi peluru di air pada jam t; None bila belum masuk. Juga status: 'jalan', 'pecah', 'tenggelam'."""
    e = t - ts - .03
    if e < 0:
        return None
    src = goon_pos_safe(shooter, ts) + up * 2.2
    d = unit(p - src)
    d = unit(V(d[0] * .55, min(d[1], -.4), d[2] * .55))          # dibelokkan masuk air
    rifle_ = shooter == 'Bos'
    stop = (1.0 if rifle_ else 2.0) * M * (.9 + .2 * ((ts * 37) % 1))
    stop_s = stop / max(.2, -d[1])
    tau = .32 if rifle_ else .42
    s = stop_s * (1 - exp(-e / tau))
    q = p + d * s
    if rifle_:
        if e > 1.2 * tau * 2:
            return q, d, 'pecah', e - 2.4 * tau
        return q, d, 'jalan', 0.
    if e < 3 * tau:
        return q, d, 'jalan', 0.
    f = e - 3 * tau
    q = p + d * stop_s + V(.05 * sin(f * 3), -SINK * f, .05 * cos(f * 2))
    floor = floor_y(q[2]) + .05
    if q[1] < floor:
        q = V(q[0], floor, q[2])
    return q, d, 'tenggelam', f


def underwater_bullets(m, t):
    if not (37.9 < t < 76):
        return
    for i, (ts, who, kind, p) in enumerate(shots_all()):
        if kind != 'air' or t < ts or t - ts > 30:
            continue
        r = bullet_path(t, ts, p, None, who)
        if r is None:
            continue
        q, d, state, f = r
        if state == 'pecah':
            for j in range(7):
                a = j * 2 * pi / 7 + ts
                off = V(cos(a), .4 * sin(j * 1.9), sin(a)) * (.25 + .5 * min(f, 1.)) + up * -SINK * .6 * f
                pp = q + off
                pp = V(pp[0], max(pp[1], floor_y(pp[2]) + .04), pp[2])
                m.ball(pp, .03 * (2.4 if 62.9 < ts < 66 else 1.), 165)
            if f < .4:
                m.ball(q, .14 * (1 - f / .4) + .05, 194)
            continue
        if state == 'jalan':
            R = face_R(d)
        else:
            R = face_R(d) @ tilt(f * 2.2) @ roll(f * 3.1) if q[1] > floor_y(q[2]) + .06 else face_R(V(1, 0, .3)) @ tilt(pi / 2)
        big = 2.6 if 62.9 < ts < 66 else 1.
        m.rod(q - R @ V(0, 0, .1 * big), q + R @ V(0, 0, .07 * big), .032 * big, 165, n=8)
        m.ball(q + R @ V(0, 0, .07 * big), .032 * big, 158)
        # jejak gelembung: rapat di belakang peluru, naik pelan
        age = t - ts
        if age < 2.5:
            n = 9
            for j in range(n):
                u = j / n
                bp = lerp(p, q, u) + up * (age * .6 * (1 - u) + .05 * sin(j * 7 + ts))
                if bp[1] < WY - .05:
                    m.ball(bp, .04 + .03 * ((j * 13) % 3) * (1 - age / 2.5), 194)


def surface_splashes(m, t):
    for ts, who, kind, p in shots_all():
        if kind == 'air' and 0 <= t - ts < .5:
            e = t - ts
            for j in range(6):
                a = j * 1.05 + ts * 7
                h = 1.4 * e - 4.9 * e * e + .02
                if h > 0:
                    m.ball(p + V(.22 * e * cos(a) * 3, h * 1.6, .22 * e * sin(a) * 3), .06, 194)
            if e < .12:
                m.ball(p + up * .1, (.2, .14, .2), 194)


def sparks(m, t):
    """Percikan di sasaran non-air (lantai, nampan, kaca, udara tidak)."""
    for ts, who, kind, p in shots_all():
        e = t - ts - .05
        if kind in ('nampan', 'lantai', 'kaca', 'piring', 'kue', 'gelas') and 0 <= e < .3 and p is not None:
            q = tray_center(ts) if kind == 'nampan' else (tray_glass(ts) if kind == 'gelas' else p)
            for j in range(8):
                a = j * 2.3 + ts * 5
                v = V(cos(a), .7 + .5 * sin(j * 1.3), sin(a)) * (1.6 * e)
                m.rod(q + v, q + v * 1.5, .016, 195, n=4)
            if e < .06:
                m.uniforms.update(flash=max(m.uniforms.get('flash', 0.), .2), burst=q)
        if kind == 'gelas' and 0 <= e < .9:
            q = tray_glass(ts)
            for j in range(12):
                a = j * 2 * pi / 12
                v = V(cos(a) * 1.8, 1.6 + .6 * sin(j), sin(a) * 1.8)
                pp = q + v * e + up * (-4.9 * e * e)
                if pp[1] > .03:
                    m.box(pp, (.05, .07, .01), 192, R=rot(a + e * 8) @ tilt(e * 9))


# ------------------------------------------------------------------ Bima
def bima_state(t):
    """Pose dasar Bima tanpa menggambar: posisi, yaw, pinggul, nampan, dsb. Dipakai juga untuk sasaran."""
    o = bima_pos(t)
    yaw = 0.
    if t < 10.9 or t > LOMPAT[0]:
        tray = None
    else:
        tray = None
    st = {'o': o, 'yaw': 0., 'tray': V(0, 0, 0)}
    if 10.9 <= t < 22.35:
        if t < 13.85:
            yaw = PARTY_IN.heading(t)
        elif t < 15.75:
            yaw = lerp_yaw(PARTY_IN.heading(13.84), yaw_to(o, BOSP), ease(13.6, 14.1, t))
        elif t < 17.3:
            yaw = PARTY_OUT.heading(t)
        else:
            yaw = lerp_yaw(PARTY_OUT.heading(17.29), yaw_to(o, BOSP), .35 * ease(19.6, 20.4, t))
        A = rot(yaw)
        hip = o + up * 1.36
        reach = sin(pi * ease(13.7, 15.6, t))
        st['tray'] = hip + A @ V(.62, .58 + .1 * reach, .35 + .45 * reach)
    elif 22.35 <= t < 23.45:
        yaw = yaw_to(o, V(-.5, 0, 2.6))
        A = rot(yaw)
        st['tray'] = o + up * 1.36 + A @ V(.05, .95, .62)
    else:
        st['tray'] = o + V(0, 1.6, 0)
    st['yaw'] = yaw
    return st


def bima(m, t, real_t):
    o = bima_pos(t)
    times = [s[0] for s in shots_by('Bima')]
    target, cur = aim_of('Bima', t, None)
    expr = 'determined'
    feet = None
    hip = None
    lean = nod = bank = turn = 0.
    yaw = 0.
    hands = [None, None]
    gun = None
    tray = None
    fd = None                                   # flashdisk di tangan
    phone = None
    under = False
    cheeks = 0.
    bubbles = 0.
    if t < LOMPAT[0] and t >= 32.95:            # lari ke bibir kolam lalu berbalik
        if t < 35.55:
            feet, o, yaw, _ = gait(t, TO_EDGE, .9, .62, idbase=300)
            lean = .3
            expr = 'surprised'
            hands = [o + rot(yaw) @ V(-.55, 1.5 + .2 * sin(t * 14), .4 * sin(t * 14)),
                     o + rot(yaw) @ V(.55, 1.5 - .2 * sin(t * 14), -.4 * sin(t * 14))]
        else:
            yaw = lerp_yaw(TO_EDGE.heading(35.5), -pi / 2, ease(35.5, 35.85, t))
            A = rot(yaw)
            feet = planted(o, -pi / 2, 320) if t > 35.85 else None
            if feet is None:
                feet = [(o + A @ V(-.24, .15 * sin(pi * ease(35.5, 35.85, t)), 0), None),
                        (o + A @ V(.24, 0, 0), None)]
            look_sign = sin(pi * ease(36.0, 36.9, t))
            look_cam = ease(37.0, 37.3, t)
            breath = ease(37.04, 37.7, t)
            turn = -.95 * look_sign
            nod = -.15 * breath
            lean = -.12 - .1 * breath
            bank = .06 * sin(t * 3)
            hip = o + up * (1.36 + .06 * breath)
            expr = 'surprised' if t < 36.9 else ('smile' if t < 37.4 else 'determined')
            hands = [o + A @ V(-.55, 1.2 + .3 * breath, .2), o + A @ V(.55, 1.2 + .3 * breath, .2)]
            if t > 37.6:
                cheeks = ease(37.6, 37.8, t)
    elif t < 13.85 and t >= 10.9:
        feet, o, yaw, _ = gait(t, PARTY_IN, .7, 1.0, idbase=10)
        st = bima_state(t)
        tray = st['tray']
        expr = 'smile'
        lean = .05
        hands[0] = o + rot(yaw) @ V(-.5, 1.3 + .1 * cos(t * 6), .1 * sin(t * 6))
    elif 13.85 <= t < 22.35:
        st = bima_state(t)
        yaw, tray = st['yaw'], st['tray']
        A = rot(yaw)
        if t < 15.75:
            feet = planted(o, yaw_to(o, BOSP), 40)
            dip = sin(pi * ease(14.85, 15.65, t))
            hands[0] = lerp(o + A @ V(-.5, 1.3, .1), bos_pocket(t), dip)
            lean = .1 + .12 * dip
            bank = .08 * dip
            expr = 'smile'
            if t > 15.2:
                fd = hands[0]
        elif t < 17.3:
            feet, o, yaw, _ = gait(t, PARTY_OUT, .7, 1.0, idbase=60)
            A = rot(yaw)
            tray = bima_state(t)['tray']
            hands[0] = o + A @ V(-.5, 1.3, .15)
            expr = 'smile'
            lean = .05
        else:
            feet = planted(o, yaw, 80)
            pat = ease(17.7, 18.2, t)
            hands[0] = lerp(o + A @ V(-.5, 1.3, .15), o + A @ V(-.32, 1.15, .32), pat)
            freeze = ease(17.45, 17.7, t)
            lean = .05 - .1 * freeze
            nod = .12 * sin(pi * ease(18.2, 19.2, t))
            expr = 'surprised' if t < 19.6 else 'smile'
            if t > 18.6:
                phone = hands[0]
            bank = .05 * sin(t * 9) * ease(20.4, 20.6, t)     # goyang dangdut kaku
        hip = o + up * (1.36 + .03 * sin(t * 4))
    elif 22.35 <= t < 23.45:
        feet, o, _, _ = gait(t, SHIELD, .6, 1.0, face=lambda x: yaw_to(SHIELD.pos(x), V(-.5, 0, 2.6)), idbase=100)
        st = bima_state(t)
        yaw, tray = st['yaw'], st['tray']
        hands[0] = tray + rot(yaw) @ V(-.25, -.05, -.05)
        expr = 'determined'
        lean = -.08
        k = kick(t, [s[0] for s in shots_all() if s[2] == 'nampan'], .07)
        lean -= .1 * k
    elif 23.45 <= t < 25.5:
        if t < 24.9:
            feet, o, yaw, _ = gait(t, TO_TABLE, .9, .62, idbase=120)
            lean = .32
            duck = sin(pi * ease(24.4, 24.9, t))
            hip = o + up * (1.36 - .35 * duck)
            lean += .3 * duck
            expr = 'surprised' if t > 24.5 else 'determined'
        else:
            u = ease(24.9, 25.5, t)
            yaw = lerp_yaw(TO_TABLE.heading(24.85), pi, u)
            A = rot(yaw)
            hip = o + up * (1.2 + .7 * sin(pi * u))
            feet = [(o + A @ V(-.2, .1 + .4 * sin(pi * u), .2), None), (o + A @ V(.2, .4 * sin(pi * u), -.1), None)]
            lean = .2
        A = rot(yaw)
        hands = [o + A @ V(-.5, 1.5, .35), None]
        gun = 'out'
    elif 25.5 <= t < 29.05:
        if t < 28.7:                            # meluncur di atas meja, berlutut miring, menembak ke barat
            yaw = pi
            A = rot(yaw)
            wob = .05 * sin(t * 11)
            hip = o + up * (.62 + wob)
            lean = -.45
            bank = -.25
            feet = [(o + A @ V(-.25, .03, .5), None), (o + A @ V(.25, .25, .75), None)]
            hands[0] = o + A @ V(-.6, .55, -.2)
            gun = 'out'
            expr = 'determined'
            for j in range(4):
                m.air.emit(o + A @ V(.3 * sin(j * 2.1), .1, -.3 - .25 * j) + up * .05, .12, .3, 3, j + t * 5)
        else:
            u = ease(28.7, 29.05, t)
            yaw = lerp_yaw(pi, TO_LIFT.heading(29.1), u)
            A = rot(yaw)
            hip = o + up * (1.0 + .6 * sin(pi * u) + .36 * u)
            feet = [(o + A @ V(-.22, .3 * sin(pi * u), .1), None), (o + A @ V(.22, .2 * sin(pi * u), -.1), None)]
            lean = .2
            gun = 'out'
    elif 29.05 <= t < 32.95:
        if t < 31.3:
            feet, o, yaw, _ = gait(t, TO_LIFT, .95, .6, idbase=200)
            lean = .34
            sw = cos(t * 13)
            hands[0] = o + rot(yaw) @ V(-.55, 1.6, .45 * sw)
            gun = 'out'
        else:
            yaw = -pi / 2
            A = rot(yaw)
            brake = sin(pi * ease(31.2, 31.6, t))
            feet = planted(o, yaw, 220)
            shock = ease(REVEAL, REVEAL + .2, t)
            lean = -.25 * brake - .35 * shock + .25 * ease(32.6, 32.95, t)
            hip = o + up * (1.36 - .25 * brake - .2 * shock) + A @ V(0, 0, -.25 * shock)
            expr = 'determined' if t < REVEAL else 'surprised'
            hands = [o + A @ V(-.7, 1.6 + 1.1 * shock, .4), o + A @ V(.7, 1.6 + 1.1 * shock, .4)]
            gun = 'up' if t > REVEAL else 'out'
            if t < REVEAL:
                hands[1] = None
    elif LOMPAT[0] <= t < LOMPAT[1]:            # lompat mundur ke kolam
        u = (t - LOMPAT[0]) / (LOMPAT[1] - LOMPAT[0])
        yaw = -pi / 2
        A = rot(yaw)
        hip = o + up * (1.2 - .3 * u)
        lean = -1.6 * ease(0, 1, u)
        nod = .4 * u
        feet = [(o + A @ V(-.25, .2 + .6 * u, .3 + .3 * u), None), (o + A @ V(.25, .4 + .7 * u, .45 + .2 * u), None)]
        hands = [o + A @ V(-1.0, 1.9 + .6 * u, .3), o + A @ V(1.0, 1.9 + .6 * u, .3)]
        expr = 'determined'
        cheeks = 1.
    elif LOMPAT[1] <= t < 72.4:                 # di dalam air
        under = True
        u = ease(LOMPAT[1], 40.6, t)
        yaw = lerp_yaw(-pi / 2, .35, u)
        A = rot(yaw)
        sit = u
        bob = .08 * sin(t * 1.3)
        hip = o + up * lerp(1.0, .55, sit) + up * bob
        lean = lerp(-1.4, -.18, ease(LOMPAT[1], 39.8, t))
        nod = -.45 * sit + .1 * sin(t * .7)
        # bersila di dasar
        feet = [(o + A @ V(-.45, .05, .45), None), (o + A @ V(.45, .05, .45), None)] if sit > .6 else \
               [(o + A @ V(-.3, .5 * (1 - sit) + .1, .6), None), (o + A @ V(.3, .7 * (1 - sit) + .1, .5), None)]
        hands = [hip + A @ V(-.55, .3 + .2 * sin(t * 1.7), .35), hip + A @ V(.55, .3 + .2 * sin(t * 1.9 + 1), .35)]
        if 38.47 < t < 40.7:                   # menggenggam flashdisk di saku
            show = sin(pi * ease(38.6, 40.7, t))
            hands[0] = lerp(hands[0], hip + A @ V(-.2, 1.0, .55), show)
            fd = hands[0]
        expr = 'determined'
        if 45.4 < t < 53:
            expr = 'surprised' if t > 51.6 else 'neutral'
        cheeks = 1.
        bubbles = 1. - ease(66.0, 71.0, t) * .85
        if t > 68.6:
            expr = 'squint'
            cheeks = 1.25
            nod -= .2 * ease(70.4, 71.4, t)
    elif 72.4 <= t < 76.0:                      # berenang lalu naik
        under = t < 74.86
        if t < 74.86:
            u = ease(72.4, 74.86, t)
            yaw = yaw_to(V(SEAT[0], 0, SEAT[2]), SURFACE)
            A = rot(yaw)
            hip = o + up * .55
            lean = 1.25 - .9 * u
            kickp = sin(t * 9)
            feet = [(hip + A @ V(-.2, -.9 + .25 * kickp, -1.0), None), (hip + A @ V(.2, -.9 - .25 * kickp, -1.0), None)]
            hands = [hip + A @ V(-.5 - .4 * sin(t * 4.5), 1.1, .9 + .5 * cos(t * 4.5)),
                     hip + A @ V(.5 + .4 * sin(t * 4.5), 1.1, .9 + .5 * cos(t * 4.5))]
            cheeks = 1.3
            expr = 'squint'
            bubbles = .2
        else:
            u = ease(74.86, 76.0, t)
            yaw = pi
            A = rot(yaw)
            hip = o + up * (1.0 + .36 * u)
            lean = .35 * (1 - u)
            feet = [(o + A @ V(-.25, -.4 * (1 - u), .1), None), (o + A @ V(.25, -.6 * (1 - u) + .3 * sin(pi * u), .2), None)]
            hands = [V(-2.75, .95, -7.0) if u < .6 else o + A @ V(-.5, 1.3, .2),
                     V(-2.05, .95, -7.0) if u < .6 else o + A @ V(.5, 1.3, .2)]
            expr = 'smile'
    elif 76.0 <= t < 82.35:
        if t < 77.9:
            feet, o, yaw, _ = gait(t, UP_OUT, .62, 1.0, idbase=700)
            lean = .1
            hands = [o + rot(yaw) @ V(-.5, 1.35, .1), o + rot(yaw) @ V(.5, 1.35, .1)]
            expr = 'smile'
        else:
            yaw = lerp_yaw(UP_OUT.heading(77.85), pi / 2, ease(77.85, 78.2, t))
            A = rot(yaw)
            feet = planted(o, pi / 2, 720)
            drop = sin(pi * ease(78.0, 79.4, t))
            hands[1] = lerp(o + A @ V(.5, 1.35, .15), bos_glass(t) + up * .35, drop)
            hands[0] = o + A @ V(-.5, 1.3, .1)
            lean = .2 * drop + .22 * sin(pi * ease(80.8, 82.2, t))
            nod = .15 * drop
            turn = -.25 * sin(pi * ease(80.8, 82.2, t))
            expr = 'smile'
            if t < JATUH_PELURU - .25:
                bullet_in_hand(m, hands[1])
    elif 82.35 <= t < SELUNCUR[0]:
        feet, o, yaw, _ = gait(t, TO_SLIDE, .95, .6, idbase=760)
        lean = .35
        expr = 'smile'
        hands = [o + rot(yaw) @ V(-.55, 1.6, .4 * cos(t * 13)), o + rot(yaw) @ V(.55, 1.6, -.4 * cos(t * 13))]
        if t > 82.95:
            u = ease(82.95, SELUNCUR[0], t)
            hip = o + up * (1.36 + .5 * sin(pi * u))
    elif SELUNCUR[0] <= t < SELUNCUR[1] + .45:  # di dalam seluncuran: telentang, kaki di depan
        u = slide_u(t)
        p0, p1 = helix(max(0., u - .01)), helix(min(1., u + .01))
        dirv = p1 - p0
        if t > SELUNCUR[1]:
            dirv = LAND - helix(1.)
        yaw = atan2(dirv[0], dirv[2])
        A = rot(yaw)
        hip = o + up * .55
        lean = -1.05
        bank = .35 * (1 if t < SELUNCUR[1] else 0)
        feet = [(hip + A @ V(-.22, -.2, 1.0), None), (hip + A @ V(.22, -.15, 1.05), None)]
        hands = [hip + A @ V(-.7, 1.5, -.1), hip + A @ V(.7, 1.5, -.1)]
        expr = 'smile'
        if t > SELUNCUR[1]:
            land = ease(SELUNCUR[1], SELUNCUR[1] + .45, t)
            hip = lerp(hip, LAND + up * 1.36, land)
            lean = lerp(-1.05, .1, land)
            feet = [(lerp(feet[0][0], LAND + rot(yaw) @ V(-.24, 0, 0), land), None),
                    (lerp(feet[1][0], LAND + rot(yaw) @ V(.24, 0, 0), land), None)]
            o = LAND
        for j in range(6):
            m.ball(o + up * .3 + A @ V(.2 * sin(j * 3 + t * 9), .1 * j, -.3 - .25 * j), .07, 194)
    else:                                       # di jalan: lempar flashdisk ke polisi
        o = LAND
        keluar = LAND - helix(1.)
        yaw = lerp_yaw(atan2(keluar[0], keluar[2]), yaw_to(LAND, COP), ease(SELUNCUR[1] + .45, SELUNCUR[1] + .75, t))
        A = rot(yaw)
        feet = planted(o, yaw_to(LAND, COP), 800)
        throw = ease(LEMPAR[0] - .3, LEMPAR[0], t) - ease(LEMPAR[1], LEMPAR[1] + .5, t)
        hands[1] = o + A @ V(.55, 1.6 + 1.2 * throw, -.4 + .9 * throw)
        hands[0] = o + A @ V(-.6, 1.3, .2)
        lean = .1 * throw
        expr = 'smile'
        if t < LEMPAR[0]:
            fd = hands[1]
    A = rot(yaw)
    if hip is None:
        hip = o + up * 1.36
    # tangan kanan: pistol mengarah ke sasaran, atau nampan
    shoulder = hip + A @ V(.39, .87, .03)
    gun_dir = None
    if gun is not None:
        if target is not None:
            gun_dir = unit(target - shoulder)
        elif gun == 'up':
            gun_dir = unit(V(0, 1, 0) + A @ V(.1, 0, .2))
        else:
            gun_dir = unit(A @ V(.15, .1, 1))
        hands[1] = shoulder + gun_dir * .9 if gun != 'up' else hands[1]
    if tray is not None:
        hands[1] = tray + rot(yaw) @ V(.0, -.06, -.2)
    if hands[1] is None:
        hands[1] = hip + A @ V(.55, .1, .25)
    if hands[0] is None:
        hands[0] = hip + A @ V(-.55, .1, .25)
    head, H = dress_pose(m, real_t, BIMA, o, yaw=yaw, turn=turn, nod=nod, lean=lean, bank=bank, hip_anchor=hip,
                         hands=hands, feet=feet, expression=expr, id='bima')
    if gun_dir is not None:
        muz = pistol(m, hands[1], face_R(gun_dir), t, times)
        if cur is not None:
            tracer(m, muz, cur[3], t, cur[0])
    elif gun == 'up':
        pistol(m, hands[1], face_R(V(0, 1, 0)) @ tilt(pi), t, [])
    if tray is not None and t < LOMPAT[0]:
        draw_tray(m, tray, rot(yaw), t)
    if fd is not None:
        flashdisk(m, fd + V(0, .02, 0))
    if phone is not None:
        draw_phone(m, phone, rot(yaw), t)
    if cheeks > 0:
        for d in (-1, 1):
            m.ball(head + H @ V(.27 * d, -.15, .36), (.13 * cheeks, .12 * cheeks, .1 * cheeks), 251, R=H)
    if under:
        bubbles_from(m, head + H @ V(0, -.2, .5), t, bubbles)
    if t >= 74.86:
        drip(m, head, t, 74.86)
    if not under and o[1] > -.5 and (t < LOMPAT[0] or t > 76):
        shadow(m, o, y=o[1] + .012 if o[1] > .5 else .012)
    if LOMPAT[1] - .05 < t < LOMPAT[1] + 1.2:
        ring_splash(m, V(-.9, 0, -16.0), t - LOMPAT[1], 1.6)
    if 74.86 < t < 76.2:
        ring_splash(m, SURFACE, t - 74.86, .8)
    return head, H


def bubbles_from(m, mouth, t, k):
    if k <= 0:
        return
    n = int(10 * k) + 1
    for j in range(n):
        ph = (t * .55 + j / n) % 1.
        p = mouth + V(.12 * sin(j * 2.3 + t * 2), ph * (WY - mouth[1]), .12 * cos(j * 1.7 + t * 1.5))
        if p[1] < WY - .03:
            m.ball(p, .05 + .05 * ((j * 7) % 3) / 2, 194)


def drip(m, head, t, t0):
    for j in range(6):
        ph = (t * 1.4 + j / 6) % 1.
        m.ball(head + V(.3 * sin(j * 2), -.3 - 1.2 * ph, .3 * cos(j * 2)), .035, 194)


def draw_tray(m, c, R, t):
    m.shape(c, [.001, .42, .45, .45], [0, .01, .04, .05], 157, R=R)
    if t < DOR + .05:                       # gelas cocktail di nampan
        g = c + R @ V(.1, .02, .05)
        m.shape(g, [.08, .03, .03, .16, .17], [0, .02, .16, .3, .31], 192)
        m.shape(g + up * .2, [.001, .13], [0, .08], 230)
    else:                                   # penyok bekas peluru
        for j in range(min(5, int((t - DOR) * 4) + 1)):
            m.ball(c + R @ V(-.2 + .1 * j, .05, -.1 + .08 * (j % 2)), (.05, .01, .05), 156, R=R)


def draw_phone(m, p, R, t):
    m.box(p + R @ V(0, .1, .05), (.12, .22, .02), 166, R=R)
    on = 0.5 + .5 * sin(t * 20)
    m.box(p + R @ V(0, .1, .065), (.1, .18, .005), 215 if on > .3 else 166, R=R)


def flashdisk(m, p):
    m.box(p, (.06, .14, .03), 161)
    m.box(p + up * .09, (.04, .05, .02), 157)


def bullet_in_hand(m, p):
    m.rod(p + V(0, -.04, 0), p + V(0, .06, 0), .03, 165, n=8)
    m.ball(p + V(0, .06, 0), .03, 158)


# ------------------------------------------------------------------ Bos
BOSP = V(.8, 0, 3.0)
BOS_LIFT = Route([(22.2, .8, 3.0), (23.4, -2.4, 1.2), (24.8, -6.0, -2.0), (25.8, -8.3, -3.9), (26.4, -9.2, -4.5)])
BOS_OUT = Route([(32.55, -9.2, -4.5), (33.3, -7.6, -4.9), (34.4, -6.6, -6.6), (35.6, -6.2, -8.6), (36.4, -6.1, -9.4)])
BOS_EDGE = Route([(74.6, -6.1, -9.4), (75.3, -5.2, -10.0), (75.9, -4.25, -10.6)])
BOS_STAND = V(-6.1, 0, -9.4)
BOS_LEAN = V(-4.25, 0, -10.6)


def bos_pos(t):
    if t < 22.2:
        return BOSP
    if t < 26.4:
        return BOS_LIFT.pos(t)
    if t < 32.55:
        return V(-9.2, 0, -4.5)
    if t < 36.4:
        return BOS_OUT.pos(t)
    if t < 74.6:
        return BOS_STAND
    if t < 75.9:
        return BOS_EDGE.pos(t)
    return BOS_LEAN


def bos_pocket(t):
    o = BOSP
    A = rot(pi / 2)
    return o + up * 1.36 + A @ V(-.36, .45, .2)


def bos_glass(t):
    o = bos_pos(t)
    A = rot(pi / 2)
    if t < 22.2:
        return o + up * 1.36 + A @ V(-.6, .55 + .15 * sin(pi * ease(11.5, 12.3, t)), .35)
    return o + up * 1.36 + A @ V(-.62, .45, .5) + A @ V(0, -.25, .3) * lean_bos(t)


def lean_bos(t):
    return ease(75.6, 76.3, t) * (1 - ease(82.3, 82.9, t))


def bos(m, t, real_t):
    o = bos_pos(t)
    rifle_times = [s[0] for s in shots_by('Bos')]
    target, cur = aim_of('Bos', t, None)
    expr = 'smile'
    feet = None
    hip = None
    lean = nod = bank = turn = 0.
    yaw = pi / 2
    hands = [None, None]
    has_rifle = t > 26.4
    glass = None
    cig = True
    mouth = 0.
    if t < 22.2:
        laugh = abs(sin(t * 7)) * (ease(10.9, 11.3, t) - ease(17.4, 17.7, t))
        yaw = pi / 2 + .25 * sin(t * .8)
        if t > 17.5:
            yaw = lerp_yaw(yaw, yaw_to(o, bima_pos(t)), ease(19.6, 20.6, t))
        A = rot(yaw)
        feet = planted(o, pi / 2, 1500)
        lean = -.12 * laugh
        nod = -.15 * laugh
        expr = 'smile' if t < 19.8 else 'surprised' if t < 20.8 else 'determined'
        point = ease(20.75, 21.0, t)
        hands[1] = lerp(o + A @ V(.6, 1.65 + .3 * laugh, .4), o + up * 2.2 + unit(bima_pos(t) - o) * 1.0, point)
        hands[0] = bos_glass(t)
        glass = hands[0]
        if t > DOR:
            duck = sin(pi * ease(DOR, 22.2, t))
            hip = o + up * (1.36 - .4 * duck)
            lean = .3 * duck
            expr = 'surprised'
    elif t < 26.4:
        feet, o, yaw, _ = gait(t, BOS_LIFT, .9, .62, idbase=1520)
        lean = .32
        expr = 'determined'
        hands = [o + rot(yaw) @ V(-.55, 1.6, .4 * cos(t * 12)), o + rot(yaw) @ V(.55, 1.6, -.4 * cos(t * 12))]
    elif t < 32.55:
        yaw = pi / 2
        feet = planted(o, yaw, 1560)
        expr = 'determined'
    elif t < 36.4:
        feet, o, _, _ = gait(t, BOS_OUT, .7, 1.0, face=lambda x: yaw_to(BOS_OUT.pos(x), bima_pos(x)), idbase=1580)
        yaw = yaw_to(o, bima_pos(t))
        expr = 'smile'
    elif t < 74.6:
        yaw = yaw_to(o, V(-.6, 0, -16.0)) if t < 42.8 else yaw_to(o, V(-.2, 0, -15.5))
        feet = planted(o, yaw_to(BOS_STAND, V(-.6, 0, -16.0)), 1620)
        laugh = abs(sin(t * 8)) * (ease(39.0, 39.3, t) - ease(41.0, 41.2, t))
        lean = -.25 * laugh + .1
        nod = -.3 * laugh
        bank = .1 * laugh * sin(t * 3)
        expr = 'smile' if t < 72.4 else 'surprised'
        if 41.1 < t < 42.9:                    # berteriak sambil menunjuk air
            expr = 'determined'
            mouth = 1.
            hands[0] = o + up * 1.36 + rot(yaw) @ V(-.5, .7, .8) + up * .3 * sin(t * 10)
        if 72.4 < t < 74.6:
            expr = 'surprised'
    else:
        if t < 75.9:
            feet, o, yaw, _ = gait(t, BOS_EDGE, .6, 1.0, idbase=1700)
            yaw = lerp_yaw(yaw, pi / 2, ease(75.3, 75.9, t))
        else:
            yaw = pi / 2
            feet = planted(o, pi / 2, 1740)
        lean = .55 * lean_bos(t)
        nod = .35 * lean_bos(t)
        expr = 'surprised' if t < 76 else 'neutral'
        if t > NOLEH[0]:
            turn = -2.1 * ease(NOLEH[0], NOLEH[1], t) + .7 * ease(82.6, 83.2, t)
            expr = 'surprised'
            mouth = ease(81.8, 82.0, t)
        cig = t < CERUTU_JATUH
        glass = bos_glass(t)
        hands[0] = glass
    A = rot(yaw)
    if hip is None:
        hip = o + up * 1.36
    k = kick(t, rifle_times, .07)
    lean -= .15 * k
    hip = hip + A @ V(0, 0, -.1 * k)
    shoulder = hip + A @ V(.39, .87, .03)
    gun_dir = None
    if has_rifle:
        if target is not None:
            gun_dir = unit(target - shoulder)
        elif 32.55 < t < 38.0:
            gun_dir = unit(bima_pos(t) + up * 2.0 - shoulder)
        elif 38.6 < t < 74.6:
            gun_dir = unit(V(-.3, WY, -15.5) - shoulder)
        elif t >= 74.6:
            gun_dir = unit(A @ V(.4, -1.0, .6))
        else:
            gun_dir = unit(A @ V(.1, -.5, 1))
        hands[1] = shoulder + gun_dir * .55
    if hands[1] is None:
        hands[1] = hip + A @ V(.55, .1, .25)
    if hands[0] is None and has_rifle:
        hands[0] = hands[1] + gun_dir * .75 + A @ V(-.1, -.05, 0)
    if hands[0] is None:
        hands[0] = hip + A @ V(-.55, .1, .25)
    head, H = dress_pose(m, real_t, BOS, o, yaw=yaw, turn=turn, nod=nod, lean=lean, bank=bank, hip_anchor=hip,
                         hands=hands, feet=feet, expression=expr, id='bos')
    if has_rifle and gun_dir is not None:
        clicks = CLICKS if t > 72 else ()
        fire = [x for x in rifle_times]
        muz, _ = rifle(m, hands[1], face_R(gun_dir), t, fire, empty=clicks)
        if cur is not None:
            tracer(m, muz, cur[3], t, cur[0])
    elif t < 21.0:                              # cerutu di tangan kanan saat pesta
        pass
    # cerutu di mulut, ujung menyala
    if cig:
        a = head + H @ V(.12, -.2, .48)
        b = head + H @ V(.24, -.26, .78)
        m.rod(a, b, .045, 155, n=8)
        m.ball(b, .05, 206)
        if int(t * 3) % 2 == 0:
            m.air.emit(b + up * .2, .12, .2, 3, int(t * 3))
    elif t < CERUTU_JATUH + 1.2:
        e = t - CERUTU_JATUH
        p = head + H @ V(.18, -.23, .62) + V(.2 * e, -4.9 * e * e, 0)
        if p[1] > WY:
            m.rod(p, p + V(.25, -.08, .1), .045, 155, n=8)
            m.ball(p + V(.25, -.08, .1), .05, 206)
        elif e < 1.1:
            ring_splash(m, V(p[0], 0, p[2]), e - .45, .35)
    if mouth > 0:
        mouth_o(m, head, H, mouth)
    if glass is not None:
        g = glass
        m.shape(g, [.07, .08, .1, .11, .115], [0, .02, .2, .32, .33], 192)
        m.shape(g + up * .03, [.001, .09, .095], [0, .14, .18], 199)
        if t > JATUH_PELURU:
            bt = min(1., (t - JATUH_PELURU) / .2)
            bullet_in_hand(m, g + up * (.4 - .3 * bt))
            if bt < 1:
                pass
        elif t > JATUH_PELURU - .25 and t > 77:
            e = t - (JATUH_PELURU - .25)
            bullet_in_hand(m, g + up * (.75 - 1.4 * e))
    for j in range(2):                          # cincin besar
        pass
    m.ball(hands[1] + rot(yaw) @ V(.05, .04, .05), .06, 158)
    shadow(m, o)
    return head, H


# ------------------------------------------------------------------ anak buah
def goon_spec(i):
    return PENGAWAL[i % 2]


GOON_FIGHT = {}


def _goon_routes(i):
    p0, f, q = PARTY_SPOT[i], FIGHT_SPOT[i], POOL_SPOT[i]
    r = _rng(300 + i)
    fight = Route([(DOR, p0[0], p0[2]), (23.5, f[0], f[2]), (25.5, f[0] + r.uniform(-1, 1), f[2] + r.uniform(-1, 1)),
                   (28.7, f[0] + r.uniform(-.5, 1.5), f[2] - 2.5)])
    mid = V(lerp(f[0], q[0], .5) + r.uniform(-1, 1), 0, lerp(f[2] - 2.5, q[2], .5))
    chase = Route([(28.7, f[0] + 0, f[2] - 2.5), (31.0, f[0] - .5, f[2] - 4.0), (34.0, mid[0], mid[2]),
                   (37.4, q[0], q[2])])
    return fight, chase


ROUTES = [_goon_routes(i) for i in range(GOONS)]


def goon_pos(i, t):
    fight, chase = ROUTES[i]
    if t < DOR:
        return PARTY_SPOT[i]
    if t < 28.7:
        return fight.pos(t)
    if t < 37.4:
        return chase.pos(t)
    return POOL_SPOT[i]


def goon_pos_safe(who, t):
    if who == 'Bos':
        return bos_pos(t)
    if who == 'Bima':
        return bima_pos(t)
    return goon_pos(int(who[1:]), t)


def goon(m, t, real_t, i):
    who = f'G{i}'
    spec = goon_spec(i)
    shots = shots_by(who)
    times = [s[0] for s in shots]
    o = goon_pos(i, t)
    target, cur = aim_of(who, t, None)
    fight, chase = ROUTES[i]
    expr = 'determined'
    hip = None
    lean = .05
    nod = bank = turn = 0.
    hands = [None, None]
    feet = None
    yaw = 0.
    gun = t > 21.0
    reload_ = 0.
    if t < DOR:
        yaw = yaw_to(PARTY_SPOT[i], BOSP) + pi + .6 * sin(t * .5 + i * 1.3)
        if t > 20.4:
            yaw = lerp_yaw(yaw, yaw_to(o, bima_pos(t)), ease(20.4, 20.9, t))
        feet = planted(o, yaw_to(PARTY_SPOT[i], BOSP) + pi, 5000 + 10 * i)
        hip = o + up * (1.36 + .02 * sin(t * 3 + i))
        A = rot(yaw)
        nod = .05 * sin(t * .9 + i)
        hands[0] = o + A @ V(-.5, 1.25, .15)
        if t < 21.0:
            hands[1] = o + A @ V(.5, 1.25, .2)
            expr = 'neutral' if t < 20.4 else 'surprised'
    elif t < 28.7:
        feet, o, yaw, _ = gait(t, fight, .6, .8, face=lambda x: yaw_to(fight.pos(x), bima_pos(x)), idbase=2000 + 100 * i)
        lean = .12 + .1 * sin(t * 5 + i)
        bank = .12 * sin(t * 3.1 + i)
    elif t < 37.4:
        feet, o, yaw, _ = gait(t, chase, .9, .62, idbase=2040 + 100 * i)
        lean = .3
        if t > 36.6:
            yaw = lerp_yaw(yaw, yaw_to(o, bima_pos(t)), ease(36.6, 37.3, t))
    else:
        aimp = V(SEAT[0], WY, SEAT[2])
        yaw = yaw_to(o, aimp)
        if 38.0 > t:
            yaw = yaw_to(o, bima_pos(t))
        feet = planted(o, yaw_to(POOL_SPOT[i], aimp), 2080 + 100 * i)
        lean = .18 + .05 * sin(t * 2 + i)
        expr = 'determined'
        if 39.1 < t < 41.0:
            expr = 'smile'
            lean = -.1 * abs(sin(t * 8 + i))
        if t > 72.4:
            expr = 'surprised'
        if 74.6 < t < 77.4:
            reload_ = sin(pi * ease(74.6 + .12 * i, 77.2, t))
        if t > 77.4:
            yaw += .7 * sin(t * 1.3 + i * 2)
            turn = .6 * sin(t * 2.1 + i)
        if t > 83.4:                             # mengejar ke pagar barat, melihat ke bawah
            yaw = lerp_yaw(yaw, yaw_to(o, V(-14, 0, o[2])), ease(83.4, 84.0, t))
            expr = 'surprised'
    A = rot(yaw)
    if hip is None:
        hip = o + up * 1.36
    k = kick(t, times)
    nod -= .2 * k
    lean -= .18 * k
    shoulder = hip + A @ V(.39, .87, .03)
    gun_dir = None
    if gun:
        if target is not None:
            gun_dir = unit(target - shoulder)
        elif t < 37.4:
            gun_dir = unit(bima_pos(t) + up * 1.8 - shoulder)
        else:
            gun_dir = unit(V(SEAT[0], WY, SEAT[2]) - shoulder)
        if reload_ > 0:
            gun_dir = unit(lerp(gun_dir, A @ V(.2, .4, .8), reload_))
        hands[1] = shoulder + gun_dir * (.95 - .35 * reload_)
        hands[0] = hands[1] + A @ V(-.25, -.1, -.1) if reload_ < .2 else hands[1] + A @ V(-.1, -.35 + .2 * sin(t * 12), 0)
    if hands[0] is None:
        hands[0] = hip + A @ V(-.55, .1, .25)
    if hands[1] is None:
        hands[1] = hip + A @ V(.55, .1, .25)
    head, H = dress_pose(m, real_t, spec, o, yaw=yaw, turn=turn, nod=nod, lean=lean, bank=bank, hip_anchor=hip,
                         hands=hands, feet=feet, expression=expr, id=f'goon{i}')
    if gun_dir is not None:
        muz = pistol(m, hands[1], face_R(gun_dir), t, times, empty=CLICKS if t > 72 else ())
        if cur is not None and cur[2] != 'air':
            tracer(m, muz, cur[3], t, cur[0])
        elif cur is not None:
            tracer(m, muz, cur[3], t, cur[0], .05)
        if reload_ > .3:                         # magasin baru di tangan kiri
            m.box(hands[0] + up * .05, (.07, .22, .1), 156)
    sunglasses(m, head, H)
    shadow(m, o)
    return head, H


# ------------------------------------------------------------------ figuran
DANCE = [V(-5.4, 0, 8.4), V(-3.2, 0, 8.0), V(-1.6, 0, 9.4), V(-6.8, 0, 9.8)]
HIDE = [V(-9.2, 0, 3.2), V(-9.2, 0, 4.4), V(-9.2, 0, 5.6), V(-9.2, 0, 6.8)]
COP = V(-24.6, STREET, -12.6)


def guest(m, t, real_t, i):
    spec = TAMU[i % 2]
    p, h = DANCE[i], HIDE[i]
    run = ease(DOR + .1 + .15 * i, DOR + 1.6 + .15 * i, t)
    o = lerp(p, h, run)
    beat = t * 4.2 + i
    if run <= 0:
        yaw = yaw_to(p, V(-4.5, 0, 11.4)) + .5 * sin(t * 1.1 + i)
        if 20.4 < t:
            yaw = lerp_yaw(yaw, yaw_to(o, bima_pos(t)), ease(20.4, 20.8, t))
        A = rot(yaw)
        bob = .08 * abs(sin(beat * pi / 2))
        hip = o + up * (1.3 + bob)
        hands = [hip + A @ V(-.6, .9 + .6 * abs(sin(beat)), .3), hip + A @ V(.6, .9 + .6 * abs(cos(beat)), .3)]
        feet = [(o + A @ V(-.24, .12 * max(0, sin(beat * pi / 2)), 0), None), (o + A @ V(.24, .12 * max(0, -sin(beat * pi / 2)), 0), None)]
        bank = .12 * sin(beat * pi / 2)
        expr = 'smile' if t < 20.4 else 'surprised'
        lean = .05
        if t > 17.5 and t < 20.4:              # musik berhenti: diam menoleh
            hands = [hip + A @ V(-.5, .2, .25), hip + A @ V(.5, .2, .25)]
            bank = 0.
            feet = [(o + A @ V(-.24, 0, 0), None), (o + A @ V(.24, 0, 0), None)]
            expr = 'surprised'
    else:
        yaw = yaw_to(p, h) if run < 1 else pi / 2
        A = rot(yaw)
        crouch = ease(.8, 1., run)
        hip = o + up * (1.3 - .55 * crouch + .1 * abs(sin(t * 12)) * (1 - crouch))
        lean = .3 + .2 * crouch
        hands = [hip + A @ V(-.45, 1.3, .35), hip + A @ V(.45, 1.3, .35)]
        phase = t * 9
        feet = [(o + A @ V(-.24, .25 * max(0, sin(phase)) * (1 - crouch), .2 * sin(phase) * (1 - crouch)), None),
                (o + A @ V(.24, .25 * max(0, -sin(phase)) * (1 - crouch), -.2 * sin(phase) * (1 - crouch)), None)]
        bank = 0.
        expr = 'surprised'
    dress_pose(m, real_t, spec, o, yaw=yaw, lean=lean, bank=bank, hip_anchor=hip, hands=hands, feet=feet,
               expression=expr, id=f'tamu{i}', variant=i)
    shadow(m, o)


def dj(m, t, real_t):
    o = V(-4.5, 0, 12.3)
    yaw = pi
    A = rot(yaw)
    playing = t < 17.45 or t > 90
    beat = t * 4.2
    hip = o + up * (1.36 + (.06 * abs(sin(beat * pi / 2)) if playing else 0))
    if playing:
        hands = [hip + A @ V(-.85, .3, .5 + .1 * sin(beat)), hip + A @ V(.85, .55 + .5 * abs(sin(beat * .5)), .5)]
        expr = 'smile'
        nod = .15 * sin(beat * pi / 2)
    else:
        duck = ease(DOR, DOR + .5, t)
        hip = hip - up * .7 * duck
        hands = [hip + A @ V(-.5, 1.1, .3), hip + A @ V(.5, 1.1, .3)]
        expr = 'surprised'
        nod = 0.
    dress_pose(m, real_t, DJ, o, yaw=yaw, nod=nod, hip_anchor=hip, hands=hands,
               feet=planted(o, yaw, 3000), expression=expr, id='dj')


def bartender(m, t, real_t):
    o = V(-11.4, 0, 5.0 + .8 * sin(t * .6))
    yaw = pi / 2
    A = rot(yaw)
    shake = t < DOR
    hip = o + up * (1.36 - .7 * ease(DOR, DOR + .4, t))
    if shake:
        s = sin(t * 18)
        hands = [hip + A @ V(-.3, 1.0 + .15 * s, .45), hip + A @ V(.3, 1.0 + .15 * s, .45)]
        m.shape(hip + A @ V(0, 1.05 + .15 * s, .45), [.08, .1, .09, .04], [0, .2, .3, .38], 157)
    else:
        hands = [hip + A @ V(-.4, 1.4, .2), hip + A @ V(.4, 1.4, .2)]
    dress_pose(m, real_t, BARTENDER, o, yaw=yaw, hip_anchor=hip, hands=hands,
               feet=[(o + A @ V(-.24, 0, 0), None), (o + A @ V(.24, 0, 0), None)],
               expression='smile' if shake else 'surprised', id='bartender')


def cop(m, t, real_t):
    o = COP
    yaw = yaw_to(o, LAND)
    A = rot(yaw)
    catch = ease(LEMPAR[1] - .15, LEMPAR[1], t)
    hip = o + up * 1.36
    hands = [hip + A @ V(-.35, .25 + 1.0 * catch, .3 + .3 * catch), hip + A @ V(.35, .25 + 1.0 * catch, .3 + .3 * catch)]
    dress_pose(m, real_t, POLISI, o, yaw=yaw, hip_anchor=hip, hands=hands,
               feet=planted(o, yaw, 3100, y=0), expression='surprised' if t < LEMPAR[1] else 'smile', id='polisi')
    if LEMPAR[0] < t < LEMPAR[1]:               # flashdisk melayang
        u = (t - LEMPAR[0]) / (LEMPAR[1] - LEMPAR[0])
        a = LAND + up * 2.6
        b = hip + A @ V(0, 1.3, .55)
        flashdisk(m, lerp(a, b, u) + up * 1.4 * sin(pi * u))
    elif t >= LEMPAR[1]:
        flashdisk(m, hip + A @ V(0, 1.3, .55))
    shadow(m, o, y=STREET + .012)


# ------------------------------------------------------------------ sains (studio)
def balance(m, t):
    """Timbangan: kubus AIR turun berat, kubus UDARA naik. Lengan miring sampai 'delapan ratus kali'."""
    b = STUDIO + V(0, 0, -4)
    piv = b + up * 6.4
    tiltb = .42 * ease(53.1, 54.0, t) + .03 * sin(t * 5) * exp(-(t - 54) * 1.5) * (t > 54)
    R = roll(tiltb)
    m.box(piv, (6.6, .3, .4), 158, R=R)
    m.ball(piv, .35, 158)
    for s, k, name in ((-1, 175, 'AIR'), (1, 176, 'UDARA')):
        end = piv + R @ V(3.1 * s, 0, 0)
        pan = end - up * 2.6
        for d in (-1, 1):
            m.rod(end, pan + V(.9 * d, 0, 0), .03, 157, n=5)
        m.shape(pan, [1.2, 1.2, 1.0], [0, .08, .16], 157)
        m.box(pan + up * .95, (1.6, 1.6, 1.6), k)
        label(m, name, pan + V(0, .95, .84), 1.45 if s > 0 else 1.1, .5, 171 if s < 0 else 172, eye3, 0.)
    pop = ease(54.5, 54.8, t)
    if pop > 0:
        label(m, '×800', piv + V(0, 1.7, 0), 3.0 * pop, 1.1 * pop, 161, eye3, 0.)
    label(m, '1 m³ air = 1000 kg', b + V(0, 11.0, 0), 6.4, .75, 183, eye3, 0.)
    label(m, '1 m³ udara = 1,2 kg', b + V(0, 9.9, 0), 6.4, .75, 172, eye3, 0.)


def car_crash(m, t):
    k = STUDIO + V(40, 0, 0)
    mat = k + V(0, 0, -4)
    hit = 58.04
    if t < hit:
        z = k[2] + 14 - (14 - (-2.6)) * ease(56.2, hit, t) ** 1.6 * 1.0
        squash = 0.
        bump = 0.
    else:
        e = t - hit
        z = k[2] - 2.6 + .9 * (1 - exp(-e * 10)) * exp(-e * 2.5) - .4 * (1 - exp(-e * 6))
        squash = exp(-e * 2.4) * sin(e * 12) * .5 + .4 * exp(-e * 1.2)
        bump = 1.
    c = V(k[0], 0, z)
    m.box(c + up * .6, (1.6, .6, 2.6), 161)
    m.box(c + V(0, 1.05, .2), (1.3, .5, 1.3), 192)
    for sx in (-1, 1):
        for sz in (-.85, .85):
            m.ball(c + V(.85 * sx, .35, sz), (.12, .35, .35), 160)
    m.ball(c + V(0, .7, -1.32), (.5, .14, .05), 212)
    # kasur raksasa melesak di bagian tengah
    d = .9 * squash
    m.box(mat + V(0, 2.4, -1.2 - .0), (7, 4.8, 2.4 - d), 171)
    for j in range(5):
        m.box(mat + V(-2.8 + 1.4 * j, 2.4, -.02 - d * .5), (.12, 4.6, .03), 197)
    m.box(mat + V(0, 2.4, .02 - d), (2.2, 2.2, .1), 171)
    label(m, 'KASUR = AIR', mat + V(0, 5.4, 0), 4.2, .8, 172, eye3, 0.)
    if bump and t - hit < .6:
        for j in range(10):
            a = j * 2 * pi / 10
            e = t - hit
            m.rod(c + V(0, .9, -1.4), c + V(1.4 * cos(a), .9 + 1.4 * sin(a), -1.4) * 1 + V(0, 0, 0) * e, .03, 195)


# ------------------------------------------------------------------ semua
def everything(m, tc, real_t, shot):
    if shot.startswith('lab'):
        balance(m, tc)
        car_crash(m, tc)
        return
    bima(m, tc, real_t)
    bos(m, tc, real_t)
    for i in range(GOONS):
        goon(m, tc, real_t, i)
    if 10.5 < tc < 37.5:
        for i in range(4):
            guest(m, tc, real_t, i)
        dj(m, tc, real_t)
        bartender(m, tc, real_t)
    if tc > 80:
        cop(m, tc, real_t)
    plates(m, tc)
    cake_live(m, tc)
    lift_doors(m, tc)
    sign(m, tc)
    underwater_bullets(m, tc)
    surface_splashes(m, tc)
    sparks(m, tc)
