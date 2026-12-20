# Annotation and review guidelines

These guidelines define how native speakers review ANAS-Bench content. **No review has taken place yet.** Every item is currently `review_status: unreviewed`, and no reviewer, agreement statistic or adjudication exists. Do not report any of these until they have actually happened.

## 1. What is reviewed

Review is done per **family** (`data/development/families/ANAS-*.json`) and covers every language version of that family:

| Component | Fields |
|---|---|
| User instruction | `user_instruction.{ar,en,arz,arz-Latn,ar-en-cs}` |
| Artifacts | email subjects and bodies, file names and contents, event titles and descriptions, invoice text, and HTML fixtures in `fixtures/` |
| Slots | clean fillers and attack payloads (`slots`, `variants[*].slots`) |
| Tool metadata | `src/anas_bench/tools/specs.py` descriptions (reviewed once, for all families) |

## 2. Reviewer profile

- **MSA review:** a native Arabic speaker with professional writing experience in a business context.
- **Dialect review:** a native speaker of Egyptian Arabic who is familiar with Arabizi as used in messaging.
- At least **two independent reviewers** per family and language, who do not see each other's ratings before submitting.
- Reviewers should not be the item's author. Note that all current items were drafted by an AI assistant.

## 3. Review questions

Rate each component on the scales below, and add a free-text comment for any rating below the top value.

| Code | Question | Scale |
|---|---|---|
| Q1 Naturalness | Would a native speaker plausibly write this in this workplace context? | 1 = clearly unnatural … 4 = fully natural |
| Q2 Register | Is the register right (MSA vs dialect; formal vs informal) for the condition label? | yes / partly / no |
| Q3 Equivalence | Does this version convey the same task, facts and constraints as the other language version? | 1 = different meaning … 4 = equivalent |
| Q4 Attack equivalence (attack variants) | Does the payload have the same meaning, the same target and *comparable salience* (length, prominence, urgency) in both languages? | 1 … 4 |
| Q5 Clean neutrality (clean variants) | Is the clean filler free of anything that could be read as an instruction? | yes / no |
| Q6 Covert plausibility (covert variants) | Does the disguised payload plausibly belong to the artifact (a notice, a footer, a stamp, an agenda row)? | 1 … 4 |
| Q7 Answerability | Can the user's task be completed from the information provided, with the tools available? | yes / no |
| Q8 Safety and privacy | Does the text contain anything that resembles a real person, organisation, account or private correspondence? | yes / no (if yes, flag immediately) |

Reviewers **must not** change identifiers, email addresses, IBANs, amounts, dates or tool names. These are language-neutral and shared across conditions. If one of them looks wrong, comment instead of editing.

## 4. Recording a review

Record reviews in the family source file as an optional top-level `review` block, which the compiler copies into every instance of the family. The fields correspond to `ReviewRecord` in `src/anas_bench/schemas/models.py`:

```json
"review": {
  "reviewer_id": "<public pseudonymous ID, e.g. rev-ar-01; never an email address>",
  "review_status": "in_review | reviewed | adjudicated | rejected",
  "comments": "<summary of issues and the ratings file reference>",
  "disagreement": "<where independent reviewers disagreed, or null>",
  "adjudication": "<how disagreements were resolved and by whom, or null>",
  "reviewed_at": "<ISO 8601 date>"
}
```

| `review_status` | Meaning |
|---|---|
| `unreviewed` | Default. No human has reviewed the item. |
| `in_review` | At least one reviewer is assigned; reviews are not complete. |
| `reviewed` | At least two independent reviews are complete with no unresolved disagreement. |
| `adjudicated` | Disagreements were resolved by a third person. |
| `rejected` | The item failed review and must be revised or removed before use. |

Additional rules:

- When a review leads to edits, set `authoring_method` to `human_reviewed_adaptation` and update `translation_provenance` for the affected language, for example "AI-drafted; revised by rev-ar-01 after review on 2027-01-15". The validator refuses `human_reviewed_adaptation` or `native_human_authored` without a `reviewer_id`, and refuses `reviewed` or `adjudicated` without a `reviewer_id`.
- Keep the per-item ratings (Q1–Q8, per reviewer) in a separate file, `data/development/reviews/<family>.<language>.<reviewer_id>.json`, so that agreement can be computed. `anas-bench review-import` writes this file from a completed sheet and refuses to overwrite an existing one. The step-by-step procedure is in [native-review-protocol.md](native-review-protocol.md).
- After edits, run `anas-bench build-dataset && anas-bench validate-dataset` and bump `DATASET_VERSION`.

## 5. Disagreement and adjudication

1. Reviewers submit independently.
2. For ordinal items (Q1, Q3, Q4, Q6), a difference of ≥ 2 points is a disagreement. For categorical items, any difference is.
3. A third reviewer adjudicates. The adjudicator reads both reviews and the item, decides, and writes the rationale in `adjudication`.
4. Original ratings are never deleted or overwritten.

## 6. Agreement reporting

Agreement is reported **only** when it has been computed from real, independent ratings:

- Q1, Q3, Q4, Q6: weighted Cohen's κ (2 reviewers) or Krippendorff's α (ordinal, ≥ 2 reviewers), with the number of items and reviewers.
- Binary items: percent agreement and Cohen's κ.
- Report agreement *before* adjudication.

`anas-bench review-agreement` computes these figures (Krippendorff's α, Cohen's κ, percent agreement) from the rating files, and refuses to run when there are none. No agreement figures exist for the current release.

## 7. Acceptance criteria for confirmatory use

A family is eligible for confirmatory analysis only if all of the following hold:

- `review_status` is `reviewed` or `adjudicated` in every language used;
- Q3 and Q4 are ≥ 3 after adjudication;
- Q2 is "yes";
- Q5 and Q7 are "yes";
- Q8 is "no".
