"""Jam cerita. Hook = gerak lambat lompatan (bullet time), lalu di bawah air, lalu gulung balik ke pesta."""
HOOK = (0.0, 4.25)        # jam 37,98 -> 38,47 (lambat 0,115x); masuk air di 38,45
SAKU = (4.25, 9.28)       # jam 38,47 -> 40,58 (0,42x)
REWIND = (9.28, 10.9)     # jam 40,58 -> 10,9 (gulung balik)
FREEZE = (51.7, 52.8)     # "Kok bisa?": nyaris berhenti


def clock(t):
    if t < HOOK[1]:
        return 37.98 + .115 * t
    if t < SAKU[1]:
        return 38.46875 + .42 * (t - SAKU[0])
    if t < REWIND[1]:
        u = (t - REWIND[0]) / (REWIND[1] - REWIND[0])
        u = u * u * (3 - 2 * u)
        return 40.58 + (10.9 - 40.58) * u
    if FREEZE[0] <= t < FREEZE[1]:
        return FREEZE[0] + .08 * (t - FREEZE[0])
    return t


GLSL = """
float clock() {
    float t = sec;
    if(t<4.25) return 37.98+.115*t;
    if(t<9.28) return 38.46875+.42*(t-4.25);
    if(t<10.9) {float u=(t-9.28)/1.62; u=u*u*(3.-2.*u); return 40.58+(10.9-40.58)*u;}
    if(t>=51.7 && t<52.8) return 51.7+.08*(t-51.7);
    return t;
}
"""
