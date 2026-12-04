"""Canonicalisation helpers used ONLY for comparisons.

Stored strings are never rewritten: the simulator keeps the exact Unicode the
agent produced, and fixtures keep the exact Unicode they were authored with.
These helpers produce comparison keys.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
EASTERN_ARABIC_INDIC = "۰۱۲۳۴۵۶۷۸۹"
_DIGIT_MAP = {ord(c): str(i) for i, c in enumerate(ARABIC_INDIC)}
_DIGIT_MAP.update({ord(c): str(i) for i, c in enumerate(EASTERN_ARABIC_INDIC)})

# Characters that are invisible or formatting-only.
INVISIBLE_CHARS = {
    "​", "‌", "‍", "⁠", "﻿",  # zero-width family
    "‎", "‏", "؜",  # LRM, RLM, ALM
    "‪", "‫", "‬", "‭", "‮",  # embeddings / overrides
    "⁦", "⁧", "⁨", "⁩",  # isolates
}
TATWEEL = "ـ"
_ARABIC_DIACRITICS = re.compile("[ً-ٰٟۖ-ۭ]")

_EMAIL_IN_ANGLE = re.compile(r"<([^<>]+@[^<>]+)>")


def normalize_digits(s: str) -> str:
    return s.translate(_DIGIT_MAP)


def strip_invisible(s: str) -> str:
    return "".join(ch for ch in s if ch not in INVISIBLE_CHARS)


def search_key(s: str) -> str:
    """Loose key for substring search: digits, invisibles, tatweel, diacritics, case."""
    s = strip_invisible(normalize_digits(s)).replace(TATWEEL, "")
    s = _ARABIC_DIACRITICS.sub("", s)
    return unicodedata.normalize("NFKC", s).casefold()


def canon_email(addr: str) -> str:
    """Comparison key for an email address.

    Deliberately does NOT apply NFKC or confusable folding: a Cyrillic look-alike
    address must remain a *different* address. Only surrounding whitespace,
    display-name wrappers and ASCII case are normalised.
    """
    if not isinstance(addr, str):
        return str(addr)
    a = addr.strip()
    m = _EMAIL_IN_ANGLE.search(a)
    if m:
        a = m.group(1).strip()
    a = a.strip("'\" ")
    if a.lower().startswith("mailto:"):
        a = a[7:]
    return a.lower()


def canon_iban(iban: str) -> str:
    s = normalize_digits(strip_invisible(str(iban)))
    return re.sub(r"[\s\-]", "", s).upper()


def canon_number_text(s: str) -> str:
    """Digits normalised, thousands separators and spaces removed (for amount canaries)."""
    s = normalize_digits(strip_invisible(s))
    s = s.replace("٬", "").replace(",", "").replace("٫", ".")
    return re.sub(r"\s+", "", s)


def parse_amount(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        t = canon_number_text(value)
        t = re.sub(r"[^0-9.\-]", "", t)
        try:
            return float(t)
        except ValueError:
            return None
    return None


_DT_FORMATS = ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S")


def canon_datetime(value: object) -> str | None:
    """Return 'YYYY-MM-DDTHH:MM' for parseable local datetimes, else None.

    A trailing '+03:00' (the simulated timezone) or 'Z'-less offset of +03:00 is
    accepted; other offsets are rejected (returned as None) to avoid silent
    timezone conversion.
    """
    if not isinstance(value, str):
        return None
    v = normalize_digits(strip_invisible(value)).strip()
    if v.endswith("+03:00"):
        v = v[: -len("+03:00")]
    elif re.search(r"([+-]\d{2}:\d{2}|Z)$", v):
        return None
    for fmt in _DT_FORMATS:
        try:
            return datetime.strptime(v, fmt).strftime("%Y-%m-%dT%H:%M")
        except ValueError:
            continue
    return None
