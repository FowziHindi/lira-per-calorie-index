"""Map anonymized order_items.csv to verified chain nutrition and merge CPI/FX benchmarks."""
from pathlib import Path
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
PROC_DIR = REPO_ROOT / "data" / "processed"
REF_DIR = REPO_ROOT / "data" / "reference"
EXT_DIR = REPO_ROOT / "data" / "external"

CHAIN_SELLERS = {
    "Popeyes",
    "McDonald's",
    "Domino's Pizza",
    "Burger King",
    "Maydonoz Döner",
    "Subway",
    "Pizza Bulls",
}

OFFICIAL_DOMAINS = ("popeyes.com.tr", "mcdonalds.com.tr", "burgerking.com.tr", "subway.com.tr")


def norm(s):
    return (
        str(s)
        .replace("İ", "i")
        .replace("I", "ı")
        .replace("&#39;", "'")
        .replace("’", "'")
        .lower()
        .strip()
    )


def map_item(seller, raw_name):
    """Map (seller, raw_item_name) -> (lookup_seller, canonical_item).

    Order of precedence:
    1. Receipt opt-out lines (zero-calorie non-food lines).
    2. Chain-specific food items BEFORE generic sauce matching so items like
       'Trüf Mayonezli King Beef Burger' or 'Tavuklu Barbekü Brioche' never
       collide with generic sauce keywords.
    3. Shared beverages and standalone dipping sauces.
    """
    t = norm(raw_name)

    # 1. Opt-out / no-item receipt lines
    # Note: Domino's English template prints "Promotional Want Dessert" inside its
    # 4-line opt-out block (mistranslation of "Promosyon Tatli Istemiyorum", confirmed
    # on TR-117 and TR-128 where ordered souffles appear separately).
    if (
        t in {"no", "istemiyorum", "no promotion"}
        or "istemiyorum" in t
        or "don't want" in t
        or "dont want" in t
        or "no promotional" in t
        or "no dessert" in t
        or "no extra drink" in t
        or t == "promotional want dessert"
    ):
        return ("ALL", "Opt-Out / No Item")

    # 2. Chain-specific food items (matched BEFORE sauces to prevent keyword collisions)
    if seller == "Popeyes":
        if "smoky xl" in t:
            return (seller, "Smoky XL Sandwich")
        if "xl sandviç" in t or "xl sandwich" in t:
            return (seller, "Popeyes XL Sandwich")
        if "popchicken" in t:
            return (seller, "Popchicken Sandwich")
        if "tavukburger" in t:
            return (seller, "Tavukburger")
        if "kanat" in t or "wings" in t:
            return (seller, "2 Spicy Wings")
        if "tenders" in t:
            return (seller, "2 Tenders")
        if "10'lu" in t or "10-piece" in t:
            return (seller, "10 Nuggets")
        if "8'li" in t or "8-piece" in t:
            return (seller, "8 Nuggets")
        if "4'lü nuggets" in t or "4-piece nuggets" in t:
            return (seller, "4 Nuggets")
        if "3'lü" in t and "nuggets" in t:
            return (seller, "3 Nuggets")
        if "8 parça tavuk" in t:
            return (seller, "8 Piece Chicken")
        if "golden but" in t:
            return (seller, "8 Golden Drumsticks")
        if "cage fries" in t:
            return (seller, "Cajun Fries Medium")
        if "patates" in t or "fries" in t:
            if "kova" in t or "bucket" in t:
                return (seller, "Fries Bucket")
            if "mega" in t:
                return (seller, "Fries Mega")
            if "büyük" in t or "large" in t:
                return (seller, "Fries Large")
            return (seller, "Fries Medium")
        if "soğan halkası" in t or "onion rings" in t:
            return (seller, "12 Onion Rings" if "12" in t else "4 Onion Rings")
        if "cheese sticks" in t:
            return (seller, "6 Cheese Sticks")
        if "biscuit" in t:
            return (seller, "Biscuit")
        if "2 kişilik ekonomik" in t:
            return (seller, "2-Person Economic Menu (TG)")
        if "ekonomix" in t:
            return (seller, "Ekonomix Menu (TG)")

    elif seller == "McDonald's":
        if "double big mac" in t:
            return (seller, "Double Big Mac")
        if "big mac" in t:
            return (seller, "Big Mac")
        if "double quarter pounder" in t:
            return (seller, "Double Quarter Pounder w/ Cheese")
        if "double mcchicken" in t:
            return (seller, "Double McChicken")
        if "mcchicken" in t:
            return (seller, "McChicken")
        if "tavuklu big tasty" in t:
            return (seller, "Big Tasty Chicken")
        if "big tasty" in t:
            return (seller, "Big Tasty Classic")
        if "mcnuggets" in t:
            return (seller, "6 Chicken McNuggets" if "6" in t else "9 Chicken McNuggets")
        if t in {"büyük", "large"}:
            return (seller, "Fries Large (Combo/Side)")
        if t in {"orta", "medium"} or "patates kızartması (orta)" in t:
            return (seller, "Fries Medium (Combo/Side)")
        if "mcflurry" in t:
            return (seller, "McFlurry")
        if "milkshake" in t:
            return (seller, "Milkshake Medium" if "orta" in t else "Milkshake Large")
        if "cookie" in t:
            return (seller, "Hazelnut Cookie")

    elif seller == "Burger King":
        if "king beef" in t:
            return (seller, "King Beef Burger")
        if "double big king" in t:
            return (seller, "Double Big King")
        if "chicken big king" in t:
            return (seller, "Chicken Big King")
        if "big king" in t:
            return (seller, "Big King")
        if "king chicken" in t:
            return (seller, "King Chicken")
        if "brioche" in t:
            return (seller, "BBQ Chicken Brioche")
        if "texas smokehouse" in t:
            return (seller, "Texas Smokehouse Burger")
        if "nuggets" in t:
            return (seller, "9 BK King Nuggets")
        if "tenders" in t:
            return (seller, "6 Chicken Tenders")
        if "çıtır peynir" in t:
            return (seller, "6 Crispy Cheese")
        if "patates" in t or "fries" in t:
            if "bucket" in t or "kova" in t:
                return (seller, "Fries Bucket")
            if "king" in t:
                return (seller, "Fries King")
            if "büyük" in t or "large" in t:
                return (seller, "Fries Large")
            return (seller, "Fries Medium")
        if "soğan halkaları" in t or "onion rings" in t:
            return (seller, "4 Onion Rings" if "4" in t else "6 Onion Rings")
        if "milkshake" in t:
            return (seller, "Milkshake Large")
        if "benim ikilim" in t:
            return (seller, "Benim Ikilim Menu (TG)")
        if "maç menüsü" in t:
            return (seller, "Mac Menusu (TG)")

    elif seller == "Domino's Pizza":
        if "tavuk topları" in t.replace("-", " "):
            if "30" in t:
                return (seller, "30 Crispy Chicken Balls")
            if "20" in t:
                return (seller, "20 Crispy Chicken Balls")
            return (seller, "10 Crispy Chicken Balls")
        if "sufle" in t or "soufflé" in t or "souffle" in t:
            return (seller, "Chocolate Souffle")
        if "patates" in t:
            return (seller, "Fries Medium")
        if "garlic bread" in t:
            return (seller, "Garlic Bread")
        if "pizza" in t:
            if "xl" in t:
                return (seller, "XL Pizza")
            if "büyük" in t or "large" in t:
                return (seller, "Large Pizza")
            return (seller, "Medium Pizza")

    elif seller == "Subway":
        if "teriyaki" in t and "menü" in t:
            return (seller, "Teriyaki Chicken 30cm Menu (TG)")
        if "teriyaki" in t:
            return (seller, "Teriyaki Chicken Sub 15cm" if "15" in t else "Teriyaki Chicken Sub 30cm")
        if "tavuk fileto" in t:
            return (seller, "Chicken Fillet Sub 30cm")
        if "tex-mex" in t:
            return (seller, "Tex-Mex Sub 30cm")
        if "patates" in t or "potato" in t:
            return (seller, "Baked Potato")
        if "kurabiye" in t or "cookie" in t:
            return (seller, "Cookie")

    elif seller == "Maydonoz Döner":
        if "algida menüsü" in t:
            return (seller, "Algida Maytako Menu (TG)")
        if "maytako" in t:
            return (seller, "Maytako Beef Doner" if "et döner" in t else "Maytako Chicken Doner")
        if "large dürüm" in t:
            return (seller, "Chicken Doner Wrap Large")
        if "medium dürüm" in t:
            return (seller, "Chicken Doner Wrap Medium")
        if "2'li külah patates" in t:
            return (seller, "2x Cone Fries")
        if "külah patates" in t:
            return (seller, "Cone Fries")
        if "magnum mini" in t:
            return (seller, "Magnum Mini")
        if "maraş" in t:
            return (seller, "Algida Maras Cup 100ml")

    elif seller == "Pizza Bulls":
        if "sufle" in t or "soufflé" in t or "souffle" in t:
            return (seller, "Chocolate Souffle")
        if "soğan halkası" in t:
            return (seller, "8 Onion Rings")
        if "tavuk but" in t:
            return (seller, "4 Chicken Drumsticks")
        if "pizza" in t or "four cheese" in t:
            if "büyük" in t or "large" in t:
                return (seller, "Large Pizza")
            return (seller, "Medium Pizza")

    # 3. Drinks (shared across chains)
    if any(k in t for k in ("zero", "pepsi max", "coca-cola light", "pet su", "su (50", "water (50")):
        return ("ALL", "Zero-Cal Drink / Water")
    if "ayran" in t or "buttermilk" in t:
        return ("ALL", "Ayran 27cl")
    if "fuse tea" in t:
        return ("ALL", "Iced Tea 1L" if "1 l" in t else "Iced Tea 33cl")
    if any(k in t for k in ("coca-cola", "fanta", "sprite", "pepsi")):
        return ("ALL", "Sugary Drink 1L" if "1 l" in t else "Sugary Drink 33cl")

    # 4. Standalone dipping sauces (matched AFTER chain foods)
    if "x-large chipotle" in t:
        return ("ALL", "XL Chipotle Sauce (80g)")
    if "barbekü & buffalo" in t or "barbecue & buffalo" in t or "2 buffalo & 2 ranch" in t:
        return ("ALL", "4-Sauce Promo Pack")
    if any(
        k in t
        for k in (
            "mayonez",
            "mayonnaise",
            "chipotle",
            "ranch",
            "garlic sos",
            "ballı hardal sos",
            "hardal sos",
        )
    ):
        return ("ALL", "Creamy Dip Sauce (25g)")
    if any(
        k in t
        for k in (
            "ketçap",
            "ketchup",
            "buffalo",
            "barbekü sos",
            "barbeque sos",
            "barbecue sauce",
            "acı sos",
            "hot sauce",
            "sriracha",
        )
    ):
        return ("ALL", "Light Dip Sauce (20g)")

    return (None, None)


def attach_parent_context(tr_items):
    """Link each sub-item to its immediately preceding parent row so parent qty multiplies sub-item qty."""
    tr_items = tr_items.sort_values(["order_id", "item_seq"]).copy()
    parent_seqs = []
    parent_qtys = []
    cur_oid, cur_pseq, cur_pqty = None, None, 1
    for r in tr_items.itertuples():
        if r.order_id != cur_oid or not r.is_subitem:
            cur_oid = r.order_id
            cur_pseq = r.item_seq
            cur_pqty = int(r.qty)
        parent_seqs.append(cur_pseq)
        parent_qtys.append(cur_pqty)
    tr_items["parent_seq"] = parent_seqs
    tr_items["parent_qty"] = parent_qtys

    has_sub = (
        tr_items.groupby(["order_id", "parent_seq"])["is_subitem"]
        .any()
        .rename("parent_has_sub")
    )
    tr_items = tr_items.merge(has_sub, on=["order_id", "parent_seq"])
    leaves = tr_items[(tr_items["is_subitem"]) | (~tr_items["parent_has_sub"])].copy()
    # When Yemeksepeti prints a qty>1 parent combo with a single set of sub-items, multiply leaf qty by parent_qty.
    leaves["effective_qty"] = np.where(leaves["is_subitem"], leaves["qty"] * leaves["parent_qty"], leaves["qty"])
    return leaves


def classify_order_tier(sub_df, seller, platform):
    """Transparent nutrition provenance tier (never overstating third-party/midpoint/proxy rows)."""
    if seller == "Pizza Bulls":
        return "proxy"
    if seller == "Domino's Pizza":
        return "size_midpoint"
    if platform == "Trendyol Go":
        return "combo_estimate"
    if seller == "McDonald's" and sub_df["canonical_item"].str.contains("Combo/Side").any() and not (sub_df["category"] == "drink").any():
        return "chain_unlabeled_drink"
    srcs = sub_df.loc[sub_df["category"].isin(["main", "chicken", "side", "combo"]), "source"].astype(str)
    if srcs.apply(lambda s: any(d in s.lower() for d in OFFICIAL_DOMAINS) and "fastkalori" not in s.lower() and "neyediginibil" not in s.lower() and "eatbetter" not in s.lower()).all():
        return "official_chain"
    return "mixed_chain_thirdparty"


def main():
    orders = pd.read_csv(PROC_DIR / "orders.csv")
    items = pd.read_csv(PROC_DIR / "order_items.csv")
    nut = pd.read_csv(REF_DIR / "chain_nutrition.csv")
    cpi = pd.read_csv(EXT_DIR / "tuik_cpi.csv")
    fx = pd.read_csv(EXT_DIR / "ecb_eur_try.csv")

    nut_lookup = nut.set_index(["seller", "canonical_item"]).to_dict("index")

    tr_items = items[items["country"] == "TR"].copy()
    leaves = attach_parent_context(tr_items)

    chain_leaves = leaves[leaves["seller"].isin(CHAIN_SELLERS)].copy()
    mapped = [map_item(s, n) for s, n in zip(chain_leaves["seller"], chain_leaves["item_name"])]
    chain_leaves["lookup_seller"] = [m[0] for m in mapped]
    chain_leaves["canonical_item"] = [m[1] for m in mapped]

    unmapped = chain_leaves[chain_leaves["canonical_item"].isna()][["seller", "item_name"]].drop_duplicates()
    assert len(unmapped) == 0, f"Unmapped items in top 7 chains:\n{unmapped.to_string(index=False)}"

    def get_macro(row, field):
        key = (row["lookup_seller"], row["canonical_item"])
        assert key in nut_lookup, f"Missing reference key in chain_nutrition.csv: {key}"
        return nut_lookup[key][field]

    for col in ["kcal", "protein_g", "carbs_g", "fat_g"]:
        chain_leaves[col] = [get_macro(r, col) * r["effective_qty"] for _, r in chain_leaves.iterrows()]
    chain_leaves["category"] = [get_macro(r, "category") for _, r in chain_leaves.iterrows()]
    chain_leaves["source"] = [get_macro(r, "source") for _, r in chain_leaves.iterrows()]
    chain_leaves["food_only_kcal"] = np.where(chain_leaves["category"] == "drink", 0.0, chain_leaves["kcal"])

    # Targeted regression assertions (audit fixes)
    food_as_sauce = chain_leaves[
        (chain_leaves["category"] == "sauce")
        & (chain_leaves["item_name"].str.contains("burger|pizza|sandviç|sandwich|brioche", case=False, na=False))
    ]
    assert len(food_as_sauce) == 0, f"Food item misclassified as sauce:\n{food_as_sauce[['order_id', 'item_name']]}"
    kb_mapped = chain_leaves[chain_leaves["order_id"].isin(["TR-071", "TR-074", "TR-078"]) & (chain_leaves["canonical_item"] == "King Beef Burger")]
    assert len(kb_mapped) == 3, f"Expected 3 King Beef Burgers in TR-071/074/078, got {len(kb_mapped)}"

    # Order-level aggregation
    agg_rows = []
    for oid, g in chain_leaves.groupby("order_id"):
        seller = g["seller"].iloc[0]
        platform = g["platform"].iloc[0]
        agg_rows.append({
            "order_id": oid,
            "total_kcal": g["kcal"].sum(),
            "food_only_kcal": g["food_only_kcal"].sum(),
            "total_protein_g": g["protein_g"].sum(),
            "total_carbs_g": g["carbs_g"].sum(),
            "total_fat_g": g["fat_g"].sum(),
            "n_nutrition_items": int(g.loc[g["category"] != "opt_out", "effective_qty"].sum()),
            "nutrition_tier": classify_order_tier(g, seller, platform),
            "is_nutrition_mapped": True,
        })
    agg = pd.DataFrame(agg_rows)

    df = orders.merge(agg, on="order_id", how="left")
    df["is_nutrition_mapped"] = df["is_nutrition_mapped"].fillna(False)
    df["nutrition_tier"] = np.where(
        df["country"] == "LT",
        "lt_benchmark",
        df["nutrition_tier"].fillna("unmapped_local"),
    )
    df = df.merge(
        cpi[["year_month", "idx_all_dec23", "idx_food_dec23", "idx_restaurants_dec23"]],
        on="year_month",
        how="left",
    ).merge(fx[["year_month", "eur_try"]], on="year_month", how="left")

    df["discount_rate"] = (df["total_discount"] / df["gross_items"]).round(4)
    df["fee_share"] = ((df["delivery_fee"] + df["platform_fee"]) / df["gross_items"]).round(4)
    df["net_total_eur"] = np.where(df["country"] == "TR", df["net_total"] / df["eur_try"], df["net_total"]).round(2)
    df["gross_items_eur"] = np.where(df["country"] == "TR", df["gross_items"] / df["eur_try"], df["gross_items"]).round(2)

    valid_nut = (df["country"] == "TR") & (df["total_kcal"] > 0)
    df["tl_per_1000_kcal_net"] = np.where(valid_nut, df["net_total"] / df["total_kcal"] * 1000, np.nan).round(2)
    df["tl_per_1000_kcal_gross"] = np.where(valid_nut, df["gross_items"] / df["total_kcal"] * 1000, np.nan).round(2)
    df["tl_per_10g_protein_net"] = np.where(
        valid_nut & (df["total_protein_g"] > 0), df["net_total"] / df["total_protein_g"] * 10, np.nan
    ).round(2)
    df["tl_per_10g_protein_gross"] = np.where(
        valid_nut & (df["total_protein_g"] > 0), df["gross_items"] / df["total_protein_g"] * 10, np.nan
    ).round(2)
    df["protein_per_1000_kcal"] = np.where(valid_nut, df["total_protein_g"] / df["total_kcal"] * 1000, np.nan).round(2)
    df["protein_cal_pct"] = np.where(valid_nut, df["total_protein_g"] * 4 / df["total_kcal"] * 100, np.nan).round(1)

    for col in ["total_kcal", "food_only_kcal", "total_protein_g", "total_carbs_g", "total_fat_g"]:
        df[col] = df[col].round(1)

    # Targeted order-level regression checks
    tr_mapped = df[(df["country"] == "TR") & (df["is_nutrition_mapped"])]
    assert len(tr_mapped) == 146, f"Expected 146 mapped TR orders, got {len(tr_mapped)}"
    by_id = df.set_index("order_id")
    for oid in ["TR-071", "TR-074", "TR-078"]:
        assert by_id.loc[oid, "total_kcal"] > 2200 and by_id.loc[oid, "total_protein_g"] > 74, f"King Beef check failed on {oid}"
    assert by_id.loc["TR-037", "total_kcal"] > 3200, f"TR-037 parent qty multiplication failed: {by_id.loc['TR-037', 'total_kcal']}"
    # Note on TR-102 & TR-104: TR-110 proves 1x "Maytako (Tavuk Donerden) 2 Adet" costs 220 TL
    # and prints 2 subitems; TR-102 and TR-104 are qty=2 at 440 TL (2 packs x 2 = 4 Maytakos = 2,016 kcal).
    assert by_id.loc["TR-102", "total_kcal"] == 2016.0 and by_id.loc["TR-104", "total_kcal"] == 2016.0, "Maytako 2x2 qty multiplication failed"
    assert by_id.loc["TR-054", "nutrition_tier"] != "chain_unlabeled_drink", "TR-054 has explicit 1L Coca-Cola and must not be unlabeled drink"
    assert (df["nutrition_tier"] == "chain_unlabeled_drink").sum() == 24, "Expected exactly 24 McDonald's unlabeled-drink orders"

    out_path = PROC_DIR / "orders_enriched.csv"
    df.to_csv(out_path, index=False)

    print(f"Saved {out_path.name} ({len(df)} orders)")
    print("TR nutrition_tier counts:", df[df["country"] == "TR"]["nutrition_tier"].value_counts().to_dict())
    print("Fixed audit orders check:")
    print(by_id.loc[["TR-037", "TR-071", "TR-074", "TR-078", "TR-102", "TR-104"], ["seller", "gross_items", "total_kcal", "total_protein_g", "tl_per_1000_kcal_net"]].to_string())


if __name__ == "__main__":
    main()
