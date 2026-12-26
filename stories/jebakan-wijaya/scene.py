"""Jebakan Raden Wijaya: 1293, pasukan Mongol datang tanpa senjata."""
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

for _n, _d in dict(whutan=(-.45, .6, .5), wfajar=(-.5, .5, -.6), wbadai=(-.4, .7, .55), wistana=(.25, .55, .8), wsiang=(-.45, .75, .5), wperang=(-.6, .4, .6), wmalam=(.35, .75, .55), wsenja=(-.6, .42, .55), wgerbang=(.55, .5, -.65)).items():
    SUNS[_n] = (_d, 0., 0.)

import dunia as G  # noqa: E402
from dunia import H, L, I, B, K, D, ZT  # noqa: E402
from drama import bingkai  # noqa: E402
from gerak import CAST, LENGTH, animate, muka_hook  # noqa: E402

HENTAK = [5.55, 15.68, 23.24, 31.66, 34.5, 34.95, 37.0, 40.98, 41.1, 41.24, 45.3, 54.36]


def _punch(t):
    g = b = 0.
    for i, a in enumerate(HENTAK):
        d = t - a - .03
        if -.2 < d < .35:
            w = np.exp(-(d / .075) ** 2)
            g += w
            b += w * (1 if i % 2 else -1)
    return g, b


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

def hk(q):
    """Kamera hook mundur di depan barisan, menyambung mulus dari akhir ke awal video."""
    return (q, (.55 * np.sin(q * 1.1), 2.5, muka_hook(q) + 7.4), (0, 2.75, muka_hook(q)), 50, 3.5 * np.sin(q * 1.6))


def hl(q):
    a = hk(q)
    return (q + LENGTH, *a[1:])


shots = [
    shot('hook', 0, [hk(q) for q in (0, .7, 1.4, 2.1, 2.8, 3.4)], 'whutan', center=(0, 0, 4), redam=1., mix=0., caption_y=.8),
    shot('putri', 3.4, [(3.4, (-1.6, 3.2, 9.8), (0, 2.5, 16.8), 50, -4), (5.1, (.4, 2.7, 10.8), (0, 2.5, 16.8), 50, 2)], 'wgerbang', center=(0, 0, 17)),
    shot('putri2', 5.1, [(5.1, (3.2, 2.7, 11.2), (0, 2.4, 17), 50, 4), (5.75, (6.6, 3.2, 17.6), (-.1, 2.2, 17.2), 52, 0), (6.5, (5.0, 3.4, 21.6), (-.1, 2.0, 17.1), 54, -4)], 'wgerbang', center=(0, 0, 17), punch=.5),
    shot('mundur', 6.5, [(6.5, (0, 3.2, 17), (0, 2.6, 6), 56, 0), (7.0, (0, 7.5, 12), (0, 2.0, -4), 60, -6), (7.55, (0, 17.5, 6), (0, 3, -16), 64, 8)], 'whutan', center=(0, 0, 0), scale=26, punch=0, redam=1.),
    shot('tahun', 7.55, [(7.55, L + V(9.5, 3.4, 23), L + V(.5, 6.2, 1), 54, 9), (9.0, L + V(4.5, 5.2, 21), L + V(.5, 6.4, 1.5), 52, -4), (10.15, L + V(2.6, 5.4, 18.5), L + V(.6, 6.6, 2.5), 52, 3)], 'wbadai', center=tuple(L), scale=26, punch=0, sd=0.16),
    shot('khan', 10.15, [(10.15, L + V(-3, 4.4, 27), L + V(0, 20, -78), 56, -5), (11.3, L + V(1, 6.6, 20), L + V(0, 25, -78), 54, 3)], 'wbadai', center=tuple(L), scale=40, punch=0, caption_y=.84),
    shot('armada', 11.3, [(11.3, L + V(-12, 17, 34), L + V(0, 2, -24), 58, -10), (12.4, L + V(2, 14.5, 12), L + V(2, 4, -44), 60, 6), (13.42, L + V(9, 20, -10), L + V(3, 5, -72), 62, 10)], 'wbadai', center=tuple(L + V(0, 0, -20)), scale=50, punch=0),
    shot('hukum', 13.42, [(13.42, L + V(3.0, 7.6, 14.2), L + V(.1, 5.0, 5), 50, 5), (15.4, L + V(-1.2, 7.2, 13.2), L + V(0, 5.0, 5), 48, -3)], 'wbadai', center=tuple(L + V(0, 0, 4)), punch=0),
    shot('pintu', 15.4, [(15.4, I + V(1.4, 1.7, -1.2), I + V(0, 3.4, 12), 58, 4), (16.6, I + V(-1.0, 2.1, -2.4), I + V(0, 2.7, 6), 56, -4), (17.4, I + V(-.4, 2.5, -2.9), I + V(0, 2.5, 5), 54, 0)], 'wistana', center=tuple(I + V(0, 0, 5)), punch=1.2),
    diam('takhta', 17.4, 19.3, I + V(0, 3.4, 4.6), I + V(0, 3.0, -8), 50, 'wistana', center=tuple(I + V(0, 0, -4)), caption_y=.84),
    shot('berontak', 19.3, [(19.3, I + V(-2.2, 1.0, .4), I + V(0, 3.2, -6.7), 54, -8), (21.15, I + V(1.3, 1.6, -.4), I + V(0, 3.5, -6.7), 52, 6)], 'wistana', center=tuple(I + V(0, 0, -5)), punch=0),
    shot('bukit', 21.15, [(21.15, B + V(-5.6, 1.9, 9.2), B + V(0, 2.5, 0), 54, -7), (22.8, B + V(-1.4, 1.5, 8.2), B + V(0, 2.7, 0), 50, -2), (24.3, B + V(1.0, 1.4, 7.2), B + V(0, 2.95, 0), 48, 3)], 'wbadai', center=tuple(B), sd=0.2),
    shot('sedikit', 24.3, [(24.3, B + V(2.4, 3.2, 7.4), B + V(.2, 2.3, -.5), 54, 4), (25.72, B + V(-1.6, 3.7, 9.0), B + V(0, 2.0, -1.0), 54, -3)], 'wbadai', center=tuple(B), punch=0),
    shot('gila', 25.72, [(25.72, B + V(1.8, 6.0, 7.4), B + V(0, 1.6, 1.8), 52, 6), (27.4, B + V(-.6, 4.8, 8.0), B + V(0, 1.95, 1.2), 50, -2)], 'wbadai', center=tuple(B), punch=0, caption_y=.84),
    shot('nyerah', 27.4, [(27.4, K + V(3.6, 2.0, 9.6), K + V(-.2, 2.0, .8), 54, 4), (29.5, K + V(.6, 2.4, 10.2), K + V(-.3, 2.1, .6), 52, -2)], 'wsiang', center=tuple(K), punch=0),
    shot('bantu', 29.5, [(29.5, K + V(-1.8, 2.5, 9.6), K + V(.1, 2.6, 2.4), 50, -3), (30.3, K + V(.7, 2.6, 8.8), K + V(.2, 2.75, 3.0), 46, 2), (31.15, K + V(.7, 2.6, 8.8), K + V(.2, 2.75, 3.0), 46, 2)], 'wsiang', center=tuple(K + V(0, 0, 2)), punch=0),
    shot('setuju', 31.15, [(31.15, K + V(-2.2, .9, 8.2), K + V(0, 2.8, .5), 54, -8), (32.38, K + V(1.2, 1.5, 9.4), K + V(0, 3.1, 0), 54, 5)], 'wsiang', center=tuple(K)),
    shot('serbu', 32.38, [(32.38, D + V(-3.6, 1.7, 5.6), D + V(0, 2.5, 15.5), 56, -6), (33.3, D + V(-1.0, 1.5, -5.2), D + V(.2, 2.5, 4), 56, 4), (34.3, D + V(2.6, 1.8, -16.6), D + V(0, 2.5, -8), 56, -5)], 'wperang', center=tuple(D + V(0, 0, 2)), scale=26, punch=0, redam=1.),
    shot('tembok', 34.3, [(34.3, D + V(-2.4, 5.4, 2.4), D + V(0, 4.4, ZT), 56, 6), (35.0, D + V(.6, 6.4, 1.4), D + V(0, 4.4, ZT), 58, -5), (35.75, D + V(2.2, 6.6, -4.6), D + V(0, 3.2, ZT - 1), 58, 6)], 'wperang', center=tuple(D + V(0, 0, -9)), scale=26, punch=2.2),
    shot('jam', 35.75, [(35.75, D + V(-.5, 2.8, 11.2), D + V(0, 3.4, 0), 52, -3), (36.85, D + V(.5, 3.0, 11.8), D + V(0, 3.5, 0), 52, 3)], 'wperang', center=tuple(D), punch=0),
    shot('menang', 36.85, [(36.85, D + V(-3.6, 9.6, ZT + 9.4), D + V(.2, 13.2, ZT), 56, -8), (38.66, D + V(3.0, 13.4, ZT + 11.4), D + V(.2, 13.0, ZT), 58, 6)], 'wperang', center=tuple(D + V(0, 10, ZT)), punch=.7),
    shot('nagih', 38.6, [(38.6, K + V(-3.4, 2.0, 8.6), K + V(-.2, 2.2, .8), 54, -5), (40.0, K + V(-.6, 2.1, 9.6), K + V(.1, 2.1, .9), 54, 0), (40.82, K + V(.3, 2.3, 9.2), K + V(.1, 2.2, .9), 52, 2)], 'wsenja', center=tuple(K), punch=0),
    shot('upeti', 40.82, [(40.82, K + V(-4.8, 2.7, 7.8), K + V(-3.4, 1.7, -.4), 54, -4), (41.6, K + V(-2.8, 2.5, 7.6), K + V(-2.6, 1.7, 0), 54, 0), (42.05, K + V(2.6, 2.6, 7.8), K + V(3.1, 2.1, .3), 52, 4), (42.62, K + V(3.2, 2.5, 7.0), K + V(3.3, 2.2, .4), 50, 0)], 'wsenja', center=tuple(K), punch=.7, redam=1., sd=0.13),
    shot('kamu', 42.62, [(42.62, (-1.6, 2.2, 11.4), (0, 2.6, 4.2), 50, -4), (43.95, (.5, 2.5, 10.4), (.05, 2.65, 4.2), 48, 2)], 'wmalam', center=(0, 0, 3), punch=0),
    shot('pilih', 43.95, [(43.95, (-2.0, 3.0, 11.2), (-.6, 3.3, -1.5), 56, -5), (45.2, (-.4, 3.2, 10.4), (-.2, 3.4, -1.5), 56, 2), (46.0, (.4, 3.4, 10.6), (0, 3.4, -1.5), 56, 0)], 'wmalam', center=(0, 0, 0), punch=.8, caption_y=.84),
    diam('tunggu', 46.0, 47.25, (0, 3.4, 11.0), (0, 3.4, -1.5), 56, 'wmalam', center=(0, 0, 0), caption_y=.84),
    shot('senyum', 47.25, [(47.25, K + V(-1.2, 2.7, 8.4), K + V(0, 2.75, 2.8), 46, -3), (48.9, K + V(.4, 2.8, 7.6), K + V(.05, 2.85, 2.8), 44, 2)], 'wsenja', center=tuple(K + V(0, 0, 1)), punch=0),
    shot('senjata', 48.9, [(48.9, K + V(-4.4, 3.8, 8.2), K + V(0, 1.5, 1.2), 54, -7), (50.1, K + V(.8, 2.8, 9.4), K + V(0, 1.9, .4), 52, 0), (51.15, K + V(2.4, 2.4, 8.4), K + V(0, 2.1, -.2), 50, 3)], 'wsenja', center=tuple(K + V(0, 0, 1)), punch=0),
    shot('sampai', 51.15, [(51.15, (-5.4, 4.5, 18.4), (-.4, 2.2, 6), 54, -5), (53.1, (-4.6, 4.1, 19.2), (-.3, 2.2, 8.4), 52, 2)], 'whutan', center=(0, 0, 6), punch=0, sd=0.15),
    diam('hening', 53.1, 54.3, (0, 2.6, 15.6), (0, 2.85, 8), 50, 'whutan', center=(0, 0, 6), caption_y=.74),
    shot('serang', 54.3, [(54.3, (-1.2, 2.2, 15.4), (0, 3.2, 7), 56, -9), (54.9, (.4, 3.8, 18.6), (0, 3.2, 5), 60, 7), (55.6, (2.0, 5.6, 19.6), (0, 2.4, 3), 60, -6)], 'whutan', center=(0, 0, 5), scale=22, punch=2.),
    shot('kejar', 55.6, [(55.6, K + V(-2.4, 2.4, -9.4), K + V(0, 2.4, 0), 56, 7), (56.72, K + V(1.4, 3.1, -16.6), K + V(.2, 2.2, -6.5), 56, -6)], 'wsenja', center=tuple(K + V(0, 0, 0)), scale=22, punch=0, redam=1.),
    shot('kalah', 56.72, [(56.72, L + V(3.4, 5.2, 21.5), L + V(0, 4.9, 2), 54, 7), (58.72, L + V(-1.6, 6.6, 19.0), L + V(0, 5.4, -2), 52, -4)], 'wsenja', center=tuple(L + V(0, 0, 0)), scale=26, punch=0, caption_y=.86),
    shot('lahir', 58.72, [(58.72, (0, 2.0, -6), (0, 4, 14), 58, -5), (60.2, (-1.2, 6.6, 4.5), (0, 9.5, 34), 60, 4)], 'wgerbang', center=(0, 0, 16), scale=30, punch=0),
    shot('majapahit', 60.2, [(60.2, (1.6, 1.9, 11.0), (0, 3.6, 19.4), 54, 6), (61.2, (-.6, 3.0, 9.6), (0, 5.0, 21.4), 56, 0), (62.05, (-2.0, 5.0, 6.0), (0, 6.8, 26), 58, -5)], 'wgerbang', center=(0, 0, 18), scale=22, punch=0),
    shot('tanya', 62.05, [(62.05, (1.8, 2.5, 9.6), (0, 2.9, 18.2), 50, 4), (63.1, (0, 2.75, 8.4), (0, 3.25, 18.4), 50, 0), (64.6, (0, 2.75, 8.4), (0, 3.25, 18.4), 50, 0)], 'wgerbang', center=(0, 0, 18), punch=0, caption_y=.84),
    shot('loop', 64.6, [hl(q) for q in (-1., -.7, -.4, -.15, 0)], 'whutan', center=(0, 0, 4), punch=0, redam=1., mix=0., caption_y=.8),
]

cues = ()
try:
    from bunyi import cues  # noqa: F401,E402
except ImportError:
    pass

# (sampai detik, nomor suasana)
SUASANA = [(6.5, 0), (7.55, 0), (15.4, 1), (21.15, 2), (27.4, 7), (32.38, 3), (38.6, 4), (42.62, 8), (47.25, 5), (51.15, 8), (55.6, 0), (56.72, 8), (58.72, 8), (64.6, 6), (99., 0)]
scene = Scene(length=LENGTH, shots=shots, world=G.world, animate=animate, cast=CAST, cues=cues, audio_start=0, music=0.,
              mark='PZClip', ink=2.4, shader=G.shader([(bingkai(a), b) for a, b in SUASANA]),
              accents=('senjata.', 'pedang!', '1293.', 'khan', 'jawa,', 'raja.', 'duluan.', 'pemberontak.', 'hidup.', 'wijaya.', 'gila.', 'nyerah.', 'dulu,', 'setuju!', 'jam.', 'janji.', 'putri.', 'kamu',
                       'tepati...', 'khianati?', 'senyum.', 'boleh.', 'sampai...', 'kalah.', 'majapahit.', 'cerdik...', 'licik?'))
