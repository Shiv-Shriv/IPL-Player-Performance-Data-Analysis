# Impact Score — Methodology and Decision Log

**Project:** IPL Player Performance Data Analysis  
**Model Version:** V1  
**Last Updated:** 1 January 2027  
**Dataset Coverage:** IPL 2008–2025  
**Status:** Backend implemented and validated; Streamlit integration pending.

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

| Evaluation Period | Minimum Balls Faced | Minimum Legal Balls Bowled |
|---|---:|---:|
| All-Time | 250 | 100 |
| Recent | 100 | 60 |

Eligibility is independent for batting and bowling and separate from role classification. These are heuristic minimum sample sizes, not statistically optimized cutoffs. Missing disciplinary scores remain NaN rather than zero.

## 4. Statistical aggregation

The ball-by-ball dataset is aggregated independently for each period. Total delivery runs equal batsman runs plus extras.

| Batting metric | Definition |
|---|---|
| Runs | Sum of batsman runs |
| Balls faced | Deliveries excluding wides |
| Dismissals | Dismissals grouped by player dismissed, excluding retired hurt |
| Average | Runs / dismissals |
| Strike rate | 100 × runs / balls faced |
| Runs per innings | Runs / distinct batting match IDs |
| Boundary percentage | 100 × count of deliveries with 4 or 6 batsman runs / balls faced |
| Dot-ball percentage | 100 × faced deliveries with zero batsman runs / balls faced |
| Balls per boundary | Balls faced / boundaries (descriptive only) |

| Bowling metric | Definition |
|---|---|
| Wickets | Caught, bowled, lbw, stumped, caught and bowled, hit wicket |
| Balls bowled | Deliveries excluding wides and no-balls |
| Runs conceded | Total runs less byes, leg byes and penalty runs |
| Economy | 6 × runs conceded / legal balls |
| Wicket rate | Wickets / legal balls |
| Wickets per match | Wickets / distinct bowling match IDs |
| Dot-ball percentage | 100 × legal deliveries with zero total runs / legal balls |
| Boundary conceded percentage | 100 × legal deliveries with 4 or 6 batsman runs / legal balls |
| Bowling strike rate | Legal balls / wickets (descriptive only) |
| Bowling average | Runs conceded / wickets (descriptive only) |

Undefined raw ratios are NaN. Boundary counts are proxies because actual boundary flags are unavailable. Match counts are observed match IDs rather than official appearances; batting innings are approximated by distinct match IDs. Wickets can occur on wides, so wicket rate per legal ball is not strictly a binomial probability.

## 5. Pooled benchmarks and shrinkage

Benchmarks are calculated from the eligible population for each discipline and period using pooled numerators and denominators, rather than averaging individual player rates. This gives each unit of exposure equal weight.

For numerator N, exposure D, scaling multiplier m, benchmark b and shrinkage strength k:

`adjusted_rate = (m × N + k × b) / (D + k)`

This is an exposure-weighted blend of the observed rate and population benchmark. Smaller samples receive stronger shrinkage. Batting average is adjusted indirectly as adjusted runs per ball divided by adjusted dismissals per ball. Adjusted bowling strike rate is the reciprocal of adjusted wicket rate.

| Exposure | Selected k |
|---|---:|
| Balls faced or bowled | 100 |
| Batting innings | 3 |
| Bowling matches | 3 |

Cumulative runs and wickets are not shrunk. These settings are practical choices informed by sensitivity analysis, not fitted optimal priors.

### Pooled benchmark results

| Metric | All-Time | Recent |
|---|---:|---:|
| Batting average | 28.373529 | 30.570992 |
| Batting strike rate | 134.236802 | 150.793001 |
| Runs per innings | 23.131963 | 24.956134 |
| Batting boundary % | 17.667712 | 20.988665 |
| Batting dot % | 36.852056 | 33.924493 |
| Economy | 8.186773 | 9.204156 |
| Wicket rate | 0.0474703 | 0.0509355 |
| Wickets per match | 0.932389 | 0.989546 |
| Bowling dot % | 35.904353 | 33.299528 |
| Boundary conceded % | 17.138044 | 20.378343 |

## 6. Normalization

Higher-is-better metrics use min-max normalization: `(x - min) / (max - min)`. Lower-is-better metrics use one minus this quantity. Cumulative runs and wickets first undergo `log1p(x)` to compress the influence of very large career totals. Constant nonmissing metrics receive 0.5. Missing values are preserved.

Adjusted efficiency rates are normalized within their own eligible period and discipline. Genuine extreme performances are retained rather than percentile-clipped. Log compression reduces but does not eliminate career-length effects. Min-max normalization remains sensitive to extremes and changes in the reference population.

## 7. Weighted disciplinary scoring — Model C

Each disciplinary score is 100 times the weighted sum of normalized metrics.

| Batting metric | Model A | Final Model C |
|---|---:|---:|
| Total runs (log-normalized) | 30% | 35% |
| Adjusted average | 20% | 25% |
| Adjusted strike rate | 25% | 25% |
| Adjusted runs per innings | 10% | 5% |
| Adjusted boundary percentage | 10% | 5% |
| Adjusted dot-ball percentage (inverted) | 5% | 5% |

| Bowling metric | Model A | Final Model C |
|---|---:|---:|
| Total wickets (log-normalized) | 30% | 35% |
| Adjusted economy (inverted) | 25% | 25% |
| Adjusted bowling strike rate (inverted) / wicket rate | 20% | 25% |
| Adjusted wickets per match | 10% | 5% |
| Adjusted dot-ball percentage | 10% | 7.5% |
| Adjusted boundary conceded percentage (inverted) | 5% | 2.5% |

Model B replaced inverted bowling strike rate with wicket rate while retaining original weights. Model C additionally revised the weights to emphasize sustained output and primary efficiency and reduce overlapping secondary metrics. Balls per boundary and bowling average are excluded from scoring because of redundancy (bowling average = economy × bowling strike rate / 6). Weights are heuristic, not learned or optimized against match outcomes.

## 8. Standardization

Within each eligible discipline and period, calculate `Z = (S - mean(S)) / population_std(S)` using ddof=0. Constant nonmissing scores receive zero. Batting and bowling scores are joined by player using an outer join; unavailable scores remain missing. Standardization aligns reference means and scales but does not prove equivalent cricketing value.

## 9. Decision 1 — Workload-based role classification

**Selected approach:** Option A, independent period-specific workload classification.

Observed matches are the union of distinct player-match pairs from batsman, non-striker and bowler columns. Fielding-only appearances may be absent.

Meaningful batting requires at least 5 balls faced per observed match and batting appearances in at least 50% of observed matches. Meaningful bowling requires at least 5 legal balls bowled per observed match and bowling appearances in at least 50% of observed matches.

| Meaningful batting | Meaningful bowling | Role |
|---|---|---|
| Yes | No | Batter |
| No | Yes | Bowler |
| Yes | Yes | All-Rounder |
| No | No | Unclassified |

Fewer than 10 observed matches triggers a provisional role flag, not automatic exclusion. This separates actual workload from scoring eligibility and avoids classifying occasional part-time contributions as a primary role. Thresholds are heuristic; roles are inferred, not official designations.

## 10. Decision 2 — All-rounder subtype classification

**Selected approach:** Option B, relative workload against specialist medians.

`W_bat = balls faced per observed match / median specialist batter workload`

`W_bowl = legal balls bowled per observed match / median specialist bowler workload`

For players initially classified as all-rounders, W_bat >= W_bowl produces Batting All-Rounder; otherwise Bowling All-Rounder. Specialist medians are calculated separately for each period and include provisional specialists. No balanced subtype is introduced. If a specialist median is missing or nonpositive, retain the generic All-Rounder role. This measures relative workload, not skill.

## 11. Decision 3 — Variance-adjusted combined impact

**Selected approach:** C60, variance-adjusted 60:40 weighting.

Let Z_b and Z_w be standardized batting and bowling scores, and rho the Pearson correlation among dual-eligible all-rounders in the same period.

- Batter: `Z_I = Z_b`.
- Bowler: `Z_I = Z_w`.
- Batting All-Rounder: `Z_I = (0.6 Z_b + 0.4 Z_w) / sqrt(0.52 + 0.48 rho)`.
- Bowling All-Rounder: `Z_I = (0.4 Z_b + 0.6 Z_w) / sqrt(0.52 + 0.48 rho)`.

The denominator follows from the variance of a weighted sum assuming unit marginal variances: `Var(aX+bY) = a²+b²+2ab rho`. The adjustment reduces theoretical variance compression from averaging two standardized scores. The all-rounder subset does not actually have unit marginal variances, so this is a reference-scale adjustment, not a guarantee of unit variance or equivalent match impact. Negative scores are amplified as well. A positive-only secondary bonus was rejected. Undefined correlation falls back to zero. The 60:40 weights are heuristic.

| Period | Dual-eligible all-rounders | Pearson rho | Denominator |
|---|---:|---:|---:|
| All-Time | 49 | 0.303665 | 0.815941 |
| Recent | 17 | 0.291968 | 0.812493 |

## 12. Decision 4 — Final score transformation

**Selected approach:** Option A, standard normal CDF.

`Impact Score = 100 × Φ(Z_I)`

The monotonic transformation gives a bounded normal-reference index on a 0–100 scale. A z-score of zero maps to 50. It preserves ordering and compresses tails. It is not an exact empirical percentile, probability of winning, or prediction. Round only for display.

## 13. Decision 5 — Missing scores and eligibility status

**Selected approach:** Option B, explicit Full, Partial and Insufficient Data states.

| Role / eligibility | Overall score | Status |
|---|---|---|
| Specialist with eligible primary discipline | Primary z-score | Full |
| Specialist without eligible primary discipline | Missing | Insufficient Data |
| Subtyped all-rounder with both scores | Variance-adjusted combination | Full |
| Subtyped all-rounder with one score | Available disciplinary z-score | Partial |
| All-rounder with neither score | Missing | Insufficient Data |
| Unclassified or generic All-Rounder | Missing | Insufficient Data |

Partial scores are available on profiles but excluded from overall leaderboards. Generic All-Rounder is a fallback role with no current observed cases. The provisional role flag is independent of score status. Absence from a period returns None; presence without adequate evidence retains a record with missing score.

## 14. Decision 6 — Disciplinary impact transformation and leaderboards

**Selected approach:** Option B, CDF-transformed disciplinary scores.

- Batting Impact Score = 100 × Φ(Z_b).
- Bowling Impact Score = 100 × Φ(Z_w).

The original weighted and standardized scores are retained. Disciplinary indices are precomputed alongside overall impact. Overall leaderboards include Full scores only, with optional role filtering. Disciplinary leaderboards include every player eligible in the selected discipline regardless of role or overall score status. Both support all-time and recent periods and optional result limits. Sequential ranks are assigned after filtering and sorting; exact ties receive separate sequential ranks. The CDF preserves rankings but does not produce empirical percentiles.

| Leaderboard | All-Time | Recent |
|---|---:|---:|
| Overall | 438 | 216 |
| Batting | 198 | 110 |
| Bowling | 346 | 139 |

## 15. Exploratory analysis and sensitivity experiments

The following results summarize previously reported development outputs. They are not newly recomputed for this document. Some earlier experimental text files were manually reconstructed and must be regenerated from code before being treated as verified evidence.

### Population and overlap

| Population | All-Time | Recent |
|---|---:|---:|
| Batting aggregates | 705 | 272 |
| Bowling aggregates | 551 | 210 |
| Eligible batting | 198 | 110 |
| Eligible bowling | 346 | 139 |
| Eligible in both | 82 | 29 |
| Eligible batting only | 116 | 81 |
| Eligible bowling only | 264 | 110 |
| Union of eligible disciplines | 462 | 220 |

### Metric redundancy and model comparison

| Correlation | All-Time | Recent |
|---|---:|---:|
| Average / runs per innings | 0.903 | 0.872 |
| Strike rate / boundary percentage | 0.884 | 0.906 |
| Economy / boundary conceded percentage | 0.871 | 0.903 |
| Wicket rate / wickets per match | 0.868 | 0.856 |
| Economy / wicket rate | -0.040 | 0.068 |
| Batting boundary / dot percentage | 0.067 | -0.003 |

Inverted strike-rate normalization compressed bowling scores toward the upper end: reported means 0.735891 and 0.701032 (all-time/recent), compared with wicket-rate normalization means 0.415774 and 0.360060. Model C retained 13/15 all-time batting, 12/15 all-time bowling and 15/15 in both recent top-15 lists in the reported comparison; rank correlations exceeded 0.99. Maximum all-time bowling rank movement was 70. These comparisons informed weighting decisions but do not establish external validity.

### Shrinkage sensitivity

Ball-exposure k values 20, 50, 100, 150 and 200 were tested with innings/match k fixed at 3, unchanged eligibility, benchmarks and Model C weights, and normalization recalculated for each setting.

| Population | Mean absolute score change, k100 vs k20 | Spearman | Mean absolute rank change | Maximum rank change |
|---|---:|---:|---:|---:|
| All-time batting | 0.497 | 0.999 | 1.434 | 8 |
| All-time bowling | 0.669 | 0.999 | 3.393 | 18 |
| Recent batting | 1.736 | 0.996 | 1.909 | 11 |
| Recent bowling | 2.743 | 0.998 | 1.971 | 7 |

Reported rank correlations remained above 0.99 even at k200. Recent populations were more sensitive in score magnitude. k100 was selected as a practical compromise.

### Final disciplinary distributions

| Population | Mean | Sample SD | Min | Max | Skewness | Excess kurtosis |
|---|---:|---:|---:|---:|---:|---:|
| All-time batting | 44.193480 | 15.987748 | 3.986842 | 77.311745 | -0.184842 | -0.520879 |
| All-time bowling | 48.600917 | 13.471869 | 17.447129 | 82.959359 | 0.019838 | -0.634542 |
| Recent batting | 49.354837 | 15.947348 | 1.768509 | 84.031751 | -0.256814 | 0.369913 |
| Recent bowling | 45.821480 | 15.528862 | 6.914363 | 84.279479 | -0.103244 | -0.621031 |

Histograms and normal Q-Q plots showed approximately normal central regions with tail deviations. Production z-scores use population SD, not the sample SD reported above. The CDF is a reference transformation rather than a claim of exact normality.

### Final role populations

| Role | All-Time | Recent |
|---|---:|---:|
| Batter | 291 | 124 |
| Bowler | 347 | 146 |
| Batting All-Rounder | 57 | 15 |
| Bowling All-Rounder | 52 | 15 |
| Unclassified | 21 | 15 |

Before subtype classification, all-rounder eligibility overlap was: all-time 37 neither, 23 bowling-only, 0 batting-only, 49 both; recent 9 neither, 4 bowling-only, 0 batting-only, 17 both.

Dual-eligible all-rounders had batting/bowling population SDs of 0.782687/0.800025 all-time and 0.655596/0.838158 recent. Their mean z-scores were -0.157077/0.184692 and -0.306173/0.135013 respectively. Spearman correlations were 0.294184 and 0.272059. These results illustrate why theoretical variance adjustment is not exact within this subset.

## 16. Final implementation and validation

The user-reported final execution on 1 January 2027 passed mathematical and leaderboard validation.

| Result | All-Time | Recent |
|---|---:|---:|
| Total observed players | 768 | 315 |
| Full scores | 438 | 216 |
| Partial scores | 23 | 4 |
| Insufficient data | 307 | 95 |
| Minimum valid overall score | 1.0283069462757863 | 0.5959512294821476 |
| Maximum valid overall score | 99.46765273182392 | 99.35316406116526 |

Checks cover unique indices, status counts, score availability, score bounds, specialist and all-rounder formulas, partial eligibility and formula, overall CDF transformation, leaderboard inclusion/counts and descending order. They establish correctness of tested implementation rules, not predictive or causal validity. Exhaustive interface tests, including tie handling, role filters and disciplinary CDF equivalence, are not claimed.

### Player profile integration checks

| Player | All-time role | Recent role | All-time score | Recent score |
|---|---|---|---:|---:|
| R Tewatia | Batting All-Rounder | Batter | 48.3479877409836 | 30.245285285956424 |
| SL Malinga | Bowler | None | Not printed in profile test | None |

The Tewatia test verifies independent roles; the Malinga test verifies missing-period handling. Differences between period scores are not direct absolute performance changes.

### Backend interfaces

- `core/impact_score.py`: aggregation, benchmarks, shrinkage, normalization, scoring, standardization, combined impact and CDF; `get_player_impact`, `get_player_category`, `get_impact_leaderboard`, `get_disciplinary_leaderboard`.
- `processing/categorization.py`: observed match counts, workloads, role and subtype classification.
- `core/player_page.py`: existing statistics plus `category`, `recent_category` and `impact` fields; retains old dictionary keys for compatibility.
- `validation/impact_validation.py`: mathematical and leaderboard assertions.

## 17. Limitations, reproducibility and next steps

This is a descriptive historical index. It does not adjust for opposition strength, venue, era, innings phase, match pressure, fielding, team context or direct win contribution. Cumulative output rewards longevity; shrinkage and eligibility do not remove all sample-size bias. Correlated metrics may still double-count some aspects of performance. Roles and weights are heuristic. Separate reference populations mean period scores cannot be interpreted as absolute longitudinal changes. Dataset quality and coverage constrain conclusions.

Known deferred engineering issues: the legacy player statistics engine may miss non-striker run-outs, use total runs as average when never dismissed, include retired-out dismissals in bowling wickets, include byes and leg byes in economy and represent undefined ratios as zero. Align its definitions with the impact engine before public release. Duplicate data loading should also be consolidated.

### Reproduction

Use the IPL 2008–2025 deliveries and matches CSV files under `data/raw/` with the project Python dependencies (pandas, numpy, scipy, matplotlib, streamlit). Run from the repository root:

```powershell
python -m core.impact_score
python -m core.player_page
python -m validation.impact_validation
python -m validation.impact_validation | Tee-Object -FilePath outputs/experiments/final_impact_validation.txt
```

The last command saves a fresh validation transcript. Distribution diagnostics are maintained in `validation/distribution_analysis.py`, role experiments in `validation/role_analysis.py`, figures in `outputs/figures/` and experimental transcripts in `outputs/experiments/`. Historical experiment outputs and any removed print statements should be regenerated or recovered from Git history; do not present manually reconstructed rows as verified output. Record exact dataset version/checksums and dependency versions for stronger reproducibility.

### Implementation status

Backend scoring, six methodology decisions, player lookup, player statistics integration and tested leaderboard interfaces are complete. Streamlit integration, final documentation/evidence cleanup, legacy metric alignment and public release remain pending. Reliability, situational analysis, opposition analysis and team combinations are separate future modules, not components of V1. Commit/push status is not established by this document.
