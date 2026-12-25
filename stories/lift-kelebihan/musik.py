"""Musik dan bunyi sintetis Lift Kelebihan (dibuat sendiri, bebas lisensi).

python stories/lift-kelebihan/musik.py  ->  sfx/gen/lift/*.wav
Alat dasar dipakai dari musik.py Parkir Sejengkal dan Agen Kas Bon.
"""
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('pk', HERE.parent / 'parkir-sejengkal' / 'musik.py')
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
K, M = P.K, P.M
M.LENGTH = 60.0
M.OUT = M.ROOT / 'sfx' / 'gen' / 'lift'
SR, t_, hz, put, kick, hat, bp, lp, st = P.SR, P.t_, P.hz, P.put, P.kick, P.hat, P.bp, P.lp, P.st
rng = np.random.default_rng(8)


def rhodes(p, d=.7):
    t = t_(d)
    f = hz(p)
    return np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 7) * np.sin(2 * np.pi * f * t)) * np.exp(-t * 3.2) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .03)


def vibra(p, d=.9):
    t = t_(d)
    return (np.sin(2 * np.pi * hz(p) * t) + .25 * np.sin(8 * np.pi * hz(p) * t) * np.exp(-t * 14)) * np.exp(-t * 3.6) * (1 + .18 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / .003)


def bossa(b, t0, t1, bpm=126, gain=1., lagu=True, tabuh=True, geser=0):
    """Musik lift: bossa santai, bas dua-satu, Rhodes sinkop, vibrafon iseng."""
    beat = 60 / bpm
    ch = [(38, (62, 65, 69, 72)), (43, (59, 65, 69, 74)), (36, (60, 64, 67, 71)), (45, (61, 67, 69, 76))]
    mel = [(0, 81), (.5, 84), (1.5, 83), (2.5, 79), (3, 81), (4.5, 77), (5, 79), (6, 76), (7, 74)]
    n = 0
    while t0 + n * beat < t1 - .05:
        t = t0 + n * beat
        root, c = ch[(n // 4) % 4]
        if n % 2 == 0:
            put(b, t, lp(P.petik(root + geser, .5), 450), .6 * gain)
            put(b, t + 1.5 * beat, lp(P.petik(root + 7 + geser, .3), 450), .4 * gain) if t + 1.5 * beat < t1 else None
        for o in ((0., .75) if n % 4 in (0, 3) else (.5,)):
            for i, p in enumerate(c):
                if t + o * beat < t1 - .05:
                    put(b, t + o * beat, rhodes(p + geser, .42), .1 * gain, -.25)
        if tabuh:
            for o in (0, .5):
                put(b, t + o * beat, hat(), (.2 if o else .12) * gain, .35)
            if n % 4 in (1, 3):
                put(b, t + (.5 if n % 4 == 1 else 0) * beat, bp(M.clap(), 900, 5000), .16 * gain, .2)
            if n % 2 == 0:
                put(b, t, kick(.2), .33 * gain)
        if lagu and n % 8 == 0:
            for o, p in mel:
                if t + o * beat < t1 - .2:
                    put(b, t + o * beat, vibra(p + geser, .7), .14 * gain, .3)
        n += 1


def music():
    b = np.zeros((int(SR * M.LENGTH), 2))
    M.section_action(b, 0., 4.85, gain=.62)
    bossa(b, 5.0, 8.4, 126, .95)                                 # hening saat "tiiit" dan tatapan
    bossa(b, 12.7, 17.2, 126, .9)
    bossa(b, 17.35, 19.4, 126, .8, lagu=False)
    bossa(b, 19.5, 21.5, 126, .95, geser=2)
    bossa(b, 21.6, 23.1, 126, .55, lagu=False, tabuh=False, geser=2)
    bossa(b, 23.2, 24.95, 126, .95, geser=3)
    M.section_action(b, 25.0, 27.4, gain=.55)
    bossa(b, 27.6, 29.8, 126, .95, geser=5)
    M.section_science(b, 31.15, 36.0, gain=.85)
    M.section_action(b, 36.05, 38.75, gain=.6)
    bossa(b, 38.9, 40.85, 132, .8, geser=1)                      # sesudah ini hanya detak jam
    bossa(b, 43.4, 50.1, 132, .95)
    bossa(b, 51.3, 52.35, 126, .45, lagu=True, tabuh=False)
    bossa(b, 53.15, 55.95, 126, .7, tabuh=False, geser=2)
    M.section_action(b, 56.1, 60., gain=.6)
    return b


def tiit(d=.62):
    t = t_(d)
    x = np.sign(np.sin(2 * np.pi * 1046 * t)) * .5 + np.sin(2 * np.pi * 2093 * t) * .3
    return lp(x, 5200) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .02) * .5


def ding():
    t = t_(1.2)
    x = np.zeros(int(SR * 1.7))
    for o, p in ((0, 88), (.32, 84)):
        y = (np.sin(2 * np.pi * hz(p) * t) + .3 * np.sin(2 * np.pi * hz(p) * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4)
        i = int(o * SR)
        x[i:i + len(y)] += y * .4
    return x


def geser(d=.8):
    t = t_(d)
    n = bp(rng.normal(size=len(t)), 250, 1700)
    e = np.sin(np.pi * np.minimum(1, t / d)) ** .7
    x = n / n.std() * e * .12 + np.sin(2 * np.pi * (70 + 40 * t / d) * t) * e * .15
    i = int((d - .07) * SR)
    x[i:] += np.sin(2 * np.pi * 85 * t[:len(x) - i]) * np.exp(-t[:len(x) - i] * 40) * .8
    return x


def tarik(d=1.4):
    """Kabel lift tegang, motor mengerang."""
    t = t_(d)
    f = 90 + 45 * (t / d) + 6 * np.sin(2 * np.pi * 13 * t)
    x = lp(2 * ((np.cumsum(f) / SR) % 1) - 1, 900) * .4
    n = bp(np.sign(np.sin(2 * np.pi * np.cumsum(520 + 260 * np.sin(2 * np.pi * 3.1 * t)) / SR)), 600, 3000) * .07
    return (x + n) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .1)


def detak():
    t = t_(.07)
    return np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 90) * .6 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 70) * .4


def kecipak():
    t = t_(.4)
    x = np.zeros(len(t))
    for i in range(6):
        a, f = rng.uniform(0, .25), rng.uniform(380, 900)
        q = np.maximum(0, t - a)
        x += np.sin(2 * np.pi * (f + 900 * q) * q) * np.exp(-q * 26) * (t > a) * .22
    return x


def cap_():
    """Stempel dipecat."""
    t = t_(.3)
    n = lp(rng.normal(size=len(t)), 1800)
    return n / n.std() * np.exp(-t * 45) * .3 + np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t * 40)) / SR) * np.exp(-t * 18) * .9


if __name__ == '__main__':
    W = M.write
    W('musik.wav', music() * .55)
    for n, x in dict(tiit=tiit(), ding=ding(), geser=geser(), tarik=tarik(), detak=detak(), kecipak=kecipak(), cap=cap_(), gumam=P.ramai(2.6),
                     naik=geser(1.8)).items():
        W(n + '.wav', x if x.ndim == 2 else st(x))
