"""Alat bentuk bersama: huruf, kotak halus, mobil. Material 150-199 dilukis gang.glsl."""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from engine.core import V, rot, roll, tilt, up, eye3, unit
from engine.export import _font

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


