"""Tiga Peti Raja: ganti atau tetap?"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

from engine.camera import Shot  # noqa: E402
from engine.core import V  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

SUNS['psiang'] = ((-.34, .72, .6), 0., 0.)
SUNS['psenja'] = ((-.5, .5, .7), 0., 0.)
SUNS['pmalam'] = ((.3, .85, .44), 0., 0.)

import istana as G  # noqa: E402
from istana import SC, tempat  # noqa: E402
from drama import bingkai  # noqa: E402
from gerak import CAST, LENGTH, MULUT, DEPAN, RI, CI, animate  # noqa: E402

HENTAK = [.18, 1.34, 8.12, 8.32, 8.56, 9.95, 10.76, 11.4, 17.12, 27.58, 56.6]


def _punch(t):
    g = b = 0.
    for i, a in enumerate(HENTAK):
        d = t - a - .03
        if -.2 < d < .35:
            w = np.exp(-(d / .075) ** 2)
            g += w
            b += w * (1 if i % 2 else -1)
    return g / (1 + .35 * g), b


def _beyond(a, b, pad=.4):
    k = pad / abs(b[0] - a[0])
    out = [b[0] + (pad if b[0] > a[0] else -pad)]
    out += [tuple(V(*b[i]) + (V(*b[i]) - V(*a[i])) * k) for i in (1, 2)]
    return (*out, *b[3:])


def shot(name, start, keys, light, center=None, scale=18, punch=.9, mix=.6, redam=.88, **kw):
    """keys = (t, mata, sasaran, fov, miring). Jalur mulus, melambat di ujung, dihentak saat kejadian."""
    T = np.array([k[0] for k in keys], float)
    D = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys], float)
    if redam < 1:                                                 # gerak kamera kuat tetapi tetap terbaca
        D = D.mean(0) + (D - D.mean(0)) * redam
    path = PchipInterpolator(T, D) if len(T) > 2 else (lambda x: D[0] + (D[1] - D[0]) * (x - T[0]) / (T[1] - T[0]))
    out = []
    for u in np.linspace(0, 1, max(25, int((T[-1] - T[0]) * 24))):
        w = u + mix * (u * u * (3 - 2 * u) - u)
        tt = T[0] + (T[-1] - T[0]) * u
        r = path(T[0] + (T[-1] - T[0]) * w)
        g, b = _punch(tt) if punch else (0., 0.)
        out.append((tt, tuple(r[:3]), tuple(r[3:6]), float(r[6]) - 2.6 * g * punch, float(r[7]) + 1.4 * b * punch))
    if center is None:
        center = tuple(np.mean([k[2] for k in keys], 0) * V(1, 0, 1))
    out = [_beyond(out[1], out[0]), *out, _beyond(out[-2], out[-1])]
    kw.setdefault('rim', 2.6)
    kw.setdefault('sd', .12)
    kw.setdefault('caption_y', .8)
    return Shot(name, start, out, light=light, shadow=(center, scale), face=1., **kw)


def diam(name, start, end, eye, aim, fov, light, bank=0., **kw):
    """Kamera berhenti total untuk lelucon datar."""
    return shot(name, start, [(start, eye, aim, fov, bank), (end, eye, aim, fov, bank)], light, **kw)


S, J, M = 'psiang', 'psenja', 'pmalam'
A0, B0 = (1.7, 1.0, 12.4), (.1, 3.35, 4.6)                       # bingkai pertama = bingkai terakhir
A1, B1 = (-1.6, 1.3, 11.4), (0, 3.5, 4.6)
W = tempat(RI, CI)
D = DEPAN
shots = [
    shot('hook', 0, [(0, A0, B0, 52, -5), (1.9, A1, B1, 52, 5)], J, redam=1.),
    shot('mulut', 1.9, [(1.9, V(*MULUT) + V(0, 0, .6), (.0, 4.0, 4.6), 66, 6), (3.5, V(*MULUT) + V(0, 0, .2), (.0, 3.9, 4.6), 60, -7)], J, punch=0, caption_y=.72),
    shot('merem', 3.5, [(3.5, (6.4, 3.4, 8.8), (0, 4.2, 4.6), 50, -8), (4.7, (1.5, 5.2, 12.2), (0, 4.4, 4.6), 48, 3), (5.7, (-3.0, 4.6, 10.4), (0, 4.5, 4.6), 46, 5),
                        (6.6, (-1.0, 4.9, 9.4), (0, 4.75, 4.6), 44, 0)], J),
    shot('aturan', 6.6, [(6.6, (-4.6, 8.6, 10.6), (0, 2.6, 1.0), 54, 8), (7.7, (-3.0, 5.4, 8.6), (0, 1.9, -2.4), 54, 2), (8.75, (1.0, 2.7, 7.6), (0, 2.1, -3.1), 54, -4)], S),
    shot('isi', 8.75, [(8.75, (-5.0, 1.6, 2.6), (-1.6, 1.8, -3.1), 54, -4), (10.2, (-3.0, 2.0, 3.6), (-1.7, 2.0, -3.1), 54, 0), (11.0, (-.2, 2.1, 3.4), (.2, 2.0, -3.1), 54, 3), (12.1, (2.8, 2.0, 4.0), (1.5, 2.0, -3.1), 54, 5)], S),
    shot('acak', 12.1, [(12.1, (.5, 11.0, -1.4), (0, .8, -2.9), 56, -14), (12.95, (-.5, 10.0, -1.4), (0, .8, -2.9), 56, 16)], S, punch=0),
    shot('pilih', 12.95, [(12.95, (-1.4, 2.7, -8.6), (-.6, 2.8, 2.0), 56, 5), (14.2, (-5.2, 2.6, -8.3), (-1.4, 2.7, 1.0), 54, -2)], S, punch=0, center=(0, 0, 2)),
    shot('senyum', 14.2, [(14.2, (3.0, 1.5, 4.4), (5.6, 3.6, -2.3), 50, 9), (15.62, (4.9, 2.3, 3.2), (5.7, 3.9, -2.3), 48, -5)], S, punch=0),
    shot('buka', 15.62, [(15.62, (-1.4, 3.6, 2.4), (3.6, 2.5, -3.2), 52, 4), (17.08, (1.9, 2.3, 1.6), (3.7, 2.7, -3.4), 52, -3)], S, punch=0),
    shot('ayam', 17.08, [(17.08, (2.4, 2.5, 3.6), (3.0, 3.0, -4.0), 54, -5), (18.1, (4.2, 2.9, 4.2), (3.2, 3.0, -4.0), 54, 4)], S, punch=1.2),
    shot('tawar', 18.1, [(18.1, (6.6, 3.0, 5.2), (4.2, 2.8, -2.2), 52, -4), (19.4, (3.4, 3.2, 6.4), (1.8, 2.7, -2.4), 52, 0), (20.72, (3.2, 5.0, 12.0), (.7, 3.0, 0), 52, 4)], S, punch=0, sd=.17),
    diam('duel', 20.72, 22.72, (10.9, 2.6, .76), (0, 2.5, .8), 52, J),
    shot('ribut', 22.72, [(22.72, (-5.0, 1.6, 21.4), (-1.9, 3.2, 13.6), 56, -8), (23.6, (.4, 2.6, 25.4), (0, 3.2, 12.6), 54, 0), (24.45, (5.0, 2.0, 21.8), (1.9, 3.2, 13.4), 56, 7)], J, punch=0, center=(0, 0, 12), scale=20),
    shot('limapuluh', 24.45, [(24.45, (2.8, 6.4, 6.6), (-1.2, 2.2, -2.4), 52, 7), (25.8, (-1.0, 3.4, 7.4), (-1.1, 2.6, -2.0), 52, 0), (27.5, (-1.4, 3.0, 6.9), (-1.1, 2.8, -1.8), 52, -3)], J, punch=0),
    diam('salah', 27.5, 28.45, (-.9, 2.9, 7.4), (-1.05, 3.0, -1.8), 52, J),
    shot('seratus', 28.45, [(28.45, SC + V(-1.3, 1.9, 5.4), SC + V(-1.4, .9, 0), 50, -4), (29.4, SC + V(-1.0, 2.6, 7.6), SC + V(-1.0, 1.7, -.4), 52, 0),
                            (31.3, SC + V(2.6, 9.8, 23.0), SC + V(0, 4.2, -7.0), 56, 5)], M, center=tuple(SC + V(0, 0, -6)), scale=30, punch=0, caption_y=.84),
    shot('satu', 31.3, [(31.3, SC + V(-7.6, 3.0, 10.2), SC + V(-3.9, 1.7, 1.0), 52, -5), (32.6, SC + V(1.2, 2.4, 11.4), SC + V(-1.2, 1.9, 4.0), 50, 3)], M, punch=0),
    shot('tahu', 32.6, [(32.6, SC + V(1.0, 4.4, 12.6), SC + V(2.8, 3.0, 5.6), 50, 5), (34.05, SC + V(4.4, 3.5, 11.2), SC + V(3.4, 2.95, 5.8), 48, -2)], M, punch=0, caption_y=.84),
    shot('buka98', 34.05, [(34.05, SC + V(-9.0, 4.4, 9.5), SC + V(-2.0, 3.0, -4.0), 58, -9), (35.2, SC + V(-2.0, 9.6, 1.5), SC + V(1.0, 6.0, -13.0), 60, 0),
                           (36.85, SC + V(8.6, 11.0, 7.4), SC + V(-1.5, 2.6, -7.5), 58, 9)], M, center=tuple(SC + V(0, 0, -5)), scale=28, punch=0, caption_y=.84),
    shot('sisa', 36.85, [(36.85, D + V(4.8, 1.5, 6.4), D + V(.5, 1.8, 0), 52, 5), (37.9, D + V(1.0, 2.2, 6.6), D + V(.6, 2.0, 0), 50, 0)], M, punch=0, caption_y=.84),
    shot('jauh', 37.9, [(37.9, D + V(1.4, 3.2, 5.2), W + V(-1.0, .2, 0), 54, -6), (39.2, W + V(-2.4, 6.2, 9.6), W + V(.5, 1.3, 0), 52, 3), (40.85, W + V(1.3, 5.0, 7.8), W + V(.8, 1.75, 0), 50, -2)], M,
         punch=0, center=tuple(SC + V(0, 0, -6)), scale=26),
    diam('masih', 40.85, 42.05, D + V(1.0, 2.7, 8.0), D + V(.9, 2.5, 0), 48, M),
    shot('sama', 42.05, [(42.05, (-6.6, 5.6, 5.4), (-.4, 1.8, -3.0), 52, -7), (43.65, (-1.2, 3.1, 7.0), (-.4, 2.3, -3.0), 54, 1)], S, punch=0),
    shot('sepertiga', 43.65, [(43.65, (-.2, 2.3, 5.4), (-2.5, 2.6, -3.0), 52, 5), (45.6, (-3.3, 2.8, 5.0), (-2.6, 2.9, -3.0), 52, -3)], S, punch=0),
    shot('duapertiga', 45.6, [(45.6, (-2.2, 2.6, 4.6), (.8, 2.7, -3.0), 54, -5), (46.5, (2.4, 2.9, 6.8), (1.3, 2.9, -3.0), 54, 0), (47.4, (.6, 2.8, 6.0), (.6, 2.9, -3.0), 52, 4)], S, punch=0),
    shot('surat', 47.4, [(47.4, (5.6, 12.0, 15.4), (1.6, 3.2, -1.6), 56, -10), (48.7, (3.8, 5.4, 7.6), (1.7, 2.8, -2.0), 54, 3), (50.95, (-.2, 3.6, 7.0), (1.7, 3.7, -2.0), 52, -5)], M, punch=0, sd=.17),
    shot('doktor', 50.95, [(50.95, (-3.6, 1.3, 23.0), (-.6, 3.0, 13.0), 56, -7), (53.35, (3.4, 2.7, 24.8), (.3, 3.1, 15.0), 54, 6)], M, punch=0, sd=.17, center=(0, 0, 14), scale=20),
    shot('ganti', 53.35, [(53.35, (-3.4, 1.0, 8.0), (0, 4.5, 4.6), 54, -9), (54.3, (-.9, 2.6, 14.6), (0, 4.0, 4.4), 40, 0), (55.6, (1.0, 3.9, 10.6), (0, 4.3, 4.4), 62, 5)], J, punch=0, sd=.2),
    shot('dibuka', 55.6, [(55.6, (-1.9, 3.4, 4.6), (0, 2.2, -3.2), 52, 5), (56.5, (.1, 2.8, 4.4), (0, 2.6, -3.2), 50, 0)], J, punch=0),
    diam('ayam2', 56.5, 57.9, (0, 3.0, 5.6), (0, 2.75, -3.2), 48, J),
    shot('serbet', 57.9, [(57.9, (1.8, .75, 12.0), (-.1, 2.35, 4.6), 54, 7), (59.68, (-.5, 1.7, 12.4), (0, 2.3, 4.4), 52, -3)], J, punch=0),
    shot('janji', 59.68, [(59.68, (-.6, 3.6, 5.6), (-3.3, 2.4, -3.0), 50, -4), (60.95, (-2.6, 3.0, 5.0), (-3.6, 2.6, -3.0), 48, 2)], J, punch=0),
    shot('tanya', 60.95, [(60.95, (3.4, 2.2, 21.4), (0, 3.4, 11.4), 54, 7), (62.0, (.8, 3.4, 25.2), (0, 3.9, 10.6), 52, 0), (63.45, (-.3, 3.9, 24.9), (0, 4.0, 10.0), 52, -2)], J, punch=0, center=(0, 0, 11), scale=20, caption_y=.86),
    shot('jatuh', 63.45, [(63.45, (-1.0, 6.2, 14.6), (0, 6.2, 4.6), 52, 6), (64.2, (.6, 2.8, 13.6), (0, 4.3, 4.6), 52, 0), (LENGTH, A0, B0, 52, -5)], J, punch=0, mix=.3, redam=1.),
]

cues = ()
try:
    from bunyi import cues  # noqa: F401,E402
except ImportError:
    pass

# bobot senja, malam, gudang; sisanya siang
MOOD = ([(-1., 6.6, .01), (20.72, 28.45, .01), (53.35, 66., .01)], [(47.4, 53.35, .01)], [(28.45, 42.05, .01)])
scene = Scene(length=LENGTH, shots=shots, world=G.world, animate=animate, cast=CAST, cues=cues, audio_start=0, music=0.,
              mark='PZClip', ink=2.4, shader=G.shader([[(bingkai(a), bingkai(b), .002) for a, b, _ in v] for v in MOOD]),
              accents=('peti,', 'buaya!', 'merem.', 'tiga', 'emas,', 'ayam.', 'satu.', 'senyum,', 'ayam!', 'ganti', 'dua.', 'ganti...', 'tetap?', 'ribut.', 'puluh,', 'salah.', 'seratus.',
                       'tahu', 'delapan', 'petimu,', 'sengaja', 'sepertiga.', 'pertiga.', 'surat.', 'seribu', 'doktor!', 'ganti.', 'yakin.', 'peluang.', 'janji.', 'kamu'))
