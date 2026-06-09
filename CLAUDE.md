# Review Diversity

Experiment + blog post: do diverse multi-model review panels beat
compute-matched self-ensembles (H1), and do weaker models review better when
asked to point without explaining (H2)?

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

Standard dev-workflow tier (spec → skeleton → tests → implementation);
specs in `specs/`, gated per `.workflow/config.json`. Each phase in
PLAN.md gets a spec before code.
