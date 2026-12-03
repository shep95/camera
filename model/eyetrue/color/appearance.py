"""branch: visual cortex / colour appearance -> what colour and brightness you perceive.

cam16 (li et al. 2017; cie 2022 ciecam16) via colour-science:
  * forward under the SCENE viewing conditions (adapting luminance from the
    adaptation branch, illuminant white from the scene)  -> J, M, h (perceived
    lightness, colourfulness, hue). this holds colour constancy (sunset stays orange)
    and the hunt/stevens effects (colour and contrast fade as light drops).
  * inverse under the DISPLAY viewing conditions (screen white + ambient) -> the
    display XYZ that recreates the same appearance on the phone screen.

cam16 is a cone model: it is only trusted in the photopic / upper mesopic range.
rod vision is mixed in afterwards by the pipeline using the cie mesopic weight m.
"""
import numpy as np
import colour

SURROUND = colour.VIEWING_CONDITIONS_CAM16


def scene_to_display_xyz(xyz_rel, white_rel, La_scene, La_display,
                         surround_scene="Average", surround_display="Dim", Yb=20.0):
    """xyz_rel / white_rel scaled so white Y = 100. returns display XYZ (white Y = 100)."""
    spec = colour.XYZ_to_CAM16(xyz_rel, white_rel, La_scene, Yb, SURROUND[surround_scene])
    d65 = colour.xy_to_XYZ(colour.CCS_ILLUMINANTS["CIE 1931 2 Degree Standard Observer"]["D65"]) * 100
    J = np.nan_to_num(spec.J)
    M = np.nan_to_num(spec.M)
    h = np.nan_to_num(spec.h)
    out = colour.CAM16_to_XYZ(colour.CAM_Specification_CAM16(J=J, M=M, h=h),
                              d65, La_display, Yb, SURROUND[surround_display])
    return np.nan_to_num(out)
