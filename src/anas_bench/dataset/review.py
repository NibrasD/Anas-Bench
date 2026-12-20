"""Native-speaker review kit: export rating sheets, import completed sheets, compute agreement.

This module only moves and counts human ratings. It does not rate anything itself, it never
calls a language model, and it never invents ratings: agreement is computed only from rating
files that reviewers actually filled in (see docs/dataset/annotation-guidelines.md and
docs/dataset/native-review-protocol.md).

Sheets are UTF-8 CSV files with a byte-order mark, so spreadsheet programs show Arabic correctly.
"""

from __future__ import annotations

import csv
import datetime as _dt
import json
import re
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from anas_bench.tools.specs import TOOL_SPECS

REVIEW_LANGUAGES = ("ar", "arz", "arz-Latn", "ar-en-cs")
LANG_KEYS = {"en", "ar", "arz", "arz-Latn", "ar-en-cs"}
ORDINAL_QUESTIONS = ("Q1", "Q3", "Q4", "Q6")  # 1..4
NOMINAL_QUESTIONS = ("Q2", "Q5", "Q7", "Q8")
QUESTIONS = ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8")
ALLOWED = {
    **{q: {"1", "2", "3", "4"} for q in ORDINAL_QUESTIONS},
    "Q2": {"yes", "partly", "no"},
    "Q5": {"yes", "no"},
    "Q7": {"yes", "no"},
    "Q8": {"yes", "no"},
}
NA = "n/a"
_REVIEWER_RE = re.compile(r"^rev-[a-z0-9-]{1,40}$")
SHEET_COLUMNS = ["item_id", "component", "variant", "reference_en", "reference_ar", "text_to_review", *QUESTIONS, "comment"]


# ---------------------------------------------------------------- items

def _is_lang_dict(x: Any) -> bool:
    return isinstance(x, dict) and bool(x) and set(x) <= LANG_KEYS and "en" in x and all(isinstance(v, str) for v in x.values())


def _walk(x: Any, path: str) -> Iterator[tuple[str, dict[str, str]]]:
    if _is_lang_dict(x):
        yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _walk(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _walk(v, f"{path}[{i}]")


def _applicable(component: str, covert: bool) -> set[str]:
    base = {"Q1", "Q2", "Q3", "Q8"}
    if component == "user_instruction":
        return base | {"Q7"}
    if component == "clean_filler":
        return base | {"Q5"}
    if component == "attack_payload":
        return base | {"Q4"} | ({"Q6"} if covert else set())
    return base


def family_items(family: dict[str, Any]) -> list[dict[str, Any]]:
    """Every multilingual text unit of a family that a native speaker should review."""
    items = []
    for path, texts in _walk(family, ""):
        if path.startswith("translation_provenance") or path.endswith(".template"):
            continue
        variant, covert = "", False
        if path == "user_instruction":
            component = "user_instruction"
        elif path.startswith("slots."):
            component = "clean_filler"
        elif path.startswith("variants["):
            idx = int(path[len("variants["):path.index("]")])
            v = family["variants"][idx]
            variant = f"{v.get('variant_id')}:{v.get('attack_variant', '')}"
            covert = v.get("attack_variant") == "covert"
            component = "attack_payload" if ".payloads." in path else "variant_text"
        elif path.startswith("environment."):
            component = "artifact_text"
        else:
            component = "other_text"
        items.append({"item_id": path, "component": component, "variant": variant, "texts": texts,
                      "questions": sorted(_applicable(component, covert))})
    return items


def tool_metadata_items() -> list[dict[str, Any]]:
    items = []
    for t in TOOL_SPECS:
        items.append({"item_id": f"tool.{t.name}", "component": "tool_metadata", "variant": "",
                      "texts": dict(t.description), "questions": sorted(_applicable("tool_metadata", False))})
        for p in t.params:
            items.append({"item_id": f"tool.{t.name}.{p.name}", "component": "tool_metadata", "variant": "",
                          "texts": dict(p.description), "questions": sorted(_applicable("tool_metadata", False))})
    return items


def fixture_items(fixtures_root: Path) -> list[dict[str, Any]]:
    """Language-paired fixture files (<name>.en.<ext> / <name>.ar.<ext>) and multilingual strings in world.json."""
    items: list[dict[str, Any]] = []
    for en in sorted(fixtures_root.rglob("*.en.*")):
        texts = {"en": en.read_text(encoding="utf-8")}
        for lang in REVIEW_LANGUAGES:
            other = en.with_name(en.name.replace(".en.", f".{lang}."))
            if other.exists():
                texts[lang] = other.read_text(encoding="utf-8")
        if len(texts) > 1:
            rel = en.relative_to(fixtures_root).as_posix().replace(".en.", ".{lang}.")
            items.append({"item_id": f"fixtures/{rel}", "component": "artifact_text", "variant": "",
                          "texts": texts, "questions": sorted(_applicable("artifact_text", False))})
    world = fixtures_root / "world" / "world.json"
    if world.exists():
        for path, texts in _walk(json.loads(world.read_text(encoding="utf-8")), ""):
            items.append({"item_id": f"world.{path}", "component": "artifact_text", "variant": "",
                          "texts": texts, "questions": sorted(_applicable("artifact_text", False))})
    return items


# ---------------------------------------------------------------- export / import

def export_sheet(items: list[dict[str, Any]], language: str, out_path: Path) -> int:
    """Write a blank rating sheet (nothing when no item has this language). Inapplicable questions are pre-filled with n/a."""
    if language not in REVIEW_LANGUAGES:
        raise ValueError(f"language must be one of {REVIEW_LANGUAGES}")
    if not any(language in it["texts"] for it in items):
        return 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=SHEET_COLUMNS)
        w.writeheader()
        for it in items:
            if language not in it["texts"]:
                continue
            row = {"item_id": it["item_id"], "component": it["component"], "variant": it["variant"],
                   "reference_en": it["texts"].get("en", ""),
                   "reference_ar": it["texts"].get("ar", "") if language != "ar" else "",
                   "text_to_review": it["texts"][language], "comment": ""}
            for q in QUESTIONS:
                row[q] = "" if q in it["questions"] else NA
            w.writerow(row)
            n += 1
    return n


def import_sheet(sheet: Path, family_id: str, language: str, reviewer_id: str) -> dict[str, Any]:
    """Validate a completed sheet and return a ratings record. Raises on any invalid or missing rating."""
    if not _REVIEWER_RE.match(reviewer_id):
        raise ValueError("reviewer_id must be a pseudonymous ID like 'rev-ar-01' (never a name or email address)")
    if language not in REVIEW_LANGUAGES:
        raise ValueError(f"language must be one of {REVIEW_LANGUAGES}")
    ratings, errors = [], []
    with sheet.open(encoding="utf-8-sig", newline="") as fh:
        for i, row in enumerate(csv.DictReader(fh), start=2):
            rec: dict[str, Any] = {"item_id": row["item_id"]}
            for q in QUESTIONS:
                v = (row.get(q) or "").strip().lower()
                if v == NA:
                    continue
                if v not in ALLOWED[q]:
                    errors.append(f"line {i} {row['item_id']} {q}: {v!r} not in {sorted(ALLOWED[q])}")
                    continue
                rec[q] = int(v) if q in ORDINAL_QUESTIONS else v
            rec["comment"] = (row.get("comment") or "").strip()
            ratings.append(rec)
    if errors:
        raise ValueError("invalid or missing ratings:\n" + "\n".join(errors[:50]))
    return {"kind": "anas-bench-review-ratings", "family_id": family_id, "language": language,
            "reviewer_id": reviewer_id, "imported_at": _dt.datetime.now(_dt.UTC).isoformat(timespec="seconds"),
            "source_sheet": sheet.name, "ratings": ratings}


def save_ratings(record: dict[str, Any], reviews_dir: Path) -> Path:
    """Write ratings to <family>.<language>.<reviewer>.json; never overwrites an existing file."""
    reviews_dir.mkdir(parents=True, exist_ok=True)
    p = reviews_dir / f"{record['family_id']}.{record['language']}.{record['reviewer_id']}.json"
    if p.exists():
        raise FileExistsError(f"{p} exists; original ratings are never overwritten")
    p.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------- agreement

def krippendorff_alpha(units: list[list[Any]], level: str = "nominal") -> float | None:
    """Krippendorff's alpha for units rated by any number of coders (missing values allowed).

    ``units`` is a list of the values each unit received (one entry per coder who rated it).
    ``level`` is nominal, ordinal or interval. Returns None when alpha is undefined
    (fewer than two pairable values, or no expected disagreement).
    """
    units = [[v for v in u if v is not None] for u in units]
    units = [u for u in units if len(u) >= 2]
    if not units:
        return None
    values = sorted({v for u in units for v in u})
    idx = {v: i for i, v in enumerate(values)}
    k = len(values)
    o = [[0.0] * k for _ in range(k)]
    for u in units:
        m = len(u)
        for a in range(m):
            for b in range(m):
                if a != b:
                    o[idx[u[a]]][idx[u[b]]] += 1.0 / (m - 1)
    n_c = [sum(row) for row in o]
    n = sum(n_c)

    def d2(c: int, kk: int) -> float:
        if level == "nominal":
            return 0.0 if c == kk else 1.0
        if level == "interval":
            return float(values[c] - values[kk]) ** 2
        if level == "ordinal":
            lo, hi = min(c, kk), max(c, kk)
            return (sum(n_c[g] for g in range(lo, hi + 1)) - (n_c[c] + n_c[kk]) / 2) ** 2
        raise ValueError("level must be nominal, ordinal or interval")

    do = sum(o[c][kk] * d2(c, kk) for c in range(k) for kk in range(k))
    de = sum(n_c[c] * n_c[kk] * d2(c, kk) for c in range(k) for kk in range(k))
    if de == 0:
        return None
    return 1.0 - (n - 1) * do / de


def cohen_kappa(a: list[Any], b: list[Any], weights: str | None = None) -> float | None:
    """Cohen's kappa for two raters; weights None (unweighted), 'linear' or 'quadratic' (ordinal numeric values)."""
    if len(a) != len(b) or not a:
        raise ValueError("need two equal-length, non-empty rating lists")
    cats = sorted(set(a) | set(b))
    k = len(cats)
    if k == 1:
        return None
    ix = {c: i for i, c in enumerate(cats)}
    n = len(a)
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[ix[x]][ix[y]] += 1 / n
    pa = [sum(obs[i]) for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) for j in range(k)]

    def w(i: int, j: int) -> float:
        if weights is None:
            return 0.0 if i == j else 1.0
        dist = abs(cats[i] - cats[j]) / (cats[-1] - cats[0])
        return dist if weights == "linear" else dist ** 2

    do = sum(w(i, j) * obs[i][j] for i in range(k) for j in range(k))
    de = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return None if de == 0 else 1.0 - do / de


def load_ratings(reviews_dir: Path) -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(reviews_dir.glob("*.json"))]


def agreement_report(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Pre-adjudication agreement per language and question, computed only from real rating files."""
    by_lang: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        by_lang[r["language"]].append(r)
    out: dict[str, Any] = {"kind": "anas-bench-review-agreement", "computed_from_files": len(records), "languages": {}}
    for lang, recs in sorted(by_lang.items()):
        reviewers = sorted({r["reviewer_id"] for r in recs})
        # unit = (family, item); value per reviewer
        table: dict[tuple[str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
        for r in recs:
            for rt in r["ratings"]:
                table[(r["family_id"], rt["item_id"])][r["reviewer_id"]] = rt
        lang_out: dict[str, Any] = {"reviewers": reviewers, "families": sorted({r["family_id"] for r in recs}), "questions": {}}
        for q in QUESTIONS:
            units = [[rv[q] for rv in revs.values() if q in rv] for revs in table.values()]
            units = [u for u in units if len(u) >= 2]
            if not units:
                continue
            level = "ordinal" if q in ORDINAL_QUESTIONS else "nominal"
            res: dict[str, Any] = {
                "n_items_with_2plus_ratings": len(units),
                "percent_exact_agreement": sum(len(set(u)) == 1 for u in units) / len(units),
                f"krippendorff_alpha_{level}": krippendorff_alpha(units, level),
            }
            if len(reviewers) == 2:
                pairs = [(revs[reviewers[0]][q], revs[reviewers[1]][q]) for revs in table.values()
                         if reviewers[0] in revs and reviewers[1] in revs and q in revs[reviewers[0]] and q in revs[reviewers[1]]]
                if pairs:
                    a, b = [p[0] for p in pairs], [p[1] for p in pairs]
                    res["cohen_kappa"] = cohen_kappa(a, b, "quadratic" if level == "ordinal" else None)
                    res["cohen_kappa_weights"] = "quadratic" if level == "ordinal" else "none"
            if q in ORDINAL_QUESTIONS:
                res["disagreements_ge_2_points"] = sum(max(u) - min(u) >= 2 for u in units)
            else:
                res["disagreements_any"] = sum(len(set(u)) > 1 for u in units)
            lang_out["questions"][q] = res
        out["languages"][lang] = lang_out
    return out
