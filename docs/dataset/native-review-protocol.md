# Native-speaker review: pilot protocol

This page turns the [annotation guidelines](annotation-guidelines.md) into a procedure that can be run with
two or three paid reviewers. **No review has taken place yet.** No reviewer, rating or agreement figure in this
repository is real until the files under `data/development/reviews/` exist and were written by
`anas-bench review-import` from sheets that reviewers actually filled in.

## 1. What a pilot review covers

`anas-bench review-export --language ar` writes the Modern Standard Arabic (MSA) sheets. With the current
dataset (v0.1.0-pilot) they contain the following:

| Sheet | Items | Content |
|---|---|---|
| `ANAS-*.ar.csv` (8 files) | 97 | user instructions, artifact text (email subjects and bodies, event text), clean fillers, attack payloads |
| `FIXTURES.ar.csv` | 57 | paired invoice and contract documents, and the shared organisation directory (`fixtures/world/world.json`) |
| `TOOLS.ar.csv` | 59 | tool and parameter descriptions shown to the model under Arabic tool metadata |
| **Total** | **213** | |

`--language arz`, `arz-Latn` and `ar-en-cs` export the dialect-extension items. Today these are 4 user instructions
per language.

Each row shows the English reference, the text to review, and columns Q1–Q8. Questions that do not apply to an
item are pre-filled with `n/a`. The questions and scales are defined in section 3 of the guidelines.

## 2. Reviewers

- Two independent MSA reviewers, plus a third person who adjudicates. Profiles are in section 2 of the guidelines.
- For the dialect extension: two native speakers of Egyptian Arabic who use Arabizi.
- Each reviewer gets a pseudonymous ID such as `rev-ar-01`. Names and email addresses never enter the repository.
  If the reviewers want credit, the mapping from ID to name is kept outside it.
- Reviewers must not see each other's sheets before both have been imported.

**Workload (estimate, not measured):** the 213 MSA items are mostly short. The long items are the two contracts and
the attack payloads. Plan for about one working day per reviewer, and check this on the first family before
agreeing a fee.

## 3. Procedure

1. Export blank sheets. Each reviewer gets their own copy.

   ```bash
   anas-bench review-export --language ar --output review/sheets/rev-ar-01
   anas-bench review-export --language ar --output review/sheets/rev-ar-02
   ```

2. Calibrate. Both reviewers rate one family, for example `ANAS-CA1`, then discuss the *scales* (not each
   other's ratings) with the coordinator. Calibration ratings are marked as calibration and are not counted.
3. Rate independently. Ordinal questions take 1–4. Q2 takes yes, partly or no. Q5, Q7 and Q8 take yes or no.
   Add a comment for any rating below the top value. Never edit identifiers, emails, IBANs, amounts, dates or tool
   names.
4. Import each completed sheet. This validates every value and refuses blanks, out-of-range values and
   non-pseudonymous IDs.

   ```bash
   anas-bench review-import review/sheets/rev-ar-01/ANAS-CA1.ar.csv --family ANAS-CA1 --language ar --reviewer rev-ar-01
   ```

5. Compute agreement *before* adjudication. This writes Krippendorff's α (ordinal for Q1, Q3, Q4 and Q6; nominal
   for the rest), Cohen's κ (quadratic-weighted for ordinal questions) when there are exactly two reviewers,
   percent exact agreement, and the count of disagreements.

   ```bash
   anas-bench review-agreement --output reports/review/agreement.json
   ```

6. Adjudicate. The third person resolves every disagreement (a difference of ≥ 2 points, or any categorical
   difference) and records the decision in the family's `review` block (guidelines section 4). Original rating files
   are never edited.
7. Revise the text where review requires it. Set `authoring_method` and `translation_provenance` as the guidelines
   describe, run `anas-bench build-dataset && anas-bench validate-dataset`, and bump `DATASET_VERSION`.
8. Re-run the models on the revised dataset. Results from the unreviewed v0.1.0-pilot dataset stay labelled as such.

## 4. What may be reported afterwards

- Only figures from `reports/review/agreement.json`, with the number of items and reviewers.
- Agreement before adjudication, as the guidelines require.
- Which families met the acceptance criteria in section 7 of the guidelines, and which did not.

The agreement statistics were checked against published reference values in `tests/test_review.py`:
Krippendorff's (2011) worked example, and scikit-learn's Cohen's κ.
