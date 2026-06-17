"""figures.py — regenerate the historical trend figure from the extracted data."""
import glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from typeratio import load, type_ratio, new_type_share

ITY_C, NESS_C = "#1F4E79", "#C55A11"

def main(inputs=None, out="results/figures/ity_share_trend.png"):
    inputs = inputs or glob.glob("results/run2/*_types.jsonl") + glob.glob("results/run2/*_sampled.jsonl")
    recs = load(inputs)
    cum = type_ratio(recs)
    new = new_type_share(recs)
    # drop tiny end-bins (<30 texts) from the visual to avoid noise
    cum = [r for r in cum if r["texts"] >= 30]
    keepp = {r["period"] for r in cum}
    new = [r for r in new if r["period"] in keepp]
    periods = [r["period"] for r in cum]
    x = range(len(periods))

    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.axhline(0.5, ls=":", color="#999", lw=1)
    ax.text(0.02, 0.505, "parity (equal shares)", transform=ax.get_yaxis_transform(),
            color="#777", fontsize=9, va="bottom")
    ax.plot(x, [r["type_ratio"] for r in cum], "-o", color=ITY_C, lw=2.4,
            label="cumulative type ratio")
    ax.plot(x, [r["new_ity_share"] for r in new], "--s", color="#C0504D", lw=2,
            label="-ity share of NEW types (productivity proxy)")
    ax.set_xticks(list(x)); ax.set_xticklabels(periods, rotation=20)
    ax.set_ylim(0.25, 0.65)
    ax.set_ylabel("share that is $-ity$  (vs $-ness$)")
    ax.set_title("On open data (EEBO + ECCO), $-ity$ does NOT overtake $-ness$, 1500–1800\n"
                 "both measures stay near 0.45; the dramatic register-specific curve washes out when registers are pooled",
                 fontsize=11)
    ax.legend(loc="upper right", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=.25)
    for xi, r in zip(x, cum):
        ax.annotate(f"{r['type_ratio']:.2f}", (xi, r["type_ratio"]),
                    textcoords="offset points", xytext=(0, 8), ha="center",
                    fontsize=8, color=ITY_C)
    plt.tight_layout()
    import os; os.makedirs(os.path.dirname(out), exist_ok=True)
    plt.savefig(out, dpi=150)
    print("saved", out, "| periods:", periods)

if __name__ == "__main__":
    main()
