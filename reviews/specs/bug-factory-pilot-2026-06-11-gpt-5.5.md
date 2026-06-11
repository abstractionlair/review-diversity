---
artifact: specs/proposed/bug-factory-pilot.md (v1.0)
review_type: methodology (referee framing per .workflow/config.json)
reviewer_model: gpt-5.5 (codex-cli 0.139.0, xhigh, read-only, ephemeral)
date: 2026-06-11
prompt: reviews/specs/bug-factory-pilot-2026-06-11-gpt-5.5-prompt.md
verdict: NEEDS-REVISION (10 findings: 2 blocking, 6 important, 2 minor)
---

1. **BLOCKING: Missing “review detectability” metric**
   
   **What:** The seven metrics tell you whether the factory produces passing/failing trajectories, but not whether the resulting bugs are useful for the actual experiment.

   **Why:** The go/no-go is for a corpus supporting H1/H2. A usable factory bug must be detectable by reviewers at a nontrivial but non-saturated rate. NL-visibility and “interest” are proxies, but they do not measure whether target review models can actually find the bug, whether strong models saturate, or whether weak point-only behavior differs.

   **Concrete change:** Add a tiny review smoke test on harvested bugs before go/no-go: e.g. 2-3 reviewer models, both prompt variants where relevant, scored against the harvested span. Report baseline recall, ceiling risk, malformed-output rate, and false/novel pointer load. This can be explicitly exploratory, but it is load-bearing for the factory-arm decision.

2. **BLOCKING: Human NL-visibility screen is too hindsight-contaminated**

   **What:** `screen.py` shows the screener failing test names and fix diff before asking whether the bug is detectable from task statement + code alone.

   **Why:** That makes the key bridge in the oracle-vs-contract split vulnerable. Once the screener has seen the fix or failing test name, “detectable from NL” is no longer a clean judgment. This will be easy to attack in the blog post.

   **Concrete change:** Make screening two-stage and append-only: first show only `task.md` + buggy `solution.py` and require the screener to mark suspected bug span and expected behavior; only then reveal failing tests/fix and record whether the original judgment matched. Keep the current full-context note as a second-stage adjudication field.

3. **IMPORTANT: Last-failing-only harvest biases toward shallow, near-miss bugs**

   **What:** Harvesting only the final failing state selects the bug closest to a passing implementation.

   **Why:** This likely overrepresents off-by-one fixes, missing edge cases, small guard changes, typo-level API mismatches, and “one hidden case left” bugs. It underrepresents architectural mistakes, wrong algorithms, multi-location defects, and bugs reviewers might catch before tests isolate them. The current pilot records `fix_diff_lines` and `interest`, but not enough to quantify this bias.

   **Concrete change:** Add bias metrics: failing-test count at harvested state, patch size, touched span count, bug-type tag, whether the fix is local vs structural, number of prior failing iterations, and whether earlier commits contained qualitatively different bugs. For the pilot, sample-review one earlier failing state per successful trajectory to estimate how much last-failing harvest narrows the distribution.

4. **IMPORTANT: Coherence gates still admit underspecified or test-defined tasks**

   **What:** Stub-fails/reference-passes-twice catches vacuous, broken, and flaky suites, but not suites whose behavior is arbitrary relative to the natural-language task.

   **Why:** The eventual reviewer sees task statement + code, not tests. If the tests define behavior absent from `task.md`, then “bug” becomes hidden-test compliance, not code review. The human screen mitigates this only after generation and with potential hindsight bias.

   **Concrete change:** Add a generation/gating requirement that every tested behavioral edge case must be stated in `task.md`. In the pilot summary, record a “contract completeness” screen separate from bug visibility: whether the failing test expectation is explicitly entailed, reasonably implied, or absent from the NL statement.

5. **IMPORTANT: Answer-key span quality is underspecified**

   **What:** The factory key is “final diff span,” but the plan already recognizes that fix hunks are not always bug locations.

   **Why:** Even in synthetic tasks, a valid reviewer may point to the decision point, invariant violation, caller, or missing helper rather than the exact final patch lines. If scoring uses only fix diff overlap, factory-arm recall can be artificially low or prompt-dependent.

   **Concrete change:** During screening, require a curated acceptable bug-location span set, not just the fix diff. Store `primary_bug_span`, `acceptable_spans`, and `fix_span`. Use the final diff as evidence, not the sole key.

6. **IMPORTANT: No metric for duplicate/task-template collapse**

   **What:** The pilot can pass yield/cost while producing many near-duplicate bugs.

   **Why:** A factory arm of N≈150-300 is only useful if it has enough diversity in task domains, data structures, bug types, and failure modes. Generated tasks often collapse into common patterns: parsing, sliding windows, dates, sorting, cache invalidation, etc.

   **Concrete change:** Add uniqueness/diversity metrics: task-domain tag, bug-type tag, code-size bucket, fix-size bucket, and near-duplicate notes. For go/no-go, report whether usable bugs are materially distinct, not only how many were produced.

7. **IMPORTANT: Multi-bug intermediate states are not measured**

   **What:** The spec defers bisecting multi-bug states, but the pilot does not measure how often harvested last-failing states still contain multiple independent bugs.

   **Why:** The final failing state can still have several latent defects masked by the first repaired failing test. Review scoring assumes one known bug; untracked additional defects create ambiguous “false positives” and weaken precision analysis.

   **Concrete change:** For each harvested bug, run a quick human or scripted check: does the fix plausibly address exactly one behavioral defect? Record `single_bug_likely: yes/no/unclear`. Optionally require the final diff to correspond to one failing-test cluster for pilot inclusion.

8. **IMPORTANT: Factory population may be contaminated by generator/implementer artifacts**

   **What:** Bugs are “zero contamination” in the public-data sense, but not necessarily independent of model priors or prompt artifacts.

   **Why:** If the same model family generates tasks, writes reference solutions, implements buggy solutions, and later reviews them, the corpus may reward or punish family-specific idioms. Also, generated tasks may contain telltale structures that make bugs unlike real review targets.

   **Concrete change:** Record generator/implementer/reviewer family overlaps and predefine a sensitivity analysis excluding same-family reviewer cases. In the pilot, report bug yield and reviewability by generator and implementer family, not just aggregate totals.

9. **MINOR: “No acceptance thresholds” weakens the go/no-go**

   **What:** The spec says the recommendation happens against the numbers, with no precommitted thresholds.

   **Why:** That invites post-hoc rationalization. For a pilot, exact hard gates are unnecessary, but the blog post will be stronger if the decision rule is legible before seeing results.

   **Concrete change:** Predefine soft decision bands. Example: proceed if usable-bug cost is tolerable, NL-visible rate is high enough, duplicate/trivial rate is low, and review-smoke recall is neither floor nor ceiling. Label them as decision guidance, not statistical thresholds.

10. **MINOR: Sandboxing is attackable even for a pilot**

   **What:** Generated tests and code run with only subprocess timeout isolation.

   **Why:** The artifact is intended to be public and reproducible. Even if the code is model-generated from scratch, publishing a method that runs generated code without no-network/filesystem containment is an avoidable criticism.

   **Concrete change:** For the pilot, at least document and enforce a restricted temp working directory, no inherited secrets in env, and no network if practical. For production, make container/no-network isolation a prerequisite, not merely a revisit.

**Verdict: NEEDS-REVISION**

The biggest risk is that the pilot currently measures whether the factory can produce cheap failing-then-passing trajectories, but not whether those trajectories become a valid review corpus. The oracle-vs-contract bridge is especially fragile: if hidden tests define the bug, or if human visibility screening is contaminated by seeing the fix, the factory arm becomes easy to dismiss as synthetic test-chasing rather than code review. Add clean blinded screening, curated answer-key spans, diversity/bias metrics, and a small reviewer smoke test before using pilot results for go/no-go.