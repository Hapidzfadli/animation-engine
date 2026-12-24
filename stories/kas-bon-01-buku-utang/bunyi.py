"""Jadwal bunyi: rekaman Freesound yang sudah ada (tembakan, logam, kaca) + sintetis musik.py."""
import numpy as np

from aksi import LEDAK, REM, KREK, GAS, COPOT, TABRAK, TANGKAP, SUSUN, BUKA, BEKU

K = 'sfx/freesound/klip/'
G = 'sfx/gen/kasbon1/'
out = [(0., G + 'musik.wav', 1.), (0., G + 'mesin_jalan.wav', .5), (0., G + 'gesek.wav', .55), (REM - .55, G + 'decit_rem.wav', .8),
       (REM + .12, 'thump'), (12.6, G + 'mesin_diam.wav', .3), (15.2, K + 'selongsong.wav', .4), (15.5, K + 'selongsong.wav', .3)]
for i, a in enumerate(LEDAK):
    out.append((a, K + f'tembak{1 + i % 3}.wav', .5))
    if i % 2:
        out.append((a + .08, K + 'pantul.wav', .4))
out += [(6.25, G + 'halaman.wav', .8), (6.5, G + 'halaman.wav', .8), (17.32, K + 'pantul.wav', .25), (17.36, 'click'), (17.6, 'pass'),
        (18.62, 'click'), (20.2, G + 'pop.wav', .5), (BEKU[0] - .05, G + 'beku.wav', .9), (23.42, G + 'pop.wav', .8), (25.12, G + 'pop.wav', .8),
        (28.62, G + 'hitung.wav', .8), (29.32, G + 'hitung.wav', .8), (29.92, G + 'hitung1.wav', .9),
        (30.55, G + 'pop.wav', .6), (30.6, G + 'tegang.wav', .0), (KREK, G + 'krek.wav', 1.), (KREK + .1, 'pass'),
        (KREK + .65, 'thump'), (KREK + .66, K + 'panci.wav', .7), (KREK + 1.0, K + 'pantul.wav', .2), (33.6, 'pass'),
        (39.0, 'thump'), (39.1, G + 'pop.wav', .5), (BUKA - .1, G + 'tegang.wav', .15), (BUKA + .5, 'click'),
        (GAS, G + 'mesin_gas.wav', .55), (GAS + .15, G + 'decit_gas.wav', .5), (GAS + .5, G + 'tegang.wav', .5), (44.45, G + 'pop.wav', .5),
        (45.3, 'pass'), (46.4, G + 'pop.wav', .5), (47.8, G + 'pop.wav', .5), (49.6, G + 'tegang.wav', .3), (51.45, 'pass'),
        (51.6, G + 'tegang.wav', .35), (53.6, G + 'pop.wav', .7), (54.8, G + 'mesin_gas2.wav', .55), (55.2, G + 'tegang.wav', .45),
        (COPOT, G + 'krek.wav', 1.), (COPOT, K + 'panci.wav', .8), (COPOT + .5, 'thump'), (TABRAK, 'thump'), (TABRAK + .02, K + 'panci.wav', .8),
        (TABRAK + .1, K + 'kaca.wav', .4), (57.9, 'pass'), (TANGKAP, G + 'pop.wav', .8), (TANGKAP + .05, 'chime'),
        (61.0, G + 'kasir.wav', .8), (62.4, G + 'halaman.wav', .9), (63.6, G + 'kasir.wav', .6), (65.55, G + 'sedih.wav', .7),
        (69.3, G + 'pop.wav', .8), (69.4, G + 'mesin_diam.wav', .3), (70.6, K + 'panci.wav', .2), (72.16, G + 'pop.wav', .8),
        (72.5, G + 'tin.wav', .7), (72.95, G + 'tin.wav', .7), (76.45, 'pass'), (76.5, G + 'pop.wav', .7)]
for j in range(16):                                              # halaman jatuh satu-satu
    out.append((SUSUN[0] + .1 + (SUSUN[1] - SUSUN[0]) * j / 16, G + 'halaman.wav', .75))
for i in range(4):
    for a in (67.3 + .47 * i, 68.5 + .3 * i):
        out.append((a, K + f'tembak{1 + i % 3}.wav', .35))
for a in np.arange(66.95, 69.2, .19):
    out.append((float(a), 'step'))
cues = tuple(sorted((c for c in out if len(c) < 3 or c[2] > 0), key=lambda c: c[0]))
