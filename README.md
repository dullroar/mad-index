# Mutually Assured Disruption Index (MAD)

**When one system looks stressed, what else is happening that week?**

[**Open the interactive dashboard**](https://dullroar.github.io/mad-index/) ·
[Download the offline page](https://github.com/dullroar/mad-index/raw/refs/heads/main/dashboards/index.html) ·
[How we measure stress](DESIGN.md) · [Technical specification](SPEC.md)

MAD compares seven weekly readings. Open a week to see the underlying
measurements, how they changed and which sources reported. Three high
readings in the same week call for review. The monitor cannot predict an
interruption or estimate a loss.

## Explore the monitor

- [Open Daily Pulse](https://dullroar.github.io/mad-index/#daily).
  It opens on the latest UTC date with a reported value, including zero.
  Select another date to see that day or a gap. **Latest** resets the
  date. The seven weekly readings keep their own publication dates.
- [Browse weekly history](https://dullroar.github.io/mad-index/#history).
  Filter by date, area or status. Choose **All calendar weeks** to see
  each Monday since January 1, 2025. An unpublished week has no score.
- [Explore Health](https://dullroar.github.io/mad-index/#public-health).
  Compare US hospital pressure with its history. Check how many
  hospitals reported. Select a disease to see how many jurisdictions
  reported positive entries each week. Inpatient occupancy sets the
  [Health flag](https://dullroar.github.io/mad-index/#area/2026-12-07/HLT).
- [Explore US container shipping](https://dullroar.github.io/mad-index/#shipping).
  On December 15, 2026 the national queue ranked 51.71. The
  [Los Angeles–Long Beach queue](https://dullroar.github.io/mad-index/#shipping/2026-12-14/LOG/waiting/1/all)
  ranked 97.95 against its own history. Compare locations, filter by year
  or select a chart bar. Rail dwell still sets the Logistics flag.
- [Check the October 26 rail gap](https://dullroar.github.io/mad-index/#health/2026-10-26/LOG).
  Six areas reported. Could the missing reading change the review decision?
- [Compare space weather, Cyber and geopolitical news](https://dullroar.github.io/mad-index/#comparison/2026-01-19/Kp).
  The earlier study has 49 weeks and a different set of measures.

The [December 7 brief](https://dullroar.github.io/mad-index/#brief/2026-12-07/CYB)
shows two highs in the first seven-area release. Cyber ranked 99.04
and Health ranked 91.47. Three highs would trigger review.

The first seven-area release covers October 19 through December 13,
2026. The calendar starts earlier so you can see where public evidence
begins. The [schedule](https://dullroar.github.io/mad-index/#trial)
shows the next eight Friday deadlines. The separate reliability study
keeps its original six areas and Friday cutoffs. The public score adds
the latest reviewed Health observation for the same week.

## Acknowledgement

Margaret Devere put the distinction plainly. **“High doesn’t mean bad.”**
A high rank tells you where a reading falls in its history. More cargo
capacity and longer waits can both rank high. Their implications differ.

Joel Luehmann asked how [data revisions](DESIGN.md#data-revisions) change the
picture and what a team should do with a reading. For each concern,
identify the exposed operation, the evidence that would change your
decision, the person responsible and the next review time. If the team
decides to wait, record what would prompt action.

## Where did we lose you?

[Open a public GitHub issue](https://github.com/dullroar/mad-index/issues/new).
Tell us which week you looked at, what you thought a number meant and
what you expected to see next. The feedback link inside the dashboard
includes the current view and week. Please leave out sensitive information.

[MIT license](LICENSE) for the code. Each data source retains its own terms.
