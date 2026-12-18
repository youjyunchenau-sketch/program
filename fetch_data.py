"""Download the Research 02 inputs and rebuild data/monthly.csv. Python 3.10+, standard library only.

Sources
- Gold: World Bank Commodity Price Data (the Pink Sheet), monthly prices, column "Gold" ($/troy oz).
- AUD/USD (EXUSAL), TWD per USD (EXTAUS), effective Fed funds rate (FEDFUNDS) and US CPI (CPIAUCSL):
  Federal Reserve Economic Data (FRED), Federal Reserve Bank of St. Louis.

Usage:  python3 fetch_data.py --out data/monthly_new.csv
The World Bank file name changes when the Pink Sheet moves to a new folder each year; pass --gold-url if needed.
"""
import argparse
import csv
import io
import re
import urllib.request
import zipfile
from xml.etree import ElementTree as ET

GOLD_URL = ('https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/'
            'related/CMO-Historical-Data-Monthly.xlsx')
FRED_URL = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id={}'
FRED = {'EXUSAL': 'aud_usd', 'EXTAUS': 'usd_twd', 'FEDFUNDS': 'fed_funds', 'CPIAUCSL': 'us_cpi_index'}
FIRST_MONTH = '1998-01'
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def download(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'financial-economic-research/0.3'})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def column_letters(ref):
    return re.match(r'[A-Z]+', ref).group(0)


def gold_from_xlsx(content, sheet_name='Monthly Prices', header='Gold'):
    """Return {YYYY-MM: price} from the Pink Sheet workbook."""
    book = zipfile.ZipFile(io.BytesIO(content))
    shared = []
    if 'xl/sharedStrings.xml' in book.namelist():
        for si in ET.fromstring(book.read('xl/sharedStrings.xml')).findall('m:si', NS):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))
    wb = ET.fromstring(book.read('xl/workbook.xml'))
    rels = ET.fromstring(book.read('xl/_rels/workbook.xml.rels'))
    rid = next(s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
               for s in wb.find('m:sheets', NS) if s.get('name') == sheet_name)
    target = next(r.get('Target') for r in rels if r.get('Id') == rid)
    sheet = ET.fromstring(book.read('xl/' + target.lstrip('/').removeprefix('xl/')))

    def value(cell):
        v = cell.find('m:v', NS)
        if v is None:
            inline = cell.find('m:is', NS)
            return ''.join(t.text or '' for t in inline.iter('{%s}t' % NS['m'])) if inline is not None else None
        return shared[int(v.text)] if cell.get('t') == 's' else v.text

    gold_col, out = None, {}
    for row in sheet.iter('{%s}row' % NS['m']):
        cells = {column_letters(c.get('r')): value(c) for c in row.findall('m:c', NS)}
        if gold_col is None:
            gold_col = next((col for col, v in cells.items() if v and v.strip() == header), None)
            continue
        label, price = cells.get('A'), cells.get(gold_col)
        if label and re.fullmatch(r'\d{4}M\d{2}', label) and price not in (None, '', '..', '…'):
            month = f'{label[:4]}-{label[5:]}'
            if month >= FIRST_MONTH:
                out[month] = f'{float(price):.2f}'
    if gold_col is None or not out:
        raise ValueError(f'could not find a "{header}" column in sheet "{sheet_name}"')
    return out


def fred_series(content):
    """Return {YYYY-MM: value} from a FRED graph CSV; blanks and '.' are kept as missing."""
    rows = csv.reader(io.StringIO(content.decode('utf-8')))
    next(rows)
    return {d[:7]: ('' if v in ('', '.') else v) for d, v in rows if d[:7] >= FIRST_MONTH}


def build(gold, fred):
    months = sorted(m for m in gold if all(m in fred[k] for k in ('aud_usd', 'usd_twd', 'fed_funds')))
    lines = [['month', 'gold_usd', 'aud_usd', 'usd_twd', 'fed_funds', 'us_cpi_index']]
    for m in months:
        lines.append([m, gold[m], fred['aud_usd'][m], fred['usd_twd'][m], fred['fed_funds'][m],
                      fred['us_cpi_index'].get(m, '')])
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description='Rebuild the Research 02 monthly dataset')
    parser.add_argument('--out', required=True, help='new CSV path; an existing file is never overwritten')
    parser.add_argument('--gold-url', default=GOLD_URL)
    args = parser.parse_args(argv)
    gold = gold_from_xlsx(download(args.gold_url))
    fred = {name: fred_series(download(FRED_URL.format(code))) for code, name in FRED.items()}
    lines = build(gold, fred)
    with open(args.out, 'x', newline='', encoding='utf-8') as stream:
        csv.writer(stream, lineterminator='\n').writerows(lines)
    print(f'{len(lines) - 1} months, {lines[1][0]} to {lines[-1][0]} -> {args.out}')


if __name__ == '__main__':
    main()
