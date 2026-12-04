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
