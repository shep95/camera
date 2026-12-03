"""aureon reconstruction stage (runs before the eye model): estimate the scene from many frames.

camera model (aureon §01):   Y_t = D B W_t X + N_t
implemented here, for one rgb camera:
  owl §03        photon accumulation: running mean of aligned frames, noise falls as 1/sqrt(n)
  falcon §04a    global optical flow (one least-squares solve of Ix u + Iy v + It = 0) to align frames
  dragonfly §05  event detection: a pixel whose change exceeds the noise is a real change, not grain
  verification §12  the event test is the residual test r = Y - A X_hat against the measured noise sigma
  adaptive observation §11  frames to gather n = (sigma / sigma_target)^2: more when grainy, none when clean
not possible with one rgb camera (need other sensors): mantis §07 spectral/polarisation,
pit viper §08 thermal, stereo depth §09, eagle §02 optical aperture. sub-pixel super-resolution is not done.

this numpy version is the reference for the shader in web/template.html (FS0).
"""
import numpy as np


def frames_needed(sigma, sigma_target=1.0, n_max=32):
    return int(np.clip(np.ceil((sigma / sigma_target) ** 2), 1, n_max))


def global_flow(prev, cur):
    """one-step lucas-kanade for a whole-frame translation (u right, v down), in pixels."""
    Ix = (np.gradient(prev, axis=1) + np.gradient(cur, axis=1)) / 2
    Iy = (np.gradient(prev, axis=0) + np.gradient(cur, axis=0)) / 2
    It = cur - prev
    A = np.array([[np.sum(Ix * Ix), np.sum(Ix * Iy)], [np.sum(Ix * Iy), np.sum(Iy * Iy)]])
    b = -np.array([np.sum(Ix * It), np.sum(Iy * It)])
    if np.linalg.det(A) < 1e-9:
        return 0.0, 0.0
    u, v = np.linalg.solve(A, b)
    return float(u), float(v)


def accumulate(frames, sigma, n_max, k_event=4.0):
    """running mean with event reset. frames: (t, h, w[, c]) in units where noise is `sigma`.
    returns (estimate, n_map)."""
    est = frames[0].astype(float).copy()
    n = np.ones(frames[0].shape[:2])
    for f in frames[1:]:
        r = f - est
        rmax = np.abs(r).reshape(r.shape[0], r.shape[1], -1).max(-1)
        event = rmax > k_event * sigma * np.sqrt(1 + 1 / n)
        n = np.where(event, 1.0, np.minimum(n + 1, n_max))
        est = est + r / (n[..., None] if r.ndim == 3 else n)
    return est, n
