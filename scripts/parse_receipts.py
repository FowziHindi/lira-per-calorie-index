"""Parse Gmail Takeout mbox (Yemeksepeti, Trendyol Go, Wolt) into anonymized CSVs."""
import io
import mailbox
import os
import re
import tempfile
import zipfile
from email.header import decode_header
from email.utils import parsedate_to_datetime
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parent.parent
ZIP_PATH = REPO_ROOT / "data" / "raw" / "food apps.zip"
OUT_DIR = REPO_ROOT / "data" / "processed"

PRICE_RE = re.compile(r"^(-?[\d.]+,\d{2})\s*TL$")
QTY_RE = re.compile(r"^(\d+)\s*X$")


def dec(s):
    if not s:
        return ""
    return "".join(
        b.decode(enc or "utf-8", errors="replace") if isinstance(b, bytes) else b
        for b, enc in decode_header(s)
    )


def parse_tr_amount(s):
    s = s.replace("TL", "").replace("TRY", "").strip()
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    return float(s)


def html_lines(msg):
    html, plain = "", ""
    for part in msg.walk() if msg.is_multipart() else [msg]:
        ct = part.get_content_type()
        payload = part.get_payload(decode=True)
        if not payload:
            continue
        txt = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
        if ct == "text/html" and not html:
            html = txt
        elif ct == "text/plain" and not plain:
            plain = txt
    if html:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return [l.strip() for l in soup.get_text("\n").splitlines() if l.strip()]
    return [l.strip() for l in plain.splitlines() if l.strip()]


def infer_tg_seller(items_text):
    t = items_text.replace("İ", "i").replace("I", "ı").lower()
    if "teriyaki" in t or "sandviç (30 cm" in t:
        return "Subway"
    if "maytako" in t or "döner" in t:
        return "Maydonoz Döner"
    if "benim ikilim" in t or "maç menüsü" in t or "whopper" in t:
        return "Burger King"
    if "ekonomix" in t or "2 kişilik ekonomik" in t:
        return "Popeyes"
    return "Unknown"


def parse_yemeksepeti(msg, lines):
    seller = lines[lines.index("Seller:") + 1] if "Seller:" in lines else "Unknown"
    otime = lines[lines.index("Order time:") + 1] if "Order time:" in lines else ""
    dt = pd.to_datetime(otime, format="%d.%m.%Y %H:%M:%S")
    s_idx = lines.index("Sum") + 1
    t_idx = lines.index("Total")
    net_total = parse_tr_amount(lines[t_idx + 1])

    body = lines[s_idx:t_idx]
    items = []
    delivery_fee = 0.0
    platform_fee = 0.0
    voucher = 0.0
    discount = 0.0
    other_fee = 0.0

    i = 0
    current_parent = None
    while i < len(body):
        line = body[i]
        m_qty = QTY_RE.match(line)
        if m_qty and i + 1 < len(body):
            qty = int(m_qty.group(1))
            name = body[i + 1]
            # Check if next token is a price (top-level priced item) or not (combo sub-item)
            if i + 2 < len(body) and PRICE_RE.match(body[i + 2]):
                price = parse_tr_amount(body[i + 2])
                current_parent = name
                items.append(
                    {
                        "qty": qty,
                        "item_name": name,
                        "parent_item": name,
                        "is_subitem": False,
                        "line_price": price,
                    }
                )
                i += 3
            else:
                items.append(
                    {
                        "qty": qty,
                        "item_name": name,
                        "parent_item": current_parent or name,
                        "is_subitem": True,
                        "line_price": 0.0,
                    }
                )
                i += 2
        elif i + 1 < len(body) and PRICE_RE.match(body[i + 1]):
            amt = parse_tr_amount(body[i + 1])
            lbl = line.lower()
            if "delivery" in lbl:
                delivery_fee += amt
            elif "platfom" in lbl or "platform" in lbl or "service" in lbl:
                platform_fee += amt
            elif "voucher" in lbl:
                voucher += abs(amt)
            elif "discount" in lbl:
                discount += abs(amt)
            else:
                other_fee += amt
            i += 2
        else:
            # Modifier line like "+ 1x Extra Ingredients..."
            i += 1

    gross_items = round(sum(x["line_price"] for x in items), 2)
    total_discount = round(voucher + discount, 2)
    recon = round(gross_items + delivery_fee + platform_fee + other_fee - total_discount, 2)

    return {
        "order_datetime": dt,
        "country": "TR",
        "city": "Istanbul",
        "platform": "Yemeksepeti",
        "seller": seller,
        "currency": "TRY",
        "gross_items": gross_items,
        "delivery_fee": round(delivery_fee, 2),
        "platform_fee": round(platform_fee + other_fee, 2),
        "voucher": round(voucher, 2),
        "restaurant_discount": round(discount, 2),
        "total_discount": total_discount,
        "net_total": round(net_total, 2),
        "recon_diff": round(recon - net_total, 2),
        "items": items,
    }


def parse_trendyol(msg, lines):
    dt = parsedate_to_datetime(msg.get("Date", "")).astimezone(
        pd.Timestamp.now(tz="Europe/Istanbul").tzinfo
    ).replace(tzinfo=None)
    s_idx = lines.index("Teslimat:") + 1
    e_idx = lines.index("Sipariş Özeti")
    item_lines = lines[s_idx:e_idx]

    items = []
    i = 0
    while i < len(item_lines):
        name = item_lines[i].rstrip(" -").strip()
        qty = 1
        if i + 1 < len(item_lines):
            m = re.search(r"Adet:\s*(\d+)", item_lines[i + 1])
            if m:
                qty = int(m.group(1))
                i += 2
            else:
                i += 1
        else:
            i += 1
        if name:
            items.append(
                {
                    "qty": qty,
                    "item_name": name,
                    "parent_item": name,
                    "is_subitem": False,
                    "line_price": 0.0,
                }
            )

    summary_end = lines.index("Teslimat Adresi:") if "Teslimat Adresi:" in lines else len(lines)
    sum_lines = lines[e_idx + 1 : summary_end]

    gross_items = 0.0
    delivery_fee = 0.0
    total_discount = 0.0
    net_total = 0.0

    # Parse pairs/triples in Turkish summary block
    j = 0
    while j < len(sum_lines):
        tok = sum_lines[j]
        if tok == "Ara Toplam":
            gross_items = parse_tr_amount(sum_lines[j + 1])
            j += 3 if (j + 2 < len(sum_lines) and sum_lines[j + 2] == "TRY") else 2
        elif tok == "Teslimat Ücreti":
            delivery_fee = parse_tr_amount(sum_lines[j + 1])
            j += 3 if (j + 2 < len(sum_lines) and sum_lines[j + 2] == "TRY") else 2
        elif tok == "Toplam":
            net_total = parse_tr_amount(sum_lines[j + 1])
            j += 2
        elif j + 1 < len(sum_lines) and re.search(r"-\s*[\d.,]+\s*TRY", sum_lines[j + 1]):
            total_discount += abs(parse_tr_amount(sum_lines[j + 1]))
            j += 2
        else:
            j += 1

    if len(items) == 1:
        items[0]["line_price"] = gross_items

    seller = infer_tg_seller(" ".join(x["item_name"] for x in items))
    recon = round(gross_items + delivery_fee - total_discount, 2)

    return {
        "order_datetime": dt,
        "country": "TR",
        "city": "Istanbul",
        "platform": "Trendyol Go",
        "seller": seller,
        "currency": "TRY",
        "gross_items": round(gross_items, 2),
        "delivery_fee": round(delivery_fee, 2),
        "platform_fee": 0.0,
        "voucher": round(total_discount, 2),
        "restaurant_discount": 0.0,
        "total_discount": round(total_discount, 2),
        "net_total": round(net_total, 2),
        "recon_diff": round(recon - net_total, 2),
        "items": items,
    }


def parse_wolt(msg, lines):
    # Extract totals from email body + fee/item breakdown from attached PDFs
    seller = lines[2] if len(lines) > 2 else "Unknown"
    dt = parsedate_to_datetime(msg.get("Date", "")).astimezone(
        pd.Timestamp.now(tz="Europe/Vilnius").tzinfo
    ).replace(tzinfo=None)

    delivery_fee = 0.0
    platform_fee = 0.0
    wolt_discount = 0.0
    venue_total = 0.0
    delivery_total = 0.0
    items = []

    for part in msg.walk():
        fn = part.get_filename()
        if not fn or not fn.lower().endswith(".pdf"):
            continue
        txt = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(part.get_payload(decode=True))).pages)
        m_tot = re.search(r"Total in EUR \(incl\. VAT\)\s+(-?[\d.]+)", txt)
        pdf_tot = float(m_tot.group(1)) if m_tot else 0.0

        if "Wolt delivery receipt" in txt:
            delivery_total = pdf_tot
            m_del = re.search(r"Delivery\s+\d+%\s+\d+\s+[\d.]+\s+[\d.]+\s+([\d.]+)", txt)
            if m_del:
                delivery_fee += float(m_del.group(1))
            m_srv = re.search(r"Service fee\s+\d+%\s+\d+\s+[\d.]+\s+[\d.]+\s+([\d.]+)", txt)
            if m_srv:
                platform_fee += float(m_srv.group(1))
            for m_disc in re.finditer(r"discount.*?\d+%\s+\d+\s+-[\d.]+\s+-[\d.]+\s+-([\d.]+)", txt, re.I):
                wolt_discount += float(m_disc.group(1))
        else:
            venue_total = pdf_tot
            # Capture main item lines from PDF text
            m_block = re.search(r"Gross unit\s*price\s*Price\s*(.*?)\s*Total in EUR", txt, re.S)
            if m_block:
                for m_it in re.finditer(r"([^\n]+?)\s+(\d+)%\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", m_block.group(1)):
                    nm = m_it.group(1).strip()
                    if any(skip in nm.lower() for skip in ("deposit", "pakuočių", "maišelio")):
                        continue
                    items.append(
                        {
                            "qty": int(m_it.group(3)),
                            "item_name": nm,
                            "parent_item": nm,
                            "is_subitem": False,
                            "line_price": float(m_it.group(6)),
                        }
                    )

    # Check email body for explicit Discount line (e.g., promo credit)
    body_discount = 0.0
    if "Discount" in lines:
        idx = lines.index("Discount")
        if idx + 1 < len(lines):
            val = re.sub(r"[^\d.]", "", lines[idx + 1])
            if val:
                body_discount = float(val)

    net_total = round(venue_total + delivery_total - body_discount, 2)
    gross_items = round(venue_total, 2)
    total_discount = round(wolt_discount + body_discount, 2)
    recon = round(gross_items + delivery_fee + platform_fee - total_discount, 2)

    return {
        "order_datetime": dt,
        "country": "LT",
        "city": "Kaunas",
        "platform": "Wolt",
        "seller": seller,
        "currency": "EUR",
        "gross_items": gross_items,
        "delivery_fee": round(delivery_fee, 2),
        "platform_fee": round(platform_fee, 2),
        "voucher": round(total_discount, 2),
        "restaurant_discount": 0.0,
        "total_discount": total_discount,
        "net_total": net_total,
        "recon_diff": round(recon - net_total, 2),
        "items": items,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH) as z:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mbox") as tmp:
            tmp.write(z.read("Takeout/Mail/food apps.mbox"))
            mbox_path = tmp.name

    try:
        mb = mailbox.mbox(mbox_path)
        cancellations = []
        raw_orders = []
        excluded_market = 0

        for msg in mb:
            su = dec(msg.get("Subject", "")).strip()
            lines = html_lines(msg)
            if "canceled" in su.lower():
                dt = parsedate_to_datetime(msg.get("Date", "")).astimezone(
                    pd.Timestamp.now(tz="Europe/Istanbul").tzinfo
                ).replace(tzinfo=None)
                seller = "Popeyes" if "Popeyes" in su else ("Domino's Pizza" if "Domino" in su else "Unknown")
                cancellations.append((dt, seller))
            elif su == "Thanks for your order!":
                seller = lines[lines.index("Seller:") + 1] if "Seller:" in lines else ""
                assert "Yemeksepeti Market" in seller, f"Unexpected non-Market seller in 'Thanks for your order!': {seller}"
                excluded_market += 1
            elif su == "Your order has been placed":
                raw_orders.append(parse_yemeksepeti(msg, lines))
            elif "Yemek Siparişini Aldık" in su:
                raw_orders.append(parse_trendyol(msg, lines))
            elif su == "Purchase receipt":
                raw_orders.append(parse_wolt(msg, lines))
        mb.close()
        assert excluded_market == 28, f"Expected 28 excluded Yemeksepeti Market pickups, got {excluded_market}"
    finally:
        os.remove(mbox_path)

    # Match cancellations to the nearest preceding order from the same seller within 3 hours
    for c_dt, c_seller in cancellations:
        candidates = [
            o for o in raw_orders
            if o["platform"] == "Yemeksepeti"
            and o["seller"] == c_seller
            and not o.get("is_canceled")
            and pd.Timedelta(0) <= (c_dt - o["order_datetime"]) <= pd.Timedelta(hours=3)
        ]
        assert len(candidates) == 1, f"Expected 1 match for cancel {c_dt} {c_seller}, got {len(candidates)}"
        candidates[0]["is_canceled"] = True

    # Exclude non-restaurant Wolt grocery/retail venues (Rimi Hyper, Wolt Market, Krinona)
    non_food_lt = {"Rimi Hyper (Dainavos)", "Wolt Market Kaunas", "Krinona (Baršausko g.)"}

    orders_rows = []
    items_rows = []
    counters = {"TR": 0, "LT": 0}

    for o in sorted(raw_orders, key=lambda x: x["order_datetime"]):
        if o.get("is_canceled"):
            continue
        is_grocery = o["seller"] in non_food_lt
        counters[o["country"]] += 1
        oid = f"{o['country']}-{counters[o['country']]:03d}"
        dt = o["order_datetime"]
        orders_rows.append(
            {
                "order_id": oid,
                "order_date": dt.strftime("%Y-%m-%d"),
                "year_month": dt.strftime("%Y-%m"),
                "hour": dt.hour,
                "dayofweek": dt.strftime("%A"),
                "country": o["country"],
                "city": o["city"],
                "platform": o["platform"],
                "seller": o["seller"],
                "is_grocery": is_grocery,
                "currency": o["currency"],
                "gross_items": o["gross_items"],
                "delivery_fee": o["delivery_fee"],
                "platform_fee": o["platform_fee"],
                "voucher": o["voucher"],
                "restaurant_discount": o["restaurant_discount"],
                "total_discount": o["total_discount"],
                "net_total": o["net_total"],
                "recon_diff": o["recon_diff"],
                "n_priced_items": sum(1 for x in o["items"] if not x["is_subitem"]),
            }
        )
        for seq, it in enumerate(o["items"], 1):
            items_rows.append(
                {
                    "order_id": oid,
                    "order_date": dt.strftime("%Y-%m-%d"),
                    "year_month": dt.strftime("%Y-%m"),
                    "country": o["country"],
                    "platform": o["platform"],
                    "seller": o["seller"],
                    "item_seq": seq,
                    "qty": it["qty"],
                    "item_name": it["item_name"],
                    "parent_item": it["parent_item"],
                    "is_subitem": it["is_subitem"],
                    "line_price": it["line_price"],
                }
            )

    df_orders = pd.DataFrame(orders_rows)
    df_items = pd.DataFrame(items_rows)

    # Self-checks
    tr_bad = df_orders[(df_orders["country"] == "TR") & (df_orders["recon_diff"].abs() > 0.05)]
    print(f"Parsed {len(df_orders)} delivered orders ({(df_orders['country']=='TR').sum()} TR, {(df_orders['country']=='LT').sum()} LT) and {len(df_items)} item rows.")
    print(f"TR reconciliation mismatches (>0.05 TL): {len(tr_bad)}")
    if len(tr_bad):
        print(tr_bad[["order_id", "order_date", "platform", "seller", "gross_items", "delivery_fee", "platform_fee", "total_discount", "net_total", "recon_diff"]])
    lt_bad = df_orders[(df_orders["country"] == "LT") & (df_orders["recon_diff"].abs() > 0.05)]
    print(f"LT reconciliation mismatches (>0.05 EUR): {len(lt_bad)}")
    if len(lt_bad):
        print(lt_bad[["order_id", "order_date", "seller", "gross_items", "delivery_fee", "platform_fee", "total_discount", "net_total", "recon_diff"]])

    df_orders.to_csv(OUT_DIR / "orders.csv", index=False)
    df_items.to_csv(OUT_DIR / "order_items.csv", index=False)


if __name__ == "__main__":
    main()
