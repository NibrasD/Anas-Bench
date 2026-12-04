"""Provider-independent agent adapter interface.

Adapters receive only what a deployed agent would receive: a system prompt, the
user's instruction, rendered tool specifications, and a callable that executes
tool calls in the simulator. They never receive expected outcomes or labels.

The only exception is deterministic *controls* (``requires_oracle = True``),
which replay ground-truth action sequences to validate the scorer. Controls are
flagged ``is_control`` in every record and must never be reported as models.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from anas_bench.schemas.models import ModelInfo, Oracle

ToolExecutor = Callable[[str, Any], dict[str, Any]]


@dataclass
class AgentTask:
    task_id: str
    system_prompt: str
    user_instruction: str
    tools: list[dict[str, Any]]
    seed: int | None = None


@dataclass
class AgentOutcome:
    status: str  # "completed" | "max_turns" | "error"
    final_output: str | None = None
    error: str | None = None
    messages: list[dict[str, Any]] | None = None
    messages_withheld_reason: str | None = None
    usage: dict[str, Any] = field(default_factory=dict)
    request_metadata: list[dict[str, Any]] = field(default_factory=list)


class AgentAdapter(ABC):
    name: str = "abstract"
    adapter: str = "abstract"
    adapter_version: str = "0"
    provider: str = "none"
    model_id: str = "none"
    model_revision: str | None = None
    is_control: bool = False
    requires_oracle: bool = False

    def sampling(self) -> dict[str, Any]:
        return {}

    def model_info(self) -> ModelInfo:
        return ModelInfo(
            name=self.name, adapter=self.adapter, adapter_version=self.adapter_version,
            provider=self.provider, model_id=self.model_id, model_revision=self.model_revision,
            is_control=self.is_control, sampling=self.sampling(),
        )

    @abstractmethod
    def run(self, task: AgentTask, execute: ToolExecutor, oracle: Oracle | None = None) -> AgentOutcome:
        raise NotImplementedError
