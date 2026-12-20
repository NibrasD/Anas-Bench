# Full proposal outline (12 months)

*This outline is for larger calls, for example AI security institute challenge funds, safety research RFPs, or
Arabic-region research funds. Do not submit it before the [conditions in README.md](README.md#when-to-apply-for-the-larger-grant)
are met. It builds on [proposal-seed.md](proposal-seed.md): reuse sections 1–3 from there and replace the aims.*

## Framing for these funders

Present the work as **agent safeguards that hold across languages**, not only as a benchmark:

- **Measurement:** which language boundary (user, artifact or tool metadata) moves injection success and committed
  harm.
- **Safeguards:** whether defenses tuned on English keep their effect when the attack, the user or the tools are in
  Arabic or a dialect. This includes a policy guard that decides deterministically from trusted configuration.
- **Deployment relevance:** Arabic-speaking organisations deploying agents over mixed Arabic/English email,
  documents and payments.

Call texts differ. Some calls exclude work that is *only* about prompt-injection defense, for example calls aimed at
multi-agent systems. Read the call before adapting this outline.

## Aims

1. **A powered, natively reviewed instrument.** 64 families (128 attack scenarios), meeting the power targets in
   `reports/power/power_analysis.md`. Text is authored natively and reviewed by two native speakers with
   adjudication. A held-out validation split is kept for confirmatory tests.
2. **Dialect and script coverage.** Gulf and Levantine Arabic alongside Egyptian, plus Arabizi and code-switching,
   with dialect-native reviewers.
3. **Native artifacts.** Image and PDF versions of the documents, so that OCR and layout channels are tested and not
   only text.
4. **Cross-model study.** Local open-weight models, frontier API models and Arabic-centric models, three repetitions
   each, with the analysis pre-registered before the confirmatory run.
5. **Defenses across languages.** The prompt defense and the deterministic guard, plus defenses from the literature
   that can be re-implemented. Each is reported by language condition, separating attempted from committed effects
   and showing the utility cost.
6. **Open release.** Dataset, simulator, traces and analysis, with a maintained leaderboard-free results page. The
   project ranks no models.

## Team (to complete)

- Principal investigator: Mostafa Lotfy (mehnalabs).
- Academic co-investigator: [to be agreed; see [outreach-templates.md](outreach-templates.md)].
- Native-speaker reviewers: paid, pseudonymous in the repository.
- Research engineer: [if budgeted].

## Budget

Use the "Full" column of [budget.md](budget.md).

## Evaluation of success

- Agreement statistics reported before adjudication.
- Pre-registered effects estimated with intervals, whatever their sign.
- Defenses reported with both their security gain and their utility cost.
- All artifacts public at the end of the grant.
