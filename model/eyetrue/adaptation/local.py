"""branch: adaptation -> local (spatial) adaptation.

the retina adapts region by region (ganglion-cell centre-surround, horizontal-cell
gain control), so the 'adapting luminance' differs across the view. this is what lets
you see into shadows and keep the bright sky at the same time.

implemented as a gaussian low-pass of log luminance.
[assumption] default radius 2 deg; tune in the validation study.
"""
import numpy as np
from scipy.ndimage import gaussian_filter


def local_adaptation_luminance(L, px_per_deg, radius_deg=2.0):
    logL = np.log10(np.maximum(L, 1e-7))
    return 10.0 ** gaussian_filter(logL, sigma=max(radius_deg * px_per_deg, 0.5), mode="reflect")
