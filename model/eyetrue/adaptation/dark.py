"""branch: adaptation -> dark adaptation over time (rods vs cones).

sourced timings (webvision, kalloniatis & luu; ncbi bookshelf nbk11525):
  * cones reach their best sensitivity in ~9-10 min of darkness
  * the rod-cone break appears after ~5-10 min
  * rods keep improving to ~30-45 min; the absolute threshold reaches about
    1e-5 cd/m^2 after ~40 min

model (two exponentials in log-threshold, the standard clinical two-component shape):
    cone(t) = C_PLATEAU + C0 * exp(-t / TAU_C)
    rod(t)  = ROD_FINAL + R0 * exp(-t / TAU_R)
    threshold(t) = min(cone(t), rod(t))

constants are *solved* from the sourced timings, with two stated assumptions:
  [assumption] cone plateau sits 2.5 log units above the rod floor (textbook curve shape)
  [assumption] a bright pre-adaptation raises the cone threshold 2.0 log units at t=0
  -> cone within 0.1 log of plateau at 10 min        => TAU_C = 10 / ln(20)
  -> rod branch crosses cone plateau at 7 min (break) and is within 0.1 log at 40 min
     => TAU_R = 33 / ln(25),  R0 = 2.5 * exp(7 / TAU_R)
calibrate per person with the in-app eye check; dark adaptation is slower with age.
"""
import numpy as np

ROD_FINAL = -5.0                  # log10 cd/m^2 (sourced)
C_PLATEAU = ROD_FINAL + 2.5       # [assumption]
C0 = 2.0                          # [assumption]
TAU_C = 10.0 / np.log(20.0)       # min
T_BREAK = 7.0                     # min, middle of the sourced 5-10 min
TAU_R = (40.0 - T_BREAK) / np.log(25.0)
R0 = 2.5 * np.exp(T_BREAK / TAU_R)


def log_threshold(minutes):
    t = np.maximum(np.asarray(minutes, dtype=float), 0.0)
    cone = C_PLATEAU + C0 * np.exp(-t / TAU_C)
    rod = ROD_FINAL + R0 * np.exp(-t / TAU_R)
    return np.minimum(cone, rod)


def rod_readiness(minutes):
    """0 = rods fully bleached, 1 = fully dark-adapted."""
    t = np.maximum(np.asarray(minutes, dtype=float), 0.0)
    return 1.0 - np.exp(-t / TAU_R)  # fraction of rod log-sensitivity recovered


def visibility(L, minutes):
    """soft detection: luminance far below the current threshold fades to black.
    [rendering choice] knee x^2 / (1 + x^2) with x = L / threshold."""
    T = 10.0 ** log_threshold(minutes)
    x = np.asarray(L, dtype=float) / T
    return x * x / (1.0 + x * x)
