"""Musik gamelan perang dan bunyi sintetis Jebakan Wijaya (dibuat sendiri, bebas lisensi).

python stories/jebakan-wijaya/musik.py  ->  sfx/gen/wijaya/*.wav
"""
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('tp', HERE.parent / 'tiga-peti' / 'musik.py')
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
P, M = T.P, T.M
M.LENGTH = 65.6
M.OUT = M.ROOT / 'sfx' / 'gen' / 'wijaya'
SR, t_, hz, put, bp, lp, st, hat = T.SR, T.t_, T.hz, T.put, T.bp, T.lp, T.st, T.hat
rng = np.random.default_rng(1293)
PELOG = [50, 51.2, 53.4, 56.5, 57.3, 58.6, 60.8]                 # tangga nada mirip pelog, dasar D


def nada(i):
    return PELOG[i % 7] + 12 * (i // 7)


def bilah(p, d=.6):
    """Saron: bilah perunggu."""
    t = t_(d)
    f = hz(p)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 5), (2.76, .45, 11), (5.4, .22, 22), (1.006, .5, 5))) * np.minimum(1, t / .002) * .42


def bonang(p, d=.4):
    t = t_(d)
    f = hz(p)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 9), (1.52, .4, 14), (2.9, .3, 20))) * np.minimum(1, t / .002) * .4


def gong(p=38, d=3.2):
    t = t_(d)
    f = hz(p) * (1 + .006 * np.sin(2 * np.pi * 2.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(a * np.sin(k * ph) * np.exp(-t * r) for k, a, r in ((1, 1, 1.1), (1.5, .4, 1.7), (2.02, .4, 2.4), (2.7, .2, 4), (3.9, .12, 6))) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .2) * .7


def bedug(k=1.):
    t = t_(.7)
    n = lp(rng.normal(size=len(t)), 1400)
    return np.sin(2 * np.pi * np.cumsum(58 * k + 80 * np.exp(-t * 26)) / SR) * np.exp(-t * 6.5) + n / n.std() * np.exp(-t * 60) * .12


def tak():
    t = t_(.14)
    n = bp(rng.normal(size=len(t)), 1200, 6000)
    return n / n.std() * np.exp(-t * 55) * .2 + np.sin(2 * np.pi * 330 * t) * np.exp(-t * 45) * .4


def terompet_kerang(p, d):
    t = t_(d)
    f = hz(p) * (1 - .05 * np.exp(-t * 9)) * (1 + .004 * np.sin(2 * np.pi * 5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 8)), 1500) * np.minimum(1, t / .07) * np.minimum(1, (d - t) / .15) * .5


def dengung(p, d):
    """Gesekan rendah bertumpuk."""
    t = t_(d)
    x = sum(2 * ((hz(q) * dt * t + .3 * dt) % 1) - 1 for q in (p, p + 7, p + 12) for dt in (.996, 1.004))
    return lp(x, 650) * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .25) * (.8 + .2 * np.sin(2 * np.pi * 4 * t)) * .1


LAGU = [(9, 10, 12, 10, 9, 8, 9, 7), (9, 10, 12, 14, 12, 10, 9, 10), (12, 14, 15, 14, 12, 10, 12, 9), (10, 9, 8, 9, 7, 8, 9, 7)]


def perang(b, t0, t1, bpm=150, gain=1., lagu=True, geser=0., terompet=True):
    """Gamelan perang: bedug rapat, saron, bonang saling mengisi."""
    beat = 60 / bpm
    n = 0
    while t0 + n * beat / 4 < t1 - .05:
        t = t0 + n * beat / 4
        s, bar = n % 16, n // 16
        if s in (0, 3, 6, 8, 11, 14):
            put(b, t, bedug(1. if s in (0, 8) else 1.35), (.8 if s in (0, 8) else .5) * gain)
        if s % 2 == 0:
            put(b, t, tak(), (.4 if s % 8 == 4 else .16) * gain, .25)
        if s == 0:
            put(b, t, dengung(38 + geser + (0, 0, 5, -2)[bar % 4], min(4 * beat, t1 - t)), 1. * gain)
            if bar % 2 == 0:
                put(b, t, gong(38 + geser), .32 * gain)
        if lagu:
            L = LAGU[bar % 4]
            if s % 2 == 0:
                put(b, t, bilah(nada(L[s // 2]) + 12 + geser, .5), .2 * gain, -.2)
            put(b, t, bonang(nada(L[s // 2] + (0, 2)[s % 2]) + 24 + geser, .25), .075 * gain, .35)
        if terompet and s == 0 and bar % 2 == 1:
            for o, p, d in ((0, 9, 1.5), (1.5, 10, .5), (2, 12, 1.8)):
                if t + o * beat < t1 - .3:
                    put(b, t + o * beat, terompet_kerang(nada(p) + geser, d * beat), .26 * gain, .1)
        n += 1


def intai(b, t0, t1, gain=1., geser=0.):
    """Mengendap: detak bedug, bonang jarang, dengung."""
    put(b, t0, dengung(38 + geser, t1 - t0), 1.3 * gain)
    a, i = t0, 0
    while a < t1 - .1:
        put(b, a, bedug(), .5 * gain)
        put(b, a + .16, bedug(1.1), .3 * gain)
        if a + .4 < t1:
            put(b, a + .4, bonang(nada((9, 8, 12, 7)[i % 4]) + 12 + geser, .6), .2 * gain, .3 - .6 * (i % 2))
        a += .8
        i += 1


def jenaka(b, t0, t1, bpm=126, gain=1., geser=0.):
    """Gamelan santai yang licik: bas petik, bilah sinkop."""
    beat = 60 / bpm
    n = 0
    mel = (9, None, 10, 9, None, 12, None, 10, 9, None, 8, 9, 7, None, None, 7)
    while t0 + n * beat / 2 < t1 - .06:
        t = t0 + n * beat / 2
        if n % 2 == 0:
            put(b, t, lp(P.petik(38 + geser + (7 if n % 4 else 0), .4), 500), .7 * gain)
        else:
            put(b, t, tak(), .28 * gain, .2)
        q = mel[n % 16]
        if q is not None:
            put(b, t, bilah(nada(q) + 12 + geser, .4), .22 * gain, -.2)
        if n % 16 == 0:
            put(b, t, gong(38 + geser, 2.4), .22 * gain)
        n += 1


def megah(b, t0, t1, gain=1.):
    """Fajar Majapahit: akor lebar, kerang, saron tinggi."""
    beat = .42
    for i, a in enumerate(np.arange(t0, t1 - .1, beat * 4)):
        r = (38, 45, 43, 38)[i % 4]
        d = min(beat * 4 + .3, t1 - a + .2)
        for q in (0, 7, 12, 16, 19):
            put(b, a, terompet_kerang(r + 12 + q, d), .13 * gain, (q % 5 - 2) * .15)
        put(b, a, gong(r, 3.), .45 * gain)
        put(b, a, dengung(r, d), 1.2 * gain)
    for i, a in enumerate(np.arange(t0, t1 - .1, beat / 2)):
        put(b, a, bilah((62, 66, 69, 74, 78, 74, 69, 66)[i % 8] + 12, .5), .13 * gain, .3 * (-1) ** i)
        if i % 4 == 0:
            put(b, a, bedug(), .6 * gain)


def music():
    b = np.zeros((int(SR * M.LENGTH), 2))
    intai(b, 0., 3.3, 1.)
    jenaka(b, 3.4, 6.45, 132, .75)
    perang(b, 7.55, 13.4, 138, .72)
    perang(b, 13.42, 15.3, 138, .5, terompet=False)
    perang(b, 15.68, 17.25, 160, .6, lagu=False)
    put(b, 17.6, gong(36, 3.), .45)
    perang(b, 19.3, 21.1, 144, .66, geser=-2)
    intai(b, 21.2, 23.0, .9)
    megah(b, 23.24, 24.25, .8)
    jenaka(b, 24.35, 29.45, 126, .85)
    jenaka(b, 29.6, 31.1, 126, .8, geser=2)
    perang(b, 31.6, 36.8, 158, .85)
    megah(b, 36.91, 38.55, .85)
    jenaka(b, 38.66, 42.55, 120, .75, geser=-2)
    intai(b, 42.65, 47.2, 1.)
    jenaka(b, 47.4, 51.1, 120, .8)
    intai(b, 51.2, 53.05, 1.)
    perang(b, 54.32, 58.6, 164, .9)
    megah(b, 58.75, 62.0, .85)
    jenaka(b, 62.1, 64.55, 126, .8)
    intai(b, 64.6, 65.6, 1.)
    return b


def ringkik(d=.9):
    t = t_(d)
    f = (900 + 500 * np.sin(np.pi * t / d)) * (1 + .09 * np.sin(2 * np.pi * 15 * t)) * (1 - .35 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    n = bp(rng.normal(size=len(t)), 1200, 5000)
    return (sum(np.sin(k * ph) / k for k in range(1, 6)) * .3 + n / n.std() * .05) * np.sin(np.pi * np.minimum(1, t / d)) ** .5 * (.6 + .4 * np.sin(2 * np.pi * 15 * t))


def kuda(d=2.):
    x = np.zeros((int(SR * (d + .4)), 2))
    for i in range(int(d * 34)):
        t = t_(.16)
        n = lp(rng.normal(size=len(t)), rng.uniform(300, 900))
        y = (n / n.std() * .3 + np.sin(2 * np.pi * rng.uniform(70, 130) * t)) * np.exp(-t * 34) * rng.uniform(.1, .32)
        a, q = int(rng.uniform(0, d) * SR), rng.uniform(.15, .85)
        x[a:a + len(t)] += np.outer(y, (1 - q, q))
    return x


def besi(f=2100):
    t = t_(.7)
    n = bp(rng.normal(size=len(t)), 2500, 9000)
    return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, r in ((1, 7), (1.47, 9), (2.09, 12), (2.56, 15))) * .16 + n / n.std() * np.exp(-t * 70) * .16


def denting_perang(d=2.):
    x = np.zeros((int(SR * (d + .8)), 2))
    for i in range(int(d * 7)):
        y = besi(rng.uniform(1500, 3000)) * rng.uniform(.3, .9)
        a, q = int(rng.uniform(0, d) * SR), rng.uniform(.1, .9)
        x[a:a + len(y)] += np.outer(y, (1 - q, q))
    return x


def panah_():
    t = t_(.42)
    n = rng.normal(size=len(t))
    x = bp(n, 1500, 5500) * np.sin(np.pi * t / .42) ** 1.5
    return x / np.abs(x).max() * .5 + np.sin(2 * np.pi * np.cumsum(1500 - 1700 * t) / SR) * np.exp(-t * 9) * .08


def ombak(d=4.):
    t = t_(d)
    n = lp(rng.normal(size=len(t)), 700)
    x = n / n.std() * (.5 + .5 * np.sin(2 * np.pi * .32 * t) ** 2) * .16
    return x * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .4)


if __name__ == '__main__':
    W = M.write
    W('musik.wav', music() * .5)
    for n, x in dict(ringkik=ringkik(), kuda=kuda(), besi=besi(), besi2=besi(2700), denting=denting_perang(), panah=panah_(), ombak=ombak(), gong=gong(36, 3.), kerang=terompet_kerang(45, 1.6),
                     teriak=P.ramai(1.6, True), derap=P.ramai(1.6)).items():
        W(n + '.wav', x if x.ndim == 2 else st(x))
