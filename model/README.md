# eyetrue — reference model of human vision for *literally nothing*

python/numpy reference implementation. every branch of the eye is one module, with
its published equations and constants in the docstring. this is the "ground truth"
the phone's gpu (vulkan / metal) port must match.

```
pip install numpy scipy colour-science matplotlib pytest
python -m pytest -q tests          # 14 tests, each pins a branch to its source
python demo/run_demo.py            # writes demo/eye_true_vs_phone.png
python tools/fit_constants.py      # regenerates eyetrue/constants.py from cie data
```

## light path → modules

| order | branch of the eye | module | model / source |
|---|---|---|---|
| 1 | optics: intraocular scatter | `optics/glare.py` | cie 146:2002 general glare equation (age, iris pigment) |
| – | optics: pupil | `optics/pupil.py` | watson & yellott 2012 unified pupil formula |
| – | optics: lens ageing | `optics/lens.py` | pokorny, smith & lutze 1987 (partial — see gaps) |
| 2 | retina: cones / rods | `retina/photoreceptors.py` | stockman-sharpe 2° fundamentals; cie 1951 V'(λ) (matrices fitted, not typed) |
| 3 | retina: local adaptation | `adaptation/local.py` | log-domain gaussian field [assumption: 2° radius] |
| 4 | retina: rod/cone mix, purkinje | `retina/mesopic.py` | cie 191:2010 MES2, solved by bisection (gao et al. 2017) |
| 5 | adaptation over time | `adaptation/dark.py` | two-component dark adaptation, solved from sourced timings |
| 6 | cortex: colour appearance | `color/appearance.py` | cam16, scene → display viewing conditions |
| 7 | retina→cortex: colour loss at night | `pipeline.py` | mesopic weight m drives desaturation |
| 8 | spatial: acuity | `spatial/acuity.py` | barten 1999 csf + shlaer 1937 rod ceiling |
| – | sky: visible stars | `sky/stars.py` | crumey limiting magnitude + equivalent background |

input to `render()` is **absolute scene XYZ in cd/m²** (output of camera calibration +
raw merge). the pipeline only removes, mixes, blurs or re-maps measured light — it never adds detail.

every value marked `[assumption]` in the code is a tunable to be settled by the
"real scene vs screen" validation study, not a fact.

## web app (v0.2)

`web/template.html` is the camera app: live camera or a chosen photo, rendered by the
same eye model as webgl2 shaders. `python tools/build_web.py` injects the constants
from this library and writes `web/dist/index.html` (one self-contained file).

- `tests/test_web.py` runs the page in headless chrome and checks the shader against
  `eyetrue.render` pixel for pixel (mean error < 1/255 at six light levels).
- gpu shortcuts (not exact): glow uses a mip pyramid (about 1.3x typical error vs the
  full convolution, 90% of the energy); local adaptation and detail loss use mip blurs.
- an ordinary camera frame has no real brightness, so the user sets the light level.
  the camera must be served over https (or localhost) for the browser to allow it.
