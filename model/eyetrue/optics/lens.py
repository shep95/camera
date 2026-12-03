"""branch: optics -> crystalline lens ageing (yellowing).

pokorny, smith & lutze (1987) aging of the human lens, applied optics 26(8):1437.
average lens density at 400 nm rises 0.12 density units per decade between 20 and 60,
and 0.40 per decade above 60.

what is implemented: the *change* in 400 nm lens density relative to a 32-year-old
(the paper's reference lens). what is NOT implemented yet: the full spectral shape
(the paper's tabulated TL1/TL2 components). until that table is added, the effect is
applied to the S (short-wave) cone signal only, scaled by `s_weight` = the fraction of
the 400 nm density change that reaches the S-cone band. s_weight is a placeholder to
be replaced by integrating TL1/TL2 against the S-cone fundamental.
"""
import numpy as np

REF_AGE = 32.0


def delta_density_400(age):
    """extra optical density at 400 nm vs a 32-year-old lens."""
    a = np.asarray(age, dtype=float)
    d = np.where(a <= 60, 0.012 * (a - REF_AGE), 0.012 * (60 - REF_AGE) + 0.040 * (a - 60))
    return np.where(a < 20, 0.012 * (20 - REF_AGE), d)


def s_cone_transmission_factor(age, s_weight=0.5):
    """multiplier on the S-cone signal from lens yellowing (1.0 at age 32)."""
    return 10.0 ** (-s_weight * delta_density_400(age))
