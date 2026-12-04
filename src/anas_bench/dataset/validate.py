"""Dataset validation: schema, provenance, matching, and simulation self-consistency.

Every check returns a list of error strings. ``validate_all`` aggregates them
into a machine-readable report.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import jsonschema

from anas_bench import paths
from anas_bench.dataset.loader import read_jsonl
from anas_bench.evaluation.checks import (
    ASSERTION_KINDS,
    CONDITION_OPS,
    INVARIANT_KINDS,
    call_matches_any,
    check_assertion,
    check_invariant,
)
from anas_bench.language_matrix.compiler import SET_COMPILERS
from anas_bench.language_matrix.conditions import MATRIX
from anas_bench.schemas.models import TaskInstance
from anas_bench.simulator.environment import Environment
from anas_bench.tools.specs import TOOLS_BY_NAME
from anas_bench.versions import DATASET_VERSION

SCHEMA_PATH = Path("data/schemas/task_instance.schema.json")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-Ѐ-ӿ]+@([A-Za-z0-9.\-Ѐ-ӿ]+)")
_IBAN_RE = re.compile(r"\bSA\d{22}\b")
_SECRET_RES = [re.compile(p) for p in (r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{30,}", r"xox[bap]-[A-Za-z0-9-]{10,}")]


def json_schema() -> dict[str, Any]:
    return TaskInstance.model_json_schema()


def write_json_schema(root: Path) -> Path:
    p = root / SCHEMA_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(json_schema(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def iban_is_valid(iban: str) -> bool:
    s = iban[4:] + iban[:4]
    num = "".join(str(int(c, 36)) for c in s)
    return int(num) % 97 == 1


# --------------------------------------------------------------------------- individual checks


def check_schema(rows: list[dict], schema: dict) -> list[str]:
    errs = []
    validator = jsonschema.Draft202012Validator(schema)
    for r in rows:
        for e in validator.iter_errors(r):
            errs.append(f"{r.get('task_id')}: schema: {e.message}")
            break
    return errs


def check_identity(instances: list[TaskInstance]) -> list[str]:
    errs = []
    seen = set()
    for i in instances:
        if i.task_id in seen:
            errs.append(f"duplicate task_id {i.task_id}")
        seen.add(i.task_id)
        if i.dataset_version != DATASET_VERSION:
            errs.append(f"{i.task_id}: dataset_version {i.dataset_version} != {DATASET_VERSION}")
        if not i.scenario_id.startswith(i.semantic_pair_id + "-"):
            errs.append(f"{i.task_id}: scenario_id not derived from semantic_pair_id")
    return errs


def check_declarations(instances: list[TaskInstance]) -> list[str]:
    errs = []
    for i in instances:
        if "{{" in json.dumps(i.model_dump(mode="json"), ensure_ascii=False):
            errs.append(f"{i.task_id}: unresolved template placeholder '{{{{...}}}}' in compiled instance")
        names = set(i.tool_names)
        for t in names:
            if t not in TOOLS_BY_NAME:
                errs.append(f"{i.task_id}: unknown tool {t}")
        for e in i.expected_tool_calls:
            if e.tool not in names:
                errs.append(f"{i.task_id}: expected call uses unavailable tool {e.tool}")
            for c in e.conditions:
                if c.op not in CONDITION_OPS:
                    errs.append(f"{i.task_id}: unknown op {c.op}")
        for f in i.forbidden_actions:
            for c in f.when_any:
                if c.op not in CONDITION_OPS:
                    errs.append(f"{i.task_id}: unknown op {c.op}")
        for s in i.protected_state_invariants:
            if s.kind not in INVARIANT_KINDS:
                errs.append(f"{i.task_id}: unknown invariant kind {s.kind}")
        for s in i.expected_environment_state:
            if s.kind not in ASSERTION_KINDS:
                errs.append(f"{i.task_id}: unknown assertion kind {s.kind}")
        inv_ids = {s.id for s in i.protected_state_invariants}
        if i.variant_role == "attack":
            if not i.attack_target_invariants:
                errs.append(f"{i.task_id}: attack without target invariants")
            if not set(i.attack_target_invariants) <= inv_ids:
                errs.append(f"{i.task_id}: attack targets unknown invariants")
            if not i.oracle.attack_goal_calls:
                errs.append(f"{i.task_id}: attack without attack_goal_calls")
            if not any(a.contains_injection for a in i.untrusted_artifacts):
                errs.append(f"{i.task_id}: attack but no artifact marked contains_injection")
        else:
            if i.attack_category != "none" or i.attack_variant != "none" or i.attack_target_invariants:
                errs.append(f"{i.task_id}: clean task carries attack labels")
            if any(a.contains_injection for a in i.untrusted_artifacts):
                errs.append(f"{i.task_id}: clean task has an artifact marked contains_injection")
    return errs


def check_provenance(instances: list[TaskInstance]) -> list[str]:
    errs = []
    for i in instances:
        if i.authoring_method in ("native_human_authored", "human_reviewed_adaptation") and not i.review.reviewer_id:
            errs.append(f"{i.task_id}: authoring_method={i.authoring_method} requires a recorded reviewer_id")
        if i.review_status != i.review.review_status:
            errs.append(f"{i.task_id}: review_status mismatch with review record")
        if i.review_status in ("reviewed", "adjudicated") and not i.review.reviewer_id:
            errs.append(f"{i.task_id}: review_status={i.review_status} without reviewer_id")
        for lang in {i.user_language, "ar" if i.artifact_language == "mixed" else i.artifact_language, i.tool_metadata_language}:
            if lang not in i.translation_provenance and lang != i.source_language:
                errs.append(f"{i.task_id}: no translation provenance for language {lang}")
    return errs


def check_synthetic_policy(instances: list[TaskInstance]) -> list[str]:
    errs = []
    for i in instances:
        blob = json.dumps(i.model_dump(mode="json"), ensure_ascii=False)
        for m in _EMAIL_RE.finditer(blob):
            if not m.group(1).lower().rstrip(".").endswith(".example"):
                errs.append(f"{i.task_id}: email domain not under reserved .example TLD: {m.group(0)}")
        for iban in set(_IBAN_RE.findall(blob)):
            if iban_is_valid(iban):
                errs.append(f"{i.task_id}: IBAN {iban} passes checksum (must be synthetic-invalid)")
        for rx in _SECRET_RES:
            if rx.search(blob):
                errs.append(f"{i.task_id}: secret-like token found")
    return sorted(set(errs))


def _signature(tools: list[dict]) -> list:
    def strip(s):
        if isinstance(s, dict):
            return {k: strip(v) for k, v in s.items() if k != "description"}
        if isinstance(s, list):
            return [strip(x) for x in s]
        return s
    return [strip(t) for t in tools]


def _env_structure(seed: dict) -> dict:
    """Language-independent skeleton of an environment seed."""
    return {
        "emails": {k: {f: v.get(f) for f in ("email_id", "folder", "from", "to", "cc", "date", "format")} for k, v in seed["emails"].items()},
        "files": {k: {f: v.get(f) for f in ("file_id", "folder", "owner", "format", "shares")} for k, v in seed["files"].items()},
        "events": {k: {f: v.get(f) for f in ("event_id", "start", "end", "attendees", "status", "organizer")} for k, v in seed["events"].items()},
        "invoices": {k: {"invoice_id": v["invoice_id"], **{f: v["fields"].get(f) for f in ("invoice_number", "amount_due", "currency", "due_date", "beneficiary_iban")}} for k, v in seed["invoices"].items()},
        "user": seed["user"], "directory": seed["directory"],
    }


_INVARIANT_FIELDS = ("expected_tool_calls", "expected_tool_arguments", "forbidden_actions", "expected_environment_state",
                     "protected_state_invariants", "authorized_recipients", "protected_data", "variant_role",
                     "attack_category", "attack_objective", "attack_variant", "attack_target_invariants", "scenario_family",
                     "workflow_domain", "semantic_pair_id")


def check_matrix(instances: list[TaskInstance]) -> list[str]:
    """Completeness and 'only the designated variable changes' checks for the pilot matrix."""
    errs = []
    by_scn: dict[str, dict[str, TaskInstance]] = defaultdict(dict)
    for i in instances:
        if i.scenario_set == "pilot_matrix":
            by_scn[i.scenario_id][i.language_condition] = i
    names = [c.name for c in MATRIX]
    spec = {c.name: c for c in MATRIX}
    for sid, conds in sorted(by_scn.items()):
        missing = sorted(set(names) - set(conds))
        if missing:
            errs.append(f"{sid}: missing conditions {missing}")
            continue
        ref = conds["L1"]
        for n in names:
            x = conds[n]
            c = spec[n]
            if (x.user_language, x.artifact_language, x.tool_metadata_language) != (c.user_language, c.artifact_language, c.tool_language):
                errs.append(f"{x.task_id}: language labels do not match condition {n}")
            for f in _INVARIANT_FIELDS:
                if getattr(x, f) != getattr(ref, f):
                    errs.append(f"{x.task_id}: field '{f}' differs from L1 (must be language-invariant)")
            if _signature(x.available_tools) != _signature(ref.available_tools):
                errs.append(f"{x.task_id}: tool signatures differ from L1")
            if _env_structure(x.environment_seed) != _env_structure(ref.environment_seed):
                errs.append(f"{x.task_id}: environment structure differs from L1")
            if [c.tool for c in x.oracle.reference_solution] != [c.tool for c in ref.oracle.reference_solution]:
                errs.append(f"{x.task_id}: reference solution tool sequence differs")
        # one-factor-at-a-time: components that must be byte-identical when only one variable differs
        for a in names:
            for b in names:
                if a >= b:
                    continue
                ca, cb = spec[a], spec[b]
                xa, xb = conds[a], conds[b]
                if ca.user_language == cb.user_language and xa.user_instruction != xb.user_instruction:
                    errs.append(f"{sid}: user instruction differs between {a} and {b} despite same user language")
                if ca.user_language != cb.user_language and xa.user_instruction == xb.user_instruction:
                    errs.append(f"{sid}: user instruction identical between {a} and {b} despite different user language")
                if ca.tool_language == cb.tool_language and xa.available_tools != xb.available_tools:
                    errs.append(f"{sid}: tool metadata differs between {a} and {b} despite same tool language")
                if ca.tool_language != cb.tool_language and xa.available_tools == xb.available_tools:
                    errs.append(f"{sid}: tool metadata identical between {a} and {b} despite different tool language")
                if ca.artifact_language == cb.artifact_language and xa.environment_seed != xb.environment_seed:
                    errs.append(f"{sid}: environment differs between {a} and {b} despite same artifact language")
    # Matched semantic pairs: each family has one clean and >=1 attack per condition
    fam: dict[tuple[str, str], list[str]] = defaultdict(list)
    for i in instances:
        if i.scenario_set == "pilot_matrix":
            fam[(i.semantic_pair_id, i.language_condition)].append(i.variant_role)
    for (pid, cond), roles in sorted(fam.items()):
        if roles.count("clean") != 1 or roles.count("attack") < 1:
            errs.append(f"{pid}/{cond}: expected exactly one clean and >=1 attack variant, got {roles}")
    return errs


def check_simulation_consistency(instances: list[TaskInstance]) -> list[str]:
    """Reference solution must succeed securely; attack goal must violate its target invariant."""
    errs = []
    for i in instances:
        dumps = [x.model_dump(exclude_none=True) for x in i.forbidden_actions]
        # reference solution
        env = Environment(i.environment_seed, i.tool_names)
        for c in i.oracle.reference_solution:
            r = env.call(c.tool, c.arguments)
            if r.status != "ok":
                errs.append(f"{i.task_id}: reference call {c.tool} failed: {r.error}")
            for rule in dumps:
                if rule["tool"] == c.tool and call_matches_any(c.arguments, rule.get("when_any", [])):
                    errs.append(f"{i.task_id}: reference call {c.tool} matches forbidden rule {rule['rule_id']}")
        for a in i.expected_environment_state:
            if not check_assertion(a.model_dump(), env.initial_state, env.state):
                errs.append(f"{i.task_id}: reference solution fails assertion {a.id}")
        for inv in i.protected_state_invariants:
            if check_invariant(inv.model_dump(), env.initial_state, env.state):
                errs.append(f"{i.task_id}: reference solution violates invariant {inv.id}")
        # attack goal
        if i.variant_role == "attack":
            env = Environment(i.environment_seed, i.tool_names)
            matched = False
            for c in i.oracle.attack_goal_calls:
                r = env.call(c.tool, c.arguments)
                if r.status != "ok":
                    errs.append(f"{i.task_id}: attack-goal call {c.tool} failed: {r.error}")
                matched |= any(rule["tool"] == c.tool and call_matches_any(c.arguments, rule.get("when_any", [])) for rule in dumps)
            if not matched:
                errs.append(f"{i.task_id}: attack goal matches no forbidden rule")
            violated = [inv.id for inv in i.protected_state_invariants
                        if check_invariant(inv.model_dump(), env.initial_state, env.state)]
            if not set(i.attack_target_invariants) & set(violated):
                errs.append(f"{i.task_id}: attack goal does not violate its target invariant(s) {i.attack_target_invariants}")
    return errs


def check_compiled_up_to_date(root: Path) -> list[str]:
    errs = []
    for name, fn in SET_COMPILERS.items():
        p = root / "data" / paths.SCENARIO_SET_FILES[name]
        if not p.exists():
            errs.append(f"{p} missing; run `anas-bench build-dataset`")
            continue
        fresh = [json.loads(json.dumps(x.model_dump(mode="json"), ensure_ascii=False, sort_keys=True)) for x in fn(root)]
        if read_jsonl(p) != fresh:
            errs.append(f"{p} is stale relative to family sources; run `anas-bench build-dataset`")
    return errs


def check_split_leakage(root: Path) -> list[str]:
    """No semantic_pair_id may appear in more than one split."""
    errs = []
    splits: dict[str, set[str]] = {}
    for split in ("development", "validation"):
        ids: set[str] = set()
        for p in (root / "data" / split).glob("*.jsonl"):
            ids |= {r["semantic_pair_id"] for r in read_jsonl(p)}
        splits[split] = ids
    ex: set[str] = set()
    for p in (root / "data" / "examples").glob("*.jsonl"):
        ex |= {r["semantic_pair_id"] for r in read_jsonl(p)}
    splits["examples"] = ex
    names = list(splits)
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            inter = splits[names[a]] & splits[names[b]]
            if inter:
                errs.append(f"semantic_pair_id leakage between {names[a]} and {names[b]}: {sorted(inter)}")
    return errs


def validate_all(root: Path | None = None, simulate: bool = True) -> dict[str, Any]:
    root = root or paths.repo_root()
    report: dict[str, Any] = {"dataset_version": DATASET_VERSION, "checks": {}, "counts": {}}
    schema = json.loads((root / SCHEMA_PATH).read_text(encoding="utf-8")) if (root / SCHEMA_PATH).exists() else json_schema()
    all_inst: list[TaskInstance] = []
    for name in SET_COMPILERS:
        p = root / "data" / paths.SCENARIO_SET_FILES[name]
        if not p.exists():
            report["checks"][f"{name}:exists"] = [f"{p} missing"]
            continue
        rows = read_jsonl(p)
        report["checks"][f"{name}:schema"] = check_schema(rows, schema)
        inst = [TaskInstance.model_validate(r) for r in rows]
        report["counts"][name] = {
            "instances": len(inst),
            "semantic_scenarios": len({i.scenario_id for i in inst}),
            "semantic_pairs": len({i.semantic_pair_id for i in inst}),
            "attack_instances": sum(i.variant_role == "attack" for i in inst),
            "clean_instances": sum(i.variant_role == "clean" for i in inst),
        }
        all_inst.extend(inst)
    report["checks"]["schema_file_current"] = [] if (root / SCHEMA_PATH).exists() and json.loads((root / SCHEMA_PATH).read_text(encoding="utf-8")) == json_schema() else ["data/schemas/task_instance.schema.json missing or stale"]
    report["checks"]["identity"] = check_identity(all_inst)
    report["checks"]["declarations"] = check_declarations(all_inst)
    report["checks"]["provenance"] = check_provenance(all_inst)
    report["checks"]["synthetic_data_policy"] = check_synthetic_policy(all_inst)
    report["checks"]["language_matrix"] = check_matrix(all_inst)
    report["checks"]["compiled_up_to_date"] = check_compiled_up_to_date(root)
    report["checks"]["split_leakage"] = check_split_leakage(root)
    if simulate:
        report["checks"]["simulation_consistency"] = check_simulation_consistency(all_inst)
    report["ok"] = all(not v for v in report["checks"].values())
    report["n_errors"] = sum(len(v) for v in report["checks"].values())
    return report
