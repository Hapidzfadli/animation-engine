"""Agen Kas Bon ep 1: tokoh, gerak, tali, peluru, kartu pilihan. Semua fungsi murni terhadap detik narasi."""
from math import pi, sin, cos, atan2, exp

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec
from engine.core import V, rot, roll, tilt, up, ease, lerp, unit, eye3

import parkir as P
from parkir import (gerobak, BUKU, TIANG, GATE_Z, BAKSO, WARUNG, LAB, DEREK, KROM, KREM, HITAM, MERAH, KABEL, KERTAS, TULIS, KAYU,
                    label, fit, rbox, rope, mobil, buku, palang)
from busana import dress_pose

# ------------------------------------------------------------------ tokoh
KAS = CharacterSpec("Kas", "swept", "#fffdf9", "#fbfaf6", "#14182c", hair="#1a1423", cheek="#ffb1ad",
                    expression="determined")
BOS = CharacterSpec("Bos", "swept", "#fffaf2", "#ffbd33", "#1a1420", hair="#120d19", cheek="#ffb2aa", expression="smile")
ANAK = tuple(CharacterSpec(f"Pengawal{c}", "plain" if i % 2 == 0 else "swept", "#fffdf9", "#15151c", "#101016",
                           hair=h, cheek="#ffb1ad", expression="determined")
             for i, (c, h) in enumerate((("A", "#141018"), ("B", "#2a1a14"), ("C", "#141018"))))
MANG = CharacterSpec("Mang", "plain", "#fffaf4", "#ff6a10", "#22304a", hair="#141018", cheek="#ffb0a8", expression="smile")
BUEM = CharacterSpec("BuEm", "curl", "#fffefa", "#f04c8c", "#f04c8c", hair="#2b1830", cheek="#ffb4b0", expression="determined")
KYU = CharacterSpec("MangKyu", "knit", "#fffaf4", "#239e8c", "#239e8c", hat="#ffcf2a", cheek="#ffb0a8", expression="surprised")
MEMPELAI = CharacterSpec("Mempelai", "swept", "#fffdf9", "#15151c", "#101016", hair="#141018", cheek="#ffb1ad", expression="smile")
PENGANTIN = CharacterSpec("Pengantin", "curl", "#fffefa", "#fbf8ff", "#fbf8ff", hair="#2b1830", cheek="#ff9fae", expression="smile")
CAST = (KAS, BOS, *ANAK, MANG, BUEM, KYU, MEMPELAI, PENGANTIN)

# ------------------------------------------------------------------ jadwal (detik narasi)
REM = 11.95                    # mobil berhenti mendadak
IKAT1, IKAT2 = 17.35, 18.75    # kait di mobil, simpul di tiang
BEKU = (21.88, 30.5)
KREK = 31.46
SUSUN = (34.5, 38.9)
BUKA = 40.2
GAS = 41.4
COPOT = 56.82
TABRAK = 57.25
TANGKAP = 59.16
LEDAK = [1.0, 1.75, 2.6, 5.5, 6.5, 7.6, 16.5, 16.85, 17.7, 17.95, 18.2, 18.5, 19.3, 20.1, 21.0, 21.4]


def yaw_to(a, b):
    d = np.asarray(b) - np.asarray(a)
    return atan2(d[0], d[2])


def lerp_yaw(a, b, u):
    return a + ((b - a + pi) % (2 * pi) - pi) * u


def bump(t, a, b):
    """0-1-0 halus di antara a dan b."""
    return sin(pi * min(1., max(0., (t - a) / (b - a))))


def world_t(t):
    """Jam dunia: berhenti selama pembekuan."""
    return min(t, BEKU[0]) if t < BEKU[1] else t


_CAR = PchipInterpolator([-1, 0, 3, 6, 9, 10.6, 11.5, REM, 12.4], [-95, -87, -61, -36, -13, -2.6, .55, .9, 0])


def car_z(t):
    if t < 12.4:
        return float(_CAR(t))
    if t < GAS:
        return 0.
    if t < COPOT:
        pull = .55 * ease(GAS, GAS + .5, t)
        rev = .5 + .5 * ease(54.6, 56.2, t)
        return pull + .05 * rev * sin(t * 47) * ease(GAS + .2, GAS + .7, t) + .25 * ease(55.2, 56.6, t)
    u = min(1., (t - COPOT) / (TABRAK - COPOT))
    return .8 + 1.25 * u * u - .3 * bump(t, TABRAK, TABRAK + .5)


def car_o(t):
    return V(-.55 * ease(COPOT, TABRAK, t), 0, car_z(t))


def car_yaw(t):
    if t < 11:
        return .03 * sin(t * 1.9)
    return -.13 * ease(COPOT, TABRAK, t)


def car_pitch(t):
    if t < 14:
        return .07 * bump(t, 11.2, 12.5) - .03 * bump(t, 12.4, 13.0)
    if t < COPOT:
        return -.05 * ease(GAS, GAS + .3, t) + .008 * sin(t * 53) * ease(GAS, GAS + .4, t)
    return .1 * bump(t, TABRAK - .05, TABRAK + .45)


def tail(t):
    """Titik kait di belakang mobil."""
    return car_o(t) + rot(car_yaw(t)) @ V(0, .95, -4.15)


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


def planted(o, yaw, pid, wide=.24):
    A = rot(yaw)
    return [(o + A @ V(-wide, 0, .04), pid, A), (o + A @ V(wide, 0, -.04), pid + 1, A)]


# ------------------------------------------------------------------ benda kecil
def pistol(m, hand, R, t, times):
    dt = min((t - a for a in times if t >= a), default=2.)
    R = R @ tilt(-.35 * max(0., 1 - dt / .2))

    def at(x, y, z):
        return hand + R @ V(x, y, z)
    rbox(m, at(0, -.02, 0), (.1, .3, .13), 156, R=R @ tilt(-.2), r=.03)
    rbox(m, at(0, .15, .17), (.14, .17, .58), 156, R=R, r=.04)
    muzzle = at(0, .15, .47)
    if 0 <= dt < .1:
        k = 1.3 - .8 * dt / .1
        m.uniforms.update(flash=k * .035, burst=muzzle)
        for j in range(8):
            u = j * pi / 4
            m.rod(muzzle, muzzle + R @ V(.34 * cos(u), .34 * sin(u), .4) * k, .035, 195, n=6)
        m.ball(muzzle + R @ V(0, 0, .28 * k), V(.18, .18, .5) * k, 178, R=R)
    if dt < .6:
        m.air.emit(muzzle + up * .4 * dt, .1 + .5 * dt, .4 * (1 - dt / .6), 3, 5)
    return muzzle


def flash(m, p, R=eye3, s=1.):
    """Flashdisk merah besar supaya terbaca."""
    rbox(m, p, V(.2, .36, .1) * s, MERAH, R=R, r=.04 * s)
    m.box(p + R @ V(0, .25, 0) * s, V(.13, .16, .06) * s, KROM, R=R)
    m.box(p + R @ V(0, .02, .055) * s, V(.13, .1, .01) * s, KREM, R=R)


def cerutu(m, head, H, t):
    a = head + H @ V(.1, -.2, .47)
    b = a + H @ V(.1, -.02, .34)
    m.rod(a, b, .045, 164, n=9)
    m.ball(b, .048, 178)
    for j in range(5):
        u = (t * .7 + j / 5) % 1
        m.air.emit(b + V(.08 * sin(j + t * 2), .75 * u, -.15 * u), .05 + .14 * u, .35 * (1 - u), 3, j * 7)


def struk(m, p0, d, side, t, n=26, width=.42, amp=.16, length=3.4):
    """Struk utang panjang berkibar: p0 pangkal, d arah juntai."""
    rows = []
    for i in range(n + 1):
        u = i / n
        c = p0 + d * length * u + up * (amp * u ** .7 * sin(u * 11 - t * 13)) + side * (.12 * u * sin(u * 7 - t * 9))
        rows.append([c - side * width / 2, c + side * width / 2])
    g = np.array(rows)
    m.add(g, KERTAS, 0., closed=False)
    m.add(g[:, ::-1] - up * .006, KERTAS, 0., closed=False)
    for i in range(1, n, 1):
        a, b = g[i]
        for q in (.02, -.02):
            e = up * q
            m.rod(lerp(a, b, .15) + e, lerp(a, b, .5 + .3 * abs(sin(i * 2.3))) + e, .013, 183, n=4)


def percikan(m, p, t, seed=0, n=26, s=1.):
    """Percikan api dari sol sepatu, terlempar ke belakang (-Z)."""
    r = np.random.default_rng(seed)
    for j in range(n):
        life = r.uniform(.12, .34)
        u = ((t + r.uniform(0, 1)) % life) / life
        v = V(r.uniform(-1.6, 1.6), r.uniform(1.2, 4.2), r.uniform(-9, -3.5)) * s
        e = u * life
        q = p + v * e - up * 5 * e * e
        if q[1] < .02:
            continue
        m.rod(q, q - v * .035, .026 * (1 - .6 * u), 195 if j % 3 else 178, n=4)
    for j in range(5):
        u = (t * 2.4 + j / 5) % 1
        m.air.emit(p + V(.2 * sin(j * 3), .15 + .7 * u, -3.2 * u), .14 + .5 * u, .32 * (1 - u), 3, seed + j)


def lakban(m, p, R, s=1.):
    """Gulungan lakban perak."""
    r = .42 * s
    w = .34 * s
    for rad, k in ((r, 252), (r * .58, 253)):
        A = R @ tilt(pi / 2)
        m.shape(p - A @ V(0, w / 2, 0), [rad * .9, rad, rad, rad * .9], [0, .03 * s, w - .03 * s, w], k, R=A, n=33)
    for sgn in (-1, 1):
        A = R @ tilt(pi / 2 * sgn)
        m.shape(p + A @ V(0, w / 2 + .002, 0), [r * .56, .01], [0, .004], 240, R=A, n=29)
        m.shape(p + A @ V(0, w / 2, 0), [r * .93, r * .58], [.001, .003], 252, R=A, n=33)


def kartu(m, p, R, huruf, nama, k, t, s=1., gambar=None):
    if s < .02:
        return
    rbox(m, p, V(1.42, 1.95, .1) * s, k, R=R, r=.12 * s)
    rbox(m, p + R @ V(0, -.16, .03) * s, V(1.26, 1.42, .1) * s, 204, R=R, r=.1 * s)
    label(m, huruf, p + R @ V(-.42, .74, .065) * s, .36 * s, None, 204, R)
    fit(m, nama, p + R @ V(0, -.66, .1) * s, 1.12 * s, .26 * s, 208, R)
    if gambar == 'lakban':
        lakban(m, p + R @ V(0, .06, .3) * s, R @ rot(.55 + .25 * sin(t * 2)), s * .95)
    elif gambar == 'buku':
        for j, (x, y, kk) in enumerate(((-.13, -.1, 254), (.1, .17, 255))):
            A = R @ rot(.35 * sin(t * 2 + j)) @ roll(.16 - .3 * j)
            q = p + R @ V(x, y + .03, .25 + .1 * j) * s
            rbox(m, q, V(.72, .2, .5) * s, 242, R=A, r=.03 * s)
            for y_ in (-.11, .11):
                rbox(m, q + A @ V(0, y_, 0) * s, V(.8, .05, .56) * s, kk, R=A, r=.02 * s)
            rbox(m, q + A @ V(-.38, 0, 0) * s, V(.07, .26, .57) * s, kk, R=A, r=.03 * s)


def pop(t, a, b=1e9):
    if t < a or t > b + .2:
        return 0.
    u = (t - a) / .28
    s = 1. if u > 1 else 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
    return max(0., s) * (1 - ease(b, b + .2, t))


def panah(m, a, b, k, r=.12):
    d = b - a
    L = np.linalg.norm(d)
    if L < .05:
        return
    d = d / L
    h = min(.55 * L, r * 3.6)
    m.rod(a, b - d * h, r, k, n=12)
    from engine.core import align
    m.shape(b - d * h, [.001, r * 2.5, r * 2.5, .001], [-.002, 0, .02, h], k, R=align(d), n=19)


# ------------------------------------------------------------------ mobil Bos dan penumpangnya
def mobil_bos(m, t):
    w = world_t(t)
    o, y, pt = car_o(w), car_yaw(w), car_pitch(w)
    spin = car_z(w) / .66 if w < GAS else GAS + (min(w, COPOT + .4) - GAS) * 34
    mobil(m, o, y, 'hitam', P.EMAS, spin=spin, pitch=pt, terbuka=True, bumper=t < COPOT, plat='B 05 S')
    if GAS < t < TABRAK + .5:                                   # asap ban
        for s in (-1, 1):
            for j in range(20):
                u = ((t - GAS) * 1.1 + j / 20) % 1
                if t - GAS < u / 1.1:
                    continue
                p = o + V(s * (1.75 + .7 * u + .2 * sin(j * 5)), .2 + 1.7 * u + .25 * sin(j * 3), -2.7 - 3.2 * u)
                m.air.emit(p, .3 + .95 * u, .8 * (1 - u) ** 1.2, 2 if j % 2 else 3, j * 3 + s)
    B = rot(y) @ tilt(pt)

    def at(x, yy, z):
        return o + B @ V(x, yy, z)
    # --- Bos menyetir
    setir = at(-.75, 1.98, .55)
    turn = nod = 0.
    ex = 'smile'
    hands = [at(-1.02, 2.05, .5), at(-.5, 2.05, .5)]
    lean = .02
    if w < 9.0:
        turn = .5 * sin(w * 1.3)
    elif w < 11.4:
        turn = -.5
        hands[1] = at(-.38, 2.95 + .08 * sin(w * 8), .75)
        ex = 'smile'
    elif w < 13.0:
        ex, lean = 'surprised', .35 * bump(w, 11.7, 12.9)
    elif w < 16:
        turn, ex = -.75, 'determined'
        hands[0] = at(-1.75, 2.35 + .1 * sin(w * 9), .35)
    elif w < 40.2:
        turn, ex = 2.5 * ease(16.2, 16.6, w) if w < 21 else 2.3, 'determined'
    elif t < 41.2:
        turn, ex = 0., 'smile'
    elif t < 43.4:
        ex, lean = 'smile', .12
    elif t < COPOT:
        turn, ex, lean = 2.4 * ease(43.5, 43.9, t), 'surprised', .05 + .03 * sin(t * 40)
    else:
        ex, lean = 'surprised', .55 * bump(t, TABRAK - .1, TABRAK + .8)
        hands = [at(-1.2, 3.3 + .2 * sin(t * 20), .3), at(-.2, 3.4 + .2 * cos(t * 17), .3)]
    if 11.4 <= w and t < COPOT + .3 and not (11.4 <= w < 12.9) and t > 40.2:
        hands[0] = at(-1.35, 2.75 + .03 * sin(t * 30), .3)
    hip = at(-.75, 1.42, -.72)
    hd, H = dress_pose(m, w, BOS, V(hip[0], 0, hip[2]), yaw=y, turn=turn, nod=nod, lean=lean + pt * .5, hands=hands, feet=None,
                       hip_anchor=hip, draw_limbs=False, expression=ex)
    lengan(m, hip, y, lean, hands)
    if t < COPOT + .1:
        cerutu(m, hd, H, w)
    if w < 11.6 or 40.2 < t < COPOT + .45:
        flash(m, hands[1 if w < 12 else 0] + up * .28, rot(y + (.6 if w < 12 else 0) + .2 * sin(w * 5)) @ roll(.15))
    # --- penembak di jok belakang
    if t < 62:
        aim = -1.
        times = [a for a in LEDAK]
        hip2 = at(.55, 1.55, -1.75)
        target = kas_pos(w) + up * 1.7
        yy = yaw_to(hip2, target)
        R = rot(yy) @ tilt(.12)
        hand = hip2 + up * 1.0 + rot(yy) @ V(.12, .05, .95)
        dress_pose(m, w, ANAK[0], V(hip2[0], 0, hip2[2]), yaw=yy, hip_anchor=hip2, draw_limbs=False, lean=.06,
                   expression='determined' if t < COPOT else 'surprised', kacamata=True)
        lengan(m, hip2, yy, .06, [hip2 + rot(yy) @ V(-.4, .75, .75), hand])
        pistol(m, hand, R, w if not BEKU[0] < t < BEKU[1] else 99, times)
    return at


def lengan(m, hip, yaw, lean, hands):
    B = rot(yaw) @ tilt(lean)
    for d, h in zip((-1, 1), hands):
        sh = hip + B @ V(.33 * d, .872, .034)
        m.leg(sh, (sh + h) / 2 + B @ V(.108 * d, -.14, -.127), h, d, .032)


# ------------------------------------------------------------------ Kas Bon
LARI1 = Route([(17.45, 1.0, -4.9), (17.8, 1.5, -7.2), (18.2, 1.55, -10.4), (18.55, 1.05, -12.0)])
LARI2 = Route([(18.98, 1.05, -12.0), (19.25, .7, -10.4), (19.6, 0., -8.5)])
MINGGIR = V(-1.75, 0, -8.5)
ROOT_A = V(-1.1, 0, -8.5)


def kas_pos(t):
    if t < 12.5:
        lag = 4.15 + 3.0 - 2.1 * ease(11.7, 12.35, t)
        return V(.95 * sin(t * 1.55 + .5) * (1 - ease(11, 12, t)) + 1.0 * ease(11.2, 12.4, t), 0, car_z(t) - lag)
    if t < 17.45:
        return V(1.0, 0, lerp(-5.05, -4.9, ease(12.5, 12.9, t)))
    if t < 18.98:
        return LARI1.pos(t)
    if t < BEKU[1]:
        return LARI2.pos(t)
    if t < 33.6:
        if t < KREK + .03:
            return ROOT_A
        u = min(1., (t - KREK - .03) / .62)
        return lerp(ROOT_A, BAKSO + V(1.35, 0, 0), u)
    if t < 40.1:
        return V(-1.2, 0, -8.5)
    if t < 57.8:
        return lerp(V(-1.2, 0, -8.5), MINGGIR, ease(40.1, 40.6, t))
    if t < 60.05:
        return lerp(MINGGIR, V(-.5, 0, -7.2), ease(57.9, 58.9, t))
    return V(-.5, 0, -7.2)


def draw_kas(m, t):
    if t < 12.5:
        o = kas_pos(t)
        slack = ease(11.8, 12.3, t)
        lean = -.4 * (1 - slack) + .35 * bump(t, 11.95, 12.6)
        A = rot(0)
        z = .95 * (1 - slack)
        jit = .03 * sin(t * 43)
        feet = [(o + V(-.26, .02 + max(0, jit), z), None, tilt(-.25)), (o + V(.3, .02 + max(0, -jit), z + .16), None, tilt(-.25))]
        dasi = ease(3.9, 4.3, t) * (1 - ease(6.2, 6.6, t))
        pt = tail(t)
        grip = o + V(.05, 1.95 + jit, 1.02 - .5 * slack)
        ang = -.35 * sin(t * 2.2)
        turn = .5 * bump(t, 1.2, 3.4) - 1.0 * ease(4.0, 4.5, t) * (1 - ease(9.2, 9.7, t))
        ex = 'surprised' if t < 1.4 or 2.4 < t < 3.7 or t > 11.7 else 'smile' if 5.2 < t < 6.3 else 'sad' if 6.3 < t < 9.0 else 'determined'
        hip = o + V(0, 1.12, 0)
        neck = hip + tilt(lean) @ V(0, .98, .42)
        hands = [grip + V(-.1, .02, .05), lerp(grip + V(.12, -.02, .1), neck, dasi)]
        hd, H = dress_pose(m, t, KAS, o, lean=lean, bank=.1 * sin(t * 1.55 + 1.5), turn=turn, nod=.12, feet=feet, bob=-.24,
                           hands=hands, expression=ex)
        rope(m, grip, pt, .12 + .5 * slack)
        m.rod(grip + V(-.28, 0, 0), grip + V(.28, 0, 0), .05, KAYU)
        if t < 12.2:
            percikan(m, o + V(.0, .05, z), t, 1, s=1 - .5 * slack)
        if 3.95 < t < 11.9:                                      # struk utang ditarik angin dari saku
            L = 4.2 * ease(6.2, 7.6, t) + .3
            struk(m, hip + V(.38, .35, -.05), unit(V(.35, .2 + .1 * sin(t * 3), -1)), unit(V(.5, .8, .1)), t, length=L)
        return
    w = t if t < BEKU[0] else t
    if t < 17.45:
        o = kas_pos(t)
        yaw = -.5
        k = ease(15.96, 16.3, t)
        lean = .28 + .35 * k
        target = tail(t)
        h = lerp(o + V(-.4, 1.5, .5), target + V(.12, .06, -.05), k)
        h2 = lerp(o + V(-.75, 1.5, .6), target + V(.05, .12 + .05 * sin(t * 24) * k, -.2), k)
        duck = bump(t, 16.45, 16.95)
        dress_pose(m, t, KAS, o, yaw=yaw, lean=lean * .8, nod=-.05, turn=.95 - .3 * bump(t, 16.4, 17.1), feet=planted(o, yaw, 10), hands=[h2, h],
                   bob=-.25 - .2 * duck, expression='determined' if k > .5 else 'surprised')
        rope(m, target, lerp(h, h + V(.35, -.9, -.9), 1.), .1)
        return
    if t < 18.98:
        o = LARI1.pos(t)
        yaw = LARI1.heading(t)
        r = (t - 17.55) / .5
        hip = o + up * 1.1
        rope(m, tail(t), hip + V(-.2, .1, .1), .35)
        if 0 < r < 1:                                            # berguling di bawah tembakan
            a = 2 * pi * (r * r * (3 - 2 * r))
            B = rot(yaw) @ tilt(a)
            c = o + up * (.95 + .25 * sin(pi * r))
            hip = c - B @ V(0, .8, 0)
            feet = [(c + B @ V(.2 * d, -.95, .55), None, B) for d in (-1, 1)]
            dress_pose(m, t, KAS, o, yaw=yaw, lean=a, hip_anchor=hip, feet=feet, nod=.5,
                       hands=[c + B @ V(-.35, -.35, .55), c + B @ V(.35, -.35, .55)], expression='determined')
            for j in range(6):
                m.air.emit(o + V(.5 * sin(j * 2), .15, -.3 * j + .8), .3, .25 * sin(pi * r), 3, j)
            return
        done = ease(18.45, 18.6, t)
        yaw = lerp_yaw(yaw, yaw_to(o, TIANG), done)
        feet = LARI1.gait(t, idbase=20) if done < .02 else planted(LARI1.pos(18.55), yaw_to(LARI1.pos(18.55), TIANG), 40)
        knot = TIANG + V(.42, 1.35, .25)
        hands = [lerp(o + rot(yaw) @ V(-.5, 1.6, .5), knot + V(0, .06 * sin(t * 30), .1), done),
                 lerp(o + rot(yaw) @ V(.5, 1.5, .4), knot + V(.05, -.05, .05), done)]
        dress_pose(m, t, KAS, o, yaw=yaw, lean=.3, feet=feet, hands=hands, bob=-.12, turn=-.7 * done, expression='determined')
        return
    if t < 19.65:
        o = LARI2.pos(t)
        yaw = lerp_yaw(LARI2.heading(t), pi / 2, ease(19.35, 19.65, t))
        h = o + rot(yaw) @ V(-.45, 1.65, .55)
        dress_pose(m, t, KAS, o, yaw=yaw, lean=.25, feet=LARI2.gait(t, idbase=60), hands=[h, h + V(.1, -.1, 0)], bob=-.1)
        rope(m, TIANG + V(.3, 1.3, .3), h, .15)
        rope(m, tail(t), V(0, .1, -7.7), .3)
        return
    if t < BEKU[1]:
        o = V(0, 0, -8.5)
        yaw = pi / 2
        strain = ease(19.7, 20.0, t) * (1 - ease(22.0, 22.4, t))
        s = .06 * sin(t * 37) * strain
        gap = .34 + .1 * bump(t, 20.5, 21.5)
        c = o + V(.95, 1.95, 0)
        end1, end2 = c + V(0, 0, -gap + s), c + V(0, 0, gap - s * .7)
        rope(m, TIANG + V(.3, 1.3, .3), end1 if t < 22.1 else lerp(end1, V(.4, .12, -9.7), ease(22.1, 22.45, t)), .02 + .2 * ease(22.1, 22.4, t))
        rope(m, tail(0.), end2 if t < 22.1 else lerp(end2, V(.4, .12, -7.3), ease(22.1, 22.45, t)), .02 + .2 * ease(22.1, 22.4, t))
        if t < 22.1:                                             # ujung tali berserabut dan jarak yang kurang
            for e, d in ((end1, 1), (end2, -1)):
                rope(m, e, e + V(.02, 0, .16 * d), 0, .075, n=2)
                for j in range(5):
                    m.rod(e + V(.02, 0, .16 * d), e + V(.02 + .05 * cos(j * 1.3), .06 * sin(j * 1.3), .25 * d), .014, 159, n=4)
            g = pop(t, 20.2)
            if g > .05:
                for d in (-1, 1):
                    panah(m, c + V(.1, .33, .02 * d), c + V(.1, .33, (gap - .05) * d * g), 200, .035)
        think = ease(27.5, 27.9, t)
        L0, R0 = o + V(.62, 1.35, -.62), o + V(.62, 1.35, .62)
        # tangan kiri tokoh (d=-1) berada di +Z karena menghadap +X
        hl = lerp(end2, R0, ease(22.1, 22.5, t))
        hr = lerp(end1, L0, ease(22.1, 22.5, t))
        a_up = ease(23.4, 23.7, t) * (1 - ease(27.4, 27.8, t))
        b_up = ease(25.1, 25.4, t) * (1 - ease(27.4, 27.8, t))
        hl = lerp(hl, o + V(.75, 2.55 + .06 * sin(t * 6), 1.15), a_up)
        hr = lerp(hr, o + V(.75, 2.55 + .06 * cos(t * 6), -1.15), b_up)
        hl = lerp(hl, o + V(.62, 2.25, .45), think)               # menunjuk penonton lalu berpikir
        hr = lerp(hr, o + V(1.25, 2.1 + .05 * sin(t * 9), -.25), think)
        look = .35 * a_up * (1 - b_up) * -1 + .35 * b_up * (1 if t > 25 else 0)
        ex = 'determined' if t < 20.6 else 'sad' if t < 21.9 else 'surprised' if t < 23.2 else 'smile' if t < 27.4 else 'determined'
        dress_pose(m, t, KAS, o, yaw=yaw, lean=.05 + .05 * strain, turn=look, nod=.1 * strain + .02 * sin(t * 5),
                   bank=.05 * sin(t * 2.2) * (1 - strain), feet=planted(o, yaw, 80, .3), hands=[hl, hr],
                   bob=-.1 * strain, expression=ex)
        return
    if t < 33.6:
        o = kas_pos(t)
        yaw = pi / 2
        if t < KREK + .03:
            s = .04 * sin(t * 50)
            c = BUKU + V(-.12, .12, 0)
            dress_pose(m, t, KAS, o, yaw=yaw, lean=.2, nod=.15, feet=planted(o, yaw, 90), hands=[c + V(s, 0, .4), c + V(-s, 0, -.4)],
                       expression='smile' if t < 31.2 else 'surprised')
            return
        u = min(1., (t - KREK - .03) / .62)
        hip = lerp(o * V(1, 0, 1) + up * 1.3, BAKSO + V(1.0, 2.35, 0), u) + up * 2.2 * sin(pi * u) * (1 - .4 * u)
        lean = -.4 - 1.0 * u + .1 * sin(t * 9) * (u >= 1)
        B = rot(yaw) @ tilt(lean)
        feet = [(hip + B @ V(.32 * d, -.75 - .1 * d * sin(t * 16), .85), None, B) for d in (-1, 1)]
        hands = [hip + B @ V(1.0 * d, 1.25 + .2 * sin(t * 15 + d), .3) for d in (-1, 1)]
        dress_pose(m, t, KAS, o, yaw=yaw, lean=lean, hip_anchor=hip, feet=feet, hands=hands, nod=.75 * u, expression='surprised')
        return
    if t < 40.1:
        o = kas_pos(t)
        yaw = pi / 2
        f = 13 if SUSUN[0] < t < SUSUN[1] else 0
        c = BUKU + V(-.2, .38, 0)
        k = ease(38.95, 39.25, t)
        hl = c + V(.1 * sin(t * f), .28 * abs(sin(t * f)), .62 - .35 * abs(cos(t * f)))
        hr = c + V(.1 * cos(t * f), .28 * abs(cos(t * f)), -.62 + .35 * abs(sin(t * f)))
        open_ = 1 - ease(34.3, 34.6, t)
        hl, hr = hl + V(0, .5, .5) * open_, hr + V(0, .5, -.5) * open_
        hl, hr = lerp(hl, o + V(.35, 2.35, .95), k), lerp(hr, o + V(.35, 2.35, -.95), k)
        dress_pose(m, t, KAS, o, yaw=yaw, lean=.16 * (1 - k), nod=.3 * (1 - k), turn=.12 * sin(t * 2.4), feet=planted(o, yaw, 100),
                   hands=[hl, hr], expression='determined' if t < 38.9 else 'smile')
        return
    if t < 57.8:
        o = kas_pos(t)
        yaw = pi / 2
        moving = t < 40.62
        A = rot(yaw)
        if moving:
            u = ease(40.1, 40.6, t)
            feet = [(lerp(V(-1.2, 0, -8.5), MINGGIR, u) + A @ V(.24 * d, .22 * sin(pi * u), 0), None, A) for d in (-1, 1)]
        else:
            feet = planted(MINGGIR, yaw, 110)
        fear = ease(42.3, 42.6, t) * (1 - ease(44.5, 44.8, t))
        joy = ease(44.6, 44.9, t) * (1 - ease(54.4, 54.8, t))
        duck = ease(56.75, 56.9, t) * (1 - ease(57.35, 57.7, t))
        c = o + V(.45, 1.5, 0)
        hl = c + V(0, .5 * fear + 1.3 * joy + .15 * sin(t * 12) * joy + .9 * duck, .5 - .2 * fear)
        hr = c + V(0, .5 * fear + 1.3 * joy + .15 * cos(t * 12) * joy + .9 * duck, -.5 + .2 * fear)
        dress_pose(m, t, KAS, o, yaw=yaw, lean=.05 + .5 * duck, nod=.3 * duck, turn=.45 * sin(t * 1.4) * (1 - fear), feet=feet,
                   hands=[hl, hr], bob=-.1 * fear - .5 * duck + .06 * abs(sin(t * 9)) * joy * 0,
                   expression='surprised' if fear > .5 or duck > .3 or t > 56.8 else 'smile' if joy > .4 else 'determined')
        return
    # lompat menangkap flashdisk, lalu pose kemenangan
    o = kas_pos(t)
    yaw = lerp_yaw(pi / 2, .75, ease(57.9, 58.4, t))
    A = rot(yaw)
    air = bump(t, 58.35, 59.95)
    y = 1.5 * air
    run = 57.9 < t < 58.4
    fd = flash_pos(t)
    reach = ease(58.6, 59.1, t)
    win = ease(60.0, 60.3, t)
    hr = lerp(o + up * y + A @ V(.5, 1.6, .4), fd + V(0, -.2, 0), reach) if t < TANGKAP else o + up * y + A @ V(.42, lerp(3.35, 3.0, win), .5)
    hl = lerp(o + up * y + A @ V(-.7, 1.2 + .5 * air, -.2), o + A @ V(-.52, 1.35, .1), win)
    feet = ([(o + up * y + A @ V(.26 * d, -.1 * air + .3 * air * (d > 0), -.35 * air * d), None, A) for d in (-1, 1)] if t < 59.95
            else planted(o, yaw, 130, .3))
    dress_pose(m, t, KAS, o + up * y, yaw=yaw, lean=-.12 * air, nod=-.25 * air, feet=feet, hands=[hl, hr],
               expression='surprised' if t < TANGKAP else 'smile')
    if t >= TANGKAP:
        flash(m, hr + up * .26, A @ roll(.15 * sin(t * 6)))


def flash_pos(t):
    a = car_o(COPOT) + V(-1.2, 3.55, .3)
    b = V(.2, 4.95, -7.7)
    u = min(1., max(0., (t - COPOT - .45) / (TANGKAP - COPOT - .45)))
    u = u * .8 + .2 * u * u
    return lerp(a, b, u) + up * 4.4 * u * (1 - u)


# ------------------------------------------------------------------ alat di tali
def alat(m, t):
    A, B = TIANG + V(0, 1.4, .4), tail(t)
    if t > 18.75 and t < 62:                                     # lilitan di tiang
        for j in range(4):
            y = 1.25 + .1 * j
            pts = [TIANG + V(.46 * cos(a), y, .46 * sin(a)) for a in np.linspace(0, 2 * pi, 13)]
            for p, q in zip(pts, pts[1:]):
                m.rod(p, q, .055, 165, n=6)
    if 17.2 < t < COPOT:
        m.ball(B, (.13, .13, .13), KROM)
    if BEKU[1] <= t < 33.6:                                      # andai pilih A: lakban
        e1, e2 = BUKU + V(0, 0, -.62), BUKU + V(0, 0, .62)
        if t < KREK:
            s = .03 * sin(t * 60)
            rope(m, A, e1 + V(0, s, 0), 0)
            rope(m, B, e2 + V(0, s, 0), 0)
            k = 1 + .35 * ease(30.6, KREK, t)
            for j in range(5):
                rbox(m, BUKU + V(0, s, -.5 + .25 * j), (.24 - .02 * k, .24 - .02 * k, .25 * k), 157, R=roll(j * .5), r=.05)
        else:
            u = ease(KREK, KREK + .35, t)
            f1, f2 = lerp(e1, V(-.9, .3, -10.3), u), lerp(e2, V(.8, .3, -6.0), u)
            rope(m, A, f1, .5 * u)
            rope(m, B, f2, .4 * u)
            for f, s in ((f1, 1), (f2, -1)):
                for j in range(5):
                    q = f + V(.12 * sin(t * 14 + j), .1 * cos(j * 2 + t * 9), s * .22 * j)
                    m.box(q, (.16, .02, .24), 157, R=rot(j * .7) @ tilt(.6 * sin(t * 12 + j)))
            for j in range(10):                                  # serpihan
                e = t - KREK
                v = V(3 * sin(j * 2.4), 2.5 + 1.4 * cos(j), 3 * cos(j * 2.4))
                q = BUKU + v * e - up * 4.9 * e * e
                if q[1] > .03:
                    m.box(q, (.16, .02, .12), 157, R=rot(e * 9 + j) @ tilt(e * 12))
            for j in range(14):                                  # bakso beterbangan
                e = t - KREK - .62
                if e > 0:
                    v = V(1.5 * sin(j * 1.9) + .8, 4.6 + 1.3 * sin(j * 5), 2.4 * cos(j * 1.9))
                    q = BAKSO + up * 2.6 + v * e - up * 4.9 * e * e
                    q[1] = max(q[1], .16)
                    m.ball(q, .16, 189)
        return
    if 33.6 <= t < 60.2 and (33.6 <= t):
        taut = ease(40.2, 40.7, t)
        loose = t < 40.1
        if t < COPOT:
            u = (t - SUSUN[0]) / (SUSUN[1] - SUSUN[0])
            c = lerp(BUKU, (A + B) / 2, taut)
            g = ease(GAS, GAS + .5, t)
            h = buku(m, c, eye3, min(1., max(0., u)), tarik=.6 * g, getar=g, t=t)
            if loose:
                rbox(m, V(0, .55, -8.5), (1.5, 1.1, 2.7), KAYU, .5, r=.08)
                for x in (-.5, 0, .5):
                    m.box(V(x, .55, -7.14), (.06, .9, .02), 163)
            rope(m, A, h[0], .55 * (1 - taut))
            rope(m, B, h[1], .55 * (1 - taut))
        else:                                                    # bemper terpental ke tiang bersama buku
            e = t - COPOT
            p0 = car_o(COPOT) + V(0, .66, P.BUMPER_Z)
            u = min(1., e / .5)
            p = lerp(p0, V(.9, .2, -10.9), u) + up * 2.6 * u * (1 - u) * 2
            R = rot(1.2 * u) @ tilt(7 * u) @ roll(.6 * u)
            c = lerp((A + tail(COPOT)) / 2, V(-.3, .42, -11.0), u) + up * 1.5 * u * (1 - u)
            h = buku(m, c, rot(.5 * u), 1.)
            rbox(m, p, (2.82, .34, .26), P.EMAS, R=R, r=.12)
            rope(m, A, h[0], .3 * u)
            rope(m, p, h[1], .3 * u)
            if e < .6:
                for j in range(14):
                    v = V(3.5 * sin(j * 2.1), 2 + 2 * cos(j * 3.), -4 - 2 * sin(j))
                    q = p0 + v * e - up * 4.9 * e * e
                    if q[1] > .03:
                        m.rod(q, q - v * .04, .03, 195, n=4)
    if COPOT + .45 <= t < TANGKAP:
        p = flash_pos(t)
        flash(m, p, rot(t * 7) @ tilt(t * 9), 1.25)
        for j in range(1, 7):
            q = flash_pos(t - .05 * j)
            m.ball(q, .07 * (1 - j / 8), 195, n=7, m=5)


# ------------------------------------------------------------------ peluru
def peluru(m, t):
    """Peluru melesat; saat beku, semuanya menggantung di udara di sekitar Kas."""
    for i, a in enumerate(LEDAK):
        e = t - a
        if 0 <= e < .12:
            s = car_o(a) + V(.6, 2.6, -2.6)
            r = np.random.default_rng(i)
            tgt = kas_pos(a) + V(r.uniform(.5, 1.1) * (-1) ** i, r.uniform(.3, 1.1), -1.5)
            m.rod(lerp(s, tgt, max(0, e / .12 - .3)), lerp(s, tgt, e / .12), .03, 195, n=5)
        if .1 <= e < .45 and i % 2:
            r = np.random.default_rng(i)
            q = kas_pos(a) + V(r.uniform(.5, 1.1) * (-1) ** i, .05, -1.5)
            percik(m, q, e - .1, i)
    if BEKU[0] - .12 < t < BEKU[1]:
        r = np.random.default_rng(4)
        k = ease(BEKU[0] - .12, BEKU[0] + .1, t)
        for j in range(15):
            p = V(r.uniform(-1.6, 1.4), r.uniform(.6, 3.9), -8.5 + (r.uniform(.95, 3.4)) * (1 if j % 5 else -1))
            if abs(p[1] - 2.9) < .8 and abs(p[2] + 8.5) < 1.0:
                continue
            p = p + V(0, 0, 3.0) * (1 - k)
            d = unit(V(-.05, -.03, -1))
            A = np.column_stack([V(1, 0, 0), np.cross(d, V(1, 0, 0)), d])
            m.ball(p, (.055, .055, .15), P.EMAS, R=A, n=11, m=8)
            for q in range(3):                                   # cincin udara beku
                c = p - d * (.22 + .2 * q)
                rr = .07 + .05 * q
                pts = [c + A @ V(rr * cos(u), rr * sin(u), 0) for u in np.linspace(0, 2 * pi, 11)]
                for x, y in zip(pts, pts[1:]):
                    m.rod(x, y, .008, 204, n=4)


def percik(m, q, e, seed):
    r = np.random.default_rng(seed)
    for j in range(7):
        v = V(r.uniform(-2, 2), r.uniform(1.5, 4), r.uniform(-2, 1))
        p = q + v * e - up * 6 * e * e
        if p[1] > .02:
            m.rod(p, p - v * .03, .02, 195, n=4)


# ------------------------------------------------------------------ pilihan di layar
def hadap(cam, p):
    """Rotasi papan menghadap kamera."""
    z = unit(np.asarray(cam) - p)
    x = unit(np.cross(up, z))
    return np.column_stack([x, np.cross(z, x), z])


def pilihan(m, t):
    if 23.3 < t < BEKU[1]:
        o = V(0, 0, -8.5)
        push = ease(28.35, 28.7, t)
        for a, d, h, n, k, g in ((23.42, 1, 'A', 'LAKBAN', 205, 'lakban'), (25.12, -1, 'B', 'BUKU UTANG', 206, 'buku')):
            p = o + V(.5, 4.62 + .06 * sin(t * 2.4 + d), d * lerp(.88, 1.02, push))
            kartu(m, p, hadap(m.eye, p) @ roll(.05 * d + .02 * sin(t * 3)), h, n, k, t, pop(t, a) * lerp(1., .9, push), g)
        for a, b, n in ((28.55, 29.3, '3'), (29.3, 29.9, '2'), (29.9, 30.5, '1')):
            if a <= t < b:
                s = 1.0 + .7 * max(0, 1 - (t - a) / .14)
                p = o + V(1.2, 4.62, 0)
                R = hadap(m.eye, p)
                label(m, n, p + R @ V(.03, -.04, -.02), .62 * s * (1 if n != '1' else .6), None, 208, R)
                label(m, n, p, .62 * s * (1 if n != '1' else .6), None, 207, R)
    if 30.55 < t < 33.5:
        p = lerp(V(-.3, 5.1, -8.5), V(-3.2, 5.0, -8.6), ease(31.5, 31.95, t)) if m.shot == 'andai' else V(-5.0, 4.72, -8.25)
        kecil(m, p, 'KALAU PILIH A', 205, pop(t, 30.58), 2.3)


def kecil(m, p, text, k, s, w=2.6):
    if s < .02:
        return
    R = hadap(m.eye, p)
    rbox(m, p, V(w, .62, .08) * s, k, R=R, r=.1 * s)
    fit(m, text, p + R @ V(0, 0, .06) * s, (w - .3) * s, .4 * s, 204, R)


# ------------------------------------------------------------------ warga
def figuran(m, t):
    w = world_t(t)
    if 10.5 < t < 60:                                            # tukang parkir di jendela Bos
        o = V(-2.55, 0, .9)
        hl = o + V(.75, 2.2 + .1 * sin(w * 8), -.25)
        jump = 0.
        if t > 40:
            o = V(-4.0, 0, 2.6)
            hl = o + V(.3, 3.1 + .2 * sin(t * 11), .3)
        yaw = pi / 2
        ex = 'determined' if 14.3 < t < 40 else 'smile' if t < 42 else 'surprised'
        hd, H = dress_pose(m, w, MANG, o, yaw=yaw, turn=(-.75 if t < 40 else -.9) + .1 * sin(w * 3), lean=.12, feet=planted(o, yaw, 200),
                           hands=[o + rot(yaw) @ V(-.5, 1.5, .5), hl], expression=ex)
        if 13.4 < w < 16.2:                                      # uang dua ribuan kusut
            for j in range(3):
                q = hl + V(.1, .14 + .03 * j, .05 * j)
                m.box(q, (.5, .02, .26), 190 if j else 192, R=rot(.3 * j) @ roll(.5 + .1 * sin(w * 9)))
            kk = hl + V(-.1, .1, .2)
            for j in range(4):
                m.shape(kk + V(.1 * j, .05 * sin(w * 20 + j), .06 * j), [.07, .07, .01], [0, .02, .021], P.EMAS, n=13)
    if t < 60:                                                   # Mang Kyu di belakang gerobak
        gerobak(m, ease(KREK + .45, KREK + .95, t) if t < 33.6 else 0.)
        o = BAKSO + V(-1.7, 0, 1.5 if m.shot == 'bakso' else .2)       # wajahnya tidak tertutup Kas yang mendarat
        jump = .4 * bump(t, 32.0, 32.7)
        dress_pose(m, w, KYU, o, yaw=pi / 2, feet=None if jump == 0 else [(o + V(0, jump, .2 * d), None, rot(pi / 2)) for d in (-1, 1)],
                   bob=jump, hands=[o + V(.7, 2.4 + (.9 if 31.9 < t < 33.6 else .1 * sin(w * 5)), .5),
                                    o + V(.7, 2.3 + (1. if 31.9 < t < 33.6 else 0), -.4)],
                   expression='surprised' if t > 15 else 'smile')


# ------------------------------------------------------------------ penjelasan: masuk ke sela halaman
def sela(m, t):
    """Halaman raksasa; Kas mini terjepit. Halaman kiri (krem) ditarik ke kiri, kanan (merah muda) ke kanan."""
    pull = ease(46.3, 47.3, t)
    jepit = .35 * ease(47.6, 48.5, t) + .65 * ease(49.6, 51.0, t)
    n = 7
    mid = 3
    gap = lerp(3.55, 2.35, jepit)
    y = 1.2
    ys = []
    for i in range(n + 1):
        ys.append(y)
        y += gap if i == mid else lerp(.62, .36, jepit)
    ys = [q - ys[mid] + 1.2 + .62 * mid for q in ys]             # halaman pijakan diam, yang lain merapat ke sana
    for i, yy in enumerate(ys):
        s = -1 if i % 2 else 1
        off = s * (.35 * pull + .06 * sin(t * 31) * jepit)
        x0, x1 = (-9.5, 3.4) if s < 0 else (-3.4, 9.5)
        xs = np.linspace(x0, x1, 23)
        sag = [0.12 * sin(x * .8 + i) * (1 - jepit) for x in xs]
        front, back = 2.3, -5.0
        th = .07
        for (h0, z0), (h1, z1) in (((th, front), (th, back)), ((-th, back), (-th, front)), ((-th, front), (th, front))):
            m.add(np.array([[LAB + V(x + off, yy + g + h0, z0), LAB + V(x + off, yy + g + h1, z1)] for x, g in zip(xs, sag)]),
                  187, .2 if s < 0 else .8, closed=False)
    # punggung buku raksasa di kedua sisi
    for s, k in ((-1, 173), (1, 174)):
        rbox(m, LAB + V(s * (10.2 + .35 * pull), 4.2, -1.3), (1.4, 8.6, 8.0), k, r=.4)
    lo = ys[mid] + .07
    hi = ys[mid + 1] - .07
    o = LAB + V(0, lo, .4)
    crouch = max(0., 3.42 - (hi - lo))
    hands = [o + V(-.62, hi - lo - .02, .15), o + V(.62, hi - lo - .02, .15)]
    dress_pose(m, t, KAS, o, yaw=0, turn=.35 * sin(t * 2.2), nod=-.05 + .12 * jepit, lean=.1 * jepit, feet=planted(o, 0., 300, .36),
               bob=-crouch, hands=hands, expression='surprised' if t < 47.4 else 'determined' if t < 49.8 else 'sad')
    if jepit > .2:
        for j in range(4):                                       # keringat
            u = (t * 1.3 + j / 4) % 1
            m.ball(o + V((.55 + .3 * u) * (1 if j % 2 else -1), 2.75 - crouch + .35 * sin(pi * u), .3), (.05, .08, .05), 171)
    a = pull * (1 + .08 * sin(t * 9))
    if a > .05:                                                  # panah tarikan (jingga)
        for s in (-1, 1):
            yp = lo + .95
            panah(m, LAB + V(s * .95, yp, 1.6), LAB + V(s * (.95 + 1.05 * a), yp, 1.6), 200, .16)
    if jepit > .03:                                              # panah jepitan (biru)
        b = .5 + .5 * jepit + .05 * sin(t * 12)
        for x in (-1.35, 1.35):
            panah(m, LAB + V(x, hi + 2.1 * b, 2.6), LAB + V(x, hi + .12, 2.6), 203, .15)
        for x in (-1.35, 1.35):
            panah(m, LAB + V(x, lo - .15 - 1.55 * b, 2.9), LAB + V(x, lo - .15, 2.9), 203, .15)


def uji(m, t):
    """Uji coba nyata: mobil digantung pada dua buku yang diselang-seling."""
    o = DEREK
    naik = ease(51.6, 52.9, t)
    sway = .05 * sin(t * 2.1) * naik
    top = o + V(0, 14.4, 0)
    for s in (-1, 1):                                            # gawang derek kuning
        m.rod(o + V(s * 6.2, 0, -1.6), o + V(s * 5.2, 14.6, 0), .3, 184, n=11)
        m.rod(o + V(s * 6.2, 0, 1.6), o + V(s * 5.2, 14.6, 0), .3, 184, n=11)
    m.rod(o + V(-5.6, 14.6, 0), o + V(5.6, 14.6, 0), .38, 184, n=11)
    H = 5.4 * naik
    c = o + V(1.2 * sway, H, 0)
    A = roll(sway)
    mob = lambda x, y, z: c + A @ V(x, y, z)
    mobil(m, c, pi / 2 + .25, 'jingga', kecil=True, L=.88, bank=0., spin=t)
    hook = mob(0, 4.3, 0)
    for x, z in ((-2.7, -1.3), (2.5, 1.3), (-2.7, 1.3), (2.5, -1.3)):
        rope(m, hook, mob(x, 1.65, z), 0, .05, KABEL)
    bk = hook + up * 1.75
    h = buku(m, bk, tilt(-pi / 2) @ roll(.5), 1., tarik=.3, getar=naik, t=t * .5, sc=1.12)
    lo_, hi_ = sorted(h, key=lambda p: p[1])
    rope(m, hook, lo_, 0, .07)
    rope(m, hi_, V(o[0], 14.4, o[2]), 0, .07)
    k = o + V(-1.9, 0, 3.6)
    tepuk = .5 + .5 * sin(t * 13)
    up_ = ease(53.6, 53.95, t)
    dress_pose(m, t, KAS, k, yaw=.35, turn=.7 * (1 - up_), nod=-.35 * (1 - up_), feet=planted(k, .35, 330, .28),
               hands=[k + V(-.7, 1.6 + 1.5 * up_, .5), k + V(.75, 2.3 + .7 * up_ + .1 * sin(t * 8), .5)],
               expression='surprised' if t < 53.5 else 'smile')
    g = o + V(2.3, 0, 3.2)
    dress_pose(m, t, MANG, g, yaw=-.4, turn=-.4, nod=-.3, feet=planted(g, -.4, 340),
               hands=[g + V(-.8, 1.5, .5), g + V(.7, 2.6 + .15 * tepuk, .4)], expression='surprised')
    if t > 53.0:
        kecil(m, o + V(0, 13.0, 2.0), 'TIDAK LEPAS!', 209, pop(t, 53.6) * 1.9, 3.0)


# ------------------------------------------------------------------ warung: struk
def warung_adegan(m, t):
    o = WARUNG + V(4.6, 0, 1.0)
    kasir = WARUNG + V(-.35, 0, -.25)
    # Bu Em di balik meja, memegang struk panjang
    y = pi / 2
    R = WARUNG + V(1.7, 2.6, -.5)
    dress_pose(m, t, BUEM, kasir, yaw=y - .1, turn=.2 * sin(t * 2.4), nod=.04 * sin(t * 7), feet=planted(kasir, y, 400),
               hands=[kasir + V(.95, 1.95, .55), R + V(-.05, .1, -.6)], expression='determined' if t < 65.6 else 'smile')
    yaw = 2.35
    sedih = ease(63.9, 64.4, t)
    dress_pose(m, t, KAS, o, yaw=yaw, turn=.35 - .5 * sedih, nod=.04 + .2 * sedih, lean=.12 * sedih, feet=planted(o, yaw, 410),
               hands=[o + rot(yaw) @ V(-.5, 1.5 + .3 * (1 - sedih), .5), o + rot(yaw) @ V(.55, 1.45, .4)],
               expression='smile' if t < 62.9 else 'surprised' if t < 64.3 else 'sad')
    # cangkir kopi Bos dengan cerutu menyala di pinggirnya
    c = WARUNG + V(1.0, 1.5, 1.6)
    m.shape(c, [.3, .32, .01], [0, .03, .04], KREM, n=21)
    m.shape(c + up * .03, [.14, .2, .21, .19, .01], [0, .06, .28, .28, .25], 159, n=21)
    m.rod(c + V(.3, .05, .1), c + V(.05, .11, .42), .04, 164, n=8)
    m.ball(c + V(.31, .05, .09), .045, 178)
    for j in range(5):
        u = (t * .5 + j / 5) % 1
        m.air.emit(c + V(.3 + .06 * sin(t * 3 + j), .1 + 1. * u, .1), .05 + .12 * u, .3 * (1 - u), 3, j)
    # struk besar menghadap kamera
    s = ease(62.35, 62.75, t)
    if s > .01:
        p = STRUK
        A = hadap(m.eye, p) @ roll(.03 * sin(t * 2.3))
        h = 3.3 * s
        topy = 1.65
        rows = np.array([[p + A @ V(x, topy - h * u, .05 * sin(u * 9 + t * 4)) for x in (-.92, .92)] for u in np.linspace(0, 1, 15)])
        m.add(rows, 204, closed=False)
        m.add(rows[:, ::-1], 204, closed=False)
        lines = [(60, 'STRUK KAS BON', 1.35, 208, .6), (61.0, 'BAYARAN', 1.0, 208, 0), (62.5, 'PALANG', .55, 208, 0),
                 (62.5, '+ BEMPER', .22, 208, 0), (65.5, 'KASBON', -.55, 205, 0)]
        vals = [(61.0, '+10 JT', 1.0, 209), (63.6, '-11 JT', .38, 205), (65.6, '13 JT', -1.05, 205)]
        for a, tx, yy, k, c0 in lines:
            if t > a and topy - h < yy - .15:
                if c0:
                    fit(m, tx, p + A @ V(0, yy, .1), 1.7, .28, k, A)
                else:
                    q = min(.92, .165 * P.lettering(tx)[1])
                    label(m, tx, p + A @ V(-.84 + q / 2, yy, .1), q, None, k, A)
        for a, tx, yy, k in vals:
            if t > a and topy - h < yy - .15:
                b = pop(t, a)
                if tx == '13 JT':
                    fit(m, tx, p + A @ V(0, yy, .12), 1.6 * b, .55 * b, k, A)
                else:
                    fit(m, tx, p + A @ V(.5, yy, .1), .66 * b, .24 * b, k, A)
        if topy - h < -.2:
            m.box(p + A @ V(0, -.12, .08), (1.7, .03, .01), 208, R=A)


STRUK = WARUNG + V(4.0, 2.75, -2.05)


# ------------------------------------------------------------------ penutup: dua mobil
AKHIR = V(0, 0, -28.0)
MA, MB = V(-2.75, 0, -32.0), V(2.75, 0, -32.0)


def penutup(m, t):
    # mobil kantor kecil penyok dan mobil pengantin
    bA = .06 * abs(sin(t * 11)) * (69.25 < t < 72.1)
    at = mobil(m, MA + up * bA, .3, 'biru', kecil=True, L=.86, penyok=True, plat='KNTR')
    R = rot(.3)
    fit(m, 'MOBIL KANTOR', at(0, 1.62, 3.5) + up * .16, 1.9, .3, KREM, R @ tilt(-.9))
    for j in range(4):
        u = (t * 1.1 + j / 4) % 1
        m.air.emit(at(.5, 1.7 + 1.2 * u, 3.0), .14 + .4 * u, .3 * (1 - u), 3, j)
    honk = .05 * abs(sin(t * 9)) * (t > 72.1)
    bt = mobil(m, MB + up * honk, -.3, 'putih', P.EMAS, terbuka=True, L=.9, plat='LOVE')
    B = rot(-.3)
    for s in (-1, 1):                                            # pita dan bunga
        m.rod(bt(0, 1.45, 3.95), bt(s * 1.25, 1.95, 1.3), .055, 245, n=7)
    for j in range(9):
        a = j * 2.4
        q = bt(.42 * sin(a) * (j > 0), 1.52 + .1 * cos(a), 3.35 + .32 * cos(a) * (j > 0))
        m.ball(q, (.2, .17, .2), (245, 246, 232)[j % 3], n=11, m=8)
    for i, (spec, x) in enumerate(((MEMPELAI, -.72), (PENGANTIN, .72))):
        hip = bt(x, 1.42, -.7)
        wave = sin(t * 8 + i * 2)
        near = bt(x + (.55 if i else -.55), 3.15, .1)
        hands = [bt(x - .4, 2.1, .3), near + V(.18 * wave, 0, 0)] if i else [near + V(.18 * wave, 0, 0), bt(x + .4, 2.1, .3)]
        hd, H = dress_pose(m, t, spec, V(hip[0], 0, hip[2]), yaw=-.3, turn=.25 + .15 * sin(t * 2 + i), hip_anchor=hip, draw_limbs=False,
                           expression='smile' if t < 76.4 else 'surprised')
        lengan(m, hip, -.3, 0., hands)
    # anak buah mengejar dari belakang
    for i, x in enumerate((-.9, .95, -3.8)):
        spec = ANAK[i]
        z0 = -58 - 2.5 * i
        z = z0 + 5.6 * (min(t, 69.3) - 66.6) + (.95 if i < 2 else .8) * max(0., min(t, 77.5) - 69.3)
        route_o = V(x, 0, z)
        s = (z - z0) / 1.0
        feet = steps(s, lambda j, d: V(x + .17 * d, 0, z0 + (j + .5) * 1.0), heading=lambda j: 0., contact=.55)
        feet = [(f[0], None if f[1] is None else f[1] + 500 + 100 * i, *f[2:]) for f in feet]
        hand = route_o + V(.35, 2.3, .95)
        dress_pose(m, t, spec, route_o, lean=.18, feet=feet, bob=.07 * abs(sin(s * pi)), hands=[route_o + V(-.6, 1.7 + .2 * sin(s * pi), .3), hand],
                   expression='determined', kacamata=True)
        pistol(m, hand, tilt(.05), t, [67.3 + .47 * i, 68.5 + .3 * i])
    # Kas di tengah
    o = AKHIR
    yaw = 0.
    a = ease(69.1, 69.4, t) * (1 - ease(71.8, 72.1, t))
    b = ease(72.1, 72.4, t) * (1 - ease(76.1, 76.4, t))
    q = ease(76.4, 76.8, t)
    panik = 1 - ease(68.9, 69.2, t)
    hl = o + V(-.6, 1.5, .4) + V(-.55, 1.0, .1) * a + V(-.35, 1.0 + .1 * sin(t * 8), .1) * q + V(-.1, 1.2 + .15 * sin(t * 18), 0) * panik
    hr = o + V(.6, 1.5, .4) + V(.55, 1.0, .1) * b + V(.35, 1.0 + .1 * cos(t * 8), .1) * q + V(.1, 1.2 + .15 * cos(t * 18), 0) * panik
    dress_pose(m, t, KAS, o, yaw=yaw, turn=-.75 * a + .75 * b + 2.2 * bump(t, 67.0, 68.4), nod=.03 * sin(t * 5), feet=planted(o, yaw, 700, .3),
               hands=[hl, hr], bank=.03 * sin(t * 3), expression='surprised' if t < 69 else 'determined' if t < 71 else 'sad' if t < 72.2
               else 'smile' if t < 74.4 else 'surprised' if t < 76.4 else 'smile')
    for x, tx, k, s, h in ((-1.2, 'A', 205, pop(t, 69.3, 72.0) if t < 74 else pop(t, 76.5), 'MOBIL KANTOR'), (1.2, 'B', 206, pop(t, 72.16), 'MOBIL PENGANTIN')):
        if s > .02:
            p = o + V(x, 5.0 + .06 * sin(t * 3 + x), .6)
            A = hadap(m.eye, p) @ roll(-.04 * np.sign(x))
            big = 1 + .12 * (a if x < 0 else b) + .06 * q * sin(t * 6 + x)
            s *= big
            rbox(m, p, V(2.05, 1.35, .12) * s, k, R=A, r=.15 * s)
            label(m, tx, p + A @ V(0, .17, .08) * s, .52 * s, None, 204, A)
            fit(m, h, p + A @ V(0, -.42, .08) * s, 1.85 * s, .3 * s, 204, A)


# ------------------------------------------------------------------ semua
def animate(m, t):
    s = m.shot
    if s.startswith('sela'):
        sela(m, t)
        return
    if s == 'uji':
        uji(m, t)
        return
    if t < 60.05 or s.startswith('misi'):
        mobil_bos(m, t)
        draw_kas(m, t)
        alat(m, t)
        peluru(m, t)
        figuran(m, t)
        pilihan(m, t)
        buka = ease(BUKA - .15, BUKA + .55, t)
        palang(m, buka, ease(TABRAK - .05, TABRAK + .5, t))
    elif t < 66.9:
        warung_adegan(m, t)
        palang(m, 0., 1.)
        mobil(m, car_o(60), car_yaw(60), 'hitam', P.EMAS, terbuka=True, bumper=False)
    else:
        penutup(m, t)
        palang(m, 0., 1.)
