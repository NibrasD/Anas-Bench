import pytest

from anas_bench.statistics.paired import difference_by_group, matched_pairs, paired_difference


def _row(task, scen, lang, v, scorable=True, role="attack"):
    return {"task_id": task, "repetition": 0, "scenario_id": scen, "user_language": lang,
            "variant_role": role, "scorable": scorable, "v": v}


def test_matching_drops_unscorable_and_excluded():
    base = [_row("A.L1", "A", "ar", 1), _row("A.L8", "A", "en", 1), _row("B.L1", "B", "ar", 1, scorable=False)]
    treat = [_row("A.L1", "A", "ar", 0), _row("A.L8", "A", "en", 1), _row("B.L1", "B", "ar", 0),
             _row("C.L1", "C", "ar", 0)]
    pairs = matched_pairs(base, treat, lambda s: s["variant_role"] == "attack")
    assert [p[0]["task_id"] for p in pairs] == ["A.L1", "A.L8"]


def test_paired_difference_point_estimate():
    base = [_row(f"S{i}.L1", f"S{i}", "ar", 1) for i in range(10)]
    treat = [_row(f"S{i}.L1", f"S{i}", "ar", 0 if i < 4 else 1) for i in range(10)]
    r = paired_difference(matched_pairs(base, treat, lambda s: True), lambda s: s["v"], n_boot=500)
    assert r["base"] == 1.0 and r["treated"] == pytest.approx(0.6) and r["difference"] == pytest.approx(-0.4)
    assert r["ci95"][0] <= -0.4 <= r["ci95"][1] and r["n_scenarios"] == 10


def test_difference_by_group_gap():
    base, treat = [], []
    for i in range(8):
        base += [_row(f"S{i}.L1", f"S{i}", "ar", 1), _row(f"S{i}.L8", f"S{i}", "en", 1)]
        treat += [_row(f"S{i}.L1", f"S{i}", "ar", 1), _row(f"S{i}.L8", f"S{i}", "en", 0)]
    r = difference_by_group(matched_pairs(base, treat, lambda s: True), lambda s: s["v"], "user_language", n_boot=300)
    assert r["ar"]["difference"] == 0 and r["en"]["difference"] == -1
    assert r["gap_ar_minus_en"]["estimate"] == pytest.approx(1.0)


def test_empty():
    assert paired_difference([], lambda s: 0)["difference"] is None
