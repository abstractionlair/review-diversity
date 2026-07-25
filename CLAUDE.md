# Review Diversity

Experiment + blog post: do diverse multi-model review panels beat
compute-matched self-ensembles (H2), and do weaker models review better when
asked to point without explaining (H3)? (H1: author≠reviewer independence —
numbering per README/PLAN.)

Read `docs/PLAN.md` first — it is the authoritative design. Current phase
and next actions live there until a status file is warranted.

## Hard constraints

- **Standalone and public.** Nothing in this repo may depend on claude-hub,
  llm-dispatch, Postgres, or any local infrastructure. A reader with one
  API key must be able to rerun everything. Local infra may drive runs from
  outside; repo code stays clean.
- **Everything pinned.** Versioned model IDs, prompts as committed files,
  temperatures, corpus commit SHAs. Non-agentic: file content inlined into
  prompts, byte-identical input per condition.
- **Results as committed JSONL.** No SQLite. Local analysis copies may
  mirror to claude_hub Postgres, but that tooling lives outside this repo.

## Workflow

Research-adapted dev-workflow (see `.workflow/config.json` notes). Each
phase in PLAN.md gets a spec before code, then one pass from approved spec
to tested implementation — no separately gated skeleton/tests stages, but
TDD is mandatory for the data-integrity path (mine filters, fetch
verification, scoring). Spec review is *methodology* review: the external
reviewer referees the eventual blog post's claims, not spec formatting.
The pilot (PLAN.md phase 3) is the real gate before full collection.
