import csv
import io
import re
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import urlopen


SHOPEE = "1upErN9-HhBpvce-Zb1qkY5vfd8n_2pzO57voJ5kYosA"
TIKTOK = "1ey3Co7RQ-0Lolf0GbuLfWS-uHQzrvKOnky-AWnL6ugw"


def read(sheet_id, columns, **params):
    query = urlencode(dict(tqx="out:csv", headers=0, tq="select " + columns, **params))
    for attempt in range(3):
        try:
            with urlopen(f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?{query}", timeout=50) as response:
                if response.headers.get_content_type() != "text/csv":
                    raise ValueError("Order sheet not available")
                rows = csv.reader(io.TextIOWrapper(response, encoding="utf-8-sig"))
                return [row for row in rows if any(row)]
        except OSError:
            if attempt == 2:
                raise


def key(sku):
    return unicodedata.normalize("NFKC", sku).strip().upper()


def num(value):
    return float(value.replace(",", "").strip() or 0)


def shopee_lines():
    orders = defaultdict(list)
    for row in read(SHOPEE, "A,B,D,K,U,Z,AA,AB,AD,AE,AJ,AL,AO,AR", gid=0, range="A2:AR"):
        orders[row[0]].append(row)
    for order, lines in orders.items():
        if any(row[1] in ("Cancelled", "Unpaid") or row[2] or num(row[6]) for row in lines):
            continue
        subtotal = sum(num(row[7]) for row in lines)
        if not subtotal:
            continue
        for row in lines:
            weight = num(row[7]) / subtotal
            paid = num(row[13]) * weight
            subsidy = num(row[9]) + num(row[11]) * weight
            seller = num(row[8]) + (num(row[10]) + num(row[12])) * weight
            yield order, row[3][:10], key(row[4]), [int(row[5]), paid, subsidy, seller]


def tt_lines():
    size = 30000
    start = 3
    while True:
        rows = read(TIKTOK, "A,B,C,D,G,J,K,N,O,Q,Z,BE,BF", gid=1851975053, range=f"A{start}:BF{start+size-1}")
        for order, status, substatus, reason, sku, qty, returned, subsidy, seller, paid, stamp, origin, creator in rows:
            if reason.strip() or num(returned) or status in ("Canceled","Cancelled","Unpaid") or substatus == "Canceled":
                continue
            day = datetime.strptime(stamp.split()[0], "%m/%d/%Y").date().isoformat()
            units = int(qty)
            if not paid:
                raise ValueError("Missing TT price")
            channels = [units if source == origin else 0 for source in ("LIVE", "Videos", "Product cards")]
            yield order, day, key(sku), [units, num(paid), num(subsidy), num(seller), *channels, units if creator.strip() else 0]
        if len(rows) < size:
            break
        start += size


def collect(lines):
    totals = defaultdict(dict)
    orders = defaultdict(set)
    for order, day, sku, values in lines():
        if not order or not sku or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or values[0] <= 0 or values[1] < 0:
            raise ValueError("Invalid SKU record")
        bucket = totals[sku].setdefault(day, [0] * len(values))
        for index, value in enumerate(values):
            bucket[index] += value
        orders[sku, day].add(order)
    for daily in totals.values():
        for day, values in daily.items():
            daily[day] = [round(value, 8) for value in values]
    return totals, {pair: len(ids) for pair, ids in orders.items()}


def mapping(sheet_id):
    return read(sheet_id, "A,B,P", sheet="商品匹配表", range="A1:P")


def snapshot():
    with ThreadPoolExecutor(4) as pool:
        sources = [pool.submit(collect, channel) for channel in (shopee_lines, tt_lines)]
        lookup = defaultdict(set)
        for rows in pool.map(mapping, (SHOPEE, TIKTOK)):
            for sku, name, category in rows:
                if name.strip() and not name.startswith("#"):
                    lookup[key(sku)].add((name.strip(), "待分类" if category.startswith("#") else category.strip() or "待分类"))
        (shopee, left), (tt, right) = [source.result() for source in sources]
    days = sorted({day for _, day in left} & {day for _, day in right})
    if not days or len(lookup) < 2:
        raise ValueError("Missing price data")
    products = []
    for code in sorted(shopee.keys() | tt.keys()):
        name, category = next(iter(lookup[code])) if len(lookup[code]) == 1 else ("待匹配", "待分类")
        kind = "套装" if re.search(r"\+|\*|[xX]\d+$|套装|组合", code + " " + name) else "单品"
        orders = {day: left.get((code, day), 0) + right.get((code, day), 0) for day in days if (code, day) in left or (code, day) in right}
        products.append(dict(code=code, name=name, category=category, kind=kind, shops=[shopee[code], tt[code]], orders=orders))
    return dict(days=days, products=products)
