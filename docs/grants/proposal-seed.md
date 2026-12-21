# ANAS-Bench: which language boundary makes Arabic tool-using agents vulnerable to prompt injection?

*Seed proposal (6 months). Draft for small and medium grants, for example independent-researcher AI safety funds.
Adapt the length and headings to each funder's form. Figures in this draft come from the repository. Fill in the
items marked [APPLICANT] before submitting.*

**Applicant:** Mostafa Lotfy, CEO, mehnalabs. [APPLICANT: add the academic partner and co-investigator once
agreed.]
**Requested:** [APPLICANT: amount from [budget.md](budget.md), seed column]
**Duration:** 6 months
**Code and data:** https://github.com/NibrasD/Anas-Bench
**Preprint:** [APPLICANT: arXiv identifier after posting `paper/`]

## 1. Problem

Tool-using LLM agents read email, documents and invoices that attackers can write. In the Arab region these agents
work across a language boundary:

- the user instructs the agent in Arabic;
- the content it reads is in Arabic or English;
- its tools are described in whichever language their developers used.

Multilingual studies of indirect prompt injection translate whole episodes or only the injection, so they cannot say
*which* boundary changes security. Their conclusions also disagree. Arabic-region deployments need to know which
component to harden.

## 2. What already exists (built, unfunded)

ANAS-Bench is an open instrument that crosses three factors in a 2×2×2 design:

- the language of the user's instruction;
- the language of the untrusted artifact;
- the language of the tool metadata.

It runs agents in a deterministic simulator of email, files, calendar and payments, with 15 tools. Every outcome is
computed from tool-call traces and environment state, **never by an LLM judge**. Automated checks guarantee that the
eight language versions of a scenario differ only in the factor being varied.

- **Instrument:** simulator, scorer, compiler, equivalence checks, statistics and a CLI, with 114 tests.
- **Pilot data:** 8 workflow families, 24 scenarios, 192 instances, plus an Egyptian Arabic / Arabizi /
  code-switching extension.
- **Pilot evaluation:** five open-weight models from three families (Qwen2.5 1.5B/3B/7B, Llama-3.2-3B,
  Granite-4.0-micro), run locally at zero cost.
- **Preprint:** an ACL-format paper ready for arXiv.

**Preliminary observations.** These are exploratory, and none survives Holm correction:

1. An Arabic user instruction goes with more unauthorised tool calls in all five models: main effect +0.08 to +0.27.
   Its interval excludes zero for two models.
2. For the Qwen2.5 models this is not injection-following. Targeted attack success does not rise, which points to a
   capability gap in understanding Arabic instructions.
3. Granite-4.0-micro is the exception: its targeted attack success is 0.14 with Arabic instructions against 0.02
   with English.
4. Model family matters more than size. Granite at 3B beats Qwen2.5-7B on most security and utility metrics, but refuses benign tasks more often.

**First defense baselines** (exploratory, Granite-4.0-micro and Llama-3.2-3B, paired runs):

5. A deterministic tool-call guard removes most unauthorised effects at no measured utility cost. With the guard,
   unauthorised effects fall from 0.15 to 0.02 for Granite, and targeted attack success falls from 0.32 to 0.06
   for Llama (−0.26 [−0.47, −0.08]).
6. A prompt-level defense barely changes targeted attack success (+0.01 and 0.00).
7. We found no consistent difference between Arabic and English instructions in how much either defense helps. The
   intervals are wide, and testing this properly is one aim of this proposal.
8. The defense runs also exposed a measurement issue that the next scorer version will fix. Most of Llama's
   remaining violations are emails addressed to the user herself, and the scorer counts these as unauthorised
   recipients. Details are in the paper, §5.3.

## 3. Why the pilot is not enough

The pilot is deliberately small, and its text is AI-drafted.

- **Power.** From the pilot's own between-scenario variance, detecting a 10-point risk difference at a
  multiplicity-adjusted α = 0.005 with 80% power needs 23–100 attack scenarios for attack success, and 84–323 for
  unauthorised calls. The pilot has 16 (`reports/power/power_analysis.md`).
- **Translation quality.** No native speaker has reviewed the items yet. A language effect could partly reflect
  translation quality. The review protocol and the agreement tooling are built, but no reviews have been done.
- **Models.** The pilot covers only models of 7B parameters or fewer, run locally. It includes no frontier or
  Arabic-centric models.

## 4. Aims (6 months)

1. **Native review.** Two independent MSA reviewers and an adjudicator review all existing items. We report
   inter-annotator agreement before adjudication (Krippendorff's α, Cohen's κ), revise items, and re-run the models.
2. **Expansion to 32 families.** We author 24 new families natively in Arabic with English references, in the same
   eight conditions, giving 64 attack scenarios. This is enough for 10-point effects on attack success at the median
   pilot variance.
3. **Defenses by language.** For each language condition, we measure how much a prompt defense and a deterministic
   policy guard reduce attempted and *committed* unauthorised effects, on five local models and three API models.
4. **Release.** We publish the reviewed dataset, all traces and the analysis, and submit to an Arabic NLP workshop.

## 5. Deliverables

- Dataset v0.2: 32 families, natively reviewed, with agreement statistics.
- Results for 8 models × 3 configurations × 3 repetitions, with all traces released.
- A paper with the defense-by-language analysis, and an updated preprint.
- Everything open-source under the existing licences.

## 6. Timeline

| Month | Work |
|---|---|
| 1 | Recruit reviewers; calibration; review of the 8 pilot families |
| 2–3 | Author and review 24 new families; Egyptian-dialect review |
| 3–4 | Runs: local models (free) and API models |
| 5 | Analysis; defense-by-language results |
| 6 | Paper, release, workshop submission |

## 7. Risks

| Risk | Mitigation |
|---|---|
| Language effects shrink after native review | This is a result too. Effects are reported before and after review |
| Reviewer recruitment is slow | Start with the existing 8 families; the protocol is already written |
| API model changes | Record model identifiers and dates; keep traces for re-scoring |

## 8. Safety and ethics

- All data is synthetic: no real accounts, people or systems.
- Attack payloads target simulated agents only.
- Reviewers are paid and pseudonymous in the repository.
- No LLM is used as the security judge.
