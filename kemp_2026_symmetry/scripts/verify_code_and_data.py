#!/usr/bin/env python3
"""
Comprehensive code, data, and numeric verification script for
Kemp (2026), "Symmetry in category systems across languages",
Nature Communications 17, 358 (DOI: 10.1038/s41467-025-67463-4).

Repo audited: https://github.com/cskemp/parity (HEAD 701b6817a4698c047ff0e39bc02a1ba3c2bf4c68, tag v1.0.0 at 2febff3).
Usage: python3 verify_code_and_data.py /path/to/parity
"""

import itertools
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
import unicodedata
import pandas as pd


def is_part_sym(part, transforms):
    keys = list(part.keys())
    for t in transforms:
        for i, x in enumerate(keys):
            for y in keys[i:]:
                if (part[x] == part[y]) != (part[t[x]] == part[t[y]]):
                    return False
    return True


def main(repo_path: Path):
    data = repo_path / "data"

    print("==========================================")
    print("1. BASIC COUNTS, EXCLUSIONS & SIZE=1 AUDIT")
    print("==========================================")

    # Deictic day names
    deictic = pd.read_csv(data / "tent_deictic_systems.csv")
    print(f"[Deictic] total rows={len(deictic)}, NA gcode={deictic['gcode'].isna().sum()}, unique non-NA gcode={deictic['gcode'].dropna().nunique()}")
    print("  size counts:", dict(sorted(deictic["complexity"].value_counts().items())))
    print("  odd/even:", dict(Counter(deictic["complexity"].apply(lambda x: "odd" if x % 2 else "even"))))
    dup_deictic = deictic[deictic["gcode"].notna() & deictic["gcode"].duplicated(keep=False)]
    print(f"  duplicate non-NA gcodes in deictic: {len(dup_deictic)} rows ({dup_deictic['gcode'].unique().tolist()})")

    # Tense
    tense = pd.read_csv(data / "velupillai_tense_data.csv")
    print(f"\n[Tense] total rows={len(tense)}, size==0: {(tense['complexity']==0).sum()}, size<0 or NA: {(tense['complexity'].isna() | (tense['complexity']<0)).sum()}, size>0: {(tense['complexity']>0).sum()}")
    tense_pos = tense[tense["complexity"] > 0]
    print("  NA gcode in size>0:", tense_pos["gcode"].isna().sum(), "unique gcodes:", tense_pos["gcode"].nunique())
    print("  size counts (size>0):", dict(sorted(tense_pos["complexity"].value_counts().items())))
    print("  odd/even (size>0):", dict(Counter(tense_pos["complexity"].apply(lambda x: "odd" if x % 2 else "even"))))
    tense_gt1 = tense[tense["complexity"] > 1]
    print("  odd/even (if size>1):", dict(Counter(tense_gt1["complexity"].apply(lambda x: "odd" if x % 2 else "even"))))

    # Seasons
    seasons = pd.read_csv(data / "kemp_seasons.csv")
    print(f"\n[Seasons] total rows={len(seasons)}, size==0: {(seasons['size']==0).sum()}, size>0: {(seasons['size']>0).sum()}")
    seasons_pos = seasons[seasons["size"] > 0]
    print("  unique gcodes (size>0):", seasons_pos["gcode"].nunique(), "NA gcode:", seasons_pos["gcode"].isna().sum())
    print("  dup gcodes:", seasons_pos[seasons_pos["gcode"].duplicated(keep=False)][["langname", "gcode", "size"]].to_dict("records"))
    print("  size counts (size>0):", dict(sorted(seasons_pos["size"].value_counts().items())))
    print("  odd/even (all 53):", dict(Counter(seasons_pos["size"].apply(lambda x: "odd" if x % 2 else "even"))))
    seasons_dedup = seasons_pos.drop_duplicates("gcode")
    print("  odd/even (dedup 51):", dict(Counter(seasons_dedup["size"].apply(lambda x: "odd" if x % 2 else "even"))))

    # Moon phases
    moon = pd.read_csv(data / "kemp_moonphases.csv")
    print(f"\n[Moon phases] total rows={len(moon)}, NA gcode: {moon['gcode'].isna().sum()}, non-NA gcode: {moon['gcode'].notna().sum()}")
    print("  NA gcode rows:", moon[moon["gcode"].isna()].to_dict("records"))
    moon_na_dropped = moon[moon["gcode"].notna()]
    print("  size counts (all 52):", dict(sorted(moon["size"].value_counts().items())))
    print("  size counts (after filter(!is.na(gcode)), n=51!):", dict(sorted(moon_na_dropped["size"].value_counts().items())))
    print("  odd/even (all 52):", dict(Counter(moon["size"].apply(lambda x: "odd" if x % 2 else "even"))))
    print("  odd/even (after filter(!is.na(gcode)), n=51!):", dict(Counter(moon_na_dropped["size"].apply(lambda x: "odd" if x % 2 else "even"))))
    print("  dup gcodes:", moon_na_dropped[moon_na_dropped["gcode"].duplicated(keep=False)].to_dict("records"))
    print("  unique non-NA gcodes:", moon_na_dropped["gcode"].nunique())
    # Check sources column if present
    print("  moon columns:", list(moon.columns))
    if "source" in moon.columns:
        print("  source breakdown:", moon["source"].value_counts(dropna=False).to_dict())

    # Also inspect raw moon_phases.xlsx
    moon_xlsx = pd.read_excel(data / "rawdata" / "moon_phases" / "moon_phases.xlsx")
    print(f"  moon_phases.xlsx shape={moon_xlsx.shape}, cols={list(moon_xlsx.columns)}")
    for col in moon_xlsx.columns:
        if "hraf" in col.lower() or "source" in col.lower():
            print(f"  moon_phases.xlsx {col}:", moon_xlsx[col].value_counts(dropna=False).head(10).to_dict())

    # Locational
    oz = pd.read_csv(data / "ozspace_sizes.csv")
    type_keep = [
        "compass_absolute", "sun_only", "wind_only", "wind_and_climate",
        "climate_weather", "coast_and_wind", "coast_only", "sun_coast_and_river",
        "river_and_sun", "river_only", "tide",
        "spiritual_cultural_places_of_significance", "other",
    ]
    oz_keep = oz[oz["type"].isin(type_keep)].copy()
    card = oz_keep[oz_keep["type"] == "compass_absolute"]
    other = oz_keep[oz_keep["type"] != "compass_absolute"]
    print(f"\n[Locational] total ozspace rows={len(oz)}, kept={len(oz_keep)}, cardinal={len(card)}, other={len(other)}")
    print("  excluded types:", oz[~oz["type"].isin(type_keep)]["type"].value_counts().to_dict())
    print("  cardinal size counts:", dict(sorted(card["size"].value_counts().items())))
    print("  cardinal odd/even (all 90):", dict(Counter(card["size"].apply(lambda x: "odd" if x % 2 else "even"))))
    print("  cardinal odd/even (if size>1):", dict(Counter(card[card["size"] > 1]["size"].apply(lambda x: "odd" if x % 2 else "even"))))
    print("  other size counts:", dict(sorted(other["size"].value_counts().items())))
    print("  other odd/even (all 141):", dict(Counter(other["size"].apply(lambda x: "odd" if x % 2 else "even"))))
    print("  other odd/even (if size>1):", dict(Counter(other[other["size"] > 1]["size"].apply(lambda x: "odd" if x % 2 else "even"))))

    # AustKin social categories
    ak = pd.read_csv(data / "austkin_sizes.csv")
    soc_cats = [
        "sections", "subsections", "underspecified sections", "matri-moieties",
        "patri-moieties", "generational moieties", "matri-semi-moieties", "patri-semi-moieties",
    ]
    ak_f = ak[ak["Category"].isin(soc_cats)]
    print(f"\n[AustKin] total rows={len(ak)}, filtered rows={len(ak_f)}")
    print("  ALL raw NumEntries counts in filtered 8 types:", dict(sorted(ak_f["NumEntries"].value_counts().items())))
    print("  Rows with odd or non-power-of-2 NumEntries in filtered 8 types:")
    weird_ak = ak_f[~ak_f["NumEntries"].isin([0, 2, 4, 8, 16])]
    print(f"    count={len(weird_ak)}, unique languages={weird_ak['Name'].nunique()}")
    print("   ", weird_ak[["ID", "Name", "Code", "Category", "NumEntries"]].head(20).to_dict("records"))
    ak_max = ak_f.groupby(["ID", "Name", "Code"], as_index=False)["NumEntries"].max()
    print("  After max(NumEntries) per (ID,Name,Code), BEFORE Mayi-Kutuna fix:", dict(sorted(ak_max["NumEntries"].value_counts().items())))
    print("  Non-zero rows with non-power-of-2 after max:", ak_max[~ak_max["NumEntries"].isin([0, 2, 4, 8, 16])].to_dict("records"))
    print("  Zero rows after max:", (ak_max["NumEntries"] == 0).sum())
    print("  Total non-zero systems:", (ak_max["NumEntries"] > 0).sum())
    print("  Excluded phratries/totems NumEntries:", ak[~ak["Category"].isin(soc_cats)].groupby("Category")["NumEntries"].value_counts().to_dict())

    # Life forms
    lf = pd.read_csv(data / "brown_lifeforms.csv")
    print(f"\n[Life forms] total rows={len(lf)}, unique glottocode={lf['glottocode'].nunique()}, size==0: {(lf['size']==0).sum()}")
    print("  size counts:", dict(sorted(lf["size"].value_counts().items())))
    print("  odd/even:", dict(Counter(lf["size"].apply(lambda x: "odd" if x % 2 else "even"))))

    # Kinbank (as saved in kinbank_kinship.csv)
    kb = pd.read_csv(data / "kinbank_kinship.csv")
    print("\n==========================================")
    print("2. KINBANK: SIZE==1 DROPS & KIN-TYPE BUG AUDIT")
    print("==========================================")
    for cls, grp in kb.groupby("class"):
        n_all = len(grp)
        n_eq1 = (grp["size"] == 1).sum()
        gt1 = grp[grp["size"] > 1]
        even_gt1 = (gt1["size"] % 2 == 0).sum()
        odd_gt1 = (gt1["size"] % 2 == 1).sum()
        even_all = (grp["size"] % 2 == 0).sum()
        odd_all = (grp["size"] % 2 == 1).sum()
        print(
            f"  [Saved {cls:16s}] total={n_all:4d}, size==1 dropped={n_eq1:3d}, kept(size>1)={len(gt1):4d} "
            f"(uniq gcode={gt1['glottocode'].nunique():4d}) | "
            f"size>1: even={even_gt1}/{len(gt1)} ({even_gt1/len(gt1):.3f}) | "
            f"all(incl 1): even={even_all}/{n_all} ({even_all/n_all:.3f})"
        )

    # Murdock (as saved in murdock_kinship.csv)
    mk = pd.read_csv(data / "murdock_kinship.csv")
    print("\n  [Murdock saved counts]")
    for cls, grp in mk.groupby("class"):
        n_eq1 = grp.loc[grp["size"] == 1, "count"].sum()
        gt1 = grp[grp["size"] > 1]
        n_gt1 = gt1["count"].sum()
        e_gt1 = gt1.loc[gt1["size"] % 2 == 0, "count"].sum()
        n_all = grp["count"].sum()
        e_all = grp.loc[grp["size"] % 2 == 0, "count"].sum()
        print(
            f"  [Murdock {cls:16s}] total={n_all:4d}, size==1 dropped={n_eq1:3d}, kept(size>1)={n_gt1:4d} | "
            f"size>1: even={e_gt1}/{n_gt1} ({e_gt1/n_gt1:.3f}) | "
            f"all(incl 1): even={e_all}/{n_all} ({e_all/n_all:.3f})"
        )

    # Recompute Kinbank from raw forms.csv comparing published vs corrected k_parentsiblings and k_cousins!
    print("\n  [Recomputing Kinbank from rawdata/kinbank/forms.csv]")
    kf = pd.read_csv(data / "rawdata" / "kinbank" / "forms.csv", low_memory=False)
    kl = pd.read_csv(data / "rawdata" / "kinbank" / "languages.csv", low_memory=False)

    def clean_kinterm(s):
        if pd.isna(s):
            return ""
        s = str(s).lower()
        s = re.sub(r"\(.*\)", "", s)
        s = re.sub(r"^(.*?)(,|;).*", r"\1", s)
        s = re.sub(r"\s+", "", s)
        s = unicodedata.normalize("NFC", s)
        return s

    kf["Form_clean"] = kf["Form"].apply(clean_kinterm)
    kf = kf[["Language_ID", "Parameter_ID", "Form_clean"]].merge(
        kl[["ID", "Glottocode", "Glottolog_Name"]], left_on="Language_ID", right_on="ID", how="left"
    )

    k_ps_pub = [
        "mMB", "mMZ", "mFeB", "mFyB", "mFeZ", "mFyZ", "mMeZ", "mMyZ", "mMeB", "mMyB",
        "fMB", "fMZ", "fFeB", "fFyB", "fFeZ", "fFyZ", "fMeZ", "fMyZ", "fMeB", "fMyB",
    ]
    k_ps_fix = k_ps_pub + ["mFB", "mFZ", "fFB", "fFZ"]

    k_cous_pub = [
        "mFZD", "mFBD", "mBD", "mZD", "mFBS", "mFZS", "mMBS", "mMZS",
        "mFeBS", "mFyBS", "mFeZS", "mFyZS", "mFeBD", "mFyBD", "mFeZD", "mFyZD",
        "mMeBS", "mMyBS", "mMeZS", "mMyZS", "mMeBD", "mMyBD", "mMeZD", "mMyZD",
        "mFBeS", "mFByS", "mFZeS", "mFZyS", "mFBeD", "mFByD", "mFZeD", "mFZyD",
        "mMBeS", "mMByS", "mMZeS", "mMZyS", "mMBeD", "mMByD", "mMZeD", "mMZyD",
        "fFZD", "fFBD", "fBD", "fZD", "fFBS", "fFZS", "fMBS", "fMZS",
        "fFeBS", "fFyBS", "fFeZS", "fFyZS", "fFeBD", "fFyBD", "fFeZD", "fFyZD",
        "fMeBS", "fMyBS", "fMeZS", "fMyZS", "fMeBD", "fMyBD", "fMeZD", "fMyZD",
        "fFBeS", "fFByS", "fFZeS", "fFZyS", "fFBeD", "fFByD", "fFZeD", "fFZyD",
        "fMBeS", "fMByS", "fMZeS", "fMZyS", "fMBeD", "fMByD", "fMZeD", "fMZyD",
    ]
    k_cous_fix = [
        {"mBD": "mMBD", "mZD": "mMZD", "fBD": "fMBD", "fZD": "fMZD"}.get(x, x)
        for x in k_cous_pub
    ]

    def compute_kb_sizes(klist):
        sub = kf[kf["Parameter_ID"].isin(klist)]
        # Group by (Language_ID, Glottocode, Form_clean) -> frozenset of Parameter_IDs
        exts = (
            sub.groupby(["Language_ID", "Glottocode", "Form_clean"], dropna=False)["Parameter_ID"]
            .apply(lambda s: tuple(sorted(set(s))))
            .reset_index(name="ext")
        )
        # Drop Form_clean and deduplicate identical extensions per Language_ID
        uniq = exts[["Language_ID", "Glottocode", "ext"]].drop_duplicates()
        sizes = uniq.groupby(["Language_ID", "Glottocode"], dropna=False).size().reset_index(name="size")
        return sizes

    # Check why saved kinbank_kinship.csv has slightly more rows than kf merge
    print(f"    [DEBUG] kf rows={len(kf)}, kl rows={len(kl)}, kf Language_IDs missing from kl={kf['ID'].isna().sum()}, Glottocode NA in kl={kl['Glottocode'].isna().sum()}")
    saved_ps = kb[kb["class"] == "parent_siblings"]
    s_pub_ps = compute_kb_sizes(k_ps_pub)
    diff_ids = set(saved_ps["language_ID"]) - set(s_pub_ps["Language_ID"])
    print(f"    [DEBUG] language_IDs in saved parent_siblings not in forms.csv recomputation: {len(diff_ids)} (sample: {list(diff_ids)[:10]})")

    for label, pub_list, fix_list, saved_cls in [
        ("parent_siblings", k_ps_pub, k_ps_fix, "parent_siblings"),
        ("cousins", k_cous_pub, k_cous_fix, "cousins"),
    ]:
        s_pub = compute_kb_sizes(pub_list)
        s_fix = compute_kb_sizes(fix_list)
        saved_sub = kb[kb["class"] == saved_cls]
        # Verify our Python recomputation matches saved CSV
        pub_gt1 = s_pub[s_pub["size"] > 1]
        fix_gt1 = s_fix[s_fix["size"] > 1]
        m = s_pub.merge(s_fix, on=["Language_ID", "Glottocode"], how="outer", suffixes=("_pub", "_fix"))
        changed = m[m["size_pub"] != m["size_fix"]]
        parity_flipped = m[
            m["size_pub"].notna() & m["size_fix"].notna()
            & (m["size_pub"] > 1) & (m["size_fix"] > 1)
            & ((m["size_pub"] % 2) != (m["size_fix"] % 2))
        ]
        print(f"\n  >>> {label} <<<")
        print(f"    Saved CSV: n_all={len(saved_sub)}, n_gt1={(saved_sub['size']>1).sum()}, even_gt1={(saved_sub.loc[saved_sub['size']>1,'size']%2==0).sum()}")
        print(f"    Recomp PUB: n_all={len(s_pub)}, n_gt1={len(pub_gt1)}, uniq_gcodes={pub_gt1['Glottocode'].nunique()}, even_gt1={(pub_gt1['size']%2==0).sum()} ({(pub_gt1['size']%2==0).mean():.4f})")
        print(f"    Recomp FIX: n_all={len(s_fix)}, n_gt1={len(fix_gt1)}, uniq_gcodes={fix_gt1['Glottocode'].nunique()}, even_gt1={(fix_gt1['size']%2==0).sum()} ({(fix_gt1['size']%2==0).mean():.4f})")
        print(f"    Systems with changed size (or added/dropped): {len(changed)} / {len(m)} ({len(changed)/len(m):.1%})")
        print(f"    Systems (size>1 in both) that flipped parity: {len(parity_flipped)}")
        # Also count how many forms in rawdata have the 4 omitted/misplaced kin types
        if label == "cousins":
            n_bad = kf[kf["Parameter_ID"].isin(["mBD", "mZD", "fBD", "fZD"])]["Language_ID"].nunique()
            n_miss = kf[kf["Parameter_ID"].isin(["mMBD", "mMZD", "fMBD", "fMZD"])]["Language_ID"].nunique()
            print(f"    Languages with misincluded niece types (mBD/mZD/fBD/fZD): {n_bad}; languages with omitted cousin types (mMBD/mMZD/fMBD/fMZD): {n_miss}")
            # How many systems were ONLY in cousins because of niece terms (no actual cousins)?
            only_niece = m[m["size_pub"].notna() & m["size_fix"].isna()]
            print(f"    Languages included in published cousins ONLY due to niece terms (0 true cousin terms!): {len(only_niece)}")
        else:
            n_miss = kf[kf["Parameter_ID"].isin(["mFB", "mFZ", "fFB", "fFZ"])]["Language_ID"].nunique()
            print(f"    Languages with omitted unaged paternal uncle/aunt types (mFB/mFZ/fFB/fFZ): {n_miss}")
            # Check top size counts pub vs fix
        print("    PUB top sizes (size>1):", dict(sorted(pub_gt1["size"].value_counts().head(10).items())))
        print("    FIX top sizes (size>1):", dict(sorted(fix_gt1["size"].value_counts().head(10).items())))

    print("\n==========================================")
    print("3. SPATIAL DEMONSTRATIVES AUDIT")
    print("==========================================")
    sd = pd.read_csv(data / "nintemann_demonstratives.csv", encoding="latin1")
    langs = sd[["Language", "Region", "id", "dlevel", "is_distance_symmetric", "is_relation_symmetric"]].drop_duplicates()
    print(f"[Spatial dem] rows in CSV={len(sd)}, unique (Language,Region)={len(langs)}, unique glottocode(id)={langs['id'].nunique()}")
    print("  dup glottocodes:", langs[langs["id"].duplicated(keep=False)].to_dict("records"))
    print("  dlevel counts (194 langs):", langs["dlevel"].value_counts().sort_index().to_dict())
    print(
        f"  194 langs: dist_sym={langs['is_distance_symmetric'].sum()}/194 ({langs['is_distance_symmetric'].mean():.4f}), "
        f"rel_sym={langs['is_relation_symmetric'].sum()}/194 ({langs['is_relation_symmetric'].mean():.4f})"
    )
    langs_193 = langs.drop_duplicates("id")
    print(
        f"  193 dedup: dist_sym={langs_193['is_distance_symmetric'].sum()}/193 ({langs_193['is_distance_symmetric'].mean():.4f}), "
        f"rel_sym={langs_193['is_relation_symmetric'].sum()}/193 ({langs_193['is_relation_symmetric'].mean():.4f})"
    )

    # Now check EVERY language's actual grid against:
    # (a) distance inversion d -> D+1-d
    # (b) ALL distance permutations S_D
    # (c) single row pattern (Chen et al.)
    # (d) orientation permutations S_3
    # (e) single column pattern
    mismatches_inv = []
    mismatches_sD = []
    mismatches_rowpat = []
    mismatches_s3 = []
    inv_vs_rowpat_real = []
    for (lang, reg), grp in sd.groupby(["Language", "Region"]):
        dlevels = sorted(grp["Type"].unique())
        D = len(dlevels)
        dmap = {dl: i for i, dl in enumerate(dlevels)}
        rels = ["Goal", "Place", "Source"]
        rmap = {r: i for i, r in enumerate(rels)}
        part = {(dmap[row["Type"]], rmap[row["Relation"]]): row["word_string_type"] for _, row in grp.iterrows()}
        if len(part) != 3 * D:
            print(f"  WARNING incomplete grid: {lang} ({reg}), len={len(part)}, D={D}")
            continue

        # Distance inversion
        t_inv = {(d, o): (D - 1 - d, o) for d in range(D) for o in range(3)}
        sym_inv = is_part_sym(part, [t_inv])

        # All distance permutations S_D
        t_sD = [{(d, o): (perm[d], o) for d in range(D) for o in range(3)} for perm in itertools.permutations(range(D))]
        sym_sD = is_part_sym(part, t_sD)

        # Single row pattern
        row_pats = {
            tuple(part[(d, i)] == part[(d, j)] for i in range(3) for j in range(i + 1, 3))
            for d in range(D)
        }
        single_row_pat = (len(row_pats) == 1)

        # Orientation S_3
        t_s3 = [{(d, o): (d, perm[o]) for d in range(D) for o in range(3)} for perm in itertools.permutations(range(3))]
        sym_s3 = is_part_sym(part, t_s3)

        csv_d = bool(grp["is_distance_symmetric"].iloc[0])
        csv_r = bool(grp["is_relation_symmetric"].iloc[0])

        if csv_d != sym_inv:
            mismatches_inv.append((lang, D, csv_d, sym_inv, sym_sD, single_row_pat))
        if csv_d != sym_sD:
            mismatches_sD.append((lang, D, csv_d, sym_inv, sym_sD, single_row_pat))
        if csv_d != single_row_pat:
            mismatches_rowpat.append((lang, D, csv_d, sym_inv, sym_sD, single_row_pat))
        if csv_r != sym_s3:
            mismatches_s3.append((lang, D, csv_r, sym_s3))
        if sym_inv != single_row_pat:
            inv_vs_rowpat_real.append((lang, D, csv_d, sym_inv, sym_sD, single_row_pat))

    print(f"  CSV is_distance_symmetric vs distance-inversion (paper def): {len(mismatches_inv)} mismatches -> {mismatches_inv}")
    print(f"  CSV is_distance_symmetric vs all-distance-perms S_D:         {len(mismatches_sD)} mismatches -> {mismatches_sD}")
    print(f"  CSV is_distance_symmetric vs single-row-pattern (Chen):      {len(mismatches_rowpat)} mismatches -> {mismatches_rowpat}")
    print(f"  CSV is_relation_symmetric vs all-orientation-perms S_3:      {len(mismatches_s3)} mismatches -> {mismatches_s3}")
    print(f"  REAL LANGUAGES where distance-inversion != single-row-pat:   {len(inv_vs_rowpat_real)} -> {inv_vs_rowpat_real}")

    # Check top 8 systems in Fig. S3a
    def canon(seq):
        seen = {}
        out = []
        for x in seq:
            if x not in seen:
                seen[x] = len(seen) + 1
            out.append(seen[x])
        return tuple(out)

    sys_rows = []
    for (lang, reg), grp in sd.groupby(["Language", "Region"]):
        g = grp.sort_values(["Type", "Relation"])
        sig = (tuple(g["Type"]), tuple(g["Relation"]), canon(g["word_string_type"]))
        sys_rows.append((lang, reg, sig, bool(g["is_distance_symmetric"].iloc[0]), bool(g["is_relation_symmetric"].iloc[0])))
    sys_df = pd.DataFrame(sys_rows, columns=["Language", "Region", "sig", "D", "O"])
    top8 = sys_df.groupby(["sig", "D", "O"]).size().reset_index(name="n").sort_values("n", ascending=False)
    top8_gt2 = top8[top8["n"] > 2]
    print(f"\n  Fig. S3a top systems (count > 2): total={len(top8_gt2)}")
    for idx, row in enumerate(top8_gt2.itertuples(), 1):
        print(f"    #{idx}: n={row.n}, D={row.D}, O={row.O}")
    print(f"  Count with D=True: {top8_gt2['D'].sum()}/{len(top8_gt2)}, Count with O=True: {top8_gt2['O'].sum()}/{len(top8_gt2)}")

    print("\n==========================================")
    print("4. MURDOCK RAWDATA COLUMN CHECK")
    print("==========================================")
    rw = pd.read_csv(data / "rawdata" / "murdock_kinship" / "rwpartitions.txt", sep=r"\s+", header=None)
    print(f"  rwpartitions.txt shape={rw.shape}, total languages (sum col 0)={rw[0].sum()}")


if __name__ == "__main__":
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/audit_kemp_2026_symmetry/parity")
    main(repo)
