"""render one physically built scene at three light levels, phone-style vs eye-true.

the scene is built from real spectra (colorchecker reflectances x cie illuminants),
so rods and cones see genuinely different things. light levels are approximate
textbook values, labelled below; this is a test scene, not a photograph.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import colour
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from eyetrue import render, Observer, Display, Options

H, W, PPD = 240, 480, 8.0           # 60 x 30 degree view
SHAPE = colour.SpectralShape(380, 780, 5)
CMF = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"].copy().align(SHAPE).values
REFL = [sd.copy().align(SHAPE).values for sd in colour.SDS_COLOURCHECKERS["BabelColor Average"].values()]


def ill(name_or_cct):
    if isinstance(name_or_cct, str):
        E = colour.SDS_ILLUMINANTS[name_or_cct].copy().align(SHAPE).values
    else:
        E = colour.sd_CIE_illuminant_D_series(colour.temperature.CCT_to_xy_CIE_D(name_or_cct)).copy().align(SHAPE).values
    return E / (E @ CMF[:, 1])


def build(sky_cd, ground_white_cd, sky_ill, ground_ill, moon_cd=None, lamp=None):
    xyz = np.zeros((H, W, 3))
    Es, Eg = ill(sky_ill), ill(ground_ill)
    horizon = int(H * 0.55)
    for r in range(horizon):                                # sky: brighter toward horizon
        xyz[r] = (Es @ CMF) * sky_cd * (0.4 + 0.6 * r / horizon)
    xyz[horizon:] = (Eg * REFL[18]) @ CMF * ground_white_cd * 0.6   # grey ground
    ph, pw = 22, 40                                         # 24 colorchecker patches
    for i, R in enumerate(REFL):
        r0, c0 = horizon + 12 + (i // 12) * (ph + 6), 12 + (i % 12) * pw
        xyz[r0:r0 + ph, c0:c0 + pw - 6] = (Eg * R) @ CMF * ground_white_cd
    if moon_cd:                                             # 0.5 deg disc
        yy, xx = np.mgrid[:H, :W]
        xyz[np.hypot(yy - 40, xx - 380) < 0.25 * PPD] = (ill(4100) @ CMF) * moon_cd
    if lamp:
        cd, (ly, lx) = lamp
        xyz[ly - 1:ly + 2, lx - 1:lx + 2] = (ill("HP1") @ CMF) * cd
    return xyz


def phone_style(xyz):
    """generic auto-exposure: median to 18% grey, srgb, clip. what cameras roughly do."""
    k = 0.18 / np.median(xyz[..., 1])
    lin = colour.XYZ_to_RGB(xyz * k, colour.RGB_COLOURSPACES["sRGB"], illuminant=None)
    return colour.cctf_encoding(np.clip(lin, 0, 1), function="sRGB")


scenes = [
    ("day  (sky ~4000 cd/m², surfaces ~1000)", build(4000, 1000, 6500, "D65"), Observer(minutes_in_dark=0), Display(400, "Average")),
    ("dusk (sky ~3 cd/m², surfaces ~1)", build(3, 1, 12000, 12000), Observer(minutes_in_dark=10), Display(80, "Dim")),
    ("moonlit night (surfaces ~0.01, moon ~2500)", build(0.002, 0.01, 4100, 4100, moon_cd=2500, lamp=(5000, (150, 60))),
     Observer(minutes_in_dark=30), Display(20, "Dark")),
    ("same night, just left a bright room (0 min dark)", None, Observer(minutes_in_dark=0), Display(20, "Dark")),
]
scenes[3] = (scenes[3][0], scenes[2][1], scenes[3][2], scenes[3][3])

fig, ax = plt.subplots(len(scenes), 2, figsize=(12, 3.2 * len(scenes)))
for i, (title, xyz, obs, disp) in enumerate(scenes):
    sky = float(np.median(xyz[:20, :, 1]))
    res = render(xyz, PPD, obs, disp, Options(sky_luminance=sky))
    lim = res.info['limiting_magnitude_sky']
    lim_txt = 'n/a (sky too bright)' if np.isnan(lim) else f'≈ {lim:.1f} mag'
    ax[i, 0].imshow(phone_style(xyz)); ax[i, 0].set_title("phone-style auto exposure — " + title, fontsize=8)
    ax[i, 1].imshow(res.rgb)
    ax[i, 1].set_title(f"eye-true — rod/cone m={res.info['median_m']:.2f}, pupil {res.info['pupil_mm']:.1f} mm, "
                       f"naked-eye star limit {lim_txt}", fontsize=8)
    for a in ax[i]: a.axis("off")
    print(title, res.info)
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eye_true_vs_phone.png")
plt.savefig(out, dpi=110)
print("saved", out)
