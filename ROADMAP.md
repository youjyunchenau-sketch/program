# Roadmap

**Financial & Economic Research Program · You-Jyun Chen · Version 0.5, December 2026**

Everything below is planned work unless marked done. Nothing here is a finding.

## Goal

A dashboard of financial and economic data that updates itself, with research built on top of it. The work is built in three layers. Each layer is useful on its own before the next one starts, so a working product exists early rather than at the end.

| Layer | What it does | Status |
|---|---|---|
| 1. Data | Collects the latest data on a schedule, checks it and stores its history | Next |
| 2. Dashboard | Shows the latest values, recent changes and history, with source and update time for every series | Planned |
| 3. Analysis | Adds research to the dashboard: cross-currency returns, event studies, historical event matching, forecast evaluation | Pilot 01 done |

## Layer 1: Data

A scheduled job (GitHub Actions, free on public repositories) runs a Python script each day. It downloads new observations, validates them, appends them to versioned CSV files and logs the result. A failed or invalid download never overwrites the last good data.

**First data sources**

| Source | Series | Frequency | Access | Can it be shown publicly? |
|---|---|---|---|---|
| RBA statistical tables | Cash rate, money-market rates (F1), AUD/USD (F11.1) | Daily | CSV download, no key | RBA's own series: yes, with attribution (CC BY 4.0). AUD/USD is the WM/Reuters 4pm fix, which is third-party material: check before republishing |
| ABS Indicator API | Headline Australian indicators (e.g. GDP, retail trade, earnings) | Monthly or quarterly | Free key, by request form | Yes, with attribution (CC BY 4.0), subject to the API terms |
| FRED API | US rates, yields, inflation, unemployment | Daily to monthly | Free key | Series without a copyright notice: yes. Series with one: permission needed |
| FRED (Federal Reserve H.10) | AUD/USD (DEXUSAL), USD/TWD | Daily, published weekly | Free key | Page shows both a copyright warning and "Public Domain: Citation Requested": to be confirmed |
| World Bank Pink Sheet | Gold, USD per ounce, monthly average | Monthly | Free download | To be confirmed (likely CC BY) |
| LBMA Gold Price | Gold, daily | Daily | Historical data needs a licence or a non-commercial/educational self-certification | Not for public display without an IBA licence: private research only |
| Stock data | S&P 500, individual stocks | Daily | FRED's S&P 500 prohibits reproduction without permission; Alpha Vantage's free tier is for personal, non-commercial use | No: stocks stay out of the public version |

**First-version series (10), in three panels**

| Panel | Series |
|---|---|
| Australia | RBA cash rate, AUD/USD, CPI, unemployment rate |
| United States | Federal funds rate, 10-year Treasury yield, CPI, unemployment rate, USD/TWD |
| FX and gold | AUD/USD, USD/TWD, gold (monthly in the public version), with gold shown in USD, AUD and TWD |

Gold is the first market asset because a public source exists; stocks return once a source that permits public display is found.

**Data controls:** a source register (owner, licence, refresh time), a data dictionary, validation rules per series (dates increasing, values positive and finite, no large unexplained jumps), a run log and an issue log.

**Done when:** the job has run daily for 30 days with at least 95% successful runs, and every series has a source-register entry and a licence decision.

## Layer 2: Dashboard

A static web page rebuilt by the same daily job and published with GitHub Pages. Its purpose is to tell a reader **what the market is doing, why, and what the evidence is**. Each panel has three parts:

| Part | Content | Updated |
|---|---|---|
| Now | Latest value, change over one day, one week and one month, history chart | Daily, automatically |
| Why | A short explanation of recent moves, labelled as interpretation, with alternative explanations | Weekly, written by hand |
| Evidence | Source link, release date and last update time for every number | Automatically |

A data-health panel shows which series are stale or failed.

**Done when:** three to five test users can find and correctly read a series, its source and its last update within five minutes (task completion of at least 90%).

## Layer 3: Analysis

Research is added to the dashboard one module at a time, in priority order:

| Priority | Objective | Question |
|---:|---|---|
| 1 | Historical pattern recognition | Which past events resemble today's, and how did markets move afterwards? |
| 2 | Market driver analysis | Why did markets react the way they did, and under what conditions does the reaction change? |
| 3 | Predictive analytics | Does historical similarity improve forecasts against an unconditional baseline on unseen dates? |
| 4 | Investment decision support | Do any findings survive costs and downside-risk tests? |
| 5 | Cross-market and labour effects | Do US market shocks lead Australian and Taiwanese labour indicators? |

The first module generalises Pilot 01 (gold through an Australian lens) to run on live data. The second records consensus expectations before each release so that surprises can be measured.

## Where the contribution should come from

1. **An analytical method.** Matching market events only on information available at release time (surprise direction and size, prior rate expectations, competing announcements), so comparisons do not use hindsight.
2. **A tool that existing sources do not provide.** For a chosen set of conditions, the dashboard shows why past events matched, how many there were, the spread of subsequent returns and the counterexamples, rather than a single average.

Novelty will be checked through a review of existing products and short user interviews before it is claimed.

## Pilot 01 status

- Done: FX series verified against RBA table F11.1 (16 December 2026); tests and confidence interval added.
- Remaining: align FX and gold timestamps, cross-check the gold series, extend the sample. These move into Layer 1 once the pipeline collects the data automatically.

## Known operational risks

- In a public repository, GitHub disables scheduled workflows after 60 days without repository activity. The data job's own commits should keep the repository active; the dashboard's health panel will show if updates stop.
- Free API tiers have small daily limits, so the first version tracks a short list of series.
- Data licences differ by series and are recorded before anything is published.

## Learning plan

Each layer brings in the skills it needs: Python data collection, validation and GitHub Actions for Layer 1; charting, usability testing and a weekly written explanation of one indicator or market move for Layer 2; the economics of rate expectations and exchange rates, event studies and out-of-sample evaluation for Layer 3.
