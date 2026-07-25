# Mini-Pilot B — Hard-Task + Partial-Seed Trajectory Recipe

**Run:** 2026-07-14, branch `pilot-hardtasks`. Follows the 2026-06-12
micro-pilot's NO-GO (`factory/pilot/SUMMARY.md`), which falsified the
easy-task from-scratch recipe (23/24 one-shot, 1 bug) and explicitly left
harder generation prompts, partial/buggy seeds, and messier tasks untested.
Scott GO'd this mini-pilot 2026-07-14.

## Recipe changes vs the 2026-06-12 pilot (two variants, applied together)

1. **Harder generation** (`factory/prompts/generator_hard.txt`,
   `factory/generate_hard.py`): tasks must be a stateful class/module with
   >= 3 interacting behaviors (correctness of one depends on another), >= 4
   interaction tests, substantive reference (>= 50 lines of real logic),
   10-18 tests. Same three coherence gates as before (stub-fail /
   reference-pass / reference-pass-twice), reused unchanged from
   `factory/generate.py`, plus:
   - a `tests_import_reference` pre-gate reject (tests must import
     `solution`, never `reference` — discovered during prompt dev: a
     bundle whose tests import `reference` sails through gate 1
     vacuously);
   - **gate 4 (seed partiality)**: `seed.py` must run with zero collection
     errors and get genuine partial credit — >= 1 failing AND >= 1 passing
     test.

2. **Partial/buggy seed** (`implement.py --seed <task>/seed.py --prompt
   factory/prompts/implementer_hard.txt`): the generator also emits
   `seed.py`, a plausible partial implementation (common-case logic
   working, exactly one interacting behavior wrong/incomplete — the
   "colleague got pulled onto something else" framing). The implementer
   starts from the seed instead of an empty file; iteration 1's prompt
   shows the seed's own failing pytest output. The initial commit contains
   task + tests + seed, so every subsequent commit is implementer-authored
   change on top of it.

**Unchanged:** the scripted code-test-debug loop with a commit per
iteration, the sandbox (namespace isolation ON), and the entire harvest
mechanism — `factory/harvest.py` is byte-identical to main. Last failing
state before green = bug; fix diff = by-construction answer key;
re-verification and byte-exact diff round-trip as before.

**Authorship note for H1.** With a seeded start, a harvested bug's
authorship is mixed: the buggy state is seed (generator-authored) +
implementer edits. The primary record's buggy state is the *last* failing
commit, which is implementer-reworked code in every multi-commit run; but
same-lineage analysis should treat `generator_model` as a potential
co-author of any harvested bug whose fix span overlaps seed-planted code.
Recorded in harvest records via the existing `generator_model` /
`implementer_model` fields; span-level attribution would need a
seed-vs-implementer blame pass (open decision for Scott).

## Roster (same as run_pilot.sh, pinned)

Generators: `anthropic/claude-sonnet-4.6`, `openai/gpt-5.5` (temp 0.8,
n=6 each). Implementers: `openai/gpt-5.5` (frontier),
`anthropic/claude-haiku-4.5` (mid), `moonshotai/kimi-k2.5` (weak), temp
0.7, `--max-iters 6`.

## Prompt-dev artifacts

`prompt_dev/` holds rejects from the two pre-run prompt iterations (kept
as data, excluded from pilot metrics):

- **v1** (not kept; single sonnet attempt): tests imported `reference` →
  false "vacuous suite" reject. Fixed by restoring the explicit
  import-from-`solution` requirement and adding the harness-side
  `tests_import_reference` reject.
- **v2** (`prompt_dev/rejected-promptv2/`): sonnet 0/2 coherent —
  1x gate2 (reference fails its own interaction tests: hand-written
  expected orderings not traced through the implementation), 1x gate4
  (seed accidentally complete). Fixed by adding an explicit self-check
  section (trace every test against reference AND seed before emitting).
- **v3** (`prompt_dev/batch-promptv3/`): self-check added; coherence
  recovered (2/2 accepted before the batch was killed) — but BOTH accepted
  seeds **self-labeled their planted gap** (h1's seed docstring:
  "tie-breaking is INCOMPLETE: ... the secondary lexicographic tie-break
  on request_id is missing"). A seed that announces its own defect hands
  the implementer the answer and re-creates the one-shot failure mode this
  pilot exists to escape, so the batch was killed before any trajectory
  spend. Fixed by (a) a prompt requirement that seed.py read as confident
  working code, gap discoverable only from behavior, and (b) a
  conservative lexical leak gate in generate_hard.py
  (`gate4_seed_leak`, markers like "incomplete" / "todo" /
  "partial implementation").
- **v4** = `factory/prompts/generator_hard.txt` as committed — the pilot
  batch.

## Results

See `SUMMARY.md`: four arms, 72 trajectories, 71 one-shot, 1 bug.
Arms 1-2 (seeded / from-scratch ablation): 36/36 one-shot — the ablation
isolates information completeness, not task ease, as the binding
constraint. Arms 3-4 (constrained context: test file hidden, failing
test NAMES only, run same-day on coordinator GO): 35/36 one-shot; the
single multi-commit run was FRONTIER (prediction that weak tier iterates
first: falsified), yielding one excellent organic bug (committed under
`harvested/`). Final read: NO-GO on trajectory harvesting for
single-file generated tasks this model generation; the no-hidden-oracle
rule structurally blocks spec incompleteness, the lever that would
change it.
