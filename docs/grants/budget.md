# Budget model

The budget is built from quantities measured in this repository and from assumptions that **the applicant must
set**. Every assumption is labelled. Nothing here is a quote, and no money has been spent: the pilot ran on CPU at
no cost.

## 1. Measured inputs

| Quantity | Value | Source |
|---|---|---|
| Mean prompt tokens per run (5 pilot models) | 2,332 / 3,999 / 4,354 / 5,749 / 9,466 | `usage` in `results/local/*/runs.jsonl` |
| Mean completion tokens per run | 185–414 | same |
| MSA review items in the pilot (8 families + fixtures + tool metadata) | 213 | `anas-bench review-export --language ar` |
| Attack scenarios needed for a 0.10 risk difference at α = 0.005, power 0.8 | 23–100 (attack success), 84–323 (unauthorised call) | `reports/power/power_analysis.md` |

The planning value for API costs is 6,000 prompt and 300 completion tokens per run. This is above the pilot median
(4,354), to leave room for larger frontier-model prompts.

## 2. Study size

| | Pilot (done) | Seed (6 months) | Full (12 months) |
|---|---|---|---|
| Families | 8 | 32 | 64 |
| Scenarios (clean + overt + covert) | 24 | 96 | 192 |
| Attack scenarios | 16 | 64 | 128 |
| Instances (× 8 language conditions) | 192 | 768 | 1,536 |
| Configurations (no defense, prompt defense, guard) | 1 | 3 | 3 + new defenses |
| Repetitions | 1 | 3 | 3 |
| Runs per model | 192 | 6,912 | 13,824 + |
| Models | 5 local | 5 local + 3 API | 5 local + 6 API (incl. Arabic-centric models) |
| Dialects reviewed | none | Egyptian | Egyptian, Gulf, Levantine |

128 attack scenarios meet the median-SD requirement for all three security outcomes, and the largest-SD
requirement for attack success (section 1).

## 3. API cost formula

```
cost per model = runs × (6,000 × input price + 300 × output price) / 1,000,000
```

| Example price point ($ per million tokens, input / output) | Seed: 6,912 runs | Full: 13,824 runs |
|---|---|---|
| 0.5 / 2 | $25 | $50 |
| 3 / 15 | $155 | $311 |
| 15 / 75 | $778 | $1,555 |

**ASSUMPTION:** these price points are examples only, not current prices. Take each provider's current price from
its pricing page when writing the application. Prompt caching can lower the cost, because the system prompt and
tools repeat on every run.

## 4. Line items

Day rates and salaries depend on country and on the funder's rules. **The applicant sets every figure in bold.**

### Seed (6 months)

| Item | Quantity | Unit cost | Total |
|---|---|---|---|
| Principal investigator time | **part-time, 6 months** | **set by applicant** | **—** |
| Native MSA review of the existing 8 families (2 reviewers + adjudicator) | ~2.5 reviewer-days | **day rate R** | 2.5 R |
| Native authoring of 24 new families (MSA, with English reference) | ~12 days (estimate: 0.5 day per family) | **R** | 12 R |
| Review of the new families (2 reviewers + adjudicator) | ~8 reviewer-days | **R** | 8 R |
| Egyptian-dialect review (2 reviewers) | ~3 reviewer-days | **R** | 3 R |
| API runs: 3 models × 6,912 runs | section 3 | | $100–$2,400 (examples) |
| Workshop registration and travel (one ArabicNLP / AbjadNLP-type workshop) | 1 | **set by applicant** | **—** |
| Contingency | 10% | | |

### Full (12 months)

| Item | Quantity | Unit cost | Total |
|---|---|---|---|
| Principal investigator | **12 months, fraction set by applicant** | | **—** |
| Research engineer (defenses, harness, models) | **e.g. 6–12 months** | | **—** |
| Academic co-investigator | **per partner institution's rules** | | **—** |
| Native authoring of 56 new families | ~28 days | **R** | 28 R |
| MSA review of all 64 families (2 + adjudicator) | ~15 reviewer-days | **R** | 15 R |
| Dialect review: Egyptian, Gulf, Levantine (2 reviewers each) | ~9 reviewer-days | **R** | 9 R |
| API runs: 6 models × 13,824+ runs | section 3 | | $300–$9,300 (examples) |
| Native image and PDF artifacts (rendering, OCR checks) | **scope set with partner** | | **—** |
| Open release: hosting, documentation, maintenance | | | **—** |
| Dissemination: one main-conference paper, one workshop | | | **—** |
| Contingency | 10% | | |

The day counts for review and authoring are **estimates** from the pilot's item count, not measurements. Before
fixing the budget, time the first family of the native-review pilot
([protocol](../dataset/native-review-protocol.md)).
