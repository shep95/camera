"""branch: retina -> rod/cone mixing (mesopic vision, purkinje shift).

cie 191:2010 recommended system for mesopic photometry (MES2):

    L_mes = (m Lp + (1-m) Ls V'(555)) / (m + (1-m) V'(555)),   V'(555) = 0.402
    m     = a + b log10(L_mes),   a = 0.7670, b = 0.3334, clipped to 0..1
    m = 0 (pure rod)  if Ls <= 0.005 cd/m^2
    m = 1 (pure cone) if Lp >= 5.0  cd/m^2

the cie fixed-point iteration can fail to converge (gao et al. 2017, opt. express 25:18365),
so m is found here with vectorised bisection, which always converges on [0, 1].

the purkinje shift falls out of this: blue surfaces have high Ls/Lp, so as m drops
they gain mesopic luminance relative to red ones.
"""
import numpy as np
from ..constants import V_SCOTOPIC_555 as V0

A, B = 0.7670, 0.3334
LS_MIN, LP_MAX = 0.005, 5.0


def _lmes(m, Lp, Ls):
    return (m * Lp + (1 - m) * Ls * V0) / (m + (1 - m) * V0)


def adaptation_coefficient(Lp, Ls, iters=40):
    """returns (m, L_mes) per pixel."""
    Lp = np.maximum(np.asarray(Lp, dtype=float), 1e-12)
    Ls = np.maximum(np.asarray(Ls, dtype=float), 1e-12)
    lo, hi = np.zeros_like(Lp), np.ones_like(Lp)
    for _ in range(iters):  # g(m) = a + b log10(Lmes(m)) - m is decreasing in m on the valid range
        mid = 0.5 * (lo + hi)
        g = A + B * np.log10(_lmes(mid, Lp, Ls)) - mid
        lo = np.where(g > 0, mid, lo)
        hi = np.where(g > 0, hi, mid)
    m = np.clip(0.5 * (lo + hi), 0.0, 1.0)
    m = np.where(Lp >= LP_MAX, 1.0, m)
    m = np.where(Ls <= LS_MIN, 0.0, m)
    return m, _lmes(m, Lp, Ls)
