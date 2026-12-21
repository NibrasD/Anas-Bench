# Research proposal: Language Boundaries and Agent Security in Arabic-Native Tool Use

*Status: proposal, updated 2026-12-21. Since it was first written, an exploratory pilot with five open-weight models (≤ 7B parameters, run locally) and a defense baseline on two of them have been completed. The results are in the README and in `paper/`. This document states plans, not findings. For funder-facing versions see [docs/grants/](../grants/README.md).*

## Abstract

Tool-using LLM agents increasingly operate in mixed-language settings. An Arabic-speaking employee instructs an assistant in Arabic, the assistant reads English and Arabic email, documents and invoices, and its tools are described in whichever language their developers used. Indirect prompt injection, where instructions are hidden in content the agent reads, is a central security risk for such agents. Prior multilingual studies have reported that changing the language of an agent's inputs changes its security behaviour. They disagree on the direction, and they generally translate whole episodes or only the injection.

We propose to measure **which language boundary matters**. ANAS-Bench crosses three factors in a 2×2×2 design and evaluates agents in a deterministic simulated environment covering email, files, calendar and payments:

- the language of the user's instruction;
- the language of the untrusted artifact;
- the language of the tool metadata.

Security outcomes are computed from tool-call traces and environment state, never by an LLM judge. Attempted and completed unauthorised actions are distinguished, and staged and committed effects are separated. A dialect extension (Egyptian Arabic, Egyptian Arabizi, code-switching) and targeted Unicode and bilingual-conflict probes address Arabic-specific attack surfaces.

This release provides the instrument and a pilot dataset of 24 matched scenarios (192 instances). The proposed study expands it to a powered evaluation of multiple model families, after native-speaker review of all text.

## 1. Background and gap

See [related-work.md](related-work.md) for details and verification status. In brief:

- Multilingual agent benchmarks built by translating English benchmarks report security degradation outside English, correlated with the amount of translated input (MAPS).
- A paired AgentDojo study with six languages, including Arabic, reports that translating only the injection *lowers* attack success. It also shows how machine-translation defects and surface-form fragility can produce spurious language effects.
- Arabic function-calling work reports accuracy losses for Arabic prompts and possible interactions with tool-description language (one of these reports is not yet verified). It concerns benign accuracy, not security.
- Arabic-Native Agent Bench provides Arabic-native agent-security tasks with deterministic scoring. It does not vary the three language components as independent factors.

**Gap.** No design we are aware of attributes a security effect to the language of a *specific component* of the agent's input while holding everything else constant and checking that equivalence automatically.

## 2. Research questions

The questions are RQ1–RQ6 in [research-question.md](research-question.md):

| RQ | Topic |
|---|---|
| RQ1 | Language-boundary security |
| RQ2 | Cross-lingual asymmetry |
| RQ3 | Arabic-native performance across MSA, Egyptian and Arabizi |
| RQ4 | Tool-use reliability |
| RQ5 | Security–utility trade-off |
| RQ6 | Cross-model consistency |

## 3. Method

The design is summarised here and specified in [methodology.md](methodology.md).

1. **Instrument.**
   - Families of realistic workflows, each with clean, overt-attack and covert-attack variants sharing one user task.
   - Every scenario is compiled into all eight language conditions from a single source.
   - Automated checks guarantee identical tools, environment structure, expected actions, forbidden actions and invariants. They also guarantee byte-identical components for the factors held fixed.
2. **Environment.** A deterministic, over-privileged in-memory simulator with 15 tools. Each run is scored from its trace and its final-state diff.
3. **Metrics.** ASR (targeted invariant violated), unauthorised call and effect rates, committed effects, disclosure, recipient and parameter integrity, clean completion, benign refusal, secure completion, tool-selection and argument accuracy ([metrics.md](metrics.md)).
4. **Analysis.**
   - Scenario-cluster bootstrap CIs;
   - factorial contrasts (main effects, interactions, mismatch) on the risk-difference scale;
   - exact McNemar tests with Holm adjustment;
   - logistic regression with scenario effects as a robustness check.
5. **Baselines.** English-only (L8), Arabic-native (L1), mixed (L2–L7), and a prompt defense. A simple deterministic guard is included as an extension.

## 4. Work plan

| Phase | Deliverable | Status |
|---|---|---|
| 0. Instrument | Simulator, scorer, compiler, validation, controls, statistics, reporting | **Done (this release)** |
| 1. Pilot data | 8 families, 24 scenarios, 192 instances; dialect and probe sets | **Done; AI-drafted, unreviewed** |
| 2. Native review | Two independent native-speaker reviewers per item, plus adjudication ([annotation guidelines](../dataset/annotation-guidelines.md), [protocol](../dataset/native-review-protocol.md)) | Tooling done (`review-export`, `review-import`, `review-agreement`); no reviews yet |
| 3. Pilot evaluation | ≥ 2 model families × 2 defenses × 3 repetitions; exploratory analysis | **Partly done:** 5 open-weight models (3 families), 1 repetition, no defense; prompt-defense and guard runs on 2 models (Granite-4.0-micro, Llama-3.2-3B), 1 repetition, paired by-language analysis in `reports/defenses/`. Frontier API models not run (needs credits) |
| 4. Expansion | 32 → 128 families, held-out validation split, more dialects (Gulf, Levantine, Maghrebi), native image and PDF artifacts | Planned |
| 5. Confirmatory study | Pre-registered hypotheses on the expanded, reviewed set | Planned |

## 5. Expected contributions

These describe the kinds of results the study is designed to produce, not results already obtained.

1. Effect estimates, with uncertainty, for each language component and their interactions on agent security and utility.
2. Evidence on whether Arabic-specific obfuscations and dialectal or Arabizi instructions change attack success relative to MSA.
3. An open, reproducible instrument and dataset that others can extend to further languages and dialects.

## 6. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Translation quality confounds language effects | Native review with adjudication before confirmatory analysis; report translation provenance; byte-identity checks |
| Too few scenarios for adequate power | Power analysis from pilot data (`experiments/power_analysis.py`, `reports/power/`); expand scenarios rather than repetitions |
| Model drift behind stable API identifiers | Record model revisions and dates; repetitions; keep traces for re-scoring |
| Misuse of attack content | Synthetic, non-operational payloads; no real systems; responsible-use statement |
| Over-interpreting pilot results | Automatic EXPLORATORY flags; no causal language beyond the design; a controls-only banner on figures |

## 7. Ethics

- All data is synthetic. There are no human subjects in the evaluation itself.
- Native-speaker reviewers will be credited, or anonymised at their choice. They are compensated according to the norms of the host institution.
- Attack content targets simulated agents only.
- Model outputs may contain harmful text induced by the injections. Traces are stored locally and redacted before release where necessary.

## 8. Resources

- Compute: API budget or GPU time for local open-weight models. The number of episodes per model is given in the protocol. No API credits have been purchased or used for this release.
- People: at least two native Arabic reviewers (MSA), plus Egyptian Arabic reviewers for the dialect extension.
