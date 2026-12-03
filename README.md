# literally nothing

a camera that shows the scene the way human eyes would have seen it, instead of the way a sensor recorded it.

- **the site** (`index.html`, `app.js`, `styles.css`, `fonts/`) is static and is what vercel serves. it opens the camera or a photo, reads the light level by itself, and renders through a model of the eye in webgl2. there are no settings: only which view to show, and save.
- **it opens like a phone camera**: the page goes straight to the live camera, installs to the home screen (`manifest.webmanifest`), and keeps working offline (`sw.js`). there is no server; photos never leave the device.
- **the model** (`model/`) is the python reference: one module per branch of the eye (pupil, scatter, lens, rods and cones, dark adaptation, colour appearance, acuity), each with its published source in the docstring. `app.js` is generated from it.

```
cd model
pip install numpy scipy colour-science pillow pytest playwright
python tools/build_web.py     # writes model/web/dist; copy its contents to the repo root
python -m pytest -q tests     # 25 tests; the web tests need google chrome
```

what it does not do: it never adds detail. it only dims, greys, softens and glows what the camera recorded.

known limits: a browser cannot read raw sensor data, so the light level is an estimate (from the photo's exposure data when present, otherwise from the picture itself); lights the camera clipped stay clipped.
