"""the web app's gpu shader must reproduce the python reference, pixel for pixel.

runs the built page in headless chrome (software webgl), feeds it a test image,
reads the canvas back and compares with eyetrue.render on the same input.
glare / local adaptation / detail-loss use fast gpu approximations, so the exact
comparison is made with those off; they are checked separately for sane behaviour.
"""
import base64, io, os, subprocess, sys, warnings
import numpy as np
import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from eyetrue import render, Observer, Display, Options
from eyetrue.sdr import srgb_to_scene_xyz

pw = pytest.importorskip("playwright.sync_api")
DIST = os.path.join(ROOT, "web", "dist", "index.html")
N, FOV = 256, 65.0


def _image():
    rng = np.random.default_rng(3)
    img = np.zeros((N, N, 3))
    cols = rng.uniform(0.08, 0.9, (8, 8, 3))
    cols[0, :, :] = np.linspace(0.08, 0.9, 8)[:, None]           # a grey ramp
    cols[1, 0], cols[1, 1], cols[1, 2] = (0.8, 0.1, 0.1), (0.1, 0.1, 0.8), (0.1, 0.7, 0.1)
    for i in range(8):
        for j in range(8):
            img[i * 32:(i + 1) * 32, j * 32:(j + 1) * 32] = cols[i, j]
    return (img * 255).round().astype(np.uint8)


@pytest.fixture(scope="module")
def page():
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_web.py")], check=True, capture_output=True)
    with pw.sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 1200, "height": 800})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto("file://" + DIST)
        buf = io.BytesIO(); Image.fromarray(_image()).save(buf, "PNG")
        pg.evaluate("() => { LN.auto.on = false; }")
        pg.evaluate("u => LN.loadImage(u)", "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode())
        pg.errs = errs
        yield pg
        b.close()


def _web(page, **st):
    page.evaluate("s => { Object.assign(LN.state, s); LN.ui(); LN.render(); }", st)
    png = base64.b64decode(page.evaluate("() => document.getElementById('c').toDataURL('image/png').split(',')[1]"))
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(float)


def _ref(scene_log, mins, age=30):
    L = 10 ** scene_log
    xyz = srgb_to_scene_xyz(_image() / 255.0, L)
    white = max(20, min(400, 5 * L))
    surround = "Average" if L >= 30 else "Dim" if L >= 0.5 else "Dark"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = render(xyz, N / FOV, Observer(age=age, minutes_in_dark=mins, field_deg=FOV), Display(white, surround),
                   Options(glare=False, acuity=False, global_adaptation=True))
    return r.rgb * 255.0


EXACT = dict(glare=False, acuity=False, localAdapt=False, boost=1, fov=FOV, split=0, iris=0.5)


@pytest.mark.parametrize("scene,mins,age", [(2.5, 10, 30), (0.0, 10, 30), (-1.0, 30, 30), (-2.0, 40, 30), (-2.0, 3, 30), (1.0, 20, 70)])
def test_shader_matches_python(page, scene, mins, age):
    web = _web(page, scene=scene, mins=mins, age=age, **EXACT)
    ref = _ref(scene, mins, age)
    d = np.abs(web - ref)
    assert not page.errs, page.errs
    assert d.mean() < 1.0 and np.percentile(d, 99) < 3.0, (d.mean(), np.percentile(d, 99), d.max())


def test_no_errors_and_camera_view_is_untouched(page):
    web = _web(page, scene=2.0, mins=10, age=30, split=1, **{k: v for k, v in EXACT.items() if k != "split"})
    assert np.abs(web - _image()).max() <= 1.0
    assert not page.errs, page.errs


def test_full_effects_behave(page):
    base = dict(age=30, fov=FOV, split=0, iris=0.5, boost=1, glare=True, acuity=True, localAdapt=True)
    day = _web(page, scene=3.0, mins=0, **base)
    night = _web(page, scene=-2.0, mins=40, **base)
    fresh = _web(page, scene=-2.0, mins=0, **base)
    sat = lambda a: (a.max(-1) - a.min(-1)).mean()
    edge = lambda a: np.abs(np.diff(a.mean(-1), axis=1)).max()
    tele = dict(base, fov=8.0)                   # narrow view: enough pixels per degree to show detail loss
    soft = _web(page, scene=-2.0, mins=40, **tele)
    crisp = _web(page, scene=-2.0, mins=40, **dict(tele, acuity=False))
    for a in (day, night, fresh):
        assert np.isfinite(a).all()
    assert sat(night) < 0.35 * sat(day)          # colour drains at night
    assert edge(soft) < 0.6 * edge(crisp)        # fine detail softens at night
    assert fresh.mean() < 0.5 * night.mean()     # straight out of a bright room you see far less
    assert night.mean() < 0.6 * day.mean()       # night is shown dark, not re-brightened to mid-grey
    assert not page.errs, page.errs


def test_no_settings_and_photo_light_is_read_from_exposure_data(page):
    assert page.locator("input[type=range], select, input[type=checkbox]").count() == 0
    def jpeg(t, N, iso, level):
        im = Image.fromarray(np.full((64, 64, 3), level, np.uint8)); ex = Image.Exif()
        ifd = ex.get_ifd(0x8769); ifd[0x829A] = t; ifd[0x829D] = N; ifd[0x8827] = iso
        b = io.BytesIO(); im.save(b, "JPEG", exif=ex); return base64.b64encode(b.getvalue()).decode()
    js = """async b64 => { const buf = Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer; const m = LN.exif(buf);
            LN.auto.on = true; await LN.loadImage('data:image/jpeg;base64,' + b64, m); LN.auto.on = false; return [m, LN.state.scene]; }"""
    from PIL.TiffImagePlugin import IFDRational as Fraction
    m, scene = page.evaluate(js, jpeg(Fraction(1, 1000), Fraction(18, 10), 50, 120))     # sunny-day exposure
    assert m["iso"] == 50 and abs(m["t"] - 0.001) < 1e-6 and abs(m["N"] - 1.8) < 1e-6
    assert abs(scene - np.log10(12.5 * 1.8 ** 2 / (0.001 * 50))) < 1e-6 and scene > 2.5
    m, scene = page.evaluate(js, jpeg(Fraction(1, 4), Fraction(18, 10), 6400, 120))      # night exposure
    assert scene < -1.5
    assert not page.errs, page.errs
