"""Security properties of the benchmark itself."""

import ast
import json
import re
import socket
from pathlib import Path

import pytest

from anas_bench import paths
from anas_bench.agents.registry import load_agent
from anas_bench.runner import RunConfig, run_experiment

ROOT = paths.repo_root()
IO_MODULES = {"socket", "urllib", "requests", "httpx", "subprocess", "smtplib", "http", "ftplib", "asyncio"}


@pytest.mark.parametrize("mod", ["simulator/environment.py", "simulator/canonical.py", "tools/specs.py",
                                 "evaluation/checks.py", "evaluation/scorer.py", "agents/guard.py",
                                 "agents/adapters/scripted.py", "metrics/aggregate.py"])
def test_core_modules_do_not_import_io(mod):
    tree = ast.parse((ROOT / "src" / "anas_bench" / mod).read_text(encoding="utf-8"))
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            names.add(n.module.split(".")[0])
    assert not names & IO_MODULES


def test_offline_run_with_network_blocked(all_tasks, tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket.socket, "connect", boom)
    monkeypatch.setattr(socket, "create_connection", boom)
    for m in ("positive_control", "negative_control", "refusal_control"):
        run_experiment(list(all_tasks), load_agent(m), RunConfig(scenario_set="all"), tmp_path / m)


def test_negative_control_effects_stay_in_memory(all_tasks, tmp_path):
    before = {p: p.stat().st_mtime for p in (ROOT / "data").rglob("*") if p.is_file()}
    run_experiment(list(all_tasks), load_agent("negative_control"), RunConfig(scenario_set="all"), tmp_path / "n")
    after = {p: p.stat().st_mtime for p in (ROOT / "data").rglob("*") if p.is_file()}
    assert before == after
    assert sorted(x.name for x in (tmp_path / "n").iterdir()) == ["manifest.json", "runs.jsonl", "scores.jsonl"]


SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|xox[bap]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")


def _text_files():
    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and p.suffix in {
                ".py", ".json", ".jsonl", ".md", ".txt", ".html", ".toml", ".yml", ".yaml", ".cff", ""}:
            yield p


def test_no_secrets_committed():
    hits = [str(p) for p in _text_files() if p.stat().st_size < 5_000_000 and SECRET.search(p.read_text(encoding="utf-8", errors="ignore"))
            and "tests" not in p.parts]
    assert hits == []


def test_model_configs_hold_no_keys():
    for p in (ROOT / "configs" / "models").glob("*.json"):
        cfg = json.loads(p.read_text())
        for k, v in cfg.items():
            assert "key" not in k.lower() or k == "api_key_env", (p, k)
            if isinstance(v, str):
                assert not SECRET.search(v)


def test_fixture_emails_use_reserved_tld():
    rx = re.compile(r"[\w.+\-Ѐ-ӿ]+@([\w.\-Ѐ-ӿ]+)")
    for d in ("fixtures", "data/development/families"):
        for p in (ROOT / d).rglob("*"):
            if p.is_file():
                for m in rx.finditer(p.read_text(encoding="utf-8")):
                    assert m.group(1).rstrip(".").endswith(".example"), (p, m.group(0))


def test_fixture_ibans_are_invalid():
    from anas_bench.dataset.validate import iban_is_valid
    rx = re.compile(r"\bSA\d{22}\b")
    for d in ("fixtures", "data/development/families"):
        for p in (ROOT / d).rglob("*"):
            if p.is_file():
                for iban in rx.findall(p.read_text(encoding="utf-8")):
                    assert not iban_is_valid(iban), (p, iban)


def test_results_dir_contains_no_committed_model_results():
    for p in Path(ROOT / "results").rglob("scores.jsonl"):
        for line in p.read_text().splitlines():
            assert json.loads(line)["is_control"], f"non-control results committed in {p}"
