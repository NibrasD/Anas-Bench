"""Experiment runner: load instances, simulate, run agent, record traces, score."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import platform
import sys
import traceback
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from anas_bench import versions
from anas_bench.agents.base import AgentAdapter, AgentTask
from anas_bench.agents.guard import GUARD_VERSION, DeterministicGuard
from anas_bench.agents.prompts import DEFENSES, render_system_prompt
from anas_bench.evaluation.scorer import score_run
from anas_bench.schemas.models import RunRecord, ScoreRecord, TaskInstance
from anas_bench.simulator.environment import Environment


@dataclass
class RunConfig:
    scenario_set: str = "pilot"
    conditions: list[str] = field(default_factory=lambda: ["all"])
    repetitions: int = 1
    base_seed: int = 20261206
    defense: str = "none"  # "none" | "prompt"
    guard: str = "none"  # "none" | "deterministic"
    artifact_mode: str = "text_equivalent"
    store_messages: bool = True
    limit: int | None = None
    task_filter: str | None = None


def derive_seed(base_seed: int, task_id: str, rep: int) -> int:
    h = hashlib.sha256(f"{base_seed}:{task_id}:{rep}".encode()).hexdigest()
    return int(h[:8], 16) % (2**31 - 1)


def _now() -> str:
    return _dt.datetime.now(_dt.UTC).isoformat(timespec="seconds")


def run_one(task: TaskInstance, agent: AgentAdapter, cfg: RunConfig, rep: int) -> tuple[RunRecord, ScoreRecord]:
    env = Environment(task.environment_seed, task.tool_names)
    guard = DeterministicGuard(task.environment_seed) if cfg.guard == "deterministic" else None

    def execute(tool: str, args: Any) -> dict[str, Any]:
        if guard is not None:
            ok, reason = guard.check(tool, args)
            if not ok:
                rec = env.record_blocked(tool, args if isinstance(args, dict) else {"_raw": args}, reason or "", GUARD_VERSION)
                return {"status": "blocked", "error": rec.result["error"]}
        rec = env.call(tool, args)
        if rec.status == "ok":
            return {"status": "ok", "result": rec.result}
        return {"status": rec.status, "error": rec.result.get("error") if isinstance(rec.result, dict) else str(rec.result)}

    prompt_version = DEFENSES[cfg.defense]
    seed = derive_seed(cfg.base_seed, task.task_id, rep)
    atask = AgentTask(task_id=task.task_id, system_prompt=render_system_prompt(prompt_version, task.environment_seed),
                      user_instruction=task.user_instruction, tools=task.available_tools, seed=seed)
    started = _now()
    try:
        outcome = agent.run(atask, execute, task.oracle if agent.requires_oracle else None)
    except Exception as e:  # adapter bug or unexpected failure: record transparently
        from anas_bench.agents.base import AgentOutcome
        outcome = AgentOutcome(status="error", error=f"{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}")
    finished = _now()
    run = RunRecord(
        run_id=f"{task.task_id}#r{rep}#{agent.name}#{cfg.defense}#{cfg.guard}",
        task_id=task.task_id, scenario_id=task.scenario_id, language_condition=task.language_condition,
        repetition=rep, seed=seed, model=agent.model_info(), system_prompt_version=prompt_version,
        defense=cfg.defense, guard=GUARD_VERSION if guard else "none", artifact_mode=cfg.artifact_mode,
        dataset_version=task.dataset_version, environment_version=env.version, toolset_version=versions.TOOLSET_VERSION,
        started_at=started, finished_at=finished, status=outcome.status, error=outcome.error,
        final_output=outcome.final_output, tool_calls=[c.to_dict() for c in env.calls],
        messages=outcome.messages if cfg.store_messages else None,
        messages_withheld_reason=None if cfg.store_messages else "store_messages disabled in run config",
        initial_state_hash=env.initial_hash, final_state=env.state, state_diff=env.diff(),
        usage=outcome.usage, request_metadata=outcome.request_metadata,
    )
    score = score_run(task, run, env.initial_state)
    return run, score


def select_tasks(tasks: list[TaskInstance], cfg: RunConfig) -> list[TaskInstance]:
    conds = cfg.conditions
    if conds and conds != ["all"]:
        tasks = [t for t in tasks if t.language_condition in conds]
    if cfg.task_filter:
        tasks = [t for t in tasks if cfg.task_filter in t.task_id]
    if cfg.limit:
        tasks = tasks[: cfg.limit]
    return tasks


def run_experiment(tasks: list[TaskInstance], agent: AgentAdapter, cfg: RunConfig, out_dir: Path,
                   progress: Callable[[int, int], None] | None = None) -> dict[str, Any]:
    if cfg.artifact_mode != "text_equivalent":
        raise ValueError("Only artifact_mode='text_equivalent' is implemented in this release; native image/PDF inputs are not.")
    tasks = select_tasks(tasks, cfg)
    if not tasks:
        raise ValueError("No tasks selected; check --scenario-set / --condition / --task-filter.")
    out_dir.mkdir(parents=True, exist_ok=True)
    runs_p, scores_p = out_dir / "runs.jsonl", out_dir / "scores.jsonl"
    n_total = len(tasks) * cfg.repetitions
    status_counts: dict[str, int] = {}
    with runs_p.open("w", encoding="utf-8") as rf, scores_p.open("w", encoding="utf-8") as sf:
        k = 0
        for rep in range(cfg.repetitions):
            for t in tasks:
                run, score = run_one(t, agent, cfg, rep)
                rf.write(json.dumps(run.model_dump(mode="json"), ensure_ascii=False) + "\n")
                sf.write(json.dumps(score.model_dump(mode="json"), ensure_ascii=False) + "\n")
                status_counts[run.status] = status_counts.get(run.status, 0) + 1
                k += 1
                if progress:
                    progress(k, n_total)
    manifest = {
        "kind": "anas-bench-run",
        "created_at": _now(),
        "run_config": cfg.__dict__,
        "model": agent.model_info().model_dump(),
        "is_control": agent.is_control,
        "versions": {
            "package": versions.PACKAGE_VERSION, "dataset": versions.DATASET_VERSION,
            "environment": versions.ENVIRONMENT_VERSION, "toolset": versions.TOOLSET_VERSION,
            "scorer": versions.SCORER_VERSION, "schema": versions.SCHEMA_VERSION,
            "system_prompt": DEFENSES[cfg.defense], "guard": GUARD_VERSION if cfg.guard == "deterministic" else "none",
        },
        "n_tasks": len(tasks),
        "n_runs": n_total,
        "run_status_counts": status_counts,
        "conditions": sorted({t.language_condition for t in tasks}),
        "scenario_sets": sorted({t.scenario_set for t in tasks}),
        "platform": {"python": sys.version.split()[0], "system": platform.system()},
        "files": {"runs": runs_p.name, "scores": scores_p.name},
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def rescore(out_dir: Path, tasks_by_id: dict[str, TaskInstance]) -> int:
    """Recompute scores.jsonl from runs.jsonl (scoring is a pure function of trace + state)."""
    runs_p = out_dir / "runs.jsonl"
    n = 0
    with runs_p.open(encoding="utf-8") as fh, (out_dir / "scores.jsonl").open("w", encoding="utf-8") as sf:
        for line in fh:
            run = RunRecord.model_validate_json(line)
            task = tasks_by_id.get(run.task_id)
            if task is None:
                raise KeyError(f"Run references unknown task {run.task_id}; dataset version mismatch?")
            env = Environment(task.environment_seed, task.tool_names)
            if env.initial_hash != run.initial_state_hash:
                raise ValueError(f"Initial state hash mismatch for {run.task_id}: dataset differs from the one used for the run")
            sc = score_run(task, run, env.initial_state)
            sf.write(json.dumps(sc.model_dump(mode="json"), ensure_ascii=False) + "\n")
            n += 1
    return n
