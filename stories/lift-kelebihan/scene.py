"""Lift Kelebihan Satu Orang: sembilan orang, kapasitas delapan."""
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

SUNS['lsiang'] = ((-.22, .62, .75), 0., 0.)
SUNS['lsenja'] = ((-.4, .4, .82), 0., 0.)
SUNS['lmalam'] = ((.2, .8, .56), 0., 0.)

import lobi as G  # noqa: E402
from lobi import SC  # noqa: E402
from gerak import CAST, LENGTH, animate  # noqa: E402

HENTAK = [3.62, 4.2, 8.5, 26.62, 35.44, 36.05, 58.33]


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


def shot(name, start, keys, light, center=None, scale=16, punch=.8, mix=.6, **kw):
    """keys = (t, mata, sasaran, fov, miring). Jalur mulus, melambat di ujung, dihentak saat kejadian."""
    T = np.array([k[0] for k in keys], float)
    D = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys], float)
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
    kw.setdefault('rim', 2.0)
    kw.setdefault('sd', .12)
    kw.setdefault('caption_y', .8)
    return Shot(name, start, out, light=light, shadow=(center, scale), face=1., **kw)


def diam(name, start, end, eye, aim, fov, light, bank=0., **kw):
    """Kamera berhenti total untuk lelucon datar."""
    return shot(name, start, [(start, eye, aim, fov, bank), (end, eye, aim, fov, bank)], light, **kw)


S, J, M = 'lsiang', 'lsenja', 'lmalam'
A0, B0 = (.35, 3.45, 7.5), (.08, 2.65, -1.6)                       # bingkai pertama = bingkai terakhir
A1, B1 = (-.15, 3.7, 8.7), (.05, 2.35, -1.4)
shots = [
    shot('hook', 0, [(0, A0, B0, 48, -3), (2.75, A1, B1, 49, 3)], S),
    shot('ogah', 2.75, [(2.75, (2.6, 1.0, 13.6), (0, 3.2, 0), 50, 3), (4.95, (1.9, 1.3, 12.6), (0, 3.1, 0), 50, -1)], S, scale=20, sd=.2, punch=.4, caption_y=.86),
    shot('delapan', 4.95, [(4.95, (-.5, 5.0, 8.6), (0, 5.0, 0), 50, 0), (5.6, (-.3, 4.3, 9.6), (.05, 3.1, -1.2), 50, 0), (6.6, (.1, 3.9, 9.8), (.05, 2.85, -1.2), 50, 1)], S, punch=0),
    shot('masuk', 6.6, [(6.6, (2.6, .9, 9.4), (.4, 1.9, 2.4), 52, -5), (7.8, (2.3, 1.0, 7.6), (.2, 2.1, -.2), 52, -3), (9.5, (1.9, 1.3, 7.4), (0, 2.4, -.8), 52, 2)], S),
    diam('nengok', 9.5, 11.15, (1.3, 3.9, 8.6), (0, 2.6, -.8), 48, S),
    shot('hamil', 11.15, [(11.15, (1.3, 3.5, 8.6), (0, 2.5, -.6), 48, 0), (12.6, (1.1, 2.9, 7.6), (.05, 2.3, -.1), 47, 0), (13.9, (1.0, 2.9, 7.3), (.05, 2.35, -.1), 47, 2)], S),
    shot('siapa', 13.9, [(13.9, (.1, 9.3, -.9), (0, 1.6, -1.85), 55, -9), (15.0, (-.1, 8.9, -.9), (0, 1.6, -1.85), 55, 8)], S, punch=0),
    shot('bos', 15.0, [(15.0, (-.6, 2.7, 7.6), (0, 2.9, -.6), 48, -2), (17.3, (.4, 3.0, 6.6), (0, 3.05, -.6), 48, 2)], S, punch=0),
    shot('duluan', 17.3, [(17.3, (-1.5, 2.7, -3.3), (.35, 2.6, 6.0), 56, 4), (18.35, (-1.7, 2.9, -3.4), (.2, 2.75, 2.0), 56, -2)], S, center=(0, 0, 4), scale=18, punch=0),
    shot('arloji', 18.35, [(18.35, (-1.7, 2.6, 7.6), (0, 2.7, -.9), 48, 2), (19.45, (-1.2, 2.9, 6.9), (0, 2.75, -.9), 48, 0)], S, punch=0),
    shot('galon', 19.45, [(19.45, (.9, 2.4, 7.2), (0, 3.1, -.6), 50, 4), (21.6, (-.6, 2.9, 7.0), (0, 3.1, -.6), 50, -3)], S, punch=0),
    diam('kerja', 21.6, 23.15, (-.2, 3.0, 7.4), (0, 2.95, -.6), 48, S),
    shot('magang', 23.15, [(23.15, (.5, 3.0, 7.4), (0, 2.8, -.6), 48, -2), (24.98, (-.2, 2.9, 6.6), (0, 2.8, -.5), 48, 1)], S, punch=0),
    shot('pecat', 24.98, [(24.98, (-1.3, 2.4, 6.6), (.1, 2.7, -.9), 50, -3), (26.4, (-.8, 2.3, 5.9), (.1, 2.75, -.9), 50, -5), (27.55, (-.7, 2.3, 5.8), (.1, 2.75, -.9), 50, -4)], S),
    shot('cowok', 27.55, [(27.55, (-.9, 2.6, 7.2), (0, 2.85, -.5), 48, 3), (29.5, (.3, 2.9, 7.0), (0, 2.9, -.5), 48, 0)], S, punch=0),
    diam('satu', 29.5, 31.1, (0., 2.95, 7.4), (0, 2.85, -.6), 48, S),
    shot('sains1', 31.1, [(31.1, SC + V(1.0, 3.4, 9.0), SC + V(0, 2.0, -1.2), 50, 4), (32.3, SC + V(.3, 3.6, 10.6), SC + V(0, 1.9, -1.2), 50, 0),
                          (33.8, SC + V(-.3, 3.4, 10.8), SC + V(0, 1.6, -1.2), 50, 0)], M, scale=16, punch=0, caption_y=.84),
    shot('sains2', 33.8, [(33.8, SC + V(-1.6, 1.0, 13.4), SC + V(0, -2.2, -.8), 56, -2), (35.1, SC + V(-1.0, .2, 13.8), SC + V(0, -2.25, -.8), 56, 0),
                          (36.0, SC + V(-.4, 0, 13.9), SC + V(0, -2.25, -.8), 56, 0)], M, scale=18, caption_y=.89),
    shot('sains3', 36.0, [(36.0, SC + V(1.9, -1.9, 5.4), SC + V(0, -3.0, -.3), 48, 5), (37.12, SC + V(1.2, -1.9, 6.0), SC + V(0, -3.05, -.3), 48, 1)], M, scale=14, caption_y=.87),
    shot('sains4', 37.12, [(37.12, SC + V(-1.6, .4, 11.4), SC + V(0, 2.1, -1.0), 52, -3), (38.85, SC + V(-.3, 2.6, 11.2), SC + V(0, 2.4, -1.2), 52, 2)], M, scale=18, punch=0, caption_y=.86),
    shot('ngalah', 38.85, [(38.85, (-.9, 3.9, 9.4), (0, 2.3, -1.3), 49, -3), (40.88, (.3, 3.7, 8.6), (0, 2.3, -1.3), 49, 1)], S, punch=0),
    diam('sepuluh', 40.88, 42.1, (0, 3.75, 8.7), (.05, 2.3, -1.3), 49, J),
    diam('menit', 42.1, 43.33, (0, 3.75, 8.7), (.05, 2.3, -1.3), 49, J),
    shot('bospergi', 43.33, [(43.33, (.9, 3.0, 7.4), (0, 2.75, -.6), 48, 2), (44.3, (1.3, 3.0, 8.2), (0, 2.4, -.2), 48, 0), (45.26, (1.7, 3.1, 11.2), (-.2, 2.2, 2.2), 49, -2)], J, punch=0),
    shot('galonpergi', 45.26, [(45.26, (-.2, 2.9, 8.2), (.05, 2.45, -.2), 50, -2), (46.6, (-.5, 3.0, 9.4), (.1, 2.3, .4), 50, 0), (47.72, (-.7, 3.2, 12.2), (.3, 2.3, 2.4), 50, 2)], J, punch=0),
    shot('semua', 47.72, [(47.72, (3.6, 4.6, 12.8), (0, 2.2, .8), 52, 4), (50.2, (1.2, 6.4, 17.0), (0, 1.9, 3.6), 50, -2)], J, scale=20, punch=0, caption_y=.86),
    shot('tutup', 50.2, [(50.2, (-.3, 5.8, 15.6), (0, 2.7, 1.0), 50, 0), (51.25, (.1, 5.6, 14.0), (0, 3.2, .8), 50, 0)], M, scale=20, punch=0, caption_y=.86),
    shot('kosong', 51.25, [(51.25, SC + V(1.4, 1.6, 13.5), SC + V(0, 2.6, -1.4), 50, 3), (52.3, SC + V(.6, 5.0, 12.0), SC + V(0, 4.9, -1.4), 50, 0),
                           (53.1, SC + V(0, 7.0, 10.4), SC + V(0, 7.4, -1.6), 48, 0)], M, scale=18, punch=0),
    shot('tanya', 53.1, [(53.1, (.5, 3.3, .95), (0, 2.8, 9.8), 53, 2), (54.4, (0, 3.6, .95), (0, 2.75, 9.8), 54, 0), (56.05, (0, 3.6, 1.05), (0, 2.75, 9.8), 53, 0)], M, center=(0, 0, 9), scale=18, punch=0, caption_y=.87),
    shot('balik', 56.05, [(56.05, (1.6, 7.6, 15.6), (0, 2.4, 2.6), 50, 4), (57.3, (1.0, 5.6, 11.6), (0, 2.6, 0), 49, 0), (58.3, (.55, 3.6, 8.4), (.05, 2.7, -1.5), 48, -2), (LENGTH, A0, B0, 48, -3)],
         S, punch=1., mix=.3),
]

cues = ()
try:
    from bunyi import cues  # noqa: F401,E402
except ImportError:
    pass

# bobot senja, malam, sains; sisanya siang
MOOD = ([(41.95, 50.2, .25)], [(50.2, 56.05, .01)], [(31.1, 38.85, .01)])
ALARM = [(-1., 4.95), (8.48, 9.5), (36.05, 38.85), (58.3, 61.)]
scene = Scene(length=LENGTH, shots=shots, world=G.world, animate=animate, cast=CAST, cues=cues, audio_start=0, music=0.,
              mark='PZClip', ink=2.4, shader=G.shader(MOOD, ALARM),
              accents=('sembilan', 'ogah', 'delapan.', 'kesembilan', 'nengok', 'hamil.', 'siapa?', 'bos,', 'gede.', 'duluan.', 'galon,', 'dua',
                       'kerjaannya.', 'magang,', 'dipecat.', 'cowok', 'satu', 'orang.', 'berat.', 'batas,', 'sensornya', 'ngalah.', 'menit.', 'keluar.', 'kosong.', 'kamu', 'keluar?'))
