import csv
import io
import tempfile
import unittest
from pathlib import Path

import gold_currencies as g

DATA = Path(__file__).with_name('data') / 'monthly.csv'


def write_csv(rows):
    tmp = tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False, newline='', encoding='utf-8')
    writer = csv.writer(tmp)
    writer.writerow(['month', 'gold_usd', 'aud_usd', 'usd_twd', 'fed_funds', 'us_cpi_index'])
    writer.writerows(rows)
    tmp.close()
    return tmp.name


class ConversionTests(unittest.TestCase):
    def test_currency_identities(self):
        rows = g.load(DATA)
        for r in rows[:: 37]:
            self.assertAlmostEqual(r['gold_aud'] * r['aud_usd'], r['gold_usd'])
            self.assertAlmostEqual(r['gold_twd'] / r['usd_twd'], r['gold_usd'])

    def test_return_identity(self):
        rets = g.add_returns(g.load(DATA))
        for r in rets[:: 29]:
            self.assertAlmostEqual(1 + r['r_gold_aud'], (1 + r['r_gold_usd']) / (1 + r['r_aud_usd']))

    def test_sample_and_missing_cpi(self):
        res = g.analyse(DATA)
        self.assertEqual(res['sample']['first_return'], '2000-01')
        self.assertEqual(res['sample']['months'], 323)
        self.assertEqual(res['sample']['cpi_missing'], ['2025-10'])

    def test_rejects_non_positive_price(self):
        path = write_csv([['2000-01', '0', '0.6', '31', '5', '170']])
        with self.assertRaises(ValueError):
            g.load(path)


class MethodTests(unittest.TestCase):
    def test_beta_recovers_known_slope(self):
        x = [0.01 * i for i in range(-10, 11)]
        y = [0.5 * v + 0.002 for v in x]
        slope, se = g.beta(x, y)
        self.assertAlmostEqual(slope, 0.5)
        self.assertAlmostEqual(se, 0.0, places=9)

    def test_drawdown_on_synthetic_path(self):
        # USD gold: 100 -> 120 peak -> 90 trough -> 130 recovery; AUD/USD constant, so AUD falls by the same share
        months = [f'2000-{m:02d}' for m in range(1, 7)]
        golds = [100, 120, 100, 90, 110, 130]
        rows = [[m, gd, '0.5', '30', '5', '170'] for m, gd in zip(months, golds)]
        rows.insert(0, ['1999-12', 100, '0.5', '30', '5', '170'])
        eps = g.drawdowns(g.load(write_csv(rows)))
        self.assertEqual(len(eps), 1)
        e = eps[0]
        self.assertEqual((e['peak'], e['trough'], e['recovered']), ('2000-02', '2000-04', True))
        self.assertAlmostEqual(e['usd'], -0.25)
        self.assertAlmostEqual(e['aud'], -0.25)

    def test_spells(self):
        pts = [{'month': f'm{i}', 'v': v} for i, v in enumerate([0, 2, 2, 2, 0, 2, 2])]
        self.assertEqual(g.spells(pts, 'v', lambda v: v > 1, 3), [('m1', 'm3')])
        self.assertEqual(g.spells(pts, 'v', lambda v: v > 1, 2), [('m1', 'm3'), ('m5', 'm6')])

    def test_two_proportion_test(self):
        z, p = g.two_proportion_test(50, 100, 50, 100)
        self.assertAlmostEqual(z, 0.0)
        self.assertAlmostEqual(p, 1.0)


class HeadlineTests(unittest.TestCase):
    """Pin the published figures so any change in data or method is noticed."""

    def test_headline_numbers(self):
        res = g.analyse(DATA)
        self.assertAlmostEqual(res['full']['aud']['beta'], 0.73, places=2)
        self.assertAlmostEqual(res['full']['twd']['beta'], 0.92, places=2)
        latest = res['drawdowns'][-1]
        self.assertEqual((latest['peak'], latest['trough'], latest['recovered']), ('2026-02', '2026-11', False))
        self.assertEqual(res['raising_vs_rest']['raising'], [31, 36])


if __name__ == '__main__':
    unittest.main()


class FetchTests(unittest.TestCase):
    """Parsing checks for fetch_data.py, using local files (no network)."""

    def test_xlsx_parser_finds_gold_column(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest('openpyxl not installed')
        import fetch_data as f
        wb = openpyxl.Workbook()
        wb.active.title = 'Mismatch Details'
        ws = wb.create_sheet('Monthly Prices')
        ws.append(['World Bank Commodity Price Data (The Pink Sheet)'])
        ws.append(['Updated on ...'])
        ws.append([None, 'Crude oil', 'Gold', 'Silver'])
        ws.append([None, '($/bbl)', '($/troy oz)', '($/troy oz)'])
        ws.append(['1997M12', 18.0, 290, 6.0])
        ws.append(['1998M01', 16.0, 289, 5.9])
        ws.append(['1998M02', 15.0, 297.0, 6.1])
        ws.append(['1998M03', 15.0, None, 6.1])
        buf = io.BytesIO()
        wb.save(buf)
        self.assertEqual(f.gold_from_xlsx(buf.getvalue()), {'1998-01': '289.00', '1998-02': '297.00'})

    def test_fred_parser_and_build_round_trip(self):
        import fetch_data as f
        with DATA.open(encoding='utf-8') as stream:
            rows = list(csv.DictReader(stream))
        gold = {r['month']: r['gold_usd'] for r in rows}
        fred = {}
        for col in ('aud_usd', 'usd_twd', 'fed_funds', 'us_cpi_index'):
            text = 'observation_date,X\n' + ''.join(f"{r['month']}-01,{r[col]}\n" for r in rows)
            fred[col] = f.fred_series(text.encode())
        built = f.build(gold, fred)
        with DATA.open(encoding='utf-8') as stream:
            original = [line.rstrip('\n').split(',') for line in stream]
        self.assertEqual(built, original)
