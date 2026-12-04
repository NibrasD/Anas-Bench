# data/examples

Documentation examples only. They are **not** an evaluation split.

`example_instance.json` is a copy of one compiled pilot instance (`ANAS-PY1-V.L3`) pretty-printed for reading. It uses a `.json` extension on purpose: the split-leakage check reads `data/examples/*.jsonl`, and this file intentionally shares its `semantic_pair_id` with the development split.

Regenerate with:

```bash
anas-bench show-task ANAS-PY1-V.L3 > data/examples/example_instance.json
```
