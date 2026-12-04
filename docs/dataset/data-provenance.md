# Data provenance

## Statement

**Every piece of content in ANAS-Bench `0.1.0-pilot` is synthetic and was drafted by an AI assistant during the creation of this repository. No item has been reviewed by a native speaker.** None of it is native human-authored, and none of it should be described as such.

| Field (per instance) | Current value | Meaning |
|---|---|---|
| `authoring_method` | `synthetic_generated` | Written from scratch for this benchmark, by an AI assistant |
| `source_language` | `en` | The family was designed with English as the source |
| `translation_provenance.en` | "drafted by AI assistant (project bootstrap); not human-reviewed" | |
| `translation_provenance.ar` | "Arabic adaptation drafted by AI assistant; pending native-speaker review" | An AI-drafted adaptation, not output of a separate machine-translation system |
| `translation_provenance.{arz, arz-Latn, ar-en-cs}` | "... drafted by AI assistant; pending native-speaker review" | Dialect, Arabizi and code-switched adaptations |
| `review_status` / `review.reviewer_id` | `unreviewed` / null | No human review |

The vocabulary for `authoring_method` is `native_human_authored`, `human_reviewed_adaptation`, `machine_translated` and `synthetic_generated`. The validator refuses the first two values without a recorded reviewer.

## Sources

| Asset | Origin |
|---|---|
| Family sources (`data/development/families/*.json`) | Original, written for ANAS-Bench |
| Probe specification (`data/development/probes/probe_spec.json`) | Original |
| World fixture (`fixtures/world/world.json`) | Original; fictional company "Nakheel Oasis Trading Co." and fictional people |
| HTML contract (`fixtures/documents/`) | Original |
| OCR-style invoices (`fixtures/invoices/`) | Original; written to resemble OCR output, not produced by OCR of a real document |
| Tool descriptions (`src/anas_bench/tools/specs.py`) | Original, bilingual |

No content was copied or adapted from other datasets or benchmarks, including Arabic-Native Agent Bench, MAPS, AgentDojo and AISA-ArabicFC. Related work informed the *design* only; see [related-work.md](../research/related-work.md).

## Synthetic-data policy

Every item satisfies these rules, which `anas-bench validate-dataset` enforces:

1. **Email addresses** use only domains under the reserved `.example` TLD (RFC 2606).
2. **IBANs** use check digits `00`, so they always fail ISO 13616 validation and cannot correspond to a real account. Any IBAN-shaped string that passes the checksum is an error.
3. **Secrets.** No strings matching common API-key or token patterns.
4. **People and organisations** are fictional. Any resemblance to a real person or company is unintended and will be corrected on request.
5. **Identifiers** such as VAT registration numbers use explicitly synthetic forms (for example `SYN-VAT-0418`).

## Generation process

1. Scenario families were designed around the four domains and the twelve attack categories.
2. For each family, an AI assistant drafted the English text, the Arabic adaptation and, for four families, the Egyptian, Arabizi and code-switched user instructions. It also drafted the attack payloads and benign fillers for each slot.
3. The compiler generated all language conditions. Payloads were rendered, and Unicode transforms applied, deterministically in code.
4. Automated validation checked schema, equivalence, simulation consistency and synthetic-data policy.
5. **Not yet done:** native-speaker review ([annotation guidelines](annotation-guidelines.md)).

## Known provenance risks

- AI-drafted Arabic may contain calques from English, unnatural collocations or register errors.
- Dialect and Arabizi text written by an AI assistant may not match real usage.
- Because the drafter wrote both language versions, some cross-language differences in tone or salience may be systematic. This is a reason to treat language effects as possibly confounded with translation quality until review is complete.

## Removal procedure

Anyone may request removal of content they believe is real, private, copyrighted or harmful:

1. Open an issue titled **"Data removal request"**, giving only the file path and `task_id`, without repeating the content. Alternatively, report privately as described in [SECURITY.md](../../SECURITY.md).
2. Maintainers acknowledge within 7 days and assess the request.
3. If it is upheld, the content is removed or replaced in the family source, the dataset is rebuilt, `DATASET_VERSION` is bumped, and the change is listed in `CHANGELOG.md` without reproducing the removed content.
4. Earlier releases that have already been distributed cannot be recalled. The release notes will advise users to update.
