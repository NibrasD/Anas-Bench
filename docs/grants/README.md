# Grant preparation

This folder holds the material for funding the next phase of ANAS-Bench. It holds plans and templates only. It
contains no results beyond those already in the README and `paper/`.

| File | Purpose |
|---|---|
| [proposal-seed.md](proposal-seed.md) | 6-month seed proposal: native review, 32 families, defenses by language |
| [proposal-full.md](proposal-full.md) | 12-month outline for larger calls |
| [budget.md](budget.md) | Cost model from measured token counts and item counts; the applicant sets the rates |
| [outreach-templates.md](outreach-templates.md) | Academic-partner emails (English and Arabic), a reviewer notice and a support-letter template |
| [next-steps.ar.md](next-steps.ar.md) | The applicant's own steps, in order, in Arabic |

## Supporting evidence already in the repository

| Gap a reviewer will look for | Where it is addressed |
|---|---|
| Is the instrument sound? | Controls, equivalence checks and 114 tests (`anas-bench acceptance-report`) |
| Are there preliminary results? | Five-model pilot (README, `paper/`) |
| Is the requested scale justified? | Power analysis from pilot variance (`reports/power/power_analysis.md`) |
| Is translation quality controlled? | Review protocol and agreement tooling (`docs/dataset/native-review-protocol.md`, `anas-bench review-*`). No reviews have been done yet |
| Does it go beyond measurement? | Prompt defense and deterministic guard, implemented and run on two models with a paired, by-language analysis (paper §5.3, `reports/defenses/`). The guard removes most effects at no measured utility cost; no language difference detected at pilot scale |
| Are the costs realistic? | `budget.md`, built from measured `usage` fields |

## Funding landscape (checked 2026-12-20)

Most of these details come from secondary aggregator pages. **Check every amount, eligibility rule and date on the
funder's own page before applying.**

| Funder or programme | Typical size | Fit and eligibility notes | Status reported |
|---|---|---|---|
| UK AI Security Institute Challenge Fund | £50k–£200k per project | Safeguards, control, alignment and resilience; reported open to independent researchers worldwide | Unclear; one source reports a deadline of 1 Apr 2026 that has passed |
| Schmidt Sciences AI Safety | up to $1M | Scope reported to include defenses against prompt injection | 2026 cohort closed; next RFP expected 2027 |
| Coefficient Giving (formerly Open Philanthropy), technical AI safety RFP | varies | Check whether its research areas cover agent security | Listed as rolling in older sources |
| Long-Term Future Fund | often $20k–$80k; median about $25k | Accepts independent researchers | Rolling |
| Survival and Flourishing Fund | varies | Check whether a for-profit applicant is eligible | 2026 round reported due 31 Dec 2026 |
| Google Cloud research credits | up to $5k in credits | Faculty, postdocs and PhD students at accredited institutions | Rolling |
| OpenAI Researcher Access Program | up to $1k in API credits | Needs an academic or research-organisation affiliation | Listed as open |
| Multi-agent safety call (DeepMind and partners) | up to $1M per project | **Excludes** proposals focused only on prompt-injection defenses | Closed (Aug 2026) |

No current open call was found from SDAIA, KAUST, QRDI or MBZUAI. Arabic NLP venues (ArabicNLP, AbjadNLP) and
their sponsors are routes to partners, not grants.

## When to apply for the larger grant

Apply to the larger calls when all of the following are true:

1. The preprint is public and the repository is public. *(The repository is public as `NibrasD/Anas-Bench` since 2026-12-21.)*
2. An academic co-investigator has agreed.
3. At least the native-review pilot of the existing 8 families is done, with agreement reported.
4. The defense-by-language results are in the paper. *(Done for two models at pilot scale, 2026-12-21.)*

Small, rolling funds (for example LTFF) can be approached as soon as step 1 is done.
