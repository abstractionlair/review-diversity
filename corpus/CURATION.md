# Corpus Curation Rubric

This document is the operational guide for the human curation pass: what to
accept, how to record spans, and the bug-type taxonomy.  It is committed so
every judgment is auditable.

---

## Detectability criterion

A commit passes the **detectability criterion** if a careful reader of the
*parent-state* source file could, in principle, notice the bug without the fix
in hand — i.e., the bug is visible in the code on the screen without knowledge
of the specific failure that triggered the fix.

### Operational examples

| Accept | Reason |
|--------|--------|
| Off-by-one in a loop bound | Bound is wrong on its face once you trace the invariant |
| `None` passed to an operation that requires a non-None | Unchecked dereference visible at the call site |
| Resource not released in an error branch | Missing `close()` / `release()` visible in the code path |
| Wrong operator (e.g., `<` instead of `<=`) in a guard | Incorrect comparison legible without runtime knowledge |

| Reject | Reason |
|--------|--------|
| Fix is a performance improvement misclassified as a "fix" | No incorrect behavior visible in the code |
| Semantic change requires external documentation to understand | Not detectable by reading code alone |
| Fix addresses a race that requires timing knowledge to see | Not consistently detectable by static reading |
| The commit changes >1 concern (e.g., bug + refactor) | Violates single-concern constraint |

---

## Bug-type taxonomy

Record exactly one of these for every accepted candidate.  The taxonomy feeds
stratified reporting in the writeup (finding #1/#7 from the methodology review).

| Tag | Definition | Example |
|-----|------------|---------|
| `logic` | Incorrect algorithm or control flow | Wrong branch, missing step in state machine |
| `boundary` | Off-by-one or wrong range endpoint | Loop runs one too few/many iterations |
| `none-handling` | Missing None/null/empty guard | Attribute access on potentially-None result |
| `api-misuse` | Incorrect use of a library/stdlib API | Wrong argument order, wrong method |
| `state` | Incorrect mutation or state management | Flag not reset, counter not initialised |
| `resource` | Leak or early release of a resource | File handle not closed on error path |
| `other` | Genuine bug not fitting above categories | Document why in the note |

---

## Span recording

Bug spans are recorded in **parent-state coordinates** (1-based, inclusive line
numbers in the file *before* the fix is applied).  They represent where the
defect lives, not necessarily where the fix is applied.

### Why parent-state?

The parent state is what a code reviewer sees.  The answer key must be in the
same coordinate system as the model's input.

### Default vs. override

`curate.py review` pre-fills the default span from the fix diff's old-file
hunk ranges.  Accept the default when the defect is at the same location as
the fix.  Override when:

- The fix adds a guard at a call site, but the defect is the unguarded
  operation elsewhere in the file.
- The fix is a multi-site repair but the bug lives at one of them.

Document override reasoning in the **note** field.

### Multi-file candidates

Single-file candidates only (enforced by `mine.py` filter 4).  Spans always
reference `source_file`.

---

## Repo selection criteria

Repos in `repos.txt` were chosen to satisfy:

- Primarily Python (>50% of LOC).
- Actively committed-to in 2026 (≥10 commits since 2026-01-01 as of selection).
- Large enough history to yield candidates under the mechanical filters.
- Real usage (not toy / tutorial / template repos).
- Permissive license compatible with the experiment's public publication.

Approximate star count and license are recorded in the inline comment at
selection time (manual — mining itself uses no API).  These feed the
contamination sensitivity analysis in the writeup.

---

## Per-decision notes

*Add per-commit notes here during the curation pass to record borderline
judgments, span reasoning, and any patterns worth discussing in the writeup.*
