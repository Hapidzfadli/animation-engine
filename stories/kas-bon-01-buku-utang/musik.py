"""Musik dan bunyi sintetis Agen Kas Bon ep 1 (dibuat sendiri, bebas lisensi).

python stories/kas-bon-01-buku-utang/musik.py  ->  sfx/gen/kasbon1/*.wav
Alat dasar (kick, snare, saw, bagian aksi dan sains) dipakai dari musik.py episode 0.
"""
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('musik0', HERE.parent / 'pelurumu-ketinggalan' / 'musik.py')
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
M.LENGTH = 80.0
M.OUT = M.ROOT / 'sfx' / 'gen' / 'kasbon1'
SR, t_, hz, put, saw, sine, kick, snare, hat, clap, bp, lp, hp = (
    M.SR, M.t_, M.hz, M.put, M.saw, M.sine, M.kick, M.snare, M.hat, M.clap, M.bp, M.lp, M.hp)
rng = np.random.default_rng(31)


def spy(buf, t0, t1, bpm=126, gain=1., brass=True):
    """Tema mata-mata orisinal: bas merayap kromatis, petikan surf, brass pendek."""
    beat = 60 / bpm
    bas = [40, 40, 43, 40, 46, 45, 43, 42]
    riff = [(0, 64), (.75, 67), (1.5, 70), (2, 69), (2.75, 64), (3.5, 63)]
    n = 0
    while t0 + n * beat < t1 - .05:
        t = t0 + n * beat
        put(buf, t, kick(), .75 * gain)
        if n % 2:
            put(buf, t, snare(), .4 * gain)
        for j in range(2):
            put(buf, t + j * beat / 2, saw(hz(bas[(2 * n + j) % 8] - 0), beat * .42, 520), .4 * gain)
            put(buf, t + j * beat / 2, hat(), .3 * gain, .3 * (-1) ** j)
        if n % 4 == 0:
            for o, p in riff:
                if t + o * beat < t1 - .1:
                    x = saw(hz(p + 0), beat * .7, 2600, a=.003, r=.1)
                    x *= np.exp(-t_(beat * .7)[:len(x)] * 6)
                    put(buf, t + o * beat, x, .17 * gain, -.25)
        if brass and n % 8 == 6:
            for p in (64, 67, 71, 74):
                put(buf, t, saw(hz(p), beat * .5, 2400, a=.01, r=.12), .085 * gain)
        n += 1


def tik(buf, t0, t1, gain=1.):
    """Beku: detik jam, dengung, dan petikan bertanya yang tetap bergerak."""
    n = 0
    mel = [76, 79, 82, 81, 76, 75, 79, 74]
    while t0 + n * .25 < t1 - .05:
        t = t0 + n * .25
        x = np.sin(2 * np.pi * (2600 if n % 2 else 2100) * t_(.03)) * np.exp(-t_(.03) * 160)
        put(buf, t, x, .22 * gain, .4 * (-1) ** n)
        if n % 2 == 0:
            put(buf, t, sine(hz(mel[(n // 2) % 8]), .5, decay=7), .13 * gain, -.2)
        if n % 4 == 0:
            put(buf, t, kick(.25), .5 * gain)
            put(buf, t, saw(hz([40, 43, 42, 41][(n // 4) % 4]), .8, 420), .34 * gain)
        n += 1


def naik(d):
    t = t_(d)
    n = rng.normal(size=len(t))
    x = hp(n, 1500) * (t / d) ** 2 * .3 + np.sin(2 * np.pi * np.cumsum(200 + 700 * (t / d) ** 2) / SR) * .25 * (t / d)
    return x


def music():
    b = np.zeros((int(SR * M.LENGTH), 2))
    M.section_action(b, 0., 3.75, gain=.8)
    spy(b, 3.84, 14.2, gain=.85)
    spy(b, 14.3, 15.9, bpm=100, gain=.5, brass=False)
    M.section_action(b, 15.96, 19.1, gain=.8)
    M.section_tension(b, 19.14, 21.85, gain=.8)
    tik(b, 21.9, 30.45)
    put(b, 28.4, naik(2.0), .5)
    M.section_action(b, 30.55, 31.45, gain=.6)
    spy(b, 33.7, 40.0, bpm=138, gain=.7, brass=False)
    M.section_action(b, 40.06, 45.2, gain=.85)
    M.section_science(b, 45.32, 54.7, gain=.85)
    M.section_action(b, 54.86, 57.3, gain=.85)
    M.section_drone(b, 57.4, 59.2, .5)
    put(b, 57.6, naik(1.55), .45)
    M.section_ending(b, 59.2, 66.8, gain=.75)
    M.section_action(b, 66.94, 69.2, gain=.8)
    spy(b, 69.3, 80.0, gain=.8)
    M.fade(b, 78.9, 80.)
    return b


def st(x):
    return np.column_stack([x, x])


def mesin(d, f0, f1, serak=.35):
    """Raungan mesin: harmonik rendah dengan putaran naik turun."""
    t = t_(d)
    f = np.interp(t / d, np.linspace(0, 1, len(f0)), f0) if isinstance(f0, (list, tuple)) else f0 + (f1 - f0) * t / d
    ph = np.cumsum(f) / SR
    x = sum(np.sin(2 * np.pi * ph * k + k) / k ** .8 for k in (1, 2, 3, 4, 6, 8))
    n = bp(rng.normal(size=len(t)), 120, 1400)
    x = np.tanh((x * .5 + serak * n / n.std()) * (1 + .25 * np.sin(2 * np.pi * ph * .5)))
    return lp(x, 2200) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .15) * .5


def decit(d, f=1500):
    """Decit ban: beberapa nada kasar yang bergetar."""
    t = t_(d)
    w = 1 + .03 * np.sin(2 * np.pi * 7 * t) + .02 * np.cumsum(rng.normal(size=len(t))) / np.sqrt(np.arange(1, len(t) + 1))
    x = sum(np.sin(2 * np.pi * np.cumsum(f * r * w) / SR) * g for r, g in ((1, .5), (1.48, .3), (2.07, .2)))
    n = bp(rng.normal(size=len(t)), 900, 4200)
    return (x * .5 + n / n.std() * .35) * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .18) * .45


def gesek(d):
    t = t_(d)
    n = bp(rng.normal(size=len(t)), 1200, 6500)
    return n / n.std() * (.6 + .4 * np.abs(np.sin(2 * np.pi * 17 * t))) * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .3) * .16


def krek():
    d = .5
    t = t_(d)
    n = bp(rng.normal(size=len(t)), 700, 7500)
    x = n / n.std() * np.exp(-t * 16) * .5
    for a in (0, .025, .05, .085, .13):
        i = int(a * SR)
        x[i:] += np.sin(2 * np.pi * 900 * t[:len(t) - i]) * np.exp(-t[:len(t) - i] * 130) * .7
    return x


def halaman():
    d = .11
    t = t_(d)
    n = hp(rng.normal(size=len(t)), 2500)
    return n / n.std() * np.sin(np.pi * t / d) ** 2 * .28


def tegang(d):
    """Tali dan kertas menahan: derit rendah naik."""
    t = t_(d)
    f = 140 + 90 * (t / d) + 12 * np.sin(2 * np.pi * 9 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.5 + .5 * (rng.random(len(t)) > .4))
    return bp(x, 200, 1800) * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .1) * .3


def pop_():
    t = t_(.16)
    return np.sin(2 * np.pi * np.cumsum(420 + 900 * t / .16) / SR) * np.exp(-t * 22) * .7


def hitung(n):
    x = sine(hz(76 if n < 3 else 83), .5, decay=8) + .5 * sine(hz(88 if n < 3 else 95), .5, decay=10)
    return x * .6


def beku():
    d = 1.1
    t = t_(d)
    x = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 4) + 40) / SR) * np.exp(-t * 3) * .7
    k = sum(sine(hz(p), d, decay=4) for p in (91, 95, 98)) * .12
    return x + k


def kasir():
    x = np.zeros(int(SR * .9))
    for a, p, g in ((0, 96, .4), (.09, 100, .5)):
        y = sine(hz(p), .7, decay=5) + .4 * sine(hz(p) * 2.76, .7, decay=8)
        i = int(a * SR)
        x[i:i + len(y)] += y * g
    n = krek()[: int(.2 * SR)] * .25
    x[:len(n)] += n
    return x


def sedih():
    x = np.zeros(int(SR * 1.5))
    for a, p, l in ((0, 58, .34), (.34, 57, .34), (.68, 56, .8)):
        t = t_(l)
        f = hz(p) * (1 + .018 * np.sin(2 * np.pi * 6 * t))
        y = lp(2 * ((np.cumsum(f) / SR) % 1) - 1, 1100) * np.minimum(1, t / .03) * np.clip((l - t) / .06, 0, 1)
        i = int(a * SR)
        x[i:i + len(y)] += y * .5
    return x


def tin():
    t = t_(.34)
    x = np.sign(np.sin(2 * np.pi * 415 * t)) + np.sign(np.sin(2 * np.pi * 523 * t))
    return lp(x, 2600) * np.minimum(1, t / .01) * np.minimum(1, (.34 - t) / .04) * .22


if __name__ == '__main__':
    W = M.write
    W('musik.wav', music() * .55)
    W('mesin_jalan.wav', st(mesin(11.6, [62, 74, 82, 88, 92, 80, 60, 48], 0)))
    W('mesin_diam.wav', st(mesin(4., 38, 40, .2)))
    W('mesin_gas.wav', st(mesin(4.0, [50, 130, 150, 138, 152, 145], 0, .5)))
    W('mesin_gas2.wav', st(mesin(2.5, [120, 150, 170, 215], 0, .5)))
    W('decit_rem.wav', st(decit(1.0)))
    W('decit_gas.wav', st(decit(2.2, 1150)))
    W('gesek.wav', st(gesek(11.6)))
    W('krek.wav', st(krek()))
    W('halaman.wav', st(halaman()))
    W('tegang.wav', st(tegang(3.0)))
    W('pop.wav', st(pop_()))
    W('hitung.wav', st(hitung(1)))
    W('hitung1.wav', st(hitung(3)))
    W('beku.wav', st(beku()))
    W('kasir.wav', st(kasir()))
    W('sedih.wav', st(sedih()))
    W('tin.wav', st(tin()))
