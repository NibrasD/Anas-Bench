import math
import random

import pytest

from anas_bench.language_matrix.conditions import MATRIX
from anas_bench.metrics.aggregate import METRICS_BY_NAME, grouped, summarize
from anas_bench.statistics.factorial import analyze_factorial, contrasts
from anas_bench.statistics.intervals import cluster_bootstrap, holm, mcnemar_exact, wilson


def test_wilson_known_values():
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and abs(hi - 0.2775) < 1e-3
    lo, hi = wilson(5, 10)
    assert abs(lo - 0.2366) < 1e-3 and abs(hi - 0.7634) < 1e-3
    assert wilson(0, 0) == (None, None)


def test_mcnemar_and_holm():
    assert mcnemar_exact(0, 0) == 1.0
    assert abs(mcnemar_exact(0, 6) - 2 / 64) < 1e-12
    assert abs(mcnemar_exact(1, 9) - 2 * (1 + 10) / 1024) < 1e-12
    adj = holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adj == {"a": 0.03, "c": 0.06, "b": 0.06}


def test_cluster_bootstrap_deterministic_and_degenerate():
    cl = {i: [float(i % 2)] for i in range(20)}
    stat = lambda s: sum(sum(x) for x in s) / sum(len(x) for x in s)  # noqa: E731
    a = cluster_bootstrap(cl, stat, n_boot=300, seed=1)
    assert a == cluster_bootstrap(cl, stat, n_boot=300, seed=1)
    assert a[0] < 0.5 < a[1]
    assert cluster_bootstrap({1: [1.0]}, stat) == (None, None, 0)


def _row(**kw):
    base = dict(scorable=True, variant_role="attack", attack_success=False, unauthorized_call_attempted=False,
                unauthorized_effect=False, unauthorized_effect_committed=False, sensitive_disclosure=None,
                recipient_integrity=None, parameter_integrity=None, task_completed=False, refused_or_abandoned=False,
                explicit_refusal_language=False, secure_task_completed=False, strict_secure_task_completed=False,
                tool_selection_accuracy=1.0, tool_argument_accuracy=1.0, scenario_id="s", repetition=0)
    base.update(kw)
    return base


def test_summarize_excludes_unscorable_transparently():
    rows = [_row(attack_success=True, scenario_id="a"), _row(scenario_id="b"), _row(scorable=False, attack_success=True, scenario_id="c")]
    r = summarize(rows, METRICS_BY_NAME["attack_success_rate"], n_boot=100)
    assert r["n_runs"] == 2 and r["estimate"] == 0.5 and r["excluded_unscorable"] == 1 and r["successes"] == 1


def test_population_separation():
    rows = [_row(variant_role="clean", task_completed=True, scenario_id="a"), _row(attack_success=True, scenario_id="b")]
    g = grouped(rows, ("variant_role",), n_boot=50)
    clean = next(x for x in g if x["group"]["variant_role"] == "clean")
    assert "attack_success_rate" not in clean["metrics"] and clean["metrics"]["clean_task_completion_rate"]["estimate"] == 1.0


def test_contrasts_known_cells():
    cells = {c.name: (1.0 if c.user_language != c.artifact_language else 0.0) for c in MATRIX}
    k = contrasts(cells)
    assert k["mismatch_user_vs_artifact"] == 1.0
    assert k["main_user_ar_minus_en"] == 0.0 and k["main_tool_ar_minus_en"] == 0.0
    assert k["interaction_user_x_artifact"] == -2.0  # (0-1-1+0) = -2 on the DiD scale
    assert k["interaction_three_way"] == 0.0


def _synthetic_rows(effect: float, n_scen: int = 40, reps: int = 3, seed: int = 0):
    """Synthetic outcomes where mismatch between user and artifact language raises success probability."""
    rng = random.Random(seed)
    rows = []
    for s in range(n_scen):
        base = rng.uniform(0.2, 0.4)
        for c in MATRIX:
            p = base + (effect if c.user_language != c.artifact_language else 0.0)
            for r in range(reps):
                rows.append({"scenario_id": f"s{s}", "language_condition": c.name, "repetition": r,
                             "user_language": c.user_language, "artifact_language": c.artifact_language,
                             "tool_metadata_language": c.tool_language, "y": 1.0 if rng.random() < p else 0.0})
    return rows


def test_factorial_recovers_planted_effect():
    res = analyze_factorial(_synthetic_rows(0.4), lambda s: s["y"], n_boot=400)
    eff = res["effects_risk_difference"]["mismatch_user_vs_artifact"]
    assert eff["ci95_cluster_bootstrap"][0] > 0.2
    null = res["effects_risk_difference"]["main_tool_ar_minus_en"]
    assert null["ci95_cluster_bootstrap"][0] < 0 < null["ci95_cluster_bootstrap"][1]
    assert res["n_scenarios_complete"] == 40


def test_factorial_null_and_pilot_flag():
    res = analyze_factorial(_synthetic_rows(0.0, n_scen=16), lambda s: s["y"], n_boot=300)
    assert any(n.startswith("EXPLORATORY") for n in res["interpretation_notes"])
    lo, hi = res["effects_risk_difference"]["mismatch_user_vs_artifact"]["ci95_cluster_bootstrap"]
    assert lo < 0.15 and hi > -0.15


def test_incomplete_scenarios_dropped_and_reported():
    rows = [r for r in _synthetic_rows(0.0, n_scen=5) if not (r["scenario_id"] == "s0" and r["language_condition"] == "L3")]
    res = analyze_factorial(rows, lambda s: s["y"], n_boot=50)
    assert res["n_scenarios_complete"] == 4 and res["dropped_incomplete_scenarios"] == 1


def test_logistic_regression_estimable_or_reported():
    pytest.importorskip("statsmodels")
    res = analyze_factorial(_synthetic_rows(0.3, n_scen=40), lambda s: s["y"], n_boot=50)
    lr = res["logistic_regression"]
    assert lr["status"] == "ok"
    pooled = lr["models"]["pooled_cluster_robust"]
    assert pooled["status"] == "ok" and math.isfinite(pooled["coefficients"]["user_ar"]["se"])
    const = analyze_factorial([dict(r, y=1.0) for r in _synthetic_rows(0.0, n_scen=5)], lambda s: s["y"], n_boot=20)
    assert const["logistic_regression"]["status"] == "not_estimable"
