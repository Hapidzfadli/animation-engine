"""Merem Sebelah: tokoh, senjata, tembakan dan efek. Semua fungsi waktu murni (bisa di-seek)."""
from functools import lru_cache
from math import pi, sin, cos, atan2, exp

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.animation import steps
from engine.characters import CharacterSpec
from baju import dress_pose
from engine.core import V, rot, roll, tilt, up, ease, lerp, unit, eye3
from pasar import (moped, bulb_at, HOOK, SARI_LAMPU, SATE, DURIAN, PADAM, LAMPU_SATE, LAMPU_DURIAN,
                   POLE_LAMP, PANCI, KERUPUK, POND, POND_Y, POND_HALF, TOREN_TANK, BANNER_Z, CINEMA, BAKSO)

# Palet tokoh mengikuti "Terus, Terus... Hop!": kulit putih hangat, pipi merah muda, baju jenuh, celana navy.
RAKA = CharacterSpec("Raka", "swept", "#fffdf9", "#ff7418", "#152342", hair="#1a1423",
                     cheek="#ffb1ad", expression="determined")
SARI = CharacterSpec("Sari", "knit", "#fffefa", "#016b75", "#ffbf3d", hat="#ffcf2a",
                     cheek="#ffb4b0", expression="smile")
BOS = CharacterSpec("Bos", "swept", "#fffdf9", "#f6f1e7", "#751d35", hair="#120d19",
                    cheek="#ffb2aa", expression="smile")
ANAK = [CharacterSpec(f"Anak{i + 1}", "knit", "#fffefa", "#211b35", "#152342", hat=c,
                      cheek="#ffb1ad", expression="determined")
        for i, c in enumerate(("#bc2440", "#0f9a5a", "#1f6fe0", "#f3b21a"))]
SATEP = CharacterSpec("PakSate", "curl", "#fffaf4", "#f2efe6", "#bc2440", hair="#211e35",
                      cheek="#ffb0a8", expression="smile")
DURIANP = CharacterSpec("PakDurian", "plain", "#fffaf4", "#0f8a5a", "#ffbf3d", hat="#d4572a",
                        cheek="#ffb0a8", expression="smile")
IBU = CharacterSpec("IbuMainan", "knit", "#fffefa", "#d1457a", "#ffe7a8", hat="#7a3fb0",
                    cheek="#ffb4b0", expression="smile")
PENONTON = CharacterSpec("Penonton", "curl", "#fffefa", "#24386a", "#ffbf3d", hair="#211e35",
                         cheek="#ffb0a8", expression="surprised")
CAST = (RAKA, SARI, BOS, *ANAK, SATEP, DURIANP, IBU, PENONTON)

# ------------------------------------------------------------------ waktu
FLASHBACK = ((45.0, 45.9, 1.25), (45.9, 46.8, 12.4), (46.8, 47.7, 25.6))


def clock(t):
    for a, b, s in FLASHBACK:
        if a <= t < b:
            return s + (t - a)
    return t


MELEK = 59.04          # Raka membuka mata kiri
JATUH = {'Anak1': 41.2, 'Anak2': 41.5, 'Anak3': 41.9, 'Anak4': 41.75, 'Bos': 42.05}
TABRAK = 40.56
TOREN_BOCOR = 38.45
LELE_SENGGOL = 58.3    # lele menyenggol kacamata Bos sampai lepas
PUNGUT = 60.4          # Raka meraih kacamata
ANGKAT = 61.44
PAKAI = (62.35, 62.95)


def face_R(d, roll_=0.):
    """Rotasi yang sumbu Z-nya menghadap d."""
    z = unit(np.asarray(d, float))
    x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-4:
        x = V(1, 0, 0)
    x = unit(x)
    y = np.cross(z, x)
    return np.column_stack([x, y, z]) @ np.array([[cos(roll_), -sin(roll_), 0], [sin(roll_), cos(roll_), 0], [0, 0, 1]])


def yaw_to(a, b):
    d = np.asarray(b) - np.asarray(a)
    return atan2(d[0], d[2])


def smooth_keys(keys, t):
    """Interpolasi PCHIP pada daftar (t, nilai...)"""
    ks = np.array(keys, float)
    if t <= ks[0, 0]:
        return ks[0, 1:]
    if t >= ks[-1, 0]:
        return ks[-1, 1:]
    return PchipInterpolator(ks[:, 0], ks[:, 1:], axis=0)(t)


class Route:
    """Jalur di tanah (t, x, z) dengan panjang lintasan untuk menapakkan kaki."""

    def __init__(self, keys):
        ks = np.array(keys, float)
        self.t0, self.t1 = ks[0, 0], ks[-1, 0]
        P = np.column_stack([ks[:, 1], ks[:, 0] * 0, ks[:, 2]])
        self.f = PchipInterpolator(ks[:, 0], P, axis=0) if len(ks) > 2 else None
        self.ks = ks
        ts = np.linspace(self.t0, self.t1, 600)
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
        a, b = self.pos(t - e), self.pos(t + e)
        d = b - a
        if np.linalg.norm(d) < 1e-3:
            # Diam: pakai arah gerak terakhir yang bermakna.
            for k in (.2, .5, 1., 2.):
                d = self.pos(t) - self.pos(t - k)
                if np.linalg.norm(d) > 1e-2:
                    return atan2(d[0], d[2])
            return fallback
        return atan2(d[0], d[2])


def gait(t, route, stride=.75, contact=.69, fallback=0., face=None, idbase=0):
    """Kaki menapak di jalur: (feet, posisi tengah, yaw, fase).

    face(t) -> yaw: langkah menyamping sambil tetap menghadap sasaran (strafe).
    idbase: geser nomor pijakan supaya tidak bentrok dengan jalur lain milik tokoh yang sama.
    """
    s = route.dist(t)
    phase = s / stride

    def t_of(j):
        return float(np.interp((j + .5) * stride, route.s, route.ts))

    def head(j):                                   # arah telapak tetap per pijakan
        return face(t_of(j)) if face is not None else route.heading(t_of(j), fallback)

    def at(j, d):
        return route.at_s((j + .5) * stride) + rot(head(j)) @ V(.17 * d, 0, 0)

    feet = steps(phase, at, heading=head, contact=contact)
    feet = [(f[0], None if f[1] is None else f[1] + idbase, *f[2:]) for f in feet]
    yaw = face(t) if face is not None else route.heading(t, fallback)
    return feet, route.pos(t), yaw, phase


def kick(t, times, decay=.09):
    """Hentakan tembakan: 1 tepat saat menembak lalu meluruh cepat."""
    k = 0.
    for a in times:
        d = t - a
        if 0 <= d < .5:
            k = max(k, exp(-d / decay) * min(1., d / .02 + .3))
    return k


# ------------------------------------------------------------------ properti di tubuh
def shadow(m, p, r=(.62, .3)):
    m.ball(V(p[0], .012, p[2]), (r[0], .006, r[1]), 193)


def sunglasses(m, head, H, gold=False):
    for d in (-1, 1):
        m.ball(head + H @ V(.155 * d, -.035, .468), (.135, .095, .045), 166, R=H)
        if gold:
            m.ball(head + H @ V(.155 * d, -.035, .452), (.152, .11, .03), 165, R=H)
        m.rod(head + H @ V(.27 * d, -.01, .42), head + H @ V(.47 * d, .0, .05), .018, 165 if gold else 166, n=6)
    m.rod(head + H @ V(-.04, -.01, .5), head + H @ V(.04, -.01, .5), .02, 165 if gold else 166, n=6)


def eyelid(m, head, H, amount=1.):
    """Mata kiri Raka terpejam: kelopak kulit + garis lengkung."""
    if amount <= 0:
        return
    c = head + H @ V(.141, -.04, .455)
    m.ball(c, (.118, .118 * amount + .01, .06), 177, R=H)
    if amount > .6:
        for a, b in ((.055, .17), (.17, .235)):
            pa = head + H @ V(a, -.06 - .035 * sin((a - .04) * 14), .512)
            pb = head + H @ V(b, -.06 - .035 * sin((b - .04) * 14), .506)
            m.rod(pa, pb, .013, 183, n=6)


def ring(m, head, H, k=1.):
    c = head + H @ V(.141, -.04, .53)
    for j in range(18):
        a = j * 2 * pi / 18
        m.ball(c + H @ V(.2 * cos(a), .2 * sin(a), 0) * (1.6 - .6 * k), .028, 195)


def suitcase(m, hand, R):
    m.box(hand + R @ V(0, -.42, 0), (.62, .46, .17), 157, R=R)
    m.box(hand + R @ V(0, -.42, .0), (.64, .07, .19), 156, R=R)
    m.rod(hand + R @ V(-.12, -.17, 0), hand + R @ V(-.12, -.04, 0), .02, 156, n=6)
    m.rod(hand + R @ V(.12, -.17, 0), hand + R @ V(.12, -.04, 0), .02, 156, n=6)
    m.rod(hand + R @ V(-.12, -.04, 0), hand + R @ V(.12, -.04, 0), .025, 156, n=6)


# ------------------------------------------------------------------ tembakan
# (detik, penembak, jenis sasaran, titik sasaran)
def _shots():
    S = []
    G = {'Anak1': V(-3.0, 2.4, -16.5), 'Anak2': V(3.0, 2.4, -16.5), 'Anak3': V(-4.0, 2.4, -21.5),
         'Anak4': V(3.8, 2.4, -20.8), 'Bos': V(.4, 2.4, -20.5)}
    rng = np.random.default_rng(7)

    def near(p, r=.6):
        return p + V(rng.uniform(-r, r), rng.uniform(-.2, .4), rng.uniform(-r, r))

    # Raka
    for t, d in zip(HOOK, (HOOK[0], HOOK[1], HOOK[2])):
        S.append((t, 'Raka', 'bohlam', bulb_at(d)))
    S += [(5.3, 'Raka', 'percik', G['Anak1'] + V(1.0, .9, 1.2)), (6.2, 'Raka', 'percik', G['Anak2'] + V(-.9, 1.1, 1.4)),
          (13.05, 'Raka', 'percik', G['Anak4'] + V(-1.4, .8, 2.0)), (SARI_LAMPU, 'Raka', 'bohlam', bulb_at(SARI_LAMPU)),
          (20.1, 'Raka', 'percik', G['Anak2'] + V(1.3, 1.6, .8)), (23.3, 'Raka', 'percik', G['Anak3'] + V(1.6, 1.5, 1.0)),
          (SATE, 'Raka', 'bohlam', LAMPU_SATE), (DURIAN, 'Raka', 'bohlam', LAMPU_DURIAN), (PADAM, 'Raka', 'bohlam', POLE_LAMP)]
    # Gerombolan: lantai dan tiang di sekitar Raka
    hook = [(.35, 'Anak1'), (1.05, 'Anak2'), (1.8, 'Anak3'), (2.35, 'Bos'), (3.2, 'Anak4')]
    for t, w in hook:
        S.append((t, w, 'percik', near(V(-1.0 + 1.3 * t, .1, 5.4), .9)))
    S += [(4.5, 'Bos', 'percik', near(V(.6, 2.2, 1.6))), (5.05, 'Anak4', 'koper', None),
          (5.62, 'Anak1', 'balon', V(-5.0, 4.6, 3.6))]
    for i, w in enumerate(('Anak1', 'Anak2', 'Bos', 'Anak3', 'Anak4')):
        S.append((6.6 + .15 * i, w, 'percik', near(V(-.2 + .4 * i, 2.0, -1.5), .5)))
    S += [(7.984, 'Anak2', 'panci', PANCI + V(0, .1, -.42)), (8.45, 'Anak1', 'percik', near(V(-.4, 2.4, -1.6), .3)),
          (9.05, 'Anak3', 'percik', near(V(.5, 3.0, -1.6), .3))]
    for t, w, x in ((10.9, 'Anak4', -1.6), (11.3, 'Bos', .2), (11.7, 'Anak1', 1.6)):
        S.append((t, w, 'percik', V(x, .05, -.9)))
    for i, (t, w) in enumerate(((12.70, 'Anak2'), (12.95, 'Anak3'), (13.20, 'Anak4'), (13.50, 'Bos'))):
        S.append((t, w, 'kaleng', i))
    S += [(14.6, 'Anak1', 'percik', near(V(4.6, 2.2, 6.0))), (15.4, 'Anak2', 'percik', near(V(5.0, 3.0, 9.0))),
          (17.3, 'Bos', 'percik', near(V(4.8, 2.6, 7.0)))]
    for t in (19.8, 20.4, 21.0, 21.6):
        S.append((t, 'Bos', 'percik', near(V(rng.uniform(-5, 5), rng.uniform(1, 3.5), rng.uniform(-8, 2)), .2)))
    for i, w in enumerate(('Anak1', 'Anak2', 'Anak3', 'Anak4')):
        S.append((22.3 + .3 * i, w, 'percik', near(V(-3 + 2 * i, 1.6, -1.0), .5)))
    for i, w in enumerate(('Anak1', 'Anak2', 'Anak3', 'Anak4')):
        S.append((23.7 + .3 * i, w, 'spanduk', V(-3.0 + 2.1 * i, 6.0 + .25 * (-1) ** i, BANNER_Z)))
    S += [(25.6, 'Bos', 'percik', near(V(-4.8, 3.0, 1.0))), (26.2, 'Anak2', 'percik', near(V(4.8, 2.5, 2.0))),
          (27.4, 'Anak1', 'percik', near(V(1.5, .2, 10.0))), (28.0, 'Anak3', 'percik', near(V(-2.4, 2.0, 11.0)))]
    for t, w in ((29.2, 'Anak1'), (30.2, 'Anak2'), (30.9, 'Anak3'), (31.3, 'Anak4'), (32.2, 'Bos'),
                 (32.9, 'Anak2'), (33.4, 'Anak1')):
        S.append((t, w, 'motor', None))
    for t, w in ((36.3, 'Anak1'), (36.6, 'Anak3'), (36.9, 'Anak2'), (37.2, 'Anak4'), (37.5, 'Bos'),
                 (37.8, 'Anak1'), (38.1, 'Anak2'), (38.8, 'Anak4'), (39.2, 'Bos'), (40.0, 'Anak2'), (40.3, 'Anak1')):
        S.append((t, w, 'acak', None))
    S.append((TOREN_BOCOR, 'Anak3', 'toren', TOREN_TANK + V(1.25, -.4, .3)))
    S.append((43.35, 'Bos', 'nyasar', None))
    return sorted(S, key=lambda s: s[0])


SHOTS = _shots()


def shots_by(who):
    return [s for s in SHOTS if s[1] == who]


@lru_cache(None)
def _acak_dir(t):
    r = np.random.default_rng(int(t * 100))
    return V(r.uniform(-1, 1), r.uniform(.05, .7), r.uniform(-1, 1))


def weapon(m, hand, R, t, times, flash_ok=True):
    """Pistol di tangan, sumbu Z lokal = laras. Mengembalikan posisi moncong."""
    dt = min((t - a for a in times if t >= a - .018), default=2.)
    kick = max(0., 1. - abs(dt) / .2)
    R = R @ tilt(-.3 * kick)

    def at(x, y, z):
        return hand + R @ V(x, y, z)

    m.box(at(0, -.02, .0), (.1, .3, .12), 156, R=R @ tilt(-.2))
    m.box(at(0, .13, .17), (.14, .15, .56), 156, R=R)
    m.box(at(0, .2, .18), (.15, .05, .55), 157, R=R)
    muzzle = at(0, .14, .47)
    if 0 <= dt < .1:
        k = 1.25 - .85 * dt / .1
        if flash_ok:
            m.uniforms.update(flash=max(m.uniforms.get('flash', 0.), k * .3), burst=muzzle)
        for j in range(9):
            u = j * pi * 2 / 9
            m.rod(muzzle, muzzle + R @ V(.36 * cos(u), .36 * sin(u), .35 + .25 * sin(j * 4)) * k, .035, 195)
        m.ball(muzzle + R @ V(0, 0, .28 * k), V(.2, .2, .55) * k, 178, R=R)
        m.ball(muzzle + R @ V(0, 0, .1), V(.12, .12, .12) * k, 195)
    for a in times:                                     # selongsong & asap
        e = t - a
        if 0 <= e < .75:
            c = hand + R @ V(.1, .25, .12) + R @ V(1.5, .4, -.5) * e + up * (2.2 * e - 4.9 * e * e)
            if c[1] < .03:
                c = V(c[0], .03, c[2])
            m.rod(c, c + R @ (rot(e * 40) @ V(0, 0, .09)), .022, 165, n=5)
        if 0 <= e < .7:
            m.air.emit(muzzle + R @ V(0, 0, .2 + .5 * e) + up * (.35 * e), .1 + .55 * e, .42 * (1 - e / .7), 3, a * 13)
    return muzzle


def tracer(m, muzzle, target, t, ts):
    dt = t - ts
    if 0 <= dt < .07 and target is not None:
        a = lerp(muzzle, target, max(0., dt / .07 - .35))
        b = lerp(muzzle, target, min(1., dt / .07 + .2))
        m.rod(a, b, .022, 195, n=5)


def aim_of(who, t, default):
    """Titik sasaran untuk tembakan terdekat (untuk mengarahkan lengan)."""
    best, bt = None, 9.
    for s in SHOTS:
        if s[1] != who:
            continue
        d = s[0] - t
        if -.35 < d < .55 and abs(d) < bt:
            best, bt = s, abs(d)
    if best is None:
        return default, None
    return target_point(best, t), best


def target_point(s, t):
    ts, who, kind, p = s
    if kind == 'koper':
        return raka_case(ts)
    if kind == 'kaleng':
        return KERUPUK + V(-.35 + .3 * p, 1.45, -.2 + .25 * (p % 2))
    if kind == 'motor':
        return motor_pos(ts) + V(0, 1.2, .5)
    if kind == 'acak':
        return actor_pos(who, ts) + V(0, 2.4, 0) + _acak_dir(ts) * 9
    if kind == 'nyasar':
        return V(1.6, 3.0, -26.4)
    return p


# ------------------------------------------------------------------ motor & Sari
MOTOR_ARRIVE = Route([(13.9, -.3, 40.), (14.4, -.3, 30.), (15.0, -.3, 19.0), (15.6, -.3, 11.6), (15.95, -.3, 9.0)])
M0 = V(-.3, 0, 9.0)
M_END = V(-.3, 0, -30.5)


def motor_pos(t):
    if t < 15.95:
        return MOTOR_ARRIVE.pos(t)
    if t < 28.6:
        return M0
    u = ease(28.6, 35.0, t)
    return M0 + (M_END - M0) * u


def motor_yaw(t):
    skid = ease(15.0, 15.85, t) - ease(27.3, 28.5, t)
    wobble = .05 * sin(t * 9) * (ease(28.6, 29.2, t) - ease(34.0, 35.0, t))
    return pi - .85 * skid * (1 - .1 * sin(max(0, t - 15.85) * 7) * exp(-max(0, t - 15.85) * 3)) + wobble


def motor_speed(t):
    if t < 15.95:
        return 1. - ease(15.2, 15.95, t)
    if t < 28.6:
        return 0.
    return sin(pi * ease(28.6, 35.0, t))


def seat(t, pillion=False):
    o, A = motor_pos(t), rot(motor_yaw(t))
    return o + A @ V(0, 1.5, -.85 if pillion else -.2)


def draw_motor(m, t):
    o, yaw = motor_pos(t), motor_yaw(t)
    spin = -t * 14 * (motor_speed(t) + .15)
    steer = .3 * (ease(15.0, 15.6, t) - ease(15.6, 16.2, t))
    at = moped(m, o, yaw, 172, steer=steer, spin=spin)
    shadow(m, o, (.6, 1.6))
    sp = motor_speed(t)
    rev = ease(15.9, 16.2, t) * (1 - ease(27.4, 27.6, t))
    if sp > .2 or rev > .5:
        ex = at(.2, .55, -1.5)
        m.air.smoke(ex, t * 3, r=.35)
    if 15.2 < t < 16.4:            # semburan air dari ban yang menyamping
        age = t - 15.2
        for j in range(14):
            a = j * .45
            p = at(-.5 + .07 * j, .1, -1.1) + rot(yaw) @ V(-1.6 * age * (1 + .3 * sin(j)), 1.7 * age * (1 + .5 * cos(j * 2)) - 4.5 * age * age, .4 * sin(a))
            if p[1] > 0:
                m.ball(p, .07, 194)
    return at


def sari(m, t):
    o, yaw = motor_pos(t), motor_yaw(t)
    A = rot(yaw)
    hip = seat(t)
    bars = [o + A @ V(-.5, 1.88, .8), o + A @ V(.5, 1.88, .8)]
    shout = ease(15.95, 16.2, t) - ease(18.1, 18.4, t)
    shake = ease(63.3, 63.5, t)
    turn = .9 * shout * (1 if t < 30 else 0) + .45 * sin((t - 63.3) * 9) * shake * (1 - ease(64.4, 64.8, t))
    hands = list(bars)
    if shout > .3:                    # menunjuk lampu sambil tetap memegang gas
        hands[0] = o + A @ V(-.55 + .25 * sin(t * 6), 2.6 + .3 * sin(t * 7), .4)
    lean = .22 + .15 * motor_speed(t)
    feet = [(o + A @ V(-.42, .55, .15), None), (o + A @ V(.42, .55, .15), None)]
    expr = 'surprised' if 15.9 < t < 18.4 or 28.6 < t < 35 else ('sad' if t > 63 else 'smile')
    if t > 34.5 and t < 63:
        expr = 'squint'
    head, H = dress_pose(m, t, SARI, o, yaw=yaw, turn=turn, lean=lean, hip_anchor=hip, hands=hands,
                   feet=feet, expression=expr, id='sari')
    # Helm terbuka kuning dan syal merah berkibar.
    flap = sin(t * 13) * (.2 + motor_speed(t))
    for j in range(5):
        a = hip + rot(yaw) @ V(.0, 1.12, -.25 - .22 * j) + up * (.04 * j * flap)
        m.ball(a, (.12, .08, .14), 175)


# ------------------------------------------------------------------ Raka
R_SLIDE = (V(-4.4, 0, 6.7), V(-.3, 0, 5.4))
H0 = V(.35, 0, 2.65)
R1 = V(1.4, 0, -27.0)
P1 = V(2.55, 0, -24.9)
GL = V(3.75, POND_Y + .05, -24.75)

RUN1 = Route([(1.45, -.3, 5.4), (2.2, 1.5, 4.6), (2.8, 1.2, 3.4), (3.3, .35, 2.65), (9.8, .35, 2.65),
              (10.25, -1.4, 2.3), (10.75, -2.9, .35)])
RUN2 = Route([(12.2, 3.0, .45), (12.6, 3.5, 1.4), (13.4, 3.3, 4.2), (14.3, 2.2, 7.6), (14.5, 2.15, 7.9),
              (18.6, 2.15, 7.9), (19.3, 1.25, 7.4), (19.95, 1.25, 7.4), (20.75, 2.95, 7.6), (21.5, 2.95, 7.6),
              (22.3, 1.6, 7.15), (22.95, 1.6, 7.15), (23.75, 2.75, 7.7), (24.55, 2.75, 7.7), (25.5, 2.15, 7.9),
              (27.25, 2.15, 7.9)])


def _raka_face2(ts):
    return lerp(RUN2.heading(ts, pi), pi, ease(13.9, 14.5, ts))
WALK3 = Route([(35.6, -2.4, -29.0), (36.6, -2.4, -29.0), (38.4, -1.0, -28.3), (40.2, .4, -27.6),
               (42.0, 1.4, -27.0), (59.5, 1.4, -27.0), (60.25, P1[0], P1[2]), (64.9, P1[0], P1[2])])


def raka_pos(t):
    t = clock(t)
    if t < 1.45:
        u = ease(-0.6, 1.45, t) * .55 + .45 * min(1, max(0, (t + .6) / 2.05))
        return lerp(R_SLIDE[0], R_SLIDE[1], u)
    if t < 10.75:
        return RUN1.pos(t)
    if t < 12.2:
        return lerp(V(-2.9, 0, .35), V(3.0, 0, .45), ease(10.75, 12.2, t) * .4 + .6 * (t - 10.75) / 1.45)
    if t < 27.25:
        return RUN2.pos(t)
    if t < 35.6:
        return seat(t, True) * V(1, 0, 1)
    return WALK3.pos(t)


def raka_case(t):
    return raka_pos(t) + V(-.45, 1.05, .2)


def raka(m, t, show_ring=0.):
    t = clock(t)
    shots = shots_by('Raka')
    times = [s[0] for s in shots]
    expr = 'determined'
    lid = 1. - ease(MELEK - .05, MELEK + .12, t)
    hip = None
    feet = None
    lean = 0.
    turn = 0.
    nod = 0.
    bank = 0.
    o = raka_pos(t)
    yaw = 0.
    case_hand = 0
    target, cur = aim_of('Raka', t, None)
    hands = [None, None]
    if t < 1.45:                                      # meluncur menyamping, menembak ke atas
        yaw = pi / 2
        A = rot(yaw)
        hip = o + A @ V(0, .62, -.35)
        lean = -1.0
        feet = [(o + A @ V(-.2, .02, .55), None), (o + A @ V(.22, .25, .85), None)]
        nod = .55
        case_hand = 0
        hands[0] = o + A @ V(-.75, .7, -.4)
        for j in range(10):
            p = o + A @ V(.3 * sin(j * 2.1), .0, -.3 - .25 * j) + V(0, .05, 0)
            m.air.emit(p + up * (.1 + .05 * j), .15 + .02 * j, .35, 3, j + t * 3)
    elif t < 10.75:
        feet, c, yaw, phase = gait(t, RUN1, .82, .69, fallback=pi)
        o = c
        crouch = ease(3.1, 3.5, t) * (1 - ease(9.7, 9.9, t))
        peek = sum(sin(pi * ease(a - .45, a + .5, t)) for a in (5.3, 6.2))
        duck = sin(pi * ease(7.95, 8.9, t))
        moving = 1 - crouch
        A = rot(yaw)
        if crouch > .01:
            yaw = lerp(yaw, pi, crouch)
            A = rot(yaw)
            hip = o + A @ V(0, lerp(1.36, .86 + .5 * peek - .25 * duck, crouch), -.12 * crouch)
            lean = .32 * crouch - .1 * peek + .25 * duck
            if crouch > .99:
                feet = [(o + rot(pi) @ V(-.32, 0, .25), 101, rot(pi)), (o + rot(pi) @ V(.3, 0, -.15), 102, rot(pi))]
        else:
            lean = .25
        expr = 'surprised' if 7.95 < t < 9.0 else 'determined'
        hands[0] = o + A @ V(-.6, 1.3 + .5 * crouch, .25 - .1 * crouch)
        if t > 9.8:
            lean = .35
    elif t < 12.2:                                    # meluncur di bawah gerobak
        yaw = pi / 2
        A = rot(yaw)
        low = sin(pi * ease(10.7, 12.25, t))
        hip = o + A @ V(0, .55 - .1 * low, -.3)
        lean = -.9 - .55 * low
        nod = .7 * low
        feet = [(o + A @ V(-.2, .02, .75), None), (o + A @ V(.2, .12, 1.0), None)]
        hands[0] = o + A @ V(-.7, .45, -.3)
        expr = 'determined'
        for j in range(6):
            m.air.emit(o + A @ V(.2 * sin(j), .1, -.4 - .3 * j), .2, .3, 3, j + t * 5)
    elif t < 27.25:
        feet, c, yaw, phase = gait(t, RUN2, .75, .8, face=_raka_face2)
        o = c
        A = rot(yaw)
        standing = ease(14.2, 14.5, t)
        if standing > 0:
            face = pi - 1.1 * (ease(15.8, 16.3, t) - ease(18.2, 18.8, t)) - .5 * ease(26.6, 27.2, t)
            yaw = lerp(yaw, face, standing)
            A = rot(yaw)
            bob = .06 * sin(t * 5)
            strafe = ease(18.5, 18.9, t) * (1 - ease(25.3, 25.8, t))
            hip = o + V(0, 1.36 + bob - .2 * sin(pi * ease(26.85, 27.25, t)) - .22 * strafe, 0)
        lean = .25 * (1 - standing) + .08
        expr = 'smile' if 16.4 < t < 18.3 else 'determined'
        hands[0] = o + A @ V(-.6, 1.4, .3)
    elif t < 35.6:                                    # lompat ke boncengan lalu naik motor
        s = seat(t, True)
        jump = ease(27.25, 28.5, t)
        o0 = RUN2.pos(27.25)
        yaw0 = pi
        A = rot(motor_yaw(t))
        if jump < 1:
            arc = o0 * (1 - jump) + (s - up * 1.5) * jump + up * 1.6 * sin(pi * jump)
            o = arc
            hip = arc + up * (1.36 - .5 * sin(pi * jump))
            yaw = lerp(yaw0, motor_yaw(t), jump)
            lean = .35 * sin(pi * jump)
            feet = [(arc + rot(yaw) @ V(-.25, .3 * sin(pi * jump), -.2), None),
                    (arc + rot(yaw) @ V(.25, .5 * sin(pi * jump), .1), None)]
        else:
            hip = s
            o = s * V(1, 0, 1)
            yaw = motor_yaw(t)
            back = ease(29.0, 29.4, t)
            feet = [(o + A @ V(-.45, .55, .05), None), (o + A @ V(.45, .55, .05), None)]
            lean = .1
            if t > 35.0:                               # turun
                d = ease(35.0, 35.6, t)
                hip = lerp(s, WALK3.pos(35.6) + up * 1.36, d)
                o = hip * V(1, 0, 1)
                feet = [(lerp(o + A @ V(-.45, .55, .05), WALK3.pos(35.6) + V(-.2, 0, 0), d), None),
                        (lerp(o + A @ V(.45, .55, .05), WALK3.pos(35.6) + V(.2, 0, 0), d), None)]
        hands[0] = seat(t) + A @ V(-.35, .6, .15) if jump >= 1 else o + rot(yaw) @ V(-.7, 2.0, .3)
        expr = 'determined'
    else:
        feet, c, yaw, phase = gait(t, WALK3, .6, 1.0, fallback=.4)
        o = c
        A = rot(yaw)
        hip = o + up * (1.36 + .03 * sin(t * 3))
        dodge = sum(sin(pi * ease(a - .2, a + .55, t)) for a in (37.5, 39.2, 43.35))
        lean = .05 - .3 * dodge
        bank = .25 * dodge
        expr = 'determined' if t < 47.7 else 'smile'
        if t > 44.8:
            yaw = lerp(yaw, .25, ease(44.8, 45.5, t))
        point = sin(pi * ease(43.95, 44.85, t))
        if point > 0:
            hands[0] = o + rot(yaw) @ V(-.9, 2.1, .9 * point)
        crouch = sin(pi * ease(60.05, 61.8, t))
        if t > 59.5:
            yaw = lerp(yaw, yaw_to(P1, GL), ease(59.5, 60.2, t))
            A = rot(yaw)
            hip = o + A @ V(0, 1.36 - .55 * crouch, -.15 * crouch)
            lean = .5 * crouch
            if t > 62.1:
                yaw = lerp(yaw, -.35, ease(62.1, 62.9, t))
        if t > 60.25:
            F = rot(yaw_to(P1, GL))
            feet = [(P1 + F @ V(-.3, 0, -.1), 105, F), (P1 + F @ V(.3, 0, .15), 106, F)]
        expr = 'smile' if t > 47.7 else expr
        if t > MELEK:
            expr = 'surprised' if t < MELEK + .4 else 'smile'
        if 41.9 < t < 42.6:
            expr = 'smile'
    A = rot(yaw)
    if hip is None:
        hip = o + up * 1.36
    k = kick(t, times)
    if 1.45 <= t < 27.25 or t >= 35.6:
        hip = hip + A @ V(0, -.04 * k, -.13 * k)
        lean -= .22 * k
        nod -= .2 * k
    # Tangan kanan memegang pistol, mengarah ke sasaran.
    shoulder = hip + A @ V(.39, .87, .03)
    gun_dir = None
    if target is not None:
        gun_dir = unit(target - shoulder)
    elif t < 35.6 or t < 44:
        gun_dir = unit(A @ V(.15, .35, 1))
    pickup = 0.
    if t > 59.5:
        gun_dir = None
    if gun_dir is not None:
        hands[1] = shoulder + gun_dir * .95
    elif t > 59.5:
        reach = ease(59.9, PUNGUT, t) - ease(ANGKAT, 61.9, t)
        rest = hip + A @ V(.5, .2, .3)
        hands[1] = lerp(rest, GL + V(0, .05, 0), reach)
        wear = ease(PAKAI[0], PAKAI[1], t)
        if t > ANGKAT:
            hands[1] = lerp(lerp(GL, rest + up * .5, ease(ANGKAT, 61.9, t)), hip + A @ V(.2, 1.4, .55), wear - ease(63.1, 63.6, t))
    else:
        lift = sin(pi * ease(53.85, 55.45, t))
        hands[1] = hip + A @ V(.55, .05 + .75 * lift, .25 + .35 * lift)
    if case_hand == 0 and t < 35.6 and (hands[0] is not None):
        pass
    head, H = dress_pose(m, t, RAKA, o, yaw=yaw, turn=turn, nod=nod, lean=lean, bank=bank, hip_anchor=hip,
                   hands=hands, feet=feet, expression=expr, id='raka')
    if t < 35.6 and hands[0] is not None:
        suitcase(m, hands[0], rot(yaw) @ roll(.1 * sin(t * 6)))
    if gun_dir is not None:
        R = face_R(gun_dir)
        muz = weapon(m, hands[1], R, t, times)
        if cur is not None:
            tracer(m, muz, target_point(cur, t), t, cur[0])
    elif t < 59.5:
        spin = ease(54.0, 55.3, t)
        if 0 < spin < 1:                               # putar pistol di jari: "mata yang merem sudah siap"
            weapon(m, hands[1], A @ tilt(1.2 + 4 * pi * spin), t, [])
        else:
            weapon(m, hands[1], A @ tilt(1.2), t, [])
    eyelid(m, head, H, lid)
    if show_ring > 0:
        ring(m, head, H, show_ring)
    if t > PAKAI[1] - .25:
        sunglasses(m, head, H, gold=True)
    elif t > ANGKAT:
        g = hands[1]
        m.ball(g + V(-.15, .05, 0), (.12, .08, .04), 166, R=face_R(V(0, 0, 1)))
        m.ball(g + V(.15, .05, 0), (.12, .08, .04), 166, R=face_R(V(0, 0, 1)))
        m.rod(g + V(-.04, .05, 0), g + V(.04, .05, 0), .02, 165)
    if t < 12.3 or 35.6 < t:
        shadow(m, o)
    return head, H


# ------------------------------------------------------------------ Bos & anak buah
GPOS = {'Anak1': V(-3.0, 0, -16.5), 'Anak2': V(3.0, 0, -16.5), 'Anak3': V(-4.0, 0, -21.5),
        'Anak4': V(3.8, 0, -20.8), 'Bos': V(.4, 0, -20.5)}
POND_SEAT = {'Anak1': V(4.3, 0, -22.7), 'Anak2': V(6.6, 0, -22.6), 'Anak3': V(6.9, 0, -24.9),
             'Anak4': V(5.0, 0, -25.1), 'Bos': V(5.3, 0, -24.0)}
DARK_ROUTE = {
    'Anak1': Route([(35.6, -3.0, -16.5), (37.0, -2.4, -17.4), (38.5, -1.3, -19.6), (40.45, -.2, -21.0)]),
    'Anak2': Route([(35.6, 3.0, -16.5), (37.4, 2.6, -18.0), (39.0, 1.9, -19.8), (40.45, .75, -21.0)]),
    'Anak3': Route([(35.6, -4.0, -21.5), (37.5, -4.6, -21.0), (39.7, -4.6, -21.0), (40.8, -.5, -23.2), (41.75, 2.6, -23.6)]),
    'Anak4': Route([(35.6, 3.8, -20.8), (38.0, 3.2, -21.4), (40.0, 2.6, -21.9), (41.6, 3.0, -23.9)]),
    'Bos': Route([(33.2, 2.8, -19.8), (36.0, 2.8, -19.8), (38.5, 2.4, -21.0), (40.5, 2.7, -22.6), (41.9, 3.0, -23.4)]),
}


def _fight_route(who):
    """Baku tembak: anak buah tidak pernah diam, bergeser antar posisi lalu berhenti sebentar untuk menembak."""
    idx = 0 if who == 'Bos' else int(who[-1])
    rng = np.random.default_rng(31 + idx)
    base = GPOS[who]
    end = 31.9 if who == 'Bos' else 35.6
    spans = [(0., 17.7), (21.95, end)] if who == 'Bos' else [(0., end)]
    keys = []
    for a, b in spans:
        t = a
        keys.append((t, *(base + (V(0, 0, 0) if a else V(rng.uniform(-1, 1), 0, rng.uniform(-.6, .6))))))
        while t < b - 2.2:
            hold = rng.uniform(.35, .8)
            t += hold
            keys.append((t, *keys[-1][1:]))
            t += rng.uniform(.55, .85)
            off = V(rng.uniform(-1.5, 1.5), 0, rng.uniform(-1.0, .9))
            keys.append((t, *(base + off)))
        keys.append((b - .7, *base))
        keys.append((b, *base))
    if who == 'Bos':
        keys.insert([k[0] for k in keys].index(21.95), (18.4, *base))
    if who in ('Anak1', 'Anak2'):                 # beri ruang kamera orbit Bos (18.6-22)
        side = V(-1.7 if who == 'Anak1' else 1.7, 0, -1.6)
        keys = [k for k in keys if not 17.0 < k[0] < 22.9]
        keys += [(17.6, *(base + side)), (22.3, *(base + side))]
        keys.sort(key=lambda k: k[0])
    return Route([(k[0], k[1], k[3]) for k in keys])


FIGHT = {w: _fight_route(w) for w in GPOS}
# Merunduk saat peluru Raka nyaris kena, plus refleks acak.
DUCK = {'Anak1': (5.3, 9.1, 26.0), 'Anak2': (6.2, 20.1, 14.6), 'Anak3': (23.3, 8.4, 28.1),
        'Anak4': (13.05, 4.2, 25.6), 'Bos': (4.9, 13.0, 26.9)}


def actor_pos(who, t):
    if who == 'Raka':
        return raka_pos(t)
    if who == 'Bos' and 31.9 < t < 33.2:
        return lerp(GPOS['Bos'], V(2.8, 0, -19.8), ease(31.9, 32.6, t))
    if t < 35.6 and not (who == 'Bos' and t >= 33.2):
        return FIGHT[who].pos(t)
    fall = JATUH[who]
    if t < fall:
        r = DARK_ROUTE[who]
        if who == 'Anak1' or who == 'Anak2':
            if t > TABRAK:                         # memantul setelah bertabrakan
                back = V(-1.4, 0, .1) if who == 'Anak1' else V(1.2, 0, .3)
                return r.pos(40.45) + back * ease(TABRAK, TABRAK + .35, t) + \
                    (POND_SEAT[who] - r.pos(40.45) - back) * V(.6, 0, .6) * ease(TABRAK + .3, fall, t)
        return r.pos(t)
    return POND_SEAT[who]


def goon(m, t, who, spec):
    t = clock(t)
    shots = shots_by(who)
    times = [s[0] for s in shots if s[2] != 'nyasar' or True]
    o = actor_pos(who, t)
    fall = JATUH[who]
    raka_p = raka_pos(t) + up * 2.4
    target, cur = aim_of(who, t, raka_p)
    yaw = yaw_to(o, raka_p)
    yaw0 = yaw_to(GPOS[who], V(0, 0, 4))           # arah kaki tetap saat berdiri
    feet = None
    hip = None
    lean = .05
    bank = 0.
    turn = 0.
    expr = 'determined' if who != 'Bos' else 'smile'
    hands = [None, None]
    idx = int(who[-1]) if who != 'Bos' else 0
    in_pond = t >= fall
    if who == 'Bos' and 19.4 < t < 21.75:          # berputar 360° sambil menembak
        spin = ease(19.45, 21.7, t)
        yaw = yaw_to(o, raka_p) + 2 * pi * spin
        lean = .1
        bank = .12 * sin(pi * spin)
        target = o + up * 2.4 + rot(yaw) @ V(.2, .1, 6)
    if 21.9 < t < 25.1 and who != 'Bos':           # koreografi anak buah
        beat = (t - 21.95) * 2.4 + idx * .5
        lean = .1 + .12 * sin(beat * pi)
        bank = .18 * sin(beat * pi + idx)
        turn = .3 * sin(beat * pi * .5)
    if 31.9 < t < 33.2 and who == 'Bos':
        lean = -.3 * sin(pi * ease(31.9, 32.6, t))
        bank = .5 * sin(pi * ease(31.9, 32.6, t))
    dark = t > 33.85
    if dark and not in_pond:
        r = DARK_ROUTE[who]
        feet, c, yaw_r, phase = gait(t, r, .55, 1.0, fallback=yaw0, idbase=500)
        if who in ('Anak1', 'Anak2') and t > TABRAK:     # terpental: kaki melayang, bukan menapak
            hop = abs(sin(pi * ease(TABRAK, TABRAK + .35, t)))
            feet = [(actor_pos(who, t) + rot(yaw0) @ V(-.24, .1 + .5 * hop, .1), None),
                    (actor_pos(who, t) + rot(yaw0) @ V(.26, .25 + .4 * hop, -.1), None)]
        o = actor_pos(who, t)
        yaw = yaw_r + .6 * sin(t * 2.3 + idx)
        expr = 'surprised'
        lean = .08 + .1 * sin(t * 5 + idx)
        hands[0] = o + rot(yaw) @ V(-.6, 2.2 + .2 * sin(t * 4 + idx), .9)
        if who == 'Anak3' and TOREN_BOCOR + .2 < t < 39.9:
            expr = 'sad'
        if abs(t - TABRAK) < .3 and who in ('Anak1', 'Anak2'):
            expr = 'surprised'
            lean = -.35
        pre = ease(fall - .55, fall, t)
        if pre > 0:                                  # jatuh ke kolam
            seatp = POND_SEAT[who]
            o = lerp(o, seatp, pre)
            hip = o + up * (1.36 + 1.1 * sin(pi * pre) - .6 * pre)
            lean = -.9 * pre
            feet = [(o + rot(yaw) @ V(-.25, .4 + 1.2 * pre, .4 * pre), None), (o + rot(yaw) @ V(.25, .7 + 1.3 * pre, .5 * pre), None)]
    if in_pond:
        o = POND_SEAT[who]
        yaw = yaw_to(o, V(1.4, 0, -27.0)) + .5 * sin(t * .9 + idx) if who == 'Bos' else yaw_to(o, POND) + pi + .4 * sin(t * .7 + idx)
        hip = o + up * (POND_Y - .35 + .05 * sin(t * 2 + idx))
        lean = -.15
        feet = [(o + rot(yaw) @ V(-.25, POND_Y - .5, .6), None), (o + rot(yaw) @ V(.25, POND_Y - .5, .65), None)]
        expr = 'sad' if who != 'Bos' else ('surprised' if t < 58.5 else 'sad')
        hands[0] = o + rot(yaw) @ V(-.75, POND_Y + .3 + .25 * abs(sin(t * 4 + idx)), .45)
        splash(m, t, o, fall)
    A = rot(yaw)
    if hip is None:
        hip = o + up * 1.36
    real_t = [s[0] for s in shots if s[2] != 'nyasar']
    k = kick(t, real_t)
    nod = -.22 * k
    if not in_pond:
        duck = max([sin(pi * ease(d - .15, d + .65, t)) for d in DUCK[who]] + [0.])
        if who == 'Bos' and 19.4 < t < 21.75:
            duck = 0.
        hip = hip + A @ V(0, -.5 * duck - .05 * k, -.12 * k)
        lean += .35 * duck - .22 * k
        bank += .08 * k * (1 if idx % 2 else -1)
    shoulder = hip + A @ V(.39, .87, .03)
    if dark or in_pond:
        target = (o + up * 2.4 + _acak_dir(round(t * 2) / 2) * 6) if cur is None else target_point(cur, t)
        if who == 'Bos' and in_pond:
            target = hip + A @ V(.3, 1.6, 3)
    gun_dir = unit(target - shoulder)
    hands[1] = shoulder + gun_dir * .95
    if who != 'Bos' and 21.9 < t < 25.1 and cur is None:
        hands[1] = shoulder + unit(A @ V(.3 * sin((t - 22) * 4.8 + idx), .6 + .4 * cos((t - 22) * 2.4 + idx), 1)) * .95
        gun_dir = unit(hands[1] - shoulder)
    if hands[0] is None:
        hands[0] = shoulder + A @ V(-.85, -.35, .45) if who != 'Bos' else hip + A @ V(-.6, .5, .5)
    if not dark and not in_pond and feet is None:
        A0 = rot(yaw0)
        if t > 33.2 and who == 'Bos':
            feet = [(o + A0 @ V(-.24, 0, .05), 900, A0), (o + A0 @ V(.26, 0, -.05), 900, A0)]
        else:
            fr = FIGHT[who]
            feet, c, _, _ = gait(t, fr, .55, 1.0, face=lambda ts: yaw_to(fr.pos(ts), raka_pos(ts)))
        if who == 'Bos' and 19.4 < t < 21.75:
            feet = [(o + rot(yaw) @ V(-.22, 0, 0), None), (o + rot(yaw) @ V(.22, .15 * abs(sin(t * 6)), 0), None)]
        if who == 'Bos' and 31.9 < t < 33.3:             # lompat menghindar: kaki melayang
            hop = sin(pi * ease(31.9, 32.6, t))
            feet = [(o + A0 @ V(-.24, .08 + .6 * hop, .05), None), (o + A0 @ V(.26, .08 + .45 * hop, -.05), None)]
    head, H = dress_pose(m, t, spec, o, yaw=yaw, turn=turn, nod=nod, lean=lean, bank=bank, hip_anchor=hip,
                   hands=hands, feet=feet, expression=expr, id=who)
    flash_ok = True
    real = [s for s in shots if s[2] != 'nyasar']
    tms = [s[0] for s in real]
    click = who == 'Bos' and in_pond
    muz = weapon(m, hands[1], face_R(gun_dir), t, [57.3] if click else tms, flash_ok=not click)
    if click and 57.3 <= t < 57.4:
        m.uniforms.update(flash=0.)
    if cur is not None:
        tracer(m, muz, target_point(cur, t), t, cur[0])
    if who == 'Bos':
        if t < LELE_SENGGOL:
            sunglasses(m, head, H, gold=True)
    else:
        sunglasses(m, head, H)
    if not in_pond:
        shadow(m, o)
    if who == 'Anak3' and TOREN_BOCOR + .2 < t:
        drip(m, t, head)
    return head, H


def splash(m, t, o, fall):
    age = t - fall
    if age < 0:
        return
    if age < 1.2:
        for j in range(22):
            a = j * 2.4
            r = (1.0 + .7 * sin(j * 1.7)) * age * 2.2
            y = POND_Y + 3.2 * age * (1 + .4 * cos(j)) - 6 * age * age
            if y > POND_Y - .1:
                m.ball(o + V(r * cos(a), y, r * sin(a)), .09 * (1.2 - age), 194)
    for k in range(2):
        ra = (age * 1.6 + k * .9) % 2.4
        if ra < 2.2:
            for j in range(16):
                a = j * 2 * pi / 16
                m.ball(o + V(.5 + ra * cos(a), POND_Y + .03, .5 + ra * sin(a)) - V(.5, 0, .5), (.08, .015, .08), 194)


def drip(m, t, head):
    for j in range(6):
        y = (t * 3 + j * .37) % 2.0
        m.ball(head + V(.3 * sin(j * 2), -y, .3 * cos(j * 2)), .04, 194)


# ------------------------------------------------------------------ penjual dan figuran
VENDORS = [(SATEP, V(-6.4, 0, -6.2), pi / 2, 'sate'), (DURIANP, V(6.4, 0, -12.2), -pi / 2, 'durian'),
           (IBU, V(-6.4, 0, 3.6), pi / 2, 'mainan')]


def vendor(m, t, spec, o, yaw, role):
    t = clock(t)
    A = rot(yaw)
    danger = any(abs(t - s[0]) < .8 for s in SHOTS)
    clap = ease(25.2, 25.5, t) - ease(26.9, 27.3, t)
    hide = (.75 if danger else .25) * (1 - clap)
    if t > 28.6:
        hide = 1.
    hip = o + up * (1.36 - .75 * hide)
    lean = .1 + .35 * hide
    hands = [None, None]
    if clap > .2:
        c = abs(sin((t - 25.2) * 9))
        hands = [hip + A @ V(-.12 - .25 * c, 1.15, .55), hip + A @ V(.12 + .25 * c, 1.15, .55)]
    elif role == 'sate':
        hands[1] = hip + A @ V(.55, .5 + .15 * sin(t * 14), .6 + .1 * cos(t * 14))
        m.box(hands[1] + A @ V(0, .15, .1), (.04, .32, .3), 155, R=A @ roll(.3 * sin(t * 14)))
    feet = [(o + A @ V(-.25, 0, 0), 0), (o + A @ V(.25, 0, 0), 0)]
    expr = 'smile' if clap > .2 else ('surprised' if danger else 'smile')
    head, H = dress_pose(m, t, spec, o, yaw=yaw, lean=lean, hip_anchor=hip, hands=hands, feet=feet,
                   expression=expr, id=spec.name)
    if role == 'sate':
        for j in range(6):
            m.air.emit(V(-5.0, 1.9 + .5 * j + (t * .8 + j * .3) % 1.0, -6.2 + .3 * sin(j + t)), .35 + .12 * j, .4, 3, j + t * 2)
    return head


def cat(m, t):
    t = clock(t)
    p0 = KERUPUK + V(.4, 2.0, -.7)
    p1 = V(6.0, 3.1, 1.5)
    u = ease(12.75, 13.35, t)
    p = lerp(p0, p1, u) + up * 1.0 * sin(pi * u)
    if t > 28.5:
        return
    yaw = -1.0
    R = rot(yaw) @ tilt(-.6 * sin(pi * u))
    m.ball(p, (.22, .2, .42), 189, R=R)
    hd = p + R @ V(0, .2, .42)
    m.ball(hd, (.2, .18, .18), 189, R=R)
    for d in (-1, 1):
        m.rod(hd + R @ V(.1 * d, .12, 0), hd + R @ V(.13 * d, .3, -.02), .05, 189, n=5)
        m.ball(hd + R @ V(.08 * d, .04, .17), .03, 186)
    for j in range(5):
        m.ball(p + R @ V(0, .1 + .12 * j, -.42 - .1 * j), .06, 189)
    for d in (-1, 1):
        for e in (-1, 1):
            m.rod(p + R @ V(.1 * d, -.1, .25 * e), p + R @ V(.12 * d, -.35 - .2 * u, .3 * e + .2 * u * e), .05, 189, n=5)


def penonton(m, t):
    if not (49.9 < t < 54.0):
        return
    o0, o1 = CINEMA + V(5.6, 0, 11.5), CINEMA + V(5.6, 0, 3.0)
    r = Route([(50.2, *o0[[0, 2]]), (53.0, *o1[[0, 2]])])
    feet, c, yaw, phase = gait(t, r, .55, 1.0, fallback=pi)
    A = rot(yaw)
    trip = ease(52.75, 53.1, t)
    hands = [c + A @ V(-.45, 2.1 + .2 * sin(t * 3), .9 + .2 * sin(t * 2.2)), c + A @ V(.45, 2.0 + .2 * cos(t * 3.3), .9)]
    look = .45 * sin(t * 2.3)            # menoleh ke belakang mencari kursi kosong dalam gelap
    head, H = dress_pose(m, t, PENONTON, c, yaw=yaw, turn=look * (1 - trip), lean=.15 + .5 * trip, hands=hands, feet=feet,
                   expression='surprised', id='penonton')
    bucket = hands[1] + V(0, -.1, .1)
    if t < 52.85:
        m.shape(bucket, [.16, .2, .01], [0, .35, .36], 151)
    for j in range(26):
        age = t - 52.85
        if age < 0:
            if j < 8:
                m.ball(bucket + V(.08 * sin(j), .38, .08 * cos(j)), .06, 185)
            continue
        d = V(sin(j * 2.1) * .8, 1.6 + .6 * cos(j * 1.3), cos(j * 2.1) * .8 + .9)
        p = bucket + d * age * 1.6 - up * 4 * age * age
        if p[1] > .05:
            m.ball(p, .06, 185)


# ------------------------------------------------------------------ efek sasaran
def impact(m, t):
    t = clock(t)
    for s in SHOTS:
        ts, who, kind, p = s
        age = t - ts - .05
        if age < 0 or age > 2.5:
            if kind not in ('spanduk', 'panci', 'toren'):
                continue
            if age < 0:
                continue
        q = target_point(s, t)
        if kind == 'bohlam' and age < 1.1:
            for j in range(16):
                a = j * 2.39
                d = V(cos(a) * (.9 + .4 * sin(j)), .6 + .8 * cos(j * 1.3), sin(a) * (.9 + .4 * cos(j)))
                c = q + d * age * 3.2 - up * 6 * age * age
                if c[1] > .02:
                    m.box(c, (.07, .1, .02), 194, R=rot(j + age * 9) @ tilt(age * 11 + j))
            if age < .12:
                m.ball(q, .55 * (1 - age / .12) + .1, 195)
                m.uniforms.update(flash=max(m.uniforms.get('flash', 0.), .22), burst=q)
            for j in range(8):
                a = j * .785
                if age < .3:
                    m.rod(q, q + V(cos(a), sin(a) * .7 - .2, sin(a * 1.7)) * (.3 + 2.4 * age), .02, 195, n=4)
        elif kind in ('percik', 'koper', 'motor', 'acak', 'nyasar') and age < .7:
            if age < .3:
                for j in range(13):
                    a = j * .49
                    d = V(cos(a), .7 + .6 * sin(j * 1.7), sin(a))
                    head_ = q + d * (2.6 * age) - up * 3 * age * age
                    m.rod(head_ - d * .18, head_, .02, 195, n=4)
            if age < .07:
                m.ball(q, .35 * (1 - age / .07) + .08, 195)
            for j in range(6):
                d = V(cos(j * 1.1), 1.2, sin(j * 1.1))
                c = q + d * age * 1.8 - up * 4 * age * age
                if c[1] > .02:
                    m.box(c, (.06, .06, .06), 155, R=rot(j + age * 7))
            if age < .18:
                m.air.emit(q, .25 + age * 2, .5, 3, ts * 10)
        elif kind == 'balon':
            for j in range(4):
                c = p + V(.3 * sin(j * 2), age * (1.8 + .2 * j), .3 * cos(j * 2)) + V(.2 * sin(t * 2 + j), 0, 0)
                m.ball(c, (.28, .34, .28), 230 + j)
                m.rod(c - up * .3, c - up * 1.3, .01, 186, n=4)
        elif kind == 'panci':
            hole = PANCI + V(0, .05, -.455)
            m.ball(hole, (.05, .05, .02), 193)
            spray = 1 - ease(9.4, 11.2, t)
            for j in range(18):
                ph = (t * 2.2 + j / 18) % 1.0
                c = hole + V(.1 * sin(j * 3), .5 * ph * (1 + .2 * sin(j)), -1.8 * ph) - up * 2.4 * ph * ph
                if c[1] > 0 and spray > .05:
                    m.ball(c, .07 * spray, 190)
            if age < 3:
                m.air.emit(hole + V(0, .4 + age * .4, -.2), .4 + age * .3, .45 * (1 - age / 3), 2, ts)
        elif kind == 'kaleng' and age < 2.2:
            for j in range(14):
                d = V(sin(j * 2.3) * .8, 1.4 + .7 * cos(j * 1.7), cos(j * 2.3) * .8)
                c = q + d * age * 2.2 - up * 1.4 * age * age
                if c[1] > .03:
                    m.ball(c, (.16, .03, .14), 159, R=rot(j + age * 3) @ tilt(age * 4 + j))
        elif kind == 'spanduk':
            for s_ in (-1, 1):
                m.ball(q + V(0, 0, .03 * s_), (.13, .13, .01), 193)
            if age < .4:
                for j in range(5):
                    m.box(q + V(.2 * sin(j * 2), -age * 3 - .1 * j, .1), (.08, .08, .01), 184, R=rot(j + age * 6))
        elif kind == 'toren':
            m.ball(q, (.05, .12, .12), 193)
            flow = ease(ts, ts + .3, t)
            for j in range(28):
                ph = (t * 1.4 + j / 28) % 1.0
                c = q + V(2.4 * ph, -7.4 * ph * ph, .1 * sin(j)) * V(1, 1, 1)
                if c[1] > 0:
                    m.ball(c, .1 * flow + .02, 194)
            if t < 40.0:
                land = q + V(2.4 * .82, -q[1] + .05, 0)
                m.air.emit(land + up * .4, .7, .4 * flow, 2, j)


def kerupuk_tins(m, t):
    t = clock(t)
    for i in range(4):
        hit = [s[0] for s in SHOTS if s[2] == 'kaleng' and s[3] == i][0]
        age = t - hit
        p = KERUPUK + V(-.35 + .3 * i, 1.1, -.2 + .25 * (i % 2))
        tipped = ease(hit, hit + .25, t)
        R = rot(i) @ roll(.9 * tipped * (1 if i % 2 else -1))
        m.shape(p, [.22, .22, .2, .01], [0, .7, .74, .76], 157, R=R)
        if age < 0:
            m.shape(p + up * .74, [.22, .23, .01], [0, .06, .08], 151, R=R)
            m.ball(p + up * .62, (.18, .06, .18), 159)
        elif age < 1.6:
            lid = p + up * .8 + V(0, 3 * age - 4 * age * age, 1.2 * age)
            if lid[1] > 0:
                m.shape(lid, [.22, .23, .01], [0, .06, .08], 151, R=tilt(age * 8))


def clothes_rack(m, t):
    t = clock(t)
    base = V(-.3, 0, 15.6)
    for s in (-1, 1):
        m.rod(base + V(1.9 * s, 0, 0), base + V(1.9 * s, 3.4, 0), .05, 156)
    m.rod(base + V(-1.9, 3.4, 0), base + V(1.9, 3.4, 0), .04, 156)
    hit = 15.0
    for i in range(8):
        x = -1.6 + .45 * i
        age = t - hit
        swing = sin(t * 1.3 + i) * .05
        if age > 0:
            fly = abs(x + .3) < 1.1
            if fly and age < 1.4:
                c = base + V(x * (1 + 1.5 * age), 2.4 + 2.2 * age - 3.5 * age * age, -3.0 * age)
                if c[1] > .3:
                    m.box(c, (.42, 1.0, .04), 230 + i % 5, R=rot(age * 3 + i) @ tilt(age * 4))
                continue
            elif fly:
                continue
            swing += .6 * sin(age * 6 + i) * exp(-age * 1.5)
        top = base + V(x, 3.38, 0)
        R = tilt(swing)
        m.box(top + R @ V(0, -.6, 0), (.42, 1.1, .04), 230 + i % 5, R=R)


def lele(m, t):
    if t < 41.3:
        return
    for j in range(5):
        period = 2.3 + .4 * j
        ph = ((t - 41.3) + j * .9) % period
        if ph > .7:
            continue
        u = ph / .7
        c = POND + V(-1.6 + .8 * j, POND_Y + 1.4 * sin(pi * u), -1.0 + .5 * sin(j * 3) + .9 * u)
        R = rot(j) @ tilt(-1.2 + 2.4 * u)
        m.ball(c, (.12, .1, .42), 168, R=R)
        m.rod(c + R @ V(-.08, 0, .36), c + R @ V(-.25, -.05, .5), .012, 168, n=4)
        m.rod(c + R @ V(.08, 0, .36), c + R @ V(.25, -.05, .5), .012, 168, n=4)
    # Lele yang menyenggol kacamata Bos.
    age = t - (LELE_SENGGOL - .25)
    if 0 < age < .7:
        u = age / .7
        bos = POND_SEAT['Bos']
        c = bos + V(-.7 + .5 * u, POND_Y + 2.6 * sin(pi * u), .6 - .3 * u)
        R = rot(-1.2) @ tilt(-1 + 2 * u)
        m.ball(c, (.12, .1, .42), 168, R=R)


def glasses_floating(m, t):
    if t < LELE_SENGGOL or t > ANGKAT:
        return
    bos = POND_SEAT['Bos'] + up * 2.85
    u = ease(LELE_SENGGOL, LELE_SENGGOL + .9, t)
    p = lerp(bos, GL, u) + up * 1.2 * sin(pi * u)
    if t > PUNGUT:
        p = lerp(GL, GL + up * .3, ease(PUNGUT, ANGKAT, t))
    p = p + up * .03 * sin(t * 4)
    R = rot(.4) @ tilt(.2 + 3 * (1 - u))
    for d in (-1, 1):
        m.ball(p + R @ V(.15 * d, 0, 0), (.13, .09, .04), 166, R=R)
        m.ball(p + R @ V(.15 * d, 0, -.015), (.15, .11, .03), 165, R=R)
    m.rod(p + R @ V(-.05, 0, 0), p + R @ V(.05, 0, 0), .02, 165)
