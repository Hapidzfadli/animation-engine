"""Musik dan bunyi sintetis Parkir Sejengkal (dibuat sendiri, bebas lisensi).

python stories/parkir-sejengkal/musik.py  ->  sfx/gen/parkir/*.wav
Alat dasar dipakai dari musik.py cerita Pelurumu dan Agen Kas Bon.
"""
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('kb', HERE.parent / 'kas-bon-01-buku-utang' / 'musik.py')
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
M = K.M
M.LENGTH = 66.0
M.OUT = M.ROOT / 'sfx' / 'gen' / 'parkir'
SR, t_, hz, put, saw, sine, kick, hat, bp, lp, hp, st = K.SR, K.t_, K.hz, K.put, K.saw, K.sine, K.kick, K.hat, K.bp, K.lp, K.hp, K.st
rng = np.random.default_rng(5)


def petik(p, d=.5):
    """Ukulele: senar dipetik pendek."""
    t = t_(d)
    f = hz(p)
    return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 3.5 * k)) / k for k in (1, 2, 3, 4)) * np.minimum(1, t / .002)


def gang(buf, t0, t1, bpm=116, gain=1., peluit=True, tabuh=True):
    """Tema gang: ukulele mengayun, bas melompat, peluit iseng."""
    beat = 60 / bpm
    ch = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]
    lagu = [(0, 79), (.75, 76), (1.5, 79), (2, 81), (3, 79), (4, 77), (4.75, 74), (5.5, 77), (6, 79), (7, 76)]
    n = 0
    while t0 + n * beat < t1 - .05:
        t = t0 + n * beat
        c = ch[(n // 4) % 4]
        put(buf, t, lp(petik(c[0] - 24, .4), 500), .55 * gain)
        for j, o in enumerate((.5, .75)):
            for i, p in enumerate(c):
                if t + o * beat < t1:
                    put(buf, t + o * beat + .008 * i, petik(p, .3), .13 * gain * (1 - .3 * j), -.3)
        if tabuh:
            put(buf, t, kick(.22), .5 * gain)
            put(buf, t + beat / 2, hat(), .32 * gain, .3)
            if n % 2:
                put(buf, t, M.clap(), .28 * gain, .15)
        if peluit and n % 8 == 0:
            for o, p in lagu:
                if t + o * beat < t1 - .15:
                    d = beat * .6
                    x = t_(d)
                    y = np.sin(2 * np.pi * hz(p) * x + .25 * np.sin(2 * np.pi * 6 * x)) * np.minimum(1, x / .03) * np.minimum(1, (d - x) / .06)
                    put(buf, t + o * beat, y, .1 * gain, .25)
        n += 1


def music():
    b = np.zeros((int(SR * M.LENGTH), 2))
    gang(b, 0., 9.95, 124, .95)
    gang(b, 10.05, 17.3, 124, .9)
    M.section_ending(b, 17.4, 20.8, gain=.75)
    gang(b, 20.85, 23.8, 84, .7, peluit=False, tabuh=False)     # lemas, lalu hening untuk "dua senti"
    M.section_action(b, 25.0, 30.2, gain=.62)
    gang(b, 30.35, 34.6, 104, .75, tabuh=False)
    M.section_action(b, 34.75, 37.5, gain=.68)
    put(b, 36.3, K.naik(1.2), .45)
    M.section_science(b, 38.3, 47.85, gain=.85)
    M.section_action(b, 48.62, 52.6, gain=.78)
    put(b, 51.6, K.naik(1.1), .45)
    M.section_house(b, 53.6, 56.6, gain=.78)
    gang(b, 56.75, 61.5, 96, .75, tabuh=False)
    M.section_ending(b, 63.75, 65.3, gain=.6)
    M.fade(b, 65.0, 66.)
    return b


def boing(d=.45, f=150):
    t = t_(d)
    p = f * (1 + 1.3 * (t / d) ** .6) * (1 + .09 * np.sin(2 * np.pi * 21 * t))
    return (np.sin(2 * np.pi * np.cumsum(p) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(p) / SR)) * np.exp(-t * 6) * np.minimum(1, t / .01) * .6


def gedebuk():
    """Mobil mendarat: badan berat, pegas berderit, pelat bergetar."""
    t = t_(.6)
    x = np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-t * 26)) / SR) * np.exp(-t * 11)
    n = bp(rng.normal(size=len(t)), 300, 2600)
    y = n / n.std() * np.exp(-t * 22) * .22
    r = bp(np.sign(np.sin(2 * np.pi * 340 * t * (1 - .2 * t))), 300, 2200) * np.exp(-t * 9) * np.abs(np.sin(2 * np.pi * 9 * t)) * .14
    return x + y + r


def jangkrik(d):
    t = t_(d)
    a = np.maximum(0, np.sin(2 * np.pi * 27 * t)) * (np.sin(2 * np.pi * .9 * t) > -.1)
    c = np.maximum(0, np.sin(2 * np.pi * 31 * t + 1)) * (np.sin(2 * np.pi * .67 * t + 2) > .2)
    x = np.column_stack([np.sin(2 * np.pi * 4350 * t) * a, np.sin(2 * np.pi * 4710 * t) * c])
    return x * .06 * (np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4))[:, None]


def ramai(d, sorak=False):
    """Gumam atau sorak orang banyak dari formant bising."""
    t = t_(d)
    x = np.zeros((len(t), 2))
    for i in range(16):
        f = rng.uniform(130, 330) * (1.7 if sorak else 1)
        s = np.cumsum(f * (1 + .12 * np.sin(2 * np.pi * rng.uniform(2, 5) * t + i) + (.5 * np.exp(-t * 2) if sorak else 0))) / SR
        g = 2 * (s % 1) - 1
        v = bp(g, rng.uniform(450, 700), rng.uniform(1100, 1900))
        e = 1. if sorak else np.clip(np.sin(2 * np.pi * rng.uniform(2.5, 4.5) * t + i), 0, 1)
        p = rng.uniform(.15, .85)
        x += np.outer(v * e, (1 - p, p))
    x /= np.abs(x).max()
    return x * (np.minimum(1, t / .15) * np.clip((d - t) / (d * .5), 0, 1))[:, None] * .5


def mundur_():
    x = np.zeros(int(SR * 1.5))
    for i in range(3):
        y = sine(1050, .22, decay=2) * .4
        j = int(i * .45 * SR)
        x[j:j + len(y)] += y
    return x


def kotek():
    x = np.zeros(int(SR * .8))
    for a, f in ((0, 620), (.16, 560), (.32, 600), (.46, 900)):
        t = t_(.13 if f < 800 else .28)
        y = bp(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(np.pi * t / t[-1]))) / SR)), 500, 3000) * np.sin(np.pi * t / t[-1])
        i = int(a * SR)
        x[i:i + len(y)] += y * .35
    return x


def denting(p=100):
    return (sine(hz(p), .5, decay=9) + .5 * sine(hz(p) * 2.7, .4, decay=14)[:0].sum()) * .4 if False else sine(hz(p), .5, decay=9) * .4


def duar():
    t = t_(.5)
    n = lp(rng.normal(size=len(t)), 900)
    return n / n.std() * np.exp(-t * 12) * .3 + np.sin(2 * np.pi * np.cumsum(60 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 9) * .8


if __name__ == '__main__':
    W = M.write
    W('musik.wav', music() * .55)
    for n, x in dict(boing=boing(), boing2=boing(.35, 210), gedebuk=gedebuk(), jangkrik=jangkrik(31.5), gumam=ramai(4.2),
                     sorak=ramai(3.2, True), mundur=mundur_(), kotek=kotek(), denting=denting(), duar=duar(), mesin=K.mesin(3.4, [42, 70, 60, 46, 74, 66], 0, .3),
                     mesin_diam=K.mesin(4., 38, 40, .2), decit=K.decit(.42, 1250), tegang=K.tegang(2.4), pop=K.pop_(), hitung=K.hitung(1),
                     tin=K.tin(), sedih=K.sedih()).items():
        W(n + '.wav', x if x.ndim == 2 else st(x))
