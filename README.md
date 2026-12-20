# Mutually Assured Disruption Index (MAD)

**When one system looks stressed, what else is happening that week?**

[**Open the interactive dashboard**](https://dullroar.github.io/mad-index/) ·
[Download the offline page](https://github.com/dullroar/mad-index/raw/refs/heads/main/dashboards/index.html) ·
[How we measure stress](DESIGN.md) · [Technical specification](SPEC.md)

[![Eight weeks of percentile ranks across six areas. Cyber was high five times. The October 26 rail reading is missing.](docs/validation/eight-weeks.png)](https://dullroar.github.io/mad-index/#history/2026-12-07/CYB)

Seven of these eight weeks had a high reading. **None had three at once.**
That difference is why we show the individual readings and how often
they coincide. A team can see what changed and decide what to investigate.

This is a **working prototype**. The sample covers October 19 through
December 13, 2026. It uses historical observations from finance, cyber,
US rail, disaster declarations, geopolitical news and US diesel prices.
It cannot predict an interruption or show how much a company could lose.

## Try it in a minute

1. [Open November 23](https://dullroar.github.io/mad-index/#brief/2026-11-23/CYB).
   CISA added 18 vulnerabilities to its catalog. Did other areas rise with Cyber?
2. [Compare the next two weeks](https://dullroar.github.io/mad-index/#history/2026-11-30/HAZ).
   Disaster declarations rose to ten, then fell to zero. Select a cell to see
   the underlying measurement and its source.
3. [Look at October 26](https://dullroar.github.io/mad-index/#health/2026-10-26/LOG).
   One rail input was missing. Could that gap have changed the conclusion?

[![December 7 weekly brief showing six readings, week-over-week changes and eight-week trends. Cyber was the only high.](docs/validation/weekly-brief.png)](https://dullroar.github.io/mad-index/#brief/2026-12-07/CYB)

## Where did we lose you?

[Open a public GitHub issue](https://github.com/dullroar/mad-index/issues/new).
Tell us which week you looked at, what you thought a number meant and
what you expected to see next. The feedback link inside the dashboard
includes the current view and week. Please leave out sensitive information.

## What comes next

The [2027 trial](https://dullroar.github.io/mad-index/#trial) asks whether
we can get enough data by Friday. We will keep missed weeks visible.
The [design](DESIGN.md) explains the sources, thresholds, gaps,
earlier experiments and how to reproduce the page.

[MIT license](LICENSE) for the code. Each data source retains its own terms.
