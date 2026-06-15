# Round-2 Remediation Matrix

| Issue | Evidence | Resolution | Status |
| --- | --- | --- | --- |
| Round-2 reviews not archived | `incoming_reviews/chatgpt_review_round2.md`, `incoming_reviews/claude_review_round2.md` | Copied to `docs/final_multi_ai_reviews/` | PASS |
| Title over-broad "Lightweight" | Round-2 reviews | Title changed to reliability-oriented cached embedding fusion | PASS |
| Real-clause evidence overclaim risk | 24 rows, all label 0, one reviewer | Reframed as preliminary negative-case false-positive diagnostic | PASS |
| Generator taxonomy mixed with hard/error categories | Generator source and hard-set CSV | Main text/Figure 1 distinguish generator types, label semantics, hard categories, and evaluation sources | PASS |
| AFP adapter ambiguity | `afp_model.py`, `afp_model_ablation.py` | Main text/Figure 2 state independent length-one adapter paths and fusion-only interaction | PASS |
| E5-MLP under-specified | `mlp_fusion_baseline.py`, manifest | Main text states 3072->1024->512->2 and 3,672,578 params | PASS |
| AFP Full ranking risk | Main diagnostic table | Removed from main ranking table; retained only as contextual prose/supplement | PASS |
| Availability overpromise | Artifact audit | Narrowed to code/manifests/non-restricted artifacts; checkpoint/legal-clause distribution constrained | PASS |
| Remaining experiment requests | Reviews | Recorded as future work, not fabricated | PASS |

