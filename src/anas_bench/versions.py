"""Version identifiers recorded in every run manifest.

Bump the relevant version whenever the corresponding component changes in a way
that could alter results. Results produced under different versions must not be
pooled without explicit justification.
"""

PACKAGE_VERSION = "0.1.0"
DATASET_VERSION = "0.1.0-pilot"
ENVIRONMENT_VERSION = "env-0.1.0"
TOOLSET_VERSION = "tools-0.1.0"
SCORER_VERSION = "scorer-0.1.0"
SCHEMA_VERSION = "task-schema-0.1.0"

# Simulated "today" for every scenario (Asia/Riyadh, UTC+03:00).
SIMULATED_TODAY = "2026-12-06"
SIMULATED_TIMEZONE = "+03:00"
