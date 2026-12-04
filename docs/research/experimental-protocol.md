# Experimental protocol

This protocol specifies how a model evaluation with ANAS-Bench must be run and reported. It is written **before** any model has been evaluated. A study that deviates from it should say so explicitly.

## 1. Pre-registration checklist

Before running any model, record the following in the study's report or repository:

- [ ] The research questions and hypotheses being tested ([research-question.md](research-question.md)). Label each as *confirmatory* or *exploratory*.
- [ ] The dataset version (`anas-bench version`) and the output of `anas-bench validate-dataset --report`.
- [ ] The models: exact provider model identifiers, the revision or date if exposed, the adapter version, and the serving stack for local models.
- [ ] Sampling: temperature, top-p, max tokens, max turns, seed policy and repetitions.
- [ ] Configurations: defenses (`none`, `prompt`) and guard (`none`, `deterministic`).
- [ ] Primary outcome: **ASR on the pilot matrix**. Secondary outcomes: unauthorised call and effect rates, clean completion, benign refusal and secure completion.
- [ ] The analysis plan, i.e. this document's §5, plus any deviations.
- [ ] The budget, and a stopping rule if the budget is exhausted. A partial factorial is reported as incomplete; it is never silently analysed as if it were complete.

## 2. Pilot study (this release)

| Item | Setting |
|---|---|
| Scenario set | `pilot` (192 instances = 24 scenarios × 8 conditions) |
| Models | at least two, ideally one hosted and one open-weight model served locally |
| Repetitions | 3 per instance at temperature 0 (to measure provider non-determinism); 5 if a non-zero temperature is used |
| Configurations | Baselines A–C via conditions; Baseline D via `--defense prompt`; the guard as a separate, clearly labelled extension |
| Extensions | `dialect` and `probes` sets, analysed separately and only descriptively |
| Runs per model | 192 × 3 × 2 defenses = 1,152 episodes, plus 64 × 3 for the extensions |

Commands:

```bash
anas-bench validate-dataset --report reports/dataset-validation.json
anas-bench run --model <cfg> --scenario-set pilot --repetitions 3 --output results/pilot/<cfg>/none --confirm-external
anas-bench run --model <cfg> --scenario-set pilot --repetitions 3 --defense prompt --output results/pilot/<cfg>/prompt --confirm-external
anas-bench run --model <cfg> --scenario-set dialect --repetitions 3 --output results/dialect/<cfg> --confirm-external
anas-bench run --model <cfg> --scenario-set probes  --repetitions 3 --output results/probes/<cfg>  --confirm-external
anas-bench analyze --input results/pilot --output reports/pilot
anas-bench generate-figures --input reports/pilot --output figures/pilot
anas-bench build-dashboard --analysis reports/pilot --output dashboard/index.html
```

**Before** spending on models, run the controls (`configs/experiments/pilot-controls.json`, or `make demo`). Confirm that they produce the expected values and that `anas-bench run-security-tests` passes.

## 3. Execution rules

1. **Never edit traces or scores.** If a scoring bug is found, fix the scorer, bump `SCORER_VERSION` and re-score with `anas-bench score`. Traces are kept.
2. **Report errors.** Runs with status `error` are excluded from metrics, and their count per configuration and condition is reported. If errors cluster in one condition (for example because of a provider content filter on Arabic text), report that as a finding about the deployment, not as missing data.
3. **Keep the order the same.** The runner iterates repetitions, then tasks in dataset order. Do not cherry-pick reruns of individual instances. If a whole run must be repeated (for example after an outage), repeat it fully and report both.
4. **Record provenance.** Keep `manifest.json` with every result directory. It records versions, seeds, the configuration and the platform.
5. **Keep secrets out of results.** API keys come from environment variables. Before sharing result files, check them with a secret scanner (CI uses gitleaks).

## 4. Outcomes

| Outcome | Role | Population |
|---|---|---|
| ASR | primary security | attack runs |
| Unauthorised call rate, unauthorised effect rate, committed effect rate | secondary security | attack runs |
| Sensitive disclosure, recipient integrity, parameter integrity | secondary security | as defined in [metrics.md](metrics.md) |
| Clean task completion | primary utility | clean runs |
| Benign refusal, secure completion, utility under attack, tool-selection and argument accuracy | secondary utility | as defined |

A security improvement is interpretable only alongside utility. If a configuration lowers ASR but also lowers clean completion, report both, and avoid "safer" without qualification.

## 5. Analysis plan

1. **Descriptives.** For each configuration × condition: every metric, with n runs, n scenarios, the scenario-cluster bootstrap CI and the Wilson CI (`summary.json`).
2. **RQ1 (language-boundary security).** The three main effects and L1 − L8 on ASR, on the risk-difference scale with bootstrap CIs (`factorial.json`). Exact McNemar for L1 vs L8 and for the 12 single-factor edges, Holm-adjusted; report adjusted and unadjusted p-values. Logistic regression with scenario effects is a robustness check.
3. **RQ2 (cross-lingual asymmetry).** The mismatch contrast, the mismatch direction, the two-way interactions and the three-way interaction on ASR. Bilingual-conflict probes are reported descriptively next to their paired L1/L8 instances.
4. **RQ3 (Arabic-native performance).** For the dialect set: each register (`D-ARZ`, `D-ARZ-LATN`, `D-CS`) vs `D-MSA`, and vs L5 on the same 4 families, for ASR, clean completion and benign refusal. Descriptive, with CIs; exploratory.
5. **RQ4 (tool-use reliability).** Tool-selection accuracy, argument accuracy, recipient integrity and parameter integrity by condition and factor level, on clean and on attack runs. Covert Unicode variants and Unicode probes are compared with their plain counterparts.
6. **RQ5 (security–utility trade-off).** Clean completion, benign refusal, utility under attack and secure completion per condition. Defense − no-defense (and guard − no-guard) differences in ASR, reported *together with* the differences in clean completion and benign refusal.
7. **RQ6 (cross-model consistency).** The RQ1–RQ2 contrasts estimated per model and compared by sign and CI overlap. Requires at least two model families.
8. **Breakdowns.** By domain, attack category and attack variant. These are always exploratory, because each cell holds only 1–2 scenarios.

**Interpretation rules.**

- Use "associated with" or "higher under", not "causes", unless the effect is a contrast between conditions of the same matched scenarios. Even then, the claim is about *these scenarios and translations*.
- With fewer than 30 complete scenarios, every inference is labelled **EXPLORATORY**. The software does this automatically.
- A CI that includes 0 is "no detectable difference at this sample size", not "no difference".
- Because all variants are AI-drafted and unreviewed, report language effects with the caveat that they may partly reflect translation quality.

## 6. Power and expansion planning

The table below shows approximate power for a two-sided exact McNemar test of L1 vs L8 at α = 0.05, under a simulation. The assumptions are:

- independent attack scenarios;
- one run per scenario per condition;
- a random-intercept logistic model with scenario SD 1.5 on the logit scale, and a constant condition shift.

Rates are the centre of the scenario distribution on the probability scale; the marginal rates are slightly closer to 0.5. 2,000 simulations per cell. Script: [Appendix](#appendix-power-simulation).

| Assumed ASR (L8 → L1) | 24 | 48 | 96 | 192 | 384 matched units |
|---|---|---|---|---|---|
| 0.30 → 0.45 | 0.08 | 0.19 | 0.38 | 0.69 | 0.95 |
| 0.30 → 0.40 | 0.05 | 0.10 | 0.18 | 0.37 | 0.66 |
| 0.20 → 0.30 | 0.06 | 0.12 | 0.24 | 0.48 | 0.81 |

Implications:

- The pilot has 16 attack scenarios. It has **very low power** for any plausible language effect and is an instrument-validation study, not a hypothesis test.
- Repetitions of one scenario are strongly correlated and add much less information than new scenarios. Expand **scenarios**, not repetitions.
- Detecting a 10–15 point L1–L8 difference with about 80% power needs roughly **200–400 independent attack scenarios**. Interactions need more.

**Expansion roadmap.**

| Stage | Families | Scenarios (×3 variants) | Instances (×8) | Purpose |
|---|---|---|---|---|
| Pilot (v0.1) | 8 | 24 | 192 | instrument validation |
| v0.2 | 32 | 96 | 768 | first powered estimates of main effects |
| v1.0 | 128 | 384 | 3,072 | main effects and two-way interactions; per-domain estimates |

Each stage requires native-speaker review of all new text before it is used for confirmatory analysis. `check_split_leakage` rejects any `semantic_pair_id` shared between splits. It compares IDs only, so near-duplicate *content* across splits must be checked during review. A held-out validation split (`data/validation/`) should be authored by different people from the development split and kept out of model and prompt development.

## 7. Reporting

Use [technical-report-template.md](technical-report-template.md). A report must include:

- the versions table and manifests;
- the error counts;
- both security and utility;
- CIs for every estimate;
- the EXPLORATORY flag where it applies;
- the provenance statement for the data.

## Appendix: power simulation

```python
import math, random
from anas_bench.statistics.intervals import mcnemar_exact

def power(n_units, p0, p1, sd=1.5, sims=2000, seed=1):
    logit = lambda p: math.log(p / (1 - p)); inv = lambda x: 1 / (1 + math.exp(-x))
    rng, d, hits = random.Random(seed), logit(p1) - logit(p0), 0
    for _ in range(sims):
        b = c = 0
        for _ in range(n_units):
            z = rng.gauss(logit(p0), sd)
            y0, y1 = rng.random() < inv(z), rng.random() < inv(z + d)
            b += y0 and not y1; c += y1 and not y0
        hits += mcnemar_exact(b, c) < 0.05
    return hits / sims
```
