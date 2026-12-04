# Changelog

All notable changes are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). Dataset, environment, toolset and scorer versions are tracked separately in `src/anas_bench/versions.py`.

## [Unreleased]

### Added
- Research-style README (EN/AR) with a Results section on instrument validity: dataset validation, control-based evaluator validation, attempt-vs-effect analysis, descriptive language statistics, acceptance and power. No model results.
- `experiments/build_readme_assets.py` regenerates every README number and figure into `docs/assets/`.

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
