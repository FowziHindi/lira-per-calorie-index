# The Lira-per-Calorie Index: Did Inflation Shrink My Meals, or Did Delivery Vouchers Distort My Diet?

**Personal Food Delivery CPI, Coupon-Driven Adaptation, and Nutritional Purchasing Power in Istanbul (Dec 2023 - Dec 2026)**

> **DSA 210 (Introduction to Data Science) Term Project — Sabanci University**
> **Status:** Milestone 4 complete (fixed-basket CPI vs. TUIK, nutrition-per-lira & voucher analysis, fee decomposition, Kaunas Erasmus EUR benchmark, and consolidated `H1-H6` hypothesis tests). Final publication visuals and polished presentation `README.md` follow on Dec 28-31.

## Motivation

Headline inflation numbers report national averages across hundreds of household goods, hiding how food inflation actually changes what a university student eats. Using three years of personal food delivery receipts from Gmail Takeout (`152` delivered Turkish restaurant orders totaling `63,026.30 TL` net paid, plus `31` Erasmus-period Wolt orders in Kaunas, Lithuania), this project builds a fixed-basket personal delivery CPI against official TURKSTAT (TUIK) Food (`CP01`) and Restaurants (`CP11`) CPI, decomposes platform fees and vouchers, and tests whether inflation caused meal downsizing or voucher-driven macro distortion (`TL per 1,000 kcal`, `TL per 10g protein`, and protein density).

## Research Questions

1. **Personal Delivery CPI vs. TUIK:** Did fixed-basket prices of recurring chain meals (anchored by a live Dec 3, 2026 Yemeksepeti snapshot) rise faster or slower than official Turkish Food CPI (`CP01`, `+137.5%` from Dec 2023 to Nov 2026) and Restaurants CPI (`CP11`, `+165.4%`)?
2. **Nutrition per Lira & Behavioral Shift:** How did `TL per 1,000 kcal`, `TL per 10g protein`, total meal calories, and protein-to-calorie density shift over time as voucher use climbed?
3. **Platform Price Decomposition:** How did menu prices, delivery fees, platform fees (`"Platfom Fee"` on `65%` of Fall 2025 orders), and rising voucher discounts interact to hold net spend near `~400 TL` for two years?
4. **Erasmus EUR Benchmark:** How do late-2026 Istanbul delivery prices compare in EUR (using ECB monthly `EUR/TRY` rates) against `28` Kaunas Wolt restaurant orders from Jan-Jun 2026?

## Initial EDA Highlights (Milestone 2)

Exploratory analysis in [notebooks/01_eda_orders.ipynb](notebooks/01_eda_orders.ipynb) surfaced a clear gap between menu inflation and out-of-pocket spending:

| Period | Orders | Median Gross (TL) | Median Net Paid (TL) | Orders w/ Voucher | Avg Discount Rate | Orders w/ Platform Fee |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Dec 2023 - Jun 2024 | 13 | 222.0 | 222.0 | 15.4% | 2.1% | 0.0% |
| Oct 2024 - Jan 2025 | 38 | 474.5 | 379.9 | 63.2% | 12.6% | 0.0% |
| Feb 2025 - Jun 2025 | 65 | 515.0 | 411.5 | 80.0% | 21.1% | 0.0% |
| Sep 2025 - Jan 2026 | 31 | 527.0 | 398.0 | 71.0% | 23.6% | 64.5% |
| Oct 2026 - Nov 2026 | 5 | 675.0 | 425.0 | 100.0% | 31.8% | 0.0% |

- **Benchmark lockstep:** Popeyes `Maxi XL Menü` (`n = 28`) rose from `207 TL` (Dec 2023) to `335 TL` (May 2025) and `500 TL` on Dec 3, 2026 (`+141.5%`), tracking official TUIK Food CPI (`+137.5%`) and All-Items CPI (`+143.7%`) while remaining below Restaurants CPI (`+165.4%`).
- **Bundle restructuring:** Live Dec 3 checks also showed Domino's retiring its Large + Soufflé bundle (Medium only) and Popeyes adding `+35 TL` per-sandwich surcharges on its 2-person economic combo while reducing nugget count.

## Dataset Summary

Raw Gmail Takeout receipts (`data/raw/food apps.zip`) are gitignored and stay local to protect personal data. [scripts/parse_receipts.py](scripts/parse_receipts.py) strips all PII, drops `4` canceled Yemeksepeti orders and `28` Yemeksepeti Market grocery pickups, and verifies zero total-reconciliation errors (`>0.05` TL or EUR).

| Subset | Source | Coverage | Rows | Notes |
| :--- | :--- | :--- | :---: | :--- |
| Turkey Restaurant Orders | Yemeksepeti (`144`), Trendyol Go (`8`) | 2023-12-28 to 2026-11-16 | 152 orders / 1,352 items | `96.1%` (`146/152`) mapped to 7 chains (`133` exact, `13` proxy); `77,541.20 TL` gross / `63,026.30 TL` net |
| Chain Nutrition Reference | Official TR chain disclosures (`SOURCES.md`) | Dec 2026 snapshot | 98 canonical items | `kcal`, `protein_g`, `carbs_g`, `fat_g` across 7 chains; zero double-counting on combo leaves |
| Lithuania Erasmus Orders | Wolt PDF receipts | 2026-01-29 to 2026-06-29 | 31 orders / 189 items | `28` restaurant + `3` grocery (`is_grocery=True`) |
| Official TUIK CPI | OECD COICOP-2018 + TUIK Nov 2026 bulletin | 2023-11 to 2026-11 | 37 months | All-Items, Food (`CP01`), Restaurants (`CP11`), rebased `2023-12 = 100` |
| ECB Exchange Rate | ECB SDMX (`EXR/M.TRY.EUR.SP00.A`) | 2023-11 to 2026-11 | 37 months | Monthly average `EUR/TRY` (`55.7288` in Nov 2026) |
| Live Menu Snapshot | Yemeksepeti app check | 2026-12-03 | 9 recurring items | Gross list prices across top 7 chains to anchor fixed-basket CPI |

## Repository Structure

```text
lira-per-calorie-index/
├── data/
│   ├── external/
│   │   ├── current_menu_prices.csv
│   │   ├── ecb_eur_try.csv
│   │   └── tuik_cpi.csv
│   ├── processed/
│   │   ├── order_items.csv
│   │   ├── orders.csv
│   │   └── orders_enriched.csv
│   └── reference/
│       ├── SOURCES.md
│       └── chain_nutrition.csv
├── notebooks/
│   ├── 01_eda_orders.ipynb
│   ├── 02_cpi_and_adaptation.ipynb
│   ├── 03_nutrition_per_lira.ipynb
│   ├── 04_fees_and_erasmus.ipynb
│   └── 05_hypothesis_tests.ipynb
├── scripts/
│   ├── fetch_benchmarks.py
│   ├── map_nutrition.py
│   └── parse_receipts.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Milestone Plan (Target Completion: Dec 31, 2026)

- [x] **Milestone 1 (Nov 26):** Receipt ingestion, PII removal, reconciliation, and repository setup.
- [x] **Milestone 2 (Dec 3):** Official TUIK CPI & ECB `EUR/TRY` benchmarks, live Dec 3 menu snapshot, and initial EDA notebook.
- [x] **Milestone 3 (Dec 10):** Sourced chain nutrition reference table (`kcal`, `protein_g`, `carbs_g`, `fat_g`) joined to `order_items.csv` (`orders_enriched.csv`, `146/152` TR orders mapped).
- [x] **Milestone 4a (Dec 17):** Fixed-basket CPI vs. TUIK (`02_cpi_and_adaptation.ipynb`) and nutrition-per-lira & voucher macro-shift tests (`03_nutrition_per_lira.ipynb`).
- [x] **Milestone 4b (Dec 24):** Fee/voucher decomposition, Erasmus EUR benchmark (`04_fees_and_erasmus.ipynb`), and consolidated `H1-H6` hypothesis tests & Simpson's Paradox robustness (`05_hypothesis_tests.ipynb`).
- [ ] **Milestone 5 (Dec 28-31):** Final publication-grade figures, polished `README.md` presentation, and end-to-end audit.
