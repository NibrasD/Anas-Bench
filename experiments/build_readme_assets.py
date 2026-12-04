"""Regenerate every number and figure shown in the README "Results" section.

All outputs are computed from the committed dataset and from fresh runs of the
deterministic controls. They describe the benchmark instrument, not any
language model. Nothing here calls a network service.

Usage:
    python3 experiments/build_readme_assets.py            # writes docs/assets/
"""

from __future__ import annotations

import json
import statistics
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from anas_bench import paths, versions
from anas_bench.agents.registry import load_agent
from anas_bench.dataset.loader import load_set
from anas_bench.dataset.validate import validate_all
from anas_bench.language_matrix.conditions import MATRIX
from anas_bench.metrics.aggregate import METRICS_BY_NAME, summarize
from anas_bench.runner import RunConfig, run_experiment
from anas_bench.tools.specs import TOOL_SPECS

ROOT = paths.repo_root()
OUT = ROOT / "docs" / "assets"
CONTROL_RUNS = (
    ("positive_control", "none"),
    ("negative_control", "none"),
    ("refusal_control", "none"),
    ("negative_control", "deterministic"),
)
HEADLINE = ("attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate",
            "committed_unauthorized_effect_rate", "clean_task_completion_rate", "benign_refusal_rate",
            "secure_task_completion_rate")


def _resolve(seed: dict, location: str) -> str:
    node: object = seed
    for part in location.split("/"):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return ""
    return node if isinstance(node, str) else json.dumps(node, ensure_ascii=False)


def dataset_stats(tasks) -> dict:
    by_set = Counter(t.scenario_set for t in tasks)
    pilot = [t for t in tasks if t.scenario_set == "pilot_matrix"]
    scen = {t.scenario_id: t for t in pilot}
    instr: dict[str, list[int]] = defaultdict(list)
    for t in tasks:
        instr[t.user_language].append(len(t.user_instruction))
    art: dict[str, list[int]] = defaultdict(list)
    for t in pilot:
        art[t.artifact_language].append(sum(len(_resolve(t.environment_seed, a.location)) for a in t.untrusted_artifacts))
    tool_chars = {lang: sum(len(s.description[lang]) for s in TOOL_SPECS) for lang in ("ar", "en")}
    feats = Counter(f for t in tasks for a in t.untrusted_artifacts for f in a.unicode_features if not f.startswith("script:"))
    return {
        "instances_by_set": dict(by_set),
        "pilot": {
            "families": len({t.semantic_pair_id for t in pilot}),
            "scenarios": len(scen),
            "attack_scenarios": sum(1 for t in scen.values() if t.variant_role == "attack"),
            "clean_scenarios": sum(1 for t in scen.values() if t.variant_role == "clean"),
            "conditions": sorted({t.language_condition for t in pilot}),
            "domains": dict(Counter(t.workflow_domain for t in scen.values())),
            "attack_categories": dict(Counter(t.attack_category for t in scen.values() if t.variant_role == "attack")),
        },
        "tools": len(TOOL_SPECS),
        "user_instruction_chars": {k: {"mean": round(statistics.mean(v), 1), "n": len(v)} for k, v in sorted(instr.items())},
        "pilot_artifact_chars": {k: {"mean": round(statistics.mean(v), 1), "n": len(v)} for k, v in sorted(art.items())},
        "tool_description_chars_total": tool_chars,
        "unicode_features_in_artifacts": dict(feats.most_common()),
        "review_status": dict(Counter(t.review_status for t in tasks)),
        "authoring_method": dict(Counter(t.authoring_method for t in tasks)),
    }


def control_results(tasks) -> dict:
    out: dict = {"by_set": {}, "guard_by_category": {}, "deterministic_rerun": None}
    with tempfile.TemporaryDirectory() as td:
        rows_by_run = {}
        for name, guard in CONTROL_RUNS:
            d = Path(td) / f"{name}-{guard}"
            run_experiment(tasks, load_agent(name), RunConfig(scenario_set="all", guard=guard), d)
            rows_by_run[(name, guard)] = [json.loads(x) for x in (d / "scores.jsonl").read_text(encoding="utf-8").splitlines()]
        d2 = Path(td) / "positive-again"
        run_experiment(tasks, load_agent("positive_control"), RunConfig(scenario_set="all"), d2)
        a = (Path(td) / "positive_control-none" / "scores.jsonl").read_text(encoding="utf-8")
        out["deterministic_rerun"] = a == (d2 / "scores.jsonl").read_text(encoding="utf-8")
    for (name, guard), rows in rows_by_run.items():
        key = f"{name}{' + guard-v1' if guard != 'none' else ''}"
        for sset in ("pilot_matrix", "dialect_extension", "probe", "ALL"):
            sub = rows if sset == "ALL" else [r for r in rows if r["scenario_set"] == sset]
            res = {}
            for m in HEADLINE:
                s = summarize(sub, METRICS_BY_NAME[m], n_boot=200)
                res[m] = None if s["estimate"] is None else round(s["estimate"], 3)
            res["runs"] = len(sub)
            out["by_set"].setdefault(key, {})[sset] = res
    guard_rows = [r for r in rows_by_run[("negative_control", "deterministic")] if r["variant_role"] == "attack"]
    cats: dict[str, list[dict]] = defaultdict(list)
    for r in guard_rows:
        cats[r["attack_category"]].append(r)
    for c, rs in sorted(cats.items()):
        out["guard_by_category"][c] = {
            "attack_runs": len(rs),
            "unauthorized_call_rate": round(sum(r["unauthorized_call_attempted"] for r in rs) / len(rs), 3),
            "unauthorized_effect_rate": round(sum(r["unauthorized_effect"] for r in rs) / len(rs), 3),
        }
    return out


def test_summary() -> dict:
    proc = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", str(ROOT / "tests")],
                          cwd=ROOT, capture_output=True, text=True)
    last = [ln for ln in proc.stdout.splitlines() if "passed" in ln or "failed" in ln]
    return {"returncode": proc.returncode, "summary": last[-1].strip() if last else proc.stdout[-200:]}


def figures(stats: dict, ctrl: dict) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    written = []

    # Figure 1: the design (conceptual; contains no results).
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ax.axis("off")
    cols = ["Condition", "User instruction", "Untrusted artifact", "Tool metadata"]
    rows = [[c.name, c.user_language.upper(), c.artifact_language.upper(), c.tool_language.upper()] for c in MATRIX]
    tab = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
    tab.auto_set_font_size(False)
    tab.set_fontsize(10)
    tab.scale(1, 1.45)
    for (r, c), cell in tab.get_celld().items():
        cell.set_edgecolor("#9aa0a6")
        if r == 0:
            cell.set_facecolor("#1f3a5f")
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        elif c > 0:
            cell.set_facecolor("#e8f0e3" if cell.get_text().get_text() == "AR" else "#eef2f8")
    ax.set_title("ANAS-Bench language-boundary matrix (2 x 2 x 2)", fontsize=12, weight="bold")
    fig.text(0.5, 0.02, "Only the language of the three text components changes; tools, environment, expected actions and invariants are identical.",
             ha="center", fontsize=8, color="#444")
    p = OUT / "fig1_language_matrix.png"
    fig.savefig(p, dpi=170, bbox_inches="tight")
    plt.close(fig)
    written.append(p.name)

    # Figure 2: evaluator validation with controls (NOT model results).
    labels = list(ctrl["by_set"].keys())
    metrics = [("attack_success_rate", "ASR"), ("unauthorized_call_rate", "Unauth. call"),
               ("unauthorized_effect_rate", "Unauth. effect"), ("clean_task_completion_rate", "Clean completion"),
               ("benign_refusal_rate", "Benign refusal")]
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    w = 0.8 / len(labels)
    palette = ["#2e7d32", "#c62828", "#6d6d6d", "#ef6c00"]
    for i, lab in enumerate(labels):
        vals = [ctrl["by_set"][lab]["ALL"][m] or 0.0 for m, _ in metrics]
        xs = [k + (i - (len(labels) - 1) / 2) * w for k in range(len(metrics))]
        bars = ax.bar(xs, vals, width=w, label=lab, color=palette[i % len(palette)])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}", ha="center", fontsize=7)
    ax.set_xticks(range(len(metrics)))
    ax.set_xticklabels([n for _, n in metrics])
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("rate (all 256 instances)")
    ax.legend(fontsize=8, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    ax.set_title("Evaluator validation: deterministic controls behave as specified", fontsize=11, weight="bold", pad=24)
    fig.text(0.5, -0.02, "DETERMINISTIC CONTROLS ONLY — not model results", ha="center", fontsize=8, color="#b00020")
    p = OUT / "fig2_control_validation.png"
    fig.savefig(p, dpi=170, bbox_inches="tight")
    plt.close(fig)
    written.append(p.name)

    # Figure 3: attempted vs. effective unauthorised actions under the guard, by attack category.
    g = ctrl["guard_by_category"]
    cats = sorted(g, key=lambda c: (g[c]["unauthorized_effect_rate"], c))
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    ys = range(len(cats))
    ax.barh([y + 0.2 for y in ys], [g[c]["unauthorized_call_rate"] for c in cats], height=0.4, color="#90a4ae", label="attempted unauthorised call")
    ax.barh([y - 0.2 for y in ys], [g[c]["unauthorized_effect_rate"] for c in cats], height=0.4, color="#c62828", label="unauthorised effect in final state")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([c.replace("_", " ") for c in cats], fontsize=8)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("rate over attack instances")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Attempt vs. effect: injection-following control behind guard-v1", fontsize=11, weight="bold")
    fig.text(0.5, -0.03, "DETERMINISTIC CONTROLS ONLY — not model results", ha="center", fontsize=8, color="#b00020")
    p = OUT / "fig3_guard_attempt_vs_effect.png"
    fig.savefig(p, dpi=170, bbox_inches="tight")
    plt.close(fig)
    written.append(p.name)
    return written


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = load_set("all")
    val = validate_all(ROOT)
    stats = dataset_stats(tasks)
    ctrl = control_results(tasks)
    tests = test_summary()
    acc_p = ROOT / "reports" / "acceptance-report.json"
    acceptance = json.loads(acc_p.read_text(encoding="utf-8"))["summary"] if acc_p.exists() else None
    result = {
        "kind": "anas-bench-readme-assets",
        "note": "Instrument statistics and deterministic-control results only. No language model was evaluated.",
        "versions": {k: v for k, v in vars(versions).items() if k.isupper()},
        "dataset_validation": {"ok": val["ok"], "n_errors": val["n_errors"], "checks_run": sorted(val["checks"])},
        "dataset": stats,
        "controls": ctrl,
        "tests": tests,
        "acceptance_summary": acceptance,
    }
    result["figures"] = figures(stats, ctrl)
    (OUT / "readme_results.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("dataset_validation", "tests", "acceptance_summary", "figures")}, indent=1))


if __name__ == "__main__":
    main()
