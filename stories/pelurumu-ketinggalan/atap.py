"""Pelurumu Ketinggalan: dunia rooftop hotel malam. Satuan dunia = lebar kepala tokoh (±0,59 m; 1 m = 1,7).

Tata letak (lantai rooftop di y=0):
- Kolam infinity x -3..3, z -23..-7. Ujung dangkal (z=-7) dalamnya 1 m, ujung dalam (z<-15) 3 m.
  Permukaan air tidak punya geometri: atap.glsl melukis air di semua fragmen di bawah permukaan
  (tembus pandang dari atas, kabut biru dan kaustik dari bawah), lihat finish().
- Pesta di utara kolam (z -2..12): lantai dansa, meja prasmanan memanjang di x=5.2, DJ, bar, lampu untai.
- Lift kaca di x=-9, z=-4.5 (pintu menghadap +x). Papan DILARANG LOMPAT di tepi barat kolam.
- Seluncuran: mulut di x=-8.4, z=-12.4, spiral di luar dinding barat turun ke jalan y=-24.
- Set studio (timbangan dan kasur raksasa) jauh di x=300.

Material 150-199 dilukis atap.glsl, 200-229 menyala, 240-255 pakaian (busana.py).
"""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from engine.core import V, rot, roll, tilt, up, eye3
from engine.export import _font

# ------------------------------------------------------------------ ukuran
M = 1.7                       # satu meter
PX = 3.0                      # setengah lebar kolam
PZ0, PZ1 = -23.0, -7.0        # ujung dalam (tepi infinity) dan ujung dangkal
WY = -.12                     # permukaan air
DEEP = WY - 3 * M             # dasar 3 m
SHALLOW = WY - 1 * M          # dasar 1 m


def floor_y(z):
    """Dasar kolam: datar 1 m di z>-11, miring, datar 3 m di z<-15."""
    u = np.clip((-11.0 - z) / 4.0, 0, 1)
    return SHALLOW + (DEEP - SHALLOW) * u


LIFT = V(-9.0, 0, -4.5)       # pusat lantai lift
SIGN = V(-4.35, 0, -15.6)     # papan DILARANG LOMPAT
SLIDE_TOP = V(-8.4, 0, -12.4)  # mulut seluncuran
HELIX = V(-19.6, 0, -12.4)    # sumbu spiral seluncuran
HELIX_R = 3.4
STREET = -24.0                # jalan raya
TURNS = 2.25
CAKE = V(5.2, 1.42, 5.6)      # dasar menara kue di atas meja
TABLE_X = 5.2
TABLE_Z = (-2.2, 8.2)
TABLE_Y = 1.42
POLICE = V(-27.5, STREET, -8.2)
STUDIO = V(300, 0, 0)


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
    """Huruf sebagai quad nyata di dunia. Sumbu Z dari R = arah hadap tulisan."""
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


def quad(m, a, b, c, d, k, cc=0.):
    """Persegi datar a-b-c-d (searah jarum jam dilihat dari depan)."""
    m.add(np.stack([np.stack([a, b]), np.stack([d, c])]), k, c=cc, closed=False)


# ------------------------------------------------------------------ lampu
def _strands():
    """Untaian bohlam zig-zag di atas area pesta, antar tiang."""
    out = []
    for i, z in enumerate(np.arange(11.5, -3.5, -2.6)):
        s = 1 if i % 2 else -1
        out.append((V(-10.5 * s, 5.4, z), V(8.5 * s, 5.4, z - 1.3)))
    for z in (-8.5, -14.5, -20.5):           # untaian di atas dek timur kolam
        out.append((V(4.3, 5.0, z), V(10.5, 5.0, z - 2.5)))
    return out


def _sag(a, b, u):
    return a + (b - a) * u - up * .55 * np.sin(np.pi * u)


@lru_cache(None)
def bulbs():
    pts = []
    for a, b in _strands():
        n = max(6, int(np.linalg.norm(b - a) / 1.6))
        for u in np.linspace(.04, .96, n):
            pts.append(_sag(a, b, u) - up * .16)
    return np.array(pts)


POOL_LIGHTS = [V(s * PX, WY - .8, z) for s in (-1, 1) for z in (-9.0, -13.0, -17.0, -21.0)]


def glow_sources():
    """Sumber cahaya untuk shader: (posisi, warna, kekuatan)."""
    warm = V(1., .66, .36)
    src = []
    for a, b in _strands():
        src.append((_sag(a, b, .5) - up * .3, warm, .7))
    # Air kolam bercahaya dari bawah: deretan sumber biru di permukaan.
    for z in np.arange(-8.5, -23, -3.0):
        for x in (-1.6, 1.6):
            src.append((V(x, WY + .1, z), V(.25, .75, 1.25), .62))
    src += [(LIFT + V(0, 3.2, 0), V(1., .85, .6), .8),                 # lampu lift
            (V(-4.5, 2.6, 11.2), V(1.1, .3, .9), .9),                  # neon DJ
            (V(-10.0, 2.4, 5.0), V(.3, .9, 1.2), .6),                  # neon bar
            (POLICE + V(0, 2.2, 0), V(1., .2, .2), .0)]                # lampu polisi (diatur shader)
    return src


# ------------------------------------------------------------------ dek & kolam
def deck(m):
    """Lantai dek kayu di sekitar kolam (berlubang di bidang kolam)."""
    xs = [-15.0, -PX - .45, PX + .45, 15.0]
    zs = [PZ0 - .6, PZ1 + .45, 14.0]
    for i in range(3):
        for j in range(2):
            x0, x1 = xs[i], xs[i + 1]
            z0, z1 = zs[j], zs[j + 1]
            if i == 1 and j == 0:
                continue                          # lubang kolam
            m.box(V((x0 + x1) / 2, -.15, (z0 + z1) / 2), (x1 - x0, .3, z1 - z0), 150, 0.)
    # Bibir kolam batu putih.
    for s in (-1, 1):
        m.box(V(s * (PX + .225), -.08, (PZ0 + PZ1) / 2 + .1), (.45, .2, PZ1 - PZ0 + .9), 152)
    m.box(V(0, -.08, PZ1 + .225), (2 * PX, .2, .45), 152)
    # Tepi infinity: air tumpah ke talang di bawah bibir (ujung selatan).
    m.box(V(0, WY - .25, PZ0 - .3), (2 * PX + .9, .3, .6), 152)
    m.box(V(0, WY - 1.0, PZ0 - .85), (2 * PX + .9, 1.6, .5), 151)


def pool(m):
    """Bak kolam: dinding & dasar bertegel, tangga, lampu, garis kedalaman."""
    zs = np.linspace(PZ1, PZ0, 33)
    # Dasar mengikuti profil kedalaman.
    for x0, x1 in ((-PX, 0.), (0., PX)):
        g = np.array([[[x, floor_y(z), z] for x in (x0, x1)] for z in zs])
        m.add(g, 151, closed=False)
    # Dinding samping (x=±PX), dari permukaan ke dasar.
    for s in (-1, 1):
        g = np.array([[[s * PX, WY + .12, z] for z in zs], [[s * PX, floor_y(z), z] for z in zs]])
        m.add(g, 151, closed=False)
    # Dinding ujung dangkal dan ujung dalam.
    for z, y0 in ((PZ1, SHALLOW), (PZ0, DEEP)):
        a, b = V(-PX, WY + .12, z), V(PX, WY + .12, z)
        c, d = V(PX, y0, z), V(-PX, y0, z)
        quad(m, a, b, c, d, 151) if z == PZ1 else quad(m, b, a, d, c, 151)
    # Lampu kolam bulat di dinding.
    for p in POOL_LIGHTS:
        m.ball(p - V(np.sign(p[0]) * .02, 0, 0), (.06, .3, .3), 201)
    # Tangga besi di ujung dangkal.
    for x in (-2.75, -2.05):
        m.rod(V(x, .9, PZ1 + .55), V(x, .2, PZ1 + .05), .05, 157)
        m.rod(V(x, .2, PZ1 + .05), V(x, SHALLOW + .2, PZ1 - .2), .05, 157)
    for j in range(3):
        y = WY - .35 - .45 * j
        m.rod(V(-2.75, y, PZ1 - .1), V(-2.05, y, PZ1 - .1), .04, 157)
    # Garis kedalaman di dinding barat (penampang sains): 1 m dan 2 m, plus 3 m di dasar.
    for depth, text in ((1, '1 m'), (2, '2 m'), (3, '3 m')):
        y = WY - depth * M
        z0, z1 = -23.0, -11.4 if depth == 1 else -14.6 if depth == 2 else -15.2
        if depth < 3:
            m.box(V(-PX + .03, y, (z0 + z1) / 2), (.04, .07, z1 - z0), 205)
        label(m, text, V(-PX + .05, y + .35, -19.6), 1.3, .55, 205, rot(pi / 2))
    label(m, '3 m', V(-PX + .05, DEEP + .5, -16.4), 1.3, .55, 205, rot(pi / 2))


def railing(m):
    """Pagar kaca: hanya rangka (tiang + pegangan) supaya pemandangan kota tetap terlihat."""
    edges = [(V(-15, 0, 14), V(15, 0, 14)), (V(-15, 0, 14), V(-15, 0, -23.6)),
             (V(15, 0, 14), V(15, 0, -23.6)), (V(-15, 0, -23.6), V(-PX - .5, 0, -23.6)),
             (V(PX + .5, 0, -23.6), V(15, 0, -23.6))]
    for a, b in edges:
        n = max(2, int(np.linalg.norm(b - a) / 2.4))
        for u in np.linspace(0, 1, n + 1):
            p = a + (b - a) * u
            if abs(p[2] - SLIDE_TOP[2]) < 1.2 and p[0] < -14:
                continue
            m.rod(p, p + up * 1.75, .045, 157)
        m.rod(a + up * 1.75, b + up * 1.75, .055, 158)
        m.rod(a + up * .9, b + up * .9, .025, 157)


def palm(m, o, h=6.5, seed=0):
    rng = np.random.default_rng(seed)
    m.shape(o, [.75, .8, .78, .72], [0, .05, .9, 1.0], 159, .6)          # pot
    m.ball(o + up * .95, (.68, .1, .68), 163, .8)                          # tanah
    lean = V(rng.uniform(-.4, .4), 0, rng.uniform(-.4, .4))
    pts = [o + up * (.95 + h * u) + lean * u * u for u in np.linspace(0, 1, 9)]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, .17 - .05 * (a[1] - o[1]) / h, 163, .4, n=8)
    top = pts[-1]
    for j in range(9):
        a = j * 2 * pi / 9 + rng.uniform(-.2, .2)
        d = V(cos(a), 0, sin(a))
        prev = top
        for s in np.linspace(.4, 3.2, 6):
            p = top + d * s + up * (.55 * s - .3 * s * s)
            w = .38 * sin(pi * s / 3.4) + .05
            m.box((prev + p) / 2, (w * 2, .04, np.linalg.norm(p - prev) + .05), 162, .3 + .1 * (j % 3),
                  R=rot(np.arctan2(d[0], d[2])) @ tilt(-np.arctan2(p[1] - prev[1], np.linalg.norm((p - prev)[[0, 2]]))))
            prev = p
    for j in range(4):
        m.ball(top + V(.2 * cos(j * 1.6), -.25, .2 * sin(j * 1.6)), .17, 163, .9)


def lounger(m, o, yaw):
    R = rot(yaw)
    m.box(o + R @ V(0, .45, 0), (.85, .12, 2.1), 159, R=R)
    m.box(o + R @ V(0, .56, .1), (.78, .1, 1.7), 167, R=R)
    m.box(o + R @ V(0, .85, -.85), (.78, .1, .8), 167, R=R @ tilt(.7))
    for x in (-.35, .35):
        for z in (-.9, .9):
            m.rod(o + R @ V(x, 0, z), o + R @ V(x, .45, z), .035, 157)
    m.box(o + R @ V(0, .66, .45), (.6, .07, .45), 177, R=R)             # handuk terlipat


def umbrella(m, o, k=168):
    m.rod(o, o + up * 3.6, .05, 159)
    m.shape(o + up * 2.9, [1.9, 1.6, .9, .02], [0, .25, .6, .8], k, 1.)
    m.box(o + up * .05, (.7, .1, .7), 156)


def cafe_table(m, o, seed):
    m.shape(o + up * 1.25, [.85, .85, .01], [0, .06, .07], 154)
    m.rod(o, o + up * 1.25, .06, 157)
    m.shape(o, [.4, .4, .01], [0, .04, .05], 157)
    rng = np.random.default_rng(seed)
    for j in range(3):
        p = o + V(.4 * cos(j * 2.1), 1.32, .4 * sin(j * 2.1))
        glass(m, p, rng.uniform() < .5)
    for j in range(3):
        a = j * 2.1 + .5
        c = o + V(1.35 * cos(a), 0, 1.35 * sin(a))
        m.box(c + up * .8, (.7, .08, .7), 158)
        m.box(c + up * 1.25 + V(cos(a), 0, sin(a)) * .32, (.7, .8, .06), 158, R=rot(-a + pi / 2))
        for dx in (-.28, .28):
            for dz in (-.28, .28):
                m.rod(c + V(dx, 0, dz), c + V(dx, .8, dz), .025, 158)


def glass(m, p, cocktail=True):
    """Gelas tinggi: kaki, mangkuk, isi berwarna, irisan jeruk."""
    m.rod(p, p + up * .22, .015, 192, n=5)
    m.shape(p + up * .22, [.03, .12, .13, .12], [0, .05, .25, .28], 192)
    if cocktail:
        m.shape(p + up * .26, [.03, .105, .11, .001], [0, .04, .2, .21], 190)
        m.ball(p + V(.1, .48, 0), (.06, .06, .015), 191, R=rot(.6))


def buffet(m):
    """Meja prasmanan memanjang (sepanjang Z) dengan taplak, piring, makanan; menara kue di ujung utara."""
    x, (z0, z1), y = TABLE_X, TABLE_Z, TABLE_Y
    m.box(V(x, y - .06, (z0 + z1) / 2), (1.6, .12, z1 - z0), 154)
    m.box(V(x, y / 2 - .06, (z0 + z1) / 2), (1.66, y - .12, z1 - z0 + .06), 154, .5)      # rok taplak
    m.box(V(x, y - .35, (z0 + z1) / 2), (1.68, .12, z1 - z0 + .08), 161)                  # pita merah


def buffet_food(m, gone=()):
    """Isi meja yang bisa terlempar: dikembalikan sebagai daftar (posisi, jenis)."""
    items = []
    x, y = TABLE_X, TABLE_Y
    for i, z in enumerate(np.arange(-1.6, 4.4, .75)):
        items.append((V(x + .35 * (1 if i % 2 else -1), y, z), 'piring', i))
    for i, z in enumerate((-.9, 1.4, 3.6)):
        items.append((V(x, y, z), 'saji', i))
    return items


def chafing(m, p):
    m.box(p + up * .2, (.75, .3, .5), 157)
    m.shape(p + up * .35, [.36, .3, .15, .001], [0, .12, .22, .24], 157, R=roll(pi / 2))
    m.rod(p + up * .6, p + up * .66, .03, 158)


def cake(m, base, broken=0.):
    """Menara kue cokelat 5 tingkat, krim menetes, ceri di puncak."""
    y = 0.
    for j, r in enumerate((.62, .52, .42, .32, .22)):
        m.shape(base + up * y, [r, r, r * .98], [0, .26, .28], 164, .2 * j)
        m.shape(base + up * (y + .2), [r * 1.02, r * 1.03, r * .2], [0, .05, .09], 181)
        for i in range(7):
            a = i * 2 * pi / 7 + j
            m.ball(base + V(cos(a) * r * 1.0, y + .17, sin(a) * r * 1.0), (.05, .1, .05), 181)
        y += .3
    m.ball(base + up * (y + .06), .08, 161)
    m.shape(base - up * .02, [.75, .75, .001], [0, .03, .04], 157)


def dj_booth(m):
    o = V(-4.5, 0, 11.4)
    m.box(o + up * .75, (3.4, 1.5, 1.1), 160)
    m.box(o + V(0, .75, -.56), (3.3, 1.3, .03), 203, 0.)                 # panel neon depan
    label(m, 'SKY PARTY', o + V(0, .8, -.6), 2.8, .7, 202, rot(pi), 0.)
    for s in (-1, 1):
        m.box(o + V(s * .9, 1.55, 0), (.7, .1, .7), 156)
        m.shape(o + V(s * .9, 1.6, 0), [.28, .28, .01], [0, .02, .03], 160)
        sp = o + V(s * 2.6, 0, .2)
        m.box(sp + up * 1.25, (1.0, 2.5, .9), 160)
        for h in (.75, 1.85):
            m.shape(sp + V(0, h, -.46), [.33, .3, .01], [0, .02, .05], 156, R=tilt(pi / 2))
    m.box(o + V(0, 1.6, .2), (.9, .05, .6), 156)
    m.box(o + V(0, 1.75, .45), (.6, .4, .05), 215, 0.)                  # laptop menyala
    for j in range(5):                                                   # balon
        p = o + V(-2.2 + 1.1 * j, 4.6 + .3 * sin(j * 2), -.6)
        m.rod(o + V(-2.2 + 1.1 * j, 2.6, -.6), p, .01, 186, n=4)
        m.ball(p, (.32, .38, .32), 230 + j % 5)


def bar(m):
    o = V(-10.4, 0, 5.0)
    m.box(o + up * .8, (1.2, 1.6, 6.0), 155)
    m.box(o + up * 1.63, (1.5, .1, 6.3), 152)
    m.box(o + V(.62, .8, 0), (.04, 1.4, 5.8), 203, 0.)                   # lis neon depan bar
    m.box(o + V(-2.2, 2.0, 0), (.4, 4.0, 6.5), 155, .4)                  # rak belakang
    for j in range(3):
        m.box(o + V(-1.95, 1.4 + .9 * j, 0), (.5, .06, 6.3), 152)
        for i in range(12):
            p = o + V(-1.95, 1.44 + .9 * j, -2.9 + .52 * i)
            k = (230, 231, 232, 233, 234)[(i + j) % 5]
            m.shape(p, [.1, .1, .04, .04], [0, .32, .42, .55], k, .5)
    label(m, 'SKY BAR', o + V(-1.98, 4.4, 0), 3.4, .9, 202, rot(pi / 2), 0.)
    for z in (-1.9, 0., 1.9):                                            # kursi bar
        p = o + V(1.5, 0, z)
        m.rod(p, p + up * 1.1, .05, 157)
        m.shape(p + up * 1.1, [.3, .3, .01], [0, .1, .11], 161)


def lift(m):
    """Lift kaca berangka emas. Pintu digambar dinamis (aksi.py) karena membuka."""
    o = LIFT
    w, h, d = 3.0, 4.6, 3.0
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            m.box(o + V(x, h / 2, z), (.16, h, .16), 158)
    m.box(o + up * (h + .15), (w + .3, .3, d + .3), 158)
    m.box(o + up * .05, (w, .1, d), 152)
    m.box(o + V(-w / 2, h / 2, 0), (.06, h, d), 188)                      # dinding belakang
    for z in (-d / 2, d / 2):
        m.box(o + V(0, h / 2, z), (w, h, .06), 188)
    m.box(o + up * (h - .05), (w - .2, .06, d - .2), 211, 0.)             # lampu plafon
    m.box(o + V(w / 2 + .05, h + .6, 0), (.1, .5, 1.8), 160)
    label(m, 'LIFT', o + V(w / 2 + .11, h + .6, 0), 1.2, .38, 211, rot(pi / 2), 0.)
    # Poros lift turun ke bawah dek (kaca gelap).
    m.box(o + V(0, -6, 0), (w, 12, d), 189)


def no_jump(m, o, k=184):
    m.rod(o, o + up * 2.6, .06, 157)
    p = o + up * 2.75
    m.box(p, (.08, .95, 1.9), k, R=eye3)
    for s in (-1, 1):
        label(m, 'DILARANG', p + V(.05 * s, .2, 0), 1.6, .4, 183, rot(pi / 2 * s), 0.)
        label(m, 'LOMPAT', p + V(.05 * s, -.22, 0), 1.3, .4, 161, rot(pi / 2 * s), 0.)
    return p


def lifebuoy(m, p, R):
    for j in range(16):
        a, b = j * 2 * pi / 16, (j + 1) * 2 * pi / 16
        m.rod(p + R @ V(.45 * cos(a), .45 * sin(a), 0), p + R @ V(.45 * cos(b), .45 * sin(b), 0), .12, 161 if j % 4 < 2 else 159)


# ------------------------------------------------------------------ seluncuran
def helix(u):
    """Titik di sumbu tabung seluncuran untuk u 0..1 (0 = mulut di dek, 1 = keluar di jalan)."""
    ramp = .12
    a0 = 0.
    if u < ramp:
        v = u / ramp
        p0 = SLIDE_TOP + V(0, .9, 0)
        p1 = HELIX + V(HELIX_R, -.6, 0)
        return p0 + (p1 - p0) * v
    v = (u - ramp) / (1 - ramp)
    a = a0 + v * TURNS * 2 * pi
    y = -.6 + (STREET + 1.1 + .6) * v
    return HELIX + V(HELIX_R * cos(a), y, -HELIX_R * sin(a))


def slide(m):
    """Tabung seluncuran setengah terbuka (talang) berwarna kuning-biru."""
    us = np.linspace(0, 1, 260)
    pts = np.array([helix(u) for u in us])
    r = .95
    rows = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        side = np.cross(d, up)
        side /= np.linalg.norm(side)
        down = np.cross(side, d)
        ring = [p + r * (cos(a) * side + sin(a) * down) for a in np.linspace(-.15, pi + .15, 13)]
        rows.append(ring)
    g = np.array(rows)
    m.add(g, 196, closed=False)
    g2 = g + (g - pts[:, None, :]) * .06
    m.add(g2[:, ::-1], 196, closed=False)
    for i in range(0, len(pts), 12):                                     # tiang penyangga
        p = pts[i]
        if p[1] > -1.5:
            continue
        m.rod(p + V(0, -.9, 0), HELIX + V(0, p[1], 0), .09, 157)
    m.rod(HELIX + V(0, 1.5, 0), HELIX + V(0, STREET, 0), .45, 159)
    # Platform mulut seluncuran di dek.
    m.box(SLIDE_TOP + V(0, .45, 0), (2.4, .9, 2.4), 180)
    label(m, 'WATER SLIDE', SLIDE_TOP + V(1.25, 1.6, 0), 2.6, .5, 202, rot(pi / 2), 0.)
    m.rod(SLIDE_TOP + V(1.2, 0, -1.1), SLIDE_TOP + V(1.2, 2.0, -1.1), .05, 157)
    m.rod(SLIDE_TOP + V(1.2, 0, 1.1), SLIDE_TOP + V(1.2, 2.0, 1.1), .05, 157)
    m.box(SLIDE_TOP + V(1.2, 1.6, 0), (.06, .7, 2.6), 160)


# ------------------------------------------------------------------ kota & jalan
def building(m, x0, x1, z0, z1, top, k=169):
    m.box(V((x0 + x1) / 2, (top + STREET) / 2, (z0 + z1) / 2), (x1 - x0, top - STREET, z1 - z0), k,
          float(abs(int(x0 * 13 + z0 * 7)) % 97) / 97.)


def city(m):
    rng = np.random.default_rng(3)
    # Badan hotel sendiri: dinding dari jalan ke dek.
    m.box(V(0, (STREET - 6.5) / 2, -4.8), (30, -STREET - 6.5, 37.6), 169)
    for x0, x1, z0, z1 in ((-15, -14, -23.6, 14), (14, 15, -23.6, 14), (-15, 15, 13, 14), (-15, 15, -23.6, -22.9)):
        m.box(V((x0 + x1) / 2, -3.4, (z0 + z1) / 2), (x1 - x0, 6.2, z1 - z0), 169)
    label(m, 'HOTEL LANGIT', V(-15.07, -3.0, -4.8), 16, 2.4, 204, rot(-pi / 2), 0.)
    label(m, 'HOTEL LANGIT', V(0, -3.0, -23.67), 16, 2.4, 204, rot(pi), 0.)
    # Gedung-gedung kota di sekeliling, makin jauh makin tinggi.
    placed = []
    for i in range(170):
        a = rng.uniform(0, 2 * pi)
        r = rng.uniform(34, 190)
        c = V(r * cos(a), 0, r * sin(a) - 8)
        if -60 < c[0] < -14 and -30 < c[2] < 12 and r < 60:
            continue                                                     # jalan & area polisi tetap lapang
        w, d = rng.uniform(8, 18), rng.uniform(8, 18)
        h = rng.uniform(-18, 6) + r * rng.uniform(.05, .32)
        if any(abs(c[0] - p[0]) < (w + p[2]) / 2 and abs(c[2] - p[1]) < (d + p[3]) / 2 for p in placed):
            continue
        placed.append((c[0], c[2], w, d))
        building(m, c[0] - w / 2, c[0] + w / 2, c[2] - d / 2, c[2] + d / 2, h)
        if rng.uniform() < .25:                                         # lampu merah di puncak
            m.ball(V(c[0], h + .6, c[2]), .35, 214)
    # Jalan barat (tempat mobil polisi) dan trotoar.
    m.box(V(-36, STREET - .2, -5), (40, .4, 90), 170)
    m.box(V(-17.5, STREET + .1, -5), (3, .25, 90), 152, .5)
    for z in np.arange(-48, 40, 6.):
        m.box(V(-30, STREET + .02, z), (.3, .02, 2.6), 159)
    for z in np.arange(-40, 36, 12.):                                    # lampu jalan
        p = V(-18.6, STREET, z)
        m.rod(p, p + up * 7, .1, 156)
        m.rod(p + up * 7, p + V(-2.2, 7.2, 0), .07, 156)
        m.ball(p + V(-2.3, 7.0, 0), (.4, .16, .3), 200, 1.)


def police_car(m, o=POLICE, yaw=.25):
    R = rot(yaw)

    def at(x, y, z):
        return o + R @ V(x, y, z)

    m.box(at(0, 1.0, 0), (2.4, .9, 5.2), 171, 0., R=R)
    m.box(at(0, 1.8, -.3), (2.1, .8, 2.6), 171, 1., R=R)
    m.box(at(0, 1.85, .95), (1.95, .65, .06), 192, R=R @ tilt(.5))
    m.box(at(0, .95, 0), (2.42, .22, 5.0), 172, 1., R=R)                  # strip biru
    for s in (-1, 1):
        m.box(at(s * .5, 2.3, -.3), (.9, .25, .45), 207 if s < 0 else 208, 0., R=R)
        m.ball(at(s * .8, 1.0, 2.62), (.25, .16, .05), 212, 0., R=R)
        m.ball(at(s * .85, 1.05, -2.62), (.22, .13, .05), 213, 0., R=R)
        for z in (-1.7, 1.7):
            m.ball(at(s * 1.15, .45, z), (.2, .45, .45), 160, R=R)
    for s in (-1, 1):
        label(m, 'POLISI', at(s * 1.215, 1.05, 0), 2.6, .5, 172, R @ rot(pi / 2 * s), 1.)


# ------------------------------------------------------------------ studio sains
def studio(m):
    o = STUDIO
    m.box(o + V(0, -.1, 0), (60, .2, 60), 173)
    m.box(o + V(0, 15, -14), (60, 30, .2), 174)
    for s in (-1, 1):
        m.box(o + V(26 * s, 15, 0), (.2, 30, 60), 174)
    m.box(o + V(0, 15, 22), (60, 30, .2), 174)
    # Timbangan raksasa: tiang, lengan (dinamis di aksi.py), dua piringan.
    b = o + V(0, 0, -4)
    m.box(b + up * .3, (3, .6, 2), 158)
    m.rod(b + up * .6, b + up * 6.4, .25, 158)
    # Kasur raksasa & jalan mainan untuk analogi mobil.
    k = o + V(40, 0, 0)
    m.box(k + V(0, -.1, 0), (60, .2, 60), 173)
    m.box(k + V(0, .01, 6), (3.6, .02, 30), 170)
    for z in np.arange(-8, 20, 3.):
        m.box(k + V(0, .03, z), (.2, .02, 1.4), 159)
    m.box(k + V(0, 15, -14), (60, 30, .2), 174)


def world(m):
    deck(m)
    pool(m)
    railing(m)
    lift(m)
    buffet(m)
    for z in (-.9, 1.4, 3.6):
        chafing(m, V(TABLE_X, TABLE_Y, z))
    dj_booth(m)
    bar(m)
    slide(m)
    city(m)
    police_car(m)
    studio(m)
    # Kursi santai, payung dan meja di dek timur kolam.
    for i, z in enumerate((-9.0, -12.2, -15.4, -18.6, -21.6)):
        lounger(m, V(6.4, 0, z), -pi / 2)
        if i % 2 == 0:
            umbrella(m, V(8.0, 0, z - 1.6), 168)
    for i, p in enumerate((V(10.5, 0, -2.2), V(10.6, 0, 3.2), V(10.4, 0, 8.6), V(-6.6, 0, 1.0))):
        cafe_table(m, p, i)
    for i, p in enumerate((V(12.6, 0, -11.0), V(12.8, 0, -20.0), V(-12.8, 0, 11.8), V(12.8, 0, 12.2),
                           V(-6.4, 0, -20.6), V(-12.6, 0, -1.6), V(8.6, 0, -23.0), V(1.2, 0, 12.4))):
        palm(m, p, 6.0 + .5 * (i % 3), i)
    # Pelampung, tumpukan handuk dan tiang lampu untai.
    lifebuoy(m, V(-5.0, 1.2, -17.6), rot(pi / 2) @ tilt(.1))
    for j in range(5):
        m.box(V(4.3, .15 + .18 * j, -6.2), (.9, .16, .6), 177 if j % 2 else 179)
    for a, b in _strands():
        for p in (a, b):
            m.rod(V(p[0], 0, p[2]), p + up * .3, .07, 156)
    for a, b in _strands():
        u = np.linspace(0, 1, 13)
        pts = [_sag(a, b, x) for x in u]
        for p, q in zip(pts, pts[1:]):
            m.rod(p, q, .016, 186, n=5)
    for p in bulbs():
        m.rod(p + up * .16, p + up * .05, .03, 156, n=6)
        m.ball(p, (.09, .115, .09), 200, n=10, m=7)


# ------------------------------------------------------------------ shader
def shader(clock_glsl, hits):
    """Gabungkan konstanta (cahaya, riak peluru, jam cerita) dengan atap.glsl dan portrait.glsl."""
    src = glow_sources()
    pos = ",\n    ".join(f"vec4({p[0]:.3f},{p[1]:.3f},{p[2]:.3f},{k:.3f})" for p, _, k in src)
    col = ",".join(f"vec3({c[0]:.3f},{c[1]:.3f},{c[2]:.3f})" for _, c, _ in src)
    hit = ",\n    ".join(f"vec3({x:.3f},{z:.3f},{t:.3f})" for x, z, t in hits) or "vec3(0.,0.,-99.)"
    head = (f"const int NGLOW={len(src)};\nconst vec4 GLOW[NGLOW]=vec4[](\n    {pos});\n"
            f"const vec3 GLOWC[NGLOW]=vec3[]({col});\n"
            f"const int NHIT={max(1, len(hits))};\nconst vec3 HITS[NHIT]=vec3[](\n    {hit});\n"
            f"const float PX={PX:.3f}, PZ0={PZ0:.3f}, PZ1={PZ1:.3f}, WY={WY:.3f}, DEEP={DEEP:.3f}, "
            f"SHALLOW={SHALLOW:.3f}, STREETY={STREET:.3f};\n"
            f"const vec3 POLICE=vec3({POLICE[0]:.3f},{POLICE[1]:.3f},{POLICE[2]:.3f});\n"
            + clock_glsl)
    here = Path(__file__).parent
    return head + (here / 'atap.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')
