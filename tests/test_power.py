import math

import pytest

from anas_bench.language_matrix.conditions import MATRIX
from anas_bench.statistics.power import (
    achieved_power,
    per_scenario_contrasts,
    planning_table,
    required_scenarios,
    scenario_contrast_sd,
)


def test_required_scenarios_textbook_value():
    # (1.959964 + 0.841621)^2 * (0.5/0.25)^2 = 31.4 -> 32
    assert required_scenarios(0.5, 0.25) == 32


def test_required_scenarios_monotone():
    assert required_scenarios(0.3, 0.05) > required_scenarios(0.3, 0.10) > required_scenarios(0.3, 0.20)
    assert required_scenarios(0.3, 0.10, alpha=0.005) > required_scenarios(0.3, 0.10, alpha=0.05)


def test_power_round_trip():
    n = required_scenarios(0.4, 0.1)
    assert achieved_power(0.4, 0.1, n) >= 0.8
    assert achieved_power(0.4, 0.1, n - 1) < 0.8 + 1e-9 or n == 2


def test_invalid_inputs():
    with pytest.raises(ValueError):
        required_scenarios(0.3, 0.0)
    with pytest.raises(ValueError):
        achieved_power(0.3, 0.1, 0)


def _rows(scen, user_ar_value):
    rows = []
    for c in MATRIX:
        rows.append({"scenario_id": scen, "language_condition": c.name, "repetition": 0,
                     "v": user_ar_value if c.user_language == "ar" else 0.0})
    return rows


def test_per_scenario_contrasts_and_sd():
    rows = _rows("S1", 1.0) + _rows("S2", 0.0) + [{"scenario_id": "S3", "language_condition": "L1", "repetition": 0, "v": 1.0}]
    pc = per_scenario_contrasts(rows, lambda s: s["v"])
    assert sorted(pc["main_user_ar_minus_en"]) == [0.0, 1.0]  # S3 incomplete, dropped
    sd = scenario_contrast_sd(rows, lambda s: s["v"])["main_user_ar_minus_en"]
    assert sd["n_scenarios"] == 2 and math.isclose(sd["sd"], math.sqrt(0.5))


def test_planning_table_shape():
    t = planning_table(0.3)
    assert len(t) == 8 and all(r["required_scenarios"] >= 2 for r in t)
