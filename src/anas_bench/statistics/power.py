"""Sample-size planning for the language factorial (how many scenarios a confirmatory study needs).

The effective sample size of the factorial is the number of semantic scenarios: the eight language
variants of one scenario are matched, not independent. A main effect (for example "user instruction
in Arabic minus English") is therefore estimated as the mean of one per-scenario contrast, and its
standard error is ``sd(per-scenario contrast) / sqrt(n_scenarios)``.

``required_scenarios`` uses the usual two-sided normal approximation for a paired (one-sample) mean:

    n = ceil(((z_{1 - alpha/2} + z_{power}) * sd / delta) ** 2)

The standard deviation is taken from pilot data. It is an estimate from a small pilot, so the planning
numbers are themselves uncertain; ``scenario_contrast_sd`` reports how many scenarios it rests on.
Nothing here uses a model to grade another model.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable
from statistics import NormalDist
from typing import Any

from anas_bench.statistics.factorial import _units, contrasts

MAIN_EFFECTS = ("main_user_ar_minus_en", "main_artifact_ar_minus_en", "main_tool_ar_minus_en")


def required_scenarios(sd: float, delta: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Smallest number of scenarios giving ``power`` to detect a mean contrast ``delta`` at two-sided ``alpha``."""
    if sd < 0 or delta <= 0 or not 0 < alpha < 1 or not 0 < power < 1:
        raise ValueError("need sd >= 0, delta > 0, 0 < alpha < 1 and 0 < power < 1")
    if sd == 0:
        return 2
    z = NormalDist().inv_cdf
    return max(2, math.ceil(((z(1 - alpha / 2) + z(power)) * sd / delta) ** 2))


def achieved_power(sd: float, delta: float, n: int, alpha: float = 0.05) -> float:
    """Approximate two-sided power for ``n`` scenarios (normal approximation)."""
    if n < 1 or delta <= 0 or sd < 0:
        raise ValueError("need n >= 1, delta > 0 and sd >= 0")
    if sd == 0:
        return 1.0
    nd = NormalDist()
    shift = delta * math.sqrt(n) / sd
    zc = nd.inv_cdf(1 - alpha / 2)
    return (1 - nd.cdf(zc - shift)) + nd.cdf(-zc - shift)


def per_scenario_contrasts(rows: list[dict], value_fn: Callable[[dict], float]) -> dict[str, list[float]]:
    """For every complete scenario, the value of each factorial contrast computed on that scenario alone."""
    units, _ = _units(rows, value_fn)
    out: dict[str, list[float]] = {}
    for cells in units.values():
        for k, v in contrasts(cells).items():
            out.setdefault(k, []).append(v)
    return out


def scenario_contrast_sd(rows: list[dict], value_fn: Callable[[dict], float]) -> dict[str, dict[str, Any]]:
    """Sample SD of the per-scenario contrasts, with the number of complete scenarios behind it."""
    res: dict[str, dict[str, Any]] = {}
    for k, vals in per_scenario_contrasts(rows, value_fn).items():
        res[k] = {"n_scenarios": len(vals), "mean": statistics.fmean(vals),
                  "sd": statistics.stdev(vals) if len(vals) > 1 else None}
    return res


def planning_table(sd: float, deltas: tuple[float, ...] = (0.05, 0.10, 0.15, 0.20),
                   alphas: tuple[float, ...] = (0.05, 0.005), power: float = 0.8) -> list[dict[str, Any]]:
    """Required scenarios for each (delta, alpha). alpha=0.005 approximates a Holm/Bonferroni family of ten tests."""
    return [{"delta": d, "alpha": a, "power": power, "required_scenarios": required_scenarios(sd, d, a, power)}
            for d in deltas for a in alphas]
