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
from aksi import (SHOTS, JATUH, CAST, ANAK, BOS, VENDORS, clock, raka_pos, motor_pos, actor_pos, P1,  # noqa: E402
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


PUNCH = []          # diisi setelah daftar cues: waktu tembakan dan benturan


def _punch(t):
    """Hentakan kamera saat tembakan: dorong maju, miring sesaat, zoom sedikit."""
    g = b = 0.
    for i, a in enumerate(PUNCH):
        d = t - a - .03
        if -.2 < d < .35:
            w = np.exp(-(d / .075) ** 2)
            g += w
            b += w * (1 if i % 2 else -1)
    return g / (1 + .35 * g), b


def _ease(keys, mix=.8, n=25, punch=1.):
    """Gerak kamera: lintasan PCHIP lewat semua key, waktu ease-in/out, plus hentakan tembakan."""
    T = np.array([k[0] for k in keys])
    D = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys])
    path = PchipInterpolator(T, D) if len(T) > 2 else (lambda x: D[0] + (D[1] - D[0]) * (x - T[0]) / (T[1] - T[0]))
    out = []
    n = max(n, int((T[-1] - T[0]) * 24))
    for u in np.linspace(0, 1, n):
        w = u + mix * (u * u * (3 - 2 * u) - u)
        tt = T[0] + (T[-1] - T[0]) * u
        r = path(T[0] + (T[-1] - T[0]) * w)
        eye, aim = np.array(r[:3]), np.array(r[3:6])
        g, b = _punch(tt) if punch else (0., 0.)
        d = aim - eye
        out.append((tt, tuple(eye), tuple(aim), float(r[6]) - 5.0 * g * punch, float(r[7]) + 2.2 * b * punch))
    return out


def shot(name, start, keys, light=None, punch=1., **kw):
    keys = [(k[0], tuple(map(float, k[1])), tuple(map(float, k[2])), *k[3:]) for k in keys]
    keys = _ease(keys, punch=punch)
    keys = [_beyond(keys[1], keys[0]), *keys, _beyond(keys[-2], keys[-1])]
    if light is None:
        light = 'senja' if start < DARK or name in FLASH else 'gelap'
    kw.setdefault('shadow', ((0, 0, -8), 46))
    kw.setdefault('rim', 2.0 if light == 'senja' else 1.0)   # wajah putih di siang cerah butuh rim lebih kuat
    kw.setdefault('sd', .12)
    return Shot(name, start, keys, light=light, **kw)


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

# Efek sintetis bawaan engine (dipakai juga untuk waktu hentakan kamera).
_SINTETIS = [(0.0, 'rumble'), (.35, 'crack'), (.8, 'crack'), (1.05, 'crack'), (1.8, 'crack'), (2.35, 'crack'),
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

PUNCH[:] = [a for a, c in _SINTETIS if c in ('crack', 'thump')]

# Efek suara pustaka (Freesound CC0, lihat sfx.md). Sintetis tetap untuk bunyi yang tidak ada di pustaka.
K = 'sfx/freesound/klip/'


def _sfx():
    out = [(a, c) for a, c in _SINTETIS if c not in ('crack',) and not (c == 'thump' and a in (8.05, 12.75))]
    out = [(a, c) for a, c in out if not (c == 'thump' and 41.0 < a < 42.2)]
    rng = np.random.default_rng(5)
    for i, (ts, who, kind, p) in enumerate(SHOTS):
        near = who == 'Raka'
        out.append((ts, K + f'tembak{1 + i % 3}.wav', .7 if near else float(rng.uniform(.38, .55))))
        if near:
            out.append((ts + .38, K + 'selongsong.wav', .3))
        hit = ts + .06
        if kind == 'bohlam':
            out.append((hit, K + 'bohlam.wav', .85))
        elif kind in ('panci', 'kaleng', 'koper', 'toren'):
            out.append((hit, K + 'panci.wav', .8 if kind == 'panci' else .55))
        elif kind in ('percik', 'motor') and i % 3 == 0:
            out.append((hit, K + 'pantul.wav', .45))
    out += [(11.4, K + 'motor_datang.wav', .6), (27.6, K + 'motor_kejar.wav', .55), (25.25, K + 'tepuk.wav', .55)]
    out += [(t + .02, K + 'cebur.wav', .75) for t in JATUH.values()]
    out.append((14.05, K + 'kaca.wav', .4))           # rak kerupuk & toples pecah
    return sorted(out, key=lambda c: c[0])


cues = _sfx()

shots = [
    # 0.0 "Di tengah baku tembak, Raka malah menembaki lampu pasar."  (menyapu rendah lalu naik, miring)
    shot('hook', 0, [(0, (-1.2, .7, 12.8), (-4.0, 1.4, 6.4), 54, -14),
                     (1.6, (.8, 1.4, 11.2), (-1.0, 2.0, 4.6), 46, -4),
                     (3.92, (2.8, 2.6, 8.8), (.4, 2.2, 1.0), 40, 9)]),
    # 3.9 "Soalnya, koper di tangannya diincar..."  dorong cepat lewat bahu Raka
    shot('koper', 3.92, [(3.92, (3.2, 2.2, 8.2), (.4, 1.5, 1.0), 48, 8),
                         (5.6, (1.6, 2.2, 5.6), (.3, 1.8, -12.0), 34, -3)]),
    # 5.6 "...lima orang bersenjata."  sudut rendah dari depan gerombolan, peluru ke arah kamera
    shot('lima', 5.6, [(5.6, (-2.6, .9, -8.4), (-.6, 2.3, -18.0), 60, 12),
                       (7.84, (2.4, 1.1, -8.8), (.6, 2.2, -18.5), 54, -8)], caption_y=.72),
    # 7.8 "Dor! Panci bakso bolong."  crash zoom
    shot('dor', 7.84, [(7.84, (4.2, 4.2, 3.8), PANCI + V(-.2, -.6, 0), 58, 12),
                       (8.6, (3.4, 3.7, 2.9), PANCI + V(-.2, -.6, 0), 40, 3),
                       (10.5, (2.6, 3.3, 2.2), PANCI + V(-.2, -.7, 0), 36, -4)]),
    # 10.5 "Raka meluncur di bawah gerobak."  kamera menempel rendah ikut meluncur
    shot('luncur', 10.5, [(10.5, (-5.8, .7, 4.6), (-2.6, .5, .4), 56, -10),
                          (11.4, (-1.4, .6, 5.0), (0, .5, .4), 52, 0),
                          (12.6, (5.2, 1.0, 4.2), (3.0, .9, .8), 46, 12)]),
    # 12.6 "Kerupuk beterbangan."  mengorbit kaleng
    shot('kerupuk', 12.6, [(12.6, (2.4, 2.0, 6.4), KERUPUK + V(.2, 1.6, -.2), 54, -8),
                           (13.5, (1.6, 2.6, 7.2), KERUPUK + V(-.2, 1.7, .6), 48, 2),
                           (14.36, (.6, 2.3, 7.8), KERUPUK + V(-.6, 1.7, 1.6), 50, 10)]),
    # 14.4 "Sari datang ngebut."  sudut sangat rendah, motor menerjang
    shot('sari', 14.36, [(14.36, (1.7, .5, 5.6), V(-.3, 1.0, 28.0), 44, 0),
                         (15.2, (1.9, .6, 5.3), V(-.3, 1.2, 18.0), 48, -5),
                         (15.95, (2.4, .9, 4.8), V(-.3, 1.6, 9.2), 58, -14)], caption_y=.72),
    # 16.0 "Rak! Kalau gelap, kita juga buta!"
    shot('rak', 15.95, [(15.95, (2.6, 2.6, 3.2), V(.2, 2.2, 8.6), 48, 6),
                        (17.3, (1.6, 2.5, 3.6), V(.2, 2.3, 8.6), 42, 0),
                        (18.56, (.8, 2.4, 4.2), V(.4, 2.3, 8.6), 38, -6)], caption_y=CLOSE),
    # 18.6 "Di seberang, Bos Kacamata menembak sambil berputar."  orbit berlawanan putaran
    shot('bos', 18.56, [(18.56, (3.4, 3.4, -15.6), V(.4, 2.0, -20.5), 44, 10),
                        (19.7, (2.0, 3.5, -15.2), V(.4, 2.0, -20.5), 40, 4),
                        (20.8, (-.6, 3.6, -15.2), V(.4, 1.9, -20.5), 38, -6),
                        (21.95, (-2.4, 3.8, -15.8), V(.4, 1.9, -20.5), 42, -12)], caption_y=CLOSE),
    # 22.0 "Anak buahnya kompak, semua berkacamata hitam."
    shot('anak', 21.95, [(21.95, (-4.8, 1.4, -9.2), V(-2.0, 2.0, -18.0), 54, -10),
                         (23.6, (-.4, 3.4, -8.0), V(.2, 2.0, -19.0), 54, 6),
                         (25.2, (4.2, 2.2, -8.8), V(2.4, 1.9, -19.0), 50, -8)]),
    # 25.3 "...malah tepuk tangan."
    shot('tepuk', 25.2, [(25.2, (-2.0, 2.0, -2.0), V(-6.4, 2.0, -6.2), 52, 8),
                         (27.05, (-3.0, 2.5, -2.0), V(-6.4, 1.9, -6.0), 40, -4)]),
    # 27.2 "Raka lompat ke boncengan."  rendah, ikut busur lompatan
    shot('lompat', 27.05, [(27.05, (4.8, 1.0, 4.2), V(1.4, 2.2, 8.4), 50, -10),
                           (27.9, (4.6, 1.6, 3.8), V(.8, 3.2, 7.8), 46, 0),
                           (28.66, (4.2, 2.4, 3.4), V(.0, 2.0, 7.2), 50, 12)]),
    # 28.7 "Lampu sate, pecah. Lampu durian, pecah."
    shot('kejar', 28.66, follow(M, 28.66, 32.4, ((3.6, 5.4, 6.6), (-3.4, 5.4, 6.2)), ((-1.0, 2.6, -7), (1.6, 2.6, -8)),
                                (54, 48), n=6, bank=(14., -14.))),
    # 32.4 "Lampu terakhir... dor!"  dorong ke lampu
    shot('tiang', 32.4, [(32.4, (2.4, 3.2, -12.2), POLE_LAMP + V(-.4, -3.5, 0), 56, 8),
                         (34.55, (1.6, 4.0, -13.8), POLE_LAMP + V(-.4, -2.2, 0), 42, -4)]),
    # 34.6 "Gelap total."
    shot('gelap', 34.55, [(34.55, (.6, 4.4, -8.0), V(.6, 1.2, -21.0), 54, -4),
                          (35.95, (.6, 4.0, -9.5), V(.8, 1.2, -21.0), 50, 4)]),
    # 36.0 "Anak buah Bos menembak ke segala arah."  kamera panik, miring kiri-kanan
    shot('acak', 35.95, [(35.95, (-2.4, 2.0, -11.4), V(-.6, 1.9, -19.5), 54, -10),
                         (36.8, (-1.0, 2.4, -11.8), V(-.2, 2.0, -19.6), 50, 8),
                         (37.6, (.4, 2.2, -12.0), V(.4, 1.8, -19.8), 48, -9),
                         (38.25, (1.4, 2.6, -12.4), V(.6, 1.8, -20.0), 50, 6)]),
    # 38.3 "Toren air bolong."
    shot('toren', 38.25, [(38.25, (-1.0, 2.6, -12.2), TOREN + V(.6, 5.4, .2), 56, 10),
                          (39.75, (-1.8, 2.8, -13.6), TOREN + V(.8, 4.2, .2), 46, -4)]),
    # 39.8 "Mereka saling tabrak dan nyebur ke kolam lele."
    shot('kolam', 39.75, [(39.75, (-1.2, 2.8, -15.0), V(1.6, 1.6, -21.4), 54, -8),
                          (41.0, (-.2, 3.4, -16.0), V(2.4, 1.2, -22.2), 48, 6),
                          (42.6, (.8, 4.0, -16.8), POND + V(-.6, .7, .2), 50, -3)]),
    # 42.7 "Tunggu. Kok Raka bisa lihat?"
    shot('tunggu', 42.6, [(42.6, (3.2, 2.2, -20.2), V(1.4, 2.1, -27.0), 46, 6),
                          (45.0, (2.2, 2.6, -22.0), V(1.4, 2.1, -27.0), 34, -3)], caption_y=CLOSE),
    # 45.1 "Dari awal, mata kirinya merem."  -- kilas balik tiga momen
    shot('fb1', 45.0, follow(R, 45.0, 45.9, ((4.4, 2.7, -1.8), (4.0, 2.7, -1.6)), ((0, 2.0, 0), (0, 2.0, 0)), (40, 36),
                             n=3, bank=(-6., 2.)), caption_y=CLOSE),
    shot('fb2', 45.9, follow(R, 45.9, 46.8, ((1.0, 2.6, 4.6), (.8, 2.5, 4.0)), ((0, 2.0, 0), (0, 2.1, 0)), (40, 36),
                             n=3, bank=(6., -2.)), caption_y=CLOSE),
    shot('fb3', 46.8, follow(R, 46.8, 47.7, ((.9, 2.6, -4.6), (.6, 2.5, -3.8)), ((0, 2.2, 0), (0, 2.3, 0)), (40, 34),
                             n=3, bank=(-5., 3.)), caption_y=CLOSE),
    # 47.8 "Mata butuh waktu buat terbiasa gelap."
    shot('mata', 47.7, [(47.7, (2.0, 2.4, -19.0), V(5.3, 1.0, -24.0), 48, -6),
                        (50.1, (3.0, 2.6, -20.4), V(5.3, 1.0, -24.0), 38, 4)]),
    # 50.8 "Kayak masuk bioskop telat: menit pertama, semua hitam."
    shot('bioskop', 50.1, [(50.1, C + V(5.5, 3.6, -9.6), C + V(5.6, 2.6, 9.0), 40, 0),
                           (53.7, C + V(5.5, 3.3, -8.6), C + V(5.6, 2.2, 3.0), 40, 0)], light='gelap'),
    # 53.8 "Mata yang merem sudah siap."  sudut rendah, pistol diputar
    shot('siap', 53.7, [(53.7, (2.6, 1.6, -21.6), V(1.4, 2.3, -27.0), 42, 8),
                        (55.7, (2.0, 2.0, -22.8), V(1.4, 2.4, -27.0), 32, -2)], caption_y=CLOSE),
    # 55.8 "Kacamata hitam? Malah bikin makin buta."
    shot('kacamata', 55.7, [(55.7, (1.4, 3.0, -18.8), V(5.4, 1.0, -24.0), 50, -8),
                            (57.2, (2.2, 2.6, -19.2), V(5.3, 1.0, -24.0), 44, 2),
                            (58.65, (3.0, 2.4, -19.8), V(5.3, 1.0, -24.0), 38, 8)]),
    # 59.0 "Raka melek, lalu memungut kacamata Bos dari kolam."
    shot('melek', 58.65, [(58.65, (1.6, 2.8, -21.6), V(1.6, 2.1, -27.0), 38, -4),
                          (60.4, (4.2, 2.6, -20.6), V(3.0, .6, -25.0), 52, 6),
                          (62.1, (3.8, 2.8, -20.6), V(2.7, 1.4, -25.0), 46, -2)]),
    # 62.2 "Nah. Sekarang baru keren."  pahlawan: rendah, dorong pelan
    shot('keren', 62.1, [(62.1, (2.6, 1.6, -20.6), P1 + V(0, 2.0, 0), 42, -6),
                         (LENGTH, (1.4, 2.0, -21.4), P1 + V(0, 2.1, 0), 32, 4)], caption_y=CLOSE),
]

scene = Scene(length=LENGTH, shots=shots, world=pasar.world, animate=animate, cast=CAST, cues=cues,
              audio_start=0, music=.45, shader=pasar.shader())
