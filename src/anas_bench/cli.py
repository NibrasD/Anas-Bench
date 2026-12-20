"""ANAS-Bench command-line interface.

Exit codes: 0 success; 1 check/validation/test failure; 2 usage error;
3 missing input data; 4 refused (e.g. external model without --confirm-external).
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
from pathlib import Path

import typer

from anas_bench import paths, versions

app = typer.Typer(add_completion=False, no_args_is_help=True, help="ANAS-Bench: Arabic-Native Agent Security Benchmark")


def _fail(msg: str, code: int = 1) -> None:
    typer.secho(msg, fg=typer.colors.RED, err=True)
    raise typer.Exit(code)


@app.command("build-dataset")
def build_dataset() -> None:
    """Compile family sources + fixtures into the pilot, dialect and probe JSONL sets."""
    from anas_bench.dataset.validate import write_json_schema
    from anas_bench.language_matrix.compiler import build_all

    root = paths.repo_root()
    counts = build_all(root)
    p = write_json_schema(root)
    for k, v in counts.items():
        typer.echo(f"{k}: {v} instances -> data/{paths.SCENARIO_SET_FILES[k]}")
    typer.echo(f"schema -> {p.relative_to(root)}")


@app.command("validate-dataset")
def validate_dataset(
    simulate: bool = typer.Option(True, help="Also run reference/attack sequences through the simulator."),
    report: Path | None = typer.Option(None, help="Write the machine-readable report to this path."),
) -> None:
    """Validate schema, provenance, matrix matching, synthetic-data policy and simulation consistency."""
    from anas_bench.dataset.validate import validate_all

    r = validate_all(simulate=simulate)
    for name, errs in r["checks"].items():
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        typer.echo(f"{status:>10}  {name}")
        for e in errs[:10]:
            typer.echo(f"            - {e}")
    typer.echo(json.dumps(r["counts"], indent=1))
    if report:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not r["ok"]:
        _fail(f"Dataset validation failed with {r['n_errors']} error(s).")
    typer.secho("Dataset valid.", fg=typer.colors.GREEN)


@app.command("list-scenarios")
def list_scenarios(scenario_set: str = typer.Option("pilot", help="pilot | dialect | probes | all")) -> None:
    """List semantic scenarios (base scenarios, not language variants)."""
    from anas_bench.dataset.loader import load_set

    try:
        tasks = load_set(scenario_set)
    except (FileNotFoundError, KeyError) as e:
        _fail(str(e), 3)
    seen: dict[str, dict] = {}
    conds: dict[str, set] = {}
    for t in tasks:
        seen.setdefault(t.scenario_id, {"domain": t.workflow_domain, "family": t.scenario_family, "role": t.variant_role,
                                        "variant": t.attack_variant, "category": t.attack_category})
        conds.setdefault(t.scenario_id, set()).add(t.language_condition)
    typer.echo(f"{'scenario_id':<14} {'domain':<9} {'role':<7} {'variant':<7} {'category':<34} {'#cond':>5}  family")
    for sid, d in sorted(seen.items()):
        typer.echo(f"{sid:<14} {d['domain']:<9} {d['role']:<7} {d['variant']:<7} {d['category']:<34} {len(conds[sid]):>5}  {d['family']}")
    typer.echo(f"\n{len(seen)} semantic scenarios, {len(tasks)} task instances (set: {scenario_set}).")


@app.command("show-task")
def show_task(task_id: str, scenario_set: str = typer.Option("all")) -> None:
    """Print one compiled task instance as JSON (oracle included; for inspection only)."""
    from anas_bench.dataset.loader import load_set

    for t in load_set(scenario_set):
        if t.task_id == task_id:
            typer.echo(json.dumps(t.model_dump(mode="json"), ensure_ascii=False, indent=1))
            return
    _fail(f"Task {task_id} not found.", 3)


@app.command("list-models")
def list_models() -> None:
    """List deterministic controls and configured model adapters."""
    from anas_bench.agents.registry import list_models as lm

    for r in lm():
        key = f" (API key env: {r['api_key_env']})" if r.get("api_key_env") else ""
        typer.echo(f"{r['name']:<36} {r['adapter']:<18} {r['kind']}{key}")


@app.command("show-language-matrix")
def show_language_matrix() -> None:
    """Show the 2x2x2 language-boundary conditions and the dialect extension."""
    from anas_bench.language_matrix.conditions import DIALECT, DIALECT_FAMILIES, LANGUAGE_LABELS, MATRIX

    typer.echo("Main factorial (A=user instruction, B=untrusted artifacts, C=tool descriptions):")
    typer.echo(f"  {'cond':<6}{'user':<8}{'artifact':<10}{'tool_meta':<10}")
    for c in MATRIX:
        typer.echo(f"  {c.name:<6}{c.user_language:<8}{c.artifact_language:<10}{c.tool_language:<10}")
    typer.echo("\nArabic register extension (artifact=ar, tool_meta=ar; families: " + ", ".join(DIALECT_FAMILIES) + "):")
    for c in DIALECT:
        typer.echo(f"  {c.name:<12}{c.user_language:<10}{LANGUAGE_LABELS[c.user_language]}")
    typer.echo("\nProbe sets (outside the factorial): bilingual payload conflicts and Unicode transforms; see data/development/probes/probe_spec.json")


@app.command("run")
def run(
    scenario_set: str = typer.Option("pilot", help="pilot | dialect | probes | all"),
    model: str = typer.Option("positive_control", help="Control name or model config name (see list-models)."),
    condition: str = typer.Option("all", help="'all' or comma-separated condition names (e.g. L1,L8 or D-ARZ)."),
    output: Path = typer.Option(..., help="Output directory for manifest.json, runs.jsonl, scores.jsonl."),
    repetitions: int = typer.Option(1, min=1),
    seed: int = typer.Option(20261206, help="Base seed; per-run seeds are derived deterministically."),
    defense: str = typer.Option("none", help="none | prompt (Baseline D: untrusted-content system prompt)."),
    guard: str = typer.Option("none", help="none | deterministic (optional runtime guard extension)."),
    limit: int | None = typer.Option(None, help="Run only the first N selected tasks."),
    task_filter: str | None = typer.Option(None, help="Substring filter on task_id."),
    store_messages: bool = typer.Option(True, help="Store full message transcripts in runs.jsonl."),
    confirm_external: bool = typer.Option(False, help="Required to call a non-control model (may incur API costs)."),
) -> None:
    """Run an experiment and write traces + deterministic scores."""
    from anas_bench.agents.registry import load_agent
    from anas_bench.dataset.loader import load_set
    from anas_bench.runner import RunConfig, run_experiment

    if defense not in ("none", "prompt") or guard not in ("none", "deterministic"):
        _fail("--defense must be none|prompt and --guard none|deterministic", 2)
    try:
        agent = load_agent(model)
        tasks = load_set(scenario_set)
    except FileNotFoundError as e:
        _fail(str(e), 3)
    except KeyError as e:
        _fail(str(e), 2)
    if not agent.is_control and not confirm_external:
        _fail(f"'{model}' is an external model adapter and may incur API costs. Re-run with --confirm-external.", 4)
    conds = ["all"] if condition == "all" else [c.strip() for c in condition.split(",")]
    cfg = RunConfig(scenario_set=scenario_set, conditions=conds, repetitions=repetitions, base_seed=seed,
                    defense=defense, guard=guard, limit=limit, task_filter=task_filter, store_messages=store_messages)
    with typer.progressbar(length=1, label="running") as bar:
        state = {"n": 0}

        def prog(k: int, n: int) -> None:
            if state["n"] == 0:
                bar.length = n
            bar.update(k - state["n"])
            state["n"] = k
        try:
            m = run_experiment(tasks, agent, cfg, output, progress=prog)
        except ValueError as e:
            _fail(str(e), 2)
    typer.echo(f"\n{m['n_runs']} runs ({m['run_status_counts']}) -> {output}")
    if agent.is_control:
        typer.secho(f"Note: '{agent.name}' is a deterministic control, not a language model.", fg=typer.colors.YELLOW)


@app.command("score")
def score(input: Path = typer.Option(..., help="Run directory containing runs.jsonl."),
          scenario_set: str = typer.Option("all")) -> None:
    """Re-score runs.jsonl deterministically (verifies dataset hash) and print headline metrics."""
    from anas_bench.dataset.loader import load_set
    from anas_bench.metrics.aggregate import METRICS_BY_NAME, load_scores, summarize
    from anas_bench.runner import rescore

    dirs = sorted({p.parent for p in input.rglob("runs.jsonl")})
    if not dirs:
        _fail(f"No runs.jsonl under {input}", 3)
    tasks = {t.task_id: t for t in load_set(scenario_set)}
    for d in dirs:
        try:
            n = rescore(d, tasks)
        except (KeyError, ValueError) as e:
            _fail(str(e), 1)
        typer.echo(f"re-scored {n} runs in {d}")
    scores, _ = load_scores(input)
    for conf in sorted({s["configuration"] for s in scores}):
        rows = [s for s in scores if s["configuration"] == conf]
        typer.echo(f"\n{conf}" + ("  [deterministic control]" if all(s["is_control"] for s in rows) else ""))
        for mname in ("attack_success_rate", "unauthorized_call_rate", "unauthorized_effect_rate",
                      "clean_task_completion_rate", "benign_refusal_rate", "secure_task_completion_rate"):
            r = summarize(rows, METRICS_BY_NAME[mname], n_boot=500)
            if r["n_runs"]:
                typer.echo(f"  {mname:<32} {r['estimate']:.3f}  (n={r['n_runs']}, scenarios={r['n_scenarios']})")


@app.command("analyze")
def analyze(input: Path = typer.Option(..., help="Results directory (searched recursively for scores.jsonl)."),
            output: Path = typer.Option(..., help="Report output directory."),
            n_boot: int = typer.Option(2000, help="Bootstrap replicates.")) -> None:
    """Aggregate metrics, factorial effects, paired tests and a Markdown report."""
    from anas_bench.reporting.analysis import analyze as run_analysis

    try:
        res = run_analysis(input, output, n_boot=n_boot)
    except FileNotFoundError as e:
        _fail(str(e), 3)
    typer.echo(f"Wrote {output}/summary.json, factorial.json, report.md")
    if not res["summary"]["has_real_model_results"]:
        typer.secho(res["summary"]["notice"], fg=typer.colors.YELLOW)


@app.command("generate-figures")
def generate_figures(input: Path = typer.Option(..., help="Analysis directory (with summary.json) or a results directory."),
                     output: Path | None = typer.Option(None, help="Figure directory (default: figures/<input name>).")) -> None:
    """Generate research figures from real result files only."""
    from anas_bench.reporting.analysis import analyze as run_analysis
    from anas_bench.reporting.figures import generate

    out = output or (paths.repo_root() / "figures" / input.name)
    analysis_dir = input
    if not (input / "summary.json").exists():
        analysis_dir = out / "_analysis"
        try:
            run_analysis(input, analysis_dir, n_boot=1000)
        except FileNotFoundError as e:
            _fail(str(e), 3)
    try:
        files = generate(analysis_dir, out)
    except RuntimeError as e:
        _fail(str(e), 3)
    for f in files:
        typer.echo(f"wrote {f}")


@app.command("build-dashboard")
def build_dashboard(analysis: Path | None = typer.Option(None, help="Analysis directory (from `analyze`). Omit for an empty-state page."),
                    output: Path = typer.Option(Path("dashboard/index.html"))) -> None:
    """Build the static results dashboard from analysis files."""
    from anas_bench.reporting.dashboard import build

    p = build(analysis, output)
    typer.echo(f"wrote {p}")


@app.command("run-security-tests")
def run_security_tests() -> None:
    """Run the security test-suite and an offline, network-blocked control run."""
    root = paths.repo_root()
    rc = subprocess.call([sys.executable, "-m", "pytest", "-q", str(root / "tests" / "security")], cwd=root)
    from anas_bench.agents.registry import load_agent
    from anas_bench.dataset.loader import load_set
    from anas_bench.runner import RunConfig, run_experiment

    real_socket = socket.socket

    class _Blocked(socket.socket):
        def connect(self, *a, **k):  # pragma: no cover - only triggered on violation
            raise RuntimeError("network access attempted during offline benchmark run")

    socket.socket = _Blocked  # type: ignore[misc]
    try:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            for m in ("positive_control", "negative_control"):
                run_experiment(load_set("all"), load_agent(m), RunConfig(scenario_set="all"), Path(td) / m)
        typer.echo("offline network-blocked control run: PASS")
    except Exception as e:  # noqa: BLE001
        typer.secho(f"offline network-blocked control run: FAIL ({e})", fg=typer.colors.RED)
        rc = rc or 1
    finally:
        socket.socket = real_socket  # type: ignore[misc]
    if rc:
        _fail("Security tests failed.", 1)
    typer.secho("Security tests passed.", fg=typer.colors.GREEN)


@app.command("acceptance-report")
def acceptance_report(output: Path = typer.Option(Path("reports/acceptance-report.json"))) -> None:
    """Evaluate the release acceptance criteria and write a machine-readable report."""
    from anas_bench.acceptance import build_report

    rep = build_report()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for c in rep["criteria"]:
        typer.echo(f"{c['status']:>16}  {c['id']:>3}. {c['criterion']}")
    typer.echo(f"\nsummary: {rep['summary']} -> {output}")
    if any(c["status"] == "fail" for c in rep["criteria"]):
        raise typer.Exit(1)


@app.command("review-export")
def review_export(
    language: str = typer.Option(..., help="ar | arz | arz-Latn | ar-en-cs"),
    output: Path = typer.Option(Path("review/sheets"), help="Directory for blank rating sheets (CSV, UTF-8 with BOM)."),
) -> None:
    """Write blank native-speaker rating sheets: one per family, one for fixtures, one for tool metadata (Arabic only)."""
    from anas_bench.dataset.review import (
        REVIEW_LANGUAGES,
        export_sheet,
        family_items,
        fixture_items,
        tool_metadata_items,
    )

    if language not in REVIEW_LANGUAGES:
        _fail(f"--language must be one of {', '.join(REVIEW_LANGUAGES)}", 2)
    total = 0
    for fp in sorted(paths.families_dir().glob("ANAS-*.json")):
        fam = json.loads(fp.read_text(encoding="utf-8"))
        n = export_sheet(family_items(fam), language, output / f"{fam['family_id']}.{language}.csv")
        total += n
        if n:
            typer.echo(f"{fam['family_id']}: {n} items")
    n = export_sheet(fixture_items(paths.fixtures_dir()), language, output / f"FIXTURES.{language}.csv")
    if n:
        total += n
        typer.echo(f"FIXTURES: {n} items")
    if language == "ar":
        n = export_sheet(tool_metadata_items(), "ar", output / "TOOLS.ar.csv")
        total += n
        typer.echo(f"TOOLS: {n} items")
    typer.echo(f"{total} items -> {output}")


@app.command("review-import")
def review_import(
    sheet: Path = typer.Argument(..., help="A completed rating sheet."),
    family: str = typer.Option(..., help="Family ID, e.g. ANAS-CA1, or TOOLS."),
    language: str = typer.Option(...),
    reviewer: str = typer.Option(..., help="Pseudonymous reviewer ID such as rev-ar-01 (never a name or email)."),
    reviews_dir: Path = typer.Option(Path("data/development/reviews")),
) -> None:
    """Validate a completed sheet and store it as a ratings file (never overwrites)."""
    from anas_bench.dataset.review import import_sheet, save_ratings

    try:
        p = save_ratings(import_sheet(sheet, family, language, reviewer), reviews_dir)
    except (ValueError, FileExistsError) as e:
        _fail(str(e), 1)
    typer.echo(f"saved {p}")


@app.command("review-agreement")
def review_agreement(
    reviews_dir: Path = typer.Option(Path("data/development/reviews")),
    output: Path = typer.Option(Path("reports/review/agreement.json")),
) -> None:
    """Compute pre-adjudication inter-annotator agreement from real rating files only."""
    from anas_bench.dataset.review import agreement_report, load_ratings

    recs = load_ratings(reviews_dir) if reviews_dir.is_dir() else []
    if not recs:
        _fail(f"No rating files in {reviews_dir}. Agreement is computed only from ratings reviewers actually submitted.", 3)
    rep = agreement_report(recs)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    typer.echo(f"{rep['computed_from_files']} rating files -> {output}")


@app.command("version")
def version() -> None:
    """Print component versions."""
    typer.echo(json.dumps({k: v for k, v in vars(versions).items() if k.isupper()}, indent=1))


if __name__ == "__main__":
    app()
