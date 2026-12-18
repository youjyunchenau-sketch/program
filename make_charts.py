"""Draw the Research 02 charts (needs matplotlib). Run from this folder: python3 make_charts.py"""
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import gold_currencies as g

HERE = Path(__file__).parent
OUT = HERE / 'charts'
INK, MUTED, GRID, SURFACE = '#191919', '#666666', '#e3e3e3', '#ffffff'
USD, AUD, TWD = '#257de0', '#f47230', '#00b894'   # categorical slots 1-3, validated all-pairs
BAND = '#ececec'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK,
    'axes.edgecolor': GRID, 'axes.labelcolor': MUTED, 'axes.titlecolor': INK,
    'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
    'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.grid': True, 'grid.color': GRID,
    'grid.linewidth': 0.6, 'axes.spines.top': False, 'axes.spines.right': False,
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.dpi': 200,
})


def d(month):
    y, m = map(int, month.split('-'))
    return date(y, m, 15)


def note(fig, text):
    fig.text(0.01, 0.01, text, fontsize=8, color=MUTED, ha='left', va='bottom')


def chart_index(rows, episodes):
    rows = [r for r in rows if r['month'] >= '1999-12']
    base = rows[0]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for e in episodes:
        ax.axvspan(d(e['peak']), d(e['trough']), color=BAND, lw=0, zorder=0)
    for key, col, name in [('gold_usd', USD, 'USD'), ('gold_aud', AUD, 'AUD'), ('gold_twd', TWD, 'TWD')]:
        ys = [100 * r[key] / base[key] for r in rows]
        ax.plot([d(r['month']) for r in rows], ys, color=col, lw=2, label=f'Gold in {name}')
    ax.set_yscale('log')
    ax.set_yticks([100, 200, 500, 1000, 2000])
    ax.set_yticklabels(['100', '200', '500', '1,000', '2,000'])
    ax.set_title('Gold priced in three currencies, December 1999 = 100')
    ax.set_ylabel('Index (log scale)')
    ax.legend(frameon=False, loc='upper left')
    ax.set_xlim(d('1999-12'), d('2027-03'))
    note(fig, 'Shaded: falls of 15% or more in USD gold, peak to trough. Monthly averages. '
              'Sources: World Bank Pink Sheet (gold); Federal Reserve H.10 via FRED (FX).')
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / '1_gold_index.png')


def chart_drawdowns(episodes):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    width, gap = 0.26, 0.02
    for i, (key, col, name) in enumerate([('usd', USD, 'USD'), ('aud', AUD, 'AUD'), ('twd', TWD, 'TWD')]):
        xs = [k + (i - 1) * (width + gap) for k in range(len(episodes))]
        vals = [100 * e[key] for e in episodes]
        ax.bar(xs, vals, width, color=col, label=f'Gold in {name}', zorder=2)
        for x, v in zip(xs, vals):
            ax.annotate(f'{v:+.0f}%', (x, v), xytext=(0, -11 if v < 0 else 3), textcoords='offset points',
                        ha='center', fontsize=8, color=INK)
    labels = []
    for e in episodes:
        tail = ' (ongoing)' if not e['recovered'] else ''
        labels.append(f"{d(e['peak']):%b %Y} to\n{d(e['trough']):%b %Y}{tail}")
    ax.set_xticks(range(len(episodes)))
    ax.set_xticklabels(labels)
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_ylim(min(100 * e['usd'] for e in episodes) - 8, 16)
    ax.set_ylabel('Peak-to-trough change (%)')
    ax.set_title('How much each gold slump cost, by currency')
    ax.legend(frameon=False, loc='lower right', ncol=3)
    ax.grid(axis='x', visible=False)
    note(fig, 'Episodes are dated by USD gold; AUD and TWD changes are over the same months. Monthly averages.')
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / '2_drawdowns.png')


def chart_rolling(res):
    roll = res['rolling']
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for a, b in res['aud_no_cushion_spells_12m']:
        # a spell lists window end months; shade the months those 12-month windows cover
        y, m = map(int, a.split('-'))
        k = y * 12 + (m - 1) - 11
        start = f'{k // 12}-{k % 12 + 1:02d}'
        ax.axvspan(d(start), d(b), color=BAND, lw=0, zorder=0)
    xs = [d(p['month']) for p in roll]
    for key, col, name in [('beta_aud', AUD, 'AUD'), ('beta_twd', TWD, 'TWD')]:
        ys = [p[key] for p in roll]
        ax.plot(xs, ys, color=col, lw=2, label=f'Gold in {name}')
        ax.annotate(f'{name} {ys[-1]:.2f}', (xs[-1], ys[-1]), xytext=(6, 0), textcoords='offset points',
                    va='center', fontsize=9, color=INK)
    ax.axhline(1, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.text(d('2003-06'), 1.02, 'Moves one for one with USD gold', fontsize=8, color=MUTED, va='bottom')
    ax.set_ylim(0, 1.3)
    ax.set_xlim(d('2002-06'), d('2028-03'))
    ax.set_ylabel('Beta to USD gold, 36-month window')
    ax.set_title('How strongly local-currency gold follows USD gold')
    ax.legend(frameon=False, loc='lower left', ncol=2)
    note(fig, 'Below 1: moves in USD gold are partly offset by the exchange rate.\nShaded: periods covered by 12-month '
              'windows in which AUD gold moved at least one for one with USD gold.')
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / '3_rolling_beta.png')


def chart_regimes(res):
    groups = res['regimes']['fed']
    order = ['Fed cutting', 'Fed on hold', 'Fed raising']
    shares = [100 * groups[k]['aud']['down_cushioned_share'] for k in order]
    ns = [groups[k]['aud']['down_months'] for k in order]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.bar(range(3), shares, 0.5, color=AUD, zorder=2)
    for i, (s, n) in enumerate(zip(shares, ns)):
        ax.annotate(f'{s:.0f}%\n({n} months)', (i, s), xytext=(0, 4), textcoords='offset points',
                    ha='center', fontsize=9, color=INK)
    ax.set_xticks(range(3))
    ax.set_xticklabels(['Cutting', 'On hold', 'Raising'])
    ax.set_xlabel('Fed funds rate over the previous six months')
    ax.set_ylim(0, 110)
    ax.set_ylabel('Share of months (%)')
    ax.set_title('When USD gold fell, how often AUD gold fell less')
    ax.grid(axis='x', visible=False)
    note(fig, 'Months in which USD gold fell, January 2000 to November 2026.\nRaising or cutting: a change of more than '
              '0.25 percentage points.')
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(OUT / '4_fed_regimes.png')


def main():
    OUT.mkdir(exist_ok=True)
    rows = g.load(HERE / 'data' / 'monthly.csv')
    res = g.analyse(HERE / 'data' / 'monthly.csv')
    chart_index(rows, res['drawdowns'])
    chart_drawdowns(res['drawdowns'])
    chart_rolling(res)
    chart_regimes(res)


if __name__ == '__main__':
    main()
