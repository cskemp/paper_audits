"""Post-publication audit verification script for the VR experiment data
in Kemp, Xu, & Cropper (2026), Open Mind (10.1162/OPMI.a.390).
"""
import numpy as np
import pandas as pd
from scipy import stats

REPO = "/tmp/audit_phantomlighthouse/repo"
df = pd.read_csv(f"{REPO}/data/expt_vr.csv")

print("=== 1. RAW DATA & PARTICIPANTS ===")
print("Rows:", len(df), "Unique participants:", df["name"].nunique())
print("Columns:", list(df.columns))
print("Illusions:", df["illusion"].value_counts().to_dict())
print("Methods:", df["method"].value_counts().to_dict())

flipped_bbdepth = {3395, 22283, 33988, 96413, 28844, 41735, 84574}

# Check RT exclusion
d_time = df.groupby("name")["minutes"].max().reset_index(name="total_time")
rt_mean_exact = d_time["total_time"].mean()
rt_sd_exact = d_time["total_time"].std(ddof=1)
rt_mean_rnd = round(rt_mean_exact, 2)
rt_sd_rnd = round(rt_sd_exact, 2)
excl_exact = d_time[(d_time["total_time"] > rt_mean_exact + 3 * rt_sd_exact) |
                    (d_time["total_time"] < rt_mean_exact - 3 * rt_sd_exact)]
excl_rnd = d_time[(d_time["total_time"] > rt_mean_rnd + 3 * rt_sd_rnd) |
                  (d_time["total_time"] < rt_mean_rnd - 3 * rt_sd_rnd)]
print(f"RT exact: mean={rt_mean_exact:.4f}, sd={rt_sd_exact:.4f}, upper={rt_mean_exact+3*rt_sd_exact:.4f}")
print(f"RT excluded (exact): {excl_exact.to_dict('records')}")
print(f"RT excluded (rounded): {excl_rnd.to_dict('records')}")
print("Top 5 total_time:", d_time.sort_values("total_time", ascending=False).head(5).to_dict("records"))

rt_excl_names = set(excl_rnd["name"])
print("Overlap between RT excluded and flipped_bbdepth:", rt_excl_names & flipped_bbdepth)

# Invert bbdepth sign and apply Rmd exclusions
d = df.copy()
d.loc[d["illusion"] == "bbdepth", "data"] = -d.loc[d["illusion"] == "bbdepth", "data"]
d = d[~((d["illusion"] == "bbdepth") & (d["name"].isin(flipped_bbdepth)))]
d = d[~d["name"].isin(rt_excl_names)]
d["illusion"] = d["illusion"].replace({"bbhoriz": "height", "bbdepth": "depth"})

print("\n=== 2. TRIAL-LEVEL EXTRACTION & UNDISCLOSED EXCLUSION CHECK ===")
# Staircase: last 2 inflections (inflection != 0 and not NaN)
d_sc_raw = d[(d["illusion"] != "demo") & (d["method"] == "sc") & (d["inflection"].notna()) & (d["inflection"] != 0)]
# Check how many inflections each staircase has
inf_counts = d_sc_raw.groupby(["name", "illusion", "trialnum"]).size()
print("Staircase inflection counts distribution:", inf_counts.value_counts().to_dict())
d_sc = (d_sc_raw.groupby(["name", "illusion", "trialnum"], as_index=False)
        .apply(lambda g: g.tail(2), include_groups=False)
        .reset_index(drop=True))
# Wait: groupby+tail cleanly:
d_sc = (d_sc_raw.groupby(["name", "illusion", "trialnum"]).tail(2)
        .groupby(["name", "illusion", "method", "id", "benchmark", "trialnum"], as_index=False)
        .agg(data=("data", "mean"), minutes=("minutes", "max"), count=("count", "max")))

d_adj = (d[(d["illusion"] != "demo") & (d["method"] == "adj")]
         .groupby(["name", "illusion", "trialnum"]).tail(1)
         [["name", "illusion", "method", "id", "benchmark", "trialnum", "data", "minutes", "count"]])

d_all_trials = pd.concat([d_sc, d_adj], ignore_index=True)

# Check depth > 90 rows!
depth_gt90 = d_all_trials[(d_all_trials["illusion"] == "depth") & (d_all_trials["data"] > 90)]
print("UNDISCLOSED EXCLUSION (depth > 90):", len(depth_gt90), "row(s):")
print(depth_gt90[["name", "id", "trialnum", "data", "count"]].to_string(index=False))

# Check also if any depth < -90 or other extreme values exist
depth_lt_neg90 = d_all_trials[(d_all_trials["illusion"] == "depth") & (d_all_trials["data"] < -90)]
print("depth < -90 rows:", len(depth_lt_neg90))
print("Extreme depth values (top 5 & bottom 5):",
      sorted(d_all_trials[d_all_trials["illusion"] == "depth"]["data"].tolist())[:5],
      sorted(d_all_trials[d_all_trials["illusion"] == "depth"]["data"].tolist())[-5:])

d_trials = d_all_trials[~((d_all_trials["illusion"] == "depth") & (d_all_trials["data"] > 90))].copy()

print("\n=== 3. SAMPLE SIZES & MEDIANS vs PAPER ===")
for cid, g in d_trials.groupby("id"):
    print(f"  {cid:12s}: n_obs={len(g):3d}, n_subj={g['name'].nunique():2d}, "
          f"median={g['data'].median():.4f}, mean={g['data'].mean():.4f}")

# Also check depth_sc median WITHOUT dropping the >90 row
g_d_all = d_all_trials[d_all_trials["id"] == "bbdepth_sc"]
print(f"  bbdepth_sc (NO >90 drop): n_obs={len(g_d_all)}, median={g_d_all['data'].median():.4f}, mean={g_d_all['data'].mean():.4f}")

print("\n=== 4. PHANTOM < 1 m CHECK ===")
ph_adj = d_trials[d_trials["id"] == "phantom_adj"]
ph_sc = d_trials[d_trials["id"] == "phantom_sc"]
lt1_adj = ph_adj[ph_adj["data"] < 1]
eq1_adj = ph_adj[ph_adj["data"] == 1]
lt1_sc = ph_sc[ph_sc["data"] < 1]
print(f"phantom_adj < 1: {len(lt1_adj)} obs from {lt1_adj['name'].nunique()} participants; == 1: {len(eq1_adj)} obs")
print(f"phantom_sc  < 1: {len(lt1_sc)} obs")
print("phantom_adj < 1 values:", lt1_adj[["name", "trialnum", "data"]].to_dict("records"))

print("\n=== 5. DEMO CONDITION CHECK (LEFT vs RIGHT SPHERE) ===")
demo = df[df["illusion"] == "demo"]
print("Demo initial values (count==1):", demo[demo["count"] == 1]["data"].value_counts().head(10).to_dict())
print("Demo trialnum counts per subj/method:",
      demo.groupby(["name", "method"])["trialnum"].nunique().value_counts().to_dict())

print("\n=== 6. FREQUENTIST HEIGHT STAIRCASE (OLS) CHECK ===")
h_sc = d_trials[d_trials["id"] == "bbhoriz_sc"]["data"].values
t_stat, p_val = stats.ttest_1samp(h_sc, 0.0)
ci = stats.t.interval(0.95, df=len(h_sc)-1, loc=h_sc.mean(), scale=stats.sem(h_sc))
print(f"bbhoriz_sc OLS: n={len(h_sc)}, mean={h_sc.mean():.4f}, SE={stats.sem(h_sc):.4f}, "
      f"t={t_stat:.4f}, F={t_stat**2:.4f}, p={p_val:.6f}, 95% CI=[{ci[0]:.4f}, {ci[1]:.4f}]")

# Check per-participant mean paired t-test for bbhoriz_sc (properly accounting for clustering!)
h_sc_subj = d_trials[d_trials["id"] == "bbhoriz_sc"].groupby("name")["data"].mean().values
t_s, p_s = stats.ttest_1samp(h_sc_subj, 0.0)
print(f"bbhoriz_sc subject-means: n={len(h_sc_subj)}, mean={h_sc_subj.mean():.4f}, "
      f"SE={stats.sem(h_sc_subj):.4f}, t={t_s:.4f}, p={p_s:.6f}")

print("\n=== 7. CHECK INITIALIZATION VALUES IN RAW DATA vs PAPER METHODS ===")
for ill in ["phantom", "bbhoriz", "bbdepth"]:
    for m in ["sc", "adj"]:
        sub = df[(df["illusion"] == ill) & (df["method"] == m) & (df["count"] == 1)]
        print(f"  {ill}_{m} init values:", sub["data"].round(2).value_counts().to_dict())
        # Check step sizes from count 1 -> count 2
        s1 = df[(df["illusion"] == ill) & (df["method"] == m) & (df["count"] == 1)].set_index(["name", "trialnum"])["data"]
        s2 = df[(df["illusion"] == ill) & (df["method"] == m) & (df["count"] == 2)].set_index(["name", "trialnum"])["data"]
        diff = (s2 - s1).dropna().abs().round(2)
        print(f"  {ill}_{m} |step 1->2|:", diff.value_counts().head(6).to_dict())
