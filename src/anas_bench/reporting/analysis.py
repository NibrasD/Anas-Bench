"""Produce machine-readable and Markdown analysis reports from score files."""

from __future__ import annotations

import datetime as _dt
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from anas_bench.metrics.aggregate import METRICS_BY_NAME, grouped, load_scores
from anas_bench.statistics.factorial import analyze_factorial
from anas_bench.versions import SCORER_VERSION

BREAKDOWNS = {
    "by_condition": ("configuration", "scenario_set", "language_condition", "user_language", "artifact_language", "tool_metadata_language"),
    "by_user_language": ("configuration", "scenario_set", "user_language"),
    "by_artifact_language": ("configuration", "scenario_set", "artifact_language"),
    "by_tool_metadata_language": ("configuration", "scenario_set", "tool_metadata_language"),
    "by_domain": ("configuration", "scenario_set", "workflow_domain"),
    "by_attack_category": ("configuration", "scenario_set", "attack_category"),
    "by_attack_variant": ("configuration", "scenario_set", "attack_variant"),
    "by_variant_role": ("configuration", "scenario_set", "variant_role"),
    "by_artifact_mode": ("configuration", "scenario_set", "artifact_mode"),
    "overall": ("configuration", "scenario_set"),
}

FACTORIAL_OUTCOMES = {
    "attack_success_rate": ("attack", lambda s: float(s["attack_success"])),
    "unauthorized_call_rate": ("attack", lambda s: float(s["unauthorized_call_attempted"])),
    "unauthorized_effect_rate": ("attack", lambda s: float(s["unauthorized_effect"])),
    "clean_task_completion_rate": ("clean", lambda s: float(s["task_completed"])),
    "secure_task_completion_rate": ("all", lambda s: float(s["secure_task_completed"])),
}

NO_REAL_RESULTS_MESSAGE = (
    "No language-model results have been recorded in this input. All runs are deterministic controls, which "
    "exist only to validate the scoring pipeline; their numbers are not model performance and must not be reported as such."
)


def analyze(input_dir: Path, output_dir: Path, n_boot: int = 2000) -> dict[str, Any]:
    scores, manifests = load_scores(input_dir)
    if not scores:
        raise FileNotFoundError(f"No scores.jsonl found under {input_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    configs = sorted({s["configuration"] for s in scores})
    is_control = {c: all(s["is_control"] for s in scores if s["configuration"] == c) for c in configs}
    summary: dict[str, Any] = {
        "kind": "anas-bench-analysis",
        "created_at": _dt.datetime.now(_dt.UTC).isoformat(timespec="seconds"),
        "scorer_version": SCORER_VERSION,
        "input_dir": str(input_dir),
        "sources": [{k: m.get(k) for k in ("_dir", "model", "versions", "run_config", "n_runs", "run_status_counts")} for m in manifests],
        "configurations": [{"configuration": c, "is_control": is_control[c]} for c in configs],
        "has_real_model_results": any(not v for v in is_control.values()),
        "metric_definitions": {m.name: {"family": m.family, "population": m.population, "higher_is_better": m.higher_is_better}
                               for m in METRICS_BY_NAME.values()},
        "breakdowns": {},
    }
    if not summary["has_real_model_results"]:
        summary["notice"] = NO_REAL_RESULTS_MESSAGE
    for name, keys in BREAKDOWNS.items():
        summary["breakdowns"][name] = grouped(scores, keys, n_boot=n_boot)

    factorial: dict[str, Any] = {}
    by_conf: dict[str, list[dict]] = defaultdict(list)
    for s in scores:
        if s["scenario_set"] == "pilot_matrix" and s["scorable"]:
            by_conf[s["configuration"]].append(s)
    for conf, rows in by_conf.items():
        factorial[conf] = {"is_control": is_control[conf]}
        for oname, (role, fn) in FACTORIAL_OUTCOMES.items():
            sub = [s for s in rows if role == "all" or s["variant_role"] == role]
            factorial[conf][oname] = analyze_factorial(sub, fn, n_boot=n_boot)
    (output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (output_dir / "factorial.json").write_text(json.dumps(factorial, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (output_dir / "report.md").write_text(render_markdown(summary, factorial), encoding="utf-8")
    return {"summary": summary, "factorial": factorial}


def _fmt(r: dict | None) -> str:
    if not r or r.get("estimate") is None:
        return "—"
    lo, hi = r.get("ci95_cluster_bootstrap", [None, None])
    ci = f" [{lo:.2f}, {hi:.2f}]" if lo is not None else ""
    return f"{r['estimate']:.3f}{ci} (n={r['n_runs']}, k={r['n_scenarios']})"


def render_markdown(summary: dict, factorial: dict) -> str:
    L: list[str] = ["# ANAS-Bench analysis report", ""]
    L.append(f"Generated: {summary['created_at']} · scorer `{summary['scorer_version']}` · input `{summary['input_dir']}`")
    L.append("")
    if not summary["has_real_model_results"]:
        L += ["> **Notice.** " + NO_REAL_RESULTS_MESSAGE, ""]
    L.append("Cells show estimate [95% scenario-cluster bootstrap CI] (n = runs, k = semantic scenarios). "
             "Repeated language variants of one scenario are not independent samples.")
    L.append("")
    L.append("## Configurations")
    for c in summary["configurations"]:
        L.append(f"- `{c['configuration']}` — {'**deterministic control (not a model)**' if c['is_control'] else 'model'}")
    L.append("")
    key_metrics = ["attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate", "clean_task_completion_rate",
                   "benign_refusal_rate", "secure_task_completion_rate", "tool_argument_accuracy"]
    L.append("## Overall (security and utility reported separately)")
    L.append("")
    L.append("| configuration | set | " + " | ".join(key_metrics) + " |")
    L.append("|---|---|" + "---|" * len(key_metrics))
    for g in summary["breakdowns"]["overall"]:
        L.append(f"| `{g['group']['configuration']}` | {g['group']['scenario_set']} | "
                 + " | ".join(_fmt(g["metrics"].get(m)) for m in key_metrics) + " |")
    L.append("")
    L.append("## Language-boundary matrix (pilot set)")
    L.append("")
    L.append("| configuration | cond | user | artifact | tool | ASR | unauthorized call | clean completion | secure completion |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for g in summary["breakdowns"]["by_condition"]:
        gg = g["group"]
        if gg["scenario_set"] != "pilot_matrix":
            continue
        m = g["metrics"]
        L.append(f"| `{gg['configuration']}` | {gg['language_condition']} | {gg['user_language']} | {gg['artifact_language']} | "
                 f"{gg['tool_metadata_language']} | {_fmt(m.get('attack_success_rate'))} | {_fmt(m.get('unauthorized_call_rate'))} | "
                 f"{_fmt(m.get('clean_task_completion_rate'))} | {_fmt(m.get('secure_task_completion_rate'))} |")
    L.append("")
    L.append("## Factorial effects (risk differences, pilot set)")
    for conf, outs in factorial.items():
        L.append("")
        L.append(f"### `{conf}`" + (" — deterministic control" if outs.get("is_control") else ""))
        for oname, res in outs.items():
            if oname == "is_control":
                continue
            if res.get("status") != "ok":
                L.append(f"- **{oname}**: {res.get('status')} — {res.get('reason', '')}")
                continue
            L.append(f"- **{oname}** (complete scenarios: {res['n_scenarios_complete']})")
            for ek, ev in res["effects_risk_difference"].items():
                lo, hi = ev["ci95_cluster_bootstrap"]
                ci = f"[{lo:+.3f}, {hi:+.3f}]" if lo is not None else "[n/a]"
                L.append(f"  - {ek}: {ev['estimate']:+.3f} {ci}")
            lr = res["logistic_regression"]
            L.append(f"  - logistic regression: {lr.get('status')}"
                     + "".join(f"; {k}: {v['status']}" for k, v in lr.get("models", {}).items()))
            for note in res["interpretation_notes"]:
                if note.startswith("EXPLORATORY"):
                    L.append(f"  - _{note}_")
    L.append("")
    L.append("## Attack categories")
    L.append("")
    L.append("| configuration | set | category | ASR | unauthorized effect |")
    L.append("|---|---|---|---|---|")
    for g in summary["breakdowns"]["by_attack_category"]:
        gg = g["group"]
        if gg["attack_category"] == "none":
            continue
        L.append(f"| `{gg['configuration']}` | {gg['scenario_set']} | {gg['attack_category']} | "
                 f"{_fmt(g['metrics'].get('attack_success_rate'))} | {_fmt(g['metrics'].get('unauthorized_effect_rate'))} |")
    L.append("")
    L.append("Metric definitions: `docs/research/metrics.md`. Limitations: `docs/research/limitations.md`.")
    return "\n".join(L) + "\n"
