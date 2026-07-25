"""Build trajectories.jsonl — a per-run digest, committed as provenance in
place of runs/ (gitignored: each run dir is a nested git repo created by
implement.py, not committable as content). One line per run: outcome,
iteration count, per-iteration pass/fail counts + wall time, and token
usage, so the pilot's yield table and cost accounting can be reconstructed
without the raw nested repos.

Usage: python3 factory/pilot_algdepth/build_digest.py [runs_subdir] [out_file]
       (defaults: runs trajectories.jsonl)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
RUNS = HERE / (sys.argv[1] if len(sys.argv) > 1 else "runs")
OUT = HERE / (sys.argv[2] if len(sys.argv) > 2 else "trajectories.jsonl")


def main():
    rows = []
    for run_dir in sorted(RUNS.iterdir()):
        if not run_dir.is_dir():
            continue
        meta_path = run_dir / "meta.jsonl"
        if not meta_path.exists():
            continue
        iters, outcome = [], "unknown"
        for line in meta_path.read_text().splitlines():
            rec = json.loads(line)
            if "outcome" in rec and len(rec) == 1:
                outcome = rec["outcome"]
            elif "event" in rec:
                continue
            else:
                iters.append(rec)

        per_iter = []
        for r in iters:
            per_iter.append({
                "iteration": r.get("iteration"),
                "returncode": r.get("returncode"),
                "passed": r.get("passed_count"),
                "failed": r.get("failed_count"),
                "failed_tests": r.get("failed"),
                "timed_out": r.get("timed_out"),
                "wall_time": r.get("wall_time"),
                "model": r.get("model"),
                "temperature": r.get("temperature"),
                "isolated": r.get("isolated"),
            })

        prompt_tokens = completion_tokens = 0
        transcript_path = run_dir / "transcript.jsonl"
        if transcript_path.exists():
            for line in transcript_path.read_text().splitlines():
                if not line.strip():
                    continue
                rec = json.loads(line)
                prompt_tokens += rec.get("prompt_tokens") or 0
                completion_tokens += rec.get("completion_tokens") or 0

        rows.append({
            "run_id": run_dir.name,
            "outcome": outcome,
            "iterations": len(iters),
            "per_iter": per_iter,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        })

    with open(OUT, "w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    print(f"Wrote {len(rows)} run digests to {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
