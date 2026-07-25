# Bug Factory Micro-Pilot — Results and Go/No-Go

**Run:** 2026-06-12. Roster pinned in `factory/run_pilot.sh`.
Generators: `anthropic/claude-sonnet-4.6`, `openai/gpt-5.5`.
Implementers: `openai/gpt-5.5` (frontier), `anthropic/claude-haiku-4.5`
(mid), `moonshotai/kimi-k2.5` (weak). Temp 0.8 (gen) / 0.7 (impl),
`--n 6` per generator, `--max-iters 8`.

## Headline: the easy-task trajectory harvest failed in this pilot.

The pilot configuration assumed implementers would often take several
commits to reach green, leaving buggy intermediate states to harvest. In
this run, on these generated tasks, they mostly did not.

| Implementer tier | runs | one-shot success | multi-commit (≥2, success) | non-success |
|---|---|---|---|---|
| frontier (gpt-5.5) | 8 | 8 | 0 | 0 |
| mid (haiku-4.5) | 8 | 7 | 1 | 0 |
| weak (kimi-k2.5) | 8 | 8 | 0 | 0 |
| **total** | **24** | **23** | **1** | **0** |

**Harvest: 1 primary bug, 0 probes, from 24 trajectories (~4%).** Against
the spec's decision band (multi-commit yield ≥ 30% on at least one tier),
this fails by a wide margin: best tier 12.5%, two tiers at 0%.

This is a NO-GO for this exact micro-pilot design: generate short tasks,
ask reachable implementers to solve from scratch, and harvest debugging
trajectories. It is not by itself a general verdict on model-authored bug
factories.

### Likely failure mode, with caveats

The generated tasks appear too easy for the tested implementer roster. The
load-bearing detail is that even `moonshotai/kimi-k2.5` one-shot nearly all
tasks in this sample. That makes "just use a weaker implementer" a poor
next default, but this pilot did not test harder generation prompts,
larger/messier tasks, partial/buggy seeds, deliberately constrained
implementer context, or alternative harvesting rules. The result should be
read as evidence that the first trajectory recipe was too easy, not that
trajectory-based factories are impossible.

## The unexpected ore: generation rejects

Coherence: **8 of 12 bundles passed the gates (67%); 4 rejected**, all on
gate 2 (reference solution fails its own test suite). These rejects are not
uniform. A quick post-pilot inspection suggests failed-test count is a bad
proxy for quality:

- `t1-claude-sonnet-4.6` — likely test/oracle corruption, including
  contradictory assertions.
- `t2-claude-sonnet-4.6` — despite 24 failing tests, plausibly one local
  parser bug: the numeric-token branch returns `float(tok)` without
  consuming the token.
- `t3-gpt-5.5` — low failing-test count, but likely task/test ambiguity:
  the task permits hyphens in build metadata while a test rejects
  `1.0+build-rc`.
- `t4-gpt-5.5` — despite 7 failing tests, plausibly one local bug: the
  CSV parser builds `fields` and never returns it.

These buggy *references* are real model mistakes with the same
zero-contamination property as trajectory bugs, and they come with known
failing tests. They still need the same bridge the original spec required:
task/test consistency checks, a repair-to-green diff, blinded
detectability screening, curated answer-key spans, and smoke-review
calibration. The most useful follow-up is not "few failing tests only";
it is to repair the rejects and classify whether each repair is single-bug,
visible from task + code, and reviewer-detectable.

## Other metrics (thin, given near-zero harvest)

- Cost: low single-digit dollars for 12 generations + 24 trajectories.
- One-shot rate is itself a finding for this pilot's task distribution:
  model tier did not separate on solve-in-one-shot (23/24 across
  frontier/mid/weak alike), consistent with these tasks sitting below all
  three tested tiers' ceiling.
- Screening, diversity, smoke-recall, contract-completeness, bias-probe:
  not computed — only 1 harvested bug, insufficient to populate them.

## Recommendation

NO-GO on the factory **as specified** (easy generated tasks plus
from-scratch debugging-trajectory harvest). This is not a NO-GO on the
factory arm generally. Live follow-ups, decision deferred to Scott:

1. **Reference-reject mini-pilot.** Seed `implement.py` from the buggy
   reference; the repair diff to green is evidence for the answer key.
   Requires: `origin: reference-reject`, repair-run metadata, committed
   buggy/fixed artifacts that do not depend on ignored nested repos,
   task/test consistency screening, and the usual blinded detectability
   pass. Eligibility should be based on repair/locality/screening, not raw
   failing-test count.
2. **Harder-trajectory mini-pilot.** Change the generation distribution
   before concluding trajectories are unworkable: larger tasks, more
   interacting requirements, stateful APIs, partial existing code, or
   prompts tuned for realistic edge-case omissions.
3. **Shelve only if both follow-ups fail.** If neither model-authored path
   produces usable, reviewable bugs, lean on the mined arm and report the
   factory attempts as negative/diagnostic results.

Either way this pilot is useful: it falsifies one cheap trajectory recipe,
shows that generator rejects contain signal, and narrows the next factory
experiment. It does not settle the broader factory question.

## Provenance

Trajectories: `factory/pilot/runs-bundles/` (24 git bundles + `meta.jsonl`
per run). Rejects: `factory/pilot/tasks/_rejected/` (4, with `gate.json`).
Harvest: `factory/pilot/harvest.jsonl` (1 record). Driver:
`factory/run_pilot.sh`.
