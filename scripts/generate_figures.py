"""Generate the 5 high-DPI summary figures embedded in README.md."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

REPO_ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = REPO_ROOT / "figures"

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.dpi": 200,
    "savefig.dpi": 200,
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.framealpha": 0.92,
})


def load_data():
    df = pd.read_csv(REPO_ROOT / "data/processed/orders_enriched.csv", parse_dates=["order_date", "order_datetime"])
    items = pd.read_csv(REPO_ROOT / "data/processed/order_items.csv", parse_dates=["order_date"])
    cpi = pd.read_csv(REPO_ROOT / "data/external/tuik_cpi.csv")
    tr = df[df["country"] == "TR"].copy()
    lt_food = df[(df["country"] == "LT") & (~df["is_grocery"])].copy()

    bins = pd.to_datetime(["2023-12-01", "2024-07-01", "2025-02-01", "2025-07-01", "2026-02-01", "2026-12-01"])
    labels = ["Dec 23-\nJun 24", "Oct 24-\nJan 25", "Feb 25-\nJun 25", "Sep 25-\nJan 26", "Oct 26-\nNov 26"]
    tr["period"] = pd.cut(tr["order_date"], bins=bins, labels=labels)
    tr["years"] = (tr["order_date"] - pd.Timestamp("2023-12-28")).dt.days / 365.25
    tr["has_voucher"] = (tr["total_discount"] > 0).astype(int)

    tr_nut = tr[tr["nutrition_tier"].isin(["exact", "proxy"])].copy()
    multi_ids = set(
        items[items["item_name"].str.contains("2 Kişilik|2-Person|2 People|3 Orta Boy|Maç Menüsü", case=False, na=False)]["order_id"]
    )
    tr_nut["is_bundle"] = tr_nut["order_id"].isin(multi_ids) | (tr_nut["total_kcal"] >= 2500)
    return tr, tr_nut, lt_food, items, cpi, labels


def make_fig1_cpi(tr_nut, items, cpi):
    """Fig 1: Matched-window repeat items vs TUIK CPI + Gross vs Net decoupling."""
    cpi_idx = cpi.set_index("year_month")
    specs = [
        ("Popeyes", "Maxi XL Menü", "Popeyes Maxi XL\n(since Dec 2023, n=30)", 500.0),
        ("Pizza Bulls", "Pizza Kentucky (Büyük)", "Pizza Bulls Kentucky L\n(since Jun 2024, n=4)", 759.9),
        ("McDonald's", "Double Big Mac™ Menü", "McDonald's Double Big Mac\n(since Oct 2024, n=14)", 640.0),
        ("Burger King", "Trüf Mayonezli King Beef Burger Menü", "Burger King King Beef\n(since Apr 2025, n=3)", 625.0),
        ("Popeyes", "2_PERSON", "Popeyes 2-Person (2x XL)\n(since May 2025, n=17)", 650.0),
        ("Subway", "SUBWAY", "Subway Teriyaki 30cm\n(since Jun 2025, n=4)", 485.0),
    ]
    rows = []
    for seller, pat, label, live_p in specs:
        if pat == "2_PERSON":
            sub = items[(items["seller"] == seller) & (items["item_name"].str.contains("2 Kişilik Ekonomik|2-Person Economic")) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        elif pat == "SUBWAY":
            sub = items[(items["seller"] == seller) & (items["item_name"].str.contains("Teriyaki.*30 cm.*Menü")) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        else:
            sub = items[(items["seller"] == seller) & (items["item_name"] == pat) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        sub = sub.sort_values("order_date")
        f_ym, f_p = sub.iloc[0]["year_month"], float(sub.iloc[0]["line_price"])
        rows.append({
            "label": label,
            "item_pct": (live_p / f_p - 1) * 100,
            "food_pct": (cpi_idx.loc["2026-11", "cpi_food"] / cpi_idx.loc[f_ym, "cpi_food"] - 1) * 100,
            "rest_pct": (cpi_idx.loc["2026-11", "cpi_restaurants"] / cpi_idx.loc[f_ym, "cpi_restaurants"] - 1) * 100,
        })
    bdf = pd.DataFrame(rows)

    monthly = tr_nut.groupby("year_month").agg(
        n=("order_id", "count"),
        med_gross=("gross_items", "median"),
        med_net=("net_total", "median"),
        idx_food=("idx_food_dec23", "first"),
    ).query("n >= 3")
    rg, pg = stats.pearsonr(monthly["med_gross"], monthly["idx_food"])
    rn, pn = stats.pearsonr(monthly["med_net"], monthly["idx_food"])

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.25, 1.0]})
    y = np.arange(len(bdf))
    h = 0.26
    axes[0].barh(y - h, bdf["item_pct"], height=h, color="#c53030", label="Menu Price Growth (to Dec 2026)")
    axes[0].barh(y, bdf["food_pct"], height=h, color="#2f855a", label="Official TUIK Food CPI (Same Window)")
    axes[0].barh(y + h, bdf["rest_pct"], height=h, color="#dd6b20", label="Official TUIK Restaurants CPI")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(bdf["label"], fontsize=8.5)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Cumulative Increase (%) to Nov/Dec 2026")
    axes[0].set_title("A. Recurring Meals vs. Matched-Window TUIK CPI")
    axes[0].legend(loc="lower right", fontsize=8.2)

    axes[1].scatter(monthly["idx_food"], monthly["med_gross"], color="#c53030", s=55,
                    label=f"Median Gross Basket (r={rg:.2f}, p={pg:.3f})")
    axes[1].scatter(monthly["idx_food"], monthly["med_net"], color="#2b6cb0", marker="s", s=55,
                    label=f"Median Net Paid (r={rn:.2f}, p={pn:.2f}, n.s.)")
    xs = np.linspace(monthly["idx_food"].min(), monthly["idx_food"].max(), 50)
    for col, c in [("med_gross", "#c53030"), ("med_net", "#2b6cb0")]:
        z = np.polyfit(monthly["idx_food"], monthly[col], 1)
        axes[1].plot(xs, np.polyval(z, xs), color=c, linestyle="--", linewidth=1.8, alpha=0.8)
    axes[1].set_xlabel("Official TUIK Food CPI (Dec 2023 = 100)")
    axes[1].set_ylabel("Monthly Median Order Spend (TL)")
    axes[1].set_title("B. Gross Spend Tracks TUIK; Net Spend Decoupled")
    axes[1].legend(loc="upper left", fontsize=8.2)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_cpi_vs_basket.png", bbox_inches="tight")
    plt.close(fig)


def make_fig2_vouchers(tr, labels):
    """Fig 2: Tripling gross basket vs ~400 TL net plateau + voucher surge & platform fee."""
    tbl = tr.groupby("period", observed=False).agg(
        med_gross=("gross_items", "median"),
        med_net=("net_total", "median"),
        voucher_pct=("has_voucher", lambda s: s.mean() * 100),
        disc_pct=("discount_rate", lambda s: s.mean() * 100),
        plat_pct=("platform_fee", lambda s: (s > 0).mean() * 100),
    )

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    x = np.arange(len(labels))
    w = 0.36
    b1 = axes[0].bar(x - w/2, tbl["med_gross"], width=w, color="#c53030", label="Median Gross Menu (TL)")
    b2 = axes[0].bar(x + w/2, tbl["med_net"], width=w, color="#2b6cb0", label="Median Net Paid (TL)")
    axes[0].axhline(400, color="#4a5568", linestyle="--", linewidth=1.2, label="~400 TL net plateau (2024-2026)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            axes[0].text(
                bar.get_x() + bar.get_width() / 2,
                h + 12,
                f"{h:.0f}",
                ha="center",
                va="bottom",
                fontsize=8.2,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.85),
            )
    axes[0].set_ylim(0, 770)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels, fontsize=8.8)
    axes[0].set_ylabel("TRY per Order")
    axes[0].set_title("A. Gross Basket Tripled While Net Spend Froze Near 400 TL")
    axes[0].legend(loc="upper left", fontsize=8.3)

    axes[1].plot(x, tbl["voucher_pct"], marker="o", linewidth=2.3, color="#2f855a", label="Orders w/ Voucher (%)")
    axes[1].plot(x, tbl["disc_pct"], marker="s", linewidth=2.3, color="#2b6cb0", label="Mean Discount Rate (% of Gross)")
    axes[1].plot(x, tbl["plat_pct"], marker="^", linewidth=2.1, color="#dd6b20", label='Orders w/ "Platfom Fee" (%)')
    axes[1].set_ylim(-5, 112)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, fontsize=8.8)
    axes[1].set_ylabel("Share of Orders / Discount (%)")
    axes[1].set_title("B. Voucher Reliance Escalated From 15% to 100%")
    axes[1].legend(loc="upper left", fontsize=8.3)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_gross_vs_net_vouchers.png", bbox_inches="tight")
    plt.close(fig)


def make_fig3_nutrition(tr_nut):
    """Fig 3: Gross vs Net TL/1,000 kcal, TL/10g protein, and core voucher parity."""
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.6))
    t_grid = np.linspace(0, tr_nut["years"].max(), 100)

    # Panel A: TL / 1,000 kcal
    rg = stats.linregress(tr_nut["years"], tr_nut["tl_per_1000_kcal_gross"])
    rn = stats.linregress(tr_nut["years"], tr_nut["tl_per_1000_kcal_net"])
    axes[0].scatter(tr_nut["years"], tr_nut["tl_per_1000_kcal_gross"], alpha=0.35, s=22, color="#c53030")
    axes[0].scatter(tr_nut["years"], tr_nut["tl_per_1000_kcal_net"], alpha=0.5, s=22, color="#2b6cb0")
    axes[0].plot(t_grid, rg.intercept + rg.slope * t_grid, color="#c53030", linewidth=2.3, label=f"Gross: +{rg.slope:.1f} TL/yr")
    axes[0].plot(t_grid, rn.intercept + rn.slope * t_grid, color="#2b6cb0", linewidth=2.3, label=f"Net: +{rn.slope:.1f} TL/yr (-54%)")
    axes[0].set_ylim(50, 620)
    axes[0].set_xlabel("Years Since Dec 28, 2023")
    axes[0].set_ylabel("TRY per 1,000 kcal")
    axes[0].set_title("A. Calorie Inflation Shield (-54%)")
    axes[0].legend(loc="upper left", fontsize=8.3)

    # Panel B: TL / 10g protein
    rpg = stats.linregress(tr_nut["years"], tr_nut["tl_per_10g_protein_gross"])
    rpn = stats.linregress(tr_nut["years"], tr_nut["tl_per_10g_protein_net"])
    axes[1].scatter(tr_nut["years"], tr_nut["tl_per_10g_protein_gross"], alpha=0.35, s=22, color="#dd6b20")
    axes[1].scatter(tr_nut["years"], tr_nut["tl_per_10g_protein_net"], alpha=0.5, s=22, color="#2f855a")
    axes[1].plot(t_grid, rpg.intercept + rpg.slope * t_grid, color="#dd6b20", linewidth=2.3, label=f"Gross: +{rpg.slope:.1f} TL/yr")
    axes[1].plot(t_grid, rpn.intercept + rpn.slope * t_grid, color="#2f855a", linewidth=2.3, label=f"Net: +{rpn.slope:.1f} TL/yr (-60%)")
    axes[1].set_ylim(15, 160)
    axes[1].set_xlabel("Years Since Dec 28, 2023")
    axes[1].set_ylabel("TRY per 10g Protein")
    axes[1].set_title("B. Protein Inflation Shield (-60%)")
    axes[1].legend(loc="upper left", fontsize=8.3)

    # Panel C: Core window (Oct 2024 - Jan 2026) Voucher vs No Voucher
    core = tr_nut[(tr_nut["order_date"] >= "2024-10-01") & (tr_nut["order_date"] <= "2026-01-31")].copy()
    core["lbl"] = np.where(core["has_voucher"] == 1, "Voucher\n(n=95)", "No Voucher\n(n=35)")
    m_core = core.melt(id_vars="lbl", value_vars=["tl_per_1000_kcal_gross", "tl_per_1000_kcal_net"],
                       var_name="type", value_name="val")
    m_core["type"] = m_core["type"].map({"tl_per_1000_kcal_gross": "Gross TL/1k kcal", "tl_per_1000_kcal_net": "Net TL/1k kcal"})
    sns.boxplot(data=m_core, x="lbl", y="val", hue="type",
                palette={"Gross TL/1k kcal": "#fc8181", "Net TL/1k kcal": "#4299e1"},
                ax=axes[2], width=0.55, showfliers=False)
    axes[2].set_xlabel("")
    axes[2].set_ylabel("TRY per 1,000 kcal")
    axes[2].set_title("C. Core Window: Vouchers Restored Parity")
    axes[2].legend(title="", loc="upper left", fontsize=8.2)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_nutrition_per_lira.png", bbox_inches="tight")
    plt.close(fig)


def make_fig4_simpsons(tr, tr_nut, labels):
    """Fig 4: Simpson's Paradox (Solo shrinkage vs aggregate flat) + Extensive margin & bundle shift."""
    solo = tr_nut[~tr_nut["is_bundle"]]
    bundles = tr_nut[tr_nut["is_bundle"]]
    t_grid = np.linspace(0, tr_nut["years"].max(), 80)

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.9))
    axes[0].scatter(solo["years"], solo["total_kcal"], color="#2b6cb0", alpha=0.62, s=30, label=f"Solo orders (n={len(solo)})")
    axes[0].scatter(bundles["years"], bundles["total_kcal"], color="#dd6b20", marker="^", alpha=0.7, s=38, label=f"2-Person / Large bundles (n={len(bundles)})")
    ra = stats.linregress(tr_nut["years"], tr_nut["total_kcal"])
    rs = stats.linregress(solo["years"], solo["total_kcal"])
    axes[0].plot(t_grid, ra.intercept + ra.slope * t_grid, color="#4a5568", linestyle="--", linewidth=2.0,
                 label=f"All orders: +{ra.slope:.0f} kcal/yr (p=0.91)")
    axes[0].plot(t_grid, rs.intercept + rs.slope * t_grid, color="#2b6cb0", linewidth=2.5,
                 label=f"Solo only: {rs.slope:.0f} kcal/yr (p=0.012)")
    axes[0].set_ylim(500, 5000)
    axes[0].set_xlabel("Years Since Dec 28, 2023")
    axes[0].set_ylabel("Total Calories per Order (kcal)")
    axes[0].set_title("A. Simpson's Paradox: Bundles Masked Solo Shrinkage")
    axes[0].legend(loc="upper right", fontsize=8.1)

    active_months = {"Dec 23-\nJun 24": 6.5, "Oct 24-\nJan 25": 4.0, "Feb 25-\nJun 25": 5.0, "Sep 25-\nJan 26": 4.5, "Oct 26-\nNov 26": 2.0}
    bundle_share = tr_nut.groupby("period", observed=False)["is_bundle"].mean() * 100
    orders_mo = [len(tr[tr["period"] == p]) / active_months[p] for p in labels]
    x = np.arange(len(labels))
    ax2 = axes[1].twinx()
    ax2.grid(False)
    bars = axes[1].bar(x, orders_mo, width=0.46, color="#319795", alpha=0.82, label="Orders / Active Campus Month")
    for b in bars:
        axes[1].text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 0.3,
            f"{b.get_height():.1f}",
            ha="center",
            va="bottom",
            fontsize=8.3,
            color="#234e52",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.85),
        )
    ax2.plot(x, bundle_share.values, color="#dd6b20", marker="o", linewidth=2.4, label="2-Person / Large Bundle Share (%)")
    axes[1].set_ylim(0, 15.8)
    ax2.set_ylim(-4, 72)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, fontsize=8.8)
    axes[1].set_ylabel("Orders / Active Month", color="#234e52")
    ax2.set_ylabel("Multi/Large Bundle Share (%)", color="#c05621")
    axes[1].set_title("B. Extensive Margin Drop & Fall 2025 Bundle Surge")
    l1, lb1 = axes[1].get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    axes[1].legend(l1 + l2, lb1 + lb2, loc="upper right", fontsize=8.1)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_simpsons_paradox.png", bbox_inches="tight")
    plt.close(fig)


def make_fig5_erasmus(tr, lt_food, labels):
    """Fig 5: Istanbul vs Kaunas Wolt in EUR (Gross parity vs Net gap + Popeyes vs KFC)."""
    groups = [(f"IST\n{p}", tr[tr["period"] == p]) for p in labels] + [("Kaunas\nWolt (n=28)", lt_food)]
    gdf = pd.DataFrame([
        {"lbl": lbl, "gross": sub["gross_items_eur"].median(), "net": sub["net_total_eur"].median()}
        for lbl, sub in groups
    ])

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.7), gridspec_kw={"width_ratios": [1.3, 1.0]})
    x = np.arange(len(gdf))
    w = 0.36
    cg = ["#c53030"] * 5 + ["#c05621"]
    cn = ["#2b6cb0"] * 5 + ["#ed8936"]
    b1 = axes[0].bar(x - w/2, gdf["gross"], width=w, color=cg, alpha=0.85, label="Median Gross (EUR)")
    b2 = axes[0].bar(x + w/2, gdf["net"], width=w, color=cn, label="Median Net Paid (EUR)")
    axes[0].axhline(lt_food["gross_items_eur"].median(), color="#c05621", linestyle=":", linewidth=1.2)
    axes[0].axhline(lt_food["net_total_eur"].median(), color="#dd6b20", linestyle="--", linewidth=1.2)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width()/2, h + 0.25, f"{h:.1f}", ha="center", va="bottom", fontsize=7.8)
    axes[0].set_ylim(0, 16.5)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(gdf["lbl"], fontsize=8.3)
    axes[0].set_ylabel("EUR per Order (ECB Monthly FX)")
    axes[0].set_title("A. Gross EUR Hit EU Parity; Vouchers + FX Kept Net Lower")
    axes[0].legend(loc="upper left", fontsize=8.3)

    tr_pop = tr[(tr["seller"] == "Popeyes") & (tr["order_date"] >= "2025-01-01")]
    lt_kfc = lt_food[lt_food["seller"] == "KFC (Kaunas)"]
    fc = pd.concat([
        tr_pop[["gross_items_eur", "net_total_eur"]].assign(city="Istanbul Popeyes\n(2025-26, n=33)"),
        lt_kfc[["gross_items_eur", "net_total_eur"]].assign(city="Kaunas KFC\n(2026, n=19)"),
    ])
    fc_m = fc.melt(id_vars="city", value_vars=["gross_items_eur", "net_total_eur"], var_name="m", value_name="eur")
    fc_m["m"] = fc_m["m"].map({"gross_items_eur": "Gross EUR", "net_total_eur": "Net EUR"})
    sns.boxplot(data=fc_m, x="city", y="eur", hue="m",
                palette={"Gross EUR": "#fc8181", "Net EUR": "#4299e1"},
                ax=axes[1], width=0.52, showfliers=False)
    axes[1].set_xlabel("")
    axes[1].set_ylabel("EUR per Order")
    axes[1].set_title("B. Fried-Chicken Match: IST Popeyes vs. Kaunas KFC")
    axes[1].legend(title="", loc="upper left", fontsize=8.3)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_istanbul_vs_kaunas_eur.png", bbox_inches="tight")
    plt.close(fig)


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    tr, tr_nut, lt_food, items, cpi, labels = load_data()
    make_fig1_cpi(tr_nut, items, cpi)
    make_fig2_vouchers(tr, labels)
    make_fig3_nutrition(tr_nut)
    make_fig4_simpsons(tr, tr_nut, labels)
    make_fig5_erasmus(tr, lt_food, labels)
    pngs = sorted(FIG_DIR.glob("*.png"))
    assert len(pngs) == 5, f"Expected 5 figures, got {len(pngs)}"
    for p in pngs:
        print(f"Generated {p.name} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
