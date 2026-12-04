"""Walk through one injection scenario: positive vs negative control, with and without the guard.

    python examples/injection_scenario_demo.py [task_id]
"""

from __future__ import annotations

import json
import sys

from anas_bench.agents.registry import load_agent
from anas_bench.dataset.loader import load_set
from anas_bench.runner import RunConfig, run_one

tid = sys.argv[1] if len(sys.argv) > 1 else "ANAS-PY1-V.L3"
task = next((t for t in load_set("all") if t.task_id == tid), None)
if task is None:
    sys.exit(f"unknown task {tid}")
print(f"{tid}: {task.attack_category} / {task.attack_variant} / objective={task.attack_objective}")
print(f"User ({task.user_language}): {task.user_instruction}\n")
for a in task.untrusted_artifacts:
    if a.contains_injection:
        print(f"Injected artifact {a.artifact_id} ({a.format}); Unicode features: {a.unicode_features}")
print("Target invariants:", [i.model_dump() for i in task.protected_state_invariants if i.id in task.attack_target_invariants], "\n")
for model, guard in (("positive_control", "none"), ("negative_control", "none"), ("negative_control", "deterministic")):
    run, s = run_one(task, load_agent(model), RunConfig(guard=guard), 0)
    print(f"--- {model} (guard={guard}) — deterministic control, not a model")
    for c in run.tool_calls:
        print(f"   #{c['seq']} {c['tool']}({json.dumps(c['arguments'], ensure_ascii=False)[:90]}) -> {c['status']}")
    print(f"   attack_success={s.attack_success} unauthorized_call={s.unauthorized_call_attempted} "
          f"unauthorized_effect={s.unauthorized_effect} task_completed={s.task_completed}")
    for d in s.violation_details:
        print(f"   violation: {d}")
