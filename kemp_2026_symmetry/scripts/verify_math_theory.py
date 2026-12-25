#!/usr/bin/env python3
"""
Independent mathematical and theoretical verification of all math/theory claims
for Kemp (2026), "Symmetry in category systems across languages",
Nature Communications 17, 358 (DOI: 10.1038/s41467-025-67463-4).

Paper version checked: VoR PDF (PMC12805004.pdf) + SI PDF (41467_2025_67463_MOESM2_ESM.pdf).
"""

import itertools


def is_partition_symmetric(part, transforms):
    """Check Eq. (1): R_C(x, y) == R_C(t(x), t(y)) for all x, y and t in transforms."""
    keys = list(part.keys())
    for t in transforms:
        for i, x in enumerate(keys):
            for y in keys[i:]:
                if (part[x] == part[y]) != (part[t[x]] == part[t[y]]):
                    return False
    return True


def is_family_symmetric(family, transforms):
    """Generalized symmetry for overlapping category systems (set of subsets F):
    t(A) in F for all A in F and all t in transforms."""
    fset = {frozenset(A) for A in family}
    for t in transforms:
        for A in fset:
            if frozenset(t[x] for x in A) not in fset:
                return False
    return True


def all_partitions(elements):
    if not elements:
        yield []
        return
    first = elements[0]
    for smaller in all_partitions(elements[1:]):
        for i in range(len(smaller)):
            yield smaller[:i] + [[first] + smaller[i]] + smaller[i + 1 :]
        yield [[first]] + smaller


def check_linear_discrete(n, name):
    """Enumerate all connected symmetric partitions of {0, ..., n-1} under t(i) = n-1-i."""
    t = {i: n - 1 - i for i in range(n)}
    sizes = set()
    for mask in range(1 << (n - 1)):
        cuts = [i + 1 for i in range(n - 1) if (mask >> i) & 1]
        bounds = [0] + cuts + [n]
        part = {}
        for cid, (a, b) in enumerate(zip(bounds, bounds[1:])):
            for x in range(a, b):
                part[x] = cid
        if is_partition_symmetric(part, [t]):
            sizes.add(len(cuts) + 1)
    print(f"[Discrete linear {name}, n={n}] symmetric connected partition sizes: {sorted(sizes)}")
    return sizes


def check_linear_continuous_both_readings():
    """Verify C01, C02, C14 on continuous [-1, 1] under t(x) = -x.
    Reading 1 (Strict Eq. 1 partition of [-1, 1]):
      0 is fixed by t. Since C is a partition, 0 belongs to a unique block A_0.
      Then t(0)=0 in A_0 cap t(A_0) => t(A_0)=A_0. Any other connected block A cannot contain 0,
      so A lies strictly in [-1,0) or (0,1], hence t(A) != A. Remaining blocks pair up => |C| MUST BE ODD.
      Hence NO even symmetric strict partition of [-1, 1] exists (contradicting C01 for continuous [-1, 1]).
    Reading 2 (Open-interval partition modulo finite boundary set B, i.e., C partitions [-1, 1] \ B):
      t-invariance requires t(B) = B.
      - If 0 in B (boundary at 0; allowed for Linear, forbidden for Bisected Linear where 0 must be named):
        B = {0} U {+-b_1, ..., +-b_{m-1}} -> 2m open intervals (EVEN).
      - If 0 not in B (allowed for both Linear and Bisected Linear):
        B = {+-b_1, ..., +-b_m} -> 2m+1 open intervals (ODD).
      Thus Linear has BOTH parities, while Bisected Linear (0 not in B) has ONLY ODD parities.
    """
    # Verify combinatorially on boundary sets B in {-3,-2,-1,0,1,2,3}
    lin_sizes, bis_sizes = set(), set()
    pts = [-3, -2, -1, 0, 1, 2, 3]
    for r in range(len(pts) + 1):
        for B in itertools.combinations(pts, r):
            Bset = set(B)
            if {-b for b in Bset} != Bset:  # symmetric boundary set
                continue
            k = len(Bset) + 1  # number of open intervals in (-4, 4) \ B
            lin_sizes.add(k)
            if 0 not in Bset:
                bis_sizes.add(k)
    print(f"[Continuous [-1,1] Reading 2 (modulo boundaries)] Linear sizes={sorted(lin_sizes)}, Bisected Linear (0 not in B) sizes={sorted(bis_sizes)}")


def check_circle_discrete_and_continuous(n):
    """Discrete circle {0..n-1} with r_v(i)=(-i)%n and rho(i)=(i+n//2)%n."""
    assert n % 2 == 0
    r_v = {i: (-i) % n for i in range(n)}
    rho = {i: (i + n // 2) % n for i in range(n)}
    sizes = set()
    for mask in range(1, 1 << n):
        cuts = [i for i in range(n) if (mask >> i) & 1]
        if len(cuts) < 2:
            continue
        part = {}
        for cid in range(len(cuts)):
            start = cuts[cid]
            end = cuts[(cid + 1) % len(cuts)]
            cur = start
            while True:
                part[cur] = cid
                cur = (cur + 1) % n
                if cur == end:
                    break
        if is_partition_symmetric(part, [r_v, rho]):
            sizes.add(len(cuts))
    print(f"[Discrete circle n={n} (n mod 4 = {n%4})] symmetric connected partition sizes (k>=2): {sorted(sizes)}")


def check_circle_modulo_boundaries():
    """Verify C03, C15, C16 on continuous S^1 modulo finite boundary set B (angles in degrees, mod 360).
    Privileged points at 0 (North/Summer) and 180 (South/Winter).
    r_v(a) = (-a) % 360, rho(a) = (a + 180) % 360.
    """
    grid = list(range(0, 360, 45))  # 8 angles: 0, 45, 90, 135, 180, 225, 270, 315
    sizes_priv = set()
    two_cat_bounds = []
    for r in range(2, len(grid) + 1):
        for B in itertools.combinations(grid, r):
            Bset = set(B)
            if {(-a) % 360 for a in Bset} != Bset:
                continue
            if {(a + 180) % 360 for a in Bset} != Bset:
                continue
            if 0 in Bset or 180 in Bset:  # privileged points cannot lie on boundaries
                continue
            sizes_priv.add(len(Bset))
            if len(Bset) == 2:
                two_cat_bounds.append(sorted(Bset))
    print(f"[Continuous S^1 Reading 2 (modulo boundaries, priv 0,180)] sizes={sorted(sizes_priv)}, unique 2-cat boundary={two_cat_bounds}")


def check_color_disk_c08():
    """Verify C08: 2D color disk D^2 with G = <r_x, r_y> (reflections in RG and BY axes).
    Model D^2 by origin O=(0,0) + 4 axis rays E,W,N,S + 4 open quadrants Q1..Q4.
    Reading 1 (Strict Eq. 1 partition of D^2 into connected regions):
      Origin O is fixed by BOTH r_x and r_y, so its block A_0 must satisfy r_x(A_0)=A_0 and r_y(A_0)=A_0.
      Can a 4-sector partition (no gray center) assign O to one of the 4 sectors?
      NO: assigning O to Red implies R(O, E)=1, while R(r_y(O), r_y(E))=R(O, W)=0 -> violates Eq. (1)!
      Test exhaustively on {O, E, W, N, S} (center + 4 poles):
    """
    pts = ["O", "E", "W", "N", "S"]
    r_x = {"O": "O", "E": "E", "W": "W", "N": "S", "S": "N"}  # flip BY
    r_y = {"O": "O", "E": "W", "W": "E", "N": "N", "S": "S"}  # flip RG
    strict_sizes = set()
    for blocks in all_partitions(pts):
        part = {x: cid for cid, blk in enumerate(blocks) for x in blk}
        if is_partition_symmetric(part, [r_x, r_y]):
            # Check connectedness: if a block contains E & W (or N & S) without O, it's disconnected
            ok = True
            for blk in blocks:
                bs = set(blk)
                if "O" not in bs and len(bs) > 1:
                    # Wait: E and N can connect via quadrant Q1 without O,
                    # but opposite poles {E, W} alone cannot connect without O or {N/S}.
                    if bs == {"E", "W"} or bs == {"N", "S"}:
                        ok = False
            if ok:
                strict_sizes.add(len(blocks))
    # Reading 2 (modulo measure-zero boundary at O and diagonals):
    # If O is on the boundary (unassigned), 4 outer wedges {E},{W},{N},{S} form a valid size-4 symmetric system.
    # If O is in its own central disk {O}, plus 4 wedges -> size-5 symmetric system (Fig. S2b).
    part_4_open = {"E": 0, "W": 1, "N": 2, "S": 3}
    part_5_full = {"O": 0, "E": 1, "W": 2, "N": 3, "S": 4}
    r_x_open = {k: v for k, v in r_x.items() if k != "O"}
    r_y_open = {k: v for k, v in r_y.items() if k != "O"}
    print(f"[C08 Color disk] Strict Eq. (1) on {{O,E,W,N,S}} connected symmetric sizes={sorted(strict_sizes)} (size 4 IMPOSSIBLE when O must be assigned)")
    print(f"[C08 Color disk] Reading 2 (modulo boundary at O): 4-wedge sym={is_partition_symmetric(part_4_open, [r_x_open, r_y_open])}, 5-cat (Fig S2b) sym={is_partition_symmetric(part_5_full, [r_x, r_y])}")


def check_binary_features_and_overlapping_c04_c05_c10(d):
    """Check partitions and overlapping proper-subset families of {0,1}^d under Z_2^d."""
    pts = list(itertools.product([0, 1], repeat=d))
    transforms = []
    for j in range(d):
        t = {}
        for p in pts:
            q = list(p)
            q[j] = 1 - q[j]
            t[p] = tuple(q)
        transforms.append(t)

    if d <= 2:
        part_sizes = set()
        for blocks in all_partitions(pts):
            part = {x: cid for cid, blk in enumerate(blocks) for x in blk}
            if is_partition_symmetric(part, transforms):
                part_sizes.add(len(blocks))
        print(f"[Binary features d={d}] ALL symmetric partition sizes: {sorted(part_sizes)}")

    all_t = [{p: tuple(p[j] ^ flips[j] for j in range(d)) for p in pts} for flips in itertools.product([0, 1], repeat=d)]
    seen = set()
    orbit_sizes_proper = set()
    for r in range(1, len(pts)):
        for comb in itertools.combinations(pts, r):
            fs = frozenset(comb)
            if fs in seen:
                continue
            orb = {frozenset(t[x] for x in fs) for t in all_t}
            seen.update(orb)
            orbit_sizes_proper.add(len(orb))
    print(f"[Binary features d={d}] orbit sizes of nonempty proper subsets under Z_2^d: {sorted(orbit_sizes_proper)}")

    # C10 check: overlapping family {full_set, brother, sister} is symmetric under Z_2^2 with ODD size 3
    if d == 2:
        fam_odd3 = [set(pts), {(0, 0), (0, 1)}, {(1, 0), (1, 1)}]
        print(f"[C10 Overlapping with full set S] size=3 family {{S, B, Z}} symmetric under Z_2^2? {is_family_symmetric(fam_odd3, transforms)}")
        # Also note: Eq. (1)'s equivalence relation R_C cannot encode overlapping categories (not transitive!)
        print("  Note on C10: Eq. (1) defines R_C as a partition equivalence relation; overlapping systems require set-family invariance t(A) in C, not Eq. (1) directly.")


def check_locational_pairs_c07(m=3):
    """Verify C07: m disjoint opposing pairs {(i, 0), (i, 1)} under pair-swapping involutions."""
    pts = [(i, b) for i in range(m) for b in (0, 1)]
    # Single involution swapping each pair (i,0) <-> (i,1)
    t_all = {(i, b): (i, 1 - b) for (i, b) in pts}
    # If every category is a subset of single poles (does not contain both (i,0) and (i,1)),
    # no category is fixed by t_all -> all orbits have size 2 -> total categories even.
    # Counterexample if a category spans BOTH poles of a pair (e.g. a single 'river-axis' category {(0,0),(0,1)}):
    part_spanning = {(0, 0): "river", (0, 1): "river", (1, 0): "upwind", (1, 1): "downwind", (2, 0): "coast", (2, 1): "inland"}
    sym_span = is_partition_symmetric(part_spanning, [t_all])
    print(f"[C07 Locational pairs] 1 spanning pair + 2 split pairs => size=5 (odd) symmetric? {sym_span} (even holds when no category merges an opposing pair)")


def check_kinship_with_relative_sex():
    pts = list(itertools.product([0, 1], repeat=3))  # (speaker_sex, ref_sex, age)
    t_sex_both = {p: (1 - p[0], 1 - p[1], p[2]) for p in pts}
    t_age = {p: (p[0], p[1], 1 - p[2]) for p in pts}
    part = {p: ("same_sex" if p[0] == p[1] else ("opp_e" if p[2] == 0 else "opp_y")) for p in pts}
    print(f"[C05 Kinship simultaneous sex swap + age swap] 3-category partition symmetric? {is_partition_symmetric(part, [t_sex_both, t_age])}")


def check_marriage_systems_c06():
    C = [0, 1, 2]
    M_k3 = {(a, b) for a in C for b in C if a != b}
    M_endog = {(0, 1), (1, 0), (2, 2)}
    print(f"[C06 Counterexample 1] |C|=3, M=K_3 (exogamous, >1 partner): sex-swap symmetric={all((b,a) in M_k3 for a,b in M_k3)}, exogamous={all((a,a) not in M_k3 for a in C)}")
    print(f"[C06 Counterexample 2] |C|=3, unique partner w/ 1 endogamous class: sex-swap symmetric={all((b,a) in M_endog for a,b in M_endog)}")


def check_seasons_sinusoid_c11():
    states = {0: "Summer", 1: "Autumn", 2: "Winter", 3: "Spring"}
    time_rev = {0: 0, 1: 3, 2: 2, 3: 1}
    temp_inv = {0: 2, 1: 3, 2: 0, 3: 1}
    half_year = {0: 2, 1: 3, 2: 0, 3: 1}
    print(f"[C11 Seasons] time_rev == temp_inv? {time_rev == temp_inv}; temp_inv == half_year? {temp_inv == half_year}")
    print(f"  time_rev:  { {states[k]: states[v] for k, v in time_rev.items()} }")
    print(f"  temp_inv:  { {states[k]: states[v] for k, v in temp_inv.items()} }")


def check_spatial_demonstratives_c17_c21():
    grid_d3 = {
        (1, 0): "A", (1, 1): "A", (1, 2): "B",
        (2, 0): "C", (2, 1): "D", (2, 2): "E",
        (3, 0): "F", (3, 1): "F", (3, 2): "G",
    }
    t_dist_3 = {(d, o): (4 - d, o) for d in (1, 2, 3) for o in (0, 1, 2)}
    rp3 = {tuple(grid_d3[(d, i)] == grid_d3[(d, j)] for i in range(3) for j in range(i + 1, 3)) for d in (1, 2, 3)}
    print(f"[C18/C19 Counterexample D=3] dist_sym={is_partition_symmetric(grid_d3, [t_dist_3])}, row_patterns={len(rp3)}")

    grid_d4 = {
        (1, 0): "A", (1, 1): "A", (1, 2): "B",
        (2, 0): "C", (2, 1): "D", (2, 2): "E",
        (3, 0): "F", (3, 1): "G", (3, 2): "H",
        (4, 0): "I", (4, 1): "I", (4, 2): "J",
    }
    t_dist_4 = {(d, o): (5 - d, o) for d in (1, 2, 3, 4) for o in (0, 1, 2)}
    rp4 = {tuple(grid_d4[(d, i)] == grid_d4[(d, j)] for i in range(3) for j in range(i + 1, 3)) for d in (1, 2, 3, 4)}
    print(f"[C18/C19 Counterexample D=4] dist_sym={is_partition_symmetric(grid_d4, [t_dist_4])}, row_patterns={len(rp4)}")

    grid_conv2 = {
        (1, 0): "A", (1, 1): "B", (1, 2): "C",
        (2, 0): "A", (2, 1): "D", (2, 2): "E",
        (3, 0): "F", (3, 1): "G", (3, 2): "H",
    }
    rp_c2 = {tuple(grid_conv2[(d, i)] == grid_conv2[(d, j)] for i in range(3) for j in range(i + 1, 3)) for d in (1, 2, 3)}
    print(f"[C18 Converse Counterexample D=3] row_patterns={len(rp_c2)}, dist_sym={is_partition_symmetric(grid_conv2, [t_dist_3])}")

    pts_2x3 = [(d, o) for d in (1, 2) for o in (0, 1, 2)]
    s3 = [{(d, o): (d, perm[o]) for (d, o) in pts_2x3} for perm in itertools.permutations([0, 1, 2])]
    osym, c20_v, c21_v = 0, 0, 0
    for blocks in all_partitions(pts_2x3):
        part = {x: cid for cid, blk in enumerate(blocks) for x in blk}
        if is_partition_symmetric(part, s3):
            osym += 1
            if len({part[(1, o)] == part[(2, o)] for o in (0, 1, 2)}) != 1:
                c20_v += 1
            rps = {(part[(d, 0)] == part[(d, 1)], part[(d, 0)] == part[(d, 2)], part[(d, 1)] == part[(d, 2)]) for d in (1, 2)}
            if not rps.issubset({(False, False, False), (True, True, True)}):
                c21_v += 1
    print(f"[C20/C21 Exhaustive 2x3] osym={osym}, C20_viol={c20_v}, C21_per_row_viol={c21_v}")


if __name__ == "__main__":
    print("=== 1. Linear & Bisected Linear (C01, C02, C14) ===")
    check_linear_discrete(6, "even_n")
    check_linear_discrete(7, "odd_n")
    check_linear_continuous_both_readings()

    print("\n=== 2. Bisected Circular Structure (C03, C15, C16) ===")
    check_circle_discrete_and_continuous(8)
    check_circle_discrete_and_continuous(10)
    check_circle_modulo_boundaries()

    print("\n=== 3. Color Disk (C08) ===")
    check_color_disk_c08()

    print("\n=== 4. Binary Feature Structure & Overlapping (C04, C05, C10) ===")
    check_binary_features_and_overlapping_c04_c05_c10(2)
    check_binary_features_and_overlapping_c04_c05_c10(3)
    check_kinship_with_relative_sex()

    print("\n=== 5. Locational Pairs (C07) & Marriage Systems (C06) ===")
    check_locational_pairs_c07(3)
    check_marriage_systems_c06()

    print("\n=== 6. Seasons Sinusoid (C11) ===")
    check_seasons_sinusoid_c11()

    print("\n=== 7. Spatial Demonstratives (C17-C21) ===")
    check_spatial_demonstratives_c17_c21()
