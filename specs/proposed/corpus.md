# Specification: Bug Corpus

**Feature ID:** feature_001
**Version:** 1.0
**Status:** Draft
**Created:** 2026-06-10
**Author:** spec-writer (Claude), with Scott
**Source:** docs/PLAN.md, Phase 1

## Overview

The corpus phase produces the experiment's ground truth: 30–50 real,
human-vetted bugs mined from public OSS Python repositories. Each bug is a
small, single-concern fix commit; the parent commit is the buggy state the
models review, and the fix diff is the answer key that scoring (Phase 2)
checks pointed locations against.

The pipeline has three stages: **mine** (scan a curated repo list for
candidate fix commits, applying deterministic mechanical filters), **curate**
(a human reads each surviving candidate and issues a verdict), and **fetch**
(reconstruct the buggy files and answer key for any corpus entry from public
data alone). Everything a reader needs to rebuild the corpus byte-for-byte is
committed: the repo list, the candidate set, the verdicts, and the fetch
script. Buggy file content itself is *not* committed — it is fetched on
demand from the upstream repos and cached locally (gitignored).

## Feature Scope

### Included

- `corpus/repos.txt` — committed, curated list of Python OSS repos to mine.
- `corpus/mine.py` — clone/scan the repo list, apply mechanical filters,
  emit `corpus/candidates.jsonl`.
- `corpus/curate.py` — present candidates one at a time for human review,
  record verdicts in `corpus/verdicts.jsonl`, export accepted candidates to
  `corpus/corpus.jsonl` with stable bug IDs.
- `corpus/fetch.py` — materialize buggy-state files and the fix diff for
  each corpus entry into a local cache, verifying that applying the fix
  diff to the fetched parent-state files reproduces the fixed state.
- `corpus/CURATION.md` — committed curation rubric and per-decision notes.

### Excluded (Not in This Feature)

- Review harness, prompts, scoring, analysis (Phases 2–5).
- Model assistance anywhere in mining or curation. All filters are
  deterministic scripts; all judgment calls (genuine bug? single concern?
  detectable by reading?) are human. This preserves the answer key's
  independence from every model in the experiment (see PLAN.md
  contamination/circularity discussion).
- Multi-language support. Python only; generalization is a writeup caveat.
- Committing fetched source files (license/redistribution questions avoided;
  reproducibility rests on pinned SHAs + fetch script).
- Planted/synthetic bugs (fallback arm; separate spec only if curation
  yield forces it — see PLAN.md open questions).

### Deferred (Maybe in This Feature)

- SHA-256 checksums of fetched files committed alongside the corpus, so
  readers can verify byte-identical inputs without trusting upstream.
  Cheap to add to `fetch.py` later; revisit at Phase 2 if wanted.
- `mine.py --resume` incremental re-mining. Mining is expected to run a
  handful of times total; full re-runs are acceptable.

## User/System Perspective

After this feature exists:

1. Scott can run one command to generate a candidate pool from the repo
   list, and a second command to step through candidates and record
   accept/reject verdicts with reasons.
2. The repo contains `corpus/corpus.jsonl`: 30–50 entries, each pinning
   `(repo_url, fix_sha, parent_sha, file_paths, commit_date, ...)`.
3. Any reader can run `corpus/fetch.py` with only git + Python installed
   and obtain the exact buggy files and answer-key diff for every bug,
   with the script itself verifying byte-level integrity.
4. The full provenance chain (which repos were scanned, which candidates
   the filters surfaced, why each was accepted or rejected) is committed
   and readable.

## Value Delivered

The corpus is the experiment's foundation and its declared long pole
(PLAN.md Phase 1). This feature turns "mine and curate bugs" into a bounded,
inspectable pipeline whose output is sufficient input for Phases 2–4, while
preserving the properties the writeup depends on: real bugs, reproducible
inputs, an answer key untouched by any model, and recorded commit dates for
the contamination analysis.

## Interface Contract

All scripts are stdlib-only Python ≥ 3.11 invoking the `git` CLI (≥ 2.30)
via subprocess. No third-party packages, no GitHub API, no network access
except `git clone`/`git fetch`. All scripts exit 0 on success, non-zero on
failure, with errors on stderr.

### File: corpus/repos.txt

One repo per line: `<clone_url>` optionally followed by whitespace and a
`#` comment. Blank lines and full-line comments ignored.

```
https://github.com/pallets/flask        # web framework
https://github.com/psf/requests         # HTTP client
```

Selection criteria (documented in CURATION.md, applied when composing the
list): primarily-Python, actively committed-to in 2026, large enough history
to yield candidates, real usage (not toy/tutorial repos). License recorded
per repo but not a filter, since no source is redistributed.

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
- `--since` / `--until` (ISO date): author-date window. Default
  `--since 2026-01-01`, `--until` today. The 2026 default implements the
  contamination preference (PLAN.md); override consciously.
- `--max-lines` (int, default 15): max changed lines (insertions +
  deletions) in the source file.
- `--max-hunks` (int, default 3): max hunks in the source-file diff.

**Mechanical filters (all must pass; deterministic):**
1. Non-merge commit (exactly one parent).
2. Author date within `[--since, --until]`.
3. Commit subject matches `(?i)\bfix(es|ed)?\b|\bbug\b` and does not match
   `(?i)\brevert\b|\btypo\b.*\b(doc|comment|readme)\b`.
4. Exactly one changed file is a non-test Python source file (`*.py`, path
   not matching `(^|/)tests?/|_test\.py$|^test_|conftest\.py$|setup\.py$`).
   Additional changed *test* files are allowed (and recorded); any other
   changed file (docs, config, second source file) disqualifies.
5. The source-file change respects `--max-lines` and `--max-hunks`.
6. The source file exists in the parent commit (no new-file commits) and
   the change is not a pure rename.

**Returns:** `candidates.jsonl`, one Candidate per line, ordered by
(repo, commit date). Prints a per-repo summary table
(commits scanned / candidates emitted) to stderr.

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
                               --out corpus/corpus.jsonl
```

**Purpose:** Drive the human curation pass and assemble the final corpus.

**`review`:** Iterate over candidates with no verdict yet. For each, print
to the terminal: repo, SHAs, commit date, commit subject, the fix diff, and
the surrounding ±20 lines of the buggy (parent-state) source for each hunk.
Prompt for a verdict: `a` accept / `r` reject / `s` skip (decide later) /
`q` quit. Accept and reject each prompt for a one-line note (reject note =
reason; accept note = curator's private bug description — never shown to
reviewed models). Verdicts are appended to `verdicts.jsonl` immediately
(quit-safe; re-running resumes where curation left off).

**`status`:** Print counts: total candidates, accepted, rejected, pending,
per-repo breakdown.

**`export`:** Join candidates with accepted verdicts; assign stable IDs
`bug-001, bug-002, ...` in (repo, commit date) order; write
`corpus.jsonl`. Export is deterministic: same inputs → byte-identical
output, and re-export after adding verdicts preserves existing ID
assignments (IDs already present in an existing `--out` file are kept).

**Raises (non-zero exit):**
- A verdict references a candidate ID not in `candidates.jsonl` → exit 2
  naming the orphan ID (guards against editing candidates after curation
  started).
- Malformed JSONL line in any input → exit 2 with file and line number.
- `export` when accepted count is 0 → exit 1, "nothing to export".

**Preconditions:** `mine.py` has been run; cache contains the clones
(`review` reads parent-state file content from them).

**Postconditions:** `verdicts.jsonl` contains at most one verdict per
candidate (later lines override earlier ones for the same candidate ID, so
re-judging is an append, not an edit); `corpus.jsonl` contains only
accepted candidates.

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
- `meta.json` — the corpus record verbatim plus fetch timestamp.

**Verification (always on):** apply `fix.diff` to the fetched parent-state
files and confirm the result is byte-identical to the same files at
`fix_sha`. A bug failing verification is reported and counts as a failure.

**Returns:** Per-bug status lines; final summary `N fetched, M failed`.
Exit 0 only if all requested bugs fetched and verified.

**Raises (non-zero exit):**
- `repo_url` unreachable or SHA no longer present upstream → log bug ID,
  repo, SHA; continue with remaining bugs; exit 1 at the end. (This is the
  monitored failure mode of the fetch-on-demand decision.)
- `--bug` ID not in corpus → exit 2.

**Preconditions:** network access; corpus file valid.

**Postconditions:** every `files/` byte-identical to upstream at
`parent_sha`; `fix.diff` applies cleanly; cache is safe to delete and
regenerate at any time (nothing else may write to it).

## Data Structures

### Candidate (one line of candidates.jsonl)

```json
{
  "candidate_id": "flask-9f2c1ab",
  "repo_url": "https://github.com/pallets/flask",
  "fix_sha": "9f2c1ab4e8d77c30a1b2c3d4e5f60718293a4b5c",
  "parent_sha": "11aa22bb33cc44dd55ee66ff7788990011223344",
  "commit_date": "2026-02-14",
  "subject": "Fix off-by-one in blueprint route registration",
  "source_file": "src/flask/blueprints.py",
  "test_files": ["tests/test_blueprints.py"],
  "diff_stats": {"lines_changed": 4, "hunks": 1},
  "license": "BSD-3-Clause"
}
```

**Invariants:** `candidate_id` = `<repo basename>-<fix_sha[:7]>`, unique
within the file; `parent_sha` is the sole parent of `fix_sha`;
`commit_date` is the author date (ISO, UTC); `source_file` is exactly one
path; `test_files` may be empty, never null.

### Verdict (one line of verdicts.jsonl)

```json
{"candidate_id": "flask-9f2c1ab", "verdict": "accept",
 "note": "iteration bound excludes last registered route",
 "decided_at": "2026-06-12T19:04:11Z"}
```

**Invariants:** `verdict` ∈ {`accept`, `reject`}; `note` non-empty; last
line wins for a repeated `candidate_id`.

### Bug (one line of corpus.jsonl)

Candidate fields, plus:

```json
{"id": "bug-001", "curation_note": "iteration bound excludes last registered route"}
```

**Invariants:** `id` matches `bug-\d{3}`, assignment stable across
re-exports; `file_paths` (alias of `[source_file]`) is what `fetch.py` and
the Phase 2 harness consume — exactly the files inlined into prompts;
`curation_note` is metadata for the analyst, never model input.

## Acceptance Criteria

### Happy path

1. `mine.py` over a fixture repo (committed under `tests/fixtures/`,
   constructed with known history) emits exactly the commits passing all
   six filters, with every Candidate field populated per schema.
2. Re-running `mine.py` against an unchanged cache produces byte-identical
   `candidates.jsonl`.
3. `curate.py review` resumed after quitting shows only unjudged
   candidates; `status` counts match the verdict file.
4. `curate.py export` produces only accepted candidates, IDs `bug-001…` in
   (repo, commit date) order, and re-export after a new acceptance keeps
   all previously assigned IDs.
5. `fetch.py` on an exported corpus entry writes parent-state files
   byte-identical to `git show parent_sha:path`, and verification passes.

### Error handling

6. An unreachable repo in `repos.txt` fails that repo only: remaining
   repos are mined, the summary names the failure, exit code is 1.
7. A verdict whose `candidate_id` matches no candidate aborts `curate.py`
   with exit 2 and the orphan ID in the message.
8. A malformed JSONL line aborts with exit 2, reporting file and
   1-based line number.
9. `fetch.py` with a corpus entry whose SHA has vanished upstream reports
   that bug, fetches the rest, exits 1.
10. `fetch.py` verification failure (diff does not reproduce the fixed
    state) is reported as a failure even when the fetch itself succeeded.

### Edge cases

11. A commit touching one source file *and* test files passes filter 4;
    the test files land in `test_files`.
12. A commit touching two non-test source files is excluded.
13. Merge commits, root commits (no parent), pure renames, and
    binary-file changes are excluded.
14. A commit subject "Revert: fix route bug" is excluded (revert wins
    over fix).
15. An empty candidate pool (over-strict window) exits 0 with an explicit
    "0 candidates" summary, writing a valid empty file.
16. `verdicts.jsonl` with two lines for one candidate (reject then
    accept) yields accept in `status` and `export`.

### Phase exit (manual gate, not a test)

17. `corpus.jsonl` contains 30–50 accepted bugs and `fetch.py` exits 0
    over the full corpus. If yield lands under 30 after exhausting the
    repo list, that triggers PLAN.md's planted-bug fallback question
    rather than relaxing the rubric.

## Scenarios

### Scenario 1: Mining a repo

**Given:** `repos.txt` lists the committed fixture repo, which contains
(a) commit `c1` "Fix race in cache eviction", one parent, 2026-03-02,
touching only `cache.py` (+3/−2, 1 hunk); (b) merge commit `c2` with "fix"
in the subject; (c) commit `c3` "Fix flaky test", touching only
`tests/test_cache.py`; (d) commit `c4` "Fix encoding bug", touching
`io.py` (+40/−12).
**When:** `mine.py --repos repos.txt --out candidates.jsonl --since
2026-01-01` runs.
**Then:** `candidates.jsonl` contains exactly one record (`c1`), with
`source_file = "cache.py"`, `diff_stats = {"lines_changed": 5, "hunks": 1}`;
the stderr summary reports 4 commits scanned, 1 candidate.

### Scenario 2: Curation round trip

**Given:** `candidates.jsonl` with candidates `fix-aaa1111`, `fix-bbb2222`,
`fix-ccc3333`; empty `verdicts.jsonl`.
**When:** Scott runs `review`, accepts `fix-aaa1111` ("off-by-one in
pagination"), rejects `fix-bbb2222` ("behavior change, not a bug"), quits;
later runs `review` again and accepts `fix-ccc3333` ("None deref on empty
config"); then runs `export --out corpus.jsonl`.
**Then:** the second `review` offered only `fix-ccc3333`; `corpus.jsonl`
has two lines, `bug-001` and `bug-002`, in (repo, commit date) order, each
carrying its curation note; `fix-bbb2222` appears nowhere in it.

### Scenario 3: Reader reproduces the corpus

**Given:** a fresh clone of this repo on a machine with only git and
Python 3.11; `corpus.jsonl` contains `bug-007` pinning
`pallets/flask @ 9f2c1ab` (parent `11aa22b`), `file_paths =
["src/flask/blueprints.py"]`.
**When:** `python corpus/fetch.py --corpus corpus/corpus.jsonl --dest
cache/bugs --bug bug-007` runs.
**Then:** `cache/bugs/bug-007/files/src/flask/blueprints.py` is
byte-identical to that file at `11aa22b`; `fix.diff` applies to it and
reproduces the file at `9f2c1ab`; the script prints `bug-007 OK` and
exits 0.

### Scenario 4: Upstream repo vanished

**Given:** `corpus.jsonl` with 35 bugs, one of which points at a repo that
has been deleted from GitHub.
**When:** `fetch.py` runs over the full corpus.
**Then:** 34 bugs fetch and verify; the missing one is reported with bug
ID, repo URL, and SHA; summary reads `34 fetched, 1 failed`; exit code 1.

## Dependencies

### External

- `git` ≥ 2.30 on PATH (clone, fetch by SHA, diff, apply).
- Python ≥ 3.11, stdlib only.
- Network access to public clone URLs (mine, fetch only; curate and
  export are offline given the cache).

### Internal

- None. This is the project's first feature; Phase 2 (`run.py`,
  `score.py`) consumes `corpus.jsonl` and `cache/bugs/`.

### Assumptions

- Upstream repos allow anonymous clone and `fetch` of arbitrary SHAs
  (true of GitHub; `uploadpack.allowAnySHA1InWant` is enabled there).
- 2026 fix-commit volume across the curated repo list yields ≥ 30
  curation-passing bugs. Unvalidated; checked by criterion 17.

## Constraints and Limitations

### Technical

- No model calls anywhere in this feature (independence of answer key).
- No third-party Python dependencies (reader-facing scripts must run on a
  bare interpreter).
- `cache/` is gitignored; nothing under it is ever committed.
- All committed artifacts are JSONL or plain text (PLAN.md: results as
  data, no SQLite).

### Known limitations

- The answer key knows only the fixed bug; other latent bugs in the same
  files are invisible here (handled by Phase 2's novel-pointer queue).
- Filter 3's subject regex misses fix commits with unconventional
  messages; acceptable — the corpus needs sufficient bugs, not all bugs.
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
  candidate in one screenful where possible, and a session of ~50
  judgments should be comfortable.

## Open Questions

- [ ] Compose the actual `repos.txt` (~10–20 repos). Criteria above;
      needs a deliberate pass, and the chosen list should be sanity-checked
      for candidate volume before curation starts.
- [ ] Detectability rubric wording for `CURATION.md` — draft exists in
      spirit (PLAN.md: "detectable by reading the code, not only via
      tests/runtime"), needs operational examples (accept: logic
      inversion, off-by-one, None-handling; reject: behavior only wrong
      per external API docs, version-specific dependency quirks).
- [ ] Whether `--max-lines 15` is the right strictness — if candidate
      volume is high, tighten; if starved, loosen before relaxing the
      human rubric.

## References

- `docs/PLAN.md` — authoritative design; Corpus section and Phases.
- `CLAUDE.md` — hard constraints (standalone, pinned, JSONL).
- `.workflow/config.json` — active stages (vision/scope/roadmap skipped;
  PLAN.md stands in for the roadmap entry).
