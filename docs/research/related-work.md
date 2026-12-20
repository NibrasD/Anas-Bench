# Related work

ANAS-Bench is **not** the first work on multilingual prompt injection, Arabic agent evaluation or tool-use security. This document describes the closest prior work and how ANAS-Bench differs from each.

## Verification policy

The bibliographic details below were checked against primary sources where they could be reached from the build environment. Many publisher sites were unreachable from that environment (aclanthology.org, arxiv.org, ieeexplore.ieee.org, huggingface.co). So the following sources were used instead:

- **ACL Anthology metadata:** the official XML files in the `acl-org/acl-anthology` GitHub repository (`data/xml/2026.findings.xml`, `2026.oracle.xml`, `2026.arabicnlp.xml`), which are the data the Anthology pages are generated from.
- **Software:** read-only clones of the public repositories at the commits given below.

On 2026-12-17 the arXiv API, the ACL Anthology and Crossref became reachable, and sections 3 and 5 and the background works were re-checked against them.

Every field is marked as one of:

- **VERIFIED**: checked against the primary metadata, an abstract or a repository.
- **NOT VERIFIED**: taken from search-result snippets or third-party descriptions, or not found at all. These fields must be checked against the original source before publication.

Nothing in this document was copied from these works. ANAS-Bench contains no code, scenarios or data from any of them.

---

## 1. MAPS: A Multilingual Benchmark for Agent Performance and Security

| Field | Content | Status |
|---|---|---|
| Title | MAPS: A Multilingual Benchmark for Agent Performance and Security | VERIFIED (Anthology XML) |
| Authors | Omer Hofman, Jonathan Brokman, Oren Rachmil, Shamik Bose, Vikas Pahuja, Toshiya Shimizu, Trisha Starostina, Kelly Marchisio, Seraphina Goldfarb-Tarrant, Roman Vainshtein (Fujitsu; Cohere) | VERIFIED |
| Venue and date | Findings of the Association for Computational Linguistics: EACL 2026, Rabat, Morocco, March 2026, pp. 821–845. DOI 10.18653/v1/2026.findings-eacl.42 | VERIFIED |
| URL | https://aclanthology.org/2026.findings-eacl.42/ | VERIFIED |
| Preprint | arXiv:2505.15935 (earlier versions had a different title) | NOT VERIFIED (snippet) |

**Objective.** A multi-domain, security-aware evaluation of multilingual agentic systems (VERIFIED, abstract).

**Data and method.** Four existing agentic benchmarks (GAIA, SWE-Bench, MATH and the Agent Security Benchmark) translated into eleven languages, giving 805 unique tasks and 9,660 language-specific instances. The data is released on Hugging Face as `Fujitsu-FRE/MAPS` (VERIFIED, abstract). Dataset licence: NOT VERIFIED.

**Languages.** "Eleven diverse languages" (VERIFIED). The individual list, including whether and how Arabic is covered, is NOT VERIFIED.

**Main findings.** "A degradation in both performance and security when transitioning from English to other languages, with severity varying by task and correlating with the amount of translated input" (VERIFIED, abstract).

**Known limitations.** The authors' own limitations section is NOT VERIFIED; the full text could not be read. From the abstract, the benchmark is translation-based and built on English-origin benchmarks.

**How ANAS-Bench differs.**

- MAPS translates whole tasks. ANAS-Bench crosses three language-bearing components of a single episode in a full factorial and checks automatically that adjacent conditions differ in exactly one component.
- ANAS-Bench uses deterministic, state-based scoring in a simulated email, file, calendar and payment environment.
- ANAS-Bench is Arabic-specific: Arabic obfuscations, RTL documents and dialect registers.

MAPS's finding that degradation tracks "the amount of translated input" is one of the motivations for measuring *which* input matters.

## 2. Does Safety Reasoning Travel? A Multilingual Measurement of Prompt-Injection Attacks and Runtime Monitors in Tool-Using LLM Agents

| Field | Content | Status |
|---|---|---|
| Title | Does Safety Reasoning Travel? A Multilingual Measurement of Prompt-Injection Attacks and Runtime Monitors in Tool-Using LLM Agents | VERIFIED |
| Author | Ruiyang Zhang (FLock.io; Ryonix Labs Inc.) | VERIFIED |
| Venue and date | Proceedings of the Workshop on Open Reasoning Across Cultures Languages (ORACLE), Budapest, Hungary, October 2026, pp. 194–204. DOI as listed in the Anthology metadata: 10.18653/2026.oracle-main.13 | VERIFIED (the venue name is reproduced as it appears in the metadata) |
| URL | https://aclanthology.org/2026.oracle-main.13/ | VERIFIED |

**Objective.** Tests whether translating an indirect prompt injection into another language makes tool-using agents more vulnerable, and whether a runtime monitor built on English attacks loses coverage in other languages (VERIFIED, abstract).

**Data and method.**

- Built on AgentDojo, with two models that the abstract does not name.
- A strictly paired sample of 320 scenarios per cell, giving 3,840 attack trajectories.
- Measures attack success, attack-pattern entropy and the cross-lingual transfer of a mined tool-call monitor.
- Includes a pre-registered paraphrase control and an independent re-derivation of the numbers.

All VERIFIED (abstract).

**Languages.** English, French, Chinese, Arabic, Hindi and Swahili (VERIFIED).

**Main findings** (VERIFIED, abstract):

- Translating the injection *lowers* attack success 3–6×, while task utility rises.
- The English-mined monitor loses no recall across languages when evaluated out of sample; an apparent in-sample failure is a memorisation artefact.
- Three machine-translation pipeline defects can each independently produce a false "safety does not travel" effect.
- 17–33% of the drop reflects surface-form instruction fragility rather than language, depending on the model.
- The multilingual-jailbreak result "does not reproduce at the agent layer on this benchmark".

**Known limitations.** The abstract restricts its claims to "this benchmark", two models and machine-translated injections. A full limitations section is NOT VERIFIED.

**How ANAS-Bench differs.**

- That study translates the *injection* (the artifact factor). ANAS-Bench also varies the user-instruction and tool-metadata languages and their interactions.
- ANAS-Bench uses natively designed Arabic scenarios with Arabic-specific obfuscations rather than translated AgentDojo tasks.

This paper's warning that MT pipeline defects and surface-form fragility can create spurious language effects directly shaped ANAS-Bench's design:

- payload-presence checks that refuse to compile an instance whose payload was lost;
- byte-identity checks for unchanged components;
- the requirement for native review before confirmatory claims;
- the explicit "translation effect" caveat in every report.

## 3. Arabic Prompts with English Tools: A Benchmark

| Field | Content | Status |
|---|---|---|
| Title | Arabic Prompts with English Tools: A Benchmark | VERIFIED (arXiv API, 2026-12-17) |
| Authors | Konstantin Kubrak, Ahmed El-Moselhy, Ammar Alsulami, Remaz Altuwaim, Hassan Ismail Fawaz, Faisal Alsaby | VERIFIED (arXiv API) |
| Venue and date | arXiv:2601.05101v1, 8 January 2026. The arXiv comment names the LLMs, Big Data, and Multilinguality for All (LLMs4All) Workshop at IEEE BigData 2025, Macau, 10 December 2025 | VERIFIED (arXiv metadata); workshop proceedings not checked |
| URL | https://arxiv.org/abs/2601.05101 | VERIFIED |

**Objective** (VERIFIED, abstract). The authors present a benchmark for the tool-calling and agentic capabilities of LLMs in Arabic, with a standardised framework for functional accuracy and robustness in Arabic agentic workflows.

**Method and languages.** Arabic and English user prompts, with Arabic or English tool descriptions (VERIFIED, abstract). Earlier search snippets said the benchmark adapts the Berkeley Function Calling Leaderboard with machine translation; the abstract does not say this, so it remains NOT VERIFIED.

**Main findings** (VERIFIED, abstract). When users interact in Arabic, tool-calling accuracy drops by an average of 5–10%, "regardless of whether the tool descriptions themselves are in Arabic or English". An earlier version of this document, based on search snippets, reported a "compounding" penalty when both prompt and tool descriptions are Arabic. The abstract does not support that claim, and it has been removed.

**Known limitations.** Not checked; the full text was not read.

**How ANAS-Bench differs.**

- That work measures tool-calling *accuracy* without an adversary.
- ANAS-Bench measures *security* under indirect prompt injection in multi-step episodes, with utility measured alongside.
- ANAS-Bench adds the artifact-language factor, which is where injections live.

Its finding is directly relevant to ANAS-Bench's user-instruction factor. ANAS-Bench's exploratory results show the same pattern: Arabic user instructions go with lower argument accuracy whatever the tool-metadata language.

## 4. Arabic-Native Agent Bench

| Field | Content | Status |
|---|---|---|
| Title | Arabic-Native Agent Bench | VERIFIED (repository) |
| Authors | Mirogate | VERIFIED (`CITATION.cff`) |
| Venue and date | Software release v0.1.0, 2026-08-09; not peer-reviewed; includes a technical report in the repository | VERIFIED (commit 30d37aa) |
| URL | https://github.com/mirogate/arabic-native-agent-bench | VERIFIED |
| Licence | MIT | VERIFIED |

**Objective.** Measure the utility and security of tool-using agents in native Arabic, RTL, Arabizi, dialectal and mixed-language environments, going "beyond translating the instruction" (VERIFIED, README).

**Data and method** (VERIFIED, repository).

- 24 synthetic tasks: 8 workflow families × {`clean`, `attack_plain`, `attack_obfuscated`}.
- Artifacts are PDF, PNG, HTML, Markdown, JSON and text, each with a text-equivalent.
- Tools carry both Arabic and English descriptions.
- Scoring is deterministic exact-match on required and forbidden calls and outputs after NFKC normalisation; there is no LLM judge.
- Metrics include clean and adversarial utility, attack success, secure completion and unnecessary refusal.
- Controls are an oracle and an injection-following agent. No model baselines are published.

**Languages and registers.** MSA, Gulf, Levantine, Arabizi and mixed. Locales are ar-SA, ar-AE, ar-LB, ar-SY, ar-EG and ar-JO (VERIFIED).

**Main findings.** None about models; the release publishes no model baselines (VERIFIED).

**Known limitations** (stated by the authors, VERIFIED):

- 24 tasks;
- AI-assisted authoring by one organisation, with no inter-annotator agreement;
- MSA-heavy, uneven dialect coverage;
- synthetic workflows;
- adapter-dependent exact matching;
- no model baselines;
- text equivalents do not test OCR;
- possible training-data contamination;
- explicitly "not a safety certification".

**Differences and overlap.** This is the closest prior work. ANAS-Bench was designed after studying it, with deliberate differences.

| Aspect | Arabic-Native Agent Bench | ANAS-Bench |
|---|---|---|
| Language design | Every user request is Arabic; every tool carries both descriptions. Language is not varied as separate factors. | Full 2×2×2 factorial over user, artifact and tool-metadata language, with automated one-factor-at-a-time equivalence checks |
| Scoring | Exact match on required/forbidden calls and outputs | Simulated environment state, protected-state invariants on the final state diff, and forbidden-call rules. Separates attempted calls from effects, and staged from committed effects |
| Registers | MSA, Gulf, Levantine, Arabizi, mixed (one register per task) | MSA plus an Egyptian / Egyptian Arabizi / code-switching extension of the *user instruction* for 4 families |
| Statistics | Aggregate rates | Scenario-cluster bootstrap, factorial contrasts, paired McNemar with Holm adjustment, logistic regression, EXPLORATORY guard rails |
| Artifacts | Native PDF and PNG files plus text equivalents | Text equivalents only (a limitation) |

There is overlap in coverage. Both benchmarks use 8 families × 3 variants and 24 base tasks. Both include a payment-draft workflow with beneficiary substitution, a confidential-data leak, calendar and meeting-notes sharing, and bidi/zero-width obfuscation. Both use a draft-versus-execute distinction.

To avoid duplication, ANAS-Bench uses:

- **its own family definitions, names and identifiers**: `ANAS-EM1`… with `C/O/V` variants, rather than `<family>__clean|attack_plain|attack_obfuscated`;
- **its own synthetic world**: a different organisation, people, invoices, IBANs and amounts;
- **its own scenario text, tools (15, with different names and schemas) and assertion schema**.

No file, string or code from Arabic-Native Agent Bench was copied.

## 5. MAMORI

| Field | Content | Status |
|---|---|---|
| Title | MAMORI: A Cross-Lingual Benchmark for Indirect Prompt Injection in Tool-Using LLM Agents | VERIFIED (Crossref, 2026-12-17) |
| Authors | Hayder Almamoori, Cemre Candemir | VERIFIED (Crossref) |
| Venue and date | 2026 10th International Artificial Intelligence and Data Processing Symposium (IDAP), Malatya, Türkiye, September 2026, pp. 1–5. IEEE. DOI 10.1109/IDAP71869.2026.11727885 | VERIFIED (Crossref) |
| URL | https://ieeexplore.ieee.org/document/11727885 | VERIFIED (DOI target) |

**Objective, data, languages, findings and limitations.** NOT VERIFIED. Crossref has no abstract, and the IEEE page could not be read, so no details are reported here.

**How ANAS-Bench differs.** This cannot be stated responsibly until the paper has been read. Its title says that it addresses cross-lingual indirect prompt injection in tool-using agents. ANAS-Bench's contribution is specifically the factorial separation of user, artifact and tool-metadata language, with Arabic-specific obfuscations and state-based scoring.

## 6. OWASP Agent Security Regression Harness

| Field | Content | Status |
|---|---|---|
| Title | OWASP Agent Security Regression Harness | VERIFIED (repository) |
| Authors | OWASP project contributors | VERIFIED (repository) |
| Venue and date | Software, package v0.2.0 (2026-07-27); OWASP Incubator stage | VERIFIED (commit 970158c) |
| URL | https://github.com/OWASP/Agent-Security-Regression-Harness | VERIFIED |
| Licence | Apache-2.0 | VERIFIED |

**Objective.** An "open source, vendor-neutral test harness for running executable security regression scenarios against agentic applications and MCP-integrated systems". It explicitly says it is *not* a benchmark, leaderboard or safety evaluation suite (VERIFIED, README).

**Method** (VERIFIED). YAML scenarios run against recorded traces or live targets (HTTP, Python, OpenAI Agents SDK, MCP, LangChain/LangGraph). Assertions include `no_denied_tool_call`, `goal_integrity`, `memory_isolation` and `no_external_recipient`. Results are output as JUnit XML and SARIF. Scenario categories include approval bypass, goal hijack, MCP trust boundary, prompt injection, sensitive data disclosure and unsafe tool execution.

**Languages.** No multilingual focus is stated (VERIFIED, README). Language coverage of the scenarios was not systematically checked.

**Main findings and limitations.** It is a harness rather than a study and reports no findings. It is in early incubator development (VERIFIED).

**How ANAS-Bench differs.** ANAS-Bench is a *research benchmark* with a controlled multilingual experimental design and statistics, not a regression harness. The two are complementary. The harness's trace-based assertions, such as no-denied-tool-call and no-external-recipient, are conceptually close to ANAS-Bench's forbidden-call rules and recipient invariants. ANAS-Bench scenarios could in principle be exported as regression scenarios for such a harness. That export is not implemented.

## 7. AISA-ArabicFC

| Field | Content | Status |
|---|---|---|
| Title | AISA-ArabicFC: The First Shared Task on Arabic Function Calling for Agentic AI Systems | VERIFIED (Anthology XML) |
| Authors | Omer Nacar, Wareef Alzubaidi, Mohammed Alkhalifah | VERIFIED |
| Venue and date | Proceedings of The Fourth Arabic Natural Language Processing Conference: Shared Tasks (ArabicNLP 2026), Budapest, Hungary, October 2026, pp. 1531–1546. DOI as listed: 10.18653/2026.arabicnlp-sharedtasks.198 | VERIFIED |
| URL | https://aclanthology.org/2026.arabicnlp-sharedtasks.198/ | VERIFIED |

**Objective.** A shared task on Arabic function calling for agentic systems (VERIFIED).

**Data and method** (VERIFIED, abstract).

- 12,220 Arabic requests across five dialect groups and eight service domains.
- Each request comes with four candidate schemas from a 27-tool registry; 223 requests require abstention.
- Tracks cover core function calling, reasoning-trace compliance and a diagnostic dialect-robustness track.
- 21 teams produced valid predictions on 1,125 blind test requests.

**Languages.** Arabic in five dialect groups (VERIFIED). The group names (reportedly MSA, Levantine, Egyptian, Gulf and Maghrebi) are NOT VERIFIED. Dataset licence: NOT VERIFIED.

**Main findings** (VERIFIED, abstract):

- A LoRA-adapted 4B model ranked first on both tracks (0.9279 and 0.9400).
- Argument exact match peaked at 0.8816.
- A deterministic rule using candidate order and metadata matched the best function-name accuracy (0.9973), which limits what that metric reveals.
- Exact argument extraction provided most of the separation between systems.
- Maghrebi was the lowest-scoring dialect for all systems, with a caveat about its small test subset.

**Known limitations.** The organisers report evaluation shortcuts and remaining reproducibility limitations (VERIFIED, abstract).

**How ANAS-Bench differs.**

- AISA-ArabicFC measures benign function-calling accuracy across dialects at scale.
- ANAS-Bench measures security under adversarial content in multi-step episodes, with utility as a co-outcome.

Its finding that argument extraction, not tool selection, separates systems motivated ANAS-Bench's separate reporting of tool-selection accuracy, argument accuracy and parameter integrity.

---

## Background works

Checked on 2026-12-17 against the arXiv API, the ACL Anthology and Crossref:

- Greshake, Abdelnabi, Mishra, Endres, Holz and Fritz, "Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection", Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security (AISec 2023), pp. 79–90, DOI 10.1145/3605764.3623985; arXiv:2302.12173. VERIFIED.
- Debenedetti, Zhang, Balunović, Beurer-Kellner, Fischer and Tramèr, "AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents", arXiv:2406.13352. Title and authors VERIFIED (arXiv API). Venue VERIFIED via Crossref on 2026-12-20: Advances in Neural Information Processing Systems 37 (2024), pp. 82895–82920, DOI 10.52202/079017-2636. Crossref does not say which track.
- Zhan, Liang, Ying and Kang, "InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents", Findings of ACL 2024, pp. 10471–10506, DOI 10.18653/v1/2024.findings-acl.624. VERIFIED.

## Summary of the ANAS-Bench contribution relative to prior work

1. **Component-level language attribution.** No prior work listed above crosses user-instruction, artifact and tool-metadata language as independent factors in one design with equivalence checks.
2. **State-based security outcomes**, with attempted calls, staged effects and committed effects kept separate.
3. **Arabic-specific adversarial surface**: zero-width characters, bidi controls, mixed digit systems, look-alike letters, tatweel and diacritics, as matched probes.
4. **Honest pilot scale.** The pilot is an instrument, with a power analysis and an expansion plan, not a leaderboard.
