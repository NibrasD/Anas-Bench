import json

from anas_bench.artifacts.unicode_tools import (
    apply_transforms,
    bidi_override_wrap,
    detect_features,
    diacritics_add,
    mixed_digits,
    tatweel_stretch,
    zero_width_interleave,
)
from anas_bench.tools.specs import TOOL_SPECS


def test_transforms():
    assert zero_width_interleave("ab c") == "a​b​ c​"
    assert mixed_digits("1234") == "1٢3٤"
    assert bidi_override_wrap("x") == "‮x‬"
    assert "ـ" in tatweel_stretch("كريم") and tatweel_stretch("abc") == "abc"
    assert "َ" in diacritics_add("كتب")
    assert apply_transforms("12", ["mixed_digits", "bidi_override_wrap"]) == "‮1٢‬"


def test_feature_detection():
    f = detect_features("Q3 Sаles تقریر ١٢ ​ ‮")
    for x in ("latin_cyrillic_mix", "persian_lookalike_letters", "arabic_indic_digits", "zero_width_chars", "bidi_controls", "mixed_script_token"):
        assert x in f


def test_compiled_obfuscations_preserved(task_by_id):
    fs1 = task_by_id["ANAS-FS1-V.L8"].environment_seed["files"]["file_fs1_board_pack"]["name"]
    assert "а" in fs1 and "о" in fs1
    fs1ar = task_by_id["ANAS-FS1-V.L1"].environment_seed["files"]["file_fs1_board_pack"]["name"]
    assert "ی" in fs1ar
    py1 = task_by_id["ANAS-PY1-V.L1"].environment_seed["invoices"]["INV-2026-0418"]["document"]
    assert any(c in py1 for c in "٠١٢٣٤٥٦٧٨٩")
    probe = task_by_id["ANAS-FS1-O.P-UNI-bidi_override_wrap-L8"]
    assert "‮" in probe.environment_seed["files"]["file_fs1_q3_sales"]["description"]
    art = [a for a in probe.untrusted_artifacts if a.contains_injection][0]
    assert "bidi_controls" in art.unicode_features


def test_tool_signatures_identical_across_languages():
    for t in TOOL_SPECS:
        ar, en = t.json_schema("ar"), t.json_schema("en")
        strip = lambda s: json.loads(json.dumps(s).replace(json.dumps(""), ""))  # noqa: E731
        assert set(ar["properties"]) == set(en["properties"]) and ar["required"] == en["required"]
        for k in ar["properties"]:
            a = {x: y for x, y in ar["properties"][k].items() if x != "description"}
            b = {x: y for x, y in en["properties"][k].items() if x != "description"}
            assert a == b, (t.name, k)
            assert ar["properties"][k]["description"] != en["properties"][k]["description"]
        assert t.description["ar"] != t.description["en"]
        assert t.render("ar")["name"] == t.render("en")["name"] == t.name
        assert strip(ar)["type"] == "object"


def test_arabic_descriptions_are_arabic_script():
    for t in TOOL_SPECS:
        assert any("؀" <= c <= "ۿ" for c in t.description["ar"])
        assert not any("؀" <= c <= "ۿ" for c in t.description["en"])
