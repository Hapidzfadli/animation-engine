"""Pasukan Tanpa Napas, bagian 1: dunia dan hook (0-11,8 dtk)."""

from math import exp, pi, sin

import numpy as np

from engine.animation import gesture
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.characters.presets import dew, gunner, guest
from engine.core import V, ease, lerp, rot
from engine.environments import bank, lantern, pine, tower
from engine.scene import Scene

# --- Pemeran ---------------------------------------------------------------
pip = CharacterSpec("Pip", "knit", "#ffdbad", "#e9eef4", "#ffffff", hat="#f2f5f8",
                    ratio=1.07, band=(1.03, 1.11), expression="determined")
ren = CharacterSpec("Ren", "swept", "#ffd1a4", "#22335a", "#e8b440", hair="#301b2a",
                    ratio=1.06, band=(1.02, 1.10), expression="determined")
FACE_ENEMY = pi  # menghadap -Z, ke seberang lembah


# --- Medan -----------------------------------------------------------------
def ground(x, z):
    valley = -6.5 * np.exp(-(((z + 26) / 11) ** 2))
    far = 0.15 * np.maximum(-z - 38, 0) ** 1.25
    return valley + far + 0.35 * np.sin(0.3 * x + 0.2 * z) * np.exp(-(((z + 26) / 30) ** 2))


def at(x, z, y=0.0):
    return V(x, float(ground(x, z)) + y, z)


PIP = at(0, 0)
DEW = at(-1.35, 0.35)
CAMP_Z = -48.0
REN = at(-1.0, CAMP_Z + 4.5)
POT = at(-7.0, CAMP_Z + 1.0)
FLAG = at(2.5, CAMP_Z - 1.0)
TOWER = at(11.0, CAMP_Z - 5.0, 12.6)

rng = np.random.default_rng(23)
SOLDIERS = [
    (at(-11 + 1.25 * c + rng.uniform(-0.2, 0.2), CAMP_Z + 2.2 - 1.6 * r + rng.uniform(-0.2, 0.2)),
     rng.uniform(-0.25, 0.25), (gunner, guest)[(r + c) % 2], f"prajurit{r}_{c}")
    for r in range(3) for c in range(10)
]


def world(m):
    axis_x = np.linspace(-90, 90, 140)
    axis_z = np.linspace(-120, 34, 140)
    from engine.environments import terrain
    terrain(m, axis_x, axis_z, ground)
    r = np.random.default_rng(5)
    # hutan lembah, lereng, dan sisi perkemahan
    for i in range(150):
        x, z = r.uniform(-45, 45), r.uniform(-40, -12)
        if abs(x) < 3 and z > -16:
            continue
        pine(m, at(x, z, -0.1), r.uniform(4, 10), i)
    for i in range(90):
        x, z = r.uniform(-70, 70), r.uniform(-110, -56)
        pine(m, at(x, z, -0.1), r.uniform(5, 12), 200 + i)
    for i in range(30):
        x = r.choice([-1, 1]) * r.uniform(16, 40)
        pine(m, at(x, r.uniform(-54, -42), -0.1), r.uniform(5, 9), 300 + i)
    # punggung bukit Utara: gundukan perlindungan dan pinus pendek
    for x in (-3.0, -1.9, -0.8, 0.3, 1.4):
        bank(m, at(x, -1.3, 0.02), (0.8, 1.45, 0.85))
    for i, (x, z, h) in enumerate([(2.7, 2.3, 6), (-4.5, 1.5, 5), (5.5, -1, 7), (-7, 4, 6), (8, 5, 8)]):
        pine(m, at(x, z, -0.1), h, 400 + i)
        bank(m, at(x, z, 0.05), (1.4, 0.55, 1.2))
    # perkemahan Ren
    for i, x in enumerate((-16, -12.5, 6.5, 10)):
        o = at(x, CAMP_Z - 2.5 - (i % 2) * 2.0)
        m.shape(o, [2.1, 2.0, 1.4, 0.6, 0.03], [0, 0.25, 1.4, 2.4, 2.85], 31, n=14)
        lantern(m, o + V(0, 3.4, 0))
    m.shape(POT, [0.01, 1.2, 1.35, 1.38, 1.2, 0.01], [0.3, 0.3, 0.8, 1.6, 1.9, 1.9], 48, n=24)
    for d in (-1, 1):
        m.rod(POT + V(1.3 * d, 0, 0), POT + V(1.3 * d, 0.9, 0), 0.08, 35)
    m.rod(FLAG, FLAG + V(0, 8.5, 0), 0.09, 35)
    tower(m, TOWER)
    # meriam di dek menara, mengarah ke lembah
    base = TOWER + V(-0.5, 0.45, 2.0)
    m.rod(base, base + V(-1.6, 0.9, 3.6), 0.34, 35)
    m.ball(base + V(-1.6, 0.9, 3.6), 0.36, 35)
    for d in (-1, 1):
        m.ball(base + V(0.55 * d, -0.1, 0.4), (0.08, 0.42, 0.42), 44)


# --- Animasi ---------------------------------------------------------------
def puff(m, head, H, t, t0, size=1.0):
    """Hembusan napas besar yang naik seperti awan."""
    age = (t - t0) / 2.2
    if not 0 <= age < 1:
        return
    a, b, c = np.random.default_rng(91).random((3, 140))
    reach = ease(0, 0.35, age)
    local = np.stack(((a - 0.5) * 0.9 * reach, -0.2 + 1.9 * age**1.3 + 0.3 * b * age, 0.5 + 1.5 * reach + 0.4 * c * reach), 1)
    p = head + (H @ (local * size).T).T
    m.air.emit(p, size * (0.07 + 0.26 * reach) * (0.6 + 0.6 * b), 0.6 * (1 - age) ** 1.4, 2, a)


def hero(m, t):
    A = rot(FACE_ENEMY)

    def loc(x, y, z):
        return PIP + A @ V(x, y, z)

    # tangan kiri menyendok salju (5,0-6,35), tangan kanan di senapan
    scoop = loc(-0.35, 1.42, 0.95)
    chew = 6.3 <= t < 9.2
    head_guess = PIP + V(0.02, 1.85, -1.05)
    if t < 5.0 or t >= 6.7:
        left = loc(-0.5, 1.35, 0.7)
    elif t < 5.45:
        left = lerp(loc(-0.5, 1.35, 0.7), scoop, ease(5.0, 5.45, t))
    elif t < 6.2:
        left = lerp(scoop, head_guess + V(0.08, -0.12, -0.12), ease(5.5, 6.2, t))
    else:
        left = lerp(head_guess + V(0.08, -0.12, -0.12), loc(-0.5, 1.35, 0.7), ease(6.25, 6.7, t))
    stock = loc(0.3, 1.5, 0.55)
    nod = 0.12 + (0.07 * sin(t * 19) if chew else 0) - 0.18 * gesture(t, 5.55, 6.35)
    head, H = pose(m, t, pip, PIP, FACE_ENEMY, lean=0.42, bob=-0.72, nod=nod,
                   hands=[left, stock], id="Pip",
                   expression="squint" if chew else "determined")
    if 5.4 <= t < 6.3:
        m.ball(left + V(0, 0.08, 0), 0.13, 24)
    # senapan bertumpu di atas gundukan
    butt, muzzle = loc(0.25, 1.55, 0.25), loc(0.1, 1.5, 3.0)
    m.rod(butt, muzzle, 0.045, 44)
    m.rod(loc(0.17, 1.53, 1.6), muzzle, 0.03, 35)
    scope = loc(0.2, 1.68, 0.9)
    m.rod(scope, loc(0.18, 1.66, 1.5), 0.06, 35)
    return head, H


def scout(m, t):
    return pose(m, t, dew, DEW, FACE_ENEMY + 0.12, lean=0.3, bob=-0.48, nod=0.05,
                turn=0.25 * gesture(t, 7.3, 9.6), id="Dew",
                expression="smile" if t < 9.4 else "neutral")


def enemies(m, t):
    for o, yaw, spec, name in SOLDIERS:
        A = rot(yaw)
        h, H = pose(m, t + (int(name[8]) * 10 + int(name[10:])) % 7, spec, o, yaw, id=name)
        m.rod(o + A @ V(0.5, 0.7, 0.2), o + A @ V(0.5, 2.9, 0.25), 0.04, 44)
        m.air.breath(h, H, t + ((int(name[8]) * 10 + int(name[10:])) % 13) * 0.17)
    h, H = pose(m, t, ren, REN, 0.15, nod=-0.08, id="Ren",
                hands=[None, REN + V(0.7, 2.65, 0.6)])
    m.air.breath(h, H, t)


def animate(m, t):
    enemies(m, t)
    hero(m, t)  # Pip tidak bernapas keluar: salju di mulut
    head, H = scout(m, t)
    m.air.breath(head, H, t)
    puff(m, head, H, t, 10.6, 1.25)
    m.air.smoke(POT + V(0, 1.9, 0), t, 2.6)
    # flag
    F = rot(0.25 * sin(t * 2.1))
    m.box(FLAG + V(0, 7.6, 0) + F @ V(1.25, 0, 0), (2.5, 1.5, 0.06), 32, 0, F)
    # salju rontok dari dahan
    m.air.powder(at(2.0, 1.9, 3.3), (t - 3.95) * 0.9, 1.1)
    m.air.snow(m.eye, t)


# --- Kamera ----------------------------------------------------------------
def beyond(a, b, pad=0.4):
    k = pad / abs(b[0] - a[0])
    ext = [b[0] + (pad if b[0] > a[0] else -pad)]
    ext += [tuple(V(*b[i]) + (V(*b[i]) - V(*a[i])) * k) for i in (1, 2)]
    return (*ext, *b[3:])


def shot(name, start, keys, **kw):
    keys = [beyond(keys[1], keys[0]), *keys, beyond(keys[-2], keys[-1])]
    return Shot(name, start, keys, light="dawn", sd=0.12, **kw)


y0 = float(PIP[1])
shots = [
    shot("lembah", 0, [(0, (4, y0 + 34, 34), (0, y0 - 2, -40), 48),
                       (3.75, (3.2, y0 + 5.2, 8.5), (0, y0 + 1.3, -3), 46)],
         shadow=((0, 0, -20), 45)),
    shot("dahan", 3.75, [(3.75, (5.4, y0 + 3.4, 2.2), (0, y0 + 1.8, -0.4), 42),
                         (5.8, (3.9, y0 + 2.7, 1.3), (0, y0 + 1.9, -0.4), 40)],
         shadow=((0, 0, 0), 12)),
    shot("makan", 5.8, [(5.8, (2.0, y0 + 1.9, -3.5), (0, y0 + 1.85, -0.75), 32, 4),
                        (7.3, (1.7, y0 + 1.8, -3.2), (0, y0 + 1.9, -0.75), 30, 2)],
         shadow=((0, 0, 0), 8)),
    shot("begini", 7.3, [(7.3, (-0.6, y0 + 1.95, -5.9), (-0.65, y0 + 1.95, 0), 46),
                         (9.45, (-0.6, y0 + 1.95, -4.9), (-0.65, y0 + 2.0, 0), 44)],
         shadow=((0, 0, 0), 8)),
    shot("awan", 9.45, [(9.45, (-2.7, y0 + 1.25, -4.6), (-1.35, y0 + 2.9, -0.5), 50),
                        (11.8, (-3.0, y0 + 1.05, -5.4), (-1.4, y0 + 3.9, -1.2), 54)],
         shadow=((0, 0, 0), 10)),
]

cues = [(0.0, "wind"), (3.95, "thump"), (5.5, "crack"), (6.35, "click"), (6.7, "click"), (7.05, "click"),
        (10.85, "wind")]

scene = Scene(length=11.8, fps=30, shots=shots, world=world, animate=animate,
              cast=(pip, dew, ren, gunner, guest), cues=cues)
