# Financial & Economic Research · Pilot 01: Gold through an Australian lens

**Financial & Economic Research Program · You-Jyun Chen · Interim, December 2026**

When gold falls in US dollars, how much of that decline does an Australian investor see? This pilot compares the same gold series in two currencies and checks how much the answer depends on the starting date.

[Read the research note](research_report.pdf) · [Inspect the Python analysis](market_analysis.py) · [See the roadmap](ROADMAP.md)

## What the pilot found

The working dataset contains 14 paired observations, one per weekday from 28 October to 16 November 2026. The FX series has been verified against the RBA; the results remain interim because the sample is short.

| Start through 16 Nov | AUD/USD | Gold in USD | Indicative gold in AUD |
|---|---:|---:|---:|
| 28 Oct | −3.91% | −5.06% | −1.19% |
| 29 Oct | −4.17% | −3.92% | +0.26% |

- **Currency conversion narrowed the loss in both windows.** The weaker Australian dollar offset 3.86 percentage points of the USD decline from 28 October.
- **The sign of the AUD return depends on one day.** On 29 October, gold fell about 1.2% in USD while AUD/USD rose about 0.3%, so AUD gold lost about 1.5% that day. Removing it turns −1.19% into +0.26%. With 14 observations, endpoint choice can dominate the result.
- **No reliable FX–gold relationship is visible.** The correlation of AUD/USD and USD gold returns over 13 intervals was +0.19, with an approximate 95% confidence interval of −0.40 to +0.67 (p ≈ 0.53). The sample is consistent with no relationship.

## Run locally

Python 3.10+ with the standard library. From the repository root:

~~~bash
python3 market_analysis.py
python3 -m unittest -v
~~~

The default run uses five invented observations. Expect −1.54% for AUD/USD, −2.00% for USD gold and −0.47% for indicative AUD gold. Its correlation interval (−0.72 to +1.00) shows how little four intervals can say. No network access, accounts or API keys are required.

To use your own paired observations:

~~~bash
python3 market_analysis.py --data prices.csv --out returns.csv
~~~

Use a new output filename each time. Required input columns:

| Column | Definition |
|---|---|
| date | ISO date, YYYY-MM-DD, unique and increasing |
| aud_usd | USD per AUD, positive and finite |
| xau_usd | USD per troy ounce, positive and finite |

Provide at least three rows. Additional columns are ignored, and a blank or invalid value stops the run with the line number. Each return spans consecutive available observations, so a Friday-to-Monday interval covers three calendar days; the script reports how many intervals do. The first return is blank. Exported returns are decimals. The script reports sample standard deviations per interval, the Pearson correlation of FX and USD gold returns and an approximate 95% confidence interval for it (Fisher z, needs at least four intervals).

## Evidence and limitations

- **Sources.** FX quotes are the daily AUD/USD rates published by the RBA (table F11.1, series FXRUSD, from the [RBA statistical tables](https://www.rba.gov.au/statistics/tables/)), which are the WM/Reuters 4pm Sydney fix; gold follows [Twelve Data gold history](https://twelvedata.com/markets/300755/commodity/xau-usd/historical-data).
- **FX verified.** The opening value was first recorded from a secondary news report. On 16 December 2026 all 14 FX observations were checked against the [F11.1 file](https://www.rba.gov.au/statistics/tables/csv/f11.1-data.csv) (publication date 15 December 2026) and match it, from 0.7034 on 28 October to 0.6759 on 16 November. The gold series has not been checked against a second source.
- **Timing.** RBA rates are taken at 4pm Sydney time; the gold series uses a daily close set many hours later. Part of each day's AUD gold move therefore reflects price changes that the FX rate has not yet seen. No interpolation is applied.
- **Volatility.** Standard deviations are per observation interval, mixing one-day and three-day intervals. They are not annualised.
- **Scope.** No trading costs, fund fees or hedging are included. No causal or forecasting claim follows from these comparisons.
- **Reproducibility.** The public release excludes the vendor observations pending a redistribution review, so the demo reproduces the method only, not the reported figures.

## Next

This pilot is the first analysis module for a planned dashboard of financial and economic data that updates itself daily. The next step is the data layer: a scheduled job that collects, checks and stores the latest observations. The three-layer plan, research priorities and data sources are in [ROADMAP.md](ROADMAP.md). The pipeline, dashboard, event matcher and forecasts are planned, not built.
