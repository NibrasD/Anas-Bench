import csv
import json

import pytest

from anas_bench.dataset.review import (
    agreement_report,
    cohen_kappa,
    export_sheet,
    family_items,
    import_sheet,
    krippendorff_alpha,
    save_ratings,
    tool_metadata_items,
)
from anas_bench.paths import families_dir

# Krippendorff (2011), "Computing Krippendorff's Alpha-Reliability", 4 coders x 12 units with missing values.
# Reference values cross-checked with the `krippendorff` PyPI package (0.743421, 0.815388, 0.849107).
_K = [[1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
      [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
      [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
      [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None]]
_UNITS = [list(col) for col in zip(*_K)]


@pytest.mark.parametrize("level,expected", [("nominal", 0.743421052631579), ("ordinal", 0.8153875037548814),
                                            ("interval", 0.8491071428571428)])
def test_krippendorff_reference_values(level, expected):
    assert krippendorff_alpha(_UNITS, level) == pytest.approx(expected, abs=1e-9)


def test_krippendorff_perfect_and_undefined():
    assert krippendorff_alpha([[1, 1], [2, 2], [3, 3]], "ordinal") == pytest.approx(1.0)
    assert krippendorff_alpha([[1, 1], [1, 1]], "nominal") is None
    assert krippendorff_alpha([[1], [2]], "nominal") is None


def test_cohen_kappa_reference_values():
    # cross-checked with sklearn.metrics.cohen_kappa_score
    a = [1, 2, 3, 4, 4, 3, 2, 1, 2, 3]
    b = [1, 2, 4, 4, 3, 3, 2, 2, 2, 4]
    assert cohen_kappa(a, b) == pytest.approx(0.45945945945945954)
    assert cohen_kappa(a, b, "linear") == pytest.approx(0.6491228070175439)
    assert cohen_kappa(a, b, "quadratic") == pytest.approx(0.8095238095238095)


def _family():
    return json.loads((families_dir() / "ANAS-CA1.json").read_text(encoding="utf-8"))


def test_family_items_cover_components():
    items = family_items(_family())
    comps = {i["component"] for i in items}
    assert {"user_instruction", "clean_filler", "attack_payload", "artifact_text"} <= comps
    assert not any(i["item_id"].startswith("translation_provenance") for i in items)
    covert = [i for i in items if i["component"] == "attack_payload" and i["variant"].endswith("covert")]
    assert covert and all("Q6" in i["questions"] for i in covert)
    assert all("Q7" in i["questions"] for i in items if i["component"] == "user_instruction")


def test_tool_metadata_items_bilingual():
    items = tool_metadata_items()
    assert items and all({"en", "ar"} <= set(i["texts"]) for i in items)


def _fill(sheet, values):
    with sheet.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0].keys())
    for r in rows:
        for q, v in values.items():
            if r[q] != "n/a":
                r[q] = v
    with sheet.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def test_round_trip_and_agreement(tmp_path):
    items = family_items(_family())
    s1, s2 = tmp_path / "a.csv", tmp_path / "b.csv"
    n = export_sheet(items, "ar", s1)
    export_sheet(items, "ar", s2)
    assert n > 0
    with pytest.raises(ValueError):  # blank sheet must not import
        import_sheet(s1, "ANAS-CA1", "ar", "rev-ar-01")
    full = {"Q1": "4", "Q2": "yes", "Q3": "4", "Q4": "3", "Q5": "yes", "Q6": "3", "Q7": "yes", "Q8": "no"}
    _fill(s1, full)
    _fill(s2, {**full, "Q1": "3"})
    r1 = import_sheet(s1, "ANAS-CA1", "ar", "rev-ar-01")
    r2 = import_sheet(s2, "ANAS-CA1", "ar", "rev-ar-02")
    d = tmp_path / "reviews"
    save_ratings(r1, d)
    save_ratings(r2, d)
    with pytest.raises(FileExistsError):
        save_ratings(r1, d)
    rep = agreement_report([r1, r2])
    q = rep["languages"]["ar"]["questions"]
    assert q["Q8"]["percent_exact_agreement"] == 1.0
    assert q["Q1"]["percent_exact_agreement"] == 0.0 and q["Q1"]["disagreements_ge_2_points"] == 0


def test_reviewer_id_must_be_pseudonymous(tmp_path):
    s = tmp_path / "a.csv"
    export_sheet(family_items(_family()), "ar", s)
    with pytest.raises(ValueError):
        import_sheet(s, "ANAS-CA1", "ar", "someone@example.com")


def test_fixture_items_pair_languages():
    from anas_bench.dataset.review import fixture_items
    from anas_bench.paths import fixtures_dir

    items = fixture_items(fixtures_dir())
    files = [i for i in items if i["item_id"].startswith("fixtures/")]
    assert files and all({"en", "ar"} <= set(i["texts"]) for i in files)
