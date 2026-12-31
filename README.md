# The Lira-per-Calorie Index

**Personal Food Delivery Inflation, Voucher Adaptation, and Nutritional Purchasing Power in Istanbul (Dec 2023 - Dec 2026)**

> **DSA 210 (Introduction to Data Science) Term Project - Sabanci University**
> **Author:** Fowzi Hindi | **Dataset:** 152 Istanbul restaurant receipts (63,026.30 TL net paid) + 28 Kaunas Erasmus Wolt restaurant receipts + official TUIK CPI and ECB EUR/TRY series.

---

## 30-Second Summary

Between December 2023 and November 2026, official Turkish Food CPI rose **+137.5%** (Restaurants CPI: **+165.4%**) and median gross menu totals across these 152 Istanbul orders tripled from **222 TL** to **675 TL**. Yet median net out-of-pocket spend plateaued near **400 TL** for two straight years (380 to 425 TL) as voucher use rose from **15.4%** (2/13 orders) to **100%** (5/5 orders).

Controlling for **chain fixed effects** across all 146 nutrition-mapped orders, net paid cost per 1,000 kcal rose **61% slower** than gross menu cost per 1,000 kcal (**+29.0** vs. **+73.9 TL/year**). The formal paired slope difference (`Gross - Net`) is **+44.9 TL/year** (95% CI [+29.5, +60.3], HC3 p = 5.3e-08; chain-clustered across 7 chains, df = 6, p = 0.011, which is below alpha = 0.05 but just above the 0.0083 Bonferroni threshold), while the paired protein cost gap (**+11.2 TL per 10g protein/year**, HC3 p = 9.6e-09; chain-clustered p = 0.0079) clears Bonferroni even under chain clustering. Once multi-person/multi-item orders are separated using menu labels or item quantity rules (with no outcome calorie cutoff) and chain fixed effects are included, the data do not support a statistically significant trend in either solo meal calories (-84.7 kcal/yr, cl7 95% CI [-266, +96], p = 0.30; 80% power MDE ~248 kcal/yr) or protein density (+0.83 g/yr, cl7 95% CI [-1.1, +2.7], p = 0.33; MDE ~2.6 g/yr).

| Question | Plain-Language Finding | Primary Result (HC3 / Clustered where applicable) | Key Caveat |
| :--- | :--- | :--- | :--- |
| **Delivery prices vs. TUIK CPI** | Gross TL/1,000 kcal shows suggestive detrended co-movement with TUIK Food; net does not | Detrended Pearson r = 0.61 (p = 0.016) gross vs. r = 0.41 (p = 0.13) net at n >= 3 (non-regression) | Suggestive only: drops to r = 0.33 (p = 0.29) at n >= 5 and fails Bonferroni 0.0083 |
| **Gross vs. net nutrition inflation** | Vouchers are associated with roughly 60% slower net calorie and protein cost growth | Paired Gross-Net Chain FE diff: +44.9 TL/1k kcal/yr (cluster-7 p = 0.011; HC3 p = 5.3e-08); protein +11.2 TL/yr (cluster-7 p = 0.0079) | Supported at alpha = 0.05: protein gap clears Bonferroni clustered, while calorie gap & 5 checks (cl7 p = 0.011-0.031) clear 0.05 only |
| **Meal size & protein quality** | Null results: 95% CI excludes shrinkage >266 kcal/yr or protein drop >1.1 g/1k kcal/yr | Chain FE: -84.7 kcal/yr (cl7 CI [-266, +96], p = 0.30; rough MDE ~248) solo; +0.83 g/yr (cl7 CI [-1.1, +2.7], p = 0.33; rough MDE ~2.6) all | Low power for modest shifts (7-chain rough MDE); active order frequency fell from 13.0 to 2.5/cal. mo |
| **Voucher mechanism (secondary)** | Conditional association with lower net calorie cost; fees stayed under 1.1% | Two-Way Chain+Month FE: -82.6 TL/1k (cluster-7 p = 0.037; 13-order p = 0.098; HC3 p = 2.1e-06); linear -53.0 (cluster-7 p = 0.104) | Conditional/suggestive: Two-Way FE rests on 13 orders in 4 mixed cells (drops to n = 8, p = 0.11 without Trendyol); self-selected |
| **Erasmus EUR comparison (secondary)** | Pooled 2025-26 Istanbul order totals were lower than Kaunas Wolt on net and suggestively lower on gross | Mann-Whitney medians: Net 9.41 vs. 11.40 EUR (p = 0.0001); Gross 11.76 vs. 13.82 EUR (p = 0.034; non-regression) | Descriptive secondary comparison: unnormalized order totals across different periods, brands & baskets |

---

## Visual Findings

### 1. Repeat-Item Menu Tracker vs. Official TUIK CPI & Detrended Co-Movement

![Matched-window repeat-item menu tracker vs official TUIK CPI and detrended correlation](figures/fig1_cpi_vs_basket.png)

Six recurring meals were tracked from their first receipt unit price to a dated December 3, 2026 Yemeksepeti snapshot (`data/external/current_menu_prices.csv`). Over the full 3-year span, Popeyes `Maxi XL Menu` (29 orders / 32 menus across Turkish and English Yemeksepeti receipts) climbed **+141.5%** (207 to 500 TL), close to official TUIK Food CPI (+137.5%). Five shorter 2024-2026 repeat items rose 12 to 32 percentage points slower than official Food CPI, though live checks showed non-price menu restructuring: Domino's retired its Large + Souffle bundle (Medium only), Popeyes moved XL Sandwiches behind +35 TL surcharges on its 2-person menu while trimming nuggets (hatched bar), and standalone 10-piece nuggets (260 TL) now exceed the May 2025 full combo (224 TL). Removing the shared linear time trend shows raw monthly median gross spend drops to r = 0.03 (p = 0.92), whereas gross TL per 1,000 kcal shows **suggestive detrended co-movement at n >= 3 (r = 0.61, p = 0.016)** that weakens at n >= 5 (k = 12 months, r = 0.33, p = 0.29).

*Caveat:* Panel A is a matched-window repeat-item tracker rather than a base-weighted monthly CPI basket. *Details:* [notebooks/02_cpi_and_adaptation.ipynb](notebooks/02_cpi_and_adaptation.ipynb).

### 2. Net Spend Plateaued Near 400 TL While Platform Fees Remained Minor

![Median gross basket vs net spend plateau and voucher plus platform fee trajectory](figures/fig2_gross_vs_net_vouchers.png)

Across all 152 Turkish restaurant receipts, gross menu items totaled **77,541.20 TL**, delivery fees (427.70 TL) plus Yemeksepeti's misspelled `"Platfom Fee"` (119.80 TL, appearing on 64.5% of Fall 2025 orders) added **547.50 TL** (0.7% of gross), and nominal vouchers/discounts subtracted **15,062.40 TL** across 105 orders to reach **63,026.30 TL** net paid. Mean nominal discounts expanded from 5.92 TL/order in Spring 2024 to 200.94 TL/order in Oct-Nov 2026.

*Caveat:* Oct-Nov 2026 covers only 5 post-Erasmus orders. *Details:* [notebooks/01_eda_orders.ipynb](notebooks/01_eda_orders.ipynb) and [notebooks/04_fees_and_erasmus.ipynb](notebooks/04_fees_and_erasmus.ipynb).

### 3. Gross vs. Net Nutrition-per-Lira Inflation (Chain Fixed Effects)

![Gross vs net calorie and protein inflation with 95% confidence intervals and within-Popeyes voucher comparison](figures/fig3_nutrition_per_lira.png)

Because chain mix shifted across semesters, **OLS with chain fixed effects (`y ~ years + C(seller)`)** serves as the primary model across all 146 nutrition-mapped Turkish orders (96.1% coverage), reporting both order-level HC3 heteroskedasticity-consistent standard errors and CR1 chain-clustered standard errors (`G = 7` chains, `df = 6`). Panels A and B plot raw OLS lines with 95% confidence bands while listing Chain-FE slopes in the legend. Gross cost per 1,000 kcal climbed **+73.9 TL/year** (HC3 p = 8.9e-14, R^2 = 0.81), compared to **+29.0 TL/year** net (HC3 p = 0.00092, R^2 = 0.65). The formal paired slope difference (`Gross - Net`) is **+44.9 TL/year (95% CI [+29.5, +60.3], HC3 p = 5.3e-08; chain-clustered p = 0.011)**, and the protein cost gap is **+11.2 TL per 10g protein/year (HC3 p = 9.6e-09; chain-clustered p = 0.0079)**. The calorie divergence persists directionally and at alpha = 0.05 across five nutrition assumption checks (though cluster-7 p-values of 0.011 to 0.031 sit above the 0.0083 Bonferroni threshold): food-only (excluding beverages), no-proxy (excluding 13 Pizza Bulls orders), McDonald's +170 kcal sugary-drink adjustment (+43.9 TL/year, cluster-7 p = 0.012), Domino's size-midpoint +/-20% calorie perturbation (+46.1 / +44.0 TL/year, cluster-7 p <= 0.013), and excluding 8 Trendyol Go combo estimates (n = 138, +34.9 TL/year, cluster-7 p = 0.031).

For H5 (direct voucher effect), Two-Way Fixed Effects (`Chain + Month FE`) yields **-82.6 TL per 1,000 kcal** (chain-clustered p = 0.037; 13-order subsample p = 0.098; order-level HC3 p = 2.1e-06; gross markup -9.1 TL, p = 0.55) and `Chain FE + linear time trend` yields **-53.0 TL per 1,000 kcal** (chain-clustered p = 0.104; HC3 p = 0.00011; gross markup +8.2 TL, p = 0.51). Because four chains had 100% or 0% voucher use inside every chain-month cell, **only 13 orders across 4 mixed chain-month cells identify the Two-Way FE coefficient** (`Burger King Dec 2025: 3`, `Popeyes Nov 2024: 2`, `Popeyes Dec 2024: 6`, `Subway Nov 2025: 2`; 5 voucher vs. 8 no-voucher). Perturbation checks leave the 13-order estimate unchanged under Pizza Bulls, McDonald's, and Domino's adjustments (-84.8 TL/1k, p = 0.098), while dropping the 8 Trendyol Go combos leaves 8 mixed-cell orders (-36.8 TL/1k, p = 0.114; full Two-Way FE -75.5, cl7 p = 0.045). Within Popeyes during the dense core window (Oct 2024 - Jan 2026, n = 42, Panel C), voucher orders had lower median net cost (147.4 vs. 177.9 TL/1,000 kcal, Mann-Whitney p = 0.0014), whereas an unadjusted all-year Popeyes test (n = 51) is p = 0.16 because early-2024 no-voucher orders occurred at lower baseline prices.

*Caveat:* H5 evidence is conditional/suggestive because vouchers are self-selected and Two-Way identification rests on 13 orders in 4 mixed cells; H2 inference under 7-chain clustering has only 6 degrees of freedom, so chain-clustered p-values (p = 0.011 calorie, p = 0.0079 protein) should be read alongside order-level HC3 results rather than treating orders as fully independent. *Details:* [notebooks/03_nutrition_per_lira.ipynb](notebooks/03_nutrition_per_lira.ipynb).

### 4. Meal Size, Protein Density & Ordering Frequency (Honest Nulls)

![Solo vs multi-item calories per order and active ordering frequency across periods](figures/fig4_meal_size_and_frequency.png)

Defining multi-person/multi-item bundles strictly from menu labels and item quantities (`is_multi_bundle`, never from an outcome calorie threshold) leaves n = 108 solo orders. Inside solo orders, raw calorie slope is -158 kcal/year (p = 0.104, non-significant) and shrinks to **-84.7 kcal/year** (HC3 95% CI [-248, +79], p = 0.31; 7-chain clustered 95% CI [-266, +96], p = 0.30) with chain fixed effects. Similarly, protein density shows an apparent +2.40 g/1,000 kcal/year raw increase (p = 0.014) that disappears once chain fixed effects are added (**+0.83 g/year**, HC3 95% CI [-0.9, +2.6], p = 0.35; 7-chain clustered 95% CI [-1.1, +2.7], p = 0.33). Both nulls hold across all five nutrition perturbations (H3 HC3 p = 0.25 to 0.77, cl7 p = 0.26 to 0.82; H4 HC3 p = 0.24 to 0.43, cl7 p = 0.23 to 0.41). The 7-chain 95% confidence intervals exclude shrinkage larger than **266 kcal/year** for solo calories ([-266, +96]) and protein-density declines larger than **1.1 g/1,000 kcal/year** ([-1.1, +2.7]), with rough 80%-power detection bounds (approximated from 7 chain clusters, df = 6) around **248 kcal/year** and **2.6 g/1,000 kcal/year**, leaving modest shifts unexcluded. Ordering frequency per active calendar month peaked at **13.0** (14.1 per exact observed span month) in Spring 2025 before falling to **6.2** (8.0) in Fall 2025 and **2.5** (3.7) in Oct-Nov 2026.

*Caveat:* Lower post-return ordering frequency overlaps with schedule changes after Erasmus and is presented descriptively without a causal trend test. *Details:* [notebooks/05_hypothesis_tests.ipynb](notebooks/05_hypothesis_tests.ipynb).

### 5. Secondary Comparison: Erasmus EUR Totals (Istanbul vs. Kaunas Wolt)

![Istanbul vs Kaunas Wolt EUR order totals by period and Popeyes vs Kaunas KFC comparison](figures/fig5_istanbul_vs_kaunas_eur.png)

Converting Istanbul orders via official ECB monthly `EUR/TRY` rates (33.26 in Spring 2024 to 55.42 in Oct-Nov 2026) and comparing pooled 2025-2026 Istanbul orders (n = 112) against 28 Kaunas Wolt restaurant orders (Jan-Jun 2026) shows **lower Istanbul medians on both gross (11.76 vs. 13.82 EUR, p = 0.034) and net (9.41 vs. 11.40 EUR, p = 0.0001)**. Three individual periods (Fall 2024, Spring 2025, and sparse n = 5 Oct-Nov 2026) were non-significant on gross, while Spring 2024 and Fall 2025 were lower. In a fried-chicken comparison, median Istanbul Popeyes orders (2025-2026, n = 33) were 10.94 EUR gross / 9.63 EUR net vs. Kaunas KFC (n = 19) medians of 14.41 EUR gross / 11.66 EUR net (p = 0.0019 net). Restricting both chains to single-meal solo orders (excluding multi-combo and bucket bundles on both sides: Istanbul Popeyes n = 8 vs. Kaunas KFC n = 9) keeps the same direction at **8.77 vs. 11.44 EUR gross (p = 0.018)** and **7.92 vs. 11.31 EUR net (p = 0.060)**, with lower power at n = 8 vs. 9.

*Caveat:* These are unnormalized order totals spanning non-overlapping windows, different brands, and multi-person Kaunas KFC orders (such as `LT-019` and `LT-030`), not a pure purchasing-power price index. *Details:* [notebooks/04_fees_and_erasmus.ipynb](notebooks/04_fees_and_erasmus.ipynb).

---

## Consolidated Hypothesis Summary (`H1-H6`, Bonferroni alpha = 0.0083)

| ID | Hypothesis | Primary Specification | Estimate | HC3 / Test p | Chain-Clustered p (G=7) | Verdict |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **H1** | Gross TL / 1,000 kcal co-moves with TUIK Food CPI | Detrended Pearson r (k = 15 mos, n >= 3; non-regression) | r = 0.61 (n >= 5: r = 0.33) | 0.0159 (0.29) | n/a | Suggestive (fails Bonferroni & n >= 5; net r = 0.41, p = 0.13) |
| **H2** | Net calorie cost rose slower than gross cost | Paired Gross-Net diff, Chain FE (n = 146) | +44.9 TL/yr (+73.9 vs. +29.0) | 5.3e-08 | 0.011 (prot: 0.0079) | Supported at alpha = 0.05 (protein clears Bonferroni clustered; calorie clears HC3 & 0.05 clustered, misses 0.0083 clustered) |
| **H3** | Inflation reduced meal calories per order | Chain FE, non-outcome solo (n = 108) | -84.7 kcal/yr (cl7 CI [-266, +96]) | 0.306 | 0.296 (rough MDE ~248) | Null (95% CI excludes >266 kcal/yr shrinkage; modest shifts unexcluded; holds across 5 checks) |
| **H4** | Inflation degraded protein density (g / 1k kcal) | Chain FE (n = 146) | +0.83 g/yr (cl7 CI [-1.1, +2.7]) | 0.349 | 0.332 (rough MDE ~2.6) | Null (95% CI excludes >1.1 g/yr drop; raw gain reflects chain mix; holds across 5 checks) |
| **H5** | Vouchers are associated with lower net calorie cost | Two-Way Chain + Month FE (13 identifying orders) | -82.6 TL/1k (lin: -53.0) | 13-ord: 0.098 (HC3: 2.1e-06) | 0.037 (lin: 0.104) | Conditional / Suggestive (only 13 orders in 4 mixed cells; self-selected) |
| **H6** | Istanbul 2025-26 EUR totals differed from Kaunas | Mann-Whitney TR (n = 112) vs. LT (n = 28; non-regression) | Gross 11.76 vs. 13.82; Net 9.41 vs. 11.40 EUR | 0.034 / 0.0001 | n/a | Descriptive secondary: unnormalized order totals across periods/brands/baskets |

---

## Definitions, Data Provenance & Limitations

- **Key metric definitions:**
  - *Cost-per-calorie tracker:* `tl_per_1000_kcal_net = net_total / total_kcal * 1000` (and gross equivalent using `gross_items`).
  - *Non-outcome solo vs. multi-item bundle (`is_multi_bundle`):* An order is flagged as multi-item/multi-person only if its menu title matches the explicit multi-person/bucket pattern (`2 Kisilik`, `2-Person`, `2 People`, `3 Orta Boy`, `2 Orta Boy`, `2 Medium`, `Mac Menusu`, `8 Parca Tavuk`, `8 Adet Golden But`) or contains `>= 2` main priced meals (qty >= 2 or multiple mains >= 150 TL). No calorie threshold is used.
  - *Voucher:* Any order with `total_discount > 0` (app coupon or campaign discount; nominal TRY).
  - *Active calendar month vs. observed span:* Computed directly in `scripts/analysis_utils.py` from `orders.csv` (`year_month.nunique()` and `(max_date - min_date + 1) / 30.4375`).
- **Nutrition provenance tiers (`n = 152` TR orders; detailed in [data/reference/SOURCES.md](data/reference/SOURCES.md)):**
  - `official_chain` (13) and `mixed_chain_thirdparty` (65): Popeyes, Burger King, Subway, and Maydonoz Doner Yemeksepeti receipts plus McDonald's orders with itemized drinks (`TR-054`), using official chain pages supplemented by Turkish nutrition compilations (`fastkalori.com`, `neyediginibil.com`, `eatbetter.app`).
  - `chain_unlabeled_drink` (24): McDonald's combos whose side/drink line prints `Buyuk`/`Orta` without naming sugary vs. Zero soda (mapped to corresponding fries size + 0 kcal drink; 0 g protein impact; +170 kcal sugary-drink sensitivity tested in Notebook 03).
  - `size_midpoint` (23): Domino's pizzas mapped via classic-crust size midpoints (e.g., Medium 1,250 kcal between Margarita 1,071 and Bol Malzemos 1,368 kcal) because receipts omit topping names; +/-20% calorie sensitivity tested in Notebook 03.
  - `proxy` (13): Pizza Bulls orders mapped to size-matched Domino's/Popeyes equivalents.
  - `combo_estimate` (8): Trendyol Go orders lacking itemized sub-components, summed from chain component macros; exclusion sensitivity (`n = 138`) tested in Notebook 03.
  - `unmapped_local` (6): One-off local restaurants excluded from nutrition metrics.
- **Privacy & parsing checks:** Raw Gmail Takeout files stay gitignored locally in `data/raw/` and are absent from git history. [scripts/parse_receipts.py](scripts/parse_receipts.py) strips names, phone numbers, campus addresses, and raw order codes, explicitly verifies exclusion of 4 canceled orders and 28 Yemeksepeti Market grocery pickups, and confirms 0 total-reconciliation errors (>0.05 TL or EUR). The current processed CSVs omit exact-second timestamps while retaining `order_date`, `hour`, and `dayofweek` for timeline and EDA plots (earlier commits prior to Commit 13 still contain `order_datetime` in git history to preserve the original semester commit log).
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
├── figures/                            # 5 high-DPI (200 DPI) high data-ink summary figures
├── notebooks/
│   ├── 01_eda_orders.ipynb             # Timeline, chain share, gross vs net & voucher EDA
│   ├── 02_cpi_and_adaptation.ipynb     # Repeat-item tracker vs TUIK & detrended correlation
│   ├── 03_nutrition_per_lira.ipynb     # Chain FE nutrition-per-lira, clustered SEs & sensitivities
│   ├── 04_fees_and_erasmus.ipynb       # Fee/voucher decomposition & Istanbul vs Kaunas EUR
│   └── 05_hypothesis_tests.ipynb       # Non-outcome solo check, bootstrap CIs & H1-H6 table
├── scripts/
│   ├── analysis_utils.py               # Shared period, bundle, Chain FE, CR1 cluster & Tufte helpers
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
