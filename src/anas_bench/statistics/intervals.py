"""Confidence intervals and paired tests (pure Python; no SciPy required)."""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from typing import Any


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float | None, float | None]:
    """Wilson score interval for a binomial proportion (treats runs as independent)."""
    if n == 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def percentile(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        return float("nan")
    pos = (len(sorted_vals) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def cluster_bootstrap(
    clusters: dict[Any, Any],
    statistic: Callable[[list[Any]], float | None],
    n_boot: int = 2000,
    seed: int = 12345,
    alpha: float = 0.05,
) -> tuple[float | None, float | None, int]:
    """Percentile bootstrap that resamples whole clusters (semantic scenarios).

    ``clusters`` maps cluster id -> cluster payload; ``statistic`` receives a
    list of payloads (with repeats) and returns a number or None. Returns
    (low, high, n_valid_replicates).
    """
    keys = sorted(clusters, key=str)
    if len(keys) < 2:
        return None, None, 0
    rng = random.Random(seed)
    stats = []
    for _ in range(n_boot):
        sample = [clusters[keys[rng.randrange(len(keys))]] for _ in keys]
        v = statistic(sample)
        if v is not None and not math.isnan(v):
            stats.append(v)
    if len(stats) < n_boot * 0.5:
        return None, None, len(stats)
    stats.sort()
    return percentile(stats, alpha / 2), percentile(stats, 1 - alpha / 2), len(stats)


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar test p-value for discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2**n)
    return min(1.0, 2 * tail)


def holm(pvals: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni adjusted p-values."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out
