"""Bunyi sintetis untuk Pelurumu Ketinggalan (dibuat sendiri, bebas lisensi).

python stories/pelurumu-ketinggalan/musik.py  ->  sfx/gen/pelurumu/*.wav
- musik.wav  : trek musik penuh mengikuti linimasa (pesta, berhenti, aksi, sains, tegang, penutup)
- dering.wav : nada dering dangdut dari ponsel (tipis, seperti speaker HP)
- ting.wav   : bel lift
- klik.wav   : pelatuk kosong
- tembak_air.wav : tembakan teredam terdengar dari bawah air (dari tembak1.wav Freesound, low-pass)
- gulung.wav : desis gulung balik
"""
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'sfx' / 'gen' / 'pelurumu'
rng = np.random.default_rng(23)


def t_(sec):
    return np.arange(int(SR * sec)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, fs=SR, btype='low', output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, fs=SR, btype='high', output='sos'), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], fs=SR, btype='band', output='sos'), x)


def put(buf, at, s, gain=1., pan=0.):
    i = int(at * SR)
    if i >= len(buf):
        return
    s = s[: len(buf) - i]
    L, R = np.sqrt(.5 - .45 * pan), np.sqrt(.5 + .45 * pan)
    buf[i:i + len(s), 0] += s * gain * L
    buf[i:i + len(s), 1] += s * gain * R


def kick(d=.35):
    t = t_(d)
    f = 48 + 110 * np.exp(-t * 32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 1.0


def snare(d=.22):
    t = t_(d)
    n = bp(rng.normal(size=len(t)), 900, 7000)
    return (n / n.std() * .5 + .4 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 18)


def hat(d=.06, open_=False):
    t = t_(d if not open_ else .25)
    n = hp(rng.normal(size=len(t)), 7000)
    return n / n.std() * np.exp(-t * (60 if not open_ else 14)) * .35


def clap(d=.25):
    t = t_(d)
    n = bp(rng.normal(size=len(t)), 1000, 5000)
    n = n / n.std()
    env = sum(np.exp(-np.maximum(t - k * .011, 0) * 60) * (t >= k * .011) for k in range(3)) * .5 + np.exp(-t * 14) * .5
    return n * env * .5


def saw(f, d, cut=2500, a=.005, r=.12):
    t = t_(d)
    ph = (f * t) % 1
    x = 2 * ph - 1 + .5 * (2 * ((f * 1.005 * t) % 1) - 1)
    env = np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    return lp(x, cut) * env


def sine(f, d, a=.005, decay=4.):
    t = t_(d)
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / a) * np.exp(-t * decay)


def kendang(kind, d=.3):
    """'dang' = tung rendah melengkung, 'dut' = tak pendek."""
    t = t_(d)
    if kind == 'dang':
        f = 95 + 70 * np.exp(-t * 18) + 30 * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    n = bp(rng.normal(size=len(t)), 300, 2500)
    return (np.sin(2 * np.pi * 320 * t) * .6 + n / n.std() * .25) * np.exp(-t * 30)


# ------------------------------------------------------------------ musik penuh
LENGTH = 88.3


def section_house(buf, t0, t1, bpm=124, gain=1., chords=None, bass=True, arp=True):
    beat = 60 / bpm
    chords = chords or [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
    n = 0
    t = t0
    while t < t1 - .05:
        bar = n // 4
        put(buf, t, kick(), .9 * gain)
        put(buf, t + beat / 2, hat(), .5 * gain, .3)
        if n % 2 == 1:
            put(buf, t, clap(), .55 * gain, -.1)
        if bass:
            root = chords[bar % 4][0] - 24
            put(buf, t + beat / 2, saw(hz(root), beat * .45, 600), .32 * gain)
        if arp and n % 1 == 0:
            ch = chords[bar % 4]
            for j in range(2):
                put(buf, t + j * beat / 2, saw(hz(ch[(n * 2 + j) % 3] + 12), beat * .4, 3200, r=.05), .07 * gain,
                    .4 if j else -.4)
        if n % 4 == 0:
            for note in chords[bar % 4]:
                put(buf, t, saw(hz(note), beat * 3.8, 1400, a=.08, r=.5), .05 * gain)
        n += 1
        t += beat


def section_action(buf, t0, t1, bpm=150, gain=1.):
    """Aksi: kick rapat, snare 2-4, bass oktaf berdenyut minor, brass stab."""
    beat = 60 / bpm
    prog = [45, 45, 41, 43]
    n = 0
    t = t0
    while t < t1 - .05:
        bar = n // 4
        root = prog[bar % 4]
        put(buf, t, kick(), 1.0 * gain)
        if n % 2 == 1:
            put(buf, t, snare(), .6 * gain)
        for j in range(4):
            put(buf, t + j * beat / 4, hat(), .28 * gain, (-.3, .3)[j % 2])
            put(buf, t + j * beat / 4, saw(hz(root - 12 + (12 if j % 2 else 0)), beat / 4 * .8, 900, r=.02), .2 * gain)
        if n % 8 == 0:
            for note in (root + 12, root + 15, root + 19):
                put(buf, t, saw(hz(note), beat * 1.2, 2200, a=.01, r=.3), .09 * gain)
        if n % 16 == 14:
            for k in range(4):
                put(buf, t + k * beat / 4, snare(), .35 * gain * (1 + k * .2))
        n += 1
        t += beat


def section_science(buf, t0, t1, gain=1.):
    """Sains: marimba/pluck riang di atas kick lembut."""
    bpm = 112
    beat = 60 / bpm
    mel = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 83, 79, 76, 74]
    n = 0
    t = t0
    while t < t1 - .05:
        if n % 2 == 0:
            put(buf, t, kick(), .5 * gain)
        put(buf, t + beat / 2, hat(), .25 * gain)
        for j in range(2):
            put(buf, t + j * beat / 2, sine(hz(mel[(n * 2 + j) % 16]), .4, decay=9) +
                .3 * sine(hz(mel[(n * 2 + j) % 16] + 12), .4, decay=12), .16 * gain, .3 * (-1) ** j)
        if n % 4 == 0:
            put(buf, t, saw(hz([48, 53, 55, 48][(n // 4) % 4]), beat * 3.5, 500), .22 * gain)
        n += 1
        t += beat


def section_tension(buf, t0, t1, gain=1.):
    """Napas: detak jantung + drone rendah yang menutup."""
    t = t0
    k = 0
    while t < t1 - .05:
        put(buf, t, kick(.25), .7 * gain)
        put(buf, t + .22, kick(.2), .45 * gain)
        k += 1
        t += max(.42, .75 - k * .05)
    d = t1 - t0
    tt = t_(d)
    drone = lp(saw(hz(33), d, 300, a=1.0, r=.3), 260) * (tt / d)
    put(buf, t0, drone, .5 * gain)


def section_drone(buf, t0, t1, gain=1., under=False):
    d = t1 - t0
    tt = t_(d)
    x = saw(hz(38), d, 220 if under else 500, a=.3, r=.4) + .6 * saw(hz(45), d, 300, a=.3, r=.4)
    swell = .5 + .5 * np.sin(2 * np.pi * tt / 3.5)
    put(buf, t0, x * swell, .45 * gain)


def section_ending(buf, t0, t1, gain=1.):
    """Penutup: funk ringan dengan bas melompat."""
    bpm = 120
    beat = 60 / bpm
    bassline = [43, 43, 55, 43, 46, 48, 43, 50]
    n = 0
    t = t0
    while t < t1 - .05:
        put(buf, t, kick(), .8 * gain)
        if n % 2 == 1:
            put(buf, t, clap(), .55 * gain)
        put(buf, t + beat / 2, hat(open_=n % 2 == 1), .35 * gain, .2)
        for j in range(2):
            put(buf, t + j * beat / 2, saw(hz(bassline[(n * 2 + j) % 8] - 12), beat * .35, 800), .3 * gain)
        if n % 4 == 2:
            for note in (67, 71, 74):
                put(buf, t, saw(hz(note), beat * .25, 3000, r=.03), .07 * gain)
        n += 1
        t += beat


def music():
    buf = np.zeros((int(SR * LENGTH), 2))
    section_drone(buf, 0.0, 4.25, 1.0)                    # gerak lambat di udara
    section_drone(buf, 4.25, 9.28, .9, under=True)        # bawah air
    section_house(buf, 10.9, 17.45, gain=.85)             # pesta
    put(buf, 17.45, scratch(), .6)                        # piringan berhenti
    section_action(buf, 21.35, 37.85, gain=.85)
    section_drone(buf, 37.85, 38.5, .6)
    section_action(buf, 39.0, 45.44, gain=.75)
    section_drone(buf, 45.44, 51.7, .9, under=True)       # di bawah, peluru melambat
    section_science(buf, 52.84, 68.55, gain=.8)
    section_tension(buf, 68.55, 74.86, gain=.9)
    section_ending(buf, 74.86, LENGTH, gain=.8)
    fade(buf, 86.8, LENGTH)
    return buf


def scratch():
    t = t_(.45)
    f = 900 * (1 - t / .45) ** 2 + 80
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * bp(rng.normal(size=len(t)), 500, 3000)
    return x * np.exp(-t * 4)


def fade(buf, a, b):
    i, j = int(a * SR), min(len(buf), int(b * SR))
    buf[i:j] *= np.linspace(1, 0, j - i)[:, None] ** 1.5


def dering():
    """Dangdut dari speaker HP: suling minor + kendang dang-dut, disaring tipis."""
    d = 4.0
    buf = np.zeros((int(SR * d), 2))
    beat = 60 / 128
    melody = [(69, .5), (72, .25), (71, .25), (69, .5), (67, .25), (65, .25), (64, 1.0),
              (65, .25), (67, .25), (69, .5), (71, .25), (72, .25), (71, .5), (69, .5)]
    t = .02
    for n, l in melody:
        if t > d:
            break
        tt = t_(beat * l)
        vib = 1 + .012 * np.sin(2 * np.pi * 6 * tt) * np.minimum(1, tt / .12)
        x = np.sin(2 * np.pi * np.cumsum(hz(n + 12) * vib) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(hz(n + 12) * vib) / SR)
        env = np.minimum(1, tt / .02) * np.clip((beat * l - tt) / .03, 0, 1)
        put(buf, t, x * env, .5)
        t += beat * l
    t = .02
    pat = ['dang', None, 'dut', 'dut', 'dang', None, 'dut', None]
    k = 0
    while t < d:
        p = pat[k % 8]
        if p:
            put(buf, t, kendang(p), .7)
        t += beat / 2
        k += 1
    mono = buf.mean(1)
    mono = bp(mono, 700, 4500)                     # speaker kecil
    mono = np.tanh(mono * 2.5) * .5
    return np.column_stack([mono, mono])


def ting():
    d = 1.6
    x = sine(hz(88), d, decay=2.2) + .5 * sine(hz(95), d, decay=2.6) + .2 * sine(hz(100) * 2.01, d, decay=5)
    return np.column_stack([x, x]) * .5


def klik():
    t = t_(.12)
    n = hp(rng.normal(size=len(t)), 2500)
    x = (n / n.std() * .6 + np.sin(2 * np.pi * 1800 * t)) * np.exp(-t * 90)
    x2 = np.zeros_like(x)
    k = int(.035 * SR)
    x2[k:] = x[:-k] * .5
    y = (x + x2) * .6
    return np.column_stack([y, y])


def gulung():
    d = 1.7
    t = t_(d)
    n = rng.normal(size=len(t))
    lo = bp(n, 200, 1200)
    hi = bp(n, 2000, 8000)
    sweep = (t / d) ** 2
    x = (lo / lo.std() * (1 - sweep) + hi / hi.std() * sweep) * np.sin(np.pi * t / d) ** .7
    tape = np.sin(2 * np.pi * np.cumsum(300 + 1200 * (1 - t / d)) / SR) * .25 * np.sin(np.pi * t / d)
    y = (x * .4 + tape)[::-1] * .6
    return np.column_stack([y, y * .95])


def read(path):
    raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-ac', '2', '-ar', str(SR),
                                   '-f', 'f32le', '-'])
    return np.frombuffer(raw, '<f4').reshape(-1, 2).astype(float)


def tembak_air():
    """Tembakan dari bawah air: low-pass keras + gema berat."""
    x = read(ROOT / 'sfx/freesound/klip/tembak1.wav')
    y = np.column_stack([lp(x[:, 0], 450, 4), lp(x[:, 1], 450, 4)])
    out = np.zeros((len(y) + int(.6 * SR), 2))
    out[:len(y)] += y
    for dt, g in ((.07, .5), (.16, .3), (.3, .15)):
        i = int(dt * SR)
        out[i:i + len(y)] += y * g
    return out * 1.6


def write(name, x):
    OUT.mkdir(parents=True, exist_ok=True)
    x = np.asarray(x, float)
    peak = np.abs(x).max()
    if peak > .98:
        x = x / peak * .98
    pcm = (x * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    str(OUT / name)], input=pcm, check=True)
    print(OUT / name)


if __name__ == '__main__':
    write('musik.wav', music() * .55)
    write('dering.wav', dering())
    write('ting.wav', ting())
    write('klik.wav', klik())
    write('gulung.wav', gulung())
    write('tembak_air.wav', tembak_air())
