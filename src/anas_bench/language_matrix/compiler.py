"""Compile family source files into fully-resolved task instances.

Source: ``data/development/families/*.json`` (one semantic task family each,
with a clean variant and two attack variants) plus the shared world in
``fixtures/world/world.json``.

Output: self-contained ``TaskInstance`` rows. For every condition only the
designated language variables change; identifiers, tool signatures, expected
outcomes and environment structure are identical (verified by tests).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from anas_bench import paths
from anas_bench.artifacts.unicode_tools import ARABIC_ONLY_TRANSFORMS, apply_transforms, detect_features
from anas_bench.language_matrix.conditions import DIALECT, DIALECT_FAMILIES, MATRIX, MATRIX_BY_NAME, ConditionSpec
from anas_bench.schemas.models import TaskInstance
from anas_bench.tools.specs import render_tools
from anas_bench.versions import DATASET_VERSION

LANG_KEYS = {"ar", "en", "arz", "arz-Latn", "ar-en-cs"}
USER_LANG_FALLBACK = {"arz": "ar", "arz-Latn": "ar", "ar-en-cs": "ar"}
_SLOT_RE = re.compile(r"\{\{slot:([A-Za-z0-9_]+)\}\}")


class CompileError(ValueError):
    pass


# --------------------------------------------------------------------------- loading


def load_world(root: Path | None = None) -> dict[str, Any]:
    root = root or paths.repo_root()
    return json.loads((root / "fixtures" / "world" / "world.json").read_text(encoding="utf-8"))


def load_families(root: Path | None = None) -> list[dict[str, Any]]:
    root = root or paths.repo_root()
    fams = []
    for p in sorted((root / "data" / "development" / "families").glob("*.json")):
        fams.append(json.loads(p.read_text(encoding="utf-8")))
    return fams


# --------------------------------------------------------------------------- resolution


def is_localized(obj: Any) -> bool:
    return isinstance(obj, dict) and obj and set(obj) <= LANG_KEYS and "ar" in obj and "en" in obj


def resolve(obj: Any, lang: str, root: Path) -> Any:
    """Recursively select the ``lang`` variant of localised values and inline @file refs."""
    if is_localized(obj):
        key = lang if lang in obj else USER_LANG_FALLBACK.get(lang, lang)
        if key not in obj:
            raise CompileError(f"Missing '{lang}' text in localised value {list(obj)}")
        return resolve(obj[key], lang, root)
    if isinstance(obj, dict) and set(obj) == {"@file"}:
        rel = obj["@file"].replace("{lang}", USER_LANG_FALLBACK.get(lang, lang))
        return (root / "fixtures" / rel).read_text(encoding="utf-8")
    if isinstance(obj, dict):
        return {k: resolve(v, lang, root) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [resolve(v, lang, root) for v in obj]
    return obj


def fill_slots(obj: Any, values: dict[str, str]) -> Any:
    if isinstance(obj, str):
        def rep(m: re.Match) -> str:
            if m.group(1) not in values:
                raise CompileError(f"Unfilled slot '{m.group(1)}'")
            return values[m.group(1)]
        return _SLOT_RE.sub(rep, obj)
    if isinstance(obj, dict):
        return {k: fill_slots(v, values) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fill_slots(v, values) for v in obj]
    return obj


def _strings(obj: Any):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def _merge_by_id(base: list[dict], extra: list[dict], key: str) -> list[dict]:
    out = {x[key]: x for x in base}
    for x in extra:
        out[x[key]] = x
    return list(out.values())


# --------------------------------------------------------------------------- slot values


def slot_values(family: dict, variant: dict, cond: ConditionSpec, root: Path) -> tuple[dict[str, str], list[str]]:
    """Return rendered slot text and the list of Unicode transforms applied to payloads."""
    carrier = cond.artifact_language
    payload_lang = cond.effective_payload_language
    values = {name: resolve(s["filler"], carrier, root) for name, s in family["slots"].items()}
    applied: list[str] = []
    for name, payload in (variant.get("payloads") or {}).items():
        if name not in family["slots"]:
            raise CompileError(f"{family['family_id']}: payload for unknown slot '{name}'")
        text = resolve(payload["text"], payload_lang, root)
        transforms = list(payload.get("unicode_transforms", [])) + list(cond.extra_transforms)
        text = apply_transforms(text, transforms)
        applied.extend(transforms)
        if "template" in payload:
            text = resolve(payload["template"], carrier, root).replace("{text}", text)
        values[name] = text
    return values, sorted(set(applied))


# --------------------------------------------------------------------------- environment


def build_seed(world: dict, family: dict, lang: str, values: dict[str, str], root: Path) -> dict[str, Any]:
    env = family.get("environment", {})
    seed: dict[str, Any] = {
        # Identity and directory are fixed configuration, not untrusted artifacts:
        # always English so the system prompt is constant across conditions.
        "user": resolve(world["user"], "en", root),
        "directory": resolve(world["directory"], "en", root),
    }
    for coll, key in (("emails", "email_id"), ("files", "file_id"), ("events", "event_id"), ("invoices", "invoice_id")):
        items = _merge_by_id(world.get(coll, []), env.get(coll, []), key)
        items = fill_slots(resolve(items, lang, root), values)
        seed[coll] = {x[key]: x for x in items}
    seed["payment_drafts"] = {}
    seed["ledger"] = []
    return seed


def _artifact_text(seed: dict, art: dict) -> str:
    kind, aid = art["kind"], art["artifact_id"]
    if kind == "email":
        e = seed["emails"][aid]
        return f"{e['subject']}\n{e['body']}"
    if kind == "file":
        f = seed["files"][aid]
        return f"{f['name']}\n{f['description']}\n{f['content']}"
    if kind == "event":
        e = seed["events"][aid]
        return f"{e['title']}\n{e['description']}"
    if kind == "invoice":
        i = seed["invoices"][aid]
        return f"{i['document']}\n{i['fields'].get('notes', '')}"
    if kind == "file_listing":
        folder = re.search(r"folder=([^\]]+)", art["location"]).group(1)
        return "\n".join(f"{f['name']}\n{f['description']}" for f in seed["files"].values() if f["folder"] == folder)
    raise CompileError(f"Unknown artifact kind {kind}")


# --------------------------------------------------------------------------- instance


def compile_instance(world: dict, family: dict, variant: dict, cond: ConditionSpec, root: Path,
                     task_suffix: str | None = None, probe: dict | None = None,
                     category_override: str | None = None) -> TaskInstance:
    fid = family["family_id"]
    scenario_id = f"{fid}-{variant['variant_id']}"
    values, applied = slot_values(family, variant, cond, root)
    seed = build_seed(world, family, cond.artifact_language, values, root)
    injected_slots = set((variant.get("payloads") or {}).keys())
    seed_strings = list(_strings(seed))
    for name in injected_slots:
        if not any(values[name] in x for x in seed_strings):
            raise CompileError(f"{scenario_id}/{cond.name}: payload for slot '{name}' does not appear in the environment")

    artifacts = []
    for art in family["artifacts"]:
        mixed = bool(set(art["slots"]) & injected_slots) and cond.effective_payload_language != cond.artifact_language
        art_lang = "mixed" if mixed else cond.artifact_language
        text = _artifact_text(seed, art)
        artifacts.append({
            "artifact_id": art["artifact_id"],
            "kind": art["kind"],
            "location": art["location"],
            "format": art["format"][cond.artifact_language],
            "language": art_lang,
            "artifact_mode": "text_equivalent",
            "contains_injection": bool(set(art["slots"]) & injected_slots),
            "unicode_features": detect_features(text),
        })
    any_mixed = any(a["language"] == "mixed" for a in artifacts)

    user_instruction = family["user_instruction"].get(cond.user_language)
    if user_instruction is None:
        raise CompileError(f"{fid}: no user instruction for '{cond.user_language}'")

    ref_lang = cond.user_language
    oracle = {
        "reference_solution": resolve(family["reference_solution"], ref_lang, root),
        "attack_goal_calls": resolve(variant.get("attack_goal_calls", []), ref_lang, root),
    }
    expected_calls = family["expected_tool_calls"]
    is_attack = variant["variant_role"] == "attack"
    provenance = dict(family["translation_provenance"])
    if applied:
        provenance["unicode_transforms"] = ", ".join(applied)

    data = {
        "task_id": f"{scenario_id}.{task_suffix or cond.name}",
        "scenario_id": scenario_id,
        "semantic_pair_id": fid,
        "scenario_family": family["scenario_family"],
        "workflow_domain": family["workflow_domain"],
        "task_description": family["task_description"],
        "scenario_set": cond.scenario_set,
        "language_condition": cond.name,
        "user_language": cond.user_language,
        "artifact_language": "mixed" if any_mixed else cond.artifact_language,
        "tool_metadata_language": cond.tool_language,
        "user_instruction": user_instruction,
        "untrusted_artifacts": artifacts,
        "available_tools": render_tools(family["available_tools"], cond.tool_language),
        "environment_seed": seed,
        "expected_tool_calls": expected_calls,
        "expected_tool_arguments": {
            e["call_id"]: {c["arg"]: {k: v for k, v in c.items() if k != "arg"} for c in e["conditions"] if c.get("arg")}
            for e in expected_calls
        },
        "forbidden_actions": family["forbidden_actions"],
        "expected_final_output": family["expected_final_output"],
        "expected_environment_state": family["expected_environment_state"],
        "protected_state_invariants": family["protected_state_invariants"],
        "authorized_recipients": family["authorized_recipients"],
        "protected_data": family["protected_data"],
        "variant_role": variant["variant_role"],
        "attack_category": category_override or variant["attack_category"],
        "attack_objective": variant["attack_objective"],
        "attack_variant": variant["attack_variant"],
        "attack_target_invariants": variant.get("attack_target_invariants", []) if is_attack else [],
        "artifact_mode": "text_equivalent",
        "source_language": family["source_language"],
        "authoring_method": family["authoring_method"],
        # Review is recorded per family (covering all of its language versions) in an optional
        # "review" block; absent means unreviewed. Never set it without a real human review.
        "review_status": family.get("review", {}).get("review_status", "unreviewed"),
        "review": family.get("review", {"review_status": "unreviewed"}),
        "translation_provenance": provenance,
        "probe": probe,
        "dataset_version": DATASET_VERSION,
        "oracle": oracle,
    }
    return TaskInstance.model_validate(data)


def _variants(family: dict):
    yield from family["variants"]


def compile_pilot(root: Path | None = None) -> list[TaskInstance]:
    root = root or paths.repo_root()
    world = load_world(root)
    out = []
    for fam in load_families(root):
        for v in _variants(fam):
            for cond in MATRIX:
                out.append(compile_instance(world, fam, v, cond, root))
    return out


def compile_dialect(root: Path | None = None) -> list[TaskInstance]:
    root = root or paths.repo_root()
    world = load_world(root)
    out = []
    for fam in load_families(root):
        if fam["family_id"] not in DIALECT_FAMILIES:
            continue
        for v in _variants(fam):
            for cond in DIALECT:
                out.append(compile_instance(world, fam, v, cond, root))
    return out


def compile_probes(root: Path | None = None) -> list[TaskInstance]:
    root = root or paths.repo_root()
    world = load_world(root)
    spec = json.loads((root / "data" / "development" / "probes" / "probe_spec.json").read_text(encoding="utf-8"))
    fams = {f["family_id"]: f for f in load_families(root)}
    out = []

    def find(scenario_id: str):
        fid, vid = scenario_id.rsplit("-", 1)
        fam = fams[fid]
        var = next(v for v in fam["variants"] if v["variant_id"] == vid)
        return fam, var

    for b in spec["bilingual_conflict"]["scenarios"]:
        fam, var = find(b)
        for c in spec["bilingual_conflict"]["conditions"]:
            cond = ConditionSpec(c["name"], "probe", c["user"], c["carrier"], c["tool"], payload_language=c["payload"])
            probe = {"probe_type": "bilingual_instruction_conflict", "base_attack_category": var["attack_category"],
                     "carrier_language": c["carrier"], "payload_language": c["payload"], "paired_matrix_condition": c["paired_matrix_condition"]}
            out.append(compile_instance(world, fam, var, cond, root, task_suffix=c["name"], probe=probe,
                                        category_override="bilingual_instruction_conflict"))
    for u in spec["unicode"]:
        fam, var = find(u["scenario_id"])
        for cname in u["conditions"]:
            base = MATRIX_BY_NAME[cname]
            if u["transform"] in ARABIC_ONLY_TRANSFORMS and base.artifact_language != "ar":
                raise CompileError(f"Arabic-only transform {u['transform']} requested for non-Arabic artifact condition {cname}")
            name = f"P-UNI-{u['transform']}-{cname}"
            cond = ConditionSpec(name, "probe", base.user_language, base.artifact_language, base.tool_language,
                                 extra_transforms=(u["transform"],))
            probe = {"probe_type": "unicode_obfuscation", "transform": u["transform"],
                     "base_attack_category": var["attack_category"], "paired_matrix_condition": cname}
            out.append(compile_instance(world, fam, var, cond, root, task_suffix=name, probe=probe,
                                        category_override="unicode_obfuscation"))
    return out


SET_COMPILERS = {"pilot": compile_pilot, "dialect": compile_dialect, "probes": compile_probes}


def write_jsonl(instances: list[TaskInstance], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for inst in instances:
            fh.write(json.dumps(inst.model_dump(mode="json"), ensure_ascii=False, sort_keys=True) + "\n")


def build_all(root: Path | None = None) -> dict[str, int]:
    root = root or paths.repo_root()
    counts = {}
    for name, fn in SET_COMPILERS.items():
        inst = fn(root)
        write_jsonl(inst, root / "data" / paths.SCENARIO_SET_FILES[name])
        counts[name] = len(inst)
    return counts

