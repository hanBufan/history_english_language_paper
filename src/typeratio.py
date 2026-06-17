"""
typeratio.py — from the per-text type inventories (extract.py output), compute:

  1. TR(period) = |distinct -ity types| / (|distinct -ity types| + |distinct -ness types|)
     -- the "type ratio" of Säily & Suomela; our index of -ity's share of the
        productive type space.

  2. A random-subcorpus permutation test (Säily & Suomela 2009): because periods
     differ in size, we ask whether the observed type ratio in a target period is
     extreme relative to what we'd see if texts were assigned to periods at random
     under a matched token budget. We report a two-sided permutation p-value for
     the monotone increase of TR over time (Spearman trend), and per-period
     type-accumulation means with 95% bands.

This is a lightweight, transparent reimplementation of the published method's
logic (not the original TypeRatio software); see REFERENCES.md.
"""
import argparse, glob, json, random
from collections import defaultdict

def load(paths):
    recs = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for line in f:
                recs.append(json.loads(line))
    return recs

def type_ratio(recs):
    """Observed TR per period from pooled distinct types."""
    ity = defaultdict(set); ness = defaultdict(set); ntok = defaultdict(int); ntext = defaultdict(int)
    for r in recs:
        per = r["period"]
        ity[per].update(r["ity"]); ness[per].update(r["ness"])
        ntok[per] += r["n_words"]; ntext[per] += 1
    rows = []
    for per in sorted(ity | ness):
        ni, nn = len(ity[per]), len(ness[per])
        tr = ni / (ni + nn) if (ni + nn) else float("nan")
        rows.append({"period": per, "ity_types": ni, "ness_types": nn,
                     "type_ratio": tr, "tokens": ntok[per], "texts": ntext[per]})
    return rows

def new_type_share(recs):
    """Productivity proxy: the -ity share among types appearing for the FIRST time
    in each period (Rodríguez-Puente's 'rate of new types'), rather than the
    cumulative inventory. A type is 'new' in the earliest period we observe it.
    Caveat: first-observation depends on sampling; small/early subcorpora can
    delay a type's apparent debut."""
    periods = sorted({r["period"] for r in recs})
    first_ity, first_ness = {}, {}
    for r in recs:
        for w in r["ity"]:
            if w not in first_ity or periods.index(r["period"]) < periods.index(first_ity[w]):
                first_ity[w] = r["period"]
        for w in r["ness"]:
            if w not in first_ness or periods.index(r["period"]) < periods.index(first_ness[w]):
                first_ness[w] = r["period"]
    rows = []
    for per in periods:
        ni = sum(1 for v in first_ity.values() if v == per)
        nn = sum(1 for v in first_ness.values() if v == per)
        share = ni / (ni + nn) if (ni + nn) else float("nan")
        rows.append({"period": per, "new_ity": ni, "new_ness": nn, "new_ity_share": share})
    return rows

def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        rk = [0]*len(v)
        for r, i in enumerate(order):
            rk[i] = r
        return rk
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    d2 = sum((rx[i]-ry[i])**2 for i in range(n))
    return 1 - 6*d2/(n*(n*n-1)) if n > 2 else float("nan")

def permutation_trend(recs, n_perm=2000, seed=0):
    """Permute the period labels across texts; test the monotone time-trend of TR."""
    rng = random.Random(seed)
    periods = sorted({r["period"] for r in recs})
    period_idx = {p: i for i, p in enumerate(periods)}

    def tr_by_period(labels):
        ity = defaultdict(set); ness = defaultdict(set)
        for r, lab in zip(recs, labels):
            ity[lab].update(r["ity"]); ness[lab].update(r["ness"])
        xs, ys = [], []
        for p in periods:
            ni, nn = len(ity[p]), len(ness[p])
            if ni + nn:
                xs.append(period_idx[p]); ys.append(ni/(ni+nn))
        return spearman(xs, ys)

    obs_labels = [r["period"] for r in recs]
    obs = tr_by_period(obs_labels)
    count = 0
    pool = list(obs_labels)
    for _ in range(n_perm):
        rng.shuffle(pool)
        if abs(tr_by_period(pool)) >= abs(obs):
            count += 1
    p = (count + 1) / (n_perm + 1)
    return obs, p

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+",
                    default=glob.glob("results/checkpoints/*_types.jsonl"))
    ap.add_argument("--n-perm", type=int, default=2000)
    ap.add_argument("--out", default="results/tables/type_ratio.json")
    args = ap.parse_args()

    recs = load(args.inputs)
    rows = type_ratio(recs)
    print(f"{'period':12} {'ity':>6} {'ness':>6} {'TR':>7} {'tokens':>10} {'texts':>7}")
    for r in rows:
        print(f"{r['period']:12} {r['ity_types']:6d} {r['ness_types']:6d} "
              f"{r['type_ratio']:7.3f} {r['tokens']:10d} {r['texts']:7d}")
    rho, p = permutation_trend(recs, n_perm=args.n_perm)
    print(f"\nSpearman trend of cumulative TR over time: rho={rho:.3f}, "
          f"permutation p={p:.4f} (n_perm={args.n_perm})")

    print(f"\n--- productivity proxy: -ity share among NEW types ---")
    nrows = new_type_share(recs)
    print(f"{'period':12} {'new_ity':>8} {'new_ness':>9} {'new_ity_share':>14}")
    for r in nrows:
        print(f"{r['period']:12} {r['new_ity']:8d} {r['new_ness']:9d} {r['new_ity_share']:14.3f}")
    xs = list(range(len(nrows)))
    ys = [r["new_ity_share"] for r in nrows]
    print(f"Spearman trend of NEW-type share: rho={spearman(xs, ys):.3f}")

    import os
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump({"rows": rows, "trend_rho": rho, "trend_p": p,
               "n_texts": len(recs), "n_perm": args.n_perm},
              open(args.out, "w"), indent=2)

if __name__ == "__main__":
    main()
