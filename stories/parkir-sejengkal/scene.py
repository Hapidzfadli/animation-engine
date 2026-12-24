"""Parkir Sejengkal: mobil empat meter, celah empat meter lebih sejengkal."""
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

SUNS['gsiang'] = ((-.1, .74, .66), 0., 0.)
SUNS['gsore'] = ((-.2, .6, .78), 0., 0.)
SUNS['gsenja'] = ((-.3, .5, .81), 0., 0.)
SUNS['gmalam'] = ((-.45, .75, -.48), 0., 0.)
SUNS['gpagi'] = ((-.16, .6, .78), 0., 0.)

import gang as G  # noqa: E402
from gerak import CAST, animate, HOOK, AKSI, TB, DORONG  # noqa: E402

LENGTH = 66.0
HENTAK = sorted([b for _, b, *_ in HOOK + AKSI] + [18.34, 20.03, 23.95, DORONG + .1, 39.35])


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


def shot(name, start, keys, light, center=None, scale=22, punch=.8, mix=.6, **kw):
    """keys = (t, mata, sasaran, fov, miring). Jalur mulus, melambat di kedua ujung, dihentak saat mobil mendarat."""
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
    kw.setdefault('caption_y', .79)
    return Shot(name, start, out, light=light, shadow=(center, scale), face=1., **kw)


S, O, J, M, P = 'gsiang', 'gsore', 'gsenja', 'gmalam', 'gpagi'
shots = [
    # Frame 0: mobil sudah di udara, wajah Bagas utuh; mundur sampai satu gang terlihat
    shot('hook', 0, [(0, (-2.7, 2.3, 9.8), (-.95, 2.35, .6), 48, -7), (1.2, (-2.3, 2.7, 11.4), (-.75, 2.4, .2), 49, -3),
                     (3.0, (-1.9, 3.6, 13.6), (-.1, 2.2, 0), 49, 3)], S, scale=24),
    shot('celah', 3.0, [(3.0, (-2.4, 8.6, 11.4), (-.2, .6, 0), 48, 4), (4.7, (-2.2, 8.0, 10.6), (.2, .6, .1), 47, 1),
                        (5.8, (-.6, 7.4, 10.6), (2.0, .8, .2), 46, -2), (7.9, (-.3, 5.2, 9.6), (2.05, 2.25, .4), 46, -3)], S, scale=26, punch=0),
    shot('kosong', 7.9, [(7.9, (-1.2, 5.2, 11.5), (1.2, 2.2, -1), 50, 0), (10.05, (-1.6, 9.4, 17.0), (1.0, 1.4, -8.), 50, 3)], S, scale=30, punch=0),
    shot('nonton', 10.05, [(10.05, (-1.0, 1.7, 13.0), (-2.55, 2.1, 3.0), 50, 5), (11.6, (-1.6, 2.1, 13.7), (-2.3, 2.3, 4.0), 50, 0),
                           (13.05, (-2.2, 2.5, 14.4), (-2.45, 2.45, 5.6), 48, -2)], S, scale=24, punch=0),
    shot('nggak', 13.05, [(13.05, (-2.5, 2.7, 12.8), (-3.45, 2.5, 5.8), 45, 3), (15.0, (-2.9, 2.8, 12.2), (-3.75, 2.5, 5.8), 43, -1)], S, scale=20, punch=0),
    shot('taruhan', 15.0, [(15.0, (-3.0, 1.9, 14.2), (-1.85, 2.0, 6.0), 50, -4), (17.4, (-1.3, 2.5, 14.9), (-2.0, 2.0, 6.0), 49, 3)], O, scale=20, punch=0, caption_y=.88),
    shot('mundur', 17.4, [(17.4, (-3.7, 2.0, -7.6), (-.6, 1.7, .6), 50, 5), (18.2, (-3.5, 2.2, -8.0), (.2, 1.6, -.6), 47, 0),
                          (19.1, (-3.2, 2.4, -7.8), (.2, 1.7, -.4), 44, -3)], O),
    shot('maju', 19.1, [(19.1, (.9, 2.0, 10.0), (.1, 1.8, .8), 50, -5), (20.05, (.85, 2.3, 9.4), (.3, 1.8, 1.4), 49, 0),
                        (20.8, (.8, 2.6, 9.7), (.25, 1.9, 1.2), 49, 2)], O),
    shot('magrib', 20.8, [(20.8, (-1.3, 8.0, 13.2), (-.7, 1.7, 1.2), 52, -2), (23.8, (-1.7, 4.6, 13.3), (-1.4, 2.1, 3.0), 50, 2)], J, scale=28, punch=0),
    shot('senti', 23.8, [(23.8, (-2.7, 2.4, 13.0), (-3.45, 2.3, 6.0), 44, 0), (25.0, (-2.9, 2.45, 12.2), (-3.55, 2.35, 6.0), 42, 2)], J, scale=20, punch=.5),
    shot('antre', 25.0, [(25.0, (-1.0, 3.3, 11.2), (-1.0, 2.6, 3.0), 50, 4), (26.0, (-.4, 5.3, 6.0), (-1.7, 2.0, -4.0), 52, 0),
                         (27.1, (.4, 5.3, .8), (-1.5, 1.9, -8.0), 54, -2), (28.4, (.3, 5.1, -4.4), (-1.7, 2.3, -12.6), 52, 1),
                         (29.2, (-.7, 4.7, -7.8), (-1.9, 2.4, -13.), 52, 2), (30.32, (-.9, 4.2, -8.2), (-1.9, 2.4, -13.), 48, 3)], M, scale=30, punch=0, caption_y=.87),
    shot('kasur', 30.32, [(30.32, (.5, 2.4, 20.4), (-1.7, 2.3, 11.), 48, -3), (32.35, (.4, 2.7, 19.6), (-1.7, 2.3, 10.4), 47, 0),
                          (33.2, (.25, 2.8, 15.6), (-1.0, 2.4, 8.), 45, 1), (34.0, (-.25, 2.85, 13.2), (-.4, 2.7, 7.4), 42, 1),
                          (34.75, (-.35, 2.85, 12.7), (-.4, 2.75, 7.4), 41, 0)], M, scale=24, punch=0),
    shot('pegang', 34.75, [(34.75, (-2.6, 3.8, 14.6), (-1.6, 2.0, 1.5), 50, 6), (36.2, (-2.2, 2.6, 12.0), (-1.1, 2.0, .6), 48, 0),
                           (37.5, (-2.3, 1.7, 10.2), (-1.2, 1.9, .8), 46, -2), (38.25, (-2.2, 1.9, 10.8), (-1.1, 2.1, .8), 50, 3)], M, scale=24),
    # Masuk ke ban raksasa di gang yang sama
    shot('ban1', 38.25, [(38.25, TB + V(.9, 2.1, 5.0), TB + V(0, 2.0, 0), 42, 8), (39.5, TB + V(.5, 2.8, 9.4), TB + V(-.4, 3.0, 0), 48, 2),
                         (42.6, TB + V(-1.0, 3.0, 9.8), TB + V(-.7, 2.8, 0), 48, -2)], M, scale=20, punch=.7, caption_y=.87),
    shot('ban2', 42.6, [(42.6, TB + V(-1.0, 2.2, 10.2), TB + V(-.6, 3.2, 0), 50, -3), (44.6, TB + V(.9, 2.5, 10.4), TB + V(-.5, 3.5, 0), 51, 1),
                        (46.6, TB + V(1.7, 3.0, 9.8), TB + V(-.4, 3.3, 0), 49, 3), (48.62, TB + V(1.4, 2.7, 10.2), TB + V(.1, 2.8, 0), 49, -2)], M, scale=20, caption_y=.87),
    shot('mantul1', 48.62, [(48.62, (-3.2, 1.2, 9.6), (-.8, 2.0, .6), 50, -7), (50.15, (-1.9, 1.5, 11.2), (-.4, 2.1, .4), 48, 3)], M, scale=24),
    shot('mantul2', 50.15, [(50.15, (2.6, 5.6, 6.6), (-.35, 1.9, .1), 54, 7), (51.6, (3.0, 6.4, 6.4), (.1, 1.7, .1), 54, -3)], M, scale=24),
    shot('masuk', 51.6, [(51.6, (-3.0, 5.6, 11.8), (.7, 1.4, .4), 48, 5), (52.7, (-1.9, 6.8, 11.2), (1.3, 1.2, .2), 46, 0), (53.6, (-1.5, 5.8, 12.0), (1.2, 1.6, .5), 48, -2)], M, scale=24),
    # Sorak, lalu kamera naik ke langit; malam berganti pagi di langit
    shot('sorak', 53.6, [(53.6, (-2.4, 2.4, 13.6), (-1.5, 2.6, 2.6), 50, 4), (55.4, (-1.6, 2.7, 13.6), (-1.7, 2.4, 3.0), 49, -2), (56.1, (-1.6, 2.8, 13.6), (-1.6, 2.5, 3.0), 49, -1),
                         (56.68, (-1.6, 5.2, 13.4), (-1.6, 11.4, 3.0), 50, 0)], M, scale=24, punch=0, mix=.3, caption_y=.88),
    shot('pagi', 56.68, [(56.68, (-1.6, 5.2, 13.4), (-1.6, 11.4, 3.0), 50, 0), (57.7, (-1.8, 3.7, 12.4), (-1.0, 2.8, .4), 48, 0),
                         (59.2, (-1.9, 2.9, 11.2), (.4, 2.0, .8), 46, 2)], P, scale=24, punch=0, mix=.3),
    shot('depan', 59.2, [(59.2, (-2.5, 2.8, 8.6), (.4, 2.2, 1.6), 46, 2), (60.45, (-2.2, 2.9, 8.4), (.7, 2.1, 1.9), 45, -1)], P, punch=0),
    shot('belakang', 60.45, [(60.45, (-3.6, 2.7, -6.2), (.3, 2.2, .3), 47, -3), (61.6, (-3.4, 2.8, -6.6), (.4, 2.15, .1), 47, 1)], P, punch=0),
    shot('sepi', 61.6, [(61.6, (-1.6, 2.7, 8.6), (.1, 2.3, 1.2), 46, 0), (63.6, (-1.6, 3.2, 11.6), (.4, 2.2, .8), 47, 0),
                        (LENGTH, (-1.5, 4.4, 18.6), (.2, 2.6, 0), 48, 2)], P, scale=30, punch=0, mix=.4),
]

cues = ()
try:
    from bunyi import cues  # noqa: F401,E402
except ImportError:
    pass

scene = Scene(length=LENGTH, shots=shots, world=G.world, animate=animate, cast=CAST, cues=cues, audio_start=0, music=0.,
              mark='PZClip', ink=2.4, shader=G.shader((20.4, 25.0, 56.68), (1.5, .04, .3)),
              accents=('parkir', 'nyetir', 'empat', 'sejengkal.', 'kosong', 'masuk,', 'taruhan', 'mentok.', 'dua', 'bakso,', 'motor,',
                       'kondangan', 'loncat-loncat', 'senyum.', 'ditindih', 'berkurang', 'geser.', 'sorak,', 'kopi.', 'depan.',
                       'belakang.', 'duluan.'))
