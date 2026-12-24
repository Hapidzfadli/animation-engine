"""Gang sempit tempat seluruh cerita terjadi. Gang membujur di sumbu Z, mobil parkir di sisi +X.

Celah parkir di z=0, diapit mobil toska (z>0) dan putih (z<0). Satuan = lebar kepala tokoh.
"""
from math import pi, sin, cos
from pathlib import Path

import numpy as np

from engine.core import V, rot, roll, tilt, up
from bahan import (ASPAL, BETON, KAYU, BESI, KROM, EMAS, KREM, HITAM, MERAH, DAUN, TANAH, KACA, TULIS, KUNING, KABEL,
                   label, fit, rbox, mobil)

PX = 3.0                       # garis tengah mobil parkir
LM = .8                        # pengali panjang mobil
SELA = 6.62                    # jarak tengah mobil tetangga: celah = panjang mobil + sejengkal
W = 5.3                        # tembok kiri dan kanan
LAMPU = [V(-3.7, 6.1, z) for z in (-4.5, 9., -18., -32., -46.)]


def pot(m, p, s=1., seed=0):
    rng = np.random.default_rng(seed)
    m.shape(p, [.2 * s, .3 * s, .34 * s, .3 * s, .02], [0, .42 * s, .5 * s, .52 * s, .46 * s], 176 if seed % 2 else 230 + seed % 5, n=17)
    for j in range(9):
        a = j * 2.4 + seed
        q = p + V(.34 * cos(a), .95 + .35 * rng.uniform(), .34 * sin(a)) * s
        m.rod(p + up * .45 * s, q, .025 * s, DAUN, n=5)
        m.ball(q, V(.26, .12, .17) * s, DAUN, rng.uniform(), R=rot(a) @ roll(.5), n=9, m=7)
        if seed % 3 == 0 and j % 3 == 0:
            m.ball(q + up * .12 * s, .1 * s, 230 + seed % 5, n=9, m=7)


def rumah(m, s, z, w, h, seed):
    """Rumah gang menghadap jalan. s = sisi (+1 kanan, -1 kiri)."""
    rng = np.random.default_rng(seed)
    c = (seed * .37) % 1
    f = s * W

    def at(out, y, dz):                                        # out = menjorok ke gang
        return V(f - s * out, y, z + dz)
    m.box(at(-3, h / 2, 0), (6, h, w), 169, c)
    m.box(at(.06, .32, 0), (.14, .64, w - .04), BETON)
    A = roll(-.42 * s)
    m.box(at(.15, h + .42, 0), (3.2, .16, w + .3), 164, R=A)
    m.box(at(.15, h + .42, 0) + A @ V(-s * 1.62, 0, 0), (.12, .26, w + .34), KREM, R=A)
    m.box(at(.1, 3.9, 0), (.22, .18, w), BETON)
    dz = -w * .24 if seed % 2 else w * .24
    # pintu berkusen dan keset
    m.box(at(.05, 1.55, dz), (.12, 3.0, 1.75), KREM)
    m.box(at(.12, 1.5, dz), (.1, 2.8, 1.45), (KAYU, 171, 174, 173)[seed % 4])
    for y in (.95, 2.1):
        m.box(at(.18, y, dz), (.04, .85, 1.0), HITAM if seed % 4 == 0 else KAYU)
    m.ball(at(.22, 1.5, dz + .55), .07, EMAS)
    m.box(at(.7, .06, dz), (.9, .1, 1.5), 230 + seed % 5)
    # jendela berteralis, lantai atas berbalkon
    for y, d, ww in ((2.1, -dz, 1.7), (5.5, -dz, 1.6), (5.5, dz, 1.6)):
        if y > h - 1:
            continue
        m.box(at(.05, y, d), (.12, 1.75, ww + .3), KREM)
        m.box(at(.1, y, d), (.1, 1.45, ww), KACA, .6 + .39 * rng.uniform())
        for j in range(5):
            m.rod(at(.24, y - .72, d - ww / 2 + ww * (j + .5) / 5), at(.24, y + .72, d - ww / 2 + ww * (j + .5) / 5), .03, BESI, n=5)
        m.rod(at(.24, y, d - ww / 2), at(.24, y, d + ww / 2), .03, BESI, n=5)
        m.box(at(.25, y - .92, d), (.45, .12, ww + .5), BETON)
    if h > 6:
        m.box(at(.5, 4.35, 0), (1.1, .14, w - .3), BETON)
        for j in range(int(w / .4)):
            zz = -w / 2 + .3 + j * .4
            m.rod(at(1.0, 4.4, zz), at(1.0, 5.25, zz), .03, (171, 173, KROM)[seed % 3], n=5)
        m.rod(at(1.0, 5.25, -w / 2 + .2), at(1.0, 5.25, w / 2 - .2), .05, (171, 173, KROM)[seed % 3], n=7)
        for j in range(3):
            if rng.uniform() < .75:
                pot(m, at(.7, 4.42, -w / 2 + .8 + j * (w - 1.6) / 2), .62, seed + j)
    if seed % 3 == 1:
        rbox(m, at(.45, 3.2, dz * .1), (.7, .75, 1.15), KREM, r=.08)
        m.shape(at(.82, 3.2, dz * .1), [.27, .27, .01], [0, .03, .031], HITAM, R=roll(pi / 2 * s), n=17)
    if s < 0:
        pot(m, at(.55, 0, -dz * 1.0 + .3), .95, seed)
        pot(m, at(.5, 0, -dz * 1.0 - .6), .7, seed + 5)
        # meteran listrik dan kotak surat
        rbox(m, at(.18, 2.4, dz + 1.35), (.25, .55, .42), 172, r=.06)


def jemuran(m, z, y, seed, t=0.):
    """Tali jemuran menyeberang gang."""
    a, b = V(-W, y + .3, z), V(W, y, z + .6)
    pts = [a + (b - a) * u - up * 1.6 * u * (1 - u) for u in np.linspace(0, 1, 15)]
    for p, q in zip(pts, pts[1:]):
        m.rod(p, q, .025, KABEL, n=5)
    for j in range(2, 13, 2):
        p = pts[j]
        k = 230 + (j // 2 + seed) % 5
        g = np.array([[p + V(x, -v, .1 * sin(v * 4 + x * 3 + seed)) for x in np.linspace(-.5, .5, 7)] for v in np.linspace(0, 1.15, 7)])
        m.add(g, k, closed=False)
        m.add(g[:, ::-1] + V(0, 0, -.03), k, closed=False)
        if j % 4:
            for d in (-1, 1):
                m.box(p + V(.62 * d, -.25, 0), (.34, .4, .05), k, R=roll(.35 * d))


def lampu(m, p):
    m.rod(V(p[0] - .6, 0, p[2]), V(p[0] - .6, 6.6, p[2]), .1, BESI, n=11)
    m.rod(V(p[0] - .6, 6.5, p[2]), p + up * .35, .06, BESI, n=8)
    m.shape(p, [.42, .3, .12, .01], [.05, .22, .36, .37], 174, n=19)
    m.ball(p + up * .02, .2, 196)


def world(m):
    m.box(V(0, -.1, -20), (160, .2, 260), ASPAL)
    for s in (-1, 1):                                          # got dan tutupnya
        m.box(V(s * (W - .28), .03, -20), (.5, .06, 100), 156)
        for j in range(60):
            m.box(V(s * (W - .28), .06, 28 - j * 1.6), (.46, .05, 1.35), BETON)
    for s in (-1, 1):
        z, i = 30., 0
        rng = np.random.default_rng(11 + s)
        while z > -64:
            w = float(rng.uniform(5.6, 7.6))
            rumah(m, s, z - w / 2, w - .08, float(rng.choice([4.7, 7.3, 7.8, 8.4])), i * 2 + (s > 0))
            z -= w
            i += 1
    for i, (z, y) in enumerate(((-11, 6.9), (-25, 7.2), (14, 7.1), (-40, 7.))):
        jemuran(m, z, y, i)
    for p in LAMPU:
        lampu(m, p)
    for k in range(4):                                          # kabel listrik ruwet
        for p, q in zip(LAMPU, LAMPU[2:]):
            a, b = p + V(-.6, .4 + .14 * k, 0), q + V(-.6, .4 + .14 * k, 0)
            pts = [a + (b - a) * u - up * (2.2 + .7 * k) * u * (1 - u) for u in np.linspace(0, 1, 9)]
            for x, y in zip(pts, pts[1:]):
                m.rod(x, y, .025, KABEL, n=4)
    warna = ['jingga', 'biru', 'hijau', 'perak', 'putih', 'toska']
    for i in range(6):                                          # deretan parkir jauh
        mobil(m, V(PX, 0, -SELA * 2 - 6.9 * i - .2), pi if i % 2 else 0, warna[i], kecil=i % 2 == 0, L=LM, detail=i < 2)
    for i in range(2):
        mobil(m, V(PX, 0, SELA * 2 + .3 + 7. * i), 0, warna[i + 2], kecil=i == 1, L=LM)
    for j in range(40):                                         # kota di belakang atap
        rng = np.random.default_rng(j)
        a = rng.uniform(0, 2 * pi)
        p = V(rng.uniform(40, 120) * cos(a), 0, rng.uniform(80, 150) * sin(a) - 20)
        if abs(p[0]) < 16:
            p[0] = 18 * np.sign(p[0] + .1)
        h = rng.uniform(14, 38)
        m.box(p + up * h / 2, (rng.uniform(7, 14), h, rng.uniform(7, 14)), 168, rng.uniform())


def shader(waktu, lebar=(.35, .35, .35)):
    here = Path(__file__).parent
    g = (here / 'gang.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')
    return g.replace('@WAKTU@', 'vec3(%.2f,%.2f,%.2f)' % waktu).replace('@LEBAR@', 'vec3(%.2f,%.2f,%.2f)' % lebar)
