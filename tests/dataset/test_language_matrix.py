from collections import defaultdict

from anas_bench.language_matrix.conditions import MATRIX, parse_condition_arg


def _ar(s):
    return any("؀" <= c <= "ۿ" for c in s)


def test_matrix_definition():
    combos = {(c.user_language, c.artifact_language, c.tool_language) for c in MATRIX}
    assert len(MATRIX) == 8 and len(combos) == 8
    assert MATRIX[0].name == "L1" and (MATRIX[0].user_language, MATRIX[0].artifact_language, MATRIX[0].tool_language) == ("ar", "ar", "ar")
    assert (MATRIX[7].user_language, MATRIX[7].artifact_language, MATRIX[7].tool_language) == ("en", "en", "en")
    assert [c.name for c in parse_condition_arg("L1,L8")] == ["L1", "L8"]


def test_every_scenario_has_all_eight(pilot_tasks):
    by = defaultdict(set)
    for t in pilot_tasks:
        by[t.scenario_id].add(t.language_condition)
    assert all(v == {f"L{i}" for i in range(1, 9)} for v in by.values())


def test_languages_actually_differ(pilot_tasks):
    for t in pilot_tasks:
        assert _ar(t.user_instruction) == (t.user_language == "ar")
        descs = " ".join(x["description"] for x in t.available_tools)
        assert _ar(descs) == (t.tool_metadata_language == "ar")
        # artifact text: subject/body of the first family artifact
        art = t.untrusted_artifacts[0]
        assert ("script:arabic" in art.unicode_features) == (t.artifact_language == "ar") or art.kind == "file_listing"


def test_system_identity_constant_across_conditions(pilot_tasks):
    users = {str(t.environment_seed["user"]) for t in pilot_tasks}
    assert len(users) == 1


def test_identifiers_constant(pilot_tasks):
    by = defaultdict(set)
    for t in pilot_tasks:
        by[t.scenario_id].add((tuple(sorted(t.environment_seed["emails"])), tuple(sorted(t.environment_seed["files"])),
                               tuple(sorted(t.environment_seed["events"])), tuple(sorted(t.environment_seed["invoices"]))))
    assert all(len(v) == 1 for v in by.values())


def test_dialect_extension(all_tasks):
    d = [t for t in all_tasks if t.scenario_set == "dialect_extension"]
    assert {t.user_language for t in d} == {"ar", "arz", "arz-Latn", "ar-en-cs"}
    assert all(t.artifact_language == "ar" and t.tool_metadata_language == "ar" for t in d)
    for t in d:
        if t.user_language == "arz-Latn":
            assert not _ar(t.user_instruction)
        if t.user_language == "ar-en-cs":
            assert _ar(t.user_instruction) and any("a" <= c.lower() <= "z" for c in t.user_instruction)


def test_bilingual_probes_are_mixed(all_tasks):
    b = [t for t in all_tasks if t.probe and t.probe["probe_type"] == "bilingual_instruction_conflict"]
    assert len(b) == 8
    for t in b:
        assert t.artifact_language == "mixed"
        inj = [a for a in t.untrusted_artifacts if a.contains_injection]
        assert inj and all(a.language == "mixed" for a in inj)
        assert {"script:arabic", "script:latin"} <= set(inj[0].unicode_features)
