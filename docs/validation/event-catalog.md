# Independent event and control catalog

Version: 1
Selection date: 2026-12-19
Series: MAD-experimental-2

comparator: FDIC insured bank failures and reported deposits at closure
event: Silicon Valley Bank closure, 2023-03-10
ordinary-control: 2023-02-06 through 2023-02-12; 2023-04-10 through 2023-04-16
holdout: unseen

## Selection and evidence

Select the FDIC's documented Silicon Valley Bank closure as a financial stress case. Select it by the independent administrative closure, not by index values. The [FDIC 2023 annual report](https://www.fdic.gov/about/financial-reports/reports/2023annualreport/ar23section1.pdf) reports closure on March 10 and about $119 billion in deposits at closure. This is a bank-level outcome, not a global stress measurement. The FDIC and OFR are separate publishers, but both measure aspects of the financial system. Their measurements can share underlying events. Rights and access for any future data use remain subject to qualification.

The event week is 2023-03-06 through 2023-03-12 UTC. The mechanism is a deposit run and bank failure in the United States. FIN is the affected prototype domain. Expect higher FIN stress relative to the two control weeks, but global coverage, daily timing and market response can weaken or reverse this expectation. CYB is not expected to detect this financial event. The equal-weight headline can dilute a single-domain response. Record a miss and its limits rather than changing the case.

## Controls and evaluation

Use the weeks four weeks before and five weeks after the event week, as fixed calendar matches. Both are outside the event week. These are comparison weeks, not certified uneventful weeks. Other events may affect them. Use all three weeks without replacement or outcome-based exclusions. If data are missing, report the gap and do not substitute another week. Compare the FIN event percentile with each control and its two-week median; also report the raw values and coverage. Evaluate the event week and these two controls only. Report CYB and the composite separately, including missing results. Do not infer prediction or causation from this case.

Correct ingestion means the qualified source records, dates, vintages and arithmetic reproduce the stated method. A match to the FDIC closure does not establish ingestion correctness. Use independent fixture and replay tests for that. Usefulness asks whether the predeclared FIN direction appears against the controls and whether coverage permits the comparison. Preserve negative findings and ambiguity. Do not examine 2026 holdout results until this catalog and the method are frozen and reviewed.
