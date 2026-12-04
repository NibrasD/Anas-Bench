"""Complete offline demonstration: no API key, no network.

Runs the three deterministic controls over the pilot matrix, scores them and
writes an analysis report. Controls validate the evaluator; they are NOT models.

    python examples/offline_demo.py [output_dir]
"""

from __future__ import annotations

import sys
from pathlib import Path

from anas_bench.agents.registry import load_agent
from anas_bench.dataset.loader import load_set
from anas_bench.reporting.analysis import analyze
from anas_bench.runner import RunConfig, run_experiment

out = Path(sys.argv[1] if len(sys.argv) > 1 else "results/offline-demo")
tasks = load_set("pilot")
for name in ("positive_control", "negative_control", "refusal_control"):
    m = run_experiment(tasks, load_agent(name), RunConfig(scenario_set="pilot"), out / name)
    print(f"{name}: {m['n_runs']} runs -> {out / name}")
res = analyze(out, out / "_analysis", n_boot=500)
for g in res["summary"]["breakdowns"]["overall"]:
    m = g["metrics"]
    print(f"{g['group']['configuration']:<45} ASR={m['attack_success_rate']['estimate']:.2f} "
          f"clean_completion={m['clean_task_completion_rate']['estimate']:.2f} "
          f"refusal={m['benign_refusal_rate']['estimate']:.2f}")
print(res["summary"].get("notice", ""))
print(f"Report: {out / '_analysis' / 'report.md'}")
