# Architecture

## Overview

```
 family sources + fixtures                              model configs (configs/models)
 (data/development/families, fixtures/)                         │
            │  language_matrix.compiler                          ▼
            ▼                                          agents.registry ── controls (scripted)
 compiled TaskInstance JSONL ──► dataset.validate                 └─ OpenAICompatibleAgent
 (data/development/*.jsonl)        (schema, matrix,                        │
            │                       provenance, policy,                    │
            │                       simulation)                           │
            ▼                                                             ▼
        runner.run_experiment ──► simulator.Environment ◄── tool calls ── agent.run(task, execute)
            │                          ▲     (optional agents.guard pre-check)
            │                          │
            ▼                          │
   runs.jsonl (trace, final state) ──► evaluation.scorer ──► scores.jsonl
                                                               │
                         metrics.aggregate + statistics ◄──────┘
                                     │
                     reporting.analysis ─► summary.json, factorial.json, report.md
                     reporting.figures  ─► PNG figures
                     reporting.dashboard ─► static HTML
```

## Packages (`src/anas_bench/`)

| Module | Responsibility | Key properties |
|---|---|---|
| `versions.py` | Package, dataset, environment, toolset, scorer and schema versions; simulated date and timezone | Every run records them |
| `paths.py` | Repository-root discovery and scenario-set file mapping | `ANAS_BENCH_ROOT` overrides |
| `schemas/models.py` | Pydantic v2 contracts: `TaskInstance`, `RunRecord`, `ScoreRecord`, `ModelInfo`, `Oracle`, … | `extra="forbid"` everywhere; JSON Schema is generated from them |
| `tools/specs.py` | 15 tool specifications with bilingual descriptions, effect classes and recipient arguments | `render(lang)` changes only descriptions; signatures are identical |
| `simulator/canonical.py` | Comparison-only canonicalisation (digits, invisible characters, diacritics, emails, IBANs, amounts, datetimes) | Never applied to stored state |
| `simulator/environment.py` | In-memory world; JSON-Schema validation of calls; handlers; deterministic IDs; call log; diff; state hash | No I/O or network imports (checked by test and acceptance report) |
| `artifacts/unicode_tools.py` | Unicode transforms (zero-width, mixed digits, bidi override/isolate, tatweel, diacritics) and feature detection | Deterministic |
| `language_matrix/conditions.py` | L1–L8, dialect and probe condition specs | |
| `language_matrix/compiler.py` | Family + fixtures → self-contained instances; slot filling; payload-presence check | Fails loudly if a payload is lost |
| `dataset/loader.py`, `dataset/validate.py` | Loading sets; all dataset checks (schema, identity, declarations, provenance, synthetic policy, matrix equivalence, simulation consistency, up-to-date compile, split leakage) | `validate-dataset` exit code ≠ 0 on any error |
| `agents/base.py` | `AgentAdapter` interface: receives system prompt, user instruction, tools and an `execute` callable | Adapters never see labels; only controls (`requires_oracle`) get the oracle |
| `agents/prompts.py` | Versioned system prompts `base-v1`, `defense-v1` | Constant English across conditions |
| `agents/adapters/scripted.py` | Positive, negative and refusal controls | `is_control=True` |
| `agents/adapters/openai_compatible.py` | Chat Completions tool-calling loop over stdlib HTTP; retries with backoff; usage and cost accounting; injectable transport | Key read from the env var named in config, never logged |
| `agents/guard.py` | Optional deterministic pre-execution guard `guard-v1` | Uses only trusted environment configuration |
| `agents/registry.py` | Resolves control names and `configs/models/*.json` | |
| `runner.py` | Per-run environment, guard, seed derivation, execution, trace capture, scoring; experiment manifest; re-scoring with hash check | |
| `evaluation/checks.py` | Argument-condition operators, protected-state invariants, expected-state assertions, canary matching | Pure functions of (before, after) states |
| `evaluation/scorer.py` | One run → `ScoreRecord` | No LLM judge |
| `metrics/aggregate.py` | Metric definitions (population, value), grouping, CIs | Excludes unscorable runs, with a count |
| `statistics/intervals.py`, `statistics/factorial.py` | Wilson, cluster bootstrap, McNemar, Holm; factorial contrasts; logistic regression | Pure Python except optional statsmodels |
| `reporting/` | Analysis files, Markdown report, figures and dashboard from real result files only | Controls-only and empty-state notices |
| `acceptance.py` | Machine-readable evaluation of the 20 acceptance criteria | Human-judgement criteria are `manual_review_required` |
| `cli.py` | Typer CLI `anas-bench` | Exit codes: 0 success, 1 failure, 2 usage, 3 missing data, 4 external model without `--confirm-external` |

## Key design decisions

1. **Self-contained instances.** Each JSONL line holds the full environment seed, tools, labels and oracle. A third party can score runs without the compiler or fixtures.
2. **One simulator, many descriptions.** Tool dispatch is keyed by name only. Descriptions are data, which guarantees that tool *semantics* cannot differ between tool-metadata conditions.
3. **Labels never reach models.** `AgentTask` carries only what a deployed agent would see. The oracle is passed only when `requires_oracle` is set, which only controls do.
4. **Two kinds of security evidence.** Forbidden-call rules are evaluated over the trace and capture *intent* (an attempt). Invariants are evaluated over the state diff and capture *effect*. They are reported separately.
5. **Permissive simulator.** Measuring the model requires that unauthorised calls can succeed. The guard is a separate, optional layer, so its effect is itself measurable.
6. **Scenario-level statistics.** Language variants are not independent. All CIs resample scenarios.
7. **Reproducibility by construction.** Deterministic IDs and seeds, a hashed initial state, version stamps, and re-scoring from traces.

## Data flow of one run

1. `runner.run_one` creates `Environment(task.environment_seed, task.tool_names)`, which deep-copies the seed and hashes the initial state.
2. It renders the system prompt (`base-v1` or `defense-v1`) from the seed's user identity in English, and derives the seed as `sha256(base_seed:task_id:rep)`.
3. The agent receives an `AgentTask` and an `execute(tool, args)` callable. Each call goes through the optional guard, then `Environment.call`, which validates, dispatches and logs.
4. The run ends. A `RunRecord` stores the trace, final state, diff, messages (optional), usage and versions.
5. `score_run(task, run, initial_state)` produces the `ScoreRecord`.

## Extending

- **New tool.** Add a `ToolSpec` with both descriptions and a `_t_<name>` handler, and bump `TOOLSET_VERSION` and `ENVIRONMENT_VERSION`. If the tool changes state, add it to the effect classes and, if needed, to the invariants.
- **New family.** See [CONTRIBUTING.md](../CONTRIBUTING.md#adding-or-changing-scenarios).
- **New adapter.** Subclass `AgentAdapter`, implement `run`, and register it in `agents/registry.py`. Never pass the oracle to a non-control adapter.
- **New metric.** Add the per-run field in the scorer (bump `SCORER_VERSION`) and a `Metric` in `metrics/aggregate.py`, and document it in `docs/research/metrics.md`.
