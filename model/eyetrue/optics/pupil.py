"""branch: optics -> iris / pupil.

watson, a. b. & yellott, j. i. (2012). a unified formula for light-adapted pupil size.
journal of vision 12(10):12. doi:10.1167/12.10.12

    F    = L * a * M(e)                    M(1)=0.1, M(2)=1
    D_SD = 7.75 - 5.75 * x / (x + 2),      x = (F / 846) ** 0.41
    D_U  = D_SD + (y - y0) * (0.02132 - 0.009562 * D_SD),   y0 = 28.58
valid ages 20..83; for 1 <= y < 20 the paper maps age to an equivalent age
    Y(y) = 19.291 + 44.03 * exp(-y / 4.8441)   (less well supported)

note: steady pupil size is driven largely by melanopsin (spitschan 2019); luminance is
used here because camera data has no melanopic channel. flagged as a known limit.
"""
import numpy as np

Y0 = 28.58


def _equivalent_age(y):
    y = np.asarray(y, dtype=float)
    return np.where(y < 20, 19.291 + 44.03 * np.exp(-y / 4.8441), y)


def pupil_diameter_mm(luminance, field_area_deg2=900 * np.pi, age=Y0, eyes=2):
    """pupil diameter in mm for adapting luminance [cd/m^2]."""
    L = np.maximum(np.asarray(luminance, dtype=float), 1e-9)
    M = 1.0 if eyes == 2 else 0.1
    x = (L * field_area_deg2 * M / 846.0) ** 0.41
    d_sd = 7.75 - 5.75 * x / (x + 2.0)
    y = _equivalent_age(age)
    return d_sd + (y - Y0) * (0.02132 - 0.009562 * d_sd)


def retinal_illuminance_td(luminance, pupil_mm):
    """trolands = luminance * pupil area [mm^2] (no stiles-crawford correction)."""
    return np.asarray(luminance) * np.pi * (np.asarray(pupil_mm) / 2.0) ** 2
