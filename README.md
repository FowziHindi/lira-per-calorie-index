# The Lira-per-Calorie Index

**Personal Food Delivery Inflation, Voucher Adaptation, and Nutritional Purchasing Power in Istanbul (Dec 2023 - Dec 2026)**

> **DSA 210 (Introduction to Data Science) Term Project - Sabanci University**
> **Author:** Fowzi Hindi | **Dataset:** 152 Istanbul restaurant receipts (63,026.30 TL net paid) + 28 Kaunas Erasmus Wolt restaurant receipts + official TUIK CPI and ECB EUR/TRY series.

---

## 30-Second Summary

Between December 2023 and November 2026, official Turkish Food CPI rose **+137.5%** (Restaurants CPI: **+165.4%**) and median gross menu totals across these 152 Istanbul orders tripled from **222 TL** to **675 TL**. Yet median net out-of-pocket spend plateaued near **400 TL** for two straight years (380 to 425 TL) as voucher use rose from **15.4%** to **100%** of orders.

Even after controlling for **chain fixed effects** (accounting for shifts across Popeyes, McDonald's, Domino's, Burger King, Maydonoz Doner, Subway, and Pizza Bulls), net paid cost per 1,000 kcal rose **61% slower** than gross menu cost per 1,000 kcal (**+29.0** vs. **+73.9 TL/year**), and net protein cost rose **59% slower** (**+7.7** vs. **+18.8 TL per 10g protein/year**). Contrary to the common expectation that inflation forces smaller meals or lower-protein diets, once multi-person bundles are defined strictly by menu labels and chain mix is controlled, **neither meal calories (p = 0.31) nor protein density (p = 0.27) declined significantly**.

| Question | Plain-Language Finding | Primary Model Result | Key Caveat |
| :--- | :--- | :--- | :--- |
| **Delivery prices vs. TUIK CPI** | Calorie-normalized gross prices tracked TUIK Food CPI even after detrending; net spend decoupled | Detrended monthly r = 0.61 (p = 0.016) gross vs. r = -0.38 (p = 0.16) net spend | Small monthly panel (k = 15 active months with n >= 3) |
| **Gross vs. net nutrition inflation** | Vouchers were associated with roughly 60% slower net calorie and protein cost growth | Chain FE: +29.0 vs. +73.9 TL/1k kcal/yr (R^2 = 0.65 / 0.81) | Uses static Dec 2026 nutrition tables across 2023-2026 |
| **Meal size & protein quality** | No significant drop in solo calories or protein density once chain mix is controlled | Chain FE: -84.7 kcal/yr (p = 0.31) solo; +0.83 g/1k kcal/yr (p = 0.27) all | Active ordering frequency also fell from 13.0 to 2.5 orders/cal. mo |
| **Voucher mechanism & fees** | Vouchers were associated with -53.0 TL/1k kcal lower net cost; delivery + platform fees stayed under 1.1% | Chain + Time FE: voucher -53.0 TL/1k kcal (p = 1.1e-06); gross +8.2 TL (p = 0.43) | Voucher use is self-selected; within-Popeyes n = 42 |
| **Istanbul vs. Kaunas (EUR)** | Pooled 2025-26 Istanbul orders were lower than Kaunas Wolt on both gross and net EUR | Median Gross 11.76 vs. 13.81 EUR (p = 0.034); Net 9.41 vs. 11.39 EUR (p = 0.0001) | Unnormalized order totals across different periods, brands, and baskets |

---

## Visual Findings

### 1. Repeat-Item Menu Tracker vs. Official TUIK CPI & Detrended Co-Movement

![Matched-window repeat-item menu tracker vs official TUIK CPI and detrended correlation](figures/fig1_cpi_vs_basket.png)

Six recurring meals were tracked from their first receipt unit price to a dated December 3, 2026 Yemeksepeti snapshot (`data/external/current_menu_prices.csv`). Over the full 3-year span, Popeyes `Maxi XL Menu` (28 orders / 31 menus) climbed **+141.5%** (207 to 500 TL), close to official TUIK Food CPI (+137.5%). Five shorter 2024-2026 repeat items rose 12 to 32 percentage points slower than official Food CPI, though live checks showed non-price menu restructuring: Domino's retired its Large + Souffle bundle (Medium only), Popeyes moved XL Sandwiches behind +35 TL surcharges on its 2-person menu while trimming nuggets (hatched bar), and standalone 10-piece nuggets (260 TL) now exceed the May 2025 full combo (224 TL). Removing the shared linear time trend shows why calorie normalization matters: raw monthly median gross spend drops to r = 0.03 (p = 0.92), whereas **gross TL per 1,000 kcal still co-moves with TUIK Food CPI (detrended r = 0.61, p = 0.016)**.

*Caveat:* Panel A is a matched-window repeat-item tracker rather than a base-weighted monthly CPI basket. *Details:* [notebooks/02_cpi_and_adaptation.ipynb](notebooks/02_cpi_and_adaptation.ipynb).

### 2. Net Spend Plateaued Near 400 TL While Platform Fees Remained Minor

![Median gross basket vs net spend plateau and voucher plus platform fee trajectory](figures/fig2_gross_vs_net_vouchers.png)

Across all 152 Turkish restaurant receipts, gross menu items totaled **77,541.20 TL**, delivery fees (427.70 TL) plus Yemeksepeti's misspelled `"Platfom Fee"` (119.80 TL, appearing on 64.5% of Fall 2025 orders) added **547.50 TL** (0.7% of gross), and nominal vouchers/discounts subtracted **15,062.40 TL** across 105 orders to reach **63,026.30 TL** net paid. Mean nominal discounts expanded from 5.92 TL/order in Spring 2024 to 200.94 TL/order in Oct-Nov 2026.

*Caveat:* Oct-Nov 2026 covers only 5 post-Erasmus orders. *Details:* [notebooks/01_eda_orders.ipynb](notebooks/01_eda_orders.ipynb) and [notebooks/04_fees_and_erasmus.ipynb](notebooks/04_fees_and_erasmus.ipynb).

### 3. Gross vs. Net Nutrition-per-Lira Inflation (Chain Fixed Effects)

![Gross vs net calorie and protein inflation with 95% confidence intervals and within-Popeyes voucher comparison](figures/fig3_nutrition_per_lira.png)

Because chain mix shifted across semesters, **OLS with chain fixed effects (`y ~ years + C(seller)`)** serves as the primary model across all 146 nutrition-mapped Turkish orders (96.1% coverage). Gross cost per 1,000 kcal climbed **+73.9 TL/year** (p = 4.8e-20, R^2 = 0.81), compared to **+29.0 TL/year** net (p = 0.00018, R^2 = 0.65). Protein cost followed the same divergence: **+18.8 TL/year** gross vs. **+7.7 TL/year** net per 10g protein. Both patterns hold in no-proxy (excluding 13 Pizza Bulls orders) and beverage-free food-only checks.

In a joint **Chain + Time Fixed-Effects** model (`y ~ years + has_voucher + C(seller)`), voucher orders are associated with **-53.0 TL per 1,000 kcal** lower net cost (p = 1.1e-06) and **-78.1 TL** lower net spend (p = 0.0059), with no significant gross sticker markup (+8.2 TL, p = 0.43). Restricting strictly to Popeyes during Oct 2024 - Jan 2026 (n = 42, Panel C) shows the same direction: voucher orders had 147.4 vs. 177.9 TL/1,000 kcal median net cost (Mann-Whitney p = 0.0014).

*Caveat:* Voucher use is self-selected rather than randomly assigned, and four chains had 100% voucher usage during the core window, which is why chain fixed effects and within-Popeyes checks are required. *Details:* [notebooks/03_nutrition_per_lira.ipynb](notebooks/03_nutrition_per_lira.ipynb).

### 4. Meal Size, Protein Density & Ordering Frequency (Honest Nulls)

![Solo vs multi-item calories per order and active ordering frequency across periods](figures/fig4_meal_size_and_frequency.png)

Defining multi-person/multi-item bundles strictly from menu labels and item quantities (`is_multi_bundle`, never from an outcome calorie threshold) leaves n = 108 solo orders. Inside solo orders, raw calorie slope is -158 kcal/year (p = 0.104, non-significant) and shrinks further to **-84.7 kcal/year (p = 0.31)** with chain fixed effects. Similarly, protein density shows an apparent +2.40 g/1,000 kcal/year raw increase (p = 0.014) that disappears once chain fixed effects are added (**+0.83 g/year, p = 0.27**). Ordering frequency per active calendar month peaked at **13.0** (14.1 per exact observed span month) in Spring 2025 before falling to **6.2** (8.0) in Fall 2025 and **2.5** (3.7) in Oct-Nov 2026.

*Caveat:* Lower post-return ordering frequency overlaps with schedule changes after Erasmus and is presented descriptively without a causal trend test. *Details:* [notebooks/05_hypothesis_tests.ipynb](notebooks/05_hypothesis_tests.ipynb).

### 5. Erasmus EUR Benchmark: Istanbul vs. Kaunas Wolt

![Istanbul vs Kaunas Wolt EUR order totals by period and Popeyes vs Kaunas KFC comparison](figures/fig5_istanbul_vs_kaunas_eur.png)

Converting Istanbul orders via official ECB monthly `EUR/TRY` rates (33.26 in Spring 2024 to 55.42 in Oct-Nov 2026) and comparing pooled 2025-2026 Istanbul orders (n = 112) against 28 Kaunas Wolt restaurant orders (Jan-Jun 2026) shows **lower Istanbul medians on both gross (11.76 vs. 13.81 EUR, p = 0.034) and net (9.41 vs. 11.39 EUR, p = 0.0001)**. Three individual periods (Fall 2024, Spring 2025, and sparse n = 5 Oct-Nov 2026) were non-significant on gross, while Spring 2024 and Fall 2025 were lower. In a fried-chicken comparison, median Istanbul Popeyes orders (2025-2026, n = 33) were 10.94 EUR gross / 9.63 EUR net vs. Kaunas KFC (n = 19) medians of 14.41 EUR gross / 11.66 EUR net (p = 0.0019 net).

*Caveat:* These are unnormalized order totals spanning non-overlapping windows, different brands, and multi-person Kaunas KFC orders (such as `LT-019` and `LT-030`), not a pure purchasing-power price index. *Details:* [notebooks/04_fees_and_erasmus.ipynb](notebooks/04_fees_and_erasmus.ipynb).

---

## Consolidated Hypothesis Summary (`H1-H6`)

| ID | Hypothesis | Primary Specification | Estimate | p-value | Verdict |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **H1** | Gross TL / 1,000 kcal co-moves with TUIK Food CPI | Detrended Pearson r (k = 15 mos, n >= 3) | r = 0.61 (raw 0.85) | 0.0159 | Supported (net detrended r = 0.41, p = 0.13) |
| **H2** | Net calorie cost rose slower than gross cost | Chain FE OLS (n = 146) | +29.0 vs. +73.9 TL/yr | 0.0002 | Supported (61% slower net slope; protein 59% slower) |
| **H3** | Inflation reduced meal calories per order | Chain FE OLS, non-outcome solo (n = 108) | -84.7 kcal/yr | 0.310 | Not supported (null once chain mix & non-outcome solo used) |
| **H4** | Inflation degraded protein density (g / 1k kcal) | Chain FE OLS (n = 146) | +0.83 g/yr | 0.273 | Not supported (no decline; raw gain reflects chain mix) |
| **H5** | Vouchers are associated with lower net calorie cost | Chain + Time FE OLS (n = 146) | -53.0 TL / 1k kcal | 1.1e-06 | Supported (gross markup p = 0.43; Popeyes core p = 0.0014) |
| **H6** | Istanbul 2025-26 EUR totals differed from Kaunas | Mann-Whitney TR (n = 112) vs. LT (n = 28) | Gross 11.76 vs. 13.81; Net 9.41 vs. 11.39 EUR | 0.034 / 0.0001 | Lower in Istanbul on pooled gross & net (unnormalized composite) |

---

## Definitions, Data Provenance & Limitations

- **Key metric definitions:**
  - *Cost-per-calorie tracker:* `tl_per_1000_kcal_net = net_total / total_kcal * 1000` (and gross equivalent using `gross_items`).
  - *Non-outcome solo vs. multi-item bundle (`is_multi_bundle`):* An order is flagged as multi-item/multi-person only if its menu title contains an explicit multi-person/bucket keyword (`2 Kisilik`, `2-Person`, `3 Orta Boy`, `2 Medium`, `Mac Menusu`, `8 Parca Tavuk`) or has `>= 2` main priced meals (qty >= 2 or multiple mains >= 150 TL). No calorie threshold is used.
  - *Voucher:* Any order with `total_discount > 0` (app coupon or campaign discount; nominal TRY).
  - *Active calendar month vs. observed span:* Computed directly in `scripts/analysis_utils.py` from `orders.csv` (`year_month.nunique()` and `(max_date - min_date + 1) / 30.4375`).
- **Nutrition provenance tiers (`n = 152` TR orders; detailed in [data/reference/SOURCES.md](data/reference/SOURCES.md)):**
  - `official_chain` (13) and `mixed_chain_thirdparty` (64): Popeyes, Burger King, Subway, and Maydonoz Doner Yemeksepeti receipts using official chain pages supplemented by Turkish nutrition sites (`fastkalori.com`, `neyediginibil.com`, `eatbetter.app`).
  - `chain_unlabeled_drink` (25): McDonald's combos whose side/drink line prints `Buyuk`/`Orta` without naming sugary vs. Zero soda (mapped to corresponding fries size + 0 kcal drink; 0 g protein impact).
  - `size_midpoint` (23): Domino's pizzas mapped via classic-crust size midpoints because receipts omit topping names.
  - `proxy` (13): Pizza Bulls orders mapped to size-matched Domino's/Popeyes equivalents.
  - `combo_estimate` (8): Trendyol Go orders lacking itemized sub-components, summed from chain component macros.
  - `unmapped_local` (6): One-off local restaurants excluded from nutrition metrics.
- **Privacy & parsing checks:** Raw Gmail Takeout files stay gitignored locally in `data/raw/`. [scripts/parse_receipts.py](scripts/parse_receipts.py) strips names, phone numbers, campus addresses, raw order codes, and exact-second timestamps, explicitly verifies exclusion of 4 canceled orders and 28 Yemeksepeti Market grocery pickups, and confirms 0 total-reconciliation errors (>0.05 TL or EUR).
- **Additional scope limits:** Single-student scope (N = 1); static December 2026 nutrition disclosures cannot detect silent vendor reformulations; multiple tests across H1-H6 are exploratory/observational rather than causal experiments.

---

## Repository Structure & Reproducibility

```text
lira-per-calorie-index/
├── data/
│   ├── external/
│   │   ├── current_menu_prices.csv     # Dec 3, 2026 live Yemeksepeti snapshot (9 items)
│   │   ├── ecb_eur_try.csv             # Official ECB monthly EUR/TRY (37 months)
│   │   └── tuik_cpi.csv                # Official OECD/TUIK CPI All/Food/Restaurants (37 months)
│   ├── processed/
│   │   ├── order_items.csv             # Anonymized line items & combo sub-items (1,541 rows)
│   │   ├── orders.csv                  # Anonymized reconciled orders (183 rows: 152 TR, 31 LT)
│   │   └── orders_enriched.csv         # Orders joined with macros, provenance tiers, CPI & FX
│   └── reference/
│       ├── SOURCES.md                  # Full nutrition provenance, URLs, and assumptions
│       └── chain_nutrition.csv         # 98 canonical chain items across 7 Turkish chains
├── figures/                            # 5 high-DPI (200 DPI) summary figures for README
├── notebooks/
│   ├── 01_eda_orders.ipynb             # Timeline, chain share, gross vs net & voucher EDA
│   ├── 02_cpi_and_adaptation.ipynb     # Repeat-item tracker vs TUIK & detrended correlation
│   ├── 03_nutrition_per_lira.ipynb     # Chain FE nutrition-per-lira & voucher models
│   ├── 04_fees_and_erasmus.ipynb       # Fee/voucher decomposition & Istanbul vs Kaunas EUR
│   └── 05_hypothesis_tests.ipynb       # Non-outcome solo check, bootstrap CIs & H1-H6 table
├── scripts/
│   ├── analysis_utils.py               # Shared period, bundle, Chain FE & detrending helpers
│   ├── fetch_benchmarks.py             # Fetches OECD/TUIK CPI & ECB FX via public SDMX APIs
│   ├── generate_figures.py             # Reproduces all 5 PNGs in figures/
│   ├── map_nutrition.py                # Joins nutrition, CPI & FX with regression assertions
│   └── parse_receipts.py               # Parses local Gmail Takeout archive (gitignored)
├── .gitignore
├── requirements.txt
└── README.md
```

To reproduce all enriched data, figures, and executed notebooks from the committed anonymized CSVs (Python 3.10+):

```bash
pip install -r requirements.txt
python scripts/map_nutrition.py
python scripts/generate_figures.py
python -m nbconvert --to notebook --execute --inplace notebooks/01_eda_orders.ipynb notebooks/02_cpi_and_adaptation.ipynb notebooks/03_nutrition_per_lira.ipynb notebooks/04_fees_and_erasmus.ipynb notebooks/05_hypothesis_tests.ipynb
```
