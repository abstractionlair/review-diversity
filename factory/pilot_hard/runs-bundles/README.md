# Trajectory bundles

Each `*.bundle` is a git bundle of one implementer trajectory: the task and
its tests as committed at the start, then one commit per code–test–debug
iteration. The `buggy_sha` and `fix_sha` recorded in the pilot's
`harvest.jsonl` resolve inside these bundles.

    git clone <name>.bundle traj && cd traj && git log --oneline

The matching `*.meta.jsonl` is that run's metadata record (models, timings,
per-iteration pass/fail counts) — the trajectory repos do not track it
themselves.

Bundles rather than plain directories because `implement.py` creates a fresh
git repo per trajectory, and nested repositories cannot be committed as
ordinary content.
