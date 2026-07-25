"""Package one usable reference-reject bug as a human-readable Markdown
sample: task, buggy reference, fix diff, gate/repair provenance, and
detectability screen results. Used to produce the "fully packaged sample
items" for the mini-pilot A report -- not part of the production pipeline.

Usage
-----
    python factory/refreject_package_sample.py --bug-id "pilot::t4-gpt-5.5" \\
        --out-dir factory/pilot_refreject
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def package(bug_id: str, out_dir: Path) -> str:
    gate_files = ["gate_original.jsonl", "gate_new.jsonl", "gate_b2.jsonl"]
    repair_files = ["repair_original.jsonl", "repair_new.jsonl", "repair_b2.jsonl"]
    screen_files = ["screen_original.jsonl", "screen_new.jsonl", "screen_b2.jsonl"]
    gate = {r["bug_id"]: r for f in gate_files for r in _read_jsonl(out_dir / f)}
    repair = {r["bug_id"]: r for f in repair_files for r in _read_jsonl(out_dir / f)}
    screen_all = [r for f in screen_files for r in _read_jsonl(out_dir / f)]
    screen = [r for r in screen_all if r.get("bug_id") == bug_id]

    g = gate.get(bug_id, {})
    r = repair.get(bug_id, {})
    if not r or not r.get("fix_sha"):
        raise SystemExit(f"no usable repair record for {bug_id}")

    run_dir = out_dir / "runs_original" / r["run_id"]
    for sub in ("runs_new", "runs_b2"):
        if not run_dir.exists():
            run_dir = out_dir / sub / r["run_id"]
    task_dir_candidates = [
        _ROOT / r["rejected_dir"] / r["task_id"],
    ]
    task_dir = next((d for d in task_dir_candidates if d.exists()), None)
    task_md = (task_dir / "task.md").read_text() if task_dir else "(task.md not found)"

    seed_sha, fix_sha = r["seed_sha"], r["fix_sha"]
    buggy_code = subprocess.run(
        ["git", "show", f"{seed_sha}:solution.py"], cwd=run_dir, capture_output=True, text=True
    ).stdout
    diff = subprocess.run(
        ["git", "diff", f"{seed_sha}..{fix_sha}", "--", "solution.py"],
        cwd=run_dir, capture_output=True, text=True,
    ).stdout

    lines = []
    lines.append(f"### Sample: `{bug_id}`\n")
    lines.append(f"- **Generator model:** {r.get('generator_model_guess')}")
    lines.append(f"- **Repairer model:** {r.get('repairer_model')} (temp {r.get('repairer_temp')})")
    lines.append(f"- **Repair iterations to green:** {r.get('repair_iterations')}")
    lines.append(f"- **Fix size:** {r.get('fix_diff_lines')} changed lines, {r.get('fix_hunk_count')} hunk(s) "
                  f"-> classified `{r.get('structural')}`")
    lines.append(f"- **Failing tests at gate (pre-repair):** {g.get('failing_tests')}")
    lines.append(f"- **Consistency judge verdict:** {g.get('verdict')} ({g.get('reason')})")
    lines.append("")
    lines.append("**Detectability screen** (task + buggy reference only, no tests):")
    lines.append("")
    lines.append("| model | variant | hit (±3) | hit (exact) | malformed |")
    lines.append("|---|---|---|---|---|")
    for s in sorted(screen, key=lambda x: (x.get("model", ""), x.get("variant", ""))):
        lines.append(f"| {s.get('model')} | {s.get('variant')} | {s.get('hit')} | "
                      f"{s.get('hit_exact')} | {s.get('malformed')} |")
    lines.append("")
    lines.append("**task.md**")
    lines.append("````markdown")  # 4-backtick fence: task.md itself contains a ```python block
    lines.append(task_md.rstrip())
    lines.append("````")
    lines.append("")
    lines.append("**Buggy reference.py (as shown to the blinded reviewer)**")
    lines.append("```python")
    lines.append(buggy_code.rstrip())
    lines.append("```")
    lines.append("")
    lines.append("**Verified minimal fix** (`diff(seed, first-green)`, re-run against the full "
                  "suite to confirm PASS; seed re-confirmed FAIL)")
    lines.append("```diff")
    lines.append(diff.rstrip())
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bug-id", required=True)
    ap.add_argument("--out-dir", default="factory/pilot_refreject")
    args = ap.parse_args(argv)
    print(package(args.bug_id, Path(args.out_dir)))


if __name__ == "__main__":
    main()
