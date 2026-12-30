import csv
import io
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen

from process_price import TIKTOK, read


ROOT = Path(__file__).resolve().parent
SHOP_BOOK = "1GuKGZyBHYqw_1lVpSDbByMgKGpZcIlK-eMd733a-_yM"
SOURCE = f"https://docs.google.com/spreadsheets/d/{SHOP_BOOK}/export?format=csv&gid=0"
COUNTS = {"orders": "Orders", "qty": "Items sold", "skuOrders": "SKU orders",
          "customers": "Customers", "visitors": "Visitors",
          "impressions": "Product impressions", "clicks": "Product clicks"}
AMOUNTS = {
    "gmv": ("GMV",),
    "refunds": ("Refunds",),
    "live": ("Creator LIVE-attributed GMV", "Linked account LIVE-attributed GMV"),
    "video": ("Creator video-attributed GMV", "Linked account video-attributed GMV"),
    "card": ("Product card GMV",),
}


def number(value):
    parsed = Decimal(value.strip().replace(",", ""))
    if not parsed.is_finite() or parsed < 0:
        raise ValueError(f"无效的 TT 指标值：{value!r}")
    return parsed


def parse_daily(source, rates):
    reader = csv.DictReader(source)
    required = {"Date", *COUNTS.values(), *(column for columns in AMOUNTS.values() for column in columns)}
    missing = required.difference(reader.fieldnames or ())
    if missing:
        raise ValueError(f"TT 表格缺少字段：{', '.join(sorted(missing))}")

    days = {}
    for row in reader:
        if not any(row.values()):
            continue
        raw_date = row["Date"].strip()
        date_format = "%d/%m/%Y" if "/" in raw_date else "%Y-%m-%d"
        date = datetime.strptime(raw_date, date_format).date().isoformat()
        if date in days:
            raise ValueError(f"TT 表格包含重复日期：{date}")

        day = {"date": date}
        for key, column in COUNTS.items():
            count = number(row[column])
            if count != count.to_integral_value():
                raise ValueError(f"{date} 的 {column} 不是整数")
            day[key] = int(count)
        for key, columns in AMOUNTS.items():
            day[key] = yuan(sum(number(row[column]) for column in columns), date, rates)
        days[date] = day

    if not days:
        raise ValueError("TT 表格没有日数据")
    return [days[date] for date in sorted(days)]


def shop_daily(rates):
    request = Request(SOURCE, headers={"User-Agent": "PH-SKT-Dashboard/1.0"})
    with urlopen(request, timeout=60) as response:
        if response.headers.get_content_type() != "text/csv":
            raise ValueError("Google 未返回 TT 数据，请检查该工作表的读取权限")
        with io.TextIOWrapper(response, encoding="utf-8-sig", newline="") as source:
            return parse_daily(source, rates)


def month_rates():
    rates = {}
    for year, month, rate in read(SHOP_BOOK, "A,B,C", sheet="汇率", range="A2:C"):
        if year.isdigit() and month.isdigit():
            value = number(rate)
            if not value:
                raise ValueError(f"TT 汇率为零：{year}-{month}")
            rates[f"{int(year):04}-{int(month):02}"] = value
    return rates


def yuan(amount, date, rates):
    rate = rates.get(date[:7])
    if rate is None:
        raise ValueError(f"TT 汇率表缺少 {date[:7]} 的汇率")
    return round(float(amount / rate), 8)


def link_mapping():
    mapping, links, conflicts = {}, {}, set()
    for pid, sku, product, name, url in read(SHOP_BOOK, "A,B,E,F,M", sheet="链接匹配", range="A2:M"):
        pid, sku = pid.strip(), sku.strip()
        if not pid.isdigit():
            continue
        link = links.setdefault(pid, {"id": pid, "name": "", "product": "", "url": ""})
        if name.strip() and not link["name"]:
            link["name"] = name.strip()
        if product.strip() and not link["product"]:
            link["product"] = product.strip()
        if url.startswith("https://shop.tiktok.com/"):
            link["url"] = url
        if not sku.isdigit():
            continue
        if sku in mapping and mapping[sku] != pid:
            conflicts.add(sku)
        mapping[sku] = pid
    for sku in conflicts:
        del mapping[sku]
    return mapping, links, conflicts


def order_batches():
    size = 30000
    start = 3
    while True:
        batch = read(TIKTOK, "A,B,C,D,F,J,K,Q,Z,BE", gid=1851975053, range=f"A{start}:BE{start + size - 1}")
        yield batch
        print(f"TT order rows {start}–{start + len(batch) - 1}", flush=True)
        if len(batch) < size:
            return
        start += size


def link_sales(rates):
    mapping, links, conflicts = link_mapping()
    if not links:
        raise ValueError("TT 链接匹配表没有有效的 PID 和 SKU ID")
    totals, coverage = {}, set()
    matched = unmatched = 0
    excluded = {"canceled", "cancelled", "unpaid"}
    for batch in order_batches():
        for order, status, substatus, reason, sku, qty, returned, paid, stamp, channel in batch:
            date = datetime.strptime(stamp.split()[0], "%m/%d/%Y").date().isoformat()
            coverage.add(date)
            if (status.lower() in excluded or substatus.lower() in excluded or reason.strip()
                    or number(returned or "0") or number(qty or "0") == 0):
                continue
            if not order.isdigit() or not sku.isdigit():
                raise ValueError("TT 订单 ID 或 SKU ID 无法精确读取")
            pid = mapping.get(sku)
            if pid is None:
                unmatched += 1
                continue
            matched += 1
            amount = number(paid)
            daily = totals.setdefault(pid, {}).setdefault(date, [Decimal(0), set(), Decimal(0), Decimal(0), Decimal(0)])
            daily[0] += amount
            daily[1].add(order)
            channel_index = {"LIVE": 2, "Videos": 3, "Product cards": 4}.get(channel)
            if channel_index is not None:
                daily[channel_index] += amount

    for pid, dates in totals.items():
        links[pid]["days"] = {
            date: [yuan(sales, date, rates), len(orders), *(yuan(amount, date, rates) for amount in channels)]
            for date, (sales, orders, *channels) in sorted(dates.items())
        }
    if not matched:
        raise ValueError("TT 订单没有匹配到链接表的 SKU ID")
    print(f"TT links: {len(totals)} with sales, {matched:,} matched lines, "
          f"{unmatched:,} unmatched lines, {len(conflicts)} conflicting SKU IDs", flush=True)
    return {"orderDates": sorted(coverage), "links": [link for link in links.values() if "days" in link]}


def main():
    rates = month_rates()
    with ThreadPoolExecutor(2) as pool:
        orders = pool.submit(link_sales, rates)
        days = shop_daily(rates)
        data = {"days": days, **orders.result()}

    destination = ROOT / "assets" / "tt-daily.json"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    temporary.replace(destination)
    print(f"TT: {len(days)} days, {days[0]['date']} to {days[-1]['date']}")


if __name__ == "__main__":
    main()
