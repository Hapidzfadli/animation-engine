"""Agen Kas Bon ep 1: dunia parkiran sore. Satuan dunia = lebar kepala tokoh.

Lajur keluar membujur sepanjang Z. Mobil Bos melaju ke +Z dan tertahan di palang (z=5.6).
Tiang lampu beton di z=-13. Kedua buku diikat di BUKU (z=-8.5). Warung Bu Em di sisi x<0.
Set halaman raksasa dan derek uji coba terpisah jauh di x=300.
Material 150-199 dilukis parkir.glsl, 200-215 menyala, 230-255 warna dan pakaian.
"""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from engine.core import V, rot, roll, tilt, up, eye3, unit
from engine.export import _font

GATE_Z = 5.6
TIANG = V(0, 0, -13.0)
BUKU = V(0, 1.45, -8.5)
BAKSO = V(-6.2, 0, -8.7)
WARUNG = V(-13.2, 0, -12.5)
BOOTH = V(-5.6, 0, 5.4)
LAB = V(300, 0, 0)           # halaman raksasa
DEREK = V(300, 0, 70)        # uji coba mobil digantung

ASPAL, BETON, KAYU, BESI, KROM, EMAS, KREM, HITAM, MERAH = 150, 152, 155, 156, 157, 158, 159, 160, 161
DAUN, TANAH, KACA, TULIS, KUNING, KERTAS, KABEL = 162, 163, 188, 183, 184, 185, 186
CAT = dict(hitam=170, biru=171, putih=172, merah=173, hijau=174, perak=175, jingga=176, toska=177)


@lru_cache(None)
def lettering(text, resolution=82):
    font = _font(resolution)
    l, t, r, b = font.getbbox(text)
    canvas = Image.new('L', (r - l, b - t))
    ImageDraw.Draw(canvas).text((-l, -t), text, font=font, fill=255)
    bits = np.pad(np.asarray(canvas) > 114, ((0, 0), (1, 1)))
    y, x = np.where(bits[:, :-1] != bits[:, 1:])
    return np.array([(a / (r - l) - .5, z / (r - l) - .5, .5 - j / (b - t), .5 - (j + 1) / (b - t))
                     for a, z, j in zip(x[::2], x[1::2], y[::2])]), (r - l) / (b - t)


def label(m, text, p, w, h=None, k=TULIS, R=eye3, c=0.):
    """Huruf sebagai quad nyata. h=None menjaga perbandingan huruf dalam lebar w."""
    runs, ratio = lettering(text)
    if h is None:
        h = w / ratio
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


def fit(m, text, p, w, h, k=TULIS, R=eye3):
    """Huruf sebesar mungkin di kotak w x h tanpa gepeng."""
    ratio = lettering(text)[1]
    label(m, text, p, min(w, h * ratio), None, k, R)


def rbox(m, p, size, k, c=0., R=eye3, r=.12, n=4):
    """Kotak bersudut halus (superelips), pengganti kotak polos di dekat kamera."""
    a = np.linspace(-pi / 2, pi / 2, 4 * n + 1)
    b = np.linspace(-pi, pi, 8 * n + 1)

    sx, sy, sz = np.asarray(size, float) / 2
    r = min(r, .95 * min(sx, sy, sz))
    ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]
    n_ = np.stack([ca * np.sin(b), np.broadcast_to(sa, (len(a), len(b))), ca * np.cos(b)], -1)
    q = np.sign(n_) * np.clip(np.abs(n_) * 2.2, 0, 1) * (V(sx, sy, sz) - r) + n_ * r
    m.add(q @ R.T + p, k, c, n=unit_rows(n_) @ R.T, uv=q)


def unit_rows(a):
    return a / np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


# ------------------------------------------------------------------ mobil
def loft(m, st, k, at, R, e=3.6, n=29, c=0.):
    """Badan mobil: st = baris (z, setengah lebar, y bawah, y atas); penampang superelips."""
    st = np.array(st, float)
    zz = np.linspace(st[0, 0], st[-1, 0], max(len(st) * 4, 18))
    from scipy.interpolate import PchipInterpolator
    w, y0, y1 = PchipInterpolator(st[:, 0], st[:, 1:])(zz).T
    a = np.linspace(0, 2 * pi, n)
    ca, sa = np.cos(a), np.sin(a)
    x = np.sign(ca) * np.abs(ca) ** (2 / e)
    y = np.sign(sa) * np.abs(sa) ** (2 / e)
    q = np.stack([w[:, None] * x, ((y0 + y1) / 2)[:, None] + ((y1 - y0) / 2)[:, None] * y,
                  np.broadcast_to(zz[:, None], (len(zz), n))], -1)
    ends = [q[:1].mean(1, keepdims=True).repeat(n, 1), q, q[-1:].mean(1, keepdims=True).repeat(n, 1)]
    q = np.concatenate(ends)
    m.add(q @ R.T + at, k, c, uv=q)


def roda(m, c, R, spin=0., r=.66, k=EMAS, side=1, detail=True):
    A = R @ roll(-pi / 2 * side)                               # sumbu bubut ke arah luar
    m.shape(c, [.01, r * .93, r, r, r * .93, r * .66, r * .62], [-.2, -.2, -.14, .12, .19, .2, .13], HITAM, R=A, n=25)
    m.shape(c, [r * .64, r * .6, .01], [.12, .15, .13], BESI, R=A, n=21)
    if detail:
        S = A @ rot(spin)
        for j in range(5):
            d = rot(j * 2 * pi / 5) @ V(1, 0, 0)
            m.rod(c + S @ (V(0, .17, 0) + d * .06), c + S @ (V(0, .17, 0) + d * r * .6), .062, k, n=6)
        m.ball(c + S @ V(0, .18, 0), (.13, .05, .13), k, R=S)


BUMPER_Z = -3.96


def mobil(m, o, yaw=0., cat='hitam', lis=KROM, spin=0., steer=0., pitch=0., bank=0., terbuka=False, bumper=True,
          detail=True, plat='B 1 L', L=1., kecil=False, penyok=False):
    """Mobil menghadap +Z lokal, o = titik tanah di tengah. Panjang 8 (L mengalikan)."""
    R = rot(yaw) @ roll(bank) @ tilt(pitch)
    k = CAT[cat]

    def at(x, y, z):
        return o + R @ V(x, y, z * L)

    W = 1.7 if not kecil else 1.42
    h = 1.72 if not kecil else 1.8
    body = [(-3.95, W * .84, .62, h * .84), (-3.7, W * .95, .46, h * .95), (-2.4, W, .38, h), (0, W * 1.01, .36, h * .99),
            (1.6, W, .38, h * .97), (3.2, W * .95, .42, h * .84), (3.8, W * .86, .5, h * .74), (3.98, W * .7, .62, h * .62)]
    loft(m, [(z * L, *r) for z, *r in body], k, o, R)
    if not terbuka:
        cab = ([(-2.6, W * .72, h - .25, h + .05), (-1.7, W * .8, h - .2, h + 1.0), (0, W * .82, h - .2, h + 1.12),
                (.9, W * .8, h - .2, h + .95), (2.0, W * .72, h - .25, h + .0)] if not kecil else
               [(-3.2, W * .76, h - .3, h + .5), (-2.8, W * .84, h - .2, h + 1.2), (0, W * .86, h - .2, h + 1.35),
                (.8, W * .84, h - .2, h + 1.2), (1.9, W * .74, h - .25, h + .05)])
        loft(m, [(z * L, *r) for z, *r in cab], KACA, o, R, e=3.2, n=25)
        t = cab[2][3]
        loft(m, [(-1.95 * L if not kecil else -2.8 * L, W * .6, t - .2, t - .08), (-1.2 * L, W * .76, t - .2, t + .05),
                 (.3 * L, W * .76, t - .2, t + .05), (.95 * L, W * .6, t - .3, t - .1)], k, o, R, e=3, n=21)
        for s in (-1, 1):
            m.rod(at(s * W * .82, h - .1, -.35), at(s * W * .72, t - .05, -.35), .07, k, n=6)
    else:
        # Ruang duduk: lubang gelap, bibir krom, jok merah, kaca depan hanya bingkainya.
        loft(m, [(-2.35 * L, W * .55, h - .3, h - .02), (-2.1 * L, W * .8, h - .3, h + .045), (1.0 * L, W * .82, h - .3, h + .045),
                 (1.3 * L, W * .6, h - .3, h - .02)], HITAM, o, R, e=4, n=21)
        for x in (-.75, .75):
            rbox(m, at(x, h + .28, -1.12), (1.05, .95, .3), MERAH, R=R @ tilt(-.12), r=.13)
        rbox(m, at(0, h + .28, -2.3), (2.5, .8, .28), MERAH, R=R @ tilt(-.12), r=.13)
        a, b = at(-W * .8, h, 1.25), at(-W * .7, h + .72, .85)
        c, d = at(W * .7, h + .72, .85), at(W * .8, h, 1.25)
        for p, q in ((a, b), (b, c), (c, d)):
            m.rod(p, q, .05, lis, n=8)
        wheel = at(-.75, h + .22, .55)
        A = R @ tilt(1.1)
        ring = [wheel + A @ V(.33 * cos(u), 0, .33 * sin(u)) for u in np.linspace(0, 2 * pi, 15)]
        for p, q in zip(ring, ring[1:]):
            m.rod(p, q, .035, HITAM, n=6)
    for s in (-1, 1):
        for z in (-2.45, 2.45):
            S = R @ rot(steer) if z > 0 else R
            m.shape(at(s * (W - .09), .68, z), [.82, .82, .01], [0, .1, .105], HITAM, R=R @ roll(-pi / 2 * s), n=25)
            roda(m, at(s * (W - .06), .66, z), S, spin * s, k=lis, side=s, detail=detail)
        m.ball(at(s * W * .66, h * .62, 3.84), (.3, .17, .16), 201, R=R)
        m.ball(at(s * W * .68, h * .7, -3.86), (.32, .13, .12), 202, R=R)
        if detail:
            for z in (-1.35, 1.35):
                m.box(at(s * W * 1.004, h * .62, z), (.02, h * .52, .025), HITAM, R=R)
            rbox(m, at(s * (W + .02), h * .76, -.85), (.07, .07, .36), lis, R=R, r=.03)
            rbox(m, at(s * (W + .16), h + .12, 1.15), (.32, .24, .2), k, R=R, r=.08)
            m.box(at(s * W * 1.0, .62, 0), (.05, .08, 3.2 * L), lis, R=R)
    rbox(m, at(0, .62, 3.98), (W * 1.5, .3, .22), lis, R=R, r=.1)
    if detail:
        for j in range(4):
            m.box(at(0, .84 + .1 * j, 3.96), (W * .72, .04, .1), lis, R=R)
    if bumper:
        rbox(m, at(0, .66, BUMPER_Z), (W * 1.66, .34, .26), lis, R=R, r=.12)
        m.box(at(0, .98, -4.0), (.95, .28, .04), KREM, R=R)
        label(m, plat, at(0, .98, -4.03), .78, .2, TULIS, R @ rot(pi))
    else:
        for s in (-1, 1):                                       # kabel putus menggantung
            m.rod(at(s * .9, .75, -3.9), at(s * .95, .35, -4.15), .03, KABEL, n=5)
            m.rod(at(s * .6, .7, -3.9), at(s * .5, .3, -4.05), .025, MERAH, n=5)
    if penyok:
        for p, s_ in ((at(W * .98, 1.1, 1.0), (.05, .3, .5)), (at(-W * .7, h * .9, 3.0), (.35, .08, .3))):
            m.ball(p, s_, BESI, R=R)
        rbox(m, at(.5, h * .9, 3.1), (.5, .06, .16), KUNING, R=R @ rot(.6), r=.03)   # plester kuning
        rbox(m, at(.5, h * .9 + .01, 3.1), (.5, .06, .16), KUNING, R=R @ rot(-.6), r=.03)
    return at


# ------------------------------------------------------------------ buku utang
NP = 15


def buku(m, c, R, u=1., tarik=0., getar=0., t=0., sc=1.):
    """Dua buku tebal berselang-seling. Sumbu Z lokal = arah tarikan. u = kemajuan menyusun 0..1.
    Mengembalikan dua titik pengait tali (ke -Z dan +Z)."""
    hooks = []
    T = .6
    for s, cover in ((-1, 173), (1, 174)):
        A = R @ (rot(0) if s < 0 else rot(pi))                  # halaman menjulur ke +Z lokal buku
        base = c + R @ V(getar * .02 * sin(t * 71 + s), getar * .02 * sin(t * 83 + 2 * s), s * (tarik * .1)) * sc

        def at(x, y, z):
            return base + A @ (V(x, y, z) * sc)
        # punggung buku, pengait besi, sampul bawah
        rbox(m, at(0, 0, -1.18), (1.5 * sc, (T + .12) * sc, .2 * sc), cover, R=A, r=.06 * sc)
        for x in (-.4, .4):
            m.box(at(x, 0, -1.2), (.12 * sc, (T + .16) * sc, .3 * sc), KROM, R=A)
        ring = [at(.2 * cos(a), 0, -1.42 + .16 * sin(a)) for a in np.linspace(0, 2 * pi, 11)]
        for p, q in zip(ring, ring[1:]):
            m.rod(p, q, .05 * sc, KROM, n=6)
        hooks.append(at(0, 0, -1.55))
        for i in range(-1, NP + 1):
            low = i == -1
            top = i == NP
            y = -T / 2 + T * (i + .5) / NP + (.5 if s > 0 else 0) * T / NP
            y = -T / 2 - (.03 if s < 0 else .062) if low else T / 2 + (.03 if s < 0 else .062) if top else y
            # Halaman yang belum disusun berdiri mengipas dan jatuh satu-satu.
            due = (max(i, 0) + (.5 if s > 0 else 0)) / (NP + .5) if not top else 1.
            fall = 1. if low else min(1., max(0., (u * 1.08 - due) / .06 + 0.0))
            fall = fall * fall * (3 - 2 * fall)
            ang = (1 - fall) * (1.62 + .3 * (i / NP))
            seg = 6
            rows = []
            z = -1.1
            yy = y
            ln = 1.72 if not (low or top) else 1.78
            for j in range(seg + 1):
                a = ang * (.8 + .3 * j / seg) + (.05 * sin(t * 9 + i) * (1 - fall))
                if j:
                    z += ln / seg * cos(a)
                    yy += ln / seg * sin(a)
                rows.append([at(-.68, yy, z), at(.68, yy, z)])
            g = np.array(rows)
            th = (.03 if (low or top) else .013) * sc
            nrm = A @ V(0, 1, 0)
            k = cover if (low or top) else KERTAS
            v = (i % 3) * .3 + (.05 if s > 0 else 0)
            ring_ = np.stack([g[:, 0] + nrm * th, g[:, 1] + nrm * th, g[:, 1] - nrm * th, g[:, 0] - nrm * th,
                              g[:, 0] + nrm * th], 1)
            m.add(ring_[:, ::-1], k, v, closed=False)
            m.add(np.stack([ring_[-1][[0, 1]], ring_[-1][[3, 2]]]), k, v, closed=False)
    if u > .985:                                                # judul terbaca dari sisi +X
        A = R @ np.column_stack([V(0, 0, -1), V(-1, 0, 0), up])
        top = c + R @ V(0, T / 2 + .15, .02) * sc
        m.box(top - A @ V(0, 0, .008), V(1.75, .72, .012) * sc, KREM, R=A)
        label(m, 'UTANG BU EM', top, 1.55 * sc, None, 161, A)
    return hooks


def rope(m, a, b, sag=0., r=.055, k=165, n=10):
    u = np.linspace(0, 1, n + 1)
    pts = [a + (b - a) * x - up * sag * 4 * x * (1 - x) for x in u]
    for p, q in zip(pts, pts[1:]):
        m.rod(p, q, r, k, n=7)


# ------------------------------------------------------------------ bangunan & perabot
def pohon(m, o, h=5.5, seed=0):
    rng = np.random.default_rng(seed)
    m.rod(o, o + V(.15, h * .6, 0), .2, TANAH, n=9)
    m.rod(o + V(.1, h * .42, 0), o + V(1.0, h * .68, .3), .1, TANAH, n=7)
    for j in range(8):
        a = j * 2.4
        p = o + V(1.1 * cos(a) * (j > 0), h * (.72 + .05 * (j % 4)), 1.1 * sin(a) * (j > 0))
        r = rng.uniform(.95, 1.45)
        m.ball(p, (r, r * .82, r), DAUN, rng.uniform(), n=13, m=9)
    m.shape(o, [1.0, 1.05, .95], [0, .05, .35], BETON, n=17)


def ruko(m, x, z, w, h, seed, nama=None, warna=None):
    """Ruko menghadap lajur (sumbu X). w = lebar sepanjang Z."""
    rng = np.random.default_rng(seed)
    s = 1. if x > 0 else -1.
    d = 7.
    o = V(x + s * d / 2, 0, z)
    m.box(o + up * h / 2, (d, h, w), 169, rng.uniform())
    m.box(o + V(0, h + .15, 0), (d + .5, .3, w + .3), BETON)
    if w > 3:
        for q in (-1, 1):
            zs = z + q * (w / 2 + .02)
            m.box(V(o[0], 3.5, zs), (d, .22, .1), BETON)
            for i in range(int((h - 1.6) // 2.8)):
                for j in (-2.2, 0, 2.2):
                    yy = 2.0 + i * 2.8
                    m.box(V(o[0] + j, yy, zs), (1.1, 1.35, .08), KACA, .6)
                    m.box(V(o[0] + j, yy, zs + q * .05), (.06, 1.35, .07), KREM)
                    m.box(V(o[0] + j, yy - .75, zs + q * .08), (1.35, .1, .25), BETON)
    f = x - s * .04
    R = rot(-pi / 2 * s)
    lantai = int((h - 3.6) // 2.8)
    # Lantai dasar: pintu lipat/etalase, kanopi garis, papan nama.
    m.box(V(f, 1.5, z), (.1, 2.9, w - .7), KACA if seed % 3 else BESI, .3)
    for j in range(int(w / .9)):
        zz = z - w / 2 + .6 + j * .9
        m.box(V(f - s * .06, 1.5, zz), (.05, 2.9, .06), KROM)
    kk = (MERAH, 230 + seed % 5)[seed % 2]
    for j in range(int(w / .55)):
        zz = z - w / 2 + .3 + j * .55
        m.box(V(f - s * .75, 3.25, zz), (1.6, .07, .53), kk if j % 2 else KREM, R=roll(.22 * s))
    m.box(V(f - s * .1, 4.1, z), (.16, .95, w - .5), warna or (KUNING if seed % 2 else 230 + (seed + 1) % 5))
    if nama:
        fit(m, nama, V(f - s * .2, 4.1, z), w - 1.0, .66, TULIS if (warna or KUNING) == KUNING or seed % 2 else KREM, R)
    for i in range(lantai):
        y = 5.9 + i * 2.8
        for j in range(max(1, int(w // 2.1))):
            zz = z - w / 2 + 1.2 + j * 2.1
            m.box(V(f, y, zz), (.08, 1.35, 1.1), KACA, .6)
            m.box(V(f - s * .05, y, zz), (.07, 1.35, .06), KREM)
            m.box(V(f - s * .1, y - .75, zz), (.25, .1, 1.35), BETON)
            if rng.uniform() < .4:
                rbox(m, V(f - s * .3, y - 1.15, zz), (.45, .55, .85), KREM, r=.06)
    if seed % 2:
        p = o + V(0, h + .3, 0)
        m.shape(p, [.9, .95, .9, .02], [.0, .1, 1.5, 1.8], 176, n=19)


def warung(m):
    """Warung Bu Em: meja depan terbuka, stoples, renceng saset, papan larangan ngutang."""
    o = WARUNG
    R = rot(pi / 2)                                            # menghadap +X

    def at(x, y, z):                                           # x = sepanjang lajur, z = ke arah lajur
        return o + R @ V(x, y, z)
    m.box(at(0, 2.3, -2.2), (7.4, 4.6, .15), 169, .8, R=R)
    for s in (-1, 1):
        m.box(at(3.65 * s, 2.3, -.8), (.15, 4.6, 2.9), 169, .8, R=R)
        m.rod(at(3.5 * s, 0, 2.6), at(3.5 * s, 4.1, 2.6), .08, KAYU)
    for j in range(14):
        m.box(at(-3.65 + .56 * j, 4.35, 1.0), (.54, .07, 4.2), MERAH if j % 2 else KREM, R=R @ tilt(.14))
        m.box(at(-3.65 + .56 * j, 3.9, 3.06), (.54, .34, .05), MERAH if j % 2 else KREM, R=R)
    rbox(m, at(0, 1.42, .75), (6.8, .16, 1.15), KAYU, .5, R=R, r=.06)
    m.box(at(0, .68, .85), (6.5, 1.35, .8), 177, R=R)
    m.box(at(0, 5.25, 1.6), (6.4, 1.2, .14), 173, R=R)
    fit(m, 'WARUNG BU EM', at(0, 5.25, 1.68), 5.7, .8, KREM, R)
    m.box(at(0, .72, 1.27), (3.6, .8, .05), KREM, R=R)
    fit(m, 'DILARANG NGUTANG', at(0, .86, 1.3), 3.3, .34, 161, R)
    fit(m, 'kecuali Kas', at(0, .5, 1.3), 1.6, .24, TULIS, R)
    for y in (2.1, 2.9, 3.6):                                   # rak belakang penuh barang
        m.box(at(0, y, -1.95), (7.0, .08, .55), KAYU, R=R)
        for j in range(15):
            p = at(-3.3 + .47 * j, y + .05, -1.95)
            kk = 230 + (j * 3 + int(y * 10)) % 5
            if (j + int(y)) % 3:
                rbox(m, p + up * .24, (.3, .42, .3), kk, r=.05)
            else:
                m.shape(p, [.13, .13, .06, .06], [0, .34, .44, .54], kk, n=11)
    for j in range(5):                                          # stoples
        p = at(-2.9 + .5 * j, 1.5, .75)
        m.shape(p, [.19, .2, .2, .17], [0, .04, .4, .46], (165, 230, 232, 233, 176)[j], n=15)
        m.shape(p + up * .46, [.18, .18, .01], [0, .1, .11], MERAH, n=15)
    for j in range(8):                                          # renceng saset
        for i in range(5):
            m.box(at(-3.2 + .32 * j, 3.7 - .25 * i, 1.9), (.24, .22, .03), 230 + (j + i % 2) % 5,
                  R=R @ roll(.06 * sin(i + j)))
    for s in (-1, 1):
        p = at(2.3 + .9 * s, 0, 2.3)
        m.shape(p, [.42, .36, .34, .01], [0, .8, .86, .9], (173, 171)[s > 0], n=17)
    m.shape(at(-4.4, 0, 1.6), [.3, .36, .36, .15, .12], [0, .1, .95, 1.2, 1.35], 171, n=17)      # galon


def gerobak(m, tumpah=0.):
    o = BAKSO
    R = rot(pi / 2)

    def at(x, y, z):
        return o + R @ V(x, y, z)
    rbox(m, at(0, 1.35, 0), (3.2, 1.2, 1.6), 171, R=R, r=.1)
    m.box(at(0, 1.4, .82), (2.7, .62, .03), KREM, R=R)
    fit(m, 'BAKSO MANG KYU', at(0, 1.4, .85), 2.5, .4, 161, R)
    rbox(m, at(0, 2.0, 0), (3.4, .1, 1.75), KROM, R=R, r=.04)
    for x in (-1.5, 1.5):
        for z in (-.7, .7):
            q = at(x, 3.95, z) if not tumpah else at(x * (1 + .35 * tumpah), 3.95 - 1.2 * tumpah, z - 1.1 * tumpah)
            m.rod(at(x, 2, z), q, .05, KROM)
    for j in range(8):                                          # atap; terpental ke belakang kalau tertimpa
        A = R @ tilt(-1.25 * tumpah)
        c = at(0, 4.0 + 1.4 * sin(pi * tumpah) - 2.2 * tumpah, -2.0 * tumpah)
        m.box(c + R @ V(-1.75 + .5 * j, 0, 0), (.48, .08, 2.2), MERAH if j % 2 else KREM, R=A)
    m.shape(at(-.85, 2.02, 0), [.5, .52, .52, .45, .42], [0, .05, .7, .74, .72], KROM, n=21)
    for x in (-1.0, 1.0):
        for z in (-.86, .86):
            m.ball(at(x, .55, z), (.55, .55, .09), HITAM, R=R)
            m.ball(at(x, .55, z * 1.08), (.22, .22, .05), KROM, R=R)
    for j in range(5):
        m.shape(at(.4 + .26 * j, 2.05, .35), [.08, .16, .17], [0, .1, .16], KREM, n=13)
    for j in range(4):
        m.shape(at(.5 + .3 * j, 2.05, -.4), [.09, .09, .04, .04], [0, .3, .42, .5], (161, 165, 233, 161)[j], n=11)


def palang(m, buka=0., rusak=0.):
    """Palang parkir; buka 0..1, rusak 0..1 (batang patah jatuh)."""
    o = V(-3.0, 0, GATE_Z)
    K = roll(.28 * rusak) @ tilt(.18 * rusak)
    rbox(m, o + K @ V(0, .85, 0), (.8, 1.7, .8), KUNING, R=K, r=.1)
    for j in range(3):
        m.box(o + K @ V(0, .45 + .42 * j, .41), (.82, .16, .02), HITAM, R=K)
        m.box(o + K @ V(0, .45 + .42 * j, -.41), (.82, .16, .02), HITAM, R=K)
    a = 1.35 * buka * (1 - rusak) - .1 * rusak
    p = o + K @ V(0, 1.5, 0)
    A = K @ roll(a)
    n = 9
    for j in range(n):
        B = A
        q = p + A @ V(.35 + .66 * j, 0, 0)
        if rusak > 0 and j >= 5:                               # ujung batang patah menggantung
            root = p + A @ V(.35 + .66 * 4.5, 0, 0)
            B = A @ roll(-1.1 * rusak)
            q = root + B @ V(.66 * (j - 4.5), 0, 0)
        rbox(m, q, (.68, .24, .16), 161 if j % 2 else KREM, R=B, r=.06)
    m.ball(p, (.2, .2, .3), KROM)


def pos_parkir(m):
    o = BOOTH
    for x in (-1, 1):
        for z in (-1, 1):
            m.rod(o + V(x, 0, z), o + V(x, 3.6, z), .08, KROM)
    m.box(o + up * .75, (2.1, 1.5, 2.1), 177)
    m.box(o + up * 2.3, (1.9, 1.5, 1.9), KACA, .4)
    rbox(m, o + up * 3.7, (2.8, .28, 2.8), KUNING, r=.1)
    m.box(o + V(0, 4.25, 0), (2.2, .8, .16), 171)
    fit(m, 'PARKIR 5.000', o + V(0, 4.25, .1), 2.0, .5, KREM)
    fit(m, 'PARKIR 5.000', o + V(0, 4.25, -.1), 2.0, .5, KREM, rot(pi))


def tiang(m):
    o = TIANG
    rbox(m, o + up * .3, (2.0, .6, 2.0), BETON, r=.12)
    m.shape(o + up * .5, [.42, .4, .36, .3], [0, .1, 2.0, 9.], BETON, n=21)
    for j in range(5):
        m.shape(o + up * (.65 + .42 * j), [.425, .42], [0, .21], KUNING if j % 2 else HITAM, n=21)
    for s in (-1, 1):
        m.rod(o + V(0, 9.2, 0), o + V(1.7 * s, 9.7, 0), .1, BESI)
        rbox(m, o + V(2.0 * s, 9.65, 0), (1.1, .2, .5), BESI, r=.08)
    rbox(m, o + V(0, 4.6, .42), (1.7, 1.0, .08), 171, r=.04)
    fit(m, 'KELUAR', o + V(0, 4.6, .48), 1.4, .5, KREM)


def kerucut(m, p, k=176):
    m.box(p + up * .04, (.62, .08, .62), HITAM)
    m.shape(p, [.26, .2, .07, .01], [.06, .3, .92, .95], k, n=15)
    m.shape(p, [.193, .14], [.4, .6], KREM, n=15)


NAMA = ['FOTOKOPI', 'MIE AYAM', 'TOKO JAYA', 'CUKUR RAMBUT', 'PULSA MURAH', 'BENGKEL', 'APOTEK', 'KOPI SUSU',
        'LAUNDRY', 'TOKO EMAS', 'AYAM GEPREK', 'OPTIK', 'WARNET', 'TOKO BUAH']


def world(m):
    rng = np.random.default_rng(7)
    m.box(V(0, -.1, -40), (400, .2, 400), ASPAL)
    for s in (-1, 1):                                          # trotoar
        m.box(V(s * 14.6, .1, -52), (3.2, .22, 78), BETON)
    m.box(V(0, .05, 13.5), (60, .02, 9), 151)                  # jalan raya melintang di luar gerbang
    warna = ['biru', 'putih', 'merah', 'perak', 'hijau', 'jingga', 'toska']
    for s in (-1, 1):
        for i, z in enumerate(np.arange(-28., -100., -4.6)):
            if rng.uniform() < .1:
                kerucut(m, V(s * 6.2, 0, z))
                continue
            kecil = rng.uniform() < .4
            mobil(m, V(s * (8.6 + rng.uniform(-.3, .3)), 0, z), -pi / 2 * s + (pi if rng.uniform() < .3 else 0),
                  warna[int(rng.integers(0, 7))], detail=False, kecil=kecil, L=.9 if kecil else 1.)
    for s in (-1, 1):
        z = 3.5
        i = 0
        while z > -104:
            w = float(rng.uniform(6, 9.5))
            if s < 0 and -20.5 < z - w / 2 < -4.5:             # celah untuk warung
                z -= 1.
                continue
            ruko(m, 16.3 * s, z - w / 2, w - .15, float(rng.uniform(6.8, 13.5)), i * 2 + (s > 0),
                 NAMA[(i * 2 + (s > 0) * 5) % len(NAMA)])
            z -= w
            i += 1
    for j in range(46):                                         # gedung jauh
        a = rng.uniform(0, 2 * pi)
        r = rng.uniform(70, 150)
        p = V(r * cos(a), 0, r * sin(a) - 45)
        if abs(p[0]) < 26 and p[2] < 30:
            p[0] = np.sign(p[0] + .1) * rng.uniform(28, 60)
        h = rng.uniform(12, 38)
        m.box(p + up * h / 2, (rng.uniform(8, 16), h, rng.uniform(8, 16)), 168, rng.uniform())
    for j in range(9):                                          # deretan di ujung belakang & seberang jalan
        ruko_x = -36 + j * 9
        m.box(V(ruko_x, 4.5, 25), (8.6, 9 + 3 * (j % 3), 6), 169, (j * .37) % 1)
        m.box(V(ruko_x, 2.9, 21.9), (8.2, .9, .1), 230 + j % 5)
        fit(m, NAMA[(j + 3) % len(NAMA)], V(ruko_x, 2.9, 21.84), 6.4, .6, KREM, rot(pi))
        m.box(V(ruko_x, 1.2, 21.95), (7.4, 2.2, .1), KACA)
        hh = 10 + 4 * (j % 3)
        m.box(V(ruko_x, 5, -112), (8.8, hh, 6), 169, (j * .61) % 1)
        m.box(V(ruko_x, 2.9, -108.9), (8.2, .9, .1), 230 + (j + 2) % 5)
        fit(m, NAMA[(j + 1) % len(NAMA)], V(ruko_x, 2.9, -108.84), 6.4, .6, KREM)
        m.box(V(ruko_x, 1.2, -108.95), (7.4, 2.2, .1), KACA)
        for i in range(int((5 + hh / 2 - 3.8) // 2.6)):
            for q in (-2.8, 0, 2.8):
                m.box(V(ruko_x + q, 4.9 + i * 2.6, -108.95), (1.3, 1.4, .1), KACA, .6)
                m.box(V(ruko_x + q, 4.1 + i * 2.6, -108.85), (1.6, .1, .25), BETON)
    warung(m)
    pos_parkir(m)
    tiang(m)
    for i, (x, z) in enumerate(((15.4, -4.8), (15.4, -14.2), (12.7, -25), (-12.8, -22), (-12.7, -2.4), (12.6, 3.4))):
        pohon(m, V(x, 0, z), 5.2 + .4 * (i % 3), i)
    for i, z in enumerate(np.arange(-34, -100, -11.)):
        for s in (-1, 1):
            pohon(m, V(13.2 * s, 0, z + 3 * s), 5.4 + .5 * (i % 3), 20 + i * 2 + (s > 0))
    for x, z in ((3.4, 3.2), (3.6, 4.6), (4.4, -13.4), (-4.2, -14.2), (3.6, -15.2), (-2.7, 8)):
        kerucut(m, V(x, 0, z))
    # Mobil parkir di kanan area pertarungan, motor-motoran, kursi, kardus.
    mobil(m, V(13.2, 0, -2.2), -pi / 2, 'biru', kecil=True, L=.9)
    mobil(m, V(13.4, 0, -7.2), -pi / 2 + pi, 'putih', L=.95)
    mobil(m, V(13.2, 0, -11.8), -pi / 2, 'jingga', kecil=True, L=.9)
    mobil(m, V(13.4, 0, -16.6), -pi / 2, 'hijau', L=.95)
    mobil(m, V(13.3, 0, -21.4), -pi / 2, 'merah', L=.95)
    for j in range(5):
        rbox(m, V(-9.4 + .1 * (j % 2), .42 + .8 * (j % 3), -3.2 - 1.1 * (j // 3)), (1.0, .78, .95), KAYU, .4, R=rot(.2 * j), r=.05)
    for j in range(7):                                          # umbul-umbul di atas lajur
        z = -20 - 13 * j
        pts = [V(x, 7.4 - 1.0 * (1 - (x / 12.) ** 2), z) for x in np.linspace(-12, 12, 17)]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            m.rod(p, q, .02, KABEL, n=4)
            c = (p + q) / 2
            g = np.array([[c + V(-.42, 0, 0), c + V(.42, 0, 0)], [c + V(-.02, -.85, 0), c + V(.02, -.85, 0)]])
            m.add(g, 230 + (i + j) % 5, closed=False)
            m.add(g[:, ::-1], 230 + (i + j) % 5, closed=False)
        for s in (-1, 1):
            m.rod(V(12 * s, 0, z), V(12 * s, 7.5, z), .08, BESI)
    # Latar set jauh: parkiran yang sama supaya penjelasan tetap di dunia cerita.
    m.box(V(300, -.1, 35), (190, .2, 190), ASPAL)
    for c in (LAB, DEREK):
        for j in range(9):
            x = -30 + j * 7.4
            h = 9 + 4 * (j % 3)
            m.box(c + V(x, h / 2, -24), (7.1, h, 5), 169, (j * .41) % 1)
            m.box(c + V(x, 3.6, -21.4), (6.6, 1., .12), 230 + j % 5)
            fit(m, NAMA[j], c + V(x, 3.6, -21.3), 5.6, .7, KREM)
            m.box(c + V(x, 1.5, -21.4), (6.2, 2.7, .1), KACA)
            for i in range(3):
                m.box(c + V(x - 2 + 2 * i, 6.4, -21.45), (1.2, 1.4, .1), KACA)
        for j in range(5):
            pohon(m, c + V(-16 + 8 * j + 2, 0, -17.5), 5.5, 60 + j)
        for j in range(7):
            mobil(m, c + V(-18 + 6 * j, 0, -12.5), 0, warna[j], detail=False, kecil=j % 2 == 0)


def shader():
    here = Path(__file__).parent
    return (here / 'parkir.glsl').read_text(encoding='utf-8') + (here / 'portrait.glsl').read_text(encoding='utf-8')
