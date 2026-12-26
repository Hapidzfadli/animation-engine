"""Jadwal bunyi Tiga Peti: semuanya sintetis (musik.py cerita ini, Lift Kelebihan, dan Parkir Sejengkal)."""
import numpy as np

P, G, L = 'sfx/gen/parkir/', 'sfx/gen/peti/', 'sfx/gen/lift/'
out = [(0., G + 'musik.wav', 1.), (0., G + 'cebur.wav', .6), (.17, G + 'caplok.wav', .9), (.3, G + 'geram.wav', .5), (1.0, G + 'cebur.wav', .55), (1.33, G + 'caplok.wav', .85), (1.9, 'pass'),
       (2.0, G + 'geram.wav', .75), (2.7, G + 'geram.wav', .6), (3.44, G + 'caplok.wav', 1.), (3.55, 'pass'), (4.2, 'pass'), (4.8, 'pass'), (5.5, G + 'tali.wav', .3), (6.35, P + 'boing2.wav', .35), (6.6, 'pass')]
out += [(a, G + 'guntur.wav', v) for a, v in ((.2, .5), (1.36, .4), (3.45, .55), (14.68, .4), (27.58, .4), (47.45, .5), (51., .5), (52.68, .35), (63.5, .5))]
out += [(a, G + 'dentum.wav', v) for a, v in ((3.45, .8), (20.72, .8), (21.7, .55), (27.58, .8), (40.85, .7), (55.6, .7), (56.58, .8))]
for a in (8.12, 8.32, 8.56):
    out += [(a, P + 'gedebuk.wav', .8), (a + .02, G + 'buka.wav', .35)]
out += [(8.75, 'pass'), (9.9, G + 'buka.wav', .7), (9.95, G + 'koin.wav', .8), (10.72, G + 'buka.wav', .7), (10.78, P + 'kotek.wav', .6), (11.35, G + 'buka.wav', .7), (11.4, P + 'kotek.wav', .6), (12.05, G + 'buka.wav', .6),
        (12.15, G + 'kertas.wav', .0001), (12.1, 'pass'), (12.4, 'pass'), (12.7, 'pass'), (13.45, P + 'pop.wav', .8), (13.5, G + 'sorak.wav', .3), (14.2, 'pass'), (14.65, P + 'denting.wav', .7),
        (15.62, 'pass'), (15.8, G + 'kretek.wav', .8), (16.3, G + 'rol.wav', .55), (17.08, P + 'duar.wav', .5), (17.1, G + 'buka.wav', .8), (17.14, P + 'kotek.wav', .9), (17.38, P + 'boing.wav', .5),
        (18.1, 'pass'), (20.18, P + 'pop.wav', .8), (22.0, P + 'kotek.wav', .22), (22.72, 'pass'), (22.75, G + 'sorak.wav', .6), (23.4, L + 'gumam.wav', .5), (24.45, 'pass'), (24.86, P + 'gedebuk.wav', .3), (25.04, P + 'gedebuk.wav', .3),
        (25.75, P + 'pop.wav', .7), (26.5, P + 'pop.wav', .7), (27.58, P + 'gedebuk.wav', 1.), (27.59, L + 'cap.wav', .9), (28.45, 'pass')]
out += [(29.6 + .1 * i, P + 'gedebuk.wav', .3 - .02 * i) for i in range(9)]
out += [(31.3, 'pass'), (31.55, P + 'pop.wav', .6), (31.7, L + 'geser.wav', .55), (32.6, 'pass'), (32.72, G + 'kertas.wav', .0001), (33.3, 'click'), (33.55, P + 'denting.wav', .6), (34.05, 'pass')]
out += [(34.34 + .085 * i, G + 'buka.wav', .5) for i in range(12)]
out += [(34.4, G + 'ayamramai.wav', .85), (35.1, 'pass'), (36.85, 'pass'), (37.4, P + 'pop.wav', .5), (37.9, 'pass'), (38.7, P + 'denting.wav', .5), (39.3, 'chime'), (40.9, P + 'kotek.wav', .4), (42.05, 'pass')]
out += [(42.3 + .1 * i, P + 'hitung.wav', .5) for i in range(3)]
out += [(43.65, 'pass'), (43.75, P + 'boing2.wav', .35), (44.72, P + 'gedebuk.wav', .5), (45.6, 'pass'), (46.07, P + 'gedebuk.wav', .5), (46.36, G + 'buka.wav', .6), (46.4, P + 'kotek.wav', .5), (46.6, 'pass'), (46.8, P + 'pop.wav', .8),
        (47.4, 'pass'), (47.5, G + 'kertas.wav', 1.), (48.6, 'pass'), (50.95, 'pass'), (51.0, G + 'derap.wav', .7), (53.35, 'pass'), (54.05, P + 'pop.wav', .7), (54.95, 'thump'), (55.6, G + 'kretek.wav', .9), (55.78, G + 'rol.wav', .7),
        (56.58, G + 'buka.wav', .8), (56.75, P + 'kotek.wav', .55), (57.2, P + 'sedih.wav', .5), (57.95, G + 'cebur.wav', .6), (58.3, L + 'cap.wav', .3), (58.6, P + 'denting.wav', .5), (58.9, G + 'tali.wav', .5), (59.2, G + 'geram.wav', .5),
        (59.68, 'pass'), (59.75, G + 'buka.wav', .5), (59.82, G + 'koin.wav', .7), (60.72, G + 'buka.wav', .8), (60.95, 'pass'), (61.92, P + 'pop.wav', .8), (62.0, G + 'sorak.wav', .35), (63.0, P + 'pop.wav', .8), (63.45, G + 'tali.wav', .9),
        (63.5, 'pass'), (64.1, P + 'boing.wav', .7), (64.82, G + 'cebur.wav', .5)]
for a in (*np.arange(18.05, 19.75, .3), *np.arange(31.0, 31.5, .13), *np.arange(51., 53.3, .21)):
    out.append((float(a), 'step'))
cues = tuple(sorted((c for c in out if len(c) < 3 or c[2] > .001), key=lambda c: c[0]))
