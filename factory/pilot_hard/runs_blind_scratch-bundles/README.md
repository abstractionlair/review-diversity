# Trajectory bundles (`runs_blind_scratch`)

Each `*.bundle` is a git bundle of one implementer trajectory: the task
and its tests as committed at the start, then one commit per
code–test–debug iteration. `buggy_sha`/`fix_sha` values recorded in this
pilot's harvest/trajectory JSONL files resolve inside these bundles.

    git clone <name>.bundle traj && cd traj && git log --oneline

The matching `*.meta.jsonl` (where present) is that run's metadata record —
the trajectory repos do not track it themselves.

Bundles rather than plain directories because the pilot code creates a
fresh git repo per trajectory, and nested repositories cannot be committed
as ordinary content. To reconstruct the raw layout the pilot's metrics
scripts expect, clone every bundle into a sibling `runs_blind_scratch/` directory:

    mkdir -p ../runs_blind_scratch
    for b in *.bundle; do git clone "$b" "../runs_blind_scratch/${b%.bundle}"; done
