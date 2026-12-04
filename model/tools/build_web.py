"""build the web app: inject constants computed by the python reference into web/template.html.

run:  python tools/build_web.py        ->  web/dist/   (used by the tests)
      python tools/build_web.py ..     ->  the repo root (what vercel serves)
no number in the web app's eye model is typed by hand; they come from here.
"""
import json, os, sys, warnings
import numpy as np

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from eyetrue.constants import SCOTOPIC_FROM_XYZ, V_SCOTOPIC_555
from eyetrue.retina.mesopic import A, B
from eyetrue.adaptation import dark
from eyetrue.spatial.acuity import cutoff_table, ROD_MAX_CPD
from eyetrue.sdr import RGB_TO_XYZ, XYZ_TO_RGB

FIELD = np.pi * (65 / 2) ** 2   # 65-degree camera view
ages = [20, 30, 40, 50, 60, 70, 80]
logL = np.linspace(-6, 5, 45)
VERSION = "0.7.4"
K = dict(
    version=VERSION,
    scot=SCOTOPIC_FROM_XYZ.tolist(), V0=V_SCOTOPIC_555, MA=A, MB=B,
    rgb2xyz=RGB_TO_XYZ.tolist(), xyz2rgb=XYZ_TO_RGB.tolist(),
    dark=dict(ROD_FINAL=dark.ROD_FINAL, C_PLATEAU=dark.C_PLATEAU, C0=dark.C0, TAU_C=dark.TAU_C, TAU_R=dark.TAU_R, R0=dark.R0),
    cut_logL=logL.tolist(), cut_ages=ages,
    cut=[np.round(cutoff_table(logL, age=a, field_area_deg2=FIELD)[1], 4).tolist() for a in ages],
    ROD_MAX_CPD=ROD_MAX_CPD, KSIG=float(np.sqrt(-np.log(0.1) / (2 * np.pi ** 2))),
)
src = open(os.path.join(ROOT, "web", "template.html")).read()
assert "/*__CONSTANTS__*/null" in src
# split into three files so the site can run under a strict content-security-policy (no inline code)
import re, shutil
css = re.search(r"<style>\n(.*?)</style>", src, re.S).group(1)
js = re.search(r"<script>\n(.*?)</script>", src, re.S).group(1).replace("/*__CONSTANTS__*/null", json.dumps(K, separators=(",", ":")))
html = re.sub(r"<style>.*?</style>", '<link rel="stylesheet" href="styles.css">', src, flags=re.S)
html = re.sub(r"<script>.*?</script>", '<script src="app.js"></script>', html, flags=re.S)
html = re.sub(r'<link rel="preconnect"[^>]*>\n<link href="https://fonts[^>]*>\n', "", html)
FONTS = [("Instrument Serif", "italic", 400, "instrument-serif-latin-400-italic.woff2"),
         ("Inter", "normal", 200, "inter-latin-200-normal.woff2"), ("Inter", "normal", 300, "inter-latin-300-normal.woff2"),
         ("Inter", "normal", 400, "inter-latin-400-normal.woff2")]
face = "".join(f'@font-face{{font-family:"{f}";font-style:{st};font-weight:{w};font-display:swap;src:url(fonts/{fn}) format("woff2")}}\n' for f, st, w, fn in FONTS)
dist = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "web", "dist")   # pass the repo root to publish
os.makedirs(os.path.join(dist, "fonts"), exist_ok=True)
for name, text in (("index.html", html), ("styles.css", face + css), ("app.js", js)):
    open(os.path.join(dist, name), "w").write(text)
for *_, fn in FONTS:
    shutil.copy(os.path.join(ROOT, "web", "fonts", fn), os.path.join(dist, "fonts", fn))
# app shell: manifest, offline worker (cache name = hash of the files), icons drawn here
import hashlib
from PIL import Image, ImageDraw
ver = hashlib.sha1((html + css + js).encode()).hexdigest()[:10]
shutil.copy(os.path.join(ROOT, "web", "static", "manifest.webmanifest"), dist)
open(os.path.join(dist, "sw.js"), "w").write(open(os.path.join(ROOT, "web", "static", "sw.js")).read().replace("__VERSION__", ver))
os.makedirs(os.path.join(dist, "icons"), exist_ok=True)
def icon(n, name, scale):
    S = n * 4; im = Image.new("RGB", (S, S), "#070909"); d = ImageDraw.Draw(im); c = S / 2; r = S * 0.30 * scale
    d.ellipse([c - r, c - r, c + r, c + r], outline="#eef0ee", width=max(2, int(S * 0.022 * scale)))
    r2 = r * 0.78; d.ellipse([c - r2, c - r2, c + r2, c + r2], fill="#5c8c54")
    im.resize((n, n), Image.LANCZOS).save(os.path.join(dist, "icons", name))
icon(192, "icon-192.png", 1.0); icon(512, "icon-512.png", 1.0); icon(512, "icon-maskable-512.png", 0.78); icon(180, "apple-touch-icon.png", 1.0)
assert "<style" not in html and "style=" not in html and "fonts.googleapis" not in html
print("wrote", dist, {n: os.path.getsize(os.path.join(dist, n)) for n in ("index.html", "styles.css", "app.js")})
