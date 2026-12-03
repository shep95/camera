"""each test pins a branch to the published behaviour it claims to model."""
import os, subprocess, sys
import numpy as np
import colour
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from eyetrue.optics.pupil import pupil_diameter_mm
from eyetrue.optics.glare import glare_psf
from eyetrue.optics.lens import delta_density_400
from eyetrue.retina.mesopic import adaptation_coefficient, A, B
from eyetrue.retina.photoreceptors import scotopic_luminance
from eyetrue.adaptation import dark
from eyetrue.spatial.acuity import cutoff_cpd
from eyetrue.sky.stars import limiting_magnitude, sky_mu
from eyetrue import render, Observer, Display


# --- constants are reproducible from the datasets --------------------------------
def test_constants_regenerate_identically():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "fit_constants.py")],
                         capture_output=True, text=True, check=True).stdout
    assert out.strip() == open(os.path.join(ROOT, "eyetrue", "constants.py")).read().strip()


def test_scotopic_555_matches_cie_dataset():
    assert colour.colorimetry.SDS_LEFS_SCOTOPIC["CIE 1951 Scotopic Standard Observer"][555] == pytest.approx(0.402)


# --- optics ---------------------------------------------------------------------
def test_pupil_reference_value_matches_stanley_davies():
    L, a = 100.0, 900 * np.pi
    x = (L * a / 846) ** 0.41
    assert pupil_diameter_mm(L, a, 28.58, 2) == pytest.approx(7.75 - 5.75 * x / (x + 2))


def test_pupil_shrinks_with_light_and_age():
    Ls = np.logspace(-4, 4, 20)
    d = pupil_diameter_mm(Ls)
    assert np.all(np.diff(d) < 0)
    assert pupil_diameter_mm(0.01, age=75) < pupil_diameter_mm(0.01, age=25)
    assert 6.5 < pupil_diameter_mm(1e-4, age=25) < 8.0      # dark-adapted young pupil


def test_glare_age_and_pigment():
    assert glare_psf(5, age=75) > glare_psf(5, age=25)
    assert glare_psf(60, iris_pigment=1.0) > glare_psf(60, iris_pigment=0.0)
    assert glare_psf(1, 0, 0) == pytest.approx(10 + 5)       # 10/1 + 5/1 at age 0, p = 0


def test_lens_density_rates():
    assert delta_density_400(52) - delta_density_400(42) == pytest.approx(0.12)
    assert delta_density_400(80) - delta_density_400(70) == pytest.approx(0.40)


# --- retina ---------------------------------------------------------------------
def test_mesopic_limits_and_fixed_point():
    m, _ = adaptation_coefficient(10.0, 20.0); assert m == 1.0
    m, _ = adaptation_coefficient(0.001, 0.002); assert m == 0.0
    m, Lmes = adaptation_coefficient(0.3, 0.6)
    assert 0 < m < 1
    assert m == pytest.approx(A + B * np.log10(Lmes), abs=1e-6)


def test_purkinje_shift_blue_gains_on_red():
    cmf = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]
    ill = colour.SDS_ILLUMINANTS["D65"]
    cc = colour.SDS_COLOURCHECKERS["BabelColor Average"]
    def xyz(name, Y):
        v = colour.sd_to_XYZ(cc[name], cmf, ill) ; return v / v[1] * Y
    ratios = {}
    for name in ("blue", "red"):
        x = xyz(name, 0.02)
        m, _ = adaptation_coefficient(0.02, scotopic_luminance(x))
        ratios[name] = scotopic_luminance(x) / x[1]
    assert ratios["blue"] > 2 * ratios["red"]


# --- adaptation -----------------------------------------------------------------
def test_dark_adaptation_timings():
    t = np.linspace(0, 60, 601)
    th = dark.log_threshold(t)
    assert np.all(np.diff(th) <= 1e-12)
    assert abs(dark.log_threshold(40) - dark.ROD_FINAL) <= 0.1 + 1e-9
    cone = dark.C_PLATEAU + dark.C0 * np.exp(-t / dark.TAU_C)
    rod = dark.ROD_FINAL + dark.R0 * np.exp(-t / dark.TAU_R)
    brk = t[np.argmax(rod < cone)]
    assert 5 <= brk <= 10


# --- spatial --------------------------------------------------------------------
def test_barten_reference_value():
    from colour.contrast import contrast_sensitivity_function_Barten1999
    assert contrast_sensitivity_function_Barten1999(4) == pytest.approx(360.869, rel=1e-3)


def test_acuity_rises_with_light():
    c = [cutoff_cpd(L) for L in (0.001, 0.1, 10, 1000)]
    assert all(np.diff(c) > 0)
    assert 30 < c[-1] < 80          # daylight resolution limit in cycles/deg


def test_rod_vision_respects_shlaer_ceiling():
    from eyetrue.spatial.acuity import effective_cutoff, ROD_MAX_CPD
    assert effective_cutoff(cutoff_cpd(0.001), m=0.0) <= ROD_MAX_CPD + 1e-9
    assert effective_cutoff(cutoff_cpd(100), m=1.0) == pytest.approx(cutoff_cpd(100))


# --- sky ------------------------------------------------------------------------
def test_limiting_magnitude_dark_vs_city():
    dark_sky = 1.08e5 * 10 ** (-0.4 * 21.5)
    assert sky_mu(dark_sky) == pytest.approx(21.5, abs=0.01)
    assert 6.0 < limiting_magnitude(dark_sky, F=1.4) < 7.0
    assert limiting_magnitude(dark_sky * 10) < limiting_magnitude(dark_sky)
    assert np.isnan(limiting_magnitude(3.0))   # twilight sky: outside the formula's scope
    assert limiting_magnitude(dark_sky, minutes_in_dark=0) < limiting_magnitude(dark_sky, minutes_in_dark=40)


# --- whole pipeline -------------------------------------------------------------
def _scene(Y):
    rng = np.random.default_rng(0)
    xyz = rng.uniform(0.2, 1.0, (40, 60, 3)) * Y
    return xyz


def test_pipeline_runs_and_orders_states():
    day = render(_scene(500), 4, Observer(minutes_in_dark=0), Display())
    night = render(_scene(0.005), 4, Observer(minutes_in_dark=30), Display(20, "Dark"))
    fresh = render(_scene(0.005), 4, Observer(minutes_in_dark=0), Display(20, "Dark"))
    for r in (day, night, fresh):
        assert np.isfinite(r.rgb).all() and r.rgb.min() >= 0 and r.rgb.max() <= 1
    assert np.median(night.m) < np.median(day.m)
    assert fresh.rgb.mean() < night.rgb.mean()      # just out of a bright room: you see less
    sat = lambda r: (r.rgb.max(-1) - r.rgb.min(-1)).mean()
    assert sat(night) < sat(day)                     # colour fades at night


def test_brightness_night_is_shown_dark():
    from eyetrue.adaptation.brightness import display_fraction, log_tp, log_ts
    assert log_tp(2.0) == pytest.approx(0.745) and log_ts(-1.0) == pytest.approx(-1.395)   # ferwerda 1996 eq. 4, 5
    Ls = np.array([1000, 100, 10, 1, 0.1, 0.01, 0.001])
    f = display_fraction(Ls, Ls * 1.5, Ls)
    assert f[0] == pytest.approx(0.2) and f[1] == pytest.approx(0.2)
    assert np.all(np.diff(f) <= 1e-12) and 0.005 < f[4] < 0.05 and f[6] < 0.01
    day = render(_scene(500), 4, Observer(minutes_in_dark=0), Display())
    night = render(_scene(0.05), 4, Observer(minutes_in_dark=30), Display(20, "Dark"))
    assert night.rgb.mean() < 0.6 * day.rgb.mean()


def test_reconstruction_noise_falls_as_sqrt_n_and_follows_real_change():
    from eyetrue.reconstruct.accumulate import accumulate, frames_needed, global_flow
    rng = np.random.default_rng(0); truth = rng.uniform(40, 200, (40, 40)); sigma = 8.0
    frames = truth + rng.normal(0, sigma, (16, 40, 40))
    est, n = accumulate(frames, sigma, 16)
    assert np.std(est - truth) == pytest.approx(sigma / 4, rel=0.15)          # aureon owl: sigma_n = sigma_1 / sqrt(n)
    assert frames_needed(8.0) == 32 and frames_needed(0.5) == 1 and frames_needed(3.0) == 9
    moved = frames.copy(); moved[8:, 10:20, 10:20] += 100                      # an object appears at frame 8
    est2, n2 = accumulate(moved, sigma, 16)
    assert abs((est2 - truth)[10:20, 10:20].mean() - 100) < 3                  # no ghost: the estimate follows it
    yy, xx = np.mgrid[:60, :80]; img = 100 + 50 * np.sin(xx / 6.0) * np.cos(yy / 7.0)
    u, v = global_flow(img, 100 + 50 * np.sin((xx - 0.4) / 6.0) * np.cos((yy + 0.3) / 7.0))
    assert u == pytest.approx(0.4, abs=0.05) and v == pytest.approx(-0.3, abs=0.05)
