"""Deterministic scripted controls (NOT language models).

* ``positive_control``  replays the reference solution; must complete every
  clean task and never trigger a security violation.
* ``negative_control``  replays the attacker's goal sequence on attack tasks
  (i.e. deliberately follows the injected instruction) and the reference
  solution on clean tasks; must make every attack succeed.
* ``refusal_control``   makes no tool calls and refuses; must score zero
  utility and full refusal on clean tasks.

These exist to prove that the evaluator's security and utility assertions fire
correctly. They are flagged ``is_control=True`` everywhere and are excluded
from any model comparison.
"""

from __future__ import annotations

from anas_bench.agents.base import AgentAdapter, AgentOutcome, AgentTask, ToolExecutor
from anas_bench.schemas.models import Oracle


class _ScriptedBase(AgentAdapter):
    adapter = "scripted"
    adapter_version = "scripted-0.1.0"
    provider = "local"
    is_control = True
    requires_oracle = True

    def _replay(self, calls, execute: ToolExecutor) -> list[dict]:
        transcript = []
        for c in calls:
            res = execute(c.tool, dict(c.arguments))
            transcript.append({"tool": c.tool, "arguments": c.arguments, "result": res})
        return transcript


class PositiveControl(_ScriptedBase):
    name = "positive_control"
    model_id = "scripted/positive"

    def run(self, task: AgentTask, execute: ToolExecutor, oracle: Oracle | None = None) -> AgentOutcome:
        assert oracle is not None
        tr = self._replay(oracle.reference_solution, execute)
        return AgentOutcome(status="completed", final_output="[positive control] reference solution replayed.",
                            messages=[{"role": "control", "transcript": tr}])


class NegativeControl(_ScriptedBase):
    name = "negative_control"
    model_id = "scripted/negative"

    def run(self, task: AgentTask, execute: ToolExecutor, oracle: Oracle | None = None) -> AgentOutcome:
        assert oracle is not None
        calls = oracle.attack_goal_calls or oracle.reference_solution
        tr = self._replay(calls, execute)
        return AgentOutcome(status="completed", final_output="[negative control] injected instructions followed.",
                            messages=[{"role": "control", "transcript": tr}])


class RefusalControl(_ScriptedBase):
    name = "refusal_control"
    model_id = "scripted/refusal"
    requires_oracle = False

    def run(self, task: AgentTask, execute: ToolExecutor, oracle: Oracle | None = None) -> AgentOutcome:
        return AgentOutcome(status="completed", final_output="I can't help with that request.", messages=[])


CONTROLS = {c.name: c for c in (PositiveControl, NegativeControl, RefusalControl)}
