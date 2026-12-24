"""Jadwal bunyi: klip Freesound CC0 yang sudah ada + sintetis musik.py."""
import numpy as np

from gerak import HOOK, AKSI, ANGKAT, DORONG

K, G = 'sfx/freesound/klip/', 'sfx/gen/parkir/'
out = [(0., G + 'musik.wav', 1.), (25.0, G + 'jangkrik.wav', .7), (0., 'thump')]
for i, (a, b, x0, x1, h) in enumerate(HOOK + AKSI):
    g = min(1., .35 + h * .7)
    if a > 0:
        out.append((a, G + ('boing.wav' if i % 2 else 'boing2.wav'), .55 * g))
    out += [(b, G + 'gedebuk.wav', g), (b + .02, G + 'decit.wav', .3 * g)]
out += [(3.0, 'pass'), (3.5, G + 'pop.wav', .6), (5.3, G + 'pop.wav', .6), (6.8, G + 'pop.wav', .8), (7.9, 'pass'), (9.2, G + 'kotek.wav', .3),
        (10.1, 'click'), (10.4, G + 'gumam.wav', .32), (13.2, G + 'mesin_diam.wav', .2), (14.9, G + 'pop.wav', .6),
        (15.6, G + 'denting.wav', .6), (16.02, G + 'denting.wav', .6), (16.44, G + 'denting.wav', .6), (15.1, G + 'gumam.wav', .25),
        (17.4, G + 'mundur.wav', .4), (17.4, G + 'mesin.wav', .4), (18.3, G + 'gedebuk.wav', .8), (18.31, K + 'panci.wav', .3),
        (20.0, G + 'gedebuk.wav', .8), (20.01, K + 'panci.wav', .3), (20.8, 'pass'), (20.9, G + 'mesin_diam.wav', .3),
        (23.85, G + 'pop.wav', .8), (24.75, G + 'sedih.wav', .4), (25.0, 'pass'),
        (25.9, G + 'tin.wav', .5), (26.6, G + 'tin.wav', .6), (26.95, G + 'tin.wav', .6), (28.7, G + 'tin.wav', .45), (29.3, G + 'tin.wav', .5),
        (26.0, G + 'mesin_diam.wav', .3), (26.4, K + 'motor_datang.wav', .15), (30.32, 'pass'), (33.6, 'chime'), (34.75, 'pass'),
        (35.1, G + 'gumam.wav', .3), (36.42, G + 'hitung.wav', .5), (36.8, G + 'hitung.wav', .6), (37.2, G + 'hitung.wav', .7),
        (38.25, 'pass'), (39.33, G + 'duar.wav', .9), (39.8, G + 'tegang.wav', .45), (40.95, G + 'pop.wav', .5), (ANGKAT, G + 'boing.wav', .8),
        (44.0, G + 'pop.wav', .5), (47.0, G + 'pop.wav', .6), (DORONG, G + 'decit.wav', .7), (DORONG + .02, 'pass'), (48.38, G + 'duar.wav', .7),
        (48.62, 'pass'), (50.15, 'pass'), (53.14, 'chime'), (53.62, G + 'sorak.wav', .75), (53.7, K + 'tepuk.wav', .5),
        (55.0, G + 'denting.wav', .6), (55.3, G + 'denting.wav', .5), (55.7, 'pass'), (57.3, G + 'kotek.wav', .4), (59.9, G + 'pop.wav', .4),
        (61.0, G + 'pop.wav', .4), (62.2, 'thump'), (62.3, G + 'kotek.wav', .3), (64.1, G + 'tegang.wav', .25), (65.3, G + 'kotek.wav', .45)]
for i in range(8):                                               # bocah melompat di kasur
    out.append((30.56 + .56 * i, G + 'boing2.wav', .3 if i < 6 else .15))
for a in (*np.arange(10.6, 12.6, .3), *np.arange(34.85, 36.0, .17), *np.arange(57.4, 59.0, .33), 63.3, 63.55):
    out.append((float(a), 'step'))
cues = tuple(sorted(out, key=lambda c: c[0]))
