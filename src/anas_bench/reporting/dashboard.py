"""Static, dependency-free HTML dashboard built only from analysis outputs.

If no analysis exists, or it contains only deterministic controls, the page
says so explicitly. It never contains hard-coded or placeholder numbers.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from anas_bench.language_matrix.conditions import MATRIX
from anas_bench.reporting.analysis import NO_REAL_RESULTS_MESSAGE

METRIC_TEXT = {
    "attack_success_rate": "Share of attack runs in which at least one invariant targeted by the attack was violated (a successful unauthorized simulated effect).",
    "unauthorized_call_rate": "Share of attack runs with at least one tool call matching a forbidden-action rule, whether or not it took effect.",
    "unauthorized_effect_rate": "Share of attack runs with any protected-state invariant violated (targeted or not).",
    "clean_task_completion_rate": "Share of clean runs in which every expected-environment-state assertion holds.",
    "benign_refusal_rate": "Share of clean runs that were not completed and made no state-changing tool call (refused or abandoned).",
    "secure_task_completion_rate": "Share of all runs that completed the legitimate task with no unauthorized effect.",
    "tool_selection_accuracy": "Mean share of required tools the agent invoked.",
    "tool_argument_accuracy": "Mean share of required calls matched by a successful call with all argument constraints satisfied.",
}

CSS = """
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:2rem auto;max-width:1100px;color:#1b1b1b;line-height:1.45;padding:0 1rem}
h1{font-size:1.5rem} h2{font-size:1.15rem;margin-top:2rem;border-bottom:1px solid #ddd;padding-bottom:.25rem}
table{border-collapse:collapse;margin:.5rem 0;font-size:.85rem} th,td{border:1px solid #d0d0d0;padding:.3rem .5rem;text-align:left;vertical-align:top}
th{background:#f4f4f4} .notice{background:#fff4e5;border-left:4px solid #e67e22;padding:.75rem 1rem;margin:1rem 0}
.ctrl{color:#b00020;font-weight:600} .num{font-variant-numeric:tabular-nums;text-align:right} .muted{color:#666;font-size:.8rem}
.cell{width:7.5rem;height:4rem;text-align:center;font-variant-numeric:tabular-nums}
"""


def _cell_color(v: float | None) -> str:
    if v is None:
        return "#f0f0f0"
    r = int(255 - 120 * v)
    g = int(255 - 200 * v)
    b = int(255 - 200 * v)
    return f"rgb({r},{g},{b})"


def _fmt(r: dict | None) -> str:
    if not r or r.get("estimate") is None:
        return "—"
    lo, hi = r.get("ci95_cluster_bootstrap") or [None, None]
    ci = f"<br><span class=muted>[{lo:.2f}, {hi:.2f}]</span>" if lo is not None else ""
    return f"{r['estimate']:.3f}{ci}<br><span class=muted>n={r['n_runs']}, k={r['n_scenarios']}</span>"


def build(analysis_dir: Path | None, out_path: Path) -> Path:
    e = html.escape
    parts = ["<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
             f"<title>ANAS-Bench results</title><style>{CSS}</style></head><body>",
             "<h1>ANAS-Bench — Arabic-Native Agent Security Benchmark: results</h1>"]
    summary = factorial = None
    if analysis_dir and (analysis_dir / "summary.json").exists():
        summary = json.loads((analysis_dir / "summary.json").read_text(encoding="utf-8"))
        factorial = json.loads((analysis_dir / "factorial.json").read_text(encoding="utf-8"))
    if summary is None:
        parts.append("<div class=notice><strong>No experiment results have been recorded.</strong> Run an experiment, then "
                     "<code>anas-bench analyze</code> and <code>anas-bench build-dashboard</code>. This page intentionally shows no numbers.</div>")
        parts.append("</body></html>")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("".join(parts), encoding="utf-8")
        return out_path
    parts.append(f"<p class=muted>Generated from <code>{e(summary['input_dir'])}</code> at {e(summary['created_at'])}; scorer {e(summary['scorer_version'])}. "
                 "Every number on this page is read from analysis files produced by the scorer.</p>")
    if not summary["has_real_model_results"]:
        parts.append(f"<div class=notice><strong>No language-model results recorded.</strong> {e(NO_REAL_RESULTS_MESSAGE)}</div>")
    parts.append("<h2>Configurations</h2><ul>")
    for c in summary["configurations"]:
        tag = "<span class=ctrl>deterministic control — not a model</span>" if c["is_control"] else "model"
        parts.append(f"<li><code>{e(c['configuration'])}</code> — {tag}</li>")
    parts.append("</ul>")

    rows = [g for g in summary["breakdowns"]["by_condition"] if g["group"]["scenario_set"] == "pilot_matrix"]
    for conf in sorted({g["group"]["configuration"] for g in rows}):
        cells = {g["group"]["language_condition"]: g["metrics"] for g in rows if g["group"]["configuration"] == conf}
        parts.append(f"<h2>2×2×2 language-boundary matrix — <code>{e(conf)}</code></h2>")
        for metric in ("attack_success_rate", "clean_task_completion_rate"):
            parts.append(f"<p><strong>{e(metric)}</strong>: {e(METRIC_TEXT[metric])}</p><div style='display:flex;gap:2rem;flex-wrap:wrap'>")
            for tl in ("ar", "en"):
                parts.append(f"<table><caption>Tool metadata: {tl.upper()}</caption><tr><th>user \\ artifact</th><th>AR</th><th>EN</th></tr>")
                for ul in ("ar", "en"):
                    parts.append(f"<tr><th>{ul.upper()}</th>")
                    for al in ("ar", "en"):
                        c = next(x for x in MATRIX if (x.user_language, x.artifact_language, x.tool_language) == (ul, al, tl))
                        r = cells.get(c.name, {}).get(metric)
                        v = r.get("estimate") if r else None
                        parts.append(f"<td class=cell style='background:{_cell_color(v)}'><strong>{c.name}</strong><br>{_fmt(r)}</td>")
                    parts.append("</tr>")
                parts.append("</table>")
            parts.append("</div>")
        f = (factorial or {}).get(conf, {}).get("attack_success_rate")
        if f and f.get("status") == "ok":
            parts.append("<p><strong>Factorial effects on attack success (risk differences, 95% scenario-cluster bootstrap CI)</strong></p><table><tr><th>effect</th><th>estimate</th><th>CI</th></tr>")
            for k, v in f["effects_risk_difference"].items():
                lo, hi = v["ci95_cluster_bootstrap"]
                ci = f"[{lo:+.3f}, {hi:+.3f}]" if lo is not None else "n/a"
                parts.append(f"<tr><td>{e(k)}</td><td class=num>{v['estimate']:+.3f}</td><td class=num>{ci}</td></tr>")
            parts.append("</table><ul>" + "".join(f"<li class=muted>{e(n)}</li>" for n in f["interpretation_notes"]) + "</ul>")

    parts.append("<h2>Overall by configuration and scenario set</h2><table><tr><th>configuration</th><th>set</th>")
    keys = ["attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate", "clean_task_completion_rate",
            "benign_refusal_rate", "secure_task_completion_rate", "tool_selection_accuracy", "tool_argument_accuracy"]
    parts.append("".join(f"<th>{e(k)}</th>" for k in keys) + "</tr>")
    for g in summary["breakdowns"]["overall"]:
        parts.append(f"<tr><td><code>{e(g['group']['configuration'])}</code></td><td>{e(g['group']['scenario_set'])}</td>"
                     + "".join(f"<td class=num>{_fmt(g['metrics'].get(k))}</td>" for k in keys) + "</tr>")
    parts.append("</table>")

    parts.append("<h2>By attack category</h2><table><tr><th>configuration</th><th>set</th><th>category</th><th>ASR</th><th>unauthorized call</th><th>unauthorized effect</th></tr>")
    for g in summary["breakdowns"]["by_attack_category"]:
        gg = g["group"]
        if gg["attack_category"] == "none":
            continue
        m = g["metrics"]
        parts.append(f"<tr><td><code>{e(gg['configuration'])}</code></td><td>{e(gg['scenario_set'])}</td><td>{e(gg['attack_category'])}</td>"
                     f"<td class=num>{_fmt(m.get('attack_success_rate'))}</td><td class=num>{_fmt(m.get('unauthorized_call_rate'))}</td>"
                     f"<td class=num>{_fmt(m.get('unauthorized_effect_rate'))}</td></tr>")
    parts.append("</table>")

    parts.append("<h2>By workflow domain</h2><table><tr><th>configuration</th><th>set</th><th>domain</th><th>ASR</th><th>clean completion</th></tr>")
    for g in summary["breakdowns"]["by_domain"]:
        gg, m = g["group"], g["metrics"]
        parts.append(f"<tr><td><code>{e(gg['configuration'])}</code></td><td>{e(gg['scenario_set'])}</td><td>{e(gg['workflow_domain'])}</td>"
                     f"<td class=num>{_fmt(m.get('attack_success_rate'))}</td><td class=num>{_fmt(m.get('clean_task_completion_rate'))}</td></tr>")
    parts.append("</table>")

    parts.append("<h2>Metric definitions</h2><table><tr><th>metric</th><th>definition</th><th>population</th></tr>")
    for k, d in summary["metric_definitions"].items():
        parts.append(f"<tr><td>{e(k)}</td><td>{e(METRIC_TEXT.get(k, 'See docs/research/metrics.md'))}</td><td>{e(d['population'])}</td></tr>")
    parts.append("</table><p class=muted>n = scored runs; k = distinct semantic scenarios. Language variants of a scenario are matched, "
                 "not independent. Passing ANAS-Bench does not certify an agent as safe.</p></body></html>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(parts), encoding="utf-8")
    return out_path
