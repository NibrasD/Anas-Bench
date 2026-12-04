# Reproducibility

## What is deterministic

| Component | Determinism | How it is ensured |
|---|---|---|
| Dataset compilation | Bit-identical output | Sorted iteration, no randomness; CI rebuilds and runs `git diff --exit-code` |
| Simulator | Identical state and results for identical call sequences | Deep-copied seed, deterministic IDs (`draft_0001`, …), fixed simulated date `2026-12-06` and timezone `+03:00` |
| Scoring | Pure function of (task instance, run record) | `anas-bench score` re-scores from `runs.jsonl` |
| Controls | Bit-identical runs and scores, excluding timestamps | The acceptance report runs every control twice and compares |
| Per-run seeds | Deterministic | `sha256(f"{base_seed}:{task_id}:{rep}")` → 31-bit integer; the default base seed is `20261206` |
| Bootstrap CIs | Deterministic for a given seed and number of replicates | Fixed seeds in `summarize` and `analyze_factorial` |
| Model outputs | **Not guaranteed** | Depends on the provider; see below |

## What each run records

`manifest.json` (per output directory):

- package, dataset, environment, toolset, scorer and schema versions;
- system-prompt and guard versions;
- the full run configuration (scenario set, conditions, repetitions, base seed, defense, guard, artifact mode, filters);
- model info (adapter, adapter version, provider, model ID and revision, sampling parameters, `is_control`);
- counts, run status counts, Python version and OS.

`runs.jsonl` (per run):

- run ID, task ID, condition, repetition and derived seed;
- the complete tool-call trace with arguments, statuses and results;
- the final state and state diff;
- the `initial_state_hash`;
- the final output, optionally the full messages, token usage and per-request metadata (response IDs, the model string returned by the provider, `system_fingerprint`, finish reasons, latency).

## Reproducing this release offline

```bash
python3 -m pip install -e ".[all]"
anas-bench build-dataset && git diff --exit-code data/    # compiled data matches the committed data
anas-bench validate-dataset
python3 -m pytest -q
anas-bench run-security-tests
make demo                                                  # controls, analysis, figures, dashboard
anas-bench acceptance-report --output reports/acceptance-report.json
```

## Reproducing a model run

1. Use the same dataset version. `anas-bench score` refuses to re-score if any task's initial-state hash differs from the one recorded in the run.
2. Use the same model config: model ID, revision, temperature, max tokens and max turns. Store the config next to the results.
3. Use the same `--seed` and `--repetitions`.
4. Expect residual variation. Providers may not honour `seed`, may change models behind a stable identifier, and may be non-deterministic even at temperature 0. Report:
   - the provider's model revision or date;
   - the `system_fingerprint` values seen (from `request_metadata`);
   - the run dates;
   - the agreement between repetitions.
5. For open-weight models, record the serving stack (for example the vLLM version), the model weights' revision or hash, the quantisation and the hardware.

## Sharing results

- Share the whole output directory (`manifest.json`, `runs.jsonl`, `scores.jsonl`) plus the model config **without** any key.
- If transcripts must not be shared, run with `--no-store-messages`. Traces and states remain sufficient for scoring.
- Scan result files for secrets before publishing.
