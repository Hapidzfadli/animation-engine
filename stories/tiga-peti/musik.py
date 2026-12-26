"""Musik dan bunyi sintetis Tiga Peti Raja (dibuat sendiri, bebas lisensi).

python stories/tiga-peti/musik.py  ->  sfx/gen/peti/*.wav
"""
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('pk', HERE.parent / 'parkir-sejengkal' / 'musik.py')
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
K, M = P.K, P.M
M.LENGTH = 65.0
M.OUT = M.ROOT / 'sfx' / 'gen' / 'peti'
SR, t_, hz, put, kick, hat, bp, lp, st = P.SR, P.t_, P.hz, P.put, P.kick, P.hat, P.bp, P.lp, P.st
rng = np.random.default_rng(14)


def terompet(p, d=.4):
    t = t_(d)
    f = hz(p) * (1 + .004 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / .025) * np.minimum(1, (d - t) / .05)
    return sum(np.sin(k * ph) / k ** (1.1 + .5 * np.exp(-t * 12)) for k in range(1, 9)) * e * .5


def cembalo(p, d=.35):
    t = t_(d)
    return sum(np.sin(2 * np.pi * hz(p) * k * t) / k ** .8 for k in range(1, 8)) * np.exp(-t * 9) * np.minimum(1, t / .002) * .35


def tambur(d=.2):
    t = t_(d)
    n = bp(rng.normal(size=len(t)), 900, 7000)
    return n / n.std() * np.exp(-t * 24) * .24 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .4


def istana(b, t0, t1, bpm=132, gain=1., terang=True, geser=0, lagu=True):
    """Mars istana jenaka: cembalo sinkop, tuba dua-satu, tambur, terompet iseng."""
    beat = 60 / bpm
    ch = [(50, (62, 65, 69)), (57, (61, 64, 69)), (58, (62, 65, 70)), (57, (61, 64, 67))] if not terang else [(48, (60, 64, 67)), (53, (60, 65, 69)), (55, (59, 62, 67)), (48, (60, 64, 67))]
    mel = [(0, 7), (.5, 7), (1, 12), (2, 11), (2.5, 9), (3, 7), (4, 5), (4.5, 7), (5, 9), (6, 7), (7, 4)]
    n = 0
    while t0 + n * beat < t1 - .06:
        t = t0 + n * beat
        r, c = ch[(n // 4) % 4]
        put(b, t, lp(P.petik(r - 12 + (7 if n % 2 else 0) + geser, .36), 420), .75 * gain)
        for o in (.5, .75):
            for p in c:
                if t + o * beat < t1:
                    put(b, t + o * beat, cembalo(p + 12 + geser, .2), .1 * gain, -.3)
        put(b, t, kick(.2), .42 * gain)
        put(b, t + beat / 2, tambur(), .34 * gain, .2)
        if n % 4 == 3:
            put(b, t + .75 * beat, tambur(), .26 * gain, .2)
        if lagu and n % 8 == 0:
            for o, p in mel:
                if t + o * beat < t1 - .25:
                    put(b, t + o * beat, terompet(60 + p + geser - (0 if terang else 0), beat * .42), .1 * gain, .28)
        n += 1


def fanfar(b, t, gain=1.):
    for o, p in ((0, 67), (.13, 67), (.26, 67), (.4, 72)):
        for q in (0, 4, 7):
            put(b, t + o, terompet(p + q, .12 if o < .4 else .7), .1 * gain)


def rol(d):
    """Gulungan tambur makin rapat."""
    x = np.zeros(int(SR * (d + .3)))
    a = 0.
    while a < d:
        y = tambur(.14) * (.25 + .75 * a / d)
        i = int(a * SR)
        x[i:i + len(y)] += y
        a += .062
    return x


def koboi(b, t0, t1):
    """Duel: siulan tunggal dan gitar rendah, hampir hening."""
    for o, p, d in ((0, 74, .16), (.17, 79, .16), (.34, 74, .16), (.51, 79, .16), (.68, 74, .75)):
        t = t_(d)
        y = np.sin(2 * np.pi * hz(p) * t + .3 * np.sin(2 * np.pi * 6 * t)) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
        put(b, t0 + .05 + o, y, .17, .15)
    for o in (0, .95):
        put(b, t0 + o, lp(P.petik(38, .9), 700), .6)


def music():
    b = np.zeros((int(SR * M.LENGTH), 2))
    M.section_action(b, 0., 3.45, gain=.66)
    istana(b, 3.6, 6.5, 144, .7, terang=False)
    fanfar(b, 6.62, 1.1)
    istana(b, 7.3, 12.05, 138, .9)
    istana(b, 12.1, 13.3, 176, .8, lagu=False)
    istana(b, 14.2, 15.6, 112, .55, terang=False, lagu=False)
    istana(b, 17.35, 20.7, 138, .85, geser=2)
    koboi(b, 20.75, 22.7)
    M.section_action(b, 22.75, 24.45, gain=.72)
    istana(b, 24.5, 27.45, 138, .85, geser=3)
    M.section_science(b, 28.6, 34.0, gain=.9)
    M.section_action(b, 34.1, 36.75, gain=.74)
    M.section_science(b, 36.9, 40.8, gain=.8)
    istana(b, 42.1, 47.3, 138, .9, geser=2)
    M.section_action(b, 47.45, 53.3, gain=.68)
    M.section_action(b, 53.4, 55.5, gain=.6)
    istana(b, 57.95, 60.9, 120, .7, terang=False)
    istana(b, 61., 63.4, 144, .85, geser=2)
    M.section_action(b, 63.5, 65., gain=.66)
    return b


def kretek(d=1.1):
    """Engsel peti berderit pelan."""
    t = t_(d)
    f = 230 + 160 * (t / d) + 40 * np.sin(2 * np.pi * 3 * t)
    p = np.cumsum(f * .12) / SR
    g = (np.abs(np.sin(np.pi * p * 4)) > .93) * 1.
    n = bp(g * rng.normal(size=len(t)), 400, 3200)
    return n / n.std() * .16 * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .1) + .05 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .1)


def buka_():
    t = t_(.4)
    n = bp(rng.normal(size=len(t)), 300, 3000)
    x = n / n.std() * np.exp(-t * 34) * .3 + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 26) * .8
    i = int(.09 * SR)
    x[i:] += np.sin(2 * np.pi * 210 * t[:-i]) * np.exp(-t[:-i] * 30) * .4
    return x


def koin():
    x = np.zeros(int(SR * 1.1))
    for i in range(26):
        t = t_(.16)
        f = rng.uniform(3200, 7200)
        y = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 34) * rng.uniform(.06, .16)
        a = int(rng.uniform(0, .85) ** 1.3 * SR)
        x[a:a + len(y)] += y
    return x


def cebur(d=.9):
    t = t_(d)
    n = rng.normal(size=len(t))
    x = lp(n, 900) * np.exp(-t * 5) * 1.5 + bp(n, 1500, 7000) * np.exp(-t * 8) * .5
    return x / np.abs(x).max() * np.minimum(1, t / .015) * .8


def caplok():
    """Rahang mengatup."""
    t = t_(.3)
    n = bp(rng.normal(size=len(t)), 700, 5000)
    return n / n.std() * np.exp(-t * 60) * .34 + np.sin(2 * np.pi * np.cumsum(90 + 260 * np.exp(-t * 60)) / SR) * np.exp(-t * 20) * .9


def geram(d=.8):
    t = t_(d)
    f = 62 + 14 * np.sin(2 * np.pi * 1.3 * t)
    g = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x = lp(g, 700) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * t)))
    return x * np.sin(np.pi * t / d) ** .6 * .7


def kertas(d=3.4):
    x = np.zeros((int(SR * (d + .2)), 2))
    for i in range(int(46 * d)):
        L = rng.uniform(.03, .1)
        t = t_(L)
        n = bp(rng.normal(size=len(t)), rng.uniform(1200, 2600), 9000)
        a = rng.uniform(0, d)
        e = np.sin(np.pi * t / L) * rng.uniform(.03, .1) * np.sin(np.pi * min(1, .15 + a / d)) ** .3
        q = rng.uniform(.1, .9)
        i0 = int(a * SR)
        x[i0:i0 + len(t)] += np.outer(n / n.std() * e, (1 - q, q))
    return x


def ayam_ramai(d=2.4):
    k = P.kotek()
    x = np.zeros((int(SR * (d + 1)), 2))
    for i in range(26):
        r = rng.uniform(.8, 1.35)
        y = np.interp(np.arange(0, len(k), r), np.arange(len(k)), k)
        a = int((rng.uniform() ** .8) * d * SR)
        q = rng.uniform(.1, .9)
        y = y[:len(x) - a]
        x[a:a + len(y)] += np.outer(y, (1 - q, q)) * .3
    return x


def guntur(d=2.6):
    t = t_(d)
    n = rng.normal(size=len(t))
    retak = bp(n, 900, 6000) * np.exp(-t * 16)
    gemuruh = lp(n, 170) * (np.exp(-t * 1.7) * (.7 + .3 * np.sin(2 * np.pi * 3.1 * t + 2 * np.sin(5 * t))))
    x = retak / np.abs(retak).max() * .55 + gemuruh / np.abs(gemuruh).max() * .8
    return x * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .3)


def dentum():
    """Dentum sinema rendah untuk ketukan tegang."""
    t = t_(1.6)
    return np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t * 14)) / SR) * np.exp(-t * 3.2) * np.minimum(1, t / .004) * .95


def tali():
    t = t_(.5)
    return (np.sin(2 * np.pi * np.cumsum(300 - 380 * t) / SR) * np.exp(-t * 6) * .5 + bp(rng.normal(size=len(t)), 500, 2500) * np.exp(-t * 9) * .3)


if __name__ == '__main__':
    W = M.write
    W('musik.wav', music() * .55)
    for n, x in dict(rol=rol(.75), kretek=kretek(), buka=buka_(), koin=koin(), cebur=cebur(), caplok=caplok(), geram=geram(), kertas=kertas(), ayamramai=ayam_ramai(),
                     derap=P.ramai(2.6), sorak=P.ramai(1.8, True), tali=tali(), guntur=guntur(), dentum=dentum()).items():
        W(n + '.wav', x if x.ndim == 2 else st(x))
