# The Lira-per-Calorie Index

**Personal Food Delivery Inflation and Nutritional Purchasing Power in Istanbul (Dec 2023 - Nov 2026)**

> **DSA 210 (Introduction to Data Science) Term Project — Sabanci University**
> **Status:** Milestone 1 complete (receipt ingestion, anonymization, and reconciliation). External CPI/FX benchmarks, chain nutrition mapping, and statistical analysis will be added in subsequent milestones.

## Motivation

Headline inflation numbers report national averages across hundreds of household goods, hiding what a university student actually pays for everyday meals. Using three years of personal food delivery receipts from Gmail Takeout (152 delivered Turkish restaurant orders totaling 63,026.30 TL net paid, plus 31 Erasmus-period Wolt orders in Kaunas, Lithuania), this project builds a personal delivery price index, compares it against official TURKSTAT (TUIK) food and restaurant CPI, and measures how nutritional purchasing power (`TL per 1,000 kcal` and `TL per 10g protein`) shifted over time.

## Research Questions

1. **Personal Delivery CPI vs. TUIK:** Did fixed-basket prices of recurring chain delivery meals rise faster or slower than official Turkish Food CPI (`CP01`) and Restaurants/Catering CPI (`CP111`) between December 2023 and November 2026?
2. **Nutrition per Lira (Personal Impact):** How did the cost of 1,000 kcal and 10g of protein change over time across chain orders, and did the protein-to-calorie ratio drop as prices climbed?
3. **Platform Price Decomposition:** How much of the effective cost change came from menu price hikes versus delivery fees, platform fees, and disappearing vouchers/discounts?
4. **Substitution & Erasmus Benchmark:** How does actual spend per order compare against a fixed basket of repeat items, and how do late-2026 Istanbul delivery prices compare in EUR against 28 Kaunas restaurant orders from Jan-Jun 2026?

## Dataset Summary (Milestone 1)

Raw Gmail Takeout receipts (`food apps.mbox`) stay outside this public repository to protect personal data. [scripts/parse_receipts.py](scripts/parse_receipts.py) parses the raw archive locally, strips all PII (name, phone number, campus address, and original order codes), removes 4 canceled Yemeksepeti orders and 28 Yemeksepeti Market grocery/household pickups, and writes reconciled anonymized tables to `data/processed/`.

| Subset | Platform(s) | Date Range | Orders | Item Rows | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| Turkey (Restaurant) | Yemeksepeti (144), Trendyol Go (8) | 2023-12-28 to 2026-11-16 | 152 | 1,352 | 95.4% from 7 chains; 0 reconciliation mismatches (`>0.05 TL`) |
| Lithuania (Erasmus) | Wolt (PDF attachments) | 2026-01-29 to 2026-06-29 | 31 | 189 | 28 restaurant + 3 grocery (`is_grocery=True`); 0 mismatches (`>0.05 EUR`) |

Top 7 Turkish chains cover 145 of 152 orders (Popeyes 52, McDonald's 27, Domino's Pizza 23, Pizza Bulls 13, Maydonoz Doner 11, Subway 10, Burger King 9), enabling published chain nutrition lookups in Milestone 3. Across Turkish orders, gross menu items total 77,541.20 TL, vouchers and discounts remove 15,062.40 TL across 105 orders, and delivery plus platform fees add 547.50 TL, reconciling to 63,026.30 TL net paid.

### Processed Files

- `data/processed/orders.csv`: One row per delivered order (`order_id`, timestamps, `country`, `platform`, `seller`, `is_grocery`, `currency`, `gross_items`, `delivery_fee`, `platform_fee`, `voucher`, `restaurant_discount`, `total_discount`, `net_total`, `recon_diff`, `n_priced_items`).
- `data/processed/order_items.csv`: Itemized lines and combo sub-items linked by `order_id` (`qty`, `item_name`, `parent_item`, `is_subitem`, `line_price`).

## Repository Structure

```text
lira-per-calorie-index/
├── data/
│   └── processed/
│       ├── orders.csv
│       └── order_items.csv
├── scripts/
│   └── parse_receipts.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Milestone Plan

- [x] **Milestone 1 (Nov 2026):** Receipt ingestion, PII removal, total reconciliation, and repository setup.
- [ ] **Milestone 2 (Early Dec 2026):** Official TUIK Food/Restaurant CPI and ECB `EUR/TRY` benchmark collection.
- [ ] **Milestone 3 (Mid Dec 2026):** Sourced nutrition table for the 7 Turkish chains and Lithuania benchmarks, joined to `order_items.csv`.
- [ ] **Milestone 4 (Late Dec 2026):** Fixed-basket CPI index, nutrition-per-lira trends, fee/discount decomposition, and statistical hypothesis tests.
- [ ] **Milestone 5 (Early Jan 2027):** Final notebooks, charts, and summary presentation in `README.md`.
