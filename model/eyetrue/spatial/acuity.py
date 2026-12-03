"""branch: spatial vision -> contrast sensitivity and acuity vs light level.

barten (1999) contrast sensitivity model (via colour-science), driven by
  * pupil from watson & yellott 2012 (optics branch)
  * retinal illuminance in trolands
the finest visible detail at a luminance is the spatial frequency u_cut where
contrast sensitivity S(u) falls to 1 (a 100%-contrast grating is just visible).

shlaer (1937) showed acuity is rod-mediated below a decimal acuity of ~0.16 and
cone-mediated above (decimal 1.0 = 30 cycles/deg, so the rod ceiling is ~4.8 cpd).
barten's model is fitted to cone data: checked here, it predicts ~17 cpd at 0.001 cd/m^2,
far above shlaer's rod ceiling. so the rod share of vision (1 - m, from the mesopic
branch) is capped at ROD_MAX_CPD -- a cross-domain correction between two branches.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.ndimage import gaussian_filter
from colour.contrast import contrast_sensitivity_function_Barten1999, sigma_Barten1999
from ..optics.pupil import pupil_diameter_mm, retinal_illuminance_td

ROD_MAX_CPD = 0.16 * 30.0   # shlaer 1937 rod/cone break at decimal acuity 0.16


def cutoff_cpd(L, age=28.58, eyes=2, field_area_deg2=900 * np.pi):
    """highest visible spatial frequency [cycles/deg] at adapting luminance L [cd/m^2]."""
    d = float(pupil_diameter_mm(L, field_area_deg2, age, eyes))
    E = float(retinal_illuminance_td(L, d))
    sig = sigma_Barten1999(0.5 / 60, 0.08 / 60, d)

    def f(logu):
        return np.log(contrast_sensitivity_function_Barten1999(u=10 ** logu, sigma=sig, E=E)) - 0.0

    lo, hi = -1.0, 2.3  # 0.1 .. 200 cpd
    if f(lo) <= 0:
        return 0.1
    return 10 ** brentq(f, lo, hi) if f(hi) < 0 else 200.0


def cutoff_table(logL=np.linspace(-6, 5, 45), **kw):
    return logL, np.array([cutoff_cpd(10 ** x, **kw) for x in logL])


def effective_cutoff(u_barten, m):
    """geometric mix of cone (barten) and rod-capped acuity by mesopic weight m."""
    u_rod = np.minimum(u_barten, ROD_MAX_CPD)
    return u_barten ** m * u_rod ** (1.0 - m)


def apply_acuity(img, La, px_per_deg, table=None, mtf_at_cut=0.1, m=None):
    """blur each pixel to the acuity its local adaptation luminance La allows.
    a gaussian with MTF = mtf_at_cut at u_cut: sigma_deg = sqrt(-ln(mtf)/(2 pi^2)) / u_cut."""
    logL, cut = table if table is not None else cutoff_table()
    nyq = px_per_deg / 2.0
    k = np.sqrt(-np.log(mtf_at_cut) / (2 * np.pi**2))
    levels = np.geomspace(min(max(cut.min(), 0.1), ROD_MAX_CPD * 0.5), nyq, 10)          # cutoffs to pre-blur at
    stack = []
    for u in levels:
        s = 0.0 if u >= nyq else k / u * px_per_deg
        stack.append(img if s < 0.3 else np.stack(
            [gaussian_filter(img[..., c], s) for c in range(img.shape[-1])], -1))
    stack = np.stack(stack, 0)
    u_pix = np.interp(np.log10(np.maximum(La, 1e-9)), logL, cut)
    if m is not None:
        u_pix = effective_cutoff(u_pix, m)
    idx = np.interp(np.log(np.clip(u_pix, levels[0], levels[-1])), np.log(levels), np.arange(len(levels)))
    i0 = np.floor(idx).astype(int)
    i1 = np.minimum(i0 + 1, len(levels) - 1)
    w = (idx - i0)[..., None]
    rows, cols = np.indices(La.shape)
    return stack[i0, rows, cols] * (1 - w) + stack[i1, rows, cols] * w
