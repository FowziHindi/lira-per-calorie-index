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

# Strict non-outcome multi-person / multi-meal menu keywords (never uses total_kcal threshold)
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

    # Non-outcome multi-person/multi-meal flag: explicit menu label OR >=2 main priced meals (>=150 TL)
    tr_p = items[(items["country"] == "TR") & (~items["is_subitem"]) & (items["line_price"] >= 150)].copy()
    kw_ids = set(tr_p[tr_p["item_name"].str.contains(MULTI_ITEM_PATTERN, case=False, na=False)]["order_id"])
    qty_ids = set(tr_p.groupby("order_id")["qty"].sum().loc[lambda s: s >= 2].index)
    tr["is_multi_bundle"] = tr["order_id"].isin(kw_ids | qty_ids)
    tr["is_kw_bundle"] = tr["order_id"].isin(kw_ids)

    tr_nut = tr[tr["is_nutrition_mapped"]].copy()
    return tr, tr_nut, lt_food, items, cpi, live


def ols_fe_hc3(df, y_col, x_cols, fe_cols=("seller",)):
    """OLS with categorical fixed effects and HC3 heteroskedasticity-robust standard errors."""
    if isinstance(x_cols, str):
        x_cols = [x_cols]
    fe_cols = list(fe_cols)
    sub = df.dropna(subset=[y_col] + list(x_cols) + fe_cols).copy()
    parts = [pd.Series(1.0, index=sub.index, name="intercept"), sub[x_cols].astype(float)]
    for fc in fe_cols:
        parts.append(pd.get_dummies(sub[fc].astype(str), prefix=fc, drop_first=True, dtype=float))
    X = pd.concat(parts, axis=1)
    y = sub[y_col].astype(float).values
    Xm = X.values
    n, k = Xm.shape
    beta, _, _, _ = np.linalg.lstsq(Xm, y, rcond=None)
    resid = y - Xm @ beta

    # HC3 robust covariance: (X'X)^-1 X' diag(e_i^2 / (1 - h_ii)^2) X (X'X)^-1
    xtx_inv = np.linalg.pinv(Xm.T @ Xm)
    hat = np.sum((Xm @ xtx_inv) * Xm, axis=1)
    scale = np.clip(1.0 - hat, 1e-4, None)
    weights = (resid / scale) ** 2
    cov_hc3 = xtx_inv @ (Xm.T * weights) @ Xm @ xtx_inv
    se = np.sqrt(np.maximum(np.diag(cov_hc3), 1e-12))

    df_resid = max(n - k, 1)
    t_stat = beta / se
    p_vals = 2 * stats.t.sf(np.abs(t_stat), df=df_resid)
    t_crit = stats.t.ppf(0.975, df_resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float(resid @ resid) / ss_tot if ss_tot > 0 else np.nan

    out = {"n": int(n), "df_resid": int(df_resid), "r2": float(r2)}
    for idx, col in enumerate(X.columns):
        if col in x_cols:
            out[col] = {
                "coef": float(beta[idx]),
                "se_hc3": float(se[idx]),
                "t": float(t_stat[idx]),
                "p": float(p_vals[idx]),
                "ci95": (float(beta[idx] - t_crit * se[idx]), float(beta[idx] + t_crit * se[idx])),
            }
    return out


def ols_with_chain_fe(df, y_col, x_col="years", fe_col="seller", extra_x=None):
    """Backward-compatible wrapper: Chain FE with optional linear covariates and HC3 robust SEs."""
    return ols_fe_hc3(df, y_col, [x_col] + (extra_x or []), fe_cols=(fe_col,))


def detrended_pearson(t_num, x, y):
    """Pearson correlation after linearly removing common time trend from both x and y."""
    t_num, x, y = np.asarray(t_num, float), np.asarray(x, float), np.asarray(y, float)
    rx = x - np.polyval(np.polyfit(t_num, x, 1), t_num)
    ry = y - np.polyval(np.polyfit(t_num, y, 1), t_num)
    return stats.pearsonr(rx, ry)


def period_activity_table(tr):
    """Compute order rate using exact observed date spans and calendar month counts."""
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
