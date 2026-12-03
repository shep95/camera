"""branch: optics -> intraocular scatter (veiling glare, halos around lights).

cie 146:2002 general disability glare equation (van den berg / vos), valid 0.1..100 deg:

    psi(theta) = 10/theta^3 + (5/theta^2 + 0.1 p/theta) * (1 + (A/62.5)^4) + 0.0025 p   [1/sr]
    L_veil     = sum over sources of  E_glare * psi(theta)

theta in degrees, A = age (years), p = iris pigmentation (0 dark, 0.5 brown, 1 blue-green).

this replaces the camera's lens flare with the eye's own scatter: the glow you see
round a street lamp or the moon. it is added to the scene before adaptation, because
the retina really receives that light.
"""
import numpy as np
from scipy.signal import fftconvolve


def glare_psf(theta_deg, age=28.58, iris_pigment=0.5):
    t = np.clip(np.asarray(theta_deg, dtype=float), 0.1, 100.0)
    p = iris_pigment
    return 10 / t**3 + (5 / t**2 + 0.1 * p / t) * (1 + (age / 62.5) ** 4) + 0.0025 * p


def veiling_luminance(L, px_per_deg, age=28.58, iris_pigment=0.5, max_deg=100.0):
    """veiling luminance [cd/m^2] produced by every pixel of luminance image L.

    each pixel is treated as a source: illuminance at the eye E = L * solid_angle.
    the central 0.1 deg is excluded (that light forms the direct image, not scatter).
    the kernel spans the whole frame: cutting it short leaves visible seams, because
    at night the 30-degree tail of a bright moon is still comparable to the sky.
    """
    L = np.asarray(L, dtype=float)
    r = int(np.ceil(min(max_deg * px_per_deg, max(L.shape) - 1)))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    theta = np.hypot(yy, xx) / px_per_deg
    k = glare_psf(theta, age, iris_pigment)
    k[theta < 0.1] = 0.0
    omega = (np.pi / 180.0 / px_per_deg) ** 2  # sr per pixel (small-angle)
    return fftconvolve(L * omega, k, mode="same")
