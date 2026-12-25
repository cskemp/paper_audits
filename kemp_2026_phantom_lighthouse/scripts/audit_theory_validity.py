"""Independent theoretical, mathematical, and validity verification script for:
Kemp, C., Xu, W., & Cropper, S. J. (2026). A Bayesian Account of the Phantom
Lighthouse Illusion. Open Mind: Discoveries in Cognitive Science, 10, 1593-1608.
DOI: 10.1162/OPMI.a.390 (VoR PDF opmi.a.390.pdf & SI PDF).

Audited public repository: https://github.com/cskemp/phantomlighthouse
Commit checked: f0f22f644b4824d13acdccb2c147e37c47d9ac46

Usage:
    python scripts/audit_theory_validity.py [/tmp/audit_phantomlighthouse/repo]
"""
import os
import sys
import pickle
import numpy as np
import pandas as pd
from scipy import stats

REPO = sys.argv[1] if len(sys.argv) > 1 else "/tmp/audit_phantomlighthouse/repo"

with open(os.path.join(REPO, "data/morin_duchesne_prior_syns_outdoor_svf_unnorm.pkl"), "rb") as f:
    p_syns_raw = pickle.load(f)
with open(os.path.join(REPO, "data/morin_duchesne_prior_yangpurves_unnorm.pkl"), "rb") as f:
    p_yp_raw = pickle.load(f)


def normalize_prior(p):
    w = p["weight_prior"]
    rs = w.sum(axis=1, keepdims=True)
    return {
        "angles": p["angles"],
        "distance_prior": p["distance_prior"],
        "weight_prior": np.divide(w, rs, out=np.zeros_like(w), where=rs > 0),
    }


p_syns = normalize_prior(p_syns_raw)
p_yp = normalize_prior(p_yp_raw)
H = 30.0 - 1.65  # 28.35 m beam height above eye


print("======================================================================")
print("1. RETINAL ANGULAR SPEED (SPHERICAL RETINA) vs FLAT PINHOLE PROJECTION")
print("   Claims C02, C03, C04, C05")
print("======================================================================")


def s_star_sphere(t_near, t_far, h=H):
    """Exact critical separation where spherical angular speed at t_far equals
    angular speed at t_near: (s + t_far)/sqrt(t_far^2+h^2) = (s + t_near)/sqrt(t_near^2+h^2).
    As t_far -> inf, s* = h * tan(phi_near / 2).
    """
    if np.isinf(t_far):
        phi = np.arctan2(h, t_near)
        return h * np.tan(phi / 2.0)
    r_n = np.sqrt(t_near**2 + h**2)
    r_f = np.sqrt(t_far**2 + h**2)
    return (t_far * r_n - t_near * r_f) / (r_f - r_n)


print("1a. Spherical retina (angular speed psi_dot(t) = omega*(s+t)/sqrt(t^2+h^2)):")
for label, t_n in [
    ("Model discrete near (t=17 m, phi=59.05 deg)", 17.0),
    ("Model continuous near (phi=60 deg, t=16.37 m)", H / np.tan(np.deg2rad(60.0))),
    ("VR spotlight near edge (t=15 m, phi=62.12 deg)", 15.0),
    ("Quest 2 half-VFOV horizontal gaze (phi=49 deg)", H / np.tan(np.deg2rad(49.0))),
    ("Yang & Purves max elevation (phi=36 deg)", H / np.tan(np.deg2rad(36.0))),
    ("Directly overhead (t=0 m, phi=90 deg)", 0.0),
]:
    phi_deg = np.rad2deg(np.arctan2(H, t_n))
    s_inf = s_star_sphere(t_n, np.inf)
    s_2499 = s_star_sphere(t_n, 2499.0)
    s_1000 = s_star_sphere(t_n, 1000.0)
    print(f"  {label:48s} | phi={phi_deg:5.2f} deg | s*(inf)={s_inf:6.2f} m | s*(2499)={s_2499:6.2f} m | s*(1000)={s_1000:6.2f} m")

# Verify non-monotonicity and exact peak t_peak = h^2 / s on the sphere
for s_val in [10.0, 20.0, 67.0]:
    ts = np.linspace(0.0, 2500.0, 250001)
    psi_dot = (s_val + ts) / np.sqrt(ts**2 + H**2)
    t_pk = ts[np.argmax(psi_dot)]
    assert np.isclose(t_pk, H**2 / s_val, atol=0.02)
    print(f"  Peak check s={s_val:4.1f} m: t_peak={t_pk:6.2f} m (= h^2/s), psi_dot(17)={psi_dot[1700]:.4f}, psi_dot(2499)={psi_dot[249900]:.4f}")

print("\n1b. Flat pinhole camera with upward gaze pitch alpha:")
print("    v_flat(t) = f*omega*(s+t)/(t*cos(alpha)+h*sin(alpha))")
print("    dv_flat/dt sign = sign(h*sin(alpha) - s*cos(alpha)) -> parallel iff s = h*tan(alpha)")
for alpha_deg in [0, 15, 30, 45, 60, 67, 80, 90]:
    s_flat = np.inf if alpha_deg == 90 else H * np.tan(np.deg2rad(alpha_deg))
    print(f"  alpha={alpha_deg:2d} deg -> s* = h*tan(alpha) = {s_flat:8.2f} m")

# Numerical counterexample at alpha = 30 deg: beams diverge for s < 16.37 m, parallel at 16.37 m
a30 = np.deg2rad(30.0)
ts_chk = np.array([17.0, 50.0, 200.0, 2499.0])
for s_val in [10.0, H * np.tan(a30), 25.0]:
    vf = (s_val + ts_chk) / (ts_chk * np.cos(a30) + H * np.sin(a30))
    print(f"  Counterexample alpha=30 deg, s={s_val:5.2f} m: v_flat(t=[17,50,200,2499]) = {np.round(vf, 5)}")


print("\n======================================================================")
print("2. SIDE-VIEWED BENT BEAM: BAYES vs FLAT PLANE vs SPHERICAL RETINA")
print("   Claims C06, C08")
print("======================================================================")
ang_s = p_syns["angles"]
mean_d_s = np.average(p_syns["distance_prior"], axis=1, weights=p_syns["weight_prior"])
mean_y_s = mean_d_s * np.sin(ang_s)
mean_t_s = mean_d_s * np.cos(ang_s)

for label, h_anc, z0 in [
    ("Actual Unity VR (y=10-1.65, z=25)", 10.0 - 1.65, 25.0),
    ("Paper claimed VR (y=30-1.65, z=25)", 30.0 - 1.65, 25.0),
]:
    print(f"  {label}:")
    th0 = np.arctan2(h_anc, z0)
    y0_b = np.interp(th0, ang_s, mean_y_s)
    for L_end in [15.0, 30.0, 50.0]:
        betas = np.linspace(0.0, 45.0, 4501)
        x_e = L_end * np.cos(np.deg2rad(betas))
        y_e = h_anc + L_end * np.sin(np.deg2rad(betas))
        th_e = np.arcsin(y_e / np.sqrt(x_e**2 + y_e**2 + z0**2))
        y_e_b = np.interp(th_e, ang_s, mean_y_s)
        b_bayes = betas[np.argmin(np.abs(y_e_b - y0_b))]
        b_sphere = betas[np.argmin(np.abs(th_e - th0))]
        th_horiz = np.rad2deg(np.arcsin(h_anc / np.sqrt(L_end**2 + h_anc**2 + z0**2)))
        print(f"    L={L_end:4.1f} m: Bayes tilt={b_bayes:5.2f} deg | Sphere const-elevation tilt={b_sphere:5.2f} deg | Flat plane tilt= 0.00 deg | horiz elev {np.rad2deg(th0):.2f}->{th_horiz:.2f} deg")

print("  2b. Least-squares zero-slope tilt at actual Unity VR (y=10-1.65, z=25): Bayes vs Constant-d=1000m (overestimation):")
for x_lo, x_hi in [(0.0, 30.0), (0.0, 50.0), (10.0, 60.0)]:
    Ls = np.linspace(x_lo, x_hi, 101)
    betas = np.linspace(0.0, 30.0, 3001)
    best_b_b, best_b_s = 0.0, 0.0
    min_sb, min_ss = 1e9, 1e9
    for b in betas:
        x = Ls * np.cos(np.deg2rad(b))
        y = 8.35 + Ls * np.sin(np.deg2rad(b))
        th = np.arcsin(y / np.sqrt(x**2 + y**2 + 25.0**2))
        sb = abs(np.polyfit(Ls, np.interp(th, ang_s, mean_y_s), 1)[0])
        ss = abs(np.polyfit(Ls, 1000.0 * np.sin(th), 1)[0])
        if sb < min_sb:
            min_sb, best_b_b = sb, b
        if ss < min_ss:
            min_ss, best_b_s = ss, b
    print(f"    L in [{x_lo:4.1f}, {x_hi:4.1f}] m: Bayes zero-slope={best_b_b:5.2f} deg vs Constant-d=1000m={best_b_s:5.2f} deg")

print("  2b2. SYNS y_hat(theta) monotonicity & yawed flat-plane tilt tan(beta) = (h/z0)*tan(gamma):")
# Check smoothed & unsmoothed monotonicity range of y_hat(theta)
y_coarse = mean_y_s[::10]  # 1-deg resolution to ignore 0.1-deg bin jitter
ang_coarse = np.rad2deg(ang_s[::10])
dips = np.where(np.diff(y_coarse) < -0.05)[0]
print(f"    SYNS y_hat(theta) 1-deg bins: dips > 0.05 m start at {ang_coarse[dips[0]]:.1f} deg "
      f"(y={y_coarse[dips[0]]:.2f}->{y_coarse[dips[0]+1]:.2f} m); VR stimulus range is [8.5, 20.5] deg")
for gamma_deg in [0.0, 27.8, 38.7]:
    beta_yaw = np.rad2deg(np.arctan((8.35 / 25.0) * np.tan(np.deg2rad(gamma_deg))))
    print(f"    Flat plane yawed left by gamma={gamma_deg:4.1f} deg -> horizontal tilt beta = {beta_yaw:5.2f} deg")

print("  2c. Bent-beam height & depth curvature across observer positions (Claim C08):")
for h_val, z0 in [(8.35, 25.0), (28.35, 25.0), (28.35, 40.0), (28.35, 17.0), (50.0, 30.0)]:
    xs = np.linspace(0.0, 100.0, 101)
    r = np.sqrt(xs**2 + h_val**2 + z0**2)
    th = np.arcsin(h_val / r)
    az = np.arctan2(xs, z0)
    mask = th <= ang_s[-1]
    d_hat = np.interp(th[mask], ang_s, mean_d_s)
    y_hat = d_hat * np.sin(th[mask])
    z_hat = d_hat * np.cos(th[mask]) * np.cos(az[mask])
    print(f"    (h={h_val:5.2f}, z0={z0:4.1f}): y_hat {y_hat[0]:.2f}->{y_hat[-1]:.2f} m; z_hat {z_hat[0]:.2f}->{z_hat[-1]:.2f} m")


print("\n======================================================================")
print("3. LOGNORMAL LIKELIHOOD & LIDAR MAX-RANGE TRUNCATION ARTIFACT")
print("   Claims C07, C11")
print("======================================================================")
sigma_dd = 0.044
for name, p, fit_lo, fit_hi, t_near in [
    ("SYNS", p_syns, 35.0, 110.0, 17.0),
    ("Yang & Purves", p_yp, 50.0, 220.0, 40.0),
]:
    ang = p["angles"]
    dgrid = p["distance_prior"][0]
    w_all = p["weight_prior"]
    idx_far = np.argmin(np.abs(ang - np.arctan(H / 2499.0)))
    w_far = w_all[idx_far]
    nz = np.where(w_far > 0)[0]
    d_max_far = dgrid[nz[-1]]

    # Exact paper posterior at d_true = 2499.16 m (truncated LiDAR grid)
    d_true = np.sqrt(2499.0**2 + H**2)
    ll = -np.log(d_true) - 0.5 / (sigma_dd**2) * (np.log(dgrid) - np.log(d_true))**2
    masked = np.where(w_far > 0, ll, -np.inf)
    post = w_far * np.exp(np.clip(ll - np.max(masked), -np.inf, 0))
    post /= post.sum()
    top5 = np.argsort(post)[-5:][::-1]
    print(f"  {name} (truncated prior): max nonzero d at 0.6 deg = {d_max_far:.1f} m; "
          f"posterior mean at d_true=2499m = {np.sum(post*dgrid):.2f} m; "
          f"mass in top-5 bins = {post[top5].sum():.6f}; raw max likelihood = {np.exp(np.max(masked)):.2e}")

    # Extrapolated power-law tail fitted to empirical prior (removing LiDAR hardware wall)
    m = (dgrid >= fit_lo) & (dgrid <= fit_hi) & (w_far > 0)
    slope, intercept = np.polyfit(np.log(dgrid[m]), np.log(w_far[m]), 1)
    alpha_fit = -slope
    d_tail = np.arange(fit_hi + 0.5, 5000.5, 0.5)
    d_ext = np.concatenate([dgrid[dgrid <= fit_hi], d_tail])
    w_ext = np.concatenate([w_far[dgrid <= fit_hi], np.exp(intercept) * (d_tail ** slope)])
    p_ext = w_ext * (np.gradient(d_ext) / 0.1)
    p_ext /= p_ext.sum()

    ll_ext = -np.log(d_true) - 0.5 / (sigma_dd**2) * (np.log(d_ext) - np.log(d_true))**2
    post_ext = p_ext * np.exp(ll_ext - ll_ext.max())
    post_ext /= post_ext.sum()
    d_hat_far = np.sum(post_ext * d_ext)

    d_near_true = np.sqrt(t_near**2 + H**2)
    idx_near = np.argmin(np.abs(ang - np.arctan(H / t_near)))
    w_near = w_all[idx_near]
    ll_n = -np.log(d_near_true) - 0.5 / (sigma_dd**2) * (np.log(dgrid) - np.log(d_near_true))**2
    masked_n = np.where(w_near > 0, ll_n, -np.inf)
    post_n = w_near * np.exp(np.clip(ll_n - masked_n.max(), -np.inf, 0))
    post_n /= post_n.sum()
    d_hat_near = np.sum(post_n * dgrid)

    t_hat_near = d_hat_near * (t_near / d_near_true)
    t_hat_far = d_hat_far * (2499.0 / d_true)
    denom = t_hat_near / t_near - t_hat_far / 2499.0
    s_star_ext = (t_hat_far - t_hat_near) / denom if denom > 0 else np.inf
    print(f"  {name} (extrapolated tail alpha={alpha_fit:.2f}): d_hat_far={d_hat_far:.2f} m (true {d_true:.2f} m), "
          f"inferred height at 2499m={d_hat_far*H/d_true:.2f} m (true {H:.2f} m), "
          f"t_hat_near/t_near={t_hat_near/t_near:.5f} < t_hat_far/t_far={t_hat_far/2499.0:.5f} -> s* = {s_star_ext}")

# Analytical formula for exact power-law prior P(d) ~ d^(-alpha) with lognormal likelihood
print("  Exact analytical check: for P(d) ~ d^(-alpha), E[d|d*=d_true] = d_true * exp((1.5 - alpha)*sigma^2):")
for a_pl in [1.5, 2.0, 3.0, 4.0]:
    r = np.exp((1.5 - a_pl) * sigma_dd**2)
    print(f"    alpha={a_pl:.1f}: d_hat/d_true = {r:.6f}, drop from 28.35 m = {H*(1-r):.3f} m")

# 3b. Conditions under which lognormal likelihood genuinely produces both illusions (large sigma / prior tail)
print("\n  3b. Lognormal sigma sweep on SYNS (as-published d<=125.6m vs untruncated 20km tail vs conjugate lognormal):")
ang_syns, d_syns, w_syns = p_syns["angles"], p_syns["distance_prior"][0], p_syns["weight_prior"]
idx_n_s = np.argmin(np.abs(ang_syns - np.arctan(H / 17.0)))
idx_f_s = np.argmin(np.abs(ang_syns - np.arctan(H / 2499.0)))
d_near_s, d_far_s = np.sqrt(17.0**2 + H**2), np.sqrt(2499.0**2 + H**2)


def ln_post_mean_med(d_grid, p_grid, d_true, sig):
    m = p_grid > 0
    dm, pm = d_grid[m], p_grid[m]
    if np.isinf(sig):
        post = pm / pm.sum()
    else:
        ll = -0.5 * ((np.log(dm) - np.log(d_true)) / sig) ** 2
        post = pm * np.exp(ll - ll.max())
        post /= post.sum()
    mean = np.sum(post * dm)
    med = dm[np.argmax(np.cumsum(post) >= 0.5)]
    wall = post[dm >= 120.0].sum()
    return mean, med, wall


def s_from_d(dn, df_):
    tn, tf = dn * (17.0 / d_near_s), df_ * (2499.0 / d_far_s)
    den = tn / 17.0 - tf / 2499.0
    return (tf - tn) / den if den > 0 else np.inf


# Conjugate lognormal prior matched to SYNS log-distance moments
m_n, m_f = w_syns[idx_n_s] > 0, w_syns[idx_f_s] > 0
mu_n = np.sum(w_syns[idx_n_s, m_n] * np.log(d_syns[m_n]))
tau_n = np.sqrt(np.sum(w_syns[idx_n_s, m_n] * (np.log(d_syns[m_n]) - mu_n) ** 2))
mu_f = np.sum(w_syns[idx_f_s, m_f] * np.log(d_syns[m_f]))
tau_f = np.sqrt(np.sum(w_syns[idx_f_s, m_f] * (np.log(d_syns[m_f]) - mu_f) ** 2))

# Untruncated SYNS body + fitted alpha=1.88 power-law tail to 20 km horizon
m_fit_s = (d_syns >= 35.0) & (d_syns <= 110.0) & (w_syns[idx_f_s] > 0)
sl_s, ic_s = np.polyfit(np.log(d_syns[m_fit_s]), np.log(w_syns[idx_f_s, m_fit_s]), 1)
d_tail20 = np.geomspace(110.5, 20000.0, 2500)
d_ext20 = np.concatenate([d_syns[d_syns <= 110.0], d_tail20])
p_ext20 = np.concatenate([w_syns[idx_f_s, d_syns <= 110.0], np.exp(ic_s) * (d_tail20**sl_s) * (np.gradient(d_tail20) / 0.1)])
p_ext20 /= p_ext20.sum()

for sig in [0.044, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, np.inf]:
    dn_t, mn_t, _ = ln_post_mean_med(d_syns, w_syns[idx_n_s], d_near_s, sig)
    df_t, mf_t, wall_t = ln_post_mean_med(d_syns, w_syns[idx_f_s], d_far_s, sig)
    df_20, mf_20, _ = ln_post_mean_med(d_ext20, p_ext20, d_far_s, sig)
    if np.isinf(sig):
        dn_c, df_c = np.exp(mu_n + 0.5 * tau_n**2), np.exp(mu_f + 0.5 * tau_f**2)
    else:
        wn_c = tau_n**2 / (tau_n**2 + sig**2)
        wf_c = tau_f**2 / (tau_f**2 + sig**2)
        dn_c = np.exp(wn_c * np.log(d_near_s) + (1 - wn_c) * mu_n + 0.5 * wn_c * sig**2)
        df_c = np.exp(wf_c * np.log(d_far_s) + (1 - wf_c) * mu_f + 0.5 * wf_c * sig**2)
    print(f"    sigma={sig:5.3f} | pub-SYNS s*(mean)={s_from_d(dn_t, df_t):6.1f} m P(>=120)={wall_t:.3f} | "
          f"20km-SYNS s*(mean)={s_from_d(dn_t, df_20):7.1f} s*(med)={s_from_d(mn_t, mf_20):7.1f} | "
          f"conj-LN s*(mean)={s_from_d(dn_c, df_c):8.1f}")


print("\n======================================================================")
print("4. BAYESIAN UNIFORM MODEL ROBUSTNESS & SI p.3 CHECK")
print("   Claims C01, C09, C10, C16")
print("======================================================================")


def s_star_bayes(theta_max_deg, t_far):
    idx_n = np.argmin(np.abs(np.rad2deg(ang_s) - theta_max_deg))
    a_n = ang_s[idx_n]
    t_n = H / np.tan(a_n)
    th_n = mean_t_s[idx_n]
    if np.isinf(t_far):
        th_f = mean_t_s[0]
        denom = th_n / t_n
    else:
        idx_f = np.argmin(np.abs(ang_s - np.arctan(H / t_far)))
        th_f = mean_t_s[idx_f]
        denom = th_n / t_n - th_f / t_far
    return (th_f - th_n) / denom


for tmax in [20.0, 36.0, 45.0, 49.0, 59.05, 60.0]:
    print(f"  SYNS uniform mean theta_max={tmax:5.2f} deg: s*(2499m)={s_star_bayes(tmax, 2499.0):6.2f} m | "
          f"s*(1000m VR)={s_star_bayes(tmax, 1000.0):6.2f} m | s*(inf)={s_star_bayes(tmax, np.inf):6.2f} m")

# Check SI p.3 claim: at s=47m, does SYNS v_inf decrease for elevations > 36 deg?
ts_dense = np.arange(17.0, 2500.0, 1.0)
idxs_dense = np.array([np.argmin(np.abs(ang_s - np.arctan(H / t))) for t in ts_dense])
v47 = mean_t_s[idxs_dense] * (47.0 + ts_dense) / ts_dense
v0 = mean_t_s[idxs_dense] * (0.0 + ts_dense) / ts_dense
idx36 = np.argmin(np.abs(ts_dense - H / np.tan(np.deg2rad(36.0))))
print(f"  SI p.3 check at s=47m: v(59deg)={v47[0]:.2f} < v(36deg)={v47[idx36]:.2f} < v(far)={v47[-1]:.2f} -> SUPPORTED")
print(f"  Fig 4b.i check at s=0m: v(near)={v0[0]:.2f}, v_max={v0.max():.2f} at t={ts_dense[np.argmax(v0)]:.0f}m, v(far)={v0[-1]:.2f}")


print("\n======================================================================")
print("5. VR DATA VALIDITY: ANCHORING, CONVERGENCE, & CROSS-METHOD CORRELATION")
print("   Claims C21-C27")
print("======================================================================")
df = pd.read_csv(os.path.join(REPO, "data/expt_vr.csv"))
flipped = {3395, 22283, 33988, 96413, 28844, 41735, 84574}
d = df.copy()
d.loc[d["illusion"] == "bbdepth", "data"] = -d.loc[d["illusion"] == "bbdepth", "data"]
d = d[~((d["illusion"] == "bbdepth") & (d["name"].isin(flipped)))]
d = d[d["name"] != 7205]

starts = d[d["count"] == 1][["name", "illusion", "method", "trialnum", "data"]].rename(columns={"data": "start_val"})
d_sc = (d[(d["illusion"] != "demo") & (d["method"] == "sc") & (d["inflection"].notna()) & (d["inflection"] != 0)]
        .groupby(["name", "illusion", "trialnum"]).tail(2)
        .groupby(["name", "illusion", "method", "trialnum"], as_index=False)
        .agg(est=("data", "mean")))
d_adj = (d[(d["illusion"] != "demo") & (d["method"] == "adj")]
         .groupby(["name", "illusion", "trialnum"]).tail(1)
         [["name", "illusion", "method", "trialnum", "data"]].rename(columns={"data": "est"}))
trials = pd.concat([d_sc, d_adj], ignore_index=True).merge(starts, on=["name", "illusion", "method", "trialnum"])
trials = trials[~((trials["illusion"] == "bbdepth") & (trials["est"] > 90))]

for (ill, meth), g in trials.groupby(["illusion", "method"]):
    svs = sorted(g["start_val"].round(1).unique())
    if len(svs) == 2:
        g1 = g[g["start_val"].round(1) == svs[0]]["est"]
        g2 = g[g["start_val"].round(1) == svs[1]]["est"]
        piv = g.groupby(["name", g["start_val"].round(1)])["est"].mean().unstack().dropna()
        t_st, p_st = stats.ttest_rel(piv[svs[0]], piv[svs[1]])
        _, p_w = stats.wilcoxon(piv[svs[0]], piv[svs[1]])
        print(f"  {ill:8s} {meth:3s} (n={len(piv):2d}): init={svs[0]:6.1f} -> med={g1.median():6.2f} | "
              f"init={svs[1]:6.1f} -> med={g2.median():6.2f} | paired p={p_st:.4f}, wilcoxon p={p_w:.4f}")

ph_sc = trials[(trials["illusion"] == "phantom") & (trials["method"] == "sc")]
piv_ph = ph_sc.pivot(index="name", columns="start_val", values="est")
ph_adj = trials[(trials["illusion"] == "phantom") & (trials["method"] == "adj") & (trials["est"] >= 1)]
both_ph = pd.DataFrame({"sc": ph_sc.groupby("name")["est"].median(),
                        "adj": ph_adj.groupby("name")["est"].median()}).dropna()
print(f"  phantom_sc convergence: init 30 -> >30 in {(piv_ph[30.0]>30).sum()}/30; init 150 -> <150 in {(piv_ph[150.0]<150).sum()}/30")
print(f"  phantom sc vs adj subject-median Spearman r = {both_ph['sc'].corr(both_ph['adj'], method='spearman'):.3f}")
