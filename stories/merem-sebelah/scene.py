"""Merem Sebelah: baku tembak pasar malam, lampu dipadamkan, mata kiri yang sudah siap gelap."""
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

# Malam: matahari sangat rendah jadi lampu pasar yang memberi cahaya; setelah padam, cahaya bulan saja.
SUNS['senja'] = ((0.856, 0.24, -0.35), 0.3, 0.0)
SUNS['gelap'] = ((-0.35, 0.8, -0.45), 0.0, 0.5)

import pasar  # noqa: E402
from pasar import CINEMA, PANCI, KERUPUK, POLE_LAMP, TOREN, TOREN_TANK, POND  # noqa: E402
from aksi import (CAST, ANAK, BOS, VENDORS, clock, raka_pos, motor_pos, actor_pos, P1,  # noqa: E402
                  draw_motor, sari, raka, goon, vendor, cat, kerupuk_tins, clothes_rack, impact, lele,
                  glasses_floating, penonton)

LENGTH = 64.83


def animate(m, t):
    tc = clock(t)
    if m.shot == 'bioskop':
        penonton(m, t)
        return
    draw_motor(m, tc)
    sari(m, tc)
    raka(m, t, show_ring=1. if m.shot in FLASH else 0.)
    for spec in ANAK:
        goon(m, t, spec.name, spec)
    goon(m, t, 'Bos', BOS)
    for v in VENDORS:
        vendor(m, t, *v)
    cat(m, t)
    kerupuk_tins(m, t)
    clothes_rack(m, t)
    impact(m, t)
    lele(m, t)
    glasses_floating(m, t)


# ------------------------------------------------------------------ kamera
def _beyond(a, b, pad=.4):
    k = pad / abs(b[0] - a[0])
    out = [b[0] + (pad if b[0] > a[0] else -pad)]
    out += [tuple(V(*b[i]) + (V(*b[i]) - V(*a[i])) * k) for i in (1, 2)]
    return (*out, *b[3:])


DARK = 34.55
FLASH = ('fb1', 'fb2', 'fb3')


def _ease(keys, mix=.8, n=25):
    """Gerak kamera halus: lintasan PCHIP lewat semua key, waktu dibuat ease-in/out (lolos cek jerk)."""
    T = np.array([k[0] for k in keys])
    D = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys])
    path = PchipInterpolator(T, D) if len(T) > 2 else (lambda x: D[0] + (D[1] - D[0]) * (x - T[0]) / (T[1] - T[0]))
    out = []
    for u in np.linspace(0, 1, n):
        w = u + mix * (u * u * (3 - 2 * u) - u)
        r = path(T[0] + (T[-1] - T[0]) * w)
        out.append((T[0] + (T[-1] - T[0]) * u, tuple(r[:3]), tuple(r[3:6]), float(r[6]), float(r[7])))
    return out


def shot(name, start, keys, light=None, **kw):
    keys = [(k[0], tuple(map(float, k[1])), tuple(map(float, k[2])), *k[3:]) for k in keys]
    keys = _ease(keys)
    keys = [_beyond(keys[1], keys[0]), *keys, _beyond(keys[-2], keys[-1])]
    if light is None:
        light = 'senja' if start < DARK or name in FLASH else 'gelap'
    kw.setdefault('shadow', ((0, 0, -8), 46))
    kw.setdefault('rim', 2.0 if light == 'senja' else 1.0)   # wajah putih di siang cerah butuh rim lebih kuat
    return Shot(name, start, keys, light=light, sd=.12, **kw)


def follow(who, t0, t1, eye, aim, fov, n=4, bank=0.):
    """Kamera menempel pada tokoh: offset mata dan sasaran berubah linear sepanjang shot."""
    rows = []
    for i in range(n):
        u = i / (n - 1)
        t = t0 + (t1 - t0) * u
        p = who(min(t, t1 - .02))      # kilas balik: jangan baca posisi dari luar rentang
        e = p + V(*eye[0]) * (1 - u) + V(*eye[1]) * u
        a = p + V(*aim[0]) * (1 - u) + V(*aim[1]) * u
        b = bank[0] * (1 - u) + bank[1] * u if isinstance(bank, tuple) else bank
        rows.append((t, e, a, fov[0] * (1 - u) + fov[1] * u, b))
    return rows


def flat(f):
    return lambda t: f(t) * V(1, 0, 1)


R = flat(raka_pos)
M = flat(motor_pos)
C = CINEMA
CLOSE = .80

shots = [
    # 0.0 "Di tengah baku tembak, Raka malah menembaki lampu pasar."
    shot('hook', 0, [(0, (-.4, 1.3, 12.4), (-4.0, 1.6, 6.4), 50, -9),
                     (1.6, (.6, 1.6, 11.6), (-1.0, 1.9, 4.6), 48, -3),
                     (3.92, (2.4, 2.2, 9.4), (.4, 2.0, 1.0), 46, 4)]),
    # 3.9 "Soalnya, koper di tangannya diincar lima orang bersenjata."
    shot('koper', 3.92, [(3.92, (3.0, 2.3, 8.0), (.4, 1.5, 1.0), 44, 0),
                         (5.6, (2.0, 2.5, 6.6), (.4, 1.7, -9.0), 40, 0),
                         (7.84, (1.2, 2.6, 5.4), (.6, 1.9, -18.5), 36, 0)]),
    # 7.8 "Dor! Panci bakso bolong."
    shot('dor', 7.84, [(7.84, (3.8, 3.9, 3.4), PANCI + V(-.2, -.6, 0), 50, 6),
                       (10.5, (3.0, 3.6, 2.6), PANCI + V(-.2, -.7, 0), 44, 2)]),
    # 10.5 "Raka meluncur di bawah gerobak."
    shot('luncur', 10.5, [(10.5, (-5.4, 1.0, 4.4), (-2.6, .5, .4), 50, 0),
                          (11.4, (-1.4, .8, 5.2), (0, .5, .4), 50, 0),
                          (12.6, (5.0, 1.3, 4.0), (3.0, .9, .8), 50, -6)]),
    # 12.6 "Kerupuk beterbangan."
    shot('kerupuk', 12.6, [(12.6, (1.6, 2.5, 6.6), KERUPUK + V(.2, 1.6, -.2), 50, 0),
                           (14.36, (1.2, 2.3, 7.6), KERUPUK + V(-.6, 1.7, 1.6), 52, 5)]),
    # 14.4 "Sari datang ngebut."
    shot('sari', 14.36, [(14.36, (1.6, .9, 5.6), V(-.3, 1.0, 28.0), 46, 0),
                         (15.2, (1.8, 1.0, 5.4), V(-.3, 1.1, 18.0), 48, 0),
                         (15.95, (2.2, 1.3, 5.0), V(-.3, 1.4, 9.2), 52, 8)]),
    # 16.0 "Rak! Kalau gelap, kita juga buta!"
    shot('rak', 15.95, [(15.95, (2.4, 2.7, 3.4), V(.2, 2.2, 8.6), 46, 0),
                        (18.56, (1.8, 2.6, 4.0), V(.2, 2.3, 8.6), 40, 0)], caption_y=CLOSE),
    # 18.6 "Di seberang, Bos Kacamata menembak sambil berputar."
    shot('bos', 18.56, [(18.56, (3.8, 2.4, -14.2), V(.4, 1.9, -20.5), 42, 0),
                        (20.2, (.4, 2.0, -13.6), V(.4, 1.9, -20.5), 40, 0),
                        (21.95, (-3.4, 2.4, -14.4), V(.4, 1.9, -20.5), 42, 0)], caption_y=CLOSE),
    # 22.0 "Anak buahnya kompak, semua berkacamata hitam. Pedagang malah..."
    shot('anak', 21.95, [(21.95, (-4.6, 2.8, -8.6), V(-2.0, 1.8, -18.0), 54, 0),
                         (23.6, (-.3, 3.0, -8.0), V(.2, 2.0, -19.0), 56, 0),
                         (25.2, (4.0, 2.8, -8.6), V(2.4, 1.8, -19.0), 54, 0)]),
    # 25.3 "...tepuk tangan."
    shot('tepuk', 25.2, [(25.2, (-2.4, 2.5, -2.4), V(-6.4, 2.0, -6.2), 48, 0),
                         (27.05, (-2.8, 2.4, -1.8), V(-6.4, 1.9, -6.0), 44, 0)]),
    # 27.2 "Raka lompat ke boncengan."
    shot('lompat', 27.05, [(27.05, (4.6, 2.0, 4.0), V(1.2, 2.0, 8.6), 48, 0),
                           (28.66, (4.2, 2.4, 3.6), V(.0, 2.0, 7.2), 50, 0)]),
    # 28.7 "Lampu sate, pecah. Lampu durian, pecah."
    shot('kejar', 28.66, follow(M, 28.66, 32.4, ((3.4, 3.8, 3.6), (-3.2, 3.9, 3.4)), ((-1.0, 3.0, -7), (1.6, 3.2, -8)),
                                (52, 54), n=5, bank=(6., -8.))),
    # 32.4 "Lampu terakhir... dor!"
    shot('tiang', 32.4, [(32.4, (2.2, 4.2, -12.6), POLE_LAMP + V(-.4, -3.5, 0), 54, 0),
                         (34.55, (2.0, 4.0, -13.4), POLE_LAMP + V(-.4, -2.6, 0), 50, 0)]),
    # 34.6 "Gelap total."
    shot('gelap', 34.55, [(34.55, (.6, 4.4, -8.0), V(.6, 1.2, -21.0), 54, 0),
                          (35.95, (.6, 4.0, -9.5), V(.8, 1.2, -21.0), 52, 0)]),
    # 36.0 "Anak buah Bos menembak ke segala arah."
    shot('acak', 35.95, [(35.95, (-2.2, 2.4, -11.6), V(-.6, 1.9, -19.5), 52, 0),
                         (38.25, (1.2, 2.6, -12.2), V(.6, 1.8, -20.0), 52, 0)]),
    # 38.3 "Toren air bolong."
    shot('toren', 38.25, [(38.25, (-1.2, 3.0, -12.4), TOREN + V(.6, 5.0, .2), 52, 0),
                          (39.75, (-1.8, 2.8, -13.4), TOREN + V(.8, 4.4, .2), 50, 0)]),
    # 39.8 "Mereka saling tabrak dan nyebur ke kolam lele."
    shot('kolam', 39.75, [(39.75, (-.6, 3.4, -15.4), V(2.0, 1.4, -21.6), 54, 0),
                          (42.6, (.6, 3.8, -16.6), POND + V(-.6, .7, .2), 52, 0)]),
    # 42.7 "Tunggu. Kok Raka bisa lihat?"
    shot('tunggu', 42.6, [(42.6, (2.6, 2.8, -20.6), V(1.4, 2.0, -27.0), 42, 0),
                          (45.0, (2.2, 2.7, -21.8), V(1.4, 2.1, -27.0), 38, 0)], caption_y=CLOSE),
    # 45.1 "Dari awal, mata kirinya merem."  -- kilas balik tiga momen
    shot('fb1', 45.0, follow(R, 45.0, 45.9, ((4.4, 2.7, -1.8), (4.0, 2.7, -1.6)), ((0, 2.0, 0), (0, 2.0, 0)), (40, 38),
                             n=3), caption_y=CLOSE),
    shot('fb2', 45.9, follow(R, 45.9, 46.8, ((1.0, 2.6, 4.6), (.8, 2.5, 4.0)), ((0, 2.0, 0), (0, 2.1, 0)), (40, 38),
                             n=3), caption_y=CLOSE),
    shot('fb3', 46.8, follow(R, 46.8, 47.7, ((.9, 2.6, -4.6), (.6, 2.5, -3.8)), ((0, 2.2, 0), (0, 2.3, 0)), (40, 36),
                             n=3), caption_y=CLOSE),
    # 47.8 "Mata butuh waktu buat terbiasa gelap."
    shot('mata', 47.7, [(47.7, (2.4, 2.8, -19.2), V(5.3, 1.0, -24.0), 44, 0),
                        (50.1, (2.8, 2.5, -20.2), V(5.3, 1.0, -24.0), 40, 0)]),
    # 50.8 "Kayak masuk bioskop telat: menit pertama, semua hitam."
    shot('bioskop', 50.1, [(50.1, C + V(5.5, 3.6, -9.6), C + V(5.6, 2.6, 9.0), 40, 0),
                           (53.7, C + V(5.5, 3.3, -8.6), C + V(5.6, 2.2, 3.0), 40, 0)], light='gelap'),
    # 53.8 "Mata yang merem sudah siap."
    shot('siap', 53.7, [(53.7, (2.2, 2.7, -22.0), V(1.4, 2.1, -27.0), 38, 0),
                        (55.7, (2.0, 2.6, -22.8), V(1.4, 2.2, -27.0), 32, 0)], caption_y=CLOSE),
    # 55.8 "Kacamata hitam? Malah bikin makin buta."
    shot('kacamata', 55.7, [(55.7, (1.8, 3.0, -18.8), V(5.4, 1.0, -24.0), 48, 0),
                            (58.65, (2.6, 2.6, -19.8), V(5.3, 1.0, -24.0), 42, 0)]),
    # 59.0 "Raka melek, lalu memungut kacamata Bos dari kolam."
    shot('melek', 58.65, [(58.65, (1.6, 2.8, -21.6), V(1.6, 2.1, -27.0), 40, 0),
                          (60.4, (4.2, 2.8, -20.6), V(3.0, .6, -25.0), 52, 0),
                          (62.1, (3.8, 2.8, -20.6), V(2.7, 1.4, -25.0), 48, 0)]),
    # 62.2 "Nah. Sekarang baru keren."
    shot('keren', 62.1, [(62.1, (2.4, 2.8, -20.6), P1 + V(0, 1.9, 0), 40, 0),
                         (LENGTH, (1.4, 2.8, -21.2), P1 + V(0, 2.0, 0), 34, 0)], caption_y=CLOSE),
]

# Efek sintetis bawaan engine dipakai sementara sampai berkas pustaka (Sonniss) disetujui.
cues = [(0.0, 'rumble'), (.35, 'crack'), (.8, 'crack'), (1.05, 'crack'), (1.8, 'crack'), (2.35, 'crack'),
        (2.7, 'crack'), (2.95, 'crack'), (3.2, 'crack'), (4.5, 'crack'), (5.05, 'crack'), (5.3, 'crack'),
        (5.62, 'crack'), (6.2, 'crack'), (6.6, 'crack'), (7.984, 'crack'), (8.05, 'thump'), (8.45, 'crack'),
        (9.05, 'crack'), (10.75, 'whistle'), (10.9, 'crack'), (11.3, 'crack'), (11.7, 'crack'), (12.7, 'crack'),
        (12.75, 'thump'), (13.2, 'crack'), (13.5, 'crack'), (14.0, 'rumble'), (15.2, 'ski'), (16.92, 'crack'),
        (17.3, 'crack'), (19.8, 'crack'), (20.4, 'crack'), (21.0, 'crack'), (21.6, 'crack'), (22.3, 'crack'),
        (22.9, 'crack'), (23.7, 'crack'), (24.3, 'crack'), (25.3, 'click'), (25.6, 'crack'), (26.2, 'crack'),
        (27.25, 'whistle'), (28.4, 'thump'), (28.6, 'rumble'), (29.2, 'crack'), (29.84, 'crack'),
        (30.2, 'crack'), (31.3, 'crack'), (31.6, 'crack'), (32.2, 'crack'), (32.9, 'crack'),
        (33.817, 'crack'), (33.9, 'thump'), (34.6, 'wind'), (36.3, 'crack'), (36.9, 'crack'),
        (37.5, 'crack'), (38.1, 'crack'), (38.45, 'crack'), (38.6, 'pass'), (39.2, 'crack'), (40.0, 'crack'),
        (40.56, 'thump'), (41.2, 'thump'), (41.5, 'thump'), (41.9, 'thump'), (42.05, 'thump'),
        (43.35, 'crack'), (45.0, 'whistle'), (47.7, 'wind'), (50.1, 'pass'), (52.85, 'thump'),
        (55.8, 'click'), (57.3, 'click'), (58.3, 'step'), (59.04, 'chime'), (60.4, 'step'), (62.95, 'click'),
        (64.12, 'chime')]

scene = Scene(length=LENGTH, shots=shots, world=pasar.world, animate=animate, cast=CAST, cues=cues,
              audio_start=0, music=.45, shader=pasar.shader())
