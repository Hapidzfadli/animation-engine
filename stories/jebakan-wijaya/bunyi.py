"""Jadwal bunyi Jebakan Wijaya: semuanya sintetis. Bunyi di bawah narasi sengaja dibuat pelan."""
import numpy as np

P, G, L, W = 'sfx/gen/parkir/', 'sfx/gen/peti/', 'sfx/gen/lift/', 'sfx/gen/wijaya/'
out = [(0., W + 'musik.wav', 1.), (0., P + 'jangkrik.wav', .3), (3.1, P + 'gumam.wav', .0001), (3.35, 'pass'), (3.45, P + 'pop.wav', .3), (5.1, 'pass'), (6.05, W + 'besi.wav', .6), (6.5, 'pass'), (6.55, G + 'tali.wav', .4),
       (7.5, 'pass'), (7.76, G + 'guntur.wav', .55), (7.6, W + 'ombak.wav', .5), (8.0, W + 'gong.wav', .5), (10.12, 'pass'), (10.35, G + 'guntur.wav', .6), (10.72, G + 'dentum.wav', .7), (11.3, W + 'ombak.wav', .5), (11.3, 'pass'),
       (12.5, G + 'guntur.wav', .35), (13.4, 'pass'), (13.5, L + 'geser.wav', .3), (14.55, W + 'besi.wav', .3), (15.35, 'pass'), (15.67, P + 'duar.wav', .7), (15.68, G + 'buka.wav', .8), (16.72, L + 'geser.wav', .4),
       (17.4, 'pass'), (17.42, G + 'dentum.wav', .6), (18.62, P + 'kotek.wav', .75), (19.25, 'pass'), (19.5, G + 'guntur.wav', .4), (20.4, W + 'teriak.wav', .3), (21.1, 'pass'), (22.98, W + 'besi2.wav', .5), (23.24, G + 'guntur.wav', .55),
       (23.24, G + 'dentum.wav', .7), (24.28, 'pass'), (25.25, P + 'kotek.wav', .55), (25.35, W + 'besi.wav', .2), (25.7, 'pass'), (26.32, P + 'gedebuk.wav', .4), (26.95, P + 'gedebuk.wav', .5), (27.35, 'pass'), (28.62, P + 'pop.wav', .3), (29.45, 'pass'),
       (29.62, P + 'denting.wav', .4), (30.9, P + 'pop.wav', .5), (31.1, 'pass'), (31.68, W + 'besi.wav', .6), (31.75, W + 'teriak.wav', .5), (32.36, 'pass'), (32.38, W + 'kuda.wav', .8), (32.45, W + 'ringkik.wav', .3), (34.25, 'pass'),
       (34.48, P + 'duar.wav', 1.), (34.5, G + 'dentum.wav', .9), (34.95, P + 'duar.wav', .7), (35.25, P + 'duar.wav', .55), (34.7, W + 'teriak.wav', .5), (35.7, 'pass'), (35.75, W + 'denting.wav', .3), (36.8, 'pass'), (36.95, W + 'gong.wav', .6),
       (37.0, W + 'teriak.wav', .7), (37.7, W + 'teriak.wav', .5), (38.55, 'pass'), (38.75, G + 'tali.wav', .4), (39.3, L + 'geser.wav', .14), (40.78, 'pass'), (41.02, P + 'gedebuk.wav', .6), (41.04, G + 'koin.wav', .45), (41.15, P + 'gedebuk.wav', .6),
       (41.28, P + 'gedebuk.wav', .6), (41.75, 'pass'), (42.1, P + 'boing2.wav', .3), (42.6, 'pass'), (42.95, G + 'dentum.wav', .5), (43.9, 'pass'), (44.0, P + 'pop.wav', .7), (45.3, P + 'pop.wav', .7), (45.32, G + 'guntur.wav', .35), (46.3, L + 'detak.wav', .5),
       (46.8, L + 'detak.wav', .5), (47.2, 'pass'), (47.45, P + 'denting.wav', .45), (48.25, P + 'pop.wav', .4), (48.85, 'pass'), (51.1, 'pass'), (52.45, W + 'besi2.wav', .12), (53.05, G + 'dentum.wav', .6), (53.62, P + 'pop.wav', .25), (53.3, P + 'jangkrik.wav', .4),
       (54.25, 'pass'), (54.3, W + 'kerang.wav', .45), (54.36, W + 'teriak.wav', .7), (54.36, G + 'dentum.wav', .9), (54.4, G + 'guntur.wav', .4), (54.9, W + 'denting.wav', .4), (55.55, 'pass'), (55.6, W + 'derap.wav', .6), (55.7, W + 'teriak.wav', .4),
       (56.65, 'pass'), (56.75, W + 'ombak.wav', .5), (56.9, G + 'cebur.wav', .35), (58.55, G + 'cebur.wav', .3), (58.65, 'pass'), (58.95, W + 'kuda.wav', .55), (59.75, P + 'gedebuk.wav', .5), (60.18, 'pass'), (60.25, W + 'gong.wav', .45), (61.2, W + 'teriak.wav', .5),
       (62.0, 'pass'), (63.2, P + 'pop.wav', .7), (64.05, P + 'pop.wav', .7), (64.55, 'pass'), (64.62, P + 'jangkrik.wav', .3)]
out += [(32.5 + .27 * i, W + 'panah.wav', .28) for i in range(7)] + [(48.98 + .19 * i, W + ('besi.wav', 'besi2.wav')[i % 2], .2) for i in range(10)] + [(35.9 + .1225 * i, P + 'hitung.wav', .4) for i in range(8)]
out += [(float(a), 'step') for a in (*np.arange(.1, 3.3, .28), *np.arange(51.3, 53., .31), *np.arange(64.7, 65.5, .28), *np.arange(15.8, 16.9, .16))]
cues = tuple(sorted((c for c in out if len(c) < 3 or c[2] > .001), key=lambda c: c[0]))
