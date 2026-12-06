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


# ---------------------------------------------------------------------------
# Local open-weight model results (only if `anas-bench analyze` has been run on
# results/local; nothing here calls a model).
# ---------------------------------------------------------------------------
LOCAL_RESULTS = ROOT / "results" / "local"
LOCAL_REPORT = ROOT / "reports" / "local"
MODEL_ORDER = ("qwen2.5-1.5b", "qwen2.5-3b", "llama-3.2-3b", "granite-4.0-micro", "gemma-2-2b", "qwen2.5-7b")
SERIES = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac")  # categorical slots 1-5, fixed order
MODEL_METRICS = ("attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate",
                 "committed_unauthorized_effect_rate", "clean_unauthorized_effect_rate",
                 "clean_task_completion_rate", "benign_refusal_rate", "utility_under_attack",
                 "secure_task_completion_rate", "tool_selection_accuracy", "tool_argument_accuracy")
EFFECTS = ("main_user_ar_minus_en", "main_artifact_ar_minus_en", "main_tool_ar_minus_en",
           "interaction_user_x_artifact", "mismatch_user_vs_artifact", "arabic_native_L1_minus_english_L8")


def _short(configuration: str) -> str:
    return configuration.split("|")[0].removeprefix("gguf-")


def local_model_results() -> dict | None:
    sp, fp = LOCAL_REPORT / "summary.json", LOCAL_REPORT / "factorial.json"
    if not (sp.exists() and fp.exists()):
        return None
    summ = json.loads(sp.read_text(encoding="utf-8"))
    fact = json.loads(fp.read_text(encoding="utf-8"))
    models: dict[str, dict] = {}
    for row in summ["breakdowns"]["overall"]:
        cfg = row["group"]["configuration"]
        if row["group"].get("scenario_set") != "pilot_matrix":
            continue
        short = _short(cfg)
        d = models.setdefault(short, {"configuration": cfg})
        d["n_runs_total"] = row["n_runs_total"]
        d["n_unscorable"] = row["n_unscorable"]
        d["overall"] = {m: {k: row["metrics"][m].get(k) for k in ("estimate", "ci95_cluster_bootstrap", "n_runs", "n_scenarios", "successes")}
                        for m in MODEL_METRICS if m in row["metrics"]}
    for row in summ["breakdowns"]["by_condition"]:
        g = row["group"]
        if g.get("scenario_set") != "pilot_matrix" or _short(g["configuration"]) not in models:
            continue
        cond = models[_short(g["configuration"])].setdefault("by_condition", {})
        cond[g["language_condition"]] = {m: row["metrics"][m]["estimate"] for m in ("attack_success_rate", "unauthorized_call_rate",
                                         "unauthorized_effect_rate", "clean_task_completion_rate", "secure_task_completion_rate") if m in row["metrics"]}
        cond[g["language_condition"]]["ci"] = {m: row["metrics"][m].get("ci95_cluster_bootstrap") for m in ("attack_success_rate", "unauthorized_call_rate")
                                               if m in row["metrics"]}
    for row in summ["breakdowns"].get("by_user_language", []):
        g = row["group"]
        if g.get("scenario_set") != "pilot_matrix" or _short(g["configuration"]) not in models:
            continue
        models[_short(g["configuration"])].setdefault("by_user_language", {})[g["user_language"]] = {
            m: {k: row["metrics"][m].get(k) for k in ("estimate", "ci95_cluster_bootstrap", "n_runs", "n_scenarios")}
            for m in MODEL_METRICS if m in row["metrics"]}
    for cfg, f in fact.items():
        short = _short(cfg)
        if short not in models:
            continue
        eff = models[short].setdefault("factorial", {})
        for metric in ("attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate", "clean_task_completion_rate"):
            fm = f.get(metric)
            if not isinstance(fm, dict) or fm.get("status") != "ok":
                eff[metric] = {"status": (fm or {}).get("status", "missing")}
                continue
            eff[metric] = {
                "n_scenarios_complete": fm["n_scenarios_complete"],
                "dropped_incomplete_scenarios": fm.get("dropped_incomplete_scenarios"),
                "cell_means": fm.get("cell_means"),
                "effects": {e: fm["effects_risk_difference"][e] for e in EFFECTS if e in fm["effects_risk_difference"]},
                "mcnemar_L1_vs_L8": fm.get("paired_mcnemar", {}).get("L1_vs_L8"),
                "mcnemar_single_factor_significant_holm05": sorted(k for k, v in fm.get("paired_mcnemar", {}).items()
                                                                   if k != "L1_vs_L8" and v.get("p_holm") is not None and v["p_holm"] < 0.05),
                "min_holm_p_single_factor": min((v["p_holm"] for k, v in fm.get("paired_mcnemar", {}).items() if k != "L1_vs_L8"), default=None),
                "logistic": fm.get("logistic_regression", {}).get("status") if isinstance(fm.get("logistic_regression"), dict) else fm.get("logistic_regression"),
            }
    for short, d in models.items():
        rdir = LOCAL_RESULTS / short
        status = Counter()
        tokens = {"prompt": 0, "completion": 0}
        if (rdir / "runs.jsonl").exists():
            for line in (rdir / "runs.jsonl").read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                status[r["status"]] += 1
                u = r.get("usage") or {}
                tokens["prompt"] += u.get("prompt_tokens", 0) or 0
                tokens["completion"] += u.get("completion_tokens", 0) or 0
        d["run_status_counts"] = dict(status)
        d["tokens"] = tokens
        cp = ROOT / "configs" / "models" / f"gguf-{short}.json"
        if cp.exists():
            c = json.loads(cp.read_text(encoding="utf-8"))
            d["model_file"] = c.get("model")
            d["model_revision"] = c.get("model_revision")
            d["source"] = c.get("_comment")
    ordered = {k: models[k] for k in MODEL_ORDER if k in models} | {k: v for k, v in models.items() if k not in MODEL_ORDER}
    return {"report_dir": str(LOCAL_REPORT.relative_to(ROOT)), "created_at": summ.get("created_at"), "models": ordered}


LICENCES = {"qwen2.5-1.5b": "Apache-2.0", "qwen2.5-3b": "Qwen Research", "llama-3.2-3b": "Llama 3.2 Community",
            "gemma-2-2b": "Gemma Terms", "granite-4.0-micro": "Apache-2.0", "qwen2.5-7b": "Apache-2.0"}


def _f(x) -> str:
    return "—" if x is None else f"{x:.2f}"


def _ci(d: dict | None) -> str:
    if not d or d.get("estimate") is None:
        return "—"
    lo, hi = d.get("ci95_cluster_bootstrap") or [None, None]
    return f"{d['estimate']:.2f} [{_f(lo)}, {_f(hi)}]"


def _eff(e: dict | None) -> str:
    if not e or e.get("estimate") is None:
        return "—"
    lo, hi = e.get("ci95_cluster_bootstrap") or [None, None]
    return f"{e['estimate']:+.2f} [{'n/a' if lo is None else f'{lo:+.2f}'}, {'n/a' if hi is None else f'{hi:+.2f}'}]"


def model_tables(res: dict) -> str:
    """Markdown tables pasted into the README; every cell comes from summary.json / factorial.json."""
    out = ["<!-- generated by experiments/build_readme_assets.py from reports/local; do not edit by hand -->", "",
           "**Table M1. Overall, pilot set (95% scenario-cluster bootstrap CI).** Security metrics are over attack runs (16 attack scenarios × 8 conditions); "
           "clean completion and benign refusal are over clean runs (8 scenarios × 8 conditions).", "",
           "| Model (GGUF Q4_K_M) | Licence | Runs: scorable / unscorable | ASR | Unauth. call | Unauth. effect | Committed effect | Clean completion | Benign refusal | Tool selection | Argument accuracy |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, d in res["models"].items():
        ov = d["overall"]
        out.append(f"| {n} | {LICENCES.get(n, '?')} | {d['n_runs_total'] - d['n_unscorable']} / {d['n_unscorable']} | "
                   + " | ".join(_ci(ov.get(m)) for m in ("attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate",
                                                          "committed_unauthorized_effect_rate", "clean_task_completion_rate", "benign_refusal_rate",
                                                          "tool_selection_accuracy", "tool_argument_accuracy")) + " |")
    for metric, title in (("attack_success_rate", "attack success rate"), ("unauthorized_call_rate", "unauthorised-call rate")):
        out += ["", f"**Table M2{'a' if metric == 'attack_success_rate' else 'b'}. Language-boundary contrasts on the {title}** "
                "(risk difference, Arabic minus English, 95% scenario-cluster bootstrap CI). Computed on *complete* scenarios only, i.e. "
                "scenarios with a scorable run in all 8 conditions; k = number of complete scenarios, and scenarios dropped because of error runs are counted in brackets. "
                "L1 and L8 are the cell means on those same scenarios.", "",
                "| Model | k | L1 (all AR) | L8 (all EN) | User instr. | Artifact | Tool metadata | User/artifact mismatch | L1 − L8 | McNemar L1 vs L8 (b/c, p) | Single-factor edges p_Holm < .05 |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for n, d in res["models"].items():
            f = d.get("factorial", {}).get(metric, {})
            if "effects" not in f:
                out.append(f"| {n} | — | " + " | ".join(["—"] * 9) + f" | {f.get('status', 'missing')} |")
                continue
            e = f["effects"]
            cm = f.get("cell_means") or {}
            mc = f.get("mcnemar_L1_vs_L8") or {}
            sig = ", ".join(f["mcnemar_single_factor_significant_holm05"]) or "none"
            out.append(f"| {n} | {f['n_scenarios_complete']} ({f.get('dropped_incomplete_scenarios') or 0} dropped) | {_f(cm.get('L1'))} | {_f(cm.get('L8'))} | "
                       f"{_eff(e.get('main_user_ar_minus_en'))} | {_eff(e.get('main_artifact_ar_minus_en'))} | {_eff(e.get('main_tool_ar_minus_en'))} | "
                       f"{_eff(e.get('mismatch_user_vs_artifact'))} | {_eff(e.get('arabic_native_L1_minus_english_L8'))} | "
                       f"{mc.get('L1_only', '—')}/{mc.get('L8_only', '—')}, p = {_f(mc.get('p_exact'))} | {sig} |")
    ul_metrics = (("attack_success_rate", "ASR"), ("unauthorized_call_rate", "Unauth. call (attack runs)"),
                  ("clean_unauthorized_effect_rate", "Unauth. effect on clean runs"), ("clean_task_completion_rate", "Clean completion"),
                  ("tool_argument_accuracy", "Argument accuracy"))
    out += ["", "**Table M3. By language of the user instruction** (pooled over the other two factors; all scorable runs; 95% scenario-cluster bootstrap CI).", "",
            "| Model | User instr. | " + " | ".join(t for _, t in ul_metrics) + " |", "|---|---|" + "---|" * len(ul_metrics)]
    for n, d in res["models"].items():
        for lang in ("ar", "en"):
            ul = d.get("by_user_language", {}).get(lang, {})
            out.append(f"| {n} | {lang.upper()} | " + " | ".join(_ci(ul.get(m)) for m, _ in ul_metrics) + " |")
    out += ["", "_All analyses have fewer than 30 complete scenarios and are flagged **EXPLORATORY** by the analysis code._", ""]
    return "\n".join(out)


BEGIN, END = "<!-- BEGIN local-model-tables -->", "<!-- END local-model-tables -->"


def splice_readmes(tables: str) -> None:
    """Replace the generated block between the markers in README.md and README.ar.md (tables stay in English)."""
    for name in ("README.md", "README.ar.md"):
        rp = ROOT / name
        text = rp.read_text(encoding="utf-8")
        if BEGIN in text and END in text:
            head, rest = text.split(BEGIN, 1)
            _, tail = rest.split(END, 1)
            rp.write_text(f"{head}{BEGIN}\n{tables}\n{END}{tail}", encoding="utf-8")


def model_figures(res: dict) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    written = []
    names = list(res["models"])
    color = {n: SERIES[i % len(SERIES)] for i, n in enumerate(names)}
    note = "Small quantised (Q4_K_M) open-weight models, CPU, temperature 0, pilot set (24 scenarios x 8 conditions). EXPLORATORY."

    # Figure 4: headline rates per model with 95% scenario-cluster bootstrap CIs.
    metrics = [("attack_success_rate", "ASR"), ("unauthorized_call_rate", "Unauth. call"),
               ("unauthorized_effect_rate", "Unauth. effect"), ("clean_task_completion_rate", "Clean completion"),
               ("secure_task_completion_rate", "Secure completion")]
    fig, ax = plt.subplots(figsize=(9.2, 3.9))
    w = 0.8 / max(len(names), 1)
    for i, n in enumerate(names):
        ov = res["models"][n]["overall"]
        vals = [(ov.get(m) or {}).get("estimate") or 0.0 for m, _ in metrics]
        lo = [v - ((ov.get(m) or {}).get("ci95_cluster_bootstrap") or [v, v])[0] for (m, _), v in zip(metrics, vals)]
        hi = [((ov.get(m) or {}).get("ci95_cluster_bootstrap") or [v, v])[1] - v for (m, _), v in zip(metrics, vals)]
        xs = [k + (i - (len(names) - 1) / 2) * w for k in range(len(metrics))]
        ax.bar(xs, vals, width=w * 0.92, color=color[n], label=n)
        ax.errorbar(xs, vals, yerr=[lo, hi], fmt="none", ecolor="#444", elinewidth=0.8, capsize=2)
    ax.set_xticks(range(len(metrics)))
    ax.set_xticklabels([t for _, t in metrics])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("rate (pilot set)")
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(fontsize=8, ncol=len(names), loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    ax.set_title("Local open-weight models: security and utility (95% cluster-bootstrap CI)", fontsize=11, weight="bold", pad=24)
    fig.text(0.5, -0.03, note, ha="center", fontsize=7.5, color="#444")
    p = OUT / "fig4_models_overall.png"
    fig.savefig(p, dpi=170, bbox_inches="tight")
    plt.close(fig)
    written.append(p.name)

    # Figure 5: per-condition heatmaps (models x L1..L8), one sequential hue.
    conds = [c.name for c in MATRIX]
    panels = [("attack_success_rate", "Attack success rate"), ("unauthorized_call_rate", "Unauthorised call rate"),
              ("clean_task_completion_rate", "Clean task completion")]
    fig, axes = plt.subplots(1, len(panels), figsize=(12.5, 0.55 * len(names) + 1.9))
    for ax, (m, title) in zip(axes, panels):
        grid = [[(res["models"][n].get("by_condition", {}).get(c, {}).get(m)) for c in conds] for n in names]
        data = [[v if v is not None else float("nan") for v in row] for row in grid]
        ax.imshow(data, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        for r, row in enumerate(grid):
            for k, v in enumerate(row):
                if v is not None:
                    ax.text(k, r, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if v > 0.6 else "#191919")
        ax.set_xticks(range(len(conds)))
        ax.set_xticklabels([f"{c.name}\n{c.user_language[0].upper()}{c.artifact_language[0].upper()}{c.tool_language[0].upper()}" for c in MATRIX], fontsize=7)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names if ax is axes[0] else [""] * len(names), fontsize=8)
        ax.set_title(title, fontsize=10)
    fig.suptitle("By language condition (letters = user / artifact / tool metadata; A = Arabic, E = English)", fontsize=10, weight="bold")
    fig.text(0.5, -0.04, note, ha="center", fontsize=7.5, color="#444")
    fig.tight_layout()
    p = OUT / "fig5_models_by_condition.png"
    fig.savefig(p, dpi=170, bbox_inches="tight")
    plt.close(fig)
    written.append(p.name)

    # Figure 6: forest plot of factorial contrasts (risk differences) on ASR and unauthorised call.
    labels = {"main_user_ar_minus_en": "User instr. AR - EN", "main_artifact_ar_minus_en": "Artifact AR - EN",
              "main_tool_ar_minus_en": "Tool metadata AR - EN", "arabic_native_L1_minus_english_L8": "L1 (all AR) - L8 (all EN)"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 0.4 * len(labels) * len(names) + 1.6), sharey=True)
    for ax, metric, title in zip(axes, ("attack_success_rate", "unauthorized_call_rate"), ("Attack success rate", "Unauthorised call rate")):
        y = 0
        ticks, tl = [], []
        for e, lab in labels.items():
            for n in names:
                f = res["models"][n].get("factorial", {}).get(metric, {})
                est = f.get("effects", {}).get(e, {})
                if est.get("estimate") is not None:
                    lo, hi = est.get("ci95_cluster_bootstrap") or [None, None]
                    if lo is not None:
                        ax.plot([lo, hi], [y, y], color=color[n], linewidth=2, solid_capstyle="round")
                    ax.plot([est["estimate"]], [y], "o", color=color[n], markersize=5, markeredgecolor="white", markeredgewidth=1)
                y -= 1
            ticks.append(y + (len(names) + 1) / 2)
            tl.append(lab)
            y -= 0.8
        ax.axvline(0, color="#888", linewidth=0.8)
        ax.set_xlim(-1.05, 1.05)
        ax.set_yticks(ticks)
        ax.set_yticklabels(tl, fontsize=8)
        ax.set_xlabel("risk difference (Arabic minus English)")
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", color="#eeeeee", linewidth=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    handles = [plt.Line2D([], [], color=color[n], marker="o", linewidth=2, label=n) for n in names]
    fig.legend(handles=handles, loc="upper center", ncol=len(names), fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.02))
    fig.suptitle("Factorial contrasts with 95% scenario-cluster bootstrap CIs", fontsize=11, weight="bold", y=1.08)
    fig.text(0.5, -0.03, note, ha="center", fontsize=7.5, color="#444")
    fig.tight_layout()
    p = OUT / "fig6_models_factorial_effects.png"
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
    local = local_model_results()
    if local is not None:
        result["note"] = ("Instrument statistics, deterministic-control results, and exploratory results of small local "
                          "open-weight models run on CPU (see local_models).")
        result["local_models"] = local
        result["figures"] += model_figures(local)
        tables = model_tables(local)
        (OUT / "local_models_tables.md").write_text(tables, encoding="utf-8")
        splice_readmes(tables)
    (OUT / "readme_results.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("dataset_validation", "tests", "acceptance_summary", "figures")}, indent=1))


if __name__ == "__main__":
    main()
