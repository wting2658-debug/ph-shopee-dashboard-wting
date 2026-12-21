import argparse
import csv
import json
from io import TextIOWrapper
from urllib.request import urlopen
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path


SHEET = '12LVuIU4shGlfNJjIhID-nh1TJfAqjaIoN0u96P1Ud_w'
OUTPUT = Path(__file__).parent / 'assets/ad-analysis.json'
FIELDS = ['日期', '品类', '小类目', '产品名称', '广告形式', '广告类型', '广告目标', '拉新/再营销']
CLICK = '-标准点击后7天内所有转化'
VALUE = '购物转化价值（仅共享商品）'
METRICS = ['花费金额（USD）', VALUE, VALUE + CLICK, '购物（共享商品）' + CLICK,
           '购物（共享商品）', '加入购物车（共享商品）', '展示次数', '链接点击量', '落地页浏览量']


def download():
    url = f'https://docs.google.com/spreadsheets/d/{SHEET}/export?format=csv&gid=1931201525'
    with urlopen(url, timeout=180) as response:
        if response.headers.get_content_type() != 'text/csv':
            raise ValueError('Meta_Raw_Data 未返回 CSV，请检查读取权限')
        with TextIOWrapper(response, encoding='utf-8-sig', newline='') as source:
            yield from csv.reader(source, strict=True)


def aggregate(rows):
    source = iter(rows)
    header = [name.strip() for name in next(source)]
    indices = [header.index(name) for name in FIELDS + METRICS]
    totals = defaultdict(lambda: [0] * len(METRICS))
    for number, row in enumerate(source, 2):
        if not any(row):
            continue
        values = [row[index].strip() if index < len(row) else '' for index in indices]
        if any(value.startswith('#') for value in values):
            raise ValueError(f'第 {number} 行含公式错误')
        if not values[0] and not any(values[8:]):
            continue
        day = datetime.strptime(values[0].replace('/', '-'), '%Y-%m-%d').date().isoformat()
        key = (day, *(value or '未标注' for value in values[1:8]))
        for position, raw in enumerate(values[8:]):
            amount = Decimal(raw.replace(',', '').replace('$', '') or '0')
            totals[key][position] += int(round(amount * (100 if position < 3 else 1)))
    if not totals or not any(metrics[0] for metrics in totals.values()):
        raise ValueError('广告数据为空或没有有效花费，保留原快照')
    return [[*key, *totals[key]] for key in sorted(totals)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('csv', nargs='?', type=Path)
    args = parser.parse_args()
    if args.csv:
        with args.csv.open(encoding='utf-8-sig', newline='') as source:
            data = aggregate(csv.reader(source))
    else:
        data = aggregate(download())
    print(f'{len(data)} groups: {data[0][0]} .. {data[-1][0]}')
    temporary = OUTPUT.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    temporary.replace(OUTPUT)
