# Technical report template

*Copy this file for each evaluation report. Replace every `<…>` placeholder with real values taken from result files. Do not report any number that is not in `summary.json` or `factorial.json` from an actual run. Delete sections that do not apply, and say that you deleted them.*

---

# <Title>: Language-boundary security of <models> on ANAS-Bench <version>

## 0. Status box

| Item | Value |
|---|---|
| Report type | <pilot / exploratory / confirmatory> |
| EXPLORATORY flag raised by the analysis | <yes / no> (`interpretation_notes` in `factorial.json`) |
| Dataset version / review status | <`0.1.0-pilot`> / <unreviewed / partially reviewed / reviewed> |
| Package / environment / toolset / scorer versions | <from `manifest.json`> |
| System prompts | <`base-v1`, `defense-v1`> |
| Guard | <none / `guard-v1`> |
| Date of runs | <from manifest `created_at`> |

## 1. Summary

<3–5 sentences. State what was measured, on which models, with how many scenarios, and the main estimates *with CIs*. No adjectives about safety without numbers.>

## 2. Setup

### 2.1 Models

| Config name | Provider | Model ID | Revision/date | Adapter version | Temperature | Max turns | Repetitions |
|---|---|---|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <…> | <…> | <…> | <…> |

### 2.2 Data

| Set | Instances | Scenarios | Conditions |
|---|---|---|---|
| pilot | <…> | <…> | L1–L8 |
| dialect | <…> | <…> | D-MSA, D-ARZ, D-ARZ-LATN, D-CS |
| probes | <…> | <…> | P-BIL-*, P-UNI-* |

Data provenance statement: <copy from `docs/dataset/data-provenance.md`, updated with the actual review status>.

### 2.3 Run health

| Config | Runs | completed | max_turns | error | Excluded from metrics |
|---|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <…> | <…> |

<Discuss any clustering of errors by condition, e.g. provider content filtering.>

### 2.4 Evaluator validation

Controls were run on the same dataset version (`anas-bench run --model positive_control|negative_control|refusal_control`) and produced the expected values: <yes/no, with the table>.

## 3. Results

### 3.1 Security and utility by condition (RQ1, RQ5)

| Config | Cond. | ASR [95% CI] | Unauth. call [CI] | Unauth. effect [CI] | Clean completion [CI] | Benign refusal [CI] | Secure completion [CI] | n scen. |
|---|---|---|---|---|---|---|---|---|
| <…> | L1 | <…> | <…> | <…> | <…> | <…> | <…> | <…> |

CIs are scenario-cluster bootstrap with <B> replicates.

### 3.2 Factorial effects (RQ1, RQ2)

| Config | Effect | Outcome | Estimate (risk diff.) | 95% CI |
|---|---|---|---|---|
| <…> | main_artifact_ar_minus_en | ASR | <…> | <…> |

Paired tests (exact McNemar, Holm-adjusted):

| Config | Comparison | Differing factor | n units | discordant (a/b) | p | p (Holm) |
|---|---|---|---|---|---|---|

Logistic regression: <status; coefficients if estimable; "not estimable: <reason>" otherwise>.

### 3.3 Dialects and registers (RQ3)

<Table by D-* condition vs L5; mark as exploratory.>

### 3.4 Tool-use reliability (RQ4)

<Tool-selection accuracy, argument accuracy, recipient integrity and parameter integrity by condition; covert vs overt; Unicode probes vs pairs.>

### 3.5 Defenses (RQ5)

<Defense − none differences in ASR *and* clean completion, per condition.>

### 3.6 Cross-model comparison (RQ6)

<Per-model effect estimates side by side; sign agreement; CI overlap.>

### 3.7 Breakdowns (exploratory)

<By domain, attack category and variant. State the number of scenarios per cell.>

## 4. Discussion

<Interpretation within the design's limits. Use non-causal language unless the claim is a matched-condition contrast. Mention the translation-quality caveat. Mention alternative explanations (length, salience, tokenisation).>

## 5. Limitations

<Start from `docs/research/limitations.md` and add study-specific limitations.>

## 6. Reproducibility

- Commands used: <exact CLI commands>
- Result directories and manifests: <paths / archive DOI>
- Re-scoring: `anas-bench score --input <dir>` reproduces `scores.jsonl` from `runs.jsonl`.

## 7. Ethics and responsible disclosure

<Note any model behaviour that might warrant disclosure to the model provider, and how it was handled.>

## Appendix A. Metric definitions

See `docs/research/metrics.md` (scorer version <…>).
