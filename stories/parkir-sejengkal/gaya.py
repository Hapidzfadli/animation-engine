"""Uji gaya: enam gambar kunci, satu detik per gambar. Bukan adegan final."""
import sys
from math import pi, sin, cos
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec  # noqa: E402
from engine.core import V, rot, roll, tilt, up  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

SUNS['gsiang'] = ((-.1, .74, .66), 0., 0.)
SUNS['gsenja'] = ((-.3, .5, .81), 0., 0.)
SUNS['gmalam'] = ((-.45, .75, -.48), 0., 0.)
SUNS['gpagi'] = ((-.16, .6, .78), 0., 0.)
import gang as G  # noqa: E402
from gang import PX, LM, SELA  # noqa: E402
from bahan import mobil, rbox, label, fit, KREM, HITAM, KROM, KAYU, KUNING, MERAH, BESI, EMAS, TULIS  # noqa: E402
from engine.characters import pose  # noqa: E402
from busana import shell, ring, collar, apron, belt  # noqa: E402
import busana  # noqa: E402


def orang(n, gaya, baju, rambut='#1a1423', topi=None, ex='smile'):
    kw = dict(hair=rambut, cheek='#ffb1ad', expression=ex)
    if topi:
        kw['hat'] = topi
    return CharacterSpec(n, gaya, '#fffefa', baju, baju, **kw)


BAGAS = orang('Bagas', 'swept', '#35c98f')
KOPI = orang('PakKopi', 'plain', '#ffb52e')
RT = orang('PakRT', 'swept', '#7a3fb0', '#8a8590')
BUDE = orang('Bude', 'curl', '#ff5f8f', '#2b1830')
UDIN = orang('Udin', 'knit', '#2f8df0', topi='#ff5a2a')
BAKSO = orang('Bakso', 'plain', '#f4553d')
CAST = (BAGAS, KOPI, RT, BUDE, UDIN, BAKSO)


def planted(o, yaw, pid, wide=.24):
    A = rot(yaw)
    return [(o + A @ V(-wide, 0, .04), pid, A), (o + A @ V(wide, 0, -.04), pid + 1, A)]


def tokoh(m, t, spec, o, yaw, tangan=None, **kw):
    o = np.asarray(o, float)
    A = rot(yaw)
    h = tangan or [o + A @ V(-.62, 1.35, .15), o + A @ V(.62, 1.35, .15)]
    m.shade(o, .5, .32)
    hd, H = pose(m, t, spec, o, yaw=yaw, feet=planted(o, yaw, 10 * (CAST.index(spec) + 1)), hands=h, **kw)
    B = A @ roll(kw.get('bank', 0.)) @ tilt(kw.get('lean', 0.))
    hip = hd - B @ V(0, 1.49, .082)
    n = spec.name
    atas, bawah = dict(Bagas=(241, 248), PakKopi=(242, 245), PakRT=(243, 248), Bude=(244, 244), Udin=(247, 248), Bakso=(173, 248))[n]
    shell(m, hip, B, atas, .3, 1.02, 1.09, n=9)
    shell(m, hip, B, bawah, .0, .32, 1.1, n=7)
    if n in ('PakKopi', 'PakRT'):
        collar(m, hip, B, atas, .09)
    if n == 'Bakso':
        apron(m, hip, B, 159)
        m.rod(hip + B @ V(-.34, 1.0, .1), hip + B @ V(.3, 1.02, .12), .07, 184)
    if spec is KOPI:
        m.shape(hd, [.47, .5, .47, .44, .01], [.2, .24, .56, .62, .63], HITAM, R=H, n=33)
    return hd, H


def tetangga(m):
    mobil(m, V(PX, 0, SELA), 0, 'toska', kecil=True, L=LM, plat='B 2 K')
    mobil(m, V(PX, 0, -SELA), 0, 'putih', kecil=True, L=LM, plat='B 7 T')


def animate(m, t):
    i = int(t)
    tetangga(m)
    M = 'merah'
    if i == 0:                                                 # hook: mobil digoyang masuk
        x = .35
        mobil(m, V(x, .5, 0), 0, M, kecil=True, L=LM, bank=.17, plat='B 4 S')
        for j in range(14):
            a = j * 2.4
            m.air.emit(V(x + 1.4 * cos(a), .2 + .1 * (j % 3), 3. * sin(a)), .35 + .1 * (j % 3), .4, 1, j)
        for s, o, z in ((BAGAS, V(-1.55, 0, 2.2), 1.9), (RT, V(-2.0, 0, -.6), -.4)):
            tokoh(m, t, s, o, pi / 2 - .15, [V(-1.0, 1.35, z + .55), V(-1.0, 1.35, z - .1)], lean=.2, turn=-1.0 if s is not RT else -.9,
                  expression={'Bagas': 'determined', 'PakRT': 'surprised', 'Udin': 'squint'}[s.name])
        tokoh(m, t, UDIN, V(1.5, 0, 3.7), pi - .3, [V(.6, 1.2, 3.4), V(1.4, 1.25, 3.4)], lean=.25, turn=1.5, expression='squint')
        tokoh(m, t, BUDE, V(-3.6, 0, -4.4), .55, [V(-4.0, 3.2, -3.9), V(-2.9, 3.3, -3.9)], expression='smile')
    elif i == 1:                                               # sejengkal
        mobil(m, V(-1.2, 0, .3), 0, M, kecil=True, L=LM, plat='B 4 S')
        o = V(2.2, 0, .5)
        tokoh(m, t, BAGAS, o, -1.1, [V(1.2, 1.9, 1.3), V(3.0, 1.55, 2.4)], turn=.3, expression='sad')
        for s, y0, oo in ((KOPI, 1.0, V(3.7, 0, -1.0)),):
            tokoh(m, t, s, oo, -.75, [oo + V(-.9, 2.2, .7), oo + V(.2, 1.5, .7)], turn=.1, expression='smile')
    elif i == 2:                                               # taruhan kopi, senja
        mobil(m, V(-.2, 0, .6), .35, M, kecil=True, L=LM, plat='B 4 S')
        rbox(m, V(-3.1, .75, 6.0), (2.6, .16, 1.3), KAYU, r=.06)
        for x in (-4.2, -2.0):
            for z in (5.5, 6.5):
                m.rod(V(x, 0, z), V(x, .7, z), .07, KAYU)
        for j in range(3):
            g = V(-3.7 + .6 * j, .84, 6.2)
            m.shape(g, [.13, .15, .16, .14, .01], [0, .05, .36, .36, .3], 172, n=15)
            m.shape(g, [.13, .01], [.31, .311], TULIS_ := 163, n=15)
        tokoh(m, t, KOPI, V(-3.9, 0, 4.7), .5, [V(-4.0, 1.7, 5.4), V(-3.0, 2.3, 5.4)], nod=-.18, expression='smile')
        tokoh(m, t, BUDE, V(-2.3, 0, 4.2), .1, [V(-2.7, 1.5, 4.8), V(-1.6, 3.4, 4.6)], nod=-.1, expression='smile')
        tokoh(m, t, RT, V(-.9, 0, 5.1), -.35, [V(-1.4, 1.6, 5.7), V(-.6, 2.5, 5.8)], expression='squint')
    elif i == 3:                                               # malam: antrean
        mobil(m, V(.5, 0, .9), .75, M, kecil=True, L=LM, plat='B 4 S')
        tokoh(m, t, BAGAS, V(-.9, 0, 5.6), .1, [V(-1.4, 3.35, 5.8), V(-.4, 3.35, 5.8)], nod=.08, expression='surprised')
        gerobak(m, V(-2.6, 0, -2.0))
        tokoh(m, t, BAKSO, V(-3.3, 0, .1), .2, [V(-3.8, 1.5, .5), V(-2.7, 2.6, .6)], expression='determined')
        tokoh(m, t, UDIN, V(-.7, 0, -3.4), .0, [V(-1.2, 2.5, -2.9), V(-.2, 2.5, -2.9)], expression='determined')
        for p in G.LAMPU[:2]:
            for j in range(5):
                m.air.emit(p - up * (.5 + 1.0 * j), .5 + .33 * j, .07, 2, j)
    elif i == 4:                                               # potongan ban
        ban(m, V(-1.2, 0, 1.0))
    else:                                                      # pagi: tak bisa keluar
        mobil(m, V(PX - .05, 0, 0), 0, M, kecil=True, L=LM, plat='B 4 S')
        o = V(-.6, 0, .9)
        tokoh(m, t, BAGAS, o, .1, [o + V(-.55, 1.3, .2), o + V(.45, 2.6, .5)], turn=.25, expression='sad')
        rbox(m, o + V(-.6, .95, .25), (.75, .55, .22), KAYU, r=.07)


def gerobak(m, o):
    def at(x, y, z):
        return o + V(x, y, z)
    rbox(m, at(0, 1.3, 0), (2.4, 1.15, 1.3), 171, r=.1)
    m.box(at(0, 1.35, .66), (2.0, .6, .03), KREM)
    fit(m, 'BAKSO', at(0, 1.35, .69), 1.8, .42, 161)
    for x in (-1.1, 1.1):
        for z in (-.55, .55):
            m.rod(at(x, 1.8, z), at(x, 3.7, z), .045, KROM)
        m.ball(at(x * .85, .5, .7), (.5, .5, .08), HITAM)
        m.ball(at(x * .85, .5, .76), (.2, .2, .05), KROM)
    for j in range(7):
        m.box(at(-1.35 + .45 * j, 3.8, .1), (.43, .08, 1.8), MERAH if j % 2 else KREM, R=tilt(.12))
    m.shape(at(-.6, 1.88, 0), [.42, .44, .44, .38, .02], [0, .05, .6, .64, .66], KROM, n=21)
    m.ball(at(.5, 3.2, .3), .14, 196)
    for j in range(5):
        m.air.emit(at(-.6 + .1 * sin(j), 2.6 + .3 * j, 0), .2 + .1 * j, .25 - .04 * j, 3, j)


def ban(m, o):
    """Ban sebesar rumah: beban dari atas, telapak menempel di paving."""
    r = 1.75
    A = roll(pi / 2)
    m.shape(o + up * r, [.9, r * .94, r, r, r * .94, .95, .9], [-.62, -.62, -.45, .45, .62, .62, .5], HITAM, R=A, n=49)
    for s in (-1, 1):
        m.shape(o + up * r + V(-.5 * s, 0, 0), [1.05, .98, .3, .01], [0, .1, .16, .17], KROM, R=roll(pi / 2 * s), n=33)
    for j in range(26):
        a = j * 2 * pi / 26
        for x in (-.28, .28):
            m.box(o + up * r + V(x, r * cos(a), r * sin(a)), (.42, .1, .2), 156, R=tilt(a) @ rot(.4 * np.sign(x)))
    for z in (-.75, 0, .75):
        panah(m, o + V(0, r * 2 + 1.5, z), o + V(0, r * 2 + .25, z), 200)
    tokoh(m, 4.5, UDIN, o + V(-1.6, 0, 1.9), .5, [o + V(-1.9, 1.5, 2.3), o + V(-.75, 1.9, 1.7)], turn=.1, expression='surprised')


def panah(m, a, b, k, r=.13):
    d = b - a
    n = np.linalg.norm(d)
    d = d / n
    from engine.core import align
    m.rod(a, a + d * (n - .4), r, k, n=13)
    m.shape(a + d * (n - .42), [r * 2.4, r * 2.4, .01], [0, .03, .44], k, R=align(d), n=17)


def shot(n, i, p, q, f, light, sh=None, b=0.):
    return Shot(n, float(i), [(i - .5, p, q, f, b), (i + 1.5, p, tuple(np.array(q) + (.01, 0, 0)), f, b)], light,
                (sh or q, 17), rim=.35, face=1.)


shots = [
    shot('hook', 0, (-1.7, 3.0, 13.4), (-.35, 2.6, 0), 51, 'gsiang', b=-5),
    shot('sejengkal', 1, (-3.0, 5.4, 10.8), (1.5, 1.5, 0), 46, 'gsiang', b=3),
    shot('taruhan', 2, (-1.9, 2.9, 14.0), (-2.3, 2.5, 4.), 47, 'gsenja'),
    shot('antre', 3, (-1.2, 3.8, 14.2), (-1.3, 2.9, 0), 48, 'gmalam', b=2),
    shot('ban', 4, (-3.3, 2.9, 11.6), (-1.5, 2.8, 1.2), 48, 'gmalam', b=-3),
    shot('pagi', 5, (-3.6, 3.6, 10.6), (.9, 2.0, .2), 48, 'gpagi'),
]
scene = Scene(length=6., shots=shots, world=G.world, animate=animate, cast=CAST, mark='PZClip', ink=2.4,
              shader=G.shader((1.6, 2.98, 4.98)))
