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

- Defense baselines (exploratory): prompt defense (`defense-v1`) and deterministic guard (`guard-v1`) on Granite-4.0-micro and Llama-3.2-3B, 192 instances each. Raw traces are in `results/defenses/`. `experiments/defense_analysis.py` and `anas_bench.statistics.paired` give paired, scenario-cluster-bootstrapped differences by user-instruction language, written to `reports/defenses/`. They include a post-hoc sensitivity analysis that excludes runs whose only violations are emails to the principal. The paper gains §5.3 and Table 5; the README gains a defense section.
- Power analysis from pilot variance (`anas_bench.statistics.power`, `experiments/power_analysis.py`, `reports/power/`).
- Native-review kit: `review-export`, `review-import` and `review-agreement` CLI commands, with Krippendorff's α and Cohen's κ (`anas_bench.dataset.review`, `docs/dataset/native-review-protocol.md`).
- `docs/grants/`: funder map, seed and full proposals, budget model, outreach templates and next steps.
- `paper/`: arXiv preprint draft in the *ACL format (XeLaTeX), with `make_tables.py` generating its result tables from `reports/local` and a pre-posting checklist.

### Changed
- Repository links point to `github.com/NibrasD/Anas-Bench`. The repository was renamed and made public.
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
