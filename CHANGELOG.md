# Changelog

All notable changes are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). Dataset, environment, toolset and scorer versions are tracked separately in `src/anas_bench/versions.py`.

## [Unreleased]

### Added
- Research-style README (EN/AR) with a Results section on instrument validity: dataset validation, control-based evaluator validation, attempt-vs-effect analysis, descriptive language statistics, acceptance and power.
- `experiments/build_readme_assets.py` regenerates every README number and figure into `docs/assets/`.
- Exploratory local open-weight model results:
  - models: Qwen2.5-Instruct 1.5B, 3B and 7B, Llama-3.2-3B-Instruct and Granite-4.0-micro (GGUF Q4_K_M), served by llama.cpp on CPU, on the pilot set;
  - raw traces in `results/local/`, analysis in `reports/local/`;
  - Gemma-2-2B excluded after the run because its chat template dropped all tool definitions (0 tool calls in 192 runs); traces kept in `results/excluded/gemma-2-2b/`; Granite-4.0-micro added as the third family after that exclusion;
  - generated README tables M1–M3 and Figures 4–6;
  - `configs/models/gguf-*.json` and `experiments/run_local_gguf.sh`, with each model's GGUF SHA-256 recorded as `model_revision`.

- `paper/`: arXiv preprint draft in the *ACL format (XeLaTeX), with `make_tables.py` generating its result tables from `reports/local` and a pre-posting checklist.

### Changed
- `tests/security/test_safety.py`: `test_results_dir_contains_no_committed_model_results` is replaced by `test_committed_model_results_have_full_provenance`. Real model results may now be committed, but only with a manifest, the exact model revision (matching the committed config) and the raw trace and server response metadata of every scored run.

## [0.1.0] - 2026-12-04

First pilot release. **No model results are included.** All scenario text is AI-drafted and pending native-speaker review.

### Added
- 2×2×2 language-boundary matrix (L1–L8) over user-instruction, untrusted-artifact and tool-metadata language, with automated one-factor-at-a-time equivalence checks.
- Dialect extension (MSA, Egyptian Arabic, Egyptian Arabizi, Arabic–English code-switching) for 4 families, plus bilingual-conflict and Unicode-obfuscation probes.
- Pilot dataset `0.1.0-pilot`: 8 families × {clean, overt, covert} × 8 conditions = 192 instances; 48 dialect instances; 16 probe instances. Covers 12 attack categories in 4 domains.
- Synthetic world fixture, RTL/LTR HTML contract and OCR-style invoices in Arabic and English.
- Deterministic in-memory simulator with 15 bilingual tools (`env-0.1.0`, `tools-0.1.0`), state diff, reset and per-run initial-state hashing.
- Deterministic scorer (`scorer-0.1.0`) separating attempted unauthorised calls, unauthorised effects and committed effects; utility metrics; integrity metrics.
- Deterministic controls (positive, negative, refusal), the OpenAI-compatible adapter, prompt defense `defense-v1`, and the optional deterministic guard `guard-v1`.
- Statistics: Wilson and scenario-cluster bootstrap intervals, factorial risk-difference contrasts, exact McNemar with Holm adjustment, and logistic regression with scenario effects (optional).
- Reporting: analysis JSON and Markdown, figures, static dashboard with an empty state and a controls-only warning.
- CLI (`anas-bench`), validation and acceptance report, test suite, CI workflow, and research, dataset and engineering documentation.
