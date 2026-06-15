# Final Claim Audit

Inputs:

- `docs/paper_claim_ledger.md`
- `paper_hard_eval_update_work/source/main.tex`
- `docs/result_source_of_truth.json`
- `results/baselines/baseline_comparison.json`
- `results/baselines/baseline_efficiency.json`
- `results/significance/significance_results.json`
- `results/real_clause_sanity/`

Search terms audited: `novel`, `novelty`, `outperform`, `outperforms`, `superior`, `significant`, `significantly`, `robust`, `robustness`, `generalize`, `generalization`, `state-of-the-art`, `real-world`, `production`, `ready`, `efficient`, `efficiency`, `lightweight`, `comparable`, `deployment`, `practical`, `scalable`, `benchmark`, `representative`, `expert`, `verified`, `balanced`.

Correct negations such as "not representative", "not statistically significant", "not production ready", and "not evidence of robust real legal reasoning" were treated as qualifications rather than unsupported positive claims.

## Claim-Ledger Counts

| Status | Count |
| --- | ---: |
| Supported | 20 |
| Qualified | 18 |
| Removed | 9 |
| Unresolved | 0 |

## Final Audit Findings

| Claim family | Final status | Source-of-truth support | Required qualification |
| --- | --- | --- | --- |
| AFP novelty | Qualified | `docs/novelty_and_contribution_revision.md`; `docs/paper_claim_ledger.md` | AFP is an integration/evaluation study, not a novel mathematical architecture. |
| AFP-no-FiLM vs E5-MLP | Supported with limits | `baseline_comparison.json`; `baseline_efficiency.json` | AFP improves random F1 and reduces some false positives, but costs more in cached mode and has slightly lower hard F1. |
| AFP-no-FiLM vs PhoBERT | Qualified | `significance_results.json`; `baseline_comparison.json` | No statistically significant AFP advantage; not a replacement claim. |
| Hard evaluation | Supported with limits | `baseline_comparison.json` | All models remain weak; hard set is diagnostic. |
| Real-clause evidence | Qualified | `results/real_clause_sanity/`; `baseline_comparison.json` | 24/50, label-0 only, single reviewer, false-positive sanity only. |
| AFP Full context | Supported | `baseline_comparison.json`; `PRIORITY9_FINAL_CLOSEOUT_REPORT.md` | AFP Full 10/24 is contextual and not substituted for AFP-no-FiLM 12/24. |
| Efficiency | Qualified | `baseline_efficiency.json` | Cached classifier mode and end-to-end text-pair mode are separated; no like-for-like speedup ratio. |
| Generalization/deployment | Qualified | Manual validation, hard evaluation, real-clause reports | Controlled research pipeline only; no production readiness or broad real-world legal generalization. |
| Expert/verified/balanced wording | Qualified | `results/real_clause_sanity/` | Verified refers to source-grounded label-0 pairs; no multi-expert annotation; no balanced real-clause benchmark. |

## Corrections Required

No paper corrections were required by this audit. The active paper already qualifies positive claims, separates negations from unsupported claims, and maintains unresolved claim count = 0.
