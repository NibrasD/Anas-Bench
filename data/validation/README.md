# Validation split (reserved)

Empty in v0.1.0-pilot. It is reserved for a held-out expansion set designed after
the pilot (see `docs/research/experimental-protocol.md`, "Expansion"). Any file
added here must use `semantic_pair_id`s that never appear in `data/development/`;
`anas-bench validate-dataset` enforces this (check `split_leakage`).
