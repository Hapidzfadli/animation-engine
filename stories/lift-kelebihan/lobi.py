"""Lobi gedung, kabin lift, dan ruang sains (lorong lift tembus pandang). Satuan = lebar kepala tokoh.

Lift di z<0 menghadap +Z, lobi z 0..19, jalan raya di luar fasad kaca. Ruang sains di x=80.
"""
from math import pi, sin, cos
from pathlib import Path

import numpy as np

from engine.core import V, rot, roll, tilt, up, eye3
from bahan import (BETON, KAYU, BESI, KROM, EMAS, KREM, HITAM, MERAH, DAUN, TANAH, KACA, TULIS, KUNING, KABEL,
                   label, fit, rbox, mobil)

MARMER, PANEL, KARPET, TOSKA, BAJA, BATA, BAHAYA, AIR, ABU = 150, 140, 141, 142, 143, 144, 145, 146, 147
KX, KY, KZ = 2.8, 5.3, -3.75                    # setengah lebar, tinggi, dinding belakang kabin
BUKA = 2.5                                       # setengah lebar pintu
SC = V(80, 0, 0)
LAMPU = [V(x, 6.9, z) for z in (5., 12.) for x in (-3.6, 3.6)]
BALIK = rot(pi)


def plang(m, p, R, teks, w, h, k=KREM, kt=TULIS, bingkai=None, r=.06):
    if bingkai is not None:
        rbox(m, p - R @ V(0, 0, .03), (w + .14, h + .14, .08), bingkai, R=R, r=r)
    rbox(m, p, (w, h, .1), k, R=R, r=r)
    fit(m, teks, p + R @ V(0, 0, .065), w * .86, h * .66, kt, R)


def pot(m, p, s=1., seed=0):
    rng = np.random.default_rng(seed)
    m.shape(p, [.3 * s, .42 * s, .46 * s, .42 * s, .02], [0, .62 * s, .72 * s, .74 * s, .68 * s], 230 + seed % 5, n=21)
    for j in range(11):
        a = j * 2.4 + seed
        q = p + V(.62 * cos(a), 1.5 + .75 * rng.uniform(), .62 * sin(a)) * s
        m.rod(p + up * .6 * s, q, .03 * s, DAUN, n=5)
        m.ball(q, V(.36, .1, .2) * s, DAUN, rng.uniform(), R=rot(a) @ roll(.6), n=11, m=7)


def kabin(m, c, hide=(), papan=True, sains=False):
    """Kabin lift dengan titik tengah ambang pintu di c."""
    def at(x, y, z):
        return c + V(x, y, z)
    s = float(c[1])                                             # panel ikut naik bersama kabin
    zc = KZ / 2
    m.box(at(0, -.12, zc), (2 * KX, .24, -KZ), KARPET)
    m.box(at(0, -.02, -.06), (2 * BUKA + .5, .06, .22), KROM)
    if 'belakang' not in hide:
        m.box(at(0, KY / 2, KZ - .1), (2 * KX + .4, KY, .2), PANEL, s)
        m.rod(at(-KX + .3, 1.75, KZ + .22), at(KX - .3, 1.75, KZ + .22), .07, EMAS, n=11)
        for x in (-2.1, 0, 2.1):
            m.rod(at(x, 1.75, KZ), at(x, 1.75, KZ + .22), .05, EMAS, n=7)
        if papan:
            plang(m, at(0, 4.72, KZ + .08), eye3, 'MAKS 8 ORANG', 3.0, .55, KREM, MERAH, EMAS)
    for d in (-1, 1):
        if ('kiri', 'kanan')[d > 0] in hide:
            continue
        m.box(at(d * (KX + .1), KY / 2, zc), (.2, KY, -KZ), PANEL, s)
        m.rod(at(d * (KX - .2), 1.75, KZ + .3), at(d * (KX - .2), 1.75, -.7), .07, EMAS, n=11)
    if 'kanan' not in hide:                                     # papan tombol
        A = rot(-pi / 2)
        rbox(m, at(KX - .04, 2.75, -.62), (.75, 1.9, .1), BAJA, R=A, r=.05)
        for j in range(6):
            q = at(KX - .11, 2.1 + .3 * (j // 2) * 1.35, -.45 - .34 * (j % 2))
            m.ball(q, (.05, .13, .13), 199 if j != 2 else 207)
            label(m, str(j + 1), q + V(-.06, 0, 0), .1, None, TULIS, A)
    if 'atap' not in hide:
        m.box(at(0, KY + .1, zc), (2 * KX + .4, .2, -KZ + .2), KREM)
        rbox(m, at(0, KY - .06, zc), (3.6, .12, 2.2), 199, r=.05)
        m.ball(at(-2.2, KY - .1, -.5), (.2, .16, .2), 197)       # lampu alarm
    if sains:
        for d in (-1, 1):
            m.rod(at(d * (KX + .15), -.2, .05), at(d * (KX + .15), KY + .2, .05), .12, KUNING, n=9)
        m.rod(at(-KX - .15, KY + .2, .05), at(KX + .15, KY + .2, .05), .14, KUNING, n=9)
        rbox(m, at(0, -.32, zc), (2 * KX + .5, .26, -KZ + .3), KUNING, r=.08)


def pintu(m, buka, dx=0.):
    """buka 0 = rapat, 1 = terbuka penuh."""
    for d in (-1, 1):
        x = d * (BUKA / 2 + buka * BUKA * .985) + dx
        m.box(V(x, 2.5, .16), (BUKA, 5.0, .12), BAJA)
        m.box(V(x - d * (BUKA / 2 - .04), 2.5, .16), (.09, 5.0, .17), HITAM)
        rbox(m, V(x, 2.6, .23), (BUKA * .7, 3.9, .05), BAJA, r=.02)


def dinding_lift(m):
    H = 9.5
    for x0, x1 in ((-9.5, -7.9), (-4.7, -BUKA), (BUKA, 4.7), (7.9, 9.5)):
        m.box(V((x0 + x1) / 2, H / 2, .5), (x1 - x0, H, .4), TOSKA)
    for x0, x1 in ((-7.9, -4.7), (-BUKA, BUKA), (4.7, 7.9)):
        m.box(V((x0 + x1) / 2, (H + 5) / 2, .5), (x1 - x0, H - 5, .4), TOSKA)
        for x in (x0, x1):
            rbox(m, V(x, 2.55, .74), (.34, 5.1, .16), EMAS, r=.05)
        rbox(m, V((x0 + x1) / 2, 5.12, .74), (x1 - x0 + .34, .34, .16), EMAS, r=.05)
    for x in (-6.3, 6.3):                                       # lift tetangga: rusak
        m.box(V(x - .8, 2.5, .35), (1.56, 5, .1), BAJA)
        m.box(V(x + .8, 2.5, .35), (1.56, 5, .1), BAJA)
        for a in (-1, 1):
            m.box(V(x, 2.6, .78), (3.7, .3, .04), BAHAYA, R=roll(.5 * a))
        plang(m, V(x, 2.7, .86), roll(.06), 'RUSAK', 2.0, .8, KUNING, HITAM, HITAM)
    plang(m, V(0, 6.05, .78), eye3, 'KAPASITAS 8 ORANG', 3.7, .56, KREM, MERAH, EMAS)
    # tombol panggil dan tanda tangga
    rbox(m, V(3.25, 2.3, .76), (.5, .95, .1), KROM, r=.05)
    for y, k in ((2.5, 207), (2.1, 199)):
        m.ball(V(3.25, y, .83), (.13, .13, .05), k)
    plang(m, V(3.65, 4.0, .78), eye3, 'TANGGA >', 1.5, .5, 174, KREM)


def jam(m, p, menit, s=1., R=eye3):
    m.shape(p, [.01, .86 * s, .9 * s, .84 * s, .8 * s], [0, 0, .1 * s, .16 * s, .12 * s], EMAS, R=R @ tilt(pi / 2), n=33)
    m.shape(p, [.8 * s, .01], [.12 * s, .125 * s], KREM, R=R @ tilt(pi / 2), n=33)
    for j in range(12):
        a = j * pi / 6
        m.box(p + R @ V(.66 * sin(a) * s, .66 * cos(a) * s, .14 * s), (.05 * s, .14 * s, .03 * s), HITAM, R=R @ roll(-a))
    for a, L, w, k in ((menit * pi / 30, .56, .06, HITAM), (menit * pi / 360 + 4.2, .36, .08, HITAM), (menit * 2 * pi, .6, .03, MERAH)):
        A = R @ roll(-a)
        m.box(p + A @ V(0, L * .45 * s, .17 * s), (w * s, L * s, .025 * s), k, R=A)
    m.ball(p + R @ V(0, 0, .17 * s), .06 * s, HITAM)


def penunjuk(m, teks, merah=False):
    rbox(m, V(0, 7.0, .8), (1.9, .92, .16), HITAM, r=.1)
    fit(m, teks, V(0, 7.0, .9), 1.5, .62, 198 if merah else 207)


def world(m):
    m.box(V(0, -.1, 9.75), (24, .2, 19.5), MARMER)
    m.box(V(0, -.16, 60), (160, .2, 82), 151)                    # jalan di luar
    m.box(V(0, -.05, 21.5), (60, .16, 4), BETON)
    dinding_lift(m)
    for d in (-1, 1):                                           # dinding samping lobi
        m.box(V(d * 9.6, 4.75, 9.6), (.3, 9.5, 19), TOSKA)
        for z in (3.2, 9.2, 15.2):
            rbox(m, V(d * 9.0, 4.75, z), (.9, 9.5, .9), KREM, r=.12)
            rbox(m, V(d * 9.0, .3, z), (1.15, .6, 1.15), EMAS, r=.08)
        for z in (6.2, 12.2):                                   # lukisan
            A = rot(-pi / 2 * d)
            rbox(m, V(d * 9.4, 4.3, z), (3.0, 2.2, .14), EMAS, R=A, r=.06)
            m.box(V(d * 9.31, 4.3, z), (2.7, 1.9, .06), (230, 232)[z > 9], R=A)
            m.ball(V(d * 9.25, 4.5, z), (.05, .55, .55), KREM)
            m.ball(V(d * 9.24, 3.8, z + .5), (.05, .5, 1.0), (233, 231)[z > 9])
    m.box(V(0, 9.3, .9), (19, .5, .5), EMAS)
    # fasad kaca: tiang, palang, pintu putar kecil
    for x in np.linspace(-9.5, 9.5, 8):
        m.box(V(x, 4.75, 19), (.22, 9.5, .3), HITAM)
    for y in (4.2, 9.4):
        m.box(V(0, y, 19), (19.2, .22, .3), HITAM)
    plang(m, V(0, 7.2, 18.8), BALIK, 'GEDUNG SELOW', 6.0, 1.1, 174, KREM, EMAS)
    plang(m, V(-7.0, 2.6, 18.7), BALIK, 'TANGGA SEPI', 2.6, .7, KUNING, HITAM, HITAM)
    # meja resepsionis kiri, sofa kanan, tanaman
    rbox(m, V(-6.9, .95, 8.8), (2.0, 1.9, 4.4), KAYU, r=.15)
    rbox(m, V(-6.9, 1.95, 8.8), (2.3, .16, 4.7), KREM, r=.06)
    rbox(m, V(-6.9, 2.5, 8.0), (.12, .75, 1.1), HITAM, R=rot(.3), r=.05)
    m.shape(V(-6.5, 2.03, 9.9), [.16, .2, .05, .05, .01], [0, .1, .18, .26, .28], EMAS, n=17)
    for z in (7.2, 10.2):
        rbox(m, V(7.3, .55, z), (1.9, .7, 2.6), 233, r=.2)
        rbox(m, V(8.1, 1.25, z), (.5, 1.5, 2.6), 233, r=.2)
        rbox(m, V(7.1, 1.0, z), (1.4, .3, 2.2), 232, r=.14)
    rbox(m, V(5.2, .5, 8.7), (1.1, .14, 1.6), KAYU, r=.06)
    m.rod(V(5.2, 0, 8.7), V(5.2, .45, 8.7), .1, HITAM)
    for i, (x, z, s) in enumerate(((-4.0, 1.7, 1.05), (4.75, 1.8, 1.1), (-8., 2.2, 1.3), (8., 3.8, 1.3), (-7.6, 13.2, 1.4), (7.6, 13.4, 1.4), (-3.6, 18., 1.1), (3.6, 18., 1.1))):
        pot(m, V(x, 0, z), s, i)
    for p in LAMPU:
        m.rod(p + up * .3, V(p[0], 9.4, p[2]), .03, HITAM, n=6)
        m.shape(p, [.62, .5, .2, .02], [0, .3, .52, .56], EMAS, n=23)
        m.ball(p + up * .02, (.4, .26, .4), 196)
    m.box(V(0, .012, 9.8), (4.6, .03, 13.5), KARPET)             # karpet menuju lift
    for d in (-1, 1):
        m.box(V(d * 2.36, .02, 9.8), (.14, .04, 13.5), EMAS)
    # kota di luar
    rng = np.random.default_rng(4)
    for j in range(26):
        x = -62 + j * 5
        h = rng.uniform(12, 34)
        m.box(V(x, h / 2, 48 + rng.uniform(0, 26)), (rng.uniform(4, 6.5), h, 8), 168, rng.uniform())
    for i, (x, w) in enumerate(((-13, 'merah'), (-2.5, 'toska'), (8.5, 'jingga'), (19, 'putih'))):
        mobil(m, V(x, -.02, 29), pi / 2, w, kecil=i % 2 == 0, detail=False)
    for x in (-15, -5.5, 5.5, 15):
        m.rod(V(x, 0, 22.5), V(x, 2.2, 22.5), .2, KAYU, n=9)
        for j in range(5):
            m.ball(V(x + .9 * cos(j * 1.3), 3.1 + .5 * (j % 2), 22.5 + .9 * sin(j * 1.3)), 1.15, DAUN, j / 5, n=13, m=9)
    lorong(m)


def lorong(m):
    """Ruang sains: lorong lift dengan rel, lantai bernomor, dan katrol."""
    def at(x, y, z):
        return SC + V(x, y, z)
    m.box(at(0, 6, -5.2), (26, 60, .4), BATA)
    for d in (-1, 1):
        m.box(at(d * 7.6, 6, -1), (.5, 60, 9), BATA)
        m.box(at(d * 3.45, 6, -2.2), (.22, 60, .4), KROM)        # rel
        for y in range(-22, 34, 3):
            rbox(m, at(d * 3.75, y, -2.2), (.7, .3, .7), BESI, r=.06)
        for y in (-4.5, 3.5, 11.5, 19.5):
            m.ball(at(d * 5.6, y, -4.7), (.3, .3, .2), 196)
            rbox(m, at(d * 5.6, y, -4.9), (.9, .9, .2), HITAM, r=.1)
    rbox(m, at(0, -4.35, -1.9), (8.6, .7, 5.0), ABU, r=.1)        # balok dasar
    m.box(at(0, -4.35, .62), (8.6, .5, .06), BAHAYA)


def shader(mood, alarm):
    here = Path(__file__).parent
    g = (here / 'lift.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')
    w = ''.join('    float %s = %s;\n' % (n, '+'.join('kotak(%.3f,%.3f,%.3f)' % x for x in v)) for n, v in zip('smp', mood))
    a = '+'.join('kotak(%.3f,%.3f,.03)' % x for x in alarm)
    return g.replace('@WAKTU@', w.rstrip()).replace('@ALARM@', a)
