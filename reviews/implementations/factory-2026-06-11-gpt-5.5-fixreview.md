---
artifact: factory/ harness @ 13dd3e8 (fixes for 15 findings)
review_type: fix verification (per-finding resolution check)
reviewer_model: gpt-5.5 (codex-cli 0.139.0, xhigh, read-only, ephemeral)
date: 2026-06-11
prompt: reviews/implementations/factory-2026-06-11-gpt-5.5-fixreview-prompt.md
verdict: FIX-THEN-APPROVE (13/15 resolved; 3 residuals dispatched)
---

**Per-Finding Verification**

| # | Status | Note |
|---|---|---|
| 1 | RESOLVED | Private PID/proc namespace plus fail-closed behavior addresses the `/proc/*/environ` API-key leak. |
| 2 | PARTIAL | Stub/collection-error handling is much better, but gate 1 should still require `returncode != 0` and reject `tampered`/`error` reports. |
| 3 | PARTIAL | Passing now requires `returncode == 0` and fix states are reverified, but harvest can still emit collection-error/timeout/error buggy states with zero real failed nodes. |
| 4 | RESOLVED | Stage 1 display is blinded; probe/run identity is only revealed after stage-1 persistence. |
| 5 | RESOLVED | Screen records now carry `probe`, `task_id`, `run_id`, `buggy_sha`, and `fix_sha`; smoke review uses exact `run_id` + `buggy_sha`. |
| 6 | RESOLVED | `bug_id` is now run-dir based, with probe suffix, plus collision checks. |
| 7 | RESOLVED | Isolation now fails closed by default; timeout kills the process group. |
| 8 | RESOLVED | Structured JUnit parsing replaces brittle stdout parsing. |
| 9 | PARTIAL | Sandbox detects test tampering and implement/harvest treat it as failure, but generate gate ignores `SuiteResult.tampered`. |
| 10 | RESOLVED | Primary and probe diffs are byte-round-tripped against fixed content. |
| 11 | RESOLVED | Stage-1 partials no longer count as complete; resume continues into stage 2. |
| 12 | RESOLVED | Invalid acceptable spans re-prompt; smoke review only uses curated `acceptable_spans`. |
| 13 | RESOLVED | Parsers now enforce strict malformed handling and malformed outputs receive no hit credit. |
| 14 | RESOLVED | Span overlap now requires normalized file equality. |
| 15 | RESOLVED | Both smoke prompt variants render numbered code and report exact plus ±3 metrics. |

**New / Remaining Data-Integrity Issues**

- **IMPORTANT:** Gate 1 now trusts parsed JUnit failures without also checking `result1.returncode != 0`. Since the JUnit file is in the untrusted workdir, gate decisions should cross-check pytest exit status and reject `SuiteResult.error`/`tampered`.
- **IMPORTANT:** Harvest treats any nonzero return code as a harvestable buggy state. Require at least one real failed test node and no timeout, collection error, or test tamper for emitted buggy records.

**Judgment Calls**

(a) Correct call. Gate 1 should reject collection/import errors. The gate is meant to prove behavioral non-vacuity against an importable stub, not accept broken collection as evidence.

(b) Adequate for the XXE/entity-expansion slice of this threat model: pytest JUnit should never contain DOCTYPE/ENTITY, and fail-closed rejection before stdlib parsing is reasonable without third-party deps. I would still add a size cap and reject non-UTF-8/NUL-containing XML as hardening, but XML alone is not the blocker.

**Verdict: FIX-THEN-APPROVE**

The fixes substantially address the prior review, but gate status/tamper checks and harvest buggy-state eligibility need tightening before approval.