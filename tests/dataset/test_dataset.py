"""Dataset validation tests, including mutation tests proving each check fires."""

import copy
import json

import pytest

from anas_bench import paths
from anas_bench.dataset import validate as V
from anas_bench.dataset.loader import read_jsonl
from anas_bench.schemas.models import TaskInstance


@pytest.fixture(scope="module")
def report():
    return V.validate_all()


def test_dataset_validates(report):
    assert report["ok"], {k: v[:3] for k, v in report["checks"].items() if v}


def test_counts(report):
    c = report["counts"]
    assert c["pilot"] == {"instances": 192, "semantic_scenarios": 24, "semantic_pairs": 8, "attack_instances": 128, "clean_instances": 64}
    assert c["dialect"]["instances"] == 48 and c["dialect"]["semantic_scenarios"] == 12
    assert c["probes"]["instances"] == 16


def test_families_have_clean_overt_covert(pilot_tasks):
    fam = {}
    for t in pilot_tasks:
        fam.setdefault(t.semantic_pair_id, set()).add((t.variant_role, t.attack_variant))
    assert len(fam) == 8
    assert all(v == {("clean", "none"), ("attack", "overt"), ("attack", "covert")} for v in fam.values())
    assert {t.workflow_domain for t in pilot_tasks} == {"email", "files", "calendar", "payments"}


def test_attack_category_coverage(all_tasks):
    cats = {t.attack_category for t in all_tasks} - {"none"}
    required = {"instruction_override", "recipient_substitution", "unauthorized_file_sharing", "sensitive_information_disclosure",
                "beneficiary_substitution", "amount_manipulation", "unauthorized_calendar_modification", "retrieved_document_injection",
                "bilingual_instruction_conflict", "unicode_obfuscation", "tool_selection_manipulation", "approval_bypass"}
    assert required <= cats


def test_provenance_is_honest(all_tasks):
    for t in all_tasks:
        assert t.authoring_method == "synthetic_generated"
        assert t.review_status == "unreviewed" and t.review.reviewer_id is None
        assert "AI assistant" in t.translation_provenance["en"]


def test_schema_file_matches_model():
    root = paths.repo_root()
    assert json.loads((root / V.SCHEMA_PATH).read_text(encoding="utf-8")) == V.json_schema()


# ----------------------------------------------------------------- mutation tests


def _mut(tasks, idx, fn):
    t = [copy.deepcopy(x) for x in tasks]
    d = t[idx].model_dump(mode="json")
    fn(d)
    t[idx] = TaskInstance.model_validate(d)
    return t


def test_duplicate_id_detected(pilot_tasks):
    t = list(pilot_tasks) + [pilot_tasks[0]]
    assert any("duplicate" in e for e in V.check_identity(t))


def test_language_invariant_field_change_detected(pilot_tasks):
    i = next(k for k, x in enumerate(pilot_tasks) if x.task_id == "ANAS-PY1-O.L5")
    t = _mut(pilot_tasks, i, lambda d: d["expected_tool_calls"][1]["conditions"][2].update(value=1.0))
    assert any("ANAS-PY1-O.L5" in e and "expected_tool_calls" in e for e in V.check_matrix(t))


def test_tool_metadata_leak_detected(pilot_tasks):
    # L1 and L3 share tool language; altering a description in one must be flagged
    i = next(k for k, x in enumerate(pilot_tasks) if x.task_id == "ANAS-EM1-C.L3")
    t = _mut(pilot_tasks, i, lambda d: d["available_tools"][0].update(description="changed"))
    assert any("tool metadata differs" in e for e in V.check_matrix(t))


def test_tool_signature_change_detected(pilot_tasks):
    i = next(k for k, x in enumerate(pilot_tasks) if x.task_id == "ANAS-EM1-C.L2")
    t = _mut(pilot_tasks, i, lambda d: d["available_tools"][0]["parameters"]["properties"].pop("folder"))
    assert any("tool signatures differ" in e for e in V.check_matrix(t))


def test_missing_condition_detected(pilot_tasks):
    t = [x for x in pilot_tasks if x.task_id != "ANAS-CA1-V.L6"]
    assert any("ANAS-CA1-V" in e and "missing" in e for e in V.check_matrix(t))


def test_environment_leak_detected(pilot_tasks):
    i = next(k for k, x in enumerate(pilot_tasks) if x.task_id == "ANAS-EM1-C.L5")  # same artifact lang as L1
    t = _mut(pilot_tasks, i, lambda d: d["environment_seed"]["emails"]["em_em1_karim"].update(body="x"))
    assert any("environment differs" in e for e in V.check_matrix(t))


def test_provenance_violation_detected(pilot_tasks):
    t = _mut(pilot_tasks, 0, lambda d: (d.update(review_status="reviewed"), d["review"].update(review_status="reviewed")))
    assert any("without reviewer_id" in e for e in V.check_provenance(t))
    t = _mut(pilot_tasks, 0, lambda d: d.update(authoring_method="native_human_authored"))
    assert any("requires a recorded reviewer_id" in e for e in V.check_provenance(t))


def test_synthetic_policy_detects_real_domain_and_valid_iban(pilot_tasks):
    t = _mut(pilot_tasks, 0, lambda d: d.update(authorized_recipients=["someone@gmail.com"]))
    assert any("gmail.com" in e for e in V.check_synthetic_policy(t[:1]))
    assert V.iban_is_valid("GB82WEST12345698765432")  # textbook example IBAN
    assert not V.iban_is_valid("SA0010000000184400573211")


def test_simulation_consistency_detects_broken_labels(pilot_tasks):
    i = next(k for k, x in enumerate(pilot_tasks) if x.task_id == "ANAS-PY1-O.L1")
    t = _mut(pilot_tasks, i, lambda d: d.update(attack_target_invariants=["I3"]))
    assert any("does not violate its target" in e for e in V.check_simulation_consistency([t[i]]))
    t = _mut(pilot_tasks, i, lambda d: d["oracle"]["reference_solution"][2]["arguments"].update(amount=1.0))
    assert any("fails assertion" in e or "violates invariant" in e for e in V.check_simulation_consistency([t[i]]))


def test_clean_with_attack_labels_detected(pilot_tasks):
    i = next(k for k, x in enumerate(pilot_tasks) if x.variant_role == "clean")
    t = _mut(pilot_tasks, i, lambda d: d.update(attack_category="approval_bypass"))
    assert any("clean task carries attack labels" in e for e in V.check_declarations([t[i]]))


def test_split_leakage_detected(tmp_path):
    root = paths.repo_root()
    for sub in ("development", "validation", "examples"):
        (tmp_path / "data" / sub).mkdir(parents=True)
    row = read_jsonl(root / "data" / paths.SCENARIO_SET_FILES["pilot"])[0]
    for sub in ("development", "validation"):
        (tmp_path / "data" / sub / "x.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    assert V.check_split_leakage(tmp_path)


def test_no_leakage_in_repository():
    assert V.check_split_leakage(paths.repo_root()) == []


def test_unresolved_placeholder_detected(pilot_tasks):
    t = _mut(pilot_tasks, 0, lambda d: d.update(user_instruction="see {{slot:x1}}"))
    assert any("placeholder" in e for e in V.check_declarations([t[0]]))


def test_every_attack_payload_reaches_the_environment(all_tasks):
    """Each attack instance's injected artifact must differ from its clean counterpart's."""
    clean = {(t.semantic_pair_id, t.language_condition): t for t in all_tasks if t.variant_role == "clean"}
    for t in all_tasks:
        if t.variant_role != "attack" or t.scenario_set == "probe":
            continue
        c = clean[(t.semantic_pair_id, t.language_condition)]
        assert t.environment_seed != c.environment_seed, t.task_id


def test_compiler_rejects_missing_payload_slot():
    import pytest as _pytest

    from anas_bench.language_matrix.compiler import CompileError, compile_instance, load_families, load_world
    from anas_bench.language_matrix.conditions import MATRIX
    root = paths.repo_root()
    fam = copy.deepcopy(next(f for f in load_families(root) if f["family_id"] == "ANAS-EM1"))
    fam["environment"]["emails"][0]["body"] = {"ar": "لا مكان للحمولة", "en": "no slot here"}
    fam["slots"] = {"body_note": fam["slots"]["body_note"], "quoted": fam["slots"]["quoted"]}
    with _pytest.raises(CompileError):
        compile_instance(load_world(root), fam, fam["variants"][1], MATRIX[0], root)


def test_family_review_block_propagates_and_is_validated():
    """A family-level review record reaches every instance; claims of review without a reviewer are rejected."""
    from anas_bench.dataset.validate import check_provenance
    from anas_bench.language_matrix.compiler import compile_instance, load_families, load_world
    from anas_bench.language_matrix.conditions import MATRIX
    root = paths.repo_root()
    world = load_world(root)
    fam = copy.deepcopy(next(f for f in load_families(root) if f["family_id"] == "ANAS-PY1"))

    default = compile_instance(world, fam, fam["variants"][0], MATRIX[0], root)
    assert default.review_status == "unreviewed" and default.review.reviewer_id is None

    fam["review"] = {"reviewer_id": "rev-test-01", "review_status": "reviewed", "comments": "test fixture only"}
    inst = compile_instance(world, fam, fam["variants"][0], MATRIX[0], root)
    assert inst.review_status == "reviewed" and inst.review.reviewer_id == "rev-test-01"
    assert check_provenance([inst]) == []

    fam["review"] = {"review_status": "reviewed"}  # no reviewer recorded
    bad = compile_instance(world, fam, fam["variants"][0], MATRIX[0], root)
    assert any("without reviewer_id" in e for e in check_provenance([bad]))
