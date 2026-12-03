"""branch: retina -> photoreceptors (cones L/M/S, rods).

cone signals: stockman & sharpe (2000) 2-degree cone fundamentals.
rod signal:   cie 1951 scotopic luminous efficiency V'(λ), 1700 lm/W.
both are reached from camera XYZ through matrices fitted in tools/fit_constants.py.

known limit (measured, not guessed): rod luminance from XYZ has ~10% median and
~28% 95th-percentile error on real surfaces under real lights. the fix is to fit
SCOTOPIC_FROM_RAW per phone from its measured channel sensitivities (calibration step).
"""
import numpy as np
from ..constants import LMS_FROM_XYZ, SCOTOPIC_FROM_XYZ


def xyz_to_lms(xyz):
    return np.asarray(xyz) @ LMS_FROM_XYZ


def scotopic_luminance(xyz_abs, matrix=SCOTOPIC_FROM_XYZ):
    """rod luminance Ls [scotopic cd/m^2] from absolute XYZ (Y in cd/m^2)."""
    return np.maximum(np.asarray(xyz_abs) @ matrix, 0.0)
