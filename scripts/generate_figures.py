"""Generate the 5 high-DPI summary figures embedded in README.md (shared logic via analysis_utils)."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
FIG_DIR = REPO_ROOT / "figures"
sys.path.insert(0, str(SCRIPT_DIR))

from analysis_utils import (
    PERIOD_LABELS,
    PERIOD_LABELS_PLOT,
    detrended_pearson,
    load_project_tables,
    ols_with_chain_fe,
    period_activity_table,
)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.dpi": 200,
    "savefig.dpi": 200,
    "font.size": 9.8,
    "axes.titlesize": 11.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.8,
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.framealpha": 0.93,
})


def plot_ols_with_ci(ax, x, y, color, label):
    x, y = np.asarray(x, float), np.asarray(y, float)
    res = stats.linregress(x, y)
    xg = np.linspace(x.min(), x.max(), 80)
    yg = res.intercept + res.slope * xg
    n = len(x)
    resid = y - (res.intercept + res.slope * x)
    s_err = np.sqrt((resid @ resid) / (n - 2))
    t_crit = stats.t.ppf(0.975, n - 2)
    se_line = s_err * np.sqrt(1.0 / n + (xg - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    ax.plot(xg, yg, color=color, linewidth=2.2, label=label)
    ax.fill_between(xg, yg - t_crit * se_line, yg + t_crit * se_line, color=color, alpha=0.14)
    return res


def make_fig1_cpi(tr_nut, items, cpi):
    """Fig 1: Repeat-item menu tracker vs matched-window TUIK CPI + detrended monthly correlation."""
    cpi_idx = cpi.set_index("year_month")
    specs = [
        ("Popeyes", "MAXI_XL", "Popeyes Maxi XL\n(Dec 2023, 29 ord.)", 500.0, True),
        ("Pizza Bulls", "Pizza Kentucky (Büyük)", "Pizza Bulls Kentucky L\n(Jun 2024, 4 ord.)", 759.9, True),
        ("McDonald's", "Double Big Mac™ Menü", "McDonald's Double Big Mac\n(Oct 2024, 14 ord.)", 640.0, True),
        ("Burger King", "Trüf Mayonezli King Beef Burger Menü", "Burger King King Beef\n(Apr 2025, 3 ord.)", 625.0, True),
        ("Popeyes", "2_PERSON", "Popeyes 2-Person (2x XL)*\n(May 2025, 17 ord., restructured)", 650.0, False),
        ("Subway", "SUBWAY", "Subway Teriyaki 30cm\n(Jun 2025, 4 ord.)", 485.0, True),
    ]
    rows = []
    for seller, pat, label, live_p, exact in specs:
        if pat == "MAXI_XL":
            sub = items[(items["seller"] == seller) & (items["item_name"].str.contains("^Maxi XL Men", case=False, na=False)) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        elif pat == "2_PERSON":
            sub = items[(items["seller"] == seller) & (items["item_name"].str.contains("2 Kişilik Ekonomik|2-Person Economic")) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        elif pat == "SUBWAY":
            sub = items[(items["seller"] == seller) & (items["item_name"].str.contains("Teriyaki.*30 cm.*Menü")) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        else:
            sub = items[(items["seller"] == seller) & (items["item_name"] == pat) & (~items["is_subitem"]) & (items["line_price"] > 0)]
        sub = sub.sort_values("order_date")
        f_ym = sub.iloc[0]["year_month"]
        f_unit_p = float(sub.iloc[0]["line_price"] / sub.iloc[0]["qty"])
        rows.append({
            "label": label,
            "item_pct": (live_p / f_unit_p - 1) * 100,
            "food_pct": (cpi_idx.loc["2026-11", "cpi_food"] / cpi_idx.loc[f_ym, "cpi_food"] - 1) * 100,
            "rest_pct": (cpi_idx.loc["2026-11", "cpi_restaurants"] / cpi_idx.loc[f_ym, "cpi_restaurants"] - 1) * 100,
            "exact": exact,
        })
    bdf = pd.DataFrame(rows)

    m = tr_nut.groupby("year_month").agg(
        n=("order_id", "count"),
        med_tl1k_g=("tl_per_1000_kcal_gross", "median"),
        med_tl1k_n=("tl_per_1000_kcal_net", "median"),
        idx_food=("idx_food_dec23", "first"),
    ).query("n >= 3").reset_index()
    m["t_idx"] = (pd.to_datetime(m["year_month"] + "-01") - pd.Timestamp("2023-12-01")).dt.days / 30.4375
    rg, pg = stats.pearsonr(m["med_tl1k_g"], m["idx_food"])
    rg_d, pg_d = detrended_pearson(m["t_idx"], m["med_tl1k_g"], m["idx_food"])
    rn, pn = stats.pearsonr(m["med_tl1k_n"], m["idx_food"])
    rn_d, pn_d = detrended_pearson(m["t_idx"], m["med_tl1k_n"], m["idx_food"])

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4), gridspec_kw={"width_ratios": [1.3, 1.0]})
    y = np.arange(len(bdf))
    h = 0.26
    bars_item = axes[0].barh(y - h, bdf["item_pct"], height=h, color="#c53030", label="Menu Price Growth (to Dec 3, 2026)")
    for idx, b in enumerate(bars_item):
        if not bdf.iloc[idx]["exact"]:
            b.set_hatch("//")
            b.set_edgecolor("white")
    axes[0].barh(y, bdf["food_pct"], height=h, color="#2f855a", label="Official TUIK Food CPI (Same Window)")
    axes[0].barh(y + h, bdf["rest_pct"], height=h, color="#dd6b20", label="Official TUIK Restaurants CPI")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(bdf["label"], fontsize=8.3)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Cumulative Increase (%) from First Receipt to Nov/Dec 2026")
    axes[0].set_title("A. Repeat-Item Menu Tracker vs. Official TUIK CPI")
    axes[0].legend(loc="lower right", fontsize=8.0)
    axes[0].text(0.01, -0.15, "*Hatched bar: combo restructured (nuggets reduced; XL sandwich +35 TL surcharge).",
                 transform=axes[0].transAxes, fontsize=7.6, color="#4a5568")

    axes[1].scatter(m["idx_food"], m["med_tl1k_g"], color="#c53030", s=55)
    axes[1].scatter(m["idx_food"], m["med_tl1k_n"], color="#2b6cb0", marker="s", s=55)
    plot_ols_with_ci(axes[1], m["idx_food"], m["med_tl1k_g"], "#c53030",
                     f"Gross TL/1k kcal (raw r={rg:.2f}; detrended r={rg_d:.2f}, p={pg_d:.3f})")
    plot_ols_with_ci(axes[1], m["idx_food"], m["med_tl1k_n"], "#2b6cb0",
                     f"Net TL/1k kcal (raw r={rn:.2f}; detrended r={rn_d:.2f}, p={pn_d:.2f})")
    axes[1].set_xlabel("Official TUIK Food CPI (Dec 2023 = 100)")
    axes[1].set_ylabel("Monthly Median TRY per 1,000 kcal (k=15 mos, n>=3)")
    axes[1].set_title("B. Calorie-Normalized Gross Tracks TUIK Even Detrended")
    axes[1].legend(loc="upper left", fontsize=7.8)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_cpi_vs_basket.png", bbox_inches="tight")
    plt.close(fig)


def make_fig2_vouchers(tr):
    """Fig 2: Gross basket vs ~400 TL net spend plateau + voucher surge & platform fee (with n labels)."""
    tbl = tr.groupby("period", observed=False).agg(
        n=("order_id", "count"),
        med_gross=("gross_items", "median"),
        med_net=("net_total", "median"),
        voucher_pct=("has_voucher", lambda s: s.mean() * 100),
        disc_pct=("discount_rate", lambda s: s.mean() * 100),
        plat_pct=("platform_fee", lambda s: (s > 0).mean() * 100),
    )
    xlabels = [f"{lbl}\n(n={int(tbl.loc[p, 'n'])})" for p, lbl in zip(PERIOD_LABELS, PERIOD_LABELS_PLOT)]

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.9))
    x = np.arange(len(PERIOD_LABELS))
    w = 0.36
    b1 = axes[0].bar(x - w/2, tbl["med_gross"], width=w, color="#c53030", label="Median Gross Menu (TL)")
    b2 = axes[0].bar(x + w/2, tbl["med_net"], width=w, color="#2b6cb0", label="Median Net Paid (TL)")
    axes[0].axhline(400, color="#4a5568", linestyle="--", linewidth=1.2, label="~400 TL net plateau (Oct 2024-Nov 2026)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            axes[0].text(
                bar.get_x() + bar.get_width() / 2, h + 12, f"{h:.0f}",
                ha="center", va="bottom", fontsize=8.2,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.85),
            )
    axes[0].set_ylim(0, 780)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(xlabels, fontsize=8.4)
    axes[0].set_ylabel("TRY per Order")
    axes[0].set_title("A. Gross Basket Tripled While Net Spend Plateaued (~400 TL)")
    axes[0].legend(loc="upper left", fontsize=8.2)

    axes[1].plot(x, tbl["voucher_pct"], marker="o", linewidth=2.3, color="#2f855a", label="Orders w/ Voucher (%)")
    axes[1].plot(x, tbl["disc_pct"], marker="s", linewidth=2.3, color="#2b6cb0", label="Mean Discount Rate (% of Gross)")
    axes[1].plot(x, tbl["plat_pct"], marker="^", linewidth=2.1, color="#dd6b20", label='Orders w/ "Platfom Fee" (%)')
    axes[1].set_ylim(-5, 114)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(xlabels, fontsize=8.4)
    axes[1].set_ylabel("Share of Orders / Discount (%)")
    axes[1].set_title("B. Voucher Use Escalated From 15% to 100%")
    axes[1].legend(loc="upper left", fontsize=8.2)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_gross_vs_net_vouchers.png", bbox_inches="tight")
    plt.close(fig)


def make_fig3_nutrition(tr_nut):
    """Fig 3: Gross vs Net calorie/protein inflation (OLS + Chain FE) and within-Popeyes voucher association."""
    fe_cg = ols_with_chain_fe(tr_nut, "tl_per_1000_kcal_gross", "years")
    fe_cn = ols_with_chain_fe(tr_nut, "tl_per_1000_kcal_net", "years")
    fe_pg = ols_with_chain_fe(tr_nut, "tl_per_10g_protein_gross", "years")
    fe_pn = ols_with_chain_fe(tr_nut, "tl_per_10g_protein_net", "years")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.7))

    # Panel A: TL / 1,000 kcal
    axes[0].scatter(tr_nut["years"], tr_nut["tl_per_1000_kcal_gross"], alpha=0.35, s=22, color="#c53030")
    axes[0].scatter(tr_nut["years"], tr_nut["tl_per_1000_kcal_net"], alpha=0.5, s=22, color="#2b6cb0")
    rg = plot_ols_with_ci(axes[0], tr_nut["years"], tr_nut["tl_per_1000_kcal_gross"], "#c53030",
                          f"Gross: +{rg_val(tr_nut, 'tl_per_1000_kcal_gross'):.1f}/yr (Chain FE +{fe_cg['years']['coef']:.1f})")
    rn = plot_ols_with_ci(axes[0], tr_nut["years"], tr_nut["tl_per_1000_kcal_net"], "#2b6cb0",
                          f"Net: +{rg_val(tr_nut, 'tl_per_1000_kcal_net'):.1f}/yr (Chain FE +{fe_cn['years']['coef']:.1f})")
    axes[0].set_ylim(50, 620)
    axes[0].set_xlabel("Years Since Dec 28, 2023 (n=146 mapped TR)")
    axes[0].set_ylabel("TRY per 1,000 kcal")
    axes[0].set_title("A. Calorie Cost: Raw OLS Lines (Chain FE in Legend)")
    axes[0].legend(loc="upper left", fontsize=7.9)

    # Panel B: TL / 10g protein
    axes[1].scatter(tr_nut["years"], tr_nut["tl_per_10g_protein_gross"], alpha=0.35, s=22, color="#dd6b20")
    axes[1].scatter(tr_nut["years"], tr_nut["tl_per_10g_protein_net"], alpha=0.5, s=22, color="#2f855a")
    plot_ols_with_ci(axes[1], tr_nut["years"], tr_nut["tl_per_10g_protein_gross"], "#dd6b20",
                     f"Gross: +{rg_val(tr_nut, 'tl_per_10g_protein_gross'):.1f}/yr (Chain FE +{fe_pg['years']['coef']:.1f})")
    plot_ols_with_ci(axes[1], tr_nut["years"], tr_nut["tl_per_10g_protein_net"], "#2f855a",
                     f"Net: +{rg_val(tr_nut, 'tl_per_10g_protein_net'):.1f}/yr (Chain FE +{fe_pn['years']['coef']:.1f})")
    axes[1].set_ylim(15, 160)
    axes[1].set_xlabel("Years Since Dec 28, 2023 (n=146 mapped TR)")
    axes[1].set_ylabel("TRY per 10g Protein")
    axes[1].set_title("B. Protein Cost: Raw OLS Lines (Chain FE in Legend)")
    axes[1].legend(loc="upper left", fontsize=7.9)

    # Panel C: Within-Popeyes core window (eliminates chain confounding!)
    pop = tr_nut[(tr_nut["order_date"] >= "2024-10-01") & (tr_nut["order_date"] <= "2026-01-31") & (tr_nut["seller"] == "Popeyes")].copy()
    n_v = int((pop["has_voucher"] == 1).sum())
    n_nv = int((pop["has_voucher"] == 0).sum())
    pop["lbl"] = np.where(pop["has_voucher"] == 1, f"Popeyes Voucher\n(n={n_v})", f"Popeyes No Voucher\n(n={n_nv})")
    m_pop = pop.melt(id_vars="lbl", value_vars=["tl_per_1000_kcal_gross", "tl_per_1000_kcal_net"], var_name="type", value_name="val")
    m_pop["type"] = m_pop["type"].map({"tl_per_1000_kcal_gross": "Gross TL/1k kcal", "tl_per_1000_kcal_net": "Net TL/1k kcal"})
    sns.boxplot(data=m_pop, x="lbl", y="val", hue="type",
                palette={"Gross TL/1k kcal": "#fc8181", "Net TL/1k kcal": "#4299e1"},
                ax=axes[2], width=0.55, showfliers=False)
    axes[2].set_ylim(0, 310)
    axes[2].set_xlabel("Core Window: Oct 2024 - Jan 2026 (Same Chain)")
    axes[2].set_ylabel("TRY per 1,000 kcal")
    axes[2].set_title("C. Within-Popeyes Voucher Association (p=0.0014)")
    axes[2].legend(title="", loc="lower right", fontsize=8.0)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_nutrition_per_lira.png", bbox_inches="tight")
    plt.close(fig)


def rg_val(df, col):
    return stats.linregress(df["years"], df[col]).slope


def make_fig4_robustness(tr, tr_nut):
    """Fig 4: Honest Null on Meal Size & Protein Density (non-outcome solo + Chain FE) + Order Frequency."""
    solo = tr_nut[~tr_nut["is_multi_bundle"]]
    multi = tr_nut[tr_nut["is_multi_bundle"]]
    fe_solo_k = ols_with_chain_fe(solo, "total_kcal", "years")
    fe_all_p = ols_with_chain_fe(tr_nut, "protein_per_1000_kcal", "years")

    fig, axes = plt.subplots(1, 2, figsize=(13.6, 4.9))
    axes[0].scatter(solo["years"], solo["total_kcal"], color="#2b6cb0", alpha=0.58, s=28, label=f"Solo orders (non-outcome def, n={len(solo)})")
    axes[0].scatter(multi["years"], multi["total_kcal"], color="#dd6b20", marker="^", alpha=0.7, s=36, label=f"Multi-person / multi-item (n={len(multi)})")
    plot_ols_with_ci(axes[0], solo["years"], solo["total_kcal"], "#2b6cb0",
                     f"Solo raw OLS: {rg_val(solo, 'total_kcal'):.0f} kcal/yr (p=0.10; Chain FE p={fe_solo_k['years']['p']:.2f}, n.s.)")
    axes[0].set_ylim(400, 6800)
    axes[0].set_xlabel("Years Since Dec 28, 2023")
    axes[0].set_ylabel("Total Calories per Order (kcal)")
    axes[0].set_title("A. Meal Calories: No Significant Shrinkage Once Chain Controlled")
    axes[0].legend(loc="upper right", fontsize=7.9)

    act = period_activity_table(tr)
    xlabels = [f"{lbl}\n(n={int(r.orders)}, {int(r.calendar_months)}m)" for lbl, r in zip(PERIOD_LABELS_PLOT, act.itertuples())]
    x = np.arange(len(act))
    w = 0.36
    b1 = axes[1].bar(x - w/2, act["orders_per_cal_mo"], width=w, color="#319795", alpha=0.85, label="Orders / Active Calendar Month")
    b2 = axes[1].bar(x + w/2, act["orders_per_span_mo"], width=w, color="#805ad5", alpha=0.78, label="Orders / Exact Observed Span (mo)")
    for bars in (b1, b2):
        for b in bars:
            h = b.get_height()
            axes[1].text(b.get_x() + b.get_width()/2, h + 0.3, f"{h:.1f}", ha="center", va="bottom", fontsize=7.8)
    axes[1].set_ylim(0, 16.5)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(xlabels, fontsize=8.1)
    axes[1].set_ylabel("Orders per Month")
    axes[1].set_title(f"B. Ordering Frequency Dropped; Protein Density Flat (HC3 p={fe_all_p['years']['p']:.2f})")
    axes[1].legend(loc="upper right", fontsize=8.0)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_meal_size_and_frequency.png", bbox_inches="tight")
    plt.close(fig)


def make_fig5_erasmus(tr, lt_food):
    """Fig 5: Istanbul vs Kaunas Wolt EUR (zero-based y-axes, explicit n, honest pooled gross & net)."""
    groups = [(f"IST\n{lbl}\n(n={len(tr[tr['period']==p])})", tr[tr["period"] == p]) for p, lbl in zip(PERIOD_LABELS, PERIOD_LABELS_PLOT)]
    groups.append((f"Kaunas\nWolt\n(n={len(lt_food)})", lt_food))
    gdf = pd.DataFrame([
        {"lbl": lbl, "gross": sub["gross_items_eur"].median(), "net": sub["net_total_eur"].median()}
        for lbl, sub in groups
    ])

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.9), gridspec_kw={"width_ratios": [1.35, 1.0]})
    x = np.arange(len(gdf))
    w = 0.36
    cg = ["#c53030"] * 5 + ["#c05621"]
    cn = ["#2b6cb0"] * 5 + ["#ed8936"]
    b1 = axes[0].bar(x - w/2, gdf["gross"], width=w, color=cg, alpha=0.85, label="Median Gross Order (EUR)")
    b2 = axes[0].bar(x + w/2, gdf["net"], width=w, color=cn, label="Median Net Paid (EUR)")
    axes[0].axhline(lt_food["gross_items_eur"].median(), color="#c05621", linestyle=":", linewidth=1.2)
    axes[0].axhline(lt_food["net_total_eur"].median(), color="#dd6b20", linestyle="--", linewidth=1.2)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width()/2, h + 0.25, f"{h:.1f}", ha="center", va="bottom", fontsize=7.8)
    axes[0].set_ylim(0, 16.5)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(gdf["lbl"], fontsize=8.0)
    axes[0].set_ylabel("Median EUR per Order (ECB Monthly FX)")
    axes[0].set_title("A. Pooled 2025-26 IST Lower on Both Gross (p=0.034) & Net (p=0.0001)")
    axes[0].legend(loc="upper left", fontsize=8.1)

    tr_pop = tr[(tr["seller"] == "Popeyes") & (tr["order_date"] >= "2025-01-01")]
    lt_kfc = lt_food[lt_food["seller"] == "KFC (Kaunas)"]
    fc = pd.concat([
        tr_pop[["gross_items_eur", "net_total_eur"]].assign(city=f"Istanbul Popeyes\n(2025-26, n={len(tr_pop)})"),
        lt_kfc[["gross_items_eur", "net_total_eur"]].assign(city=f"Kaunas KFC*\n(Jan-Jun 2026, n={len(lt_kfc)})"),
    ])
    fc_m = fc.melt(id_vars="city", value_vars=["gross_items_eur", "net_total_eur"], var_name="m", value_name="eur")
    fc_m["m"] = fc_m["m"].map({"gross_items_eur": "Gross EUR", "net_total_eur": "Net EUR"})
    sns.boxplot(data=fc_m, x="city", y="eur", hue="m",
                palette={"Gross EUR": "#fc8181", "Net EUR": "#4299e1"},
                ax=axes[1], width=0.52, showfliers=False)
    axes[1].set_ylim(0, 20.5)
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Order Total in EUR (Unnormalized Basket)")
    axes[1].set_title("B. Fried-Chicken Orders: IST Popeyes vs. Kaunas KFC")
    axes[1].legend(title="", loc="upper left", fontsize=8.1)
    axes[1].text(0.01, -0.15, "*Unnormalized order totals; Kaunas KFC includes multi-person bundles (LT-019, LT-030).",
                 transform=axes[1].transAxes, fontsize=7.5, color="#4a5568")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_istanbul_vs_kaunas_eur.png", bbox_inches="tight")
    plt.close(fig)


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    # Remove superseded Simpson's Paradox figure if present
    old_fig4 = FIG_DIR / "fig4_simpsons_paradox.png"
    if old_fig4.exists():
        old_fig4.unlink()

    tr, tr_nut, lt_food, items, cpi, _ = load_project_tables(REPO_ROOT)
    make_fig1_cpi(tr_nut, items, cpi)
    make_fig2_vouchers(tr)
    make_fig3_nutrition(tr_nut)
    make_fig4_robustness(tr, tr_nut)
    make_fig5_erasmus(tr, lt_food)
    pngs = sorted(FIG_DIR.glob("*.png"))
    assert len(pngs) == 5, f"Expected 5 figures, got {[p.name for p in pngs]}"
    for p in pngs:
        print(f"Generated {p.name} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
