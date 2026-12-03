"""branch: adaptation -> how bright the scene looks (night looks dark, day looks bright).

ferwerda, pattanaik, shirley & greenberg (1996), "a model of visual adaptation for
realistic image synthesis", siggraph 96. threshold-versus-intensity (tvi) functions:

  cones  log t_p(La) = -0.72                         if log La <= -2.6
                       log La - 1.255                if log La >= 1.9
                       (0.249 log La + 0.65)^2.7 - 0.72   otherwise
  rods   log t_s(La) = -2.86                         if log La <= -3.94
                       log La - 0.395                if log La >= -1.44
                       (0.405 log La + 1.6)^2.18 - 2.86   otherwise

their display rule: L_display = m L_world with m = t(L_display_adapt) / t(L_world_adapt),
cones and rods added, rods weighted by k that goes 1 -> 0 across the mesopic range
(they give 0.01 .. 10 cd/m^2 and no formula for k).

why it is here: the first version of this pipeline re-centred every scene on mid-grey,
so a night street came out as bright as an office (and its sensor noise was amplified
with it). a real observer loses contrast sensitivity as light falls, so the same
relative scene must be shown darker.

used as: the fraction of display white given to the scene's adaptation level,
    f = anchor / W * La * (1 / t_p(La_p) + k rod_ready / t_s(La_s)),   W = 10^1.255
which equals `anchor` in daylight (weber region) and falls as light falls.
[assumption] anchor = 0.2 (adaptation level shown at 20% of white in daylight).
[assumption] k is log-linear between 0.01 and 10 scotopic cd/m^2.
"""
import numpy as np

W = 10.0 ** 1.255


def log_tp(logL):
    x = np.asarray(logL, dtype=float)
    mid = np.maximum(0.249 * x + 0.65, 1e-6) ** 2.7 - 0.72
    return np.where(x <= -2.6, -0.72, np.where(x >= 1.9, x - 1.255, mid))


def log_ts(logL):
    x = np.asarray(logL, dtype=float)
    mid = np.maximum(0.405 * x + 1.6, 1e-6) ** 2.18 - 2.86
    return np.where(x <= -3.94, -2.86, np.where(x >= -1.44, x - 0.395, mid))


def rod_weight(La_s):
    return np.clip(1.0 - (np.log10(np.maximum(La_s, 1e-9)) + 2.0) / 3.0, 0.0, 1.0)


def display_term(display_white_cd):
    """ferwerda's t_p(L_display_adapt), with L_display_adapt = half of display white, relative to
    its bright-screen (weber) value. 1 for a bright screen, ~1.9 for a 20 cd/m^2 screen in the dark:
    on a dim screen the same picture must be shown a little lighter to keep the same visibility."""
    return 2.0 * W * 10.0 ** log_tp(np.log10(display_white_cd / 2.0)) / display_white_cd


def display_fraction(La_p, La_s, La_mes, rod_ready=1.0, anchor=0.2, display_white_cd=400.0):
    anchor = anchor * display_term(display_white_cd)
    tp = 10.0 ** log_tp(np.log10(np.maximum(La_p, 1e-9)))
    ts = 10.0 ** log_ts(np.log10(np.maximum(La_s, 1e-9)))
    return np.minimum(0.2, anchor / W * La_mes * (1.0 / tp + rod_weight(La_s) * rod_ready / ts))
