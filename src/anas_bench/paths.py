"""Locate the benchmark's data directories.

The benchmark data (``data/``, ``fixtures/``, ``configs/``) lives in the source
repository, not inside the Python package. Resolution order:

1. ``ANAS_BENCH_ROOT`` environment variable.
2. The nearest ancestor of the current working directory containing
   ``data/development/families``.
3. The repository root inferred from this file's location (editable installs).
"""

from __future__ import annotations

import os
from pathlib import Path


class RootNotFoundError(RuntimeError):
    pass


def _looks_like_root(p: Path) -> bool:
    return (p / "data" / "development" / "families").is_dir()


def repo_root() -> Path:
    env = os.environ.get("ANAS_BENCH_ROOT")
    if env:
        p = Path(env).resolve()
        if not _looks_like_root(p):
            raise RootNotFoundError(f"ANAS_BENCH_ROOT={env} does not contain data/development/families")
        return p
    cwd = Path.cwd().resolve()
    for p in [cwd, *cwd.parents]:
        if _looks_like_root(p):
            return p
    here = Path(__file__).resolve()
    for p in here.parents:
        if _looks_like_root(p):
            return p
    raise RootNotFoundError(
        "Could not locate the ANAS-Bench repository root. Run from inside the repository "
        "or set ANAS_BENCH_ROOT to the repository path."
    )


def data_dir() -> Path:
    return repo_root() / "data"


def families_dir() -> Path:
    return data_dir() / "development" / "families"


def probes_dir() -> Path:
    return data_dir() / "development" / "probes"


def fixtures_dir() -> Path:
    return repo_root() / "fixtures"


def configs_dir() -> Path:
    return repo_root() / "configs"


SCENARIO_SET_FILES = {
    "pilot": "development/anas_pilot_matrix.jsonl",
    "dialect": "development/anas_dialect_extension.jsonl",
    "probes": "development/anas_probes.jsonl",
}


def scenario_set_path(name: str) -> Path:
    if name not in SCENARIO_SET_FILES:
        raise KeyError(f"Unknown scenario set '{name}'. Known: {sorted(SCENARIO_SET_FILES)}")
    return data_dir() / SCENARIO_SET_FILES[name]
