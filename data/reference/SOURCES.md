# Chain Nutrition Reference Sources & Mapping Methodology

All nutrition figures in `chain_nutrition.csv` (`kcal`, `protein_g`, `carbs_g`, `fat_g`) come from published Turkish chain nutrition disclosures and Turkish nutrition compilations (accessed Dec 2026).

## Primary Sources by Chain

- **Popeyes Türkiye (`exact`, 51 orders):** Official product pages on `popeyes.com.tr` (Popeyes XL Sandwich, Popchicken, 2 Spicy Wings, 2 Tenders, Medium/Bucket Fries, Biscuit) supplemented by `neyediginibil.com` and `fastkalori.com` for 4-piece Nuggets, 4-piece Onion Rings, and Cheese Sticks. Multi-piece packs (`3`, `8`, `10` Nuggets; `12` Onion Rings) scale linearly from the published 4-piece unit.
- **McDonald's Türkiye (`exact`, 27 orders):** Official nutrition disclosures on `mcdonalds.com.tr` (Double Big Mac, Big Mac, Double Quarter Pounder w/ Cheese, Double McChicken, Medium/Large Fries, McFlurry, Milkshakes) supplemented by `eatbetter.app` for 9-piece Chicken McNuggets and Big Tasty.
- **Domino's Pizza Türkiye (`exact`, 23 orders):** `dominos.com` and `fastkalori.com` Turkish entries for Crispy Chicken Balls (`10/20/30` pcs), Chocolate Soufflé, Garlic Bread, and Medium/Large/XL classic-crust pizza midpoints (between Margarita and Bol Malzemos/Chicken variants, since Yemeksepeti combo receipts list pizza size without topping).
- **Burger King Türkiye (`exact`, 11 orders):** Official product tables on `burgerking.com.tr` (King Beef Burger, Big King, BK King Nuggets 9-pc, Medium/Large Fries, Onion Rings).
- **Maydonoz Döner (`exact`, 11 orders):** `maydonozdoner.com` and `fastkalori.com` Turkish entries (Chicken/Beef Maytako, Medium/Large Chicken Döner Wraps) plus Algida TR package labels for Magnum Mini and Maraş Cup.
- **Subway Türkiye (`exact`, 10 orders):** `subway.com.tr`, `neyediginibil.com`, and `eatbetter.app` entries (30 cm & 15 cm Teriyaki Chicken, Chicken Fillet, Tex-Mex, Baked Potato, Double Chocolate Chip Cookie).
- **Pizza Bulls (`proxy`, 13 orders):** Pizza Bulls does not publish an item-by-item online nutrition table. Its 13 orders are mapped to size- and topping-matched Domino's TR and Popeyes TR equivalents and flagged as `nutrition_tier = "proxy"` so downstream analyses run sensitivity checks both with and without them.
- **Local singletons (`unmapped_local`, 6 orders):** Six one-off non-chain orders (`Aydınlı Zurna Dürüm`, `Burger Yiyelim`, `Chinese & Sushi Express`, `Eyvan Kebap`, `Komagene`, `Köfteci Yusuf`) lack standardized chain disclosures and are kept out of nutrition averages while remaining in spend/fee totals.

## Key Modeling Assumptions

1. **Zero double-counting on combos:** When a receipt lists both a parent combo (`is_subitem = False`) and its itemized components (`is_subitem = True`), only the component leaf rows are summed. Parent combo nutrition is used only on Trendyol Go receipts (`n = 8`) where the email does not list sub-items.
2. **Unlabeled McDonald's combo drinks:** Yemeksepeti McDonald's combo lines print `Büyük` or `Orta` without specifying sugary vs. Zero soda. These map to the corresponding Fries size with `0 kcal` assumed for the drink (consistent with the user's predominantly Zero-sugar beverage orders across other chains, and `0 g` impact on protein regardless).
3. **Static 2026 nutrition values:** Values reflect current published menus across 2023–2026. If any chain quietly reduced portion weights without changing item names, real nutrition-per-lira declines would be larger than measured here (conservative lower bound).
