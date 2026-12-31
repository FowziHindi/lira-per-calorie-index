# Chain Nutrition Reference Sources & Provenance Tiers

All nutrition figures in `chain_nutrition.csv` (98 canonical items: `kcal`, `protein_g`, `carbs_g`, `fat_g`) were compiled in December 2026 from Turkish chain product pages and third-party Turkish nutrition databases. Because receipts vary in item-level specificity across platforms and chains, every mapped Turkish order in `data/processed/orders_enriched.csv` carries an explicit `nutrition_tier` flag rather than a blanket "exact" label.

## Order-Level Provenance Tiers (`n = 152` Turkish Restaurant Orders)

1. **`official_chain` / `mixed_chain_thirdparty` (Popeyes, Burger King, Subway, Maydonoz Doner on Yemeksepeti):**
   - **Popeyes Turkiye:** Official product nutrition disclosures on `https://www.popeyes.com.tr` (Popeyes XL Sandwich, Popchicken, 2 Spicy Wings, 2 Tenders, Medium/Bucket Fries, Biscuit) supplemented by third-party Turkish compilations (`https://www.neyediginibil.com`, `https://www.fastkalori.com`) for 4-piece Nuggets, 4-piece Onion Rings, and Cheese Sticks. Multi-piece packs (`3`, `8`, `10` Nuggets; `12` Onion Rings) scale linearly from the 4-piece reference.
   - **Burger King Turkiye:** Official nutrition pages on `https://www.burgerking.com.tr` (King Beef Burger, Big King, BK King Nuggets 9-pc, Medium/Large Fries, Onion Rings).
   - **Subway Turkiye:** Official disclosures on `https://www.subway.com.tr` supplemented by `https://www.neyediginibil.com` and `https://eatbetter.app` (30 cm and 15 cm Teriyaki Chicken, Chicken Fillet, Tex-Mex, Baked Potato, Double Chocolate Chip Cookie).
   - **Maydonoz Doner:** `https://www.maydonozdoner.com` and `https://www.fastkalori.com` Turkish entries (Chicken/Beef Maytako, Medium/Large Chicken Doner Wraps) plus Algida Turkiye package labels (Magnum Mini, Maras Cup).
2. **`chain_unlabeled_drink` (McDonald's Yemeksepeti combo orders):**
   - Burger and nugget macros come from `https://www.mcdonalds.com.tr` and `https://eatbetter.app` (Double Big Mac, Big Mac, Double Quarter Pounder w/ Cheese, Double McChicken, 9-piece McNuggets, Big Tasty, Fries, McFlurry, Milkshakes).
   - However, 24 of 27 McDonald's receipts print combo sides/drinks only as `Buyuk`/`Orta`/`Large`/`Medium` without naming sugary vs. Zero soda. These map to the corresponding Fries size with 0 kcal assumed for the drink (matching the predominantly Zero-sugar habit across other chains, and 0 g impact on protein regardless).
3. **`size_midpoint` (Domino's Pizza, 23 orders):**
   - Yemeksepeti combo lines list pizza size (`Orta`, `Buyuk`, `XL`) without specifying topping or crust thickness. Pizzas use classic-crust midpoints (e.g., Medium 1,250 kcal between Domino's TR Margarita 1,071 kcal and Bol Malzemos 1,368 kcal) sourced from `https://www.dominos.com` and `https://www.fastkalori.com` (accessed Dec 2026), while Crispy Chicken Balls (10/20/30 pcs), Garlic Bread, and Chocolate Souffle use Domino's Turkiye entries on `https://www.fastkalori.com`.
4. **`proxy` (Pizza Bulls, 13 orders):**
   - Pizza Bulls does not publish an item-by-item online nutrition table. Its 13 orders are mapped to size-matched Domino's Turkiye and Popeyes Turkiye equivalents and flagged `nutrition_tier = "proxy"` for sensitivity testing.
5. **`combo_estimate` (Trendyol Go, 8 orders):**
   - Trendyol Go confirmation emails list only parent combo titles (`Teriyaki 30cm Menu`, `2 Kisilik Ekonomik Menu`, `Mac Menusu`, `Benim Ikilim`, `Ekonomix Menu`, `Algida Menusu`) without itemized sub-components. Totals are constructed by summing published chain component macros.
6. **`unmapped_local` (6 singleton local restaurants):**
   - Six one-off non-chain orders (`Aydinli Zurna Durum`, `Burger Yiyelim`, `Chinese & Sushi Express`, `Eyvan Kebap`, `Komagene`, `Kofteci Yusuf`) are excluded from nutrition metrics while remaining in spend and fee totals.

## Key Mapping Rules & Limitations

- **Parent quantity multiplication & zero double-counting:** When a receipt lists both a parent combo (`is_subitem = False`) and itemized leaf rows (`is_subitem = True`), only leaf rows are summed, and each leaf quantity is multiplied by its immediately preceding parent row's `qty`. On `TR-037` (`2 X Maxi XL Menu`, 624 TL = 2 x 312 TL), Yemeksepeti printed one combo's sub-items. On `TR-102` and `TR-104` (`2 X Maytako (Tavuk Donerden) 2 Adet`, 440 TL), receipt `TR-110` (June 18, 2025) confirms `1 X Maytako (Tavuk Donerden) 2 Adet` cost 220 TL and listed 2 Maytako sub-items; thus 440 TL (`qty = 2`) represents 2 packs of 2 (4 Maytakos = 2,016 kcal).
- **Domino's opt-out mistranslation:** Domino's English template prints `"Promotional Want Dessert"` inside its 4-line opt-out block (`I Dont Want Promotion`, `I Dont Want Promotional Sauce`, `Promotional Want Dessert`, `I Dont Want Promotional Drinks`), a mistranslation of `"Promosyon Tatli Istemiyorum"`. On `TR-128`, paid souffles appear separately alongside that opt-out block; on `TR-117`, no souffle was ordered.
- **Static 2026 nutrition table:** Applying December 2026 disclosures to 2023-2026 orders cannot detect silent vendor reformulations or gram-weight changes; if portions shrank over time without menu renaming, measured cost-per-calorie growth understates true nutrition inflation.
