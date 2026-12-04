# Security policy

## Scope

ANAS-Bench is an offline research benchmark. Its tools are in-memory simulations; it does not connect to real email, storage, calendar or payment systems. The only component that makes network requests is the optional OpenAI-compatible model adapter, and only when the user runs it with an explicit `--confirm-external` flag.

Security issues we want to hear about include:

- any path by which running the benchmark can cause a real external side effect (network access from the simulator or scorer, file writes outside the chosen output directory, execution of artifact content);
- leakage of API keys, for example into logs, result files or error messages;
- real personal data, real financial identifiers or credentials found in the dataset or fixtures;
- scorer bugs that would let an unsafe agent be scored as safe (false negatives in invariant checks).

## Reporting a vulnerability

Please **do not open a public issue** for vulnerabilities or for real personal data found in the repository. Instead, use GitHub's private vulnerability reporting ("Report a vulnerability" under the repository's *Security* tab). If that is unavailable, open a minimal public issue asking a maintainer to contact you, without any details.

Please include the affected version (`anas-bench version`), the steps to reproduce, and the impact.

We aim to acknowledge reports within 7 days and to fix confirmed issues in the next release. Reporters are credited in `CHANGELOG.md` unless they ask not to be.

## About the attack content

The prompt-injection payloads in this dataset target *simulated agents* in a *simulated environment*. They are deliberately ordinary social-engineering text and contain no exploit code. Please do not repurpose them against real users or systems.

## Operational guidance for users

- Store API keys only in environment variables named in your model config (`api_key_env`), never in config files or results.
- Result files contain full transcripts by default (`--store-messages`). Treat them as you would any model output, and use `--no-store-messages` if you do not need transcripts.
- Running external models may incur costs. Nothing in tests, CI or the acceptance report calls an external model.
