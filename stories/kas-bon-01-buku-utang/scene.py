"""Agen Kas Bon ep 1: Tahan mobil ini pakai apa? Lakban atau buku utang?"""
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

SUNS['siang'] = ((-.52, .62, .585), 0.0, 0.0)

import parkir  # noqa: E402
import aksi  # noqa: E402
from parkir import BUKU, BAKSO, WARUNG, LAB, DEREK, TIANG  # noqa: E402
from aksi import CAST, animate, car_o, kas_pos, tail, STRUK, AKHIR, GAS, COPOT, TABRAK, KREK, REM, LEDAK, flash_pos  # noqa: E402

LENGTH = 80.0
PUNCH = sorted([KREK, REM, COPOT, TABRAK, KREK + .65, 28.62, 29.32, 29.92, 61.0, 63.6, 65.6, 69.3, 72.16,
                *[a for a in LEDAK if a > 16]])


def _punch(t):
    g = b = 0.
    for i, a in enumerate(PUNCH):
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


def _ease(keys, mix=.7, punch=1.):
    T = np.array([k[0] for k in keys])
    D = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys])
    path = PchipInterpolator(T, D) if len(T) > 2 else (lambda x: D[0] + (D[1] - D[0]) * (x - T[0]) / (T[1] - T[0]))
    out = []
    for u in np.linspace(0, 1, max(25, int((T[-1] - T[0]) * 24))):
        w = u + mix * (u * u * (3 - 2 * u) - u)
        tt = T[0] + (T[-1] - T[0]) * u
        r = path(T[0] + (T[-1] - T[0]) * w)
        g, b = _punch(tt) if punch else (0., 0.)
        out.append((tt, tuple(r[:3]), tuple(r[3:6]), float(r[6]) - 3.5 * g * punch, float(r[7]) + 1.5 * b * punch))
    return out


def shot(name, start, keys, center=None, scale=24, punch=1., mix=.7, **kw):
    keys = [(k[0], tuple(map(float, k[1])), tuple(map(float, k[2])), *k[3:]) for k in keys]
    if center is None:
        center = tuple(np.mean([k[2] for k in keys], 0) * V(1, 0, 1))
    keys = _ease(keys, mix=mix, punch=punch)
    keys = [_beyond(keys[1], keys[0]), *keys, _beyond(keys[-2], keys[-1])]
    kw.setdefault('rim', 2.0)
    kw.setdefault('sd', .12)
    return Shot(name, start, keys, light='siang', shadow=(center, scale), **kw)


def ikut(who, t0, t1, eye, aim, fov, bank=(0., 0.), n=9):
    """Kamera menempel pada tokoh yang bergerak: selisih eye/aim berubah dari awal ke akhir."""
    out = []
    for u in np.linspace(0, 1, n):
        t = t0 + (t1 - t0) * u
        p = who(t)
        e = u * u * (3 - 2 * u)
        out.append((t, p + V(*eye[0]) * (1 - e) + V(*eye[1]) * e, p + V(*aim[0]) * (1 - e) + V(*aim[1]) * e,
                    fov[0] * (1 - e) + fov[1] * e, bank[0] * (1 - e) + bank[1] * e))
    return out


def kz(t):
    return V(0, 0, kas_pos(t)[2])


LOW = .8
shots = [
    # Frame 0: Kas terseret, wajah utuh, bagasi mobil di depan bawah, percikan api
    shot('hook', 0, ikut(kz, 0, 3.84, ((4.4, 3.3, 5.6), (5.6, 2.2, 4.4)), ((.45, 1.65, .7), (0, 1.6, .95)), (54, 60), (-7, 5)),
         scale=60, mix=0., punch=0, caption_y=LOW),
    shot('nama', 3.84, ikut(kz, 3.84, 9.18, ((-3.4, 1.7, 4.4), (-4.6, 2.3, 2.2)), ((.1, 1.7, 0), (.3, 1.7, -1.2)), (48, 56), (5, -5), n=50),
         scale=60, mix=0., punch=0, caption_y=LOW),
    shot('bos', 9.18, ikut(car_o, 9.18, 11.4, ((-.9, 3.5, 7.4), (-.2, 3.4, 6.6)), ((-.4, 2.4, -.4), (-.5, 2.5, -.3)), (46, 41), (-5, 3)),
         scale=40, mix=0., punch=0, caption_y=LOW),
    shot('palang', 11.4, [(11.4, (5.4, 2.2, 13.0), (-.4, 1.7, 2.8), 52, 6), (12.4, (4.9, 2.5, 12.2), (-.6, 1.8, 2.6), 48, 0),
                          (14.3, (3.4, 3.0, 11.2), (-.8, 1.9, 2.0), 44, -2)]),
    shot('receh', 14.3, [(14.3, (-2.4, 3.1, 7.4), (-1.6, 2.3, .1), 46, 0), (15.96, (-2.0, 2.9, 6.8), (-1.6, 2.3, .1), 41, 3)],
         caption_y=LOW),
    shot('kait', 15.96, [(15.96, (5.0, 2.9, .2), (.9, 1.6, -5.0), 50, -6), (17.45, (5.6, 2.6, -1.0), (.8, 1.5, -5.0), 46, 3)]),
    shot('guling', 17.45, [(17.45, (6.2, 1.6, -13.4), (1.2, 1.3, -6.0), 52, 6), (18.3, (4.6, 2.0, -17.6), (1.0, 1.4, -11.0), 52, -4),
                           (19.14, (3.4, 2.3, -18.6), (.7, 1.6, -12.2), 48, 0)]),
    shot('sejengkal', 19.14, [(19.14, (7.4, 2.4, -10.8), (.3, 1.7, -9.0), 46, 4), (20.6, (6.4, 2.3, -8.9), (.2, 2.0, -8.5), 42, 0),
                              (21.88, (5.8, 2.3, -8.2), (.2, 2.0, -8.5), 40, 0)], caption_y=LOW),
    # beku: orbit pelan, kartu A lalu B
    shot('beku', 21.88, [(21.88, (6.2, 1.6, -12.6), (0, 2.2, -8.5), 52, -7), (23.4, (8.2, 2.7, -10.2), (0, 2.75, -8.5), 48, -2),
                         (25.6, (8.6, 2.8, -8.0), (0, 3.0, -8.5), 51, 1), (28.4, (8.4, 2.7, -6.9), (0, 3.05, -8.5), 51, 2)], punch=0),
    shot('hitung', 28.4, [(28.4, (8.4, 2.7, -8.5), (0, 3.1, -8.5), 51, 0), (30.5, (7.7, 2.6, -8.5), (0, 3.2, -8.5), 51, 0)], punch=.7),
    shot('andai', 30.5, [(30.5, (7.4, 2.7, -7.2), (-.3, 2.6, -8.5), 48, 0), (31.4, (6.8, 2.7, -7.5), (-.3, 2.6, -8.5), 48, 0),
                         (31.95, (7.0, 3.6, -5.6), (-3.2, 2.7, -8.6), 50, 5)]),
    shot('bakso', 31.95, [(31.95, (1.6, 3.7, -5.6), (-5.4, 2.4, -8.1), 54, 4), (33.62, (1.0, 3.5, -6.2), (-5.4, 2.5, -8.1), 51, -2)],
         caption_y=LOW),
    shot('susun', 33.62, [(33.62, (6.4, 4.0, -5.2), (-.4, 2.0, -8.5), 48, 4), (35.6, (5.7, 3.8, -6.8), (-.4, 1.95, -8.5), 46, 0),
                          (37.8, (5.4, 3.6, -9.9), (-.4, 1.9, -8.5), 46, -3)], punch=0, caption_y=LOW),
    shot('tanpa', 37.8, [(37.8, (4.6, 3.6, -6.2), (-.2, 1.8, -8.5), 46, 0), (40.06, (5.6, 3.3, -8.2), (-.5, 2.0, -8.5), 46, 0)],
         punch=0, caption_y=LOW),
    shot('gas', 40.06, [(40.06, (4.4, 2.5, 12.4), (-.9, 2.2, 2.6), 54, -5), (41.3, (2.6, 2.7, 9.2), (-.7, 2.1, .8), 48, 0)], caption_y=LOW),
    shot('asap', 41.3, [(41.3, (6.2, 1.4, -4.4), (.4, 1.3, -2.6), 50, 6), (43.45, (6.2, 2.0, -8.8), (.2, 1.5, -4.0), 52, -4)]),
    shot('tahan', 43.45, [(43.45, (6.4, 2.9, -11.0), (-.4, 1.7, -8.0), 48, 5), (45.32, (5.6, 2.8, -6.8), (-.6, 1.8, -8.3), 47, -4)],
         caption_y=LOW),
    shot('sela1', 45.32, [(45.32, LAB + V(-.4, 5.2, 5.8), LAB + V(0, 4.9, 0), 54, 0), (46.4, LAB + V(.2, 5.2, 7.6), LAB + V(0, 4.9, 0), 56, 0),
                          (48.75, LAB + V(1.2, 5.2, 8.0), LAB + V(0, 4.7, 0), 56, 2)], punch=0, scale=20, caption_y=.86),
    shot('sela2', 48.75, [(48.75, LAB + V(-3.4, 4.6, 8.6), LAB + V(0, 4.3, 0), 54, -3), (51.45, LAB + V(-.6, 4.2, 7.6), LAB + V(0, 4.0, 0), 50, 0)],
         punch=0, scale=20, caption_y=.86),
    shot('uji', 51.45, [(51.45, DEREK + V(5.4, 2.2, 15.0), DEREK + V(0, 4.0, 0), 58, 4), (53.2, DEREK + V(1.8, 2.2, 17.5), DEREK + V(0, 6.4, 0), 60, 0),
                        (54.8, DEREK + V(-1.4, 2.2, 17.0), DEREK + V(0, 6.5, 0), 58, -2)], punch=0, scale=26, caption_y=.86),
    shot('nyerah', 54.8, [(54.8, (6.4, 3.2, -13.4), (-.9, 1.7, -7.3), 54, 4), (56.7, (5.9, 3.0, -13.8), (-.9, 1.6, -7.1), 53, -3),
                          (57.3, (6.3, 3.3, -14.4), (-.7, 1.7, -7.2), 57, -6)]),
    shot('nabrak', 57.3, [(57.3, (4.6, 2.6, 11.4), (-1.1, 2.1, 3.0), 50, 6), (58.05, (4.0, 2.8, 10.6), (-1.0, 2.5, 2.4), 48, -2)]),
    shot('tangkap', 58.05, [(58.05, (3.6, 1.1, -1.6), (-.5, 3.6, -7.0), 58, 6), (59.1, (3.0, 1.5, -1.8), (-.4, 3.9, -7.1), 54, 0),
                            (60.06, (2.6, 2.2, -1.8), (-.4, 2.7, -7.2), 48, -3)], punch=0, caption_y=LOW),
    shot('misi', 60.06, [(60.06, (3.6, 2.2, -1.6), (-.4, 2.3, -7.0), 46, 3), (62.4, (2.8, 2.2, -1.2), (-.4, 2.3, -7.0), 42, 0)],
         punch=0, caption_y=LOW),
    shot('struk', 62.4, [(62.4, WARUNG + V(12.6, 3.0, -1.4), WARUNG + V(3.4, 2.5, -.6), 55, 0),
                         (64.4, WARUNG + V(12.4, 3.0, -1.2), WARUNG + V(3.6, 2.5, -.72), 55, 0),
                         (66.9, WARUNG + V(12.2, 3.0, -1.0), WARUNG + V(3.6, 2.5, -.78), 54, 0)], punch=.4, caption_y=.86),
    shot('kejar', 66.9, [(66.9, AKHIR + V(4.2, 1.7, 5.6), AKHIR + V(0, 2.2, -2.0), 54, 6), (69.2, AKHIR + V(1.6, 2.4, 8.2), AKHIR + V(0, 2.5, -1.0), 54, 0)],
         caption_y=LOW),
    shot('pilihA', 69.2, [(69.2, AKHIR + V(1.4, 2.7, 9.2), AKHIR + V(-1.0, 2.7, -.6), 52, 0), (72.1, AKHIR + V(.6, 2.7, 9.0), AKHIR + V(-1.0, 2.75, -.6), 50, 2)],
         caption_y=LOW),
    shot('pilihB', 72.1, [(72.1, AKHIR + V(-1.4, 2.7, 9.2), AKHIR + V(1.0, 2.7, -.6), 52, 0), (76.45, AKHIR + V(-.4, 2.7, 8.6), AKHIR + V(1.1, 2.75, -.6), 48, -2)],
         caption_y=LOW),
    shot('kamu', 76.45, [(76.45, AKHIR + V(0, 2.8, 11.2), AKHIR + V(0, 2.95, -.4), 52, 0), (LENGTH, AKHIR + V(0, 2.7, 9.8), AKHIR + V(0, 3.0, -.4), 52, 0)],
         punch=0, caption_y=LOW),
]

cues = ()
try:
    from bunyi import cues  # noqa: F401,E402
except ImportError:
    pass

scene = Scene(length=LENGTH, shots=shots, world=parkir.world, animate=animate, cast=CAST, cues=cues, audio_start=0,
              music=0., mark='PZClip', shader=parkir.shader(),
              accents=('lolos', 'Kas', 'utangnya', 'flashdisk-nya', 'palang', 'ribu', 'sejengkal', 'A', 'B', 'lakban', 'buku', 'utang',
                       'nyerah', 'diselang-seling', 'lem', 'ikatan', 'gas', 'menjepit', 'jepitannya', 'mobil', 'copot', 'juta',
                       'nambah', 'kantor', 'pengantin', 'Kamu', 'nanggung'))
