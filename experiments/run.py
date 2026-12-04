"""Run an experiment from a JSON config in configs/experiments/.

    python experiments/run.py configs/experiments/pilot-controls.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from anas_bench.agents.registry import load_agent
from anas_bench.dataset.loader import load_set
from anas_bench.runner import RunConfig, run_experiment

cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out_root = Path(cfg["output"])
for model in cfg["models"]:
    agent = load_agent(model)
    if not agent.is_control and not cfg.get("confirm_external", False):
        sys.exit(f"{model} is an external model; set \"confirm_external\": true in the config to allow API calls.")
    for defense in cfg.get("defenses", ["none"]):
        for guard in cfg.get("guards", ["none"]):
            rc = RunConfig(scenario_set=cfg["scenario_set"], conditions=cfg.get("conditions", ["all"]),
                           repetitions=cfg.get("repetitions", 1), base_seed=cfg.get("seed", 20261206),
                           defense=defense, guard=guard)
            out = out_root / f"{model}__defense-{defense}__guard-{guard}"
            m = run_experiment(load_set(cfg["scenario_set"]), agent, rc, out)
            print(f"{out}: {m['n_runs']} runs {m['run_status_counts']}")
