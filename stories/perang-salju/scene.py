"""Perang bola salju: Pip dan Dew melawan Ren."""

from math import pi, sin
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import dew, pip, ren
from engine.core import V, ease, lerp, rot
from engine.environments import terrain, pine, bank

PIP, DEW, REN = V(-3.6, 0, 0.8), V(-4.3, 0, -1.3), V(3.8, 0, 0)
YAW = {"Pip": pi / 2 - 0.12, "Dew": pi / 2 - 0.25, "Ren": -pi / 2}
HOME = {"Pip": PIP, "Dew": DEW, "Ren": REN}


def world(m):
    terrain(m, np.linspace(-60, 60, 90), np.linspace(-60, 45, 90),
            lambda x, z: np.maximum(-z - 4, 0) * (0.14 + 0.06 * np.sin(x * 0.45 + z * 0.2)))
    rng = np.random.default_rng(11)
    for i in range(80):
        x, z = rng.uniform(-28, 28), rng.uniform(-24, -6)
        pine(m, V(x, -0.1, z), rng.uniform(4, 12), i)
    for i, (x, z, h) in enumerate([(-9, 0, 6), (-7.5, -4, 5), (9, -1, 6), (7.5, -4, 5), (0, -5, 6)]):
        pine(m, V(x, 0, z), h, i)
        bank(m, V(x, 0.05, z), (1.6, 0.6, 1.3))
    # benteng salju rendah di depan kedua kubu
    for x in (-2.3, 2.5):
        for z in (-1.6, -0.6, 0.4, 1.3):
            bank(m, V(x, 0.05, z), (0.55, 0.6, 0.75))


def local(who, p):
    return HOME[who] + rot(YAW[who]) @ V(*p)


def reach(who, p):
    return local(who, (p[0] * SIDE[who], p[1], p[2]))


RELEASE = (0.45, 2.45, 0.75)
SIDE = {"Pip": -1, "Dew": -1, "Ren": 1}
# (pelempar, waktu lepas, waktu tiba, sasaran, tinggi lengkung)
THROWS = [
    ("Pip", 1.90, 2.95, (3.9, 3.9, -0.4), 0.7),   # Ren menunduk, lolos
    ("Ren", 3.90, 4.45, (-2.3, 1.0, 0.4), 0.5),
    ("Ren", 4.28, 4.90, (-3.9, 3.2, -1.6), 0.8),
    ("Ren", 4.80, 5.55, None, 0.6),              # ke lensa
    ("Pip", 6.05, 6.95, (4.0, 1.7, 0.3), 1.2),
    ("Dew", 6.25, 7.10, (3.7, 2.4, -0.3), 1.7),
    ("Pip", 6.65, 7.40, (3.8, 2.9, 0.1), 0.9),
    ("Ren", 6.45, 7.30, (-3.8, 2.3, 0.3), 1.4),
]
LENS = V(-2.0, 2.45, -0.15)


def target(who, hit):
    return LENS if hit is None else V(*hit)


def arm(who, t):
    """Posisi tangan kanan, plus apakah sedang menggenggam bola."""
    for name, rel, _, _, _ in THROWS:
        if name == who and rel - 0.42 <= t < rel + 0.34:
            rest, wind, out, down = (0.5, 1.45, 0.2), (0.95, 2.8, -0.45), RELEASE, (0.3, 1.3, 0.7)
            if t < rel - 0.12:
                p = lerp(V(*rest), V(*wind), ease(rel - 0.42, rel - 0.14, t))
            elif t < rel:
                p = lerp(V(*wind), V(*out), ease(rel - 0.12, rel, t))
            elif t < rel + 0.14:
                p = lerp(V(*out), V(*down), ease(rel, rel + 0.14, t))
            else:
                p = lerp(V(*down), V(*rest), ease(rel + 0.14, rel + 0.34, t))
            return reach(who, p), t < rel
    return None, False


def face(who, t):
    if who == "Ren":
        if 2.3 <= t < 3.3:
            return "surprised"
        if 3.3 <= t < 7.0:
            return "determined"
        if 7.0 <= t < 8.0:
            return "surprised"
        return "sad" if t >= 8.0 else "smile"
    if who == "Dew" and 5.0 <= t < 6.0:
        return "surprised"
    if t >= 8.2:
        return "smile"
    return "determined" if 1.3 <= t < 7.6 else "smile"


def actor(m, t, spec):
    who = spec.name
    o = HOME[who]
    bob = 0.03 * sin(7 * t + len(who))
    lean, nod = 0.04, 0.0
    hand, holding = arm(who, t)
    hands = [hand, None] if SIDE[who] < 0 else [None, hand]
    if who == "Ren":
        duck = ease(2.35, 2.6, t) * (1 - ease(3.15, 3.45, t))
        bob -= 0.55 * duck
        lean += 0.35 * duck
        nod += 0.2 * duck + 0.45 * ease(8.05, 8.5, t)
        look = ease(7.45, 7.75, t) * (1 - ease(8.0, 8.15, t))
        nod -= 0.4 * look
    elif t >= 8.45:
        jump = abs(sin((t - 8.45) * pi * 2.0 + (0.6 if who == "Dew" else 0)))
        bob += 0.28 * jump
        hands = [local(who, (-0.75, 2.85, 0.25)), local(who, (0.75, 2.85, 0.25))]
    for name, rel, _, _, _ in THROWS:
        if name == who:
            lean += 0.2 * ease(rel - 0.12, rel, t) * (1 - ease(rel + 0.05, rel + 0.3, t))
    head, H = pose(m, t, spec, o, YAW[who], lean=lean, nod=nod, bob=bob, hands=hands,
                   expression=face(who, t), id=who)
    if holding:
        m.ball(hand, 0.2, 24)
    return head, H


def animate(m, t):
    heads = {s.name: actor(m, t, s) for s in (pip, dew, ren)}

    for name, rel, hit_t, hit, arc in THROWS:
        a, b = reach(name, RELEASE), target(name, hit)

        def at(s):
            u = (s - rel) / (hit_t - rel)
            return lerp(a, b, u) + V(0, 4 * arc * u * (1 - u), 0)

        if rel <= t < hit_t:
            r = 0.21 if hit is not None else 0.24
            m.ball(at(t), r, 24)
            for k in range(1, 6):
                if t - k * 0.028 > rel:
                    m.ball(at(t - k * 0.028), r * (0.55 - k * 0.08), 24, n=8, m=6)
        elif hit is not None:
            m.air.powder(b, (t - hit_t) * 1.7, 0.95)

    # percikan di lensa
    if 5.55 <= t < 6.0:
        m.air.powder(LENS + V(0.45, 0, 0), (t - 5.55) * 1.6, 0.8)

    # bongkahan raksasa jatuh ke Ren
    head, H = heads["Ren"]
    cap = head + H @ V(0, 0.46, 0)
    land = 8.05
    if 7.45 <= t < land:
        u = (land - t) / (land - 7.45)
        m.ball(cap + V(0, 4.8 * u * (2 - u), 0), 0.72, 24)
    elif t >= land:
        squash = ease(land, land + 0.2, t)
        m.ball(cap + V(0, 0.03, 0), (0.55 + 0.15 * squash, 0.55 - 0.22 * squash, 0.55 + 0.1 * squash), 24)
        for d in (-1, 1):
            m.ball(cap + H @ V(0.42 * d, -0.1, 0.05), (0.26, 0.2, 0.33), 24)
        m.ball(REN + V(0, 0.1, 0.15), (0.95 * squash + 0.05, 0.28 * squash + 0.02, 0.8), 24)
        m.air.powder(cap, (t - land) * 1.4, 1.8)

    for who, (h, B) in heads.items():
        m.air.breath(h, B, t + len(who) * 0.37)
    m.air.snow(m.eye, t)


def beyond(a, b, pad=0.4):
    """Teruskan gerak a -> b melewati b, supaya kamera tetap halus di titik potong."""
    k = pad / abs(b[0] - a[0])
    ext = [b[0] + (pad if b[0] > a[0] else -pad)]
    ext += [tuple(V(*b[i]) + (V(*b[i]) - V(*a[i])) * k) for i in (1, 2)]
    return (*ext, *b[3:])


def shot(name, start, keys, **kw):
    keys = [beyond(keys[1], keys[0]), *keys, beyond(keys[-2], keys[-1])]
    return Shot(name, start, keys, light="noon", shadow=((0, 0, 0), 15), sd=0.1, **kw)


shots = [
    shot("buka", 0, [(0, (-13, 7.5, 8), (0, 1.3, -0.3), 50), (1.3, (-9.5, 4.8, 5.5), (0, 1.8, -0.2), 48)]),
    shot("ancang", 1.3, [(1.3, (-0.7, 0.7, 3.9), (-3.6, 2.35, 0.5), 52, -8),
                         (2.3, (-0.9, 0.9, 3.4), (-3.4, 2.5, 0.6), 50, -5)]),
    shot("bahu_ren", 2.3, [(2.3, (6.6, 3.7, 2.3), (-1.5, 2.3, -0.2), 52, 4),
                           (3.4, (6.0, 3.3, 2.1), (-1.5, 1.9, -0.2), 54, 2)]),
    shot("balasan", 3.4, [(3.4, (1.1, 0.55, 2.9), (3.7, 2.3, -0.1), 58, 9),
                          (4.9, (0.5, 0.8, 3.5), (3.5, 2.3, 0), 58, 5)]),
    shot("lensa", 4.9, [(4.9, tuple(LENS + V(-0.55, 0.05, 0.02)), (3.8, 2.3, 0), 62),
                        (6.0, tuple(LENS + V(-0.9, 0.15, 0.1)), (3.8, 2.3, 0), 62, -4)]),
    shot("hujan", 6.0, [(6.0, (-9.8, 5.6, 4.6), (0.3, 2.0, -0.2), 52, -6),
                        (7.3, (-7.6, 4.2, 3.4), (2.6, 2.2, -0.1), 50, 3)]),
    shot("jatuh", 7.3, [(7.3, (0.4, 1.0, 4.6), (3.8, 3.5, 0), 62, -6),
                        (8.0, (0.7, 1.4, 4.4), (3.8, 3.1, 0), 58, -3),
                        (8.6, (1.0, 2.2, 4.3), (3.8, 2.6, 0), 52)]),
    shot("menang", 8.6, [(8.6, (0.9, 0.9, 1.9), (-4.0, 2.55, -0.2), 58, 6),
                         (10.0, (10.5, 6.2, 4.2), (-0.6, 1.5, -0.2), 50)]),
]

cues = [(0.15, "chime"), (1.9, "pass"), (2.95, "thump"), (3.9, "pass"), (4.28, "pass"), (4.45, "thump"),
        (4.8, "pass"), (4.9, "thump"), (5.55, "thump"), (6.05, "pass"), (6.25, "pass"), (6.45, "pass"),
        (6.65, "pass"), (6.95, "thump"), (7.1, "thump"), (7.3, "thump"), (7.4, "thump"), (7.45, "rumble"),
        (8.05, "thump"), (8.55, "chime"), (9.3, "chime")]

scene = Scene(length=10, fps=30, shots=shots, world=world, animate=animate, cast=(pip, dew, ren), cues=cues)
