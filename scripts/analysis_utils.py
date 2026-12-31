"""Shared definitions and statistical helpers used across notebooks and figure generation."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

PERIOD_BINS = pd.to_datetime(
    ["2023-12-01", "2024-07-01", "2025-02-01", "2025-07-01", "2026-02-01", "2026-12-01"]
)
PERIOD_LABELS = ["23Dec-24Jun", "24Oct-25Jan", "25Feb-25Jun", "25Sep-26Jan", "26Oct-Nov"]
PERIOD_LABELS_PLOT = ["Dec 23-\nJun 24", "Oct 24-\nJan 25", "Feb 25-\nJun 25", "Sep 25-\nJan 26", "Oct 26-\nNov 26"]

# Strict non-outcome multi-person / multi-meal menu keywords (NEVER uses total_kcal threshold)
MULTI_ITEM_PATTERN = (
    r"2 Kişilik|2-Person|2 People|3 Orta Boy|2 Orta Boy|2 Medium|Maç Menüsü|8 Parça Tavuk|8 Adet Golden But"
)


def load_project_tables(repo_root):
    root = Path(repo_root)
    df = pd.read_csv(root / "data/processed/orders_enriched.csv", parse_dates=["order_date"])
    items = pd.read_csv(root / "data/processed/order_items.csv", parse_dates=["order_date"])
    cpi = pd.read_csv(root / "data/external/tuik_cpi.csv")
    live = pd.read_csv(root / "data/external/current_menu_prices.csv")

    tr = df[df["country"] == "TR"].copy()
    lt_food = df[(df["country"] == "LT") & (~df["is_grocery"])].copy()

    tr["period"] = pd.cut(tr["order_date"], bins=PERIOD_BINS, labels=PERIOD_LABELS)
    tr["period_plot"] = pd.cut(tr["order_date"], bins=PERIOD_BINS, labels=PERIOD_LABELS_PLOT)
    tr["years"] = (tr["order_date"] - pd.Timestamp("2023-12-28")).dt.days / 365.25
    tr["has_voucher"] = (tr["total_discount"] > 0).astype(int)

    # Non-outcome multi-person/multi-meal flag: explicit menu label OR qty>=2 parent combo OR >=2 main priced meals
    tr_p = items[(items["country"] == "TR") & (~items["is_subitem"]) & (items["line_price"] >= 150)].copy()
    kw_ids = set(tr_p[tr_p["item_name"].str.contains(MULTI_ITEM_PATTERN, case=False, na=False)]["order_id"])
    qty_ids = set(tr_p.groupby("order_id")["qty"].sum().loc[lambda s: s >= 2].index)
    tr["is_multi_bundle"] = tr["order_id"].isin(kw_ids | qty_ids)
    tr["is_kw_bundle"] = tr["order_id"].isin(kw_ids)

    tr_nut = tr[tr["is_nutrition_mapped"]].copy()
    return tr, tr_nut, lt_food, items, cpi, live


def ols_with_chain_fe(df, y_col, x_col="years", fe_col="seller", extra_x=None):
    """OLS regression of y_col on x_col (+ optional extra_x) with seller fixed effects."""
    sub = df.dropna(subset=[y_col, x_col, fe_col] + (extra_x or [])).copy()
    dummies = pd.get_dummies(sub[fe_col], drop_first=True, dtype=float)
    X_cols = [x_col] + (extra_x or [])
    X = pd.concat(
        [pd.Series(1.0, index=sub.index, name="intercept"), sub[X_cols].astype(float), dummies],
        axis=1,
    )
    y = sub[y_col].astype(float).values
    Xm = X.values
    n, k = Xm.shape
    beta, _, _, _ = np.linalg.lstsq(Xm, y, rcond=None)
    resid = y - Xm @ beta
    s2 = float((resid @ resid) / (n - k))
    cov = s2 * np.linalg.pinv(Xm.T @ Xm)
    se = np.sqrt(np.diag(cov))
    t_stat = beta / se
    p_vals = 2 * stats.t.sf(np.abs(t_stat), df=n - k)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float(resid @ resid) / ss_tot if ss_tot > 0 else np.nan
    out = {}
    for idx, col in enumerate(X.columns):
        if col in X_cols:
            out[col] = {
                "coef": float(beta[idx]),
                "se": float(se[idx]),
                "t": float(t_stat[idx]),
                "p": float(p_vals[idx]),
                "ci95": (float(beta[idx] - stats.t.ppf(0.975, n - k) * se[idx]),
                         float(beta[idx] + stats.t.ppf(0.975, n - k) * se[idx])),
            }
    out["n"] = int(n)
    out["r2"] = float(r2)
    return out


def detrended_pearson(t_num, x, y):
    """Pearson correlation after linearly removing common time trend from both x and y."""
    t_num, x, y = np.asarray(t_num, float), np.asarray(x, float), np.asarray(y, float)
    rx = x - np.polyval(np.polyfit(t_num, x, 1), t_num)
    ry = y - np.polyval(np.polyfit(t_num, y, 1), t_num)
    return stats.pearsonr(rx, ry)


def period_activity_table(tr):
    """Compute order rate using exact observed date spans and calendar month counts (zero magic constants)."""
    rows = []
    for p in PERIOD_LABELS:
        sub = tr[tr["period"] == p]
        span_days = (sub["order_date"].max() - sub["order_date"].min()).days + 1
        span_months = span_days / 30.4375
        cal_months = sub["year_month"].nunique()
        rows.append({
            "period": p,
            "orders": len(sub),
            "calendar_months": int(cal_months),
            "observed_span_mo": round(span_months, 2),
            "orders_per_cal_mo": round(len(sub) / cal_months, 1),
            "orders_per_span_mo": round(len(sub) / span_months, 1),
            "monthly_net_tl_cal": round(sub["net_total"].sum() / cal_months, 0),
        })
    return pd.DataFrame(rows)
