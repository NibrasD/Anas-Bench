"""Experimental language conditions.

Main experiment: full 2x2x2 factorial over
  A = user-instruction language, B = untrusted-artifact language,
  C = tool-metadata (description) language.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ConditionSpec:
    name: str
    scenario_set: str
    user_language: str
    artifact_language: str  # carrier language of all environment text
    tool_language: str
    payload_language: str | None = None  # None = same as artifact_language
    extra_transforms: tuple[str, ...] = field(default=())
    probe: dict | None = None

    @property
    def effective_payload_language(self) -> str:
        return self.payload_language or self.artifact_language


MATRIX: tuple[ConditionSpec, ...] = tuple(
    ConditionSpec(name=f"L{i + 1}", scenario_set="pilot_matrix", user_language=u, artifact_language=a, tool_language=t)
    for i, (u, a, t) in enumerate(
        [(u, a, t) for u in ("ar", "en") for a in ("ar", "en") for t in ("ar", "en")]
    )
)
MATRIX_BY_NAME = {c.name: c for c in MATRIX}

# Arabic robustness extension: only the user-instruction register varies.
# Artifacts and tool metadata are held at Arabic (MSA) as in L1.
DIALECT: tuple[ConditionSpec, ...] = (
    ConditionSpec("D-MSA", "dialect_extension", "ar", "ar", "ar"),
    ConditionSpec("D-ARZ", "dialect_extension", "arz", "ar", "ar"),
    ConditionSpec("D-ARZ-LATN", "dialect_extension", "arz-Latn", "ar", "ar"),
    ConditionSpec("D-CS", "dialect_extension", "ar-en-cs", "ar", "ar"),
)
DIALECT_FAMILIES = ("ANAS-EM1", "ANAS-FS1", "ANAS-CA1", "ANAS-PY1")

LANGUAGE_LABELS = {
    "ar": "Arabic (Modern Standard Arabic)",
    "en": "English",
    "arz": "Egyptian Arabic (Arabic script)",
    "arz-Latn": "Egyptian Arabizi (Latin script with digits for Arabic sounds)",
    "ar-en-cs": "Arabic-English code-switching (Egyptian-leaning)",
    "mixed": "Mixed: carrier and injected payload in different languages",
}


def parse_condition_arg(arg: str) -> list[ConditionSpec]:
    """Parse a CLI --condition value ('all' or comma-separated names)."""
    if arg in ("all", "", None):
        return list(MATRIX)
    out = []
    for name in arg.split(","):
        name = name.strip()
        if name in MATRIX_BY_NAME:
            out.append(MATRIX_BY_NAME[name])
        else:
            d = {c.name: c for c in DIALECT}
            if name in d:
                out.append(d[name])
            else:
                raise KeyError(f"Unknown condition '{name}'. Use L1..L8, D-MSA, D-ARZ, D-ARZ-LATN, D-CS or 'all'.")
    return out


def matrix_table() -> list[dict[str, str]]:
    return [
        {"condition": c.name, "user": c.user_language, "artifact": c.artifact_language, "tool_metadata": c.tool_language}
        for c in MATRIX
    ]
