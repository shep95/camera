# model — the source of literally nothing

everything the site serves is generated from this folder.

- `eyetrue/` — python reference of the eye model, one module per branch of the eye (pupil, scatter in the eye, rods and cones, dark adaptation, brightness, colour appearance, detail), plus `reconstruct/` (the aureon stage: frame averaging, alignment, event test). each module names its published source; values marked `[assumption]` are not yet tuned on real scenes.
- `web/template.html` — the camera app and its shaders. `web/static/` — manifest and offline worker.
- `tools/build_web.py` — builds the site. `python tools/build_web.py ..` writes it to the repo root (what vercel serves).
- `tools/bench.py` — aureon §15 benchmark against a scene with a known answer.
- `tests/` — `test_branches.py` (model vs sources), `test_web.py` (shader = python, pixel for pixel), `test_app.py` (the app as used: opens to camera, survives a lost graphics context, saves the right photo).

```
pip install -r requirements.txt
python tools/build_web.py .. && python -m pytest -q -W ignore tests
```
the web tests need google chrome. what is still shader-only (not in the python reference): frame averaging on live video, colour softening, the blown-out-lights rule, edge-aware adaptation.
