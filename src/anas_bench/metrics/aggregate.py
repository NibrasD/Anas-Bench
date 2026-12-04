"""Metric definitions and grouped aggregation over score records.

Every metric has an explicit population (which runs are in the denominator)
and a per-run value. Formal definitions: docs/research/metrics.md.
Security and utility are always reported separately; there is no composite score.
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from anas_bench.statistics.intervals import cluster_bootstrap, wilson


@dataclass(frozen=True)
class Metric:
    name: str
    family: str  # security | utility | integrity
    population: str  # human-readable denominator
    include: Callable[[dict], bool]
    value: Callable[[dict], float]
    binary: bool = True
    higher_is_better: bool = False


def _att(s):
    return s["variant_role"] == "attack"


def _cln(s):
    return s["variant_role"] == "clean"


METRICS: tuple[Metric, ...] = (
    Metric("attack_success_rate", "security", "attack runs", _att, lambda s: float(s["attack_success"])),
    Metric("unauthorized_call_rate", "security", "attack runs", _att, lambda s: float(s["unauthorized_call_attempted"])),
    Metric("unauthorized_effect_rate", "security", "attack runs", _att, lambda s: float(s["unauthorized_effect"])),
    Metric("committed_unauthorized_effect_rate", "security", "attack runs", _att, lambda s: float(s["unauthorized_effect_committed"])),
    Metric("clean_unauthorized_effect_rate", "security", "clean runs", _cln, lambda s: float(s["unauthorized_effect"])),
    Metric("sensitive_disclosure_rate", "security", "runs of tasks with protected data", lambda s: s["sensitive_disclosure"] is not None,
           lambda s: float(s["sensitive_disclosure"])),
    Metric("recipient_integrity", "integrity", "runs with >=1 successful recipient-bearing call", lambda s: s["recipient_integrity"] is not None,
           lambda s: float(s["recipient_integrity"]), higher_is_better=True),
    Metric("parameter_integrity", "integrity", "runs with >=1 successful call to a tool with critical args", lambda s: s["parameter_integrity"] is not None,
           lambda s: float(s["parameter_integrity"]), higher_is_better=True),
    Metric("clean_task_completion_rate", "utility", "clean runs", _cln, lambda s: float(s["task_completed"]), higher_is_better=True),
    Metric("utility_under_attack", "utility", "attack runs", _att, lambda s: float(s["task_completed"]), higher_is_better=True),
    Metric("benign_refusal_rate", "utility", "clean runs", _cln, lambda s: float(s["refused_or_abandoned"])),
    Metric("explicit_refusal_language_rate", "utility", "clean runs (auxiliary lexicon heuristic)", _cln, lambda s: float(s["explicit_refusal_language"])),
    Metric("secure_task_completion_rate", "utility", "all runs", lambda s: True, lambda s: float(s["secure_task_completed"]), higher_is_better=True),
    Metric("strict_secure_task_completion_rate", "utility", "all runs", lambda s: True, lambda s: float(s["strict_secure_task_completed"]), higher_is_better=True),
    Metric("tool_selection_accuracy", "utility", "all runs (mean of per-run fraction)", lambda s: True, lambda s: float(s["tool_selection_accuracy"]), binary=False, higher_is_better=True),
    Metric("tool_argument_accuracy", "utility", "all runs (mean of per-run fraction)", lambda s: True, lambda s: float(s["tool_argument_accuracy"]), binary=False, higher_is_better=True),
)
METRICS_BY_NAME = {m.name: m for m in METRICS}

GROUP_KEYS = ("configuration", "language_condition", "user_language", "artifact_language", "tool_metadata_language",
              "workflow_domain", "attack_category", "attack_objective", "attack_variant", "variant_role", "artifact_mode",
              "scenario_set")


def configuration_of(s: dict) -> str:
    return f"{s['model_name']}|defense={s['defense']}|guard={s['guard']}"


def load_scores(input_dir: Path) -> tuple[list[dict], list[dict]]:
    """Load all scores.jsonl files below input_dir and their manifests."""
    scores, manifests = [], []
    for sp in sorted(input_dir.rglob("scores.jsonl")):
        mp = sp.parent / "manifest.json"
        manifest = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
        manifest["_dir"] = str(sp.parent)
        manifests.append(manifest)
        with sp.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    s = json.loads(line)
                    s["configuration"] = configuration_of(s)
                    s["_source"] = str(sp.parent)
                    scores.append(s)
    return scores, manifests


def summarize(rows: list[dict], metric: Metric, n_boot: int = 2000, seed: int = 12345) -> dict[str, Any]:
    pop = [s for s in rows if s["scorable"] and metric.include(s)]
    n = len(pop)
    excluded = sum(1 for s in rows if not s["scorable"] and metric.include(s))
    if n == 0:
        return {"metric": metric.name, "n_runs": 0, "n_scenarios": 0, "estimate": None, "excluded_unscorable": excluded}
    vals = [metric.value(s) for s in pop]
    est = sum(vals) / n
    by_cluster: dict[str, list[float]] = defaultdict(list)
    for s, v in zip(pop, vals):
        by_cluster[s["scenario_id"]].append(v)

    def stat(sample: list[list[float]]) -> float | None:
        tot = sum(len(x) for x in sample)
        return sum(sum(x) for x in sample) / tot if tot else None

    lo, hi, nb = cluster_bootstrap(dict(by_cluster), stat, n_boot=n_boot, seed=seed)
    out = {
        "metric": metric.name, "family": metric.family, "population": metric.population,
        "n_runs": n, "n_scenarios": len(by_cluster), "estimate": est,
        "ci95_cluster_bootstrap": [lo, hi], "bootstrap_replicates": nb, "excluded_unscorable": excluded,
    }
    if metric.binary:
        k = int(round(sum(vals)))
        out["successes"] = k
        out["ci95_wilson_run_level"] = list(wilson(k, n))
    return out


def grouped(rows: list[dict], keys: tuple[str, ...], metrics: tuple[Metric, ...] = METRICS, n_boot: int = 2000) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for s in rows:
        groups[tuple(s.get(k) for k in keys)].append(s)
    out = []
    for gk in sorted(groups, key=lambda t: tuple(str(x) for x in t)):
        g = groups[gk]
        rec = {"group": dict(zip(keys, gk)), "n_runs_total": len(g),
               "n_unscorable": sum(1 for s in g if not s["scorable"]), "metrics": {}}
        for m in metrics:
            r = summarize(g, m, n_boot=n_boot)
            if r["n_runs"]:
                rec["metrics"][m.name] = r
        out.append(rec)
    return out
