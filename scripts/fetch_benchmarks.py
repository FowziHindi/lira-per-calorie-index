"""Fetch official TURKSTAT CPI (via OECD SDMX COICOP-2018 + Dec 3 2026 TUIK Nov release) and ECB EUR/TRY."""
import io
from pathlib import Path

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "data" / "external"

OECD_CPI_URL = (
    "https://sdmx.oecd.org/public/rest/data/"
    "OECD.SDD.TPS,DSD_PRICES_COICOP2018@DF_PRICES_C2018_ALL,1.0/"
    "TUR.M.N.CPI.IX._T+CP01+CP11.N.?startPeriod=2023-11&format=csvfilewithlabels"
)
ECB_FX_URL = (
    "https://data-api.ecb.europa.eu/service/data/"
    "EXR/M.TRY.EUR.SP00.A?startPeriod=2023-11&format=csvdata"
)

# Official TUIK November 2026 press release (published 2026-12-03) MoM % changes,
# appended only if OECD has not yet ingested 2026-11.
TUIK_NOV_2026_MOM = {
    "cpi_all": 1.11,          # YoY 30.08%
    "cpi_food": 2.24,         # YoY 31.50%
    "cpi_restaurants": 0.43,  # YoY 27.83%
}


def fetch_cpi():
    r = requests.get(OECD_CPI_URL, timeout=30)
    r.raise_for_status()
    raw = pd.read_csv(io.StringIO(r.text))
    piv = (
        raw.pivot(index="TIME_PERIOD", columns="EXPENDITURE", values="OBS_VALUE")
        .rename(columns={"_T": "cpi_all", "CP01": "cpi_food", "CP11": "cpi_restaurants"})
        .sort_index()
    )
    piv.index.name = "year_month"
    piv["source"] = "OECD/TURKSTAT COICOP-2018"

    if "2026-11" not in piv.index:
        oct_row = piv.loc["2026-10"]
        nov_row = {
            col: round(float(oct_row[col]) * (1 + mom / 100.0), 3)
            for col, mom in TUIK_NOV_2026_MOM.items()
        }
        nov_row["source"] = "TUIK Nov 2026 bulletin (2026-12-03)"
        piv.loc["2026-11"] = nov_row

    # Self-check Nov 2026 YoY against official TUIK headline rates (within 0.1 pp rounding)
    for col, expected_yoy in [("cpi_all", 30.08), ("cpi_food", 31.50), ("cpi_restaurants", 27.83)]:
        yoy = (piv.loc["2026-11", col] / piv.loc["2025-11", col] - 1) * 100
        assert abs(yoy - expected_yoy) < 0.15, f"{col} Nov 2026 YoY {yoy:.2f}% != {expected_yoy}%"

    # Rebase to 2023-12 = 100 (month of first receipt)
    base = piv.loc["2023-12"]
    for short, col in [("all", "cpi_all"), ("food", "cpi_food"), ("restaurants", "cpi_restaurants")]:
        piv[f"idx_{short}_dec23"] = (piv[col] / base[col] * 100).round(2)
        piv[f"mom_{short}_pct"] = (piv[col].pct_change() * 100).round(2)
        piv[f"yoy_{short}_pct"] = (piv[col].pct_change(12) * 100).round(2)

    return piv.reset_index()


def fetch_fx():
    r = requests.get(ECB_FX_URL, timeout=30)
    r.raise_for_status()
    raw = pd.read_csv(io.StringIO(r.text))
    fx = (
        raw[["TIME_PERIOD", "OBS_VALUE"]]
        .rename(columns={"TIME_PERIOD": "year_month", "OBS_VALUE": "eur_try"})
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    fx["eur_try"] = fx["eur_try"].round(4)
    assert len(fx) >= 36 and fx["year_month"].iloc[-1] >= "2026-11", "Incomplete ECB FX series"
    return fx


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cpi = fetch_cpi()
    fx = fetch_fx()
    cpi.to_csv(OUT_DIR / "tuik_cpi.csv", index=False)
    fx.to_csv(OUT_DIR / "ecb_eur_try.csv", index=False)

    last = cpi.iloc[-1]
    print(f"Saved tuik_cpi.csv ({len(cpi)} months: {cpi['year_month'].iloc[0]}..{last['year_month']})")
    print(
        f"Dec 2023 -> Nov 2026 cumulative (Dec 2023=100): "
        f"All={last['idx_all_dec23']}, Food={last['idx_food_dec23']}, Restaurants={last['idx_restaurants_dec23']}"
    )
    print(f"Saved ecb_eur_try.csv ({len(fx)} months: {fx['year_month'].iloc[0]}..{fx['year_month'].iloc[-1]}, latest={fx['eur_try'].iloc[-1]} TRY/EUR)")


if __name__ == "__main__":
    main()
