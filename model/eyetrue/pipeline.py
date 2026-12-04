"""cross-domain pipeline: light in the scene -> what this person perceives -> phone pixels.

order follows the path light takes through a human:

  1 optics     glare (intraocular scatter)            optics/glare.py
  2 retina     cone + rod signals                     retina/photoreceptors.py
  3 adaptation local adaptation field                 adaptation/local.py
  4 retina     rod/cone mix m (cie mes2)              retina/mesopic.py
  5 adaptation time in dark: rod readiness, threshold adaptation/dark.py
  6 cortex     colour appearance scene -> display     color/appearance.py
  7 retina     colour fades as rods take over         (mesopic weight, this file)
  8 spatial    acuity limit at each light level       spatial/acuity.py
  9 output     encode for the screen

input: absolute scene XYZ (Y in cd/m^2), i.e. the output of the camera
calibration + radiance-merge steps. nothing here invents detail: every step only
removes, mixes, blurs or re-maps measured light.
"""
from dataclasses import dataclass, field
import numpy as np
import colour

from .observer import Observer
from .optics.glare import veiling_luminance
from .optics.pupil import pupil_diameter_mm
from .optics.lens import s_cone_transmission_factor
from .retina.photoreceptors import scotopic_luminance
from .retina.mesopic import adaptation_coefficient, _lmes
from .adaptation.local import local_adaptation_luminance
from .adaptation.dark import rod_readiness, visibility
from .adaptation.brightness import display_fraction
from .color.appearance import scene_to_display_xyz
from .spatial.acuity import apply_acuity, cutoff_table
from .sky.stars import limiting_magnitude


@dataclass
class Display:
    white_cd: float = 250.0          # phone white luminance at current brightness
    surround: str = "Dim"            # cam16 surround while viewing: Average / Dim / Dark


@dataclass
class Options:
    glare: bool = True
    acuity: bool = True
    adaptation_radius_deg: float = 2.0   # [assumption] tune in validation
    # [assumption / art convention] perceived hue of pure rod vision. set to
    # (0.3127, 0.3290) for neutral grey. to be calibrated by the in-app eye check.
    scotopic_tint_xy: tuple = (0.300, 0.315)
    scene_white_xy: tuple = None         # None -> partial grey-world estimate (see below)
    # [assumption] how far the adapting white follows the scene's average colour (0 = d65, 1 = full).
    # full grey-world turns a blue-hour sky grey, which people do not report. tune in validation.
    illuminant_follow: float = 0.0   # 0 for ordinary camera frames: the camera's own white balance already did this. raise only for raw input.
    # [assumption] how local the brain's 'white' is (0 = one white for the frame, 1 = fully local).
    # icam06-style partial local adaptation; stops a bright moon from bleaching its surroundings.
    local_white: float = 0.3
    sky_luminance: float = None          # None -> 10th-percentile scene luminance
    global_adaptation: bool = False      # one adaptation level for the frame (used to test ports)


@dataclass
class Result:
    rgb: np.ndarray
    m: np.ndarray
    La: np.ndarray
    info: dict = field(default_factory=dict)


def _xyz_to_srgb(xyz100):
    lin = colour.XYZ_to_RGB(xyz100 / 100.0, colour.RGB_COLOURSPACES["sRGB"], illuminant=None)
    lin = np.clip(lin, 0, 1)
    return colour.cctf_encoding(lin, function="sRGB")


def render(xyz_abs, px_per_deg, observer=Observer(), display=Display(), opt=Options()):
    xyz = np.asarray(xyz_abs, dtype=float).copy()

    # 1 optics: the eye's own scatter replaces lens flare
    if opt.glare:
        for c in range(3):
            xyz[..., c] += veiling_luminance(xyz[..., c], px_per_deg, observer.age, observer.iris_pigment)

    # lens yellowing with age (s-cone band) -- applied in XYZ via Z as a first approximation
    # lens yellowing is NOT applied as a tint: a person is adapted to their own lens, so whites stay white.
    # its real effects (less blue and rod sensitivity) need the spectral table and are not modelled yet.

    # 2 retina: cone (photopic) and rod (scotopic) luminance
    Lp = np.maximum(xyz[..., 1], 1e-9)
    Ls = scotopic_luminance(xyz)

    # 3 adaptation field
    La_p = local_adaptation_luminance(Lp, px_per_deg, opt.adaptation_radius_deg)
    La_s = local_adaptation_luminance(np.maximum(Ls, 1e-9), px_per_deg, opt.adaptation_radius_deg)
    if opt.global_adaptation:
        La_p = np.full_like(Lp, 10 ** np.mean(np.log10(Lp)))
        La_s = np.full_like(Lp, 10 ** np.mean(np.log10(np.maximum(Ls, 1e-9))))

    # 4 rod/cone weight from the adaptation field; 5 bleached rods can't contribute yet
    m, La_mes = adaptation_coefficient(La_p, La_s)
    m_eff = 1.0 - (1.0 - m) * rod_readiness(observer.minutes_in_dark)
    L_mes = _lmes(m_eff, Lp, Ls)

    # 6 colour appearance: scene viewing conditions -> display viewing conditions
    # how much of display white the adaptation level gets: 20% in daylight, less as light
    # falls (ferwerda 1996 thresholds). white is mixed between frame-global and local.
    gP = float(10 ** np.mean(np.log10(La_p))); gS = float(10 ** np.mean(np.log10(np.maximum(La_s, 1e-12))))
    mG, La_glob = adaptation_coefficient(gP, gS); La_glob = float(La_glob)
    f = float(display_fraction(gP, gS, La_glob, rod_readiness(observer.minutes_in_dark), display_white_cd=display.white_cd))
    Lw = La_glob ** (1 - opt.local_white) * np.maximum(La_mes, 1e-9) ** opt.local_white / f
    d65 = np.array([0.3127, 0.3290])
    if opt.scene_white_xy is None:
        avg = xyz.reshape(-1, 3).mean(0)
        white_xy = d65 + opt.illuminant_follow * float(mG) * (avg[:2] / avg.sum() - d65)  # rods do not colour-adapt
    else:
        white_xy = np.asarray(opt.scene_white_xy)
    white = colour.xy_to_XYZ(white_xy) * 100.0
    xyz_m = xyz * (L_mes / Lp)[..., None]                    # mesopic luminance, cone chromaticity
    rel = xyz_m / Lw[..., None] * 100.0
    # very bright sources: cap at 4x white, keep chromaticity (cam16 inverse breaks far above white)
    over = np.maximum(rel[..., 1] / 400.0, 1.0)[..., None]
    disp = scene_to_display_xyz(rel / over, white, np.maximum(La_mes, 1e-4),
                                display.white_cd * 0.2, "Average", display.surround)
    bad = ~np.isfinite(disp).all(-1) | (disp < 0).any(-1)
    disp[bad] = np.array([95.047, 100.0, 108.883]) * np.clip(rel[bad, 1:2] / 100.0, 0, 1)

    # 7 colour fades toward rod vision as m falls
    s = disp.sum(-1, keepdims=True) + 1e-12
    xy = disp[..., :2] / s
    xy = xy * m_eff[..., None] + np.asarray(opt.scotopic_tint_xy) * (1.0 - m_eff[..., None])
    Y = disp[..., 1] * visibility(L_mes, observer.minutes_in_dark)
    disp = np.stack([xy[..., 0] * Y / xy[..., 1], Y, (1 - xy[..., 0] - xy[..., 1]) * Y / xy[..., 1]], -1)

    # 8 acuity: detail the eye can't resolve at this light level is removed
    if opt.acuity:
        table = cutoff_table(age=observer.age, eyes=observer.eyes, field_area_deg2=observer.field_area_deg2)
        disp = apply_acuity(disp, La_mes, px_per_deg, table, m=m_eff)

    sky_L = opt.sky_luminance if opt.sky_luminance is not None else float(np.percentile(Lp, 10))
    info = dict(
        pupil_mm=float(pupil_diameter_mm(float(np.exp(np.mean(np.log(La_p)))), observer.field_area_deg2,
                                         observer.age, observer.eyes)),
        median_m=float(np.median(m_eff)),
        display_fraction=f,
        limiting_magnitude_sky=float(limiting_magnitude(sky_L, observer.observer_factor_F,
                                                              observer.minutes_in_dark)),
    )
    return Result(rgb=_xyz_to_srgb(disp), m=m_eff, La=La_mes, info=info)
