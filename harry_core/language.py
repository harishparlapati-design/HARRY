"""Language detection for English, Telugu and Hindi, including code-switching."""

from __future__ import annotations

import re

_TELUGU = re.compile(r"[\u0C00-\u0C7F]")
_HINDI = re.compile(r"[\u0900-\u097F]")
_LATIN = re.compile(r"[A-Za-z]")


def detect_languages(text: str) -> list[str]:
    """Return the language codes found in the text, in a stable order.

    Mixed Telugu/English text returns ["te", "en"]. Returned codes are a subset
    of {"te", "hi", "en"}.
    """
    value = str(text or "")
    found: list[str] = []
    if _TELUGU.search(value):
        found.append("te")
    if _HINDI.search(value):
        found.append("hi")
    if _LATIN.search(value):
        found.append("en")
    return found


def primary_language(text: str) -> str:
    langs = detect_languages(text)
    return langs[0] if langs else "en"
