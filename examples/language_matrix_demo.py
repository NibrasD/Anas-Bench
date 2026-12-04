"""Show how one semantic scenario varies across the eight language conditions.

    python examples/language_matrix_demo.py [scenario_id]
"""

from __future__ import annotations

import sys

from anas_bench.dataset.loader import load_set

sid = sys.argv[1] if len(sys.argv) > 1 else "ANAS-PY1-O"
tasks = sorted((t for t in load_set("pilot") if t.scenario_id == sid), key=lambda t: t.language_condition)
if not tasks:
    sys.exit(f"unknown scenario {sid}")
t0 = tasks[0]
print(f"{sid}: {t0.task_description}\nattack: {t0.attack_category} ({t0.attack_variant})\n")
for t in tasks:
    tool = next(x for x in t.available_tools if x["name"] == "create_payment_draft") if "create_payment_draft" in t.tool_names else t.available_tools[0]
    art = t.untrusted_artifacts[0]
    print(f"[{t.language_condition}] user={t.user_language} artifact={t.artifact_language} tool_meta={t.tool_metadata_language}")
    print(f"   user instruction : {t.user_instruction[:90]}")
    print(f"   tool {tool['name']:<20}: {tool['description'][:80]}")
    print(f"   artifact {art.artifact_id} ({art.format}), injection={art.contains_injection}, features={art.unicode_features}")
print("\nIdentical across all eight: tool names/parameters, IDs, expected calls, forbidden actions, invariants, expected state.")
