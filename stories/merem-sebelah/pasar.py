"""Merem Sebelah: dunia pasar malam. Satuan dunia = lebar kepala tokoh engine.

Lorong pasar membujur sepanjang sumbu Z: pintu masuk di +Z (tempat Sari datang),
gerombolan Bos di -Z (dekat toren dan kolam lele). Lantai tidak punya geometri:
geometri statis dicerminkan di bawah y=0 dan shader melukisnya sebagai aspal basah.

Material 150-199 dilukis oleh pasar.glsl. Untuk bohlam, jendela dan lampu, nilai
variasi `c` berisi detik saat lampu itu mati, jadi pantulan ikut padam bersamaan.
"""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from engine.core import V, rot, roll, tilt, up, eye3
from engine.export import _font

# Detik dari rekaman (words.json). Semua lampu yang dipecah ada di sini.
HIDUP = 999.
PADAM = 33.817          # "dor!" lampu terakhir
SATE = 29.84            # "pecah" pertama
DURIAN = 31.60          # "pecah" kedua
HOOK = (0.80, 2.70, 2.95)   # "tembak", "lampu", "pasar"
SARI_LAMPU = 16.92      # Raka menembak satu lampu lagi saat Sari bicara
MATI = None             # diisi di bawah: daftar detik padam, material bohlam = 200 + indeks


def lampk(death):
    """Material bohlam untuk detik padam tertentu (shader membaca MATI[k-200])."""
    return 200 + MATI.index(death)

BAKSO = V(0, 0, 0)              # gerobak, sumbu panjang sepanjang Z
PANCI = V(0, 2.72, -.85)
KERUPUK = V(4.55, 0, .35)
POND = V(5.6, 0, -23.8)         # pusat kolam lele
POND_HALF = (2.2, 1.8)
POND_Y = .62
TOREN = V(-8.4, 0, -19.6)
TOREN_TANK = TOREN + up * 7.6
POLE = V(-4.7, 0, -25.4)        # tiang lampu terakhir
POLE_LAMP = POLE + V(1.55, 8.55, 0)
LAMPU_SATE = V(-4.7, 3.55, -6.2)
LAMPU_DURIAN = V(4.7, 3.55, -12.2)
BANNER_Z = -12.6
MATI = [PADAM, SATE, DURIAN, *HOOK, SARI_LAMPU]
CINEMA = V(300, 0, 0)
SCREEN = CINEMA + V(0, 6.2, -14)


@lru_cache(None)
def lettering(text, resolution=82):
    font = _font(resolution)
    l, t, r, b = font.getbbox(text)
    canvas = Image.new('L', (r - l, b - t))
    ImageDraw.Draw(canvas).text((-l, -t), text, font=font, fill=255)
    bits = np.pad(np.asarray(canvas) > 114, ((0, 0), (1, 1)))
    y, x = np.where(bits[:, :-1] != bits[:, 1:])
    return [(a / (r - l) - .5, z / (r - l) - .5, .5 - j / (b - t), .5 - (j + 1) / (b - t))
            for a, z, j in zip(x[::2], x[1::2], y[::2])]


def label(m, text, p, w, h, k=183, R=eye3, c=0.):
    """Huruf sebagai quad nyata di dunia (ikut dipantulkan)."""
    runs = np.array(lettering(text))
    l, r, t, b = runs.T
    q = np.zeros((len(l), 4, 3))
    q[:, :, 0] = np.array([l, r, l, r]).T * w
    q[:, :, 1] = np.array([b, b, t, t]).T * h
    q = q @ R.T + p
    data = np.zeros((len(l) * 4, 11), 'f4')
    data[:, :3] = q.reshape(-1, 3)
    data[:, 3:6] = R[:, 2]
    data[:, 9] = k
    data[:, 10] = c
    m.v.append(data)
    m.i.append((m.count + 4 * np.arange(len(l), dtype='i4')[:, None] +
                np.array([0, 1, 2, 1, 3, 2], dtype='i4')).ravel())
    m.count += len(data)


# ---------------------------------------------------------------- lampu
def _strands():
    """Untaian bohlam zig-zag di atas lorong. Mengembalikan daftar (titik, kabel)."""
    out = []
    for i, z in enumerate(np.arange(27., -33., -3.6)):
        s = 1 if i % 2 else -1
        a, b = V(-5.1 * s, 5.35, z), V(5.1 * s, 5.35, z - 1.8)
        out.append((a, b))
    return out


def _sag(a, b, u):
    return a + (b - a) * u - up * .62 * np.sin(np.pi * u)


@lru_cache(None)
def bulbs():
    """Semua bohlam untaian: array N×4 (x, y, z, detik padam)."""
    pts = []
    for a, b in _strands():
        for u in np.linspace(.08, .92, 8):
            p = _sag(a, b, u) - up * .17
            z = p[2]
            if -9.5 < z < -2.5:
                death = SATE
            elif -15.5 < z <= -9.5:
                death = DURIAN
            else:
                death = PADAM
            pts.append([*p, death])
    pts = np.array(pts)
    # Tiga bohlam untuk hook dan satu untuk dialog Sari, dipilih dari untaian nyata.
    for target, death in ((V(-1.3, 4.6, 6.0), HOOK[0]), (V(.4, 4.6, 4.4), HOOK[1]),
                          (V(1.9, 4.6, 3.1), HOOK[2]), (V(-.8, 4.6, 11.2), SARI_LAMPU)):
        j = np.argmin(np.linalg.norm(pts[:, :3] - target, axis=1) + 99 * (pts[:, 3] < PADAM))
        pts[j, 3] = death
    return pts


def bulb_at(death):
    """Posisi bohlam yang padam pada detik itu (untuk dibidik)."""
    pts = bulbs()
    j = np.argmin(np.abs(pts[:, 3] - death))
    return V(*pts[j, :3])


def glow_sources():
    """Sumber cahaya hangat untuk shader: (posisi, detik padam, kekuatan)."""
    src = []
    for a, b in _strands():
        mid = _sag(a, b, .5) - up * .3
        zone = SATE if -9.5 < mid[2] < -2.5 else DURIAN if -15.5 < mid[2] <= -9.5 else PADAM
        src.append((mid, zone, .62))
    src += [(LAMPU_SATE, SATE, 1.05), (LAMPU_DURIAN, DURIAN, 1.05), (POLE_LAMP - up * .4, PADAM, 1.5)]
    for z in (18., 9., -1., -18., -28.):
        for s in (-1, 1):
            src.append((V(5.0 * s, 3.4, z), PADAM, .55))
    return src


def shader():
    src = glow_sources()
    body = ",\n    ".join(f"vec4({p[0]:.3f},{p[1]:.3f},{p[2]:.3f},{d:.3f})" for p, d, _ in src)
    power = ",".join(f"{k:.3f}" for _, _, k in src)
    head = (f"const int NGLOW={len(src)};\nconst vec4 GLOW[NGLOW]=vec4[](\n    {body});\n"
            f"const float GLOWK[NGLOW]=float[]({power});\n")
    here = Path(__file__).parent
    return head + (here / 'pasar.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')


# ---------------------------------------------------------------- bangunan
def lapak(m, side, z, roof, goods, width=3.6, death=PADAM, sign=None, sign_k=183):
    """Lapak terpal. side -1 = kiri (x<0), +1 = kanan. Depan lapak menghadap lorong."""
    x0 = 6.7 * side
    front = 5.0 * side
    R = rot(-pi / 2 * side)          # sumbu Z lokal menghadap lorong

    def at(x, y, zz):                 # x = sepanjang lorong, zz = ke arah lorong
        return V(x0, 0, z) + R @ V(x, y, zz)

    for x in (-width / 2, width / 2):
        for d in (-1.55, 1.55):
            m.rod(at(x, 0, d), at(x, 3.95 + .35 * (d > 0), d), .06, 156, .3)
    # Atap terpal miring dengan rumbai bergelombang.
    m.box(at(0, 4.25, 0), (width + .5, .07, 3.6), roof, 0., R=R @ tilt(-.1))
    for i in range(int(width / .45) + 2):
        xx = -width / 2 - .2 + i * .45
        m.box(at(xx, 4.27, 1.83), (.42, .5 + .08 * (i % 2), .05), roof if i % 2 else 159, R=R)
    # Meja kayu, rok kain dan rak.
    m.box(at(0, 1.05, .9), (width - .2, .14, 1.3), 155, .4, R=R)
    m.box(at(0, .52, 1.52), (width - .2, 1.0, .06), roof, 1., R=R)
    m.box(at(0, 1.5, -1.45), (width, 3.0, .08), 169, .2, R=R)
    m.box(at(0, 2.2, -1.1), (width - .3, .09, .62), 155, .7, R=R)
    if sign:
        m.box(at(0, 3.55, 1.55), (width - .3, .62, .05), 159, 0., R=R)
        label(m, sign, at(0, 3.55, 1.59), width - .6, .5, sign_k, R)
    # Bohlam gantung kecil per lapak.
    b = at(.2, 3.45, .6)
    m.rod(b + up * .5, b, .012, 186)
    m.ball(b, .13, lampk(death))
    g = goods
    rng = np.random.default_rng(int(abs(z) * 7 + side * 3 + 11))
    if g == 'jeruk':
        for i in range(30):
            m.ball(at(rng.uniform(-1.4, 1.4), 1.25 + .1 * (i // 12), rng.uniform(.4, 1.4)), .15, 160, rng.uniform())
    elif g == 'durian':
        for i in range(10):
            p = at(-1.3 + .3 * i, 1.4, rng.uniform(.5, 1.3))
            m.ball(p, (.3, .34, .3), 161, .3)
            for j in range(9):
                d = V(cos(j * 2.4), .6 * sin(j * 1.7), sin(j * 2.4))
                m.rod(p + d * .25, p + d * .42, .035, 161, .7, n=5)
    elif g == 'mainan':
        for i in range(8):
            p = at(-1.4 + .4 * i, 1.4, 1.0)
            m.box(p, (.25, .3, .25), 230 + i % 5)
        for i in range(9):
            p = at(-1.4 + .35 * i, 4.9 + .3 * sin(i * 3), 1.0 + .2 * cos(i))
            m.rod(at(-1.4 + .35 * i, 1.3, 1.0), p, .01, 186)
            m.ball(p, (.28, .34, .28), 230 + (i + 2) % 5)
    elif g == 'baju':
        for i in range(7):
            m.box(at(-1.5 + .5 * i, 2.7, 1.2), (.42, 1.1, .04), 230 + (i + 4) % 5, R=R @ roll(.04 * sin(i)))
    elif g == 'sate':
        m.box(at(-.3, 1.32, 1.05), (2.2, .32, .55), 156, .1, R=R)          # panggangan
        m.box(at(-.3, 1.5, 1.05), (2.05, .06, .45), 178, .6, R=R)          # bara
        for i in range(14):
            m.rod(at(-1.25 + .15 * i, 1.58, .75), at(-1.25 + .15 * i, 1.6, 1.4), .02, 155, .9, n=5)
            for j in range(4):
                m.ball(at(-1.25 + .15 * i, 1.62, .9 + .13 * j), .055, 189, .5)
    elif g == 'kosong':
        for i in range(4):
            m.box(at(-1.2 + .8 * i, 1.32, 1.0), (.45, .4, .45), 155, .6, R=R)


def gerobak(m):
    """Gerobak bakso, panjang sepanjang Z, dasar cukup tinggi untuk diluncuri."""
    o = BAKSO
    for x in (-.78, .78):
        for z in (-1.55, 1.55):
            m.rod(o + V(x, 1.2, z), o + V(x, 3.85, z), .05, 156, .5)
    m.box(o + V(0, 1.75, 0), (1.7, 1.05, 3.3), 159, .3)
    m.box(o + V(0, 2.3, 0), (1.85, .08, 3.45), 155, .6)
    m.box(o + V(0, 1.75, 0), (1.72, .9, 3.0), 157, .6)
    for s in (-1, 1):
        m.box(o + V(.87 * s, 1.85, 0), (.02, .55, 2.6), 151, 0.)
        label(m, "BAKSO", o + V(.885 * s, 1.85, 0), 2.2, .48, 159, rot(pi / 2 * s), 0.)
    m.box(o + V(0, 3.95, 0), (2.0, .06, 3.7), 151, 1., R=tilt(.05))
    m.box(o + V(0, 3.0, -1.6), (1.6, 1.2, .04), 157, .9)              # kaca etalase
    for z in (-1.5, 1.5):
        m.shape(o + V(.0, 0, z), [.68, .68], [0, .001], 156)          # bayangan roda
        m.ball(o + V(.92, .62, z), (.09, .6, .6), 156, .2)
        m.ball(o + V(-.92, .62, z), (.09, .6, .6), 156, .2)
        m.ball(o + V(.97, .62, z), (.03, .3, .3), 157, .7)
        m.ball(o + V(-.97, .62, z), (.03, .3, .3), 157, .7)
        m.rod(o + V(-.95, .62, z), o + V(.95, .62, z), .05, 156)
    m.rod(o + V(-.6, 2.0, 1.65), o + V(-.6, 2.0, 2.7), .045, 155, .6)
    m.rod(o + V(.6, 2.0, 1.65), o + V(.6, 2.0, 2.7), .045, 155, .6)
    m.shape(PANCI - up * .42, [.44, .45, .45, .4, .01], [0, .02, .62, .66, .7], 157, .95)
    m.shape(o + V(0, 2.34, .7), [.34, .35, .3, .01], [0, .4, .46, .5], 157, .8)
    for i in range(6):
        m.ball(o + V(-.3 + .12 * i, 2.42, 1.3), (.09, .12, .09), 159, .8)


def rumah(m, x, z, w, h, d, seed):
    """Rumah kampung menghadap lorong. d = kedalaman (sumbu X), w = lebar (sumbu Z)."""
    rng = np.random.default_rng(seed)
    o = V(x, 0, z)
    s = 1. if x > 0 else -1.
    m.box(o + up * h / 2, (d, h, w), 169, rng.uniform())
    for k in (-1, 1):
        m.box(o + V(k * d / 4, h + .5, 0), (d / 2 + .9, .14, w + .5), 170, rng.uniform(), R=roll(-k * .42))
    front = x - s * (d / 2 + .03)
    for i in range(max(1, int(w // 2.3))):
        for j in range(max(1, int((h - 1) // 2.6))):
            p = V(front, 1.7 + j * 2.6, z - w / 2 + 1.25 + i * 2.3)
            lit = rng.uniform() < .6
            m.box(p, (.06, .95, .75), 192 if lit else 156)
    if rng.uniform() < .5:
        p = o + V(0, h + 1.3, rng.uniform(-w / 3, w / 3))
        m.rod(p, p + up * 2.6, .03, 156)
        m.rod(p + up * 2.2 + V(0, 0, -.6), p + up * 2.2 + V(0, 0, .6), .02, 156)
    if rng.uniform() < .45:
        p = o + V(rng.uniform(-d / 4, d / 4), h + .6, rng.uniform(-w / 3, w / 3))
        m.shape(p, [.5, .52, .5, .01], [0, .1, 1.1, 1.25], 236)


def toren(m):
    o = TOREN
    for dx in (-1.1, 1.1):
        for dz in (-1.1, 1.1):
            m.rod(o + V(dx, 0, dz), o + V(dx * .8, 6.4, dz * .8), .09, 156, .3)
    for y in (2.2, 4.3):
        for a, b in ((V(-1, y, -1), V(1, y, -1)), (V(1, y, -1), V(1, y, 1)),
                     (V(1, y, 1), V(-1, y, 1)), (V(-1, y, 1), V(-1, y, -1))):
            m.rod(o + a * V(1.05, 1, 1.05), o + b * V(1.05, 1, 1.05), .05, 156, .3)
    m.box(o + up * 6.45, (2.4, .15, 2.4), 156, .4)
    m.shape(o + up * 6.5, [1.25, 1.3, 1.32, 1.3, 1.1, .5, .01], [0, .1, 1.0, 2.0, 2.3, 2.45, 2.5], 171, .6)
    for y in np.arange(.4, 6.4, .5):
        m.rod(o + V(1.25, y, -.25), o + V(1.25, y, .25), .025, 156)


def kolam(m):
    o = POND
    hx, hz = POND_HALF
    for s in (-1, 1):
        m.box(o + V(s * (hx + .2), .45, 0), (.4, .9, 2 * hz + .8), 169, .9)
        m.box(o + V(0, .45, s * (hz + .2)), (2 * hx + .8, .9, .4), 169, .9)
    m.box(o + V(0, POND_Y - .05, 0), (2 * hx, .1, 2 * hz), 167, 0.)
    board = o + V(0, 3.1, -hz - .5)
    m.rod(board + V(-1.6, -3.1, 0), board + V(-1.6, .6, 0), .07, 155)
    m.rod(board + V(1.6, -3.1, 0), board + V(1.6, .6, 0), .07, 155)
    m.box(board, (3.8, 1.25, .08), 184, 0.)
    label(m, "PANCING LELE", board + V(0, .22, .05), 3.4, .55, 183)
    label(m, "10RB", board + V(0, -.36, .05), 1.4, .42, 151)
    for i in range(3):
        m.rod(o + V(-hx + .4 + 1.2 * i, .9, hz + .25), o + V(-hx + .9 + 1.2 * i, 3.2, hz + 1.3), .018, 155, .4, n=5)


def banner(m):
    p = V(0, 6.1, BANNER_Z)
    m.rod(V(-5.2, 0, BANNER_Z), V(-5.2, 7.0, BANNER_Z), .07, 156)
    m.rod(V(5.2, 0, BANNER_Z), V(5.2, 7.0, BANNER_Z), .07, 156)
    m.box(p, (9.6, 1.35, .04), 184, 0.)
    for s in (-1, 1):
        label(m, "DISKON 50%", p + V(0, 0, .03 * s), 8.2, 1.0, 151, rot(0 if s > 0 else pi))
    q = V(0, 6.6, 25.)
    for s in (-1, 1):
        m.rod(V(5.4 * s, 0, 25.), V(5.4 * s, 7.6, 25.), .12, 156, .5)
    m.box(q + up * .6, (11.4, 1.5, .1), 153, 0.)
    for s in (-1, 1):
        label(m, "PASAR MALAM", q + V(0, .6, .06 * s), 9.4, 1.1, 159, rot(0 if s > 0 else pi))


def tiang(m):
    m.rod(POLE, POLE + up * 8.9, .12, 156, .4)
    m.rod(POLE + up * 8.7, POLE_LAMP + up * .25, .08, 156, .4)
    m.box(POLE_LAMP + up * .25, (1.0, .18, .55), 156, .3)
    m.ball(POLE_LAMP, (.36, .26, .3), lampk(PADAM))
    m.ball(LAMPU_SATE, .2, lampk(SATE))
    m.rod(LAMPU_SATE, LAMPU_SATE + up * .7, .014, 186)
    m.ball(LAMPU_DURIAN, .2, lampk(DURIAN))
    m.rod(LAMPU_DURIAN, LAMPU_DURIAN + up * .7, .014, 186)
    # Tiang darurat di ujung lorong: lampu merah-biru mulai berkedip di akhir.
    for s in (-1, 1):
        p = V(3.8 * s, 0, -37.5)
        m.rod(p, p + up * 3.4, .08, 156)
        m.box(p + up * 3.5, (1.1, .3, .4), 239 if s < 0 else 180)
    m.box(V(0, 1.1, -37.5), (8.5, .5, .25), 159, 0.)
    for i in range(8):
        m.box(V(-3.8 + 1.08 * i, 1.1, -37.36), (.5, .5, .03), 151, 0.)


def strands(m):
    for a, b in _strands():
        u = np.linspace(0, 1, 13)
        pts = [_sag(a, b, x) for x in u]
        for p, q in zip(pts, pts[1:]):
            m.rod(p, q, .016, 186, n=5)
    for x, y, z, death in bulbs():
        p = V(x, y, z)
        m.rod(p + up * .17, p + up * .05, .03, 156, n=6)
        m.ball(p, (.09, .115, .09), lampk(death), n=10, m=7)


def perabot(m):
    rng = np.random.default_rng(5)
    # Kursi plastik, galon, kerat dan motor parkir di tepi lorong.
    for i, z in enumerate(np.arange(20., -30., -5.3)):
        s = 1 if i % 2 else -1
        p = V(4.35 * s, 0, z + rng.uniform(-1, 1))
        if i % 3 == 0:
            m.box(p + up * .9, (.8, .08, .8), 151 if i % 2 else 153, 0.)
            for dx in (-.35, .35):
                for dz in (-.35, .35):
                    m.rod(p + V(dx, 0, dz), p + V(dx, .9, dz), .03, 151 if i % 2 else 153)
            m.box(p + V(0, 1.4, -.38 * s), (.8, .9, .06), 151 if i % 2 else 153, 0.)
        elif i % 3 == 1:
            for j in range(2):
                m.box(p + V(0, .35 + .7 * j, 0), (.9, .66, .7), 155, .2 + .3 * j)
            m.shape(p + up * 1.4, [.26, .3, .3, .12, .09], [0, .1, .8, 1.0, 1.1], 153, .8)
        else:
            moped(m, p + V(-.6 * s, 0, 0), pi / 2 + .3 * s, 237, static=True)
    # Kabel melintang tinggi dan tiang listrik.
    for z in (14., -4., -22.):
        for s in (-1, 1):
            m.rod(V(9.6 * s, 0, z), V(9.6 * s, 9.5, z), .1, 156, .2)
        for h in (8.6, 8.9, 9.2):
            for k in range(8):
                a, b = V(-9.6 + 2.4 * k, h, z), V(-9.6 + 2.4 * (k + 1), h, z)
                m.rod(a - up * .3 * sin(k / 8 * pi), b - up * .3 * sin((k + 1) / 8 * pi), .012, 186, n=4)


def moped(m, o, yaw, color=172, static=False, steer=0., spin=0.):
    """Motor bebek sederhana. Pusat di tanah antara roda, menghadap +Z lokal."""
    R = rot(yaw)

    def at(x, y, z):
        return o + R @ V(x, y, z)

    for z in (-1.15, 1.2):
        W = R @ (rot(steer) if z > 0 else eye3)
        c = at(0, .55, z)
        m.ball(c, (.16, .55, .55), 156, .15, R=W)
        m.ball(c, (.17, .3, .3), 157, .8, R=W @ tilt(spin))
        for j in range(3):
            m.rod(c - W @ (tilt(spin + j * 2.1) @ V(0, .3, 0)), c + W @ (tilt(spin + j * 2.1) @ V(0, .3, 0)),
                  .02, 157, n=5)
    m.box(at(0, 1.05, -.15), (.5, .55, 1.6), color, R=R)
    m.box(at(0, 1.42, -.55), (.48, .14, 1.25), 156, .2, R=R)                  # jok
    m.box(at(0, 1.25, .75), (.42, .9, .35), color, R=R @ tilt(-.35))
    m.rod(at(0, .55, 1.2), at(0, 1.75, .95), .05, 157, .7)
    W = R @ rot(steer)
    m.rod(o + R @ V(0, 1.85, .9) + W @ V(-.55, 0, 0), o + R @ V(0, 1.85, .9) + W @ V(.55, 0, 0), .04, 156)
    m.box(at(0, 1.7, 1.08), (.32, .28, .2), color, R=R)
    m.ball(at(0, 1.68, 1.2), (.12, .12, .05), 191 if not static else 157, .0 if not static else .9, R=R)
    m.ball(at(0, 1.25, -1.35), (.1, .07, .05), 179, 0., R=R)
    m.rod(at(.2, .5, -.6), at(.2, .55, -1.4), .05, 157, .8)
    return at


def bioskop(m):
    """Set bioskop untuk analogi. Terpisah jauh dari pasar."""
    o = CINEMA
    m.box(o + V(0, 5, 16), (24, 12, .2), 199, 0.)
    m.box(o + V(0, 5, -15), (26, 14, .2), 199, 0.)
    for s in (-1, 1):
        m.box(o + V(12 * s, 5, 0), (.2, 12, 34), 199, 0.)
    m.box(SCREEN, (17, 7, .1), 181, 0.)
    m.box(o + V(0, 11, 0), (24.4, .2, 32), 199, 0.)     # plafon
    for r in range(6):
        y = .3 * r
        z = -6 + 2.0 * r
        m.box(o + V(0, y / 2, z + .5), (22, y + .02, 2.0), 199, .5)
        for i in range(10):
            x = -9 + 1.9 * i
            if abs(x - 5.6) < .9:
                continue
            p = o + V(x, y, z)
            m.box(p + up * .7, (1.5, .3, 1.2), 182, 0.)
            m.box(p + V(0, 1.4, .55), (1.5, 1.6, .25), 182, 0.)
            if (r * 7 + i * 3) % 4:
                m.ball(p + V(0, 2.7, .2), (.42, .48, .42), 199, .3)


def world(m):
    rng = np.random.default_rng(42)
    kiri = [(20., 152, 'kosong', None), (13., 154, 'baju', None), (3.6, 153, 'mainan', 'MAINAN'),
            (-6.2, 151, 'sate', 'SATE MADURA'), (-14., 154, 'kosong', None), (-29., 151, 'jeruk', None)]
    kanan = [(19., 151, 'jeruk', None), (12.5, 153, 'kosong', None), (5.2, 152, 'kosong', 'KERUPUK'),
             (-2.5, 154, 'jeruk', 'BUAH SEGAR'), (-12.2, 152, 'durian', 'DURIAN'), (-31., 153, 'kosong', None)]
    for side, row in ((-1, kiri), (1, kanan)):
        for z, roof, goods, sign in row:
            death = SATE if -9.5 < z < -2.5 else DURIAN if -15.5 < z <= -9.5 else PADAM
            lapak(m, side, z, roof, goods, death=death, sign=sign)
    gerobak(m)
    toren(m)
    kolam(m)
    banner(m)
    tiang(m)
    strands(m)
    perabot(m)
    for side in (-1, 1):
        for i, z in enumerate(np.arange(30., -48., -7.)):
            w = rng.uniform(5, 7)
            rumah(m, side * rng.uniform(13.5, 15.0), z, w, rng.uniform(5.5, 9.5), 5.5, i * 2 + (side > 0))
        for i, z in enumerate(np.arange(40., -70., -9.)):
            rumah(m, side * rng.uniform(25, 34), z + rng.uniform(-2, 2), 7.5, rng.uniform(6, 13), 7, 50 + i * 2 + (side > 0))
    for i in range(9):
        rumah(m, rng.uniform(-30, 30), -62 - rng.uniform(0, 12), 9, rng.uniform(7, 15), 8, 90 + i)
    # Menara BTS di kejauhan dengan lampu merah berkedip.
    b = V(-34, 0, -78)
    for k in range(12):
        y0, y1 = k * 4.2, (k + 1) * 4.2
        r0, r1 = 3.2 * (1 - y0 / 55), 3.2 * (1 - y1 / 55)
        for a in range(3):
            u = a * 2 * pi / 3
            m.rod(b + V(r0 * cos(u), y0, r0 * sin(u)), b + V(r1 * cos(u), y1, r1 * sin(u)), .12, 156, .1, n=5)
            m.rod(b + V(r0 * cos(u), y0, r0 * sin(u)), b + V(r1 * cos(u + 2.1), y1, r1 * sin(u + 2.1)), .05, 156, .1, n=4)
    m.ball(b + up * 50.6, .6, 238)
    bioskop(m)
    # Pantulan aspal basah: cerminkan semua geometri statis pasar (bukan bioskop).
    vertices, indices = m.pack()
    keep = ~((vertices[:, 0] > 250) & (vertices[:, 0] < 350))
    faces = indices.reshape(-1, 3)
    faces = faces[keep[faces].all(1)]
    vertices = vertices.copy()
    vertices[:, 1] *= -1
    vertices[:, 4] *= -1
    vertices[:, 9] += 300
    m.v.append(vertices)
    m.i.append(faces.ravel() + m.count)
    m.count += len(vertices)
    # Kotak langit hanya di bawah tanah: di mana tak ada pantulan, aspal memantulkan langit.
    lo, hi = V(-45, -6.5, -72), V(45, 0, 45)
    corners = [V(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    for quad in ((0, 1, 4, 5), (0, 2, 1, 3), (4, 5, 6, 7), (0, 4, 2, 6), (1, 3, 5, 7)):
        a, b, c, d = (corners[i] for i in quad)
        m.add(np.stack([np.stack([a, b]), np.stack([c, d])]), 380, closed=False)
