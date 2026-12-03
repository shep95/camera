"""branch: perception applied to the sky -> which stars a person can see.

sky surface brightness from luminance (standard photometric conversion):
    mu [mag/arcsec^2] = 12.58 - 2.5 log10(L [cd/m^2])
naked-eye limiting magnitude (crumey formula, as reviewed in arxiv 1709.09558):
    m_lim = 0.426 mu - 2.365 - 2.5 log10(F),   F ~ 1.4 (keen) .. 2.4 (casual)
dark-adaptation link ("equivalent background", crawford 1947 / stiles): an eye that
is not yet dark-adapted behaves as if the sky were brighter by the excess of its
current threshold over the fully adapted floor. [assumption] scale factor 1.
"""
import numpy as np
from ..adaptation.dark import log_threshold, ROD_FINAL


def sky_mu(L_sky):
    return 12.58 - 2.5 * np.log10(np.maximum(L_sky, 1e-9))


MU_VALID_MIN = 17.0  # [scope] only used for night skies (city-dark and darker); the linear
                     # crumey form is not meant for twilight/day skies. returns nan there.


def limiting_magnitude(L_sky, F=1.4, minutes_in_dark=40.0):
    excess = np.maximum(10.0 ** log_threshold(minutes_in_dark) - 10.0 ** log_threshold(40.0), 0.0)
    L_eff = np.asarray(L_sky, dtype=float) + excess
    mu_sky = sky_mu(np.asarray(L_sky, dtype=float))
    m = 0.426 * sky_mu(L_eff) - 2.365 - 2.5 * np.log10(F)
    return np.where(mu_sky >= MU_VALID_MIN, m, np.nan)
