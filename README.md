# The Lira-per-Calorie Index: Did Inflation Shrink My Meals, or Did Delivery Vouchers Distort My Diet?

**Three Years of Personal Food Delivery Inflation, Voucher Adaptation, and Nutritional Purchasing Power in Istanbul (Dec 2023 - Dec 2026)**

> **DSA 210 (Introduction to Data Science) Term Project - Sabanci University**
> **Author:** Fowzi Hindi | **Data:** 152 Istanbul restaurant receipts (63,026.30 TL net) + 28 Kaunas Erasmus Wolt restaurant receipts + official TUIK CPI and ECB EUR/TRY benchmarks.

---

## Executive Summary (30-Second Read)

Headline Turkish Food CPI rose **+137.5%** from December 2023 to November 2026 (Restaurants CPI: **+165.4%**), and the median gross menu basket across these 152 Istanbul delivery orders tripled from **222 TL** to **675 TL**. Yet net out-of-pocket spend per order stayed nearly flat near **400 TL** for two full years (380 -> 411 -> 398 -> 425 TL) because voucher reliance climbed from **15.4%** to **100%**, cutting gross calorie inflation by **54%** (+85.3 vs. +39.0 TL per 1,000 kcal/year) and gross protein inflation by **60%** (+18.1 vs. +7.2 TL per 10g protein/year).

Looking at aggregate calories per order makes it appear that meal size stayed flat (+15 kcal/year, p = 0.91). Separating solo orders (n = 100) from 2-person and large bundles (n = 46) reveals **Simpson's Paradox**: multi-person bundle share rose from 0% to 56.7% by Fall 2025, masking a real **-176 kcal/year shrinkage inside solo meals (p = 0.012)** alongside a drop in active campus ordering from **13.0 to 2.5 orders/month**. Protein density did not collapse; inside solo orders it increased by **+3.47 g per 1,000 kcal/year (p = 0.0056)** as orders shifted toward chicken-heavy menus and Subway 30 cm subs.

| Headline Dimension | Observed Result | Benchmark / Control | Statistical Check |
| :--- | :--- | :--- | :--- |
| 3-Year Repeat Meal (`Popeyes Maxi XL`, n = 30) | +141.5% (207 -> 500 TL) | TUIK Food +137.5%, Restaurants +165.4% | Monthly gross TL/1k kcal vs. TUIK Food: r = 0.822 (p = 0.0002) |
| Net Spend Decoupling (Oct 2024 - Nov 2026) | Median net 380 - 425 TL | Median gross 475 -> 675 TL | Monthly net spend vs. TUIK Food: r = 0.318 (p = 0.25, n.s.) |
| Voucher Shield (Mapped TR orders, n = 146) | Net +39.0 TL/1k kcal/yr | Gross +85.3 TL/1k kcal/yr (-54%) | OLS p = 0.0014 (net), p = 8.6e-09 (gross) |
| Solo Meal Shrinkage vs. Protein Quality (n = 100) | -176 kcal/yr; +3.47 g protein/1k kcal/yr | Aggregate kcal: +15 kcal/yr (p = 0.91) | OLS p = 0.012 (kcal), p = 0.0056 (protein density) |
| Erasmus EUR Benchmark (TR 2025-26 vs. Kaunas) | IST Net 9.41 EUR (Oct-Nov 26: 7.67 EUR) | Kaunas Wolt Net 11.39 EUR (Gross 13.81 EUR) | Net p = 0.0001 (IST cheaper); Gross EUR hit EU parity (p = 0.14-0.43) |

---

## Key Findings

### 1. Recurring Delivery Menus Tracked (or Lagged) TUIK CPI, While Combos Quietly Restructured

![Matched-window recurring meals vs official TUIK CPI and gross vs net decoupling](figures/fig1_cpi_vs_basket.png)

Over the full 3-year window anchored by a dated December 3, 2026 Yemeksepeti menu snapshot (`data/external/current_menu_prices.csv`), Popeyes `Maxi XL Menu` rose **+141.5%** (207 to 500 TL), tracking official TUIK Food CPI (+137.5%) and All-Items CPI (+143.7%). Across five shorter 2024-2026 windows (`Pizza Bulls Kentucky Large` +68.9%, `McDonald's Double Big Mac Menu` +43.8%, `Popeyes 2-Person Economic` +32.9%, `Burger King King Beef` +29.7%, `Subway Teriyaki 30cm` +16.9%), sticker prices rose 12 to 32 percentage points slower than official Food CPI. Live December 2026 checks show chains offset slower list-price growth through bundle restructuring: Domino's retired its Large + Souffle bundle (Medium only), Popeyes moved XL Sandwiches behind +35 TL upgrades on its 2-person menu while trimming nuggets from 12 pieces to 4 nuggets plus 2 tenders, and standalone 10-piece Popeyes nuggets (260 TL) now cost more than the May 2025 full combo (224 TL). Across active months (k = 15 with n >= 3), gross order totals tracked TUIK Food CPI (r = 0.71, p = 0.003), while net paid spend decoupled (r = 0.32, p = 0.25).

*Full breakdown:* [notebooks/02_cpi_and_adaptation.ipynb](notebooks/02_cpi_and_adaptation.ipynb)

### 2. Net Bills Stayed Flat Near 400 TL Through Vouchers, While Platform Fees Stayed Under 1.1%

![Gross basket vs net spend plateau and voucher plus platform fee trajectory](figures/fig2_gross_vs_net_vouchers.png)

Across all 152 Turkish restaurant receipts, gross menu items totaled **77,541.20 TL**, delivery fees (427.70 TL) plus Yemeksepeti's misspelled `"Platfom Fee"` (119.80 TL, appearing on 64.5% of Fall 2025 orders) added **547.50 TL** (0.7% of gross), and vouchers/discounts removed **15,062.40 TL** across 105 orders to reach **63,026.30 TL** net paid. Mean discounts grew 34x from 5.92 TL/order in Spring 2024 to 200.94 TL/order in Oct-Nov 2026, keeping median net bills between 380 and 425 TL for two straight years.

*Full breakdown:* [notebooks/01_eda_orders.ipynb](notebooks/01_eda_orders.ipynb) and [notebooks/04_fees_and_erasmus.ipynb](notebooks/04_fees_and_erasmus.ipynb)

### 3. Vouchers Cut Calorie Inflation by 54% and Protein Inflation by 60% Without Degrading Macros

![Gross vs net calorie and protein inflation shields and voucher parity](figures/fig3_nutrition_per_lira.png)

Mapping 98 canonical chain items (`data/reference/chain_nutrition.csv`, documented in [data/reference/SOURCES.md](data/reference/SOURCES.md)) covered **146 of 152 Turkish orders (96.1%)**: 133 exact chain disclosures across Popeyes, McDonald's, Domino's, Burger King, Maydonoz Doner, and Subway, plus 13 Pizza Bulls orders flagged as `proxy`. Gross cost per 1,000 kcal climbed **+85.3 TL/year** (p = 8.6e-09), compared to **+39.0 TL/year** net (p = 0.0014). Cost per 10g of protein rose **+18.1 TL/year** gross vs. **+7.2 TL/year** net (p = 0.011). Both trends hold in exact-only (n = 133) and beverage-excluded food-only sensitivity checks.

Inside the dense core academic window (Oct 2024 - Jan 2026, controlling for calendar time), voucher orders (n = 95) had higher gross menu prices (524 vs. 480 TL, p = 0.00022) and higher gross TL/1,000 kcal (268 vs. 188 TL, p = 3.9e-05), yet 96 TL lower net spend (389 vs. 485 TL, p = 0.015), pulling net calorie cost back to parity (191 vs. 188 TL/1,000 kcal, p = 0.77) with no drop in protein density (p = 0.68). Checking within Popeyes alone (n = 42 core orders) confirms vouchers were not merely canceling fake sticker markups: within-chain voucher orders cut net calorie cost by **17%** (147.4 vs. 177.9 TL/1,000 kcal, Mann-Whitney p = 0.0013).

*Full breakdown:* [notebooks/03_nutrition_per_lira.ipynb](notebooks/03_nutrition_per_lira.ipynb)

### 4. Simpson's Paradox: Rising Bundle Share Masked Solo Meal Shrinkage and Lower Order Frequency

![Simpson's Paradox solo shrinkage vs aggregate flat trend and extensive margin drop](figures/fig4_simpsons_paradox.png)

Testing aggregate calories per order (n = 146) shows no downward slope (+15 kcal/year, p = 0.91). That aggregate hides two offsetting shifts: multi-person and large bundles (2-person combos, multi-pizza orders, or >= 2,500 kcal) expanded from **0%** of orders in Spring 2024 to **56.7%** in Fall 2025, while **solo orders (n = 100) shrank by -176 kcal/year (p = 0.012)** and increased in protein density (**+3.47 g per 1,000 kcal/year, p = 0.0056**). On the extensive margin, active campus ordering peaked at **13.0 orders/month** (5,542 TL/month) in Spring 2025, fell to **6.9 orders/month** in Fall 2025, and dropped to **2.5 orders/month** (1,122 TL/month) in Oct-Nov 2026.

*Full breakdown:* [notebooks/05_hypothesis_tests.ipynb](notebooks/05_hypothesis_tests.ipynb)

### 5. Erasmus Benchmark: Istanbul Gross EUR Reached Kaunas Parity, While Net EUR Stayed Cheaper

![Istanbul vs Kaunas Wolt EUR comparison and fried chicken chain benchmark](figures/fig5_istanbul_vs_kaunas_eur.png)

Converting all 152 Istanbul orders using official ECB monthly `EUR/TRY` rates (33.26 in Spring 2024 to 55.42 in Oct-Nov 2026) and comparing against 28 Kaunas Wolt restaurant orders from Jan-Jun 2026 separates sticker prices from actual payments. On gross menu prices, Istanbul reached Kaunas parity (11.83-12.91 EUR vs. 13.81 EUR, Mann-Whitney p = 0.14-0.43). On net paid totals, lira depreciation combined with larger Turkish vouchers pushed Istanbul median net spend down from 10.34 EUR (Fall 2024) to **7.67 EUR** (Oct-Nov 2026), remaining cheaper than Kaunas Wolt net (**11.39 EUR**, p = 0.0001 vs. 2025-2026 TR). In a direct fried-chicken match, Istanbul Popeyes (2025-2026, n = 33) averaged 9.63 EUR net vs. 11.66 EUR net at Kaunas KFC (n = 19, p = 0.0020).

*Full breakdown:* [notebooks/04_fees_and_erasmus.ipynb](notebooks/04_fees_and_erasmus.ipynb)

---

## Consolidated Hypothesis Tests (`H1-H6`)

| ID | Hypothesis | Test & Sample | Result | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **H1** | Gross calorie cost tracks TUIK Food CPI | Pearson r (k = 15 mos, n >= 3) | r = 0.822 (p = 0.0002) | Supported (net spend decoupled: r = 0.318, p = 0.25) |
| **H2** | Net TL / 1,000 kcal rose significantly over time | OLS + Spearman + 5k Bootstrap (n = 146) | +39.0 TL/yr (p = 0.0014) | Supported (54% slower than gross +85.3 TL/yr) |
| **H3** | Inflation shrank meal calories per order | OLS All (n = 146) vs. Solo (n = 100) | -176 kcal/yr solo (p = 0.012) | Simpson's Paradox: flat overall (p = 0.91), shrank in solo meals |
| **H4** | Inflation degraded protein density (g / 1k kcal) | OLS + Spearman Solo (n = 100) | +3.47 g/yr (p = 0.0056) | Rejected (protein density rose) |
| **H5** | Within-chain vouchers reduced net calorie cost | Mann-Whitney Popeyes core (n = 42) | 147.4 vs. 177.9 TL/1k (p = 0.0013) | Supported (-17% real net savings inside Popeyes) |
| **H6** | Istanbul net EUR spend matched Kaunas Wolt | Mann-Whitney TR 2025-26 vs. LT (n = 28) | 9.41 vs. 11.39 EUR (p = 0.0001) | Rejected on Net (cheaper in IST); parity on Gross EUR |

---

## Data Pipeline, Methodology & Limitations

- **Privacy & Data Integrity:** Raw Gmail Takeout exports (`data/raw/food apps.zip`) are gitignored and remain local. [scripts/parse_receipts.py](scripts/parse_receipts.py) parses Yemeksepeti HTML, Trendyol Go HTML, and Wolt PDF attachments, removes all PII (name, phone, campus address, raw order IDs), drops 4 canceled Yemeksepeti orders and 28 Yemeksepeti Market grocery pickups, flags 3 Kaunas grocery orders (`is_grocery=True`), and verifies **0 total-reconciliation mismatches (>0.05 TL or EUR)** across all 183 delivered orders.
- **Zero Double-Counting on Combos:** [scripts/map_nutrition.py](scripts/map_nutrition.py) aggregates nutrition on leaf sub-items only whenever a receipt lists combo components, using parent combo totals only on the 8 Trendyol Go emails without sub-item breakdowns.
- **Scope Limits & Sensitivity Checks:**
  1. *Single-consumer scope (N = 1):* Findings describe one university student's delivery adaptation rather than national consumer behavior.
  2. *Sparse post-Erasmus return window (n = 5 in Oct-Nov 2026):* Notebook 05 includes pre-Erasmus-only regressions (n = 141) and non-parametric Kruskal-Wallis / Spearman tests. Dropping Oct-Nov 2026 preserves gross/net calorie trends (p <= 0.024) while softening aggregate net protein-cost slope (p = 0.116), though solo-order protein-cost growth remains significant (p = 0.00045).
  3. *Static 2026 nutrition disclosures:* Nutrition tables reflect current published menus. If chains quietly reduced item gram weights between 2023 and 2026 without renaming items, measured nutrition-per-lira inflation serves as a conservative lower bound.
  4. *Proxy & drink assumptions:* Pizza Bulls (n = 13) uses size-matched Domino's/Popeyes equivalents flagged as `proxy`, and unlabeled McDonald's combo drinks (`Buyuk`/`Orta`) are treated as 0 kcal (zero protein impact). Both exact-only (n = 133) and beverage-free food-only checks reproduce all main conclusions.

---

## Repository Structure & Reproducibility

```text
lira-per-calorie-index/
├── data/
│   ├── external/
│   │   ├── current_menu_prices.csv     # Dec 3, 2026 live Yemeksepeti menu snapshot (9 items)
│   │   ├── ecb_eur_try.csv             # Official ECB monthly EUR/TRY (37 months)
│   │   └── tuik_cpi.csv                # Official OECD/TUIK CPI All/Food/Restaurants (37 months)
│   ├── processed/
│   │   ├── order_items.csv             # Anonymized line items & combo sub-items (1,541 rows)
│   │   ├── orders.csv                  # Anonymized reconciled orders (183 rows: 152 TR, 31 LT)
│   │   └── orders_enriched.csv         # Orders joined with chain macros, TUIK CPI, and ECB FX
│   └── reference/
│       ├── SOURCES.md                  # Chain nutrition citations and mapping rules
│       └── chain_nutrition.csv         # 98 canonical chain items across 7 Turkish chains
├── figures/                            # 5 high-DPI (200 DPI) summary figures for README
├── notebooks/
│   ├── 01_eda_orders.ipynb             # Timeline, chain share, gross vs net & voucher EDA
│   ├── 02_cpi_and_adaptation.ipynb     # Matched-window repeat CPI vs TUIK & decoupling
│   ├── 03_nutrition_per_lira.ipynb     # Lira-per-calorie, protein cost & voucher mechanism
│   ├── 04_fees_and_erasmus.ipynb       # Fee/voucher decomposition & Istanbul vs Kaunas EUR
│   └── 05_hypothesis_tests.ipynb       # Simpson's Paradox, extensive margin, bootstrap & H1-H6
├── scripts/
│   ├── fetch_benchmarks.py             # Fetches OECD/TUIK CPI & ECB FX via public SDMX APIs
│   ├── generate_figures.py             # Reproduces all 5 PNGs in figures/
│   ├── map_nutrition.py                # Joins nutrition, CPI & FX with coverage assertions
│   └── parse_receipts.py               # Parses local Gmail Takeout archive (gitignored)
├── .gitignore
├── requirements.txt
└── README.md
```

To reproduce all enriched tables, figures, and notebooks from the committed anonymized datasets (Python 3.10+):

```bash
pip install -r requirements.txt
python scripts/fetch_benchmarks.py
python scripts/map_nutrition.py
python scripts/generate_figures.py
```
