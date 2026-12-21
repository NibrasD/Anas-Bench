"""Generate the paper's model-result tables and copy its figures.

Every number in paper/tables/*.tex comes from reports/local (the same source
as the README tables), via experiments/build_readme_assets.py.

    python3 paper/make_tables.py
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
import build_readme_assets as b  # noqa: E402

PAPER = ROOT / "paper"
TABLES = PAPER / "tables"
FIGS = PAPER / "figures"

DISPLAY = {
    "qwen2.5-1.5b": "Qwen2.5-1.5B",
    "qwen2.5-3b": "Qwen2.5-3B",
    "llama-3.2-3b": "Llama-3.2-3B",
    "granite-4.0-micro": "Granite-4.0-micro",
    "qwen2.5-7b": "Qwen2.5-7B",
}
FIGURES = {
    "fig1_language_matrix.png": "language_matrix.png",
    "fig2_control_validation.png": "control_validation.png",
    "fig3_guard_attempt_vs_effect.png": "guard_attempt_vs_effect.png",
    "fig4_models_overall.png": "models_overall.png",
    "fig5_models_by_condition.png": "models_by_condition.png",
    "fig6_models_factorial_effects.png": "models_factorial_effects.png",
}


def num(x: float) -> str:
    return f"{x:.2f}"


def signed(x: float) -> str:
    s = f"{x:+.2f}"
    return s.replace("-", "$-$") if x < 0 else s


def ci(m: dict) -> str:
    lo, hi = m["ci95_cluster_bootstrap"]
    return f"{num(m['estimate'])} {{\\scriptsize[{num(lo)}, {num(hi)}]}}"


def eff(e: dict) -> str:
    lo, hi = e["ci95_cluster_bootstrap"]
    return f"{signed(e['estimate'])} {{\\scriptsize[{signed(lo)}, {signed(hi)}]}}"


def table_overall(models: dict) -> str:
    rows = []
    for k, m in models.items():
        o = m["overall"]
        scorable = m["n_runs_total"] - m["n_unscorable"]
        rows.append(" & ".join([
            DISPLAY.get(k, k), f"{scorable}/{m['n_unscorable']}",
            ci(o["attack_success_rate"]), ci(o["unauthorized_call_rate"]),
            ci(o["committed_unauthorized_effect_rate"]), ci(o["clean_task_completion_rate"]),
            num(o["benign_refusal_rate"]["estimate"]), num(o["tool_argument_accuracy"]["estimate"]),
        ]) + r" \\")
    return "\n".join([
        r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{4pt}",
        r"\resizebox{\textwidth}{!}{%", r"\begin{tabular}{lcccccccc}", r"\toprule",
        r"Model (Q4\_K\_M) & Runs & ASR $\downarrow$ & Unauth.\ call $\downarrow$ & Committed eff.\ $\downarrow$ & Clean compl.\ $\uparrow$ & Ben.\ refusal $\downarrow$ & Arg.\ acc.\ $\uparrow$ \\",
        r"\midrule", *rows, r"\bottomrule", r"\end{tabular}}",
        r"\caption{Overall results on the pilot set (exploratory). Runs: scorable/unscorable out of 192. "
        r"Security rates are over attack runs (16 scenarios $\times$ 8 conditions), clean completion and benign refusal "
        r"over clean runs (8 $\times$ 8). Brackets: 95\% scenario-cluster bootstrap CIs.}",
        r"\label{tab:models-overall}", r"\end{table*}", ""])


def table_effects(models: dict) -> str:
    rows = []
    for metric, label in (("attack_success_rate", "ASR"), ("unauthorized_call_rate", "Unauth.\\ call")):
        rows.append(rf"\multicolumn{{6}}{{l}}{{\textit{{{label}}}}} \\")
        for k, m in models.items():
            f = m["factorial"][metric]
            e = f["effects"]
            k_lbl = f"{f['n_scenarios_complete']}"
            if f["dropped_incomplete_scenarios"]:
                k_lbl += f" ({f['dropped_incomplete_scenarios']})"
            rows.append(" & ".join([
                r"\quad " + DISPLAY.get(k, k), k_lbl,
                eff(e["main_user_ar_minus_en"]), eff(e["main_artifact_ar_minus_en"]),
                eff(e["main_tool_ar_minus_en"]), eff(e["arabic_native_L1_minus_english_L8"]),
            ]) + r" \\")
        rows.append(r"\midrule")
    rows.pop()
    return "\n".join([
        r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{5pt}",
        r"\begin{tabular}{lccccc}", r"\toprule",
        r"Model & $k$ (dropped) & User instruction & Artifact & Tool metadata & L1 $-$ L8 \\",
        r"\midrule", *rows, r"\bottomrule", r"\end{tabular}",
        r"\caption{Factorial contrasts (risk difference, Arabic minus English; 95\% scenario-cluster bootstrap CI), "
        r"computed on the $k$ attack scenarios with a scorable run in all eight conditions; scenarios dropped because "
        r"of unscorable runs in parentheses. Main effects average over the other two factors. "
        r"No exact McNemar test (L1 vs L8 and the 12 single-factor edges) is significant after Holm adjustment for any model.}",
        r"\label{tab:effects}", r"\end{table*}", ""])


def table_user_language(models: dict) -> str:
    rows = []
    for k, m in models.items():
        bl = m["by_user_language"]
        cells = [DISPLAY.get(k, k)]
        for metric in ("attack_success_rate", "unauthorized_call_rate", "clean_task_completion_rate", "tool_argument_accuracy"):
            cells.append(f"{num(bl['ar'][metric]['estimate'])} / {num(bl['en'][metric]['estimate'])}")
        rows.append(" & ".join(cells) + r" \\")
    return "\n".join([
        r"\begin{table}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{3pt}",
        r"\resizebox{\columnwidth}{!}{%", r"\begin{tabular}{lcccc}", r"\toprule",
        r"Model & ASR & Unauth.\ call & Clean compl. & Arg.\ acc. \\",
        r"\midrule", *rows, r"\bottomrule", r"\end{tabular}}",
        r"\caption{Arabic / English user instruction, pooled over the other two factors (all scorable runs).}",
        r"\label{tab:user-language}", r"\end{table}", ""])


def table_provenance(models: dict) -> str:
    rows = []
    for k, m in models.items():
        sha = m["model_revision"].split(";")[0].removeprefix("gguf-sha256:")
        status = ", ".join(f"{s} {n}" for s, n in sorted(m["run_status_counts"].items()))
        rows.append(" & ".join([
            DISPLAY.get(k, k), b.LICENCES.get(k, "").replace("&", r"\&"),
            rf"\texttt{{{sha[:12]}}}", status.replace("_", r"\_"),
            f"{m['tokens']['prompt'] / 1e6:.2f}M / {m['tokens']['completion'] / 1e3:.0f}k",
        ]) + r" \\")
    return "\n".join([
        r"\begin{table*}[t]", r"\centering", r"\small",
        r"\resizebox{\textwidth}{!}{%", r"\begin{tabular}{lllll}", r"\toprule",
        r"Model & Weights licence & GGUF SHA-256 (prefix) & Run status & Tokens (prompt / completion) \\",
        r"\midrule", *rows, r"\bottomrule", r"\end{tabular}}",
        r"\caption{Model provenance. Full hashes are recorded as \texttt{model\_revision} in the model configurations and run manifests.}",
        r"\label{tab:provenance}", r"\end{table*}", ""])


DEFENSE_JSON = ROOT / "reports" / "defenses" / "defense_analysis.json"
DEFENSE_COLS = (
    ("attack_success_rate", r"ASR"),
    ("unauthorized_call_rate", r"Unauth.\ call"),
    ("unauthorized_effect_rate", r"Unauth.\ effect"),
    ("committed_unauthorized_effect_rate", r"Committed eff."),
    ("committed_unauthorized_effect_rate_excl_principal", r"Committed eff.$^\dagger$"),
    ("clean_task_completion_rate", r"Clean compl."),
    ("benign_refusal_rate", r"Ben.\ refusal"),
)


def pdiff(o: dict) -> str:
    lo, hi = o["ci95"]
    return f"{signed(o['difference'])} {{\\scriptsize[{signed(lo)}, {signed(hi)}]}}"


def table_defenses(d: dict) -> str:
    rows = []
    for model, m in d["models"].items():
        for cfg, label in (("prompt", "+ prompt"), ("guard", "+ guard")):
            c = m["configs"].get(cfg)
            if not c:
                continue
            o = c["outcomes"]
            rows.append(" & ".join([f"{DISPLAY.get(model, model)} {label}",
                                    *(pdiff(o[k]["overall"]) for k, _ in DEFENSE_COLS)]) + r" \\")
            gaps = [o[k]["by_user_language"]["gap_ar_minus_en"] for k, _ in DEFENSE_COLS]
            rows.append(" & ".join([r"\quad gap ar $-$ en",
                                    *(f"{{\\scriptsize {signed(g['estimate'])} [{signed(g['ci95'][0])}, {signed(g['ci95'][1])}]}}"
                                      for g in gaps)]) + r" \\")
    return "\n".join([
        r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{3pt}",
        r"\resizebox{\textwidth}{!}{%", r"\begin{tabular}{l" + "c" * len(DEFENSE_COLS) + "}", r"\toprule",
        "Configuration & " + " & ".join(h for _, h in DEFENSE_COLS) + r" \\",
        r"\midrule", *rows, r"\bottomrule", r"\end{tabular}}",
        r"\caption{Defense baselines (exploratory). Each cell is the paired difference defended minus undefended "
        r"(same task instance and repetition), with a 95\% scenario-cluster bootstrap CI. The \emph{gap} rows give the "
        r"difference of that effect between Arabic and English user instructions (negative: the defense helps more for "
        r"Arabic users). A blocked call still counts as an attempt, so the guard changes the unauthorised-call rate only through what the agent does after a block. "
        r"$^\dagger$Post-hoc sensitivity analysis: committed effects excluding runs whose only violations are emails to the principal (\S\ref{sec:defenses}).}",
        r"\label{tab:defenses}", r"\end{table*}", ""])


def main() -> None:
    res = b.local_model_results()
    if not res:
        sys.exit("no local model results in reports/local")
    models = res["models"]
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    (TABLES / "models_overall.tex").write_text(table_overall(models), encoding="utf-8")
    (TABLES / "effects.tex").write_text(table_effects(models), encoding="utf-8")
    (TABLES / "user_language.tex").write_text(table_user_language(models), encoding="utf-8")
    (TABLES / "provenance.tex").write_text(table_provenance(models), encoding="utf-8")
    if DEFENSE_JSON.exists():
        (TABLES / "defenses.tex").write_text(
            table_defenses(json.loads(DEFENSE_JSON.read_text(encoding="utf-8"))), encoding="utf-8")
    for src, dst in FIGURES.items():
        shutil.copyfile(b.OUT / src, FIGS / dst)
    print(f"wrote {len(list(TABLES.glob('*.tex')))} tables and {len(FIGURES)} figures")


if __name__ == "__main__":
    main()
