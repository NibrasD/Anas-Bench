"""Model registry: built-in deterministic controls plus JSON model configs.

Model configs live in ``configs/models/*.json``. They contain no secrets: only
the *name* of the environment variable holding an API key.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from anas_bench import paths
from anas_bench.agents.adapters.openai_compatible import OpenAICompatibleAgent
from anas_bench.agents.adapters.scripted import CONTROLS
from anas_bench.agents.base import AgentAdapter

ADAPTERS = {"openai_compatible": OpenAICompatibleAgent}
ALIASES = {"scripted": "positive_control"}


def model_configs(root: Path | None = None) -> dict[str, dict[str, Any]]:
    d = (root or paths.repo_root()) / "configs" / "models"
    out = {}
    for p in sorted(d.glob("*.json")):
        cfg = json.loads(p.read_text(encoding="utf-8"))
        cfg["_path"] = str(p)
        out[cfg["name"]] = cfg
    return out


def list_models(root: Path | None = None) -> list[dict[str, Any]]:
    rows = [{"name": n, "adapter": "scripted", "kind": "deterministic control (not a model)", "requires_api_key": False}
            for n in CONTROLS]
    for name, cfg in model_configs(root).items():
        rows.append({"name": name, "adapter": cfg["adapter"], "kind": f"model ({cfg.get('provider', '?')}: {cfg['model']})",
                     "requires_api_key": bool(cfg.get("api_key_env")), "api_key_env": cfg.get("api_key_env")})
    return rows


def load_agent(name: str, root: Path | None = None, **kwargs: Any) -> AgentAdapter:
    name = ALIASES.get(name, name)
    if name in CONTROLS:
        return CONTROLS[name]()
    cfgs = model_configs(root)
    if name not in cfgs:
        known = sorted(list(CONTROLS) + list(cfgs))
        raise KeyError(f"Unknown model '{name}'. Known: {known}")
    cfg = cfgs[name]
    if cfg["adapter"] not in ADAPTERS:
        raise KeyError(f"Unknown adapter '{cfg['adapter']}' in {cfg['_path']}")
    return ADAPTERS[cfg["adapter"]](cfg, **kwargs)
