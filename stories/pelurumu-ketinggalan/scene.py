"""Pelurumu Ketinggalan: pencurian di rooftop hotel, kolam renang yang menghentikan peluru."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

from engine.camera import Shot  # noqa: E402
from engine.core import V, rot  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

SUNS['malam'] = ((-0.4, 0.75, -0.5), 0.0, 0.0)
SUNS['studio'] = ((-0.4, 0.8, 0.45), 0.0, 0.0)

import atap  # noqa: E402
import waktu  # noqa: E402
import aksi  # noqa: E402
from atap import WY, DEEP, LIFT, STUDIO, HELIX, STREET, CAKE, SIGN  # noqa: E402
from aksi import (CAST, bima_pos, bos_pos, bos_glass, shots_all, water_hits, everything, SEAT, LAND, COP,  # noqa: E402
                  LOMPAT, KUE, DOR, PINTU, CLICKS, JATUH_PELURU, LEMPAR, SELUNCUR, CERUTU_JATUH, plate_time,
                  NPLATES)

LENGTH = 88.3
LAB = ('lab_timbang', 'lab_kasur')


def animate(m, t):
    tc = waktu.clock(t)
    everything(m, tc, t, m.shot)


# ------------------------------------------------------------------ jam cerita -> detik layar
def real_of(tc):
    """Kebalikan waktu.clock untuk penempatan bunyi (bagian hook & saku)."""
    if tc < 38.46875:
        return (tc - 37.98) / .115
    if tc < 40.58 and tc >= 38.46875 and tc < 40.6:
        return 4.25 + (tc - 38.46875) / .42
    return tc


# ------------------------------------------------------------------ kamera
PUNCH = []


def _punch(t):
    g = b = 0.
    for i, a in enumerate(PUNCH):
        d = t - a - .03
        if -.2 < d < .35:
            w = np.exp(-(d / .075) ** 2)
            g += w
            b += w * (1 if i % 2 else -1)
    return g / (1 + .35 * g), b


def _ease(keys, mix=.8, n=25, punch=1.):
    T = np.array([k[0] for k in keys])
    D = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys])
    path = PchipInterpolator(T, D) if len(T) > 2 else (lambda x: D[0] + (D[1] - D[0]) * (x - T[0]) / (T[1] - T[0]))
    out = []
    n = max(n, int((T[-1] - T[0]) * 24))
    for u in np.linspace(0, 1, n):
        w = u + mix * (u * u * (3 - 2 * u) - u)
        tt = T[0] + (T[-1] - T[0]) * u
        r = path(T[0] + (T[-1] - T[0]) * w)
        g, b = _punch(tt) if punch else (0., 0.)
        out.append((tt, tuple(r[:3]), tuple(r[3:6]), float(r[6]) - 4.0 * g * punch, float(r[7]) + 1.8 * b * punch))
    return out


def _beyond(a, b, pad=.4):
    k = pad / abs(b[0] - a[0])
    out = [b[0] + (pad if b[0] > a[0] else -pad)]
    out += [tuple(V(*b[i]) + (V(*b[i]) - V(*a[i])) * k) for i in (1, 2)]
    return (*out, *b[3:])


# Mundurkan kamera dari titik bidik (1 = seperti ditulis di key). Tokoh harus tampak setengah badan atau lebih,
# wajah penuh hanya untuk puncak emosi.
JAUH = dict(hook=1.1, saku=1.25, gulung=1., pelayan=1.3, copet=1.1, mulus=1.55, dering=1.6, dangdut=1.15, dor=1.6,
            tameng=1.25, kue=1.6, meluncur=1.25, lift=1.4, pintu=1.35, senapan=1.25, terpojok=1.2, lirik=1.05,
            byur=1., tertawa=1.9, hujan=1., bawah=1.1, bisa=1.9, lab_timbang=1., lab_kasur=1.1, penampang=1.,
            napas=1.6, klik=1.4, klikbos=1.45, muncul=1.1, gelas=1.7, ketinggalan=1.4, seluncur=1.35, spiral=1.,
            polisi=1.15, papan=1.3)


def shot(name, start, keys, light='malam', punch=1., mix=.8, **kw):
    f = JAUH.get(name, 1.)
    keys = [(k[0], tuple(float(a + (e - a) * f) for e, a in zip(k[1], k[2])), tuple(map(float, k[2])), *k[3:])
            for k in keys]
    if name in ('saku', 'bawah', 'bisa', 'napas'):      # tetap di dalam air: tidak menembus dinding, lantai, permukaan
        keys = [(k[0], (min(2.6, max(-2.6, k[1][0])), min(WY - .7, max(DEEP + (2.6 if name == 'saku' else .6), k[1][1])), k[1][2]), *k[2:])
                for k in keys]
    keys = _ease(keys, mix=mix, punch=punch)
    keys = [_beyond(keys[1], keys[0]), *keys, _beyond(keys[-2], keys[-1])]
    kw.setdefault('shadow', ((0, 0, -4), 40))
    kw.setdefault('rim', 1.4)
    kw.setdefault('sd', .12)
    return Shot(name, start, keys, light=light, **kw)


def follow(who, t0, t1, eye, aim, fov, n=5, bank=0., clock=True):
    rows = []
    for i in range(n):
        u = i / (n - 1)
        t = t0 + (t1 - t0) * u
        p = who(waktu.clock(t) if clock else t)
        e = p + V(*eye[0]) * (1 - u) + V(*eye[1]) * u
        a = p + V(*aim[0]) * (1 - u) + V(*aim[1]) * u
        b = bank[0] * (1 - u) + bank[1] * u if isinstance(bank, tuple) else bank
        rows.append((t, e, a, fov[0] * (1 - u) + fov[1] * u, b))
    return rows


B = bima_pos
CLOSE = .80
FACE = V(SEAT[0], DEEP + 2.0, SEAT[2])           # wajah Bima saat duduk di dasar
FWD = rot(.35) @ V(0, 0, 1)
TRAY = aksi.tray_glass(21.3)

def build_shots():
  return [
    # 0.0 "Dikepung sepuluh penembak... Bima malah lompat ke kolam renang."  gerak lambat, kamera ikut terjun
    shot('hook', 0, [(0, (-7.2, 1.5, -19.2), (-2.6, 2.7, -15.0), 54, -12),
                     (1.7, (-5.4, 2.6, -17.9), (-2.0, 2.2, -15.4), 54, 4),
                     (2.5, (-3.9, 2.2, -18.1), (-1.8, 1.6, -15.5), 54, 6),
                     (3.3, (-3.0, 1.5, -20.2), (-1.6, .9, -15.7), 54, 8),
                     (4.25, (-1.8, -.2, -20.4), (-1.0, -.5, -16.0), 58, 0)], punch=.6),
    # 4.25 "Di sakunya: flashdisk berisi semua rahasia Bos Cerutu."  bawah air
    shot('saku', 4.25, follow(B, 4.25, 9.28, ((.6, .6, 4.4), (2.0, 2.0, 3.6)), ((0, .7, 0), (0, 1.5, 0)),
                              (58, 40), n=6, bank=(0., 3.)), punch=0),
    # 9.28 "Tiga menit sebelumnya."  gulung balik: naik dari air, terbang ke pesta
    shot('gulung', 9.28, [(9.28, (.8, -3.8, -15.6), (-.7, -3.9, -17.6), 34, 0),
                          (9.75, (.6, .9, -12.4), (-.2, .3, -16.0), 50, 6),
                          (10.3, (4.6, 3.8, 4.2), (2.0, 2.0, .0), 54, 6),
                          (10.9, (7.2, 3.4, 14.2), (2.4, 1.8, 5.2), 46, 0)], punch=0),
    # 10.9 "Bima menyamar jadi pelayan. Nampan di tangan kanan..."
    shot('pelayan', 10.9, follow(B, 10.9, 14.3, ((-2.0, 3.0, -4.6), (.2, 3.2, -3.4)), ((0, 2.3, 0), (0, 2.2, 0)),
                                 (44, 40), bank=(-6., 3.)), punch=0),
    # 14.3 "...tangan kiri mencopet saku Bos."  close-up dua jari
    shot('copet', 14.3, [(14.3, (3.9, 2.1, .9), (1.2, 2.0, 3.5), 62, 4),
                         (15.3, (3.5, 2.0, 1.1), (1.15, 1.9, 3.4), 52, 0),
                         (16.4, (3.7, 2.2, .9), (1.5, 2.1, 3.8), 60, -3)], punch=0, caption_y=CLOSE),
    # 16.4 "Mulus."  depan rendah, Bima tersenyum
    shot('mulus', 16.4, follow(B, 16.4, 17.4, ((.9, 2.2, 4.2), (.5, 2.3, 3.8)), ((0, 2.4, 0), (0, 2.4, 0)), (40, 36),
                               n=3, bank=(4., 0.)), punch=0, caption_y=CLOSE),
    # 17.4 "Sampai ponselnya bunyi. Nada deringnya..."  dorong ke wajah, musik berhenti
    shot('dering', 17.4, [(17.4, (5.0, 2.8, 9.6), (3.1, 2.5, 6.1), 42, 0),
                          (19.0, (4.6, 2.8, 9.0), (3.1, 2.6, 6.1), 34, 0),
                          (20.4, (4.4, 2.7, 8.8), (3.1, 2.5, 6.1), 36, -4)], punch=0, caption_y=CLOSE),
    # 20.4 "...dangdut."  semua kepala menoleh, Bos menunjuk
    shot('dangdut', 20.4, [(20.4, (-.6, 4.8, -2.8), (3.1, 2.3, 6.1), 48, 6),
                           (21.35, (-.4, 4.6, -2.2), (3.1, 2.4, 6.1), 36, -2)], punch=0),
    # 21.35 "Dor!"  gelas di nampan pecah
    shot('dor', 21.35, [(21.35, TRAY + V(1.6, .5, 2.6), TRAY, 30, 8),
                        (22.35, TRAY + V(2.6, .9, 3.6), TRAY + V(-.2, 0, .2), 44, -6)], caption_y=.72),
    # 22.35 "Nampan jadi tameng."  dari arah penembak, peluru memantul
    shot('tameng', 22.35, [(22.35, (1.0, 5.4, 2.4), (3.2, 2.2, 6.8), 48, -10),
                           (23.45, (1.4, 5.0, 3.0), (3.3, 2.1, 7.4), 42, 6)]),
    # 23.45 "Menara kue cokelat meledak."
    shot('kue', 23.45, [(23.45, (1.6, 2.4, 10.8), (4.4, 2.0, 7.4), 50, 8),
                        (24.5, (2.5, 2.5, 9.7), (4.95, 2.35, 6.4), 42, 0),
                        (25.5, (3.0, 2.8, 9.8), (5.1, 2.6, 7.2), 50, -8)], punch=.5),
    # 25.5 "Bima meluncur di atas meja prasmanan, piring beterbangan."  kamera rendah di depan, mundur
    shot('meluncur', 25.5, follow(B, 25.5, 28.7, ((1.0, 1.4, -3.6), (1.6, 1.2, -2.8)), ((0, .9, .6), (0, .9, .4)),
                                  (64, 58), n=6, bank=(12., -12.))),
    # 28.7 "Jalan keluar cuma lift."  lari mengejar dari samping
    shot('lift', 28.7, [(28.7, (6.8, 3.2, -6.4), (4.4, 1.6, -3.2), 52, -8),
                        (29.9, (2.6, 3.4, -8.0), (.4, 1.6, -4.8), 50, 4),
                        (30.96, (-1.4, 2.8, -7.4), (-6.0, 1.9, -4.6), 52, 8)]),
    # 30.96 "Pintunya terbuka..."  dari belakang bahu Bima ke pintu lift
    shot('pintu', 30.96, [(30.96, (-3.4, 2.4, -3.0), (-7.6, 2.2, -4.5), 46, 0),
                          (32.3, (-4.4, 2.3, -3.6), (-7.6, 2.3, -4.5), 34, 0)], caption_y=.72),
    # 32.3 "...isinya Bos Cerutu, bawa senapan besar."  sudut rendah heroik
    shot('senapan', 32.3, [(32.3, (-4.8, 1.0, -1.8), (-8.9, 2.8, -4.5), 46, -6),
                           (33.6, (-3.6, 1.4, -1.0), (-7.4, 2.5, -4.9), 54, 4),
                           (35.1, (-2.6, 2.2, -2.8), V(*bos_pos(35.1)) + V(.5, 1.9, -.4), 52, 7)]),
    # 35.1 "Bima terpojok di tepi kolam. Tarik napas..."  tumit, lalu papan, lalu wajah ke kamera
    shot('terpojok', 35.1, [(35.1, (1.6, .9, -11.4), (-3.2, 1.7, -14.4), 52, 5),
                            (36.3, (.4, 1.1, -12.2), (-3.4, 1.9, -14.75), 48, -3)], punch=0, caption_y=CLOSE),
    shot('lirik', 36.3, [(36.3, (-7.4, 2.8, -12.0), (-3.8, 2.1, -15.1), 58, 0),
                         (37.85, (-7.0, 2.6, -12.7), (-3.6, 2.2, -14.9), 50, 0)], punch=0, caption_y=CLOSE),
    # 37.85 "Byur!"  lebar dari atas, papan ikut jatuh
    shot('byur', 37.85, [(37.85, (3.4, 6.2, -9.4), (-1.6, 1.0, -15.4), 50, 8),
                         (39.9, (3.2, 5.0, -10.8), (-1.0, .0, -15.8), 44, -4)]),
    # 39.9 "Bos tertawa."
    shot('tertawa', 39.9, [(39.9, (-4.0, 1.5, -11.4), (-6.1, 2.5, -9.4), 40, -6),
                           (41.19, (-4.4, 1.3, -11.0), (-6.1, 2.6, -9.4), 32, 4)], caption_y=CLOSE),
    # 41.19 "Tembak airnya! Habiskan! Ratusan peluru menghujani kolam."  orbit lebar, air bergolak
    shot('hujan', 41.19, [(41.19, (9.6, 11.0, -3.0), (0, .0, -15.0), 52, -10),
                          (43.3, (9.4, 11.0, -11.6), (0, -.4, -15.0), 50, 0),
                          (45.44, (7.4, 10.2, -17.6), (-.4, -.4, -15.6), 48, 8)]),
    # 45.44 "Tapi di bawah, pelurunya melambat. Berputar. Lalu jatuh pelan ke dasar."
    shot('bawah', 45.44, [(45.44, (1.8, -4.4, -15.0), (-.4, -1.6, -17.6), 58, 0),
                          (48.5, (1.4, -4.0, -15.6), (-.5, -2.6, -17.8), 48, -4),
                          (51.7, FACE + FWD * 3.6 + V(.4, .0, 0), FACE + FWD * .4 + V(0, -.2, 0), 38, 0)], punch=0),
    # 51.7 "Kok bisa?"  peluru berhenti di depan mata, beku
    shot('bisa', 51.7, [(51.7, FACE + FWD * 2.4 + V(.3, .05, 0), FACE + FWD * .5, 34, 0),
                        (52.84, FACE + FWD * 2.0 + V(.25, .05, 0), FACE + FWD * .5, 30, 0)], punch=0,
         caption_y=CLOSE),
    # 52.84 "Air itu delapan ratus kali lebih padat dari udara."  timbangan
    shot('lab_timbang', 52.84, [(52.84, STUDIO + V(-2, 6.0, 17.0), STUDIO + V(0, 5.4, -4), 50, -4),
                                (56.16, STUDIO + V(1.5, 5.6, 15.0), STUDIO + V(0, 5.2, -4), 50, 3)],
         light='studio', punch=0, rim=1.0),
    # 56.16 "Peluru yang masuk air kayak mobil nabrak kasur raksasa."
    shot('lab_kasur', 56.16, [(56.16, STUDIO + V(47.5, 4.6, 21.0), STUDIO + V(40, 1.8, 8.0), 50, 5),
                              (58.0, STUDIO + V(46.5, 4.4, 9.5), STUDIO + V(40, 1.6, -1.6), 52, 0),
                              (59.55, STUDIO + V(45.6, 4.6, 9.5), STUDIO + V(40, 1.8, -2.6), 54, -4)],
         light='studio', punch=0, rim=1.0, caption_y=.84),
    # 59.55 "Lucunya... peluru senapan pecah sebelum satu meter. Peluru pistol... sekitar dua meter."  penampang
    shot('penampang', 59.55, [(59.55, (2.7, -1.6, -16.6), (-3.3, -2.7, -19.8), 66, 0),
                              (63.8, (2.6, -1.5, -16.8), (-3.3, -2.7, -19.9), 65, 0),
                              (68.55, (2.5, -1.4, -17.0), (-3.3, -2.7, -20.0), 64, 0)], punch=0),
    # 68.55 "Masalahnya tinggal satu: napas. Sampai..."  pipi menggembung
    shot('napas', 68.55, [(68.55, FACE + FWD * 3.0 + V(-.4, .2, 0), FACE + V(0, .0, 0), 42, 0),
                          (72.4, FACE + FWD * 2.1 + V(-.2, .1, 0), FACE + V(0, .05, 0), 38, 0)], punch=0,
         caption_y=CLOSE),
    # 72.4 "klik. Klik. Klik."  di atas: pelatuk kosong, panik isi ulang
    shot('klik', 72.4, [(72.4, (.9, 2.6, -11.6), (4.75, 2.1, -13.0), 46, 0),
                        (74.05, (.9, 2.6, -16.4), (4.75, 2.1, -17.8), 44, 0)], punch=0, caption_y=CLOSE),
    shot('klikbos', 74.05, [(74.05, (-2.6, 2.6, -7.0), (-6.1, 2.3, -9.4), 46, 0),
                            (74.86, (-3.0, 2.6, -7.3), (-6.1, 2.4, -9.4), 40, 0)], punch=0, caption_y=CLOSE),
    # 74.86 "Bima muncul di ujung kolam, tepat di belakang Bos."
    shot('muncul', 74.86, [(74.86, (-4.6, 2.8, -16.8), (-3.4, 1.8, -8.4), 60, 0),
                           (76.6, (-4.8, 2.7, -15.8), (-4.0, 2.0, -9.2), 50, 0),
                           (78.3, (-5.0, 2.6, -14.8), (-4.8, 2.2, -10.0), 50, 0)], punch=0),
    # 78.3 "Dia jatuhkan sebutir peluru ke gelas Bos."  plink
    shot('gelas', 78.3, [(78.3, (-2.3, 2.3, -8.4), (-3.7, 1.95, -10.1), 48, 0),
                         (80.94, (-2.4, 2.2, -8.6), (-3.6, 1.9, -10.05), 47, 0)], punch=0, caption_y=CLOSE),
    # 80.94 "Pelurumu ketinggalan."  dua wajah, cerutu jatuh
    shot('ketinggalan', 80.94, [(80.94, (-1.4, 3.0, -8.8), (-4.9, 2.9, -10.3), 50, 0),
                                (82.57, (-1.7, 2.9, -9.0), (-4.9, 2.8, -10.4), 44, 0)], punch=0, caption_y=CLOSE),
    # 82.57 "Lalu dia terjun lewat seluncuran air hotel..."  kamera mengejar putaran
    shot('seluncur', 82.57, [(82.57, (-3.4, 3.6, -16.4), (-7.0, 1.6, -11.6), 50, 0),
                             (83.3, (-4.4, 3.4, -16.8), (-8.4, 1.6, -12.4), 46, 0)]),
    shot('spiral', 83.3, follow(B, 83.3, 85.35, ((-6.0, 2.0, -8.5), (-5.0, 3.0, -7.0)), ((0, .6, 0), (0, .6, 0)),
                                (56, 52), n=6, bank=(8., -6.)), punch=0),
    # 85.35 "...langsung ke mobil polisi di bawah."  sirene, lempar flashdisk
    shot('polisi', 85.35, [(85.35, (-16.2, STREET + 2.0, -24.8), (-21.0, STREET + 1.4, -16.2), 50, 0),
                           (86.8, (-16.4, STREET + 2.2, -24.4), (-21.8, STREET + 1.6, -15.2), 44, 0)], punch=0),
    # 86.8 Penutup: papan DILARANG LOMPAT mengapung di kolam.
    shot('papan', 86.8, [(86.8, (2.6, 2.2, -11.2), (-.2, 0.0, -14.7), 44, 0),
                         (LENGTH, (2.0, 1.6, -12.2), (-.2, 0.0, -14.7), 36, 0)], punch=0),
]

# ------------------------------------------------------------------ bunyi
K = 'sfx/freesound/klip/'
G = 'sfx/gen/pelurumu/'
UNDER = [(4.25, 9.28), (45.44, 51.7), (51.7, 52.84), (59.55, 72.4)]


def _under(t):
    return any(a <= t < b for a, b in UNDER)


def _sfx():
    out = [(0.0, G + 'musik.wav', 1.0)]
    rng = np.random.default_rng(5)
    for i, (ts, who, kind, p) in enumerate(shots_all()):
        rt = real_of(ts)
        if rt < 0 or rt > LENGTH or (9.28 <= rt < 10.9):
            continue
        hero = who in ('Bima', 'Bos')
        if kind == 'air' and _under(rt):
            if i % 2 == 0:
                out.append((rt, G + 'tembak_air.wav', .55))
            continue
        if kind == 'air' and 43.1 < ts < 50.5 and i % 2:
            continue                                   # hujan peluru: separuh cukup, tetap rapat
        g = .7 if hero else float(rng.uniform(.35, .5))
        if 43.1 < ts < 50.5:
            g *= .7
        out.append((rt, K + f'tembak{1 + i % 3}.wav', g))
        hit = rt + .06
        if kind == 'gelas':
            out.append((hit, K + 'kaca.wav', .8))
        elif kind == 'nampan':
            out.append((hit, K + 'panci.wav', .6))
        elif kind == 'kaca':
            out.append((hit, K + 'kaca.wav', .5))
        elif kind == 'lantai' and i % 2 == 0:
            out.append((hit, K + 'pantul.wav', .45))
        if who == 'Bima':
            out.append((rt + .38, K + 'selongsong.wav', .3))
    # piring pecah saat tersenggol
    for i in range(0, NPLATES, 3):
        out.append((plate_time(i) + .55, K + 'kaca.wav', .25))
    out += [
        (real_of(38.45), K + 'cebur.wav', .9),           # hook: masuk air
        (9.28, G + 'gulung.wav', .8),
        (17.44, G + 'dering.wav', .9),
        (KUE, 'thump'), (KUE + .02, K + 'pantul.wav', .5),
        (PINTU[0], G + 'ting.wav', .7),
        (LOMPAT[1], K + 'cebur.wav', 1.0),
        (39.1, K + 'tepuk.wav', .3),
        (74.86, K + 'cebur.wav', .45),
        (CERUTU_JATUH + .5, K + 'cebur.wav', .15),
        (SELUNCUR[0], 'pass'), (SELUNCUR[1] + .2, 'thump'),
        (LEMPAR[1], 'click'),
        (JATUH_PELURU, 'chime'),
        (54.55, 'thump'), (58.04, 'thump'),
    ]
    for c in CLICKS:
        out.append((c, G + 'klik.wav', .9))
        out.append((c + .12, G + 'klik.wav', .5))
    for t in (84.6, 85.4, 86.2):
        out.append((t, 'whistle'))
    return sorted(out, key=lambda c: c[0])


cues = _sfx()
for c in cues:
    if 'tembak' in c[1] and 'air' not in c[1]:
        PUNCH.append(c[0])
    elif c[1] in ('thump',):
        PUNCH.append(c[0])
PUNCH.sort()
shots = build_shots()
import os  # noqa: E402
if os.environ.get('DBG_CAM'):                     # kamera debug: "ex,ey,ez,ax,ay,az,fov"
    v = [float(x) for x in os.environ['DBG_CAM'].split(',')]
    shots = [shot(s.name, s.start, [(s.start, v[:3], v[3:6], v[6]), (s.start + .5, v[:3], v[3:6], v[6])],
                  light=s.light, punch=0) for s in shots]

scene = Scene(length=LENGTH, shots=shots, world=atap.world, animate=animate, cast=CAST, cues=cues,
              audio_start=0, music=0., mark='PZClip',
              accents=('flashdisk', 'dangdut', 'tameng', 'lift', 'senapan', 'kerikil', 'padat', 'kasur', 'hancur', 'pecah',
                       'napas', 'klik', 'ketinggalan', 'polisi'), shader=atap.shader(waktu.GLSL, water_hits()))
