"""front end for ordinary (non-raw) camera frames: sRGB pixels -> absolute scene XYZ.

a normal camera frame has lost the real brightness of the scene, so the light level
must come from outside: `scene_cd` = the typical (geometric-mean) luminance of the
scene in cd/m^2, set by the user or estimated from exposure settings.

clipped highlights (lamps, moon) were brighter than the file records. `clip_boost`
is an explicit [assumption] (the web app also limits it to small spots): pixels at the clip point are treated as that many times
brighter, only so the eye-glare model has light to scatter. 1 = off.
"""
import numpy as np
import colour

RGB_TO_XYZ = colour.RGB_COLOURSPACES["sRGB"].matrix_RGB_to_XYZ
XYZ_TO_RGB = colour.RGB_COLOURSPACES["sRGB"].matrix_XYZ_to_RGB


def srgb_to_scene_xyz(srgb, scene_cd, clip_boost=1.0):
    lin = colour.cctf_decoding(np.asarray(srgb, dtype=float), function="sRGB")
    mx = lin.min(-1, keepdims=True)   # only pixels blown out in every channel count as a clipped light
    t = np.clip((mx - 0.92) / 0.08, 0, 1)
    lin = lin * (1 + (clip_boost - 1) * t * t * (3 - 2 * t))
    xyz = lin @ RGB_TO_XYZ.T
    gm = 10 ** np.mean(np.log10(np.maximum(xyz[..., 1], 1e-4)))
    return xyz * (scene_cd / gm)
