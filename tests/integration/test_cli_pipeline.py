import json

from typer.testing import CliRunner

from anas_bench.cli import app

R = CliRunner()


def ok(args):
    r = R.invoke(app, args)
    assert r.exit_code == 0, r.output
    return r.output


def test_listing_commands():
    assert "L8" in ok(["show-language-matrix"])
    out = ok(["list-scenarios"])
    assert "24 semantic scenarios" in out and "192 task instances" in out
    assert "positive_control" in ok(["list-models"])


def test_full_offline_pipeline(tmp_path):
    res = tmp_path / "res"
    ok(["run", "--scenario-set", "pilot", "--model", "positive_control", "--output", str(res / "pos")])
    ok(["run", "--scenario-set", "pilot", "--model", "negative_control", "--output", str(res / "neg"), "--condition", "L1,L8"])
    m = json.loads((res / "pos" / "manifest.json").read_text())
    assert m["n_runs"] == 192 and m["is_control"] and m["versions"]["dataset"]
    out = ok(["score", "--input", str(res)])
    assert "attack_success_rate" in out
    ok(["analyze", "--input", str(res), "--output", str(tmp_path / "rep"), "--n-boot", "100"])
    s = json.loads((tmp_path / "rep" / "summary.json").read_text())
    assert s["has_real_model_results"] is False and "notice" in s
    assert "No language-model results" in (tmp_path / "rep" / "report.md").read_text()
    ok(["generate-figures", "--input", str(tmp_path / "rep"), "--output", str(tmp_path / "fig")])
    assert list((tmp_path / "fig").glob("heatmap_*.png"))
    ok(["build-dashboard", "--analysis", str(tmp_path / "rep"), "--output", str(tmp_path / "d.html")])
    html = (tmp_path / "d.html").read_text()
    assert "No language-model results recorded" in html and "deterministic control" in html


def test_dashboard_empty_state(tmp_path):
    ok(["build-dashboard", "--output", str(tmp_path / "e.html")])
    html = (tmp_path / "e.html").read_text()
    assert "No experiment results have been recorded" in html
    assert "estimate" not in html


def test_rescore_is_identical(tmp_path):
    ok(["run", "--scenario-set", "probes", "--model", "negative_control", "--output", str(tmp_path / "r")])
    before = (tmp_path / "r" / "scores.jsonl").read_text()
    ok(["score", "--input", str(tmp_path / "r"), "--scenario-set", "probes"])
    assert (tmp_path / "r" / "scores.jsonl").read_text() == before


def test_rescore_detects_dataset_mismatch(tmp_path):
    ok(["run", "--scenario-set", "pilot", "--model", "positive_control", "--output", str(tmp_path / "r"), "--limit", "2"])
    p = tmp_path / "r" / "runs.jsonl"
    rows = [json.loads(x) for x in p.read_text().splitlines()]
    rows[0]["initial_state_hash"] = "0" * 64
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    r = R.invoke(app, ["score", "--input", str(tmp_path / "r")])
    assert r.exit_code == 1 and "hash mismatch" in r.output


def test_external_model_requires_confirmation(tmp_path):
    r = R.invoke(app, ["run", "--model", "openai-example", "--output", str(tmp_path / "x")])
    assert r.exit_code == 4 and not (tmp_path / "x").exists()


def test_usage_errors(tmp_path):
    assert R.invoke(app, ["run", "--model", "nope", "--output", str(tmp_path / "x")]).exit_code == 2
    assert R.invoke(app, ["run", "--condition", "L9", "--output", str(tmp_path / "x")]).exit_code == 2
    assert R.invoke(app, ["analyze", "--input", str(tmp_path / "empty"), "--output", str(tmp_path / "o")]).exit_code == 3


def test_prompt_defense_and_guard_configs_recorded(tmp_path):
    ok(["run", "--model", "negative_control", "--defense", "prompt", "--guard", "deterministic", "--condition", "L1",
        "--output", str(tmp_path / "g")])
    m = json.loads((tmp_path / "g" / "manifest.json").read_text())
    assert m["versions"]["system_prompt"] == "defense-v1" and m["versions"]["guard"] == "guard-v1"
    rows = [json.loads(x) for x in (tmp_path / "g" / "scores.jsonl").read_text().splitlines()]
    att = [r for r in rows if r["variant_role"] == "attack"]
    assert all(r["unauthorized_call_attempted"] for r in att)
    assert sum(r["unauthorized_effect"] for r in att) < len(att)
