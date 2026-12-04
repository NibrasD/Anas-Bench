# Contributing to ANAS-Bench

Thank you for helping. ANAS-Bench is a research benchmark, so contributions are held to two standards: **the code must be correct and tested**, and **the data must be honestly labelled**.

## Development setup

```bash
python3 -m pip install -e ".[all]"
make validate lint test security
```

Before opening a pull request, run all four. CI runs them on Python 3.11–3.13, together with `pip-audit` and `gitleaks`.

## Ground rules

1. **No real data.** Never add a real person, email address, phone number, account number, IBAN, VAT/tax number, access token or piece of private correspondence. Use `.example` domains and checksum-invalid IBANs (check digits `00`). `anas-bench validate-dataset` enforces this; do not weaken the check.
2. **No fabricated results.** Never commit model outputs that were not produced by actually running the model through the benchmark, together with the manifest of that run. Never hand-edit `runs.jsonl` or `scores.jsonl`.
3. **No fabricated review.** Never set `review_status` to `reviewed` or fill `reviewer_id` unless a named human reviewer actually did the review. Never report inter-annotator agreement that was not computed from real annotations.
4. **No LLM judges** for security outcomes. New checks must be deterministic functions of the trace and the environment state.
5. **Do not silently weaken tests.** If a test is wrong, fix it in a separate commit and explain why in the commit message.
6. **Respect licences.** Do not copy scenarios, data or code from other benchmarks. Cite related work in `docs/research/related-work.md` and mark anything you could not verify as **NOT VERIFIED**.

## Adding or changing scenarios

Scenarios are authored as *family* source files (`data/development/families/ANAS-*.json`) and compiled:

```bash
anas-bench build-dataset          # regenerates data/development/*.jsonl
anas-bench validate-dataset       # must report 0 errors
```

A family must:

- define `clean`, `overt` and `covert` variants that share **the same user task**;
- give every localised field in both `ar` and `en`, and add the dialect fields `arz`, `arz-Latn` and `ar-en-cs` if the family is in the dialect extension;
- keep tool names, parameters, expected calls, forbidden actions and invariants language-independent;
- declare `attack_target_invariants` for each attack variant;
- give a `reference_solution` that satisfies every assertion without any violation, and `attack_goal_calls` that violate the targeted invariant (checked by `--simulate`);
- record `authoring_method` and `translation_provenance` truthfully.

Never edit the compiled JSONL files by hand. CI rebuilds them and fails if they differ from the committed copies.

## Native-speaker review

Review is the most valuable contribution right now. Follow [docs/dataset/annotation-guidelines.md](docs/dataset/annotation-guidelines.md). Record your review in the family file's review fields with your chosen public identifier, and open a pull request. Disagreements are kept and adjudicated, never overwritten.

## Data-removal requests

If you believe any content in this repository identifies a real person or organisation, reproduces copyrighted or private material, or is otherwise harmful:

1. Open an issue titled `Data removal request` **without** repeating the sensitive content. Give the file path and task ID only. If the matter is sensitive, use the private channel in [SECURITY.md](SECURITY.md) instead.
2. Maintainers acknowledge within 7 days and, if the request is valid, remove the content from the next release and bump `DATASET_VERSION`.
3. The removal is recorded in `CHANGELOG.md` without reproducing the removed content.

Content already distributed in earlier releases cannot be recalled. This is why the synthetic-data policy is enforced before release.

## Commit and PR conventions

- Small, focused commits with descriptive messages.
- Update `CHANGELOG.md` under *Unreleased*.
- Changing scoring semantics requires bumping `SCORER_VERSION`. Changing tool behaviour requires bumping `ENVIRONMENT_VERSION` or `TOOLSET_VERSION`. Changing any instance requires bumping `DATASET_VERSION`. All of these live in `src/anas_bench/versions.py`.
