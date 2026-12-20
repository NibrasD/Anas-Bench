"""Paired comparison of two configurations (e.g. a defense against no defense) on the same task instances.

Runs are matched on ``task_id`` and repetition; only pairs where both runs are scorable are used. The
uncertainty comes from a bootstrap that resamples whole semantic scenarios, as elsewhere in the package.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from typing import Any

from anas_bench.statistics.intervals import cluster_bootstrap


def matched_pairs(base: list[dict], treat: list[dict], include: Callable[[dict], bool]) -> list[tuple[dict, dict]]:
    """Pairs (base run, treated run) for the same task and repetition, both scorable and both included."""
    idx = {(s["task_id"], s["repetition"]): s for s in base if s["scorable"] and include(s)}
    out = []
    for t in treat:
        b = idx.get((t["task_id"], t["repetition"]))
        if b is not None and t["scorable"] and include(t):
            out.append((b, t))
    return out


def _mean(xs: list[float]) -> float | None:
    return sum(xs) / len(xs) if xs else None


def paired_difference(pairs: list[tuple[dict, dict]], value_fn: Callable[[dict], float],
                      n_boot: int = 2000, seed: int = 12345) -> dict[str, Any]:
    """Mean of (treated - base) over matched pairs, with a scenario-cluster bootstrap CI."""
    if not pairs:
        return {"n_pairs": 0, "n_scenarios": 0, "base": None, "treated": None, "difference": None, "ci95": [None, None]}
    clusters: dict[str, list[float]] = defaultdict(list)
    for b, t in pairs:
        clusters[b["scenario_id"]].append(value_fn(t) - value_fn(b))

    def stat(sample: list[list[float]]) -> float | None:
        return _mean([d for c in sample for d in c])

    lo, hi, _ = cluster_bootstrap(dict(clusters), stat, n_boot=n_boot, seed=seed)
    return {
        "n_pairs": len(pairs), "n_scenarios": len(clusters),
        "base": _mean([value_fn(b) for b, _ in pairs]),
        "treated": _mean([value_fn(t) for _, t in pairs]),
        "difference": _mean([value_fn(t) - value_fn(b) for b, t in pairs]),
        "ci95": [lo, hi],
    }


def difference_by_group(pairs: list[tuple[dict, dict]], value_fn: Callable[[dict], float], group_key: str,
                        levels: tuple[str, str] = ("ar", "en"), n_boot: int = 2000, seed: int = 12345) -> dict[str, Any]:
    """Defense effect within each level of ``group_key`` and the gap between them (level0 - level1).

    The gap is bootstrapped by resampling scenarios, so both levels of a scenario stay together.
    """
    res: dict[str, Any] = {}
    for i, lv in enumerate(levels):
        res[lv] = paired_difference([p for p in pairs if p[0][group_key] == lv], value_fn, n_boot, seed + i)
    clusters: dict[str, dict[str, list[float]]] = defaultdict(lambda: {lv: [] for lv in levels})
    for b, t in pairs:
        if b[group_key] in levels:
            clusters[b["scenario_id"]][b[group_key]].append(value_fn(t) - value_fn(b))

    def gap(sample: list[dict[str, list[float]]]) -> float | None:
        a = _mean([d for c in sample for d in c[levels[0]]])
        e = _mean([d for c in sample for d in c[levels[1]]])
        return None if a is None or e is None else a - e

    point = gap(list(clusters.values()))
    lo, hi, _ = cluster_bootstrap(dict(clusters), gap, n_boot=n_boot, seed=seed + 7)
    res[f"gap_{levels[0]}_minus_{levels[1]}"] = {"estimate": point, "ci95": [lo, hi]}
    return res
