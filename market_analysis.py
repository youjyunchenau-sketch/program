"""Compare gold returns across currencies. Python 3.10+, standard library."""
import argparse
import csv
from datetime import date
from math import atanh, isfinite, sqrt, tanh
from pathlib import Path
from statistics import NormalDist, correlation, stdev

DEMO = """date,aud_usd,xau_usd
2025-01-06,0.650,2500
2025-01-07,0.644,2480
2025-01-08,0.646,2490
2025-01-09,0.635,2460
2025-01-10,0.640,2450
"""


def read_prices(stream):
    reader = csv.DictReader(stream)
    if not {'date', 'aud_usd', 'xau_usd'} <= set(reader.fieldnames or []):
        raise ValueError('Required columns: date,aud_usd,xau_usd')
    rows = []
    for i, row in enumerate(reader, 2):
        try:
            day = date.fromisoformat(row['date'])
            fx, gold = float(row['aud_usd']), float(row['xau_usd'])
        except (TypeError, ValueError) as exc:
            raise ValueError(f'Invalid date or price on line {i}') from exc
        if rows and day <= rows[-1][0]:
            raise ValueError(f'Duplicate or unordered date on line {i}')
        if not all(isfinite(x) and x > 0 for x in (fx, gold)):
            raise ValueError(f'Expected positive finite prices on line {i}')
        rows.append((day, fx, gold, gold / fx))
    if len(rows) < 3:
        raise ValueError('Provide at least three paired observations')
    return rows


def changes(first, last):
    return tuple(b / a - 1 for a, b in zip(first[1:], last[1:]))


def correlation_ci(r, n, level=0.95):
    """Approximate confidence interval for Pearson r (Fisher z). Needs n > 3."""
    if r is None or n <= 3 or abs(r) >= 1:
        return None
    half = NormalDist().inv_cdf(0.5 + level / 2) / sqrt(n - 3)
    z = atanh(r)
    return tanh(z - half), tanh(z + half)


def analyse(rows):
    returns = [changes(a, b) for a, b in zip(rows, rows[1:])]
    fx, gold, aud = zip(*returns)
    r = correlation(fx, gold) if min(stdev(fx), stdev(gold)) > 0 else None
    gaps = [(b[0] - a[0]).days for a, b in zip(rows, rows[1:])]
    print(f'{rows[0][0]} to {rows[-1][0]} | {len(rows)} observations, '
          f'{len(returns)} intervals ({sum(g > 1 for g in gaps)} span more than one calendar day)')
    for label, sample in [('Full sample', rows), ('Drop first row', rows[1:])]:
        f, g, a = changes(sample[0], sample[-1])
        print(f'{label}: AUD/USD {f:+.2%}, USD gold {g:+.2%}, '
              f'indicative AUD gold {a:+.2%}, gap {(a-g)*100:+.2f} pp')
    print('Sample SD per interval (FX, USD gold, AUD gold):',
          *(f'{stdev(x):.3%}' for x in (fx, gold, aud)))
    ci = correlation_ci(r, len(returns))
    if r is None:
        print('FX vs USD gold return correlation: undefined')
    else:
        interval = 'n/a (too few intervals)' if ci is None else f'{ci[0]:+.2f} to {ci[1]:+.2f}'
        print(f'FX vs USD gold return correlation: {r:+.4f} | approx. 95% CI {interval}')
    return returns


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, help='CSV input. Default: synthetic example')
    parser.add_argument('--out', type=Path, help='New CSV path; existing files are protected')
    args = parser.parse_args(argv)
    try:
        if args.data:
            with args.data.open(encoding='utf-8-sig', newline='') as stream:
                rows = read_prices(stream)
        else:
            print('SYNTHETIC DEMO | invented prices')
            rows = read_prices(DEMO.splitlines())
        returns = analyse(rows)
        if args.out:
            with args.out.open('x', newline='', encoding='utf-8') as stream:
                writer = csv.writer(stream)
                writer.writerow(['date', 'aud_usd', 'xau_usd', 'indicative_xau_aud',
                                 'fx_return', 'usd_gold_return', 'aud_gold_return'])
                for row, ret in zip(rows, [('', '', '')] + returns):
                    writer.writerow([*row, *ret])
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
