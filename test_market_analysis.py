import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from market_analysis import DEMO, analyse, changes, correlation_ci, main, read_prices


def quiet(func, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = func(*args)
    return result, out.getvalue()


class PilotTests(unittest.TestCase):
    def test_currency_identity(self):
        rows = read_prices(DEMO.splitlines())
        fx, usd, aud = changes(rows[0], rows[-1])
        self.assertAlmostEqual(aud, (1 + usd) / (1 + fx) - 1)
        self.assertAlmostEqual(usd, -0.02)

    def test_invalid_inputs(self):
        for source in [DEMO.replace('01-07', '01-06'), DEMO.replace('2500', 'nan'),
                       DEMO.replace('2500', '0'), DEMO.replace('0.644', '-1'),
                       DEMO.replace('aud_usd', 'wrong'), DEMO.replace('0.644', ''),
                       '\n'.join(DEMO.splitlines()[:3])]:
            with self.subTest(source=source), self.assertRaises(ValueError):
                read_prices(source.splitlines())

    def test_minimum_sample_runs(self):
        rows = read_prices(DEMO.splitlines()[:4])
        returns, output = quiet(analyse, rows)
        self.assertEqual(len(returns), 2)
        self.assertIn('n/a (too few intervals)', output)

    def test_interval_returns_chain_to_period_return(self):
        rows = read_prices(DEMO.splitlines())
        returns, _ = quiet(analyse, rows)
        self.assertEqual(len(returns), len(rows) - 1)
        for column in range(3):
            compounded = 1.0
            for ret in returns:
                compounded *= 1 + ret[column]
            self.assertAlmostEqual(compounded - 1, changes(rows[0], rows[-1])[column])

    def test_constant_fx_gives_undefined_correlation(self):
        source = DEMO.replace('0.644', '0.650').replace('0.646', '0.650') \
                     .replace('0.635', '0.650').replace('0.640', '0.650')
        _, output = quiet(analyse, read_prices(source.splitlines()))
        self.assertIn('correlation: undefined', output)

    def test_correlation_ci(self):
        low, high = correlation_ci(0.1928, 13)
        self.assertAlmostEqual(low, -0.401, places=3)
        self.assertAlmostEqual(high, 0.672, places=3)
        self.assertIsNone(correlation_ci(0.5, 3))
        self.assertIsNone(correlation_ci(None, 20))

    def test_export_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'returns.csv'
            quiet(main, ['--out', str(out)])
            with out.open(newline='', encoding='utf-8') as stream:
                exported = list(csv.DictReader(stream))
            self.assertEqual(len(exported), 5)
            self.assertEqual(exported[0]['fx_return'], '')
            self.assertAlmostEqual(float(exported[1]['usd_gold_return']), 2480 / 2500 - 1)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                quiet(main, ['--out', str(out)])


if __name__ == '__main__':
    unittest.main()
