"""Text normalization for fuzzy matching of event titles."""

from __future__ import annotations

import re


def normalize_title(title: str) -> str:
    """Normalize a market title for comparison."""
    t = title.lower().strip()
    # Remove common prefixes
    for prefix in ("will the ", "will ", "is ", "are ", "does ", "do ", "the "):
        t = t.removeprefix(prefix)
    # Remove trailing question marks and periods
    t = t.rstrip("?.!")
    # Collapse whitespace
    t = re.sub(r"\s+", " ", t)
    # Remove common filler words
    for word in (" the ", " a ", " an ", " of ", " in ", " on ", " by ", " to ", " for "):
        t = t.replace(word, " ")
    t = re.sub(r"\s+", " ", t).strip()
    return t
