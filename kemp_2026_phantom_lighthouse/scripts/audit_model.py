"""Post-publication audit verification script for the Bayesian model in
Kemp, Xu, & Cropper (2026), Open Mind (10.1162/OPMI.a.390).
"""
import pickle
import numpy as np
import pandas as pd

REPO = "/tmp/audit_phantomlighthouse/repo"

with open(f"{REPO}/data/morin_duchesne_prior_syns_outdoor_svf_unnorm.pkl", "rb") as f:
    prior_syns_unnorm = pickle.load(f)
with open(f"{REPO}/data/morin_duchesne_prior_yangpurves_unnorm.pkl", "rb") as f:
    prior_yp_unnorm = pickle.load(f)

print("=== 1. PRIOR GRID INSPECTION ===")
for name, p in [("SYNS", prior_syns_unnorm), ("YP", prior_yp_unnorm)]:
    ang = np.degrees(p["angles"])
    dgrid = p["distance_prior"]
    w = p["weight_prior"]
    d_diffs = np.diff(dgrid[0])
    a_diffs = np.diff(ang)
    print(f"{name}: shape={w.shape}, angles=[{ang[0]:.4f}, {ang[-1]:.4f}] deg, "
          f"d_angle min/max=[{a_diffs.min():.5f}, {a_diffs.max():.5f}] deg")
    print(f"  dist=[{dgrid[0,0]:.4f}, {dgrid[0,-1]:.4f}] m, "
          f"d_dist min/max=[{d_diffs.min():.5f}, {d_diffs.max():.5f}] m, "
          f"all rows same dist grid? {np.allclose(dgrid, dgrid[0:1])}")
    print(f"  any zero-sum rows? {np.sum(w.sum(axis=1) == 0)}, any NaN/inf? {np.any(~np.isfinite(w))}")

def normalize_prior(prior):
    w = prior["weight_prior"]
    rs = w.sum(axis=1, keepdims=True)
    return {
        "angles": prior["angles"],
        "distance_prior": prior["distance_prior"],
        "weight_prior": np.divide(w, rs, out=np.zeros_like(w), where=rs > 0),
    }

def smooth_prior(prior, kernel=(1, 4, 6, 4, 1)):
    weights = np.asarray(prior["weight_prior"], dtype=float)
    weights = np.where(np.isfinite(weights), weights, 0.0)
    k = np.asarray(kernel, dtype=float)
    k = k / k.sum()
    def smooth_axis(vals, kv, axis):
        pad = kv.size // 2
        pw = [(0, 0)] * vals.ndim
        pw[axis] = (pad, pad)
        padded = np.pad(vals, pw, mode="edge")
        moved = np.moveaxis(padded, axis, 0)
        out = np.empty((vals.shape[axis],) + moved.shape[1:], dtype=float)
        for idx in range(vals.shape[axis]):
            out[idx] = np.tensordot(kv, moved[idx:idx + kv.size], axes=(0, 0))
        return np.moveaxis(out, 0, axis)
    sw = smooth_axis(weights, k, axis=0)
    sw = smooth_axis(sw, k, axis=1)
    orig_rs = weights.sum(axis=1, keepdims=True)
    new_rs = sw.sum(axis=1, keepdims=True)
    sw = np.divide(sw * orig_rs, new_rs, out=np.zeros_like(sw), where=new_rs > 0)
    return {
        "angles": np.array(prior["angles"], copy=True),
        "distance_prior": np.array(prior["distance_prior"], copy=True),
        "weight_prior": sw,
    }

prior_syns = normalize_prior(prior_syns_unnorm)
prior_yp = normalize_prior(prior_yp_unnorm)
prior_syns_smooth = smooth_prior(prior_syns)
prior_yp_smooth = smooth_prior(prior_yp)

print("\n=== 2. FIGURE 2c & S1c HEIGHT CHECK ===")
for name, p in [("SYNS", prior_syns), ("YP", prior_yp)]:
    mean_d = np.average(p["distance_prior"], axis=1, weights=p["weight_prior"])
    heights = mean_d * np.sin(p["angles"])
    depths = mean_d * np.cos(p["angles"])
    imax = np.argmax(heights)
    print(f"{name}: max height above eye = {heights[imax]:.3f} m at angle={np.degrees(p['angles'][imax]):.2f} deg, "
          f"depth={depths[imax]:.3f} m; at angle[0]={np.degrees(p['angles'][0]):.3f} deg -> "
          f"mean_d={mean_d[0]:.3f} m, depth={depths[0]:.3f} m, height={heights[0]:.3f} m")
    print(f"  In Fig 2c/S1c, yticks=[8, 13] are labeled ['10', '15'] -> shifts displayed heights by +2.0 m "
          f"(peak {heights[imax]:.2f} m appears at {heights[imax]+2:.2f} m on axis!).")

print("\n=== 3. LOGNORMAL SD CHECK (p. 1597) ===")
sigma_dd = 0.044
for d_val in [10, 100]:
    sd_ln = d_val * np.sqrt((np.exp(sigma_dd**2) - 1) * np.exp(sigma_dd**2))
    print(f"  d={d_val}: exact LogNormal SD = {sd_ln:.4f} m (paper says ~{0.4 if d_val==10 else 4.4} m)")

print("\n=== 4. POSTERIOR, ESTIMATORS, & CROSSOVER CHECK ===")
def estimator_mean(angle_distance, probs, h=None):
    return np.ma.average(angle_distance, axis=1, weights=probs)

def estimator_mlm(angle_distance, probs, h=0.2, normalize_weights=True):
    out = []
    for i in range(probs.shape[0]):
        d = angle_distance[i, :]
        p = probs[i, :]
        # Vectorized Gaussian kernel matrix (cand x d)
        w = np.exp(-0.5 * ((d[None, :] - d[:, None]) / h) ** 2)
        if normalize_weights:
            w = w / w.sum(axis=1, keepdims=True)
        local_mass = w @ p
        out.append(d[np.argmax(local_mass)])
    return np.array(out)

def posterior(distance_true, angle_distance, angle_distance_prior, sigma, likelihood="uniform"):
    n = angle_distance_prior.shape[1]
    if likelihood == "uniform":
        ll = np.zeros_like(angle_distance)
    elif likelihood == "lognormal":
        ldt = np.tile(np.log(distance_true), (n, 1)).T
        lad = np.log(angle_distance)
        ll = -ldt - 0.5 / (sigma**2) * (lad - ldt) ** 2
    else:
        raise ValueError(likelihood)
    masked = np.where(angle_distance_prior > 0, ll, -np.inf)
    offsets = np.max(masked, axis=1)
    ll = np.clip(ll - offsets[:, None], -np.inf, 0)
    post = angle_distance_prior * np.exp(ll)
    post = post / post.sum(axis=1, keepdims=True)
    return post

def compute_velocities_notebook(s, beam_height, prior, sigma, likelihood, estimator,
                                max_depth=2500, version="dense", theta_deg=0.01, **est_kw):
    angles = prior["angles"]
    if version == "dense":
        depths = np.arange(1, max_depth, 1, dtype=float)
        ang = np.arctan(beam_height / depths)
        mask = ang < np.max(angles)
        depths = depths[mask]
        ang = ang[mask]
    elif version == "default":
        ang = angles[::-1]
        depths = beam_height / np.tan(ang)
    else:
        raise ValueError(version)

    theta = np.deg2rad(theta_deg)
    full_rot = 40.0
    time_per_deg = full_rot / 360.0

    # Notebook's prior_frame calculation
    w_rot = np.sqrt(s**2 + (s + depths)**2 - 2 * s * (s + depths) * np.cos(theta))
    dist_rot = np.sqrt(w_rot**2 + beam_height**2)
    ang_rot = np.arctan(beam_height / w_rot)
    idx_rot = np.array([np.argmin(np.abs(angles - a)) for a in ang_rot])
    post_rot = posterior(dist_rot, prior["distance_prior"][idx_rot, :],
                         prior["weight_prior"][idx_rot, :], sigma, likelihood)
    d_inf_rot = estimator(prior["distance_prior"][idx_rot, :], post_rot, **est_kw)
    depth_inf_rot = d_inf_rot * np.cos(ang_rot)

    cos_alpha = (depths**2 + w_rot**2 - 2 * (s + depths)**2 * (1 - np.cos(theta))) / (2 * depths * w_rot)
    alphas = np.arccos(cos_alpha)
    trav_inf = np.sqrt(2 * depth_inf_rot**2 * (1 - np.cos(2 * alphas)))
    v_inf_nb = trav_inf / (time_per_deg * np.rad2deg(2 * theta))
    trav_true = np.sqrt(2 * w_rot**2 * (1 - np.cos(2 * alphas)))
    v_true_nb = trav_true / (time_per_deg * np.rad2deg(2 * theta))

    # Exact infinitesimal limit (theta -> 0): v_inf = Omega * depth_inf * (s + t) / t
    omega = 2 * np.pi / full_rot
    idx0 = np.array([np.argmin(np.abs(angles - a)) for a in ang])
    dist0 = np.sqrt(depths**2 + beam_height**2)
    post0 = posterior(dist0, prior["distance_prior"][idx0, :],
                      prior["weight_prior"][idx0, :], sigma, likelihood)
    d_inf0 = estimator(prior["distance_prior"][idx0, :], post0, **est_kw)
    depth_inf0 = d_inf0 * np.cos(ang)
    v_inf_exact = omega * depth_inf0 * (s + depths) / depths
    v_true_exact = omega * (s + depths)

    return {
        "depths": depths,
        "angles_deg": np.degrees(ang),
        "cos_alpha_max": np.nanmax(cos_alpha),
        "nan_alphas": int(np.sum(np.isnan(alphas))),
        "v_inf_nb": v_inf_nb,
        "v_inf_exact": v_inf_exact,
        "v_true_nb": v_true_nb,
        "v_true_exact": v_true_exact,
        "depth_inf0": depth_inf0,
    }

def find_crossover_exact(beam_height, prior, sigma, likelihood, estimator,
                         max_depth=2500, version="dense", **est_kw):
    angles = prior["angles"]
    if version == "dense":
        depths = np.arange(1, max_depth, 1, dtype=float)
        ang = np.arctan(beam_height / depths)
        mask = ang < np.max(angles)
        depths = depths[mask]
        ang = ang[mask]
    elif version == "default":
        ang = angles[::-1]
        depths = beam_height / np.tan(ang)
    elif version == "continuous_inf":
        # exact endpoints: theta_max = max(angles) and theta_min = min(angles)
        ang = np.array([np.max(angles), np.min(angles)])
        depths = np.array([beam_height / np.tan(ang[0]), np.inf])

    # Evaluate only the two endpoints (idx 0 and idx -1)
    t_near, t_far = depths[0], depths[-1]
    a_near, a_far = ang[0], ang[-1]
    idx = [np.argmin(np.abs(angles - a_near)), np.argmin(np.abs(angles - a_far))]
    dist = np.array([np.sqrt(t_near**2 + beam_height**2),
                     np.sqrt(t_far**2 + beam_height**2) if np.isfinite(t_far) else np.inf])
    post = posterior(dist, prior["distance_prior"][idx, :],
                     prior["weight_prior"][idx, :], sigma, likelihood)
    d_inf = estimator(prior["distance_prior"][idx, :], post, **est_kw)
    t_hat_near = d_inf[0] * np.cos(a_near)
    t_hat_far = d_inf[1] * np.cos(a_far)
    denom = t_hat_near / t_near - (t_hat_far / t_far if np.isfinite(t_far) else 0.0)
    s_star = (t_hat_far - t_hat_near) / denom
    return s_star, t_near, t_far, t_hat_near, t_hat_far

# Compare notebook theta=0.01 vs exact analytical limit for s=0, 67, 300
for s_test in [0, 67, 300]:
    res = compute_velocities_notebook(s_test, 30 - 1.65, prior_syns, 20, "uniform", estimator_mean, version="dense")
    rel_err = np.nanmax(np.abs(res["v_inf_nb"] - res["v_inf_exact"]) / res["v_inf_exact"])
    print(f"s={s_test:3d} (dense): nan_alphas={res['nan_alphas']}, max rel_err(nb vs exact)={rel_err:.2e}, "
          f"near t={res['depths'][0]:.2f}m (ang={res['angles_deg'][0]:.2f}deg), "
          f"v_true_near={res['v_true_exact'][0]:.2f} m/s, "
          f"v_inf(near, far)=({res['v_inf_nb'][0]:.4f}, {res['v_inf_nb'][-1]:.4f})")

# Also check s=300 with version='default' (used for Figure 4b!)
res300_def = compute_velocities_notebook(300, 30 - 1.65, prior_syns, 20, "uniform", estimator_mean, version="default")
print(f"s=300 (default, used in Fig 4b): nan_alphas={res300_def['nan_alphas']}, "
      f"near t={res300_def['depths'][0]:.2f}m, v_true_near={res300_def['v_true_exact'][0]:.2f} m/s "
      f"(Fig 4b caption says 'around 50 m/s')")

print("\n=== 5. CRITICAL SEPARATION TABLE (EXACT ANALYTICAL vs PAPER) ===")
bh = 30 - 1.65
cases = [
    ("SYNS unsmoothed, uniform, mean (30m, max=2500)", bh, prior_syns, 20, "uniform", estimator_mean, 2500, "dense", {}, 67),
    ("SYNS unsmoothed, uniform, mean (30m, max=10000)", bh, prior_syns, 20, "uniform", estimator_mean, 10000, "dense", {}, 65),
    ("SYNS unsmoothed, uniform, mean (30m, max=inf, default)", bh, prior_syns, 20, "uniform", estimator_mean, None, "continuous_inf", {}, None),
    ("SYNS unsmoothed, uniform, mean (30m, default grid)", bh, prior_syns, 20, "uniform", estimator_mean, None, "default", {}, None),
    ("SYNS unsmoothed, uniform, mean (34m, max=2500)", 34 - 1.65, prior_syns, 20, "uniform", estimator_mean, 2500, "dense", {}, 78),
    ("SYNS unsmoothed, uniform, mean (38m, max=2500)", 38 - 1.65, prior_syns, 20, "uniform", estimator_mean, 2500, "dense", {}, 89),
    ("SYNS unsmoothed, lognormal, mean", bh, prior_syns, sigma_dd, "lognormal", estimator_mean, 2500, "dense", {}, 120),
    ("SYNS unsmoothed, uniform, MLM (norm)", bh, prior_syns, 20, "uniform", estimator_mlm, 2500, "dense", {"normalize_weights": True}, 55),
    ("SYNS unsmoothed, uniform, MLM (unnorm = Eq S1)", bh, prior_syns, 20, "uniform", estimator_mlm, 2500, "dense", {"normalize_weights": False}, None),
    ("SYNS smooth, uniform, mean", bh, prior_syns_smooth, 20, "uniform", estimator_mean, 2500, "dense", {}, 68),
    ("SYNS smooth, uniform, MLM (norm)", bh, prior_syns_smooth, 20, "uniform", estimator_mlm, 2500, "dense", {"normalize_weights": True}, 54),
    ("SYNS smooth, uniform, MLM (unnorm = Eq S1)", bh, prior_syns_smooth, 20, "uniform", estimator_mlm, 2500, "dense", {"normalize_weights": False}, None),
    ("SYNS smooth, lognormal, MLM (norm)", bh, prior_syns_smooth, sigma_dd, "lognormal", estimator_mlm, 2500, "dense", {"normalize_weights": True}, 116),
    ("SYNS smooth, lognormal, MLM (unnorm = Eq S1)", bh, prior_syns_smooth, sigma_dd, "lognormal", estimator_mlm, 2500, "dense", {"normalize_weights": False}, None),
    ("YP smooth, uniform, mean", bh, prior_yp_smooth, 20, "uniform", estimator_mean, 2500, "dense", {}, 47),
    ("YP smooth, lognormal, mean", bh, prior_yp_smooth, sigma_dd, "lognormal", estimator_mean, 2500, "dense", {}, 241),
    ("YP smooth, uniform, MLM (norm)", bh, prior_yp_smooth, 20, "uniform", estimator_mlm, 2500, "dense", {"normalize_weights": True}, 1),
    ("YP smooth, uniform, MLM (unnorm = Eq S1)", bh, prior_yp_smooth, 20, "uniform", estimator_mlm, 2500, "dense", {"normalize_weights": False}, None),
    ("YP smooth, lognormal, MLM (norm)", bh, prior_yp_smooth, sigma_dd, "lognormal", estimator_mlm, 2500, "dense", {"normalize_weights": True}, 243),
    ("YP smooth, lognormal, MLM (unnorm = Eq S1)", bh, prior_yp_smooth, sigma_dd, "lognormal", estimator_mlm, 2500, "dense", {"normalize_weights": False}, None),
]

for label, h_b, pr, sig, lik, est, md, ver, kw, paper_val in cases:
    s_star, tn, tf, thn, thf = find_crossover_exact(h_b, pr, sig, lik, est, max_depth=md or 2500, version=ver, **kw)
    ceil_s = int(np.ceil(s_star)) if np.isfinite(s_star) else None
    print(f"  {label:52s} | s*={s_star:7.2f} (ceil={str(ceil_s):>4s}) | paper={str(paper_val):>4s} | "
          f"t_near={tn:.2f}, t_hat=({thn:.2f}, {thf:.2f})")
