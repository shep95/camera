"""the camera app as a person uses it: opens to the camera, survives a lost graphics context,
saves the right picture with a record inside, wastes no work. chrome's built-in test camera stands in
for a real one, and the page is served with the same security headers as the live site."""
import base64, functools, http.server, io, json, os, subprocess, sys, threading
import numpy as np
import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pw = pytest.importorskip("playwright.sync_api")
DIST = os.path.join(ROOT, "web", "dist")
ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
        "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"]


def _headers():
    for cand in (os.path.join(ROOT, "..", "vercel.json"), os.path.join(ROOT, "web", "static", "vercel.json")):
        if os.path.exists(cand):
            hs = json.load(open(cand))["headers"][0]["headers"]
            return [(h["key"], h["value"].replace("; upgrade-insecure-requests", "")) for h in hs if h["key"] != "Strict-Transport-Security"]
    return []


@pytest.fixture(scope="module")
def site():
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_web.py")], check=True, capture_output=True)
    H = _headers()

    class S(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k): super().__init__(*a, directory=DIST, **k)
        def end_headers(self):
            for k, v in H: self.send_header(k, v)
            super().end_headers()
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with pw.sync_playwright() as p:
        global _PW; _PW = p
        b = p.chromium.launch(channel="chrome", args=ARGS)
        yield b, f"http://127.0.0.1:{srv.server_address[1]}/"
        b.close()
    srv.shutdown()


_ctx = []


@pytest.fixture(autouse=True)
def _close_pages():          # one camera page at a time: several at once overload software graphics
    yield
    while _ctx:
        _ctx.pop().close()


def _open(site, **ctx):
    b, url = site
    c = b.new_context(accept_downloads=True, **ctx); _ctx.append(c); pg = c.new_page(); pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.on("console", lambda m: pg.errs.append(m.text) if m.type == "error" else None)
    pg.goto(url, timeout=60000); pg.wait_for_function("() => document.getElementById('app').classList.contains('has')", timeout=60000)
    return pg


def _pixels(pg):
    png = base64.b64decode(pg.evaluate("() => document.getElementById('c').toDataURL('image/png').split(',')[1]"))
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(float)


def test_opens_straight_to_the_camera_with_no_settings(site):
    pg = _open(site, viewport={"width": 390, "height": 844})
    assert pg.locator("input[type=range], select, input[type=checkbox]").count() == 0
    assert pg.locator("#save").is_enabled()
    assert "light:" in pg.locator("#read").inner_text()
    assert "shown the way eyes would see it" in pg.locator("#c").get_attribute("aria-label")
    assert not pg.errs, pg.errs


def test_recovers_when_the_graphics_context_is_lost(site):
    pg = _open(site, viewport={"width": 900, "height": 600})
    pg.evaluate("() => { window.__x = LN.gl.getExtension('WEBGL_lose_context'); window.__x.loseContext(); }")
    pg.wait_for_timeout(600)
    pg.evaluate("() => window.__x.restoreContext()")
    pg.wait_for_timeout(2500)
    assert _pixels(pg).mean() > 3, "picture stayed black after the context came back"
    assert pg.locator("#save").is_enabled() and not pg.errs, pg.errs


def test_no_drawing_without_a_new_camera_frame(site):
    pg = _open(site, viewport={"width": 900, "height": 600})
    draws = pg.evaluate("""() => new Promise(r => { LN.state.freeze = true;          // no new frames are accepted
        requestAnimationFrame(() => requestAnimationFrame(() => { const g = LN.gl, d = g.drawArrays.bind(g); let draws = 0, rafs = 0;
        g.drawArrays = (...a) => { draws++; return d(...a); };
        const t = () => { rafs++; if (rafs < 8) requestAnimationFrame(t); else r(draws); }; requestAnimationFrame(t); })); })""")
    assert draws == 0, draws                                       # the old code redrew on every screen refresh


def test_photo_is_always_the_eye_view_and_carries_its_record(site):
    pg = _open(site, viewport={"width": 900, "height": 600})
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { LN.state.split = 1; LN.ui(); }")          # screen shows 'the camera'
    with pg.expect_download(timeout=120000) as d:
        pg.locator("#save").click(no_wait_after=True, timeout=60000)
    path = d.value.path(); im = Image.open(path); ex = im.getexif()
    assert ex[0x0131].startswith("literally nothing 0.") and "eye-model view" in ex[0x010E] and "nothing generated or added" in ex[0x010E]
    assert len(ex[0x0132]) == 19
    assert pg.evaluate("() => LN.state.split") == 1                 # the screen went back to what it showed
    assert max(im.size) >= 640 and not pg.errs, (im.size, pg.errs)


def test_side_by_side_line_can_be_dragged(site):
    pg = _open(site, viewport={"width": 900, "height": 600})
    pg.locator("[data-view='0.5']").click()
    box = pg.locator("#c").bounding_box()
    pg.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5); pg.mouse.down()
    pg.mouse.move(box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.5); pg.mouse.up()
    s = pg.evaluate("() => LN.state.split")
    assert 0.02 <= s < 0.45 and pg.locator("[data-view='0.5']").get_attribute("aria-pressed") == "true"
    # each side is named, and the names sit on their own side of the line
    L, R = pg.locator("#tagL"), pg.locator("#tagR"); lb, rb = L.bounding_box(), R.bounding_box()
    line = box["x"] + box["width"] * s
    assert L.inner_text() == "the camera" and R.inner_text() == "your eyes"
    assert lb["x"] + lb["width"] <= line + 1 and rb["x"] >= line - 1, (lb, rb, line)
    pg.locator("[data-view='0']").click()
    assert not L.is_visible() and not R.is_visible()


def test_engine_is_not_reachable_on_the_live_site():
    js = open(os.path.join(DIST, "app.js")).read()
    line = [l for l in js.splitlines() if "window.LN" in l]
    assert len(line) == 1 and 'location.hostname === "127.0.0.1"' in line[0] and line[0].lstrip().startswith("if (")


def test_no_bright_halo_along_a_strong_edge(site):
    pg = _open(site, viewport={"width": 900, "height": 600})
    img = np.zeros((256, 256, 3), np.uint8); img[:128] = 215; img[128:] = 28      # bright sky over dark ground
    buf = io.BytesIO(); Image.fromarray(img).save(buf, "PNG")
    pg.evaluate("u => { LN.auto.on = false; return LN.loadImage(u); }", "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode())
    pg.evaluate("() => { Object.assign(LN.state, {scene: 2.5, mins: 10, glare: false, acuity: false, split: 0, fov: 65}); LN.ui(); LN.render(); }")
    out = _pixels(pg).mean(-1)
    near, far = out[132:140].mean(), out[200:240].mean()                           # dark side: next to the edge vs well away
    assert abs(near - far) / max(far, 1) < 0.25, (near, far)


def test_slow_device_gets_a_smaller_live_picture_but_a_full_size_photo(site):
    # software graphics here is far slower than any phone, so this page IS the slow device
    pg = _open(site, viewport={"width": 900, "height": 600})
    pg.wait_for_function("() => LN.cap < 1920", timeout=150000)
    pg.wait_for_function("() => document.getElementById('c').width <= 1280", timeout=60000)
    live = pg.evaluate("() => [document.getElementById('c').width, LN.cap]")
    assert live[0] <= 1280, live
    pg.evaluate("() => LN.save()")                                  # dim/grainy path: burst at the camera's full video size
    pg.wait_for_function("() => LN.lastSave && LN.lastSave.how", timeout=150000)
    ls = pg.evaluate("() => LN.lastSave")
    assert ls["how"] == "burst" and ls["w"] > live[0], (ls, live)
    assert not pg.errs, pg.errs


def test_clean_light_uses_the_cameras_full_size_photo(site):
    pg = _open(site, viewport={"width": 900, "height": 600})
    pg.evaluate("""async () => { const c = document.createElement('canvas'); c.width = 3264; c.height = 2448;
        const x = c.getContext('2d'); x.fillStyle = '#777'; x.fillRect(0, 0, 3264, 2448); x.fillStyle = '#c33'; x.fillRect(400, 300, 900, 700);
        const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.9)); ImageCapture.prototype.takePhoto = () => Promise.resolve(blob); }""")
    with pg.expect_download(timeout=150000) as d:
        pg.evaluate("() => { LN.save(true); }")
    im = Image.open(d.value.path())
    ls = pg.evaluate("() => LN.lastSave")
    assert ls["how"] == "photo" and im.size == (3264, 2448), (ls, im.size)
    px = np.asarray(im.convert("RGB")).astype(float)
    assert px[600, 800, 0] > px[600, 800, 2] + 8 and abs(px[2000, 2500, 0] - px[2000, 2500, 2]) < 12     # red patch red, grey stays grey
    assert not pg.errs, pg.errs


def test_one_odd_light_reading_cannot_flip_the_picture(site):
    """the 'glitching between looks' report: a single bad reading (a hand moving through the frame makes it
    look grainier, so darker) used to be believed at once. now a big change must hold for three readings."""
    pg = _open(site, viewport={"width": 900, "height": 600})
    r = pg.evaluate("""() => { LN.state.freeze = true; const a = LN.auto, o = a.obs; let t = 1000;
        const feed = (sig, y, n) => { for (let i = 0; i < n; i++) { o.sigma = sig; a.y = y; a.yAtt = y; a.ySm = y; t += 400; LN.meter(t); } return LN.state.scene; };
        const settled = feed(1.0, 0.18, 30);            // steady lit room
        const afterOdd = feed(6.0, 0.18, 1);            // one reading that says 'much darker'
        const back = feed(1.0, 0.18, 2);
        const afterReal = feed(6.0, 0.18, 12);          // the light really did drop, and stayed down
        return { settled, afterOdd, back, afterReal }; }""")
    assert abs(r["afterOdd"] - r["settled"]) < 0.25, r           # one odd reading barely moves it
    assert abs(r["back"] - r["settled"]) < 0.25, r
    assert r["afterReal"] < r["settled"] - 1.0, r                 # a real, lasting change is followed


def test_grain_settles_everywhere_on_a_shaky_night_feed(site):
    """the 'fizzing particles' report: grain is stronger in bright and blue areas than in the middle of the frame.
    measuring it in one spot left those areas never settling. feed: brightness-dependent grain, noisy blue, hand shake."""
    from scipy.ndimage import gaussian_filter as _g
    W, H = 640, 360; yy, xx = np.mgrid[:H, :W]; base = np.zeros((H, W, 3))
    base[...] = np.stack([40 + 20 * yy / H, 46 + 20 * yy / H, 52 + 26 * yy / H], -1)
    base[yy > 150 + 10 * np.sin(xx / 70.0)] = (60, 70, 200); base[yy > 210] = (110, 120, 235)
    base[(yy > 170) & (yy < 215) & (xx > 300) & (xx < 520)] = (250, 250, 250)          # blown-out chair in the middle
    base = np.stack([_g(base[..., c], 0.8) for c in range(3)], -1); rng = np.random.default_rng(2)
    path = os.path.join(DIST, "..", "shaky.y4m")
    with open(path, "wb") as f:
        f.write(b"YUV4MPEG2 W%d H%d F30:1 Ip A1:1 C420jpeg\n" % (W, H)); sx = sy = 0.0
        for i in range(120):
            sx = 0.8 * sx + rng.normal(0, 1.0); sy = 0.8 * sy + rng.normal(0, 0.7)
            fr = np.roll(np.roll(base, int(round(sx)), 1), int(round(sy)), 0)
            rgb = np.clip(fr + rng.normal(0, 1, (H, W, 3)) * np.sqrt(9 + 0.55 * fr) * np.array([1.0, 0.9, 1.7]), 0, 255)
            r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
            y = 0.299 * r + 0.587 * g + 0.114 * b; u = -0.1687 * r - 0.3313 * g + 0.5 * b + 128; v = 0.5 * r - 0.4187 * g - 0.0813 * b + 128
            f.write(b"FRAME\n" + b"".join(np.clip(p, 0, 255).astype(np.uint8).tobytes() for p in (y, u[::2, ::2], v[::2, ::2])))
    _, url = site
    if True:
        b2 = _PW.chromium.launch(channel="chrome", args=ARGS + ["--use-file-for-fake-video-capture=" + os.path.abspath(path)])
        pg = b2.new_page(viewport={"width": 900, "height": 600}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url, timeout=60000); pg.wait_for_function("() => document.getElementById('app').classList.contains('has')", timeout=60000)
        pg.wait_for_timeout(22000)
        pg.evaluate("() => { LN.state.freeze = true; LN.state.split = -2; LN.render(); }")
        n = _pixels(pg)[..., 0] / 255 * 32
        sig = pg.evaluate("() => LN.auto.obs.sigB")
        b2.close()
    os.remove(path)
    table = n[220:340, 80:600]
    assert (table < 4).mean() < 0.05, ((table < 4).mean(), table.mean(), sig)      # was 99.5% never settling
    assert max(sig) > 6 and not errs, (sig, errs)                                  # the stronger grain was actually measured


def test_live_frames_are_never_copied_into_an_ordinary_canvas(site):
    """the 'very laggy' report. measured on the user's own machine: every copy of a camera frame into an ordinary
    canvas cost 7-9 ms, with spikes over 50 ms. measuring now happens on the graphics chip with one small read-back."""
    pg = _open(site, viewport={"width": 900, "height": 600})
    n = pg.evaluate("""() => new Promise(res => { let copies = 0; const P = CanvasRenderingContext2D.prototype, d = P.drawImage;
        P.drawImage = function (...a) { if (a[0] instanceof HTMLVideoElement) copies++; return d.apply(this, a); };
        let f = 0, last = -1; const t = () => { if (LN.auto.ms != null && LN.auto.ms !== last) { last = LN.auto.ms; f++; } if (f < 6) requestAnimationFrame(t); else { P.drawImage = d; res(copies); } }; t(); })""")
    assert n == 0, n
    assert pg.evaluate("() => LN.auto.obs.sigB.every(v => v > 0) && LN.auto.fps > 0") and not pg.errs, pg.errs


def test_grain_is_read_right_when_it_is_the_same_in_red_green_and_blue(site):
    """'the math is wrong'. theory §03c and §12: noise falls as 1/sqrt(n) only if the noise level is measured right, and a
    change counts as real only when it is beyond that noise. camera grain is mostly brightness grain, the same in red,
    green and blue. the old reading assumed three independent colours and came out at about 57% of the truth
    (simulation), so 1-4% of pixels a frame were wrongly called 'real change' and started over: fizzing."""
    W, H = 640, 360; yy, xx = np.mgrid[:H, :W]; rng = np.random.default_rng(5); true_sigma = 5.0
    base = 70 + 60 * (xx / W)                                                    # a smooth still scene
    path = os.path.join(DIST, "..", "luma.y4m")
    with open(path, "wb") as f:
        f.write(b"YUV4MPEG2 W%d H%d F30:1 Ip A1:1 C420jpeg\n" % (W, H))
        for i in range(90):
            y = np.clip(base + rng.normal(0, true_sigma, (H, W)), 0, 255).astype(np.uint8)
            f.write(b"FRAME\n" + y.tobytes() + bytes([128]) * (W * H // 2))
    _, url = site
    b2 = _PW.chromium.launch(channel="chrome", args=ARGS + ["--use-file-for-fake-video-capture=" + os.path.abspath(path)])
    pg = b2.new_page(viewport={"width": 900, "height": 600}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url, timeout=60000); pg.wait_for_function("() => document.getElementById('app').classList.contains('has')", timeout=60000)
    pg.wait_for_timeout(22000)
    pg.evaluate("() => { LN.state.freeze = true; LN.state.split = -2; LN.render(); }")
    n = _pixels(pg)[..., 0] / 255 * 32
    sig, nmax = pg.evaluate("() => [LN.auto.obs.sigB, LN.auto.obs.nmax]")
    b2.close(); os.remove(path)
    seen = [s for s in sig if s > 0.31]
    assert seen and all(0.8 * true_sigma < s < 1.25 * true_sigma for s in seen), (sig, nmax)   # was about 2.9 for a true 5
    assert (n < min(nmax, 4)).mean() < 0.02 and not errs, ((n < min(nmax, 4)).mean(), n.mean(), nmax, errs)
