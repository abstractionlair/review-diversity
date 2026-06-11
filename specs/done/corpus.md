# Specification: Bug Corpus (Mined Arm)

**Feature ID:** feature_001
**Version:** 1.1
**Status:** Implemented (pipeline @ 7fd31ee; micro-review + fix verification
in reviews/implementations/). Phase exit criterion 21 (the curated corpus
itself) remains open — tracked in PLAN.md phase 1.
**Created:** 2026-06-10
**Revised:** 2026-06-10 — see Changelog
**Author:** spec-writer (Claude), with Scott
**Source:** docs/PLAN.md, Phase 1; reviews/specs/corpus-2026-06-10-gpt-5.5.md

## Overview

The corpus phase produces the experiment's ground truth: real, human-vetted
bugs mined from public OSS Python repositories. Each bug is a small,
single-concern fix commit; the parent commit is the buggy state the models
review. The answer key is **curator-recorded bug-location spans** — the
lines a reader would have to point at to have found the bug — with the fix
diff serving as evidence for that judgment, not as the key itself. (Bugs
are often repaired at a guard or caller rather than where the defect
lives; scoring against fix hunks would measure repair-site guessing.)

The pipeline has three stages: **mine** (scan a curated repo list for
candidate fix commits, applying deterministic mechanical filters), **curate**
(a human reads each surviving candidate, issues a verdict, and records the
bug spans and a bug-type tag), and **fetch** (reconstruct the buggy files
and answer key for any corpus entry from public data alone, verified
against committed checksums). Everything a reader needs to rebuild the
corpus byte-for-byte is committed: the repo list, the candidate set, the
verdicts, per-file SHA-256 checksums, and the fetch script. Buggy file
content itself is *not* committed — it is fetched on demand from the
upstream repos and cached locally (gitignored).

This is the **mined arm** of a two-arm corpus design: it anchors
ecological validity (real bugs humans made and fixed) at a target of 30–50
bugs, while statistical scale for H1 and the H2 interaction is expected
from the factory arm (`specs/proposed/bug-factory-pilot.md`) if its pilot
passes. If the factory arm dies, this arm's target grows to ~100 (see
`analysis/power_sim_results.json` for why).

## Feature Scope

### Included

- `corpus/repos.txt` — committed, curated list of Python OSS repos to mine.
- `corpus/mine.py` — clone/scan the repo list, apply mechanical filters,
  emit `corpus/candidates.jsonl`.
- `corpus/curate.py` — present candidates one at a time for human review,
  record verdicts (with bug spans and bug-type tags) in
  `corpus/verdicts.jsonl`, export accepted candidates to
  `corpus/corpus.jsonl` with stable bug IDs and per-file checksums.
- `corpus/fetch.py` — materialize buggy-state files and the fix diff for
  each corpus entry into a local cache, verifying both checksums and that
  applying the fix diff reproduces the fixed state.
- `corpus/CURATION.md` — committed curation rubric (detectability
  definition with operational examples, bug-type taxonomy, span-recording
  guidance, repo selection criteria incl. recording approximate popularity
  and license at selection time) and per-decision notes.

### Excluded (Not in This Feature)

- Review harness, prompts, scoring, analysis (Phases 2–5).
- Model assistance anywhere in mining or curation. All filters are
  deterministic scripts; all judgment calls (genuine bug? single concern?
  detectable by reading? where does the bug live?) are human. This
  preserves the answer key's independence from every model in the
  experiment.
- Multi-language support. Python only; generalization is a writeup caveat.
- Committing fetched source files (license/redistribution questions
  avoided; reproducibility rests on pinned SHAs + checksums + fetch
  script).
- The factory arm (feature_002) and any planted/synthetic bugs.
- Novel-pointer adjudication policy (Phase 2 decision, explicitly open —
  see Open Questions).

### Deferred (Maybe in This Feature)

- `mine.py --resume` incremental re-mining. Mining is expected to run a
  handful of times total; full re-runs are acceptable.

## User/System Perspective

After this feature exists:

1. Scott can run one command to generate a candidate pool from the repo
   list, and a second command to step through candidates recording
   accept/reject verdicts, bug spans, bug types, and notes.
2. The repo contains `corpus/corpus.jsonl`: vetted entries, each pinning
   `(repo_url, fix_sha, parent_sha, file_paths, dates, spans, checksums)`.
3. Any reader can run `corpus/fetch.py` with only git + Python installed
   and obtain the exact buggy files and answer key for every bug, with
   byte-level integrity verified two ways (checksum and diff round-trip).
4. The full provenance chain (which repos were scanned, which candidates
   the filters surfaced, why each was accepted or rejected, where the
   curator judged each bug to live) is committed and readable. This is
   the single-curator mitigation: every judgment is published and
   auditable.

## Value Delivered

The corpus is the experiment's foundation and its declared long pole.
This feature turns "mine and curate bugs" into a bounded, inspectable
pipeline whose output is sufficient input for Phases 2–4, while preserving
the properties the writeup depends on: real bugs, reproducible inputs, an
answer key untouched by any model and aimed at bug locations rather than
repair sites, and recorded dates for the contamination analysis.

## Interface Contract

All scripts are stdlib-only Python ≥ 3.11 invoking the `git` CLI (≥ 2.30)
via subprocess. No third-party packages, no GitHub API, no network access
except `git clone`/`git fetch`. All scripts exit 0 on success, non-zero on
failure, with errors on stderr.

### File: corpus/repos.txt

One repo per line: `<clone_url>` optionally followed by whitespace and a
`#` comment. Blank lines and full-line comments ignored.

```
https://github.com/pallets/flask        # web framework, ~70k stars, BSD-3
https://github.com/psf/requests         # HTTP client, ~53k stars, Apache-2
```

Selection criteria (documented in CURATION.md, applied when composing the
list): primarily-Python, actively committed-to in 2026, large enough
history to yield candidates, real usage (not toy/tutorial repos).
Approximate star count and license are recorded in the line comment at
selection time (manual — mining itself uses no API); popularity feeds the
contamination sensitivity analysis.

### Function: mine.py (CLI)

```
python corpus/mine.py --repos corpus/repos.txt \
                      --out corpus/candidates.jsonl \
                      --cache cache/repos \
                      [--since 2026-01-01] [--until 2026-06-01] \
                      [--max-lines 15] [--max-hunks 3]
```

**Purpose:** Scan each repo's history for commits passing the mechanical
filters; emit one Candidate record per surviving commit.

**Parameters:**
- `--repos` (path): repo list file. Must exist and contain ≥ 1 repo.
- `--out` (path): output JSONL. Overwritten atomically on success.
- `--cache` (path): directory for clones (created if absent; gitignored).
  Repos already present are `git fetch`ed, not re-cloned.
- `--since` / `--until` (ISO date): **committer-date** window. Default
  `--since 2026-01-01`, `--until` today. The 2026 default implements the
  contamination preference; committer date (not author date) is used
  because rebased/cherry-picked commits can carry old author dates with
  recent public availability.
- `--max-lines` (int, default 15): max changed lines (insertions +
  deletions) in the source file.
- `--max-hunks` (int, default 3): max hunks in the source-file diff.

**Mechanical filters (all must pass; deterministic):**
1. Non-merge commit (exactly one parent).
2. Committer date within `[--since, --until]`.
3. Commit subject matches
   `(?i)\b(fix(es|ed)?|bug|crash|regression|incorrect|wrong|broken|off[- ]by[- ]one)\b`
   and does not match `(?i)\brevert\b|\btypo\b.*\b(doc|comment|readme)\b`.
   (Broadened from fix/bug-only per review finding #12; the subject filter
   still biases toward conventional labeling — a disclosed limitation, and
   the candidate summary reports counts of near-miss subjects for a yield
   audit.)
4. Exactly one changed file is a non-test Python source file (`*.py`, path
   not matching `(^|/)tests?/|_test\.py$|^test_|conftest\.py$|setup\.py$`).
   Additional changed *test* files are allowed (and recorded); any other
   changed file (docs, config, second source file) disqualifies.
5. The source-file change respects `--max-lines` and `--max-hunks`.
6. The source file exists in the parent commit (no new-file commits) and
   the change is not a pure rename.

**Returns:** `candidates.jsonl`, one Candidate per line, ordered by
(repo, committer date). Prints a per-repo summary table to stderr:
commits scanned / candidates emitted / near-miss subject counts.

**Raises (non-zero exit):**
- Repo list missing/empty → exit 2, message names the path.
- A repo fails to clone/fetch → log the repo and error, continue with
  remaining repos, exit 1 at the end (partial output is still written;
  the summary marks failed repos).

**Preconditions:** `git` on PATH; network access to clone URLs.

**Postconditions:** `candidates.jsonl` is valid JSONL; every record's
`fix_sha`/`parent_sha` exist in the corresponding cached clone; running
again against unchanged clones yields byte-identical output.

### Function: curate.py (CLI)

```
python corpus/curate.py review --candidates corpus/candidates.jsonl \
                               --verdicts corpus/verdicts.jsonl \
                               --cache cache/repos
python corpus/curate.py status  [same flags]
python corpus/curate.py export --candidates ... --verdicts ... \
                               --cache cache/repos \
                               --out corpus/corpus.jsonl
```

**Purpose:** Drive the human curation pass and assemble the final corpus.

**`review`:** Iterate over candidates with no verdict yet. For each, print
to the terminal: repo, SHAs, dates, commit subject, the fix diff, and the
surrounding ±20 lines of the buggy (parent-state) source for each hunk.
Prompt for a verdict:

- `a` accept → then prompt for, in order:
  1. **Bug spans** — line ranges in the *parent-state* file where the bug
     lives. Default offered: the fix diff's old-file hunk ranges; the
     curator accepts the default, edits it, or replaces it (e.g., the fix
     adds a guard at a caller but the defect is the unguarded access 40
     lines up). At least one span required.
  2. **Bug type** — one of `logic / boundary / none-handling / api-misuse /
     state / resource / other` (taxonomy defined with examples in
     CURATION.md; feeds stratified reporting per review findings #1/#7).
  3. **Note** — one-line private bug description (curator metadata, never
     model input).
- `r` reject → prompt for a one-line reason.
- `s` skip → decide later; **writes nothing** to the verdict file.
- `q` quit.

Accept/reject verdicts are appended to `verdicts.jsonl` immediately
(quit-safe; re-running resumes with unjudged candidates, where skipped
candidates reappear).

**`status`:** Print counts: total candidates, accepted, rejected, pending,
per-repo and per-bug-type breakdowns.

**`export`:** Join candidates with accepted verdicts; write
`corpus.jsonl` including per-file SHA-256 checksums of each `file_paths`
entry's content at `parent_sha`, computed from the local cache. **ID
assignment is append-only:** on first export, IDs `bug-001…` are assigned
in (repo, committer date) order; on every later export, IDs present in the
existing `--out` file are preserved verbatim and newly accepted bugs
receive the next unused IDs in acceptance order, regardless of date. An
existing ID whose underlying candidate data would change aborts the
export (exit 2) — corpus entries are immutable once issued.

**Raises (non-zero exit):**
- A verdict referencing a candidate ID not in `candidates.jsonl` → exit 2
  naming the orphan ID.
- A bug span outside the file's line range at `parent_sha` → exit 2 at
  export time, naming bug and span.
- Malformed JSONL line in any input → exit 2 with file and line number.
- `export` when accepted count is 0 → exit 1, "nothing to export".

**Preconditions:** `mine.py` has been run; cache contains the clones
(`review` and `export` read parent-state content from them).

**Postconditions:** at most one effective verdict per candidate (later
lines override earlier ones for the same candidate ID, so re-judging is an
append, not an edit); `corpus.jsonl` contains only accepted candidates;
every record carries ≥ 1 bug span, a bug type, and one checksum per file.

### Function: fetch.py (CLI)

```
python corpus/fetch.py --corpus corpus/corpus.jsonl --dest cache/bugs \
                       [--bug bug-007]
```

**Purpose:** The reader-facing reproducibility tool. Materialize, for each
corpus entry, the buggy-state inputs and the answer key.

**Behavior:** For each bug (or just `--bug`): shallow-fetch the two pinned
SHAs from `repo_url` (full clone not required), then write
`cache/bugs/<id>/`:
- `files/<original/relative/path>` — each `file_paths` entry at
  `parent_sha`, byte-exact.
- `fix.diff` — `git diff parent_sha..fix_sha` restricted to `file_paths`.
- `meta.json` — the corpus record verbatim (including spans) plus fetch
  timestamp.

**Verification (always on, two independent checks):**
1. SHA-256 of each fetched file matches the checksum committed in the
   corpus record.
2. Applying `fix.diff` to the fetched parent-state files reproduces the
   same files at `fix_sha` byte-identically.

A bug failing either check is reported and counts as a failure.

**Returns:** Per-bug status lines; final summary `N fetched, M failed`.
Exit 0 only if all requested bugs fetched and verified.

**Raises (non-zero exit):**
- `repo_url` unreachable or SHA no longer present upstream → log bug ID,
  repo, SHA; continue with remaining bugs; exit 1 at the end. (The
  committed checksums mean a future mirror can restore the corpus
  verifiably if upstream vanishes.)
- `--bug` ID not in corpus → exit 2.

**Preconditions:** network access; corpus file valid.

**Postconditions:** every `files/` entry byte-identical to upstream at
`parent_sha` and to its committed checksum; `fix.diff` applies cleanly;
cache is safe to delete and regenerate at any time.

## Data Structures

### Candidate (one line of candidates.jsonl)

```json
{
  "candidate_id": "flask-9f2c1ab",
  "repo_url": "https://github.com/pallets/flask",
  "fix_sha": "9f2c1ab4e8d77c30a1b2c3d4e5f60718293a4b5c",
  "parent_sha": "11aa22bb33cc44dd55ee66ff7788990011223344",
  "author_date": "2026-02-13",
  "committer_date": "2026-02-14",
  "mined_at": "2026-06-15T10:22:03Z",
  "subject": "Fix off-by-one in blueprint route registration",
  "source_file": "src/flask/blueprints.py",
  "test_files": ["tests/test_blueprints.py"],
  "diff_stats": {"lines_changed": 4, "hunks": 1},
  "license": "BSD-3-Clause"
}
```

**Invariants:** `candidate_id` = `<repo basename>-<fix_sha[:7]>`, unique
within the file; `parent_sha` is the sole parent of `fix_sha`; dates are
ISO, UTC; `source_file` is exactly one path; `test_files` may be empty,
never null.

### Verdict (one line of verdicts.jsonl)

```json
{"candidate_id": "flask-9f2c1ab", "verdict": "accept",
 "bug_spans": [{"file": "src/flask/blueprints.py", "start": 118, "end": 121}],
 "bug_type": "boundary",
 "note": "iteration bound excludes last registered route",
 "decided_at": "2026-06-15T19:04:11Z"}
```

**Invariants:** `verdict` ∈ {`accept`, `reject`}; skips are never
recorded. For accepts: `bug_spans` non-empty, each span
`{file, start, end}` with 1-based inclusive lines in parent-state
coordinates and `file` ∈ the candidate's files; `bug_type` from the
CURATION.md taxonomy; `note` non-empty. For rejects: `note` non-empty;
span/type fields absent. Last line wins for a repeated `candidate_id`.

### Bug (one line of corpus.jsonl)

Candidate fields, plus:

```json
{"id": "bug-001",
 "bug_spans": [{"file": "src/flask/blueprints.py", "start": 118, "end": 121}],
 "bug_type": "boundary",
 "curation_note": "iteration bound excludes last registered route",
 "checksums": {"src/flask/blueprints.py": "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"}}
```

**Invariants:** `id` matches `bug-\d{3}`, immutable once issued
(append-only assignment); `bug_spans` is the answer key — what Phase 2
scoring matches pointed locations against; `file_paths` (alias of
`[source_file]`) is exactly what the Phase 2 harness inlines into prompts;
one checksum per `file_paths` entry; `curation_note` is analyst metadata,
never model input.

## Acceptance Criteria

### Happy path

1. `mine.py` over a fixture repo (committed under `tests/fixtures/`,
   constructed with known history) emits exactly the commits passing all
   six filters, with every Candidate field populated per schema, including
   both dates.
2. Re-running `mine.py` against an unchanged cache produces byte-identical
   `candidates.jsonl` (modulo `mined_at`, which is excluded from the
   comparison and documented as such).
3. `curate.py review` resumed after quitting shows only unjudged
   candidates, with previously skipped candidates reappearing; `status`
   counts match the verdict file.
4. An accept records ≥ 1 bug span and a bug type; the offered default
   span equals the fix diff's old-file hunk ranges; the curator can
   override it.
5. `curate.py export` produces only accepted candidates with append-only
   stable IDs: re-export after a new acceptance preserves all existing
   IDs and appends the new bug with the next ID even if its committer
   date precedes existing entries.
6. Exported records carry SHA-256 checksums matching
   `git show parent_sha:path` content from the cache.
7. `fetch.py` on an exported entry writes parent-state files that pass
   both verifications (checksum match and diff round-trip).

### Error handling

8. An unreachable repo in `repos.txt` fails that repo only: remaining
   repos are mined, the summary names the failure, exit code is 1.
9. A verdict whose `candidate_id` matches no candidate aborts `curate.py`
   with exit 2 and the orphan ID in the message.
10. An accept with a bug span outside the file's line range at
    `parent_sha` aborts export with exit 2, naming bug and span.
11. A malformed JSONL line aborts with exit 2, reporting file and 1-based
    line number.
12. `fetch.py` with a corpus entry whose SHA has vanished upstream reports
    that bug, fetches the rest, exits 1.
13. A checksum mismatch on fetch (upstream rewrote history) is reported
    as a failure distinct from "diff does not apply", naming the file.
14. `export` aborts (exit 2) if an already-issued ID's underlying
    candidate data would change.

### Edge cases

15. A commit touching one source file *and* test files passes filter 4;
    the test files land in `test_files`.
16. A commit touching two non-test source files is excluded.
17. Merge commits, root commits, pure renames, and binary-file changes
    are excluded.
18. A commit subject "Revert: fix route bug" is excluded (revert wins
    over fix); a subject "Prevent crash when config is empty" is
    included (broadened filter 3).
19. An empty candidate pool exits 0 with an explicit "0 candidates"
    summary, writing a valid empty file.
20. `verdicts.jsonl` with two lines for one candidate (reject then
    accept-with-spans) yields the accept in `status` and `export`.

### Phase exit (manual gate, not a test)

21. `corpus.jsonl` contains 30–50 accepted bugs spanning ≥ 3 bug types,
    and `fetch.py` exits 0 over the full corpus. If yield lands under 30
    after exhausting the repo list, the factory arm absorbs the scale
    requirement (or, if the factory pilot failed, the repo list grows —
    the rubric does not relax).

## Scenarios

### Scenario 1: Mining a repo

**Given:** `repos.txt` lists the committed fixture repo, which contains
(a) commit `c1` "Fix race in cache eviction", one parent, committed
2026-03-02, touching only `cache.py` (+3/−2, 1 hunk); (b) merge commit
`c2` with "fix" in the subject; (c) commit `c3` "Fix flaky test", touching
only `tests/test_cache.py`; (d) commit `c4` "Fix encoding bug", touching
`io.py` (+40/−12); (e) commit `c5` "Prevent crash on empty key", touching
only `store.py` (+2/−1, 1 hunk), committed 2026-03-05.
**When:** `mine.py --repos repos.txt --out candidates.jsonl --since
2026-01-01` runs.
**Then:** `candidates.jsonl` contains exactly two records (`c1`, `c5`) in
committer-date order, with `c1.diff_stats = {"lines_changed": 5,
"hunks": 1}`; the stderr summary reports 5 commits scanned, 2 candidates.

### Scenario 2: Curation with span override

**Given:** candidate `fix-aaa1111` whose fix diff adds a `None` guard at
lines 210–212 of `parser.py`, but the defect is the unguarded attribute
access at line 174.
**When:** Scott accepts, rejects the offered default span (210–212), and
records span `{"file": "parser.py", "start": 174, "end": 174}`, type
`none-handling`, note "attr access before validation".
**Then:** the verdict line carries the curator's span, not the hunk
default; after export, `bug-NNN.bug_spans` = [174–174] and Phase 2 scoring
will credit a reviewer pointing at line 174, not one pointing at 211.

### Scenario 3: Append-only IDs

**Given:** a first export produced `bug-001` (flask, 2026-02-14) and
`bug-002` (requests, 2026-03-01); Scott later accepts a django candidate
with committer date 2026-01-20.
**When:** `export` runs again with the same `--out`.
**Then:** `bug-001` and `bug-002` are byte-identical to the prior export;
the django bug becomes `bug-003` despite its earlier date.

### Scenario 4: Reader reproduces the corpus

**Given:** a fresh clone of this repo on a machine with only git and
Python 3.11; `corpus.jsonl` contains `bug-007` pinning
`pallets/flask @ 9f2c1ab` (parent `11aa22b`) with a committed checksum
for `src/flask/blueprints.py`.
**When:** `python corpus/fetch.py --corpus corpus/corpus.jsonl --dest
cache/bugs --bug bug-007` runs.
**Then:** the fetched file's SHA-256 equals the committed checksum;
`fix.diff` applies and reproduces the file at `9f2c1ab`; the script
prints `bug-007 OK` and exits 0.

### Scenario 5: Upstream repo vanished

**Given:** `corpus.jsonl` with 35 bugs, one of which points at a repo
deleted from GitHub.
**When:** `fetch.py` runs over the full corpus.
**Then:** 34 bugs fetch and pass both verifications; the missing one is
reported with bug ID, repo URL, and SHA; summary reads `34 fetched,
1 failed`; exit code 1.

## Dependencies

### External

- `git` ≥ 2.30 on PATH (clone, fetch by SHA, diff, apply).
- Python ≥ 3.11, stdlib only (`hashlib` for checksums).
- Network access to public clone URLs (mine, fetch only; curate and
  export are offline given the cache).

### Internal

- None. Phase 2 (`run.py`, `score.py`) consumes `corpus.jsonl`
  (`bug_spans` as answer key, `file_paths` as prompt input) and
  `cache/bugs/`.

### Assumptions

- Upstream repos allow anonymous clone and fetch of arbitrary SHAs (true
  of GitHub).
- 2026 fix-commit volume across the curated repo list yields ≥ 30
  curation-passing bugs. Unvalidated; checked by criterion 21.

## Constraints and Limitations

### Technical

- No model calls anywhere in this feature (independence of answer key).
- No third-party Python dependencies (reader-facing scripts must run on a
  bare interpreter).
- `cache/` is gitignored; nothing under it is ever committed.
- All committed artifacts are JSONL or plain text.

### Known limitations

- The answer key knows only the curated bug; other latent bugs in the
  same files are invisible here (handled by Phase 2's novel-pointer
  policy — see Open Questions).
- Single-curator ground truth. Mitigation is disclosure, not redundancy:
  candidates, verdicts, spans, and notes are all committed, so every
  inclusion and every span judgment is auditable and attackable.
- Filter 3's subject regex, though broadened, still favors conventional
  commit labeling; the mining summary's near-miss audit quantifies the
  exclusion. The corpus represents *labeled, small, single-file* Python
  fixes, and the writeup's claims are scoped to that population.
- Mining is not reproducible by readers (upstream histories move);
  provenance is the committed `candidates.jsonl` + `verdicts.jsonl`, and
  only `fetch.py` carries the reproducibility guarantee.

## Implementation Notes (Optional)

- Clones in `cache/repos` can use `--filter=blob:none` partial clone;
  `mine.py` needs full history metadata but few blobs, and `curate.py`
  faults in blobs on demand.
- `lines_changed` counts insertions + deletions in the *source file's*
  diff only (test-file churn doesn't count against `--max-lines`).
- Curation throughput matters more than polish: `review` should render a
  candidate in one screenful where possible. Span entry should accept
  compact syntax (`174`, `174-180`, `parser.py:174-180` for multi-file
  cases) with the default pre-filled.
- Checksum format: `sha256:<hex>` over raw file bytes at `parent_sha`.

## Open Questions

- [ ] Compose the actual `repos.txt` (~10–20 repos). Criteria above;
      sanity-check candidate volume before curation starts.
- [ ] Detectability rubric wording + bug-type taxonomy examples for
      `CURATION.md` (draft at curation start, before the first verdict).
- [ ] Whether `--max-lines 15` is the right strictness — tune by candidate
      volume, never by relaxing the human rubric.
- [ ] **[DECISION NEEDED — Phase 2, deferred 2026-06-10]** Novel-pointer
      adjudication policy: full blinded human adjudication of every
      out-of-span pointer vs. capped claims per review + exploratory
      precision framing. Determines both the precision metric's status
      (review finding #3) and Scott's collection-phase workload.

## Changelog

**1.1 (2026-06-10)** — revisions from the GPT-5.5 methodology review
(`reviews/specs/corpus-2026-06-10-gpt-5.5.md`) and the power simulation:

- Answer key changed from fix hunks to curator-recorded bug-location
  spans; fix hunks demoted to evidence/default (finding #2, blocking).
- Bug-type tag added at curation for stratified reporting (findings
  #1/#7); claims scoped to the mined population.
- SHA-256 checksums committed per file; fetch verifies checksum + diff
  round-trip (finding #16; reverses the v1.0 deferral).
- Committer date drives the mining window; author, committer, and mining
  dates all recorded (findings #9, #13).
- Subject regex broadened; near-miss yield audit added (finding #12).
- Skip semantics made explicit: writes nothing (finding #14).
- ID assignment made append-only with immutability check (finding #15).
- Repositioned as the mined arm of a two-arm corpus; target stays 30–50
  with the factory arm carrying scale (power simulation; finding #10).
- Single-curator mitigation stated as full disclosure (finding #8).
- Novel-pointer adjudication recorded as an explicit open decision
  (finding #3).

**1.0 (2026-06-10)** — initial draft.

## References

- `docs/PLAN.md` — authoritative design; Corpus section and Phases.
- `reviews/specs/corpus-2026-06-10-gpt-5.5.md` — methodology review
  driving v1.1.
- `analysis/power_sim.py`, `analysis/power_sim_results.json` — corpus
  sizing rationale.
- `specs/proposed/bug-factory-pilot.md` — the factory arm (feature_002).
- `CLAUDE.md` — hard constraints (standalone, pinned, JSONL).
