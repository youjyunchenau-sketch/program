# Research 02 · Gold in three currencies, 2000–2026

**Financial & Economic Research Program · You-Jyun Chen · December 2026**

When gold falls in US dollars, do Australian and Taiwanese investors lose less? When does that protection fail, and what was happening in those periods? Pilot 01 asked this over 14 days; this study uses 323 months.

## Short answer

- **For Australian investors, usually yes.** In months when gold fell in USD, gold in AUD fell less 65% of the time. In three of the four big gold slumps since 2000, the AUD offset most of the loss.
- **The protection cuts both ways and does not reduce overall risk.** AUD gold also gained less in 67% of rising months, and its month-to-month volatility (3.75%) is about the same as USD gold's (3.78%).
- **It is weak right now.** In the slump that began in February 2026, USD gold fell 23.9% and AUD gold fell 21.2%, because the Australian dollar fell only 3.4%.
- **For Taiwanese investors, the effect is smaller and less reliable.**
- **It was strongest when the Fed was raising rates** (86% of falling months cushioned, against 58% otherwise). This is a pattern worth testing, not a proven cause.

## Findings

### 1. AUD gold follows USD gold less than one for one

![Gold index in USD, AUD and TWD](charts/1_gold_index.png)

| Measure, monthly returns Jan 2000 – Nov 2026 | Gold in AUD | Gold in TWD |
|---|---:|---:|
| Beta to USD gold (1 = moves one for one) | 0.73 (± 0.08) | 0.92 (± 0.04) |
| USD gold fell (139 months): local currency fell less | 65% | 60% |
| Average return in those months (USD: −2.46%) | −1.42% | −2.15% |
| USD gold rose (174 months): local currency rose less | 67% | 56% |
| Standard deviation of monthly returns (USD: 3.78%) | 3.75% | 3.69% |

The cushion exists because the Australian dollar tends to move with gold: the correlation between monthly changes in USD gold and AUD/USD is +0.38. When gold falls, the AUD usually falls too, so each ounce is worth less in USD but more AUD per USD. The Taiwanese dollar shows a weaker version of the same pattern (correlation of USD gold with TWD per USD: −0.25).

### 2. In the big slumps, the cushion ranged from total to small

![Drawdowns by currency](charts/2_drawdowns.png)

| USD gold slump (monthly averages) | USD | AUD | TWD | AUD/USD | TWD per USD |
|---|---:|---:|---:|---:|---:|
| Mar 2008 – Nov 2008 | −21.4% | **+10.0%** | −14.9% | −28.5% | +8.3% |
| Sep 2011 – Dec 2015 | −39.3% | −14.4% | −33.0% | −29.1% | +10.3% |
| Aug 2020 – Oct 2022 | −15.5% | −4.4% | −8.1% | −11.6% | +8.8% |
| Feb 2026 – Nov 2026 (not yet recovered) | −23.9% | −21.2% | −20.5% | −3.4% | +4.5% |

The size of the cushion is set almost entirely by how far the local currency fell at the same time. In 2008 the AUD fell further than gold, so AUD gold rose. In 2026 the AUD barely moved, so there was little cushion. Pilot 01 (28 October to 16 November 2026) sits inside this latest slump.

### 3. The cushion vanished only during gold rallies

![Rolling beta](charts/3_rolling_beta.png)

Over 36-month windows, AUD gold followed USD gold one for one or more only in the four windows ending October 2011 to January 2012. Over 12-month windows it did in 10% of windows, grouped into five spells (by window end month): Feb–Jul 2002, Oct 2009–Jan 2010, Feb–Apr 2011, Aug 2011–Feb 2012 and Aug 2019–Mar 2020.

In all five spells, the 12-month correlation between USD gold and AUD/USD turned negative (gold and the AUD moved in opposite directions from month to month), and USD gold had risen 19–44% over the window. None occurred during a gold slump. One reading is that in periods of market stress gold can rise as a safe haven while the AUD falls as a risk-sensitive currency, which amplifies gains in AUD gold. This explanation has not been tested here.

For TWD gold, 12-month windows reached one for one in 32% of windows, and the latest 36-month beta is 0.97: for a Taiwanese investor, the exchange rate currently offers almost no offset.

### 4. The cushion was strongest when the Fed was raising rates

![Fed regimes](charts/4_fed_regimes.png)

| Fed funds rate over the previous six months | Months | Beta, AUD gold | USD gold fell: AUD fell less |
|---|---:|---:|---:|
| Cutting (down more than 0.25 pp) | 72 | 0.75 ± 0.20 | 54% of 26 |
| On hold | 168 | 0.75 ± 0.10 | 60% of 77 |
| Raising (up more than 0.25 pp) | 83 | 0.65 ± 0.11 | 86% of 36 |

Falling months were cushioned in 31 of 36 cases when the Fed was raising rates, against 60 of 103 otherwise (z = 3.03, p = 0.0025). That test treats each month as independent, which overstates the evidence: the raising months come from only four tightening cycles (1999–2000, 2004–06, 2016–18 and 2022–23). The betas overlap. A plausible mechanism is that Fed tightening strengthens the US dollar, pushing down both gold in USD and the AUD, but this is a hypothesis for the next study. Months with US inflation above 3% show a similar but weaker pattern (76% of 49 falling months cushioned, against 60% of 89).

## What this does and does not show

It shows how the three price series moved together historically. It does not show why, does not predict the next month, and is not a recommendation to buy, sell or hedge gold. A cushion that lowers losses also lowers gains, and an Australian investor holding gold carries currency risk as well as gold risk.

## Method

- **Data:** monthly averages, December 1999 to November 2026 (323 monthly returns). Gold in AUD = USD gold / USD per AUD; gold in TWD = USD gold × TWD per USD.
- **Beta:** least-squares slope of local-currency gold returns on USD gold returns; ± is 1.96 conventional standard errors, which ignore autocorrelation.
- **Slumps:** peak-to-trough falls of 15% or more in monthly-average USD gold; the trough is the lowest month before USD gold regains its previous peak.
- **Regimes:** raising or cutting if the effective Fed funds rate changed by more than 0.25 percentage points over the previous six months; US inflation is CPI over twelve months.
- **US CPI for October 2025 is missing** in the source (FRED shows no value), so October 2025 and October 2026 are left out of the inflation comparison.

## Limitations

- Monthly averages smooth daily moves, so slumps measured here are smaller than intra-month extremes, and returns are not the returns of any investable product.
- The regime split is one of several reasonable choices; the result was not tested with other thresholds.
- Before June 2025 the World Bank gold series is the London afternoon fixing; from June 2025 it is a spot average.
- Transaction costs, storage, taxes and hedging are excluded.

## Data and licences

| Data | Source | Terms |
|---|---|---|
| Gold, $/troy oz, monthly | World Bank Commodity Price Data (the Pink Sheet), updated 2 December 2026 | World Bank data are CC BY 4.0 unless the metadata says otherwise. The gold series is compiled from third-party sources (including Bloomberg, Kitco, the IMF and the London Bullion Market), so redistribution of this column is being confirmed |
| AUD/USD (EXUSAL), TWD per USD (EXTAUS) | Board of Governors of the Federal Reserve System, H.10, via FRED | Being confirmed (FRED shows both a copyright note and "Public Domain: Citation Requested") |
| Effective Fed funds rate (FEDFUNDS), US CPI (CPIAUCSL) | Federal Reserve; US Bureau of Labor Statistics; via FRED | Public data, citation requested |

The World Bank: Commodity Price Data (the Pink Sheet). Federal Reserve Bank of St. Louis, FRED.

## Reproduce

Python 3.10+, standard library (charts need matplotlib). From this folder:

~~~bash
python3 fetch_data.py --out data/monthly_new.csv   # download fresh data (needs internet)
python3 gold_currencies.py                          # print the findings
python3 make_charts.py                              # redraw the charts
python3 -m unittest -v                              # 11 tests
~~~

`data/monthly.csv` is the dataset used for the figures above (downloaded 16 December 2026). `fetch_data.py` is the first piece of the planned automatic data pipeline.

## Next questions

1. Does the pattern hold with daily data and with point-to-point (end-of-month) prices?
2. Is the Fed-tightening pattern explained by the US dollar's strength? Test with a broad US dollar index.
3. Do periods of market stress (for example, high volatility) explain the five spells without a cushion?
4. Does the AUD respond to Australian conditions (RBA rates, commodity prices) in ways that change the cushion?
