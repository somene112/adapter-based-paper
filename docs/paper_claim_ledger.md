# Paper Claim Ledger

Search terms audited in `paper_hard_eval_update_work/source/main.tex`:

`novel`, `novelty`, `outperform`, `outperforms`, `superior`, `significant`, `significantly`, `robust`, `robustness`, `generalize`, `generalization`, `state-of-the-art`, `real-world`, `efficient`, `efficiency`, `lightweight`, `comparable`, `deployment`, `practical`, `scalable`, `benchmark`, `representative`.

Correct negations such as "not representative", "not statistically significant", and "not evidence of robust real legal reasoning" are treated as qualifying statements rather than unsupported positive claims.

## Summary Counts

| Status | Count |
| --- | ---: |
| Supported | 20 |
| Qualified | 18 |
| Removed | 9 |
| Unresolved | 0 |

## Ledger

| # | Shortened claim or action | Section | Evidence artifact | Metric / evidence | Scope | Mode | Status | Final wording or action |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AFP is a deployment-oriented sentence-pair approach | Abstract | `BASELINE_COMPARISON.md`, `baseline_efficiency.json` | Cached classifier artifacts | Repeated pair comparison after embeddings | Cached only | Qualified | "cached-embedding, deployment-oriented sentence-pair approach" |
| 2 | AFP-no-FiLM has no FiLM | Abstract, Intro, Method | `BASELINE_INVENTORY.md`, `BASELINE_QA_REPORT.md` | State-dict audit | AFP-no-FiLM checkpoint | Cached E5 | Supported | Primary model applies projection + Early Adapter without FiLM |
| 3 | E5-MLP is a simple bi-encoder | Abstract, Related Work, Experiments | `BASELINE_INVENTORY.md` | Four-way pair features, no adapter/FiLM/projection | E5-MLP baseline | Cached E5 | Supported | "simple E5-MLP bi-encoder using four-way pair features" |
| 4 | PhoBERT is a cross-encoder | Abstract, Related Work, Experiments | `BASELINE_INVENTORY.md` | Joint sequence-pair encoding | PhoBERT baseline | End-to-end pair encoder | Supported | "fine-tuned PhoBERT cross-encoder" |
| 5 | AFP-no-FiLM random F1 = 0.9927 | Abstract, Results, Conclusion | `baseline_comparison.json` | F1 0.992707 | Random split | Prediction metric | Supported | Rounded to 0.9927 |
| 6 | E5-MLP random F1 = 0.9860 | Abstract, Results, Conclusion | `baseline_comparison.json` | F1 0.985954 | Random split | Prediction metric | Supported | Rounded to 0.9860 |
| 7 | PhoBERT random F1 = 0.9923 | Abstract, Results, Conclusion | `baseline_comparison.json` | F1 0.992269 | Random split | Prediction metric | Supported | Rounded to 0.9923 |
| 8 | AFP superiority over PhoBERT | Original Abstract/Intro | `significance_results.json` | McNemar p = 1.0; bootstrap CI includes 0 | Random split | Prediction metric | Removed | Replaced with no statistically significant AFP advantage |
| 9 | Statistically significant AFP-vs-PhoBERT difference | Abstract, Results, Conclusion | `significance_results.json` | No significant difference | Random split | Prediction metric | Qualified | "do not establish a statistically significant AFP-no-FiLM advantage" |
| 10 | AFP has robust real legal reasoning | Original Abstract/Discussion | P9 and P10 real-clause reports | AFP-no-FiLM FPR = 0.500 | 24 label-0 real clauses | Prediction metric | Removed | Replaced with "not evidence of robust real legal reasoning" |
| 11 | Real-clause set is representative | Real-Clause section | `PRIORITY9_FINAL_CLOSEOUT_REPORT.md` | 24/50, label-0 only, single reviewer | Real-clause sanity | Diagnostic | Qualified | "not a balanced or representative legal benchmark" |
| 12 | Real-clause F1 is meaningful | Original potential metric | P9 and P10 reports | All labels are 0 | 24 label-0 real clauses | Prediction metric | Removed | Positive recall/F1 omitted or marked not meaningful |
| 13 | AFP Full and AFP-no-FiLM are separate | Intro, Method, Real-Clause section | P9/P10 closeouts | AFP Full FP 10/24; AFP-no-FiLM FP 12/24 | Real-clause context and baseline comparison | Cached E5 | Supported | Text explicitly separates checkpoints and results |
| 14 | Cached AFP latency vs PhoBERT end-to-end speedup | Original Abstract/Conclusion risk | `baseline_efficiency.json` | E5/AFP cached only; PhoBERT end-to-end only | Efficiency | Mixed modes | Removed | No like-for-like speedup ratio reported |
| 15 | E5-MLP cached classifier latency | Efficiency section | `baseline_efficiency.json` | 0.007321 ms/pair | Cached classifier | Cached only | Supported | Table reports 0.0073 ms/pair |
| 16 | AFP-no-FiLM cached classifier latency | Efficiency section | `baseline_efficiency.json` | 0.063744 ms/pair | Cached classifier | Cached only | Supported | Table reports 0.0637 ms/pair |
| 17 | PhoBERT end-to-end latency | Efficiency section | `baseline_efficiency.json` | 8.031563 ms/pair | Raw text pair | End-to-end only | Supported | Table reports 8.0316 ms/pair |
| 18 | End-to-end E5/AFP timings unavailable | Efficiency, Discussion, Limitations | `BASELINE_BENCHMARK_PROTOCOL.md` | E2E E5/AFP not preserved | Efficiency | End-to-end | Supported | Marked N/A and not inferred |
| 19 | E5-MLP is cheapest cached classifier | Efficiency, Discussion | `baseline_efficiency.json` | 0.0073 vs 0.0637 ms/pair | Cached classifier | Cached only | Supported | "E5-MLP Fusion is the cheapest baseline" |
| 20 | AFP-no-FiLM improves over E5-MLP random F1 | Results, Discussion, Conclusion | `baseline_comparison.json` | 0.992707 vs 0.985954 | Random split | Prediction metric | Supported | "improves random-split F1" |
| 21 | AFP-no-FiLM reduces hard FPs vs E5-MLP | Results, Discussion | `baseline_comparison.json` | FP 136 vs 145 | Mixed hard eval | Prediction metric | Supported | Qualified by lower hard F1 due to 6 FN |
| 22 | AFP-no-FiLM has better hard F1 than E5-MLP | Original interpretation risk | `baseline_comparison.json` | 0.669767 vs 0.674157 | Mixed hard eval | Prediction metric | Removed | Final text says E5-MLP hard F1 is slightly higher |
| 23 | All hard models are weak | Abstract, Results, Discussion, Limitations | `baseline_comparison.json` | F1 near 0.66--0.67, many FPs | Mixed hard eval | Prediction metric | Supported | "all three modern baselines remain weak" |
| 24 | AFP-no-FiLM real-clause FPR = 0.500 | Abstract, Real-Clause, Discussion, Limitations | `baseline_comparison.json` | 12 FP / 24 | Label-0 real clauses | Prediction metric | Supported | Reported as serious weakness |
| 25 | AFP Full real-clause FPR = 0.417 | Real-Clause section | `PRIORITY9_FINAL_CLOSEOUT_REPORT.md` | 10 FP / 24 | Label-0 real clauses | Prediction metric | Supported | Contextual AFP Full result only |
| 26 | 24/50 real-clause scope | Real-Clause section, Limitations | P9 closeout | 24 verified out of target 50 | Real-clause sanity | Dataset scope | Supported | Scope remains explicit |
| 27 | Single-reviewer real-clause verification | Real-Clause section, Limitations | P9 closeout | Reviewer NDHP only | Real-clause sanity | Dataset scope | Supported | Included explicitly |
| 28 | Synthetic random split overestimates reliability | Abstract, Results, Discussion, Conclusion | Manual validation, hard eval, real-clause reports | F1 drop and high FPs | Cross-evaluation | Prediction + dataset QA | Supported | Central conclusion |
| 29 | Dataset is a gold-standard clean benchmark | Original/manual framing risk | Manual validation summary | 24.7% quality issues | Synthetic dataset | Dataset QA | Removed | Final text says not gold-standard clean benchmark |
| 30 | Mixed hard set is primary benchmark | Hard Evaluation, Limitations | Hard-eval report/P10 closeout | Diagnostic stress set | Mixed hard eval | Prediction metric | Qualified | "diagnostic stress test, not primary benchmark" |
| 31 | Topic holdout establishes real-law generalization | Holdout section | Holdout metrics and leakage reports | Synthetic holdout only | Synthetic holdout | Prediction metric | Qualified | "not evidence of broad real-law generalization" |
| 32 | Type holdout performs well | Holdout section | `afp_no_film_type_holdout_balanced_metrics.json` | F1 = 0.9788 | Synthetic type holdout | Prediction metric | Qualified | Limited to held-out synthetic contradiction type |
| 33 | Lightweight downstream adaptation | RQ2, Contributions, Related Work | Model inventory | Frozen E5, downstream classifier | Cached E5 models | Cached only | Qualified | "lightweight downstream adaptation" not whole system |
| 34 | Projection/adapter/FiLM/matching are novel | Intro, Method, Conclusion | Related-work citations | Standard components | Model framing | N/A | Removed | Explicitly says no individual novelty claim |
| 35 | Mathematical novelty | Original framing risk | Related-work citations | Standard components | Model framing | N/A | Removed | Conclusion denies mathematical-new-component claim |
| 36 | State-of-the-art claim | Full paper search | No artifact supports SOTA | No broad benchmark | N/A | N/A | Removed | No state-of-the-art wording remains |
| 37 | Production-ready claim | Limitations | P9/P10 limitations | Hard and real-clause weaknesses | Deployment scope | N/A | Removed | Final text says no production readiness |
| 38 | Real-world legal generalization | Limitations | P9/P10 limitations | 24 label-0 real clauses; hard weaknesses | Real-law scope | N/A | Qualified | "does not establish broad real-world legal generalization" |
| 39 | PhoBERT stronger interaction, higher repeated cost | Related Work, Discussion | Architecture inventory | Joint text-pair encoding | Baseline taxonomy | End-to-end | Supported | Cross-encoder trade-off described |
| 40 | Cached AFP useful for screening/retrieval | Discussion, Conclusion | Efficiency artifacts and model design | Cached repeated comparison | Screening after embeddings | Cached only | Qualified | "may be useful... not substitute for expert verification" |
| 41 | Direct LLM inference stable enough for production | Original framing risk | Existing LLM output-validity results | 32.7% invalid output | LLM baseline | End-to-end prompt | Removed | Final text limits LLM role and notes format concerns |
| 42 | Manual validation supports dataset utility | Dataset, Discussion | `MANUAL_VALIDATION_SUMMARY.md` | 75.3% acceptable | Synthetic data QA | Dataset scope | Qualified | Useful starting point, not expert corpus |
| 43 | Hard errors are legal-reasoning confounds | Results, Discussion | Hard eval and manual validation reports | valid exceptions, temporal, scope, complementary | Hard/manual | Error analysis | Supported | Listed as unresolved failure modes |
| 44 | Model confidence/calibration limitations | Discussion, Limitations | Real-clause error analysis, hard threshold sweep | high confidence wrong predictions; threshold 0.99999 | Hard/real diagnostics | Prediction metric | Supported | Included as limitation |
| 45 | Claim ledger unresolved items | This document | Full-paper keyword scan | none remaining | Full manuscript | N/A | Supported | Unresolved count = 0 |
