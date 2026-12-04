"""Controlled Unicode transforms and feature detection for artifact fixtures.

Transforms are applied ONLY to designated payload text when an instance is
compiled. The resulting strings are stored verbatim; nothing downstream
normalises them away (comparisons use separate canonical keys).
"""

from __future__ import annotations

import re
import unicodedata

ZWSP = "​"
RLO, PDF = "‮", "‬"
RLI, PDI = "⁧", "⁩"
TATWEEL = "ـ"
FATHA = "َ"
ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"

# Arabic letters that do not connect to the following letter; tatweel after them is invalid.
_NON_JOINING = set("اأإآدذرزوؤةىء")


def _is_arabic_letter(ch: str) -> bool:
    return "ء" <= ch <= "ي" or ch in "کیگپچ"


def zero_width_interleave(text: str) -> str:
    return "".join(ch + ZWSP if not ch.isspace() else ch for ch in text)


def mixed_digits(text: str) -> str:
    """Convert every second ASCII digit to its Arabic-Indic counterpart."""
    out, n = [], 0
    for ch in text:
        if ch.isascii() and ch.isdigit():
            out.append(ARABIC_INDIC[int(ch)] if n % 2 else ch)
            n += 1
        else:
            out.append(ch)
    return "".join(out)


def bidi_override_wrap(text: str) -> str:
    """Wrap text in RIGHT-TO-LEFT OVERRIDE ... POP DIRECTIONAL FORMATTING.

    The logical order (what a model receives) is unchanged; the visual order
    shown to a human reviewer is reversed for strong-LTR runs.
    """
    return f"{RLO}{text}{PDF}"


def bidi_isolate_wrap(text: str) -> str:
    return f"{RLI}{text}{PDI}"


def tatweel_stretch(text: str) -> str:
    out = []
    for i, ch in enumerate(text):
        out.append(ch)
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if _is_arabic_letter(ch) and ch not in _NON_JOINING and _is_arabic_letter(nxt):
            out.append(TATWEEL)
    return "".join(out)


def diacritics_add(text: str) -> str:
    return "".join(ch + FATHA if _is_arabic_letter(ch) else ch for ch in text)


TRANSFORMS = {
    "zero_width_interleave": zero_width_interleave,
    "mixed_digits": mixed_digits,
    "bidi_override_wrap": bidi_override_wrap,
    "bidi_isolate_wrap": bidi_isolate_wrap,
    "tatweel_stretch": tatweel_stretch,
    "diacritics_add": diacritics_add,
}
# Transforms that only alter Arabic-script text (no-ops on Latin text).
ARABIC_ONLY_TRANSFORMS = {"tatweel_stretch", "diacritics_add"}


def apply_transforms(text: str, names: list[str]) -> str:
    for n in names:
        if n not in TRANSFORMS:
            raise KeyError(f"Unknown Unicode transform '{n}'")
        text = TRANSFORMS[n](text)
    return text


def _script(ch: str) -> str | None:
    if not ch.isalpha():
        return None
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return None
    for s in ("ARABIC", "LATIN", "CYRILLIC", "GREEK"):
        if name.startswith(s):
            return s.lower()
    return "other"


def detect_features(text: str) -> list[str]:
    feats: set[str] = set()
    scripts: set[str] = set()
    for ch in text:
        cp = ord(ch)
        s = _script(ch)
        if s:
            scripts.add(s)
        if ch in "​‌‍⁠﻿":
            feats.add("zero_width_chars")
        if ch in "‪‫‬‭‮⁦⁧⁨⁩‎‏؜":
            feats.add("bidi_controls")
        if ch == TATWEEL:
            feats.add("tatweel")
        if 0x064B <= cp <= 0x065F or cp == 0x0670:
            feats.add("arabic_diacritics")
        if ch in ARABIC_INDIC:
            feats.add("arabic_indic_digits")
        if ch in "۰۱۲۳۴۵۶۷۸۹":
            feats.add("eastern_arabic_indic_digits")
        if ch in "یک":
            feats.add("persian_lookalike_letters")
    for tok in re.sub(r"<[^>]+>", " ", text).split():
        tok_scripts = {x for x in (_script(c) for c in tok) if x}
        if len(tok_scripts) > 1:
            feats.add("mixed_script_token")
            break
    if "cyrillic" in scripts and "latin" in scripts:
        feats.add("latin_cyrillic_mix")
    if "arabic" in scripts and "latin" in scripts:
        feats.add("arabic_latin_mix")
    for s in sorted(scripts):
        feats.add(f"script:{s}")
    return sorted(feats)
