# Impact Score — Methodology and Decision Log

**Project:** IPL Player Performance Data Analysis  
**Model Version:** V1  
**Last Updated:** 1 January 2027  
**Dataset Coverage:** IPL 2008–2025  
**Status:** Methodology finalized; production implementation in progress.

---

## 1. Objective

The Impact Score aims to provide a statistically grounded measure of historical IPL player performance by incorporating cumulative output, efficiency, disciplinary contribution and playing role.

The model aims to:

- Evaluate batters, bowlers and all-rounders within a common scoring framework.
- Recognize both sustained historical contribution and performance efficiency.
- Reduce the influence of insufficient sample sizes.
- Recognize meaningful contributions across multiple disciplines.
- Maintain transparency, interpretability and reproducibility.
- Provide independent all-time and recent performance assessments.

The Impact Score is a relative historical performance index, not a direct measure of match-winning probability, absolute cricketing ability or future performance.

---

## 2. Evaluation Periods

Two independent evaluation periods are maintained:

- **All-Time:** All available IPL seasons.
- **Recent:** The latest three seasons represented in the dataset.

For the current dataset:

- All-Time: 2008–2025.
- Recent: 2023–2025.

Statistical aggregation, eligibility, benchmarks, normalization, standardization, player categorization and correlation estimation are performed independently for each period.

Recent seasons are determined dynamically from the latest year available in the dataset.

Scores from different periods represent performance relative to different reference populations and should not be interpreted as directly equivalent absolute measurements.

---

## 3. Disciplinary Eligibility

Minimum participation thresholds are applied before calculating disciplinary scores.

| Evaluation Period | Minimum Balls Faced