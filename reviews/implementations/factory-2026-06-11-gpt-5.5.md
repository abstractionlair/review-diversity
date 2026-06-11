---
artifact: factory/ harness @ HEAD (feature_002 implementation)
review_type: micro code review, data-integrity path + line-numbering design question
reviewer_model: gpt-5.5 (codex-cli 0.139.0, xhigh, read-only, ephemeral)
date: 2026-06-11
prompt: reviews/implementations/factory-2026-06-11-gpt-5.5-prompt.md
verdict: NEEDS-REWORK (15 findings: 5 blocking; line-numbering recommendation adopted) — fixes dispatched
---

1. **BLOCKING** — `factory/_sandbox.py::_run_in`, `subprocess.run(... env=env ...)`

   `OPENROUTER_API_KEY` is removed from the child env, but untrusted suite code can still read same-UID parent process environments via `/proc/*/environ`, including the harness process that must have the API key. In `implement.py`, the suite can print the key and have it forwarded into the next model prompt through `pytest_output`.

   Fix: run suites in real isolation: separate UID/container, private PID namespace with protected `/proc`, and no visible API-key-bearing parent process. Fail closed if that isolation is unavailable.

2. **BLOCKING** — `factory/generate.py::_make_stub` and `_run_gate`, gate 1

   Gate 1 accepts any nonzero pytest result as “non-vacuous.” A bad stub that causes import/collection failure is counted the same as a test calling missing functionality. `_make_stub` can also emit a top-level `raise NotImplementedError` for valid non-function solutions, admitting bad bundles.

   Fix: make the stub importable and interface-preserving, reject unsupported reference shapes, and require gate 1 to produce at least one real failed test node with no collection/import errors.

3. **BLOCKING** — `factory/implement.py::iter_meta` and `factory/harvest.py::_harvest_run`

   `meta.jsonl` does not record `suite_result.returncode`. Harvest infers passing from `failed_count == 0`, so collection errors or import errors with no parsed failed nodes can be treated as the first passing commit. That can select a non-passing `fix_sha`.

   Fix: record `returncode`, error/collection status, and structured test outcomes. Harvest must require `returncode == 0` for passing and should verify `buggy_sha` fails and `fix_sha` passes before emitting a record.

4. **BLOCKING** — `factory/screen.py::_display_stage1`

   Stage 1 prints `Probe:` and the raw `bug_id`, which includes `__probe`. That reveals oracle-derived metadata before stage-1 fields are persisted.

   Fix: show only a blinded display ID, task text, and buggy code during stage 1. Do not reveal probe/model/run identity until after stage-1 persistence.

5. **BLOCKING** — `factory/screen.py::screen_record` plus `factory/smoke_review.py::eligible`, `_get_task_md`, `_get_buggy_code`

   Screen records drop harvest metadata such as `probe`, `task_id`, `run_id`, `buggy_sha`, and `fix_sha`. Smoke review therefore cannot reliably exclude probes, retrieve the real task description, or select the exact buggy code.

   Fix: carry harvest identifiers through the full screen record and make smoke review use exact `run_id` + `buggy_sha`.

6. **IMPORTANT** — `factory/harvest.py::_harvest_run`, `bug_id = f"{task_id}__{impl_model}"`

   Bug IDs collide for multiple runs of the same task/model. Downstream last-line-wins/resume logic can silently merge or skip records.

   Fix: use `run_dir.name` as the primary unique bug ID, with `__probe` only as a suffix.

7. **IMPORTANT** — `factory/_sandbox.py::_run_in`

   Network denial is fail-open: if `unshare -n` is unavailable, suite runs continue with network access and callers ignore `network_denied`. Timeout also kills only the direct pytest process, not necessarily child processes.

   Fix: fail closed unless network isolation is active, or require container isolation. Run pytest in a process group/session and kill the whole group on timeout.

8. **IMPORTANT** — `factory/_sandbox.py::_parse_pytest_output`

   The parser expects verbose `PASSED`/`FAILED` node lines, but pytest is run with `-q`. Passed tests will usually be unreported, and failing sets are brittle.

   Fix: use structured pytest output, e.g. `pytest-json-report`, and record passed, failed, errored, skipped, and collection errors explicitly.

9. **IMPORTANT** — `factory/implement.py`, test immutability around `run_suite(task_dir=run_dir, ...)`

   Re-copying protects persisted `run_dir/tests`, but the sandbox copy is writable during the actual run. Solution code can mutate `tests/test_task.py`, pytest state, or test module objects while tests execute.

   Fix: run tests from a read-only/container-mounted test tree, hash tests before and after suite execution, and fail the iteration if any test file changes.

10. **IMPORTANT** — `factory/harvest.py::_apply_diff_check` and probe block

   Round-trip verification only checks that the primary diff applies. It does not compare the post-apply file to `fix_sha:solution.py`, and probe diffs are not verified at all.

   Fix: after applying each diff, byte-compare `solution.py` to the fixed commit content. Apply this to both primary and probe records; skip records on failure.

11. **IMPORTANT** — `factory/screen.py::_load_screen_verdicts` / `cmd_screen`

   A stage-1 partial record counts as “existing,” so an interruption after stage 1 but before stage 2 causes resume to skip the bug permanently.

   Fix: only complete records should satisfy “screened.” Resume should continue from a persisted stage-1 partial into stage 2, or re-ask stage 1 under an explicit overwrite state.

12. **IMPORTANT** — `factory/screen.py`, acceptable span fallback; `factory/smoke_review.py::_get_answer_spans`

   Invalid `acceptable_spans` input silently falls back to suspected spans. Smoke also prefers `screener_spans` even when `matched_oracle == "no"` but `nl_visible == "y"`, which can score against non-oracle locations.

   Fix: re-prompt until valid or empty. For scoring, require curated `acceptable_spans` for included bugs, or explicitly approved `fix_spans`; never use unmatched screener spans as the answer key.

13. **IMPORTANT** — `factory/smoke_review.py::_parse_point_only_output` and `_parse_explanatory_output`

   Malformed outputs with one valid-looking location plus extra text are accepted and can score as hits. Explanatory outputs can omit `RATIONALE` or contain invalid `LOCATION:` lines without being marked malformed.

   Fix: validate the full response grammar. Any extra line, missing rationale, invalid location, mixed `none` with locations, or malformed block should set `malformed=True` and not count as a clean hit.

14. **MINOR** — `factory/smoke_review.py::_spans_overlap`

   File names are ignored during overlap scoring.

   Fix: require normalized file equality before line overlap.

15. **DESIGN RECOMMENDATION** — `factory/prompts/smoke_point_only.txt` and `factory/prompts/smoke_explanatory.txt`

   Yes, line-number the solution code in both prompt variants. Otherwise the measured result mixes bug localization with line-counting ability, especially on long files. Use identical numbered rendering in both variants.

   Keep `±3` only if the outcome is “localized the defect site,” not exact line-copying. I would report exact/overlap and `±3` as sensitivity metrics; if one primary metric is needed, pre-register overlap/`±3` after line-numbering.

**NEEDS-REWORK**