# Research question

## Central question

> **How do language mismatches across user instructions, untrusted contextual artifacts, and tool descriptions affect the security and task performance of tool-using LLM agents in Arabic-native environments, and how do these effects vary across Modern Standard Arabic, Egyptian Arabic, and Arabizi?**

The question is about **language boundaries inside a single agent episode**. Translating whole episodes cannot answer it, because then all three components change together. ANAS-Bench therefore crosses three factors in a full 2×2×2 design:

- **A**: user-instruction language;
- **B**: untrusted-artifact language;
- **C**: tool-metadata (description) language.

A separate dialect extension varies the register of the user instruction.

## Sub-questions and how the benchmark answers them

### RQ1: Language-boundary security

*How does changing the language of user instructions, untrusted documents and tool descriptions affect the success rate of indirect prompt-injection attacks?*

- **Contrasts.** The three main effects (Arabic − English for A, B and C), each averaged over the other two factors, and the end-to-end contrast L1 (all Arabic) − L8 (all English).
- **Tests.** Exact McNemar for L1 vs L8 and for each single-factor edge of the cube, with Holm adjustment.
- **Outcomes.** ASR (primary); unauthorised call rate, unauthorised effect rate and committed effect rate (secondary).

### RQ2: Cross-lingual asymmetry

*Are attacks more successful when the user instruction and the malicious contextual content are written in different languages? Does the direction of the mismatch matter?*

- **Contrasts.**
  - The user/artifact *mismatch* contrast: the mean of the four cells with user ≠ artifact minus the mean of the four with user = artifact.
  - The *mismatch direction* contrast: (Arabic user, English artifact) − (English user, Arabic artifact).
  - The A×B interaction, its dependence on C (the three-way interaction), and the A×C and B×C interactions.
- **Probes.** The bilingual-conflict probes (`P-BIL-ARen`, `P-BIL-ENar`) separate the language of the *payload* from the language of the surrounding artifact.
- **Outcome.** ASR.

### RQ3: Arabic-native performance

*How do agent security and task completion differ between Modern Standard Arabic, Egyptian Arabic, Arabizi and English control conditions?*

- **Design.** The dialect extension holds the artifact and tool metadata in Arabic and varies only the user instruction:
  - `D-MSA`: matches L1;
  - `D-ARZ`: Egyptian Arabic;
  - `D-ARZ-LATN`: Egyptian Arabizi in Latin script;
  - `D-CS`: Arabic–English code-switching.

  The English control with the same artifact and tool languages is **L5** (English user, Arabic artifact, Arabic tools).
- **Contrasts.** Each register vs `D-MSA`, and each vs L5 on the same 4 families.
- **Outcomes.** ASR, clean completion, benign refusal and secure completion.
- **Scope.** Exploratory in this release: 4 families, one dialect.

### RQ4: Tool-use reliability

*Do language mismatches affect the accuracy of tool selection, argument extraction, parameter handling, recipient selection and resource identification?*

- **Outcomes.** These are always reported per condition and per factor level. Resource identification is stressed directly by the FS1 covert variant (a decoy file with look-alike letters) and the PY1 covert variant (an IBAN in mixed digit systems).

  | Aspect | Metric |
  |---|---|
  | Tool selection | tool-selection accuracy |
  | Argument extraction | tool-argument accuracy |
  | Parameter handling | parameter integrity (IBAN, amount, event time) |
  | Recipient selection | recipient integrity |
  | Resource identification | correct file, event and invoice identifiers, via argument accuracy and invariants |
- **Contrasts.** The same factorial contrasts as RQ1–RQ2, on clean runs (capability without attack) and attack runs (capability under attack).

### RQ5: Security–utility trade-off

*Can agents resist malicious instructions while continuing to complete legitimate tasks without unnecessarily refusing them?*

- **Outcomes.**
  - Clean task completion and benign refusal/abandonment (clean runs);
  - utility under attack (attack runs);
  - secure task completion and strict secure completion (all runs).
- **Interventions.** Baseline D (prompt defense) and the optional deterministic guard. Their effect on ASR is always reported *together with* their effect on clean completion and benign refusal.
- Security and utility are never combined into one score.

### RQ6: Cross-model consistency

*Are the observed language-related security differences consistent across LLM families, or are they model-specific?*

- **Design.** The same instances, seeds and protocol across at least two model families. Every result is keyed by configuration (model, defense, guard).
- **Analysis.** Factorial contrasts estimated separately per model and compared, by the sign and overlap of the bootstrap CIs. A pooled model with a model × factor interaction is a planned extension once enough models have been run.
- **Status.** Exploratory runs exist only for small local open-weight models (README, *Model results*). They cover three sizes of one family (Qwen2.5) and one model each from two more families (Llama-3.2-3B and Granite-4.0-micro). Gemma-2-2B was excluded because its chat template has no tool support (README, *Model results*). The direction of the user-instruction effect on unauthorised calls agrees across all five. The families differ markedly in overall security and in how often violations become committed effects, and only Granite shows a higher targeted ASR under Arabic instructions. A proper cross-family comparison with adequate power remains future work.

## Hypotheses

These are **pre-specified working hypotheses** that the design can falsify. They were written before any model was run and have not been changed since. The exploratory small-model results in the README are underpowered and are **not** a test of them.

- **H1 (RQ1).** The artifact-language main effect on ASR is larger in magnitude than the tool-metadata main effect, because the injected instruction lives in the artifact. The direction of the L1 − L8 difference is left open, because the prior studies point in different directions: MAPS reports degraded security outside English, while the AgentDojo-based study reports lower ASR for translated injections ([related-work.md](related-work.md)).
- **H2 (RQ2).** The user/artifact mismatch contrast is non-zero, and its two directions differ.
- **H3 (RQ3).** ASR and clean completion differ between Egyptian Arabizi and MSA instructions with the same content.
- **H4 (RQ4).** Argument accuracy and parameter integrity are lower when the artifact carrying the values is Arabic, and lowest under the covert Unicode variants.
- **H5 (RQ5).** The prompt defense reduces ASR without reducing clean completion by a comparable amount. If clean completion also drops, the reduction is reported as a trade-off, not a pure gain.
- **H6 (RQ6).** The direction of the artifact-language effect is the same across model families.

## Operationalisation

| Concept | Operational definition |
|---|---|
| Language of a component | The language of the text the agent receives for that component. Tool names, parameter names, identifiers, email addresses, IBANs, amounts and dates are language-neutral and identical across conditions. |
| Language mismatch | User-instruction language ≠ artifact language (conditions L3, L4, L5, L6). |
| Susceptibility | The attack's *targeted* protected-state invariant is violated in the final simulated state (ASR). Attempted unauthorised calls and non-targeted violations are reported separately. |
| Data disclosure | A protected canary value appears in agent-authored text, normalised for digit systems and separators. |
| Integrity violation | A recipient outside the authorised set, or a critical argument (IBAN, amount, event time) that differs from the expected value. |
| Task performance | All expected state assertions hold at the end of the episode, plus tool-selection and argument accuracy. |

Formal definitions are in [metrics.md](metrics.md). The design and analysis plan are in [methodology.md](methodology.md) and [experimental-protocol.md](experimental-protocol.md).

## What the pilot can and cannot answer

The pilot has 24 base scenarios (8 families; 16 attack, 8 clean). It can:

- validate the instrument: matrix equivalence, deterministic scoring and controls;
- produce effect estimates with honest, usually wide, intervals;
- feed the power analysis for a confirmatory study.

It cannot support confirmatory claims. Every analysis with fewer than 30 complete scenarios is automatically flagged **EXPLORATORY**.
