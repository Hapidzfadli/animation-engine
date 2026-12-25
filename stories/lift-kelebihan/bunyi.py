"""Jadwal bunyi: sintetis (musik.py cerita ini dan Parkir Sejengkal)."""
import numpy as np

from gerak import JATUH, KELUAR, MASUK

P, G = 'sfx/gen/parkir/', 'sfx/gen/lift/'
out = [(0., G + 'musik.wav', 1.), (0., 'thump')]
for t, g in ((.02, .45), (.7, .3), (1.4, .28), (2.8, .3), (8.48, .75), (36.06, .55), (36.7, .4), (37.4, .35), (58.31, .75), (59.0, .5)):
    out.append((t, G + 'tiit.wav', g))
out += [(.5, G + 'gumam.wav', .35), (3.3, G + 'tarik.wav', .5), (3.62, P + 'gedebuk.wav', .7), (4.2, P + 'gedebuk.wav', .8), (4.95, 'pass')]
out += [(5.0 + .1 * i, P + 'hitung.wav', .4) for i in range(8)]
out += [(6.6, 'pass'), (8.5, P + 'duar.wav', .35), (12.2, P + 'boing2.wav', .4), (12.95, P + 'pop.wav', .7), (13.1, P + 'boing.wav', .5),
        (13.9, 'pass'), (14.2, P + 'pop.wav', .7), (15.05, P + 'gedebuk.wav', .35), (15.0, 'pass')]
out += [(15.75 + .455 * i, P + 'boing.wav', .3) for i in range(4)]
out += [(17.3, G + 'ding.wav', .4), (18.95, P + 'denting.wav', .6), (19.45, 'pass'), (19.52, P + 'gedebuk.wav', .35), (20.0, G + 'kecipak.wav', .6), (20.6, G + 'kecipak.wav', .6),
        (21.2, G + 'kecipak.wav', .5), (21.7, P + 'pop.wav', .6), (22.4, 'chime'), (23.15, 'pass'), (23.22, P + 'gedebuk.wav', .35), (24.98, 'pass'), (25.0, P + 'tegang.wav', .4)]
out += [(25.05 + .25 * i, G + 'detak.wav', .6) for i in range(6)]
out += [(26.55, G + 'cap.wav', .9), (27.55, 'pass'), (27.67, P + 'gedebuk.wav', .35), (28.2, 'click'), (28.7, 'click'), (29.1, 'click'), (29.88, P + 'pop.wav', .8), (30.5, P + 'sedih.wav', .4),
        (31.1, 'pass')]
out += [(32.1 + .06 * i, P + 'hitung.wav', .32) for i in range(9)]
out += [(33.05, G + 'cap.wav', .6), (33.8, 'pass'), (33.95, G + 'tarik.wav', .25), (35.05, P + 'boing2.wav', .6), (JATUH, P + 'gedebuk.wav', 1.), (JATUH + .03, P + 'boing.wav', .5),
        (36.0, 'pass'), (36.04, 'click'), (37.12, G + 'tarik.wav', .75), (38.4, P + 'gedebuk.wav', .5), (38.85, 'pass'), (39.0, G + 'gumam.wav', .5)]
out += [(40.95 + .39 * i, G + 'detak.wav', .8) for i in range(6)]
out += [(43.33, 'pass'), (45.26, 'pass'), (46.8, G + 'kecipak.wav', .5), (47.72, 'pass'), (48.0, G + 'gumam.wav', .4), (50.25, G + 'geser.wav', .5), (51.3, G + 'naik.wav', .32),
        (51.9, P + 'denting.wav', .3), (53.1, 'pass')]
out += [(53.45 + .22 * i, P + 'pop.wav', .5) for i in range(1, 6)]
out += [(56.05, G + 'ding.wav', .7), (56.05, G + 'geser.wav', .5), (56.3, G + 'gumam.wav', .6), (58.32, P + 'duar.wav', .4)]
for a in (*np.arange(6.6, 8.4, .23), *np.arange(17.4, 18.6, .24), *np.arange(44.35, 45.3, .22), *np.arange(46.15, 47.7, .22), *np.arange(47.9, 50.0, .19), *np.arange(56.2, 57.9, .13)):
    out.append((float(a), 'step'))
cues = tuple(sorted(out, key=lambda c: c[0]))
