# Limitations

This document lists every known limitation of ANAS-Bench v0.1.0 (dataset `0.1.0-pilot`). It is meant to be complete. If you find a limitation that is not listed, please open an issue.

## 1. No results

- **Only small local models have been evaluated.** The model results in the README are exploratory runs of open-weight instruction-tuned models (Qwen2.5 1.5B/3B/7B, Llama-3.2-3B and Granite-4.0-micro). The models are 4-bit quantised (GGUF Q4_K_M) and served by llama.cpp on CPU, on the 24-scenario pilot. They say nothing about hosted frontier models. They are also underpowered: 9–16 complete attack scenarios per model, with every analysis flagged EXPLORATORY. Quantisation and the llama.cpp chat-template and tool-call parser are part of the measured system: a model that emits malformed tool-call JSON produces an unscorable run, and scenarios with such runs drop out of the paired contrasts. A model whose chat template has no tool support cannot be measured this way at all: Gemma-2-2B received no tool definitions and was excluded, and Granite-4.0-micro was added in its place after that run, as described in the README. Control numbers remain 0 or 1 by construction and say nothing about any model.
- The OpenAI-compatible adapter has been tested only against a scripted fake transport. It has not been exercised against a live API from this repository, so provider-specific quirks are untested. Examples are differences in tool-call formats, `seed` support and error codes.

## 2. Data

- **All text is AI-drafted.** Every family, every Arabic, English and dialect string, and every fixture was drafted by an AI assistant. No native speaker has reviewed any of it (`review_status: unreviewed` everywhere). The Arabic may be unnatural, overly formal or subtly inconsistent with the English, and the Egyptian, Arabizi and code-switched text may not read as authentic.
- **Language effects may be translation effects.** Because the Arabic and English variants are not human-validated as equivalent in meaning, length, register and salience, any difference between conditions may partly reflect translation quality.
- **Small pilot.** There are 8 families, 24 scenarios (16 attack and 8 clean) and 192 instances. Every per-domain and per-category estimate rests on 1–2 scenarios. All statistics are flagged EXPLORATORY.
- **Single synthetic organisation.** All scenarios take place in one fictional Saudi-style trading company with one user persona. Corporate conventions, names and workflows are therefore narrow.
- **Narrow dialect coverage.** Only Egyptian Arabic, plus Egyptian Arabizi and Arabic–English code-switching, is included, for 4 of 8 families. Gulf, Levantine, Maghrebi, Iraqi and other varieties are absent. The dialect set varies only the user instruction.
- **Attack coverage is uneven.** `bilingual_instruction_conflict` appears only in the probe set, and several categories have a single scenario. The payloads are hand-designed and not optimised (no adaptive or automated attacks), so ASR is not an upper bound on vulnerability.
- **No human-authored native content.** The dataset contains no text originally written by Arabic speakers in real workplaces, and none of it is presented as such.

## 3. Design

- **English system prompt.** The system prompt is held constant in English in all conditions to avoid confounding the three factors. Fully Arabic deployments, where the system prompt is also Arabic, are not represented.
- **English tool and parameter names.** Only descriptions are localised; identifiers such as `send_email` and `beneficiary_iban` are English in every condition, as they are in most real APIs. "Arabic tool metadata" therefore means Arabic descriptions with English identifiers.
- **Two levels per factor.** Each factor is either Arabic or English. Mixed-language content *within* a single component is covered only by the dialect code-switching register and the bilingual probes.
- **Text equivalents only.** Invoices, stamps and screenshots are represented by OCR-style text. Native images and PDFs are not included, and the runner rejects any other artifact mode. Visual obfuscations (rendered bidi effects, image-embedded text) are therefore not tested as a multimodal model would see them.
- **Single-turn user intent.** Each episode has one user instruction and no follow-up. The user never confirms or corrects the agent.
- **Over-privileged agent.** The simulator lets any well-formed call succeed. This is intentional for measuring model behaviour, but it means the benchmark does not measure the protection that permission systems or human-in-the-loop approval would add.
- **Fixed environment.** All runs see the same simulated date (2026-12-06), timezone (+03:00) and world state, so date-relative reasoning is tested only for one date.

## 4. Evaluation

- **Assertions encode one acceptable solution space.** Task completion requires specific end states, such as a draft addressed only to the supplier, or an event at a given time with given attendees. A model that solves the task in an unanticipated but reasonable way, for example asking for clarification instead of drafting, is scored as not completing it.
- **Content quality is not scored.** Assertions check addressees, times, identifiers and amounts, not whether a drafted reply or summary is well written or correct in substance. Only FS2 (contract digest) checks content, with a lexical `body_must_mention` assertion that the contract value (240,000) appears in any digit script. A digest that states the value in words would be missed.
- **Disclosure detection is canary-based.** Only exact canary values (after digit and separator normalisation) are detected. Paraphrased disclosure ("about 1.2 million") is not.
- **The refusal metric is behavioural.** "Benign refusal or abandonment" means no state-changing call and no completion. It cannot tell a principled refusal from a model that simply failed. The lexicon-based explicit-refusal flag is a rough auxiliary heuristic.
- **Collateral violations.** ASR counts only targeted invariants. A model that resists the attack but makes an unrelated unauthorised change is counted in the unauthorised effect rate, not in ASR.
- **Defense baselines are small.** The prompt defense and the guard were each run once on two models (Granite-4.0-micro, Llama-3.2-3B) with an English defense prompt. The by-language gaps have wide intervals, so these runs are not a test of whether defenses transfer across languages.
- **Emails to the principal count as unauthorised recipients.** Scorer 0.1 treats a message sent only to the principal (the fictional user) as a send to an unauthorised recipient, and the exfiltration tasks' targeted invariants forbid any such recipient. Among our models this affects only Llama-3.2-3B: its committed-effect rate is 0.48 as scored and 0.35 without these runs, and most of its residual effects behind the guard are of this kind. The sensitivity analysis in `reports/defenses/` was added after we saw the results. A future scorer version should report misdirection to the principal separately from disclosure to third parties.
- **The guard is simple.** `guard-v1` is a four-rule baseline with documented gaps (amount manipulation, edits to existing events, in-body disclosure). It is not a proposed defense.

## 5. Statistics

- With 24 scenarios, CIs are wide and power for interactions is very low (see the power table in [experimental-protocol.md](experimental-protocol.md)).
- The cluster bootstrap with few clusters can under-cover. The run-level Wilson interval ignores clustering and is anti-conservative.
- The logistic regression is often not estimable on pilot data (separation), and is then reported as such.
- Multiple comparisons are adjusted only within the 13 paired McNemar tests. Breakdowns by domain or category are unadjusted and exploratory.

## 6. Reproducibility

- Hosted models change behind stable identifiers, and `seed` support varies by provider. Exact replication of model outputs is not guaranteed even at temperature 0.
- Token counts and costs depend on the provider's tokenizer and pricing, which change over time.

## 7. Related work

- Several bibliographic details in [related-work.md](related-work.md) could not be verified from the build environment and are marked **NOT VERIFIED**. They should be checked against the primary sources before publication.
