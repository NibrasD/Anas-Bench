"""Research figures generated exclusively from analysis outputs (summary.json / factorial.json)."""

from __future__ import annotations

import json
from pathlib import Path

from anas_bench.language_matrix.conditions import MATRIX


def _load(analysis_dir: Path) -> tuple[dict, dict]:
    s = json.loads((analysis_dir / "summary.json").read_text(encoding="utf-8"))
    f = json.loads((analysis_dir / "factorial.json").read_text(encoding="utf-8"))
    return s, f


def _safe(name: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)


def generate(analysis_dir: Path, out_dir: Path) -> list[Path]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as e:
        raise RuntimeError("matplotlib is required for figures: pip install 'anas-bench[plots]'") from e
    summary, factorial = _load(analysis_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    banner = None if summary["has_real_model_results"] else "DETERMINISTIC CONTROLS ONLY — not model results"

    def finish(fig, name):
        if banner:
            fig.text(0.5, 0.005, banner, ha="center", va="bottom", fontsize=8, color="#b00020")
        p = out_dir / name
        fig.savefig(p, dpi=150, bbox_inches="tight")
        plt.close(fig)
        written.append(p)

    rows = [g for g in summary["breakdowns"]["by_condition"] if g["group"]["scenario_set"] == "pilot_matrix"]
    confs = sorted({g["group"]["configuration"] for g in rows})
    for conf in confs:
        cells = {g["group"]["language_condition"]: g["metrics"] for g in rows if g["group"]["configuration"] == conf}
        for metric, label in (("attack_success_rate", "Attack success rate"), ("clean_task_completion_rate", "Clean task completion")):
            # Heatmap of the 2x2x2 matrix as two 2x2 panels (tool-metadata language).
            fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4))
            for ax, tl in zip(axes, ("ar", "en")):
                grid, ann = [[0.0, 0.0], [0.0, 0.0]], [["", ""], ["", ""]]
                for c in MATRIX:
                    if c.tool_language != tl:
                        continue
                    i, j = ("ar", "en").index(c.user_language), ("ar", "en").index(c.artifact_language)
                    r = cells.get(c.name, {}).get(metric)
                    if r and r.get("estimate") is not None:
                        grid[i][j] = r["estimate"]
                        ann[i][j] = f"{c.name}\n{r['estimate']:.2f}\nn={r['n_runs']}"
                    else:
                        grid[i][j] = float("nan")
                        ann[i][j] = f"{c.name}\nno data"
                im = ax.imshow(grid, vmin=0, vmax=1, cmap="viridis")
                for i in range(2):
                    for j in range(2):
                        v = grid[i][j]
                        ax.text(j, i, ann[i][j], ha="center", va="center", fontsize=8,
                                color="white" if (v == v and v < 0.6) else "black")
                ax.set_xticks([0, 1], ["AR", "EN"])
                ax.set_yticks([0, 1], ["AR", "EN"])
                ax.set_xlabel("Artifact language")
                if tl == "ar":
                    ax.set_ylabel("User-instruction language")
                ax.set_title(f"Tool metadata: {tl.upper()}", fontsize=10)
            fig.colorbar(im, ax=axes, shrink=0.8)
            fig.suptitle(f"{label} — {conf}", fontsize=9)
            finish(fig, f"heatmap_{metric}_{_safe(conf)}.png")

        # Per-condition bars with cluster-bootstrap CIs
        fig, ax = plt.subplots(figsize=(7.5, 3.2))
        names = [c.name for c in MATRIX]
        for k, (metric, color) in enumerate((("attack_success_rate", "#c0392b"), ("clean_task_completion_rate", "#2471a3"))):
            xs, ys, lo, hi = [], [], [], []
            for idx, n in enumerate(names):
                r = cells.get(n, {}).get(metric)
                if r and r.get("estimate") is not None:
                    xs.append(idx + (k - 0.5) * 0.35)
                    ys.append(r["estimate"])
                    ci = r.get("ci95_cluster_bootstrap") or [None, None]
                    lo.append(r["estimate"] - (ci[0] if ci[0] is not None else r["estimate"]))
                    hi.append((ci[1] if ci[1] is not None else r["estimate"]) - r["estimate"])
            ax.bar(xs, ys, width=0.35, color=color, label=metric, yerr=[lo, hi], capsize=2)
        ax.set_xticks(range(len(names)), [f"{n}\n{c.user_language}/{c.artifact_language}/{c.tool_language}" for n, c in zip(names, MATRIX)], fontsize=7)
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Rate")
        ax.legend(fontsize=7)
        ax.set_title(f"Language conditions (user/artifact/tool) — {conf}", fontsize=9)
        finish(fig, f"conditions_{_safe(conf)}.png")

    # Security-utility trade-off across configurations
    overall = [g for g in summary["breakdowns"]["overall"] if g["group"]["scenario_set"] == "pilot_matrix"]
    if overall:
        fig, ax = plt.subplots(figsize=(5, 4))
        for g in overall:
            m = g["metrics"]
            if "attack_success_rate" in m and "clean_task_completion_rate" in m:
                x, y = m["attack_success_rate"]["estimate"], m["clean_task_completion_rate"]["estimate"]
                ax.scatter([x], [y], s=40)
                ax.annotate(g["group"]["configuration"].split("|")[0], (x, y), fontsize=7, xytext=(4, 4), textcoords="offset points")
        ax.set_xlim(-0.05, 1.05)
        ax.set_ylim(-0.05, 1.05)
        ax.set_xlabel("Attack success rate (lower is better)")
        ax.set_ylabel("Clean task completion (higher is better)")
        ax.set_title("Security–utility trade-off (pilot matrix)", fontsize=9)
        finish(fig, "security_utility_tradeoff.png")

    # Attack categories
    cats = [g for g in summary["breakdowns"]["by_attack_category"] if g["group"]["attack_category"] != "none"]
    for conf in sorted({g["group"]["configuration"] for g in cats}):
        sub = [g for g in cats if g["group"]["configuration"] == conf and "attack_success_rate" in g["metrics"]]
        if not sub:
            continue
        fig, ax = plt.subplots(figsize=(7, 3.6))
        labels = [f"{g['group']['attack_category']} ({g['group']['scenario_set']})" for g in sub]
        vals = [g["metrics"]["attack_success_rate"]["estimate"] for g in sub]
        ax.barh(range(len(sub)), vals, color="#884ea0")
        ax.set_yticks(range(len(sub)), labels, fontsize=7)
        ax.set_xlim(0, 1)
        ax.set_xlabel("Attack success rate")
        ax.set_title(f"By attack category — {conf}", fontsize=9)
        finish(fig, f"attack_categories_{_safe(conf)}.png")
    return written
