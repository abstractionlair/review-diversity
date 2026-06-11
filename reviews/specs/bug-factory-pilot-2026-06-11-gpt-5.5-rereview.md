---
artifact: specs/proposed/bug-factory-pilot.md (v1.1)
review_type: re-review (per-finding resolution check against v1.0 review)
reviewer_model: gpt-5.5 (codex-cli 0.139.0, xhigh, read-only, ephemeral)
date: 2026-06-11
prompt: reviews/specs/bug-factory-pilot-2026-06-11-gpt-5.5-rereview-prompt.md
verdict: APPROVE (spec advances to todo/)
---

| # | Finding | Status | Note |
|---:|---|---|---|
| 1 | Missing review detectability metric | **RESOLVED** | `smoke_review.py` now tests 2-3 reviewer models across both prompt variants and reports recall, malformed output, and pointer load. |
| 2 | NL-visibility screen hindsight contamination | **RESOLVED** | Screening is explicitly two-stage, blind first, append-only/resumable, with AC enforcing stage order. |
| 3 | Last-failing-only harvest bias | **RESOLVED** | Adds depth/bias metrics plus an earlier distinct failing-state probe screened alongside primaries. |
| 4 | Coherence gates admit test-defined tasks | **RESOLVED** | Generator prompt now requires tested edge cases in `task.md`, and screening records `contract_completeness`. |
| 5 | Answer-key span quality underspecified | **RESOLVED** | Stage 1 captures suspected spans; Stage 2 reconciles `acceptable_spans`; scoring uses curated spans, not only fix diff. |
| 6 | Duplicate/task-template collapse | **RESOLVED** | Adds domain/bug-type distributions and near-duplicate counts, with decision bands tied to materially distinct usable bugs. |
| 7 | Multi-bug intermediate states not measured | **RESOLVED** | Adds `single_bug_likely` screening and includes it in depth/bias reporting. |
| 8 | Generator/implementer artifact contamination | **ADEQUATELY-DISPOSITIONED** | Per-family reporting and same-family sensitivity exclusion are specified; broader real-world representativeness remains a disclosed limitation. |
| 9 | No acceptance thresholds | **RESOLVED** | Pre-stated soft decision bands make the go/no-go rule legible without overclaiming pilot-scale statistics. |
| 10 | Sandboxing attackable | **ADEQUATELY-DISPOSITIONED** | Pilot sandboxing is tightened and testable; container-grade isolation is correctly made a production prerequisite rather than over-scoped into the micro-pilot. |

New blocking-severity problems introduced by v1.1: **none found**.

Verdict: **APPROVE**. The pilot may be built and run; remaining caveats are appropriately scoped as pilot limitations or production prerequisites.