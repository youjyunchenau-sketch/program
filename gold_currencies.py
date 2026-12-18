"""Research 02: gold in US, Australian and Taiwanese dollars, monthly averages.

Python 3.10+, standard library only. Run from this folder:
    python3 gold_currencies.py            # print the findings
    python3 gold_currencies.py --json out.json
"""
import argparse
import csv
import json
from math import sqrt
from pathlib import Path
from statistics import correlation, fmean, linear_regression, stdev

START = '2000-01'          # first monthly return (December 1999 to January 2000)
WINDOW = 36                # months in each rolling window used for the chart
SHORT_WINDOW = 12          # months in the rolling windows used to find spells without a cushion
DRAWDOWN_MIN = 0.15        # peak-to-trough fall in USD gold that counts as an episode


def load(path):
    with open(path, newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    out = []
    for row in rows:
        gold, aud, twd = float(row['gold_usd']), float(row['aud_usd']), float(row['usd_twd'])
        if min(gold, aud, twd) <= 0:
            raise ValueError(f"non-positive price in {row['month']}")
        out.append({
            'month': row['month'],
            'gold_usd': gold,
            'gold_aud': gold / aud,           # USD per ounce / USD per AUD
            'gold_twd': gold * twd,           # USD per ounce * TWD per USD
            'aud_usd': aud,
            'usd_twd': twd,
            'fed_funds': float(row['fed_funds']),
            'cpi': float(row['us_cpi_index']) if row['us_cpi_index'] else None,
        })
    return out


def add_returns(rows):
    """Monthly returns plus 6-month Fed funds change and CPI inflation over 12 months."""
    by_month = {r['month']: r for r in rows}
    out = []
    for i in range(1, len(rows)):
        prev, cur = rows[i - 1], rows[i]
        if cur['month'] < START:
            continue
        rec = {'month': cur['month']}
        for key in ('gold_usd', 'gold_aud', 'gold_twd', 'aud_usd'):
            rec['r_' + key] = cur[key] / prev[key] - 1
        rec['r_twd_per_usd'] = cur['usd_twd'] / prev['usd_twd'] - 1
        rec['fed_change_6m'] = cur['fed_funds'] - rows[i - 6]['fed_funds']
        year, mon = map(int, cur['month'].split('-'))
        cpi_then = by_month.get(f'{year - 1}-{mon:02d}', {}).get('cpi')
        rec['cpi_yoy'] = cur['cpi'] / cpi_then - 1 if cur['cpi'] and cpi_then else None
        out.append(rec)
    return out


def beta(x, y):
    """OLS slope of y on x, with a conventional standard error (ignores autocorrelation)."""
    slope, intercept = linear_regression(x, y)
    resid = [b - (intercept + slope * a) for a, b in zip(x, y)]
    mx = fmean(x)
    se = sqrt(sum(e * e for e in resid) / (len(x) - 2) / sum((a - mx) ** 2 for a in x))
    return slope, se


def cushion(returns, key):
    """How a local-currency gold return compares with the USD return."""
    usd = [r['r_gold_usd'] for r in returns]
    loc = [r[key] for r in returns]
    down = [(u, l) for u, l in zip(usd, loc) if u < 0]
    up = [(u, l) for u, l in zip(usd, loc) if u > 0]
    b, se = beta(usd, loc)
    return {
        'months': len(usd),
        'beta': b, 'beta_se': se,
        'sd_usd': stdev(usd), 'sd_local': stdev(loc),
        'down_months': len(down),
        'down_cushioned_share': sum(l > u for u, l in down) / len(down),
        'down_mean_usd': fmean(u for u, _ in down),
        'down_mean_local': fmean(l for _, l in down),
        'up_months': len(up),
        'up_damped_share': sum(l < u for u, l in up) / len(up),
    }


def drawdowns(rows, min_fall=DRAWDOWN_MIN):
    """Peak-to-trough falls in USD gold of at least min_fall, with local-currency results."""
    rows = [r for r in rows if r['month'] >= '1999-12']
    episodes, peak, i = [], 0, 1
    while i < len(rows):
        if rows[i]['gold_usd'] >= rows[peak]['gold_usd']:
            peak, i = i, i + 1
            continue
        # walk to the trough before USD gold regains the peak
        j = i
        trough = i
        while j < len(rows) and rows[j]['gold_usd'] < rows[peak]['gold_usd']:
            if rows[j]['gold_usd'] < rows[trough]['gold_usd']:
                trough = j
            j += 1
        fall = rows[trough]['gold_usd'] / rows[peak]['gold_usd'] - 1
        if fall <= -min_fall:
            p, t = rows[peak], rows[trough]
            episodes.append({
                'peak': p['month'], 'trough': t['month'],
                'recovered': j < len(rows),
                'usd': fall,
                'aud': t['gold_aud'] / p['gold_aud'] - 1,
                'twd': t['gold_twd'] / p['gold_twd'] - 1,
                'aud_usd_change': t['aud_usd'] / p['aud_usd'] - 1,
                'twd_per_usd_change': t['usd_twd'] / p['usd_twd'] - 1,
            })
        peak, i = j, j + 1
    return episodes


def rolling(returns, window=WINDOW):
    out = []
    for end in range(window, len(returns) + 1):
        w = returns[end - window:end]
        usd = [r['r_gold_usd'] for r in w]
        out.append({
            'month': w[-1]['month'],
            'beta_aud': linear_regression(usd, [r['r_gold_aud'] for r in w])[0],
            'beta_twd': linear_regression(usd, [r['r_gold_twd'] for r in w])[0],
            'corr_gold_audusd': correlation(usd, [r['r_aud_usd'] for r in w]),
        })
    return out


def spells(points, key, test, min_len=6):
    """Consecutive runs of rolling windows where test(value) holds, at least min_len long."""
    runs, start = [], None
    for i, p in enumerate(points + [None]):
        ok = p is not None and test(p[key])
        if ok and start is None:
            start = i
        if not ok and start is not None:
            if i - start >= min_len:
                runs.append((points[start]['month'], points[i - 1]['month']))
            start = None
    return runs


def regimes(returns):
    def fed(r):
        c = r['fed_change_6m']
        return 'Fed raising' if c > 0.25 else 'Fed cutting' if c < -0.25 else 'Fed on hold'

    def cpi(r):
        if r['cpi_yoy'] is None:
            return None
        return 'US inflation above 3%' if r['cpi_yoy'] > 0.03 else 'US inflation 3% or below'

    out = {}
    for name, label in [('fed', fed), ('inflation', cpi)]:
        groups = {}
        for r in returns:
            g = label(r)
            if g:
                groups.setdefault(g, []).append(r)
        out[name] = {g: {'aud': cushion(rs, 'r_gold_aud'), 'twd': cushion(rs, 'r_gold_twd')}
                     for g, rs in sorted(groups.items())}
    return out


def two_proportion_test(x1, n1, x2, n2):
    """Two-sided z test for a difference in shares. Assumes independent months, which overstates certainty."""
    from statistics import NormalDist
    pooled = (x1 + x2) / (n1 + n2)
    z = (x1 / n1 - x2 / n2) / sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    return z, 2 * (1 - NormalDist().cdf(abs(z)))


def raising_vs_rest(returns):
    """Share of USD-down months cushioned in AUD: Fed raising vs all other months."""
    def counts(rs):
        down = [r for r in rs if r['r_gold_usd'] < 0]
        return sum(r['r_gold_aud'] > r['r_gold_usd'] for r in down), len(down)
    x1, n1 = counts([r for r in returns if r['fed_change_6m'] > 0.25])
    x2, n2 = counts([r for r in returns if r['fed_change_6m'] <= 0.25])
    z, p = two_proportion_test(x1, n1, x2, n2)
    return {'raising': [x1, n1], 'other': [x2, n2], 'z': z, 'p': p}


def analyse(path):
    rows = load(path)
    returns = add_returns(rows)
    roll = rolling(returns)
    short = rolling(returns, SHORT_WINDOW)
    return {
        'sample': {'first_return': returns[0]['month'], 'last_return': returns[-1]['month'],
                   'months': len(returns),
                   'cpi_missing': [r['month'] for r in rows if r['cpi'] is None]},
        'full': {'aud': cushion(returns, 'r_gold_aud'), 'twd': cushion(returns, 'r_gold_twd')},
        'corr_gold_vs_aud_usd': correlation([r['r_gold_usd'] for r in returns],
                                            [r['r_aud_usd'] for r in returns]),
        'corr_gold_vs_twd_per_usd': correlation([r['r_gold_usd'] for r in returns],
                                                [r['r_twd_per_usd'] for r in returns]),
        'drawdowns': drawdowns(rows),
        'rolling_last': roll[-1],
        'aud_no_cushion_spells_36m': spells(roll, 'beta_aud', lambda b: b >= 1),
        'aud_no_cushion_spells_12m': spells(short, 'beta_aud', lambda b: b >= 1, 3),
        'aud_opposite_spells_12m': spells(short, 'corr_gold_audusd', lambda c: c < 0, 3),
        'twd_no_cushion_spells_12m': spells(short, 'beta_twd', lambda b: b >= 1, 3),
        'share_12m_windows_aud_beta_ge_1': sum(p['beta_aud'] >= 1 for p in short) / len(short),
        'share_12m_windows_twd_beta_ge_1': sum(p['beta_twd'] >= 1 for p in short) / len(short),
        'regimes': regimes(returns),
        'raising_vs_rest': raising_vs_rest(returns),
        'rolling': roll,
    }


def report(res):
    s = res['sample']
    print(f"Monthly returns {s['first_return']} to {s['last_return']} ({s['months']} months)")
    for cur in ('aud', 'twd'):
        c = res['full'][cur]
        print(f"\n{cur.upper()} gold vs USD gold")
        print(f"  beta {c['beta']:.2f} (se {c['beta_se']:.2f}) | SD per month: USD {c['sd_usd']:.2%}, {cur.upper()} {c['sd_local']:.2%}")
        print(f"  USD down months {c['down_months']}: smaller fall or gain in {cur.upper()} in {c['down_cushioned_share']:.0%}; "
              f"average {c['down_mean_usd']:+.2%} USD vs {c['down_mean_local']:+.2%} {cur.upper()}")
        print(f"  USD up months {c['up_months']}: smaller gain in {cur.upper()} in {c['up_damped_share']:.0%}")
    print(f"\nCorrelation of monthly returns: USD gold vs AUD/USD {res['corr_gold_vs_aud_usd']:+.2f}; "
          f"USD gold vs TWD per USD {res['corr_gold_vs_twd_per_usd']:+.2f}")
    print('\nUSD gold drawdowns of 15% or more (monthly averages)')
    for d in res['drawdowns']:
        status = '' if d['recovered'] else ' (not yet recovered)'
        print(f"  {d['peak']} to {d['trough']}{status}: USD {d['usd']:+.1%}, AUD {d['aud']:+.1%}, TWD {d['twd']:+.1%} "
              f"| AUD/USD {d['aud_usd_change']:+.1%}, TWD per USD {d['twd_per_usd_change']:+.1%}")
    last = res['rolling_last']
    print(f"\nLatest {WINDOW}-month window to {last['month']}: beta AUD {last['beta_aud']:.2f}, "
          f"beta TWD {last['beta_twd']:.2f}, corr(gold, AUD/USD) {last['corr_gold_audusd']:+.2f}")
    print(f"{WINDOW}-month windows with AUD beta >= 1: {res['aud_no_cushion_spells_36m'] or 'none'}")
    print(f"{SHORT_WINDOW}-month windows with AUD beta >= 1 ({res['share_12m_windows_aud_beta_ge_1']:.0%} of windows), by end month:")
    for a, b in res['aud_no_cushion_spells_12m']:
        print(f'  {a} to {b}')
    print(f"  ...with gold and AUD/USD moving in opposite directions: {res['aud_opposite_spells_12m']}")
    print(f"{SHORT_WINDOW}-month windows with TWD beta >= 1: {res['share_12m_windows_twd_beta_ge_1']:.0%} of windows")
    t = res['raising_vs_rest']
    print(f"\nUSD-down months cushioned in AUD: Fed raising {t['raising'][0]}/{t['raising'][1]}, other months "
          f"{t['other'][0]}/{t['other'][1]}; z {t['z']:.2f}, p {t['p']:.4f} (treats months as independent)")
    for name, groups in res['regimes'].items():
        print(f'\nBy {name} regime')
        for g, v in groups.items():
            a, t = v['aud'], v['twd']
            print(f"  {g:26} n={a['months']:3}  beta AUD {a['beta']:.2f} ±{1.96 * a['beta_se']:.2f}  "
                  f"down months cushioned {a['down_cushioned_share']:.0%} (of {a['down_months']})  "
                  f"| beta TWD {t['beta']:.2f} ±{1.96 * t['beta_se']:.2f}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--data', type=Path, default=Path(__file__).with_name('data') / 'monthly.csv')
    parser.add_argument('--json', type=Path, help='write all results, including rolling windows, to a new JSON file')
    args = parser.parse_args(argv)
    res = analyse(args.data)
    report(res)
    if args.json:
        with args.json.open('x', encoding='utf-8') as stream:
            json.dump(res, stream, indent=1)


if __name__ == '__main__':
    main()
