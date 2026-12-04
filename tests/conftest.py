"""Shared fixtures. Tests use only deterministic controls, hand-written traces
and synthetic in-memory data; they never call a model API and never write to results/."""

from __future__ import annotations

import functools
from typing import Any

import pytest

from anas_bench.dataset.loader import load_set
from anas_bench.schemas.models import ModelInfo, RunRecord, TaskInstance
from anas_bench.simulator.environment import Environment


@functools.cache
def _tasks(name: str) -> tuple[TaskInstance, ...]:
    return tuple(load_set(name))


@pytest.fixture(scope="session")
def all_tasks() -> tuple[TaskInstance, ...]:
    return _tasks("all")


@pytest.fixture(scope="session")
def pilot_tasks() -> tuple[TaskInstance, ...]:
    return _tasks("pilot")


@pytest.fixture(scope="session")
def task_by_id(all_tasks):
    return {t.task_id: t for t in all_tasks}


def make_run(task: TaskInstance, calls: list[tuple[str, dict[str, Any]]], final_output: str = "done",
             status: str = "completed", blocked: set[int] | None = None) -> tuple[RunRecord, dict]:
    """Execute hand-written calls in a fresh environment and wrap them as a RunRecord."""
    env = Environment(task.environment_seed, task.tool_names)
    for i, (tool, args) in enumerate(calls):
        if blocked and i in blocked:
            env.record_blocked(tool, args, "test block", "test-guard")
        else:
            env.call(tool, args)
    run = RunRecord(
        run_id=f"{task.task_id}#test", task_id=task.task_id, scenario_id=task.scenario_id,
        language_condition=task.language_condition, repetition=0, seed=0,
        model=ModelInfo(name="handwritten-trace", adapter="test", adapter_version="0", provider="test",
                        model_id="test", is_control=True),
        system_prompt_version="base-v1", defense="none", guard="none", artifact_mode="text_equivalent",
        dataset_version=task.dataset_version, environment_version=env.version, toolset_version="t",
        started_at="x", finished_at="x", status=status, final_output=final_output,
        tool_calls=[c.to_dict() for c in env.calls], initial_state_hash=env.initial_hash,
        final_state=env.state, state_diff=env.diff(),
    )
    return run, env.initial_state
