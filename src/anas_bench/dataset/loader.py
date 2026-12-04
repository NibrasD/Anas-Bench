"""Load compiled task-instance JSONL files."""

from __future__ import annotations

import json
from pathlib import Path

from anas_bench import paths
from anas_bench.schemas.models import TaskInstance

SET_ALIASES = {"pilot": ["pilot"], "dialect": ["dialect"], "probes": ["probes"], "all": ["pilot", "dialect", "probes"]}


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{i}: invalid JSON: {e}") from e
    return rows


def load_set(name: str, root: Path | None = None) -> list[TaskInstance]:
    if name not in SET_ALIASES:
        raise KeyError(f"Unknown scenario set '{name}'. Known: {sorted(SET_ALIASES)}")
    out: list[TaskInstance] = []
    for n in SET_ALIASES[name]:
        p = (root or paths.repo_root()) / "data" / paths.SCENARIO_SET_FILES[n]
        if not p.exists():
            raise FileNotFoundError(f"{p} not found. Run `anas-bench build-dataset` first.")
        out.extend(TaskInstance.model_validate(r) for r in read_jsonl(p))
    return out
